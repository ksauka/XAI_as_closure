"""Generate a synthetic Study 2 dataset for testing the final pipeline.

No real participant data are read: the values are simulated, and only the column
schema of prepare_data.py and the case labels in the frozen materials are used.
Reliance fields are scored with session_flatten.score_reliance so that the test data
follow the same definitions as the real export.

Usage:
    PYTHONPATH=src python analysis/study2/final/make_synthetic.py OUT_DIR [--n 264] [--seed 1]
"""

from __future__ import annotations

import argparse
import random
from pathlib import Path

import pandas as pd

from xai_as_closure.cases import CaseRepository
from xai_as_closure.session_flatten import score_reliance

CONDITIONS = [f"P{e}_A{a}_F{f}" for e in (0, 1) for a in (0, 1) for f in (0, 1)]
PROFILES = ["C-01", "C-02", "C-03", "C-04", "C-05", "C-06"]
AGREE = list(range(1, 8))
REASONS = [
    "The assistant recommended it and the assessment looked right.",
    "Her certification expired in 2025 so the requirement is not met.",
    "I think the CV shows a current IAPP membership and AIGP certificate.",
    "It seems fine based on my experience.",
    "The policy says the requirements must be current on the date of application.",
    "",
]


def likert(rng: random.Random, centre: float) -> int:
    return max(1, min(7, round(rng.gauss(centre, 1.2))))


def participant(rng: random.Random, number: int, condition: str) -> dict:
    e, a, f = (int(condition[i]) for i in (1, 4, 7))
    complete = rng.random() > (0.2 if f else 0.08)
    linked = complete and rng.random() > 0.03
    passed = linked and rng.random() > 0.05
    row = {
        "participant_code": f"S2-{number:04d}", "phase": rng.choice([1, 2]),
        "condition_id": condition, "explanation": e, "anthropomorphic": a, "forcing": f,
        "application_version": "synthetic", "complete": int(complete),
        "completed_trial_count": 6 if complete else rng.randint(0, 5),
        "app_minutes": round(rng.uniform(7, 30), 2) if complete else "",
        "pre_survey_linked": 1, "post_survey_linked": int(linked),
        "survey_condition_matches": 1 if linked else "",
        "attention_item": (3 if passed else rng.choice([1, 2, 4, 5, 6, 7])) if linked else "",
        "attention_pass": int(passed) if linked else "",
        "include_primary": int(passed), "include_sensitivity_a": int(linked),
        "include_sensitivity_b": int(complete), "post_survey_seconds": rng.randint(60, 400),
        "age_range": rng.choice(["18 - 24", "25 - 34", "35 - 44", "45 - 54", "55 - 64"]),
        "gender": rng.choice(["Female", "Male", "Non-binary / third gender"]),
        "education": rng.choice(["4 year degree", "Professional degree", "Some college"]),
        "employment": rng.choice(["Employed full time", "Employed part time", "Student"]),
        "trust_propensity": likert(rng, 4.5), "llm_frequency": rng.randint(1, 6),
    }
    for i in range(1, 5):
        row[f"agency_{i}"] = likert(rng, 5) if linked else ""
        row[f"ppbe_{i}"] = likert(rng, 4.5 + e) if linked else ""
    for i in range(1, 4):
        row[f"ant_{i}"] = likert(rng, 3.5 + a) if linked else ""
        row[f"pce_{i}"] = likert(rng, 5) if linked and rng.random() > 0.3 else ""
    for i in range(1, 7):
        row[f"trust_{i}"] = likert(rng, 4.5 + 0.5 * e) if linked else ""
    return row


def trials_for(rng: random.Random, person: dict, cases: CaseRepository) -> list[dict]:
    e, a, f = person["explanation"], person["anthropomorphic"], person["forcing"]
    order = rng.sample(PROFILES, 6)
    tendency = rng.gauss(0, 0.15)  # person-level tendency to follow the AI
    rows = []
    for position, reference in enumerate(order[: person["completed_trial_count"]], 1):
        labels = cases.analysis_labels(reference)
        truth = labels["ground_truth"]
        ai_correct = reference not in ("C-05", "C-06")
        wrong = "Reject" if truth == "Advance" else "Advance"
        ai = truth if ai_correct else wrong
        unaided = truth if rng.random() < 0.7 else wrong
        follow = min(0.95, max(0.05, 0.55 + 0.1 * e + tendency))
        aided = ai if rng.random() < follow else unaided
        scored = score_reliance(unaided, aided, ai, truth)
        cited = e and rng.random() < 0.05
        reason = rng.choice(REASONS)
        row = {
            "participant_code": person["participant_code"], "phase": person["phase"],
            "analysis_schema_version": scored["analysis_schema_version"],
            "condition_id": person["condition_id"], "explanation_present": bool(e),
            "anthropomorphic": bool(a), "forcing": bool(f), "trial_position": position,
            "reference": reference, "trial_type": labels["trial_type"], "ground_truth": truth,
            "ai_verdict": ai, "ai_correct": ai_correct, "unaided_decision": unaided,
            "unaided_confidence": rng.randint(40, 100), "unaided_correct": unaided == truth,
            "aided_decision": aided, "aided_confidence": rng.randint(40, 100),
            "recommendation_dwell_seconds": round(rng.uniform(5, 90), 1),
            "aided_correct": aided == truth, "followed_ai": aided == ai,
            "citation_click_count": int(cited), "document_transition_count": rng.randint(0, 4),
            "after_advice_document_transition_count": rng.randint(0, 2),
            "forcing_attempt_count": rng.choice([1, 1, 1, 2]) if f else "",
            "forcing_elapsed_seconds": round(rng.uniform(10, 150), 1) if f else "",
            "forcing_names_certification": (rng.random() < 0.6) if f else "",
            "forcing_names_membership": (rng.random() < 0.5) if f else "",
            "forcing_names_current_status": (rng.random() < 0.3) if f else "",
            "forcing_describes_expired": (rng.random() < 0.05) if f else "",
            "evidence_recall": reason,
        }
        row["confidence_change"] = row["aided_confidence"] - row["unaided_confidence"]
        for key in ("diagnostic_disagreement", "reliance_direction", "appropriate_reliance",
                    "correct_self_reliance", "correct_ai_reliance"):
            row[key] = "" if scored[key] is None else scored[key]
        for when in ("before_advice", "after_advice"):
            for doc in ("cv", "role", "policy"):
                chance = 0.5 if (when == "before_advice" and f and doc == "role") else 0.1
                row[f"{when}_{doc}_document_open_count"] = int(rng.random() < chance)
        rows.append(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--n", type=int, default=264)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    cases = CaseRepository()
    people = [participant(rng, i + 1, CONDITIONS[i % 8]) for i in range(args.n)]
    trials = [row for person in people for row in trials_for(rng, person, cases)]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(people).to_csv(args.out_dir / "participants.csv", index=False)
    pd.DataFrame(trials).to_csv(args.out_dir / "trials.csv", index=False)
    print(f"synthetic: {len(people)} participants, {len(trials)} trials -> {args.out_dir}")


if __name__ == "__main__":
    main()
