# RAG advisor (AlloyDB): a question-answering assistant for the AlloyDB research drafts

A small retrieval-augmented generation (RAG) system that answers questions about the AlloyDB research drafts (alloy synthesis data infrastructure and CALPHAD screening) and cites the source file for every fact. It runs with a cloud model (Claude) or a local model (Ollama), and comes with a benchmark of 14 questions, an automatic evaluation (RAGAS) and the saved results of every run.

**How it works:** Markdown documents are split by heading, embedded with `BAAI/bge-small-en-v1.5`, searched with dense + BM25 keyword search (hybrid), reranked with a cross-encoder, and the best 6 chunks (up to 9 when a question is split) go to the language model. Complex questions can be split into sub-questions first (query decomposition).

## Quick start without any API key (local model)

```bash
python3.12 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
ollama pull llama3.2        # needs the Ollama app from https://ollama.com
streamlit run app.py        # sidebar: "Upload PDF / MD / TXT" + "Local (Ollama)"
```

- The first run **downloads models from Hugging Face**: the embedding model (about 130 MB) and, by default, the reranker `bge-reranker-v2-m3` (over 2 GB). For a lighter start pick `cross-encoder/ms-marco-MiniLM-L-6-v2` or `Off` under "Reranker" in the sidebar. `ollama pull llama3.2` downloads about 2 GB.
- The AlloyDB documents are **not in this repository** (see Credits). Upload your own PDF, Markdown or text files in the app, or put `.md` files into a folder `data/` to use the built-in mode.
- With an API key: copy your keys into a file named `.env` (never commit it): `ANTHROPIC_API_KEY=...` for Claude, `GEMINI_API_KEY=...` for the Gemini judge. Terminal chat: `python main.py` (`LLM_PROVIDER=ollama python main.py` for the local model).

## Results

Question set v2 (14 questions, T1-T14), one run per row, **all four rows graded by the same judge** (`gemini-3.5-flash-lite`). Same retrieval pipeline; only the answering model differs. Scores are 0-1, higher is better.

Note: v2 was first a held-out test of the frozen 2e3 setup, but it was then also used to tune the retrieval and to choose the reranker of this pipeline. Absolute retrieval scores are therefore optimistic; the comparison between answering models on the same pipeline is still fair.

| Answering model | Faithfulness | Answer correctness | Factual recall | Context recall |
|---|---|---|---|---|
| Claude Haiku 5.5 (cloud) | 0.96 | 0.56 | 0.85 | 0.88 |
| Llama 3.2 3B (local) | 0.92 | 0.54 | 0.35 | 0.90 |
| Apertus 8B (local) | 0.79 | 0.52 | 0.49 | 0.86 |
| EuroLLM 9B (local) | 0.68 | 0.48 | 0.30 | 0.83 |

What this shows, plainly:

- **The local models do not yet beat the cloud model.** The cloud model is clearly ahead on factual recall (0.85 against 0.30-0.49: how many of the reference facts appear in the answer) and on faithfulness (0.96 against 0.68-0.92).
- Answer correctness is close (0.48-0.56) and context recall is about equal (0.83-0.90). Context recall measures the retrieved chunks, not the answer, so it says little about the model.
- The local runs used an 8,000-token context window (`LOCAL_CONTEXT_WINDOW` in `src/config.py`). Nine retrieved chunks plus the prompt come close to that limit, so part of the low factual recall may come from the window size, not only from model capacity.
- Caution: 14 questions, one run each, and a small judge model. Differences of a few hundredths are noise. Scores from different judges are not comparable; see [`evaluation/RESULTS.md`](evaluation/RESULTS.md) for every run, its judge, and which runs are development or failed.

Full write-up, with per-question scores and failure examples for each model: [`reports/2026-12-05_local_vs_cloud_report.md`](reports/2026-12-05_local_vs_cloud_report.md).

## Repository layout

| Path | Content |
|---|---|
| `app.py` | Streamlit web app (upload your own files, local or cloud model, retrieval switches) |
| `main.py` | Terminal chat |
| `src/` | Pipeline: configuration, index, hybrid retrieval, reranking, query decomposition |
| `evaluate.py`, `evaluation/` | RAGAS evaluation, question sets, all saved results |
| `RAG_Benchmark_Questions*.md` | The two question sets (v1 for development, v2 held-out) |
| `results/` | Early benchmark runs (answers and retrieved sources) |
| `reports/` | Written reports: baseline, held-out test, independent judge, local versus cloud |
| `notebooks/` | Analysis notebooks for the evaluation runs (they need the owner's `data/` to re-run) |
| `scripts/` | Helper scripts (convert LaTeX papers to Markdown, check retrieval, run the benchmark) |

## Credits and licences

**Source documents.** The questions, the retrieved passages stored in the result files and the corpus used in the experiments come from the author's own drafts on Zenodo (author: Iliya Radulov). They are not copied into this repository. Download them from Zenodo and convert them to Markdown (`scripts/convert_papers.py`) to rebuild `data/`:

| Draft | File name in the results | DOI |
|---|---|---|
| AlloyDB Stage 1 | `AlloyDBStage1.md` | [10.5281/zenodo.23156552](https://doi.org/10.5281/zenodo.23156552) |
| AlloyDB Stage 2 | `AlloyDBStage2.md` | [10.5281/zenodo.23499416](https://doi.org/10.5281/zenodo.23499416) |
| AlloyDB Stage 3 | `AlloyDBStage3.md` | [10.5281/zenodo.23666936](https://doi.org/10.5281/zenodo.23666936) |
| Nd2Fe14B binary CALPHAD ensemble, with Supplementary S1 and S2 | `AlloyDBStage4.md`, `Supplementary_S1.md`, `Supplementary_S2.md` | [10.5281/zenodo.24039883](https://doi.org/10.5281/zenodo.24039883) |
| La-Fe-Si reconstruction (v1.1) | `AlloyDBStage4B.md` | [10.5281/zenodo.24633066](https://doi.org/10.5281/zenodo.24633066) |
| Pre-registered ensemble protocol (v1.1) | `AlloyDBStage4A.md` | [10.5281/zenodo.24633246](https://doi.org/10.5281/zenodo.24633246) |
| Stage 5 screening tool, technical note (v1.1) | `AlloyDBStage5.md` | [10.5281/zenodo.24633281](https://doi.org/10.5281/zenodo.24633281) |

**Software** (licences as published by each project; check the project pages for current terms):

| Used for | Package | Licence |
|---|---|---|
| RAG framework, BM25 retriever | [LlamaIndex](https://github.com/run-llama/llama_index), `bm25s` | MIT |
| Evaluation metrics | [RAGAS](https://github.com/explodinggradients/ragas) | Apache-2.0 |
| Embeddings, reranker | [sentence-transformers](https://github.com/UKPLab/sentence-transformers), [Transformers](https://github.com/huggingface/transformers) | Apache-2.0 |
| Deep learning | [PyTorch](https://github.com/pytorch/pytorch) | BSD-3-Clause |
| Web app | [Streamlit](https://github.com/streamlit/streamlit) | Apache-2.0 |
| API clients | `anthropic` (MIT), `google-genai` (Apache-2.0), `ollama` Python client (MIT) | as listed |
| Other | `python-dotenv` (BSD-3-Clause), `pypdf` (BSD-3-Clause), `datasets` (Apache-2.0), `langchain-core` (MIT), `matplotlib` (Matplotlib licence) | as listed |
| Local models | [Ollama](https://github.com/ollama/ollama) | MIT |
| LaTeX conversion (external tool, not included) | [Pandoc](https://pandoc.org) | GPL-2.0-or-later |

**Models** used in the saved results:

| Model | Role | Licence / terms |
|---|---|---|
| `BAAI/bge-small-en-v1.5` | embeddings | MIT |
| `BAAI/bge-reranker-v2-m3` | reranker (default) | Apache-2.0 |
| `BAAI/bge-reranker-base` | reranker (comparison) | MIT |
| `cross-encoder/ms-marco-MiniLM-L-6-v2` | reranker (early runs) | Apache-2.0 |
| Llama 3.2 3B (Meta) | local answering model | Llama 3.2 Community License |
| Apertus 8B (Swiss AI Initiative) | local answering model | Apache-2.0 |
| EuroLLM 9B Instruct (GGUF build by bartowski) | local answering model | Apache-2.0 |
| Claude Haiku 5.5, Claude Sonnet 5.5 (Anthropic) | answering model, judge | Anthropic API terms |
| Gemini 3.5 Flash-Lite (Google) | judge | Google Gemini API terms |

The answers of Claude, Llama and the other models stored in the result files are subject to the terms of those providers.

**Built with Llama.** Llama 3.2 is licensed under the [Llama 3.2 Community License](https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/LICENSE), Copyright © Meta Platforms, Inc. All Rights Reserved. Use of Llama must follow Meta's [Acceptable Use Policy](https://www.llama.com/llama3_2/use-policy). This repository does not contain the Llama model; it only stores answers that Llama 3.2 produced in the benchmark.

**Developed with AI assistance:** Claude (Anthropic; Sonnet 5.5 and others) and Gemini (Google; Gemini 4 family, including Neon) were used through an IDE assistant and chat. Exact model versions varied between sessions and were not logged per change. The author reviewed and is responsible for all content. Evaluation judges: Gemini 3.5 Flash Lite, Claude Sonnet and Claude Haiku.

## Licence

- **Code:** MIT, see [`LICENSE`](LICENSE).
- **Result files, question sets and the quoted passages in them:** follow the licence of the Zenodo drafts, **CC BY 4.0, as stated on the Zenodo records** (linked in the table above). Please credit the drafts listed above.
