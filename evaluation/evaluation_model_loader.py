import asyncio
import os

from dotenv import load_dotenv
from langchain_core.callbacks import Callbacks
from langchain_core.outputs import Generation, LLMResult
from langchain_core.prompt_values import PromptValue
from llama_index.core.llms import LLM
from ragas.embeddings import HuggingFaceEmbeddings
from ragas.llms.base import BaseRagasLLM, LlamaIndexLLMWrapper
from ragas.run_config import RunConfig

from evaluation.evaluation_config import (
    EVALUATION_EMBEDDING_CACHE_PATH,
    EVALUATION_EMBEDDING_MODEL_NAME,
    EVALUATION_GEMINI_MODEL,
    EVALUATION_LLM_EFFORT,
    EVALUATION_LLM_MAX_NEW_TOKENS,
    EVALUATION_LLM_MODEL,
    EVALUATION_LOCAL_CONTEXT_WINDOW,
    EVALUATION_LOCAL_LLM_MODEL,
    EVALUATION_LOCAL_REQUEST_TIMEOUT,
    EVALUATION_PROVIDER,
    RAGAS_RUN_CONFIG,
)

# Load environment variables from the .env file
load_dotenv()


class GeminiRagasLLM(BaseRagasLLM):
    """Minimal BaseRagasLLM adapter for the official google-genai SDK.

    Uses BaseRagasLLM (same execution path as LlamaIndexLLMWrapper) so Ragas applies
    its standard RunConfig retries (503/429 backoff) and JSON parse recovery.
    Calls the sync SDK via asyncio.to_thread so row-by-row evaluate() loops never
    hit a cached httpx AsyncClient bound to a closed event loop.
    """

    def __init__(
        self,
        model: str,
        api_key: str,
        max_output_tokens: int,
        run_config: RunConfig | None = None,
    ) -> None:
        super().__init__(run_config=run_config or RunConfig())
        from google import genai

        self.model = model
        self.max_output_tokens = max_output_tokens
        self.client = genai.Client(api_key=api_key)

    def _call(
        self,
        prompt: PromptValue,
        temperature: float,
        stop: list[str] | None,
    ) -> LLMResult:
        from google.genai import types

        config = types.GenerateContentConfig(
            max_output_tokens=self.max_output_tokens,
            temperature=temperature,
            stop_sequences=stop or None,
        )
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt.to_string(),
            config=config,
        )
        finish_reason = None
        if response.candidates:
            fr = response.candidates[0].finish_reason
            finish_reason = getattr(fr, "name", str(fr)) if fr is not None else None

        text = response.text or ""
        if not text.strip():
            raise RuntimeError(f"Empty Gemini response (finish_reason={finish_reason})")

        return LLMResult(
            generations=[[Generation(text=text, generation_info={"finish_reason": finish_reason})]]
        )

    def generate_text(
        self,
        prompt: PromptValue,
        n: int = 1,
        temperature: float = 0.01,
        stop: list[str] | None = None,
        callbacks: Callbacks = None,
    ) -> LLMResult:
        return self._call(prompt, temperature=temperature, stop=stop)

    async def agenerate_text(
        self,
        prompt: PromptValue,
        n: int = 1,
        temperature: float | None = 0.01,
        stop: list[str] | None = None,
        callbacks: Callbacks = None,
    ) -> LLMResult:
        temp = self.get_temperature(n) if temperature is None else temperature
        return await asyncio.to_thread(self._call, prompt, temp, stop)

    def is_finished(self, response: LLMResult) -> bool:
        for gen_list in response.generations:
            for gen in gen_list:
                info = gen.generation_info or {}
                fr = info.get("finish_reason")
                if fr is not None and not str(fr).upper().endswith("STOP"):
                    return False
        return True


def initialise_evaluation_llm() -> LLM:
    """The LlamaIndex judge LLM for 'claude' or 'ollama'."""

    if EVALUATION_PROVIDER == "ollama":
        from llama_index.llms.ollama import Ollama

        return Ollama(
            model=EVALUATION_LOCAL_LLM_MODEL,
            request_timeout=EVALUATION_LOCAL_REQUEST_TIMEOUT,
            context_window=EVALUATION_LOCAL_CONTEXT_WINDOW,
            additional_kwargs={"num_predict": EVALUATION_LLM_MAX_NEW_TOKENS},
        )

    if EVALUATION_PROVIDER != "claude":
        raise ValueError(
            f"Unknown EVALUATION_PROVIDER '{EVALUATION_PROVIDER}'. Use 'claude', 'gemini', or 'ollama'."
        )

    from llama_index.llms.anthropic import Anthropic

    api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not found. Make sure it's set in your .env file.")

    return Anthropic(
        api_key=api_key,
        model=EVALUATION_LLM_MODEL,
        max_tokens=EVALUATION_LLM_MAX_NEW_TOKENS,
        additional_kwargs={"output_config": {"effort": EVALUATION_LLM_EFFORT}},
    )


def judge_name() -> str:
    if EVALUATION_PROVIDER == "ollama":
        return EVALUATION_LOCAL_LLM_MODEL
    if EVALUATION_PROVIDER == "gemini":
        return EVALUATION_GEMINI_MODEL
    return EVALUATION_LLM_MODEL


def load_ragas_models() -> tuple[BaseRagasLLM, HuggingFaceEmbeddings]:
    """Loads the judge LLM and the embedding model required for Ragas evaluation."""
    print(f"--- 🧠 Loading Ragas judge ({EVALUATION_PROVIDER}: {judge_name()}) and embeddings ---")

    ragas_llm: BaseRagasLLM
    if EVALUATION_PROVIDER == "gemini":
        api_key: str | None = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found. Make sure it's set in your .env file.")
        ragas_llm = GeminiRagasLLM(
            model=EVALUATION_GEMINI_MODEL,
            api_key=api_key,
            max_output_tokens=EVALUATION_LLM_MAX_NEW_TOKENS,
            run_config=RAGAS_RUN_CONFIG,
        )
    else:
        # ragas sends a temperature with every request; current Claude models reject it
        ragas_llm = LlamaIndexLLMWrapper(llm=initialise_evaluation_llm(), bypass_temperature=True)

    ragas_embeddings = HuggingFaceEmbeddings(
        model=EVALUATION_EMBEDDING_MODEL_NAME,
        cache_folder=EVALUATION_EMBEDDING_CACHE_PATH.as_posix(),
    )
    return ragas_llm, ragas_embeddings
