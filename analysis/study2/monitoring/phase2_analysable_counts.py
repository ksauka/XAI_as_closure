"""Count analysable Study 2 participants per condition after the resumed phase.

Applies the frozen primary rule (final analysis specification, 2 December 2026):
non-test, earliest valid session, all six trials complete, linked ``stage=post``
survey response, attention item passed ("Somewhat disagree", code 3).

Reads only status fields from the sessions and only linkage and attention fields
from the Qualtrics post-task export. Prolific IDs are joined in memory and never
printed or written. No decisions, confidence, reasons or scores are read.

Usage:
    PYTHONPATH=src python analysis/study2/monitoring/phase2_analysable_counts.py \
        ~/.local/share/xai-as-closure/qualtrics/study2/phase2/exports_<date>/<post export>.csv
"""

import argparse
import collections
import csv
import json
from pathlib import Path

from xai_as_closure.session_flatten import select_first_completed_attempts

DATA = Path.home() / ".local/share/xai-as-closure/data/study2"
RESUME_DATE = "2026-12-01"
CONDS = ["P0_A0_F0", "P0_A0_F1", "P0_A1_F0", "P0_A1_F1",
         "P1_A0_F0", "P1_A0_F1", "P1_A1_F0", "P1_A1_F1"]
# Primary-rule count per condition at resumption (phase 1), from the handover.
ANALYSABLE_AT_RESUMPTION = dict(zip(CONDS, [22, 18, 25, 18, 24, 26, 30, 15]))
TARGET_CELL, STOP_CELL = 30, 32
ATTENTION_PASS = {"Somewhat disagree", "3"}


def load_states(data_dir):
    states = []
    for path in sorted(Path(data_dir).glob("*.state.json")):
        states.append({"state": json.loads(path.read_text(encoding="utf-8"))})
    return states


def is_test(state, test_ids):
    pid = str(state.get("prolific_pid") or state.get("participant_id") or "")
    return bool(state.get("test_participant")) or pid in test_ids or pid.startswith("0000")


def six_trials_complete(state):
    trials = state.get("trials") or {}
    return len(trials) == 6 and all(t.get("aided") and t.get("evidence_recall") for t in trials.values())


def post_responses(export_path):
    with open(export_path, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))[2:]  # skip Qualtrics label and import-id rows
    by_pid = collections.defaultdict(list)
    for row in rows:
        if row.get("stage") == "post" and row.get("Finished") == "TRUE":
            by_pid[row.get("PROLIFIC_PID") or row.get("pid")].append(row)
    return by_pid


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("post_export", type=Path)
    parser.add_argument("--data", type=Path, default=DATA)
    args = parser.parse_args()

    secrets = Path(__file__).resolve().parents[3] / ".streamlit/secrets.toml"
    test_ids = set()
    if secrets.exists():
        import tomllib
        raw = tomllib.loads(secrets.read_text(encoding="utf-8")).get("STUDY_TEST_IDS", "")
        test_ids = {part.strip() for part in raw.split(",") if part.strip()}

    archives = [a for a in load_states(args.data) if not is_test(a["state"], test_ids)]
    kept, _ = select_first_completed_attempts(archives)
    phase1_pids = {str(a["state"].get("prolific_pid")) for a in archives
                   if str(a["state"].get("created_at_utc", ""))[:10] < RESUME_DATE}
    posts = post_responses(args.post_export)

    counts = {c: collections.Counter() for c in CONDS}
    flags = collections.Counter()
    for archive in kept:
        state = archive["state"]
        if str(state.get("created_at_utc", ""))[:10] < RESUME_DATE:
            continue
        pid, cond = str(state.get("prolific_pid")), state.get("condition_id")
        row = counts[cond]
        row["started"] += 1
        if pid in phase1_pids:
            flags["phase-2 session from a phase-1 participant (earliest session is phase 1)"] += 1
            continue
        if not (state.get("phase") == "complete" and six_trials_complete(state)):
            continue
        row["completed"] += 1
        linked = posts.get(pid, [])
        if not linked:
            continue
        row["linked"] += 1
        if len(linked) > 1:
            flags["completer with more than one post response (first used)"] += 1
        first = min(linked, key=lambda r: r["StartDate"])
        if first.get("cond") and first["cond"] != cond:
            flags["survey condition differs from app condition"] += 1
        if first.get("AttCheck_1") in ATTENTION_PASS:
            row["analysable"] += 1
        else:
            row["attention_fail"] += 1

    app_pids = {str(a["state"].get("prolific_pid")) for a in archives}
    flags["post responses with no app session"] = sum(1 for pid in posts if pid not in app_pids)

    print("| Condition | Phase 1 analysable | Phase 2 started | completed | linked | attention fail | analysable | Total analysable | vs 30 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    totals = collections.Counter()
    for cond in CONDS:
        row, base = counts[cond], ANALYSABLE_AT_RESUMPTION[cond]
        total = base + row["analysable"]
        mark = " (over 32)" if total > STOP_CELL else ""
        print(f"| {cond} | {base} | {row['started']} | {row['completed']} | {row['linked']} | "
              f"{row['attention_fail']} | {row['analysable']} | {total}{mark} | {total - TARGET_CELL:+d} |")
        totals.update(row)
        totals["base"] += base
    print(f"| **Total** | {totals['base']} | {totals['started']} | {totals['completed']} | {totals['linked']} | "
          f"{totals['attention_fail']} | {totals['analysable']} | {totals['base'] + totals['analysable']} | |")
    print()
    for label, n in flags.items():
        print(f"- {label}: {n}")


if __name__ == "__main__":
    main()
