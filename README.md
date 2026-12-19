[![Validate skills](https://github.com/con/skills/actions/workflows/validate.yml/badge.svg?branch=master)](https://github.com/con/skills/actions/workflows/validate.yml?query=branch%3Amaster) [![License: MIT](https://img.shields.io/github/license/con/skills)](LICENSE)

# CON Skills

Skills from the [Center for Open Neuroscience](https://centerforopenneuroscience.org/) that review code and pull requests, keep repositories maintained, and set up project tooling.

## Install

In Claude Code:

```text
/plugin marketplace add con/skills
/plugin install con-code-quality@con-skills
```

In the Claude app, open [Customize > Plugins](https://claude.ai/customize/plugins), choose **Add > Add marketplace**, enter `con/skills`, and add the plugins you want.
In the app, also turn on the plugins each one uses, as [docs/install.md](docs/install.md#in-the-claude-app) lists; Claude Code installs them for you.

| Plugin | For |
|--------|-----|
| `con-code-quality` | Code-quality reviews of a repository or an organization |
| `con-maintenance` | Pull requests, issues, changelogs and CI regressions |
| `con-project-setup` | Setting up project tooling |
| `con-skill-authoring` | Writing, installing and security-reviewing skills |
| `con-writing` | Papers and prose |

[docs/skills.md](docs/skills.md) lists every skill, and [docs/install.md](docs/install.md) covers APM, Codex and updates.

## Contributing

See [`AGENTS.md`](AGENTS.md) for the rules for adding or changing a skill, and run `tox -e validate,apm,security-static,security-deps` and `pre-commit run --all-files` before submitting.

## License

MIT, with per-file terms in [`REUSE.toml`](REUSE.toml); see [`LICENSE`](LICENSE).
