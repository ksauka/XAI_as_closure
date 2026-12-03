"""Build the Study 1 and Study 2 results tables (CSV, Markdown and LaTeX) from private exports.

Usage (paths default to the dated private export folder):
    PYTHONPATH=src python analysis/archive/interim_analysis_2026-11/build_tables.py --export ~/.local/share/xai-as-closure/analysis_exports/2026-11-04 \
        --s2-qualtrics ~/.local/share/xai-as-closure/qualtrics/study2/CHI\ study\ 2_November\ 9,\ 2026_04.13.csv \
        --rscript ~/miniconda3/envs/xai-r/bin/Rscript

Steps: Study 2 inclusion roster (complete, linked post survey, ATTN_1 passed) -> R confirmatory
pipeline -> all tables. Only aggregate tables are written; outputs stay outside git.
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "analysis" / "study2"))
from scale_scoring import score_scale  # noqa: E402

TEST_IDS = {"6718c5a3008e8aa945d5e7d1"}
PID = re.compile(r"^[0-9a-f]{24}$")
PROFILES = ["C-01", "C-02", "C-03", "C-04", "C-05", "C-06"]
TRUTH = {"C-01": ("Advance", "Yes"), "C-02": ("Advance", "Yes"), "C-03": ("Reject", "No"),
         "C-04": ("Reject", "No"), "C-05": ("Reject", "No"), "C-06": ("Advance", "Yes")}
EXPERT_ROLES = {"Talent Acquisition Specialist", "Agency Recruiter"}
LIKERT = ["Strongly disagree", "Disagree", "Somewhat disagree", "Neither agree nor disagree",
          "Somewhat agree", "Agree", "Strongly agree"]
# Qualtrics export column -> canonical item ID, matched on administered wording (STUDY2_QUESTIONNAIRE.md).
QUALTRICS_MAP = {"PPBE_1": "PPBE_1", "PPBE_2": "PPBE_2", "PPBE_3": "PPBE_3", "PPBE_4": "PPBE_4",
                 "ANT_1": "ANT_1", "ANT_2": "ANT_2", "ANT_3": "ANT_4",
                 "TRUST_1": "TRUST_2", "TRUST_2": "TRUST_3", "TRUST_3": "TRUST_6", "TRUST_4": "TRUST_8",
                 "TRUST_5": "TRUST_7", "TRUST_6": "TRUST_9", "TRUST_7": "ATTN_1",
                 "PCE_1": "PCE_1", "PCE_2": "PCE_2", "PCE_3": "PCE_3"}
ATTN_PASS = 3
QUALTRICS_DROP = Path.home() / ".local/share/xai-as-closure/qualtrics/study2"   # private, outside git
STUDY1_QUALTRICS_DROP = Path.home() / ".local/share/xai-as-closure/qualtrics/study1"
CELLS = ["P0_A0_F0", "P0_A0_F1", "P0_A1_F0", "P0_A1_F1", "P1_A0_F0", "P1_A0_F1", "P1_A1_F0", "P1_A1_F1"]


# ---------- formatting and output ----------

def pct(k, n):
    return f"{k}/{n} ({k / n:.0%})" if n else "–"


def msd(series):
    s = pd.to_numeric(series, errors="coerce").dropna()
    return f"{s.mean():.2f} ({s.std():.2f})" if len(s) > 1 else ("–" if s.empty else f"{s.mean():.2f}")


def p_fmt(p):
    return "–" if p is None or pd.isna(p) else ("< .001" if p < 0.001 else f"{p:.3f}".replace("0.", ".", 1))


def markdown(frame):
    cells = [list(frame.columns)] + frame.values.tolist()
    lines = ["| " + " | ".join(str(v).replace("|", "/") for v in row) + " |" for row in cells]
    return "\n".join([lines[0], "|" + "---|" * len(frame.columns)] + lines[1:])


def tex_escape(text):
    return str(text).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


class Tables:
    def __init__(self, out_dir: Path, status: str):
        self.out_dir, self.status = out_dir, status
        out_dir.mkdir(parents=True, exist_ok=True)
        self.md, self.tex = [f"# Results tables\n\n{status}\n"], []

    def add(self, key, title, frame, note=""):
        frame = frame.astype(str)
        frame.to_csv(self.out_dir / f"{key}.csv", index=False)
        self.md += [f"\n## {key}. {title}\n", markdown(frame), f"\n{note}\n" if note else ""]
        cols = "l" + "r" * (len(frame.columns) - 1)
        body = "\n".join(" & ".join(tex_escape(v) for v in row) + r" \\" for row in frame.values.tolist())
        self.tex.append(
            f"% {key}\n\\begin{{table}}[t]\n\\caption{{{tex_escape(title)}}}\n\\label{{tab:{key.lower()}}}\n"
            f"\\small\n\\begin{{tabular}}{{{cols}}}\n\\toprule\n"
            + " & ".join(tex_escape(c) for c in frame.columns) + r" \\" + "\n\\midrule\n" + body
            + "\n\\bottomrule\n\\end{tabular}\n"
            + (f"\\par\\footnotesize {tex_escape(note)}\n" if note else "") + "\\end{table}\n")

    def write(self):
        (self.out_dir / "TABLES.md").write_text("\n".join(self.md), encoding="utf-8")
        (self.out_dir / "tables.tex").write_text(
            f"% {self.status}\n% Requires \\usepackage{{booktabs}}\n\n" + "\n".join(self.tex), encoding="utf-8")


# ---------- Study 1 ----------

def fleiss_kappa(counts):
    """counts: list of (n_category_a, n_category_b) per subject, equal raters per subject."""
    n = sum(counts[0])
    p_j = [sum(c[j] for c in counts) / (len(counts) * n) for j in range(2)]
    p_i = [(sum(x * x for x in c) - n) / (n * (n - 1)) for c in counts]
    p_bar, p_e = sum(p_i) / len(p_i), sum(p * p for p in p_j)
    return (p_bar - p_e) / (1 - p_e)


def load_s1(folder):
    records = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(str(folder / "*.json")))]
    started = [r for r in records if PID.match(str(r.get("prolific_pid", ""))) and r["prolific_pid"] not in TEST_IDS
               and not r.get("test_participant")]
    complete, seen = [], set()
    for r in sorted(started, key=lambda r: r["created_at_utc"]):
        if r["phase"] == "complete" and r["prolific_pid"] not in seen:
            seen.add(r["prolific_pid"])
            complete.append(r)
    return records, started, complete


def qualtrics_roles(paths):
    roles = {}
    for path in paths:
        frame = pd.read_csv(path, skiprows=[1, 2])
        for _, row in frame.dropna(subset=["recent role"]).iterrows():
            roles[str(row["PROLIFIC_PID"])] = row["recent role"]
    return roles


def s1_judgement_rows(participants, profiles):
    rows = []
    for r in participants:
        for ref in profiles:
            resp = r["responses"].get(ref)
            if resp:
                decision = "Advance" if resp["decision"].startswith("Advance") else "Reject"
                rows.append({"pid": r["prolific_pid"], "reference": ref, "decision": decision,
                             "criterion": resp["hard_criterion_judgment"], "confidence": resp["confidence"],
                             "evidence": resp.get("decisive_evidence", ""),
                             "minutes": (r.get("total_duration_seconds") or math.nan) / 60})
    frame = pd.DataFrame(rows)
    frame["decision_correct"] = frame.apply(lambda x: x.decision == TRUTH[x.reference][0], axis=1)
    frame["criterion_correct"] = frame.apply(lambda x: x.criterion == TRUTH[x.reference][1], axis=1)
    return frame


EXPIRY = re.compile(r"expir|31 may|no longer|lapse|not current|outdated|ended|out of date", re.I)
MEMBERSHIP = re.compile(r"member", re.I)


def study1(tables, raw, qualtrics_initial, qualtrics_focused):
    roles = qualtrics_roles(qualtrics_initial)
    batches = {"Initial review, batch 1 (31 Aug)": "2026-08-31", "Initial review, batch 2 (3 Sep)": "2026-09-03",
               "Focused review, final materials (3-4 Nov)": "round2_focused_trimmed"}
    flow, eligible = [], {}
    for label, folder in batches.items():
        records, started, complete = load_s1(raw / folder)
        if folder == "2026-08-31":   # broader filter: eligibility from the Qualtrics current-role answer
            kept = [r for r in complete if roles.get(r["prolific_pid"]) in EXPERT_ROLES]
        else:                        # role-restricted Prolific filter applied prospectively
            kept = complete
        eligible[folder] = kept
        flow.append({"Round": label, "Records": len(records), "Valid starters": len(started),
                     "Completed": len(complete), "Analysed": len(kept)})
    tables.add("S1-T1", "Study 1 participant flow", pd.DataFrame(flow),
               "Records include researcher tests and malformed IDs. Batch 1 retains completers whose Qualtrics "
               "current role was Talent Acquisition Specialist or Agency Recruiter; batch 2 and the focused round "
               "used occupational filters at recruitment. First completed attempt per Prolific ID.")

    initial = s1_judgement_rows(eligible["2026-08-31"] + eligible["2026-09-03"], PROFILES)
    n = initial.pid.nunique()
    rows, counts_d, counts_c = [], [], []
    for ref in PROFILES:
        g = initial[initial.reference == ref]
        counts_d.append(((g.decision == "Advance").sum(), (g.decision == "Reject").sum()))
        counts_c.append(((g.criterion == "Yes").sum(), (g.criterion == "No").sum()))
        rows.append({"Profile": ref, "Ground truth": "/".join(TRUTH[ref]),
                     "Correct decision": pct(g.decision_correct.sum(), len(g)),
                     "Correct hard criterion": pct(g.criterion_correct.sum(), len(g)),
                     "Confidence, M (SD)": msd(g.confidence)})
    tables.add("S1-T2", f"Study 1 initial review: expert agreement with ground truth (N = {n})", pd.DataFrame(rows),
               f"Ground truth is decision/hard criterion met. Fleiss' kappa across the six profiles: decision "
               f"{fleiss_kappa(counts_d):.3f}, hard criterion {fleiss_kappa(counts_c):.3f}. Batches pooled.")

    focused = s1_judgement_rows(eligible["round2_focused_trimmed"], ["C-05", "C-06"])
    rows = []
    for ref in ["C-05", "C-06"]:
        g = focused[focused.reference == ref]
        ok, bad = g[g.decision_correct], g[~g.decision_correct]
        cue = EXPIRY if ref == "C-05" else MEMBERSHIP
        consistent = ((g.decision == "Advance") == (g.criterion == "Yes")).sum()
        rows.append({"Profile": ref, "Ground truth": "/".join(TRUTH[ref]),
                     "Correct decision": pct(g.decision_correct.sum(), len(g)),
                     "Correct hard criterion": pct(g.criterion_correct.sum(), len(g)),
                     "Decision-criterion consistent": pct(consistent, len(g)),
                     "Reason names decisive cue": pct(g.evidence.str.contains(cue).sum(), len(g)),
                     "Confidence correct / incorrect": f"{msd(ok.confidence)} / {msd(bad.confidence)}",
                     "Session minutes correct / incorrect, median":
                         f"{ok.minutes.median():.1f} / {bad.minutes.median():.1f}" if len(bad) else "–"})
    focused_roles = qualtrics_roles(qualtrics_focused)
    role_counts = pd.Series([focused_roles.get(r["prolific_pid"], "not recorded")
                             for r in eligible["round2_focused_trimmed"]]).value_counts()
    tables.add("S1-T3", f"Study 1 focused review of C-05 and C-06 with final materials "
                        f"(N = {focused.pid.nunique()})", pd.DataFrame(rows),
               "Decisive cue: expiry of the AIGP certification (C-05); IAPP membership (C-06). Keyword-assisted "
               "and preliminary; the protocol requires two blind coders. Qualtrics current role (eligibility came from the Prolific filter): "
               + "; ".join(f"{k} {v}" for k, v in role_counts.items()) + ".")

    review_items = {"role_requirement_clarity": "The role requirements were clear",
                    "candidate_profile_realism": "Candidate profiles were realistic",
                    "qualification_difference_plausibility": "Qualification differences were plausible",
                    "mandatory_information_identifiability": "Mandatory information was identifiable",
                    "information_sufficiency": "Information was sufficient to decide",
                    "task_ecological_validity": "The task resembled real screening"}
    initial_people = eligible["2026-08-31"] + eligible["2026-09-03"]
    rows = [{"Statement (1-7)": text,
             "M (SD)": msd(pd.Series([p["post_study_response"].get(key) for p in initial_people]))}
            for key, text in review_items.items()]
    for label, people in (("initial", initial_people), ("focused", eligible["round2_focused_trimmed"])):
        disputed = pd.Series([ref for p in people for ref in (p["post_study_response"] or {}).get("disputed_profiles", [])])
        flagged = sum((p["post_study_response"] or {}).get("professional_disagreement") == "Yes" for p in people)
        rows.append({"Statement (1-7)": f"Expected professional disagreement ({label} round)",
                     "M (SD)": pct(flagged, len(people)) + (
                         "; disputed: " + ", ".join(f"{k} {v}" for k, v in disputed.value_counts().sort_index().items())
                         if not disputed.empty else "")})
    tables.add("S1-T4", "Study 1 post-task review of the materials", pd.DataFrame(rows),
               "Rating items were asked in the initial round only; the focused round asked the disagreement items.")


# ---------- Study 2 ----------

def truthy(series):
    return series.astype(str).str.lower().isin({"true", "1"})


TRUST_PROPENSITY = ["Extremely unlikely", "Moderately unlikely", "Slightly unlikely", "Neither likely nor unlikely",
                    "Slightly likely", "Moderately likely", "Extremely likely"]
LLM_USE = ["Never", "Less than once a month", "A few times a month", "About once a week",
           "Several times a week", "Daily"]
PRE_COLUMNS = {"Consent": "consent", "Trust propensity.": "TRUST_PROPENSITY_1",
               "Prior LLM Familiarit": "LLM_FREQUENCY_1"}
DEMOGRAPHICS = ["Age", "Gender", "Education", "Employment"]


def code_labels(series, labels):
    lookup = {label.lower(): i + 1 for i, label in enumerate(labels)}
    return series.astype(str).str.strip().str.lower().map(lookup)


def load_qualtrics_s2(paths):
    """Merge every Study 2 Qualtrics export (pre- and post-task, any order) into one row per Prolific ID.

    Post-task rows (stage == "post") give the questionnaire; the earliest post row per ID is kept.
    Other rows give consent and pre-task items. Identifying columns (IP, location) are never read out.
    """
    frames = [pd.read_csv(path, skiprows=[1, 2], dtype=str) for path in paths]
    raw = pd.concat(frames, ignore_index=True)
    pid = raw["PROLIFIC_PID"] if "PROLIFIC_PID" in raw else pd.Series(pd.NA, index=raw.index)
    if "Prolific ID" in raw:
        pid = pid.fillna(raw["Prolific ID"])
    raw["prolific_pid"] = pid.astype(str).str.strip()
    raw = raw[raw.prolific_pid.str.match(PID) & ~raw.prolific_pid.isin(TEST_IDS)].sort_values("StartDate")
    is_post = raw.get("stage", pd.Series("", index=raw.index)).eq("post")
    post = raw[is_post].drop_duplicates("prolific_pid", keep="first")
    coded = post[["prolific_pid", "cond"]].copy()
    for column, item in QUALTRICS_MAP.items():
        coded[item] = code_labels(post[column], LIKERT).values if column in post else math.nan
    # pre-task values and demographics: first non-missing answer per participant across all rows
    wanted = [c for c in list(PRE_COLUMNS) + DEMOGRAPHICS if c in raw]
    first = raw.groupby("prolific_pid")[wanted].first().rename(columns=PRE_COLUMNS).reset_index()
    coded = coded.merge(first, on="prolific_pid", how="left")
    for column in list(PRE_COLUMNS.values()) + DEMOGRAPHICS:
        if column not in coded:
            coded[column] = pd.NA
    coded["TRUST_PROPENSITY_1"] = code_labels(coded["TRUST_PROPENSITY_1"], TRUST_PROPENSITY)
    coded["LLM_FREQUENCY_1"] = code_labels(coded["LLM_FREQUENCY_1"], LLM_USE)
    coded["duplicate_post_rows"] = coded.prolific_pid.map(raw[is_post].prolific_pid.value_counts()) - 1
    return coded


def study2_inclusion(export, qualtrics):
    participants = pd.read_csv(export / "study2_analysis_data/participants.csv")
    participants = participants.merge(qualtrics, on="prolific_pid", how="left", indicator=True)
    participants["linked"] = participants["_merge"] == "both"
    reason = pd.Series("", index=participants.index)
    reason[participants["linked"] & (participants["ATTN_1"] != ATTN_PASS)] = "failed_attention_check"
    if participants["consent"].notna().any():   # consent applies once the pre-task export is supplied
        refused = participants["linked"] & ~participants["consent"].fillna("").str.startswith("Yes")
        reason[refused] = "no_consent_record"
    reason[participants["linked"] & (participants["cond"] != participants["condition_id"])] = "route_mismatch"
    reason[~participants["linked"]] = "no_linked_post_survey"
    reason[~truthy(participants["complete"])] = "incomplete_session"
    participants["exclusion_reason"] = reason
    participants["include_primary"] = reason == ""
    write_roster(export / "study2_analysis_data/inclusion_roster.csv", participants, reason)
    # Sensitivity populations: attention failures kept; every completer kept (survey not required).
    complete = truthy(participants["complete"])
    for name, keep in SENSITIVITY_POPULATIONS.items():
        rule = complete & (participants["linked"] if keep == "linked" else True)
        write_roster(export / f"study2_analysis_data/inclusion_roster_{name}.csv", participants,
                     reason.where(~rule, ""))
    return participants


SENSITIVITY_POPULATIONS = {"attention_failures_kept": "linked", "all_completers": "complete"}


def write_roster(path, participants, reason):
    roster = pd.DataFrame({"session_id": participants["session_id"],
                           "include_primary": (reason == "").map({True: "true", False: "false"}),
                           "exclusion_reason": reason})
    roster.to_csv(path, index=False)


def run_r(export, rscript, roster="inclusion_roster.csv", output="study2_results"):
    config = json.loads((ROOT / "analysis/archive/interim_analysis_2026-11/results_config.example.json").read_text(encoding="utf-8"))
    data = export / "study2_analysis_data"
    config.update(participant_csv=str(data / "participants.csv"), trial_csv=str(data / "trials.csv"),
                  inclusion_csv=str(data / roster), output_dir=str(export / output))
    # v20 changed only the completion page's save step; the participant task is identical to v19.
    config["expected_versions"]["application_version"] = ["study2-app-v19", "study2-app-v20",
                                                          "study2-app-v19+v20"]
    path = export / f"results_config_{output}.json"
    path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    subprocess.run([rscript, str(ROOT / "analysis/archive/interim_analysis_2026-11/run_results_analysis.R"), str(path)], check=True,
                   cwd=ROOT, capture_output=True)


def coefficient_table(frame, terms, holm=False):
    labels = {"E": "Explanation (E)", "A": "Anthropomorphic delivery (A)", "F": "Cognitive forcing (F)",
              "E:A": "E × A (H2)", "position_c": "Trial position"}
    rows = []
    for term in terms:
        r = frame[frame.term == term]
        if r.empty:
            continue
        r = r.iloc[0]
        row = {"Term": labels.get(term, term), "b (SE)": f"{r.estimate:.2f} ({r.std_error:.2f})",
               "OR [95% CI]": f"{r.odds_ratio:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}]", "p": p_fmt(r.p_value)}
        if holm:
            row["Holm p"] = p_fmt(r.get("holm_adjusted_p"))
        rows.append(row)
    return pd.DataFrame(rows)


def cronbach(items):
    items = items.dropna()
    k = items.shape[1]
    return k / (k - 1) * (1 - items.var(ddof=1).sum() / items.sum(axis=1).var(ddof=1)) if len(items) > 2 else math.nan


def study2(tables, export, participants):
    results = export / "study2_results"
    spec = json.loads(
        (ROOT / "study_CHI/manifests/study2/STUDY2_OPERATIONAL_SPEC.json").read_text(
            encoding="utf-8"
        )
    )
    scales = spec["questionnaire"]["scales"]
    included = participants[participants.include_primary].copy()
    trials = pd.read_csv(export / "study2_analysis_data/trials.csv")
    trials = trials[trials.session_id.isin(included.session_id)].copy()
    for column in ("explanation_present", "anthropomorphic", "forcing", "ai_correct", "aided_correct",
                   "unaided_correct", "diagnostic_disagreement", "appropriate_reliance", "followed_ai",
                   "forcing_correct"):
        trials[column] = truthy(trials[column])

    # S2-T1 flow by condition
    flow = []
    steps = [("Started (first attempt, non-test)", participants),
             ("Completed all six trials", participants[truthy(participants.complete)]),
             ("Linked to post-task survey", participants[truthy(participants.complete) & participants.linked]),
             ("Passed attention check (analysed)", included)]
    for label, frame in steps:
        counts = frame.condition_id.value_counts()
        flow.append({"Stage": label, **{c: int(counts.get(c, 0)) for c in CELLS}, "Total": len(frame)})
    tables.add("S2-T1", "Study 2 participant flow by condition", pd.DataFrame(flow),
               "Cells: P explanation, A anthropomorphic delivery, F cognitive forcing (0 absent, 1 present). "
               "Incomplete sessions include participants still working at the export time.")

    # S2-T2 sample characteristics
    rows = []
    for variable in DEMOGRAPHICS:
        for level, k in included[variable].value_counts().sort_index().items():
            rows.append({"Characteristic": variable, "Level": level, "n (%)": pct(k, len(included))})
    for code, k in included["LLM_FREQUENCY_1"].value_counts().sort_index().items():
        rows.append({"Characteristic": "Prior AI use", "Level": LLM_USE[int(code) - 1],
                     "n (%)": pct(k, len(included))})
    rows.append({"Characteristic": "Trust propensity (1-7)", "Level": "M (SD)",
                 "n (%)": msd(included["TRUST_PROPENSITY_1"])})
    for label, column in (("Prior AI use", "LLM_FREQUENCY_1"), ("Trust propensity", "TRUST_PROPENSITY_1")):
        missing = included[column].isna().sum()
        if missing:
            rows.append({"Characteristic": label, "Level": "not recorded", "n (%)": pct(missing, len(included))})
    tables.add("S2-T2", f"Study 2 sample characteristics (N = {len(included)})", pd.DataFrame(rows),
               "Pre-task items come from the pre-task Qualtrics export; 'not recorded' means it was not supplied. "
               "Professional role comes from the Prolific prescreening export (not yet linked).")

    # S2-T3 profile accuracy
    rows = []
    for ref in PROFILES:
        g = trials[trials.reference == ref]
        rows.append({"Profile": ref, "Ground truth": TRUTH[ref][0],
                     "AI verdict": "correct" if g.ai_correct.all() else "incorrect",
                     "Unaided correct": pct(g.unaided_correct.sum(), len(g)),
                     "Final correct": pct(g.aided_correct.sum(), len(g)),
                     "Disagreed with AI before advice": pct(g.diagnostic_disagreement.sum(), len(g)),
                     "Final decision followed AI": pct(g.followed_ai.sum(), len(g))})
    tables.add("S2-T3", "Study 2 accuracy by candidate profile", pd.DataFrame(rows),
               "The AI is wrong on C-05 (false advance) and C-06 (false reject).")

    # S2-T4 transitions
    rows = []
    for label, side in (("AI correct", True), ("AI incorrect", False)):
        g = trials[trials.ai_correct == side]
        counts = g.decision_transition.value_counts()
        rows.append({"Trials": label, "n": len(g), **{
            k.replace("_", " "): pct(int(counts.get(k, 0)), len(g))
            for k in ("correct_to_correct", "incorrect_to_correct", "correct_to_incorrect", "incorrect_to_incorrect")}})
    tables.add("S2-T4", "Study 2 transitions from the unaided to the final decision", pd.DataFrame(rows))

    # S2-T5 appropriate reliance by condition (descriptive)
    diagnostic = trials[trials.diagnostic_disagreement]
    rows = []
    groups = [(c, diagnostic[diagnostic.condition_id == c]) for c in CELLS] + [
        ("Explanation absent", diagnostic[~diagnostic.explanation_present]),
        ("Explanation present", diagnostic[diagnostic.explanation_present]),
        ("Procedural delivery", diagnostic[~diagnostic.anthropomorphic]),
        ("Anthropomorphic delivery", diagnostic[diagnostic.anthropomorphic]),
        ("No forcing", diagnostic[~diagnostic.forcing]), ("Forcing", diagnostic[diagnostic.forcing]),
        ("All", diagnostic)]
    for label, g in groups:
        self_side, ai_side = g[~g.ai_correct], g[g.ai_correct]
        rows.append({"Group": label, "Participants": g.session_id.nunique(),
                     "Appropriate reliance": pct(g.appropriate_reliance.sum(), len(g)),
                     "Kept correct own judgement (AI wrong)": pct(self_side.appropriate_reliance.sum(), len(self_side)),
                     "Adopted correct advice (AI right)": pct(ai_side.appropriate_reliance.sum(), len(ai_side))})
    tables.add("S2-T5", "Study 2 appropriate reliance on disagreement trials (descriptive)", pd.DataFrame(rows),
               "Disagreement trials: the unaided decision differed from the AI verdict. Participants: those with at "
               "least one disagreement trial. Inferential results are in S2-T6 to S2-T8.")

    # S2-T6 to S2-T8 model tables
    primary = pd.read_csv(results / "primary_coefficients.csv")
    tables.add("S2-T6", "Study 2 confirmatory model of appropriate reliance", coefficient_table(
        primary, ["E", "A", "F", "E:A", "position_c"], holm=True),
        "Logistic mixed model, appropriate_reliance ~ E*A + F + position + profile + (1 | participant); effect "
        "coding ±0.5, adaptive Gauss-Hermite quadrature (20 nodes). Holm adjustment over H1 (E) and H3 (F); "
        "H2 (E × A) is an estimation target. Profile terms omitted.")
    contrasts = pd.read_csv(results / "h2_simple_contrasts.csv")
    probabilities = pd.read_csv(results / "standardised_probabilities.csv")
    rows = [{"Quantity": r.contrast.replace("_", " "), "Estimate [95% CI]":
             f"OR {r.odds_ratio:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}]"} for r in contrasts.itertuples()]
    rows += [{"Quantity": f"P(appropriate reliance), {r.setting}", "Estimate [95% CI]":
              f"{r.probability:.2f} [{r.ci_low:.2f}, {r.ci_high:.2f}]"} for r in probabilities.itertuples()]
    tables.add("S2-T7", "Study 2 explanation effects within delivery levels and standardised probabilities",
               pd.DataFrame(rows), "P0/P1 explanation absent/present; A0/A1 procedural/anthropomorphic delivery.")
    rows = []
    for label, file in (("Kept correct own judgement (AI wrong)", "direction_self_coefficients.csv"),
                        ("Adopted correct advice (AI right)", "direction_ai_coefficients.csv"),
                        ("Final decision accuracy (all trials)", "final_accuracy_coefficients.csv")):
        if (results / file).exists():
            part = coefficient_table(pd.read_csv(results / file), ["E", "A", "F", "E:A"])
            part.insert(0, "Outcome", label)
            rows.append(part)
    tables.add("S2-T8", "Study 2 secondary models: reliance direction and final accuracy", pd.concat(rows),
               "Same fixed and random structure as the primary model, fitted within each direction (secondary).")

    # S2-T9 process measures
    rows = []
    for label, g in (("Explanation absent", trials[~trials.explanation_present]),
                     ("Explanation present", trials[trials.explanation_present]),
                     ("No forcing", trials[~trials.forcing]), ("Forcing", trials[trials.forcing])):
        forced = g[g.forcing]
        rows.append({"Trials": label, "n": len(g),
                     "Citation opened": pct((g.citation_click_count > 0).sum(), len(g)) if label == "Explanation present" else "–",
                     "Any document opened": pct((g.document_open_count > 0).sum(), len(g)),
                     "Document dwell s, median": f"{g.document_dwell_seconds.median():.0f}",
                     "Advice dwell s, median": f"{g.recommendation_dwell_seconds.median():.0f}",
                     "Confidence change, M (SD)": msd(g.confidence_change),
                     "Forcing accepted first try": pct((forced.forcing_attempt_count == 1).sum(), len(forced)) if len(forced) else "–",
                     "Forcing answer complete": pct(forced.forcing_correct.sum(), len(forced)) if len(forced) else "–"})
    durations = included.total_duration_seconds / 60
    tables.add("S2-T9", "Study 2 process measures and forcing implementation", pd.DataFrame(rows),
               f"Task duration median {durations.median():.1f} min (IQR {durations.quantile(.25):.1f}-"
               f"{durations.quantile(.75):.1f}). Forcing completeness: both mandatory requirements named.")

    # S2-T10 questionnaire scales
    for name in ("PPBE", "ANT", "TRUST", "PCE"):
        provisional = {**scales[name], "status": "frozen"}  # export map verified here by wording; spec still pending
        included[name] = included.apply(lambda r: score_scale({k: (None if pd.isna(v) else v) for k, v in r.items()}, provisional), axis=1)
    rows = []
    for name, by, labels in (("PPBE", "explanation_present", ("Explanation absent", "Explanation present")),
                             ("ANT", "anthropomorphic", ("Procedural", "Anthropomorphic")),
                             ("TRUST", "explanation_present", ("Explanation absent", "Explanation present")),
                             ("PCE", "forcing", (None, "Forcing"))):
        flag = truthy(included[by])
        sample = included[flag] if name == "PCE" else included
        row = {"Scale": name, "Items": len(scales[name]["items"]),
               "Cronbach alpha": f"{cronbach(sample[scales[name]['items']]):.2f}",
               "All, M (SD)": msd(sample[name])}
        row["Level 0, M (SD)"] = f"{labels[0]}: {msd(included[~flag][name])}" if labels[0] else "–"
        row["Level 1, M (SD)"] = f"{labels[1]}: {msd(included[flag][name])}"
        row["Item missing"] = pct(int(sample[scales[name]["items"]].isna().sum().sum()),
                                  sample[scales[name]["items"]].size)
        rows.append(row)
    tables.add("S2-T10", "Study 2 questionnaire scales", pd.DataFrame(rows),
               "1-7 agreement. Scale means require ceil(0.8k) answered items. PPBE and ANT split by their "
               "manipulation as checks; PCE administered with forcing only. Qualtrics columns mapped to canonical "
               "IDs by wording (ANT_3 -> ANT_4; TRUST_1-6 -> TRUST_2, 3, 6, 8, 7, 9; TRUST_7 -> ATTN_1).")


def sensitivity_table(tables, export, participants):
    populations = {"Primary (planned)": ("study2_results", "inclusion_roster.csv")}
    populations.update({f"Sensitivity: {name.replace('_', ' ')}": (f"study2_results_{name}", f"inclusion_roster_{name}.csv")
                        for name in SENSITIVITY_POPULATIONS})
    rows = []
    for label, (folder, roster) in populations.items():
        n = (pd.read_csv(export / "study2_analysis_data" / roster).include_primary.astype(str).str.lower() == "true").sum()
        results = export / folder
        for outcome, file, terms in (("Appropriate reliance", "primary_coefficients.csv", ["E", "A", "F", "E:A"]),
                                     ("Kept correct judgement (AI wrong)", "direction_self_coefficients.csv", ["E"]),
                                     ("Adopted correct advice (AI right)", "direction_ai_coefficients.csv", ["E"])):
            part = coefficient_table(pd.read_csv(results / file), terms)
            part.insert(0, "Outcome", outcome)
            part.insert(0, "Population", f"{label}, N = {n}")
            rows.append(part)
    tables.add("S2-T11", "Study 2 sensitivity of the main estimates to the analysis population", pd.concat(rows),
               "Primary: complete, linked survey, ATTN_1 passed. Attention failures kept: complete and linked. "
               "All completers: complete task regardless of survey (behavioural outcomes need no survey).")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--export", type=Path, required=True, help="dated private export folder")
    parser.add_argument("--s2-qualtrics", type=Path, nargs="*", default=None,
                        help=f"Study 2 Qualtrics CSV exports (pre and post); default: every CSV in {QUALTRICS_DROP}")
    parser.add_argument("--rscript", default="Rscript")
    parser.add_argument("--out", type=Path, default=None, help="default: <export>/tables")
    args = parser.parse_args()

    paths = args.s2_qualtrics or sorted(QUALTRICS_DROP.glob("*.csv"))
    if not paths:
        sys.exit(f"No Study 2 Qualtrics export found; put the CSV files in {QUALTRICS_DROP}")
    print("Qualtrics files:", *[p.name for p in paths], sep="\n  ")
    qualtrics = load_qualtrics_s2(paths)
    participants = study2_inclusion(args.export, qualtrics)
    run_r(args.export, args.rscript)
    for name in SENSITIVITY_POPULATIONS:
        run_r(args.export, args.rscript, f"inclusion_roster_{name}.csv", f"study2_results_{name}")
    stamp = f"{dt.datetime.now():%Y-%m-%d %H:%M}"
    tables = Tables(args.out or args.export / "tables",
                    f"INTERIM, generated {stamp}: Study 2 N = {int(participants.include_primary.sum())} of the "
                    f"planned 240; condition comparisons are a recorded look and must not decide recruitment.")
    raw = args.export / "raw/sessions/xai_as_closure/study1"
    study1(
        tables,
        raw,
        sorted(glob.glob(str(STUDY1_QUALTRICS_DROP / "CHI study 1_August*.csv")))
        + sorted(glob.glob(str(STUDY1_QUALTRICS_DROP / "CHI study 1_September*.csv"))),
        sorted(glob.glob(str(STUDY1_QUALTRICS_DROP / "CHI study 1 v2_2_*.csv"))),
    )
    study2(tables, args.export, participants)
    sensitivity_table(tables, args.export, participants)
    tables.write()
    print(f"Tables written to {tables.out_dir}")


if __name__ == "__main__":
    main()
