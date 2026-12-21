---
name: make-scratch-script
description: Write a one-off bash script that runs entirely in a self-cleaning scratch directory, installing uv, Python and every package it needs there and removing it all when it ends, plus a paste-in command that clones the script's repository on the fly, runs it and deletes the clone. Use when a task must run once outside CI or on someone else's machine (uploading test data with their credentials, reproducing a bug against an old library version, a migration or benchmark), or when you need a throwaway environment that leaves nothing behind.
allowed-tools: Bash, Read, Write, Edit
user-invocable: true
---

# Make a self-cleaning scratch script

Write a script that someone (a maintainer, a colleague, or you) can run once on any machine with only `bash`, `git` and Python 3, which installs everything it needs into a scratch directory and removes that directory when it ends, however it ends.
It comes with a paste-in command that clones the script's repository into a temporary folder, runs the script, and deletes the clone, so the machine is left as it was.

The paste-in command is the deliverable.
The person copies one small block, once, and pastes it into a terminal: it clones, the script installs what it needs, runs, and everything is removed.
Never hand over anything that needs a step before or after that block: no files to download or save, no folder to `cd` into, no separate install, no second command.

The worked example is [dandi/dandi-cli#2028](https://github.com/dandi/dandi-cli/pull/2028) (`tools/nwb-zarr-test-data/`): it writes an NWB file with `hdmf-zarr < 0.14` under Python 3.11, validates and uploads it with the branch's own `dandi-cli` under Python 3.13, and asks the maintainer only for an API key.
[templates/run.sh](templates/run.sh) and [templates/README.md](templates/README.md) are the same skeleton with placeholders; the script runs as it stands as a harmless demonstration.

## When to use it

- A step needs credentials or access only a person has (uploading to an archive, publishing, a cloud account), so you hand them a command instead of doing it yourself.
- A step needs versions that conflict with the project's environment or with each other (an old writer and a new reader, two Python versions).
- You want to try something in a clean environment, for a reproduction or an experiment, without installing anything into the session's or the user's environment.

Do not use it for work that belongs in CI or in the project's test suite: there, add a job or a test instead.

## Layout

Two layers, each cleaning up after itself:

1. **The paste-in command** (in the README) clones the repository into a `mktemp -d` folder, runs the script, and removes the folder whatever the script's outcome.
2. **The script** (`run.sh`) makes its own `mktemp -d` sandbox, puts uv, Python, the virtual environments, every cache, and its working files in it, and removes it from an `EXIT` trap.

Keep the files together in the repository the task is about, in `tools/<task-name>/`: `run.sh`, a helper such as `run.py` when the task needs more than a few lines of Python, and `README.md`.
If the project already has a folder for such scripts (`tools/`, `scripts/`, `maint/`), use it.

## Steps

### 1. Pin down the task

Write down, before any code:

- what the script produces or changes, and where (the default target);
- a safe target to try it on first (a sandbox instance, a test project, a dry-run flag), and the settings that switch to it;
- the credentials it needs, and how the tool it uses asks for them (an environment variable such as `DANDI_API_KEY`, or a prompt);
- each separate environment it needs: Python version and requirements, and whether one of them is the project itself, installed from the clone;
- what is left to a person afterwards (publishing a version, merging, announcing).

If the task touches something shared or permanent (an archive, a release, a production database), the script runs only when a person runs it: you write it and hand it over.
Run it yourself only against the safe target, and only when the user asked for that.

### 2. Write `run.sh`

Start from [templates/run.sh](templates/run.sh) and keep these parts:

- **Strict mode**: `set -euo pipefail`, so a failed step stops the run instead of uploading half a result.
- **One sandbox**: `sandbox="$(mktemp -d -t <task-name>-XXXXXX)"`, never a fixed path, so two runs never collide and nothing is left in the user's home.
- **Cleanup that always runs**: a `cleanup` function that first runs `chmod -R u+w "$sandbox"` (uv's cache and Go's module cache hold read-only files that `rm -rf` cannot remove otherwise) and then `rm -rf "$sandbox"`, registered with `trap cleanup EXIT`, plus `trap 'exit 130' INT TERM`, so that Ctrl-C and `kill` also go through the `EXIT` trap.
- **Tools installed into the sandbox, not the machine**: uv from PyPI at a pinned version, into a bootstrap environment made with the machine's `python3 -m venv`, as the template does, which neither touches `~/.local/bin` nor edits shell profiles nor runs a downloaded installer.
  Take the newest uv release when you write the script (`pip index versions uv`).
  The worked example piped astral's installer script into `sh` instead, and a pinned release archive from GitHub checked against its `.sha256` file avoids needing Python at all (Debian and Ubuntu leave out `venv` unless `python3-venv` is installed); security scanners, including this repository's, report both as a remote fetch followed by execution, so prefer them only where Python cannot be assumed.
  Set `UV_PYTHON_INSTALL_DIR="$sandbox/python"` so that a Python uv has to download goes there, `UV_CACHE_DIR` and `PIP_CACHE_DIR` into the sandbox too, and `UV_NO_CONFIG=1` so the user's own `uv.toml` does not change what gets installed.
  Other tools get the same treatment: point their cache and data variables (`npm_config_cache`, `GOPATH`, `GOMODCACHE`, `CARGO_HOME`, `XDG_CACHE_HOME`) into the sandbox.
  Do not move `HOME` or `XDG_CONFIG_HOME`: the credentials the user set up live there.
- **One virtual environment per set of requirements that conflict**: `"$uv" venv --python 3.11 "$sandbox/writer"` and `"$uv" venv --python 3.13 "$sandbox/uploader"`, each installed with `"$uv" pip install --python "$sandbox/<env>/bin/python" ...`, and each program run with its own environment's `python`.
  Pin the requirement that matters as a range (`"hdmf-zarr >= 0.13, < 0.14"`), and say in a comment why.
- **The project from the clone**: install it with `"${repository}[<extra>]"`, where `repository` is computed from the script's own location (`$(cd "$here/../.." && pwd)`), so the run uses the code of the branch it was cloned from.
  If the project takes its version from Git (setuptools-scm, hatch-vcs, versioneer), check the installed version before going on: a shallow clone gives `0+unknown` or similar, which some services refuse.
- **Work in the sandbox**: `cd "$sandbox"` before the task, so any file a tool writes to the current directory goes away with it.
- **Settings as environment variables with defaults**: `dandiset="${DANDISET:-000027}"`, documented in the header comment, with the safe target among the examples.
- **Checks before the irreversible step**: validate what was produced, stop with a message on `stderr` and a non-zero exit when something is wrong, and say which findings are expected and ignored and why.
- **Leave existing remote state alone**: prefer the tool's options that skip what is already there (`--existing skip`) over ones that overwrite, so running the script twice is harmless.
- **A last line that says what is left to do**, with its link.

The header comment says what the script does, that it needs only `bash`, `git` and Python 3, which environments it installs and why each, each setting with its default, the credentials it asks for, and that `README.md` beside it says how to run it.
Follow `shell-practices` for the rest (quoting, `mktemp` and `trap`, `shellcheck`): `../shell-practices/SKILL.md`, or, where that path does not exist, load the `shell-practices` skill with the `Skill` tool.

Keep Python that is more than a short filter in its own file (`run.py`) beside the script, run as `"$sandbox/<env>/bin/python" "$here/run.py" ...`; a short one can stay in a quoted heredoc (`python - "$arg" << 'PYTHON'`), so the shell expands nothing in it.

### 3. Write `README.md`

Start from [templates/README.md](templates/README.md).
It says in a few sentences why the task runs outside CI, then gives the paste-in command:

```bash
{
  scratch="$(mktemp -d)" &&
  git clone --quiet --filter=blob:none --branch <branch> https://github.com/<owner>/<repo> "$scratch" &&
  bash "$scratch/tools/<task-name>/run.sh"
  rm -rf "$scratch"
}
```

- The braces make the terminal take the block as one command, so it can be pasted whole.
- `&&` joins the clone and the run, but not the `rm -rf`, which runs whether the script succeeded or not.
- `--filter=blob:none` downloads the history without old file contents: small, and still enough for a version taken from Git, which `--depth 1` breaks.
- `--branch` names the branch that holds the script, so a maintainer can run it from a pull request before it merges; drop it once the script is on the default branch.
  To pin exactly what runs, add `&& git -C "$scratch" checkout --quiet <commit>` after the clone.

After the command, the README says what is left to do by hand, with its link, and how to try the script on the safe target first (`TARGET=<safe> bash ...`).

A setting the person must choose (a target, an upload switch) goes in the block as an environment variable before `bash` (`UPLOAD=1 bash "$scratch/..."`), so the block stays the whole command; give one block per mode when there are two, such as a dry run and the real run.

### 4. Check that it cleans up

Before handing it over:

1. Run `shellcheck run.sh` and fix what it reports.
2. Push the branch and run the exact paste-in block against the safe target, as the person will paste it, not `bash run.sh` from a checkout.
   When the task needs credentials you do not have, run it up to the step that needs them, or with that step replaced by an `echo`, and say so.
   Whatever you cannot run, still check every option of every command it calls against that tool's `--help` at the pinned version: an option misspelled in a step nobody ran fails only on the person's machine, after the rest has already run.
3. Check that nothing is left: no `/tmp/<task-name>-*` or clone folder, and no change in `~/.cache/uv`, `~/.local/share/uv` or `~/.local/bin` (compare listings taken before and after).
4. Do the same after a failure (`exit 1` put after the installs) and after Ctrl-C (`timeout -s INT 20 bash run.sh`).
   Remove those test edits afterwards.

Report which of these ran, and which could not (for example, the upload itself, for lack of credentials).

### 5. Hand it over

Commit the folder on a branch named after the task and open a pull request as the project does: its pull request template, its contribution guide, and its commit style.
Every commit made in the run carries an AI-attribution trailer naming the agent tool and its model, in the project's own format if it has one, otherwise `Co-Authored-By: Claude Code <VERSION> / Claude <MODEL> <noreply@anthropic.com>` with the version from `claude --version`.
The pull request body starts with the ask (who should run it, with what at hand) and gives the paste-in block itself, not only a link to the README.
Your reply to the person does the same: the block, ready to copy, comes first.

The script always lives in a Git repository the block can clone, even when the task is a one-off that will never merge.
When it does not belong in the project's default branch, push it to a branch that stays unmerged (in the project's repository, or one the person controls) and name that branch in the block with `--branch`.
A secret gist is a Git repository too (`git clone https://gist.github.com/<id>.git`) and holds a flat folder: use it when no repository fits, with paths in the block adjusted to match.
Do not fall back to files in a shared folder, an attachment, or a `curl` of a single file: each makes the person do a step outside the block.

## Running a scratch experiment yourself

The same pattern makes a throwaway environment for your own checks, such as reproducing a bug against an old release, without installing anything into the session's environment: write `run.sh` in a folder outside the repository (`mktemp -d` too), keep the sandbox, cache variables and `EXIT` trap, run it, and keep only what it prints.
Copy anything worth keeping out of the sandbox before the script ends, since the trap removes it.
