# Change log

Human-readable list of changes. The machine-readable record is
[changes.json](changes.json), which carries the full fields for each
change: datetime, requirement IDs, purpose, change type, author,
outcome metrics before and after, regression result, reviewer,
approver, and the decision with its reason.

Rules for this log:

- One entry per change, appended in chronological order.
- A field whose value is not known is written as 記録なし (no
  record). It is never filled in by guesswork.
- Changes to the evaluation side (gold data, scoring code, pass
  conditions) are recorded separately from implementation changes
  and require human approval.
- A change is adopted only after the regression check passes.
  Outcome metrics are the layer 1 outcome of the README (C12);
  intermediate metrics belong in the breakdown, not here.

## Entries

| Date | Requirements | Purpose | Decision |
| --- | --- | --- | --- |
| 2026-12-06 | R2, C3 | Expand the question set from 36 labeled + 4 unanswerable to 41 + 11, adding distinguishing labeled questions and vocabulary-overlapping unanswerable questions. Unanswerable handled went from 1.000 (4 questions, all modes) to 0.364 / 0.545 (11 questions), which is the discrimination the set was missing. | adopted |
| 2026-12-06 | C9 | Add generate_docs.py: the project generates its own BRD, PRD, SDD, TSD and traceability into docs/generated/, hooked into evaluate and the docs CLI subcommand. | adopted |
| 2026-12-06 | C8 | Add test CI (.github/workflows/test.yml). CI success on GitHub not confirmed at the time of this record. | adopted |
| 2026-12-06 | C7, C12 | Restructure README metrics into the C12 three layers with the outcome stated as not measured, and sync the showcase pages to the 52-question set and re-measured values. Evaluation re-run reproduces the published values; tests pass (2). | adopted |
| 2026-12-06 | R1, C11, C12 | Build chunk-level gold labels for all 52 questions (rule pre-labels plus a full read-through confirmation by an AI agent; 14.6% disagreement recorded in data/LABELING.md; gold is provisional until the owner confirms it) and add the stage 1 outcome metric. Stage 1 outcome rate: bm25 0.827, tfidf 0.827, hybrid 0.808, hybrid_rewrite 0.788, hybrid_rewrite_rerank 0.788. Tests pass (7). | adopted |

Changes before 2026-12-06 (the initial build of this lab) have no
per-change record: 記録なし. The initial state is the first commit
of this repository.
