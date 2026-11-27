---
id: context-compaction
title: Context Compaction
type: concept
domains: [agent-systems, memory]
aliases: [conversation summarization, context compression]
level: intermediate
relations:
  prerequisites: [agent-memory]
  affects: [agent-loop]
sources: [yuque:261725390, yuque:263799689, yuque:275632325, notion:40ccad4f-b605-8009-a432-e25646df9303]
---

# Context Compaction

Context compaction replaces older conversation detail with a smaller representation
so an agent can continue within the model's context limit.

A safe compactor preserves user instructions, decisions, unresolved work, tool
results needed for verification, and references to durable artifacts. Progressive
layers—recent verbatim messages, older summaries, and long-term indexed facts—lose
less than one all-or-nothing summary. Compaction must be idempotent and auditable;
otherwise repeated summaries amplify mistakes and discard evidence.

Compaction and memory are different mechanisms that get merged in discussion. Compaction
controls the working set inside one session; a memory write path decides what survives it.
Across audited systems compaction converges on threshold-triggered LLM summarisation,
while the write path diverges sharply: extract and integrate, route to a human review
inbox, keep a bounded snapshot, or run a dedicated pre-reply memory sub-agent. The
questions worth asking are who may write, when the result is read back, how evidence is
preserved, how a wrong memory is corrected, and what expires — more memory also means more
noise, contamination, and prompt-cache invalidation.

## Sources

- [Openclaw/Nanobot](https://www.yuque.com/shakewin/xhs6fk/ks4me3zlgov4ma8g)
- [Nanobot Code Review](https://www.yuque.com/shakewin/xhs6fk/ga5n2frllmdao7c3)
- [Claude Code Analysis](https://www.yuque.com/shakewin/xhs6fk/ru7gng41hd6azwdd)
- [Harness Engineering Paper Reading](https://app.notion.com/p/Harness-Engineering-Paper-Reading-40ccad4fb6058009a432e25646df9303)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[agent-memory|Agent Memory]]
- Affects: [[agent-loop|Agent Loop]]

<!-- END GENERATED OBSIDIAN LINKS -->
