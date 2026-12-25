#!/usr/bin/env bash
# Run only with disposable, pre-provisioned storage and locally available images.
set -euo pipefail
engine=${ENGINE:-docker}
previous=$1
candidate=$2
old_version=$3
new_version=$4
data=$5
[[ -d $data && $old_version != "$new_version" ]]
# A unique local alias models a registry tag moving between two releases.
alias_image="localhost/odobot-probe-${GITHUB_RUN_ID:-local}-$$:latest"
trap '"$engine" image rm "$alias_image" >/dev/null || true' EXIT
options=(--rm --pull=never --network none --read-only --cap-drop ALL
  --security-opt no-new-privileges --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m)
check() {
  local ref=$1 expected=$2 stage=$3 actual
  actual=$("$engine" run "${options[@]}" "$ref" python -c 'from bot.release import installed_tag; print(installed_tag())')
  [[ $actual == "$expected" ]] || { echo "Expected $expected, found $actual" >&2; exit 1; }
  echo "Testing $stage on $actual"
  "$engine" run -i "${options[@]}" -v "$data:/data" "$ref" python - "$stage" --app-db \
    < .github/scripts/rollback_probe.py
}
"$engine" tag "$previous" "$alias_image"
"$engine" run "${options[@]}" -v "$data:/data:ro" "$alias_image" python -c 'import os; assert not os.listdir("/data")'
check "$alias_image" "$old_version" previous
"$engine" tag "$candidate" "$alias_image"
check "$alias_image" "$new_version" upgrade
# Reverting to the unchanged alias would still run the candidate.
check "$previous" "$old_version" rollback
check "$alias_image" "$new_version" restore
