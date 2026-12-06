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
| 2026-12-06 | R3, C1, C12 | Add the opt-in real-model path (implementation): generate.py and real_model.py plus the generate-answers, check-stage2 and stage2-report CLI subcommands, calling claude-haiku-4-5 through the custom.anthropic helper. Default evaluation untouched. 82 answers generated with full execution records. Tests pass (17). | adopted |
| 2026-12-06 | C12, R3, C11 | Measure stage 2 of the outcome unit (evaluation-side change, recorded separately): whether the generated answer text is supported by the chunks it cited. Procedure fixed on the tuning split (10 pilot checks plus a wrong-citation probe the checker correctly rejected), measured on the confirmation split only (40 answers, model verdict + AI reader verdict, both required). Supported rate 0.900 overall (36 of 40), 0.900 per mode; model only 0.950, reader only 0.900, agreement 0.950. Total real-model spend $0.11. Stage 1 unchanged. | adopted |
| 2026-12-06 | C9, C7, R3 | Bring the auto-generated documentation set in line with the R3 path (implementation-side change): generate_docs.py gains FR-14 (gold labels and stage 1), FR-15 (real-model generation), FR-16 (generation census and execution records) and FR-17 (stage-2 check), modules M7/M8, a rewritten D2 (retrieval first, generation opt-in), default-path scoping for the BO-3/NFR-1/NFR-4 claims, the stage-2 results block in BRD/PRD, and real test class names in TSD. No measured value changed: stage 1 stays 0.788-0.827 by mode, stage 2 stays 0.900. Tests pass (17); re-running evaluate reproduces eval_results.json identically. | adopted |

| 2026-12-06 | C11, R1, C12 | Independent proxy confirmation of the gold labels (evaluation-side change, recorded separately): on the owner's instruction of 2026-12-06 the confirmation was carried out on his behalf by a second AI agent, near-blind (evidence chunks identified from the corpus alone first, comparison with the gold file only after). Exact agreement 40 of 41 answerable questions (97.6%); the one difference (question 25) was adjudicated on re-reading in favor of the gold, so no label changed and the stage 1 rates are unchanged. Gold status moves from provisional to confirmed by the owner's proxy; full record in data/LABELING.md. Tests pass (17). | adopted |

| 2026-12-06 | FR-18, FR-19, C12 | Add the two RAG pipeline stages the lab was missing (implementation): chunking strategy comparison (paragraphs.py, chunk_strategies.py, chunk_eval.py, evaluate-chunks CLI; strategies structure / fixed / fixed_overlap / parent_child) and a local LSA semantic mode (lsa.py: truncated SVD of the TF-IDF matrix, standard library only, in-memory latent store), measured by the existing evaluation. generate_docs.py gains FR-18/FR-19, modules M9 to M12 and decision D7. The five existing modes reproduce every published value exactly; tests pass (34). | adopted |
| 2026-12-06 | FR-18, FR-19, C11, C12 | Evaluation-side record (separate from the implementation change above): derive data/gold_paragraphs.json from the chunk gold (mechanical mapping, no label changed) and measure the chunking strategies and the lsa mode against it. Chunking: Recall@5 1.000 for all four strategies under bm25 and hybrid, MRR 0.963 to 1.000; the splitting rule does not separate on this corpus. LSA: stage 1 outcome 0.712, the lowest of the six modes; per question against BM25, 0 wins, 7 losses, 34 ties. Full findings in results/chunking_results.md and results/eval_results.md. | adopted |

Changes before 2026-12-06 (the initial build of this lab) have no
per-change record: 記録なし. The initial state is the first commit
of this repository.
