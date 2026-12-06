import ast
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from datasets import Dataset
from llama_index.core.chat_engine.types import BaseChatEngine
from llama_index.core.schema import MetadataMode
from ragas import evaluate
from ragas.embeddings import HuggingFaceEmbeddings
from ragas.llms.base import BaseRagasLLM
from evaluation.evaluation_config import (
    EVALUATION_METRICS,
    EVALUATION_RESULTS_PATH,
    SLEEP_PER_EVALUATION,
    SLEEP_PER_QUESTION,
    RAGAS_RUN_CONFIG,
    RAISE_EXCEPTIONS,
)
from evaluation.evaluation_questions import EVALUATION_DATA

# Settings columns written into every result row (see save_results).
PARAM_COLS: list[str] = [
    "llm_provider", "llm_model", "judge", "markdown_sections", "hybrid_search",
    "reranker", "top_k", "chunk_size", "chunk_overlap",
]


def get_evaluation_data(
    only: list[int] | None = None,
    dataset: str = "v1",
) -> tuple[list[int], list[str], list[str]]:
    """Question numbers (1-based), questions and ground truths; `only` picks a subset.
    `dataset`: 'v1' (evaluation_questions.py) or 'v2' (evaluation_questions_v2.py)."""
    if dataset == "v2":
        from evaluation.evaluation_questions_v2 import EVALUATION_DATA as data
    elif dataset == "v1":
        data = EVALUATION_DATA
    else:
        raise ValueError(f"Unknown dataset '{dataset}'. Use 'v1' or 'v2'.")
    numbers = only or list(range(1, len(data) + 1))
    items = [data[n - 1] for n in numbers]
    return numbers, [i["question"] for i in items], [i["ground_truth"] for i in items]


def generate_qa_dataset(
    chat_engine: BaseChatEngine,
    questions: list[str],
    ground_truths: list[str],
) -> Dataset:
    """Asks every question in a fresh conversation of OUR chat engine (same pipeline as
    main.py and run_benchmark.py) and collects answers + the full retrieved chunks."""

    responses: list[str] = []
    contexts: list[list[str]] = []
    for i, question in enumerate(questions):
        print(f"Answering question {i + 1}/{len(questions)}: '{question[:50]}...'")
        chat_engine.reset()                       # no history from earlier questions
        response = chat_engine.chat(question)
        responses.append(str(response))
        # contexts.append([node.get_content() for node in response.source_nodes]) # for `pure` use, else the line below with metadata
        contexts.append([node.get_content(metadata_mode=MetadataMode.LLM) for node in response.source_nodes])
        if i + 1 < len(questions) and SLEEP_PER_QUESTION:
            time.sleep(SLEEP_PER_QUESTION)

    return Dataset.from_dict({
        "question": questions,
        "answer": responses,
        "contexts": contexts,
        "ground_truth": ground_truths,
    })


def load_saved_qa_dataset(
    csv_path: str | Path,
    only: list[int] | None = None,
) -> tuple[Dataset, pd.DataFrame]:
    """Loads saved questions, answers, retrieved contexts, and references from a detailed CSV
    so a different judge can re-score the exact same chatbot outputs."""
    df = pd.read_csv(csv_path)
    if only:
        df = df[df["q"].isin(only)].copy()
        if df.empty:
            raise ValueError(f"No rows matching q={only} in {csv_path}")

    df = df.reset_index(drop=True)
    contexts = [
        ast.literal_eval(c) if isinstance(c, str) else list(c)
        for c in df["retrieved_contexts"]
    ]
    qa_dataset = Dataset.from_dict({
        "question": df["user_input"].astype(str).tolist(),
        "answer": df["response"].astype(str).tolist(),
        "contexts": contexts,
        "ground_truth": df["reference"].astype(str).tolist(),
    })
    return qa_dataset, df


def evaluate_without_rate_limit(
    qa_dataset: Dataset,
    ragas_llm: BaseRagasLLM,
    ragas_embeddings: HuggingFaceEmbeddings,
) -> pd.DataFrame:
    """Runs Ragas on the entire dataset at once (fast; may hit API rate limits)."""
    print("--- ⚡ Running evaluation without rate limiting... ---")
    result = evaluate(
        run_config=RAGAS_RUN_CONFIG,
        dataset=qa_dataset,
        metrics=EVALUATION_METRICS,
        llm=ragas_llm,
        embeddings=ragas_embeddings,
        raise_exceptions=RAISE_EXCEPTIONS,
    )
    print("--- ✅ Evaluation complete! ---")
    return result.to_pandas()


def evaluate_with_rate_limit(
    qa_dataset: Dataset,
    ragas_llm: BaseRagasLLM,
    ragas_embeddings: HuggingFaceEmbeddings,
) -> pd.DataFrame:
    """Runs Ragas row by row, pausing between rows to respect API rate limits."""
    print("--- 🐢 Running evaluation with rate limiting... ---")
    n = len(qa_dataset)
    parts: list[pd.DataFrame] = []
    row: dict[str, Any]
    for i, row in enumerate(qa_dataset):
        print(f"Evaluating answer {i + 1}/{n}: '{row['question'][:50]}...'")
        single_row = Dataset.from_dict({key: [value] for key, value in row.items()})
        result = evaluate(
            run_config=RAGAS_RUN_CONFIG,
            dataset=single_row,
            metrics=EVALUATION_METRICS,
            llm=ragas_llm,
            embeddings=ragas_embeddings,
            raise_exceptions=RAISE_EXCEPTIONS,
        )
        parts.append(result.to_pandas())
        if i + 1 < n:
            print(f"Taking a {SLEEP_PER_EVALUATION} second breather to keep the API happy.")
            time.sleep(SLEEP_PER_EVALUATION)
    print("--- ✅ Evaluation complete! ---")
    return pd.concat(parts, ignore_index=True)


def save_results(results_df: pd.DataFrame, filename_prefix: str) -> Path:
    """Saves per-question scores and the average per metric (grouped by the run settings)."""
    EVALUATION_RESULTS_PATH.mkdir(exist_ok=True, parents=True)
    timestamp: str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    detailed_path = EVALUATION_RESULTS_PATH / f"{filename_prefix}_detailed_{timestamp}.csv"
    results_df.to_csv(detailed_path, index=False)
    print(f"--- 💾 Detailed results saved to {detailed_path} ---")

    param_cols = [c for c in PARAM_COLS if c in results_df.columns]
    metric_cols = [c for c in results_df.select_dtypes("number").columns if c not in param_cols + ["q"]]
    summary = results_df.groupby(param_cols, dropna=False)[metric_cols].mean()
    summary_path = EVALUATION_RESULTS_PATH / f"{filename_prefix}_summary_{timestamp}.csv"
    summary.to_csv(summary_path)
    print(f"--- 💾 Summary of average scores saved to {summary_path} ---")
    print(summary.T.round(3).to_string())
    return detailed_path
