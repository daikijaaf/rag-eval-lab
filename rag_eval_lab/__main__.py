"""Command line interface.

Usage:
    python -m rag_eval_lab ask "your question"
    python -m rag_eval_lab evaluate
    python -m rag_eval_lab docs
"""

from __future__ import annotations

import sys
from pathlib import Path

from .chunking import load_corpus
from .evaluate import main as run_eval
from .retrieval import NO_SOURCE_THRESHOLD, Index, search

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODE = "hybrid_rewrite_rerank"
NO_SOURCE_MESSAGE = "No reliable source found in the corpus for this question."


def ask(question: str) -> int:
    index = Index(load_corpus(ROOT / "docs"))
    hits = search(index, question, DEFAULT_MODE, top_k=5)
    if not hits or hits[0][1] < NO_SOURCE_THRESHOLD:
        print(NO_SOURCE_MESSAGE)
        return 0
    for rank, (chunk, score) in enumerate(hits, start=1):
        print(f"{rank}. {chunk.doc_id} | {chunk.heading} | score {score:.3f}")
    return 0


def docs() -> int:
    """Regenerate docs/generated/ only, without running the evaluation."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import generate_docs

    for path in generate_docs.generate(ROOT):
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "evaluate":
        run_eval(ROOT)
        return 0
    if len(argv) >= 2 and argv[1] == "docs":
        return docs()
    if len(argv) >= 3 and argv[1] == "ask":
        return ask(" ".join(argv[2:]))
    print(__doc__)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
