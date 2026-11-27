---
id: multi-agent-orchestration
title: Multi-Agent Orchestration
type: concept
domains: [agent-systems, ai-engineering]
aliases: [agent teams, supervisor-worker agents]
level: advanced
relations:
  prerequisites: [agent-loop, tool-use-function-calling]
  optimized_by: [human-in-the-loop-agents]
sources: [yuque:241262981, yuque:275632325, notion:40ccad4f-b605-8009-a432-e25646df9303, notion:423cad4f-b605-801d-ab93-c75e77cd03dc]
legacy_notion_id: 65ccad4f-b605-838e-a8bb-01e26225101f
---

# Multi-Agent Orchestration

Multi-agent orchestration decomposes work among specialized model loops and combines
their results through supervisor/worker, handoff, debate, or hierarchical patterns.

Parallelism helps only for independent subtasks. Shared files, vague ownership, and
duplicated context cause conflicts and token waste. A coordinator should send concrete
evidence and acceptance criteria rather than asking workers to rediscover context.
Lifecycle cleanup, cancellation, budgets, and structured messages are essential.

Six topologies recur: single loop, sequential delegation, parallel sub-sessions,
hierarchical thread trees, recursive composition, and registry or cross-process protocol.
They can share a shape while differing completely in state and permission handling, so
compare what is forked versus fresh, whether a child can widen its tool permissions,
whether cancellation propagates, how concurrent edits to one file are arbitrated, and who
verifies the merged result. Independent context is not an independent filesystem, and an
independent process is not permission isolation.

Product shape matters as much as topology. One shipped product treats the *bot* rather
than the conversation as the persistent object: each bot carries its own memory, routines,
and tools; every bot on an account shares one cloud computer and one browser, and the
vendor states explicitly that bots are not a security boundary; coordination happens in
bounded group chats plus direct handoffs, with no kanban or assignment surface, leaving
prioritisation to a coordinating bot and decisions to the human. That account comes from
vendor documentation rather than independent evaluation, so published multi-agent failure
taxonomies remain the better first read before adding agents.

## Sources

- [RCA Agent](https://www.yuque.com/shakewin/xhs6fk/igcgrrffw77ehu2z)
- [Claude Code Analysis](https://www.yuque.com/shakewin/xhs6fk/ru7gng41hd6azwdd)
- [Harness Engineering Paper Reading](https://app.notion.com/p/Harness-Engineering-Paper-Reading-40ccad4fb6058009a432e25646df9303)
- [Team Agent产品研究](https://app.notion.com/p/Team-Agent-423cad4fb605801dab93c75e77cd03dc)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[agent-loop|Agent Loop]], [[tool-use-function-calling|Tool Use and Function Calling]]
- Optimized by: [[human-in-the-loop-agents|Human-in-the-Loop Agents]]

<!-- END GENERATED OBSIDIAN LINKS -->
