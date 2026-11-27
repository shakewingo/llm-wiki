---
id: harness-architectures
title: Coding Agent Harness Architectures
type: comparison
domains: [agent-systems, ai-engineering]
aliases: [harness engineering, agent harness comparison]
level: advanced
relations:
  prerequisites: [agent-loop, tool-use-function-calling, context-compaction]
  affects: [multi-agent-orchestration, agent-safety-boundaries]
sources: [notion:40ccad4f-b605-8009-a432-e25646df9303]
---

# Coding Agent Harness Architectures

"Agent = Model + Harness" is a decomposition, not an arithmetic law: capabilities are
not additive and the two halves are not interchangeable. The model proposes actions;
the harness decides what the model can see, what it may do, how actions execute, what
feedback returns, and when the run stops.

Barbaste et al. study eleven coding harnesses by source code — Claude Code, Codex CLI,
Gemini CLI, Mistral Vibe, OpenHands, Aider, Mini-SWE-Agent, Hermes, Pi, OpenCode,
OpenClaw — plus Omnigent as a meta-harness layer. OpenClaw is deliberately a non-SWE
control, so "eleven coding harnesses" already contains a boundary case.

## Seven subsystems

| Dimension | Question worth asking | Variety observed |
|---|---|---|
| D1 Loop | Who decides the next step? How are retries, stuck detection, stopping handled? | plain while-loop, event-log driven, middleware pipeline, verify-on-exit |
| D2 Model integration | How is the model adapted? What lives server-side? Is the cache kept stable? | first-party deep integration, multi-vendor compatibility layer, model-specific prompts |
| D3 Tools and actions | What is the action contract? How do edits match and fail? | bash-only, exact replacement, patch DSL, fuzzy cascade, deferred loading |
| D4 Memory and context | What is visible now, what persists, what is forgotten? | threshold compaction, session trees, markdown memory, extraction plus review |
| D5 Safety and permissions | Who authorizes, who actually blocks, where is the boundary? | prompt rules, hooks, approval classifiers, human approval, OS sandbox |
| D6 Orchestration | Why several agents? How are state, capability, and results shared? | sequential delegation, parallel sub-sessions, thread trees, recursive fork |
| D7 Extensibility | How are procedures and external capabilities installed and constrained? | skills, MCP, hooks, plugins, config, protocol surfaces |

Interface (CLI / IDE / SDK / server) and the session substrate (log, state, resume,
branch) cut across all seven; the paper does not count them as extra subsystems.

## One loop is usually two

An action loop proposes, executes, observes, repeats. A goal-verification loop decides
whether the run may end. The distinction matters because "the model stopped calling
tools" is not evidence the task is done: Aider injects lint/test feedback after edits,
Hermes' verify-on-stop demands verification evidence before exit, OpenHands runs a goal
judge after a run. Each addresses premature completion with a different check, cost,
and reliability. Tests, LLM judges, and human acceptance are all called "verification"
but cover different ground — locate the actual verifier instead of trusting a tool
named `verify`.

## Six design tensions

Tool count versus capability. A single bash tool pushes operational detail onto the
model; typed tools move contract enforcement, permissions, and concurrency safety into
the runtime. Registering many tools costs schema tokens and selection accuracy, which
is why deferred loading — show a catalogue, load on demand — spreads.

Edit contract versus model strength. Exact unique-text matching fails loudly, fuzzy
cascades absorb whitespace drift but risk wrong locations, patch DSLs express
multi-file hunks but punish unfamiliarity. Products differ (Mistral Vibe moved toward
exact matching, OpenCode switches the tool surface per model, Aider picks the edit
format per model), so evaluate the *model × contract* pair, not the harness alone.

Compaction versus memory. Compaction manages the working set; memory accumulates
knowledge across sessions. Compaction is broadly similar (threshold-triggered LLM
summarisation) while the long-term write path diverges: Codex extracts and integrates,
Gemini routes to a review inbox, Hermes keeps bounded snapshots, OpenClaw runs a
pre-reply memory sub-agent. The questions that matter are who may write, when it is
read, how evidence is preserved, and how wrong memories get corrected — more memory
also means more noise, contamination, and cache invalidation.

Rule versus isolation. A prompt tells the model what to do, a policy or hook decides
whether an action is allowed, an approver classifies, an OS sandbox limits what can
physically run. Returning to the repo or a worktree isolates branch and file changes,
not processes, credentials, or network. An LLM approver is a classifier, not a proof.
The paper's sharpest example: a tool description promises an error when a file was not
read first, and the source has no such read-state check.

Multi-agent. Independent context is not an independent filesystem; an independent
process is not permission isolation. Compare what is new versus forked from history,
whether tool permissions can widen, whether cancellation propagates, how concurrent
edits to one file are arbitrated, and who verifies the merged result. Six topologies
appear: single agent, sequential delegation, parallel sub-sessions, hierarchical thread
trees, recursive composition, registry and cross-process protocol. The widely quoted
"about 15x tokens" comes from an external comparison against a simple chat baseline and
must not be generalised to multi-agent versus an optimised single agent.

First-party versus cross-model. The early dichotomy has been revised in the paper
itself: cross-model harnesses do implement caching, thinking modes, and model-specific
prompting, at the cost of maintaining per-vendor compatibility. First-party integration
buys coordinated release timing. The useful question is who maintains the optimisation
and which changes land without a client update.

## Protocol layering

Skills carry procedures and knowledge, MCP exposes external tools and data, ACP lets a
host drive a full agent session, A2A carries inter-agent tasks, hooks and plugins
intervene in the lifecycle. Coverage counts inside a frozen sample (9/11 skills, 8/11
MCP, 6/11 ACP) are adoption inside that sample, not market share, and counterexamples
exist — Pi deliberately ships skills plus a CLI and rejects built-in MCP.

## Product structures, not generations

Full productised runtime; minimal core plus extension host; client/server with SDK;
meta-harness that drives other harnesses as backends; harness auto-optimisation;
continuously running task service. These combine freely. They are not six stages that
every product must pass through, and the last two are illustrated by Google Research
Harness² (the harness itself becomes the optimisation target) and DeepSeek's
dsh-superagent prototype (the task, not the conversation, is the persistent object).

## Evidence discipline

Separate four statement types: what the project documents, what the source code shows
at a pinned commit, what a trace actually did, and what an independent reproduction
supports. A syntax claim can rest on documentation; a "20% better" claim needs a
controlled experiment; one successful trajectory supports that trajectory only.

Version boundaries are part of the claim. The sample is frozen around July 2026, with
April snapshots for eight systems, and Claude Code's source basis is a March snapshot
rather than official July code — the paper concedes weak reproducibility there (§15.6,
p.67). A durable snapshot means source or binary version, model and API version, remote
configuration and feature flags, prompts and skills, initial memory state, permissions
and network, and the task revision.

## How to use this page

Read it as an architecture dictionary and a historical baseline, not a scoreboard. It
answers how these systems are built and why they diverge; it cannot say which is
fastest, most accurate, or cheapest, and it does not establish that complexity causes
capability. Longitudinal comparison is the more transferable method: read version
differences to see where the bottleneck moved, rather than release notes to see what
was added.

## Interview frame

Start with the model/harness split and one concrete failure — a requested file edit
that goes wrong because context was incomplete, the old text did not match uniquely,
permission was denied, or no test ran. Each cause belongs to a different subsystem, and
a stronger model does not remove any of them. Then pick a dimension and describe the
tradeoff with an example rather than a ranking.

## Sources

- [Harness Engineering Paper Reading](https://app.notion.com/p/Harness-Engineering-Paper-Reading-40ccad4fb6058009a432e25646df9303)
- [Harness Engineering: Anatomy, Architecture, and Evolution of Coding Agents](https://arxiv.org/abs/2609.00006)

<!-- BEGIN GENERATED OBSIDIAN LINKS -->
## Obsidian relationships

- Prerequisites: [[agent-loop|Agent Loop]], [[tool-use-function-calling|Tool Use and Function Calling]], [[context-compaction|Context Compaction]]
- Affects: [[multi-agent-orchestration|Multi-Agent Orchestration]], [[agent-safety-boundaries|Agent Safety Boundaries]]

<!-- END GENERATED OBSIDIAN LINKS -->
