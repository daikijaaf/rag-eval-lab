# Gold chunk labels: how they were made

This document records how `data/gold_chunks.json` was produced, following
the labeling flow of requirement C11 (pre-label, confirm, record
disagreements) for requirement R1. All numbers below are counts from the
labeling run of 2026-12-06.

## What the labels are

For each of the 52 evaluation questions, the gold file lists the chunks
that contain the basis for the answer. Answerable questions (41) have one
or more gold chunks; unanswerable questions (11) have an empty list,
meaning a refusal is the correct behavior.

Chunk IDs have the form `{doc_id}#{n}`, where `n` is the 0-based
position of the chunk within its document, in `load_corpus` order
(`docs/*.md` in file-name order, heading-aware chunking). The corpus has
36 chunks (12 documents, 3 chunks each).

## Step 1: deterministic pre-labeling (rules, not a model)

For each answerable question, only the chunks of its `expected_doc` were
considered. Each chunk was scored by the number of distinct question
tokens (the project's own tokenizer, stopwords removed) that appear in
the chunk's tokens (heading + text). The unique highest-scoring chunk
became the pre-label.

Result: the rule decided 37 of 41 questions on its own. For 4 questions
the top score was tied between two chunks, so the rule could not decide:

- "How does rag reduce hallucination in answers?" (01-rag-basics#0 vs #1)
- "When does hybrid search help and when does it not help?" (05-hybrid-search#0 vs #2)
- "How does a synonym map expand a search query?" (07-query-rewrite#0 vs #1)
- "What happens when an agent keeps trying a failing step forever?" (11-agent-reliability#0 vs #1)

## Step 2: confirmation by reading

Every one of the 41 pre-labels was checked by reading the full text of
the candidate chunks. Outcomes:

- 35 pre-labels were confirmed unchanged.
- The 4 ties were resolved by reading: 01-rag-basics#1, 05-hybrid-search#2,
  07-query-rewrite#1, 11-agent-reliability#0.
- 1 pre-label was wrong and was corrected: for "Why do ai systems invent
  wrong answers when no evidence is retrieved?" the rule picked
  01-rag-basics#0, but the statement the answer rests on ("when the
  corpus contains no reliable evidence ... rather than invent an
  answer") is in 01-rag-basics#1.
- 1 label was expanded: for "How should a long document be split so a
  passage near a boundary is not lost?" the rule picked
  02-chunking-strategies#1; reading added 02-chunking-strategies#2, whose
  first sentence states that overlap protects boundary sentences. This is
  the only question with two gold chunks.

Disagreement between pre-label and final label: 6 of 41 questions
(14.6%) — the 4 ties, the 1 correction, and the 1 expansion. Each item
in `gold_chunks.json` carries a `label_status` field recording which
case it was.

## Who confirmed, and the limit of that

The confirmation reading in step 2 was done by an AI agent (Muse)
during the 2026-12-06 work session, not by the repository owner.
Requirement C11 assigns confirmation to a human, so these labels are
provisional until the owner confirms them. There was a single labeler,
so no inter-labeler disagreement rate between two independent labelers
exists yet. The pre-label/final disagreement rate above (6/41) is the
only label-quality number available at this point.

## Tuning / confirmation split

The gold set is split so that threshold or rule tuning cannot be
validated on the same questions it was tuned on (C11, C13). Rule:
questions with an even `question_index` go to tuning, odd to
confirmation. The split is fixed in the file and does not change between
runs.

- Tuning: 26 questions (21 answerable, 5 unanswerable)
- Confirmation: 26 questions (20 answerable, 6 unanswerable)

## How the labels are used

`rag_eval_lab/evaluate.py` reports stage-1 outcome rates per retrieval
mode (requirement C12, unit: a correctly handled question): the cited
chunk (top chunk after reranking, when the system does not refuse) is in
the gold set, for answerable questions; a refusal, for unanswerable
ones. Rates are reported overall and per split.
