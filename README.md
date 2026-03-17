# PersonaKit

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![Version 0.1.0](https://img.shields.io/badge/version-0.1.0-black.svg)](./pyproject.toml)
[![CI](https://github.com/ronut01/PersonaKit/actions/workflows/ci.yml/badge.svg)](https://github.com/ronut01/PersonaKit/actions/workflows/ci.yml)

**Make AI agents behave more like you.**

PersonaKit is an open-source **behavior-conditioning layer for AI agents**.

It helps agents write, respond, decide, and behave more like the user. PersonaKit is built for **existing agent stacks**. It does not replace your agent framework. It gives your agent a runtime **BehaviorPolicy** compiled from profile, recent state, memory patterns, task type, and feedback.

**Not just memory for agents. Behavior policy for personalization.**

For the canonical project direction, scope boundaries, and design principles, see [PersonaKit.md](./PersonaKit.md).

## Why PersonaKit exists

Most personalization systems stop at factual personalization. They help an AI system remember facts **about** the user:

- preferences
- prior interactions
- saved memories
- current context

That matters, but it does not solve the harder problem:

> **How should the agent behave for this user?**

PersonaKit focuses on **behavior-level personalization**:

- how direct the agent should be
- how much structure it should use
- how decisive it should sound
- which tradeoffs it should prefer
- what it should avoid because it does not feel like the user
- how behavior should adapt after feedback

## Why download PersonaKit?

If you already have an agent stack, PersonaKit gives you a **drop-in behavior layer**.

Use it to add:

- more user-like writing and replies
- more user-like recommendation framing
- task-aware behavior changes for email, short replies, recommendations, and similar workflows
- bounded, inspectable adaptation through feedback
- a readable `BehaviorPolicy` artifact that you can inspect, render, and inject into runtime prompts

PersonaKit is designed to sit **inside** your existing agent workflow, not replace it.

## What PersonaKit is

PersonaKit is:

- open source
- agent-first
- runtime-oriented
- focused on user-conditioned behavior
- centered on an inspectable `BehaviorPolicy`
- adaptive, but explicit
- narrow enough to integrate into existing systems

### Core idea

PersonaKit compiles:

- **Identity Profile**
- **Recent State**
- **Memory Patterns**
- **Task Type**
- **Feedback**

into a runtime **BehaviorPolicy** that an agent can directly use.

## What PersonaKit is not

PersonaKit is **not**:

- a generic memory database
- a vector store product
- a chatbot UI
- a prompt-template pack
- a style-only writing tool
- a general agent framework
- a black-box adaptive system

PersonaKit does not try to own your full stack. It provides a **behavior layer** that fits between user signals and agent execution.

## Where PersonaKit fits

```text
Profile + State + Memory + Task Type + Feedback
                    ↓
              PersonaKit Compiler
                    ↓
              BehaviorPolicy
                    ↓
         Your Existing Agent Runtime
                    ↓
              Agent Output / Action
```

Use PersonaKit with:

- coding agents
- assistant agents
- tool-using runtimes
- custom Python agent loops

## Core concepts

### 1. Identity Profile

Relatively stable user traits such as:

- tone
- formality
- directness
- verbosity
- structure preference
- caution
- decision style

### 2. Recent State

Temporary state such as:

- busy vs relaxed
- low energy vs focused
- needs concise output
- current goal
- temporary constraints

### 3. Memory Patterns

Behavior-relevant learned signals such as:

- preferred openings
- repeated structure habits
- repeated decision tendencies
- avoided behaviors

### 4. BehaviorPolicy

The central runtime artifact.

A `BehaviorPolicy` is:

- readable
- inspectable
- self-explaining
- task-aware
- ready to render into runtime conditioning

### 5. Feedback Loop

PersonaKit supports bounded, inspectable feedback such as:

- `more_like_me`
- `less_like_me`
- `too_wordy`
- `too_formal`
- `not_direct_enough`
- `too_indirect`
- `good_style_wrong_decision`

These updates modify relevant profile traits or memory weights in explicit, testable ways.

## Installation

PersonaKit currently supports source installation from the repository root.

```bash
git clone https://github.com/ronut01/PersonaKit.git
cd PersonaKit
python -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
```

For a runtime-only install without test dependencies:

```bash
pip install -e .
```

## Quickstart

```python
from personakit import PersonaKit
from personakit.runtime import render_behavior_block

pk = PersonaKit(data_dir="data")

pk.ingest_profile(
    user_id="demo_user",
    profile={
        "tone": "calm",
        "formality": 0.45,
        "directness": 0.78,
        "verbosity": 0.40,
        "structure_preference": 0.70,
        "caution": 0.68,
        "decision_style": "pragmatic",
        "preferences": {"likes_summaries_first": True},
        "avoid_patterns": ["long disclaimers"],
    },
)

pk.update_recent_state(
    user_id="demo_user",
    state={
        "busy": True,
        "needs_concise_output": True,
        "current_goal": "pick one vendor quickly",
    },
)

pk.add_memory_patterns(
    user_id="demo_user",
    patterns=[
        {
            "type": "decision",
            "pattern": "Prefer practical options with low switching cost.",
            "weight": 0.92,
        },
        {
            "type": "writing",
            "pattern": "Lead with the conclusion.",
            "weight": 0.84,
        },
    ],
)

policy = pk.build_behavior_policy(
    user_id="demo_user",
    task_type="recommendation",
    recent_input="Need one clear recommendation, not a long comparison.",
)

print(render_behavior_block(policy))
print(pk.explain_behavior_policy("demo_user", "recommendation"))
```

## How PersonaKit fits into an agent stack

PersonaKit is designed to work **with** existing agents.

A typical flow looks like this:

1. Load user profile, recent state, and memory patterns.
2. Compile a task-aware `BehaviorPolicy`.
3. Render or inject that policy into your agent runtime.
4. Run the agent as usual.
5. Record feedback and update future behavior.

```python
from personakit import PersonaKit
from personakit.runtime import render_behavior_block

pk = PersonaKit(data_dir="data")

policy = pk.build_behavior_policy(
    user_id="demo_user",
    task_type="recommendation",
    recent_input="Need one practical recommendation.",
)

behavior_block = render_behavior_block(policy)

messages = [
    {"role": "system", "content": behavior_block},
    {
        "role": "user",
        "content": "Recommend one project management tool for a small team.",
    },
]

# Pass these messages into your existing agent or model runtime.
# PersonaKit conditions the behavior of your agent stack.
```

## Example BehaviorPolicy JSON

```json
{
  "task_type": "recommendation",
  "voice": [
    "Use a calm tone.",
    "State the main point early.",
    "Sound decisive and trustworthy when giving a recommendation."
  ],
  "structure": [
    "Start with a summary or conclusion before supporting detail.",
    "State the recommendation early after a brief frame.",
    "Name the key tradeoff behind the recommendation."
  ],
  "decision_bias": [
    "Favor a pragmatic decision style.",
    "Commit to one recommendation when the signal is strong enough.",
    "Reflect the learned decision pattern: Prefer practical options with low switching cost."
  ],
  "avoid": [
    "Avoid long disclaimers.",
    "Avoid presenting several equivalent options without ranking them."
  ],
  "selected_memory_patterns": [
    "Prefer practical options with low switching cost."
  ]
}
```

## Example feedback-driven update

```python
record = pk.record_feedback(
    user_id="demo_user",
    task_id="task_001",
    task_type="recommendation",
    recent_input="Need one practical recommendation.",
    feedback={
        "label": "not_direct_enough",
        "notes": "The recommendation still sounds too softened.",
    },
)

print(record.application_summary.explanation)
```

## Example output

```text
Applied feedback label=not_direct_enough.
Feedback was applied against task_type=recommendation.
Profile trait directness changed from 0.62 to 0.70 (delta +0.08) because Increase directness after not_direct_enough feedback.
Expected next-policy effects:
- Future policies should increase directness.
```

## Running the demos

Run the examples from the repository root after installing the package in editable mode:

```bash
python -m examples.recommendation_demo
python -m examples.feedback_demo
python -m examples.policy_inspect
python -m examples.email_demo
```

## Design principles

PersonaKit stays narrow on purpose:

- behavior over biography
- policy over prompt hacks
- inspectable over magical
- adaptive but explicit
- agent-first, not app-first

## Roadmap

### v0.1

- local JSON storage
- typed schemas
- task-aware behavior compilation
- memory selection
- runtime behavior rendering
- inspectable feedback-driven updates
- comparison demos

### v0.2

- richer pattern extraction from examples
- stronger task coverage
- better feedback interpretation
- lightweight evaluation scripts

### v0.3

- framework adapters
- richer policy explanation tooling
- more nuanced behavior update strategies
- optional integration surfaces

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for contribution guidelines and project fit.

## License

PersonaKit is released under the MIT License. See [LICENSE](./LICENSE) for details.

## Current status

PersonaKit is an early open-source MVP focused on one core idea:

> **Make AI agents behave more like the user.**

If you are building an existing agent stack and want a behavior layer rather than just a memory layer, PersonaKit is for you.
