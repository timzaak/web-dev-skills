# T-Tools — Java Backend Template

[中文](README.md)

This plugin is the Java / Spring Boot / Maven domain export of the [t-tools](https://github.com/timzaak/web-dev-skills) workflow suite: it inherits the executable, resumable, independently accepted engineering workflow and adds backend roles, guides, and test scripts out of the box.

- **Tuned for backend delivery:** tests are planned around backend scenarios and user-story demos, and business-behavior changes require executed verification — a passing compile never replaces the business result.
- **Quality backed by evidence:** acceptance runs read-only and independently, verifying the run evidence under the [verification evidence contract](protocols/verification-evidence-contract.md).
- **Practices built in:** backend practices live in the [backend guide](guides/backend/index.md); phases and activation rules in the [phase execution contract](protocols/task-phase-execution.md).

## Quick start

```bash
cd /your-project
claude --plugin-dir /path/to/t-tools-java-backend

t-decision order-service
t-prd order-service
t-design order-service
t-super-run order-service --phase backend
t-prd-publish order-service
```

Repeat the `t-super-run <feature> --phase <phase>` loop for further phases (for example frontend, web-demo). Generic usage of `t-*` commands, phase orchestration, and state recovery is covered by the [main t-tools README](https://github.com/timzaak/web-dev-skills#readme); pick either the generic plugin or one exported template per session — this template keeps its source-revision behavior.
