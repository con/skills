# Installing con/skills

The [README](../README.md#install) has the short version; this page has the details.

## Claude Code plugins

The marketplace is [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json), which lists each plugin's skills.
The plugins declare no version, so every commit to `master` is a new version.
Auto-update is off for third-party marketplaces: turn it on for `con-skills` in `/plugin` (Marketplaces tab), or run `claude plugin update <plugin>@con-skills`.
A plugin install records nothing in your project; use [APM](#apm) when a project should pin the skills it uses.
A plugin's skills are named after it, for example `/con-code-quality:review-repo-code-quality`.

### In the Claude app

Turning a plugin on at [claude.ai/customize/plugins](https://claude.ai/customize/plugins) does not turn on the plugins it uses, so turn those on as well: `con-common` and `con-practices` with `con-code-quality`, `con-practices` with `con-maintenance`, and `con-common` with `con-project-setup`.
Without them, the plugin may not load in Claude Code, and in the Claude app a skill that needs one, such as `review-repo-code-quality` needing `general-practices`, cannot find it.
Plugins turned on for your claude.ai account also load in Claude Code wherever you sign in with that account, including Claude Code on the web.
Claude Code on the web does not add your computer's plugins or the marketplaces a repository declares.
Start a new session after turning plugins on.
Such a plugin holds only its own skills, so a step that looks for another plugin's skill by relative path, such as the closing `suggest-skill-fixes` step, is skipped; the code-quality reviews and `pr-iterative-review` load `general-practices` by name instead.

## APM

Each skill is its own APM package with its version in `skills/<name>/apm.yml`; a skill that needs another declares it, and APM installs both.
Install individual skills, not `con/skills` as a whole.

The easiest route is the [install-apm-skills](../skills/install-apm-skills/SKILL.md) skill, installed once at user scope:

```console
apm install --global con/skills/skills/install-apm-skills --target agent-skills
```

Then ask your agent, for example:

> Use install-apm-skills to install tinuous-analyzer from con/skills into this project.

To install directly at project scope, name a version or a full commit SHA: `apm install con/skills/skills/tinuous-analyzer#0.1.0 --target agent-skills`, or in `apm.yml`, `{git: con/skills, path: skills/tinuous-analyzer, ref: 0.1.0}` (`ref` also takes a range such as `^0.1.0`).
Each version merged to `master` is tagged `<skill>--v<version>`; earlier versions are reachable by SHA only.
Projects track `apm.yml` and `apm.lock.yaml`, not the installed skills.

Each skill's `SKILL.md` lists its options (for example [pr-review-update](../skills/pr-review-update/SKILL.md#configuration)); give values in your request rather than editing installed copies.
To customize a skill for every run, add a section named after it (for example `## setup-codespell`) to your agent instruction file (`~/.claude/CLAUDE.md`, or `CLAUDE.local.md` in a project); skills that follow [con-skill-conventions](../skills/con-skill-conventions/conventions.md) treat it as overriding their defaults.

## Codex

Codex reads the skills APM installs with `--target agent-skills`, so the APM instructions work unchanged.
It can also install the plugins from this marketplace (tested with Codex CLI 0.172.0), but not the plugins they need, so add those too, as listed under [In the Claude app](#in-the-claude-app):

```console
codex plugin marketplace add con/skills
codex plugin add con-common@con-skills
codex plugin add con-practices@con-skills
codex plugin add con-code-quality@con-skills
```

Mention a skill with `$` and its name, for example `$con-code-quality:review-repo-code-quality`.
Codex ignores `allowed-tools` and `user-invocable`, so its sandbox settings decide what a skill may run and helper skills appear in its list.
A step that names a Claude Code tool, such as `AskUserQuestion`, may need a nudge, and `issue-triage` keeps state under `.git/`, which Codex's sandbox keeps read-only.
