---
id: retrieval-augmented-generation
title: Retrieval-Augmented Generation
type: concept
domains: [retrieval, agent-systems]
aliases: [RAG]
level: foundational
relations:
  prerequisites: [sentence-embeddings, vector-database]
  used_by: [agent-memory, root-cause-analysis]
sources: [yuque:150979527, yuque:253935769, yuque:213041038, notion:40ecad4f-b605-803f-9f44-fe97b06ebfbd]
---

# Retrieval-Augmented Generation

RAG retrieves external evidence for a query and places it in the model context before
generation, separating mutable knowledge from model parameters.

An ingestion path parses, chunks, embeds, and indexes documents. A query path embeds
the question, retrieves candidates, optionally filters or reranks them, and builds a
grounded prompt. Failures arise from bad chunk boundaries, low retrieval recall,
stale indexes, misleading sources, or a generator that ignores evidence. Evaluation
must separate retrieval quality from answer quality and verify citations.

Retrieval itself has two complementary halves. Dense embeddings match meaning, so a
paraphrase or a spoken-style query still lands near the right passage, but exact tokens
blur — product codes, error strings and abbreviations drift toward semantically similar
but wrong neighbours. Sparse lexical scoring (TF-IDF, BM25) matches rare tokens exactly
and catches what the embedding misses, yet a rewritten query with no shared keywords
slips past it. Production systems run both and fuse the lists: reciprocal rank fusion
adds 1/(k + rank) per list, which needs no score normalization and no tuned weight,
while linear weighting must min-max each method first — BM25's unbounded scores let one
outlier flatten the rest, and the mixing weight alpha stays dataset-specific. A larger k
in RRF rewards agreement across lists over a single first place. Which failures each
side owns is testable: abbreviations and part numbers fail dense retrieval, paraphrases
fail BM25, and the fix is validated on a real query set rather than assumed.

Chunking decides what a retrieval hit can even contain. Fixed-length splits are cheap
but cut sentences; recursive splitting respects separator priority (paragraph, sentence,
word); semantic splitting cuts where adjacent-sentence embedding distance exceeds a
threshold and costs an embedding pass per document. Table-heavy PDFs need layout-aware
parsing and cleanup first — headers, footers, repeated watermarks, OCR noise, then
re-merging split lines — and a chunk must keep a table's header with its rows. Chunk
size and overlap are chosen by experiment, not taste: 50–100 labelled queries with known
gold chunks, a grid search over size and overlap, and three metrics — recall@k, chunk
utilization (how much of a retrieved chunk is actually cited, i.e. in-chunk noise), and
faithfulness (whether the answer stays inside the retrieved evidence).

When retrieved sources conflict, the prompt should name the rule — prefer the newer
version, compare source authority, state the contradiction — rather than let the model
silently reconcile them.

Hallucination control is layered, and prompt instructions alone are the weakest layer.
The prompt layer asks for inline citations and an explicit "no supporting evidence" answer
instead of a guess. Above it sits semantic verification: split the draft into atomic
claims and have an LLM verifier return a structured verdict per claim — supported,
contradicted, insufficient. Below it sits mechanical checking: the code side confirms every
cited retrieval id and quoted span actually exists. Training-time approaches add
reflection tokens, and a final filter can drop answers retrieved only from low-confidence
index regions. Keep the layers separate when debugging, because a wrong answer can come
from retrieval, from the generator ignoring evidence, or from a verifier that passed
something it should not have.

## Sources

- [RAG](https://www.yuque.com/shakewin/woezs0/kurmygcgi69wb5kv)
- [NVIDIA Agentic AI Training](https://www.yuque.com/shakewin/fidaqi/fgv15n9m42qh9m77)
- [Voice Chatbot](https://www.yuque.com/shakewin/xhs6fk/smzsma1rag73ei59)
- [Tech Interview Questions](https://app.notion.com/p/Tech-Interview-Questions-40ecad4fb605803f9f44fe97b06ebfbd)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[sentence-embeddings|Sentence Embeddings]], [[vector-database|Vector Databases and HNSW]]
- Used by: [[agent-memory|Agent Memory]], [[root-cause-analysis|AI-Assisted Root Cause Analysis]]

<!-- END GENERATED OBSIDIAN LINKS -->
