# Study 2 Analysis Plan

> Status note, 9 November 2026: this file preserves the prospective plan frozen before Study~2. The study has since run. Future-tense statements and planning values below describe that frozen record, not the current state of recruitment or the realised sample. Realised analyses and deviations are documented in `../../../analysis/study2/RESULTS_ANALYSIS.md` and `../../../analysis/study2/reports/`; the administered questionnaire is recorded in `STUDY2_QUESTIONNAIRE.md`.

Version: study2-analysis-v3, frozen 4 November 2026. This specification replaced the older H4–H6/N=312 plan and follows the agreed H1–H3 model. Simulation outputs in this record are planning results, not observed participant results.

## Design and estimand

The fixed six-profile task crosses explanation-package presence, procedural/anthropomorphic delivery, and requirement re-entry in a 2 × 2 × 2 between-subjects design. Each participant completes all six profiles in random order within the assigned condition. C-01–C-04 receive correct advice, C-05 a false advance, and C-06 a false reject. Ground truth follows the frozen written requirements, including currency and whole-file identity rules, not the modal Study 1 response.

A diagnostic opportunity occurs when the unaided judgement and AI recommendation disagree. Appropriate reliance is the correctness of the final decision on those opportunities only. It is missing/not applicable on initial-agreement trials, not zero. Final accuracy is separately observed on all completed trials.

- Correct self-reliance: unaided correct, AI wrong, aided correct.
- Correct AI reliance: unaided wrong, AI correct, aided correct.
- Overreliance: failure on a self-reliance opportunity.
- Under-reliance: failure on an AI-reliance opportunity.

Agreement with correct advice when already correct is not evidence of diagnostic reliance. The export version is study2-analysis-v3; older exports must be regenerated. All-trial following/overriding remain separately labelled descriptive measures. Legacy assistant_induced_error and assistant_corrected_error fields denote observed transitions only; their names do not identify an individual causal counterfactual.

## Hypotheses and multiplicity

H1: On diagnostic human–AI disagreement trials, provenance-based explanation increases appropriate reliance relative to no explanation.

H2: Anthropomorphic delivery attenuates the beneficial effect of provenance-based explanation on appropriate reliance, relative to procedural delivery.

H3: On diagnostic human–AI disagreement trials, cognitive forcing increases appropriate reliance relative to no forcing.

H1 and H3 are two-sided confirmatory tests at familywise alpha .05 with Holm adjustment across the two p-values. Report the direction, estimate and 95% confidence interval as well as adjusted p-values. A significant effect in the opposite direction is not support for the directional prediction.

H2 is the focal directional interaction estimation target, not a binary hypothesis test. Report the interaction coefficient and odds ratio, 95% confidence interval, predicted probabilities, and explanation contrasts within both delivery levels. A negative explanation-by-delivery coefficient is the predicted attenuation direction. Uncertainty remains uncertainty; a delivery main effect cannot substitute for H2. H2 is excluded from the Holm family. Forcing interactions and the three-way interaction are exploratory.

## Primary model

Fit a logistic mixed-effects model to diagnostic trials:

logit Pr(appropriate_reliance_ij = 1) = intercept + b_i + beta_E E_i + beta_A A_i + beta_F F_i + beta_EA E_i A_i + beta_T (position_ij - 3.5) + profile fixed effects.

b_i is a normal participant random intercept. Profile is a fixed factor for this six-case set, with C-01 as the reference. E, A and F are coded -0.5/+0.5. H1 uses beta_E (the average explanation log-odds contrast across delivery levels under this model), H2 beta_EA, and H3 beta_F. H1 does not estimate an isolated citation effect: explanation supplies rationale and provenance together. Report explanation simple contrasts beta_E - 0.5*beta_EA under procedural and beta_E + 0.5*beta_EA under anthropomorphic delivery.

Predicted probabilities are marginalised over the fitted participant random-intercept distribution and standardised over the empirical diagnostic-trial covariate distribution, with the assigned treatment values set for each contrast. They supplement, rather than replace, the prespecified coefficient tests.

Profile fixes recommendation correctness, so diagnostic direction is aliased with profile and is not added as a separate main effect. Fit separate prespecified decomposition models for self-reliance opportunities (C-05/C-06 when initially correct) and AI-reliance opportunities (C-01–C-04 when initially wrong), retaining the treatment terms, order, participant intercept and identifiable fixed effects for the included profiles. Report sparse-cell counts and non-estimable terms honestly. These decompositions are not extra confirmatory tests in the Holm family.

Report diagnostic opportunities by profile, direction and cell, participants with no opportunities, and the composition of opportunities. Later unaided judgements can reflect earlier treatment exposure. Include trial position and examine treatment-by-position patterns in robustness analyses; do not describe every later unaided judgement as globally pre-treatment. Analyses restricted to diagnostic opportunities describe that selected disagreement population, whose composition may differ across conditions.

The observed-results implementation uses adaptive Gauss--Hermite quadrature with 20 nodes and repeats the primary fit with 40 nodes as a numerical sensitivity check. If C-01 supplies no diagnostic trial, use the lexicographically first observed profile as the reference, report the absent profiles and retain every treatment term. The reference change is a coding necessity, not a change to the estimand.

## Sample and simulation

The selected target is N=240 analysable participants, with 30 in each condition. This target was fixed on budget grounds after simulations compared N=160, 192, 200 and 240. No conventional .80 power claim is made for H1, H3 or H2 at this target. `analysis/study2/simulate_precision.py` generates the six-profile design, opportunity selection, profile fixed effects, order, participant random intercept and primary interaction. It fits the marginal logistic random-intercept likelihood using Gauss–Hermite quadrature. Report the approximation and check stability at higher quadrature resolution.

The archived scenarios vary diagnostic-opportunity frequency, baseline appropriate reliance and participant dependence, including a null scenario for calibration. Nuisance values and treatment odds ratios are explicit assumptions, not estimates from manipulation checks or unpublished Study 2 results. For H1/H3 report Holm-adjusted rejection rates and Monte Carlo error, counting failed fits as non-rejections. For H2 report CI widths, coverage, bias, fit failures and opportunity counts, not interaction rejection rates.

The central simulations use H1 and H3 odds ratios of 1.5 and an H2 interaction odds ratio of 0.67 as transparent benchmarks, not expected effects. Sensitivity scenarios include main-effect odds ratios of 1.25 and 2.0 and vary diagnostic opportunities and participant dependence. At N=240, the central Holm-adjusted power estimates are 41.2% for H1 and 41.0% for H3, and the median H2 log-odds interval width is 1.743. These results document the limits of the budget-constrained target rather than certify design adequacy. Numerical results remain traceable to the seed, scenario file, package versions and source hash.

## Analysis population and exclusions

Include consented, occupationally eligible participants who are not in Study 1 or the excluded prior sample, entered their assigned route, used the frozen materials and register, completed all six trials, linked to a complete post-task survey, and passed ATTN_1. ATTN_1 asks participants to select "Somewhat disagree", coded as 3, inside the trust matrix. Participants who fail it complete the study and are paid but are excluded from the analysis population.

Exclude route/material mismatches, missing linked task or survey records, and incomplete sessions; report counts and reasons. A manipulation-check response, incorrect decision, no citation/document use, or rapid completion is never a primary exclusion. Do not exclude participants for failing the cognitive-forcing response check: log attempts and completion within the assigned workflow.

Duplicate records: every attempt writes its own private archive, while repeated saves can produce snapshots of that archive. First consolidate snapshots by archive ID, requiring every shorter event history to be a prefix of the selected history; conflicting histories are data-integrity failures. Then group attempts by Prolific ID and keep the earliest-created complete attempt, breaking exact creation-time ties by session ID; if none completed, keep the earliest started one. Exclude all later attempts and report their count. `session_flatten.consolidate_session_snapshots` and `session_flatten.select_first_completed_attempts` apply these rules. Records flagged `test_participant` (researcher test IDs) are excluded before selection.

After snapshot consolidation and researcher-test exclusion, one eligible linked attempt is retained per participant under the rule above. Never choose a record by correctness or engagement. Trial outcome missingness is not scored as failure. Report item-level questionnaire missingness; do not impute behavioural decisions or substitute a single survey item for a scale.

## Measures and scoring

The operational specification records final scale IDs, verbatim wording, response anchors, timing and proposed analysis keys. PPBE (5), ANT (3), TRUST (6) and forcing-only PCE (3 candidate adapted items) use the researcher-confirmed 1–7 Strongly disagree to Strongly agree scale. Final Qualtrics mapping and export hash remain pending. The pre-task items are LLM-use frequency, with six ordered responses from never to daily, and general interpersonal trust propensity, specified on a 1–7 scale from not at all to completely. Generosity, NCS6 and risk aversion are not administered.

For a frozen k-item scale, reverse only declared items using min+max-value, then take the mean if at least ceil(.8*k) items are answered; otherwise score missing. PPBE_5 is reversed. Reject out-of-range data and report the issue. Do not drop items because reliability or treatment separation is inconvenient. Re-estimate reliability and discriminant validity. PCE characterises the perceived requirement re-entry experience only among forcing participants. F0 PCE is structurally not applicable, never zero; no between-condition PCE manipulation check or causal mediation is specified. Completion, attempts and timing remain the primary forcing implementation checks. analysis/study2/scale_scoring.py refuses to score an unfrozen/incomplete specification.

## Evidence coding

After every final decision, the same neutral free-text prompt asks: "In a few words, what was the main reason for your final decision?" Responses are required and capped at 200 characters. Use the versioned manual STUDY2_EVIDENCE_CODING.md. Responses are coded without final verdicts, treatment assignment, or trust scores. Complete responses receive 1 only when decisive evidence is identified, otherwise 0; missing responses remain missing. The code is independent of whether the final decision is correct.

Select 25% within each profile, rounded up, with a minimum of 20 responses per profile or all available if fewer, using seed 20261022 on a stable sorted response-ID frame. Two coders work independently. Report raw agreement, Cohen's kappa and the 2 × 2 counts; label kappa undefined when margins are degenerate. Lock independent codes before a third reviewer adjudicates. Freeze the clarified manual before remaining coding and recode the subset if criteria change. Keep original, adjudicated and final codes. No reliability threshold is retrospectively used to discard responses.

## Timing

No arbitrary minute limit is asserted. Pilot the frozen workflow separately from confirmatory data, including at least five complete sessions in every cell. The historical helper computed a candidate soft allowance as 1.25 times the largest cell-specific 95th percentile, rounded up to whole minutes. Inspect technical interruptions and all cell distributions; document deviations from the mechanical rule. No decision is automatically submitted and no primary speed exclusion follows from exceeding the allowance. The pilot-derived value and input hash must be recorded before launch; the current value remains unset because no complete eight-cell pilot has been supplied.

## Secondary analyses and robustness

Analyse final accuracy across all trials, evidence identification separately, and post-task trust in association with recommendation following. Perception–trust associations are secondary and not interpreted as a temporally established mediation chain. Citation clicks, document traversal and dwell times are exploratory, not evidence of understanding. The two pre-task items are descriptive unless a specific covariate sensitivity model is documented before recruitment. Report trial-position interactions as robustness analyses.

For convergence problems increase iterations, then use a second suitable optimiser with the same likelihood/formula. Record zero-variance boundary fits. If necessary fit a prespecified reduced random-intercept structure (fixed effects with participant-clustered uncertainty) as sensitivity, clearly distinguished from the primary model. Rank-deficient or separated directional models are reported as such; do not silently omit profile effects, relabel accuracy, or substitute a different estimand.

## Freeze and reporting

The v8 material freeze records focused validation as accepted by researcher
decision using the specialist Study 1 evidence. The final C-05 dual-expiry
revision is intentional and is not described as direct expert validation of its
final wording. Before recruitment archive this plan, the analysis-export
version, completed operational specification, coding manual, final questionnaire
export/hash, pilot timing result, and precision decision with executable
simulation outputs. `prepare_analysis_exports.py` creates the versioned
participant, trial, event, excluded-attempt and integrity tables.
`run_results_analysis.R` fails closed on release mismatches and implements the
primary model, H1/H3 Holm adjustment, H2 simple contrasts, standardised
probabilities, directional decompositions, final accuracy and quadrature
sensitivity. Report sample flow, cell/profile denominators, all decision
transitions, both reliance directions, uncertainty and every deviation with
timing and rationale. A material-release audit alone does not certify these
fields.
