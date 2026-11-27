---
id: dynamic-sparse-attention
title: Dynamic Sparse Attention
type: concept
domains: [model-architecture, inference, training]
aliases: [DSA]
level: advanced
relations:
  prerequisites: [self-attention, multi-head-latent-attention]
  affects: [kv-cache]
sources: [yuque:267998961, yuque:241299652, notion:401cad4f-b605-8051-84f4-c17ffd2902e0]
---

# Dynamic Sparse Attention

DSA uses a lightweight learned indexer to select the top-$k$ relevant cached
positions before the main attention computation.

After dense warm-up, sparse training co-trains the indexer toward the main model's
attention distribution while the main model attends only to selected entries. The
main attention work changes from $O(L^2)$ to approximately $O(Lk)$ in training and
from reading $L$ cache rows to $k$ rows per decode query, plus the cheaper indexer
scan. DeepSeek's implementation builds on MLA's absorbed decode representation.

Quality depends on retrieval recall. An indexer that misses an important token saves
compute but irreversibly removes that evidence from the main attention calculation.

## Interview answer

“DSA learns a cheap indexer that retrieves top-k positions, then runs expensive
attention only on them. It reduces long-context compute and cache reads, but turns
retrieval recall into a model-quality risk.”

A hierarchical variant attacks the indexer instead of the attention. Recomputing top-k
indices at every step is itself expensive, and deeper top-k sets tend to be constrained by
shallower ones while clustering into regions. That permits a blockwise computation: score
each block, keep its maximum and position, select the top-k blocks, then refine inside them.
The coarse block set admits more candidates than the final top-k while removing most of the
candidate scoring, and the hierarchy lets a deeper indexer reuse the shallower layer's
candidates. Cache precision is the parallel lever here — quantisation-aware training for
the indexer's q/k plus an FP4 main KV cache that halves HBM storage and offload traffic
while the sliding-window branch keeps FP8.

## Sources

- [DSA / CSA / HCA](https://www.yuque.com/shakewin/woezs0/kh0uap4zmflsimws)
- [DeepSeek Paper Reading](https://www.yuque.com/shakewin/woezs0/agn9y7w2skcvzzrk)
- [DS V4.1-Flash Paper Reading](https://app.notion.com/p/DS-V4-1-Flash-Paper-Reading-401cad4fb605805184f4c17ffd2902e0)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[self-attention|Self-Attention]], [[multi-head-latent-attention|Multi-Head Latent Attention]]
- Affects: [[kv-cache|KV Cache]]

<!-- END GENERATED OBSIDIAN LINKS -->
