#!/usr/bin/env bash
# Check the public Cloudflare routes and restart only the XAI tunnel after
# consecutive failures. A live cloudflared process can retain stale edge
# connections, so systemd's process state alone is not sufficient.
set -euo pipefail

state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/xai-as-closure"
state_file="$state_dir/tunnel-health.failures"
mkdir -p "$state_dir"
chmod 700 "$state_dir"

endpoints=(
  "https://study1.aitheoryelaboration.org/"
  "https://study2-01.aitheoryelaboration.org/"
)

failed=0
for endpoint in "${endpoints[@]}"; do
  if ! curl --fail --silent --show-error --location \
      --connect-timeout 8 --max-time 15 --output /dev/null "$endpoint"; then
    failed=$((failed + 1))
  fi
done

if (( failed == 0 )); then
  printf 'Cloudflare health check passed (%d routes).\n' "${#endpoints[@]}"
  printf '0\n' > "$state_file"
  chmod 600 "$state_file"
  exit 0
fi

previous=0
if [[ -s "$state_file" ]]; then
  read -r previous < "$state_file" || previous=0
fi
if ! [[ "$previous" =~ ^[0-9]+$ ]]; then
  previous=0
fi
consecutive=$((previous + 1))
printf '%s\n' "$consecutive" > "$state_file"
chmod 600 "$state_file"

printf 'Cloudflare health check failed for %d/%d routes (consecutive=%d).\n' \
  "$failed" "${#endpoints[@]}" "$consecutive" >&2

# Require two failed checks (the timer runs every two minutes) before acting
# so a transient DNS or network interruption does not flap the tunnel.
if (( consecutive < 2 )); then
  exit 1
fi

printf 'Restarting xai-study-tunnel.service after consecutive public failures.\n' >&2
systemctl --user restart xai-study-tunnel.service
printf '0\n' > "$state_file"
chmod 600 "$state_file"
