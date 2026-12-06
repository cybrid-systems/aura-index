#!/bin/sh
# .github/scripts/ci_check.sh [<base-rev>]
# Runs cybrid-systems/aura tools/pkg/check_index.py over HEAD (with --base
# <base-rev> when given). Only config.json and the sparse package
# directories are staged; root files (README.md, LICENSE, ...) and dot
# directories are not index files.
# DRY_SIGN=1 (pull requests): aura- lines without sig are signed with a
# throwaway key that is added to the staged config.json only, so every other
# rule (schema, path, tag + tree hash, deps, artifacts) is still checked.
# The real signature is added by the publish workflow.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
CHECKER=${CHECKER:?set CHECKER to check_index.py}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
stage() {
  mkdir -p "$2"
  git archive "$1" | tar -x -C "$2"
  find "$2" -mindepth 1 -maxdepth 1 \( -type f ! -name config.json \) -exec rm -f {} +
  find "$2" -mindepth 1 -maxdepth 1 -name '.*' -exec rm -rf {} +
}
stage HEAD "$tmp/head"
if [ "${DRY_SIGN:-0}" = 1 ]; then
  python3 "$here/keygen.py" "$tmp/dry.key" > "$tmp/dry.pub"
  python3 - "$tmp/head/config.json" "$(cat "$tmp/dry.pub")" <<'PY'
import json, sys
p, pub = sys.argv[1], sys.argv[2]
d = json.load(open(p))
d["keys"] = list(d.get("keys", [])) + [pub]
json.dump(d, open(p, "w"))
PY
  files=$(find "$tmp/head" -mindepth 2 -type f ! -path "$tmp/head/schema/*")
  if [ -n "$files" ]; then
    # shellcheck disable=SC2086
    python3 "$here/sign_index.py" --key-file "$tmp/dry.key" $files | grep -v '^signing key'
  fi
fi
if [ $# -ge 1 ]; then
  stage "$1" "$tmp/base"
  # --base compares package lines only; the config under test is HEAD's
  # (an older config.json may predate the current client rules)
  cp "$tmp/head/config.json" "$tmp/base/config.json"
  python3 "$CHECKER" "$tmp/head" --base "$tmp/base"
else
  python3 "$CHECKER" "$tmp/head"
fi
