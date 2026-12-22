# Requirement Briefing Template

**Purpose**: a template for humans to voice the key judgments of a requirement to an AI. Routine pages, CRUD, loading states, form validation, and API breakdown can be inferred by the AI; this template covers only the judgments **the AI is likely to guess wrong and that determine requirement quality and solution direction** — what you want, why the trade-off matters, and where the AI must not guess.

**Usage**: aim for 5 to 10 minutes; you do not need to answer every line, only the most important, most worrying, and most easily misunderstood parts.

-- Problem Statement

What I want to build is: [one sentence describing the feature or change].

It needs to solve: [user pain, business risk, workflow bottleneck, or delivery goal].

After this works, the observable change for users or the business is: [observable change].

-- User Story

The core user story is: [role] uses the feature above in [scenario].

Happy path: enter from [entry point], do [key action], and finally see [result] in [place].

What must not be missed: [entry, decision point, feedback, state, permission, or data result], because: [reason].

Misinterpretations that need deliberate thought: [common but wrong generic interpretation or scenario].

-- UI / UX

First-glance comprehension: the user must immediately understand [conclusion, state, next action, or risk warning].

Error / empty / loading / pending states: when the state is abnormal, failed, permission-denied, or waiting on a third party, the user must know [what happened, whether retry is possible, whether the result was saved, what to do next].

Design references: [design standards, existing pages].

-- Third-Party Integration

This work integrates with [third-party platform], which must provide: [...]. Check [local docs, official docs]; report explicitly if its capabilities do not satisfy the need; also evaluate whether it fits the existing tech stack and whether suitable SDKs are available.

Integration constraints: [idempotency, duplicate requests, unordered requests, cascade deletion, audit, error recovery].

-- Dependency Evaluation

I want to introduce [third-party library], which must provide: [...]. Search for whether a more suitable library exists; my evaluation criteria are: [widely used, simple, fits the current tech stack, does not introduce too many additional third parties].

-- Handoff

Research the above: how comparable products handle it and the related best practices; ask me about anything that remains uncertain. Write the above content and the answers into `.ai/future/[feature].md`.
