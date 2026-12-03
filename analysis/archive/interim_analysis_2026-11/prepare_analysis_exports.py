"""Create versioned Study 2 analysis exports from downloaded session archives."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from xai_as_closure.session_flatten import (
    ANALYSIS_SCHEMA_VERSION,
    consolidate_session_snapshots,
    flatten_event_rows,
    flatten_participant_rows,
    flatten_trial_rows,
    load_sessions,
    select_first_completed_attempts,
)


def _write_rows(path: Path, rows: list[dict], fallback_fields: list[str]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else fallback_fields
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def _source_hash(source: Path) -> str:
    digest = hashlib.sha256()
    paths = [source] if source.is_file() else sorted(source.rglob("*.json"))
    for path in paths:
        digest.update(str(path.relative_to(source) if source.is_dir() else path.name).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Downloaded session directory or JSONL")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    loaded = load_sessions(args.source)
    consolidated, conflicts = consolidate_session_snapshots(loaded)
    retained, excluded = select_first_completed_attempts(consolidated)
    participant_rows = flatten_participant_rows(retained)
    trial_rows = flatten_trial_rows(retained)
    event_rows = flatten_event_rows(retained)
    excluded_rows = flatten_participant_rows(excluded)

    output = args.output_dir
    counts = {
        "participants.csv": _write_rows(
            output / "participants.csv", participant_rows, ["session_id"]
        ),
        "trials.csv": _write_rows(output / "trials.csv", trial_rows, ["session_id"]),
        "events.csv": _write_rows(output / "events.csv", event_rows, ["session_id"]),
        "excluded_attempts.csv": _write_rows(
            output / "excluded_attempts.csv", excluded_rows, ["session_id"]
        ),
        "snapshot_conflicts.csv": _write_rows(
            output / "snapshot_conflicts.csv",
            conflicts,
            ["archive_key", "event_sequence", "selected_source", "conflicting_source"],
        ),
    }
    report = {
        "analysis_schema_version": ANALYSIS_SCHEMA_VERSION,
        "source": str(args.source),
        "source_sha256": _source_hash(args.source),
        "loaded_snapshots": len(loaded),
        "consolidated_archives": len(consolidated),
        "retained_attempts": len(retained),
        "excluded_attempts": len(excluded),
        "snapshot_conflicts": len(conflicts),
        "outputs": counts,
        "status": "blocked_integrity_conflict" if conflicts else "ready_for_linkage",
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "export_manifest.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 2 if conflicts else 0


if __name__ == "__main__":
    raise SystemExit(main())
