"""Run the benchmark questions, each in a fresh conversation, and save answers + sources.

    python scripts/run_benchmark.py --label run2_ingestion
    python scripts/run_benchmark.py --label test --only 3,10      # just some questions

Questions are read from the "Quick Copy-Paste Prompt List" of the benchmark file.
Output: results/<date>_<label>.md (for reading/scoring) and .json (for comparing runs).
The settings block at the top records exactly which switches were on.
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import RESULTS_PATH  # noqa: E402
from src.engine import describe_settings, get_chat_engine  # noqa: E402
from src.model_loader import get_embedding_model, initialise_llm  # noqa: E402


def read_questions(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    block = text.split("Quick Copy-Paste Prompt List", 1)[1].split("\n---", 1)[0]
    return [m.group(1).strip() for m in re.finditer(r"^\d+\.\s+(.+)$", block, flags=re.M)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True, help="short run name, e.g. run2_ingestion")
    ap.add_argument("--questions", default=str(ROOT / "RAG_Benchmark_Questions.md"))
    ap.add_argument("--only", default="", help="comma-separated question numbers, e.g. 3,10")
    args = ap.parse_args()

    questions = read_questions(Path(args.questions))
    numbers = [int(n) for n in args.only.split(",") if n] or list(range(1, len(questions) + 1))
    print(f"{len(questions)} questions found, running {numbers}")

    llm = initialise_llm()
    engine = get_chat_engine(llm=llm, embed_model=get_embedding_model())
    settings = {**describe_settings(), "llm_model": llm.metadata.model_name}

    records = []
    for n in numbers:
        q = questions[n - 1]
        engine.reset()                         # fresh conversation for every question
        t0 = time.time()
        response = engine.chat(q)
        sources = [
            {
                "source": s.node.metadata.get("source", "?"),
                "section": s.node.metadata.get("section", ""),
                "score": round(float(s.score), 4) if s.score is not None else None,
                "start": s.node.get_content()[:90].replace("\n", " "),
            }
            for s in response.source_nodes
        ]
        sub_queries = getattr(getattr(engine, "_retriever", None), "last_sub_queries", [])
        records.append({"q": n, "question": q, "answer": str(response), "sub_queries": sub_queries,
                        "seconds": round(time.time() - t0, 1), "sources": sources})
        print(f"Q{n} done ({records[-1]['seconds']} s, {len(sources)} sources)")

    RESULTS_PATH.mkdir(exist_ok=True)
    stem = RESULTS_PATH / f"{datetime.now():%Y%m%d_%H%M}_{args.label}"
    stem.with_suffix(".json").write_text(
        json.dumps({"label": args.label, "settings": settings, "results": records},
                   indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [f"# Benchmark run: {args.label}", "", "## Settings", "",
             *[f"- **{k}:** {v}" for k, v in settings.items()], ""]
    for r in records:
        lines += [f"## Q{r['q']}", "", f"**Question:** {r['question']}", ""]
        if len(r["sub_queries"]) > 1:
            lines += ["**Split into:**", "", *[f"- {s}" for s in r["sub_queries"]], ""]
        lines += [
                  "**Answer:**", "", r["answer"], "", f"**Retrieved ({r['seconds']} s):**", "",
                  "| # | Source | Section | Score | Starts with |", "|---|---|---|---|---|"]
        lines += [f"| {i} | {s['source']} | {s['section']} | {s['score']} | {s['start']} |"
                  for i, s in enumerate(r["sources"], 1)]
        lines.append("")
    stem.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved {stem}.md and .json")


if __name__ == "__main__":
    main()
