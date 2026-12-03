"""Derive analysis variables once, for both the models (R) and the descriptives.

Reads the de-identified participants.csv and trials.csv (prepare_data.py or
make_synthetic.py) and writes derived/participants.csv and derived/trials.csv.

Every derived definition lives here: scale scores (frozen 80% rule), population
flags, evidence-access flags, forcing completeness and the fixed term-list coding of
final reasons (specification section 6.2). The agency items are collected but
not analysed in this paper, so they are not scored.

Usage:
    python analysis/study2/final/derive.py DATA_DIR OUT_DIR
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("scale_scoring", HERE.parent / "planning" / "scale_scoring.py")
_scoring = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scoring)

SCALES = {
    "ppbe": [f"ppbe_{i}" for i in range(1, 5)],
    "ant": [f"ant_{i}" for i in range(1, 4)],
    "trust": [f"trust_{i}" for i in range(1, 7)],
    "pce": [f"pce_{i}" for i in range(1, 4)],
}

# Specification 6.2: fixed term lists, case-insensitive, applied without condition or decision.
REASON_TERMS = {
    "reason_ai": [r"\bassistant\b", r"\bai\b", r"\brecommend\w*", r"\bsuggest\w*",
                  r"\bassessment\b", r"\bas stated\b", r"\bthe tool\b", r"\bthe system\b"],
    "reason_evidence": [r"\bcertif\w*", r"\bmember\w*", r"\bexpir\w*", r"\bcurrent\b",
                        r"\bvalid\b", r"\bdate\b", r"\baigp\b", r"\biapp\b", r"\b42001\b",
                        r"\brequirement\w*", r"\bpolicy\b", r"\bjob description\b",
                        r"\bsection\b", r"\bcited\b", r"\bcitation\b", r"\bcv\b"],
    "reason_own": [r"\bi think\b", r"\bi believe\b", r"\bin my view\b", r"\bmy judgement\b",
                   r"\bexperience\w*", r"\bseems\b", r"\bappears\b"],
}
# Specification 6.7: the decisive checks named in reasons.
EXPIRY = re.compile(r"\bexpir\w*|\blapsed?\b|\bout of date\b", re.IGNORECASE)

BOOLEAN_TRIAL_COLUMNS = [
    "explanation_present", "anthropomorphic", "forcing", "ai_correct", "unaided_correct", "aided_correct", "diagnostic_disagreement",
    "appropriate_reliance", "correct_self_reliance", "correct_ai_reliance", "followed_ai",
    "forcing_names_certification", "forcing_names_membership",
    "forcing_names_current_status", "forcing_describes_expired",
]
DOCS = ("cv", "role", "policy")


def as_bool(series: pd.Series) -> pd.Series:
    mapping = {"true": 1.0, "1": 1.0, "1.0": 1.0, "false": 0.0, "0": 0.0, "0.0": 0.0}
    return series.astype(str).str.strip().str.lower().map(mapping)


def code_reason(text: str) -> dict[str, int]:
    text = text if isinstance(text, str) else ""
    return {label: int(any(re.search(p, text, re.IGNORECASE) for p in patterns))
            for label, patterns in REASON_TERMS.items()}


def score(row: pd.Series, items: list[str]) -> float | None:
    spec = {"status": "frozen", "items": items, "response_min": 1, "response_max": 7,
            "reverse_item_ids": []}
    response = {item: (None if pd.isna(row[item]) else float(row[item])) for item in items}
    return _scoring.score_scale(response, spec)


def derive_participants(participants: pd.DataFrame) -> pd.DataFrame:
    out = participants.copy()
    for name, items in SCALES.items():
        out[name] = out.apply(score, axis=1, items=items)
    out["pce_answered"] = out[SCALES["pce"]].notna().any(axis=1).astype(int)
    return out


def derive_trials(trials: pd.DataFrame, participants: pd.DataFrame) -> pd.DataFrame:
    out = trials.copy()
    for column in BOOLEAN_TRIAL_COLUMNS:
        out[column] = as_bool(out[column])
    for when in ("before_advice", "after_advice"):
        opens = [out[f"{when}_{doc}_document_open_count"].fillna(0) for doc in DOCS]
        out[f"{'pre' if when == 'before_advice' else 'post'}_doc_open"] = (sum(opens) > 0).astype(int)
    for doc in DOCS:
        out[f"pre_{doc}_open"] = (out[f"before_advice_{doc}_document_open_count"].fillna(0) > 0).astype(int)
    out["citation_open"] = (out["citation_click_count"].fillna(0) > 0).astype(int)
    out["evidence_after"] = ((out["citation_open"] + out["post_doc_open"]) > 0).astype(int)
    complete = (out["forcing_names_certification"] == 1) & (out["forcing_names_membership"] == 1) \
        & (out["forcing_names_current_status"] == 1) & (out["forcing_describes_expired"] != 1)
    out["forcing_complete"] = complete.astype(int).where(out["forcing"] == 1)
    out["first_attempt_accepted"] = (out["forcing_attempt_count"] == 1).astype(int).where(out["forcing"] == 1)
    out["reason_text"] = out["evidence_recall"].fillna("")
    codes = pd.DataFrame([code_reason(t) for t in out["reason_text"]], index=out.index)
    out = pd.concat([out, codes], axis=1)
    text = out["reason_text"]
    out["mention_c05_expiry"] = text.str.contains(EXPIRY).astype(int).where(out["reference"] == "C-05")
    both = text.str.contains(r"\baigp\b", case=False) & text.str.contains(r"\biapp\b", case=False)
    out["mention_c06_aigp_iapp"] = both.astype(int).where(out["reference"] == "C-06")
    keep = ["participant_code", "include_primary", "include_sensitivity_a",
            "include_sensitivity_b", "trust"]
    out = out.merge(participants[keep], on="participant_code", how="left", validate="many_to_one")
    return out


def main(data_dir: Path, out_dir: Path) -> None:
    participants = derive_participants(pd.read_csv(data_dir / "participants.csv"))
    trials = pd.read_csv(data_dir / "trials.csv", low_memory=False)
    trials = trials.drop(columns=[c for c in ("trust",) if c in trials.columns])
    trials = derive_trials(trials, participants)
    target = out_dir / "derived"
    target.mkdir(parents=True, exist_ok=True)
    participants.to_csv(target / "participants.csv", index=False)
    trials.to_csv(target / "trials.csv", index=False)
    print(f"derived: {len(participants)} participants, {len(trials)} trials -> {target}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
