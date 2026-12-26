---
id: sparse-representations
title: Sparse Representations
type: concept
domains: [foundations, systems]
aliases: [sparse matrix]
level: foundational
relations:
  enables: [vector-database, mixture-of-experts]
sources: [yuque:224766388, yuque:150979527, yuque:245719568]
---

# Sparse Representations

A sparse representation stores only nonzero values and their indices instead of a
full dense array. One-hot features are the simplest example: dimensionality may be
large while each row contains only a few active entries.

Formats such as CSR favor row slicing and matrix multiplication, while CSC favors
column access. Sparsity saves memory and compute only when kernels can exploit the
pattern; irregular access, indexing overhead, or conversion to dense form can erase
the benefit. Modern AI uses several kinds of sparsity, from retrieval and expert
routing to sparse attention, but their hardware behavior differs.

## Lexical retrieval: TF-IDF and BM25

TF-IDF weights a term by its frequency in one document multiplied by the inverse of how
many documents contain it, so ubiquitous words flatten out and rare ones carry the
signal. The per-document result is a huge, sparse, normalized feature vector — usable for
similarity scoring directly, or as the feature side of a linear model that predicts which
document a passage came from. Char and word n-gram variants widen the vocabulary cheaply.

BM25 is the variant production search actually uses. It keeps the IDF × TF shape but adds
two corrections: the term-frequency term saturates, so the tenth occurrence earns far less
than the second, and it is normalized by document length relative to the average length,
so a match inside a short document counts more than the same match inside a long one.

Sparse lexical scoring is the exact-token half of retrieval, complementary to dense
embeddings rather than replaced by them; hybrid pipelines fuse the two ranked lists. The
sparse vectors stay sparse — this is inverted-index scoring, not the compressed dense
embeddings of PQ.

## Sources

- [ML Knowledge](https://www.yuque.com/shakewin/aqegd7/hbm8c659b0bm0bf8)
- [RAG](https://www.yuque.com/shakewin/woezs0/kurmygcgi69wb5kv)
- [Knowledge Puzzle](https://www.yuque.com/shakewin/woezs0/fvhczuilmmhpf6t4)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Enables: [[vector-database|Vector Databases and HNSW]], [[mixture-of-experts|Mixture of Experts]]

<!-- END GENERATED OBSIDIAN LINKS -->
