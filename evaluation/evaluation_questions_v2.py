"""Held-out test set of 14 benchmark questions (v2.0) — zero overlap with v1.0."""

EVALUATION_DATA: list[dict[str, str]] = [
    {   # T1 - A. Exact factual retrieval (AlloyDBStage1.md)
        "question": "What two independent defects were found when Stage 1's original "
                    "mixing-enthalpy (Delta H_mix) table was cross-checked against Takeuchi "
                    "and Inoue, and how does the revised implementation handle untabulated "
                    "element pairs?",
        "ground_truth": "Cross-checking all 40 original pairs against Takeuchi and Inoue (2005) "
                        "found that four pairs had the wrong sign (including Fe-Nd) and that "
                        "the regular-solution formula omitted the factor-of-four scaling "
                        "(Omega_ij = 4 * Delta H_mix_AB). The old code also defaulted silently "
                        "to zero for missing pairs; the revised version applies the x4 factor "
                        "explicitly and raises IncompletePairDataError for untabulated pairs, "
                        "which the CLI and GUI catch by skipping screening and leaving the "
                        "affected columns NULL.",
    },
    {   # T2 - A. Exact factual retrieval (AlloyDBStage2.md)
        "question": "How was the Stage 2 XRD pipeline validated against NIST SRM 660b (LaB6), "
                    "what lattice parameter did it obtain versus the certified value, and "
                    "what parts of the laboratory workflow does that check not test?",
        "ground_truth": "It was run on a synchrotron diffraction pattern of NIST SRM 660b (LaB6) "
                        "at wavelength 0.738012 A, where fit R^2 rose from 0.91 to 0.998 and "
                        "the lattice parameter converged by the twelfth peak (2theta ~ 35.8 deg) "
                        "to 4.1568 A, within 0.0001 A (3 parts in 10^5) of the certified "
                        "4.15691(8) A at 22.5 C. Because synchrotron radiation is monochromatic "
                        "and wavelengths are commonly calibrated against LaB6 itself, the check "
                        "is not an independent test of absolute accuracy and does not exercise "
                        "the laboratory diffractometer's Kalpha1/Kalpha2 wavelength table or "
                        "Rachinger stripping.",
    },
    {   # T3 - A. Exact factual retrieval (AlloyDBStage2.md)
        "question": "In the Stage 2 VSM pipeline, why does the shearing correction leave "
                    "coercivity H_c unchanged while leaving stored remanence M_r below the "
                    "intrinsic value, and what difference did that cause for sample HD336?",
        "ground_truth": "The shearing correction H_int = H_applied - N*M shifts each point "
                        "proportionally to M, so H_c is strictly unchanged because M = 0 at "
                        "the coercivity crossing. Intrinsic remanence lies at zero internal "
                        "field (H_applied = N*M_r > 0), whereas the pipeline stores the "
                        "apparent remanence read at H_applied = 0, which is lower by roughly "
                        "chi*N / (1 + chi*N). For HD336 (N = 0.394), intrinsic remanence at "
                        "H_applied = 5181 Oe is 11.230 emu (J_r = 1.314 T) versus the stored "
                        "11.094 emu (1.298 T), or 1.2 % higher (chi ~ 0.03).",
    },
    {   # T4 - A. Exact factual retrieval (AlloyDBStage3.md)
        "question": "In the Stage 3 RAG advisor benchmark across the 39 scored questions, how "
                    "did switching from all-MiniLM-L6-v2 to bge-m3 change hit@5, MRR, and "
                    "wrong-or-missing answers, and why did all-MiniLM-L6-v2 fail so often?",
        "ground_truth": "Switching to bge-m3 raised hit@5 from 0.10 (4/39) to 0.51 (20/39, "
                        "McNemar p ~ 1e-4), raised MRR from 0.07 to 0.40, and cut "
                        "wrong-or-missing answers from 19 to 7 (Russian-source hit@5 rose from "
                        "0/7 to 5/7). all-MiniLM-L6-v2 failed because its 256-token limit "
                        "silently truncated 400-word chunks (median 592-631 tokens), leaving "
                        "59-62 % of each chunk unembedded (28 of 39 gold phrases lay past "
                        "token 256), and because it was trained on English while roughly a "
                        "tenth of the corpus (7,005 of 72,530 chunks) is in Russian.",
    },
    {   # T5 - B. Cross-document synthesis (Stage 1 + Stage 2 + Stage 3)
        "question": "How does the PostgreSQL database schema expand from Stage 1 to Stage 2 "
                    "(table counts and where SEM results are stored), and how are "
                    "literature_sources and Stage 3 RAG advisor outputs handled in the "
                    "database?",
        "ground_truth": "Stage 1 had 8 tables centered on samples; Stage 2 adds 9 new tables "
                        "(2 for XRD: xrd_peaks and xrd_features, and 7 for VSM) for 17 tables "
                        "in total. SEM has no dedicated tables and stores its results as rows "
                        "in properties under characterization. The literature_sources table has "
                        "no foreign key to literature_checks or any other table yet (linking "
                        "is deferred to Stage 3 future work). Stage 3 RAG advisor outputs are "
                        "deliberately not stored in the database; they are regenerated on each "
                        "request so advice improves automatically as the corpus grows.",
    },
    {   # T6 - B. Cross-document synthesis (AlloyDBStage4.md + AlloyDBStage4A.md)
        "question": "In the Stage 4 / Protocol Paper work, what two unrelated software causes "
                    "independently reduced the Al-Fe-Mn survivor count from 78 to 75, and "
                    "what environment-qualification rule was adopted in response?",
        "ground_truth": "First, eight parallel workers wrote to the same shared intermediate "
                        "filename in tdb_merge.py (fixed by adding a tag argument so each "
                        "combination writes its own file). Second, a newer pycalphad version "
                        "(0.12.0 in a cloud container instead of 0.11.2) reported ordered and "
                        "disordered phase labels differently at energy differences of 1 J/mol "
                        "or less (164 of 439 mismatches), giving 75 of 144 survivors. In "
                        "response, the protocol fixes an environment of record (pycalphad "
                        "0.11.2, numpy 2.5.3) and requires reproducing a known survival count "
                        "combination by combination before running any new system.",
    },
    {   # T7 - B. Cross-document synthesis (Stage 4 + Supplementary S1 + Supplementary S2)
        "question": "Why is the NIMS Nd-mag-STAM database excluded as a third independent "
                    "ternary reference for Nd2Fe14B, and in the diagnostic sequence for the "
                    "six FeB-19Wit merge failures, which two alternative hypotheses were "
                    "rejected and what remained when only the four added Fe-B parameters "
                    "were removed?",
        "ground_truth": "Nd-mag-STAM reproduces Hallemans 1995 (ternary) to within 1e-4 kJ/mol "
                        "at every temperature (-8.7757 kJ/mol at 800 K), confirming it inherits "
                        "its Fe-Nd-B subsystem from Hallemans 1995 rather than being "
                        "independent. The two rejected hypotheses for the FeB-19Wit failures "
                        "were the extra MB_B33 mono-boride polymorph (all six combinations with "
                        "NdB-95Hal-LB or NdB-98Che pass) and silent introduction/redefinition "
                        "of GBCCBB/GHCPBB (no Nd-B parameter references them). Removing only "
                        "the four added Fe-B parameters still left a 2.5 J/mol residual; only "
                        "restoring FeB-19Wit's original constituents reduced the deviation to "
                        "0.0 J/mol.",
    },
    {   # T8 - C. Stage 5 contract mechanics (AlloyDBStage5.md)
        "question": "In Stage 5, what numerical thresholds separate an exact_match from a "
                    "nearest_prototype, when is Euclidean distance displayed alongside "
                    "grouped distance, and what happened for La7.1Fe82.1Si10.8 when site "
                    "grouping (FE,SI) was not enabled?",
        "ground_truth": "An exact_match requires composition distance <= 5e-4. A "
                        "nearest_prototype must contain the target's minority element(s) within "
                        "0.03 (elements below 3 at.% are dopants and never anchor; the smallest "
                        "remaining element anchors only if <= 25 at.%) and lie within distance "
                        "0.16. With site groups, Euclidean "
                        "distance is displayed next to grouped distance whenever they differ by "
                        "more than 0.005. Without the FE,SI site group, the closest entry for "
                        "La7.1Fe82.1Si10.8 is LaFe9 (Delta G_f_SISSO = +14.5 kJ/mol-atom at "
                        "800 K, band -1.77, margin +16.3, metastable_above_band), which is not "
                        "a useful stand-in.",
    },
    {   # T9 - C. Technical mechanics (AlloyDBStage4A.md)
        "question": "In the Protocol Paper's Al-Fe-Mn study (144 combinations), how do the 66 "
                    "rule-v2 failures break down between label artefacts and genuine merge "
                    "failures, how does rule v3 change survival and the median, and why did "
                    "the pre-run prediction of at most 24 distinct threshold values at 800 K "
                    "fail?",
        "ground_truth": "Of the 66 failures, 25 are a label artefact (two descriptions of the "
                        "same ordered bcc phase with identical energy reported under different "
                        "names) and 41 are genuine merge failures: 23 from a different fcc Fe "
                        "Curie temperature, 6 from a spuriously stable ordered fcc phase on "
                        "another edge, 6 from a bcc/B2 vacancy model creating a phantom phase "
                        "on the Fe-Mn edge, and 6 from conflicting disordered-to-ordered phase "
                        "links causing solver breakdown. Rule v3 raises survival from 78 to 103 "
                        "of 144 while its median agrees with rule v2 to 4 J/mol. The prediction "
                        "of at most 24 distinct values failed because 31 were observed: with "
                        "Al-Mn file 99Liu-LB, the competing assemblage contains a bcc/B2 "
                        "solution phase so the Fe-Mn file matters.",
    },
    {   # T10 - C. Technical mechanics (AlloyDBStage4B.md)
        "question": "In the La-Fe-Si reconstruction of Feng et al. (2023), why could phases "
                    "tau3-tau6 not be reconstructed even after fixing the three sign errors, "
                    "and what happened to the driving-force descriptor D when B2/D03 Fe-Si "
                    "ordering from Ohnuma et al. was activated?",
        "ground_truth": "tau3-tau6 remain unreconstructed because their reference terms and "
                        "site ratios are not printed in the paper. Testing three readings of "
                        "the missing convention on the 21 alloys of Table 6 at 1373 K either "
                        "left the phases unstable (0/12 tau found; tau5 and tau4 lay 53 and 28 "
                        "kJ/mol-atom above the hull) or broke the diagram with tau4 taking over "
                        "(0/21 exact matches, Jaccard 0.19). Activating B2/D03 ordering from "
                        "FeSi-12Ohn left D unchanged at 14 of 15 conditions (differing by "
                        "+3.7 J/mol-atom at x = 1.4, 1200 C) because the competing bcc phase "
                        "holds only 3.7-8.2 at.% Si, well below the ordered region (zero "
                        "ordering energy up to 15 at.% Si).",
    },
    {   # T11 - D. Multi-part compound query (Stage 2 SEM + Stage 2 DB + Stage 3 CALPHAD)
        "question": "Why did the Stage 2 SEM pipeline keep phase-fraction thresholding "
                    "human-in-the-loop instead of automating Otsu thresholding, how was the "
                    "Stage 2 PostgreSQL migration to the home server verified, and why does "
                    "the Stage 3 CALPHAD web advisor's status label track FE17ND2 instead of "
                    "Nd2Fe14B?",
        "ground_truth": "Automatic Otsu thresholding failed in sample-dependent ways: on a "
                        "Tescan image, Kerr microscopy showed the apparent texture was real "
                        "magnetic-domain contrast rather than an artifact, so preprocessing is "
                        "automated while the operator sets the threshold with a live slider "
                        "(Otsu as starting suggestion). The PostgreSQL migration "
                        "(pg_dump/scp/pg_restore) was verified row by row across the 16 tables "
                        "then present (50 samples, 30 compositions, 170 XRD peaks, 92 "
                        "characterization records, 4 synthesis records, zero discrepancy) plus "
                        "a live write test from a client machine. The Stage 3 status label "
                        "tracks FE17ND2 because the binary-merged database cannot represent the "
                        "ternary phase Nd2Fe14B, so FE17ND2 serves as a heuristic for an "
                        "Fe-rich intermetallic with limited liquid even though it is an "
                        "unwanted phase in real magnets.",
    },
    {   # T12 - D. Multi-part compound query (Stage 3 RAG + Stage 3 CALPHAD + Stage 4B SEM)
        "question": "In Stage 3, how was the Russian-language retrieval gap in the RAG advisor "
                    "resolved, what caused the CALPHAD feasibility screen's 0.55-2.6 "
                    "kJ/mol-atom reference-energy error, and why could the dark phase in the "
                    "Stage 4B La(Fe,Si)13 micrographs not be identified as alpha-Fe?",
        "ground_truth": "LLM query translation was dropped after drifting into Chinese "
                        "characters on 5 of 44 queries and mistranslating technical terms; "
                        "instead, chunks are tagged by language and a fixed Russian query "
                        "template searches Russian chunks to add a fifth passage (finding the "
                        "gold passage for 5 of 7 English queries on Russian sources). The "
                        "0.55-2.6 kJ/mol-atom screen error occurred because the code built the "
                        "boron reference name as GHSERB instead of SGTE's GHSERBB, which "
                        "pycalphad silently evaluated to zero, omitting the boron reference "
                        "term. In Stage 4B, the dark phase could not be identified as alpha-Fe "
                        "because the electron beam was larger than the particles, so EDX could "
                        "not resolve them.",
    },
    {   # T13 - E. False-premise trap (AlloyDBStage2.md + AlloyDBStage5.md)
        "question": "What closed-circuit hysteresisgraph BH_max value confirmed the Stage 2 VSM "
                    "result of 332.6 kJ/m^3 for sample HD336, and what SISSO stability "
                    "verdicts did the frozen Stage 5 reports assign to Nd2Fe14B and "
                    "Al16Fe5Mn5?",
        "ground_truth": "Both premises are false. In Stage 2, no closed-circuit hysteresisgraph "
                        "measurement of the same specimen or direct reference BH_max cross-check "
                        "was performed; 332.6 kJ/m^3 was only compared against the commercial "
                        "NdFeB range (320-430 kJ/m^3) and the Aharoni factor (330.9 kJ/m^3), "
                        "and stored BH_max values remain provisional. In Stage 5, the SISSO "
                        "overlay was not run for the frozen ensemble reports: Al16Fe5Mn5 has no "
                        "SISSO overlay at all (planned work), and while an exploratory "
                        "non-frozen 23 November run classified Nd2Fe14B (mp-5182) as "
                        "metastable_above_band (margin +5.8 kJ/mol-atom at 800 K), it is not "
                        "part of the frozen files.",
    },
    {   # T14 - E. Abstention / negative-evidence trap (Stage 2 + Stage 3 + Stage 4B)
        "question": "According to the corpus, what accuracy did the machine-learning "
                    "property-prediction model achieve on Stage 2's fixed-width feature "
                    "tables, and what did Feng et al. reply when asked for the original "
                    "La-Fe-Si TDB file?",
        "ground_truth": "No machine-learning property-prediction model has been trained or "
                        "evaluated yet: Stages 2 and 3 explicitly state that a large enough "
                        "dataset has not been collected (~50 samples at migration) and ML "
                        "training on the fixed-width feature tables is deferred to future work. "
                        "Regarding Feng et al. (2023), the corresponding authors were contacted "
                        "on 23 November 2026 for the original database file and, at the time of "
                        "writing, had sent only an automatic acknowledgement.",
    },
]