"""Evaluate the RAG chatbot with Ragas.

    python evaluate.py --only 1                 # test the pipeline with one question first
    python evaluate.py --dataset v2 --label v2_2e4_gemini
    USE_RERANKER=false EVAL_PROVIDER=gemini python evaluate.py --dataset v2 --label v2_2e4_no_rerank_gemini
    RERANKER_MODEL=BAAI/bge-reranker-base EVAL_PROVIDER=gemini python evaluate.py --dataset v2 --label v2_2e4_bge_base_gemini
    EVAL_PROVIDER=gemini python evaluate.py --rescore evaluation/evaluation_results/v2_final_1_detailed_2026-12-01_17-40-04.csv --label v2_final_1_gemini --only 1
"""
import argparse

from evaluation.evaluation_engine import evaluate_baseline, rescore_saved_run

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="baseline")
    ap.add_argument("--dataset", default="v1", choices=["v1", "v2"], help="question set: v1 (Q1-Q14) or v2 (T1-T14)")
    ap.add_argument("--only", default="", help="comma-separated question numbers, e.g. 1 or 6,10")
    ap.add_argument(
        "--rescore",
        default="",
        help="path to a saved *_detailed_*.csv to re-grade with the current EVAL_PROVIDER judge (no re-generation)",
    )
    args = ap.parse_args()
    only = [int(n) for n in args.only.split(",") if n] or None
    if args.rescore:
        rescore_saved_run(csv_path=args.rescore, label=args.label, only=only)
    else:
        evaluate_baseline(label=args.label, only=only, dataset=args.dataset)
