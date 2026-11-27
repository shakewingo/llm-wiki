---
id: causal-encoder-decoder
title: Causal Encoder–Decoder (CED)
type: concept
domains: [model-architecture, inference]
aliases: [CED, causal encoder decoder]
level: advanced
relations:
  prerequisites: [kv-cache, self-attention]
  affects: [transformer-inference]
sources: [notion:401cad4f-b605-8051-84f4-c17ffd2902e0]
---

# Causal Encoder–Decoder (CED)

CED attacks prefill-side KV-cache cost rather than decode cost. The motivating
workload is agentic generation, where tool-calling turns repeatedly prefill long
prompts and the K/V projection work, not the attention itself, becomes the bill.

The mechanism: split the stack. The lower half behaves as a *causal encoder* and
produces its projections once. The upper half, the *decoder*, does not recompute K/V
from its own hidden states; it reuses the projected K/V and weights handed up from the
lower half. Only the residual and the upper-half computation remain per layer, so the
expensive projection term is paid once for half the depth instead of twice.

Sliding-window attention complicates the reuse. Realising a windowed K/V needs extra
`n_win` tokens of state per layer, which is not trivial when long multi-turn training
samples are being prefilled. The note records an adaptation called *decoder SWA bounded
replay*: prefill only the last `n_win` tokens for the SWA branch, on the argument that
the effective receptive span the window actually needs is far shorter than the training
sequence. The recorded complexity shift is a prefill term falling from `O(N·L)` to
roughly `O(N·L/2)` plus a bounded replay term.

Two honest limits. First, the exact expression written in the note
(`O(N·L/2 + n_win*2/L)`) is ambiguous and should not be quoted as a formula until the
paper's notation is re-read. Second, *bounded replay* is not independently explained in
the note; treat it as an open question about how the SWA branch reconstructs history it
never prefilled.

The design generalises the usual KV-sharing intuition: MQA/GQA reduce how many K/V
heads are kept, MLA compresses what is stored, and CED reduces how often the projection
is computed at all. All three leave the real question intact — whether the reused state
is still faithful enough for the upper layers.

## Interview frame

"The lower half is computed once as an encoder and passes its K/V projections up, so
the upper half never re-projects. Prefill projection cost roughly halves. The price is
that the SWA branch needs bounded replay and that state correctness now depends on the
handoff."

## Sources

- [DS V4.1-Flash Paper Reading](https://app.notion.com/p/DS-V4-1-Flash-Paper-Reading-401cad4fb605805184f4c17ffd2902e0)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[kv-cache|KV Cache]], [[self-attention|Self-Attention]]
- Affects: [[transformer-inference|Transformer Inference Map]]

<!-- END GENERATED OBSIDIAN LINKS -->
