"""Shared immediate-child skill discovery."""
from pathlib import Path


def find_skill_dirs(repo_root: Path) -> list[Path]:
    return sorted(p.parent for p in (repo_root / "skills").glob("*/SKILL.md"))


# One Git tag per skill version, named so that APM resolves a consumer's
# ``{git: con/skills, path: skills/<name>, ref: <version or range>}`` to it.
# APM expands ``{name}`` to the last segment of the dependency's path, i.e. the
# skill's directory name (``ci/check_apm.py`` checks this against real APM).
TAG_FORMAT = "{name}--v{version}"


def version_tag(name: str, version: str) -> str:
    return TAG_FORMAT.format(name=name, version=version)
