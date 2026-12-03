# Study 2 completion to N = 256

**Status:** operational and simulation check using the frozen 4 November Study 2 export. No recruitment setting was changed.

## Established target

The 3 November planning draft states a target of 256 analysable participants, with 32 in each of the eight conditions. The current primary analysis population contains 173 participants, leaving 83 analysable places.

The sentence stating that no outcomes would be analysed before recruitment ended is no longer accurate. Three interim inspections fitted outcome models. The Methods already disclose those inspections. If recruitment resumes, the accurate statement is:

> Recruitment continued to the target of 256 analysable participants that was set from the available budget. Interim inspections conducted during recruitment, reported below, did not change the target or the hypotheses.

## Cell shortfalls

| Condition | Started | Analysed | Needed to reach 32 | Historical start-to-analysis yield | Starts implied by that yield |
|---|---:|---:|---:|---:|---:|
| P0_A0_F0 | 35 | 21 | 11 | 60% | 19 |
| P0_A0_F1 | 36 | 18 | 14 | 50% | 28 |
| P0_A1_F0 | 34 | 24 | 8 | 71% | 12 |
| P0_A1_F1 | 34 | 18 | 14 | 53% | 27 |
| P1_A0_F0 | 36 | 23 | 9 | 64% | 15 |
| P1_A0_F1 | 36 | 26 | 6 | 72% | 9 |
| P1_A1_F0 | 36 | 29 | 3 | 81% | 4 |
| P1_A1_F1 | 33 | 14 | 18 | 42% | 43 |
| **Total** | **280** | **173** | **83** | **62% overall** | **157 using cell yields** |

Applying the overall yield to 83 places gives approximately 135 starts. That estimate is optimistic for a balanced completion because the largest shortfalls occur in cells with lower historical yields. Applying each cell's own yield gives approximately 157 starts. Both are planning expectations rather than guarantees.

Recruitment can be released in batches and stopped independently in each cell when it reaches 32 analysable participants. This balancing must use only condition counts and the stated inclusion rule, not treatment outcomes.

## Self-reliance simulation

The original `study2_power_final.R` simulated the pooled H1 outcome. A companion simulation now evaluates the correct-self-reliance decomposition at N = 256.

### Inputs

- exactly 32 participants in each condition;
- observed primary-population unaided-correct rates for C-05 (40.5%) and C-06 (88.4%), which determine self-reliance opportunities;
- the observed C-05 versus C-06 difference;
- the fitted participant random-intercept variance;
- the final directional model: explanation by delivery, forcing, centred trial position, profile and participant random intercept;
- 1,000 simulated datasets for each target explanation effect;
- two-sided alpha .05 for the reported power estimate.

This is a post-outcome sensitivity analysis. It describes the operating characteristics of completing the existing target. It is not prospective justification for selecting N = 256, and it does not make the directional decomposition confirmatory.

The opportunity rates are pooled across treatment conditions and trial positions. Because later unaided decisions followed earlier exposure to the assigned workflow, they are sensitivity inputs rather than treatment-free population parameters.

### Results

| True explanation OR for correct self-reliance | Successful fits | Mean self-reliance trials | Mean contributing participants | Two-sided power | Directional one-sided power | Median fitted OR [median 95% interval] |
|---:|---:|---:|---:|---:|---:|---:|
| 0.46 | 1,000/1,000 | 329.9 | 238.3 | 70.1% | 79.2% | 0.48 [0.27, 0.86] |
| 0.55 | 1,000/1,000 | 330.1 | 238.3 | 46.7% | 58.9% | 0.58 [0.33, 1.02] |

The simulation is slightly more favourable than the earlier rough estimate of about 60% and 40%, but it reaches the same decision-relevant conclusion. Completing N = 256 gives a reasonable chance of detecting an effect close to the N = 173 estimate, but it does not guarantee that the correct-self-reliance interval will exclude one. If the underlying effect is closer to OR 0.55, the two-sided analysis remains more likely than not to be inconclusive.

The one-sided figures are shown only as directional sensitivity. The frozen analysis did not define correct self-reliance as a separate one-sided confirmatory test, so the two-sided result remains the appropriate planning reference.

## Files

- `study2_power_self_reliance_n256.R`: reproducible simulation.
- `self_reliance_simulation_n256/self_reliance_power_n256.csv`: simulation results.
- `self_reliance_simulation_n256/observed_opportunity_rates.csv`: observed C-05 and C-06 opportunity inputs.
- `self_reliance_simulation_n256/observed_self_reliance_coefficients.csv`: fitted nuisance parameters.
- `self_reliance_simulation_n256/R_session_info.txt`: software record.

