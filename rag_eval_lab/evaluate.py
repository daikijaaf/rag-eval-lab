"""Evaluation: Recall@5, MRR, and unanswerable question handling.

A labeled question counts as handled when the expected document appears
in the top 5 chunks. An unanswerable question counts as handled when the
best score falls below the no-source threshold, meaning the system
reports that no reliable source was found instead of citing a document.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .chunking import load_corpus
from .retrieval import MODES, NO_SOURCE_THRESHOLD, Index, search


def run_evaluation(root: Path) -> dict[str, dict[str, float]]:
    chunks = load_corpus(root / "docs")
    index = Index(chunks)
    questions = json.loads((root / "eval" / "questions.json").read_text(encoding="utf-8"))

    labeled = [q for q in questions if q["expected_doc"] is not None]
    unanswerable = [q for q in questions if q["expected_doc"] is None]

    results: dict[str, dict[str, float]] = {}
    for mode in MODES:
        recall_sum = 0.0
        reciprocal_rank_sum = 0.0
        for item in labeled:
            hits = search(index, item["question"], mode, top_k=5)
            for rank, (chunk, _score) in enumerate(hits, start=1):
                if chunk.doc_id == item["expected_doc"]:
                    recall_sum += 1.0
                    reciprocal_rank_sum += 1.0 / rank
                    break
        handled = 0
        for item in unanswerable:
            hits = search(index, item["question"], mode, top_k=5)
            best = hits[0][1] if hits else 0.0
            if mode == "bm25":
                # Raw BM25 scores are unbounded, so the same saturating
                # map used by the hybrid modes puts them on the 0..1
                # scale the threshold is defined on.
                best = best / (best + 8.0) if best > 0 else 0.0
            if best < NO_SOURCE_THRESHOLD:
                handled += 1
        results[mode] = {
            "recall_at_5": recall_sum / len(labeled),
            "mrr": reciprocal_rank_sum / len(labeled),
            "unanswerable_handled_rate": handled / len(unanswerable) if unanswerable else 0.0,
            "labeled_questions": len(labeled),
            "unanswerable_questions": len(unanswerable),
        }
    return results


def format_table(results: dict[str, dict[str, float]]) -> str:
    lines = [
        "| Mode | Recall@5 | MRR | Unanswerable handled |",
        "| --- | --- | --- | --- |",
    ]
    for mode in MODES:
        r = results[mode]
        lines.append(
            f"| {mode} | {r['recall_at_5']:.3f} | {r['mrr']:.3f} | "
            f"{r['unanswerable_handled_rate']:.3f} |"
        )
    return "\n".join(lines)


def main(root: Path) -> dict[str, dict[str, float]]:
    results = run_evaluation(root)
    table = format_table(results)
    print(table)
    results_dir = root / "results"
    results_dir.mkdir(exist_ok=True)
    (results_dir / "eval_results.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    (results_dir / "eval_results.md").write_text(
        "# Evaluation results\n\n" + table + "\n", encoding="utf-8"
    )
    _regenerate_docs(root)
    return results


def _regenerate_docs(root: Path) -> None:
    """Regenerate docs/generated/ from the current code, data and results.

    Lazily imported and fully guarded: a documentation failure must never
    break an evaluation run (NFR-3), so any error is reported as a warning
    on stderr and swallowed here.
    """
    try:
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        import generate_docs

        generate_docs.generate(root)
    except Exception as exc:  # noqa: BLE001 - docs must not break evaluation
        print(f"warning: documentation generation failed: {exc}", file=sys.stderr)
