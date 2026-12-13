# Why the upload has a workflow of its own

The two build workflows capture and build with no token; `chromatic-publish.yml` uploads what they built, on `workflow_run`, from the default branch, which holds the two project tokens.
[dandi/usage-page](https://github.com/dandi/usage-page) settled on this form, for two reasons that hold for every repository:

- **Pull requests from forks.** A fork's commits are pushed to the fork, so an `on: push` run happens there, without this repository's secrets, and GitHub withholds secrets from the runs it starts here for a fork's pull request as well.
  A workflow that uploads with the token itself cannot snapshot such a pull request at all.
  Building without the token works in either place, and `workflow_run` always runs the publish workflow as it is on the default branch, with the secrets.
- **Merges.** The default branch's build after a merge holds changes that were already reviewed on their pull request.
  Uploaded from one place, it can be accepted as the new baseline on its own (`--auto-accept-changes`); uploaded from each build workflow, every merge leaves a build waiting for review in Chromatic, and a notification about it.

## What the publish workflow must keep

It holds the tokens while handling a commit that may come from a fork, so these are the properties to keep when editing it, each already in the template:

- `persist-credentials: false` on the checkout of the default branch, so the job's token is not left in that checkout's `.git/config`.
- Nothing from the built commit executes: the Chromatic CLI is installed in the default-branch checkout with `npm ci --ignore-scripts`, and the Storybook comes from the artifact.
- The built commit is fetched by hash into a separate directory and never checked out: `git update-ref --no-deref HEAD` points `HEAD` at it, and for a fork's commit a stub `package.json` is the only file on disk.
  The CLI runs inside that directory (it needs the commit's git history, not its files) through the default branch's `node_modules/.bin/chromatic`.
- A fork's commit never gets TurboSnap (below): the job reads none of its files and trusts nothing it built beyond the Storybook it snapshots.
  Run inside a checkout, it loads the Storybook config the commit's `build-storybook` script names and starts the package manager it detects there, which honours repository-local configuration: chromatic 18.9.4 ran a script a `.yarnrc` named, with the token in its environment, before it had even authenticated.
- `--config-file` points the CLI at an explicit empty file written outside that directory (`$RUNNER_TEMP`), so it looks for no `chromatic.config.json` there.
- Each token sits behind its own condition (`name == 'Chromatic (Playwright)' && secrets.PLAYWRIGHT || name != 'Chromatic (Playwright)' && secrets.STORYBOOK || ''`), so a missing secret stays empty and the CLI stops; a plain `cond && secrets.A || secrets.B` would fall through to the Storybook token when the Playwright one is missing, and upload the Playwright archive into that project's baseline.
  The secrets are referenced by static names: a computed `secrets[...]` name makes GitHub send every repository and organization secret to the runner, which CodeQL reports as excessive secrets exposure.
- The head SHA, branch and repository from the triggering run reach the shell only through `env:`, never inline in `run:`.
- `--auto-accept-changes` is added only when `workflow_run.event == 'push'` (no pull request, from a fork or not), `workflow_run.head_branch` is the default branch (`github.event.repository.default_branch` rather than a literal `main`, so no other branch becomes the baseline), and `workflow_run.head_repository.full_name == github.repository` as a second guard.
- `--exit-zero-on-changes`: changes are reviewed in Chromatic, from its status check, not by failing this run.

## What the three files rely on

- The `workflows:` list in `chromatic-publish.yml` names the two build workflows by their `name:` values, exactly; renaming one without the other silently stops its uploads.
- Both build workflows upload an artifact named `chromatic-build`, which the publish workflow downloads from the triggering run.
- A build workflow skips `pull_request` for a branch of this repository, which its `push` already built, so each commit is built once.
- The job names stay `Run Chromatic (Storybook)` and `Run Chromatic (Playwright)` where branch protection requires them; the upload's result reaches the commit as Chromatic's own status checks, once per project.
- The publish workflow first runs once it is on the default branch: on the pull request that adds it, only the two build workflows run, and the first upload comes from the merge.
- The Chromatic CLI is the `chromatic` devDependency, so its version moves with the lockfile (Dependabot's npm updates), not with an action tag.
- The Storybook build writes `preview-stats.json` (`--stats-json`), which TurboSnap needs; the Playwright project has no TurboSnap and snapshots every test on every push.

## TurboSnap, for this repository's own commits

For the Storybook project, when the built commit is on one of this repository's own branches, the publish job passes `--only-changed`: a story is snapshotted again only when a file it imports changed since the baseline, and every other story keeps its baseline, which saves snapshots against the account's quota.
A fork's commit is snapshotted in full, as before.

TurboSnap needs two things from the commit that the rest of the job avoids: it trusts the artifact's stats file to say which stories a change reaches, and it reads the commit's dependency lists, in the job that holds the tokens.
Neither gives anything away for a commit of this repository's own.
Whoever can push one already has the tokens, since GitHub gives this repository's secrets to every workflow its pushes start, and they already decide what the Storybook artifact shows, so its stats file can hide nothing the Storybook could not.
Dependabot's branches are the exception to the first (its runs get only Dependabot secrets), but its commits move versions in those same two files, read below as data.
A fork has neither, hence the condition, on `head_repository` like `AUTO_ACCEPT`'s last guard.

Even then nothing from the commit runs, and only two files of it reach the disk:

- **The index, skip-worktree.** TurboSnap lists the changed files with `git diff <baseline>`, which compares the baseline with the working tree; with no index every file of the commit counts as deleted, and every story is retaken.
  `git read-tree HEAD` and `git update-index --skip-worktree` for every entry make git treat the commit's files as present without writing them, as in a sparse checkout.
- **`package-lock.json` and a cut-down `package.json`.** TurboSnap compares the dependencies at `HEAD` with the baseline's from these two files (it reads the baseline's through git, `HEAD`'s from disk), so a lockfile-only update still retakes the stories that use the package.
  The manifest keeps only its name, version and dependency fields: the CLI detects the package manager from it, `packageManager` included, and runs that binary for its version.

The flags name the app's own paths, so they move with it:

- `--storybook-config-dir` is the directory `preview.ts` is in.
  A change to `preview.ts`, or to anything it imports, such as the app's stylesheet, reaches every story; TurboSnap sees that only when it knows the directory, and otherwise traces a stylesheet change to no story at all and retakes none.
- `--externals` lists every file the stories depend on without importing it, so that a change to one retakes every story: each `staticDirs` mount in `main.ts` (`src/assets/**`, and any page-local mount from `several-pages.md`) and the Vite config the Storybook build loads.
  A story that comes to read another such file (a fetch at runtime, a build-time define read from a file) adds it here.
