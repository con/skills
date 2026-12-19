[![Validate skills](https://github.com/con/skills/actions/workflows/validate.yml/badge.svg?branch=master)](https://github.com/con/skills/actions/workflows/validate.yml?query=branch%3Amaster) [![License: MIT](https://img.shields.io/github/license/con/skills)](LICENSE)

# CON Skills

Skills from the [Center for Open Neuroscience](https://centerforopenneuroscience.org/) that review code and pull requests, keep repositories maintained, and set up project tooling.

## Install

In Claude Code, install every skill at once:

```text
/plugin marketplace add con/skills
/plugin install con-skills@con-skills
```

In the Claude app, open [Customize > Plugins](https://claude.ai/customize/plugins), choose **Add > Add marketplace**, enter `con/skills`, and add **All CON Skills** (`con-skills`).

Or install only the plugins for the topics you need, instead of `con-skills`; installing both shows each skill twice.
In the Claude app, also turn on the plugins each one uses, as [docs/install.md](docs/install.md#in-the-claude-app) lists; Claude Code installs them for you.

| Plugin | For |
|--------|-----|
| `con-code-quality` | Code-quality reviews of a repository or an organization |
| `con-maintenance` | Pull requests, issues, changelogs and CI regressions |
| `con-project-setup` | Setting up project tooling |
| `con-skill-authoring` | Writing, installing and security-reviewing skills |
| `con-writing` | Papers and prose |

[docs/skills.md](docs/skills.md) lists every skill, and [docs/install.md](docs/install.md) covers APM, Codex and updates.
