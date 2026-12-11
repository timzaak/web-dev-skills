# T-Tools

[中文](README.md)

A general Claude Code engineering workflow plugin for real projects: executable, resumable, and independently accepted. The plugin supplies orchestration, decision continuity, quality gates and recovery. Production stacks, architecture and testing practices come from the target project. Web Demo, Figma and pi coding agent customization remain available.

```text
Decision -> PRD / Tech Research -> Design -> Implementation / Testing -> Independent Acceptance -> Publish
```

Read the [structure overview](human/structure.en.md), [intent template](human/speech-template.en.md), [generalization rationale](human/generalization.en.md), and [proposed project knowledge workflow](human/generalization-plan.en.md). The project-local knowledge loop is not implemented as a command yet; feeding lessons from real projects back into domain templates is provided by `t-harvest`.

## Why T-Tools

- **One command per stage.** Decision, requirements, design, implementation, acceptance, and release each have an explicit entry; artifacts land on disk and state is inspectable.
- **Resumable by design.** Interrupt any stage, rerun the same command, and it continues from the checkpoint — no reliance on session memory.
- **Independent acceptance with evidence.** Acceptance runs read-only subagents under the [acceptance contract](protocols/acceptance-contract.md): required gates must pass; unresolved P0/P1 block delivery.
- **Humans decide, AI executes.** Product trade-offs are confirmed by humans — `t-prd` proactively clarifies choices lacking evidence before writing. AI handles execution, testing, and evidence.
- **Web Demo, Figma reconstruction and pi customization.** User-story demo acceptance, design reconstruction and pi coding agent extension/skill/package development each get dedicated entries; pi records runtime smoke evidence in its implementation phase.

Users explicitly invoke commands. Use `/t-tools:t-how` for routing. From an existing project root:

```text
/t-tools:t-init
/t-tools:t-decision sample-feature
/t-tools:t-prd sample-feature
/t-tools:t-design sample-feature
/t-tools:t-super-run sample-feature --phase implementation
/t-tools:t-prd-publish sample-feature
```

Use t-tech-research first when feasibility, dependencies or costs are the main unknown, and converge with PRD before design. Only purely technical changes that do not alter business behavior, product rules, user flows or acceptance goals may proceed directly from research to design.

`t-prd-check`, `t-design-check` and `t-task-check` remain optional, risk-based checks. They do not replace post-implementation acceptance.

## Phases and project constraints

The current phases are generic `implementation` and optional `web-demo` and `pi`. The [phase contract](protocols/task-phase-execution.md) alone defines activation, ordering, design inputs and roles. Modules follow actual project boundaries rather than preset languages or directories.

`t-super-run <feature> --phase <phase>` executes only the requested phase: the main session performs dev/test work and an independent read-only accept agent closes it. Resume the same command from persisted state. Use `t-task -> t-run` when a separate item plan needs review; its state is independent.

Project AGENTS.md, code, configuration and confirmed documentation define engineering rules. t-init connects an existing project, documents actual entrypoints and installs a lightweight mapping configuration; it does not scaffold an application. It writes only `.agents/t-tools.json` (committed, mapping applicable `guides` and `protocols` plus project-local overrides/appends) and `.agents/t-tools-source.json` (gitignored, recording the machine-local t-tools source root), referencing the single source without copying content or writing project-level dispatchers or guide markdown files; sessions without the plugin run the same workflows via the global `/t-tool <skill-name>` dispatcher, see [use-in-other-agents](human/use-in-other-agents.en.md). Project CI lives in scripts/ci.py and invokes real checks. Missing or failing CI blocks push.

Previous domain commands and phases have been removed. They are not silently mapped and old state is not automatically migrated. Preserve old artifacts, replan from the current design and verify existing evidence before execution.

## Web Demo

```text
/t-tools:t-init --web-demo
/t-tools:t-super-run sample-feature --phase web-demo
/t-tools:t-web-demo-run demo/e2e/<role>/<scenario>.e2e.ts
/t-tools:t-web-demo-run-all
/t-tools:t-web-demo-run-all continue
/t-tools:t-web-demo-accept <role>
```

Initialization establishes Playwright and logging infrastructure; smoke success does not accept real stories. The project defines URLs, identities, isolation and cleanup. Automatic environment management requires local scripts/demo-start.py, demo-health.py and demo-stop.py, with exit code 0 indicating success. Fixture/external management uses --no-auto-env. No application environment falls back to the plugin. See the [Web Demo guide](guides/web-demo/e2e-testing.md) and the [repair contract](protocols/demo-run-repair-contract.md).

## Figma

`t-figma-assets` and `t-figma-impl` retain asset processing and block-based reconstruction in existing project files, without selecting a production framework. Assets may be prepared later but must be bound before delivery; developers perform page acceptance. See the [reconstruction guide](guides/figma/reconstruction.md), [banner/hero adaptation guide](guides/figma/banner-adaptation.md), [asset guide](guides/figma/assets.md) and the [shared contract](protocols/figma-workflow-contract.md).

## pi customization

pi coding agent secondary development (extension/skill/package): new packages are scaffolded by `t-init`'s pi development infrastructure scenario; existing projects state the target directory in conversation for incremental setup. After `t-design`, run `t-super-run <feature> --phase pi`, supporting titled deliveries, manifest-free directory packages and project-level `.pi/` resources. Identification and commit/release gates live in the [pi project contract](protocols/pi-project-contract.md); pure skill text skips type checks. See the [pi development guide](guides/pi/development.md) and runtime smoke evidence in the [pi testing guide](guides/pi/testing.md). `npm publish` / `pi install` run manually by the user after `t-release`.

## Quality chain and supporting commands

Close changes with `t-review --fix -> t-simplify -> t-push`. Repairs invalidating evidence require regression checks and independent acceptance. Review reports by default; unresolved correctness findings block push. Push uses project CI and preserves recovery after remote failures; see the [push workflow](skills/t-push/SKILL.md). scripts/release.py and t-release govern publishing: semantic versions omit v, Git tags include v.

| Goal | Entry |
| --- | --- |
| Workflow guidance | [t-how](skills/t-how/SKILL.md) |
| Decisions and research | [t-decision](skills/t-decision/SKILL.md), [t-tech-research](skills/t-tech-research/SKILL.md) |
| Requirements and publishing | [t-prd](skills/t-prd/SKILL.md), [t-prd-publish](skills/t-prd-publish/SKILL.md) |
| Design and optional checks | [t-design](skills/t-design/SKILL.md), [t-design-check](skills/t-design-check/SKILL.md), [t-prd-check](skills/t-prd-check/SKILL.md) |
| Planning and execution | [t-super-run](skills/t-super-run/SKILL.md), [t-task](skills/t-task/SKILL.md), [t-run](skills/t-run/SKILL.md), [t-task-check](skills/t-task-check/SKILL.md) |
| Review, cleanup and push | [t-review](skills/t-review/SKILL.md), [t-simplify](skills/t-simplify/SKILL.md), [t-push](skills/t-push/SKILL.md) |
| Dependency CVE scan | [t-security-deps](skills/t-security-deps/SKILL.md), read-only scan with a remediation plan |
| pi customization | `t-init` pi development scenario to scaffold, `--phase pi` to implement; see the [pi project contract](protocols/pi-project-contract.md) and [pi development guide](guides/pi/development.md) |
| Context and consistency | [t-dream](skills/t-dream/SKILL.md) |
| Skill authoring | [t-skill](skills/t-skill/SKILL.md), auto-detected from cwd (defaults to `.agents/skills/` in projects, `skills/` in the `t-tools` source repo) |
| Documents and previews | [t-doc](skills/t-doc/SKILL.md), [t-html-show](skills/t-html-show/SKILL.md) |
| Icon prompts | [t-icon-prompt](skills/t-icon-prompt/SKILL.md) |
| Onboarding and release | [t-init](skills/t-init/SKILL.md), [t-release](skills/t-release/SKILL.md) |
| Template harvest | [t-harvest](skills/t-harvest/SKILL.md), writes improvements proven in real projects back into optional domain templates |

## Optional domain templates

Migrated assets remain in [templates/](templates/index.md). [classic-stack](templates/project-profiles/classic-stack/index.md) preserves the `v1` Rust/React, extension, miniapp, Flutter and Shopify roles, practices, scripts and scaffolds. [java-backend](templates/project-profiles/java-backend/index.md) preserves the archived Java/Spring Boot/Maven backend content. [pi-agent](templates/project-profiles/pi-agent/index.md) preserves the archived standalone pi workflow template (pi customization is now built into `main`).

[`pi-t-tools`](https://github.com/timzaak/pi-t-tools) is the fully automated edition of this plugin, built as a Pi extension: `/workflow <feature> <goal>` chains decision, on-demand tech research, PRD, design, implementation, acceptance, commit, and push in one command, with an independent context per stage; it pauses only for human adjudication, and rerunning the same command resumes after an interruption.

```powershell
python scripts/export-template.py list
python scripts/export-template.py export classic-stack --output C:/code/ai/t-tools-classic
python scripts/export-template.py export java-backend --output C:/code/ai/t-tools-java
python scripts/export-template.py export pi-agent --output C:/code/ai/t-tools-pi
```

Output must be outside this repository. --dry-run previews; repeated exports preserve user edits. Export combines domain sources with the template's pinned shared runtime, producing a standalone plugin loadable with claude --plugin-dir. Select the generic plugin or one template per session; do not mix phase/state versions. Templates are inactive by default. The historical baseline for `classic-stack` is preserved on the `v1` branch (run `git fetch origin v1` if pinned history is unavailable).

Use `t-harvest <project-path>` to feed domain improvements proven in real projects (roles, guides, protocols, local script forks, recurring acceptance failures) back into the matching template: it collects evidence read-only, proposes candidates, writes into files/ after confirmation, then verifies by export. Harvesting leaves upstream_revision untouched; python scripts/template-drift.py lists a template's independent revisions against its pinned commit.

## Branches and template maintenance

The legacy preset-stack workflow is archived on the `v1` branch. When maintaining domain templates or syncing historical baselines, read the [template maintenance guide](human/merge-main.en.md): classify generic updates and domain migrations, advance template baselines independently, and validate both runtimes.

## Installation

```bash
git clone <repo-url>
cd /your-project
claude --plugin-dir /path/to/web-dev-skills
```

Configure Context7 MCP for entrypoints needing dependency documentation. Figma requires the official Figma MCP; asset conversion needs ffmpeg/ffprobe, svgo and kyz as described in the [asset guide](guides/figma/assets.md). Web Demo needs Python/uv, Node and Playwright browsers; the logging library [`playwright-unified-logger`](https://github.com/timzaak/playwright-unified-logger) is installed as an npm package by `t-init --web-demo`. Workflows create .ai/ and docs/ as needed; empty state files are not required.

Other AI tools can use the [thin dispatcher](human/use-in-other-agents.en.md). Shared contracts live in `protocols/` and are referenced by each skill.

## Projects using T-Tools

- [Herald](https://github.com/timzaak/herald) — multi-tenant authentication and authorization
- [RMQTT-Things](https://github.com/timzaak/rmqtt-things) — IoT thing-model management
- [RWiki](https://github.com/timzaak/rwiki) — RAG knowledge-base Q&A
- [OnceWise](https://github.com/timzaak/OnceWise) — intelligent form automation

For legacy preset-stack workflows, see the `v1` branch or the optional templates above; pi coding agent customization is built into `main` (see above).

The iteration log is on [linux.do](https://linux.do/t/topic/1988118/4) (Chinese).
