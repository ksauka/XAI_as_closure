"""Write the frozen Study 2 analysis population with scored post-task measures.

Participant-level output stays in the private dated export. This script reuses
the Qualtrics mapping and scale-scoring rules used by analysis/build_tables.py.
"""

from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--export", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    sys.path.insert(0, str(args.root / "analysis"))
    sys.path.insert(0, str(args.root / "analysis" / "study2"))
    import build_tables as bt  # noqa: PLC0415
    from scale_scoring import score_scale  # noqa: PLC0415

    paths = sorted(glob.glob(str(Path.home() / ".local/share/xai-as-closure/qualtrics/study2/*.csv")))
    if not paths:
        raise SystemExit("No Study 2 Qualtrics exports found")

    qualtrics = bt.load_qualtrics_s2([Path(path) for path in paths])
    participants = pd.read_csv(args.export / "study2_analysis_data/participants.csv")
    roster = pd.read_csv(args.export / "study2_analysis_data/inclusion_roster.csv", dtype=str)
    roster["include_primary"] = roster["include_primary"].str.lower().eq("true")
    participants = participants.merge(qualtrics, on="prolific_pid", how="left")
    participants = participants.merge(roster[["session_id", "include_primary"]], on="session_id", how="left")
    participants = participants[participants["include_primary"]].copy()

    spec = json.loads(
        (
            args.root
            / "study_CHI/manifests/study2/STUDY2_OPERATIONAL_SPEC.json"
        ).read_text(encoding="utf-8")
    )
    scales = spec["questionnaire"]["scales"]
    for name in ("PPBE", "ANT", "TRUST", "PCE"):
        frozen = {**scales[name], "status": "frozen"}
        participants[name] = participants.apply(
            lambda row: score_scale(
                {key: (None if pd.isna(value) else value) for key, value in row.items()}, frozen
            ),
            axis=1,
        )

    keep = [
        "session_id",
        "condition_id",
        "explanation_present",
        "anthropomorphic",
        "forcing",
        "PPBE",
        "ANT",
        "TRUST",
        "PCE",
        "TRUST_PROPENSITY_1",
        "LLM_FREQUENCY_1",
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    participants[keep].to_csv(args.output, index=False)
    print(f"Wrote {len(participants)} participants to {args.output}")


if __name__ == "__main__":
    main()

