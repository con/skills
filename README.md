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

For APM, Codex, updates and other details, see [docs/install.md](docs/install.md).

## Included Skills

Each skill's `SKILL.md` documents how it works and what it can be configured with.

| Skill | Plugin | What it does |
|-------|--------|--------------|
| [analyze-duplicates](skills/analyze-duplicates/) | `con-common` | One-off jscpd duplication report in Markdown, with a refactoring plan |
| [author-apm-skills](skills/author-apm-skills/) | `con-skill-authoring` | Author and maintain portable skills for distribution through APM |
| [bisect-and-patch-git-annex](skills/bisect-and-patch-git-annex/) | `con-maintenance` | Bisect git-annex CI regressions, write reproducers, and submit fix PRs |
| [bot-pr-sweep](skills/bot-pr-sweep/) | `con-maintenance` | Merge passing dependabot and pre-commit-ci pull requests across repositories |
| [credit-contributions](skills/credit-contributions/) | `con-writing` | Record CRediT author roles for a paper and render its LaTeX byline |
| [github-project-status](skills/github-project-status/) | `con-code-quality` | Judge whether a GitHub project is active, in maintenance, or abandoned |
| [install-apm-skills](skills/install-apm-skills/) | `con-skill-authoring` | Install and update pinned skills in a project, tracking metadata only |
| [issue-triage](skills/issue-triage/) | `con-maintenance` | Triage open GitHub issues against the code and history, with a web dashboard |
| [make-scriv-changelog](skills/make-scriv-changelog/) | `con-maintenance` | Add a changelog.d/ fragment for scriv |
| [pr-feedback-review](skills/pr-feedback-review/) | `con-maintenance` | Sort a pull request's review comments into what to address or dismiss |
| [pr-iterative-review](skills/pr-iterative-review/) | `con-maintenance` | Independent, domain-aware pull request reviews by several agents, rendered in one layout |
| [pr-review-update](skills/pr-review-update/) | `con-maintenance` | Follow up on your open PRs from an improveit-dashboard, rebasing codespell ones |
| [review-human-prose](skills/review-human-prose/) | `con-writing` | Revise prose so actors, actions, and connections are explicit |
| [review-org-code-quality](skills/review-org-code-quality/) | `con-code-quality` | Audit code health across an organization's interconnected pipelines |
| [review-repo-code-quality](skills/review-repo-code-quality/) | `con-code-quality` | Functionality-preserving code-quality review of one repository |
| [scan-projects](skills/scan-projects/) | `con-code-quality` | Summarize every git repository under a directory into projects.tsv |
| [setup-chromatic](skills/setup-chromatic/) | `con-project-setup` | Set up Chromatic visual regression tests from Storybook and Playwright |
| [setup-codespell](skills/setup-codespell/) | `con-project-setup` | Add codespell spell-checking to a project: config, CI, pre-commit, fixes |
| [setup-duplicates-analysis](skills/setup-duplicates-analysis/) | `con-project-setup` | Make jscpd duplication checks part of a project's workflow and CI |
| [setup-git-bug](skills/setup-git-bug/) | `con-project-setup` | Set up git-bug issue tracking synced with GitHub |
| [setup-intuit-auto](skills/setup-intuit-auto/) | `con-project-setup` | Set up label-driven releases with intuit/auto |
| [setup-reuse-compliance](skills/setup-reuse-compliance/) | `con-project-setup` | Make a project REUSE-compliant: licenses, SPDX headers, CI checks |
| [skill-security-review](skills/skill-security-review/) | `con-skill-authoring` | Audit a skill directory for prompt injection and unsafe permissions |
| [tinuous-analyzer](skills/tinuous-analyzer/) | `con-maintenance` | Find when a test began failing in con/tinuous CI logs, and what changed |

### Supporting skills

Shared conventions and per-language guides that the skills above load; they are not in the `/` menu.

| Skill | Plugin | What it does |
|-------|--------|--------------|
| [awk-practices](skills/awk-practices/) | `con-practices` | POSIX awk and gawk practices: portability, checks, review tools, verification |
| [code-quality-report-conventions](skills/code-quality-report-conventions/) | `con-code-quality` | Shared report rules for the review-* skills; not invoked directly |
| [con-skill-conventions](skills/con-skill-conventions/) | `con-project-setup` | Run-time conventions shared by skills in this collection; not invoked directly |
| [general-practices](skills/general-practices/) | `con-practices` | Language-agnostic practices the `<language>`-practices guides build on |
| [go-practices](skills/go-practices/) | `con-practices` | Go practices: rules, checks, review tools and verification |
| [haskell-practices](skills/haskell-practices/) | `con-practices` | Haskell practices: rules, checks, review tools and verification |
| [python-practices](skills/python-practices/) | `con-practices` | Python practices for scientific packages: rules, checks, review tools, verification |
| [rust-practices](skills/rust-practices/) | `con-practices` | Rust practices: rules, checks, review tools and verification |
| [shell-practices](skills/shell-practices/) | `con-practices` | POSIX sh and Bash practices: rules, checks, review tools and verification |
| [suggest-skill-fixes](skills/suggest-skill-fixes/) | `con-common` | Shared closing step: suggest fixes to the skill a run used; not invoked directly |
| [ts-practices](skills/ts-practices/) | `con-practices` | TypeScript and JavaScript practices: rules, checks, review tools, verification |
| [ts-vue-practices](skills/ts-vue-practices/) | `con-practices` | Vue 3 practices on top of ts-practices: components, templates, routing, review tools |
| [ts-vuetify-practices](skills/ts-vuetify-practices/) | `con-practices` | Vuetify 3 practices: component props over custom CSS, wrapper links and click handlers |

## Contributing

See [`AGENTS.md`](AGENTS.md) for the rules for adding or changing a skill, and run `tox -e validate,apm,security-static,security-deps` and `pre-commit run --all-files` before submitting.

## License

MIT, with per-file terms in [`REUSE.toml`](REUSE.toml); see [`LICENSE`](LICENSE).
