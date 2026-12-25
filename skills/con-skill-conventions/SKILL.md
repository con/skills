---
name: con-skill-conventions
description: "Shared conventions that skills in this collection follow at run time: respecting the target project's own configuration, settings, and contribution rules (pull request template, contribution guide) over the skill's defaults, and the closing step that suggests fixes to a skill whose run showed it falling short. Not invoked directly. Use when a skill tells you to read it."
allowed-tools: Read
user-invocable: false
---

# con/skills conventions

This skill's payload is [`conventions.md`](conventions.md).
Skills that need it declare it as a dependency in their `apm.yml` (`apm: [{path: ../con-skill-conventions}]`), so APM installs it beside them, and read `../con-skill-conventions/conventions.md` relative to their own directory.
If that file is not installed, the calling skill stops and asks the user to install `con-skill-conventions`; it does not proceed from memory.

Bump this skill's `apm.yml` version when a rule in `conventions.md` changes (see `AGENTS.md`, "Skill versions").
A skill that reads the file needs a bump of its own when the changed rule should reach consumers who install that skill by version: APM takes this file from the commit that skill's version tag points to.
