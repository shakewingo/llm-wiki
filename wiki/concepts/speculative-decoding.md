---
id: speculative-decoding
title: Speculative Decoding
type: concept
domains: [inference]
aliases: [speculative sampling]
level: intermediate
relations:
  prerequisites: [causal-attention]
  affects: [kv-cache]
sources: [yuque:267998979, yuque:241299652, notion:388cad4f-b605-8074-8c53-ff558a15beb0, notion:401cad4f-b605-8051-84f4-c17ffd2902e0]
legacy_notion_id: 0e8cad4f-b605-82e9-ae12-813a91ea3581
---

# Speculative Decoding

Speculative decoding lets a cheap draft model propose several tokens and asks the
target model to verify them in one parallel forward pass.

For greedy decoding, matching target choices can be accepted directly. For sampling,
accept/reject and correction distributions are required so the final samples still
follow the target model distribution. Speedup depends on acceptance length and the
draft-to-target cost ratio; a slow or poorly aligned draft can make the method lose.

Verification also complicates KV-cache rollback and branching. The core result is
lower latency without changing the target distribution, not fewer target parameters.

## Interview answer

“A draft proposes multiple tokens, and the target verifies them in parallel. The
method helps when acceptance is high and drafting is cheap; sampling needs rejection
correction to preserve the target distribution.”

A recent design replaces sequential drafting with a semi-autoregressive one and schedules
verification from measured throughput rather than from acceptance length alone. Three
transformer blocks run one forward pass to emit base logits for five draft positions at
once, while a lightweight Markov head models dependence between the drafted tokens. A
confidence head predicts per-position conditional acceptance, which yields prefix-survival
probabilities; a scheduler then combines those estimates with profiled engine throughput
curves to pick a verification length per request, maximising system-level expected token
throughput under current load instead of per-request speed. Training is also staged
differently: the drafting head is trained after pre-training and then jointly with the
backbone in post-training, without propagating gradients from the drafting objective into
the backbone — unlike multi-token-prediction heads trained jointly during pre-training.

## Sources

- [MTP](https://www.yuque.com/shakewin/woezs0/xsgrva9gef5pwz5n)
- [DeepSeek Paper Reading](https://www.yuque.com/shakewin/woezs0/agn9y7w2skcvzzrk)
- [Alisa’s book of LLMs](https://app.notion.com/p/388cad4fb60580748c53ff558a15beb0)
- [DS V4.1-Flash Paper Reading](https://app.notion.com/p/DS-V4-1-Flash-Paper-Reading-401cad4fb605805184f4c17ffd2902e0)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[causal-attention|Causal Attention]]
- Affects: [[kv-cache|KV Cache]]

<!-- END GENERATED OBSIDIAN LINKS -->
