# Sample output index

Everything listed here is the real output of runs executed on
2026-12-06 with Python 3.12. The project uses only the standard
library, so these commands run exactly as shown after a clone.

## What was run

```
python -m rag_eval_lab evaluate
python -m rag_eval_lab ask "How does BM25 scoring work with rare terms?"
python -m rag_eval_lab ask "How do I renew my driving licence?"
```

## Files

| File | What it is | Headline result |
| --- | --- | --- |
| `evaluate-console-output.txt` | The comparison table exactly as printed by `evaluate` | All five modes reach Recall@5 1.000; the two rewrite modes score MRR 0.986, the rest 1.000 |
| `ask-examples.md` | Console output of the two `ask` commands | The BM25 question returns the BM25 document at rank 1 (score 0.388); the driving licence question is refused with the no-source message |
| `../results/eval_results.md` | The evaluation table written by `evaluate` (kept in `results/`) | Same figures as the console output |
| `../results/eval_results.json` | The same evaluation in machine readable form, per mode | Same figures as the console output |

## Headline results

- Corpus: 12 documents, 36 chunks; 36 labeled questions and 4
  unanswerable questions.
- Recall@5 is 1.000 for all five modes (bm25, tfidf, hybrid,
  hybrid_rewrite, hybrid_rewrite_rerank).
- MRR is 1.000 for bm25, tfidf and hybrid, and 0.986 for the two
  rewrite modes: query rewrite moved one question from rank 1 to
  rank 2.
- Unanswerable questions handled: 1.000 for every mode.
