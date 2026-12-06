"""Retrieval-only diagnostic: inspect splits and retrieved chunk headers without answer
generation or RAGAS judge calls.

    python scripts/check_retrieval.py --only 1,5,10,11,13,14
    python scripts/check_retrieval.py
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from evaluation.evaluation_helper_functions import get_evaluation_data
from src.engine import (
    DECOMPOSITION_KEEP_ORIGINAL,
    DECOMPOSITION_MAX_CHUNKS,
    DECOMPOSITION_MAX_PARTS,
    DECOMPOSITION_TOP_K_PER_PART,
    USE_QUERY_DECOMPOSITION,
    build_postprocessors,
    build_retriever,
    describe_settings,
    get_vector_store,
)
from src.config import SIMILARITY_TOP_K
from src.decomposition import DecomposingRetriever
from src.model_loader import get_embedding_model, initialise_llm


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="v2", choices=["v1", "v2"], help="question set: v1 or v2 (default: v2)")
    ap.add_argument("--only", default="", help="comma-separated question numbers, e.g. 1,5,10,11,13,14")
    args = ap.parse_args()
    only = [int(n) for n in args.only.split(",") if n] or None

    print(f"Dataset: {args.dataset} | Settings:", describe_settings())
    llm = initialise_llm()
    embed_model = get_embedding_model()
    index = get_vector_store(embed_model)
    retriever = build_retriever(index, llm)
    postprocessors = build_postprocessors()
    if USE_QUERY_DECOMPOSITION:
        retriever = DecomposingRetriever(
            base=retriever,
            postprocessors=postprocessors,
            llm=llm,
            max_parts=DECOMPOSITION_MAX_PARTS,
            top_k_single=SIMILARITY_TOP_K,
            top_k_per_part=DECOMPOSITION_TOP_K_PER_PART,
            max_chunks=DECOMPOSITION_MAX_CHUNKS,
            keep_original=DECOMPOSITION_KEEP_ORIGINAL,
            verbose=True,
        )
        postprocessors = []

    numbers, questions, _ = get_evaluation_data(only, dataset=args.dataset)
    prefix = "T" if args.dataset == "v2" else "Q"
    for num, q in zip(numbers, questions):
        print(f"\n=== {prefix}{num}: {q[:95]} ===")
        nodes = retriever.retrieve(q)
        for p in postprocessors:
            nodes = p.postprocess_nodes(nodes, query_str=q)
        print(f"Retrieved {len(nodes)} chunks:")
        for i, n in enumerate(nodes, 1):
            meta = n.node.metadata
            print(f"  [{i}] {meta.get('source', '?')} | {meta.get('section', '')[:70]}")


if __name__ == "__main__":
    main()
