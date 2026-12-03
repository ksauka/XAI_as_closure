# Study 2 precision-planning results

Synthetic-data planning only. No Study 2 participant data were used. These runs retain the six fixed profiles, eight balanced cells, diagnostic opportunities, profile fixed effects, a participant random intercept, trial order and explanation × delivery interaction.

Both runs used 200 repetitions per scenario, 40 quadrature nodes, and N=400 analysable participants (50 per cell). The core seed is 20261022; baseline sensitivity uses 20261023. The analysed effect assumptions are explanation OR=1.5, forcing OR=1.5 and interaction OR=0.67, except the explicit null scenario. These are illustrative assumptions, not effect estimates or a claim of adequate power.

| Scenario | Mean diagnostic trials | H1 rejection | H3 rejection | Median H2 log-odds CI width | OR interval multiplier/divisor | Coverage | Fits |
|---|---:|---:|---:|---:|---:|---:|---:|
| sparse | 440.6 | 33.0% | 35.0% | 1.854 | 2.53 | 94.5% | 200/200 |
| central | 879.1 | 61.5% | 63.0% | 1.358 | 1.97 | 95.5% | 200/200 |
| dense | 1359.7 | 79.0% | 75.5% | 1.132 | 1.76 | 93.0% | 200/200 |
| central_null | 878.3 | 3.0% | 3.0% | 1.362 | 1.98 | 95.0% | 200/200 |
| central_high_dependence | 881.1 | 45.0% | 48.0% | 1.638 | 2.27 | 95.5% | 200/200 |
| central_baseline_50 | 879.4 | 67.0% | 65.5% | 1.309 | 1.92 | 95.0% | 200/200 |
| central_baseline_80 | 880.0 | 51.0% | 51.0% | 1.507 | 2.12 | 94.5% | 200/200 |

## Interpretation

The central scenario yields about 398 correct-AI-reliance and 481 correct-self-reliance opportunities, with roughly 20 participants contributing no diagnostic trial. A typical H2 odds-ratio interval spans the point estimate divided and multiplied by about 1.97. This is appreciable uncertainty and is not made smaller by describing H2 as an estimation target.

Under the illustrative 1.5 main-effect odds ratios, central H1/H3 Holm-adjusted rejection rates are 61.5% and 63.0%. The sparse-opportunity rates are 33.0% and 35.0%; denser opportunities improve them. N=400 does not guarantee .80 power for effects of this size. Increasing reliance on an assumed larger effect to justify the existing ceiling is not warranted by this simulation.

The central-null empirical familywise rejection rate is 0.060. Individual-rate Monte Carlo standard errors are stored in the output; with 200 repetitions their maximum is about .035, so the displayed percentages are estimates rather than exact operating characteristics. Coverage estimates also have Monte Carlo uncertainty.

All 1,400 fits completed successfully. The sparse scenario includes 26 zero-variance boundary fits, and the remaining boundary counts are archived. A boundary fit is reported rather than silently discarded. H2 coverage ranges from 93.0% to 95.5% across these scenarios; these runs do not validate every possible nuisance configuration.

## What remains before the precision decision

- Specify the largest substantively acceptable H2 interval width and the smallest important H1/H3 effects independently of the simulation outcomes.
- Use a pilot to replace or bound opportunity-rate and baseline assumptions; retain sensitivity analyses rather than selecting favourable nuisance values.
- Choose and document the analysable target within the 400 ceiling. No target or precision threshold was fabricated in the operational specification.
- Verify the actual allocation settings: these runs assume balanced cells.
- If the criteria are not achievable within the ceiling, document the limitation before recruitment. Do not convert H2 into a delivery-main-effect claim or infer no interaction from an imprecise interval.

## Reproduce

Core command is in README.md. Baseline sensitivity:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analysis/study2/simulate_precision.py --config analysis/study2/baseline_sensitivity.json --repetitions 200 --nodes 40 --seed 20261023 --output analysis/study2/baseline_sensitivity_results.json
```

Raw per-replicate results, nuisance values, seed, versions and script SHA256 are archived in both JSON files. Changing a scenario, fitter, random seed or number of replicates creates a new run, not an edit to these results.
