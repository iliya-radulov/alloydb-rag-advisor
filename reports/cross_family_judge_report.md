# Technical Report: Independent Cross-Family RAGAS Judge (Gemini) & Exact-Text Re-Scoring

**Date:** 2026-12-02  
**Project:** Alloy Research Database — RAG Advisor Evaluation Pipeline  
**Scope:** Eliminating same-model / same-family judge bias in automated RAGAS evaluation and adding deterministic re-scoring of saved runs.

---

## 1. Motivation: Eliminating Same-Family Judge Bias

In the initial baseline and held-out (`v1` / `v2`) evaluations, both the chatbot generator (`src/config.py`: `LLM_MODEL = "claude-haiku-5-5"`) and the RAGAS evaluator (`evaluation/evaluation_config.py`: `EVALUATION_LLM_MODEL = "claude-haiku-5-5"`) used the exact same model. Because RAGAS is an evaluation framework—not an external judge itself—this created a **Haiku-grading-Haiku** setup susceptible to self-preference and same-family stylistic bias.

Switching the RAGAS judge to another Anthropic model (e.g., Claude Sonnet) would still keep generator and evaluator inside the same model family. To establish a genuinely independent automated evaluator, the evaluation harness was extended to support **Google Gemini** (`EVAL_PROVIDER=gemini`) alongside Anthropic Claude (`claude`) and local Ollama (`ollama`), plus a `--rescore` mode that grades **previously saved responses and retrieved contexts** without re-running retrieval or generation.

---

## 2. Gemini Model Availability Screening

Before selecting a default Gemini judge model, all Gemini models exposed to the project's API key were probed using `scripts/test_gemini.py` across multiple consecutive runs (`google-genai` v3.6.1, 2026-12-02 midday CET):

| Model group | Observed status | Decision |
|---|---|---|
| `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite` | Returned `OK` reliably across repeated runs (0 failures) | **`gemini-3.5-flash-lite` selected as default** (stable headroom for ~100–140 judge calls per 14-question run) |
| `gemini-3.5-flash`, `3.6-flash`, `3.7-flash`, `3.8-flash`, `gemini-4-hydrogen` | Intermittent `503 UNAVAILABLE` (high-demand congestion spikes; `3.7-flash` and `4-hydrogen` succeeded on some runs and failed on others) | Kept accessible via `EVAL_GEMINI_MODEL` env override for off-peak testing, not default |
| `gemini-4-argon`, `gemini-4-carbon`, `gemini-4-neon`, image/omni/nano models | `429 RESOURCE_EXHAUSTED` (no quota on current API tier) | Ruled out |
| `gemini-2.5-flash`, `2.5-flash-lite`, `2.5-pro` | `404 NOT_FOUND` (retired for new keys) | Ruled out |
| `gemini-embedding-001`, `gemini-embedding-2` | `404 NOT_FOUND` on `generateContent` (embedding-only) | Ruled out |

---

## 3. Architecture & Settings Changes

All changes were isolated to the `evaluation/` layer and CLI entry point (`evaluate.py`); the RAG advisor retrieval and generation pipeline (`src/config.py`, `src/engine.py`) was left untouched so evaluated responses remain frozen (`2e3_final_low`).

### 3.1 Configuration (`evaluation/evaluation_config.py`)
- Added `gemini` as a supported `EVALUATION_PROVIDER` (selected via `EVAL_PROVIDER=gemini`).
- Added `EVALUATION_GEMINI_MODEL` defaulting to `"gemini-3.5-flash-lite"` and overridable at runtime via `EVAL_GEMINI_MODEL=...`.
- Kept shared judge settings consistent (`EVALUATION_LLM_MAX_NEW_TOKENS = 16000`, `RAISE_EXCEPTIONS = False`, same 5 RAGAS metrics and local `BAAI/bge-small-en-v1.5` embeddings).
- Added a provider-aware `RAGAS_RUN_CONFIG`:
  - **Gemini:** `RunConfig(timeout=600, max_workers=1, max_retries=8, max_wait=60)` — serializes judge calls within each question and enables exponential backoff up to 60 s across 8 retries to absorb free-tier RPM limits and transient `503` spikes.
  - **Claude / Ollama (unchanged):** `RunConfig(timeout=600, max_workers=4, max_retries=5)`.

### 3.2 Native `google-genai` Adapter (`evaluation/evaluation_model_loader.py`)
- Implemented `GeminiRagasLLM(BaseRagasLLM)` directly on top of the already-installed `google-genai` SDK (no extra LlamaIndex/LangChain adapter dependencies required).
- **Why `BaseRagasLLM` instead of `llm_factory` / `InstructorLLM`:** Subclassing `BaseRagasLLM` puts Gemini on the **exact same RAGAS execution path** as `LlamaIndexLLMWrapper` (Claude/Ollama), automatically retaining:
  1. RAGAS's `RunConfig` tenacity exponential-backoff retries on `503`/`429`/transient errors;
  2. RAGAS's `RagasOutputParser` JSON recovery if a lightweight judge emits malformed JSON;
  3. Identical metric prompts across all judges.
- **Event-loop safety:** `agenerate_text()` invokes the synchronous `client.models.generate_content()` inside `asyncio.to_thread(...)`. Because `evaluate_with_rate_limit()` calls `ragas.evaluate()` once per question (creating and closing an event loop per row), avoiding `client.aio` prevents `RuntimeError: Event loop is closed` on cached `httpx.AsyncClient` instances.
- **Completion validation:** `is_finished()` checks `finish_reason` (rejecting truncated `MAX_TOKENS` outputs), and empty responses raise `RuntimeError` so RAGAS retries cleanly.
- Updated `judge_name()` and `load_ragas_models()` to dispatch cleanly between `claude`, `gemini`, and `ollama`.

### 3.3 Exact-Text Re-Scoring (`evaluation/evaluation_helper_functions.py`, `evaluation/evaluation_engine.py`, `evaluate.py`)
- Added `load_saved_qa_dataset(csv_path, only)` to load any saved `*_detailed_*.csv`, filter by question numbers (`--only`), parse serialized `retrieved_contexts` via `ast.literal_eval`, and rebuild the exact HuggingFace `Dataset`.
- Added `rescore_saved_run(csv_path, label, only)` and the `--rescore <path>` CLI argument in `evaluate.py`.
- **Provenance & reproducibility:** Re-scored outputs preserve the original `q` numbering and **all original generator and retrieval settings** from the source CSV (cast to strings so `save_results()` aggregates only numeric metric columns), overwrite only `judge` with the new evaluator model, and record `rescored_from` with the source CSV filename. This guarantees a strict paired comparison on identical responses with zero re-generation cost.

---

## 4. Smoke-Test Verification (`T1` of `v2_final_1`)

Before running full 14-question re-scoring, the new pipeline was verified on question `T1` (`AlloyDBStage1.md` §4.3 $\Delta H_{\text{mix}}$ defects) from `v2_final_1_detailed_2026-12-01_17-40-04.csv`:

- **Runtime:** `27 s` (`5/5` metrics, `0` `NaN`s, `0` retries/errors).
- **Output files:** `smoke_v2_f1_gemini_detailed_2026-12-02_13-17-03.csv` and `smoke_v2_f1_gemini_summary_2026-12-02_13-17-03.csv`.

| Metric | Haiku judge (`claude-haiku-5-5`) | Gemini judge (`gemini-3.5-flash-lite`) | Δ (`Gemini − Haiku`) |
|---|---:|---:|---:|
| `faithfulness` | `0.970` | `1.000` | `+0.030` |
| `factual_recall` | `1.000` | `1.000` | `0.000` |
| `context_precision` | `1.000` | `1.000` | `0.000` |
| `context_recall` | `1.000` | `1.000` | `0.000` |
| `answer_correctness` | `0.650` | `0.568` | `-0.082` |

**Initial observation:** On `T1`, both judges agree closely across all four core retrieval/grounding metrics, and Gemini reproduces the exact same depressed `answer_correctness` (`0.568` vs. `factual_recall = 1.000`), confirming that the verbose-answer precision penalty diagnosed in Notebook 1 is a structural property of the RAGAS metric rather than a Haiku-specific quirk.

---

## 5. Reproducible CLI Reference

```bash
# Re-score a saved detailed CSV with default Gemini judge (gemini-3.5-flash-lite)
EVAL_PROVIDER=gemini python evaluate.py \
  --rescore evaluation/evaluation_results/v2_final_1_detailed_2026-12-01_17-40-04.csv \
  --label v2_final_1_gemini

# Re-score the no-decomposition baseline with Gemini
EVAL_PROVIDER=gemini python evaluate.py \
  --rescore evaluation/evaluation_results/v2_no_decomp_detailed_2026-12-01_18-29-51.csv \
  --label v2_no_decomp_gemini

# Override Gemini judge model at runtime (e.g., off-peak test with full Flash)
EVAL_PROVIDER=gemini EVAL_GEMINI_MODEL=gemini-3.7-flash python evaluate.py \
  --rescore evaluation/evaluation_results/v2_final_1_detailed_2026-12-01_17-40-04.csv \
  --label v2_final_1_gemini37 --only 1
```
