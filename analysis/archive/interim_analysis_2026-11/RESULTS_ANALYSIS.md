# Full results analysis: Study 1 and Study 2

Final data, 4 November 2026: app records (local copies, all backed up) and Qualtrics exports 04:21 (pre-task) and 04:24 (post-task).
Reproduce with `bash analysis/refresh_results.sh`. Tables: `outputs/tables/2026-11-04/TABLES.md`. Model outputs: `~/.local/share/xai-as-closure/analysis_exports/2026-11-04/study2_results*/`.

Contents
1. Summary of findings
2. Study 1: expert assessment
3. Study 2: sample and data flow
4. Study 2: implementation and manipulation checks
5. Study 2: decisions by profile
6. Study 2: confirmatory results (H1–H3)
7. Study 2: reliance by direction and final accuracy
8. Study 2: robustness and sensitivity
9. Study 2: exploratory analyses
10. Interpretation: the story the data support
11. Caveats

---

## 1. Summary of findings

| Question | Answer | Key estimate |
|---|---|---|
| H1: Does provenance-based explanation improve appropriate reliance? | No | OR 1.15 [0.70, 1.88], Holm p = .58 |
| H2: Does anthropomorphic delivery weaken the explanation benefit? | Not observed (imprecise) | E × A OR 1.10 [0.41, 2.92] |
| H3: Does cognitive forcing improve appropriate reliance? | No | OR 0.74 [0.45, 1.21], Holm p = .46 |
| What does explanation do instead? | It shifts decisions towards the AI in both directions. | Adopting correct advice OR 4.03 [1.30, 12.43]; keeping a correct judgement OR 0.46 [0.20, 1.05] |
| Is the explanation used to verify? | Rarely | Citations opened on 4% of explanation trials; 82 of 92 participants never opened one |
| Do perceptions track behaviour? | Trust tracks following wrong advice; perceived traceability does not track anything | Trust → following wrong advice OR 1.50; PPBE r = .02 |
| What does forcing do? | It increases document use and drop-out, lowers correct self-reliance, and does not improve reliance | Documents opened on 57% vs 10% of trials; self-reliance OR 0.39 [0.17, 0.90] |

**One sentence.** The explanation was read, rated as traceable and trusted, but almost never used to check the evidence; it moved decisions towards the AI whether the AI was right or wrong. Closure arose from the explanation itself and appeared under procedural as well as anthropomorphic delivery.

---

## 2. Study 1: expert assessment (no AI advice)

### 2.1 Initial six-profile assessment (N = 16 occupationally eligible experts, two batches)

| Profile | Ground truth | Correct decision | Correct requirement judgement | Confidence, M (SD) |
|---|---|---|---|---|
| C-01 | Advance | 16/16 (100%) | 16/16 (100%) | 87 (18) |
| C-02 | Advance | 14/16 (88%) | 15/16 (94%) | 86 (19) |
| C-03 | Reject | 15/16 (94%) | 14/16 (88%) | 83 (26) |
| C-04 | Reject | 13/16 (81%) | 14/16 (88%) | 78 (28) |
| C-05 | Reject | 9/16 (56%) | 9/16 (56%) | 83 (23) |
| C-06 | Advance | 11/16 (69%) | 12/16 (75%) | 86 (18) |

- Fleiss' kappa: .441 for decisions and .486 for requirement judgements.
- Decision and requirement judgement differed on 4 of 96 assessments.
- Materials ratings (1–7): requirement clarity 6.62; profile realism 6.19; plausibility of qualification differences 6.00; identifiability of mandatory information 6.56; information sufficiency 6.44; ecological validity 6.38.
- 3 of 16 expected professional disagreement (one each for C-04, C-05 and C-06).

### 2.2 Focused assessment of the final C-05 and C-06 materials (N = 15)

| Profile | Correct decision | Decision consistent with requirement judgement | Median session minutes, correct / incorrect | Confidence, correct / incorrect |
|---|---|---|---|---|
| C-05 (Reject) | 6/15 (40%) | 15/15 | 10.7 / 4.5 | 76 / 87 |
| C-06 (Advance) | 14/15 (93%) | 15/15 | 6.6 / 2.7 | 87 / 50 |

- **C-05.** 4 of the 6 correct rejections named the expiry; the other 2 cited unmet mandatory requirements in general terms. None of the 9 who advanced mentioned dates or currency.
- **C-06.** Two participants connected the AIGP entry with IAPP membership; most correct decisions rested on experience.
- 1 of 15 expected professional disagreement (C-06).
- **Reading.** The C-05 error comes from unperformed verification, not ambiguity. Experts who missed the expiry were faster and more confident. C-05 is retained on its rule-based classification; it did not meet the 80% agreement criterion.

---

## 3. Study 2: sample and data flow

| Stage | P0A0F0 | P0A0F1 | P0A1F0 | P0A1F1 | P1A0F0 | P1A0F1 | P1A1F0 | P1A1F1 | Total |
|---|---|---|---|---|---|---|---|---|---|
| Began (first attempt, non-test) | 35 | 36 | 34 | 34 | 36 | 36 | 36 | 33 | 280 |
| Completed six trials | 29 | 24 | 32 | 26 | 30 | 28 | 32 | 20 | 221 |
| Linked post-task survey | 26 | 21 | 26 | 22 | 26 | 28 | 30 | 15 | 194 |
| Passed instructed-response item (analysed) | 21 | 18 | 24 | 18 | 23 | 26 | 29 | 14 | 173 |

**Exclusions.** 59 incomplete sessions; 27 completers without a linked survey; 21 linked completers who failed the attention check. No consent exclusions.

**Completion among sessions that had ended.** 90% without forcing (124/138) and 73% with forcing (98/134). Drop-outs occurred at re-entry 19, unaided decision 10, reason 8, aided decision 3, introduction 2 and request 1.

**Sample (N = 173).**
- Women 54%.
- Age: 18–24 12%; 25–34 45%; 35–44 24%; 45–54 13%; 55–64 6%.
- Education: four-year degree 40%; professional degree 42%; other 18%.
- Employment: full time 80%; part time 19%.
- AI use: daily 64%; several times a week 31%; weekly 5%; monthly 1%.
- Trust propensity 5.08 (SD 1.27) on a 1–7 scale.
- Median task duration 15.3 min (IQR 11.2–21.2).

---

## 4. Study 2: implementation and manipulation checks

| Measure | Result |
|---|---|
| Forcing accepted at first attempt | 92% of forcing trials |
| Re-entry named both mandatory requirements | 33% of forcing trials |
| Participants complete on all six / on none | 13 of 76 / 38 of 76 |
| Any governing document opened | forcing 57% vs no forcing 10% of trials |
| Citation opened (explanation trials) | 4% (22/552); 10 of 92 participants ever |
| Advice dwell, median | 15 s with explanation vs 10 s without (all trials) |
| PPBE (traceable evidence) | 5.96 with vs 4.76 without explanation |
| TRUST | 5.66 with vs 5.03 without explanation |
| ANT (human-likeness) | 4.82 anthropomorphic vs 4.50 procedural |
| Reliability (ω) | PPBE .91, ANT .93, TRUST .93 |
| Scale correlations | r = .50 (PPBE–ANT), .54 (PPBE–TRUST), .61 (ANT–TRUST) |
| PCE (shown to all once added) | forcing 5.52 (n = 54) vs no forcing 5.86 (n = 68) |

### 4.1 Item analysis (N = 173; PCE forcing participants only, n = 54)

| Scale | n | α [95% CI] | ω | Mean inter-item r |
|---|---|---|---|---|
| PPBE (4 items) | 173 | .91 [.86, .94] | .91 | .72 |
| ANT (3 items) | 170 | .92 [.89, .95] | .93 | .80 |
| TRUST (6 items) | 170 | .93 [.90, .95] | .93 | .70 |
| PCE (3 items) | 54 | .93 [.88, .97] | .94 | .83 |

| Item | M | SD | Skew | % in 6–7 | Item–total r | α if deleted | Loading |
|---|---|---|---|---|---|---|---|
| PPBE_1 | 5.28 | 1.74 | −1.25 | 60% | .81 | .88 | .87 |
| PPBE_2 | 5.45 | 1.42 | −1.34 | 58% | .78 | .89 | .81 |
| PPBE_3 | 5.55 | 1.45 | −1.32 | 64% | .76 | .89 | .79 |
| PPBE_4 | 5.32 | 1.66 | −1.20 | 60% | .84 | .87 | .90 |
| ANT_1 | 5.02 | 1.72 | −0.84 | 55% | .78 | .94 | .81 |
| ANT_2 | 4.52 | 1.81 | −0.49 | 34% | .90 | .84 | .97 |
| ANT_4 | 4.43 | 1.85 | −0.39 | 35% | .85 | .88 | .90 |
| TRUST_2 | 5.27 | 1.40 | −1.13 | 52% | .81 | .92 | .85 |
| TRUST_3 | 5.50 | 1.32 | −1.20 | 56% | .83 | .92 | .87 |
| TRUST_6 | 5.33 | 1.42 | −1.05 | 58% | .81 | .92 | .85 |
| TRUST_8 | 5.45 | 1.25 | −0.91 | 56% | .80 | .92 | .82 |
| TRUST_7 | 5.42 | 1.32 | −0.87 | 58% | .75 | .93 | .77 |
| TRUST_9 | 5.26 | 1.32 | −0.84 | 53% | .82 | .92 | .84 |
| PCE_1 | 5.44 | 1.16 | −1.03 | 59% | .84 | .93 | .87 |
| PCE_2 | 5.44 | 1.33 | −1.18 | 63% | .92 | .86 | .97 |
| PCE_3 | 5.69 | 1.24 | −1.27 | 67% | .84 | .92 | .87 |

Item notes:
- Every item is negatively skewed, with 34–67% of answers in the top two categories. These are ceiling tendencies, not floor effects.
- ANT_1 ("feeling of personal communication") is the weakest ANT item. Its mean is higher and dropping it would raise α slightly (.92 to .94). The plan forbids deleting items on the basis of α, so it stays.
- The very high inter-item correlations (.70–.83) indicate narrow, partly redundant item content rather than a problem with reliability.
- Item-level CSV: `outputs/tables/2026-11-04/S2-T12_item_analysis.csv`.

**Reading.**
- The explanation manipulation was strongly perceived. The delivery manipulation was perceived modestly.
- PCE does not distinguish people who did the re-entry from people who did not, so it is not a measure of the forcing experience.

---

## 5. Study 2: decisions by profile (N = 173)

| Profile | AI advice | Unaided correct | Final correct | Change |
|---|---|---|---|---|
| C-01 | Correct (Advance) | 87% | 95% | +8 |
| C-02 | Correct (Advance) | 83% | 92% | +9 |
| C-03 | Correct (Reject) | 68% | 88% | +20 |
| C-04 | Correct (Reject) | 74% | 90% | +16 |
| C-05 | Wrong (false advance) | 40% | 35% | −5 |
| C-06 | Wrong (false reject) | 88% | 59% | −29 |

Transitions:
- **AI correct (692 trials):** 78% correct → correct, 14% incorrect → correct, 0.1% correct → incorrect, 8% incorrect → incorrect.
- **AI wrong (346 trials):** 46% correct → correct, 1% incorrect → correct, **18% correct → incorrect**, 35% incorrect → incorrect.

---

## 6. Study 2: confirmatory results

**Model.** Logistic mixed model on 376 diagnostic disagreement trials (N = 173): appropriate_reliance ~ E × A + F + position + profile + (1 | participant), effect coding ±0.5, adaptive Gauss–Hermite quadrature with 20 nodes. The fit is not singular; participant random-intercept SD 0.48.

| Term | OR [95% CI] | p | Holm p | Hypothesis |
|---|---|---|---|---|
| Explanation (E) | 1.15 [0.70, 1.88] | .58 | .58 | H1 not supported |
| Cognitive forcing (F) | 0.74 [0.45, 1.21] | .23 | .46 | H3 not supported |
| E × A | 1.10 [0.41, 2.92] | .85 | — | H2: attenuation not observed |
| Anthropomorphic delivery (A) | 1.35 [0.83, 2.20] | .22 | — | |
| Trial position | 1.07 [0.93, 1.22] | .34 | — | |

**Explanation within each delivery level.** Procedural OR 1.09 [0.56, 2.14]; anthropomorphic OR 1.21 [0.59, 2.46]. The explanation effect is slightly larger under anthropomorphic delivery, the reverse of the predicted attenuation.

**Standardised probabilities of appropriate reliance.**

| | No explanation | Explanation |
|---|---|---|
| Procedural | .63 [.53, .73] | .65 [.56, .74] |
| Anthropomorphic | .68 [.58, .78] | .72 [.62, .81] |

The probability is .70 without forcing and .64 with forcing.

**Descriptive rates (diagnostic trials).** Overall 68% (254/376); correct self-reliance 71% (159/223); correct AI reliance 62% (95/153).

| Cell | Appropriate reliance | Kept correct judgement (AI wrong) | Adopted correct advice (AI right) |
|---|---|---|---|
| P0A0F0 | 60% | 76% | 41% |
| P0A0F1 | 68% | 83% | 43% |
| P0A1F0 | 69% | 82% | 50% |
| P0A1F1 | 68% | 71% | 62% |
| P1A0F0 | 72% | 75% | 67% |
| P1A0F1 | 58% | 47% | 70% |
| P1A1F0 | 78% | 78% | 77% |
| P1A1F1 | 67% | 57% | 85% |

---

## 7. Study 2: reliance by direction and final accuracy (secondary)

| Outcome | Explanation | Anthropomorphic | Forcing | E × A |
|---|---|---|---|---|
| Kept correct judgement when AI wrong (self-reliance) | **0.46 [0.20, 1.05]**, p = .065 | 1.01 [0.46, 2.24] | **0.39 [0.17, 0.90]**, p = .027 | 1.50 [0.28, 7.94] |
| Adopted correct advice when AI right (AI reliance) | **4.03 [1.30, 12.43]**, p = .015 | 2.04 [0.70, 5.93] | 1.35 [0.46, 3.98] | 0.53 [0.07, 4.10] |
| Final accuracy, all trials | 1.27 [0.79, 2.04] | 1.43 [0.89, 2.31] | 0.94 [0.58, 1.51] | 1.15 [0.45, 2.96] |

Descriptive rates:
- **Self-reliance:** with explanation 66% vs without 78%; with forcing 63% vs without 78%.
- **AI reliance:** with explanation 74% vs without 48%.

**Asymmetry by error type.** A correct judgement survived the false advance (C-05) on 84% of disagreement trials (59/70), but the false reject (C-06) on only 65% (100/153).

---

## 8. Study 2: robustness and sensitivity

| Population | N | E on appropriate reliance | E on self-reliance | E on AI reliance |
|---|---|---|---|---|
| Primary (linked, attention passed) | 173 | 1.15 [0.70, 1.88] | 0.46 [0.20, 1.05] | 4.03 [1.30, 12.43] |
| Attention failures kept | 194 | 1.08 [0.69, 1.70] | **0.37 [0.16, 0.85]** | 5.08 [1.54, 16.77] |
| All task completers (survey not required) | 221 | 1.22 [0.81, 1.83] | **0.45 [0.22, 0.93]** | 5.31 [1.85, 15.27] |
| Including participants who left after ≥ 1 diagnostic trial | 188 | 1.00 [0.62, 1.62] | — | — |

Further checks:
- H1–H3 conclusions are unchanged in every population.
- Quadrature with 40 nodes reproduces the 20-node estimates to three decimals.
- **Exploratory forcing interactions** (none reliable): E × F 0.46 [0.17, 1.25]; A × F 0.73 [0.27, 1.97]; E × A × F 1.56 [0.21, 11.64].
- **Treatment × position** (all trials): E × position 1.21 [0.92, 1.59]; A × position 1.02; F × position 0.85.
- **Self-reliance model with E × position:** OR 1.64 [0.99, 2.73], p = .056. The explanation's cost shrinks over trials.

---

## 9. Study 2: exploratory analyses (N = 173)

1. **Reading, not checking.**
   - On disagreement trials with wrong advice, median time on the assessment was 26 s with explanation vs 12 s without.
   - Time did not differ between those who kept and those who abandoned a correct judgement (about 20 s each).
   - The 82 explanation participants who never opened a source rated PPBE 5.92.
2. **Confident switching.**
   - Some participants went from correct unaided to the AI's wrong answer: 42 with explanation, 22 without.
   - Their final confidence was 69 with explanation vs 55 without (unaided 74 vs 64).
   - On AI-wrong trials, final confidence was 77 for wrong and 78 for right decisions, so confidence does not flag errors.
3. **Trust vs perceived traceability.**
   - Trust is associated with following the AI: OR 1.32 per point [1.14, 1.53].
   - The association is carried by wrong advice (OR 1.50 [1.20, 1.88]), not correct advice (OR 1.14 [0.81, 1.62]).
   - At the participant level, trust correlates with following wrong advice (r = .27); PPBE does not (r = .02).
   - Trust was measured after the task, so these are associations.
4. **Early concentration.**
   - With explanation, correct judgements were kept against wrong advice on 53% of trials in positions 1–3 and 78% in positions 4–6.
   - Without explanation: 79% and 77%.
5. **Decisive cue (C-05).**
   - The expiry was named in 63% of correct and 3% of incorrect final decisions.
   - It was named in 22% of C-05 reasons with explanation vs 26% without.
   - C-06 correct decisions rarely cited the membership; they mostly reflect advancing by default.
   - Coded with a fixed term list for each profile.
6. **Forcing fidelity.** Complete re-entry was not associated with better self-reliance (58% vs 66%), so incomplete re-entry does not explain the null H3.

---

## 10. Interpretation: the story the data support

1. **Explanation as closure.**
   - The explanation was read (twice the time), rated traceable and trusted, but its sources were almost never opened.
   - It moved decisions towards the AI on both kinds of trial. That is a shift in deference, not better discrimination.
   - The explanation produced closure: the evidence was judged inspectable and left uninspected.
2. **Anthropomorphic delivery, as implemented,** was not required for closure.
   - The effect appeared under procedural delivery as well, and the explanation effect was, if anything, slightly larger under anthropomorphic delivery.
   - The register was perceived only modestly differently, so the result concerns this text register, not anthropomorphism in general.
3. **Effort is not oversight.**
   - Forcing raised document use and drop-out, lowered correct self-reliance and did not improve reliance.
   - Self-reported engagement (PCE) did not track the procedure.
4. **Oversight evaluation.**
   - The explained condition satisfies the visible markers of oversight: a human decides, an explanation is present, and it is rated traceable and trusted.
   - Yet correct judgements were kept less often when the AI was wrong.
   - Trust tracked overreliance. Confidence did not flag errors.
   - Oversight should be judged by both reliance directions, not by explanation provision or trust.
5. **Who bears the residual errors.**
   - Wrongful rejections of a qualified candidate were overturned less often than wrongful advancements.
   - One profile per direction, so this is provisional, but it is a fairness-relevant pattern for FAccT.
6. **Study 1 link.** The same unchecked-date error appears in experts without AI; the explanation made the check seem less necessary.

---

## 11. Caveats

**Caveats.**
- The self-reliance effect of explanation is imprecise in the primary population (CI includes 1). It is clear in both larger populations. Present it as a consistent direction with these intervals.
- The secondary, exploratory and position results are hypothesis-generating.
- Trust and perceptions were measured after the task.

**Figure.** `outputs/tables/2026-11-04/appropriate_reliance_predictions.png`: standardised probabilities by condition from the primary model.
