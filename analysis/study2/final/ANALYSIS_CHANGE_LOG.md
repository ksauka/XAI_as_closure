# Study 2 final analysis: change log

Changes to, and implementation decisions under, the final analysis specification of 2 December 2026 (`FaccT2027/audit/STUDY2_FINAL_ANALYSIS_SPECIFICATION_2026-12-02.md`). Every entry was made **before the real-data outcome run** and before any outcome was inspected. Recruitment closed on 3 December 2026. Only status fields (completion, survey linkage, attention item) were read to count the analysable sample: 261 (178 in phase 1, 83 in phase 2).

## 3 December 2026

### Corrections to the specification

1. **Agency analysis removed (specification 6.1).** The four agency items were collected, but the settled manuscript scope is that they are not analysed in this paper; Methods states that the block "was collected and is not analysed in this paper". Section 6.1 of the 2 December specification reintroduced an agency analysis through version drift. It was removed because it contradicted that settled scope. **No agency results were inspected.** The items remain in the de-identified dataset and codebook, marked as collected and not analysed in this paper. The reporting plan (`reports/STUDY2_ANALYSIS_AND_REPORTING_PLAN_2026-12-03.md`) was corrected in the same way.
2. **Condition-level models of the perception scales added as exploratory 6.11.** A 2×2×2 linear model (E × A × F, effect-coded) for PPBE, trust and ANT, written into the specification as section 6.11 with its justification before the real run. They test condition-level claims the paper already makes: explanation raised perceived traceability and trust, and anthropomorphic delivery was perceived as only slightly more human-like. They are not added merely because the measures are continuous, and they are not hypothesis tests. Agency is excluded (item 1) and PCE remains descriptive by questionnaire version and forcing status. (A version without these models existed briefly on 3 December; it was never run on real data.)
3. **Freeze record relocated (metadata only).** `STUDY2_MATERIAL_FREEZE.json` moved to `study_CHI/manifests/study2/`, and its three material paths now point to `study_CHI/materials/current/`. The hashes were re-verified against the new locations and preserved. Material contents did not change (`path_relocation` entry in the record).

### Implementation decisions (where the specification leaves a detail open)

| Item | Decision |
|---|---|
| Populations | Flags built by `prepare_data.py`: test sessions removed; earliest completed session per Prolific ID; primary = six trials complete, linked `stage=post` response (first finished response if more than one), attention item = 3. |
| Model estimation | `lme4::glmer`, adaptive Gauss–Hermite quadrature with 20 nodes; the primary model is re-fitted with 40 nodes as a check. Wald 95% intervals for coefficients and odds ratios. |
| Convergence remedy (spec 7) | bobyqa, then Nelder–Mead; for secondary models only, then E×A removed. Every remedy and every singular fit is recorded in `model_coefficients.csv`. A singular fit is recorded, not treated as non-convergence. |
| Profile reference levels | C-01 for models on all profiles or AI-correct trials; C-05 for models on AI-wrong trials (C-05 and C-06 only). |
| Phase robustness | Phase effect-coded ±0.5, added to the primary model. |
| H2 simple contrasts | β_E − 0.5·β_E×A (procedural delivery) and β_E + 0.5·β_E×A (anthropomorphic delivery), with SEs from the model covariance. |
| Sensitivity populations | The primary model and both directional models (H5a–c) are fitted in the primary population and in Sensitivity A and B. All other models use the primary population. |
| H4 | `followed_ai` on all complete trials, fitted separately for correct and incorrect advice; trust is the six-item mean (at least 5 answered), centred on the primary-population mean. |
| Scale scores | Frozen rule in `planning/scale_scoring.py`: mean of items 1–7, at least ceil(0.8k) items answered, no reverse keys. |
| 6.2 reason coding | Term lists exactly as specified, case-insensitive, with word boundaries ("AI" therefore does not match "AIGP"). The hand-check sample is a fixed random 10% of non-empty reasons (seed 20261203), showing only an ID and the text; κ is computed once the coded file is returned. |
| 6.3 model | Fitted only if both groups have at least 10 trials with evidence access after the advice: correct self-reliance on evidence access (citation or document opened after the advice), position, profile and a participant intercept. Time from advice to decision = the logged recommendation dwell time. |
| 6.6 prior exposure | As in the interim analysis: AI-wrong trials, `prior_wrong_seen` = an earlier AI-wrong trial in the session; models of final accuracy and correct self-reliance with E × prior exposure, A, F, profile. |
| 6.7 mentions | C-05 expiry: "expir*", "lapse(d)", "out of date". C-06 reconciliation: the reason names both AIGP and IAPP. |
| 6.10 complete re-entry | Names the certification, the membership and current status, and does not describe the credential as expired (interim definition). Model on all diagnostic trials of forcing participants. |
| PCE questionnaire version | Proxy: whether any PCE item was answered (the earlier questionnaire did not contain the items). |
| Output privacy | `reports/final/` receives aggregate tables only. Derived participant-level tables and the hand-coding sample stay in `data/processed/study2/` (ignored by Git). |

### Testing

`make_synthetic.py` generates synthetic data in the export schema without reading any participant data. `tests/test_study2_final_pipeline.py` runs the whole pipeline on it and checks that a planted explanation effect is recovered in the right direction (lower correct self-reliance, higher correct AI reliance). The full suite passed (187 tests).

### Freeze

To be completed after the commit: commit hash ________, recorded here and in section 9 of the specification before the single real run.
