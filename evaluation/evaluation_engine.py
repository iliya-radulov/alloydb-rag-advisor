from pathlib import Path

import pandas as pd

from evaluation.evaluation_helper_functions import (
    evaluate_with_rate_limit,
    # evaluate_without_rate_limit,   # faster, but may hit the API rate limit
    generate_qa_dataset,
    get_evaluation_data,
    load_saved_qa_dataset,
    save_results,
)
from evaluation.evaluation_model_loader import judge_name, load_ragas_models
from src.engine import describe_settings, get_chat_engine
from src.model_loader import get_embedding_model, initialise_llm

_KNOWN_METRIC_COLS = {
    "faithfulness",
    "answer_correctness",
    "factual_correctness",
    "factual_recall(mode=recall)",
    "context_precision",
    "context_recall",
}


def evaluate_baseline(
    label: str = "baseline",
    only: list[int] | None = None,
    dataset: str = "v1",
) -> None:
    """Evaluates the chatbot exactly as configured in src/config.py (the same pipeline
    main.py runs: sections, titles, hybrid search, reranker as switched there)."""

    print(f"--- 🚀 Evaluating the current configuration (dataset={dataset}) ---")
    llm = initialise_llm()
    chat_engine = get_chat_engine(llm=llm, embed_model=get_embedding_model())

    numbers, questions, ground_truths = get_evaluation_data(only, dataset=dataset)
    qa_dataset = generate_qa_dataset(chat_engine, questions, ground_truths)

    print("--- Running Ragas evaluation... ---")
    ragas_llm, ragas_embeddings = load_ragas_models()
    results_df: pd.DataFrame = evaluate_with_rate_limit(qa_dataset, ragas_llm, ragas_embeddings)

    # Question numbers and run settings in every row, so runs can be compared later
    results_df.insert(0, "q", numbers)
    settings = {
        **describe_settings(),
        "dataset": dataset,
        "llm_model": llm.metadata.model_name,
        "judge": judge_name(),
    }
    for key, value in settings.items():
        results_df[key] = str(value)

    save_results(results_df, label)
    print("--- ✅ Evaluation Complete ---")


def rescore_saved_run(
    csv_path: str | Path,
    label: str = "rescore",
    only: list[int] | None = None,
) -> None:
    """Re-scores the exact saved answers and retrieved contexts from a previous detailed CSV
    using the currently selected EVAL_PROVIDER judge (no re-generation)."""
    source = Path(csv_path)
    print(f"--- 🔁 Re-scoring saved run: {source.name} ---")
    qa_dataset, source_df = load_saved_qa_dataset(source, only=only)

    print("--- Running Ragas evaluation... ---")
    ragas_llm, ragas_embeddings = load_ragas_models()
    results_df: pd.DataFrame = evaluate_with_rate_limit(qa_dataset, ragas_llm, ragas_embeddings)

    results_df.insert(0, "q", source_df["q"].tolist())

    # Preserve original generator/retrieval settings as strings; replace only the judge column
    skip_cols = set(results_df.columns) | _KNOWN_METRIC_COLS
    for col in source_df.columns:
        if col not in skip_cols:
            results_df[col] = source_df[col].astype(str).to_numpy()

    results_df["judge"] = judge_name()
    results_df["rescored_from"] = source.name

    save_results(results_df, label)
    print("--- ✅ Re-scoring Complete ---")
