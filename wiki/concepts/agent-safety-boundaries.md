---
id: agent-safety-boundaries
title: Agent Safety Boundaries
type: concept
domains: [agent-systems, safety]
aliases: [agent permissions, least privilege]
level: advanced
relations:
  prerequisites: [tool-use-function-calling, human-in-the-loop-agents]
  affects: [agent-loop]
sources: [yuque:275632325, yuque:263799689, notion:40ccad4f-b605-8009-a432-e25646df9303]
---

# Agent Safety Boundaries

Agent safety begins below the model: permissions, sandboxing, validation, and policy
must constrain every tool invocation even when the model asks confidently.

Least privilege limits tools and filesystem/network scope; fail-closed defaults block
unknown cases; explicit user rules override permissive modes. Untrusted repository
text and tool results can contain prompt injection, so context inclusion itself is a
security boundary. Logs should record decisions without leaking secrets, and remote
or policy kill switches can contain newly discovered hazards.

Governance is a chain, not a feature: a prompt states intent, a policy or hook decides
whether an action may proceed, an approver classifies, an OS or container sandbox bounds
what can physically happen, and logs make the result auditable. Rules, LLM classifiers,
and sandboxing are three different guarantees, and none of them proves safety. Isolating a
worktree or a branch limits file and branch divergence, not processes, credentials, or
network egress.

A documented promise is not an enforcement path. In one audited coding agent the tool
description said it would error unless the file had been read first, while the source
contained no read-state check at all. Record four states separately: documented behaviour,
configurable option, default-enabled path, and the mechanism that actually blocks.

## Sources

- [Claude Code Analysis](https://www.yuque.com/shakewin/xhs6fk/ru7gng41hd6azwdd)
- [Nanobot Code Review](https://www.yuque.com/shakewin/xhs6fk/ga5n2frllmdao7c3)
- [Harness Engineering Paper Reading](https://app.notion.com/p/Harness-Engineering-Paper-Reading-40ccad4fb6058009a432e25646df9303)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[tool-use-function-calling|Tool Use and Function Calling]], [[human-in-the-loop-agents|Human-in-the-Loop Agents]]
- Affects: [[agent-loop|Agent Loop]]

<!-- END GENERATED OBSIDIAN LINKS -->
