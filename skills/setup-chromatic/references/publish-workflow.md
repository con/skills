# How the builds reach Chromatic

The two build workflows capture and build with no token, and hand the build on as an artifact.
Who uploads it depends on whose commit it is:

- **This repository's own commits** upload from the build workflow's `publish` job, in the run that built them, with the project token.
- **A fork's pull request, or a branch Dependabot pushed,** uploads from `chromatic-publish.yml`, which runs on `workflow_run` from the default branch.

## Why this repository's own commits upload in the run that built them

- **The upload is a check on the commit.**
  GitHub reports a `workflow_run` run on the default branch's latest commit, not on the commit it handled, so a failed upload there shows on a pull request only through the status that workflow posts itself.
- **A change to the upload runs on its own branch.**
  `workflow_run` always runs the default branch's copy, so a change to an upload that runs that way first runs after it merges.
  A `publish` job runs as the branch has it, on the branch's own pushes.
- **TurboSnap traces files on disk.**
  The `publish` job checks the commit out, so TurboSnap finds the files `preview-stats.json` names; the sandboxed upload below keeps them off disk on purpose.
- **Merges.**
  The default branch's build after a merge holds changes that were already reviewed on their pull request, so its `publish` job accepts it as the new baseline (`--auto-accept-changes`); without that, every merge leaves a build waiting for review in Chromatic, and a notification about it.

## Why a fork's commits, and Dependabot's, upload from the default branch

- **Pull requests from forks.** A fork's commits are pushed to the fork, so an `on: push` run happens there, without this repository's secrets, and GitHub withholds secrets from the runs it starts here for a fork's pull request as well.
  Building without the token works in either place, and `workflow_run` runs the publish workflow from the default branch, with the secrets.
- **Dependabot.** Its branches are this repository's, but its `push` runs get only Dependabot secrets, so a `publish` job there would have no token.
  Its builds take the fork's path, which `workflow_run` runs with the repository's secrets.

## What the `publish` job holds the token for

It uploads a commit of this repository's own, and runs what that commit says, so it is trusted as far as whoever can push a branch here:

- The token is in the `publish` job alone.
  The build job, which runs `npm ci` with every install script and the whole build, never sees it.
- `npm ci --ignore-scripts`: no package's install script runs alongside the token.
- `persist-credentials: false` on its checkout, so the job's token is not left in `.git/config`.
- It runs the branch's own CLI (the `chromatic` devDependency at the version the branch's lockfile pins) and loads the branch's Storybook config.
  A pusher who can change those can reach the project tokens, which upload and accept builds in the two Chromatic projects.
  That includes a token or GitHub App with `contents: write` but no `workflows` permission, which can push a branch but not edit a workflow; a repository that hands out such tokens to anyone it would not give the Chromatic tokens to should keep its own commits on the sandboxed upload instead.
  Dependabot never reaches this job: its builds take the sandboxed upload.

## What the sandboxed upload must keep

`chromatic-publish.yml` holds the tokens while handling a commit that may come from a fork, so these are the properties to keep when editing it, each already in the template:

- It handles only a fork's commit (`workflow_run.head_repository.full_name != github.repository`) or Dependabot's (`workflow_run.actor.login == 'dependabot[bot]'`); every other commit was uploaded by its `publish` job.
- `persist-credentials: false` on the checkout of the default branch, so the job's token is not left in that checkout's `.git/config`.
- Nothing from the built commit executes: the Chromatic CLI is installed in the default-branch checkout with `npm ci --ignore-scripts`, and the Storybook comes from the artifact.
- The built commit is fetched by hash into a separate directory and never checked out: `git update-ref --no-deref HEAD` points `HEAD` at it, and a stub `package.json` is the only file on disk.
  The CLI runs inside that directory (it needs the commit's git history, not its files) through the default branch's `node_modules/.bin/chromatic`.
  Run inside a checkout, it loads the Storybook config the commit's `build-storybook` script names and starts the package manager it detects there, which honours repository-local configuration: chromatic 18.9.4 ran a script a `.yarnrc` named, with the token in its environment, before it had even authenticated.
- No TurboSnap: with none of the commit's files on disk it cannot trace a change, and every story is snapshotted.
- `CHROMATIC_TURBOSNAP_DISABLE_HASHES: "true"`: whenever the artifact holds a stats file, the CLI otherwise hashes the files that file names, which for a fork's artifact are paths the fork chose (absolute and `../` names included).
- `--config-file` points the CLI at an explicit empty file written outside that directory (`$RUNNER_TEMP`), so it looks for no `chromatic.config.json` there.
- Each token sits behind its own condition (`name == 'Chromatic (Playwright)' && secrets.PLAYWRIGHT || name != 'Chromatic (Playwright)' && secrets.STORYBOOK || ''`), so a missing secret stays empty and the CLI stops; a plain `cond && secrets.A || secrets.B` would fall through to the Storybook token when the Playwright one is missing, and upload the Playwright archive into that project's baseline.
  The secrets are referenced by static names: a computed `secrets[...]` name makes GitHub send every repository and organization secret to the runner, which CodeQL reports as excessive secrets exposure.
- The head SHA, branch and repository from the triggering run reach the shell only through `env:`, never inline in `run:`.
- No `--auto-accept-changes`: nothing uploaded here becomes the new baseline on its own.
  A push Dependabot itself makes to the default branch therefore waits for review in Chromatic; a person's merge of a Dependabot pull request is that person's push, which the `publish` job accepts.
- `--exit-zero-on-changes`: changes are reviewed in Chromatic, from its status check, not by failing this run.
- `statuses: write`, and nothing else written: it reports a `pending` status on the built commit when it starts and its result when it ends (`if: always()`), named `Publish to Chromatic (Storybook)` or `(Playwright)` like the `publish` jobs, so the pull request shows a failed upload too.

## What the three files rely on

- The `workflows:` list in `chromatic-publish.yml` names the two build workflows by their `name:` values, exactly; renaming one without the other silently stops a fork's uploads.
- Both build workflows hand their build on as `chromatic-build`, which the `publish` job downloads from its own run and `chromatic-publish.yml` from the triggering one; which of them uploads is decided by their `if:` conditions alone.
- A build workflow skips `pull_request` for a branch of this repository, which its `push` already built, so each commit is built once.
- To make a failed upload block a merge, require Chromatic's own status checks, which only a finished upload posts: `Storybook Publish: <project>` for the Storybook project and `Test suite publish: <project>` for the Playwright one (`UI Tests: <project>` as well makes every visual change wait for its review in Chromatic); pick them in the branch-protection check list, which offers each once it has been posted.
  Do not require the jobs' names, `Run Chromatic (…)` or `Publish to Chromatic (…)`: GitHub reports a job its `if:` skipped as a success, and every commit carries skipped copies of them (an own branch's `pull_request` run skips both jobs, and a fork's or Dependabot's build run skips its `publish` job), so a required name can be met by a skipped copy.
  The `Publish to Chromatic (…)` status `chromatic-publish.yml` posts is there to be seen, not required.
- `chromatic-publish.yml` first runs once it is on the default branch: on the pull request that adds it, only the two build workflows and their `publish` jobs run.
- The Chromatic CLI is the `chromatic` devDependency, so its version moves with the lockfile (Dependabot's npm updates), not with an action tag.
- The Storybook build writes `preview-stats.json` (`--stats-json`), which TurboSnap needs; the Playwright project has no TurboSnap (`--no-only-changed`) and snapshots every test on every push.

## TurboSnap, for this repository's own commits

The Storybook project's `publish` job passes `--only-changed`: a story is snapshotted again only when a file it imports changed since the baseline, and every other story keeps its baseline, which saves snapshots against the account's quota.
A fork's commit and Dependabot's are snapshotted in full, by the sandboxed upload; for a dependency update that is the safe default anyway.

It needs three things the `publish` job has: the whole history (`fetch-depth: 0`), from which it lists the files changed since the baseline; the files themselves on disk, which it checks the stats file's modules against before it traces anything (`TurboSnap disabled until base directory is set correctly`, exit 254, when none is found); and the build's `preview-stats.json`, from the same run.
A TurboSnap run the CLI rejects (exit 254 or 255) is retried in full, with a warning on the run: a TurboSnap set-up failure costs snapshots, never the upload.
Any other failure (a broken story, the quota) is not retried, since it would repeat in full at twice the cost.

From version 19 on, the CLI runs TurboSnap unless told not to.
An upload that is to take every snapshot therefore passes `--no-only-changed`, which earlier versions accept too: the retry, which would otherwise run TurboSnap again and leave stories out, and the Playwright project's upload.
The sandboxed upload needs no flag, since `CHROMATIC_TURBOSNAP_DISABLE_HASHES` turns TurboSnap off as well.

The flags name the app's own paths, so they move with it:

- `--storybook-config-dir` is the directory `preview.ts` is in.
  A change to `preview.ts`, or to anything it imports, such as the app's stylesheet, reaches every story; TurboSnap sees that only when it knows the directory, and otherwise traces a stylesheet change to no story at all and retakes none.
- `--externals` lists every file the stories depend on without importing it, so that a change to one retakes every story: each `staticDirs` mount in `main.ts` (`src/assets/**`, and any page-local mount from `several-pages.md`), the pages' HTML, which the page stories import with `?raw` and which the CLI may trace to no story (`**/*.html`; measured with Storybook 11, while Storybook 10 traced it), and the Vite config the Storybook build loads together with what it imports (`configs/*.{ts,js,mjs}`, which covers `pages.ts`).
  A story that comes to read another such file (a fetch at runtime, a build-time define read from a file) adds it here.
  An untraced change is not snapshotted: the story keeps its old baseline, and the diff turns up in whichever later build retakes that story.

After `npm run build-storybook -- --stats-json`, `chromatic trace -s storybook-static/preview-stats.json -c configs/storybook <changed files>` (it ships with the CLI and needs no token) shows which stories a change reaches, or which Storybook config file disables TurboSnap, before a live run; it takes no `--externals` and refuses `package.json`.
