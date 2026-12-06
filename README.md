# rag-eval-lab

A small retrieval augmented generation (RAG) evaluation lab in Python.
It compares five retrieval methods on a fixed sample corpus with a
labeled question set, and reports Recall@5, MRR, and how often
unanswerable questions are correctly refused.

The project uses only the Python standard library. There is nothing to
install: clone the repository and run it with Python 3.12.

## Why this project

This is one of three small projects about building environments where
AI systems do careful work: grounded knowledge (this repository),
deliberation (multi-agent-langgraph-lab), and safe delegation
(browser-agent-lab).

Deep reasoning is only as good as the material it stands on. This lab
treats retrieval as a measured component, not a plumbing detail: every
answer carries its sources, questions the corpus cannot answer are
refused instead of answered from thin air, and each retrieval method
has to earn its place in the comparison table.

## What it does

- Indexes 12 short Markdown documents on public AI engineering topics
  (RAG, chunking, embeddings, BM25, hybrid search, reranking, query
  rewrite, evaluation, agents, reliability, vector databases).
- Chunks them with heading aware splitting.
- Answers questions by retrieval only. There is no language model in
  this project; the output is the ranked list of sources, which is the
  part a RAG system has to get right before generation starts.
- Refuses questions the corpus cannot answer. If the best score is
  below a fixed threshold (0.10), the CLI prints
  "No reliable source found in the corpus for this question." instead
  of citing an irrelevant document.

## Retrieval modes

| Mode | Description |
| --- | --- |
| bm25 | BM25 keyword scoring only |
| tfidf | TF-IDF cosine similarity only |
| hybrid | BM25 and TF-IDF combined |
| hybrid_rewrite | Hybrid, after rule based query expansion from a small synonym map |
| hybrid_rewrite_rerank | Hybrid with rewrite, plus a second pass rerank combining TF-IDF cosine, BM25, and an exact phrase bonus |

BM25 scores are mapped onto a 0 to 1 scale with a saturating function,
s / (s + 8), before combination. Min-max normalization was not used,
because it would make the top hit score 1.0 for every question,
including questions the corpus cannot answer, and the no-source
threshold depends on scores staying comparable in absolute terms.

## Architecture

```
docs/                  12 sample Markdown documents
eval/questions.json    36 labeled questions and 4 unanswerable questions
rag_eval_lab/
  tokenizer.py         English words, stopword removal, Japanese character bigrams
  chunking.py          Heading aware chunking
  retrieval.py         Index, the five modes, query rewrite, rerank, threshold
  evaluate.py          Recall@5, MRR, unanswerable handling, results output
  __main__.py          CLI: ask and evaluate
tests/test_smoke.py    Smoke tests for corpus loading and retrieval
results/               Output of the last evaluation run (kept in git)
```

Chunking rules: a document is split at its headings, so a chunk never
spans two sections. A section of at most 800 approximate tokens is kept
whole, even when it is short. A longer section is split into windows of
about 700 tokens with 100 tokens of overlap. In the sample corpus this
produces 36 chunks from 12 documents.

The tokenizer treats Japanese text as character bigrams. That works
without a dictionary, but it is a fallback, not a substitute for a
morphological tokenizer.

## How to run

```sh
python -m rag_eval_lab ask "How does BM25 scoring work with rare terms?"
python -m rag_eval_lab ask "How do I renew my driving licence?"
python -m rag_eval_lab evaluate
python -m unittest discover -s tests
```

The second `ask` example prints the no-source message, because the
corpus contains nothing about driving licences.

`evaluate` prints the comparison table and writes it to
`results/eval_results.md` and `results/eval_results.json`.

## Sample output

Real output from runs on 2026-12-06 is staged in `sample-output/`, so
the lab can be inspected without running anything:

- [sample-output/INDEX.md](sample-output/INDEX.md): what was run, and
  what each file is.
- [sample-output/evaluate-console-output.txt](sample-output/evaluate-console-output.txt):
  the comparison table exactly as `evaluate` printed it.
- [sample-output/ask-examples.md](sample-output/ask-examples.md): two
  `ask` runs, one answered from the corpus and one refused.
- [results/eval_results.md](results/eval_results.md): the evaluation
  table written by `evaluate`.

## Evaluation results

Measured on this corpus (36 chunks) with 36 labeled questions and 4
unanswerable questions, Python 3.12, on 2026-12-06.

| Mode | Recall@5 | MRR | Unanswerable handled |
| --- | --- | --- | --- |
| bm25 | 1.000 | 1.000 | 1.000 |
| tfidf | 1.000 | 1.000 | 1.000 |
| hybrid | 1.000 | 1.000 | 1.000 |
| hybrid_rewrite | 1.000 | 0.986 | 1.000 |
| hybrid_rewrite_rerank | 1.000 | 0.986 | 1.000 |

What the results show:

- The corpus saturates. Every mode finds the expected document within
  the top 5 for all 36 labeled questions, so this evaluation cannot
  separate BM25, TF-IDF, and hybrid search on Recall@5. The documents
  are short, topically distinct, and written in consistent vocabulary,
  which makes retrieval easy for any reasonable method.
- Hybrid search did not help here. Its scores are identical to the
  single method modes. That is a property of this corpus, not evidence
  about hybrid search in general.
- Query rewrite slightly hurt ranking. It moved one question
  ("What happens when an agent keeps trying a failing step forever?")
  from rank 1 to rank 2, which lowered MRR from 1.000 to 0.986. The
  rerank pass did not move it back. On a corpus where questions and
  documents already share vocabulary, expansion adds noise.
- Unanswerable handling worked on all four test questions in every
  mode. In the default mode, the best score for unanswerable questions
  was 0.000, while the weakest best score for a labeled question was
  0.177, so the 0.10 threshold sits between the two groups with room
  on both sides. The four questions are clearly unrelated to the
  corpus; near miss questions, which share vocabulary but have no
  answer in the corpus, are not covered and would be a harder test.

## Limitations

- The corpus is small and synthetic. Results do not transfer to larger
  or messier collections, where chunking quality, vocabulary mismatch,
  and near duplicate documents dominate.
- 36 labeled questions is a small sample. Differences below roughly
  0.03 in these metrics are within noise at this size.
- TF-IDF is a stand-in for neural embeddings. It captures word overlap,
  not meaning, so the paraphrase tolerance of a real embedding model
  is not measured here.
- Japanese support is limited to character bigrams. Production
  Japanese BM25 needs a morphological tokenizer.
- The no-source threshold is a single fixed value calibrated on this
  corpus. It would need recalibration on any other corpus.
- There is no generation step, so answer quality, citation accuracy of
  generated text, and faithfulness are out of scope.

## Next steps

- Replace TF-IDF with a neural embedding API such as Voyage or OpenAI,
  keeping the same evaluation set, and measure whether Recall@5 and
  MRR move on a larger, harder corpus.
- Add a Lindera based tokenizer for production Japanese BM25 and
  compare it against character bigrams on mixed language notes.
- Grow the question set, and add near miss unanswerable questions that
  share vocabulary with the corpus.
- Add a generation step with citations, and evaluate whether the
  generated answers stay within what the retrieved sources support.

## License

MIT. See LICENSE.
