# Benchmark run: 2a_clean_protocol

## Settings

- **llm_provider:** claude
- **embedding_model:** BAAI/bge-small-en-v1.5
- **chunk_size:** 512
- **chunk_overlap:** 50
- **markdown_sections:** False
- **doc_titles:** False
- **hybrid_search:** False
- **reranker:** False
- **pool_k:** 20
- **top_k:** 5
- **llm_model:** claude-haiku-5-5

## Q1

**Question:** Which three public computational-materials databases does AlloyDB Stage 1 cross-reference automatically, and what are the five engineering findings documented in the paper?

**Answer:**

The three public computational-materials databases that AlloyDB Stage 1 cross-references automatically are **Materials Project, OQMD, and Alexandria**. The paper introduces them in its Related Work section and refers to Alexandria in Section 4.4 (AlloyDBStage1.md). The system queries all three for every new sample, normalizes their differing result shapes into one comparable structure, and does not reimplement any of them (AlloyDBStage1.md).

The five engineering findings are listed in the Contributions section (AlloyDBStage1.md) as:

1. **A silent parsing ambiguity** (defect in the authors' own code)
2. **A dependency-breaking partial edit** (defect in the authors' own code)
3. **A numeric-type database bug** (defect in the authors' own code)
4. **A credential-hygiene gap** (defect in the authors' own code)
5. **A third-party database client rejected at the dependency level**, discarded after it was found to corrupt results silently

The paper says each finding is generalized into a lesson for similarly resourced scientific software projects in Section 5 (AlloyDBStage1.md). The excerpts I have contain only these labels, not the full write-ups of each finding, so I can't describe how each one was diagnosed or fixed. Section 5 of the full paper would have those details.

**Retrieved (3.7 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage1.md |  | 0.8927 | 2.  A deduplication and adjustable-relevance-cutoff scheme for reconciling literature-sear |
| 2 | AlloyDBStage1.md |  | 0.8721 | **`literature_sources` is not yet cross-linked.** The `literature_sources` table (Figure 2 |
| 3 | AlloyDBStage1.md |  | 0.8554 | # Introduction  A working experimental alloy lab generates data at several disconnected po |
| 4 | AlloyDBStage1.md |  | 0.8415 | They are built for materials discovery — finding new candidate materials with target prope |
| 5 | AlloyDBStage2.md |  | 0.833 | *Technical report. Sample identifiers are anonymized throughout, except where results are  |

## Q2

**Question:** In the Nd₂Fe₁₄B binary CALPHAD ensemble, how many of the 84 combinations survived the strict 1 J/mol edge check, which assessment caused all six failures, and how much does re-admitting them shift the median and range?

**Answer:**

**Survivors:** 78 of the 84 Nd–Fe–B combinations survived the strict 1 J mol⁻¹ edge check, so six failed. The 84 is 3×7×4, one file per edge (AlloyDBStage4A.md; Supplementary_S2.md). A later rerun under rule v2 gave the same 78 survivors and the same six failures, with thresholds agreeing to 0.003 kJ mol⁻¹ (AlloyDBStage4A.md).

**Cause:** Supplementary_S2.md says all six failing combinations contain `FeB-19Wit` together with either `NdB-19Che` or `NdB-16Zho-corrected`. So `FeB-19Wit` is the common factor. For the representative combination `FeNd-16Che` / `FeB-19Wit` / `NdB-19Che`, the failing edge was Fe–B, at 6.2 J mol⁻¹ at 1600 K and x_Fe = 0.95. The Fe–Nd edge was 0.0 J mol⁻¹ and the Nd–B edge was ≤ 0.1 J mol⁻¹ (Supplementary_S2.md). The excerpts do not state that `FeB-19Wit` alone is responsible for every failure. They only show that it appears in all six.

**Effect of re-admitting the six:** I don't know. Supplementary_S2.md lists a `sensitivity_relaxed.py` step asking whether the six near-misses alter the reported distribution, but the outcome column is cut off in the excerpt. No median or range shift is given for the relaxed set.

**Retrieved (6.2 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | Supplementary_S2.md |  | 0.8557 | # An ensemble of open binary CALPHAD assessments quantifies the uncertainty of the $\mathr |
| 2 | AlloyDBStage4A.md |  | 0.8183 | File count is not independence: the effective number of independent assessments can be muc |
| 3 | AlloyDBStage4A.md |  | 0.8172 | The 66 failures fall into five groups. One group of 25 combinations is a label artefact: t |
| 4 | AlloyDBStage5.md |  | 0.807 | Every decision is written to the audit log of the report.  2.  **Merge and edge check.** O |
| 5 | Supplementary_S1.md |  | 0.8013 | # An ensemble of open binary CALPHAD assessments quantifies the uncertainty of the $\mathr |

## Q3

**Question:** When reconstructing Feng et al. (2023) for La–Fe–Si from Table 5, which phases had transcription sign errors, and what defect caused the spurious +84.7 kJ/mol-atom driving force?

**Answer:**

**Phases with sign errors:** Three rows in Table 5 of the paper had flipped signs in the working copy. The τ₁ and τ₂ rows matched exactly, and the other 74 of the 77 rows matched too (AlloyDBStage4B.md, Section 2.2). The three rows are:

| Phase | Parameter | Printed in the paper | Working copy |
|:--|:--|:--|:--|
| τ₄ | G(La:Fe:Fe) | +10001 − 5.002·T | −10001 − 5.002·T |
| τ₅ | G(La:Fe:Si) | +48500 − 13.6·T | −48500 − 13.6·T |
| τ₆ | L(La:Si,Fe:Si,Fe) | −65006.5 + 10·T | +65006.5 + 10·T |

The source says the probable cause is the PDF text layer, where a lost minus sign can read as a plus. The errors were in the working copy, not the paper. The authors also noted that two printed signs look physically odd, but they recorded them as printed and did not change them (AlloyDBStage4B.md, Section 2.2).

**Cause of the spurious +84.7 kJ/mol-atom driving force:** The sign errors did not cause it. The source attributes it to a defect in the authors' own merge builder, which was not a transcription error (AlloyDBStage4B.md, Section 2.3). The first descriptor was computed from the three binary assessments plus the ternary terms of Table 5, and gave +84.7 kJ/mol-atom, against −21.0 kJ/mol-atom for the formation energy of τ₁.

The earlier check had declared the merge faithful because the formation energy of τ₁ agreed between merged and self-contained builds to within 0.2 J/mol-atom. That quantity does not depend on the solution-phase references, so the check could not detect the defect. What found it was the physical bound that no equilibrium should lie above the mixture of pure elements in their reference states. The source adopts this as a rule to apply after every merge or transcription.

**Corrected result:** With the faithful FeSi-12Ohn build, the driving force D at La(Fe₁₁.₅Si₁.₅) and 1373 K is 1.76 kJ/mol-atom (AlloyDBStage4B.md, Section 2.5). Across 20 combinations of the binary files it ranges from 1.76 to 5.56 kJ/mol-atom, with a mean of 3.71. The La–Si file is the main source of the spread.

**Related earlier finding:** AlloyDBStage3.md describes a separate merge defect in the Fe–Si edges, where the merged description differed from the binaries by up to 155 kJ/mol-atom. That excerpt also reports a feasibility threshold at 800 K that was later revised. The Stage 4B excerpts give the corrected threshold as −9.2 kJ mol⁻¹ atom⁻¹ after a second correction (AlloyDBStage3.md; AlloyDBStage4B.md, Section 2.3). Because Stage 4B is the later document, its account of the merge fix governs here.

**Retrieved (7.3 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4B.md |  | 0.8455 | All blocks matched except three rows, each with a flipped sign.  | Phase | Parameter       |
| 2 | AlloyDBStage4B.md |  | 0.8133 | 2012; FeSi-17Cui is Cui and Jung 2017) with the Fe-substitution terms gives D = 1762 J/mol |
| 3 | AlloyDBStage4B.md |  | 0.792 | The reference terms and the site ratios are not printed in the paper. We compared the 21 n |
| 4 | AlloyDBStage3.md |  | 0.7912 | The lever rule could not reveal the defect, because it checks the amounts of the phases fo |
| 5 | AlloyDBStage4B.md |  | 0.7905 | The B2/D0₃ ordering parameters of Fe–Si are recoverable from Table 5 (Ohnuma et al.), apar |

## Q4

**Question:** Why did Ni–Mn–Sn fail the pre-registered gates, and what exact parameter conflict explains 112 of the 130 combination failures?

**Answer:**

**Why Ni–Mn–Sn failed the gates**

All three pre-registered gates failed. The test asked whether the ensemble median threshold at 1000 K correlates with martensitic transformation temperatures of 25 first-order rows (AlloyDBStage4A.md). The ensemble had 154 combinations built from 7 Mn–Ni, 11 Ni–Sn and 2 Mn–Sn files (AlloyDBStage4A.md).

| Gate | Result | Criterion | Verdict |
|:---|:---|:---|:---|
| G1 survival | 24 of 154 (16 %); the 130 failures split into 112 + 18 | at least 40 | fail |
| G2 lineages | Mn–Ni 3, Ni–Sn 1, Mn–Sn 2 | at least 2 on each edge | fail (Ni–Sn) |
| G3 informativeness, 1000 K | S = 1.29, N = 0.96, S/N = 1.35 | S ≥ 2N | fail |

(All from AlloyDBStage4A.md.)

The G1 bar of 40 was set deliberately below the 54 % survival seen in Al–Fe–Mn, because six of the seven Mn–Ni files carry ordered-phase descriptions (AlloyDBStage4A.md). Even so, only 16 % survived. The G2 failure means the Ni–Sn edge kept only one lineage. The G3 failure means the spread between row medians was not more than twice the typical ensemble interquartile range.

**The parameter conflict behind 112 of the 130 failures**

The conflict concerns the lattice stability of fcc Sn, which two sets of assessments describe differently (AlloyDBStage4A.md):

- **Value 1 (89Fec, Fecht et al.):** the eight Ni–Sn files that define fcc Sn as +GHSERSN + 5510 − 8.46·T.
- **Value 2 (91Din, Dinsdale):** the other three Ni–Sn files (99Gho, 03Mie, 05Liu) and both Mn–Sn files, which use +GHSERSN + 4150 − 5.2·T.

The difference is 1360 − 3.26·T J mol⁻¹, about 1.2 kJ mol⁻¹ of Sn at 800 K (AlloyDBStage4A.md).

With value 1, fcc Sn competes with the Mn–Sn compounds, and the Mn–Sn edge is no longer reproduced, with energy differences of −19.6 to −545 J mol⁻¹. The post-hoc check of 24 November read the fcc-Sn parameter in all 154 merged databases. The 112 combinations containing one of the eight 89Fec files all fail on a Sn edge. The 42 combinations with the other files carry value 2 and none fails on a Sn edge (AlloyDBStage4A.md).

A swap test isolates the effect. With the Mn–Ni and Mn–Sn files (both 01Mie) held fixed, the combination with Ni–Sn 03Mie passes. The one with Ni–Sn 04Liu fails, with 7 points off on the Mn–Sn edge and a largest difference of 315 J mol⁻¹ (AlloyDBStage4A.md).

**The remaining 18 failures** are a different issue. They are Mn–Ni combinations with 07Fra, its variant and 19Wal, failing through ordered/disordered fcc labels at energy differences of 0.001 J mol⁻¹ or less. The note says they are not explained by the Sn conflict (AlloyDBStage4A.md).

**Process caveat.** The note was meant to be frozen and hashed before the edge check, but the run happened first. The source says no criterion changed after the result, and the gate failed under every wording used from 17 to 18 November (AlloyDBStage4A.md). The Ni–Mn–Sn criteria were written and time-stamped but not formally frozen (AlloyDBStage4A.md).

**Retrieved (9.8 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4A.md |  | 0.8149 | After the verdict we read the fcc-Sn parameter in all 154 merged databases (post-hoc check |
| 2 | AlloyDBStage4A.md |  | 0.7958 | \ $S$ and $N$ in kJ mol<sup>$-1$</sup>; the ratio is computed from the unrounded values.   |
| 3 | AlloyDBStage4A.md |  | 0.7781 | We observed 31. In the combinations with Al–Mn file 99Liu-LB the competitor contains a bcc |
| 4 | AlloyDBStage4A.md |  | 0.7743 | The common pattern is a silent error from shared state or a version change.  Writing crite |
| 5 | AlloyDBStage4A.md |  | 0.7607 | For Ni–Mn–Sn the same threshold is tested against measured transformation temperatures. Fo |

## Q5

**Question:** In the Cr–Fe–Ni Pilot-M study, which gates passed, which failed, and does the outcome show that σ-phase sublattice conventions do not matter?

**Answer:**

Short answer: in Cr–Fe–Ni Pilot-M, gates G1 and G2 passed and G3 failed. The outcome does not show that σ-phase sublattice conventions do not matter. It shows that the test could not discriminate between them at the chosen composition.

**Gate results** (AlloyDBStage4A.md)

| Gate | Result | Criterion | Verdict |
|:---|:---|:---|:---|
| G1 survival | 81 of 288 (28 %) | at least 60 | pass |
| G2 coverage, best file per class A / B / C | 15 / 15 / 17 survivors | at least 5 each | pass |
| G3 σ visible, 900 K | 0 of 81 with S > 0.05 kJ mol⁻¹ | at least 80 % | fail |

The pilot was run at Cr 0.45, Fe 0.45, Ni 0.10, with 900 K as the primary temperature and 800 and 1000 K as sensitivities. The ensemble combined 6 Cr–Fe, 4 Cr–Ni and 12 Fe–Ni files, giving 288 combinations, and followed the full freeze-and-hash procedure (AlloyDBStage4A.md).

**Why G3 failed.** The σ phase is in equilibrium at the target composition in only 4 of 81 survivors at 900 K and in none at 1000 K. Where it is present, S is positive but at most 5×10⁻⁵ kJ mol⁻¹. With σ suspended, the energies are identical for every Cr–Fe file and class, so the suspension works and σ is simply not stable there (AlloyDBStage4A.md).

**Post-hoc diagnosis.** At the target composition the equilibrium is bcc + fcc (or bcc + ordered L1₂) in 77 of 81 survivors at 900 K. On the Cr–Fe binary, σ is stable at Cr 0.45 and 0.50 across 800–1000 K in all six source files, and S is measurable there (0.04–0.58 kJ mol⁻¹). Adding 10 at. % Ni, which brings in fcc, removes σ from the equilibrium. The failure is therefore attributed to the Ni addition, not to the scale of the observable. This diagnosis was made after the run and does not change the gate result (AlloyDBStage4A.md).

**What the outcome does and does not show.** The document states that whether the sublattice convention matters elsewhere in composition and temperature is unanswered, not answered "no". The prior written before the run ("the convention matters, with a moderate chance of inconclusive") was not borne out, and a G3 failure had not been foreseen, though a G1 failure had. A follow-up at a different point, chosen from the literature σ field, would need to be a new pre-registered experiment rather than a rescue of this one (AlloyDBStage4A.md).

**Retrieved (4.5 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4A.md |  | 0.8588 | That is a finding about how ensembles from independent assessments can fail.  ## Cr–Fe–Ni  |
| 2 | AlloyDBStage4A.md |  | 0.8105 | For Ni–Mn–Sn the same threshold is tested against measured transformation temperatures. Fo |
| 3 | AlloyDBStage4A.md |  | 0.8068 | With $\sigma$ suspended and allowed the energies are identical for every Cr–Fe file and ev |
| 4 | AlloyDBStage4A.md |  | 0.7889 | The common pattern is a silent error from shared state or a version change.  Writing crite |
| 5 | AlloyDBStage4A.md |  | 0.7806 | We observed 31. In the combinations with Al–Mn file 99Liu-LB the competitor contains a bcc |

## Q6

**Question:** Why does Al–Fe–Mn have 78/144 survivors in the Protocol Paper but 313/594 survivors in the Stage 5 Technical Note, and can those two survival counts be compared directly?

**Answer:**

The excerpts do not contain the figure 313/594. They give 594 combinations for Stage 5 (AlloyDBStage5.md), but I cannot confirm a survivor count of 313 from them, so I can't check that number.

The excerpts do explain why the two papers differ in size and why their survivor counts are not comparable:

- **Different combination sets.** The Stage 4 paper had 144 combinations, with 78 survivors (54 %) (AlloyDBStage4A.md). The Stage 5 note has 594 combinations (AlloyDBStage5.md). The notes attribute this to file selection, not to the edge check itself.
- **Different selection rules.** The Stage 4 paper restricted its set by hand. Among other rules, it kept only files that carry the sublattice model of the target phase (AlloyDBStage5.md). The Stage 5 audit applies only its general exclusion rules to a larger file collection. More files therefore enter, and the edge check decides which combinations survive (AlloyDBStage5.md).
- **File counts.** Stage 5 accepts 11, 9 and 6 files on the Al–Fe, Al–Mn and Fe–Mn edges, after excluding two third-generation Fe–Mn assessments (AlloyDBStage5.md). The Stage 4 main run used 4 Al–Fe, 6 Al–Mn and 6 Fe–Mn files (AlloyDBStage4A.md). Following the rule that the later stage prevails, I use the Stage 5 counts, but the earlier paper gave different numbers.
- **Other exclusions.** Stage 4 excluded three Al–Mn files that pycalphad cannot compute and seven Al–Fe files, the last on 12 November, before the full run (AlloyDBStage4A.md). The Stage 5 note also reports that FeMn-89Lee fails the edge check in every combination (AlloyDBStage5.md).

**Can the two counts be compared directly?** No. The AlloyDBStage5.md note says the survivor counts of the two papers are not comparable because the file selections differ. A higher or lower survival fraction in one paper says nothing reliable about the other. If you have the 313/594 figure from a source outside these excerpts, please share that source so I can check it against the rules above.

**Retrieved (10.7 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4A.md |  | 0.7943 | File count is not independence: the effective number of independent assessments can be muc |
| 2 | AlloyDBStage5.md |  | 0.7639 | Targets: Nd$_2$Fe$_{14}$B (Fe 0.8235, Nd 0.1176, B 0.0588), Al$_{16}$Fe$_5$Mn$_5$ (0.6154, |
| 3 | AlloyDBStage4A.md |  | 0.7621 | 2.  Write the gates and their numbers, with the reason for each, before any calculation fo |
| 4 | AlloyDBStage4A.md |  | 0.753 | A follow-up at another point, with its point chosen from the literature $\sigma$ field, wo |
| 5 | AlloyDBStage4A.md |  | 0.745 | The common pattern is a silent error from shared state or a version change.  Writing crite |

## Q7

**Question:** Where does the earlier Stage 3 Nd₂Fe₁₄B threshold (−9.2 kJ/mol-atom at 800 K) sit relative to the 78-survivor ensemble and the two full ternary assessments (Hallemans 1995 and Chen 2019)?

**Answer:**

The Stage 3 value of **−9.20 kJ mol⁻¹ at 800 K** sits at the more-negative extreme of the binary ensemble, just above its minimum and more negative than both full ternary assessments (AlloyDBStage4.md).

- **Ensemble:** The Stage 3 value falls in the most-negative histogram bin, between the Chen 2019 ternary value and the ensemble minimum of −9.26. It is 0.41 kJ mol⁻¹ below the ensemble median of −8.79 and 0.06 kJ above the minimum. The full 800 K ensemble range is −9.26 to −8.33 (AlloyDBStage4.md).
- **Chen 2019 (ternary):** −9.10 at 800 K. The Stage 3 value is about 0.10 kJ mol⁻¹ more negative (AlloyDBStage4.md).
- **Hallemans 1995 (ternary):** −8.78 at 800 K. The Stage 3 value is about 0.42 kJ mol⁻¹ more negative (AlloyDBStage4.md).

The document describes the Stage 3 value as an honest result of the specific single merged binary description used at the time, but not a typical draw from the open literature. A typical open-assessment combination gives a threshold about 0.4 kJ mol⁻¹ less negative, closer to the Hallemans 1995 ternary than to Chen 2019. Future readers of the Stage 3 paper should carry this context (AlloyDBStage4.md).

I can't confirm the "78-survivor" count. The excerpts mention six failures in the ensemble screening but do not state the number of surviving combinations, so I can't say whether 78 is correct.

**Retrieved (5.5 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4.md |  | 0.8286 | Three features of the comparison are worth emphasising.  1.  **At low temperature, both te |
| 2 | AlloyDBStage4.md |  | 0.8274 | The Stage 3 value was therefore an honest result of the specific binary choice made at the |
| 3 | AlloyDBStage4.md |  | 0.8249 | We also screened the NIMS Nd-mag-STAM multicomponent database as a cross-check; its report |
| 4 | AlloyDBStage4.md |  | 0.8216 | Future readers of the Stage 3 paper should carry this context.  3.  **At high temperature  |
| 5 | AlloyDBStage4.md |  | 0.8116 | For both assessments the native Nd$_2$Fe$_{14}$B phase was suppressed so that the computed |

## Q8

**Question:** Compare how variance attribution across binary edges, temperature trend of the spread, and placement of full ternary assessments differ between Nd–Fe–B and Al–Fe–Mn.

**Answer:**

The excerpts support a detailed account of Nd–Fe–B but almost nothing on Al–Fe–Mn, so the comparison is mostly one-sided.

**Variance attribution across binary edges**

- **Nd–Fe–B (AlloyDBStage4.md):** The spread is attributed to the three edges (Fe–Nd, Fe–B, Nd–B) with an additive model. The Fe–Nd choice dominates at 800 K (51%, against 26% for Fe–B and 20% for Nd–B). At 1000 K the shares are 30% (Fe–Nd), 36% (Fe–B) and 26% (Nd–B). From 1300 K upward the Fe–B choice dominates, at 67%, 58%, 56% and 66% for 1300, 1375, 1450 and 1600 K. The interaction term is 4% at 800 K, 7% at 1000 K, and at most 1% from 1300 K.
- **Al–Fe–Mn (AlloyDBStage4A.md, AlloyDBStage4.md):** The conclusions state that the ensemble gave "an attribution of that spread to specific edges and lineages" for Nd–Fe–B and Al–Fe–Mn together. The excerpts do not give the edge-by-edge percentages, the edge that dominates, or the interaction term for Al–Fe–Mn.

**Temperature trend of the spread**

- **Nd–Fe–B:** The spread grows by a factor of about 2.5 between 800 K and 1600 K, which the document attributes to loss of calorimetric constraint at high temperature and accumulated extrapolation uncertainty in the binary assessments.
- **Al–Fe–Mn:** The excerpts do not describe how its spread changes with temperature. The only related statement is that Nd–Fe–B and Al–Fe–Mn together give a spread of 0.3–2.4 kJ mol⁻¹ (AlloyDBStage4.md), but the document does not separate that range by system or by temperature.

**Placement of full ternary assessments**

- **Nd–Fe–B:** Two full ternary assessments are compared, Hallemans 1995 (ternary) and Chen 2019 (ternary) (AlloyDBStage4.md). At 800 K and 1000 K, Hallemans coincides with the ensemble median to within 0.01 and 0.04 kJ mol⁻¹, while Chen sits about one histogram bin more negative (−9.10 versus −8.79 at 800 K). From 1200 K upward both ternaries lie less negative than the median. Chen lies at the 81st–87th percentile across 1375–1600 K, reaching the 87th at 1600 K. The crossover falls between 1100 and 1200 K.
- **Al–Fe–Mn:** The excerpts do not report any ternary assessment for Al–Fe–Mn or where one would sit within its ensemble. The ternary comparison is described only for Nd–Fe–B.

**Summary:** For Nd–Fe–B, the documents give the edge attribution, temperature trend and ternary placement in full. For Al–Fe–Mn, they confirm only that the same ensemble method was applied and that its spread was attributed to edges and lineages. I can't say how the Al–Fe–Mn attribution, temperature trend or ternary placement compares, because those details are not in the excerpts I have.

**Retrieved (8.0 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4.md |  | 0.8173 | Quartiles use linear interpolation between the 78 ordered values; per-combination values a |
| 2 | AlloyDBStage4A.md |  | 0.8049 | The 78 survivors of Nd–Fe–B and of Al–Fe–Mn are not independent draws, and the effective n |
| 3 | AlloyDBStage4.md |  | 0.8008 | The two full ternary assessments are written *Hallemans 1995 (ternary)* and *Chen 2019 (te |
| 4 | AlloyDBStage4.md |  | 0.7983 | Future readers of the Stage 3 paper should carry this context.  3.  **At high temperature  |
| 5 | AlloyDBStage4.md |  | 0.7981 | Three features of the comparison are worth emphasising.  1.  **At low temperature, both te |

## Q9

**Question:** How does Stage 5 classify a `nearest_prototype` such as LaFe₉Si₄ (`mp-662529`) for target La₇.₁Fe₈₂.₁Si₁₀.₈, and why did earlier displays show a −19.9 kJ/mol-atom margin instead of −4.55?

**Answer:**

**Classification of the nearest prototype**

Stage 5 does not give a `nearest_prototype` a stability class at the target. According to AlloyDBStage5.md:

- Its row is labelled `prototype_indicative_only` and has `comparable = FALSE`.
- The row carries `verdict_at_prototype`, which is the class of the prototype's own composition against the band at that composition.
- The provenance label shows the match type and Δx. For LaFe₉Si₄ it reads `mp-662529 (LaFe9Si4, nearest_prototype Dx=0.001 (grouped), Euclid 0.252)`. The Euclidean distance is shown because the grouped and Euclidean distances differ by more than 0.005.
- A ‡ marks values that refer to the prototype's own composition.
- The table never shows a target-composition margin next to a prototype that has a matched check.

Ranking runs as follows: exact matches before nearest, then 0 K hull energy, then low-temperature ΔG_f^SISSO, then distance. At most three prototypes are kept (AlloyDBStage5.md).

For mp-662529 (LaFe₉Si₄, I4/mcm), the frozen-run values are (AlloyDBStage5.md):

- Euclidean distance: 0.252
- ΔG_f^SISSO: −37.68
- Band at the prototype composition, median [p05, p95]: −33.13 [−35.06, −31.21]
- Margin: −4.55
- Class at the prototype: stable to 1300 K; borderline from 1375 K

The document also says this is evidence about the entry, not a verdict on the target. The target composition lies 0.25–0.35 away.

**The −19.9 kJ/mol-atom margin**

The excerpts I have do not contain a −19.9 value, and they do not mention any earlier display that showed it. I cannot explain that figure from these documents. The only margin given for this prototype is −4.55, which is measured at the prototype's own composition. The rules in AlloyDBStage5.md would forbid showing a target-composition margin beside a prototype with a matched check, so if an earlier display showed one, that would conflict with the Stage 5 rules. If you can share the earlier display or its source file, I can check it against these rules.

**Retrieved (6.8 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage5.md |  | 0.8311 | Ranking: exact before nearest, then 0 K hull energy, then low-temperature $\Delta G_f^{\ma |
| 2 | AlloyDBStage5.md |  | 0.8093 | - **A prototype is not the target.** Prototype rows are indicative; the class at the proto |
| 3 | AlloyDBStage5.md |  | 0.8076 | A ‡ marks values that refer to the prototype’s own composition. The table never shows a ta |
| 4 | AlloyDBStage5.md |  | 0.8031 | Prototype  (MP entry) | Euclid. dist. | $\Delta G_f^{\mathrm{SISSO}}$ | Band at prototype, |
| 5 | AlloyDBStage3.md |  | 0.7907 | The lever rule could not reveal the defect, because it checks the amounts of the phases fo |

## Q10

**Question:** Does the merge order of binary TDB files affect Stage 5 survival counts? Give the concrete example reported in the Technical Note.

**Answer:**

The excerpts don't contain a concrete example of merge order changing Stage 5 survival counts. They don't include a document called "Technical Note" either, so I can't cite one.

What the excerpts do say about merge order:

- **Merge order is part of the Stage 5 specification.** "The three files are merged in the order of the element list (edges 1–2, 1–3, 2–3); on conflicting parameters the first file wins, so the order is part of the specification." (AlloyDBStage5.md)
- **Reports record it.** "Each report stores its specification hash, the hash of the accepted TDB files, the merge order and every combination's result." (AlloyDBStage5.md)
- **Stage 3 describes a different rule.** The files "are sorted by name before merging, so that the result does not depend on the order in which the user types the elements (Section 7.1.5)." (AlloyDBStage3.md) Following the rule that the later stage prevails, Stage 5's element-list order is the operative specification. The Stage 3 document is the earlier description, and it does not mention a survival count.

On survival counts, the excerpts report that the Nd–Fe–B rerun with rule v2 "(Stage 5 engine, same merge order) gives the same 78 survivors and the same six failures" (AlloyDBStage4A.md). That shows the count was stable under a fixed merge order. It does not test a different order.

The two causes the excerpts give for an unexpected drop to 75 survivors (instead of 78) are parallel workers writing the same intermediate file and a newer pycalphad reporting phase labels differently at energy differences of 1 J mol⁻¹ or less (AlloyDBStage4A.md). Neither is attributed to merge order.

**Retrieved (5.8 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4A.md |  | 0.8131 | File count is not independence: the effective number of independent assessments can be muc |
| 2 | AlloyDBStage5.md |  | 0.7761 | Every decision is written to the audit log of the report.  2.  **Merge and edge check.** O |
| 3 | AlloyDBStage3.md |  | 0.7749 | A missing pair is reported to the caller, which decides whether to proceed.  Merging is pe |
| 4 | AlloyDBStage5.md |  | 0.7708 | Each report stores its specification hash, the hash of the accepted TDB files, the merge o |
| 5 | AlloyDBStage4A.md |  | 0.7668 | A follow-up at another point, with its point chosen from the literature $\sigma$ field, wo |

## Q11

**Question:** What was the result of the pre-registered 27 November SISSO temperature-slope calibration on nine binary intermetallics, why was the correction rejected, and what dominated the residuals?

**Answer:**

The pre-registered calibration did not adopt a temperature correction for SISSO. The decision rule failed because the error in this set is mostly a constant offset, not a temperature-dependent slope.

**Design.** The test used nine stoichiometric binary intermetallics, each with one Materials Project entry (energy above hull 0) and one named CALPHAD assessment. It covered 68 compound–temperature points between 800 and 1600 K. The residual was ΔG_f^SISSO − ΔG_f^CALPHAD, with an ordinary least-squares slope fitted per compound against T. The proposed α was the unweighted mean of the nine slopes, anchored at T₀ = 800 K. The adoption rule (v1.4) required the mean absolute error (MAE) to fall by at least 1.5 kJ mol⁻¹ atom⁻¹, with no compound worsening by more than that mean gain. The note, script and inputs were hashed before the run, and the hashes were verified (AlloyDBStage5.md).

**Result.** α = +1.56 J mol⁻¹ atom⁻¹ K⁻¹, with scatter SD 6.72. The mean MAE fell only from 3.715 to 3.712 kJ mol⁻¹ atom⁻¹, a gain of +0.003 against the required 1.5. The largest single-compound worsening was 0.666 kJ mol⁻¹ atom⁻¹. SISSO therefore stays uncorrected in Stage 5 (AlloyDBStage5.md).

**Why it was rejected.** The rule was not met, since the gain was negligible. The exploratory checks did not change the decision (AlloyDBStage5.md):
- Without Fe₃Si, α = +0.27.
- Restricted to 800–1300 K, α = −0.42.
- Leave-one-out applied to the left-out compound changed the MAE by +0.18 kJ mol⁻¹ atom⁻¹ on average, with four of nine compounds worsening.

The per-compound slopes also had no common sign. Six were positive and three negative, ranging from −7.3 to +11.9 (AlloyDBStage5.md).

**What dominated the residuals.** An offset, not a slope. The mean absolute residual at 800 K was 2.8 kJ mol⁻¹ atom⁻¹, and the mean MAE over the grid was 3.7, both before any temperature correction. CoSi alone sat at about −9 to −12 kJ mol⁻¹ atom⁻¹ across the whole range. The cause of that offset was not investigated (AlloyDBStage5.md).

**Related points from the same document.**
- The +15 slope seen for Nd₂Fe₁₄B is larger than any slope in this set (AlloyDBStage5.md).
- After the result, the authors noticed a possible explanation: a magnetic contribution on the CALPHAD side that the SISSO temperature term does not contain. This rests on two compounds, and testing it would need a new pre-registration with more magnetic compounds that have a CALPHAD description (AlloyDBStage5.md).
- Limitations include the small set of nine compounds, the in-sample decision, one assessment per compound, Fe₃Si being modelled as a two-sublattice BCC_B2 phase rather than D0₃, and unary reference differences of up to 0.57 kJ mol⁻¹ atom⁻¹ (for Y and Ti). The result describes this set only (AlloyDBStage5.md).

**Retrieved (7.3 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage5.md |  | 0.8511 | # Temperature calibration of the SISSO term (27 November 2026)  **Question.** Does ${\Delt |
| 2 | AlloyDBStage5.md |  | 0.818 | **Outcome: the correction is not adopted.** $\alpha=+1.56$ J mol$^{-1}$ atom$^{-1}$ K$^{-1 |
| 3 | AlloyDBStage5.md |  | 0.7893 | A magnetic contribution on the CALPHAD side that the SISSO temperature term does not conta |
| 4 | AlloyDBStage5.md |  | 0.7725 | # Versioning and planned items  This is version 1.1 (28 November 2026). Compared with vers |
| 5 | AlloyDBStage3.md |  | 0.7681 | The curves were smooth and plausible.  **Fix.** The defect was found while retaking the sc |

## Q12

**Question:** Why are 1450 K and 1600 K excluded from screening conclusions for Nd₂Fe₁₄B, and what were the outcomes of the La–Fe–Si driving-force descriptor test and the three τ₁/τ₂ re-optimisation attempts?

**Answer:**

**Why 1450 K and 1600 K are excluded:** The excerpts don't mention 1450 K or 1600 K. The closest statement is in AlloyDBStage4A.md: "Above about 1375 K the competing assemblage contains mostly liquid, and the thresholds there are not formation criteria for annealing. We tested the cause of this in Nd–Fe–B only." That explains a general cutoff near 1375 K, but it doesn't say which temperatures were excluded or why those two were chosen. For the exact exclusion rule, check the Stage 4 analysis scripts or pre-registration notes, which the paper deposits on Zenodo (DOI: 10.5281/zenodo.24633246), as noted in AlloyDBStage4A.md.

**La–Fe–Si driving-force descriptor test:** The excerpts don't report the outcome of any driving-force descriptor test for La–Fe–Si. AlloyDBStage5.md gives a SISSO overlay table for La₇.₁Fe₈₂.₁Si₁₀.₈ (screening run of 24 November 2026, values at 800 K unless stated). It also says the SISSO overlay was not run for the frozen table. The excerpts don't say whether the driving-force descriptor was tested.

**Three τ₁/τ₂ re-optimisation attempts:** The excerpts don't mention τ₁/τ₂ re-optimisation at all, so I can't report their outcomes.

What the excerpts do say about La–Fe–Si: in AlloyDBStage5.md, the file FeSi-91Lac-LB fails the edge check in all four of its combinations, and the survivor counts are given for the merge order. The excerpts don't connect this to the questions above.

**Retrieved (5.5 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4A.md |  | 0.7708 | The 78 survivors of Nd–Fe–B and of Al–Fe–Mn are not independent draws, and the effective n |
| 2 | AlloyDBStage5.md |  | 0.7702 | Targets: Nd$_2$Fe$_{14}$B (Fe 0.8235, Nd 0.1176, B 0.0588), Al$_{16}$Fe$_5$Mn$_5$ (0.6154, |
| 3 | AlloyDBStage4A.md |  | 0.765 | Second, a newer pycalphad (0.12.0) in a cloud container gave 75 of 144 on Al–Fe–Mn. Ordere |
| 4 | AlloyDBStage3.md |  | 0.7606 | Fe–Nd–B appears only as a public validation case, and the compositions used as examples ar |
| 5 | Supplementary_S1.md |  | 0.7603 | # An ensemble of open binary CALPHAD assessments quantifies the uncertainty of the $\mathr |

## Q13

**Question:** According to the Stage 5 Technical Note, is it established that missing magnetic terms in SISSO cause the +15 J/(mol·atom·K) slope drift seen in Nd₂Fe₁₄B?

**Answer:**

No. The Stage 5 documents explicitly say the magnetic explanation is untested and not established.

Key points from AlloyDBStage5.md:

- **It is a hypothesis, not a finding.** The Nd₂Fe₁₄B section states: "A hypothesis, not a finding. The two magnetic compounds (Fe₃Si, Fe₂B) have slopes of about +10 to +12, the seven non-magnetic ones average −1.2, and Nd₂Fe₁₄B points the same way. A magnetic contribution on the CALPHAD side that the SISSO temperature term does not contain would be one explanation."

- **It rests on two compounds and was not pre-registered.** The note says this explanation "was noticed after the result and rests on two compounds; testing it needs a new pre-registration with more magnetic compounds that have a CALPHAD description."

- **The cause of the drift is explicitly untested.** In the Limitations section, the note says the +15 slope "comes entirely from the temperature dependence of the SISSO term itself (slope +15.11 against +0.19 J mol⁻¹ atom⁻¹ K⁻¹ for the CALPHAD threshold); its physical cause is untested, a pre-registered calibration found no common slope that could correct it (Section 6), and nothing in the code compensates for it."

- **The calibration did not resolve it.** The pre-registered temperature calibration (27 November 2026) found no common slope that could be adopted. α = +1.56 J mol⁻¹ atom⁻¹ K⁻¹ (SD 6.72) improved the mean MAE by only 0.003 kJ mol⁻¹ atom⁻¹ against a required 1.5, so the correction was not adopted. The note also reports that six of nine compound slopes are positive and three negative, ranging from −7.3 to +11.9, so there is no common slope.

- **The drift is larger than any slope in the calibration set.** The note says the +15 of Nd₂Fe₁₄B "is larger than any slope in the set," and that the magnetic hypothesis would account for only about 3 of the 15 (with the reference-axis effect), per the Nd₂Fe₁₄B section.

In short, the Stage 5 note offers magnetic contributions as one candidate explanation, but it is not established. The note itself says it requires a new pre-registered test with more magnetic compounds.

**Retrieved (4.2 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage5.md |  | 0.8302 | The $+15$ of Nd$_2$Fe$_{14}$B is larger than any slope in the set.  | Quantity | Slope (J  |
| 2 | AlloyDBStage5.md |  | 0.8054 | # Temperature calibration of the SISSO term (27 November 2026)  **Question.** Does ${\Delt |
| 3 | AlloyDBStage5.md |  | 0.8021 | A magnetic contribution on the CALPHAD side that the SISSO temperature term does not conta |
| 4 | AlloyDBStage5.md |  | 0.7965 | Without the site group the closest entry is LaFe$_9$ ($\Delta G_f^{\mathrm{SISSO}}$ $=+14. |
| 5 | AlloyDBStage5.md |  | 0.7891 | **Outcome: the correction is not adopted.** $\alpha=+1.56$ J mol$^{-1}$ atom$^{-1}$ K$^{-1 |

## Q14

**Question:** How well did the Protocol Paper's Nd–Fe–B and Al–Fe–Mn ensemble thresholds agree with new calorimetric measurements, and did both systems pass Gates G1–G3?

**Answer:**

The excerpts do not answer this. They contain no new calorimetric measurements and no comparison of the Nd–Fe–B or Al–Fe–Mn ensemble thresholds against calorimetry, so I can't say how well they agreed.

On the gates, the excerpts say that Nd–Fe–B and Al–Fe–Mn "were computed before the gate procedure was adopted, so they are not gated. We do not apply the gates to them afterwards, because criteria chosen after the results are known would not be a test" (AlloyDBStage4A.md). So neither system received a G1, G2 or G3 verdict, and it would be wrong to call either one a pass or a fail.

The excerpts do give some related Nd–Fe–B and Al–Fe–Mn information:

- **Nd–Fe–B survival:** The library has 3 × 7 × 4 = 84 combinations, and 78 survive the edge check (AlloyDBStage4.md). The six excluded combinations deviate by at most 6.2 J mol⁻¹ from the 1 J mol⁻¹ tolerance (AlloyDBStage4.md).
- **Nd–Fe–B thresholds against ternary assessments:** Hallemans 1995 and Chen 2019 are compared with the ensemble distribution (AlloyDBStage4.md). At 1000 K, Hallemans 1995 gives −7.92, Chen 2019 gives −8.05, the ensemble median is −7.88, and the ensemble range is −8.28 to −7.47 kJ mol⁻¹ per mole of atoms. These are CALPHAD comparisons, not calorimetric ones.
- **Al–Fe–Mn survival:** Al–Fe–Mn's 54 % survival is cited as a comparison point in the Ni–Mn–Sn section (AlloyDBStage4A.md).
- **Al–Fe–Mn prediction:** The excerpts mention an Al–Fe–Mn prediction that was entered in the ledger as failed. The low tail of the distribution comes from combinations using the Al–Mn file 99Liu-LB, which contains a bcc/B2 solution phase (AlloyDBStage4A.md). The excerpt does not say what the prediction was compared against.

The excerpts also don't name the "Protocol Paper," so I can't confirm which document you mean. The calorimetric comparison may be in a source that isn't included here.

**Retrieved (7.3 s):**

| # | Source | Section | Score | Starts with |
|---|---|---|---|---|
| 1 | AlloyDBStage4.md |  | 0.842 | We also screened the NIMS Nd-mag-STAM multicomponent database as a cross-check; its report |
| 2 | AlloyDBStage4A.md |  | 0.8251 | For Ni–Mn–Sn the same threshold is tested against measured transformation temperatures. Fo |
| 3 | AlloyDBStage4.md |  | 0.8237 | For both assessments the native Nd$_2$Fe$_{14}$B phase was suppressed so that the computed |
| 4 | AlloyDBStage4.md |  | 0.8165 | They identify `FeB-19Wit` as the only Fe–B assessment that models boron as purely intersti |
| 5 | AlloyDBStage4A.md |  | 0.8159 | We observed 31. In the combinations with Al–Mn file 99Liu-LB the competitor contains a bcc |
