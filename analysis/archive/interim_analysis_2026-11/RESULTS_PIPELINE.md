# Study 2 results pipeline

This file documents the realised Study 2 results pipeline. Participant-level inputs remain outside Git; the repository contains the scripts, configuration example and aggregate reports needed to reproduce the analysis from authorised exports.

## 1. Export the application records

Download the private Study 2 session files to an access-controlled directory outside Git. Then run:

```sh
PYTHONPATH=src python analysis/study2/prepare_analysis_exports.py PRIVATE_SESSION_DIR \
  --output-dir outputs/study2/analysis_data
```

The command consolidates repeated snapshots of the same archive, applies the fixed first-completed-attempt rule, and writes participant, trial, event and excluded-attempt tables. `snapshot_conflicts.csv` must be empty. A conflict stops the pipeline because different event histories cannot be resolved by choosing the more favourable record.

## 2. Link the survey and freeze exclusions

Use `qualtrics_clean.py` and `qualtrics_merge.py` to validate Prolific identifiers and link pre-task and post-task records. The administered questionnaire is documented in `study_CHI/docs/study2/STUDY2_QUESTIONNAIRE.md`; the realised export mapping is implemented in `analysis/build_tables.py`. The instructed-response item is `ATTN_1`, with a pass value of 3 (Somewhat disagree).

Create `inclusion_roster.csv` from `inclusion_roster_template.csv`. It must contain one row for every exported session. `include_primary` records the prespecified eligibility decision and `exclusion_reason` records the reason for every false value. Do not select records by decision accuracy, document use, speed, scale values or treatment separation.

## 3. Run the R analysis

Copy `results_config.example.json`, change only paths or deliberately versioned settings, and archive the final configuration. Install the R packages once:

```sh
Rscript analysis/study2/install_results_packages.R
```

Then run:

```sh
Rscript analysis/study2/run_results_analysis.R analysis/study2/results_config.json
```

The script fails if the analysis, state, event, application, delivery, case-set or material-manifest version differs from the frozen configuration. It also fails when the inclusion roster is incomplete, a participant lacks six unique trials, or the primary coefficients are not estimable.

## Primary outputs

- `sample_flow.csv` and `sample_by_condition.csv`
- `diagnostic_opportunities.csv` and `participants_without_opportunities.csv`
- `primary_coefficients.csv`, with Holm-adjusted values only for H1 and H3
- `h2_simple_contrasts.csv`, with H2 retained as a directional estimation target outside Holm
- `standardised_probabilities.csv` and `appropriate_reliance_predictions.png`
- separate self-reliance and AI-reliance models
- the all-trial final-accuracy model
- a higher-quadrature sensitivity fit
- model objects, input hashes, configuration, R session information and an analysis manifest

The primary model is `appropriate_reliance ~ E * A + F + position_c + profile + (1 | participant_id)`. Explanation, delivery and forcing use -0.5/+0.5 coding. If C-01 contributes no diagnostic trials, the script uses the first observed profile as the reference, records the change and does not remove a treatment term. The predicted probabilities average over the observed diagnostic-trial profile, order and forcing distribution and integrate over the fitted participant random-intercept distribution.

## Questionnaire and evidence extensions

Scale scoring, reliability, the instructed-response exclusion and trust-following associations use the administered mappings recorded in `analysis/build_tables.py`. PCE remains questionnaire-version-specific because it was added during recruitment and was displayed to all participants in the amended survey. Decisive-evidence analyses must retain their declared coding rule and report missing responses as missing. Do not guess export keys or recode unavailable questionnaire items as zero.
