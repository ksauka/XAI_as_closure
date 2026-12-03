# Study 2 final analysis

Specification: `FaccT2027/audit/STUDY2_FINAL_ANALYSIS_SPECIFICATION_2026-12-02.md` (OneDrive). Decisions taken while implementing it, all before the real-data run, are in [ANALYSIS_CHANGE_LOG.md](ANALYSIS_CHANGE_LOG.md).

## Pipeline

| Step | Script | Writes |
|---|---|---|
| 1 | `prepare_data.py` | de-identified data in `data/processed/study2/` |
| 2 | `derive.py` | `data/processed/study2/derived/`: scale scores, population flags, evidence and forcing flags, reason codes |
| 3 | `models.R` | `<out>/models/`: H1-H5 models, sensitivities, robustness, exploratory models incl. 6.11 scale models, omega and scale correlations |
| 4 | `describe.py` | `<out>/descriptives/`: flow, demographics, section 5 tables, exploratory descriptives; blind hand-coding sample beside the data |

`run_final.sh DATA_DIR OUT_DIR` runs steps 2 to 4. Test it on synthetic data (`make_synthetic.py`, or `tests/test_study2_final_pipeline.py`). The real run happens once, after the scripts are committed:

```bash
bash analysis/study2/final/run_final.sh data/processed/study2 analysis/study2/reports/final
```

`reports/final/` receives aggregate tables only; participant-level files stay in `data/processed/study2/`, which Git ignores.

## 1. Data preparation

```bash
PYTHONPATH=src python analysis/study2/final/prepare_data.py
```

Reads the private inputs listed in [data_sources.json](data_sources.json) (session store and Qualtrics exports under `~/.local/share/xai-as-closure/`) and writes a de-identified dataset to `data/processed/study2/` in the repository. That folder is ignored by Git and its files are owner-only.

- Prolific and session IDs are replaced by random codes (`S2-####`). The code key is kept only in `~/.local/share/xai-as-closure/reconciliation/study2_participant_key.csv` (0600) so that codes stay stable when the script is re-run.
- The script refuses to finish if any Prolific ID or 24- or 64-character hex identifier is left in a CSV output.
- Dropped: IP address, location, Qualtrics response IDs, recipient fields, dates, session and event IDs.

### Files

| File | Rows | Contents |
|---|---|---|
| `participants.csv` | one per participant (both phases, non-test, earliest valid session) | condition and factors, phase, app version, completion, survey linkage, attention item, inclusion flags, demographics, pre-task items, post-task items |
| `trials.csv` | one per candidate trial | the `session_flatten` trial table (decisions, reliance scoring, forcing work, document and citation traces) with `participant_code` and `phase` |
| `events.csv` | one per logged event | event type, trial, timing and payload, identifiers removed |
| `manifest.json` | | input file hashes, script hash, row counts, inclusion counts by phase and condition |

### Inclusion flags (frozen specification, 2 December 2026)

| Flag | Rule |
|---|---|
| `include_primary` | all six trials complete, linked `stage=post` survey, attention item = 3 ("Somewhat disagree") |
| `include_sensitivity_a` | all six trials complete and linked survey, whatever the attention item |
| `include_sensitivity_b` | all six trials complete, regardless of survey linkage (behavioural outcomes only) |

Test sessions are removed and each Prolific ID keeps its earliest completed session before the flags are applied. The attention item is `TRUST_7` in phase 1 (a row of the trust matrix) and `AttCheck_1` in phase 2, with identical wording.

### Coding of survey items

- Agreement items (`ppbe_1-4`, `ant_1-3`, `trust_1-6`, `pce_1-3`, `attention_item`): 1 = Strongly disagree to 7 = Strongly agree.
- `agency_1-4`: agreement items, 1-7. **Collected and not analysed in this paper.** Kept so the dataset matches the administered questionnaire.
- `trust_propensity`: 1 = Extremely unlikely to 7 = Extremely likely.
- `llm_frequency`: 1 = Never, 2 = less than once a month, 3 = a few times a month, 4 = about once a week, 5 = several times a week, 6 = daily.
- `age_range`, `gender`, `education`, `employment`: Qualtrics labels.
- Item wording was checked to be identical across phases. Export columns map to the questionnaire IDs in `study_CHI/docs/study2/STUDY2_QUESTIONNAIRE.md` (`trust_1-6` are TRUST_2, 3, 6, 8, 7 and 9 there, in export order; `ant_3` is ANT_4). Scale scores are computed in the analysis step with `../planning/scale_scoring.py` (mean, at least 80% of items answered).
