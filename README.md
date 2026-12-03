# CON Skills

A collection of [Claude Code Agent Skills](https://agentskills.io/) for software project maintenance, triage, and automation.

## Included Skills

| Skill | Description |
|-------|-------------|
| [analyze-duplicates](skills/analyze-duplicates/) | Detect code and documentation duplication using jscpd, generate a Markdown report with collapsible `<details>` sections (suitable for GitHub/Gitea issues), and propose a mediation plan with refactoring strategies. |
| [author-apm-skills](skills/author-apm-skills/) | Create and maintain portable skills for APM distribution. |
| [bisect-and-patch-git-annex](skills/bisect-and-patch-git-annex/) | Bisect a git-annex regression from [con/tinuous](https://github.com/con/tinuous/) CI logs, write a reproducer, and prepare a Red/Green fix PR to `datalad/git-annex`. |
| [bot-pr-sweep](skills/bot-pr-sweep/) | Sweep repositories for open `dependabot[bot]` and `pre-commit-ci[bot]` pull requests, verify authors by account ID, gate on complete and passing CI with a tested stdlib script, squash-merge the green ones guarded by the head SHA (optionally approving the ones branch protection holds back), assign the maintainer, and report the rest. |
| [code-quality-report-conventions](skills/code-quality-report-conventions/) | Shared report conventions read by the `review-*` skills (report location, provenance stamp, evidence rules, security-sensitive findings, re-review, confidence/status labels). Not invoked directly; APM installs it with them. |
| [con-skill-conventions](skills/con-skill-conventions/) | Shared run-time conventions read by other skills: respect the target project's own configuration, settings, and contribution rules over a skill's defaults. Not invoked directly; APM installs it with them. |
| [credit-contributions](skills/credit-contributions/) | Annotate a paper or other work with [CRediT](https://credit.niso.org/) contributor roles: keep them in a `.tributors.credit.yaml` overlay (compatible with [con/tributors](https://github.com/con/tributors)), and render the "Author Contributions" section (LaTeX or Markdown), JATS XML for publisher metadata, and the LaTeX `\author{}` byline with affiliations. |
| [github-project-status](skills/github-project-status/) | Assess whether a GitHub project is healthy, in maintenance mode, stagnant, or abandoned. Checks commits, releases, issues, PRs, forks, and package registries to produce a structured status report. |
| [install-apm-skills](skills/install-apm-skills/) | Install and update pinned reusable skills with metadata-only consumer setup. |
| [issue-triage](skills/issue-triage/) | Triage open GitHub issues by cross-referencing the codebase and git history. Detects duplicates, drafts proposed comments, and serves results in a local web dashboard. Includes Python helper scripts for gathering and serving data. |
| [make-scriv-changelog](skills/make-scriv-changelog/) | Add a [scriv](https://scriv.readthedocs.io/) changelog fragment to `changelog.d/`, following the project's conventions. |
| [pr-feedback-review](skills/pr-feedback-review/) | Load a PR's review feedback (human + bot), classify each comment by type and actionability, and recommend what to address vs dismiss — with draft code changes and responses. Works from a local repo or a PR URL. |
| [pr-review-update](skills/pr-review-update/) | Scan an [improveit-dashboard](https://github.com/yarikoptic/improveit-dashboard) for PRs awaiting your response, assess confidence, auto-rebase codespell PRs, and produce copy-paste-ready push commands. |
| [review-human-prose](skills/review-human-prose/) | Revise prose that is difficult to follow or needs a requested clarity review; make actors, actions, and connections explicit while preserving meaning. |
| [review-org-code-quality](skills/review-org-code-quality/) | Audit code health of an organization-wide ecosystem of similarly styled, interconnected data/ML/ETL pipelines: reference pattern, dependency graph, read-only per-repo 0–3 matrix, depth reviews of the critical repos via `review-repo-code-quality`, systemic findings, and a prioritized action plan. Writes a dated, version-stamped report to `docs/code-reviews/` in a location the user names. |
| [review-repo-code-quality](skills/review-repo-code-quality/) | Functionality-preserving code-quality review of a single repository: dead code, duplication, consolidation, cleanup, and needs-verification items, each with location, proposed change, safety confidence, and a verification command. Writes a dated, version-stamped report to `docs/code-reviews/`. |
| [scan-projects](skills/scan-projects/) | Walk subdirectories of git repos, collect metadata (language, license, commit dates, remote URL), and generate concise LLM-produced summaries into a `projects.tsv` file. Ships with helper scripts for batch updates. |
| [setup-chromatic](skills/setup-chromatic/) | Set up [Chromatic](https://www.chromatic.com) visual regression testing for a web app with two feeds: Storybook stories (component states) and Playwright snapshots (whole-page states, several viewports). Covers configs, the GitHub Actions workflows (built without a token, uploaded from the default branch, so forks' pull requests get snapshots and merges become the baseline), two Chromatic projects, and the README section explaining them. |
| [setup-codespell](skills/setup-codespell/) | Add [codespell](https://github.com/codespell-project/codespell) spell-checking to a project end-to-end: config, GitHub Actions workflow, pre-commit hook, exclusion tuning, ambiguous-typo review, and automated fixes via `datalad run`. |
| [setup-duplicates-analysis](skills/setup-duplicates-analysis/) | Make [jscpd](https://github.com/kucherenko/jscpd) code/text duplication checking part of a project's workflow: `.jscpd.json`, a pre-commit hook or tox env / pixi task / Makefile target / npm script, CI wiring, then refactor duplicates (using `analyze-duplicates` reports) and tighten the threshold until clean. |
| [setup-git-bug](skills/setup-git-bug/) | Set up [git-bug](https://github.com/git-bug/git-bug) distributed issue tracking: configure GitHub bridge, sync issues, push `refs/bugs/*`, and document the workflow in DEVELOPMENT.md / CLAUDE.md. |
| [setup-intuit-auto](skills/setup-intuit-auto/) | Set up automated releases with [intuit/auto](https://intuit.github.io/auto/): `.autorc`, GitHub Actions release workflow, GitHub labels (optional prefix to avoid dependabot clashes), CHANGELOG transition, and release docs for Python/PyPI, JS/npm, or pure GitHub releases. |
| [setup-reuse-compliance](skills/setup-reuse-compliance/) | Set up [REUSE](https://reuse.software/) licensing compliance in a project: `LICENSES/`, `REUSE.toml`, SPDX headers, and integration with tox / pre-commit / Makefile / GitHub Actions. Handles BIDS dataset data-vs-code separation, [DUO](https://github.com/EBISPOT/DUO) data-use ontology codes, and DEP-3 patch tagging for vendoring repos. |
| [skill-security-review](skills/skill-security-review/) | Audit a skill directory (`SKILL.md` and bundled scripts) for prompt injection, capability mismatch, dangerous permissions, exfiltration patterns, and unsafe subprocess use, and emit a structured report. |
| [suggest-skill-fixes](skills/suggest-skill-fixes/) | Shared, optional procedure that other skills read at the end of a run: when the run showed the skill falling short, report suggested fixes to it, and in an attended run of a skill whose source repository is known (`con/skills` or any other), ask before preparing a pull request there. Not invoked directly; install alongside the skills that use it. |
| [tinuous-analyzer](skills/tinuous-analyzer/) | Analyze CI log collections gathered by [con/tinuous](https://github.com/con/tinuous/) to pinpoint when a test started failing, diff environment/dependency changes between passing and failing runs, and recommend investigation steps. |

## Getting started

Install [install-apm-skills](skills/install-apm-skills/SKILL.md) once at user scope so your agent can use it across projects.
With APM installed:

```console
apm install --global con/skills/skills/install-apm-skills --target agent-skills
```

This installs the installer skill in `~/.agents/skills/`.
Reload your agent if needed, then ask it:

> Use install-apm-skills to install tinuous-analyzer from con/skills into this project.

Or install at project scope from the project directory, naming a version of the skill or a reviewed commit: `apm install con/skills/skills/tinuous-analyzer#0.1.0 --target agent-skills` (or `#<full-commit-SHA>`).
In `apm.yml` the same dependency is `{git: con/skills, path: skills/tinuous-analyzer, ref: 0.1.0}`; `ref` also takes a range such as `^0.1.0`, or a full commit SHA.
Every skill version merged to `master` gets the Git tag `<skill>--v<version>` (e.g. `tinuous-analyzer--v0.1.0`), which is what APM resolves a version to; versions from before the tags began are reachable by commit SHA only.

Each skill is its own APM package (`skills/<name>/apm.yml` carries its version), so `apm.lock.yaml` and `apm deps list` show which version of each skill a project has.
A skill that needs another one from this collection declares it as a dependency, and APM installs it with the skill.
Install individual skills only; `con/skills` is a monorepo of independent skills, not a package to install as a whole.

The installer uses APM to select and install skills, record their commit and content hashes, ignore downloaded skill directories, and verify restoration.
Projects track `apm.yml`, `apm.lock.yaml`, and setup instructions—not the installed skills themselves.
It also supports other APM-compatible sources and user-level installations.
For configuration options, see each skill’s `SKILL.md` (for example, [pr-review-update](skills/pr-review-update/SKILL.md#configuration) and [pr-feedback-review](skills/pr-feedback-review/SKILL.md#configuration)); supply values in your request rather than editing installed copies.
To customize a skill for every run, add a section named after it (for example `## setup-codespell`) to your own agent instruction file (for example `~/.claude/CLAUDE.md`, or `CLAUDE.local.md` in a project); skills that follow [con-skill-conventions](skills/con-skill-conventions/conventions.md) treat it as overriding their defaults.

## Development

Skill sources live in `skills/<name>/`, each with its own `apm.yml`.
Versioning is described in [`AGENTS.md`](AGENTS.md#skill-versions).
See [author-apm-skills](skills/author-apm-skills/SKILL.md) for authoring and validation guidance.
Run `tox -e validate,apm,security-static,security-deps` and `pre-commit run --all-files` before submitting changes (environment requirements are in `tox.ini`).
`pre-commit install` adds the [REUSE](https://reuse.software/) licensing check, the check that each `apm.yml` `license` matches it, and [md-lines](https://github.com/CodyCBakerPhD/md-lines-pre-commit), which puts each Markdown sentence on its own line, as commit hooks.
CI checks skill structure, package restoration, licensing, and security; passing checks do not guarantee safety.

## Repo-wide conventions

See [`AGENTS.md`](AGENTS.md) (alias `CLAUDE.md`) for cross-cutting rules for authoring or modifying skills in this collection, and [`con-skill-conventions`](skills/con-skill-conventions/conventions.md) for the rules skills follow when they run, such as respecting the target project's configuration, pull request template and contribution guide.

## License

MIT; see [`LICENSE`](LICENSE).
Per-file terms follow [REUSE](https://reuse.software/) (`REUSE.toml`, `LICENSES/`), and each skill's `apm.yml` declares its license and credits the skill's authors.
Material quoted from other sources, such as the CRediT role definitions abridged in [credit-contributions](skills/credit-contributions/CREDIT_ROLES.md), keeps its source's terms.
