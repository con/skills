---
name: author-apm-skills
description: Create, update, package, and validate reusable skills specifically for distribution through APM, including maintenance in con/skills or another dedicated skill repository. Use when APM distribution or maintenance of that published collection is requested. Do not trigger for a generic request to create a skill, a project-local experiment, or a downstream installation alone.
allowed-tools: Read, Glob, Grep, Write, Edit, Bash
---

# Author skills for APM distribution

Develop reusable skill source in a dedicated repository, normally `con/skills`.
Consumers receive ignored generated copies through APM and track dependency metadata.
Do not develop reusable skills inside an application repository and then commit their evolving content there.

## Source and scope

- Locate the actual canonical repository and read its AGENTS.md, contribution guide, CI, package manifest, and PR template.
  Use an isolated branch/worktree when needed.
  Do not edit an APM-deployed consumer copy as the source.
- Find existing skills before adding another.
  Keep the trigger specific to the workflow; generic skill creation does not imply APM distribution.
- Preserve existing source layout when APM can publish it.
  In `con/skills`, each `skills/<name>/` directory is canonical and is its own APM package: an `apm.yml` beside `SKILL.md` declares `name` (the directory name), `version: "MAJOR.MINOR.PATCH"`, a one-line `description` for people, `author`, `license`, `type: skill` and any sibling-skill `dependencies` (AGENTS.md "Skill manifest metadata").
  The repository is a monorepo, not a package: there is no root `apm.yml`, and consumers depend on `skills/<name>` as a subdirectory, so their lock records that skill's version.
  Add a new skill directory there, with its `apm.yml` at `0.1.0`.
  In a new package, `.apm/skills/<name>/` is also a valid canonical layout.
  Track source in either layout; do not maintain duplicate editable trees.

## Author a portable skill

Version the skill package in its `apm.yml`; APM records that version for consumers and does not read a `SKILL.md` frontmatter `version:`.
Bump it in the same change as any change to the skill's procedure, output, or bundled files, following the repository's rules (in `con/skills`, AGENTS.md "Skill versions").
Keep `version:` out of the `SKILL.md` frontmatter; a skill that stamps its output with its own version reads it from the `apm.yml` beside its `SKILL.md` (APM deploys both).
Keep the other `apm.yml` metadata out of the frontmatter too (in `con/skills`, AGENTS.md "Skill manifest metadata").

Create `SKILL.md` with `name` and a discriminating `description`.
Include only workflow-specific guidance; put substantial conditional detail in linked references.
Bundle required scripts, templates, and assets inside the skill.
Resolve their paths relative to the installed skill, not the consumer's cwd.
Declare real tool prerequisites.
Do not rely on a parent repository's AGENTS.md or an undeclared sibling skill to supply essential operating instructions after deployment.
In particular, PR-producing skills must carry the required template and contribution-guide checks in their own deployed content or in a sibling they declare under `dependencies` (in `con/skills`, `con-skill-conventions`).

Specify how untrusted task inputs are handled when relevant.
Do not grant permissions, infer approval to post/publish, or expand a task's scope merely because the skill was invoked.
Test helpers in isolation using task-shaped inputs; review trigger examples that should and should not select the skill.

In `con/skills`, end a new user-invocable skill with a "When the skill falls short" section like the one that ends this file: follow `../suggest-skill-fixes/SKILL.md` if it exists, name two or three triggers that fit the skill, and say where its suggestions go.
List `Read` in its `allowed-tools`, because the step reads files beside the skill.
A skill that runs unattended follows the step as an unattended run, which only reports; one that other skills run skips it in those runs.
A skill that follows `con-skill-conventions` for its whole run already has the step from there.
Do not declare `suggest-skill-fixes` under `dependencies`: the step is optional, so installing it stays the consumer's choice.

## Package and assess

Use the repository's existing checks.
In `con/skills`, run:

```console
tox -e validate,apm,security-static,security-deps
pre-commit run --all-files
```

The package check must install each skill as its own package into a disposable consumer, verify all selected skills and their declared dependencies, bundled resources, and the versions recorded in the lock, restore a fresh disposable consumer from the same manifest/lock with `apm install --frozen`, and run `apm audit --ci`.
Confirm installed content is ignored and setup metadata stays unchanged.
A local-path test checks packaging; before adoption, also test the published Git repository at the exact commit consumers will pin.

For another repository, establish equivalent CI using its existing tooling: structural validation, helper tests, APM restoration/integrity, skill-content static scanning, and known-vulnerability checks on declared Python/tool dependencies.
Use read-only CI permissions and pinned tools/actions.
Treat PR content as untrusted: do not execute it with privileged `pull_request_target` credentials.
Scheduled scans can catch advisories published after a merge.
Security checks identify findings, not proof that a skill is safe or useful.
Fix findings or record narrow, justified exceptions; do not blanket-disable scanning to pass.
LLM assessment is a separate, explicitly configured check with credentials, costs, and untrusted-input containment considered; it is not required to run a secret-free basic PR gate.

## Publish and consume

Inspect the actual diff and report test outcomes, including failures.
Follow repository commit and PR conventions; open a PR only when authorized.
Keep source content changes in the dedicated repository.
Do not claim a branch is available from `con/skills` until it exists there; an unmerged fork is a separately identified source.

A merged version bump is the release.
Consumers pin a commit, where APM reads the skill's `apm.yml`, or ask for the version, which APM resolves only against Git tags.
So tag each released skill version, in a monorepo as `SKILL--vVERSION` (APM's `{name}--v{version}` pattern; for a subdirectory dependency `{name}` is the last segment of its path), by automation that creates missing tags and never moves one.
In `con/skills` the `Tag skill versions` workflow does this on every push to `master`; do not tag by hand there.
Check a new tag format against APM's resolver before relying on it, and do not add a repository-wide `vVERSION` or bare `VERSION` tag to a monorepo: it matches every package.

After publication, downstream adoption changes the requested APM source/ref and generated lock.
Use the consumer's pinned APM environment, explicit target and skill selection, ignored deployment paths, setup task, AGENTS.md note, and fresh-checkout validation.
Do not copy source into downstream Git history.

## Before preparing a pull request

Before drafting/updating a PR body or presenting push/create commands:

- Find the first template in `.github/PULL_REQUEST_TEMPLATE.md`, `.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/*.md`, `docs/PULL_REQUEST_TEMPLATE.md`, or root `PULL_REQUEST_TEMPLATE.md`; also check `.gitea/`, `.forgejo/`, or GitLab's `.gitlab/merge_request_templates/` as applicable.
  Choose a matching template or ask if ambiguous.
- Preserve template headings and prose, replace instructional comments, fill every section (use explicit N/A where needed), and tick only completed checklist items.
- Read root/docs `CONTRIBUTING.md`, `.rst`, or extensionless variants, `.github/CONTRIBUTING.md`, `DEVELOPMENT.md`, `HACKING.md`, `docs/development/`, and linked guides.
  Follow branch/commit, changelog, issue-first, sign-off, and formatting requirements.
- Report the template/guide found (or absence), requirements followed, and manual steps such as enabling maintainer edits.
  Preserve existing review dialogue; publishing requires the applicable authorization.

## When the skill falls short

At the end, if `../suggest-skill-fixes/SKILL.md` exists, follow it, unless `suggest-skill-fixes` itself started this run.
Typical triggers here: a repository layout or packaging rule the steps do not cover, an APM behavior that has changed since the skill was written, or a repository check that fails on something the steps never mention.
Suggestions go in the reply, not in the skill being written or its pull request.
