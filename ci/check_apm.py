#!/usr/bin/env python3
"""Check con/skills packaging and metadata-only restoration using real APM.

Every skill is its own APM package (``skills/<name>/apm.yml``), so consumers
depend on ``skills/<name>`` as a subdirectory of this repository and their
lock records that skill's own version.  This check installs each skill that
way into a disposable consumer, verifies the deployed files (a skill's
``path: ../<sibling>`` dependencies included) and the versions in the lock,
restores a fresh consumer from the manifest and lock with
``apm install --frozen``, audits it, and confirms the audit catches tampering.
It also asks APM's own tag resolver whether a consumer's ``ref: <version>``
for each skill selects the tag ``ci/tag_skills.py`` creates for that version.
The repository root is not a package: nobody installs con/skills as a whole.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import yaml

from skill_common import find_skill_dirs, version_tag

ROOT = Path(__file__).resolve().parent.parent


def run(*args: str, cwd: Path) -> None:
    subprocess.run(args, cwd=cwd, check=True)


def snapshot(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes()
            for p in root.rglob('*') if p.is_file()}


def skill_version(skill_dir: Path) -> str:
    return yaml.safe_load((skill_dir / 'apm.yml').read_text())['version']


def sibling_dependencies(skill_dir: Path) -> list[str]:
    """Names of the sibling skills this skill's ``apm.yml`` depends on (``path: ../<name>``)."""
    manifest = yaml.safe_load((skill_dir / 'apm.yml').read_text())
    entries = (manifest.get('dependencies') or {}).get('apm') or []
    return [Path(entry['path']).name for entry in entries]


def with_dependencies(selection: list[str]) -> list[str]:
    """The selected skills plus every skill they depend on, directly or not."""
    found: set[str] = set()
    pending = list(selection)
    while pending:
        name = pending.pop()
        if name not in found:
            found.add(name)
            pending.extend(sibling_dependencies(ROOT / 'skills' / name))
    return sorted(found)


def dependency_order(selection: list[str]) -> list[str]:
    """``selection`` with every skill before the skills it depends on, else in reverse name order.

    apm-cli 0.31 records a local package as resolved by the first other
    listed skill that depends on it, and its audit fails (``ambiguous
    resolved_by parent``) when that skill is itself reachable both directly
    and through another skill. Listing dependents first makes that parent
    a skill nothing else depends on, which the consumer reaches one way.
    """
    ordered: list[str] = []
    def visit(name: str) -> None:
        if name in ordered:
            return
        for dependency in sorted(sibling_dependencies(ROOT / 'skills' / name)):
            if dependency in selection:
                visit(dependency)
        ordered.append(name)
    for name in sorted(selection):
        visit(name)
    return ordered[::-1]


def lock_entries(lock: object) -> list[dict]:
    dependencies = lock.get('dependencies') if isinstance(lock, dict) else None
    if not isinstance(dependencies, list):
        raise RuntimeError('lock has no dependency list')
    return [dep for dep in dependencies if isinstance(dep, dict)]


def check_pin(lock: object, source: str, versions: dict[str, str]) -> None:
    """Each skill is locked as its own subdirectory package at the requested commit.

    ``versions`` maps skill name to the version its ``apm.yml`` declares.
    """
    repository, commit = source.split('#')
    entries = lock_entries(lock)
    for name, version in versions.items():
        if not any(
            dep.get('resolved_commit') == commit
            and dep.get('repo_url') == repository.lower()
            and dep.get('host', 'github.com') == 'github.com'
            and dep.get('virtual_path') == f'skills/{name}'
            and dep.get('version') == version
            for dep in entries
        ):
            raise RuntimeError(f'lock does not pin skills/{name} {version} at the requested '
                               'repository and commit')


def check_local_versions(lock: object, versions: dict[str, str]) -> None:
    """Local-path packages are locked under their own name and version."""
    locked = {dep.get('name'): dep.get('version') for dep in lock_entries(lock)}
    for name, version in versions.items():
        if locked.get(name) != version:
            raise RuntimeError(f'lock records {name} as {locked.get(name)!r}, apm.yml says {version!r}')


def check_deployed(consumer: Path, package: Path, selection: list[str]) -> dict[str, bytes]:
    installed = snapshot(consumer / '.agents/skills')
    actual_names = {p.parts[0] for p in map(Path, installed)}
    if actual_names != set(selection):
        raise RuntimeError(f'unexpected deployed skills: {actual_names}')
    expected = {relative: content for relative, content in snapshot(package / 'skills').items()
                if Path(relative).parts[0] in selection}
    if installed.keys() != expected.keys():
        raise RuntimeError('deployed resource paths differ from package')
    for relative, content in expected.items():
        # APM rewrites Markdown links; other bundled resources must be exact.
        if not relative.endswith('.md') and installed[relative] != content:
            raise RuntimeError(f'changed deployed resource: {relative}')
    return installed


def check_version_tags(versions: dict[str, str]) -> None:
    """APM resolves ``ref: <version>`` for each skill to that skill's own tag.

    A consumer writes ``{git: con/skills, path: skills/<name>, ref: <version>}``.
    This runs the installed APM's parsing of that entry, its choice of the
    name it looks for in tags, and its tag matching, against the tags
    ``ci/tag_skills.py`` would have created plus the old repository-wide one.
    No network: the tag list is handed to the resolver directly.  It uses APM
    internals, so an APM upgrade that moves them fails here, which is the
    moment to re-check the tag format.
    """
    from apm_cli.deps.git_semver_resolver import GitSemverResolver
    from apm_cli.install.helpers import ref_reuse
    from apm_cli.marketplace.ref_resolver import RemoteRef
    from apm_cli.models.dependency.reference import DependencyReference

    package_name = ref_reuse._git_semver_package_name
    tags = [version_tag(name, version) for name, version in versions.items()]
    tags.append('0.20261015.0')

    class Tags:
        def list_remote_refs(self, *_args: object, **_kwargs: object) -> list:
            return [RemoteRef(name=f'refs/tags/{tag}', sha=f'{index:040x}')
                    for index, tag in enumerate(tags)]

    resolver = GitSemverResolver(Tags())
    for name, version in versions.items():
        dependency = DependencyReference.parse_from_dict(
            {'git': 'con/skills', 'path': f'skills/{name}', 'ref': version})
        if not ref_reuse.is_git_semver_resolution_eligible(dependency):
            raise RuntimeError(f'APM does not resolve ref {version!r} of {name} from tags')
        resolved = resolver.resolve(owner_repo='con/skills', constraint=version,
                                    package_name=package_name(dependency))
        if resolved.resolved_tag != version_tag(name, version):
            raise RuntimeError(f'APM resolves {name} {version} to tag {resolved.resolved_tag!r}, '
                               f'not {version_tag(name, version)!r}')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--source', help='Published owner/repository#full-SHA')
    args = parser.parse_args()
    if args.source and not re.fullmatch(r'[\w.-]+/[\w.-]+#[0-9a-f]{40}', args.source):
        parser.error('--source must name owner/repository and a full commit SHA')
    skill_dirs = find_skill_dirs(ROOT)
    if not skill_dirs:
        raise RuntimeError('empty skill collection')
    names = [p.name for p in skill_dirs]
    # Local CI checks the complete collection; Git CI checks selective
    # deployment, including one skill whose dependencies must come along.
    if args.source:
        with_deps = next(p.name for p in skill_dirs if sibling_dependencies(p))
        selection = sorted({*names[:2], with_deps})
    else:
        selection = names
    deployed = with_dependencies(selection)
    versions = {p.name: skill_version(p) for p in skill_dirs if p.name in deployed}
    if not args.source:
        check_version_tags(versions)
    with tempfile.TemporaryDirectory(prefix='con-skills-apm-') as directory:
        base = Path(directory)
        package = base / 'package'
        package.mkdir()
        for name in names:
            shutil.copytree(ROOT / 'skills' / name, package / 'skills' / name,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))

        consumer = base / 'consumer'
        consumer.mkdir()
        run('git', 'init', '--quiet', cwd=consumer)
        # --no-policy is only for these disposable fixtures, which have no
        # organization policy or credentials.
        if args.source:
            # Exercise the same public CLI route documented for consumers.
            repository, commit = args.source.split('#')
            # One call: separate calls leave `target: legacy` deployments in
            # the lock, which a later frozen restore rewrites.
            run('apm', 'install', *[f'{repository}/skills/{name}#{commit}' for name in selection],
                '--target', 'agent-skills', '--no-policy', cwd=consumer)
        else:
            (consumer / 'apm.yml').write_text(yaml.safe_dump({
                'name': 'con-skills-consumer', 'version': '0.0.0',
                'targets': ['agent-skills'],
                'dependencies': {'apm': [{'path': f'../package/skills/{name}'}
                                         for name in dependency_order(selection)]},
            }))
            run('apm', 'install', '--no-policy', cwd=consumer)
        ignore = consumer / '.gitignore'
        existing = ignore.read_text() if ignore.exists() else ''
        ignore.write_text(existing.rstrip('\n') + '\n/apm_modules/\n' + ''.join(
            f'/.agents/skills/{name}/\n' for name in deployed))
        metadata = {name: (consumer / name).read_bytes()
                    for name in ('apm.yml', 'apm.lock.yaml', '.gitignore')}
        installed = check_deployed(consumer, package, deployed)
        lock = yaml.safe_load(metadata['apm.lock.yaml'])
        if args.source:
            check_pin(lock, args.source, versions)
        else:
            check_local_versions(lock, versions)

        fresh = base / 'fresh'
        fresh.mkdir()
        for name, content in metadata.items():
            (fresh / name).write_bytes(content)
        run('git', 'init', '--quiet', cwd=fresh)
        run('git', 'add', '.', cwd=fresh)
        run('apm', 'install', '--frozen', '--no-policy', cwd=fresh)
        run('apm', 'audit', '--ci', '--no-policy', cwd=fresh)
        if snapshot(fresh / '.agents/skills') != installed:
            raise RuntimeError('frozen restore changed deployed content')
        run('git', 'diff', '--exit-code', cwd=fresh)
        untracked = subprocess.check_output(
            ['git', 'ls-files', '--others', '--exclude-standard'], cwd=fresh, text=True)
        if untracked.strip():
            raise RuntimeError(f'unexpected untracked files: {untracked}')
        tampered = fresh / '.agents/skills' / selection[0] / 'SKILL.md'
        tampered.write_text(tampered.read_text() + '\nUnexpected modification.\n')
        audit = subprocess.run(['apm', 'audit', '--ci', '--no-policy'], cwd=fresh)
        if audit.returncode == 0:
            raise RuntimeError('audit accepted tampered skill content')
    print('Per-skill packages, versions in the lock, version tag names, and metadata-only '
          'restoration verified.')


if __name__ == '__main__':
    main()
