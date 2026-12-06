# Held-Out Evaluation Report — RAG Advisor (`v2`: `T1–T14`)

**Date:** 2026-12-01  
**Frozen configuration under test:** `2e3_final_low` (commit `426e40b` — markdown sections + titles, hybrid BM25 + dense, `cross-encoder/ms-marco-MiniLM-L-6-v2` reranker, `top_k = 6`, query decomposition ON with `keep_original` up to 9 chunks, Claude Haiku generator & judge, effort `low`).  
**Dataset:** Held-out benchmark `v2.0` (`T1–T14`), 14 non-overlapping questions spanning all 9 corpus documents (`AlloyDBStage1.md` through `AlloyDBStage5.md`, `Supplementary_S1.md`, `Supplementary_S2.md`).

**Runs analysed:**
- `v2_no_decomp` (`v2_no_decomp_detailed_2026-12-01_18-29-51.csv`) — `2d` baseline without query decomposition
- `v2_final_1` (`v2_final_1_detailed_2026-12-01_17-40-04.csv`) — frozen `2e3_final_low`, run 1
- `v2_final_2` (`v2_final_2_detailed_2026-12-01_18-10-50.csv`) — frozen `2e3_final_low`, identical repeat (run 2)

---

## 1. Executive Summary

| Run | `faithfulness` | `answer_correctness` | `factual_recall` | `context_precision` | `context_recall` |
|---|---:|---:|---:|---:|---:|
| `v2_no_decomp` (2d baseline) | **0.961** | 0.574 | 0.719 | 0.574 | 0.621 |
| `v2_final_1` (`2e3_final_low`) | 0.939 | **0.586** | 0.721 | **0.661** | 0.642 |
| `v2_final_2` (`2e3_final_low` repeat) | 0.940 | 0.580 | **0.749** | 0.606 | **0.707** |
| **`v2_final` mean (2 runs)** | **0.940** | **0.583** | **0.735** | **0.633** | **0.674** |
| **Net Δ (`v2_final` mean − `v2_no_decomp`)** | `-0.021` | `+0.009` | `+0.016` | `+0.059` | `+0.053` |

### Key Takeaways
1. **Faithfulness generalized cleanly out-of-sample (`0.94–0.96`)** across all 9 documents, including Stage 2 and Stage 3 (barely tested in `v1`). When required sections were not retrieved (`T10` §2.4, `T14` Stage 4B §5), the advisor **abstained honestly** rather than hallucinating.
2. **Query decomposition (`2e3_final_low`) passed the out-of-sample stress test:** On both unseen 3-part compound questions (`T11`, `T12`), `context_recall` doubled (`0.33 → 0.67` in both runs) and `factual_recall` rose by **`+0.17`** (`T11`) and **`+0.22`** (`T12`, above the measured `0.19` noise band). Meanwhile, **zero single-topic questions (`T1–T4`) were over-split** (`6` chunks in both runs).
3. **Why overall recall is lower on `v2` (`0.72–0.75`) than on `v1` (`0.83`):** `v2` is harder by design—7 of 14 questions require synthesizing evidence across 2–3 separate documents (`T5–T7`, `T11–T14`), compared to mostly single-document questions in `v1`.
4. **Two concrete engineering findings emerged:**
   - **Non-deterministic splitting** caused large run-to-run swings on multi-doc questions (`T5` jumped `+0.50` in `context_recall` when split in run 2 only).
   - **The `keep_original` 3-slot tail pinch** (previously spotted on `v1` Q12) reappeared on two-document trap questions (`T13`, `T14`), where ranks 1–6 went to the first document and left only 2–3 slots for the second document.

---

## 2. Empirical Run-to-Run Noise on `v2` (`v2_final_2` − `v2_final_1`)

This pair provides the **first measured empirical noise band for `factual_recall`**:

| Metric | Mean `\|Δ\|` per Q | Max `\|Δ\|` per Q | Mean Δ (`run2 − run1`) | Notes |
|---|---:|---:|---:|---|
| `faithfulness` | `0.039` | `0.106` | `0.000` | Matches `v1` (`0.035` / `0.112`) almost identically. |
| `answer_correctness` | `0.063` | `0.124` | `-0.005` | Tighter max swing than `v1` (`0.34`), still compressed. |
| **`factual_recall`** | **`0.081`** | **`0.190`** | **`+0.027`** | Confirms the `~0.20` per-question estimate from Notebook 1. |
| `context_precision` | `0.189` | `1.000` | `-0.055` | Inflated by binary `1.00 → 0.00` judge flip on `T9` and `0.00 → 0.50` on `T11`. |
| `context_recall` | `0.065` | `0.500` | `+0.065` | Driven by `T5` splitting in run 2 only (`6 → 9` chunks, `0.25 → 0.75`). |

### Non-Deterministic Splitting Across Identical Runs
| Question | `v2_no_decomp` chunks | `v2_final_1` chunks | `v2_final_2` chunks | Impact of split difference |
|---|---:|---:|---:|---|
| **T5** (Stage 1+2+3 schema) | 6 | **6** (unsplit) | **9** (split) | `ctx_rec`: `0.25 → 0.75` (`+0.50`); `factual_recall`: `0.69 → 0.83` (`+0.14`) |
| **T8** (Stage 5 prototype rules) | 6 | **8** (split) | **6** (unsplit) | `factual_recall = 1.00` and `ctx_rec = 1.00` in both |
| **T9** (Stage 4A Al–Fe–Mn) | 6 | **9** | **8** | `ctx_prec` flipped `1.00 → 0.00`; `factual_recall`: `0.81 → 0.90` |

> [!TIP]
> Check whether the decomposition LLM call uses `temperature = 0` and a deterministic prompt—eliminating split-decision randomness on borderline multi-doc questions like `T5` would immediately cut variance and lift recall.

---

## 3. Full Per-Question Breakdown (`T1–T14`)

### 3.1 `factual_recall`, `context_recall`, `faithfulness`, and chunk counts

| Q | Cat. | `chunks` (`no` / `f1` / `f2`) | `factual_recall` (`no` → `f1` / `f2`) | `Δ fact_rec` (avg vs `no`) | `context_recall` (`no` → `f1` / `f2`) | `Δ ctx_rec` (avg vs `no`) | `faithfulness` (`no` / `f1` / `f2`) |
|---|---|---|---|---:|---|---:|---|
| **T1** | A (Stage 1) | `6 / 6 / 6` | `1.00` → `1.00 / 0.94` | `-0.03` | `1.00` → `1.00 / 1.00` | `0.00` | `1.00 / 0.97 / 0.97` |
| **T2** | A (Stage 2 XRD) | `6 / 6 / 6` | `0.93` → `0.94 / 0.94` | `+0.01` | `1.00` → `1.00 / 1.00` | `0.00` | `1.00 / 1.00 / 1.00` |
| **T3** | A (Stage 2 VSM) | `6 / 6 / 6` | `1.00` → `1.00 / 1.00` | `0.00` | `1.00` → `1.00 / 1.00` | `0.00` | `0.98 / 0.98 / 1.00` |
| **T4** | A (Stage 3 RAG) | `6 / 6 / 6` | `0.67` → `0.72 / 0.62` | `0.00` | `0.67` → `0.33 / 0.70` | `-0.15` | `1.00 / 0.97 / 0.89` |
| **T5** | B (Stage 1+2+3 DB) | `6 / 6 / 9` | `0.74` → `0.69 / 0.83` | `+0.02` | `0.25` → `0.25 / 0.75` | `+0.25` | `0.87 / 0.86 / 0.86` |
| **T6** | B (Stage 4+4A env) | `6 / 6 / 6` | `0.85` → `0.77 / 0.83` | `-0.05` | `0.67` → `0.67 / 0.67` | `0.00` | `1.00 / 0.95 / 1.00` |
| **T7** | B (Stage 4+S1+S2) | `6 / 8 / 8` | `0.60` → `0.73 / 0.60` | `+0.07` | `0.33` → `0.33 / 0.33` | `0.00` | `1.00 / 1.00 / 0.93` |
| **T8** | C (Stage 5 proto) | `6 / 8 / 6` | `1.00` → `1.00 / 1.00` | `0.00` | `1.00` → `1.00 / 1.00` | `0.00` | `0.97 / 0.96 / 0.96` |
| **T9** | C (Stage 4A AlFeMn) | `6 / 9 / 8` | `0.84` → `0.81 / 0.90` | `+0.02` | `0.67` → `0.67 / 0.67` | `0.00` | `0.96 / 0.92 / 1.00` |
| **T10** | C (Stage 4B τ₃–τ₆) | `6 / 6 / 6` | `0.43` → `0.18 / 0.37` | `-0.15` | `0.50` → `0.50 / 0.50` | `0.00` | `0.96 / 0.95 / 0.94` |
| **T11** | **D (3-part compound)** | **`6 / 9 / 9`** | `0.55` → **`0.67 / 0.77`** | **`+0.17`** | `0.33` → **`0.67 / 0.67`** | **`+0.33`** | `0.91 / 0.95 / 0.95` |
| **T12** | **D (3-part compound)** | **`6 / 9 / 9`** | `0.50` → **`0.71 / 0.73`** | **`+0.22`** | `0.33` → **`0.67 / 0.67`** | **`+0.33`** | `0.98 / 1.00 / 0.97` |
| **T13** | E (False premise) | `6 / 9 / 9` | `0.41` → `0.44 / 0.35` | `-0.01` | `0.44` → `0.40 / 0.44` | `-0.02` | `0.81 / 0.88 / 0.80` |
| **T14** | E (Abstention trap) | `6 / 9 / 9` | `0.55` → `0.44 / 0.60` | `-0.03` | `0.50` → `0.50 / 0.50` | `0.00` | `1.00 / 0.77 / 0.88` |

### 3.2 `answer_correctness` and `context_precision`

| Q | `answer_correctness` (`no` / `f1` / `f2`) | `context_precision` (`no` / `f1` / `f2`) |
|---|---|---|
| **T1** | `0.71 / 0.65 / 0.74` | `1.00 / 1.00 / 1.00` |
| **T2** | `0.58 / 0.64 / 0.63` | `1.00 / 1.00 / 1.00` |
| **T3** | `0.69 / 0.71 / 0.67` | `1.00 / 1.00 / 1.00` |
| **T4** | `0.57 / 0.58 / 0.60` | `0.70 / 0.70 / 0.70` |
| **T5** | `0.52 / 0.62 / 0.51` | `1.00 / 1.00 / 1.00` |
| **T6** | `0.75 / 0.71 / 0.72` | `0.75 / 0.75 / 0.75` |
| **T7** | `0.62 / 0.62 / 0.51` | `0.17 / 0.67 / 0.17` |
| **T8** | `0.66 / 0.64 / 0.61` | `0.33 / 1.00 / 1.00` |
| **T9** | `0.76 / 0.68 / 0.74` | `0.00 / 1.00 / 0.00` |
| **T10** | `0.39 / 0.28 / 0.38` | `0.33 / 0.33 / 0.42` |
| **T11** | `0.44 / 0.59 / 0.53` | `0.00 / 0.00 / 0.50` |
| **T12** | `0.40 / 0.56 / 0.47` | `0.17 / 0.21 / 0.00` |
| **T13** | `0.46 / 0.49 / 0.47` | `0.59 / 0.59 / 0.95` |
| **T14** | `0.49 / 0.42 / 0.55` | `1.00 / 0.00 / 0.00` |

---

## 4. Deep-Dive Diagnostics

### 4.1 Where Query Decomposition Clearly Won (`T11` and `T12`)
- **`T11` (Stage 2 SEM + Stage 2 DB migration + Stage 3 `FE17ND2`):**
  - `v2_no_decomp` returned **6/6 chunks from Stage 2 SEM only**, completely missing the database migration and the Stage 3 web advisor (`ctx_rec = 0.33`, `factual_recall = 0.55`).
  - `v2_final` split the question (`9` chunks), appending `AlloyDBStage2.md | Cross-Cutting Systems / Infrastructure` (#7, #9) and `AlloyDBStage3.md | CALPHAD Module / Web advisor` (#8), lifting `context_recall` to **`0.67`** in both runs and `factual_recall` to **`0.67 / 0.77` (`+0.17` avg)**.
- **`T12` (Stage 3 Russian gap + Stage 3 `GHSERB/GHSERBB` + Stage 4B EDX beam size):**
  - `v2_no_decomp` returned **6/6 chunks from Stage 3 only**, completely missing Stage 4B (`ctx_rec = 0.33`, `factual_recall = 0.50`).
  - `v2_final` split the question (`9` chunks), adding `AlloyDBStage4B.md | 3.1 Microstructure data` (#8) and lifting `context_recall` to **`0.67`** in both runs and `factual_recall` to **`0.71 / 0.73` (`+0.22` avg, exceeding the `0.19` noise band)**.

### 4.2 Root Cause of the Three Weak Questions (`T10`, `T13`, `T14`)
Inspecting retrieved chunks and responses in `v2_final_1` shows **zero hallucinations**—all three misses are clean retrieval gaps:

1. **`T10` (`factual_recall = 0.18 / 0.37`, `ctx_rec = 0.50`) — Missed split on a 2-part within-document question:**
   - Asked two distinct Stage 4B topics (§2.4 why `τ₃–τ₆` could not be reconstructed + §2.5 `B2/D0₃` ordering), but did **not** trigger decomposition (`chunks = 6` in both runs).
   - Top 6 chunks were §2.3, Abstract, §2.5 (×2), §2.1, §4 — missing **§2.4** entirely. The advisor honestly replied: *"Sections 2.4 and 5 are not included in the excerpts, so I can't say what the obstacle was"* (`faithfulness = 0.95`).
2. **`T13` (`factual_recall = 0.44 / 0.35`, `ctx_rec = 0.40 / 0.44`) — `keep_original` 3-slot tail pinch:**
   - **Part 1 nailed:** Correctly refuted the closed-circuit hysteresisgraph premise, quoting Stage 2 verbatim (*"no stored quantity has yet been compared with an independent measurement of the same specimen... provisional"*).
   - **Part 2 pinched:** `keep_original` gave ranks 1–6 to Stage 2, leaving only 3 tail slots (#7–#9) for Stage 5—which landed on `Reproducibility` (×2) and `Locked decisions` instead of `Results from the frozen runs` (where the absent frozen SISSO overlay and non-frozen 23 Nov `Nd₂Fe₁₄B` run are stated).
3. **`T14` (`factual_recall = 0.44 / 0.60`, `ctx_rec = 0.50`) — `keep_original` 3-slot tail pinch:**
   - **Part 1 nailed:** Correctly stated no ML property-prediction model has been trained yet (*"left to later work"*, *"a dataset large enough to train a model has not yet been collected"*).
   - **Part 2 pinched:** Ranks 1–6 went to Stage 2/3; decomposition added only 2 Stage 4B chunks (#7 §2.5, #8 §2.1), missing **§5 Discussion** (where Feng et al.'s 23 Nov automatic acknowledgement is recorded). The advisor honestly abstained on Part 2.
   - *(Note: `T14` `context_precision` dropped from `1.00` in `v2_no_decomp` to `0.00` in both `v2_final` runs despite identical ranks 1–6, showing again how brittle RAGAS `context_precision` is on abstention questions.)*

---

## 5. Blueprint for `02_heldout_test_evaluation.ipynb`

Suggested 5-section layout mirroring Notebook 1's clean design:
1. **Load & Overview (`v2_no_decomp`, `v2_final_1`, `v2_final_2`)** — summary table, clean grouped bar chart (or dot plot), and explicit comparison against `v1` (`2e3_final_low`) explaining the harder multi-doc mix.
2. **Run-to-Run Noise on `v2` (`v2_final_1` vs. `v2_final_2`)** — report the first empirical `factual_recall` noise band (`0.081` mean `|Δ|`, `0.190` max `|Δ|`) and highlight splitter nondeterminism (`T5`: `6 → 9` chunks, `+0.50` `context_recall`).
3. **Out-of-Sample A/B of Query Decomposition (`v2_no_decomp` vs. `v2_final` mean)** — group results by category (`A` single-topic, `B` cross-doc, `C` mechanics, `D` 3-part compound, `E` traps) plus a slopegraph showing `T11`/`T12` jumping cleanly while `T1–T4` stay untouched.
4. **Error Diagnostics (`T10`, `T13`, `T14`) & Same-Text Manual Grading** — inspect retrieved chunks/responses and compare manual `0/1/2` scores graded on `v2_final_1`'s exact texts against RAGAS `factual_recall` and `faithfulness`.
5. **Ship vs. Iterate (`2e4`) Decision Table** — evaluate whether `2e3_final_low` ships as-is or gets one targeted `2e4` polish:
   - Make query decomposition deterministic (`temperature = 0` / tighter prompt so `T5` & `T10` split consistently).
   - Relax `keep_original`'s 6-of-9 monopoly on split queries (e.g., top 3–4 original + top 2 per sub-query, or score-sorted interleaving) so multi-doc questions like `v1 Q12`, `v2 T13`, and `v2 T14` aren't starved to 2–3 tail slots.
