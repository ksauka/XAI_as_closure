"""Monitor Study 2 recruitment batch by batch: implementation, data quality and pooled outcomes.

Run after each batch on the live server's working copies:
    PYTHONPATH=src python analysis/study2/monitoring/interim_monitor.py
Condition comparisons are printed only with --effects. Looking at treatment effects during
recruitment must not decide whether recruitment continues or stops; record every such look.
"""

import argparse
import collections
import datetime as dt
import json
import random
import statistics
from pathlib import Path

import tomllib

from xai_as_closure.session_flatten import (
    flatten_trial_rows,
    select_first_completed_attempts,
)

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA = Path.home() / ".local/share/xai-as-closure/data/study2"


def truthy(value):
    return value in (True, "True", "true", 1, "1")


def decision(value):
    return "Advance" if str(value).startswith("Advance") else "Reject"


def researcher_test_ids():
    """IDs listed in STUDY_TEST_IDS; older sessions predate the test_participant flag."""
    secrets = ROOT / ".streamlit/secrets.toml"
    if not secrets.exists():
        return set()
    raw = tomllib.loads(secrets.read_text(encoding="utf-8")).get("STUDY_TEST_IDS", "")
    return {part.strip() for part in raw.split(",") if part.strip()}


def load_sessions(data_dir):
    sessions = []
    for state_path in sorted(Path(data_dir).glob("*.state.json")):
        state = json.loads(state_path.read_text(encoding="utf-8"))
        events_path = state_path.with_name(state_path.name.replace(".state.json", ".jsonl"))
        events = [json.loads(line) for line in events_path.read_text(encoding="utf-8").splitlines()
                  if line.strip()] if events_path.exists() else []
        sessions.append({**state, "events": events})
    return sessions


def is_test(session, test_ids):
    pid = str(session.get("prolific_pid") or session.get("participant_id") or "")
    # Synthetic Prolific-format test IDs used in previews start with zeros.
    return truthy(session.get("test_participant")) or pid in test_ids or pid.startswith("0000")


def minutes(session):
    seconds = session.get("total_duration_seconds")
    if seconds is None and session.get("completed_at_utc"):
        seconds = (dt.datetime.fromisoformat(session["completed_at_utc"])
                   - dt.datetime.fromisoformat(session["created_at_utc"])).total_seconds()
    return seconds / 60 if seconds else None


def share(values):
    values = list(values)
    return sum(map(bool, values)) / len(values) if values else float("nan")


ABANDONED_AFTER_MINUTES = 60


def in_progress(session):
    """Incomplete but updated recently: still working, not a drop-out."""
    updated = dt.datetime.fromisoformat(session["updated_at_utc"])
    age = (dt.datetime.now(dt.timezone.utc) - updated).total_seconds() / 60
    return session.get("phase") != "complete" and age <= ABANDONED_AFTER_MINUTES


def implementation_report(participants, complete, tests):
    active = [s for s in participants if in_progress(s)]
    settled = [s for s in participants if not in_progress(s)]
    print(f"Participants: {len(participants)} started, {len(complete)} complete, {len(active)} still in progress, "
          f"{len(settled) - len(complete)} abandoned (no activity for {ABANDONED_AFTER_MINUTES} min); "
          f"{tests} test sessions excluded")
    started = collections.Counter(s["condition_id"] for s in participants)
    finished = collections.Counter(s["condition_id"] for s in complete)
    working = collections.Counter(s["condition_id"] for s in active)
    print("\nCondition balance (started / complete / in progress):")
    for condition in sorted(started):
        print(f"  {condition}: {started[condition]:3} / {finished[condition]:3} / {working[condition]:3}")
    print("  completion among settled sessions (in-progress excluded):")
    for forcing in (False, True):
        group = [s for s in settled if s["condition_id"].endswith("_F1") == forcing]
        done = [s for s in group if s.get("phase") == "complete"]
        if group:
            print(f"    {'with' if forcing else 'without'} forcing: {len(done)}/{len(group)} ({len(done) / len(group):.0%})")
    stopped = collections.Counter()
    for session in settled:
        if session.get("phase") != "complete":
            stage = session.get("phase") if session.get("introduction_step") == "complete" else "introduction"
            stopped[stage] += 1
    print(f"  abandoned sessions stopped at: {dict(stopped) or 'none'}")
    durations = sorted(m for m in map(minutes, complete) if m)
    if len(durations) > 3:
        q1, _, q3 = statistics.quantiles(durations, n=4)
        print(f"\nDuration (complete): median {statistics.median(durations):.1f} min, IQR {q1:.1f}-{q3:.1f}, "
              f"under 5 min: {sum(d < 5 for d in durations)}")


def outcome_report(rows, truth, advice):
    diagnostic = [r for r in rows if truthy(r["diagnostic_disagreement"])]
    print(f"\nPooled outcomes ({len(rows)} trials):")
    for ref in sorted(truth):
        trials = [r for r in rows if r["reference"] == ref]
        if trials:
            print(f"  {ref} (truth {truth[ref]}, AI {advice[ref]}): "
                  f"unaided correct {share(decision(r['unaided_decision']) == truth[ref] for r in trials):.0%}, "
                  f"final correct {share(decision(r['aided_decision']) == truth[ref] for r in trials):.0%}")
    self_side = [r for r in diagnostic if not truthy(r["ai_correct"])]
    ai_side = [r for r in diagnostic if truthy(r["ai_correct"])]
    print(f"  disagreement trials: {len(diagnostic)} ({share(truthy(r['diagnostic_disagreement']) for r in rows):.0%}); "
          f"appropriate reliance {share(truthy(r['appropriate_reliance']) for r in diagnostic):.0%}")
    print(f"  AI wrong ({len(self_side)}): overreliance {1 - share(truthy(r['appropriate_reliance']) for r in self_side):.0%}; "
          f"AI right ({len(ai_side)}): under-reliance {1 - share(truthy(r['appropriate_reliance']) for r in ai_side):.0%}")
    correct_ai = [r for r in rows if truthy(r["ai_correct"])]
    wrong_ai = [r for r in rows if not truthy(r["ai_correct"])]
    print(f"  planning check: disagreement when AI right {share(truthy(r['diagnostic_disagreement']) for r in correct_ai):.0%} "
          f"(central plan 25%), when AI wrong {share(truthy(r['diagnostic_disagreement']) for r in wrong_ai):.0%} (plan 60%)")

    print("\nProcess and data quality:")
    explained = [r for r in rows if truthy(r["explanation_present"])]
    forced = [r for r in rows if truthy(r["forcing"])]
    print(f"  citation clicked on explanation trials: {share(float(r.get('citation_click_count') or 0) > 0 for r in explained):.0%}")
    if forced:
        print(f"  forcing accepted first try: {share(int(r.get('forcing_attempt_count') or 0) == 1 for r in forced):.0%}; "
              f"answers coded complete: {share(truthy(r.get('forcing_correct')) for r in forced):.0%}")
    reasons = [str(r.get("evidence_recall") or "").strip() for r in rows]
    print(f"  reasons under 10 characters: {share(len(text) < 10 for text in reasons):.0%}")


def bootstrap(rows, outcome, draws=4000, seed=20261104):
    """Pooled proportion with a 95% interval resampling whole participants."""
    by_participant = collections.defaultdict(list)
    for row in rows:
        by_participant[row["session_id"]].append(float(outcome(row)))
    ids = list(by_participant)
    if not ids:
        return float("nan"), float("nan"), float("nan"), 0
    rng = random.Random(seed)
    point = sum(map(sum, by_participant.values())) / sum(map(len, by_participant.values()))
    estimates = sorted(
        sum(sum(by_participant[i]) for i in sample) / sum(len(by_participant[i]) for i in sample)
        for sample in ([rng.choice(ids) for _ in ids] for _ in range(draws)))
    return point, estimates[int(0.025 * draws)], estimates[int(0.975 * draws) - 1], len(ids)


def effects_report(rows):
    print("\n*** CONDITION COMPARISONS: descriptive interim look; record it and do not use it to stop ***")
    diagnostic = [r for r in rows if truthy(r["diagnostic_disagreement"])]
    appropriate = lambda r: truthy(r["appropriate_reliance"])
    for label, key in (("explanation", "explanation_present"), ("forcing", "forcing"),
                       ("anthropomorphic delivery", "anthropomorphic")):
        for level in (False, True):
            subset = [r for r in diagnostic if truthy(r[key]) == level]
            point, low, high, n = bootstrap(subset, appropriate)
            print(f"  {label} {'present' if level else 'absent '}: appropriate reliance {point:.0%} [{low:.0%}, {high:.0%}], n={n}")
    for side, ai_correct in (("AI wrong: kept correct judgement", False), ("AI right: adopted correct advice", True)):
        for level in (False, True):
            subset = [r for r in diagnostic if truthy(r["ai_correct"]) == ai_correct
                      and truthy(r["explanation_present"]) == level]
            point, low, high, n = bootstrap(subset, appropriate)
            print(f"  {side}, explanation {'present' if level else 'absent '}: {point:.0%} [{low:.0%}, {high:.0%}], n={n}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="folder of *.state.json and *.jsonl files")
    parser.add_argument("--effects", action="store_true", help="also print condition comparisons")
    args = parser.parse_args()

    test_ids = researcher_test_ids()
    sessions = load_sessions(args.data)
    real = [s for s in sessions if not is_test(s, test_ids)]
    kept, excluded = select_first_completed_attempts(real)
    complete = [s for s in kept if s.get("phase") == "complete"]
    print(f"Study 2 interim monitor, {dt.datetime.now():%Y-%m-%d %H:%M}; {len(excluded)} duplicate records excluded")
    implementation_report(kept, complete, len(sessions) - len(real))
    rows = flatten_trial_rows(complete)
    truth = {r["reference"]: decision(r["ground_truth"]) for r in rows}
    advice = {r["reference"]: decision(r["ai_verdict"]) for r in rows}
    outcome_report(rows, truth, advice)
    if args.effects:
        effects_report(rows)


if __name__ == "__main__":
    main()
