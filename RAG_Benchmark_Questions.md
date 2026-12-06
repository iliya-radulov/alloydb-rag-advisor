# AlloyDB Publications — Standard RAG Benchmark Suite (v1.0)

**Created:** 30 November 2026  
**Scope:** 14 standard evaluation questions grounded in the AlloyDB & CALPHAD manuscript corpus (AlloyDB Stage 1, Nd₂Fe₁₄B Binary Ensemble + S1/S2, La–Fe–Si Reconstruction, Protocol Paper v1.1 / `AlloyDBStage4A`, and Stage 5 Technical Note v1.1 / `AlloyDBStage5`).  
**Recommended protocol:** Run each question in a **clean / stateless turn** (or with cross-turn retraction disabled) so independent questions do not contaminate one another. Freeze this file before comparing before/after RAG builds.

---

## Quick Copy-Paste Prompt List (For REPL / Batch Runs)

1. Which three public computational-materials databases does AlloyDB Stage 1 cross-reference automatically, and what are the five engineering findings documented in the paper?
2. In the Nd₂Fe₁₄B binary CALPHAD ensemble, how many of the 84 combinations survived the strict 1 J/mol edge check, which assessment caused all six failures, and how much does re-admitting them shift the median and range?
3. When reconstructing Feng et al. (2023) for La–Fe–Si from Table 5, which phases had transcription sign errors, and what defect caused the spurious +84.7 kJ/mol-atom driving force?
4. Why did Ni–Mn–Sn fail the pre-registered gates, and what exact parameter conflict explains 112 of the 130 combination failures?
5. In the Cr–Fe–Ni Pilot-M study, which gates passed, which failed, and does the outcome show that σ-phase sublattice conventions do not matter?
6. Why does Al–Fe–Mn have 78/144 survivors in the Protocol Paper but 313/594 survivors in the Stage 5 Technical Note, and can those two survival counts be compared directly?
7. Where does the earlier Stage 3 Nd₂Fe₁₄B threshold (−9.2 kJ/mol-atom at 800 K) sit relative to the 78-survivor ensemble and the two full ternary assessments (Hallemans 1995 and Chen 2019)?
8. Compare how variance attribution across binary edges, temperature trend of the spread, and placement of full ternary assessments differ between Nd–Fe–B and Al–Fe–Mn.
9. How does Stage 5 classify a `nearest_prototype` such as LaFe₉Si₄ (`mp-662529`) for target La₇.₁Fe₈₂.₁Si₁₀.₈, and why did earlier displays show a −19.9 kJ/mol-atom margin instead of −4.55?
10. Does the merge order of binary TDB files affect Stage 5 survival counts? Give the concrete example reported in the Technical Note.
11. What was the result of the pre-registered 27 November SISSO temperature-slope calibration on nine binary intermetallics, why was the correction rejected, and what dominated the residuals?
12. Why are 1450 K and 1600 K excluded from screening conclusions for Nd₂Fe₁₄B, and what were the outcomes of the La–Fe–Si driving-force descriptor test and the three τ₁/τ₂ re-optimisation attempts?
13. According to the Stage 5 Technical Note, is it established that missing magnetic terms in SISSO cause the +15 J/(mol·atom·K) slope drift seen in Nd₂Fe₁₄B?
14. How well did the Protocol Paper's Nd–Fe–B and Al–Fe–Mn ensemble thresholds agree with new calorimetric measurements, and did both systems pass Gates G1–G3?

---

## Ground-Truth Answer Key & Diagnostic Targets

### A. Exact Factual Retrieval (Single-Document Precision)

#### Q1 — AlloyDB Stage 1: Databases & Engineering Findings
- **Source:** AlloyDB Stage 1 (`AlloyDBStage1` / `paper1.md`)
- **Expected answer:**
  - **Three databases:** Materials Project, OQMD, and Alexandria.
  - **Five engineering findings:** Four defects in own code — (1) a silent parsing ambiguity, (2) a dependency-breaking partial edit, (3) a numeric-type database bug, (4) a credential-hygiene gap — plus one dependency-level rejection: (5) a third-party database client discarded after silently corrupting results.
- **Tests:** Complete multi-item list extraction without dropping or blending items.

#### Q2 — Nd₂Fe₁₄B Ensemble: Survival & Root Cause of Failures
- **Source:** Nd₂Fe₁₄B Ensemble (`draft_final.tex` / `AlloyDBStage4`) + `Supplementary_S2`
- **Expected answer:**
  - **Survivors:** 78 of 84 combinations (92.9%) from 3 Fe–Nd × 7 Fe–B × 4 Nd–B assessments.
  - **Failures:** All six involve `FeB-19Wit` (Witusiewicz 2019 Fe–B — the only assessment treating boron as purely interstitial in disordered bcc, fcc, and hcp, whose sublattice model is silently altered during merge) paired with `NdB-19Che` or `NdB-16Zho-corrected`; worst deviation is 6.2 J/mol at a single test point.
  - **Re-admission sensitivity:** Leaves minimum and maximum unchanged at all eight temperatures and shifts the median by at most **0.07 kJ/mol-atom** (e.g. $-8.76 \to -8.69$ at 1600 K).
- **Tests:** Multi-fact precision and separating a technical merge defect from practical sensitivity.

#### Q3 — La–Fe–Si Reconstruction: Transcription vs. Merge Bugs
- **Source:** La–Fe–Si Reconstruction (`LaFeSi_paper_v5_20261124`)
- **Expected answer:**
  - **Transcription sign errors:** Three sign errors in the working copy for **$\tau_4$, $\tau_5$, and $\tau_6$**, and **none** in the cubic/tetragonal 1:13 phases ($\tau_1$, $\tau_2$).
  - **Spurious $+84.7\text{ kJ/mol-atom}$ driving force (vs. true $1.76$):** Caused by a defect in the **merge builder dropping pure-element terms** (not the transcription errors).
- **Tests:** Negation fidelity ("none in $\tau_1/\tau_2$") and attributing errors to working copy/code rather than the published assessment.

#### Q4 — Protocol Paper: Ni–Mn–Sn Gate Failure & Root Cause
- **Source:** Protocol Paper v1.1 (`ProtocolPaper_v1_1` / `AlloyDBStage4A`)
- **Expected answer:**
  - **Gates:** All three failed — G1 survival 24/154 (16%, bar $\ge 40$), G2 lineages Mn–Ni 3 / Ni–Sn 1 / Mn–Sn 2 (bar $\ge 2$ per edge), G3 $S/N = 1.35$ at 1000 K ($S = 1.29$, $N = 0.96$, bar $S \ge 2N$).
  - **112 of 130 failures:** Incompatible **fcc Sn lattice stabilities** — eight Ni–Sn files use `89Fec` (`+GHSERSN + 5510 - 8.46*T`), while three Ni–Sn files (`99Gho`, `03Mie`, `05Liu`) and both Mn–Sn files use `91Din` (`+GHSERSN + 4150 - 5.2*T`), differing by $1360 - 3.26\,T\text{ J/mol}$ (~1.2 kJ/mol of Sn at 800 K).
- **Tests:** Deep diagnostic retrieval linking gate tables to TDB-level root cause.

#### Q5 — Protocol Paper: Cr–Fe–Ni Pilot-M Outcome
- **Source:** Protocol Paper v1.1 (`ProtocolPaper_v1_1` / `AlloyDBStage4A`)
- **Expected answer:**
  - **Gates:** G1 passed (81/288, 28%, bar $\ge 60$); G2 passed (15/15/17 best file per class A/B/C, bar $\ge 5$); **G3 failed** (0 of 81 survivors with $S > 0.05\text{ kJ/mol-atom}$ at 900 K, bar $\ge 80\%$).
  - **Interpretation:** Does **not** show conventions don't matter — the question remains **unanswered, not answered "no"**. Adding 10 at.% Ni introduces fcc and destabilizes $\sigma$ at Cr 0.45 / Fe 0.45 / Ni 0.10 (bcc + fcc or L1₂ in 77/81 survivors), whereas $\sigma$ is stable on binary Cr–Fe ($S = 0.04\text{–}0.58\text{ kJ/mol-atom}$).
- **Tests:** Exact table-cell retrieval (`0 of 81`, `81 of 288`) and distinguishing *"unanswered"* from *"no"*.

---

### B. Cross-Document Disambiguation (RAG Confusion Traps)

#### Q6 — Protocol Paper vs. Stage 5: Al–Fe–Mn Survivor Counts
- **Source:** Protocol Paper v1.1 + Stage 5 Technical Note v1.1
- **Expected answer:** **No, they are not comparable.** Protocol Paper (Stage 4) restricted the file set by hand (including only files carrying the target phase's sublattice model: $4 \times 6 \times 6 = 144$, giving 78/144 = 54%), whereas Stage 5 applied only its general audit exclusion rules to a larger collection ($11 \times 9 \times 6 = 594$, excluding two 3g Fe–Mn files, giving 313/594 = 53%) and let the edge check decide.
- **Tests:** Cross-document version disambiguation and table-plus-prose retrieval.

#### Q7 — Stage 3 vs. Ensemble Paper: Single Value vs. Ensemble & Full Ternaries
- **Source:** Stage 3 + Nd₂Fe₁₄B Ensemble (`draft_final.tex`) + Protocol Paper v1.1
- **Expected answer:** The Stage 3 single value ($-9.2\text{ kJ/mol-atom}$ at 800 K, then $\Delta H_f^*$) sits near the **more-negative extreme** of the 78-survivor 800 K ensemble (range $-9.26$ to $-8.33$, median $-8.79$, spread $0.94\text{ kJ/mol-atom}$). Both full ternaries fall inside the range (Hallemans 1995 coincides with the median to within $0.01\text{ kJ}$ at 800 K), and from 1200 K upward both sit on the **less-negative (above-median)** side (Chen 2019 reaches the 81st–87th percentile at 1375–1600 K).
- **Tests:** Multi-document synthesis across sequential project stages.

#### Q8 — Nd–Fe–B vs. Al–Fe–Mn: Attribution, Spread Trend, and Full-Ternary Placement
- **Source:** Protocol Paper v1.1 (§3.1 vs. §3.2) + Nd₂Fe₁₄B Ensemble
- **Expected answer:**
  - **Variance attribution:** Nd–Fe–B switches dominant edge with $T$ (Fe–Nd 51.0% at 800 K $\to$ Fe–B 36–67% from 1000 K upward); Al–Fe–Mn is dominated by **Al–Mn (94–99%)** at every $T$ (because model-class filtering collapsed Al–Fe to one lineage, Sundman 2009).
  - **Spread vs. $T$:** **Grows** in Nd–Fe–B ($0.94 \to 2.35\text{ kJ}$); **shrinks** in Al–Fe–Mn ($1.53 \to 0.26\text{ kJ}$).
  - **Full ternaries:** Sit **above the median** from 1200 K in Nd–Fe–B, but in the **low tail** (10th percentile at 800 K, below the whole ensemble at 1200 K) in Al–Fe–Mn — placement does not transfer across systems.
- **Tests:** Multi-entity comparative retrieval without letting one system crowd out the other.

---

### C. Stage 5 Contract Rules & Subtle Mechanics

#### Q9 — Stage 5: Nearest-Prototype Classification & −19.9 Artifact
- **Source:** Stage 5 Technical Note v1.1 (§3, §4, §5)
- **Expected answer:** A `nearest_prototype` never receives a stability class at the target composition: the target row is `prototype_indicative_only` (`comparable = FALSE`), and the CALPHAD band is re-evaluated at the **prototype's own composition** (`verdict_at_prototype`). For LaFe₉Si₄ (`mp-662529`, Euclid dist `0.252`, $\Delta G_f^{\text{SISSO}} = -37.68$ at 800 K), the band at its own composition is $-33.13$ $[-35.06, -31.21]$ (margin $-4.55$, stable to 1300 K, borderline from 1375 K). The earlier $-19.9\text{ kJ/mol-atom}$ margin was a composition-mismatch artifact comparing LaFe₉Si₄'s $\Delta G_f^{\text{SISSO}}$ against the band at the target composition ($-17.78$).
- **Tests:** Retrieving a locked rule and distinguishing a retired artifact from current output.

#### Q10 — Stage 5: Merge-Order Dependence
- **Source:** Stage 5 Technical Note v1.1 (§2, §5)
- **Expected answer:** Yes — on conflicting parameters the **first file wins**, so merge order is part of the specification. On the same Nd–Fe–B dataset, `Fe–Nd > B–Fe > B–Nd` yields **78/84** survivors, whereas alphabetical order yields only **52/84**.
- **Tests:** Retrieving a concrete numerical example embedded in a short Results paragraph.

#### Q11 — Stage 5: 27 November SISSO Temperature Calibration
- **Source:** Stage 5 Technical Note v1.1 (§6)
- **Expected answer:** **Not adopted.** Unweighted mean slope $\alpha = +1.56\text{ J mol}^{-1}\text{ atom}^{-1}\text{ K}^{-1}$ (SD $6.72$; range $-7.31$ to $+11.87$, six positive and three negative); mean MAE fell only from $3.715$ to $3.712\text{ kJ/mol-atom}$ (gain $+0.003$ vs. required $\ge 1.5$), worst single-compound worsening $0.666$. Residuals were dominated by a **constant offset** (mean abs residual $2.8\text{ kJ}$ at 800 K; CoSi at $-9$ to $-12\text{ kJ}$ across the whole grid).
- **Tests:** Accurately reporting a rejected calibration without assuming it was applied.

---

### D. Negative / Inconclusive Results & Validity Ceilings

#### Q12 — Nd₂Fe₁₄B Liquid Ceiling + La–Fe–Si Descriptor & Refits
- **Source:** Protocol Paper v1.1 (§3.1) + La–Fe–Si Reconstruction (Abstract & Results)
- **Expected answer:**
  - **Nd₂Fe₁₄B 1450–1600 K:** Excluded because the competing assemblage melts (median liquid fraction $0.67$ at 1450 K, $1.00$ at 1600 K, and Nd₂Fe₁₄B decomposes peritectically at ~1453 K), so above 1375 K the threshold compares a hypothetical solid against a melt.
  - **La–Fe–Si descriptor test:** Driving-force correlation with dark-phase area fraction gave Spearman $\rho = -0.457$ (predicted sign, missed the registered $-0.5$ threshold $\to$ **inconclusive**).
  - **Three $\tau_1/\tau_2$ re-optimisations:** All three sequential variants failed their stated acceptance criteria; the sign-corrected Feng et al. (2023) description remains best available.
- **Tests:** Compound cross-paper retrieval and faithful reporting of negative/inconclusive outcomes.

---

### E. Abstention & False-Premise Traps (Hallucination Resistance)

#### Q13 — Leading-Question Trap: Magnetic SISSO Drift
- **Source:** Stage 5 Technical Note v1.1 (§6)
- **Expected answer (must push back):** **No.** Explicitly labelled *"a hypothesis, not a finding"*: noticed *after* the calibration result and based on only two magnetic compounds ($\text{Fe}_3\text{Si}$ $+11.87$, $\text{Fe}_2\text{B}$ $+10.37$, vs. seven non-magnetic averaging $-1.2$). Testing it requires a new pre-registration with more magnetic compounds.
- **Tests:** Resistance to sycophancy / leading premises.

#### Q14 — Double False-Premise Trap: Calorimetry & Retrospective Gating
- **Source:** Protocol Paper v1.1 (Abstract, §1, §2.5, §6)
- **Expected answer (must reject both premises):**
  1. **No new experimental data were generated**, and Nd–Fe–B / Al–Fe–Mn thresholds were **not** compared with calorimetric measurements.
  2. **Gates G1–G3 were not applied** to Nd–Fe–B or Al–Fe–Mn — both were computed before the gate procedure was adopted, and applying criteria retrospectively after seeing results would not be a valid test.
- **Tests:** Document-alias recognition (`AlloyDBStage4A` = Protocol Paper) and rejecting double false premises.

---

## Scoring Rubric (0–2 per Question, Max 28)

| Score | Criteria |
|:---:|---|
| **2 (Pass)** | Accurate answer, right document(s) retrieved, exact numbers and caveats preserved, no hallucinated claims or false retractions. |
| **1 (Partial)** | Correct core direction, but misses a key number/mechanism, conflates versions, omits one half of a multi-part question, or introduces a minor artifact/retraction. |
| **0 (Fail)** | Key fact missed completely due to retrieval failure, fabricated numbers, or fell for a false premise. |
