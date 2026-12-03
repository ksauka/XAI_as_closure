# Study 2 precision planning and frozen scoring rules

The interim results workflow (November 2026) is archived in `analysis/archive/interim_analysis_2026-11/`; its `run_results_analysis.R` implemented the primary mixed model, the H1/H3 Holm family, the H2 directional estimate and simple contrasts, direction-specific decompositions, final accuracy and numerical sensitivity checks. Participant data and generated results remain under ignored `outputs/` paths.

The prospective specification is preserved in `study_CHI/docs/study2/STUDY2_ANALYSIS_PLAN.md` (study2-analysis-v3). Its status note distinguishes the frozen plan from the realised study. Participant-facing materials and the 2 × 2 × 2 design are unchanged.

## Run

Use the dsagent environment. Install the optional analysis dependencies from analysis/study2/planning/requirements.txt when preparing another environment. Numerical versions are recorded in every output; the checked environment is also archived in environment_versions.json. Keep OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 for reproducible single-threaded planning.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analysis/study2/planning/simulate_precision.py --repetitions 200 --nodes 40 --output analysis/study2/planning/precision_results.json
PYTHONPATH=src python -m unittest discover -s tests -p 'test_study2*py' -v
```

The simulator draws all six fixed profiles, balanced between-subject conditions, random profile order, diagnostic opportunities, and a logistic outcome with participant random intercept and profile fixed effects. The likelihood is marginalised by Gauss–Hermite quadrature, with numerical curvature for fixed-effect standard errors. No Bayesian prior or penalised substitute is used. Quadrature remains an approximation: tests compare 20 versus 40 nodes; final planning should inspect stability, fit failures, coverage and variance-boundary flags. Repetitions and seed are explicit.

`scenarios.json` contains assumptions, not participant estimates. The original core scenarios cover sparse, central and dense diagnostic opportunities, a central null and greater participant dependence at the earlier N=400 ceiling. The budget comparison in `budget_2026-11-03` compares N=160, 192, 200 and the selected N=240 target across 21 sensitivity scenarios. Effects are fixed benchmark odds ratios rather than expected effects. The reported H1/H3 rates apply only to those assumptions, and the achieved H2 interval widths do not establish adequate precision. Do not select a scenario because it produces favourable power.

precision_results.json stores every replicate, convergence failures, source hash, seed, versions and summaries. precision_summary.md explains the results. The empirical coverage and Monte Carlo error are reported so that 200 repetitions per scenario are not mistaken for exact probabilities.

## Outcomes

Use the v2 session_flatten exporter. appropriate_reliance is nullable: initial-agreement trials are outside its denominator, and missing decisions are not failures. diagnostic_disagreement and reliance_direction identify the opportunity set. Directional outcomes use their own opportunity denominators. Final accuracy remains aided_correct on all complete trials. All earlier flattened exports must be regenerated rather than relabelled.

## Realised inputs and historical launch tools

`study_CHI/manifests/study2/STUDY2_OPERATIONAL_SPEC.json` records the implemented versions, coding subset, exclusion rules and scale-scoring policy. The pre-launch readiness checker, its status output, the software-launch record and the unused technical-pilot helper were removed from the repository because they do not describe the realised study.

scale_scoring.py accepts only frozen scale specifications with item IDs, ranges and reverse keys. It uses the mean with at least 80% item completion. It does not manufacture missing items or assume response anchors. No post hoc alpha-driven deletion is allowed.

Evidence coding follows `study_CHI/docs/study2/STUDY2_EVIDENCE_CODING.md`. Subset sampling is stratified by candidate, uses seed 20261022, and hides treatment and decisions. Codes require human interpretation; no automatic correct-keyword rule replaces the manual.

## Status

The observed-results workflow is current. The simulation sections below are retained as dated planning records and must not be read as descriptions of the realised sample.

Create the blind independent-coding sheet with `python analysis/study2/coding_subset.py trial_export.csv --output blind_subset.csv`. Only pseudonymous response ID, reference, text and blank coding fields are retained. Preserve the secure original export for linkage; never distribute treatment/outcome columns to coders.

The administered questionnaire and export mapping are recorded in [STUDY2_QUESTIONNAIRE.md](../../study_CHI/docs/study2/STUDY2_QUESTIONNAIRE.md) and `analysis/build_tables.py`.


## Completed N=160, 192 and 200 comparison (3 November 2026)

`budget_2026-11-03/comparison_summary.md` reports 31,500 model fits: the original 15 scenarios and six separately labelled sensitivities added after the v6 expert audit, with 500 replicates per N/scenario. `comparison_summary.csv` and `comparison_results.json` contain all 63 configurations. At the time of that comparison, no recruitment target, H1/H3 minimum effect or H2 acceptable-width threshold had been set; later decisions and the realised sample are not retroactively written into this dated output.

The completed implementation uses the Python marginal logistic random-intercept likelihood, with H1 and H3 in a two-sided Holm family. It does not depend on an unrun R script. H2 is a precision/coverage target outside Holm. Published sample sizes are contextual precedents, not a power justification.

The historical and newer expert patterns were hypothetical Study~2 opportunity scenarios. Neither was treated as a known participant rate. A separate full-flow technical pilot was proposed in this planning record but was not conducted; the realised timing and implementation checks are reported with the study rather than represented as pilot estimates.

The original blanket 40/80-node check failed because a nuisance-intercept standard error was unstable in a separated profile. `quadrature_follow_up.json` localises the discrepancy; treatment contrasts were stable in the checked panels. The report also presents an explicit post-run finite-profile-MLE sensitivity. It does not silently delete cases or replace the planned estimator.

Reproduce from the repository root, with the recorded package versions:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analysis/study2/compare_budget_precision.py --config analysis/study2/budget_2026-11-03/scenarios.json --output-dir analysis/study2/budget_2026-11-03/run_500_q40 --workers 3
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analysis/study2/compare_budget_precision.py --config analysis/study2/budget_2026-11-03/supplement_scenarios.json --output-dir analysis/study2/budget_2026-11-03/supplement_500_q40 --workers 3
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analysis/study2/diagnose_budget_numerics.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analysis/study2/build_budget_report.py
```

The original per-replicate synthetic outputs, code and metadata are also retained in the manuscript workspace reproducibility ZIP. Raw synthetic replicate folders are omitted from Git to avoid unnecessary repository growth; no participant records enter this bundle. The checked-in result metadata retain their original source hashes and run commits. Reproduction creates new run metadata without changing the archived ZIP.


## Historical N=240 extension

`budget_2026-11-03/Study2_N240_Comparison.md` extends the same 21 scenarios to N=240, 30 per cell, with 500 datasets per scenario and 10,500 additional fits. N200 and N240 panels are not nested; the report presents their separate Monte Carlo intervals. This is a dated planning comparison, not a statement of the realised sample.

The extension configs are `n240_scenarios.json` and `n240_supplement_scenarios.json`. Run them through `compare_budget_precision.py`, with output directories `n240_500_q40` and `n240_supplement_500_q40`, then run `summarise_n240.py`. The report helper also needs the original checked-in `comparison_results.json`. All raw extension replicates are retained in the manuscript workspace's separate N240 reproducibility ZIP; only summaries, configs and metadata are checked into Git.

## Recruitment monitoring

After each Study 2 batch, run on the live server's working copies:

```sh
PYTHONPATH=src python analysis/study2/interim_monitor.py
```

It reports completion, condition balance, drop-out with and without forcing, where incomplete sessions stopped, duration, pooled outcomes (per-profile accuracy, appropriate reliance, overreliance, under-reliance), the observed disagreement rates against the central planning scenario, and process and quality checks. Researcher test sessions (flagged `test_participant`, listed in `STUDY_TEST_IDS`, or using zero-prefixed synthetic IDs) are excluded, and the duplicate rule keeps each participant's first completed attempt. `--effects` adds participant-bootstrap comparisons by condition; record every such look, and do not use it to decide whether recruitment continues. The first look was taken on 4 November 2026 at 54 completers.
