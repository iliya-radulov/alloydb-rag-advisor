"""Show how query decomposition splits each evaluation question (14 cheap LLM calls, no RAGAS).

    python scripts/show_splits.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from evaluation.evaluation_questions import EVALUATION_DATA  # noqa: E402
from src.decomposition import split_question  # noqa: E402
from src.engine import DECOMPOSITION_MAX_PARTS  # noqa: E402
from src.model_loader import initialise_llm  # noqa: E402

llm = initialise_llm()
for n, item in enumerate(EVALUATION_DATA, 1):
    parts = split_question(llm, item["question"], DECOMPOSITION_MAX_PARTS)
    print(f"Q{n}: {len(parts)} part(s)")
    if len(parts) > 1:
        for p in parts:
            print(f"     - {p}")
