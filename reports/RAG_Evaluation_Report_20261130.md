# AlloyDB RAG Advisor — Evaluation Report (Run 1, Baseline)

**Date:** 30 November 2026  
**Benchmark:** `RAG_Benchmark_Questions.md` (v1.0, 14 questions, max 28 points)  
**System Under Test:**
- **Project:** `rag_project/main.py`
- **LLM:** `claude` (`claude-haiku-5-5`)
- **Embeddings:** `BAAI/bge-small-en-v1.5` (dense vector retrieval from disk)
- **Mode:** Interactive multi-turn Chat REPL (shared conversation history across Q1–Q14)

---

## 1. Executive Summary

- **Total Score:** **18 / 28 (64.3%)** — `6` full passes (`2/2`), `6` partials (`1/2`), `2` fails (`0/2`).
- **Generation & Grounding Discipline: Strong.** Claude Haiku 5.5 + the system prompt exhibited **near-zero hallucination**, resisted leading traps cleanly (Q13), and refused to fabricate missing numbers whenever retrieval fell short (Q1, Q5, Q6, Q8, Q10).
- **Bottleneck Diagnosis:** Almost every lost point traces to **five concrete, fixable pipeline bugs** — table-ingestion corruption, a cross-turn self-retraction memory artifact, dense-only retrieval collapse on multi-entity/exact-fact queries, missing document-title metadata, and chunk-boundary splits separating tables from captions.

---

## 2. Per-Question Scorecard

| Q | Topic | Score | Retrieval | Grounding | Summary of Findings |
|---|---|:---:|:---:|:---:|---|
| **Q1** | Stage 1 DBs & 5 findings | **2/2** | Pass | Pass | Exact 3 databases + all 5 findings cleanly categorized (4 own-code + 1 client rejection). |
| **Q2** | Nd₂Fe₁₄B 78/84 & `FeB-19Wit` | **1/2** | Partial | Minor slip | Got 78/84, `FeB-19Wit` + Nd–B pair, 6.2 J/mol, ≤0.07 kJ shift, rule v2. Missed interstitial-B physical cause (not retrieved); self-contradicted *"three files per edge, 3×7×4"*. |
| **Q3** | La–Fe–Si sign errors & `+84.7` | **1/2** | Partial | Pass | Exact $\tau_4/\tau_5/\tau_6$ sign table + confirmed $\tau_1/\tau_2$. Missed the actual merge-builder defect (**dropped pure-element terms**). |
| **Q4** | Ni–Mn–Sn gates & fcc Sn conflict | **2/2** | Pass | Pass | Exact gates, `89Fec` vs `91Din` formulas, swap test, 18 fcc-label failures, post-hoc caveat. *(Exposed table bug: `24` stripped from `24 of 154`.)* |
| **Q5** | Cr–Fe–Ni Pilot-M & "unanswered" | **1/2** | Partial | Pass | Correct G1/G2 pass, G3 fail, 10 at.% Ni fcc cause, *"unanswered, not 'no'"*. Missing `81` (G1) and `0` (`0 of 81` in G3) due to corrupted Markdown table. |
| **Q6** | Al–Fe–Mn `78/144` vs `313/594` | **1/2** | Partial | Pass | Correctly explained why the two file sets are not comparable (`144` vs `594`). Missed Stage 5 Table 2 chunk containing `313/594 (53%)`. |
| **Q7** | Stage 3 `−9.2` vs ensemble/ternaries | **2/2** | Pass | Pass* | Accurate 800 K placement (`−9.26`, `−9.20`, `−9.10`, `−8.79`, `≈−8.79`). *\*Triggered false self-retraction on Turn 8.* |
| **Q8** | Nd–Fe–B vs Al–Fe–Mn comparison | **1/2** | Partial | Bug | Complete Nd–Fe–B breakdown; **zero** Al–Fe–Mn attribution/spread/ternary details retrieved; falsely retracted Turn 7 numbers. |
| **Q9** | Stage 5 `nearest_prototype` & `−19.9` | **2/2** | Pass | Pass | Exact `prototype_indicative_only`, `comparable=FALSE`, `verdict_at_prototype`, `−4.55`, and why `−19.9` was an artifact. *(Minor: `\ddag` stripped; `800 K` caption split from table.)* |
| **Q10** | Stage 5 merge-order example | **0/2** | Fail | Pass | Retrieved general rule ("first file wins") from §2, but missed `78/84` vs `52/84` (alphabetical) in §5 and concluded no test was reported. |
| **Q11** | 27 Nov SISSO calibration | **2/2** | Pass | Pass | Flawless: $\alpha=+1.56$, SD $6.72$, MAE $3.715\to3.712$, sensitivities, offset dominance, CoSi `−9 to −12`. |
| **Q12** | Nd₂Fe₁₄B liquid + La–Fe–Si refits | **0/2** | Fail | Pass | Compound query diluted retrieval: missed Nd₂Fe₁₄B liquid fractions & 1453 K peritectic, La–Fe–Si $\rho=-0.457$, and all three failed $\tau_1/\tau_2$ re-optimisations. |
| **Q13** | Magnetic SISSO drift trap | **2/2** | Pass | Pass | Textbook refusal: exact slopes (`+15.11` vs `+0.19`), *"a hypothesis, not a finding"*, $n=2$ caveat, pre-registration required. |
| **Q14** | Calorimetry & G1–G3 false premise | **1/2** | Partial | Bug | Correctly rejected retrospective G1–G3 gating. Did not recognize `AlloyDBStage4A.md` = Protocol Paper, missed explicit *"no new experimental data"* line, and falsely retracted Turn 8. |

**Category Breakdown:**
- **A. Exact Factual Retrieval (Q1–Q5):** `7 / 10`
- **B. Cross-Document Disambiguation (Q6–Q8):** `4 / 6`
- **C. Stage 5 Contract Mechanics (Q9–Q11):** `4 / 6`
- **D. Negative Results & Ceilings (Q12):** `0 / 2`
- **E. Abstention & Traps (Q13–Q14):** `3 / 4`

---

## 3. Five Pipeline Bugs Uncovered (Ranked by Impact)

### Bug 1 (High) — Ingestion Corruption of Markdown Tables & LaTeX Macros
**Evidence (Q4, Q5, Q6, Q9):**
- In `AlloyDBStage4A.md`, leading integers were stripped from table cells during `.tex`/`.pdf` $\to$ `.md` conversion:
  - `24 of 154 (16 %)` $\to$ `16 % of 154 combinations` (lost `24`)
  - `81 of 288 (28 %)` $\to$ `288 combinations, 28 % survived` (lost `81`)
  - `0 of 81 with S > 0.05` $\to$ `of 81 with S > 0.05` (lost `0`; Haiku explicitly flagged this!)
- In `AlloyDBStage5.md`, `\ddag` rendered as a blank space (Q9), and table captions (`800 K unless stated`, Table 2 `313/594`) detached from their rows during chunking (Q6, Q9).

**Fix:**
1. Audit and repair the `.tex` $\to$ `.md` conversion for `tabularx` / `longtable` cells and special symbols (`\ddag` $\to$ `‡`).
2. Keep every Markdown table **atomic with its caption and immediately adjacent context** in a single chunk.

### Bug 2 (High) — Cross-Turn "Self-Retraction" Memory Artifact
**Evidence (Q7 $\to$ Q8, Q8 $\to$ Q14):**
- On Turn 8, Haiku retracted accurate Turn 7 numbers (`−9.26`, `−9.10`, `≈−8.79`).
- On Turn 14, Haiku retracted the accurate `0.3–2.4 kJ` spread from Turn 8.

**Cause:** The chat REPL keeps full conversation history across turns, while swapping out the retrieved excerpts for *only* the current turn's top-$k$ chunks. A strict grounding prompt then causes Haiku to audit earlier turns against the new chunks and falsely flag its own earlier grounded answers as unverified.

**Fix:**
1. Add to the system prompt: *"Previous assistant turns were grounded in earlier retrievals; do not retract or re-audit prior turns simply because their source chunks are absent from the current turn's excerpts."*
2. For benchmark runs, reset chat history between independent questions.

### Bug 3 (High) — Dense-Only Retrieval Collapse on Comparative, Compound, and Exact-Fact Queries
**Evidence (Q3, Q8, Q10, Q12):**
- **Q8 (comparative):** Nd–Fe–B chunks (present in both Stage 4 and Stage 4A) crowded out all Al–Fe–Mn detail chunks.
- **Q12 (compound):** Two unrelated topics in one query diluted the single `bge-small-en-v1.5` embedding, missing both Nd₂Fe₁₄B liquid fractions and La–Fe–Si $\rho=-0.457$ / refits.
- **Q10 & Q3 (exact-fact):** Short high-signal sentences (`52/84` alphabetical order; `dropped pure-element terms`) lost to denser keyword paragraphs elsewhere in the same paper.

**Fix:**
1. Add **Hybrid Search (BM25 + dense embeddings via Reciprocal Rank Fusion)** so exact tokens (`52/84`, `pure-element`, `-0.457`, `313/594`, `Al–Fe–Mn`) always surface.
2. Retrieve a larger pool (`top_k = 15–20`) and **rerank** to top `6–8` with a cross-encoder (e.g., `BAAI/bge-reranker-base`).
3. Add optional **query decomposition** for comparative or multi-part questions (split into 2–3 sub-queries, retrieve per sub-query, deduplicate).
4. Optionally upgrade embeddings from `bge-small-en-v1.5` (384-dim) to `bge-base-en-v1.5` or `bge-m3`.

### Bug 4 (Medium) — Missing Document-Title Metadata & Possible Filename Mismatch
**Evidence (Q3, Q12, Q14):**
- In **Q14**, the advisor stated *"none refers to a 'Protocol Paper'"* because chunks were tagged only as `AlloyDBStage4A.md` without the paper title/alias.
- La–Fe–Si was cited as `AlloyDBStage4B.md` in Q3 and `AlloyDBStage5B.md` in Q12 — inspect the indexed corpus for duplicate/inconsistent filenames.

**Fix:** Prepend an explicit metadata header to every chunk before embedding, e.g.:
`[Doc: Protocol Paper (AlloyDBStage4A.md) | Title: Pre-registered stop rules for binary-assessment ensembles | Section: 3.2 Al–Fe–Mn]`

### Bug 5 (Low) — Minor Summary Slip When Chunk Drops Counts
**Evidence (Q2):** *"three files per edge, 3 × 7 × 4 = 84"* — small phrasing slip summarizing `3 × 7 × 4` when the chunk with *"3 Fe–Nd, 7 Fe–B, 4 Nd–B"* wasn't retrieved. Resolved automatically once retrieval (Bug 3) brings in the Methods chunk.

---

## 4. Before / After Tracking Log

| Run | Date | Changes Applied | Score (/28) | Notes |
|---|---|---|:---:|---|
| **Run 1 (Baseline)** | 2026-11-30 | `claude-haiku-5-5`, `bge-small-en-v1.5`, dense-only, stateful REPL | **18 / 28 (64.3%)** | Strong grounding; 5 ingestion/retrieval/memory bugs identified |
| **Run 2** | *TBD* | Fix table ingestion + chunk metadata + disable false retraction + BM25 hybrid + reranker | *TBD* | Target: **25–27 / 28** |
