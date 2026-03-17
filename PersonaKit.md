# PersonaKit.md

## Purpose of this document

This document preserves the direction, scope, language, and constraints of PersonaKit.

It exists to help maintainers and coding agents keep the project aligned as implementation grows.

If the repo starts drifting, this document is the corrective reference.

## 1. Project purpose

PersonaKit is an open-source behavior-conditioning layer for AI agents.

Its purpose is not just to give agents more context.

Its purpose is to help agents:

- write more like the user
- respond more like the user
- decide more like the user
- behave more like the user during task execution

The core question is:

> How should the agent behave for this user?

## 2. Canonical positioning

Use these statements consistently.

- Tagline: **Make AI agents behave more like you.**
- Core definition: **PersonaKit is an open-source behavior-conditioning layer for AI agents.**
- Expansion: **It compiles user identity, recent state, memory-backed patterns, and feedback into runtime behavior policy.**
- Key differentiator: **PersonaKit is not just memory for agents; it is behavior policy for personalization.**

## 3. What PersonaKit is

PersonaKit is:

- open source
- agent-first
- runtime-oriented
- focused on behavior-level personalization
- centered on inspectable `BehaviorPolicy`
- modular enough to sit inside larger agent stacks
- adaptive, but explicit
- minimal and credible before becoming broad

The right mental model is not “a chatbot app” or “a user database.”

The right mental model is:

> a behavior layer inside an agent system

## 4. What PersonaKit is not

PersonaKit is not:

- a generic memory infrastructure project
- a generic personalization database
- a vector-store product
- a style-only writing mimic tool
- a prompt library
- a broad agent framework
- a world model
- a black-box digital self

If the repo starts becoming any of those, it is drifting.

## 5. What makes PersonaKit unique

The differentiator is not memory alone.

The differentiator is:

- behavior-level personalization
- runtime compilation into policy
- inspectability
- editability
- explicit feedback-driven adjustment

The project should feel like a behavior engine for agents, not a bag of user facts.

## 6. Core building blocks

### Identity Profile

Stable user behavior traits such as:

- tone
- formality
- directness
- verbosity
- structure preference
- caution
- decision style

### Recent State

Temporary context such as:

- busy
- low energy
- needs concise output
- current goal
- temporary constraints

### Memory Patterns

Behavior-relevant learned patterns such as:

- preferred openings
- structure habits
- decision tendencies
- avoid rules

### BehaviorPolicy

The most important object in the system.

It must remain:

- readable
- inspectable
- self-explaining
- runtime-usable

### Feedback Loop

Feedback should update behavior in bounded, explainable ways.

Feedback is not allowed to become hidden black-box adaptation.

## 7. Intended architecture

```text
Identity Profile
Recent State
Memory Patterns
        ↓
Behavior Compiler
        ↓
BehaviorPolicy
        ↓
Runtime Conditioning
        ↓
Agent Output / Task Behavior
        ↓
User Feedback
        ↓
Profile + Memory Updates
        ↓
Updated BehaviorPolicy
```

The compiler is the heart of the system.

The policy is the main artifact.

## 8. MVP boundaries

The MVP must include:

- typed schemas
- local JSON persistence
- profile, state, and memory ingestion
- task-aware behavior compilation
- runtime rendering of `BehaviorPolicy`
- inspectable explanations
- feedback-driven updates
- demos and tests

The MVP should not include:

- retrieval infrastructure
- vector databases
- multi-agent orchestration
- UI-first product work
- distributed infra
- black-box adaptation
- broad “personal AI platform” scope

## 9. Design principles

1. Behavior over biography
2. Policy over prompt hacks
3. Inspectable over magical
4. Small bounded updates over hidden adaptation
5. Agent-first always
6. Minimal but credible

## 10. Messaging discipline

Always emphasize:

- behavior-conditioning
- behavior policy
- agent-first design
- inspectability
- editability
- adaptive but explicit behavior

Avoid dangerous framing like:

- “AI clone”
- “digital self”
- “full personal replica”
- “predicts your identity”

## 11. Operational meaning of “more like you”

“More like you” should stay grounded in observable behavior.

### Surface behavior

- tone
- wording intensity
- verbosity
- directness

### Structural behavior

- summary-first vs detail-first
- short reply vs developed explanation
- recommendation-first vs options-first

### Decision behavior

- pragmatic vs exploratory
- cautious vs decisive
- tradeoff-aware vs exhaustive

### Execution behavior

- fast narrowing vs broad exploration
- concise output when busy
- stronger next-step framing when needed

If PersonaKit only affects surface style, it is too shallow.

## 12. Evaluation philosophy

Evaluation should stay modest and honest.

Useful early standards:

- the user says the output feels more like them
- fewer repeated corrections
- more stable behavior across repeated tasks
- visible policy change after feedback

Avoid overclaiming identity matching.

## 13. Risks to avoid

### Risk: generic memory drift

Countermeasure:

- keep `BehaviorPolicy` central

### Risk: style-only drift

Countermeasure:

- keep decision behavior and task behavior in demos and APIs

### Risk: framework drift

Countermeasure:

- do not add orchestration or general agent plumbing

### Risk: creepy framing

Countermeasure:

- emphasize user control, inspectability, and bounded adaptation

### Risk: black-box feedback loop

Countermeasure:

- keep updates deterministic, small, and explainable

## 14. Implementation guidance for coding agents

Prefer:

- Python
- typed models
- local JSON storage
- deterministic compiler logic
- explicit control flow
- readable tests
- concise demos

Do not:

- add unnecessary infrastructure
- hide behavior in large opaque prompts
- turn the project into a memory platform
- weaken `BehaviorPolicy` centrality
- introduce adaptation that cannot be explained

## 15. Final alignment questions

When making changes, ask:

1. Does this make the agent behave more like the user?
2. Is the result centered on `BehaviorPolicy`?
3. Is the change inspectable?
4. Is adaptation explicit and bounded?
5. Does this avoid generic memory/product/framework drift?
6. Would this make the demos and README clearer?

If multiple answers are “no”, the project is drifting.
