# T-Tools — pi Agent Template

[中文](README.md)

This plugin is the pi coding agent domain export of the [t-tools](https://github.com/timzaak/web-dev-skills) workflow suite: it inherits the executable, resumable, independently accepted engineering workflow and covers pi extension, skill, and package development end to end.

- **One chain from scaffold to release:** new packages come from the pi development infrastructure scenario of `t-init`, existing projects are set up incrementally by stating the target directory; proceed with `--phase pi` after `t-design`, with titled deliveries, manifest-free directory packages, and project-level `.pi/` resources.
- **Runtime evidence speaks:** the implementation phase records runtime smoke evidence; identification and commit/release gates are in the [pi project contract](protocols/pi-project-contract.md), testing practices in the [pi testing guide](guides/pi/testing.md).
- **Clear release boundary:** `t-release` closes the version; `npm publish` / `pi install` run manually by the user.

## Quick start

```bash
cd /your-project
claude --plugin-dir /path/to/t-tools-pi-agent

t-init                # state the pi development infrastructure scenario and project name in conversation
t-design my-extension
t-super-run my-extension --phase pi
t-release
```

Generic usage of `t-*` commands, phase orchestration, and state recovery is covered by the [main t-tools README](https://github.com/timzaak/web-dev-skills#readme); development practices in the [pi development guide](guides/pi/development.md). Pick either the generic plugin or one exported template per session — this template keeps its source-revision behavior.
