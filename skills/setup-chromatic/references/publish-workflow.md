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
  Run inside a checkout, it loads the Storybook config the commit's `build-storybook` script names and starts the package manager it detects there, which honours repository-local configuration: chromatic 18.9.4 ran a script a `.yarnrc` named, with the token in its environment, before it had even authenticated.
- A fork's commit never gets TurboSnap (below): the job reads none of its files and uses nothing it built beyond the Storybook it snapshots (a stats file is parsed as JSON and discarded).
- `CHROMATIC_TURBOSNAP_DISABLE_HASHES: "true"` for every upload: whenever the artifact holds a stats file, the CLI otherwise hashes the files that file names, which for a fork's artifact are paths the fork chose (absolute and `../` names included).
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
The condition is the job-level `TURBOSNAP`, on `head_repository` like `AUTO_ACCEPT`'s last guard.

TurboSnap needs more of the commit than the rest of the job does: it trusts the artifact's stats file to say which stories a change reaches, and it reads the commit's dependency lists, in the job that holds the tokens.
The first defence is that the commit is still only read as data: nothing of it runs, and the CLI reads no file that could make it run something.
The second is that an own commit gains little from more: a person who can push one can usually add a workflow that reads the tokens, and already decides what the Storybook artifact shows, so its stats file can hide nothing the Storybook could not.
That does not hold for every pusher (Dependabot's runs get only Dependabot secrets, and a GitHub App or token with `contents: write` but no `workflows` permission cannot add a workflow), which is why the first defence carries the weight.
A fork has neither, hence the condition.

For an own commit, `Fetch the built commit` (under `set -o pipefail`, so a missing file fails the step instead of leaving an empty one) writes no more than this:

- **The index, skip-worktree.** TurboSnap lists the changed files with `git diff <baseline>`, which compares the baseline with the working tree; with no index every file of the commit counts as deleted, and every story is retaken.
  `git read-tree HEAD` and `git update-index --skip-worktree` for every entry make git treat the commit's files as present without writing them, as in a sparse checkout.
  Native `git sparse-checkout` is no shorter: it clears skip-worktree on the rewritten `package.json`, which then counts as changed on every build.
- **`package-lock.json` and `package.json` without `packageManager`.** TurboSnap compares the dependencies at `HEAD` with the baseline's from these two files (the baseline's through git, `HEAD`'s from disk), so a lockfile-only update still retakes the stories that import the package.
  A bump of Storybook's own packages traces to Storybook's runtime files, which are no stories, so it retakes none (whether Chromatic's server forces a full build on a Storybook version change is unverified).
  Only `packageManager` is deleted: the CLI picks the package manager it runs for its version from that field, while the lockfile parser also reads `overrides`, `resolutions` and `workspaces`, which must match the baseline's raw manifest.
- **Empty files where the stories are.** Before tracing, the CLI checks that at least one source module the stats file names exists on disk (`fs.access`, never a read), and stops with `TurboSnap disabled until base directory is set correctly` (exit 254) when none does.
  Each tracked `stories/*.stories.{ts,js}` gets an empty file; the names come from the index, not from the artifact's stats file.

Guards around it:

- **Manifest paths.** The CLI runs its git commands through a shell, and the only tracked paths it interpolates, unquoted, are manifests and lockfiles (`package.json`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`), HEAD's and a baseline's (`git show <commit>:<path>`).
  So a commit is snapshotted in full when any commit on any fetched branch holds such a file under a path outside `[A-Za-z0-9_@+./-]`; a baseline need not be an ancestor, so a stale branch with one costs full builds until it is deleted.
  It is also snapshotted in full when HEAD tracks a nested `package.json`: that manifest is not on disk, so the CLI compares no dependencies at all and would retake nothing for a dependency change.
  The `shared-package.md` layout therefore gets no TurboSnap.
  Other unusual names (`logo (1).png`) do not reach a shell and cost nothing.
- **The stats file.** With `--only-changed` and no `preview-stats.json` the CLI fails rather than snapshotting everything, and the publish workflow runs from the default branch while the build runs from the branch, so a branch whose build predates `--stats-json` would fail to publish; the flags are passed only when the artifact holds one.
- **A TurboSnap run the CLI rejects (exit 254 or 255) is retried in full.** The publish workflow can only be exercised from the default branch, so a TurboSnap set-up failure costs snapshots, never the upload; any other failure (a broken story, the quota) is not retried, since it would repeat in full at twice the cost.

The flags name the app's own paths, so they move with it:

- `--storybook-config-dir` is the directory `preview.ts` is in.
  A change to `preview.ts`, or to anything it imports, such as the app's stylesheet, reaches every story; TurboSnap sees that only when it knows the directory (by path, so nothing of it needs to be on disk), and otherwise traces a stylesheet change to no story at all and retakes none.
- `--externals` lists every file the stories depend on without importing it, so that a change to one retakes every story: each `staticDirs` mount in `main.ts` (`src/assets/**`, and any page-local mount from `several-pages.md`), the pages' HTML, which the page stories import with `?raw` and which the CLI may trace to no story (`**/*.html`; measured with Storybook 11, while Storybook 10 traced it), and the Vite config the Storybook build loads together with what it imports (`configs/*.{ts,js,mjs}`, which covers `pages.ts`).
  A story that comes to read another such file (a fetch at runtime, a build-time define read from a file) adds it here.
  An untraced change is not snapshotted: the story keeps its old baseline, and the diff turns up in whichever later build retakes that story.

After `npm run build-storybook -- --stats-json`, `chromatic trace -s storybook-static/preview-stats.json -c configs/storybook <changed files>` (it ships with the CLI and needs no token) shows which stories a change reaches, or which Storybook config file disables TurboSnap, before a live run; it takes no `--externals` and refuses `package.json`.
