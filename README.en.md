# T-Tools (Game Dev Workflow)

[中文](README.md)

**T-Tools**: an AI engineering workflow suite for game development projects, characterized as executable, resumable, and independently acceptable — every stage has an explicit entry command, an interrupted run continues from its checkpoint, and every delivery is closed by an independent read-only acceptance. The suite retains stage orchestration, decision continuity, quality gates, and state recovery; `templates/project-profiles/web-game/` supplies the Phaser 4 browser game frontend baseline and guidance on gameplay design, game math and playtesting. Game Demo automates user story checks. Human playtesting evaluates experience hypotheses. Asset practices live in the [pixel-art asset guide](guides/game/pixel-art-assets.md) and the [audio guide](guides/game/audio-assets.md). T-Tools plugs into Claude Code, Codex, ZCode, and other tools through a thin dispatcher skill in `~/.agents/skills/`.

```text
Decision -> PRD / Tech Research -> Design -> Implementation / Testing -> Independent Acceptance -> Publish
```

Read the [structure overview](human/structure.en.md) and the [requirement briefing template](human/speech-template.en.md); shared terminology is defined in the [glossary](protocols/glossary.md).

## Why T-Tools

- **One entry per stage.** Decision, requirements, design, implementation, acceptance, and release each have an explicit entry; artifacts land on disk and state is inspectable.
- **Resumable execution.** Interrupt any stage, rerun the same command, and it continues from the persisted checkpoint — no reliance on session memory.
- **Independent acceptance.** Acceptance runs read-only subagents under the [acceptance contract](protocols/acceptance-contract.md); required gates must pass, and unresolved P0/P1 findings block delivery.
- **Human-in-the-loop.** Product trade-offs are confirmed by humans — `t-prd` proactively clarifies choices lacking confirmation evidence before writing. AI handles execution, testing, and evidence.
- **Verification.** Logic tests check calculations and state changes. Simulations evaluate balance under specified strategies. Human playtests provide evidence of player experience.

## Quick Start

Users explicitly invoke commands; use `/t-tool t-how` (the interactive guide) when the entry is unclear. From an existing project root:

```text
/t-tool t-init
/t-tool t-decision sample-feature
/t-tool t-prd sample-feature
/t-tool t-design sample-feature
/t-tool t-super-run sample-feature --phase implementation
/t-tool t-prd-publish sample-feature
```

Use `t-tech-research` (technical feasibility study) first when feasibility, dependencies, or costs are the main unknown, and converge with the PRD before design. Only purely technical changes that do not alter business behavior, product rules, user flows, or acceptance goals may proceed directly from research to design.

`t-prd-check`, `t-design-check`, and `t-task-check` remain optional, risk-based checks; they do not replace post-implementation independent acceptance.

## Phases and project constraints

- **Delivery phase.** Each project declares `supported_phases` in `.agents/t-tools.json` to match its real delivery surfaces (no default phase set; details in the [phase contract](protocols/task-phase-execution.md)). `t-super-run <feature> --phase <phase>` runs one phase per call and closes with independent read-only acceptance; rerun the same command to resume after an interruption. Use `t-task -> t-run` when the task plan should be reviewed first.
- **Non-invasive onboarding.** Engineering rules come from the project's `AGENTS.md`, code, config, and docs as the source of truth. `t-init` only adds run entrypoints (`scripts/index.md`) and a minimal mapping config (`.agents/t-tools.json`) — no app scaffolding and no copied rulebooks.
- **Pre-push check.** `t-push` runs the project's local CI and blocks the push on failure.

## Game Demo

Both the general workflow and the standalone `web-game` template use `--game-demo` for initialization and `game-demo` for the delivery phase.

```text
/t-tool t-init --game-demo
/t-tool t-super-run sample-feature --phase game-demo
/t-tool t-game-demo-run demo/e2e/<role>/<scenario>.e2e.ts
/t-tool t-game-demo-run-all
/t-tool t-game-demo-run-all continue
/t-tool t-game-demo-accept <role>
```

**Game Demo (automated integration and end-to-end testing)** verifies user stories through a project adapter. Browser games use Playwright. `t-init --game-demo` only establishes an isolated Playwright and logging channel; a passing smoke test does not accept real stories. The project defines URLs, identities, test isolation, and teardown. Automatic environment management relies on project-local environment hooks `scripts/demo-start.py`, `demo-health.py`, and `demo-stop.py` (exit code 0 means success); with test fixtures or externally managed environments, the runner uses `--no-auto-env`, and there is no fallback to a source-repo application environment. See the [Game Demo guide](guides/game-demo/e2e-testing.md) and the [repair contract](protocols/demo-run-repair-contract.md).

## Quality chain and supporting commands

Close changes with `t-review --fix -> t-simplify -> t-push`; repairs that invalidate evidence require regression checks and independent acceptance. `t-review` is a correctness code review that reports by default — unresolved correctness findings block push. `t-push` runs the project CI and preserves recovery after remote failures; see [t-push](skills/t-push/SKILL.md). Publishing is governed by `scripts/release.py` and `t-release`: semantic versions omit `v`, Git tags include `v`; after the tag push, `t-release` monitors the release pipeline to completion and drafts English release notes under the [release notes contract](protocols/release-notes-contract.md), updating the GitHub Release after user confirmation.

| Goal | Entry |
| --- | --- |
| Interactive guide | [t-how](skills/t-how/SKILL.md) |
| Go/no-go decision and feasibility study | [t-decision](skills/t-decision/SKILL.md), [t-tech-research](skills/t-tech-research/SKILL.md) |
| PRD drafting and requirements baseline | [t-prd](skills/t-prd/SKILL.md), [t-prd-publish](skills/t-prd-publish/SKILL.md) |
| Technical design and optional checks | [t-design](skills/t-design/SKILL.md), [t-design-check](skills/t-design-check/SKILL.md), [t-prd-check](skills/t-prd-check/SKILL.md) |
| Work breakdown and execution | [t-super-run](skills/t-super-run/SKILL.md), [t-task](skills/t-task/SKILL.md), [t-run](skills/t-run/SKILL.md), [t-task-check](skills/t-task-check/SKILL.md) |
| Correctness review, behavior-preserving cleanup, and push | [t-review](skills/t-review/SKILL.md), [t-simplify](skills/t-simplify/SKILL.md), [t-push](skills/t-push/SKILL.md) |
| Dependency vulnerability scan (SCA) | [t-security-deps](skills/t-security-deps/SKILL.md), read-only scan with a remediation plan |
| Documentation drift audit | [t-dream](skills/t-dream/SKILL.md) |
| Skill authoring | [t-skill](skills/t-skill/SKILL.md), auto-detected from cwd (defaults to `.agents/skills/` in projects, `skills/` in the `t-tools` source repo) |
| Project docs and low-fidelity prototypes | [t-doc](skills/t-doc/SKILL.md), [t-html-show](skills/t-html-show/SKILL.md) |
| Workflow onboarding and release | [t-init](skills/t-init/SKILL.md), [t-release](skills/t-release/SKILL.md) |

## Optional domain templates

**Domain template**: a standalone plugin exported on demand, providing preset game-domain roles and practices; inactive by default, leaving the generic workflow untouched. Export from [templates/](templates/index.md) and load it with `claude --plugin-dir`:

- **Games:** [web-game](templates/project-profiles/web-game/index.md), a Phaser 4 + Vite + TypeScript browser game frontend template — tech-stack baseline, PRD, design and testing guides, a numerical design methodology directory, and tiered acceptance gates (game backend template pending)

```bash
python scripts/export-template.py list
python scripts/export-template.py export web-game --output /path/to/export-dir
T_TOOLS_ROOT=/path/to/export-dir claude --plugin-dir /path/to/export-dir
```

Fold improvements proven in real projects into the template `files/` (independent revisions, confirmed by humans) and recheck them against the pinned commit with `template-drift.py`.

## Installation

```bash
git clone <repo-url> <fixed-path>
```

Follow the [cross-tool usage guide](human/use-in-other-agents.en.md) to create the thin dispatcher skill at `~/.agents/skills/t-tool/`, which injects your clone path as `${T_TOOLS_ROOT}`. Every tool triggers commands uniformly as `/t-tool <skill-name>` (Claude Code, Codex, ZCode, and others).

Configure Context7 MCP for entrypoints that need dependency documentation. Game Demo needs Python/uv, Node, and Playwright browsers; the logging library [`playwright-unified-logger`](https://github.com/timzaak/playwright-unified-logger) is installed as an npm package by `t-init --game-demo`. Workflows create `.ai/` and `docs/` as needed; empty state files are not required.

Shared contracts live in `protocols/` and are referenced by each skill; shared terminology is defined in the [glossary](protocols/glossary.md).
