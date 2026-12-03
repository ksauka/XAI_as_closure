"""Build the de-identified Study 2 analysis dataset from both recruitment phases.

Inputs (private, outside the repository; see data_sources.json):
  - local session store (state + event log per session)
  - Qualtrics exports for phase 1 (pre and post in one file) and phase 2 (two files)

Outputs (data/processed/study2/, ignored by Git):
  participants.csv  one row per participant: condition, phase, inclusion flags,
                    demographics, pre-task items and post-task questionnaire items
  trials.csv        one row per candidate trial (session_flatten.flatten_trial_rows)
  events.csv        one row per logged interaction event, identifiers removed
  manifest.json     input hashes, script hash and inclusion counts (no identifiers)

Prolific IDs are replaced by random participant codes. The code key is written only
to the private reconciliation folder with 0600 permissions. Inclusion follows the
frozen primary rule of the final analysis specification (2 December 2026).

Usage:
    PYTHONPATH=src python analysis/study2/final/prepare_data.py
"""

from __future__ import annotations

import collections
import csv
import datetime as dt
import hashlib
import json
import os
import re
import secrets
import tomllib
from pathlib import Path

from xai_as_closure.session_flatten import (
    flatten_event_rows,
    flatten_participant_rows,
    flatten_trial_rows,
    select_first_completed_attempts,
)

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = Path.home() / ".local/share/xai-as-closure"
SOURCES = json.loads((Path(__file__).with_name("data_sources.json")).read_text(encoding="utf-8"))
OUT = ROOT / SOURCES["output_dir"]
KEY_PATH = PRIVATE / SOURCES["participant_key"]
RESUME_DATE = SOURCES["phase2_start_date"]

AGREE7 = {"Strongly disagree": 1, "Disagree": 2, "Somewhat disagree": 3,
          "Neither agree nor disagree": 4, "Somewhat agree": 5, "Agree": 6, "Strongly agree": 7}
LIKELY7 = {"Extremely unlikely": 1, "Moderately unlikely": 2, "Slightly unlikely": 3,
           "Neither likely nor unlikely": 4, "Slightly likely": 5, "Moderately likely": 6,
           "Extremely likely": 7}
LLM_FREQUENCY = {"Never": 1, "less than once a month": 2, "A few times a month": 3,
                 "About once a week": 4, "Several times a week": 5, "Daily": 6}
ATTENTION_PASS_CODE = 3  # "Somewhat disagree", identical wording in both phases

# Export column -> dataset column. Item wording was checked to be identical across phases.
AGREE_ITEMS = {f"Agency_{i}": f"agency_{i}" for i in range(1, 5)}
AGREE_ITEMS |= {f"PPBE_{i}": f"ppbe_{i}" for i in range(1, 5)}
AGREE_ITEMS |= {f"ANT_{i}": f"ant_{i}" for i in range(1, 4)}
AGREE_ITEMS |= {f"TRUST_{i}": f"trust_{i}" for i in range(1, 7)}
AGREE_ITEMS |= {f"PCE_{i}": f"pce_{i}" for i in range(1, 4)}
ATTENTION_COLUMN = {1: "TRUST_7", 2: "AttCheck_1"}  # phase 1: row in trust matrix
DEMOGRAPHICS = {"Age": "age_range", "Gender": "gender", "Education": "education",
                "Employment": "employment"}

HEX_ID = re.compile(r"\b[0-9a-f]{24}\b|\b[0-9a-f]{64}\b")
DROP_TRIAL_COLUMNS = {"session_id", "participant_id", "prolific_pid"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_sessions(data_dir: Path) -> list[dict]:
    sessions = []
    for state_path in sorted(data_dir.glob("*.state.json")):
        state = json.loads(state_path.read_text(encoding="utf-8"))
        log = state_path.with_name(state_path.name.replace(".state.json", ".jsonl"))
        events = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()
                  if line.strip()] if log.exists() else []
        sessions.append({"state": state, "events": events})
    return sessions


def test_ids() -> set[str]:
    path = ROOT / ".streamlit/secrets.toml"
    if not path.exists():
        return set()
    raw = tomllib.loads(path.read_text(encoding="utf-8")).get("STUDY_TEST_IDS", "")
    return {part.strip() for part in raw.split(",") if part.strip()}


def is_test(state: dict, ids: set[str]) -> bool:
    pid = str(state.get("prolific_pid") or state.get("participant_id") or "")
    return bool(state.get("test_participant")) or pid in ids or pid.startswith("0000")


def parse_start(value: str) -> dt.datetime:
    for fmt in ("%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M", "%Y-%m-%d %H:%M"):
        try:
            return dt.datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unrecognised Qualtrics StartDate format: {value!r}")


def read_export(path: Path, phase: int) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))[2:]  # skip label and import-id rows
    for row in rows:
        row["_phase"] = phase
        row["_pid"] = row.get("PROLIFIC_PID") or row.get("pid") or ""
        row["_start"] = parse_start(row["StartDate"])
    return rows


def survey_rows() -> tuple[dict, dict, collections.Counter]:
    """Return earliest finished post row and earliest consenting pre row per Prolific ID."""
    rows = []
    for phase, files in SOURCES["qualtrics_exports"].items():
        for name in files:
            rows += read_export(PRIVATE / name, int(phase))
    post, pre = collections.defaultdict(list), collections.defaultdict(list)
    for row in rows:
        if row.get("stage") == "post":
            if row.get("Finished", "").lower() == "true":
                post[row["_pid"]].append(row)
        elif row.get("Consent") == "Yes":
            pre[row["_pid"]].append(row)
    counts = collections.Counter(duplicate_post=sum(len(v) > 1 for v in post.values()))
    first = lambda group: {pid: min(v, key=lambda r: r["_start"]) for pid, v in group.items()}
    return first(post), first(pre), counts


def participant_key(pids: list[str]) -> dict[str, str]:
    """Stable random codes; new participants get new codes, existing ones keep theirs."""
    key = {}
    if KEY_PATH.exists():
        with KEY_PATH.open(encoding="utf-8", newline="") as handle:
            key = {row["prolific_pid"]: row["participant_code"] for row in csv.DictReader(handle)}
    used = set(key.values())
    for pid in sorted(set(pids) - set(key), key=lambda _: secrets.randbits(64)):
        while (code := f"S2-{secrets.randbelow(9000) + 1000}") in used:
            pass
        key[pid] = code
        used.add(code)
    KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = KEY_PATH.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["prolific_pid", "participant_code"])
        writer.writerows(sorted(key.items(), key=lambda item: item[1]))
    os.chmod(tmp, 0o600)
    tmp.replace(KEY_PATH)
    return key


def code_value(mapping: dict, label: str):
    if label == "":
        return ""
    if label not in mapping:
        raise ValueError(f"Unmapped response label: {label!r}")
    return mapping[label]


def participant_row(summary: dict, state: dict, post: dict | None, pre: dict | None,
                    code: str, phase: int) -> dict:
    complete = bool(summary["complete"]) and summary["completed_trial_count"] == 6
    attention = code_value(AGREE7, post.get(ATTENTION_COLUMN[post["_phase"]], "")) if post else ""
    passed = attention == ATTENTION_PASS_CODE
    row = {
        "participant_code": code,
        "phase": phase,
        "condition_id": summary["condition_id"],
        "explanation": int(summary["explanation_present"]),
        "anthropomorphic": int(summary["anthropomorphic"]),
        "forcing": int(summary["forcing"]),
        "application_version": summary["application_version"],
        "complete": int(complete),
        "completed_trial_count": summary["completed_trial_count"],
        "app_minutes": round(float(summary["total_duration_seconds"] or 0) / 60, 2) if complete else "",
        "pre_survey_linked": int(pre is not None),
        "post_survey_linked": int(post is not None),
        "survey_condition_matches": int(post.get("cond") in ("", summary["condition_id"])) if post else "",
        "attention_item": attention,
        "attention_pass": int(passed) if post else "",
        "include_primary": int(complete and post is not None and passed),
        "include_sensitivity_a": int(complete and post is not None),
        "include_sensitivity_b": int(complete),
        "post_survey_seconds": post.get("Duration (in seconds)", "") if post else "",
    }
    for column, name in DEMOGRAPHICS.items():
        row[name] = post.get(column, "") if post else ""
    row["trust_propensity"] = code_value(LIKELY7, pre.get("Trust propensity.", "")) if pre else ""
    row["llm_frequency"] = code_value(LLM_FREQUENCY, pre.get("Prior LLM Familiarit", "")) if pre else ""
    for column, name in AGREE_ITEMS.items():
        row[name] = code_value(AGREE7, post.get(column, "")) if post else ""
    return row


def scrub(text: str, replacements: dict[str, str]) -> str:
    for old, new in replacements.items():
        text = text.replace(old, new)
    return HEX_ID.sub("[ID]", text)


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    ids = test_ids()
    sessions = [s for s in load_sessions(PRIVATE / SOURCES["session_store"])
                if not is_test(s["state"], ids)]
    kept, excluded = select_first_completed_attempts(sessions)
    post, pre, survey_counts = survey_rows()
    pids = [str(s["state"]["prolific_pid"]) for s in kept]
    key = participant_key(pids)

    participants, trials, events = [], [], []
    for archive in kept:
        state = archive["state"]
        pid = str(state["prolific_pid"])
        code = key[pid]
        phase = 1 if str(state.get("created_at_utc", ""))[:10] < RESUME_DATE else 2
        summary = flatten_participant_rows([archive])[0]
        participants.append(participant_row(summary, state, post.get(pid), pre.get(pid), code, phase))
        replacements = {pid: code, str(state.get("session_id", "")): code,
                        str(state.get("archive_id", "")): code}
        for trial in flatten_trial_rows([archive]):
            clean = {"participant_code": code, "phase": phase}
            clean |= {k: v for k, v in trial.items() if k not in DROP_TRIAL_COLUMNS}
            clean = {k: scrub(v, replacements) if isinstance(v, str) else v for k, v in clean.items()}
            trials.append(clean)
        for event in flatten_event_rows([archive]):
            clean = {"participant_code": code, "phase": phase}
            clean |= {k: v for k, v in event.items() if k not in ("session_id", "event_id", "raw_event_json")}
            clean["payload_json"] = scrub(clean["payload_json"], replacements)
            events.append(clean)

    participants.sort(key=lambda r: r["participant_code"])
    OUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUT / "participants.csv", participants)
    write_csv(OUT / "trials.csv", trials)
    write_csv(OUT / "events.csv", events)

    by_cond = collections.defaultdict(collections.Counter)
    for row in participants:
        for flag in ("include_primary", "include_sensitivity_a", "include_sensitivity_b"):
            by_cond[(row["phase"], row["condition_id"])][flag] += row[flag]
        by_cond[(row["phase"], row["condition_id"])]["started"] += 1
    kept_pids = set(pids)
    manifest = {
        "created_local": dt.datetime.now().isoformat(timespec="seconds"),
        "script_sha256": sha256(Path(__file__)),
        "input_sha256": {name: sha256(PRIVATE / name)
                         for files in SOURCES["qualtrics_exports"].values() for name in files},
        "sessions_non_test": len(sessions),
        "participants": len(participants),
        "later_attempts_excluded": len(excluded),
        "post_responses_without_session": sum(1 for p in post if p not in kept_pids),
        "participants_with_duplicate_post_response": survey_counts["duplicate_post"],
        "rows": {"participants": len(participants), "trials": len(trials), "events": len(events)},
        "counts_by_phase_and_condition": {f"phase{p}_{c}": dict(v) for (p, c), v in sorted(by_cond.items())},
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    for path in OUT.iterdir():  # final guard: no Prolific or session identifiers in any output
        text = path.read_text(encoding="utf-8")
        leaked = [pid for pid in kept_pids if pid in text]
        if leaked or (path.suffix == ".csv" and HEX_ID.search(text)):
            raise RuntimeError(f"Identifier found in {path.name}; output is not de-identified")
        os.chmod(path, 0o600)
    print(f"{len(participants)} participants, {len(trials)} trials, {len(events)} events -> {OUT}")


if __name__ == "__main__":
    main()
