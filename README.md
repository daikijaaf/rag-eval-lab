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
eval/questions.json    41 labeled questions and 11 unanswerable questions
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
- [sample-output/ask-examples.md](sample-output/ask-examples.md): three
  `ask` runs: one answered from the corpus, one refused, and one
  unanswerable question whose vocabulary overlaps the corpus and is
  wrongly cited.
- [results/eval_results.md](results/eval_results.md): the evaluation
  table written by `evaluate`.

## Evaluation results

Measured on this corpus (36 chunks) with 41 labeled questions and 11
unanswerable questions, Python 3.12, on 2026-12-06. The question set
was expanded on 2026-12-06: 5 labeled questions that require
distinguishing similar documents (for example chunking metadata
against evaluation metrics, reranking against query rewrite), and 7
unanswerable questions whose vocabulary deliberately overlaps the
corpus (prices, salaries, product releases, installation help). The
original 36 labeled and 4 unanswerable questions are unchanged.

| Mode | Recall@5 | MRR | Unanswerable handled |
| --- | --- | --- | --- |
| bm25 | 1.000 | 1.000 | 0.364 |
| tfidf | 1.000 | 1.000 | 0.545 |
| hybrid | 1.000 | 1.000 | 0.364 |
| hybrid_rewrite | 1.000 | 0.988 | 0.364 |
| hybrid_rewrite_rerank | 1.000 | 0.988 | 0.364 |

What the results show:

- The corpus still saturates on Recall@5. Every mode finds the
  expected document within the top 5 for all 41 labeled questions,
  including the 5 new distinguishing ones, which every mode also puts
  at rank 1. This evaluation still cannot separate BM25, TF-IDF, and
  hybrid search on Recall@5. The documents are short, topically
  distinct, and written in consistent vocabulary, which makes
  retrieval easy for any reasonable method.
- Hybrid search did not help here. Its scores are identical to the
  single method modes. That is a property of this corpus, not evidence
  about hybrid search in general.
- Query rewrite slightly hurt ranking. It moved one question
  ("What happens when an agent keeps trying a failing step forever?")
  from rank 1 to rank 2, which lowered MRR from 1.000 to 0.988. The
  rerank pass did not move it back. On a corpus where questions and
  documents already share vocabulary, expansion adds noise.
- Unanswerable handling is where the modes now separate, and the
  result is poor. All four modes built on BM25 refuse only the 4
  clearly unrelated questions (0.364) and cite an irrelevant document
  for all 7 overlapping ones. TF-IDF refuses 6 of 11 (0.545): the 4
  unrelated ones plus 2 overlapping ones whose cosine scores happen
  to fall below the threshold. Before the expansion, every mode
  scored 1.000 on the 4 unrelated questions, which hid this.
- The threshold was not retuned to hide this. In the default mode the
  overlapping unanswerable questions score up to 0.246 ("What is the
  price of a vector database subscription?"), while the weakest best
  score among labeled questions is 0.177. The two groups overlap, so
  no single threshold value refuses the near misses without also
  refusing real questions. A fixed score threshold cannot make this
  distinction on this corpus; that is now a measured statement, not a
  caveat.

## Limitations

- The corpus is small and synthetic. Results do not transfer to larger
  or messier collections, where chunking quality, vocabulary mismatch,
  and near duplicate documents dominate.
- 41 labeled questions is still a small sample. Differences below
  roughly 0.03 in these metrics are within noise at this size.
- The no-source threshold cannot separate near miss unanswerable
  questions from real ones on this corpus: the best scores of the two
  groups overlap (up to 0.246 for unanswerable, down to 0.177 for
  labeled, in the default mode). Questions that share vocabulary with
  the corpus but have no answer in it are cited, not refused, in most
  modes. The expanded question set measures this; it does not fix it.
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
- Grow the corpus until Recall@5 also separates the modes, and add a
  refusal mechanism that is not a single score threshold (for example
  a coverage check on the question's key terms) and measure it against
  the near miss unanswerable questions now in the set.
- Add a generation step with citations, and evaluate whether the
  generated answers stay within what the retrieved sources support.

## License

MIT. See LICENSE.
