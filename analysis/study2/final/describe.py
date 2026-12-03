"""Study 2 final descriptive tables (specification sections 5 and 6, agency excluded).

Reads DERIVED_DIR/participants.csv and trials.csv (derive.py) and writes aggregate
CSV tables to OUT_DIR/descriptives/. The blind hand-coding sample of reasons is
participant-level text, so it is written beside the derived data, not to OUT_DIR. Unless a table says otherwise it uses the primary
population. Flow and attention tables use every participant.

Usage:
    python analysis/study2/final/describe.py DERIVED_DIR OUT_DIR
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HAND_CODING_SEED = 20261203
CONDITIONS = [f"P{e}_A{a}_F{f}" for e in (0, 1) for a in (0, 1) for f in (0, 1)]


def rate(series: pd.Series) -> float:
    values = series.dropna()
    return round(float(values.mean()), 4) if len(values) else np.nan


def summary(group: pd.DataFrame, column: str) -> dict:
    values = group[column].dropna()
    return {"n": len(values), "mean": round(values.mean(), 3) if len(values) else np.nan,
            "sd": round(values.std(), 3) if len(values) > 1 else np.nan}


def flow(p: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (phase, cond), g in p.groupby(["phase", "condition_id"]):
        rows.append({"phase": phase, "condition_id": cond, "started": len(g),
                     "completed": int(g["include_sensitivity_b"].sum()),
                     "linked": int(g["include_sensitivity_a"].sum()),
                     "attention_pass": int(g["include_primary"].sum())})
    table = pd.DataFrame(rows)
    total = table.groupby("condition_id", as_index=False)[["started", "completed", "linked", "attention_pass"]].sum()
    total.insert(0, "phase", "both")
    return pd.concat([table, total], ignore_index=True)


def attention_by_phase(p: pd.DataFrame) -> pd.DataFrame:
    linked = p[p["include_sensitivity_a"] == 1]
    return linked.groupby("phase").agg(linked=("participant_code", "size"),
                                       failed=("attention_pass", lambda s: int((s == 0).sum()))) \
        .assign(fail_rate=lambda d: (d["failed"] / d["linked"]).round(4)).reset_index()


def demographics(pp: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in ("age_range", "gender", "education", "employment"):
        for level, g in pp.groupby(pp[column].fillna("Not reported")):
            row = {"variable": column, "level": level, "n": len(g), "percent": round(100 * len(g) / len(pp), 1)}
            row |= {cond: int((g["condition_id"] == cond).sum()) for cond in CONDITIONS}
            rows.append(row)
    for column in ("trust_propensity", "llm_frequency"):
        s = summary(pp, column)
        rows.append({"variable": column, "level": "mean (sd)", "n": s["n"],
                     "percent": f"{s['mean']} ({s['sd']})"})
    return pd.DataFrame(rows)


def by_profile(t: pd.DataFrame) -> pd.DataFrame:
    return t.groupby("reference").agg(trials=("participant_code", "size"),
                                      unaided_accuracy=("unaided_correct", rate),
                                      final_accuracy=("aided_correct", rate)).reset_index()


def diagnostic_by_condition(t: pd.DataFrame) -> pd.DataFrame:
    d = t[t["diagnostic_disagreement"] == 1]
    return d.groupby(["condition_id", "reliance_direction"]).agg(
        trials=("participant_code", "size"), participants=("participant_code", "nunique"),
        appropriate_reliance=("appropriate_reliance", rate)).reset_index()


def scales_by_condition(pp: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for factor in ("condition_id", "explanation", "anthropomorphic", "forcing"):
        for level, g in pp.groupby(factor):
            for scale in ("ppbe", "ant", "trust"):
                rows.append({"grouping": factor, "level": level, "scale": scale} | summary(g, scale))
    return pd.DataFrame(rows)


def pce(pp: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (answered, forcing), g in pp.groupby(["pce_answered", "forcing"]):
        rows.append({"questionnaire_with_pce": answered, "forcing": forcing} | summary(g, "pce"))
    return pd.DataFrame(rows)


def forcing_implementation(t: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for position, g in t[t["forcing"] == 1].groupby("trial_position"):
        rows.append({"trial_position": position, "trials": len(g),
                     "first_attempt_accepted": rate(g["first_attempt_accepted"]),
                     "complete_reentry": rate(g["forcing_complete"]),
                     "reentry_seconds_median": round(g["forcing_elapsed_seconds"].median(), 1)})
    return pd.DataFrame(rows)


def documents(t: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (forcing, explanation), g in t.groupby(["forcing", "explanation_present"]):
        row = {"forcing": forcing, "explanation": explanation, "trials": len(g),
               "doc_open_before_advice": rate(g["pre_doc_open"]),
               "doc_open_after_advice": rate(g["post_doc_open"]),
               "citation_open": rate(g["citation_open"])}
        row |= {f"before_advice_{d}_open": rate(g[f"pre_{d}_open"]) for d in ("cv", "role", "policy")}
        rows.append(row)
    return pd.DataFrame(rows)


def reason_codes(t: pd.DataFrame) -> pd.DataFrame:
    reasons = t[t["reason_text"].fillna("").str.strip() != ""]
    subsets = {"all_trials": reasons,
               "ai_wrong_disagreement": reasons[(reasons["diagnostic_disagreement"] == 1)
                                                & (reasons["reliance_direction"] == "self")]}
    rows = []
    for name, d in subsets.items():
        for e, g in d.groupby("explanation_present"):
            rows.append({"subset": name, "explanation": e, "reasons": len(g),
                         "ai_referenced": rate(g["reason_ai"]),
                         "evidence_referenced": rate(g["reason_evidence"]),
                         "own_judgement": rate(g["reason_own"])})
    return pd.DataFrame(rows)


def hand_coding(t: pd.DataFrame, out: Path) -> pd.DataFrame:
    """Blind 10% sample for the researcher; kappa once the coded file is returned."""
    reasons = t[t["reason_text"].fillna("").str.strip() != ""].reset_index(drop=True)
    reasons["reason_id"] = [f"R{i:05d}" for i in range(len(reasons))]
    sample_path = out / "hand_coding_sample.csv"
    coded_path = out / "hand_coding_completed.csv"
    sample = reasons.sample(frac=0.10, random_state=HAND_CODING_SEED)[["reason_id", "reason_text"]]
    if not sample_path.exists():
        sample.assign(ai_referenced="", evidence_referenced="", own_judgement="").to_csv(sample_path, index=False)
    if not coded_path.exists():
        return pd.DataFrame([{"status": f"waiting for {coded_path.name} ({len(sample)} reasons to code)"}])
    coded = pd.read_csv(coded_path).merge(reasons, on="reason_id")
    rows = []
    for human, machine in (("ai_referenced", "reason_ai"), ("evidence_referenced", "reason_evidence"),
                           ("own_judgement", "reason_own")):
        a, b = coded[human].astype(int), coded[machine].astype(int)
        po = (a == b).mean()
        pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
        rows.append({"label": human, "n": len(coded), "agreement": round(po, 3),
                     "cohen_kappa": round((po - pe) / (1 - pe), 3) if pe < 1 else np.nan})
    return pd.DataFrame(rows)


def keepers_switchers(t: pd.DataFrame) -> pd.DataFrame:
    d = t[(t["explanation_present"] == 1) & (t["diagnostic_disagreement"] == 1) & (t["reliance_direction"] == "self")]
    return d.groupby("correct_self_reliance").agg(
        trials=("participant_code", "size"), citation_open=("citation_open", rate),
        any_evidence_after=("evidence_after", rate),
        transitions_after_mean=("after_advice_document_transition_count", "mean"),
        advice_to_decision_seconds_median=("recommendation_dwell_seconds", "median")) \
        .reset_index().rename(columns={"correct_self_reliance": "kept_correct_judgement"})


def confirmed_errors(t: pd.DataFrame) -> pd.DataFrame:
    agree = t[t["diagnostic_disagreement"] == 0]
    sets = {"both_wrong": agree[agree["ai_correct"] == 0], "both_right": agree[agree["ai_correct"] == 1]}
    rows = []
    for name, d in sets.items():
        for e, g in d.groupby("explanation_present"):
            rows.append({"agreement_trials": name, "explanation": e, "trials": len(g),
                         "final_correct": rate(g["aided_correct"]),
                         "evidence_after": rate(g["evidence_after"]),
                         "confidence_change_mean": round(g["confidence_change"].mean(), 2)})
    return pd.DataFrame(rows)


def confidence(t: pd.DataFrame) -> pd.DataFrame:
    wrong = t[t["ai_correct"] == 0]
    rows = []
    for e, g in wrong.groupby("explanation_present"):
        switched = g[(g["reliance_direction"] == "self") & (g["correct_self_reliance"] == 0)]
        right = g.loc[g["aided_correct"] == 1, "aided_confidence"]
        wrong_final = g.loc[g["aided_correct"] == 0, "aided_confidence"]
        rows.append({"explanation": e, "switched_to_incorrect": len(switched),
                     "final_confidence_after_switch": round(switched["aided_confidence"].mean(), 2),
                     "confidence_correct_final": round(right.mean(), 2),
                     "confidence_incorrect_final": round(wrong_final.mean(), 2),
                     "separation": round(right.mean() - wrong_final.mean(), 2)})
    return pd.DataFrame(rows)


def position_split(t: pd.DataFrame) -> pd.DataFrame:
    d = t[(t["diagnostic_disagreement"] == 1) & (t["reliance_direction"] == "self")].copy()
    d["positions"] = np.where(d["trial_position"] <= 3, "1-3", "4-6")
    return d.groupby(["positions", "explanation_present"]).agg(
        trials=("participant_code", "size"), correct_self_reliance=("correct_self_reliance", rate)).reset_index()


def participant_reliance(t: pd.DataFrame) -> pd.DataFrame:
    d = t[t["diagnostic_disagreement"] == 1]
    self_rate = d[d["reliance_direction"] == "self"].groupby("participant_code")["correct_self_reliance"].mean()
    ai_rate = d[d["reliance_direction"] == "ai"].groupby("participant_code")["correct_ai_reliance"].mean()
    wrong_follow = t[t["ai_correct"] == 0].groupby("participant_code")["followed_ai"].mean()
    return pd.DataFrame({"self_rate": self_rate, "ai_rate": ai_rate, "wrong_followed": wrong_follow})


def evidence(t: pd.DataFrame, pp: pd.DataFrame) -> pd.DataFrame:
    expl = t[t["explanation_present"] == 1]
    opened = expl.groupby("participant_code")["citation_open"].max()
    never = opened[opened == 0].index
    ppbe = pp.set_index("participant_code")["ppbe"]
    rows = [{"measure": "citation opened, explanation trials", "value": rate(expl["citation_open"]), "n": len(expl)},
            {"measure": "explanation participants who never opened a citation", "value": len(never), "n": len(opened)},
            {"measure": "PPBE, never opened a citation", "value": round(ppbe.reindex(never).mean(), 3), "n": len(never)},
            {"measure": "PPBE, opened at least one citation", "value": round(ppbe.reindex(opened[opened == 1].index).mean(), 3),
             "n": int((opened == 1).sum())}]
    for column, ref in (("mention_c05_expiry", "C-05"), ("mention_c06_aigp_iapp", "C-06")):
        for (cond, decision), g in t[t["reference"] == ref].groupby(["condition_id", "aided_decision"]):
            rows.append({"measure": f"{column} | {cond} | final {decision}", "value": rate(g[column]), "n": len(g)})
    return pd.DataFrame(rows)


def correlations(pp: pd.DataFrame, rel: pd.DataFrame) -> pd.DataFrame:
    joined = pp.set_index("participant_code")[["trust", "ppbe"]].join(rel["wrong_followed"], how="inner").dropna()
    rows = []
    for scale in ("trust", "ppbe"):
        rho, p = stats.spearmanr(joined[scale], joined["wrong_followed"])
        rows.append({"scale": scale, "with": "share of incorrect advice followed",
                     "spearman_rho": round(rho, 3), "p": p, "n": len(joined)})
    return pd.DataFrame(rows)


def patterns(rel: pd.DataFrame, pp: pd.DataFrame) -> pd.DataFrame:
    both = rel.dropna(subset=["self_rate", "ai_rate"]).join(pp.set_index("participant_code")["explanation"])
    pattern = np.select([(both.self_rate == 0) & (both.ai_rate == 1), (both.self_rate == 1) & (both.ai_rate == 0),
                         (both.self_rate == 1) & (both.ai_rate == 1)],
                        ["followed_ai_both_directions", "resisted_ai_both_directions", "appropriate_both"], "mixed")
    return both.assign(pattern=pattern).groupby(["explanation", "pattern"]).size().rename("participants").reset_index()


def main(derived: Path, out_dir: Path) -> None:
    p = pd.read_csv(derived / "participants.csv")
    t = pd.read_csv(derived / "trials.csv", low_memory=False)
    private = derived.parent / "hand_coding"
    private.mkdir(parents=True, exist_ok=True)
    pp, tp = p[p["include_primary"] == 1], t[t["include_primary"] == 1]
    target = out_dir / "descriptives"
    target.mkdir(parents=True, exist_ok=True)
    rel = participant_reliance(tp)
    tables = {
        "flow_by_phase_and_condition": flow(p),
        "attention_by_phase": attention_by_phase(p),
        "demographics": demographics(pp),
        "accuracy_by_profile": by_profile(tp),
        "diagnostic_trials_by_condition": diagnostic_by_condition(tp),
        "perception_scales_by_condition": scales_by_condition(pp),
        "pce_by_version_and_forcing": pce(p[p["include_sensitivity_a"] == 1]),
        "forcing_implementation_by_position": forcing_implementation(tp),
        "documents_and_citations": documents(tp),
        "x6_2_reason_codes": reason_codes(tp),
        "x6_2_hand_coding_kappa": hand_coding(tp, private),
        "x6_3_keepers_switchers": keepers_switchers(tp),
        "x6_4_agreement_trials": confirmed_errors(tp),
        "x6_5_confidence": confidence(tp),
        "x6_6_position_split": position_split(tp),
        "x6_7_evidence": evidence(tp, pp),
        "x6_8_correlations": correlations(pp, rel),
        "x6_9_response_patterns": patterns(rel, pp),
    }
    for name, table in tables.items():
        table.to_csv(target / f"{name}.csv", index=False)
    print(f"{len(tables)} descriptive tables -> {target}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
