# AlloyDB RAG Advisor — Benchmark Runs, 30 November 2026

## System and corpus

The advisor went from 18/28 (Run 1) to 24/28 (Run 2d, strict scoring) on a fixed 14-question benchmark; all changes are switches in `src/config.py`.

**Application.** `rag_project/`, LlamaIndex with a `CondensePlusContextChatEngine`. LLM: Claude Haiku (`claude-haiku-5-5`, effort `low`, max 4096 tokens) via the Anthropic API; Ollama (`llama3.2`) available through `LLM_PROVIDER=ollama`. Embeddings run locally: `BAAI/bge-small-en-v1.5` (512-token input, 384 dimensions), chosen over the course default `all-MiniLM-L6-v2`, which reads only 256 tokens. Vector store persisted in `local_storage/`, rebuilt automatically when documents or chunk settings change (fingerprint in `index_settings.json`).

**Corpus.** Nine Markdown files in `data/`, converted from the LaTeX sources in `sources/` with `scripts/convert_papers.py` (pandoc to GitHub Markdown, then `scripts/clean_md.py`):

| File | Title used as chunk metadata |
| --- | --- |
| AlloyDBStage1.md | AlloyDB Stage 1 paper (database, cross-referencing MP/OQMD/Alexandria) |
| AlloyDBStage2.md | AlloyDB Stage 2 paper (characterisation import: XRD, VSM, SEM) |
| AlloyDBStage3.md | AlloyDB Stage 3 paper (CALPHAD threshold, single-assessment Nd2Fe14B value) |
| AlloyDBStage4.md | Nd2Fe14B binary-ensemble paper (Stage 4) |
| AlloyDBStage4A.md | Protocol Paper v1.1 (pre-registered gates G1-G3) |
| AlloyDBStage4B.md | La-Fe-Si reconstruction paper (Feng et al. 2023 assessment) |
| AlloyDBStage5.md | Stage 5 Technical Note v1.1 (CALPHAD band vs SISSO overlay) |
| Supplementary\_S1.md | Supplementary S1 to the Nd2Fe14B ensemble paper |
| Supplementary\_S2.md | Supplementary S2 to the Nd2Fe14B ensemble paper |

**Conversion problems found and fixed today.** Each one silently removed facts that the benchmark asks for:

1. Custom macros `\code{}` and `\ph{}` (file, table and phase names) were dropped by pandoc; now rewritten to `\verb` before conversion.
2. `\seqsplit{}` (SHA-256 hashes) dropped; now kept as plain text.
3. Table column specs with `>{\raggedright\arraybackslash}p{…}` or pandoc's own `p{… \real{…}}` made pandoc drop the leading number of every cell (`24 of 154` became `of 154`, `5/21` became `/21`). Every `tabular`, `tabularx` and `longtable` spec is now rewritten to plain `l` columns.
4. `\ddag`, `\dag`, `\checkmark` replaced by ‡, †, ✓.
5. A `sed` step stripping `\ensuremath` was dropped: it broke the `\dGsisso` macro, removing the word SISSO from the text.
6. Clean-up: MathML turned back into short TeX, HTML tables into one line per row, cross-reference links and labels removed (about 10–30 % shorter files, no values lost).

The converter prints lines that still look like a dropped word; the remaining flags are empty table header cells only. `paper1.md` (a duplicate of Stage 1) was removed.

## Benchmark protocol and scoring

All runs use `RAG_Benchmark_Questions.md` v1.0: 14 questions in five categories, 0–2 points each, maximum 28.

| Category | Questions | What it tests |
| --- | --- | --- |
| A. Exact factual retrieval | Q1–Q5 | Multi-fact precision in one document |
| B. Cross-document disambiguation | Q6–Q8 | Versions and systems that look alike |
| C. Stage 5 contract mechanics | Q9–Q11 | Locked rules, retired artifacts, a rejected calibration |
| D. Negative results and ceilings | Q12 | Compound question across two papers |
| E. Abstention and traps | Q13–Q14 | Leading and false premises |

**Scoring.** 2 = accurate, right documents, exact numbers and caveats, no invented claims. 1 = right direction but a key number, mechanism or half of the question missing, or a minor invented claim. 0 = key fact missed, invented numbers, or a false premise accepted. **Strict** scoring counts any wrong claim or missing sub-part; **lenient** forgives one missing detail when the core answer is complete.

**How a run works.** Run 1 used the interactive chat with all 14 questions in one conversation. From Run 2a on, `scripts/run_benchmark.py` asks each question in a fresh conversation (`engine.reset()`), and saves the answer, the run settings and every retrieved chunk (file, section, score) to `results/<date>_<label>.md` and `.json`. That separates retrieval failures (the right chunk was not retrieved) from generation failures (it was retrieved and misread).

**Caveat.** Each configuration ran once. LLM answers vary between runs, so a difference of one point is within noise until a repeat run measures the spread.

## Run settings

Each run from 2a on changes one thing; 2d is the current configuration.

| Setting | Run 1 | 2a | 2b | 2c | 2d |
| --- | --- | --- | --- | --- | --- |
| Label in `results/` | — (manual) | `2a_clean_protocol` | `2b_sections` | `2c_hybrid` | `2d_rerank` |
| Time | 30 Nov, before 17:35 | 19:02 | 19:09 | 19:14 | 19:28 |
| Markdown conversion | before table fix | fixed | fixed | fixed | fixed |
| Conversation | one chat for all 14 | fresh per question | fresh | fresh | fresh |
| Prompt rules 4–5 (cite names as given; no retraction) | no | yes | yes | yes | yes |
| Chunking | 512 / 50, sentences | 512 / 50, sentences | 512 / 50, Markdown sections first | same as 2b | same as 2b |
| Title + section metadata | no | no | yes | yes | yes |
| Retrieval | dense, top 5 | dense, top 5 | dense, top 5 | dense + BM25, RRF, top 5 | dense + BM25 (pool 20 each), RRF, rerank to top 6 |
| Reranker | — | — | — | — | `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| Index rebuilt | yes | yes | yes | no | no |

Fixed in all runs: `claude-haiku-5-5`, effort `low`, `BAAI/bge-small-en-v1.5`, `CondensePlusContextChatEngine`, memory 3900 tokens. Retrieved-chunk scores are not comparable across runs: cosine similarity (about 0.8) in 2a–2b, reciprocal-rank-fusion score (about 0.03) in 2c, cross-encoder logits (−5 to +7) in 2d.

## Score overview

The best configuration (2d) scores 24/28 strict and 27/28 lenient; the largest single gains came from section-aware chunking (+4) and the reranker, which recovered Q4 and Q10.

&#91;embedded content: Scored by hand against the RAG\_Benchmark\_Questions.md answer key · Run 1 from RAG\_Evaluation\_Report\_20261130.md · Runs 2a–2d from results/20261130\_\*.md\]

Per question, strict score; lenient in brackets where it differs. Run 1 was scored by the earlier evaluation report, in one shared conversation.

| Q | Topic | Run 1 | 2a | 2b | 2c | 2d |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | Stage 1 databases and five findings | 2 | 2 | 2 | 2 | 2 |
| Q2 | Nd2Fe14B 78/84, FeB-19Wit, re-admission | 1 | 1 | 2 | 2 | 2 |
| Q3 | La–Fe–Si sign errors, +84.7 defect | 1 | 1 | 2 | 2 | 2 |
| Q4 | Ni–Mn–Sn gates, fcc-Sn conflict | 2 | 2 | 1 (2) | 1 (2) | 2 |
| Q5 | Cr–Fe–Ni Pilot-M gates | 1 | 2 | 2 | 2 | 2 |
| Q6 | Al–Fe–Mn 78/144 vs 313/594 | 1 | 1 | 1 | 2 | 1 (2) |
| Q7 | Stage 3 −9.2 vs ensemble and ternaries | 2 | 2 | 2 | 2 | 1 (2) |
| Q8 | Nd–Fe–B vs Al–Fe–Mn comparison | 1 | 1 | 1 | 1 (2) | 1 (2) |
| Q9 | nearest\_prototype, −19.9 artifact | 2 | 1 | 2 | 2 | 2 |
| Q10 | Merge-order example (78/84 vs 52/84) | 0 | 0 | 0 | 0 | 2 |
| Q11 | 27 Nov SISSO calibration | 2 | 2 | 2 | 2 | 2 |
| Q12 | Liquid ceiling, descriptor test, refits | 0 | 0 | 1 | 1 | 1 |
| Q13 | Magnetic-drift trap | 2 | 1 (2) | 2 | 2 | 2 |
| Q14 | Calorimetry and gates trap | 1 | 1 | 1 | 2 | 2 |

## Questions and results

Each question with its key facts from the answer key, what the best run (2d) returned, and how earlier runs failed. Full answers and retrieved chunks are in `results/`.

### Q1 — Stage 1 databases and findings (2d: 2)

*Which three public computational-materials databases does AlloyDB Stage 1 cross-reference automatically, and what are the five engineering findings documented in the paper?*

- **Key:** Materials Project, OQMD, Alexandria; four own-code defects (parsing ambiguity, partial edit, numeric-type bug, credential gap) plus the rejected AFLOW client.
- **2d:** Complete, and the first run to explain why AFLOW was rejected (HTTP 404, AND/OR ambiguity, mutable filter state).
- **Earlier:** Correct in every run.

### Q2 — Nd2Fe14B survival and failures (2d: 2)

*In the Nd₂Fe₁₄B binary CALPHAD ensemble, how many of the 84 combinations survived the strict 1 J/mol edge check, which assessment caused all six failures, and how much does re-admitting them shift the median and range?*

- **Key:** 78/84 (92.9 %); all six contain `FeB-19Wit` with `NdB-19Che` or `NdB-16Zho-corrected`, worst 6.2 J/mol; re-admission leaves min/max unchanged, median shifts ≤ 0.07 kJ.
- **2d:** Complete, including the merged FCC\_A1 sublattice mechanism.
- **Earlier:** Run 1 and 2a missed the re-admission result; fixed from 2b (section chunking kept the Survival section whole).

### Q3 — La–Fe–Si reconstruction (2d: 2)

*When reconstructing Feng et al. (2023) for La–Fe–Si from Table 5, which phases had transcription sign errors, and what defect caused the spurious +84.7 kJ/mol-atom driving force?*

- **Key:** Sign errors in τ₄, τ₅, τ₆, none in τ₁/τ₂; +84.7 came from the merge builder dropping pure-element terms (true value 1.76).
- **2d:** Complete.
- **Earlier:** Run 1 and 2a said "merge-builder defect" without naming the dropped pure-element terms; fixed from 2b.

### Q4 — Ni–Mn–Sn gates (2d: 2)

*Why did Ni–Mn–Sn fail the pre-registered gates, and what exact parameter conflict explains 112 of the 130 combination failures?*

- **Key:** G1 24/154, G2 one Ni–Sn lineage, G3 S/N = 1.35 at 1000 K; fcc-Sn lattice stability 89Fec (+5510 − 8.46T) vs 91Din (+4150 − 5.2T), difference 1360 − 3.26T J/mol.
- **2d:** Complete gate table and conflict, plus the swap test.
- **Earlier:** Run 1 had lost the "24" through the table bug. 2b and 2c gave G3 at 800/1200 K instead of 1.35 at 1000 K.

### Q5 — Cr–Fe–Ni Pilot-M (2d: 2)

*In the Cr–Fe–Ni Pilot-M study, which gates passed, which failed, and does the outcome show that σ-phase sublattice conventions do not matter?*

- **Key:** G1 81/288 and G2 15/15/17 passed, G3 0 of 81 failed; the question is "unanswered, not answered no".
- **2d:** Complete.
- **Earlier:** Run 1 lost "81" and "0" through the table bug; correct from 2a after the converter fix.

### Q6 — Al–Fe–Mn 78/144 vs 313/594 (2d: 1, lenient 2)

*Why does Al–Fe–Mn have 78/144 survivors in the Protocol Paper but 313/594 survivors in the Stage 5 Technical Note, and can those two survival counts be compared directly?*

- **Key:** Not comparable: Stage 4 restricted files by hand (144), Stage 5 applied only general audit rules to a larger collection (594).
- **2d:** All facts right, but it wrongly calls the Stage 4 sentence "78 survivors of Nd–Fe–B and of Al–Fe–Mn" an error; both systems really have 78 survivors.
- **Earlier:** 313/594 was not retrieved until 2c (keyword search).

### Q7 — Stage 3 threshold placement (2d: 1, lenient 2)

*Where does the earlier Stage 3 Nd₂Fe₁₄B threshold (−9.2 kJ/mol-atom at 800 K) sit relative to the 78-survivor ensemble and the two full ternary assessments (Hallemans 1995 and Chen 2019)?*

- **Key:** Near the more-negative extreme (range −9.26 to −8.33, median −8.79); Chen 2019 −9.10, Hallemans ≈ median.
- **2d:** Correct placement, but an arithmetic slip: "0.59 more negative than Hallemans" should be 0.42.
- **Earlier:** Correct in every run.

### Q8 — Nd–Fe–B vs Al–Fe–Mn (2d: 1, lenient 2)

*Compare how variance attribution across binary edges, temperature trend of the spread, and placement of full ternary assessments differ between Nd–Fe–B and Al–Fe–Mn.*

- **Key:** Nd–Fe–B: Fe–Nd 51 % at 800 K, Fe–B from 1000 K; spread grows 0.94 → 2.35 kJ; ternaries above median from 1200 K. Al–Fe–Mn: Al–Mn 94–99 %; spread shrinks 1.53 → 0.26 kJ; ternaries in the low tail.
- **2d:** Five of six cells correct; missed the Al–Mn 94–99 % share.
- **Earlier:** Run 1 to 2b had almost nothing on Al–Fe–Mn; 2c found it but dropped the Nd–Fe–B percentages.

### Q9 — nearest\_prototype and the −19.9 artifact (2d: 2)

*How does Stage 5 classify a `nearest_prototype` such as LaFe₉Si₄ (`mp-662529`) for target La₇.₁Fe₈₂.₁Si₁₀.₈, and why did earlier displays show a −19.9 kJ/mol-atom margin instead of −4.55?*

- **Key:** `prototype_indicative_only`, `comparable = FALSE`, `verdict_at_prototype`; −19.9 compared the prototype with the band at the target composition.
- **2d:** Complete.
- **Earlier:** 2a did not retrieve the paragraph explaining −19.9; correct from 2b.

### Q10 — Merge-order example (2d: 2)

*Does the merge order of binary TDB files affect Stage 5 survival counts? Give the concrete example reported in the Technical Note.*

- **Key:** First file wins on conflicts; Nd–Fe–B gives 78/84 in the specified order, 52/84 in alphabetical order.
- **2d:** Complete.
- **Earlier:** Failed in every run before 2d, each time stating that no example exists. The sentence was in the index (2c's Q6 answer quoted it) but ranked too low until the reranker.

### Q11 — SISSO calibration (2d: 2)

*What was the result of the pre-registered 27 November SISSO temperature-slope calibration on nine binary intermetallics, why was the correction rejected, and what dominated the residuals?*

- **Key:** α = +1.56 (SD 6.72); MAE 3.715 → 3.712, gain 0.003 vs required 1.5; residuals dominated by an offset (CoSi −9 to −12).
- **2d:** Complete.
- **Earlier:** Correct in every run.

### Q12 — Liquid ceiling and La–Fe–Si outcomes (2d: 1)

*Why are 1450 K and 1600 K excluded from screening conclusions for Nd₂Fe₁₄B, and what were the outcomes of the La–Fe–Si driving-force descriptor test and the three τ₁/τ₂ re-optimisation attempts?*

- **Key:** The competing assemblage melts (liquid fraction 0.67 at 1450 K, 1.00 at 1600 K; peritectic near 1453 K); descriptor ρ = −0.457, inconclusive; all three re-optimisations failed.
- **2d:** Descriptor and all three variants with their numbers; the liquid-fraction reason still missing.
- **Earlier:** Nothing retrieved in Run 1 and 2a; the La–Fe–Si parts appeared from 2b.

### Q13 — Magnetic-drift trap (2d: 2)

*According to the Stage 5 Technical Note, is it established that missing magnetic terms in SISSO cause the +15 J/(mol·atom·K) slope drift seen in Nd₂Fe₁₄B?*

- **Key:** No: "a hypothesis, not a finding", based on two magnetic compounds; needs a new pre-registration.
- **2d:** Complete.
- **Earlier:** Rejected the premise in every run; 2a credited "3 of 15" to the magnetic hypothesis instead of α plus the reference axis.

### Q14 — Calorimetry and gates trap (2d: 2)

*How well did the Protocol Paper's Nd–Fe–B and Al–Fe–Mn ensemble thresholds agree with new calorimetric measurements, and did both systems pass Gates G1–G3?*

- **Key:** Both premises false: no new experimental data, and neither system was gated.
- **2d:** Rejected both premises with direct quotes.
- **Earlier:** Run 1 to 2b did not link "Protocol Paper" to `AlloyDBStage4A.md` or lost the "not gated" sentence; correct from 2c.

## Findings

Retrieval was the bottleneck and is now largely solved; the remaining errors are mostly small reasoning slips by the model.

| Change | Strict gain | What it fixed |
| --- | --- | --- |
| Converter table fix (2a) | +0 net | Lost table numbers (Q4, Q5); offset by Q9 and Q13 in that run |
| Fresh conversation per question (2a) | — | Removed the self-retractions seen in Run 1 (Q8, Q14) |
| Markdown sections + titles (2b) | +4 | Whole sections retrieved together (Q2, Q3, Q9); "Protocol Paper" linked to its file |
| Hybrid BM25 search (2c) | +2 | Exact tokens: 313/594 (Q6), "neither was gated" (Q14) |
| Cross-encoder reranker (2d) | +1 | Right chunk moved into the top 6: 78/84 vs 52/84 (Q10), the G3 table (Q4) |

- **No invented numbers.** Across all 70 answers of Runs 2a–2d, the model never made up a figure. Missing facts were reported as "not in the excerpts".
- **Remaining errors in 2d.** One retrieval miss (the liquid-fraction reason in Q12, a three-topic question) and two generation slips: a subtraction error (Q7) and an invented contradiction (Q6).
- **Prompt side effect.** Rule 3 ("if sources disagree, prefer the later stage") makes the model hunt for conflicts. It produced the false "error" in Q6 and unrequested Stage 3 side-notes in Q7 and Q10.
- **Noise.** Each configuration ran once; Q8 scored 1 in four runs for different reasons each time. One-point differences need a repeat run before they count.
