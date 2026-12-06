# Evaluation results: which runs count

All numbers come from the `*_summary_*.csv` files in `evaluation/evaluation_results/`. Each run has a `*_summary_*` file (the averages) and a `*_detailed_*` file (one row per question: answer, retrieved chunks, scores).

## How to read this

- **Question sets.** `v1` = `RAG_Benchmark_Questions.md` (Q1-Q14), used while the system was developed. `v2` = `RAG_Benchmark_Questions_v2.md` (T1-T14), written for the held-out test after the configuration was frozen (commit `426e40b`). It was held-out only for the frozen `2e3` runs (`v2_final_*`, `v2_no_decomp`); the later `v2_2e4_*` runs used the same questions that had also guided the retrieval tuning and the reranker choice, so their retrieval scores are optimistic.
- **The judge changes between runs.** Scores are only comparable between runs with the **same judge**. Early runs used Claude Haiku as judge, the same model that wrote the answers (it grades its own work). Later runs use Gemini (`gemini-3.5-flash-lite`) or Claude Sonnet (`claude-sonnet-5-5`).
- **Re-grades.** Rows marked "Same answers as ..." are saved answers graded again by another judge (`evaluate.py --rescore`). The answers are identical (checked row by row); only the scores differ.
- **Small sample.** Every run is one pass over 14 questions. Differences of a few hundredths are within noise. No confidence intervals were computed.
- **Averages skip empty scores.** If the judge returned nothing for a question, that question is left out of the mean. The "Scored" column shows how many questions have scores.
- **Status labels** are based on the commit messages, the settings stored in each file and the empty-score counts. The owner should confirm them.

## Which runs to quote

| Purpose | Runs |
|---|---|
| Held-out result of the frozen setup (self-graded by Haiku) | `v2_final_1`, `v2_final_2` (ablation without decomposition: `v2_no_decomp`) |
| The same held-out answers graded by independent judges | `v2_final_1_gemini`, `v2_final_2_gemini`, `v2_final_1_sonnet` |
| Current default setup (bge-reranker-v2-m3), cloud generator | `v2_2e4_bge_m3_gemini` (Gemini judge), `v2_2e4_bge_m3_sonnet` (Sonnet judge) |
| Local versus cloud, **same judge (Gemini) on both sides** | `v2_2e4_bge_m3_gemini` against `v2_2e4_llama32_gemini`, `v2_2e4_apertus8b_gemini`, `v2_2e4_eurollm9b_gemini` |
| Reranker ablation (Gemini judge) | `v2_2e4_bge_m3_gemini`, `v2_2e4_bge_base_gemini`, `v2_2e4_no_rerank_gemini` |

Do not quote: the smoke tests (1 question), `v2_2e4_minilm_gemini` (incomplete), `v2_2e4_minilm_q11_14_gemini` (4 questions), `v2_2e4_apertus8b_sonnet` and `v2_2e4_eurollm9b_sonnet` (the judge returned no scores), and the development runs as final numbers.

## All runs (oldest first)

| Run (file prefix) | Date | Questions | Generator | Reranker | Judge | Scored | Faithfulness | Answer correctness | Factual recall | Context recall | Status and notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `baseline` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 1/1 | 0.62 | 0.55 | – | 1.00 | **Development**. 1 question only (Q1). |
| `2d_baseline` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.81 | 0.56 | – | 0.79 | **Development**.  |
| `2d_with_metadata` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.95 | 0.57 | – | 0.87 | **Development**. Adds document titles/metadata. |
| `2d_repeat` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.95 | 0.59 | – | 0.83 | **Development**. Repeat of the previous setup. |
| `2d_factual` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.94 | 0.55 | 0.80 | 0.77 | **Development**. First run with the factual-recall metric. |
| `2e_test` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 2/2 | 0.91 | 0.53 | 0.55 | 0.55 | **Development**. 2 questions only (Q8, Q12): test of query decomposition. |
| `2e_decomp` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.95 | 0.56 | 0.80 | 0.80 | **Development**. Query decomposition. |
| `2f_effort` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.93 | 0.58 | 0.84 | 0.79 | **Development**. Reasoning-effort test. |
| `2e2_keep_original` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.94 | 0.61 | 0.84 | 0.85 | **Development**. Decomposition + original question kept. |
| `2e3_final_low` | 2026-12-01 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.96 | 0.56 | 0.83 | 0.83 | **Development**. Configuration frozen for the held-out test (commit 426e40b). |
| `v2_final_1` | 2026-12-01 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.94 | 0.59 | 0.72 | 0.64 | **Held-out (final, frozen config)**. First held-out run. Generator and judge are the same model (Haiku): self-grading. |
| `v2_final_2` | 2026-12-01 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.94 | 0.58 | 0.75 | 0.71 | **Held-out (final, frozen config)**. Second held-out run. Self-graded (Haiku). |
| `v2_no_decomp` | 2026-12-01 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | claude-haiku-5-5 | 14/14 | 0.96 | 0.57 | 0.72 | 0.62 | **Held-out (ablation)**. Same, without query decomposition. Self-graded (Haiku). |
| `smoke_v2_f1_gemini` | 2026-12-02 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | gemini-3.5-flash-lite | 1/1 | 1.00 | 0.57 | 1.00 | 1.00 | **Smoke test**. 1 question only. Do not quote. |
| `v2_final_1_gemini` | 2026-12-02 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | gemini-3.5-flash-lite | 14/14 | 0.98 | 0.55 | 0.69 | 0.68 | **Held-out (re-graded)**. Same answers as v2_final_1, graded by Gemini. |
| `v2_no_decomp_gemini` | 2026-12-02 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | gemini-3.5-flash-lite | 14/14 | 0.98 | 0.52 | 0.61 | 0.66 | **Held-out (re-graded)**. Same answers as v2_no_decomp, graded by Gemini. |
| `v2_final_2_gemini` | 2026-12-03 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | gemini-3.5-flash-lite | 14/14 | 0.93 | 0.54 | 0.69 | 0.70 | **Held-out (re-graded)**. Same answers as v2_final_2, graded by Gemini. |
| `v1_2e4_gemini` | 2026-12-03 | v1 | claude-haiku-5-5 | ms-marco-MiniLM | gemini-3.5-flash-lite | 14/14 | 0.94 | 0.49 | 0.78 | 0.87 | **Development**. Question set v1 with the 2e4 setup; Q9 faithfulness is empty (mean over 13). |
| `v2_2e4_minilm_gemini` | 2026-12-03 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | gemini-3.5-flash-lite | 11/14 | 0.98 | 0.58 | 0.79 | 0.80 | **Incomplete**. Q12-Q14 have no scores, and Q11 has no factual_recall or context_recall; faithfulness and answer_correctness are scored on 11 of 14 questions, factual_recall and context_recall on 10 of 14. Repeated for Q11-Q14 in the next row. |
| `smoke_sonnet` | 2026-12-03 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | claude-sonnet-5-5 | 1/1 | 0.97 | 0.69 | 1.00 | 1.00 | **Smoke test**. 1 question only. Do not quote. |
| `v2_2e4_bge_m3_sonnet` | 2026-12-03 | v2 | claude-haiku-5-5 | bge-reranker-v2-m3 | claude-sonnet-5-5 | 14/14 | 0.98 | 0.67 | 0.82 | 0.82 | **Final (current default setup)**. Cloud generator, Sonnet judge. |
| `v2_final_1_sonnet` | 2026-12-03 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | claude-sonnet-5-5 | 14/14 | 0.96 | 0.60 | 0.69 | 0.65 | **Held-out (re-graded)**. Same answers as v2_final_1, graded by Sonnet. |
| `v2_2e4_minilm_q11_14_gemini` | 2026-12-04 | v2 | claude-haiku-5-5 | ms-marco-MiniLM | gemini-3.5-flash-lite | 4/4 | 0.99 | 0.43 | 0.55 | 0.71 | **Partial**. Only Q11-Q14 (repeat of the unscored questions). Do not compare with full runs. |
| `v2_2e4_bge_m3_gemini` | 2026-12-04 | v2 | claude-haiku-5-5 | bge-reranker-v2-m3 | gemini-3.5-flash-lite | 14/14 | 0.96 | 0.56 | 0.85 | 0.88 | **Final (current default setup)**. Same answers as v2_2e4_bge_m3_sonnet, graded by Gemini. Cloud side of the local-vs-cloud comparison. |
| `v2_2e4_no_rerank_gemini` | 2026-12-04 | v2 | claude-haiku-5-5 | none | gemini-3.5-flash-lite | 14/14 | 0.96 | 0.52 | 0.70 | 0.73 | **Ablation**. No reranker. |
| `v2_2e4_bge_base_gemini` | 2026-12-04 | v2 | claude-haiku-5-5 | bge-reranker-base | gemini-3.5-flash-lite | 14/14 | 0.99 | 0.54 | 0.79 | 0.88 | **Ablation**. Smaller reranker (bge-reranker-base). |
| `v2_2e4_llama32_sonnet` | 2026-12-04 | v2 | llama3.2:latest | bge-reranker-v2-m3 | claude-sonnet-5-5 | 14/14 | 0.83 | 0.64 | 0.44 | 0.85 | **Local model**. Local generator, Sonnet judge. |
| `v2_2e4_apertus8b_sonnet` | 2026-12-04 | v2 | apertus:8b | bge-reranker-v2-m3 | claude-sonnet-5-5 | 5/14 | 0.82 | 0.67 | 0.69 | 0.80 | **Failed / unusable**. The judge returned no scores for Q6-Q14; the numbers cover 5 questions only. |
| `v2_2e4_eurollm9b_sonnet` | 2026-12-04 | v2 | EuroLLM-9B-Instruct | bge-reranker-v2-m3 | claude-sonnet-5-5 | 0/14 | – | – | – | – | **Failed**. No scores at all (all 14 empty). Use the Gemini re-grade. |
| `v2_2e4_llama32_gemini` | 2026-12-05 | v2 | llama3.2:latest | bge-reranker-v2-m3 | gemini-3.5-flash-lite | 14/14 | 0.92 | 0.54 | 0.35 | 0.90 | **Local model**. Same answers as v2_2e4_llama32_sonnet, graded by Gemini. |
| `v2_2e4_apertus8b_gemini` | 2026-12-05 | v2 | apertus:8b | bge-reranker-v2-m3 | gemini-3.5-flash-lite | 14/14 | 0.79 | 0.52 | 0.49 | 0.86 | **Local model**. Same answers as v2_2e4_apertus8b_sonnet, graded by Gemini. |
| `v2_2e4_eurollm9b_gemini` | 2026-12-05 | v2 | EuroLLM-9B-Instruct | bge-reranker-v2-m3 | gemini-3.5-flash-lite | 14/14 | 0.68 | 0.48 | 0.30 | 0.83 | **Local model**. Same answers as v2_2e4_eurollm9b_sonnet, graded by Gemini (the Sonnet judge returned no scores). |

All runs use the embedding model `BAAI/bge-small-en-v1.5`, chunk size 512, overlap 50, Markdown-section splitting, document titles, hybrid search (dense + BM25) and 6 final chunks (up to 9 when query decomposition splits the question). The Claude generator is `claude-haiku-5-5`. "–" means the metric was not part of that run.
