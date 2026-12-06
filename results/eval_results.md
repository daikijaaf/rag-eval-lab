# Evaluation results

| Mode | Recall@5 | MRR | Unanswerable handled |
| --- | --- | --- | --- |
| bm25 | 1.000 | 1.000 | 0.364 |
| tfidf | 1.000 | 1.000 | 0.545 |
| hybrid | 1.000 | 1.000 | 0.364 |
| hybrid_rewrite | 1.000 | 0.988 | 0.364 |
| hybrid_rewrite_rerank | 1.000 | 0.988 | 0.364 |

Stage-1 outcomes (chunk-level gold, data/gold_chunks.json):

| Mode | Citation in gold (41) | Correct refusal (11) | Outcome (52) | Outcome tuning (26) | Outcome confirmation (26) |
| --- | --- | --- | --- | --- | --- |
| bm25 | 0.951 | 0.364 | 0.827 | 0.808 | 0.846 |
| tfidf | 0.902 | 0.545 | 0.827 | 0.808 | 0.846 |
| hybrid | 0.927 | 0.364 | 0.808 | 0.769 | 0.846 |
| hybrid_rewrite | 0.902 | 0.364 | 0.788 | 0.769 | 0.808 |
| hybrid_rewrite_rerank | 0.902 | 0.364 | 0.788 | 0.769 | 0.808 |
