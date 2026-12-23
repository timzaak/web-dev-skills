# Using t-tools in AI Coding Tools (ZCode / Codex / Claude Code)

This guide explains how to plug the game-development t-tools workflow suite into AI coding tools that support a skills directory.

Every tool discovers and loads skills from the unified `~/.agents/skills/` directory (a convention of the [open agent skills ecosystem](https://github.com/vercel-labs/skills)). t-tools is not distributed through a plugin marketplace: the integration is a **thin dispatcher skill** under `~/.agents/skills/` that routes `/t-tool <skill-name>` to this repo's `skills/<skill-name>/SKILL.md` after `git clone`.

Both the general workflow and the standalone `web-game` template use `--game-demo` for initialization and `game-demo` for the delivery phase.

Game Demo runs automated tests through a project adapter. For player experience criteria, collect human playtest feedback separately and record the build and basis for the assessment.

## Design Rationale

- **Single source of truth**: the repo's skills, agents, protocols, and guides are maintained in one place and updated via `git pull`. The `~/.agents/skills/t-tool/` dispatcher is just an entry point and rarely changes.
- **Path passthrough**: the dispatcher injects the repo root as `${T_TOOLS_ROOT}`, so sibling resources (`agents/`, `protocols/`, `guides/`, `templates/`, `scripts/`) keep resolving via their original semantic paths — no plugin loader required.
- **Stable triggering**: the `description` (trigger description) contains `/t-tool`, so the model reliably invokes the skill when the user types the slash command.

## Prerequisites

- This repository has been `git clone`d to a fixed path, e.g. `~/code/skills` or `C:/code/ai/skills`
- The target AI tool loads skills from `~/.agents/skills/` (ZCode, Codex, Cursor, Cline, etc. all do)
- Context7 MCP is configured (see [Install Context7](#install-context7) below)

## Installation Steps

### 1. Clone this repository to a fixed path

```bash
git clone <repo-url> ~/code/skills
```

All subsequent `${T_TOOLS_ROOT}` references point here, so pick a location that will not move often. Below, `<CLONE_PATH>` denotes it.

### 2. Create the thin dispatcher skill

Create `~/.agents/skills/t-tool/SKILL.md` with the content below. Replace `<CLONE_PATH>` with your clone path from step 1 (use forward slashes on Windows, e.g. `C:/code/ai/skills`):

````markdown
---
name: t-tool
description: Dispatcher for the t-tools workflow suite. Use when the user types "/t-tool <skill-name>".
---

# t-tool — t-tools Dispatcher

Entry point for the **t-tools** workflow suite at `<CLONE_PATH>`. Its skills are not on the tool's load path, so this dispatcher loads and runs them.

## Invocation

```
/t-tool <skill-name> [args...]
```

No argument → run `ls <CLONE_PATH>/skills/` to list available sub-skills, then stop.

## Procedure

1. Read `<CLONE_PATH>/skills/<skill-name>/SKILL.md`. Missing → list the directory and stop.
2. Execute it as the active skill. Substitute `${T_TOOLS_ROOT}` with `<CLONE_PATH>`; sibling resources (`agents/`, `protocols/`, `guides/`, `templates/`, `scripts/`) resolve under the same root.
3. Complete its full flow; do not re-dispatch.
````

The `description` is the trigger description — keep the `/t-tool` literal in it.

### 3. Configure Context7 MCP

See [Install Context7](#install-context7) below. Context7 is a required dependency; without it, stages like `t-design` and `t-super-run` will fail.

## Invocation

Every tool triggers commands uniformly as `/t-tool <skill> [args...]`; arguments pass through unchanged:

```text
/t-tool t-prd user-management
/t-tool t-prd-check user-management
/t-tool t-super-run user-management --phase implementation
```

Running `/t-tool` with no argument lists every sub-skill under the repo's `skills/`.

## Project-level Mapping Configuration

Running `/t-tool t-init` in the target project writes only two minimal configuration files and generates no `.agents/skills/t-tool/`, `.claude/skills/t-tool/`, or `.agents/guides/index.md` copies:

- `.agents/t-tools.json` (committed, no machine-specific absolute paths): declares which `guides/` and `protocols/` files apply to the project by topic/stage using `source:` / `local:` relative paths, with support for project-local guide overrides and guide/protocol appends.
- `.agents/t-tools-source.json` (gitignored, per machine): records the local `t-tools` clone path and `revision`. Source root resolution order is `T_TOOLS_ROOT` environment variable → `.agents/t-tools-source.json`; the dispatcher-injected `${T_TOOLS_ROOT}` is the clone path.

Cross-tool invocation relies on the global `~/.agents/skills/t-tool/SKILL.md` dispatcher described above. See [project-routing-contract.md](/protocols/project-routing-contract.md) for the schema, shared-protocol protection rules, and the `scripts/resolve-project-config.py` validator.

## Working Directory Convention

The dispatcher skill does not change the workflow's runtime conventions for target projects. Start your AI tool in the **target project root**, and ensure these directories exist:

- `docs/` — published product documents
- `.ai/` — workflow artifacts (PRD drafts, design, tasks, previews, etc.)

These paths are defined by protocols inside the skills and are independent of the AI tool.

## Subagent Loading

AI coding tools usually do not auto-register the repo's `agents/*.md`. The workflow does not require users to configure extra agent registration; skills that invoke subagents explicitly inject the role spec (role injection) according to `${T_TOOLS_ROOT}/protocols/subagent-dispatch.md`.

As long as the dispatcher-injected `${T_TOOLS_ROOT}` points at this repo clone and the repo still contains `agents/`, tools that support `~/.agents/skills/` plus subagent/task delegation can run with the same rule.

## Install Context7

Context7 serves up-to-date, version-specific documentation for third-party libraries; it is queried during stages like `t-design` and `t-super-run`. It is a Streamable-HTTP MCP server. The universal configuration elements are:

- Server URL: `https://mcp.context7.com/mcp`
- Authentication: pass the API key you obtain at [context7.com](https://context7.com) via the HTTP header `CONTEXT7_API_KEY`

**OpenAI Codex** (CLI / App / VS Code extension share one config):

Edit `~/.codex/config.toml`:

```toml
[mcp_servers.context7]
url = "https://mcp.context7.com/mcp"
http_headers = { "CONTEXT7_API_KEY" = "ctx7sk-..." }
```

Or, in the Codex App: Settings → MCP Servers → + Add servers.

**Other clients** (Cursor / Cline / Claude Code / Gemini CLI / ZCode, etc.):

Each client's MCP config location and syntax differ and change between versions. Treat the Context7 official docs as authoritative rather than the examples in this document:

- Context7 official repo: <https://github.com/upstash/context7>
- Per-client config index: <https://context7.com/docs> (the Clients section on the left lists each client's latest syntax)
- Codex page: <https://context7.com/docs/clients/codex>

After configuring, restart the client and trigger one library-docs lookup in a session to verify connectivity.

## Verification

After the three steps above, run from any target project directory:

```
/t-tool
```

It should list every `t-*` skill under `skills/`. Then try a lightweight command:

```
/t-tool t-decision demo-feature
```

If it reads `<CLONE_PATH>/skills/t-decision/SKILL.md` and runs its flow, the dispatcher, `${T_TOOLS_ROOT}` substitution, and Context7 are all ready.

## Verified Tools

- **ZCode** — loads skills from `~/.agents/skills/` and supports MCP config out of the box.
- **OpenAI Codex** (CLI / App) — loads skills from `~/.agents/skills/` and supports MCP via `~/.codex/config.toml`.

Other tools that load skills from `~/.agents/skills/` (Cursor, Cline, etc.) work the same way in principle, but are not individually verified by this project.

## Maintenance

- **Update the repo**: `cd <CLONE_PATH> && git pull`
- **The dispatcher skill rarely needs changes**, unless the repo's `skills/` directory layout has a breaking change
- **Context7 connection failures**: first check that the API key in `http_headers` is valid, then verify the latest config syntax for that client in the official docs
