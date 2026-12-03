# Study 2: analysis and reporting plan (tables and figures)

Prepared 3 December 2026, during the resumed recruitment phase and before any phase-2 outcome has been seen. This plan does not change the frozen specification (`FaccT2027/audit/STUDY2_FINAL_ANALYSIS_SPECIFICATION_2026-12-02.md`). It explains **what** each analysis is, **why** the paper needs it, **how** each hypothesis is tested and worded, and **which tables and figures** report it. No outcome values appear here.

Contents
1. Data assembly
2. Hypotheses: test, estimand and wording rules
3. Robustness and sensitivity
4. Descriptive and implementation reporting
5. Exploratory analyses and why each is needed
6. Tables: main text and supplement
7. Figures: main text and supplement
8. Formatting rules for tables and figures
9. Execution checklist
10. Items to reconcile before freezing

---

## 1. Data assembly

| Source | Phase 1 | Phase 2 |
|---|---|---|
| Qualtrics survey | `SV_8oJKKxhoJhxPIKW` (exports in `qualtrics/study2/`) | `SV_55fv3Tq7aNg3E5o` (exports in `qualtrics/study2/phase2/`) |
| App build | v19, v20, v19+v20 (resumed across the 4 Nov release); materials manifest `52eb2a93` | v22 (phase-1 interface restored); same manifest |
| Attention item | `TRUST_7` (row in the trust matrix) | `AttCheck_1` (separate question) |
| Pass value | "Somewhat disagree" = 3 | same |

**Assembly steps** (identifiers used in memory only, never written out):
1. Consolidate app snapshots and keep the earliest valid session per Prolific ID. Exclude `test_participant` records.
2. Link each session to its `stage=post` response in the survey of its phase, and attach the pre-task response (consent, trust propensity, AI use).
3. Map items to canonical IDs. Both phases use the same mapping (`ANT_3` → ANT_4; `TRUST_1–6` → TRUST_2, 3, 6, 8, 7, 9), except the attention column:
   - phase 1: `TRUST_7` → ATTN_1;
   - phase 2: `AttCheck_1` → ATTN_1.
4. Set `phase` from the session creation date (from 1 Dec 2026 = phase 2) and confirm it against the survey of origin.
5. **Accepted app versions:** v19, v20, v19+v20, v22. **Any real session recording v21 is reported and excluded.** None is expected: v21 was live only from 16:36 to 17:38 CET on 2 Dec, before publication.

---

## 2. Hypotheses: test, estimand and wording rules

**Common model.** Logistic mixed model:
- effect-coded E (explanation), A (anthropomorphic delivery) and F (forcing), ±0.5;
- the E × A interaction;
- trial position centred at 3.5;
- profile fixed effects (C-01 reference);
- participant random intercept;
- adaptive Gauss–Hermite quadrature, 20 nodes.

All tests are two-sided, with 95% CIs throughout.

| ID | Question | Trials | Term | Test | Why it is needed |
|---|---|---|---|---|---|
| **H1** | Does explanation improve appropriate reliance? | All diagnostic disagreement trials | β_E | Holm with H3, α = .05 | Pre-specified core claim of explainability as oversight support |
| **H3** | Does forcing (requirement re-entry) improve appropriate reliance? | Same | β_F | Holm with H1 | Pre-specified test of a procedural safeguard |
| **H2** | Does anthropomorphic delivery attenuate the explanation effect? | Same | β_EA, plus explanation contrasts within each delivery level | Estimation target; not tested | Pre-specified boundary condition; an interval, not a verdict |
| **H4** | Is post-task trust associated with following the AI? | All trials; separately for correct and incorrect advice | Centred trust | Association; two-sided | Separates trust from appropriate reliance; tests whether trust tracks the wrong cases |
| **H5a** | Does explanation reduce correct self-reliance (closure)? | AI-wrong disagreement trials (C-05, C-06 when unaided correct) | β_E, self-reliance model | Two-sided | The direct behavioural signature of closure |
| **H5b** | Does explanation increase correct AI reliance? | AI-right disagreement trials (C-01–C-04 when unaided wrong) | β_E, AI-reliance model | Two-sided; labelled as added after the data | The other half of the deference pattern |
| **H5c** | Does anthropomorphic delivery amplify H5a? | AI-wrong disagreement trials | β_EA, self-reliance model | Two-sided | The amplifier version of the anthropomorphism question |
| Final accuracy | Do the treatments change decision quality across all trials? | All complete trials | E, A, F, E × A | Secondary, two-sided | A view of outcomes that does not condition on disagreement |

**Why the decomposition is central.** Appropriate reliance pools two opposite normative directions. If explanation raises acceptance of all advice, the pooled H1 can be null while both directions move. H5a and H5b report those directions. Together with H1 they are the paper's argument.

**Wording rules,** fixed now so the text follows the final numbers mechanically:

| Result | Required wording |
|---|---|
| H1 or H3 Holm p < .05, predicted direction | "supported" |
| H1 or H3 Holm p ≥ .05 | "not supported", with OR and CI. Never "no effect". |
| Opposite-direction significant effect | "not supported; the estimate was in the opposite direction" |
| H2 or H5c | Describe the interval. "Attenuation (amplification) was / was not observed; the interval includes …". Never "no moderation". |
| H5a CI excludes 1 (below) | "explanation reduced correct self-reliance": closure confirmed behaviourally |
| H5a CI includes 1 | "in the predicted direction but not conclusive". Closure is presented as the account that best explains the pattern, not a confirmed effect. |
| H5b | Always flagged "added after the interim data" |
| H4 | "associated with"; never "led to" (trust measured after the task) |

---

## 3. Robustness and sensitivity

| Analysis | What changes | Why | Where reported |
|---|---|---|---|
| Phase robustness | Adds a phase main effect to every hypothesis model | Phase 2 recruited after a pause with a different survey; checks that pooling phases does not drive results | Supplement table |
| Quadrature check | 40 instead of 20 nodes | Numerical stability of the mixed models | One sentence plus supplement table |
| Sensitivity A | Primary plus attention failures | Attention exclusions are judgement-based; shows whether they matter | Supplement table; one sentence in Results |
| Sensitivity B | All completers regardless of survey linkage (behavioural outcomes only) | 24 phase-1 completers lost survey linkage on 4 Nov for technical reasons | Supplement table; one sentence in Results |
| Convergence remedy (if needed) | Optimiser change, then remove E × A from that secondary model | Pre-stated so no specification search occurs | Footnote |

---

## 4. Descriptive and implementation reporting

| Content | Why | Where |
|---|---|---|
| Flow by condition and phase (began, completed, linked, attention pass, analysed) | Transparency on attrition and exclusions | Main Table 3 |
| Sample characteristics | Who the participants were | Supplement Table S1; one sentence in Results |
| Unaided and final accuracy by profile | Shows the AI errors bite (C-05, C-06) and correct advice helps | Main Table 4 |
| Diagnostic opportunities by direction × condition | The hypothesis tests condition on these; readers need the denominators | Supplement Table S7 |
| PPBE, ANT, trust by condition, with ω and correlations | Manipulation checks and measure quality | Main Table 6 (means); Supplement S4 (psychometrics) |
| PCE by questionnaire version and forcing | Honest report of a measure that was amended mid-study and shown to all | Supplement S8 |
| Forcing implementation (first-attempt acceptance, completeness, re-entry time by position, documents opened before and after advice) | Shows what forcing actually made people do | Supplement S5 |

---

## 5. Exploratory analyses and why each is needed

All are labelled exploratory in the paper. They are fixed before the final data, per spec §6.

| Spec | Analysis | Question it answers for the story | Report |
|---|---|---|---|
| ~~6.1~~ | Removed 3 Dec 2026: the agency items were collected but are not analysed in this paper (settled Methods scope). See `analysis/study2/final/ANALYSIS_CHANGE_LOG.md`. | | |
| 6.2 | Who carries the decision: AI-, evidence- or own-judgement-referenced reasons; 10% hand check (κ) | Does explanation shift the stated reason for the decision onto the AI? | Main Table 6 row or text; supplement detail |
| 6.3 | Keepers vs switchers on wrong advice with explanation: evidence access, document transitions, time to decide | Do those who resist wrong advice actually check more? (access ≠ verification) | Main Figure 4 panel or text |
| 6.4 | Both-wrong agreement trials: recovery, evidence access, confidence change | Does explanation entrench an error the participant already made? | Text plus supplement |
| 6.5 | Confidence after switching to wrong advice; confidence separation on AI-wrong trials | Is closure confident? Does confidence signal errors? | Text plus supplement figure |
| 6.6 | Self-reliance by trial position (1–3 vs 4–6) × explanation; prior AI-error exposure | Is closure strongest on first contact, and does seeing an error change it? | Supplement figure |
| 6.7 | Citation opening; never-openers' PPBE; mentions of decisive evidence | "Rated traceable, not traced" | Main Figure 4 |
| 6.8 | Trust and PPBE vs share of wrong advice followed | Which perception tracks overreliance? | Text (r values) |
| 6.9 | Response patterns: follow-both, resist-both, discriminating | Are explained participants generally deferent rather than discriminating? | Supplement table |
| 6.10 | Forcing work: document types opened before advice; complete re-entry vs appropriate reliance | Why forcing added effort without benefit | Supplement S5 |

---

## 6. Tables

### Main text (six tables)

| # | Title | Rows × columns | Section |
|---|---|---|---|
| 1 | Profiles, ground truth and fixed AI advice | 6 profiles × (correct decision, AI advice, advice type) | Methods (exists) |
| 2 | Study 1 agreement with rule-based classifications | 6 profiles × (round, n, correct decision, correct requirement judgement) | Results, Study 1 (exists) |
| 3 | Study 2 participant flow | Stages × 8 conditions + total, **split by phase** (two row blocks) | Results |
| 4 | Accuracy by profile | 6 profiles × (AI advice, unaided correct %, final correct %, disagreement %) | Results |
| 5 | **Hypothesis results** | H1, H3, H2, H4, H5a, H5b, H5c, final accuracy × (estimand and trial set, OR [95% CI], p, Holm p where applicable, status per the §2 wording rule) | Results; the single table a reader needs |
| 6 | Process and perception by condition | Explanation × delivery (4 columns) × (citation opened %, any document after advice %, median time on assessment, PPBE, ANT, trust, AI-referenced reasons %) | Results, exploratory; descriptive only |

### Supplementary Materials

| # | Content |
|---|---|
| S1 | Sample characteristics (gender, age, education, employment, AI use, trust propensity), by phase and total |
| S2 | Full coefficient tables for every model (all terms including profile and position) |
| S3 | Sensitivity A and B and phase robustness: the Table 5 estimates in each population |
| S4 | Psychometrics: α, ω, item means and SDs, skew, item–total r, inter-scale r |
| S5 | Forcing implementation and forcing work (spec 6.10) |
| S6 | Exploratory results 6.2–6.4 and 6.9 |
| S7 | Diagnostic opportunities by direction × condition, and participants with none |
| S8 | PCE by questionnaire version and forcing status |
| S9 | Quadrature check (20 vs 40 nodes) |

---

## 7. Figures

### Main text (four figures)

| # | Figure | Encoding | Why it earns its place |
|---|---|---|---|
| 1 | Study 2 framework (exists: `manuscript/figures/study2_framework.pdf`) | Diagram | Shows the manipulations, workflow, traces and the two outcomes |
| 2 | **Hypothesis forest plot** | OR on a log scale with 95% CI, one row per hypothesis (H1, H3, H2, H5a, H5b, H5c, H4); primary population as filled points, Sensitivity A and B as hollow points; reference line at OR = 1 | Every confirmatory and directional result at a glance, with uncertainty, without p-value hunting |
| 3 | **The two directions of reliance** (the closure signature) | Three small panels sharing a y-axis (predicted probability, 0–1): (a) pooled appropriate reliance, (b) correct self-reliance when the AI was wrong, (c) correct AI reliance when the AI was right. x = explanation absent or present; colour = delivery; point-range with 95% CI from the fitted models | Shows *why* H1 is null: the two directions move in opposite normative directions, and whether delivery changes that (H2 and H5c) |
| 4 | **Read but not checked** | (a) Per explanation × delivery: citation-opening rate (% of trials) beside mean PPBE, on two aligned scales. (b) Keepers vs switchers on wrong advice: evidence access and time on assessment | Visual evidence for closure: perceived traceability high, actual tracing rare, and access not separating resistors from deferrers |

### Supplementary figures

| # | Figure |
|---|---|
| S1–S2 | Annotated participant screens (exist) |
| S3 | Self-reliance by trial position × explanation (6.6) |
| S4 | Confidence on AI-wrong trials by final correctness × explanation (6.5) |
| S5 | Forcing work: documents opened before advice by type, and completeness by position (6.10) |
| S6 | Participant flow diagram by phase (optional, if Table 3 is moved to the supplement) |

**Why only four main figures:** CHIWORK readers need the argument (Figures 2–4) and the design (Figure 1). Everything else supports, and goes to the supplement.

---

## 8. Formatting rules

**Numbers:**
- ORs to 2 decimals with [95% CI].
- p to 3 decimals, written "< .001" below that.
- Percentages as whole numbers, with n/N in tables where denominators vary.
- No significance stars.

**Captions:**
- Every caption states the population (primary, N = …) and the trial set (e.g. "AI-wrong disagreement trials").
- Model captions name the model once.
- Notes give any exploratory label.

**Production:**
- Tables are generated by the pipeline as `.tex` (booktabs) and `.csv` into `analysis/study2/reports/final/`, then `\input` into `manuscript/main.tex`. No hand-typed numbers.

**Figures:**
- Vector PDF generated by the same pipeline, consistent condition colours across all figures, colour-blind-safe palette, and the CI shown on every estimate.
- OR axes are logarithmic.
- Probability axes run from 0 to 1.

---

## 9. Execution checklist (spec §9)

1. Implement the assembly (§1), the models (§2–3), the descriptives (§4), the exploratory analyses (§5) and the table and figure generators (§6–8) as one pipeline.
2. Test it **on synthetic data only**: the simulation generator plus smoke data covering both phases, both attention columns and all accepted versions.
3. Commit the pipeline locally (no push), record the hash in the specification, and mirror this plan and the hash to `FaccT2027/wsl_mirror/reports/`.
4. After recruitment closes: take **one** final export (app plus both surveys), run the frozen pipeline once, and write to `reports/final/` and the mirror.
5. Update the manuscript from the generated tables and figures (spec §8).

---

## 10. Items to reconcile before freezing

1. **Target:** the specification (§8, Appendix item) and the handover (§3) still say **256**. The author's decision (2 Dec) is **240** (30 per condition), with 82 places and the stopping rule. Correct both documents.
2. **Attrition sensitivity:** the manuscript Methods describe a sensitivity analysis including participants who left after at least one diagnostic trial. The frozen specification does not list it. Either add it as Sensitivity C before freezing, or remove the Methods sentence.
3. **Reason coding (6.2):** the specification adds a 10% hand check with Cohen's κ, which reverses the earlier "no hand coding" decision (4 Nov). This is fine if intended; the Methods must then describe it.
4. **Phase-2 consent and debrief:** record the corrected consent branch and the added debrief in the resumption amendment (no analysis change).
