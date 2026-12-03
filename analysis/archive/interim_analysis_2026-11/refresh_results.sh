#!/usr/bin/env bash
# Refresh every Study 1 and Study 2 results table in one step.
#   1. copy Study 2 sessions from the live local copies; Study 1 from a cache of the GitHub records
#   2. build the Study 2 analysis tables (prepare_analysis_exports.py)
#   3. merge the Qualtrics exports found in ~/.local/share/xai-as-closure/qualtrics/study2/ (pre and post),
#      apply the inclusion rules, run the R models and write the tables (build_tables.py)
#   4. copy the aggregate tables to outputs/tables/<date>/ (gitignored)
# Usage: bash analysis/archive/interim_analysis_2026-11/refresh_results.sh            (Qualtrics CSVs must already be in the drop folder)
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
PY=${PY:-$HOME/miniconda3/envs/dsagent/bin/python}
RSCRIPT=${RSCRIPT:-$HOME/miniconda3/envs/xai-r/bin/Rscript}
DATE=$(date +%F)
EXPORT=$HOME/.local/share/xai-as-closure/analysis_exports/$DATE
RAW=$EXPORT/raw

repo=$(grep -oE '^GITHUB_REPO *= *"?[^"]*' "$ROOT/.streamlit/secrets.toml" \
       | sed -E 's/.*= *"?//; s#https://github.com/##; s#\.git$##')
mkdir -p "$RAW" && chmod 700 "$HOME/.local/share/xai-as-closure/analysis_exports"

# Study 2 comes from the live local copies on this machine (no GitHub calls; the hourly API
# quota is needed by the participant apps). Study 1 rounds are closed: only files not already
# cached are downloaded.
CACHE=$HOME/.local/share/xai-as-closure/analysis_exports/study1_cache
mkdir -p "$CACHE"
export repo CACHE
if gh api "repos/$repo/git/trees/HEAD?recursive=1" --jq '.tree[] | select(.type == "blob") | .path' \
     > "$EXPORT/tree_paths.txt"; then
  grep -E '^sessions/xai_as_closure/study1/' "$EXPORT/tree_paths.txt" \
    | xargs -P 4 -I{} sh -c '[ -s "$CACHE/{}" ] || { mkdir -p "$CACHE/$(dirname "{}")"; gh api "repos/$repo/contents/{}" -H "Accept: application/vnd.github.raw" > "$CACHE/{}"; }'
else
  echo "GitHub unavailable; using the cached Study 1 records" >&2
fi
mkdir -p "$RAW/sessions/xai_as_closure"
rm -rf "$RAW/sessions/xai_as_closure/study1" "$RAW/sessions/xai_as_closure/study2"
cp -r "$CACHE/sessions/xai_as_closure/study1" "$RAW/sessions/xai_as_closure/study1"
PYTHONPATH="$ROOT/src" "$PY" -m xai_as_closure.sync_pending \
  --data "$HOME/.local/share/xai-as-closure/data/study2" --export-to "$RAW"

cd "$ROOT"
PYTHONPATH=src "$PY" analysis/archive/interim_analysis_2026-11/prepare_analysis_exports.py \
  "$RAW/sessions/xai_as_closure/study2/checkpoints" --output-dir "$EXPORT/study2_analysis_data"
PYTHONPATH=src "$PY" analysis/archive/interim_analysis_2026-11/build_tables.py --export "$EXPORT" --rscript "$RSCRIPT" "$@"

mkdir -p "outputs/tables/$DATE"
cp "$EXPORT"/tables/* "$EXPORT/study2_results/appropriate_reliance_predictions.png" "outputs/tables/$DATE/"
echo "Tables: outputs/tables/$DATE/TABLES.md"
