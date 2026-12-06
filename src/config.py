import os
from pathlib import Path

# --- Which LLM to use ---
# "claude" = Anthropic API (default), "ollama" = local model served by the Ollama app.
# Switch without editing code:  LLM_PROVIDER=ollama python main.py
LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "claude").lower()

# --- Claude (Anthropic API) ---
LLM_MODEL: str = "claude-haiku-5-5"
LLM_EFFORT: str = "low"

# --- Ollama (local) ---
LOCAL_LLM_MODEL: str = os.getenv("LOCAL_LLM_MODEL", "llama3.2")      # e.g. LOCAL_LLM_MODEL=apertus:8b
LOCAL_CONTEXT_WINDOW: int = 8000
LOCAL_REQUEST_TIMEOUT: float = 300.0

# --- Shared ---
LLM_MAX_NEW_TOKENS: int = 4096

LLM_SYSTEM_PROMPT: str = (
    "You are the research advisor for the Alloy Research Database project "
    "(Stages 1-5: database, characterisation import, CALPHAD threshold, "
    "binary-ensemble screening, SISSO overlay).\n"
    "Rules:\n"
    "1. Answer only from the document excerpts you are given. If they do not "
    "contain the answer, say so plainly instead of guessing.\n"
    "2. Name the source file of every fact, e.g. (AlloyDBStage5.md).\n"
    "3. If excerpts from different stages disagree, prefer the later stage "
    "and mention that the earlier one said something different.\n"
    "4. Keep numbers, units, file names and labels exactly as written. Cite "
    "source files only by the names that appear in the excerpts.\n"
    "5. Earlier answers in this conversation were based on earlier excerpts. "
    "Do not retract or re-audit them just because their sources are not among "
    "the current excerpts."
)

# --- Embedding Model Configuration ---
# bge-small reads 512 tokens per chunk; all-MiniLM-L6-v2 only reads 256,
# so with CHUNK_SIZE 512 MiniLM would ignore half of every chunk.
EMBEDDING_MODEL_NAME: str = "BAAI/bge-small-en-v1.5"

# --- Chunking (changing these rebuilds the index automatically) ---
CHUNK_SIZE: int = 512
CHUNK_OVERLAP: int = 50
DOCUMENT_EXTENSIONS: list[str] = [".md"]
# Split at Markdown headings first, so a chunk never spans two sections and
# carries its section path (e.g. "Results from the frozen runs") as metadata.
USE_MARKDOWN_SECTIONS: bool = True

# Human-readable titles/aliases, added to every chunk of that file.
# Lets the bot recognise "the Protocol Paper" = AlloyDBStage4A.md.  CHECK AND EDIT.
DOC_TITLES_FULL: dict[str, str] = {
    "AlloyDBStage1.md": "AlloyDB  Stage 1 -Composition Screening and Literature Cross-Referencing (database, cross-referencing MP/OQMD/Alexandria)",
    # An Open-Source Data Infrastructure for Alloy Synthesis Research: Stage 1 -Composition Screening and Literature Cross-Referencing
    "AlloyDBStage2.md": "AlloyDB Stage 2 Validated Multi-Instrument Characterization Pipelines (characterisation import: XRD, VSM, SEM)",
    # An Open-Source Data Infrastructure for Alloy Synthesis Research: Stage 2 Validated Multi-Instrument Characterization Pipelines
    "AlloyDBStage3.md": "An Open-Source Data Infrastructure for Alloy Synthesis Research: Stage 3 — Retrieval-Augmented Literature Advice and CALPHAD Feasibility Screening",
    # An Open-Source Data Infrastructure for Alloy Synthesis Research: Stage 3 — Retrieval-Augmented Literature Advice and CALPHAD Feasibility Screening
    "AlloyDBStage4.md": "An ensemble of open binary CALPHAD assessments quantifies the uncertainty of the Nd2Fe14B feasibility threshold and surfaces inconsistencies invisible to single-assessment users",
    # An ensemble of open binary CALPHAD assessments quantifies the uncertainty of the Nd2Fe14B feasibility threshold and surfaces inconsistencies invisible to single-assessment users
    "AlloyDBStage4A.md": "Pre-registered stop rules for binary-assessment ensembles in thermodynamic screening: a protocol, two informative systems and two negative gates (pre-registered gates G1-G3; Nd-Fe-B, Al-Fe-Mn, Ni-Mn-Sn, Cr-Fe-Ni)",
    # Pre-registered stop rules for binary-assessment ensembles in thermodynamic screening: a protocol, two informative systems and two negative gates
    "AlloyDBStage4B.md": "Reconstructing a published La–Fe–Si thermodynamic description from its printed tables: transcription errors, a descriptor test against microstructure data",
    # Reconstructing a published La–Fe–Si thermodynamic description from its printed tables: transcription errors, a descriptor test against microstructure data, and failed re-optimisation attempts
    "AlloyDBStage5.md": "Stage 5 Technical Note v1.1 (CALPHAD binary-ensemble threshold with an optional DFT + SISSO overla)",
    # CALPHAD binary-ensemble threshold with an optional DFT + SISSO overlay
    "Supplementary_S1.md": "Supplementary S1 to the Nd2Fe14B ensemble paper (assessment files)",
    "Supplementary_S2.md": "Supplementary S2 to the Nd2Fe14B ensemble paper",
}
DOC_TITLES: dict[str, str] = DOC_TITLES_FULL    # Run 2a: no titles. Later: DOC_TITLES = DOC_TITLES_FULL

# --- Retrieval (switch ONE of these per benchmark run to see what helps) ---
USE_HYBRID_SEARCH: bool = True     # dense embeddings + BM25 keyword search (exact tokens like 52/84)
USE_RERANKER: bool = os.getenv("USE_RERANKER", "true").lower() in ("1", "true", "yes")
RETRIEVAL_POOL_K: int = int(os.getenv("RETRIEVAL_POOL_K", "20"))    # candidates per retriever before fusion / reranking
SIMILARITY_TOP_K: int = int(os.getenv("SIMILARITY_TOP_K", "6"))     # chunks finally given to the LLM
RERANKER_MODEL: str = os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")   # best reranker in our runs; light fallback: "cross-encoder/ms-marco-MiniLM-L-6-v2"
USE_QUERY_DECOMPOSITION: bool = True
DECOMPOSITION_MAX_PARTS: int = 3
DECOMPOSITION_TOP_K_PER_PART: int = 3
DECOMPOSITION_MAX_CHUNKS: int = 9
DECOMPOSITION_KEEP_ORIGINAL: bool = True

# --- Chat Memory Configuration ---
CHAT_MEMORY_TOKEN_LIMIT: int = 3900

# --- Persistent Storage Paths ---
ROOT_PATH: Path = Path(__file__).parent.parent
DATA_PATH: Path = ROOT_PATH / "data"
EMBEDDING_CACHE_PATH: Path = ROOT_PATH / "local_storage" / "embedding_model"
VECTOR_STORE_PATH: Path = ROOT_PATH / "local_storage" / "vector_store"
RESULTS_PATH: Path = ROOT_PATH / "results"
