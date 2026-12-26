#!/usr/bin/env bash
# <One or two sentences: what this script does, and for whom or what.>
#
# Needs only bash, git and Python 3. uv, Python and all they install go into a scratch directory,
# which is removed when this script ends, however it ends:
# - Python <X.Y> with <requirement>, which <why this one>;
# - Python <X.Y> with the <project> this script is part of, which <does what>.
#
# <Each setting it reads, its default, and the safe target to try it on first,> e.g.
#   TARGET=sandbox bash run.sh
# <Which credentials it asks for, and that it never stores them.> README.md beside it says how
# to clone, run and clean up.
#
# As it stands, the template runs a harmless demonstration: it installs uv and Python into the
# scratch directory and prints where they are. Replace the part marked "The task".

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# The clone this script came from, e.g. to install its project from: adjust the depth.
repository="$(cd "$here/../.." && pwd)"
target="${TARGET:-sandbox}"
sandbox="$(mktemp -d -t scratch-script-XXXXXX)"
cleanup() {
    # uv, Go and others leave parts of their caches read-only.
    chmod -R u+w "$sandbox" 2> /dev/null || true
    rm -rf "$sandbox"
}
trap cleanup EXIT
trap 'exit 130' INT TERM

# Everything the tools would otherwise cache or install under $HOME goes into the sandbox.
export UV_CACHE_DIR="$sandbox/uv-cache"
export UV_PYTHON_INSTALL_DIR="$sandbox/python"
export UV_NO_CONFIG=1
export PIP_CACHE_DIR="$sandbox/pip-cache"

echo "Installing uv and Python into $sandbox"
# uv from PyPI, at a pinned version, into a bootstrap environment of the sandbox.
if ! python3 -m venv "$sandbox/bootstrap" > /dev/null; then
    echo "This needs Python 3 with its venv module (on Debian and Ubuntu: apt install python3-venv)" >&2
    exit 1
fi
"$sandbox/bootstrap/bin/python" -m pip install --quiet --disable-pip-version-check "uv==0.14.0"
uv="$sandbox/bootstrap/bin/uv"
"$uv" venv --quiet --python 3.12 "$sandbox/env"
# "$uv" pip install --quiet --python "$sandbox/env/bin/python" "<requirement>" "${repository}[<extra>]"
export PATH="$sandbox/env/bin:$PATH"

cd "$sandbox"

# --- The task -----------------------------------------------------------------------------------
echo "Running against $target from $repository"
python - "$target" << 'PYTHON'
import sys

print(f"Python {sys.version.split()[0]} at {sys.executable}, target {sys.argv[1]}")
PYTHON
# -------------------------------------------------------------------------------------------------

echo "Done. <The step left to a person, if any, and where to take it.>"
