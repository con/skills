#!/usr/bin/env python3
"""Create the Git tag of every skill version that has none yet.

Each ``skills/<name>/apm.yml`` declares a ``name`` and a ``version``; the tag
``<name>--v<version>`` lets APM consumers write ``ref: <version>`` (or a
range) for that skill.  This script creates the missing tags at one commit
through the GitHub API.  It only ever creates: a tag that already exists is
left where it is, whatever commit it points to, and nothing is deleted.

Run by ``.github/workflows/tag-skills.yml`` on pushes to ``master``; needs
``gh`` with a token that has ``contents: write`` (``--dry-run`` only reads).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

import yaml

from skill_common import find_skill_dirs, version_tag

ROOT = Path(__file__).resolve().parent.parent
VERSION = re.compile(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)')


def wanted_tags(root: Path) -> list[str]:
    """The tag of each skill's current version, refusing manifests APM could not match."""
    tags = []
    for skill_dir in find_skill_dirs(root):
        manifest = yaml.safe_load((skill_dir / 'apm.yml').read_text())
        name, version = manifest.get('name'), manifest.get('version')
        if name != skill_dir.name:
            raise ValueError(f'{skill_dir.name}/apm.yml: name {name!r} is not the directory name')
        if not isinstance(version, str) or not VERSION.fullmatch(version):
            raise ValueError(f'{name}/apm.yml: version {version!r} is not MAJOR.MINOR.PATCH')
        tags.append(version_tag(name, version))
    return tags


def missing_tags(wanted: list[str], existing: set[str]) -> list[str]:
    return [tag for tag in wanted if tag not in existing]


def gh(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(['gh', 'api', *args], capture_output=True, text=True)


def existing_tags(repository: str) -> set[str]:
    tags: set[str] = set()
    page = 1
    while True:
        result = gh('-X', 'GET', f'repos/{repository}/git/matching-refs/tags',
                    '-f', 'per_page=100', '-f', f'page={page}', '--jq', '.[].ref')
        if result.returncode:
            raise RuntimeError(f'cannot list tags of {repository}: {result.stderr.strip()}')
        refs = result.stdout.split()
        tags.update(ref.removeprefix('refs/tags/') for ref in refs)
        if len(refs) < 100:
            return tags
        page += 1


def create_tag(repository: str, tag: str, commit: str) -> bool:
    """Create ``tag`` at ``commit``; False when it already exists (it is not moved)."""
    result = gh('-X', 'POST', f'repos/{repository}/git/refs',
                '-f', f'ref=refs/tags/{tag}', '-f', f'sha={commit}')
    if result.returncode == 0:
        return True
    if 'Reference already exists' in result.stdout + result.stderr:
        return False
    raise RuntimeError(f'cannot create {tag}: {(result.stderr or result.stdout).strip()}')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--repository', default=os.environ.get('GITHUB_REPOSITORY'),
                        help='owner/name (default: $GITHUB_REPOSITORY)')
    parser.add_argument('--commit', default=os.environ.get('GITHUB_SHA'),
                        help='full SHA to tag (default: $GITHUB_SHA)')
    parser.add_argument('--dry-run', action='store_true', help='list the missing tags only')
    args = parser.parse_args()
    if not args.repository or not re.fullmatch(r'[0-9a-f]{40}', args.commit or ''):
        parser.error('need --repository owner/name and --commit with a full SHA')
    missing = missing_tags(wanted_tags(ROOT), existing_tags(args.repository))
    if not missing:
        print('Every skill version is tagged already.')
    for tag in missing:
        if args.dry_run:
            print(f'would create {tag} at {args.commit}')
        elif create_tag(args.repository, tag, args.commit):
            print(f'created {tag} at {args.commit}')
        else:
            print(f'{tag} appeared meanwhile; left as it is')
    return 0


if __name__ == '__main__':
    sys.exit(main())
