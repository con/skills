# <What running it achieves, e.g. Upload the test data the tests read>

<Why it has to run outside CI or this repository's usual tooling, in one or two sentences.> `run.sh` <does what>, with everything it installs in a scratch directory that it removes when it ends.
Paste this into a bash terminal, with <the credential or access it needs> at hand.

```bash
{
  scratch="$(mktemp -d)" &&
  git clone --quiet --filter=blob:none --branch <branch> <repository URL> "$scratch" &&
  bash "$scratch/<path>/run.sh"
  rm -rf "$scratch"
}
```

Then <the step left to a person, with its link>.

To try it on <the safe target> first, put `TARGET=<safe target>` before `bash`.
