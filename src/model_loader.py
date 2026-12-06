import os

from dotenv import load_dotenv
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.llms import LLM

from src.config import (
    EMBEDDING_CACHE_PATH,
    EMBEDDING_MODEL_NAME,
    LLM_EFFORT,
    LLM_MAX_NEW_TOKENS,
    LLM_MODEL,
    LLM_PROVIDER,
    LOCAL_CONTEXT_WINDOW,
    LOCAL_LLM_MODEL,
    LOCAL_REQUEST_TIMEOUT,
)

# Load environment variables from the .env file
load_dotenv()


def _initialise_claude() -> LLM:
    """Claude through the Anthropic API."""
    from llama_index.llms.anthropic import Anthropic

    api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not found. Make sure it's set in your .env file.",
        )

    return Anthropic(
        api_key=api_key,
        model=LLM_MODEL,
        # Claude's thinking counts towards this limit as well as its answer
        max_tokens=LLM_MAX_NEW_TOKENS,
        # How thoroughly Claude works on a request
        additional_kwargs={"output_config": {"effort": LLM_EFFORT}},
    )


def _initialise_ollama() -> LLM:
    """A local model served by the Ollama app (no API key, nothing leaves your computer)."""
    from llama_index.llms.ollama import Ollama

    return Ollama(
        model=LOCAL_LLM_MODEL,
        request_timeout=LOCAL_REQUEST_TIMEOUT,
        context_window=LOCAL_CONTEXT_WINDOW,
        additional_kwargs={"num_predict": LLM_MAX_NEW_TOKENS},
    )


def initialise_llm() -> LLM:
    """Returns the LLM chosen by LLM_PROVIDER in config.py (or the environment)."""
    if LLM_PROVIDER == "claude":
        return _initialise_claude()
    if LLM_PROVIDER == "ollama":
        return _initialise_ollama()
    raise ValueError(f"Unknown LLM_PROVIDER '{LLM_PROVIDER}'. Use 'claude' or 'ollama'.")


def get_embedding_model() -> BaseEmbedding:
    """Initialises and returns the HuggingFace embedding model (runs locally)."""
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding

    EMBEDDING_CACHE_PATH.mkdir(parents=True, exist_ok=True)
    return HuggingFaceEmbedding(
        model_name=EMBEDDING_MODEL_NAME,
        cache_folder=EMBEDDING_CACHE_PATH.as_posix(),
    )
