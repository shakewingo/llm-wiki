---
id: multimodal-ai-systems
title: Multimodal AI Systems
type: concept
domains: [multimodal, applied-ai]
aliases: [vision-language system]
level: intermediate
relations:
  prerequisites: [contrastive-language-image-pretraining, diffusion-model]
  used_by: [responsible-synthetic-personas]
sources: [yuque:181670371, yuque:253935769, yuque:213041038, notion:388cad4f-b605-8074-8c53-ff558a15beb0, notion:423cad4f-b605-807f-bdb6-ca60f48f9930]
---

# Multimodal AI Systems

Multimodal systems align and combine text, image, audio, or video representations so
one modality can retrieve, condition, or generate another.

Common designs pair modality-specific encoders with a shared embedding space or
project visual/audio features into a language model. Vision-language models often
turn image patches into tokens, align them through a learned projector or
cross-attention, and use two-dimensional position schemes for variable resolution.
End-to-end products add speech
recognition, synthesis, retrieval, generation, and streaming orchestration. Alignment
errors compound across stages, so each component and the complete user experience
need evaluation. Consent, provenance, watermarking, and identity protection are
critical when generated voice or likeness is involved.

For real-time voice and video the architectural choice between cascade, thinker–talker, and
native duplex dominates perceived quality far more than model size does; see
[full-duplex speech models](full-duplex-speech-models.md) for the three paradigms, the
latency budget, and why telephony stays on cascades.

## Sources

- [Code Vision Multimodel](https://www.yuque.com/shakewin/nigzu8/kq9vzdczzx6w9b2t)
- [NVIDIA Agentic AI Training](https://www.yuque.com/shakewin/fidaqi/fgv15n9m42qh9m77)
- [Voice Chatbot](https://www.yuque.com/shakewin/xhs6fk/smzsma1rag73ei59)
- [Alisa’s book of LLMs](https://app.notion.com/p/388cad4fb60580748c53ff558a15beb0)
- [实时多模态AI产品研究](https://app.notion.com/p/AI-423cad4fb605807fbdb6ca60f48f9930)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[contrastive-language-image-pretraining|Contrastive Language–Image Pretraining]], [[diffusion-model|Diffusion Models]]
- Used by: [[responsible-synthetic-personas|Responsible Synthetic Personas]]

<!-- END GENERATED OBSIDIAN LINKS -->
