---
id: agent-systems-drills
title: Retrieval and Agent Systems Drills
type: interview
domains: [retrieval, agent-systems, ai-engineering]
aliases: []
level: mixed
relations:
  prerequisites: [retrieval-and-agent-systems]
sources: [yuque:150979527, yuque:241262981, yuque:261725390, yuque:263799689, yuque:275632325, notion:40ccad4f-b605-8009-a432-e25646df9303, notion:423cad4f-b605-801d-ab93-c75e77cd03dc]
---

# Retrieval and Agent Systems Drills

## Diagnose a bad RAG answer.

Separate ingestion, retrieval, reranking, prompt construction, and generation. Check
whether the answer lacked evidence, retrieved the wrong evidence, or ignored it.

## Why are tool schemas part of model quality?

Names and descriptions guide selection, while strict arguments prevent ambiguity.
The runtime—not the model—must enforce authorization and side-effect rules.

## When should agents run in parallel?

Only for independent work with distinct ownership. Shared mutable state or dependent
results require sequencing or coordination.

## What must compaction preserve?

User instructions, decisions, unresolved work, critical tool evidence, and artifact
references. Repeated lossy summaries should remain auditable.

## How should an approval gate work?

Bind approval to an exact plan, targets, and versions, then revalidate immediately
before execution.

## Why is "the model stopped calling tools" not evidence of completion?

Because the action loop and the goal-verification loop are separate. A run can end
because the model ran out of obvious moves, not because the objective was met — which is
why some harnesses inject lint and test feedback after edits, demand verification
evidence before exit, or run a goal judge after the fact. Locate the actual verifier; a
tool merely named `verify` proves nothing.

## A tool description promises an error when a file is unread. Is that enforcement?

No. Documented behaviour, configurable option, default-enabled path, and the mechanism
that actually blocks are four different claims. In one audited agent the description said
the guard existed while the source had no read-state check. Record which of the four you
actually verified.

## What does a multi-agent design isolate?

Usually context, not consequences. Independent context is not an independent filesystem,
and an independent process is not permission isolation. Ask what is forked versus fresh,
whether a child can widen tool permissions, whether cancellation propagates, how
concurrent edits to one file are arbitrated, and who verifies the merged result.

## Hybrid retrieval: what does each side own, and why fuse by rank?

Dense embeddings own paraphrase and spoken-style recall but blur exact tokens; sparse
BM25 owns rare tokens, product codes and abbreviations but misses rewrites. Hence hybrid,
fused by reciprocal rank — it needs no score normalization and no fitted weight, whereas
linear fusion must min-max unbounded BM25 scores (one outlier flattens the rest) and a
mixing alpha that does not transfer across datasets. Validate on a query set, not by
intuition.

## HNSW or IVF-PQ?

HNSW when the vectors fit in RAM, recall must be near-exact, and writes are incremental;
IVF-PQ at billion scale when memory dominates and recall 0.8–0.9 with a raw-vector
rerank is acceptable. Compressed HNSW and DiskANN sit in between. The dials differ: ef /
ef_search for HNSW, nprobe and block count for IVF-PQ.

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[retrieval-and-agent-systems|Retrieval and Agent Systems Map]]

<!-- END GENERATED OBSIDIAN LINKS -->
