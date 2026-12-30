# T-Tools

[中文](README.md)

A general AI engineering workflow suite for real projects: executable, resumable, and independently accepted. The suite supplies orchestration, decision continuity, quality gates and recovery. Production stacks, architecture and testing practices come from the target project. Web Demo and Figma capabilities remain available. It plugs into Claude Code, Codex, ZCode and other tools via a thin dispatcher skill in `~/.agents/skills/`.

```text
PRD / Tech Research -> Design -> Implementation / Testing -> Independent Acceptance -> Publish
```

![T-Tools engineering workflow knowledge graph](knowledge-graph.en.webp)

Read the [structure overview](human/structure.en.md) and [intent template](human/speech-template.en.md). Feeding lessons from real projects back into domain templates is provided by `t-harvest`.

## Why T-Tools

- **One command per stage.** Decision, requirements, design, implementation, acceptance, and release each have an explicit entry; artifacts land on disk and state is inspectable.
- **Resumable by design.** Interrupt any stage, rerun the same command, and it continues from the checkpoint — no reliance on session memory.
- **Independent acceptance with evidence.** Acceptance runs read-only subagents under the [acceptance contract](protocols/acceptance-contract.md): required gates must pass; unresolved P0/P1 block delivery.
- **Humans decide, AI executes.** Product trade-offs are confirmed by humans — `t-prd` proactively clarifies choices lacking evidence before writing. AI handles execution, testing, and evidence.
- **Web Demo and Figma reconstruction.** User-story demo acceptance and design reconstruction each get dedicated entries.

Users explicitly invoke commands. Use `/t-tool t-how` for routing. From an existing project root:

```text
/t-tool t-init
/t-tool t-prd sample-feature
/t-tool t-design sample-feature
/t-tool t-run sample-feature --phase implementation
/t-tool t-prd-publish sample-feature
```

Use t-tech-research first when feasibility, dependencies or costs are the main unknown, and converge with PRD before design. Only purely technical changes that do not alter business behavior, product rules, user flows or acceptance goals may proceed directly from research to design.

From the initial decision through design, the AI checks facts first and groups independent questions into rounds. Reply by number. Follow-ups cover only choices that still apply and remain unresolved.

`t-prd` completes requirements to a testable level of experience detail (backed by the measurable metrics in [guides/product/ux.md](guides/product/ux.md)). Before delivery an independent read-only subagent reviews the draft for experience gaps: missing expressions are completed from proposed edits, while scope or flow trade-offs are left to you.

`t-prd-check`, `t-design-check` and `t-task-check` remain optional, risk-based checks (`t-prd-check` is coupled with the UX review gate) and do not replace post-implementation acceptance. Post-implementation acceptance includes an independent UX gate for user-visible changes—passing e2e assertions alone is not UX acceptance.

## Phases and project constraints

- **Stage-by-stage and resumable:** Declares `supported_phases` per project in `.agents/t-tools.json` to match real delivery surfaces (no default phase set; details in the [phase contract](protocols/task-phase-execution.md)). `t-run <feature> --phase <phase>` runs one phase at a time and closes with independent read-only acceptance; rerun the same command to resume after an interruption.
- **Fits your existing codebase:** Engineering rules come from your project's `AGENTS.md`, code, config, and docs. `t-init` only adds run entrypoints and lightweight config—no app scaffolding and no copied rulebooks.
- **Real CI before push:** `t-push` runs your project's local CI checks and blocks the push on failure.

## Web Demo

`t-design` sets UX walkthrough and demo goals. For interactive features, run `--phase ux-walkthrough` for AI browser UX verification before `--phase web-demo`.

```text
/t-tool t-init --web-demo
/t-tool t-run sample-feature --phase ux-walkthrough
/t-tool t-run sample-feature --phase web-demo
/t-tool t-web-demo-run demo/e2e/<role>/<scenario>.e2e.ts
/t-tool t-web-demo-run-all
/t-tool t-web-demo-run-all continue
/t-tool t-web-demo-accept <role>
```

Initialization establishes Playwright and logging infrastructure; smoke success does not accept real stories. The project defines URLs, identities, isolation and cleanup. Automatic environment management requires local scripts/demo-start.py, demo-health.py and demo-stop.py, with exit code 0 indicating success. Fixture/external management uses --no-auto-env. No application environment falls back to the source repo. See the [Web Demo guide](guides/web-demo/e2e-testing.md) and the [repair contract](protocols/demo-run-repair-contract.md).

## Figma

`t-figma-assets` and `t-figma-impl` retain asset processing and block-based reconstruction in existing project files, without selecting a production framework. Assets may be prepared later but must be bound before delivery; developers perform page acceptance. See the [reconstruction guide](guides/figma/reconstruction.md), [banner/hero adaptation guide](guides/figma/banner-adaptation.md), [asset guide](guides/figma/assets.md) and the [shared contract](protocols/figma-workflow-contract.md).

## Quality chain and supporting commands

Close changes with `t-review --fix -> t-simplify -> t-push -> t-pr`. Repairs invalidating evidence require regression checks and independent acceptance. Review reports by default; unresolved correctness findings block push. `t-push` cleans redundant comments, runs local project CI, and pushes with remote failure recovery; see [t-push](skills/t-push/SKILL.md). `t-pr` creates or reuses the PR, watches PR CI, evaluates review comments (such as Codex and CodeRabbit), merges the PR, and cleans up the local branch; see [t-pr](skills/t-pr/SKILL.md). scripts/release.py and t-release govern publishing: stable and candidate versions (e.g. 0.8.4-rc, 0.8.4-rc.1) omit v, Git tags include v. After the tag push, t-release monitors the release pipeline to completion and drafts English release notes under the [release notes contract](protocols/release-notes-contract.md), updating the GitHub Release after user confirmation.

| Goal | Entry |
| --- | --- |
| Workflow guidance | [t-how](skills/t-how/SKILL.md) |
| Reframing and sharpening | [t-reframe](skills/t-reframe/SKILL.md), [t-sharpen](skills/t-sharpen/SKILL.md) (adapted from `pstack`) |
| Technical research | [t-tech-research](skills/t-tech-research/SKILL.md) |
| Requirements and publishing | [t-prd](skills/t-prd/SKILL.md), [t-prd-publish](skills/t-prd-publish/SKILL.md) |
| Design and optional checks | [t-design](skills/t-design/SKILL.md), [t-design-check](skills/t-design-check/SKILL.md), [t-prd-check](skills/t-prd-check/SKILL.md) |
| Planning and execution | [t-run](skills/t-run/SKILL.md), [t-task-check](skills/t-task-check/SKILL.md) |
| Review, cleanup, push and PR | [t-review](skills/t-review/SKILL.md), [t-simplify](skills/t-simplify/SKILL.md), [t-push](skills/t-push/SKILL.md), [t-pr](skills/t-pr/SKILL.md) |
| Dependency CVE scan | [t-security-deps](skills/t-security-deps/SKILL.md), read-only scan with a remediation plan |
| Context and consistency | [t-dream](skills/t-dream/SKILL.md) |
| Skill authoring | [t-skill](skills/t-skill/SKILL.md), auto-detected from cwd (defaults to `.agents/skills/` in projects, `skills/` in the `t-tools` source repo) |
| Documents and previews | [t-doc](skills/t-doc/SKILL.md), [t-html-show](skills/t-html-show/SKILL.md) |
| Onboarding and release | [t-init](skills/t-init/SKILL.md), [t-release](skills/t-release/SKILL.md) |
| Template harvest | [t-harvest](skills/t-harvest/SKILL.md), writes improvements proven in real projects back into optional domain templates |

## Optional domain templates

Export [domain resources](templates/index.md) locally and follow the exported README. Choose each module separately.

- **Backend** [rust-backend](templates/project-profiles/rust-backend/index.md), [java-backend](templates/project-profiles/java-backend/index.md)
- **Web admin** [react-admin](templates/project-profiles/react-admin/index.md)
- **Client & Mini-program:** [flutter](templates/project-profiles/flutter/index.md), [miniapp](templates/project-profiles/miniapp/index.md)
- **Browser Extension & Commerce:** [chrome-extension](templates/project-profiles/chrome-extension/index.md), [shopify](templates/project-profiles/shopify/index.md)
- **Agent Extension:** [pi-agent](templates/project-profiles/pi-agent/index.md)

```bash
python scripts/export-template.py list
python scripts/export-template.py export <template> --output /path/to/export-dir
```

Use `t-harvest <project-path>` to feed proven project improvements back into a template. For a single-command automated edition, see [`pi-t-tools`](https://github.com/timzaak/pi-t-tools) (`/workflow <feature> <goal>`, pausing only for human decisions).

## Installation

```bash
git clone <repo-url> <fixed-path>
```

Follow the [cross-tool usage guide](human/use-in-other-agents.en.md) to create the thin dispatcher skill at `~/.agents/skills/t-tool/`, which injects your clone path as `${T_TOOLS_ROOT}`. Every tool triggers commands uniformly as `/t-tool <skill-name>` (Claude Code, Codex, ZCode, and others).

Configure Context7 MCP for entrypoints needing dependency documentation. Figma requires the official Figma MCP; asset conversion needs ffmpeg/ffprobe, svgo and kyz as described in the [asset guide](guides/figma/assets.md). Web Demo needs Python/uv, Node and Playwright browsers; the logging library [`playwright-unified-logger`](https://github.com/timzaak/playwright-unified-logger) is installed as an npm package by `t-init --web-demo`. Workflows create .ai/ and docs/ as needed; empty state files are not required.

Shared contracts live in `protocols/` and are referenced by each skill.

## Projects using T-Tools

- [Herald](https://github.com/timzaak/herald) — multi-tenant authentication and authorization
- [RMQTT-Things](https://github.com/timzaak/rmqtt-things) — IoT thing-model management
- [RWiki](https://github.com/timzaak/rwiki) — RAG knowledge-base Q&A
- [OnceWise](https://github.com/timzaak/OnceWise) — intelligent form automation



The iteration log is on [linux.do](https://linux.do/t/topic/1988118/4) (Chinese).
