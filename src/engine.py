import hashlib
import json
import shutil
from pathlib import Path

from llama_index.core import (
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
    load_index_from_storage,
)
from llama_index.core.base.base_retriever import BaseRetriever
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.chat_engine import CondensePlusContextChatEngine
from llama_index.core.llms import LLM
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.node_parser import MarkdownNodeParser, SentenceSplitter
from llama_index.core.schema import BaseNode, Document, TransformComponent

from src.config import (
    CHAT_MEMORY_TOKEN_LIMIT,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DATA_PATH,
    DOC_TITLES,
    DOCUMENT_EXTENSIONS,
    EMBEDDING_MODEL_NAME,
    LLM_PROVIDER,
    LLM_SYSTEM_PROMPT,
    RERANKER_MODEL,
    RETRIEVAL_POOL_K,
    SIMILARITY_TOP_K,
    USE_HYBRID_SEARCH,
    USE_MARKDOWN_SECTIONS,
    USE_RERANKER,
    VECTOR_STORE_PATH,
    LLM_EFFORT,
)
import src.config as cfg
from src.decomposition import DecomposingRetriever
from src.model_loader import get_embedding_model, initialise_llm

# Query decomposition settings (defaults if src/config.py does not define them yet)
USE_QUERY_DECOMPOSITION: bool = getattr(cfg, "USE_QUERY_DECOMPOSITION", False)
DECOMPOSITION_MAX_PARTS: int = getattr(cfg, "DECOMPOSITION_MAX_PARTS", 3)
DECOMPOSITION_TOP_K_PER_PART: int = getattr(cfg, "DECOMPOSITION_TOP_K_PER_PART", 3)
DECOMPOSITION_MAX_CHUNKS: int = getattr(cfg, "DECOMPOSITION_MAX_CHUNKS", 9)
DECOMPOSITION_KEEP_ORIGINAL: bool = getattr(cfg, "DECOMPOSITION_KEEP_ORIGINAL", False)

SETTINGS_FILE: str = "index_settings.json"


# ---------------------------------------------------------------- indexing --

def _corpus_files() -> list[Path]:
    """Documents in data/ that would be indexed (empty if the folder does not exist)."""
    if not DATA_PATH.is_dir():
        return []
    return sorted(p for p in DATA_PATH.iterdir() if p.suffix in DOCUMENT_EXTENSIONS)


def corpus_available() -> bool:
    """True if data/ exists and holds at least one document to index."""
    return bool(_corpus_files())


def require_corpus() -> None:
    """Stop with a message that says what to do if there is nothing to index."""
    if corpus_available():
        return
    exts = ", ".join(DOCUMENT_EXTENSIONS)
    state = "does not exist" if not DATA_PATH.is_dir() else f"contains no {exts} files"
    raise FileNotFoundError(
        f"The document folder {DATA_PATH} {state}. data/ is not part of the repository.\n"
        f"  - Put your own {exts} documents into {DATA_PATH} and start again, or\n"
        "  - in the web app (streamlit run app.py) choose 'Upload PDF / MD / TXT' and upload files there."
    )


def _index_fingerprint() -> dict:
    """Everything that changes the chunks. If any of it changes, the index is rebuilt."""
    files = _corpus_files()
    content_hash = hashlib.sha256()
    for f in files:
        content_hash.update(f.name.encode() + f.read_bytes())
    return {
        "embedding_model": EMBEDDING_MODEL_NAME,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "markdown_sections": USE_MARKDOWN_SECTIONS,
        "doc_titles": DOC_TITLES,
        "data_sha256": content_hash.hexdigest(),
    }


def _file_metadata(path: str) -> dict:
    name = Path(path).name
    meta = {"source": name}
    if name in DOC_TITLES:
        meta["title"] = DOC_TITLES[name]
    return meta


class SectionTagger(TransformComponent):
    """After MarkdownNodeParser: store the full section path ('Pipeline / Audit') as
    'section' metadata, so chunks split further down still know where they come from."""

    def __call__(self, nodes: list[BaseNode], **kwargs) -> list[BaseNode]:
        for node in nodes:
            parents = node.metadata.pop("header_path", "").strip("/").split("/")
            first_line = node.get_content().lstrip().split("\n", 1)[0]
            heading = first_line.lstrip("#").strip() if first_line.startswith("#") else ""
            node.metadata["section"] = " / ".join(p for p in [*parents, heading] if p)
        return nodes


def _create_new_vector_store(embed_model: BaseEmbedding) -> VectorStoreIndex:
    """Creates, saves, and returns a new vector store from the documents in data/."""

    print(f"Creating new vector store from {DATA_PATH} ...")
    documents: list[Document] = SimpleDirectoryReader(
        input_dir=DATA_PATH,
        required_exts=DOCUMENT_EXTENSIONS,
        # Only file name + title as metadata: what the bot cites, and your
        # home-folder path never goes into the index or to the LLM.
        file_metadata=_file_metadata,
    ).load_data()
    if not documents:
        raise ValueError(f"No documents found in {DATA_PATH}. Cannot create vector store.")
    print(f"Loaded {len(documents)} documents: {sorted(d.metadata['source'] for d in documents)}")

    transformations = [SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)]
    if USE_MARKDOWN_SECTIONS:
        # Headings first (adds 'header_path'), then long sections are split to CHUNK_SIZE.
        transformations[:0] = [MarkdownNodeParser(), SectionTagger()]

    index: VectorStoreIndex = VectorStoreIndex.from_documents(
        documents,
        transformations=transformations,
        embed_model=embed_model,
        show_progress=True,
    )
    index.storage_context.persist(persist_dir=VECTOR_STORE_PATH.as_posix())
    (VECTOR_STORE_PATH / SETTINGS_FILE).write_text(json.dumps(_index_fingerprint(), indent=2))
    print(f"Vector store created ({len(index.docstore.docs)} chunks) and saved.")
    return index


def get_vector_store(embed_model: BaseEmbedding) -> VectorStoreIndex:
    """Loads the vector store from disk if it matches the current settings; otherwise rebuilds it."""

    require_corpus()
    VECTOR_STORE_PATH.mkdir(parents=True, exist_ok=True)
    settings_path = VECTOR_STORE_PATH / SETTINGS_FILE

    if settings_path.exists() and json.loads(settings_path.read_text()) == _index_fingerprint():
        print("Loading existing vector store from disk...")
        storage_context = StorageContext.from_defaults(persist_dir=VECTOR_STORE_PATH.as_posix())
        return load_index_from_storage(storage_context, embed_model=embed_model)

    if any(VECTOR_STORE_PATH.iterdir()):
        print("Documents or chunk settings changed -> rebuilding the index.")
        shutil.rmtree(VECTOR_STORE_PATH)
        VECTOR_STORE_PATH.mkdir(parents=True)
    return _create_new_vector_store(embed_model)


# --------------------------------------------------------------- retrieval --

def build_retriever(index: VectorStoreIndex, llm: LLM) -> BaseRetriever:
    """Dense retriever, optionally fused with BM25 keyword search."""
    final_k = RETRIEVAL_POOL_K if USE_RERANKER else SIMILARITY_TOP_K
    dense = index.as_retriever(similarity_top_k=RETRIEVAL_POOL_K if USE_HYBRID_SEARCH else final_k)
    if not USE_HYBRID_SEARCH:
        return dense

    from llama_index.core.retrievers import QueryFusionRetriever
    from llama_index.retrievers.bm25 import BM25Retriever

    bm25 = BM25Retriever.from_defaults(docstore=index.docstore, similarity_top_k=RETRIEVAL_POOL_K)
    return QueryFusionRetriever(
        [dense, bm25],
        llm=llm,                      # not called: num_queries=1 means no query rewriting
        num_queries=1,
        mode="reciprocal_rerank",     # Reciprocal Rank Fusion of the two ranked lists
        similarity_top_k=final_k,
        use_async=False,
    )


def build_postprocessors() -> list:
    if not USE_RERANKER:
        return []
    from llama_index.core.postprocessor import SentenceTransformerRerank
    return [SentenceTransformerRerank(model=RERANKER_MODEL, top_n=SIMILARITY_TOP_K)]


def describe_settings() -> dict:
    """Snapshot of everything that defines a run (written into benchmark results)."""
    return {
        "llm_provider": LLM_PROVIDER,  
        "llm_effort": LLM_EFFORT if LLM_PROVIDER == "claude" else "n/a",
        "embedding_model": EMBEDDING_MODEL_NAME,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "markdown_sections": USE_MARKDOWN_SECTIONS,
        "doc_titles": bool(DOC_TITLES),
        "hybrid_search": USE_HYBRID_SEARCH,
        "reranker": RERANKER_MODEL if USE_RERANKER else False,
        "pool_k": RETRIEVAL_POOL_K,
        "top_k": SIMILARITY_TOP_K,
        "query_decomposition": (
            f"max {DECOMPOSITION_MAX_PARTS} parts, {DECOMPOSITION_TOP_K_PER_PART}/part, "
            f"max {DECOMPOSITION_MAX_CHUNKS} chunks"
            + (", original interleaved" if DECOMPOSITION_KEEP_ORIGINAL else "")
            if USE_QUERY_DECOMPOSITION else False
        ),
    }


def get_chat_engine(llm: LLM, embed_model: BaseEmbedding) -> CondensePlusContextChatEngine:
    """Initialises and returns the conversational RAG chat engine."""

    index: VectorStoreIndex = get_vector_store(embed_model)
    memory: ChatMemoryBuffer = ChatMemoryBuffer.from_defaults(token_limit=CHAT_MEMORY_TOKEN_LIMIT)
    retriever = build_retriever(index, llm)
    postprocessors = build_postprocessors()
    if USE_QUERY_DECOMPOSITION:
        # reranking happens per sub-question inside the wrapper, so none afterwards
        retriever = DecomposingRetriever(
            base=retriever, postprocessors=postprocessors, llm=llm,
            max_parts=DECOMPOSITION_MAX_PARTS, top_k_single=SIMILARITY_TOP_K,
            top_k_per_part=DECOMPOSITION_TOP_K_PER_PART, max_chunks=DECOMPOSITION_MAX_CHUNKS,
            keep_original=DECOMPOSITION_KEEP_ORIGINAL,
        )
        postprocessors = []
    return CondensePlusContextChatEngine.from_defaults(
        retriever=retriever,
        node_postprocessors=postprocessors,
        llm=llm,
        memory=memory,
        system_prompt=LLM_SYSTEM_PROMPT,
    )


def main_chat_loop() -> None:
    """Main application loop to run the RAG chatbot."""

    print("--- Initialising models... ---")
    llm: LLM = initialise_llm()
    embed_model: BaseEmbedding = get_embedding_model()
    print(f"LLM: {LLM_PROVIDER} ({llm.metadata.model_name}) | settings: {describe_settings()}")

    chat_engine = get_chat_engine(llm=llm, embed_model=embed_model)
    print("--- RAG Chatbot Initialised. Type 'exit' to quit. ---")
    chat_engine.chat_repl()
