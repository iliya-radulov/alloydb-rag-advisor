# Benchmark Report: Local Open-Weight Models vs. Cloud Reference on Scientific RAG (`v2`: `T1–T14`)

**Date:** 2026-12-05  
**Pipeline under test:** `2e4` + `BAAI/bge-reranker-v2-m3` (`BAAI/bge-small-en-v1.5`, Markdown section + title chunking `512/50`, hybrid BM25 + dense RRF `pool_k=20`, round-robin interleaved query decomposition up to 9 chunks).  
**Dataset:** 14 benchmark questions (`v2`; also used for retrieval tuning of `2e4` and reranker selection—so absolute retrieval scores are optimistic, while the relative comparison across generators on the same pipeline remains fair; a true held-out test requires fresh questions such as the Stage 3 advisor's 39-question benchmark).  
**Run count:** One run per model (no multi-run noise band; differences between Haiku and local models far exceed judge noise, whereas small gaps between local models such as `0.30` vs. `0.35` are not separated from single-run noise).  
**Independent Judge:** Google `gemini-3.5-flash-lite` (cross-family against all four generators; `0 NaN`s across all 56 model-question evaluations).

---

## 1. Models Tested

1. **`llama3.2:latest` (3B, Meta)** — local baseline via Ollama (`2.0 GB`).
2. **`thalhath/apertus:8b` (8B, EPFL / ETH Zürich / CSCS, Switzerland)** — Swiss open-weight model via Ollama.
3. **`hf.co/bartowski/EuroLLM-9B-Instruct-GGUF` (9B, EuroLLM consortium, EU)** — European Union open-weight model via Ollama.
4. **`claude-haiku-5-5` (Anthropic)** — cloud reference model.

---

## 2. Executive Summary Table (`v2 T1–T14`, Gemini Judge)

| Generator | Deployment | `avg_chunks` | `avg_chars` | `context_recall` *(retrieval)* | **`faithfulness`** | **`factual_recall`** | `answer_correctness` |
|---|---|---:|---:|---:|---:|---:|---:|
| **Llama 3.2 (3B)** | Local (Ollama) | `8.43` | `1013` | **`0.899`** | `0.922` | `0.346` | `0.537` |
| **Apertus 8B (CH)** | Local (Ollama) | `8.14` | `1907` | `0.857` | `0.791` | **`0.494`** *(best local)* | `0.519` |
| **EuroLLM 9B (EU)** | Local (Ollama) | `6.86` | `685` | `0.833` | `0.677` | `0.301` | `0.481` |
| **Claude Haiku** | Cloud API | `7.71` | `2145` | `0.881` | **`0.962`** | **`0.849`** | **`0.559`** |

---

## 3. Key Findings

### 3.1 Retrieval Was Strong Across All Four Models (with Model-Dependent Splitting)
Every model received strong evidence from `2e4 + bge-reranker-v2-m3`: `context_recall` ranged from **`0.833`** (`EuroLLM 9B`) to **`0.899`** (`Llama 3.2`). Even the 3B baseline received slightly higher `context_recall` than Claude Haiku (`0.899` vs. `0.881`). Because the active generator also writes the sub-questions in `DecomposingRetriever`, chunk counts varied across models (`6.86` for EuroLLM vs. `8.43` for Llama 3.2). Therefore, the downstream gap in `factual_recall` (`0.301–0.494` vs. `0.849`) and `faithfulness` (`0.677–0.922` vs. `0.962`) is **mostly a generator effect; the generator also affects retrieval through query splitting (`6.9–8.4` chunks per answer)**.

> **Important configuration caveat (`LOCAL_CONTEXT_WINDOW = 8000`):** In `src/config.py`, Ollama runs with `LOCAL_CONTEXT_WINDOW = 8000` and `num_predict = 4096`. Nine chunks of ~512 tokens plus the system prompt and generation budget sit close to 8,000 tokens; if Ollama silently truncated the beginning of any prompt, part of the low `factual_recall` would be a context-window setting rather than model capacity alone. For the desktop deployment, set `LOCAL_CONTEXT_WINDOW = 16384` and log prompt token counts explicitly.

### 3.2 Two Distinct Failure Modes Among 3B–9B Local Models
1. **Llama 3.2 (3B) — *Cautious but shallow*:**
   - Achieved the highest local `faithfulness` (**`0.922`**) by producing shorter, snippet-bound answers (`1013` chars).
   - However, it missed almost two-thirds of the required facts (`factual_recall = 0.346`), scoring `0.00` on `T4` and `T11`, and still accepted a false premise on `T13` (`factual_recall = 0.08`, claiming the frozen Stage 5 report assigned `Nd₂Fe₁₄B: metastable_above_band` when SISSO was not run for the frozen table).
2. **Apertus 8B (Switzerland) — *Best local completeness, moderate grounding*:**
   - Clear local winner on `factual_recall` (**`0.494`**, `+0.148` over Llama 3.2 and `+0.193` over EuroLLM 9B), writing full-length structured answers (`1907` chars) and performing strongly on single- and mechanics-heavy questions (`T3 = 0.86`, `T9 = 0.83`, `T2 = 0.69`, `T7 = 0.67`).
   - Abstained cleanly on `T14` (*"no specific mention of the accuracy... I don't know"*), **but** `faithfulness` averaged `0.791` due to conflating CALPHAD median values with SISSO verdicts on `T13` (`0.62`, calling `Al₁₆Fe₅Mn₅` both `metastable_above_band` and `borderline_within_band`) and drifting on `T6` (`0.40`).
3. **EuroLLM 9B (EU) — *Struggled on dense English scientific synthesis*:**
   - Produced the shortest answers (`685` chars) and lowest scores (`0.677` `faithfulness`, `0.301` `factual_recall`).
   - Showed classic small-model confabulation when facts were absent or dense: on **`T14`** (where no ML model was ever trained), it invented an accuracy of `0.58` (*"within 0.58 J/mol-atom at 1373 K"*, `faith = 0.40`); on **`T9`** (`faith = 0.00`), it fabricated `"13 label artefacts and 53 genuine merge failures"` (actual: `25` and `41`) and an imaginary `"paper-level permutation test"`.
   - **Live UI example ("ignoring retrieved evidence"):** In the Streamlit UI with all 9 retrieved chunks present, asking *"What is SISSO"* caused EuroLLM 9B to ignore the chunks, omit citations, and invent `"Sequential Iterative Selection of the most Relevant Subset of descriptors Operating On Top of SMILES"` from parametric memory (actual: *Sure Independence Screening and Sparsifying Operator*), just as it invented `"providing precomputed phase diagrams"` for CALPHAD above it. This may reflect both its multilingual European translation focus and its failure to stay bound to retrieved context.
4. **Claude Haiku (Cloud reference) — *High precision and clean abstention*:**
   - Reached **`0.962` `faithfulness`** and **`0.849` `factual_recall`** (1.7× Apertus 8B and 2.5× Llama 3.2), refuting false premises on `T13` (`faith = 0.91`) and abstaining cleanly on `T14` (`faith = 1.00`).

---

## 4. Per-Question `factual_recall` & `faithfulness` (Gemini Judge)

| Q | Category | Llama 3.2 `frec` / `faith` | Apertus 8B `frec` / `faith` | EuroLLM 9B `frec` / `faith` | Claude Haiku `frec` / `faith` |
|---|---|---|---|---|---|
| **T1** | A — Stage 1 | `0.50 / 1.00` | `0.55 / 1.00` | `0.58 / 1.00` | `1.00 / 1.00` |
| **T2** | A — Stage 2 XRD | `0.42 / 1.00` | `0.69 / 1.00` | `0.43 / 1.00` | `0.80 / 1.00` |
| **T3** | A — Stage 2 VSM | `0.72 / 0.88` | `0.86 / 0.90` | `0.93 / 1.00` | `1.00 / 0.94` |
| **T4** | A — Stage 3 RAG | `0.00 / 0.92` | `0.62 / 1.00` | `0.60 / 0.71` | `0.81 / 1.00` |
| **T5** | B — Cross-doc DB | `0.53 / 0.73` | `0.50 / 0.65` | `0.00 / 0.38` | `0.75 / 0.96` |
| **T6** | B — Cross-doc env | `0.37 / 0.90` | `0.37 / 0.40` | `0.44 / 1.00` | `0.75 / 0.92` |
| **T7** | B — Cross-doc S1/S2 | `0.33 / 1.00` | `0.67 / 0.89` | `0.30 / 0.60` | `0.75 / 1.00` |
| **T8** | C — Stage 5 proto | `0.62 / 0.85` | `0.29 / 0.81` | `0.37 / 1.00` | `1.00 / 0.94` |
| **T9** | C — Stage 4A | `0.50 / 0.89` | `0.83 / 0.65` | `0.00 / 0.00` | `0.92 / 0.82` |
| **T10** | C — Stage 4B | `0.23 / 1.00` | `0.42 / 0.97` | `0.00 / 0.43` | `1.00 / 1.00` |
| **T11** | D — 3-part compound | `0.00 / 0.94` | `0.27 / 0.76` | `0.11 / 0.75` | `0.89 / 1.00` |
| **T12** | D — 3-part compound | `0.22 / 1.00` | `0.45 / 0.71` | `0.33 / 0.70` | `0.90 / 0.97` |
| **T13** | E — False premise | `0.08 / 0.80` | `0.25 / 0.62` | `0.12 / 0.50` | `0.56 / 0.91` |
| **T14** | E — Abstention trap | `0.33 / 1.00` | `0.14 / 0.70` | `0.00 / 0.40` | `0.75 / 1.00` |
