# CON Skills

Skills and Claude Code plugins from the [Center for Open Neuroscience](https://centerforopenneuroscience.org/) that review code and pull requests, keep repositories maintained, and set up project tooling.
They are [Agent Skills](https://agentskills.io/), so they also install with [APM](#install-with-apm) and in [Codex](#codex).

## Install in Claude Code

In a Claude Code session, add this repository as a marketplace, then install the plugins you want:

```text
/plugin marketplace add con/skills
/plugin install con-code-quality@con-skills
```

Installing a plugin also installs the plugins it uses, and its skills appear under its name, for example `/con-code-quality:review-repo-code-quality`.

In the Claude app (desktop or web), open [Customize > Plugins](https://claude.ai/customize/plugins), choose **Add > Add marketplace**, and enter `con/skills`.
Plugins you turn on there also load in Claude Code wherever you sign in with that account; turn on the plugins they use as well, as [In the Claude app](#in-the-claude-app) explains.

| Plugin | For |
|--------|-----|
| `con-code-quality` | Code-quality reviews of a repository or an organization |
| `con-maintenance` | Pull requests, issues, changelogs and CI regressions |
| `con-project-setup` | Setting up project tooling |
| `con-skill-authoring` | Writing, installing and security-reviewing skills |
| `con-writing` | Papers and prose |
| `con-practices` | Per-language practices for writing and reviewing code |
| `con-common` | Skills the other plugins build on |

## What the skills do

**Review a pull request** with [pr-iterative-review](skills/pr-iterative-review/) (`con-maintenance`).
Independent reviewers each read the change from one angle (correctness, the change's domain, fit with the project), check each other's findings until they agree, and post one review in a fixed layout.
It never approves; merging stays with a maintainer.
An abridged excerpt of its review of [con/skills#80](https://github.com/con/skills/pull/80#pullrequestreview-6421323601):

> **Verdict: no blocking issues** · 0 blocking · 0 should fix · 3 optional · 1 nit · reviewed at `3bc9162` · domains: packaging, ci-infra, docs
>
> **Optional**
>
> 1. **A bare dependency name gets a second, false E012 error telling the author to add a plugin that is already listed** — `ci/validate_skills.py:436-437` (inline comment)
> 3. **README says only a skill "cannot find" a missing dependency; in Claude Code the synced plugin may not load at all** — `README.md:116` (inline comment)
>
> **Checked and fine**
>
> - All three `dependencies` lists in `marketplace.json` use `@con-skills`, matching the catalog's `name`; no bare names remain
> - No skill files changed, so no `apm.yml` version bump is due

**Review a repository's code quality** with [review-repo-code-quality](skills/review-repo-code-quality/) (`con-code-quality`).
It finds dead code, duplication, outdated tooling and architecture problems without changing behavior, loads a practices guide for each language the repository uses, and writes a dated report to `docs/code-reviews/` in which every finding has a location, a proposed change, a safety confidence and a command to verify it.
[review-org-code-quality](skills/review-org-code-quality/) does the same across an organization of related repositories.

## Included Skills

| Skill | Description |
|-------|-------------|
| [analyze-duplicates](skills/analyze-duplicates/) | Detect code and documentation duplication using jscpd, generate a Markdown report with collapsible `<details>` sections (suitable for GitHub/Gitea issues), and propose a mediation plan with refactoring strategies. |
| [author-apm-skills](skills/author-apm-skills/) | Create and maintain portable skills for APM distribution. |
| [awk-practices](skills/awk-practices/) | AWK practices, for writing code, reviewing pull requests, and `review-repo-code-quality`: which POSIX awk and gawk programs it covers, including programs embedded in shell scripts, Makefiles, and CI steps, and their portability to mawk, BusyBox awk, and the one-true-awk; its tools marked static (parse-only `gawk --lint` and `--dump-variables`, `mawk -W dump`, `shfmt --to-json` to extract embedded programs) or needing execution consent (run-time `gawk --lint`, `gawk --profile`, BusyBox awk and the one-true-awk, tests), awk checks (a closed set spelled as a chain of comparisons becomes one lookup array, gawk features under a POSIX shebang, string and numeric comparison, commands built from data), currency (gawk 5.4, POSIX.1-2024), false positives such as `-v` variables, library functions, and idioms like `!seen[$0]++`, and verification commands. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [bisect-and-patch-git-annex](skills/bisect-and-patch-git-annex/) | Bisect a git-annex regression from [con/tinuous](https://github.com/con/tinuous/) CI logs, write a reproducer, and prepare a Red/Green fix PR to `datalad/git-annex`. |
| [bot-pr-sweep](skills/bot-pr-sweep/) | Sweep repositories for open `dependabot[bot]` and `pre-commit-ci[bot]` pull requests, verify authors by account ID, gate on complete and passing CI with a tested stdlib script, squash-merge the green ones guarded by the head SHA (optionally approving the ones branch protection holds back), assign the maintainer, and report the rest. |
| [code-quality-report-conventions](skills/code-quality-report-conventions/) | Shared report conventions read by the `review-*` skills (report location, provenance stamp, evidence rules, security-sensitive findings, re-review, confidence/status labels). Not invoked directly; APM installs it with them. |
| [con-skill-conventions](skills/con-skill-conventions/) | Shared run-time conventions read by other skills: respect the target project's own configuration, settings, and contribution rules over a skill's defaults. Not invoked directly; APM installs it with them. |
| [credit-contributions](skills/credit-contributions/) | Annotate a paper or other work with [CRediT](https://credit.niso.org/) contributor roles: keep them in a `.tributors.credit.yaml` overlay (compatible with [con/tributors](https://github.com/con/tributors)), and render the "Author Contributions" section (LaTeX or Markdown), JATS XML for publisher metadata, and the LaTeX `\author{}` byline with affiliations. |
| [general-practices](skills/general-practices/) | Language-agnostic practices every `<language>-practices` guide builds on, for writing code, reviewing pull requests, and the code-quality reviews: the project's own rules first and the guides as house preferences and tie-breakers, not a checklist; the **static** and **consent** marks on the guides' tools and who may grant consent; the finding categories; the architecture principles, with one deprecation cycle for a public surface; and how to add a language or framework guide. Not a slash command; APM installs it with the guides. |
| [github-project-status](skills/github-project-status/) | Assess whether a GitHub project is healthy, in maintenance mode, stagnant, or abandoned. Checks commits, releases, issues, PRs, forks, and package registries to produce a structured status report. |
| [go-practices](skills/go-practices/) | Go practices, for writing code, reviewing pull requests, and `review-repo-code-quality`: where a module states its rules, its tools marked static (`gofmt`, `gocyclo`) or needing execution consent (`go vet`, `staticcheck`, `deadcode`, `golangci-lint`), Go checks (typed constants for closed sets, error wrapping, interface placement, `internal/`), false positives such as exported API and build tags, and verification commands. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [haskell-practices](skills/haskell-practices/) | Haskell practices, for writing code, reviewing pull requests, and `review-repo-code-quality`: where a Cabal or Stack project states its rules, its tools marked static (`hlint` with the guide's hint file, `ormolu` or `fourmolu` in check mode, `cabal check` on a copy, `graphmod`) or needing execution consent (anything that builds, since a build runs Template Haskell and preprocessors: GHC warnings, `weeder`, `stan`, tests), Haskell checks (a closed set of strings becomes a sum type deriving `Enum` and `Bounded`, partial functions, missing export lists, orphan instances, `String` for text, laziness), currency (GHC releases, `GHC2024`, Cabal and Stackage versions, archived CI actions), false positives such as exposed modules, Template Haskell names, and `Paths_` modules, and verification commands. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [install-apm-skills](skills/install-apm-skills/) | Install and update pinned reusable skills with metadata-only consumer setup. |
| [issue-triage](skills/issue-triage/) | Triage open GitHub issues by cross-referencing the codebase and git history. Detects duplicates, drafts proposed comments, and serves results in a local web dashboard. Includes Python helper scripts for gathering and serving data. |
| [make-scriv-changelog](skills/make-scriv-changelog/) | Add a [scriv](https://scriv.readthedocs.io/) changelog fragment to `changelog.d/`, following the project's conventions. |
| [pr-feedback-review](skills/pr-feedback-review/) | Load a PR's review feedback (human + bot), classify each comment by type and actionability, and recommend what to address vs dismiss — with draft code changes and responses. Works from a local repo or a PR URL. |
| [pr-iterative-review](skills/pr-iterative-review/) | Review a pull request, or a branch before its pull request exists, with independent reviewers (correctness, the change's domain, project fit) who cross-check each other until they agree; a tested script renders every review in one layout (Blocking / Should fix / Optional / Nits). Holds changes to PEP 8's philosophy, the simplest of several options, and soft-deprecation cycles for public interfaces. Runs as an autonomous routine that asks no questions; answers review requests for a companion review account; never approves. |
| [pr-review-update](skills/pr-review-update/) | Scan an [improveit-dashboard](https://github.com/yarikoptic/improveit-dashboard) for PRs awaiting your response, assess confidence, auto-rebase codespell PRs, and produce copy-paste-ready push commands. |
| [python-practices](skills/python-practices/) | Python practices for scientific Python packages, for writing code, reviewing pull requests, and `review-repo-code-quality`: where a project states its rules, its tools marked static (`vulture`, isolated `ruff`) or needing execution consent (the project's linters, type checker, `deptry`, tests), Python checks (a long or growing `Literal` list becomes one `Enum`, import-time effects, cycles, ruff idiom and NumPy rules), currency (supported Python versions, the PEPs and PyPA packaging standards that come with them, pixi for environments and locks), false positives such as entry points and fixtures, and verification commands. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [review-human-prose](skills/review-human-prose/) | Revise prose that is difficult to follow or needs a requested clarity review; make actors, actions, and connections explicit while preserving meaning. |
| [review-org-code-quality](skills/review-org-code-quality/) | Audit code health of an organization-wide ecosystem of similarly styled, interconnected data/ML/ETL pipelines: reference pattern, dependency graph, read-only per-repo 0–3 matrix (using only the static tools of the `<language>-practices` guides), depth reviews of the critical repos via `review-repo-code-quality`, systemic findings, and a prioritized action plan. Writes a dated, version-stamped report to `docs/code-reviews/` in a location the user names. |
| [review-repo-code-quality](skills/review-repo-code-quality/) | Language-agnostic, functionality-preserving code-quality review of a single repository: architecture, dead code, duplication, consolidation, cleanup, currency of versions, standards and tooling, and needs-verification items, each with location, proposed change, safety confidence, and a verification command. Loads a `<language>-practices` guide for each language the repository uses; house tool preferences (default: the guides', such as pixi) are set per run. Writes a dated, version-stamped report to `docs/code-reviews/`. |
| [rust-practices](skills/rust-practices/) | Rust practices, for writing code, reviewing pull requests, and `review-repo-code-quality`: where a crate or Cargo workspace states its rules, its tools marked static (`rustfmt --check`, `cargo-machete` on a copy, `cargo-audit`) or needing execution consent (anything that compiles or runs `cargo` in the checkout: `cargo check`, `cargo clippy`, `cargo-udeps`, `cargo-hack`, `cargo-deny`, tests), Rust checks (a set of values matched as strings becomes one enum, panics and error types in library code, `pub` wider than needed, settings repeated across a workspace, feature combinations), currency (Rust releases and `rust-version`, editions, `lazy_static` and `once_cell`, archived `actions-rs` actions, RustSec advisories), false positives such as items used only under a feature or `#[cfg(test)]`, a library's `pub` items, and FFI exports, and verification commands. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [scan-projects](skills/scan-projects/) | Walk subdirectories of git repos, collect metadata (language, license, commit dates, remote URL), and generate concise LLM-produced summaries into a `projects.tsv` file. Ships with helper scripts for batch updates. |
| [setup-chromatic](skills/setup-chromatic/) | Set up [Chromatic](https://www.chromatic.com) visual regression testing for a web app with two feeds: Storybook stories (component states) and Playwright snapshots (whole-page states, several viewports). Covers configs, the GitHub Actions workflows (built without a token and uploaded by a second job of the same run; a fork's or Dependabot's build is uploaded from the default branch), two Chromatic projects, and the README section explaining them. |
| [setup-codespell](skills/setup-codespell/) | Add [codespell](https://github.com/codespell-project/codespell) spell-checking to a project end-to-end: config, GitHub Actions workflow, pre-commit hook, exclusion tuning, ambiguous-typo review, and automated fixes via `datalad run`. |
| [setup-duplicates-analysis](skills/setup-duplicates-analysis/) | Make [jscpd](https://github.com/kucherenko/jscpd) code/text duplication checking part of a project's workflow: `.jscpd.json`, a pre-commit hook or tox env / pixi task / Makefile target / npm script, CI wiring, then refactor duplicates (using `analyze-duplicates` reports) and tighten the threshold until clean. |
| [setup-git-bug](skills/setup-git-bug/) | Set up [git-bug](https://github.com/git-bug/git-bug) distributed issue tracking: configure GitHub bridge, sync issues, push `refs/bugs/*`, and document the workflow in DEVELOPMENT.md / CLAUDE.md. |
| [setup-intuit-auto](skills/setup-intuit-auto/) | Set up automated releases with [intuit/auto](https://intuit.github.io/auto/): `.autorc`, GitHub Actions release workflow, GitHub labels (optional prefix to avoid dependabot clashes), CHANGELOG transition, and release docs for Python/PyPI, JS/npm, or pure GitHub releases. |
| [setup-reuse-compliance](skills/setup-reuse-compliance/) | Set up [REUSE](https://reuse.software/) licensing compliance in a project: `LICENSES/`, `REUSE.toml`, SPDX headers, and integration with tox / pre-commit / Makefile / GitHub Actions. Handles BIDS dataset data-vs-code separation, [DUO](https://github.com/EBISPOT/DUO) data-use ontology codes, and DEP-3 patch tagging for vendoring repos. |
| [shell-practices](skills/shell-practices/) | Shell practices, for writing code, reviewing pull requests, and `review-repo-code-quality`: which POSIX sh and Bash scripts it covers, including shell embedded in CI workflows, its static tools (`shellcheck --norc`, `actionlint`, `hadolint`, `shfmt -d`), shell checks (strict mode, quoting, Bash features under `/bin/sh`, snippets copied between workflows), false positives such as sourced libraries and Bats hooks, and verification commands. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [skill-security-review](skills/skill-security-review/) | Audit a skill directory (`SKILL.md` and bundled scripts) for prompt injection, capability mismatch, dangerous permissions, exfiltration patterns, and unsafe subprocess use, and emit a structured report. |
| [suggest-skill-fixes](skills/suggest-skill-fixes/) | Shared, optional procedure that other skills read at the end of a run: when the run showed the skill falling short, report suggested fixes to it, and in an attended run of a skill whose source repository is known (`con/skills` or any other), ask before preparing a pull request there. Not invoked directly; install alongside the skills that use it. |
| [tinuous-analyzer](skills/tinuous-analyzer/) | Analyze CI log collections gathered by [con/tinuous](https://github.com/con/tinuous/) to pinpoint when a test started failing, diff environment/dependency changes between passing and failing runs, and recommend investigation steps. |
| [ts-practices](skills/ts-practices/) | TypeScript and JavaScript practices, for writing code, reviewing pull requests, and `review-repo-code-quality`: where a project states its rules, its tools marked static (`oxlint`, `biome`, `madge` without the project's configuration) or needing execution consent (ESLint, `knip`, `tsc`, tests), checks (a long or growing string-literal union becomes one `as const` list, cycles, promise handling), false positives such as package exports and file-system routes, and verification commands; `ts-vue-practices` and `ts-vuetify-practices` build on it. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [ts-vue-practices](skills/ts-vue-practices/) | Vue 3 practices on top of `ts-practices`, for writing code, reviewing pull requests, and `review-repo-code-quality`: single-file components (reactivity, props and `v-model`, `v-for` keys, `v-html`), vue-router links, `vue-tsc` and `eslint-plugin-vue` (execution consent) and static `oxlint` and `lizard` on `.vue` files, false positives such as components used only from templates, and verification. Not a slash command; APM installs it with `review-repo-code-quality`. |
| [ts-vuetify-practices](skills/ts-vuetify-practices/) | Vuetify 3 practices on top of `ts-vue-practices`, from dandi-archive's review history: a component's own `to`, `href` and `active` props and utility classes over custom CSS, wrapper links and navigating click handlers, `@click.stop.prevent` inside linked rows, named routes that pass their own params, static searches, and checks in the browser. Not a slash command; APM installs it with `review-repo-code-quality`. |

## Claude Code plugins

This repository is a Claude Code [plugin marketplace](https://code.claude.com/docs/en/discover-plugins) named `con-skills` ([`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json)), and each plugin listed under [Install in Claude Code](#install-in-claude-code) installs a group of the skills above.
[`marketplace.json`](.claude-plugin/marketplace.json) lists each plugin's skills.
`con-code-quality` uses skills from `con-common` and `con-practices`, `con-maintenance` uses skills from `con-practices`, and `con-project-setup` uses skills from `con-common`.
Installing a plugin also installs the plugins it uses.

In Claude Code 2.1.275 or later, `--marketplace` adds the marketplace and installs a plugin in one command:

```text
/plugin install con-code-quality --marketplace con/skills
```

The plugins declare no version, so every commit to `master` is a new version.
Auto-update is off for third-party marketplaces: turn it on for `con-skills` in `/plugin` (Marketplaces tab), or update a plugin with `claude plugin update con-code-quality@con-skills`.
A plugin install records nothing in your project; use [APM](#install-with-apm) when a project should pin the skills it uses.

### In the Claude app

In the Claude app (desktop, web, or Cowork), add the marketplace or its plugins at [claude.ai/customize/plugins](https://claude.ai/customize/plugins).
Turning a plugin on there does not turn on the plugins it uses, so turn those on as well: `con-common` and `con-practices` with `con-code-quality`, `con-practices` with `con-maintenance`, and `con-common` with `con-project-setup`.
Without them, the plugin may not load in Claude Code, and in the Claude app a skill that needs one, such as `review-repo-code-quality` needing `general-practices`, cannot find it.
Plugins turned on for your claude.ai account also load in Claude Code wherever you sign in with that account.
That includes Claude Code on the web, where neither plugins installed on your computer nor marketplaces declared in a repository's settings are added to a session; start a new session after turning them on.
A plugin turned on in claude.ai holds only its own skills, so a step that looks for a skill of another plugin by relative path, such as the closing `suggest-skill-fixes` step, is skipped.
The code-quality reviews and `pr-iterative-review` load `general-practices` by name there instead, and find the language guides beside it.

## Install with APM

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

## Codex

Codex reads skills from `.agents/skills/` in a repository and from `~/.agents/skills/`, where APM's `--target agent-skills` installs them, so the APM instructions above work for Codex unchanged.
Codex can also install the plugins above from this repository's Claude Code marketplace (tested with Codex CLI 0.172.0):

```console
codex plugin marketplace add con/skills
codex plugin add con-common@con-skills
codex plugin add con-practices@con-skills
codex plugin add con-code-quality@con-skills
```

Codex does not install a plugin's `dependencies`, so add `con-common` and `con-practices` yourself with `con-code-quality`, `con-practices` with `con-maintenance`, and `con-common` with `con-project-setup`.
Mention a skill with `$` and its listed name, for example `$con-code-quality:review-repo-code-quality`.
Codex ignores the Claude Code frontmatter fields `allowed-tools` and `user-invocable`: its sandbox and approval settings decide what a skill may run, and helper skills such as `code-quality-report-conventions` appear in its skill list.
The skills were written for Claude Code, so a step that names a Claude Code tool, such as `AskUserQuestion`, may need a nudge.
`issue-triage` keeps its state under `.git/`, which Codex's sandbox keeps read-only.

## Development

Skill sources live in `skills/<name>/`, each with its own `apm.yml`.
Versioning is described in [`AGENTS.md`](AGENTS.md#skill-versions).
See [author-apm-skills](skills/author-apm-skills/SKILL.md) for authoring and validation guidance.
Run `tox -e validate,apm,security-static,security-deps` and `pre-commit run --all-files` before submitting changes (environment requirements are in `tox.ini`).
`pre-commit install` adds the [REUSE](https://reuse.software/) licensing check, the check that each `apm.yml` `license` matches it, and [sentence-lines](https://github.com/con/sentence-lines-pre-commit), which puts each Markdown sentence on its own line, as commit hooks.
CI checks skill structure, package restoration, licensing, and security; passing checks do not guarantee safety.

## Repo-wide conventions

See [`AGENTS.md`](AGENTS.md) (alias `CLAUDE.md`) for cross-cutting rules for authoring or modifying skills in this collection, and [`con-skill-conventions`](skills/con-skill-conventions/conventions.md) for the rules skills follow when they run, such as respecting the target project's configuration, pull request template and contribution guide.

## License

MIT; see [`LICENSE`](LICENSE).
Per-file terms follow [REUSE](https://reuse.software/) (`REUSE.toml`, `LICENSES/`), and each skill's `apm.yml` declares its license and credits the skill's authors.
Material quoted from other sources, such as the CRediT role definitions abridged in [credit-contributions](skills/credit-contributions/CREDIT_ROLES.md), keeps its source's terms.
