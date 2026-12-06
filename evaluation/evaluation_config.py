import os
from pathlib import Path

from ragas.metrics import (
    AnswerCorrectness,
    ContextPrecision,
    ContextRecall,
    FactualCorrectness,
    Faithfulness,
)

from ragas.run_config import RunConfig

from ragas.metrics.base import Metric

from src.config import EMBEDDING_CACHE_PATH, EMBEDDING_MODEL_NAME

# --- Judge LLM (the model that grades the answers) ---
# "claude" = Anthropic API (default), "gemini" = Google Gemini API, "ollama" = local judge served by Ollama.
# Switch without editing code:  EVAL_PROVIDER=gemini python evaluate.py
# Override Gemini model:        EVAL_PROVIDER=gemini EVAL_GEMINI_MODEL=gemini-3.7-flash python evaluate.py
# The chatbot being tested is chosen separately with LLM_PROVIDER (src/config.py).
EVALUATION_PROVIDER: str = os.getenv("EVAL_PROVIDER", "claude").lower()

EVALUATION_LLM_MODEL: str = os.getenv("EVAL_CLAUDE_MODEL", "claude-haiku-5-5")   # stronger judge: EVAL_CLAUDE_MODEL=claude-sonnet-5-5
EVALUATION_GEMINI_MODEL: str = os.getenv("EVAL_GEMINI_MODEL", "gemini-3.5-flash-lite")
EVALUATION_LLM_MAX_NEW_TOKENS: int = 16000   # long answers -> many statements to judge
RAISE_EXCEPTIONS: bool = False               # a failed metric becomes NaN instead of stopping the run
EVALUATION_LLM_EFFORT: str = "low"                # "medium" if scores look erratic between runs

# A local judge must return RAGAS's structured JSON reliably:
# llama3.2 (3B) often fails at that; qwen2.5:7b is the realistic minimum on 16 GB.
EVALUATION_LOCAL_LLM_MODEL: str = "qwen2.5:7b"
EVALUATION_LOCAL_CONTEXT_WINDOW: int = 8000
EVALUATION_LOCAL_REQUEST_TIMEOUT: float = 600.0

# --- Embedding model RAGAS uses (answer_correctness similarity part) ---
# A larger embedding model (e.g. BAAI/bge-large-en-v1.5, ~1.3 GB) would also work;
# we reuse the chatbot's bge-small and its download cache: no extra disk space.
EVALUATION_EMBEDDING_MODEL_NAME: str = EMBEDDING_MODEL_NAME
EVALUATION_EMBEDDING_CACHE_PATH: Path = EMBEDDING_CACHE_PATH

# --- Paths for Evaluation ---
EVALUATION_ROOT_PATH: Path = Path(__file__).parent
EVALUATION_RESULTS_PATH: Path = EVALUATION_ROOT_PATH / "evaluation_results"

# --- Ragas Evaluation Metrics ---
# ContextPrecision() dropped after the held-out analysis showed cross-judge collapse (0.00 on 8/14 questions
# under Gemini, including perfect T8) while consuming ~110 extra judge calls per 14-question run.
EVALUATION_METRICS: list[Metric] = [
    Faithfulness(),
    AnswerCorrectness(),
    FactualCorrectness(mode="recall", name="factual_recall"),   # only: are the ground-truth facts in the answer?
    # ContextPrecision(),
    ContextRecall(),
]

# --- Sleep Timers for API Limits ---
SLEEP_PER_EVALUATION: int = 5
SLEEP_PER_QUESTION: int = 2


# 600 s per metric (long answers need several judge calls).
# Gemini free tier has stricter RPM and occasional 503 bursts: serialize workers and retry with backoff.
if EVALUATION_PROVIDER == "gemini":
    RAGAS_RUN_CONFIG: RunConfig = RunConfig(timeout=600, max_workers=1, max_retries=8, max_wait=60)
else:
    RAGAS_RUN_CONFIG: RunConfig = RunConfig(timeout=600, max_workers=4, max_retries=5)