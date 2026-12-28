#!/bin/zsh
set -eu
cd "${0:A:h}"
export PYTHONDONTWRITEBYTECODE=1
if [[ "$(uname -s)" != Darwin ]] || ! xcrun --find swiftc >/dev/null 2>&1; then
    echo "Requires macOS and Apple Command Line Tools. Run xcode-select --install first." >&2
    exit 1
fi
if [[ " $* " == *' --uninstall '* || " $* " == *' --help '* ]]; then
    exec /usr/bin/python3 -B src/install.py "$@"
fi
venv="$(mktemp -d "${TMPDIR:-/tmp}/workbook-python.XXXXXXXX")"
trap 'rm -rf -- "$venv"' EXIT
/usr/bin/python3 -m venv "$venv"
"$venv/bin/python" -m pip --disable-pip-version-check install --only-binary=:all: -r requirements.txt
"$venv/bin/python" -B src/install.py "$@"
