# Contributing to PersonaKit

Thanks for your interest in contributing to PersonaKit.

PersonaKit is an open-source **behavior-conditioning layer for AI agents**. The project is intentionally narrow: it focuses on turning user signals into an inspectable runtime `BehaviorPolicy`.

Before contributing, please make sure you understand what PersonaKit is and is not.

## Read this first

Please read:
- `README.md`
- `PersonaKit.md`

These documents define the project's purpose, scope, and identity.

## Project direction

PersonaKit should remain:

- behavior-focused
- agent-first
- runtime-oriented
- inspectable
- adaptive but explicit

PersonaKit should **not** drift into:
- a generic memory infrastructure project
- a vector database
- a chatbot UI
- a prompt-template pack
- a broad agent framework
- a black-box adaptive system

## Good contributions

Good contribution areas include:
- task-type behavior improvements
- policy explanation improvements
- feedback update clarity
- integration examples for external agent stacks
- tests for inspectability and policy changes
- documentation improvements
- adapters that preserve PersonaKit's narrow role

## Before opening a PR

Please check:

1. Does this change keep `BehaviorPolicy` central?
2. Does this improve behavior-level personalization rather than generic memory?
3. Is the change inspectable and explainable?
4. Does it keep PersonaKit narrow and integration-friendly?
5. Does it avoid unnecessary infrastructure?

If several answers are “no,” the change may not fit the project.

## Development

Typical workflow:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add or update tests
5. Open a pull request with a clear explanation

## Pull request guidance

A good PR should include:
- what changed
- why it matters
- how it relates to PersonaKit’s project identity
- what behavior or policy effect it introduces
- any updated docs or examples if relevant

## Issues and discussions

If you are unsure whether an idea fits, open an issue first and explain:
- the use case
- the expected behavior impact
- why it belongs in PersonaKit rather than a general agent framework

Thanks for helping keep PersonaKit focused and useful.
