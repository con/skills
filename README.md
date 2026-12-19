# CON Skills

Skills from the [Center for Open Neuroscience](https://centerforopenneuroscience.org/) that review code and pull requests, keep repositories maintained, and set up project tooling.

## Install

In Claude Code:

```text
/plugin marketplace add con/skills
/plugin install con-code-quality@con-skills
```

In the Claude app, open [Customize > Plugins](https://claude.ai/customize/plugins), choose **Add > Add marketplace**, and enter `con/skills`.
There, also turn on `con-common` and `con-practices`, which the other plugins use; Claude Code installs them for you.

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
