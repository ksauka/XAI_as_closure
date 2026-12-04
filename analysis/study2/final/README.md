# Study 2 final analysis

This directory contains the reproducible analysis scripts. Private narrative
specifications, change logs and result reports are kept outside the public
repository.

The local output inventory is generated and checked by `results_catalog.py` when
the private analysis workspace is available.

## Pipeline

| Step | Script | Writes |
|---|---|---|
| 1 | `prepare_data.py` | de-identified data in `data/processed/study2/` |
| 2 | `derive.py` | `data/processed/study2/derived/`: scale scores, population flags, evidence and forcing flags, reason codes |
| 3 | `models.R` | `<out>/models/`: pooled H1-H5 models, sensitivities, quadrature diagnostics, standardised marginal H2 probabilities, exploratory models incl. 6.11 scale models, omega and scale correlations |
| 4 | `describe.py` | `<out>/descriptives/`: flow, demographics, profile and condition accuracy, condition-level switching/document-use tables, covariate/outcome associations, session timing, event-log summaries, section 5 tables, and automated exploratory text descriptives; participant-level comment text remains beside the private data |

`run_final.sh DATA_DIR OUT_DIR` runs steps 2 to 4. Test it on synthetic data (`make_synthetic.py`, or `tests/test_study2_final_pipeline.py`). The real run happens once, after the scripts are committed:

```bash
bash analysis/study2/final/run_final.sh data/processed/study2 outputs/study2/final
```

`outputs/study2/final/` receives aggregate tables only; participant-level files stay in `data/processed/study2/`, which Git ignores. The descriptive output
`hypothesis_descriptives.csv` reports the raw success counts and percentages
for H1, H2, H3, H5a, H5b and H5c alongside the adjusted mixed-model estimates.
It is a presentation table, not a second set of hypothesis tests. The six
`H*_descriptives.csv` files and `hypothesis_descriptives_by_condition.csv`
cross the same outcomes by primary, sensitivity-A and sensitivity-B population
and by all eight experimental conditions.

The final-comment corpus outputs (`final_comment_profiles.csv` and
`final_comment_decision_matrix.csv`) are aggregate, post-run exploratory text
descriptives crossed by population, condition, diagnostic disagreement, final
decision, agent uptake and final-decision correctness. The disagreement rows
are the relevant rows for agent-induced changes; agreement rows show decisions
that already matched the AI. Optional content-word and bigram diagnostics are in
`final_comment_terms.csv` and `final_comment_bigrams.csv`; they are not
substantive outcomes. None of these outputs expose raw comments. The fixed
term-list flags are automated linguistic indicators only: they do not establish
semantic evidence recognition, and no human coding or Cohen's kappa analysis is
part of the current analysis.

The R step requires `lme4`, `reformulas` (used to remove random-effect bars
when constructing fixed-effect prediction matrices), and `jsonlite`.

The primary logistic mixed model is the frozen pooled model
`appropriate_reliance ~ E + A + F + E:A + position_c + profile + (1 | pid)`
on diagnostic disagreement trials. `models.R` records input, complete and
dropped row counts for every fit, the optimiser and convergence diagnostics,
and retains singular random-intercept fits with an explicit flag. For H2 it
also writes probability-scale estimates (with delta-method 95% intervals)
standardised over the empirical diagnostic-trial covariates and marginalised
over the fitted participant random-intercept distribution:
`h2_marginal_probabilities.csv`,
`h2_marginal_contrasts.csv`, and the full eight-cell
`primary_marginal_probabilities.csv`. The same probability-scale output for
the two directional reliance models is in
`directional_marginal_probabilities.csv`.
The 40-node numerical check is also available as `quadrature_check.csv`.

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
- Item wording and scale mappings are maintained in the private analysis
  workspace. Scale scores are computed in the analysis step with
  `../planning/scale_scoring.py` (mean, at least 80% of items answered).
