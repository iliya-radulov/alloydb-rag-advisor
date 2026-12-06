"""Query decomposition: split a multi-topic question into sub-questions, retrieve and rerank
each one separately, then merge the results round-robin so no topic crowds out another.

Single-topic questions pass through unchanged (one sub-question = the normal pipeline).
Costs one extra LLM call per question (the split).

keep_original=True (run 2e2): the ORIGINAL question is always searched too and its top-k
comes first; sub-question results only ADD chunks. A split question therefore never gets
less context than the normal pipeline, and a bad split (a topic dropped by the LLM) cannot
remove anything.
"""
import json
import re

from llama_index.core.base.base_retriever import BaseRetriever
from llama_index.core.llms import LLM
from llama_index.core.schema import NodeWithScore, QueryBundle

SPLIT_PROMPT: str = (
    "You prepare questions for a search engine over research papers.\n"
    "If the question below asks about two or more clearly distinct topics — for example "
    "different systems, different stages or papers, or two separate investigations answered in "
    "different sections of a paper — rewrite it as at most {max_parts} short, self-contained "
    "search questions, one per topic. Keep names, numbers, formulas and system names exactly "
    "as written. When comparing two systems or methods (e.g. A vs. B), split by system or keep "
    "both in every sub-question — never drop a system. If it asks about ONE single defect, "
    "validation, mechanism, or benchmark (even with several details), return it unchanged as "
    "a single item.\n"
    "Answer with a JSON list of strings and nothing else.\n\n"
    "Question: {question}"
)


def split_question(llm: LLM, question: str, max_parts: int) -> list[str]:
    """Returns 1..max_parts sub-questions; falls back to [question] on any parsing problem."""
    try:
        text = str(llm.complete(SPLIT_PROMPT.format(question=question, max_parts=max_parts)))
        match = re.search(r"\[.*\]", text, flags=re.S)
        parts = json.loads(match.group(0)) if match else []
        parts = [p.strip() for p in parts if isinstance(p, str) and p.strip()]
    except Exception as exc:  # noqa: BLE001 - never let the split break a chat
        print(f"  (decomposition failed: {exc}; using the question as it is)")
        parts = []
    return parts[:max_parts] or [question]


class DecomposingRetriever(BaseRetriever):
    """Wraps the normal retriever (+ reranker) and runs it once per sub-question."""

    def __init__(self, base: BaseRetriever, postprocessors: list, llm: LLM,
                 max_parts: int, top_k_single: int, top_k_per_part: int, max_chunks: int,
                 keep_original: bool = False, verbose: bool = True) -> None:
        super().__init__()
        self._base, self._post, self._llm = base, postprocessors, llm
        self._max_parts, self._top_k_single = max_parts, top_k_single
        self._top_k_per_part, self._max_chunks = top_k_per_part, max_chunks
        self._keep_original, self._verbose = keep_original, verbose
        self.last_sub_queries: list[str] = []

    def _search(self, query: str, top_k: int) -> list[NodeWithScore]:
        nodes = self._base.retrieve(query)
        for p in self._post:
            nodes = p.postprocess_nodes(nodes, query_bundle=QueryBundle(query))
        return nodes[:top_k]

    def _retrieve(self, query_bundle: QueryBundle) -> list[NodeWithScore]:
        question = query_bundle.query_str
        parts = split_question(self._llm, question, self._max_parts)
        self.last_sub_queries = parts
        if len(parts) == 1:
            return self._search(question, self._top_k_single)     # identical to the normal pipeline

        if self._verbose:
            print("  ↳ split into:", *[f"\n     - {p}" for p in parts])
        ranked = [self._search(p, self._top_k_per_part) for p in parts]

        lists = (
            [self._search(question, self._top_k_single)] if self._keep_original else []
        ) + ranked
        merged, seen = [], set()
        for rank in range(max(len(r) for r in lists)):            # round-robin across original(6) + parts(3)
            for r in lists:
                if rank < len(r) and r[rank].node.node_id not in seen:
                    seen.add(r[rank].node.node_id)
                    merged.append(r[rank])
        return merged[: self._max_chunks]
