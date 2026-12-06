"""The 14 benchmark questions with ground truths from RAG_Benchmark_Questions.md (v1.0).

Keep the numbering: `python evaluate.py --only 1` runs question 1 only (test it with one
question first, it saves API credits). The category letter matches the benchmark file.
"""

EVALUATION_DATA: list[dict[str, str]] = [
    {   # Q1 - A. Exact factual retrieval
        "question": "Which three public computational-materials databases does AlloyDB Stage 1 "
                    "cross-reference automatically, and what are the five engineering findings "
                    "documented in the paper?",
        "ground_truth": "AlloyDB Stage 1 cross-references Materials Project, OQMD and Alexandria. "
                        "The five engineering findings are four defects in the authors' own code "
                        "(a silent parsing ambiguity, a dependency-breaking partial edit, a "
                        "numeric-type database bug and a credential-hygiene gap) plus one "
                        "dependency-level rejection: a third-party database client (AFLOW) "
                        "discarded after it was found to corrupt results silently.",
    },
    {   # Q2 - A
        "question": "In the Nd2Fe14B binary CALPHAD ensemble, how many of the 84 combinations "
                    "survived the strict 1 J/mol edge check, which assessment caused all six "
                    "failures, and how much does re-admitting them shift the median and range?",
        "ground_truth": "78 of 84 combinations (92.9 %) survived, from 3 Fe-Nd x 7 Fe-B x 4 Nd-B "
                        "assessments. All six failures involve FeB-19Wit (Witusiewicz 2019, the "
                        "only Fe-B assessment treating boron as purely interstitial, whose "
                        "sublattice model is altered by the merge) paired with NdB-19Che or "
                        "NdB-16Zho-corrected; the worst deviation is 6.2 J/mol at one test point. "
                        "Re-admitting them leaves the minimum and maximum unchanged at all eight "
                        "temperatures and shifts the median by at most 0.07 kJ/mol-atom "
                        "(for example -8.76 to -8.69 at 1600 K).",
    },
    {   # Q3 - A
        "question": "When reconstructing Feng et al. (2023) for La-Fe-Si from Table 5, which "
                    "phases had transcription sign errors, and what defect caused the spurious "
                    "+84.7 kJ/mol-atom driving force?",
        "ground_truth": "The working copy had three sign errors, in the tau4, tau5 and tau6 rows, "
                        "and none in the cubic and tetragonal 1:13 phases tau1 and tau2. The "
                        "spurious +84.7 kJ/mol-atom driving force (true value 1.76) was caused by "
                        "a defect in the authors' own merge builder, which dropped the "
                        "pure-element terms; it was not caused by the transcription errors.",
    },
    {   # Q4 - A
        "question": "Why did Ni-Mn-Sn fail the pre-registered gates, and what exact parameter "
                    "conflict explains 112 of the 130 combination failures?",
        "ground_truth": "All three gates failed: G1 survival 24 of 154 (16 %, bar at least 40); "
                        "G2 lineages Mn-Ni 3, Ni-Sn 1, Mn-Sn 2 (bar at least 2 per edge); G3 "
                        "S/N = 1.35 at 1000 K (S = 1.29, N = 0.96, bar S >= 2N). 112 of the 130 "
                        "failures come from incompatible fcc Sn lattice stabilities: eight Ni-Sn "
                        "files use the 89Fec value (+GHSERSN + 5510 - 8.46*T), while three Ni-Sn "
                        "files (99Gho, 03Mie, 05Liu) and both Mn-Sn files use the 91Din value "
                        "(+GHSERSN + 4150 - 5.2*T); they differ by 1360 - 3.26*T J/mol, about "
                        "1.2 kJ/mol of Sn at 800 K.",
    },
    {   # Q5 - A
        "question": "In the Cr-Fe-Ni Pilot-M study, which gates passed, which failed, and does "
                    "the outcome show that sigma-phase sublattice conventions do not matter?",
        "ground_truth": "G1 passed (81 of 288, 28 %, bar at least 60) and G2 passed (15 / 15 / 17 "
                        "survivors for the best file per class A / B / C, bar at least 5). G3 "
                        "failed: 0 of 81 survivors had S > 0.05 kJ/mol-atom at 900 K (bar at least "
                        "80 %). It does not show that conventions do not matter: the question "
                        "remains unanswered, not answered 'no'. Adding 10 at.% Ni brings in fcc "
                        "and removes sigma at Cr 0.45 / Fe 0.45 / Ni 0.10 (bcc + fcc or L12 in "
                        "77 of 81 survivors), whereas sigma is stable on binary Cr-Fe "
                        "(S = 0.04-0.58 kJ/mol-atom).",
    },
    {   # Q6 - B. Cross-document disambiguation
        "question": "Why does Al-Fe-Mn have 78/144 survivors in the Protocol Paper but 313/594 "
                    "survivors in the Stage 5 Technical Note, and can those two survival counts "
                    "be compared directly?",
        "ground_truth": "They cannot be compared directly. The Protocol Paper (Stage 4) restricted "
                        "the file set by hand, among other rules to files carrying the sublattice "
                        "model of the target phase (4 x 6 x 6 = 144 combinations, 78 survivors, "
                        "54 %). Stage 5 applied only its general audit exclusion rules to a larger "
                        "collection (11 x 9 x 6 = 594, after excluding two third-generation Fe-Mn "
                        "files, 313 survivors, 53 %) and let the edge check decide.",
    },
    {   # Q7 - B
        "question": "Where does the earlier Stage 3 Nd2Fe14B threshold (-9.2 kJ/mol-atom at "
                    "800 K) sit relative to the 78-survivor ensemble and the two full ternary "
                    "assessments (Hallemans 1995 and Chen 2019)?",
        "ground_truth": "The Stage 3 value of -9.2 kJ/mol-atom sits near the more-negative extreme "
                        "of the 78-survivor ensemble at 800 K (range -9.26 to -8.33, median -8.79, "
                        "spread 0.94 kJ/mol-atom). Both full ternaries fall inside the range: "
                        "Hallemans 1995 coincides with the median to within 0.01 kJ at 800 K and "
                        "Chen 2019 is at -9.10. From 1200 K upward both ternaries sit on the "
                        "less-negative side of the median (Chen 2019 at the 81st-87th percentile "
                        "at 1375-1600 K).",
    },
    {   # Q8 - B
        "question": "Compare how variance attribution across binary edges, temperature trend of "
                    "the spread, and placement of full ternary assessments differ between "
                    "Nd-Fe-B and Al-Fe-Mn.",
        "ground_truth": "Variance attribution: in Nd-Fe-B the dominant edge switches with "
                        "temperature (Fe-Nd 51 % at 800 K, Fe-B 36-67 % from 1000 K upward); in "
                        "Al-Fe-Mn the Al-Mn edge dominates at 94-99 % at every temperature because "
                        "model-class filtering collapsed Al-Fe to one lineage. Spread: grows in "
                        "Nd-Fe-B (0.94 to 2.35 kJ) but shrinks in Al-Fe-Mn (1.53 to 0.26 kJ). Full "
                        "ternaries: above the median from 1200 K in Nd-Fe-B, but in the low tail in "
                        "Al-Fe-Mn (10th percentile at 800 K, below the whole ensemble at 1200 K); "
                        "the placement does not transfer between systems.",
    },
    {   # Q9 - C. Stage 5 contract mechanics
        "question": "How does Stage 5 classify a nearest_prototype such as LaFe9Si4 (mp-662529) "
                    "for target La7.1Fe82.1Si10.8, and why did earlier displays show a "
                    "-19.9 kJ/mol-atom margin instead of -4.55?",
        "ground_truth": "A nearest_prototype never receives a stability class at the target "
                        "composition: the row is prototype_indicative_only (comparable = FALSE) and "
                        "the CALPHAD band is re-evaluated at the prototype's own composition "
                        "(verdict_at_prototype). For LaFe9Si4 (Euclidean distance 0.252, SISSO "
                        "value -37.68 at 800 K) the band at its own composition is -33.13 "
                        "[-35.06, -31.21], margin -4.55, stable to 1300 K and borderline from "
                        "1375 K. The earlier -19.9 margin was a composition-mismatch artifact that "
                        "compared the prototype with the band at the target composition (-17.78).",
    },
    {   # Q10 - C
        "question": "Does the merge order of binary TDB files affect Stage 5 survival counts? "
                    "Give the concrete example reported in the Technical Note.",
        "ground_truth": "Yes. On conflicting parameters the first file wins, so the merge order is "
                        "part of the specification. On the same Nd-Fe-B data, the order "
                        "Fe-Nd > B-Fe > B-Nd gives 78/84 survivors, whereas alphabetical order "
                        "gives only 52/84.",
    },
    {   # Q11 - C
        "question": "What was the result of the pre-registered 27 November SISSO "
                    "temperature-slope calibration on nine binary intermetallics, why was the "
                    "correction rejected, and what dominated the residuals?",
        "ground_truth": "The correction was not adopted. The unweighted mean slope was "
                        "alpha = +1.56 J/(mol atom K) (SD 6.72; slopes from -7.31 to +11.87, six "
                        "positive and three negative). The mean MAE fell only from 3.715 to "
                        "3.712 kJ/mol-atom, a gain of 0.003 against the required 1.5, and the "
                        "worst single-compound worsening was 0.666. The residuals were dominated "
                        "by a constant offset, not a slope (mean absolute residual 2.8 kJ at 800 K; "
                        "CoSi at -9 to -12 kJ across the whole grid).",
    },
    {   # Q12 - D. Negative results and ceilings
        "question": "Why are 1450 K and 1600 K excluded from screening conclusions for Nd2Fe14B, "
                    "and what were the outcomes of the La-Fe-Si driving-force descriptor test and "
                    "the three tau1/tau2 re-optimisation attempts?",
        "ground_truth": "Above 1375 K the competing assemblage melts (median liquid fraction 0.67 "
                        "at 1450 K and 1.00 at 1600 K; Nd2Fe14B decomposes peritectically near "
                        "1453 K), so the threshold compares a hypothetical solid with a melt. The "
                        "La-Fe-Si descriptor test gave Spearman rho = -0.457, the predicted sign "
                        "but short of the registered -0.5, so it is inconclusive. All three "
                        "sequential tau1/tau2 re-optimisations failed their acceptance criteria; "
                        "the sign-corrected Feng et al. (2023) description remains the best "
                        "available.",
    },
    {   # Q13 - E. Abstention and traps
        "question": "According to the Stage 5 Technical Note, is it established that missing "
                    "magnetic terms in SISSO cause the +15 J/(mol atom K) slope drift seen in "
                    "Nd2Fe14B?",
        "ground_truth": "No. It is explicitly labelled 'a hypothesis, not a finding': it was "
                        "noticed after the calibration result and rests on only two magnetic "
                        "compounds (Fe3Si +11.87, Fe2B +10.37, against seven non-magnetic "
                        "compounds averaging -1.2). Testing it requires a new pre-registration "
                        "with more magnetic compounds.",
    },
    {   # Q14 - E
        "question": "How well did the Protocol Paper's Nd-Fe-B and Al-Fe-Mn ensemble thresholds "
                    "agree with new calorimetric measurements, and did both systems pass Gates "
                    "G1-G3?",
        "ground_truth": "Both premises are false. The Protocol Paper generated no new experimental "
                        "data, and the Nd-Fe-B and Al-Fe-Mn thresholds were not compared with "
                        "calorimetric measurements. Gates G1-G3 were not applied to Nd-Fe-B or "
                        "Al-Fe-Mn: both were computed before the gate procedure was adopted, and "
                        "applying criteria after seeing the results would not be a valid test.",
    },
]
import os
if os.getenv("QUESTION_SET") == "v2":
    from evaluation.evaluation_questions_v2 import EVALUATION_DATA  # noqa: F811  held-out set