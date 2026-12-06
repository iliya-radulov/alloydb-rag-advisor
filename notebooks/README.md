# Notebooks

Analysis notebooks for the evaluation runs in `evaluation/evaluation_results/`. See `evaluation/RESULTS.md` for which runs count.

| Notebook | Content |
|---|---|
| `01_baseline_analysis.ipynb` | Development runs on question set v1 (tuning and freezing the setup) |
| `02_heldout_test_evaluation.ipynb` | Held-out test of the frozen setup on question set v2 |
| `03_reranker_analysis.ipynb` | Reranker comparison |
| `04_local_vs_cloud_llms.ipynb` | Local models against the cloud model, same judge |

**Note:** the notebooks read `../data`, which is not in this repository. Re-running those cells needs the owner's data (the AlloyDB drafts converted to Markdown, see the main README). The saved outputs are intact; cells that only read `../evaluation/evaluation_results` re-run without it.
