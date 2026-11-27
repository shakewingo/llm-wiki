---
id: full-duplex-speech-models
title: Full-Duplex Speech Models
type: concept
domains: [multimodal, inference]
aliases: [realtime voice models, full-duplex voice]
level: advanced
relations:
  prerequisites: [multimodal-ai-systems]
  affects: [model-architecture-and-generation]
sources: [notion:423cad4f-b605-807f-bdb6-ca60f48f9930]
---

# Full-Duplex Speech Models

Real-time voice interaction is an architecture question before it is a model question.
Three paradigms answer it differently, and the cheapest one still dominates production.

Cascade (ASR → LLM → TTS) remains the most common production design. Its engineering
is a latency budget: network plus turn detection plus ASR plus LLM first token plus TTS
first packet. Well-tuned systems reach roughly 500–800 ms by using a semantic turn
detector rather than silence thresholds, streaming every stage including half-sentences
into TTS, and handling barge-in by stopping playback and truncating context to what was
actually spoken. The tradeoff is that prosody, emotion, and laughter are lost at the
text bottleneck, and interruptions feel mechanical.

Thinker–Talker halves the pipeline: encoders feed an LLM that emits semantic hidden
states, and a streaming speech decoder generates audio tokens directly, removing the ASR
and TTS round trips. It is still turn-taking — half duplex — with a speech-native
output.

Native full duplex models both the user's and the model's audio streams on one timeline,
so every frame the model is listening and simultaneously deciding whether to speak or
stay silent. Backchannel ("mm-hmm"), interruption, and being cut off become learned
behaviours rather than external rules. The recurring components are a neural audio codec
that turns audio into discrete tokens at a fixed frame rate, multi-stream modelling on
a shared clock, an *inner monologue* that predicts aligned text tokens first so
reasoning survives, fixed-size time chunking (160 ms blocks in one production system),
and optional direct face or expression output instead of a separate talking-head
renderer.

The honest limits: tool use and reasoning still trail text LLMs, training needs real
two-person conversation data rather than scripted turns, and safety alignment is harder
because the model speaks while it is still thinking — an utterance cannot be recalled.
That is why telephony and support, where controllability dominates, stay on cascades
while companionship and natural conversation move end to end.

## Commercial read

Revenue sits in the voice layer and the infrastructure layer rather than in end-to-end
omni models: TTS vendors, ASR vendors, and WebRTC-plus-agent frameworks are the ones
reporting scale, while several full-duplex models are still gated previews. Per-minute
prices are falling fast, which compresses pure model margin and pushes value outward to
vertical applications and to transport, orchestration, and evaluation.

## Interview frame

"Three tiers — cascade, thinker–talker, native duplex. Cascade wins on latency
engineering and tool access, duplex wins on naturalness but loses tool competence, data
cost, and safety. Pick by whether the scenario needs controllability or presence."

## Sources

- [实时多模态AI产品研究](https://app.notion.com/p/AI-423cad4fb605807fbdb6ca60f48f9930)
- [Moshi](https://arxiv.org/abs/2410.00037)
- [Qwen3-Omni tech report](https://arxiv.org/html/2509.17765v1)
- [MiniCPM-o 4.5](https://arxiv.org/abs/2604.27393)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[multimodal-ai-systems|Multimodal AI Systems]]
- Affects: [[model-architecture-and-generation|Model Architecture and Generation Map]]

<!-- END GENERATED OBSIDIAN LINKS -->
