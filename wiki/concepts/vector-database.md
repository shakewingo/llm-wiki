---
id: vector-database
title: Vector Databases and HNSW
type: concept
domains: [retrieval, systems]
aliases: [vector store, HNSW, approximate nearest-neighbor search]
level: intermediate
relations:
  prerequisites: [sentence-embeddings, sparse-representations]
  enables: [retrieval-augmented-generation]
sources: [yuque:150979527, yuque:253935769, notion:40ecad4f-b605-803f-9f44-fe97b06ebfbd]
---

# Vector Databases and HNSW

A vector database stores embeddings plus metadata and serves similarity search.
Approximate nearest-neighbor indexes trade exactness for latency and scale.

Mechanically, a node's level is drawn from a distribution decaying by M per layer, so the
top layer holds roughly one node and the max level sits near log_M N. Search descends from
the top with ef = 1 (pure greedy, just to find a good entry point) and runs best-first
search with ef_search at layer 0; ef = 1 degenerates into a local minimum, and each
expansion costs up to M0 distance computations of O(d). Insertion draws a level, links
neighbors from min(top, l) down to layer 0, adds the reverse edges, and re-selects a
neighbor's set once its degree passes the cap (2M at layer 0, M above).

IVF-PQ splits the problem differently: k-means trains nlist coarse centroids, each vector
is stored as its residual to the nearest centroid, and product quantization cuts that
residual into m blocks with 2^b codewords each — a database vector becomes m short
indices. Search probes the nprobe nearest lists, builds one distance table per bucket
(query residual against every codeword of each block), and sums table lookups per
candidate. That sum is the exact distance to the reconstructed vector and only an
approximation to the original.

The choice is a memory/recall trade: HNSW stores full vectors plus edges, needs the data
in RAM, gives the highest recall and takes incremental writes; IVF-PQ is far smaller and
cheaper, accepts recall around 0.8–0.9 and needs periodic rebuilds as the distribution
shifts. Between them sit scalar/PQ-compressed HNSW (HNSW_SQ, HNSW_PQ), IVF_SQ8 (about 4×
compression, small loss), SSD-resident graph indexes such as DiskANN, and an IVF-PQ pass
followed by a rerank against raw vectors. Cosine similarity and Euclidean distance agree
once vectors are L2-normalized; without normalization cosine ignores magnitude while
Euclidean does not.

HNSW builds a multilayer proximity graph: sparse upper layers provide long jumps,
and dense lower layers refine local neighbors. Search breadth controls a recall versus
latency tradeoff; construction parameters affect memory and index quality. Production
systems also need metadata filtering, versioned embeddings, deletion, tenancy, and
reindexing. High vector recall is useful only if retrieved chunks are relevant to the
downstream answer.

## Sources

- [RAG](https://www.yuque.com/shakewin/woezs0/kurmygcgi69wb5kv)
- [NVIDIA Agentic AI Training](https://www.yuque.com/shakewin/fidaqi/fgv15n9m42qh9m77)
- [Tech Interview Questions](https://app.notion.com/p/Tech-Interview-Questions-40ecad4fb605803f9f44fe97b06ebfbd)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[sentence-embeddings|Sentence Embeddings]], [[sparse-representations|Sparse Representations]]
- Enables: [[retrieval-augmented-generation|Retrieval-Augmented Generation]]

<!-- END GENERATED OBSIDIAN LINKS -->
