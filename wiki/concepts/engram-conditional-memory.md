---
id: engram-conditional-memory
title: Engram Conditional Memory
type: concept
domains: [model-architecture, memory]
aliases: [Engram]
level: advanced
relations:
  prerequisites: [sparse-representations, transformer-architecture]
  contrasts_with: [mixture-of-experts]
sources: [yuque:260446359, notion:401cad4f-b605-8051-84f4-c17ffd2902e0]
---

# Engram Conditional Memory

Engram adds deterministic hashed n-gram lookup to a Transformer as a complementary
sparsity axis to MoE's conditional computation.

Tokenizer compression reduces redundant forms, multi-head hashing mitigates
collisions, and context-aware gating suppresses noisy retrieved embeddings. Because
indices depend on input tokens rather than hidden-state routing, large tables can be
sharded during training or offloaded to host memory during inference. The benefit is
cheap factual-pattern lookup; risks include collisions, stale memorization, and
system bottlenecks when table access is not hidden behind computation.

A later release keeps two Engram modules, placed early and mid-depth (layers 1 and 14,
counting the indexer from zero), to decouple memorisation from computation inside the
Transformer, and changes two details from the original design. The short causal
convolution in context-aware gating is dropped because its inference complexity outweighed
its gain. The embedding parameters move to a momentum-based update followed by Sinkhorn
balancing so the table stays on a normalised simplex — the source note flags that step as
not yet understood, so the rationale stays unverified here.

At inference, deterministic addressing lets the host prefetch embeddings from host memory
over background RDMA, and the first module's prefetch overlaps with the first Transformer
block's compute, hiding part of the transfer latency behind useful work.

## Sources

- [Engram](https://www.yuque.com/shakewin/woezs0/ef3x6lg83t6od3gi)
- [DS V4.1-Flash Paper Reading](https://app.notion.com/p/DS-V4-1-Flash-Paper-Reading-401cad4fb605805184f4c17ffd2902e0)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[sparse-representations|Sparse Representations]], [[transformer-architecture|Transformer Architecture]]
- Contrasts with: [[mixture-of-experts|Mixture of Experts]]

<!-- END GENERATED OBSIDIAN LINKS -->
