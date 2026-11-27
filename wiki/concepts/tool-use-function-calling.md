---
id: tool-use-function-calling
title: Tool Use and Function Calling
type: concept
domains: [agent-systems, ai-engineering]
aliases: [function calling, tool calling]
level: foundational
relations:
  prerequisites: [transformer-architecture]
  enables: [agent-loop, model-context-protocol]
sources: [yuque:275632325, yuque:263799689, yuque:230859031, notion:40ccad4f-b605-8009-a432-e25646df9303]
legacy_notion_id: 6decad4f-b605-823b-a65a-819b9c567c31
---

# Tool Use and Function Calling

Tool use lets a model select a named capability and emit structured arguments that
a runtime validates and executes.

The schema is part of the model interface: concise names, discriminative descriptions,
strict types, and bounded results improve selection. The runtime owns authorization,
timeouts, idempotency, concurrency, redaction, and error handling; model intent is
not a security decision. Parallel calls help independent reads, while ordered state
changes must remain sequential.

Tool count is not capability. A single bash tool loads operational detail onto the model;
a large typed toolbox moves contract checking, permission scope, concurrency safety, and
rendering into the runtime while spending schema tokens and selection accuracy. That cost
is why deferred loading — show a catalogue, then load the chosen tool's full schema —
appears once a system passes a few dozen tools.

Edit tools sit on a spectrum that reads as a compatibility decision: exact unique-text
matching fails loudly but punishes small quoting drift; fuzzy cascades absorb whitespace
and snippet drift yet can land in the wrong place; patch DSLs express multi-file hunks at
the price of format familiarity; letting the tool call an LLM to repair a failed match adds
latency and must re-verify intent. Choose the contract per model strength, not per product
ideology.

## Sources

- [Claude Code Analysis](https://www.yuque.com/shakewin/xhs6fk/ru7gng41hd6azwdd)
- [Nanobot Code Review](https://www.yuque.com/shakewin/xhs6fk/ga5n2frllmdao7c3)
- [AI Agent](https://www.yuque.com/shakewin/xhs6fk/auotaftct11kqk3g)
- [Harness Engineering Paper Reading](https://app.notion.com/p/Harness-Engineering-Paper-Reading-40ccad4fb6058009a432e25646df9303)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[transformer-architecture|Transformer Architecture]]
- Enables: [[agent-loop|Agent Loop]], [[model-context-protocol|Model Context Protocol]]

<!-- END GENERATED OBSIDIAN LINKS -->
