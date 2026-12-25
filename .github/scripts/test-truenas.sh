#!/usr/bin/env bash
# Run only on an ephemeral release runner with the scanned AMD64 manifest.
set -euo pipefail
bash .github/scripts/check-truenas.sh
work=$(mktemp -d)
compose=(docker compose --env-file /dev/null -p "nas-$GITHUB_RUN_ID" -f "$work/compose.yml")
volumes=()
cleanup() {
  "${compose[@]}" down || true
  for volume in "${volumes[@]}"; do docker volume rm "$volume" || true; done
  sudo rm -rf -- "$work"
}
trap cleanup EXIT
sed -e 's/REPLACE_WITH_USER_IDS/123456789/' \
    -e 's/REPLACE_WITH_BOT_TOKEN/test-token/' \
    -e 's/REPLACE_WITH_API_KEY/test-key/' \
    -e "s|/mnt/POOL/apps/odobot|$work/data|" \
    docker-compose.truenas.yml > "$work/compose.yml"
sudo install -d -o 10001 -g 10001 -m 0700 "$work/data"
image=$("${compose[@]}" config --images)
docker pull --platform linux/amd64 "$1"
docker tag "$1" "$image"
docker image inspect "$image" | jq -e '.[0].Config.Healthcheck.Test == ["CMD","python","-m","bot.health"]'
for mode in write read; do
  "${compose[@]}" run --rm --no-deps --pull never -T odobot python - "$mode" 10001 < .github/scripts/nas_probe.py
done

# Keep the old image offline and isolated from real credentials and datasets.
legacy=ghcr.io/alexalexandrow/lubelogger-telegram-bot@sha256:447def881680551d275d4f55396164e7b277c12e61723a99d9556613d95dcd56 # v1.1.14 AMD64
docker pull --platform linux/amd64 "$legacy"
round_trip() {
  local old=$1 first=$2 data=$3 stage ref
  for stage in "$first" upgrade rollback restore; do
    ref=$image
    if [[ $stage == "$first" || $stage == rollback ]]; then ref=$old; fi
    docker run --rm -i --network none --read-only --cap-drop ALL \
      --security-opt no-new-privileges --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m \
      -v "$data:/data" "$ref" python - "$stage" < .github/scripts/rollback_probe.py
  done
}
round_trip "$legacy" seed "$work/data"

# Resolve the previous release from this commit's history, even on a later retry.
# v1.14.0 failed before any platform was published.
previous=$(git describe --tags --abbrev=0 --first-parent --exclude v1.14.0 --match 'v[0-9]*' HEAD^)
revision=$(git rev-parse "$previous^{commit}")
digest=$(python3 -m scripts.registry "$GITHUB_REPOSITORY" "$previous" "$revision" | jq -er .amd64)
prior="ghcr.io/$GITHUB_REPOSITORY@$digest"
echo "Checking upgrade and rollback with $previous ($digest)"
docker pull --platform linux/amd64 "$prior"
sudo install -d -o 10001 -g 10001 -m 0700 "$work/previous"
round_trip "$prior" previous "$work/previous"
sudo install -d -o 10001 -g 10001 -m 0700 "$work/channel"
bash .github/scripts/test-image-update.sh "$prior" "$image" "$previous" "$GITHUB_REF_NAME" "$work/channel"

offline=(--network none --read-only --cap-drop ALL --security-opt no-new-privileges
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m
  -e TELEGRAM_BOT_TOKEN=test-token -e ALLOWED_USER_IDS=123456789
  -e LUBELOGGER_URL=http://example.invalid)

check_identity() {
  local account=$1 mount=$2 mode status=0 output
  echo "Testing $account with ${mount%%,*}"
  local options=("${offline[@]}" --user "$account:$account" --mount "$mount")
  docker run --rm "${options[@]}" "$image" python -m bot.selfcheck --once
  for mode in write read; do
    docker run --rm -i "${options[@]}" "$image" python - "$mode" "$account" < .github/scripts/nas_probe.py
  done

  # Fail for the intended storage error, not a Docker or configuration error.
  output=$(docker run --rm "${offline[@]}" --user "$account:$account" \
    --mount "$mount,readonly" "$image" python -m bot.selfcheck --once 2>&1) || status=$?
  if [[ $status != 1 || $output != *"Storage check failed."* ]]; then
    echo "Unexpected read-only result ($status) $output" >&2
    return 1
  fi
  echo "Read-only storage rejected for $account with ${mount%%,*}"
}

for account in 568 10001; do
  sudo install -d -o "$account" -g "$account" -m 0700 "$work/$account"
  check_identity "$account" "type=bind,src=$work/$account,dst=/data"

  # Use only a newly allocated Docker volume. Provision its root once before
  # running the unprivileged application, without changing any host dataset.
  volume=$(docker volume create)
  volumes+=("$volume")
  mount="type=volume,src=$volume,dst=/data,volume-nocopy"
  docker run --rm --network none --read-only --user 0:0 --cap-drop ALL --cap-add CHOWN \
    --security-opt no-new-privileges --mount "$mount" "$image" \
    python -c 'import os, sys
uid = int(sys.argv[1])
os.chmod("/data", 0o700)
os.chown("/data", uid, uid)' "$account"
  check_identity "$account" "$mount"
done
