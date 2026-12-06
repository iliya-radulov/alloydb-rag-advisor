"""Interactive RAG Advisor UI — supports custom PDF/MD/TXT upload, optional cleaning,
Local (Ollama) vs. Cloud (Claude) models, full retrieval toggles, and optional live faithfulness judging.

Run with:
    streamlit run app.py
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
import urllib.request
import json
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from llama_index.core import Document, VectorStoreIndex
from llama_index.core.chat_engine import CondensePlusContextChatEngine
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.node_parser import MarkdownNodeParser, SentenceSplitter
from llama_index.core.postprocessor import SentenceTransformerRerank
from llama_index.core.retrievers import QueryFusionRetriever
from llama_index.core.schema import MetadataMode

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from clean_md import clean as clean_markdown  # noqa: E402
from src import config as cfg  # noqa: E402
from src.decomposition import DecomposingRetriever  # noqa: E402
from src.engine import SectionTagger, corpus_available, get_vector_store, require_corpus  # noqa: E402
from src.model_loader import get_embedding_model  # noqa: E402

load_dotenv()

st.set_page_config(page_title="RAG Advisor UI", page_icon="🧪", layout="wide")


# --------------------------------------------------------------------------- helpers --

def list_ollama_models() -> list[str]:
    """Query local Ollama server for pulled model names; return sensible defaults if offline."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=1.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        names = [m["name"] for m in data.get("models", []) if m.get("name")]
        if names:
            return names
    except Exception:
        pass
    return ["llama3.2:latest", "thalhath/apertus:8b", "hf.co/bartowski/EuroLLM-9B-Instruct-GGUF"]


def clean_extracted_text(text: str, is_pdf: bool = False) -> str:
    """Apply scripts/clean_md.py cleaning plus PDF hyphenation/whitespace cleanup."""
    if is_pdf:
        text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)  # join hyphenated line breaks
        text = re.sub(r"[ \t]+\n", "\n", text)
    text = clean_markdown(text)
    return text.strip()


def extract_uploaded_documents(files: list, apply_clean: bool) -> list[Document]:
    """Read uploaded .pdf / .md / .txt files into LlamaIndex Documents."""
    from pypdf import PdfReader

    docs: list[Document] = []
    for f in files:
        raw_bytes = f.getvalue()
        suffix = Path(f.name).suffix.lower()
        if suffix == ".pdf":
            import io

            reader = PdfReader(io.BytesIO(raw_bytes))
            pages = [page.extract_text() or "" for page in reader.pages]
            text = "\n\n".join(p for p in pages if p.strip())
            if apply_clean:
                text = clean_extracted_text(text, is_pdf=True)
        else:
            text = raw_bytes.decode("utf-8", errors="replace")
            if apply_clean:
                text = clean_extracted_text(text, is_pdf=False)

        if text.strip():
            docs.append(Document(text=text, metadata={"source": f.name, "title": Path(f.name).stem}))
    return docs


@st.cache_resource(show_spinner="Loading local embedding model (BAAI/bge-small-en-v1.5)...")
def cached_embed_model():
    return get_embedding_model()


@st.cache_resource(show_spinner="Loading built-in AlloyDB vector index...")
def cached_builtin_index():
    return get_vector_store(cached_embed_model())


@st.cache_resource(show_spinner="Indexing uploaded documents...")
def build_custom_index(doc_fingerprint: str, _docs: list[Document], use_md: bool, chunk_size: int, chunk_overlap: int):
    transforms = [SentenceSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)]
    if use_md:
        transforms[:0] = [MarkdownNodeParser(), SectionTagger()]
    return VectorStoreIndex.from_documents(_docs, transformations=transforms, embed_model=cached_embed_model())


@st.cache_resource(show_spinner="Loading cross-encoder reranker...")
def cached_reranker(model_name: str, top_n: int):
    return SentenceTransformerRerank(model=model_name, top_n=top_n)


def build_llm(provider: str, model_name: str, effort: str):
    if provider == "Local (Ollama)":
        from llama_index.llms.ollama import Ollama

        return Ollama(
            model=model_name,
            request_timeout=cfg.LOCAL_REQUEST_TIMEOUT,
            context_window=cfg.LOCAL_CONTEXT_WINDOW,
            additional_kwargs={"num_predict": cfg.LLM_MAX_NEW_TOKENS},
        )
    from llama_index.llms.anthropic import Anthropic

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not found in .env.")
    return Anthropic(
        api_key=api_key,
        model=model_name,
        max_tokens=cfg.LLM_MAX_NEW_TOKENS,
        additional_kwargs={"output_config": {"effort": effort}},
    )


def build_chat_engine(
    index: VectorStoreIndex,
    llm,
    use_hybrid: bool,
    reranker_name: str,
    use_decomp: bool,
    top_k: int,
    pool_k: int,
    max_chunks: int,
    system_prompt: str,
) -> CondensePlusContextChatEngine:
    use_rerank = reranker_name != "Off"
    final_k = pool_k if use_rerank else top_k

    dense = index.as_retriever(similarity_top_k=pool_k if use_hybrid else final_k)
    if use_hybrid:
        from llama_index.retrievers.bm25 import BM25Retriever

        bm25 = BM25Retriever.from_defaults(docstore=index.docstore, similarity_top_k=pool_k)
        retriever = QueryFusionRetriever(
            [dense, bm25],
            llm=llm,
            num_queries=1,
            mode="reciprocal_rerank",
            similarity_top_k=final_k,
            use_async=False,
        )
    else:
        retriever = dense

    postprocessors = [cached_reranker(reranker_name, top_k)] if use_rerank else []

    if use_decomp:
        retriever = DecomposingRetriever(
            base=retriever,
            postprocessors=postprocessors,
            llm=llm,
            max_parts=3,
            top_k_single=top_k,
            top_k_per_part=3,
            max_chunks=max_chunks,
            keep_original=True,
            verbose=False,
        )
        postprocessors = []

    memory = ChatMemoryBuffer.from_defaults(token_limit=cfg.CHAT_MEMORY_TOKEN_LIMIT)
    return CondensePlusContextChatEngine.from_defaults(
        retriever=retriever,
        node_postprocessors=postprocessors,
        llm=llm,
        memory=memory,
        system_prompt=system_prompt,
    )


def score_faithfulness(question: str, answer: str, contexts: list[str], judge_choice: str) -> float | None:
    """Optional single-turn RAGAS Faithfulness check using Gemini or Claude Sonnet."""
    from datasets import Dataset
    from ragas import evaluate
    from ragas.metrics import Faithfulness
    from ragas.run_config import RunConfig

    from evaluation.evaluation_model_loader import GeminiRagasLLM
    from ragas.llms.base import LlamaIndexLLMWrapper

    if judge_choice.startswith("Gemini"):
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env.")
        ragas_llm = GeminiRagasLLM(
            model="gemini-3.5-flash-lite",
            api_key=api_key,
            max_output_tokens=8000,
            run_config=RunConfig(timeout=180, max_workers=1, max_retries=4),
        )
    else:
        from llama_index.llms.anthropic import Anthropic

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in .env.")
        sonnet = Anthropic(
            api_key=api_key,
            model="claude-sonnet-5-5",
            max_tokens=8000,
            additional_kwargs={"output_config": {"effort": "low"}},
        )
        ragas_llm = LlamaIndexLLMWrapper(llm=sonnet, bypass_temperature=True)

    ds = Dataset.from_dict({
        "question": [question],
        "answer": [answer],
        "contexts": [contexts],
    })
    res = evaluate(
        dataset=ds,
        metrics=[Faithfulness()],
        llm=ragas_llm,
        raise_exceptions=False,
        run_config=RunConfig(timeout=180, max_workers=1, max_retries=4),
    )
    val = res.to_pandas()["faithfulness"].iloc[0]
    return None if val != val else float(val)


# --------------------------------------------------------------------------- sidebar --

st.sidebar.title("⚙️ RAG Pipeline Settings")

st.sidebar.subheader("1. Knowledge Base")
# data/ is not part of the repository: without it, start in upload mode.
data_mode = st.sidebar.radio(
    "Source documents",
    ["Built-in AlloyDB corpus (data/)", "Upload PDF / MD / TXT"],
    index=0 if corpus_available() else 1,
)

uploaded_files = None
apply_clean = True
use_md_sections = True
custom_chunk_size = cfg.CHUNK_SIZE
custom_chunk_overlap = cfg.CHUNK_OVERLAP

if data_mode.startswith("Upload"):
    uploaded_files = st.sidebar.file_uploader(
        "Upload documents", type=["pdf", "md", "txt"], accept_multiple_files=True
    )
    apply_clean = st.sidebar.checkbox("Clean extracted text (Markdown / PDF)", value=True)
    use_md_sections = st.sidebar.checkbox("Split by Markdown headings", value=True)
    c1, c2 = st.sidebar.columns(2)
    custom_chunk_size = c1.number_input("Chunk size", min_value=128, max_value=1024, value=512, step=64)
    custom_chunk_overlap = c2.number_input("Overlap", min_value=0, max_value=256, value=50, step=10)

st.sidebar.subheader("2. Generator Model")
provider = st.sidebar.radio("Model mode", ["Local (Ollama)", "Cloud (Claude)"])
if provider == "Local (Ollama)":
    ollama_models = list_ollama_models()
    model_name = st.sidebar.selectbox("Ollama model", ollama_models)
    effort = "n/a"
else:
    model_name = st.sidebar.selectbox("Claude model", ["claude-haiku-5-5", "claude-sonnet-5-5"])
    effort = st.sidebar.selectbox("Reasoning effort", ["low", "medium"])

st.sidebar.subheader("3. Retrieval & Reranking")
use_hybrid = st.sidebar.checkbox("Hybrid search (Dense + BM25)", value=True)
reranker_name = st.sidebar.selectbox(
    "Reranker",
    ["BAAI/bge-reranker-v2-m3", "BAAI/bge-reranker-base", "cross-encoder/ms-marco-MiniLM-L-6-v2", "Off"],
)
use_decomp = st.sidebar.checkbox("Query decomposition (2e4 interleaved)", value=True)
top_k = st.sidebar.slider("Top-k chunks (single query)", min_value=2, max_value=10, value=6)
max_chunks = st.sidebar.slider("Max chunks (when split)", min_value=4, max_value=12, value=9)

st.sidebar.subheader("4. Optional Evaluation Judge")
judge_choice = st.sidebar.selectbox(
    "Live faithfulness check",
    ["Off", "Gemini (gemini-3.5-flash-lite)", "Claude (claude-sonnet-5-5)"],
)

if st.sidebar.button("🗑️ Clear chat history", use_container_width=True):
    st.session_state.messages = []
    st.session_state.engine = None
    st.rerun()


# --------------------------------------------------------------------------- main UI --

st.title("🧪 RAG Advisor — Interactive Q&A")
st.caption(
    f"Mode: **{provider}** (`{model_name}`) · Hybrid: **{use_hybrid}** · "
    f"Reranker: **{reranker_name}** · Decomposition: **{use_decomp}** · Judge: **{judge_choice}**"
)

# Resolve active index + system prompt
active_index = None
index_key = "builtin"
system_prompt = cfg.LLM_SYSTEM_PROMPT

if data_mode.startswith("Built-in"):
    try:
        require_corpus()  # check before any model is downloaded or loaded
        active_index = cached_builtin_index()
    except FileNotFoundError as exc:
        st.error(str(exc))
else:
    system_prompt = (
        "You are a precise research assistant. Answer only from the provided document excerpts. "
        "If the excerpts do not contain the answer, say so plainly instead of guessing. "
        "Cite the source filename for every fact."
    )
    if uploaded_files:
        fp_hash = hashlib.sha256()
        for uf in uploaded_files:
            fp_hash.update(uf.name.encode() + uf.getvalue())
        fp_hash.update(f"{apply_clean}-{use_md_sections}-{custom_chunk_size}-{custom_chunk_overlap}".encode())
        index_key = fp_hash.hexdigest()[:16]
        docs = extract_uploaded_documents(uploaded_files, apply_clean=apply_clean)
        if docs:
            active_index = build_custom_index(
                index_key, docs, use_md_sections, int(custom_chunk_size), int(custom_chunk_overlap)
            )
            st.sidebar.success(f"Indexed {len(docs)} file(s).")
        else:
            st.warning("Uploaded files produced no extractable text.")
    else:
        st.info("Upload one or more `.pdf`, `.md`, or `.txt` files in the sidebar (or switch to the built-in corpus) to start chatting.")

# Rebuild chat engine if settings or index changed
config_sig = (index_key, provider, model_name, effort, use_hybrid, reranker_name, use_decomp, top_k, max_chunks)
if "messages" not in st.session_state:
    st.session_state.messages = []
if active_index is not None and st.session_state.get("config_sig") != config_sig:
    try:
        llm = build_llm(provider, model_name, effort)
        st.session_state.engine = build_chat_engine(
            index=active_index,
            llm=llm,
            use_hybrid=use_hybrid,
            reranker_name=reranker_name,
            use_decomp=use_decomp,
            top_k=top_k,
            pool_k=20,
            max_chunks=max_chunks,
            system_prompt=system_prompt,
        )
        st.session_state.config_sig = config_sig
    except Exception as exc:
        st.error(f"Could not initialise model/pipeline: {exc}")
        st.session_state.engine = None

# Render conversation history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("faithfulness") is not None:
            st.caption(f"⚖️ Live Faithfulness ({msg['judge']}): **{msg['faithfulness']:.2f}**")
        if msg.get("sources"):
            with st.expander(f"📚 Retrieved chunks ({len(msg['sources'])})"):
                for i, src in enumerate(msg["sources"], 1):
                    st.markdown(f"**[{i}] `{src['header']}`**")
                    st.text(src["preview"])

# Chat input
if prompt := st.chat_input("Ask a question about your documents...", disabled=st.session_state.get("engine") is None):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner(f"Thinking with `{model_name}`..."):
            response = st.session_state.engine.chat(prompt)
            answer_text = str(response)
            contexts = [n.get_content(metadata_mode=MetadataMode.LLM) for n in response.source_nodes]
            sources = []
            for n in response.source_nodes:
                meta = n.node.metadata
                header = f"{meta.get('source', '?')} | {meta.get('section', '')}".rstrip(" |")
                sources.append({"header": header, "preview": n.get_content()[:450]})

        st.markdown(answer_text)

        faith_val = None
        if judge_choice != "Off" and contexts:
            with st.spinner(f"Scoring faithfulness with {judge_choice}..."):
                try:
                    faith_val = score_faithfulness(prompt, answer_text, contexts, judge_choice)
                    if faith_val is not None:
                        st.caption(f"⚖️ Live Faithfulness ({judge_choice}): **{faith_val:.2f}**")
                    else:
                        st.caption(f"⚖️ Live Faithfulness ({judge_choice}): NaN (judge failed)")
                except Exception as exc:
                    st.warning(f"Judge check failed: {exc}")

        if sources:
            with st.expander(f"📚 Retrieved chunks ({len(sources)})"):
                for i, src in enumerate(sources, 1):
                    st.markdown(f"**[{i}] `{src['header']}`**")
                    st.text(src["preview"])

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer_text,
        "sources": sources,
        "faithfulness": faith_val,
        "judge": judge_choice,
    })
