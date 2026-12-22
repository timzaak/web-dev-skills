# T-Tools (Game Dev Workflow) Structure

**T-Tools**: an AI engineering workflow suite for game development projects, built on separation of concerns — the workflow suite owns reliable progression, the target project supplies concrete engineering rules, and `templates/project-profiles/web-game/` provides the browser game frontend baseline.

| Location | Responsibility |
| --- | --- |
| skills/ | Stage orchestration: prerequisites, role selection, state progression, recovery, and aggregation |
| agents/ | One execution role or one independent read-only review role (read-only acceptance); never cross-stage orchestration |
| protocols/ | Single source of truth for state, outputs, scoring, dispatch, and gates |
| guides/ | General engineering practices plus the retained Game Demo guides |
| scripts/ | Operations that must be repeatable or deterministically executed |
| templates/project-profiles/ | Opt-in domain source templates exported with a pinned matching runtime |
| human/ | Structural explanations and usage notes; never runtime state |

## Main workflow

**Main workflow**: after a decision, route to the PRD or the technical feasibility study by the main unknown and converge before design. Only purely technical work that preserves product semantics may enter design from research alone.

**Role separation**: design follows real modules through the generic `project-design` role; in the `implementation` phase, `project-dev` / `project-test` / `project-accept` implement, test, and accept read-only (separation of duties); Game Demo retains separate roles.

**Two execution modes**:

- **Super Run (plan-and-execute)**: the default. The main session performs dev/test while acceptance is dispatched independently; each call executes one explicit `phase`, persists state under `.ai/super-run/<feature>/`, and the same command resumes from the checkpoint (resumable execution).
- **t-task -> t-run (review the plan first)**: serial execution over the three-level work breakdown structure `phase/slot/item`, with state under `.ai/task/<feature>/`.

The two state stores are never migrated between each other.

## Sources and gates

**Source of truth**: project code and configuration establish implementation facts; `AGENTS.md` and confirmed project documents establish engineering constraints. Shared contract structures live in `protocols/` (referenced by each skill), with [runtime boundaries](/protocols/runtime-boundaries.md). Project commands must exist; missing or failing commands never fall back to another stack.

**Gate**: prechecks are optional; post-implementation independent accept (read-only acceptance) must produce reviewable evidence. Later changes that invalidate evidence reopen the affected work and acceptance. The quality chain is `review --fix -> simplify -> push`, followed by the explicit release entry.

## Domain knowledge

The suite bundles no production-domain guides, implementation roles, or application scaffolds. In-project knowledge comes from actual implementation and verification; new preferences require a human choice before becoming formal rules.

Skill deliverables follow the [skill authoring guide](/guides/core/skill-authoring.md), including its testing and iteration rules. Game Demo resources are loaded on demand through their guide entries (progressive disclosure) rather than in bulk.
