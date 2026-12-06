# Ask examples

Real console output of the `ask` command, recorded on 2026-12-06.
The default mode is `hybrid_rewrite_rerank`.

## A question the corpus can answer

Command:

```
python -m rag_eval_lab ask "How does BM25 scoring work with rare terms?"
```

Output:

```
1. 04-bm25-and-keyword-search | How BM25 Works | score 0.388
2. 03-embeddings | Limits of Embeddings | score 0.172
3. 06-reranking | The Two Stage Pattern | score 0.120
4. 09-multi-agent-systems | State Management | score 0.113
5. 04-bm25-and-keyword-search | Tokenization for Japanese | score 0.104
```

## A question the corpus cannot answer

Command:

```
python -m rag_eval_lab ask "How do I renew my driving licence?"
```

Output:

```
No reliable source found in the corpus for this question.
```

The corpus contains nothing about driving licences, so the best score
stayed below the no-source threshold (0.10) and the question was refused
instead of answered from an irrelevant document.
