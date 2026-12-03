#!/usr/bin/env bash
# Run the frozen Study 2 final analysis on a de-identified dataset.
#
#   bash analysis/study2/final/run_final.sh DATA_DIR OUT_DIR
#
# Synthetic test:  DATA_DIR from make_synthetic.py, OUT_DIR anywhere outside reports/.
# Final run (once, after the scripts are committed): DATA_DIR=data/processed/study2,
#   OUT_DIR=analysis/study2/reports/final
set -euo pipefail
[ $# -eq 2 ] || { sed -n '2,8p' "$0"; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
PY=${PY:-$HOME/miniconda3/envs/dsagent/bin/python}
RSCRIPT=${RSCRIPT:-$HOME/miniconda3/envs/xai-r/bin/Rscript}
DATA=$(realpath "$1"); OUT=$(realpath -m "$2")
mkdir -p "$OUT"

# Participant-level files (derived tables, hand-coding sample) stay beside the data;
# OUT receives aggregate tables only.
"$PY" "$HERE/derive.py" "$DATA" "$DATA"
"$RSCRIPT" "$HERE/models.R" "$DATA/derived" "$OUT"
"$PY" "$HERE/describe.py" "$DATA/derived" "$OUT"

cat > "$OUT/run_record.json" <<EOF
{
  "run_local": "$(date -Iseconds)",
  "git_commit": "$(git -C "$ROOT" rev-parse HEAD)",
  "scripts_committed_unchanged": $([ -z "$(git -C "$ROOT" status --porcelain -- analysis/study2/final analysis/study2/planning/scale_scoring.py src/xai_as_closure/session_flatten.py)" ] && echo true || echo false),
  "data_dir": "$DATA",
  "data_manifest_sha256": "$( [ -f "$DATA/manifest.json" ] && sha256sum "$DATA/manifest.json" | cut -d' ' -f1 || echo none)"
}
EOF
echo "done -> $OUT"
