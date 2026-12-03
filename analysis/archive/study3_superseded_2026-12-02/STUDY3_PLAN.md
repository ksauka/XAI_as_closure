# Study 3 plan and the full story: When Explanation Becomes Closure

> **Superseded (2 Dec 2026).** Study 3 is not being run. The author's decision is to complete Study 2 to its target of 256 analysable participants (32 per condition); see `analysis/study2/reports/N256_COMPLETION_AND_SELF_RELIANCE_SIMULATION_2026-11-09.md` and `study_CHI/STUDY2_MATERIAL_FREEZE.json` (v8, app v21). Sections 0–3 (governing claim, findings, related work, story) remain useful background. Sections 4–7 (Study 3 design, budget, timeline) do not apply.


Prepared 4 November 2026 after the Study 2 analysis; updated 14:05 with the author's budget decision and December timeline. Target venue: CHIWORK 2027 (ACM; single-column `manuscript, review, anonymous`; no page limit, typically 7,000–10,000 words; full-paper deadline **28 January 2027 AoE**).

Contents
Status (4 Nov, 14:05): FAccT 2027 withdrawn. Target CHIWORK 2027 (deadline 28 Jan 2027). Study 3 = budget-matched, two-arm, pre-registered replication (author decision). December is reserved for this work.
Venue decision (2 Dec 2026, author): **CHIWORK 2027 is final.** CSCW (PACM HCI, no fixed deadline; confirmed open on cscw.acm.org on 2 Dec) is the fallback only if CHIWORK rejects (decision 30 Mar 2027). No concurrent submission.
0. Governing claim
1. What we found in Studies 1 and 2 (1.1 anthropomorphism as amplifier; 1.2 behavioural logs)
2. Related work that carries the story
3. The full story
4. Study 3: design (two arms, budget-matched)
5. Sample size, cost and timeline
6. How Study 2 is used in the paper
7. Risks and decisions for the authors

---

## 0. Governing claim (use across Abstract, Results, Discussion and Conclusion)

> Explanation made corrective AI advice easier to accept, but it also made erroneous advice harder to resist. It increased deference to the AI rather than helping participants distinguish advice that should be followed from advice that should be challenged. Because perceived traceability and trust increased while the cited sources were rarely opened, this pattern constitutes closure: the explanation signalled that the recommendation was trustworthy and could be treated as settled.

**Definition.** Explanation becomes closure when its presence signals that the AI recommendation is credible, so users accept the recommendation without using the explanation to test whether it is correct.

**Why H1 was not supported, and why that matters.** Appropriate reliance did not improve because two effects moved in opposite normative directions:

> more acceptance of correct advice + more acceptance of incorrect advice = no overall improvement in appropriate reliance.

The finding is not merely that H1 was unsupported. It is *why*: explanation increased deference rather than discrimination.

**Role of anthropomorphism.** Anthropomorphic delivery is the proposed *amplifier* of closure. The pooled model cannot answer whether it amplified it, because it combines the two opposing consequences of following the AI. §1.1 answers it outcome by outcome. Until then, do not describe closure as weaker or stronger under anthropomorphic delivery.

---

## 1. What we found

Full numbers: `analysis/study2/RESULTS_ANALYSIS.md`. Final Study 2 data: 280 began, 221 completed, 194 linked, 173 analysed.

### Study 1: expert assessment, no AI

- **Initial review (16 recruiters).**
  - Agreement was high on four profiles (81–100% correct) and low on the two evidence-reconciliation profiles: C-05 56%, C-06 69%.
  - Fleiss' kappa .44 for decisions and .49 for requirement judgements.
- **Focused review of the final materials (15 participants).**
  - C-05 40% correct; C-06 93% correct.
  - Experts who missed the C-05 expiry were faster (4.5 vs 10.7 min) and more confident (87 vs 76).
  - None who advanced C-05 mentioned dates.
- **Meaning.** Even without AI, the error comes from verification that is never carried out, not from ambiguous rules.

### Study 2: 2 × 2 × 2 experiment (explanation × anthropomorphic delivery × cognitive forcing), N = 173

**Confirmatory results: none of the hypotheses was supported.**
- H1, explanation: OR 1.15 [0.70, 1.88].
- H3, forcing: OR 0.74 [0.45, 1.21].
- H2, attenuation by anthropomorphic delivery: not observed. OR 1.10 [0.41, 2.92]; if anything the explanation effect was larger with anthropomorphic delivery.

**What explanation did instead.** It shifted decisions towards the AI in both directions.
- Taking correct advice: 48% → 74%, OR 4.03 [1.30, 12.43].
- Keeping a correct judgement against wrong advice: 78% → 66%, OR 0.46 [0.20, 1.05].
  - Imprecise in the primary sample.
  - Clear in the larger samples: OR 0.37 [0.16, 0.85] at N = 194, and 0.45 [0.22, 0.93] at N = 221.
  - **This is the result Study 3 must confirm.**

**Read but not checked.**
- Twice the time was spent on explained advice (26 vs 12 s), but a cited source was opened on only 4% of explanation trials, and 82 of 92 participants never opened one.
- People rated the evidence as traceable anyway (PPBE 5.96 vs 4.76; 5.92 among those who never opened a source).

**Trust tracked the wrong cases.**
- Trust was associated with following the AI when it was wrong (OR 1.50 per point, p < .001), not when it was right (OR 1.14).
- Perceived traceability was unrelated to following wrong advice (r = .02).

**Confident errors.**
- Participants who abandoned a correct judgement after an explanation stayed confident: 69, against 55 without explanation.
- On wrong-AI trials, confidence was the same for right and wrong final decisions (78 vs 77).

**The effect appeared early.** With explanation, correct judgements were kept against wrong advice on 53% of trials in positions 1–3 and 78% in positions 4–6 (E × position OR 1.64, p = .056).

**Error asymmetry.** Wrongful rejections were overturned less often than wrongful advancements: correct judgement kept on 65% (C-06, false reject) vs 84% (C-05, false advance) of disagreement trials.

**Forcing (requirement re-entry).**
- More document use: 57% vs 10% of trials.
- Lower completion: 73% vs 90%.
- Lower correct self-reliance: OR 0.39.
- No gain in appropriate reliance.
- Complete re-entries did no better than incomplete ones.

**Measures.**
- PPBE, ANT and TRUST reliable (α .91–.93).
- ANT 4.82 vs 4.50 (a modest manipulation).
- PCE ratings did not distinguish people who had done re-entry from people who had not.

### 1.1 Did anthropomorphic delivery amplify closure? (explanation × delivery, analysed outcome by outcome)

Logistic mixed models with the same terms as the primary model (E × A + F + position + profile + participant intercept). The explanation effect is estimated within each delivery level. N = 173. This was run on 4 Nov after the main analysis, so it is exploratory.

| Outcome | E × A OR [95% CI] | Explanation effect, procedural | Explanation effect, anthropomorphic |
|---|---|---|---|
| Following the AI, all trials (1,038) | 0.65 [0.33, 1.28] | **1.81 [1.12, 2.91]** | 1.17 [0.72, 1.91] |
| Following the AI when it was wrong (346) | 0.57 [0.22, 1.51] | 1.52 [0.77, 3.01] | 0.87 [0.44, 1.72] |
| Following the AI when it was right (692) | 0.85 [0.17, 4.15] | 2.48 [0.88, 7.03] | 2.11 [0.64, 6.96] |
| Correct AI reliance (AI right, disagreement; 153) | 0.66 [0.07, 5.86] | **4.97 [1.02, 24.29]** | 3.26 [0.69, 15.44] |
| Correct self-reliance (AI wrong, disagreement; 223) | 1.43 [0.29, 7.06] | 0.38 [0.12, 1.25] | 0.55 [0.18, 1.68] |

Within the explanation-present conditions, procedural vs anthropomorphic delivery:
- **Citation opening:** 19 of 294 trials (6.5%) and 7 of 49 participants with procedural delivery; 3 of 258 trials (1.2%) and 3 of 43 participants with anthropomorphic delivery. Counts are too small for a stable model, so report them descriptively.
- **Time on the advice:** median 14.3 s vs 15.7 s (ratio 1.09 [0.92, 1.30]).
- **Final confidence when following wrong advice:** 76 vs 80 (no reliable interaction).
- **Trust:** no interaction; E1A0 5.64, E1A1 5.69 (E × A p = .89).
- **PPBE:** no interaction; 5.95 vs 5.98 (p = .36).
- **ANT:** highest with explanation and anthropomorphic delivery together (E1A1 5.12, against 4.40–4.61 elsewhere; E × A p = .43). The register was perceived most where it had the most text to carry.

**Reading.**
- No outcome shows that anthropomorphic delivery strengthened closure. Every interval is wide.
- Point estimates for following the AI and for taking correct advice point to a *larger* explanation effect under procedural delivery.
- The loss of correct self-reliance looks similar under both (ORs 0.38 and 0.55).
- The one observation in the amplifier direction: anthropomorphic delivery went with even less source checking (1.2% vs 6.5% of trials), but there are very few events.

**Wording for the paper:** "As implemented, anthropomorphic delivery did not reliably amplify closure; the explanation-induced deference appeared under procedural delivery as well, and the outcome-specific interactions were imprecise." Do not claim closure was weaker under anthropomorphic delivery.

### 1.2 Behavioural-log analysis (Codex, exploratory; `analysis/study2/reports/BEHAVIOURAL_LOG_ANALYSIS_RESULTS_2026-11-04.md`)

Run on the frozen primary population (N = 173) with `analysis/study2/run_behavioural_log_analysis.R`. Every number overlapping with §1 and §1.1 matches. It adds:

- **One common movement.**
  - Explanation raised AI following on all 376 disagreement trials: OR 2.60 [1.39, 4.86].
  - It did so under both registers: procedural OR 3.20 [1.31, 7.81]; anthropomorphic OR 2.11 [0.89, 5.04].
- **Access does not equal verification.**
  - On wrong-advice trials with an explanation, a citation or post-advice document opening occurred on 12% of trials where participants *abandoned* a correct judgement, against 5% where they kept it.
  - A click records access, not comparison. **So a citation-click gate would be an inadequate verification intervention.** A future intervention must require a substantive comparison between the recommendation and its cited evidence, and stay neutral across profiles.
- **Explanation displaces confident judgements.**
  - Higher unaided confidence protected correct judgements against wrong advice: OR 1.66 per 10 points.
  - When the participant was wrong and the AI right, confidence resisted correction (OR 0.71), and explanation weakened that resistance (interaction OR 1.80 [1.08, 3.01]).
  - Explanation is not only persuading the uncertain.
- **Early concentration, by register.** Correct judgements kept against wrong advice, explanation vs no explanation:

  | Trials | Procedural | Anthropomorphic |
  |---|---|---|
  | Positions 1–3 | 49% vs 77% | 59% vs 81% |
  | Positions 4–6 | 78% | 79% |

- **Forcing × explanation (post hoc concern, not a result).**
  - With explanation, following wrong advice rose from 23% to 49% when forcing was added; without explanation it went from 21% to 23%.
  - Forcing reduced self-reliance with explanation (OR 0.25 [0.08, 0.77]) but not without it (OR 0.71). The interaction itself was imprecise (OR 0.35 [0.07, 1.72]).
- **Comparison with Buçinca et al. (2021).**
  - Their forcing changed *access* to the AI recommendation and reduced overreliance. Ours added effort *before an unchanged* assessment and did not.
  - Write this as a difference in where the intervention is placed, not as a failed replication.
  - Their proposal that explanations act as a general competence signal is supported by our explanation result.
- **Sparse access models did not converge.** Report source access descriptively only.

**Implications.**
- **Results order:** lead with the two-direction finding. Then characterise it with AI following, assessment time, source access, confidence and the early-trial pattern.
- **Discussion:** add the Buçinca placement comparison; keep forcing × explanation explicitly post hoc.
- **Study 3:** record unaided confidence, source access and assessment time again (already planned). Dropping the click gate is now justified on substance as well as budget.

**Weak points Study 3 fixes.**
1. The key self-reliance effect is secondary and imprecise.
2. Only two AI-wrong profiles, so few self-reliance opportunities, especially on C-05.
3. Three factors spread the sample thinly; anthropomorphic delivery and forcing added noise without effect.
4. Interim inspections and post hoc sensitivity analyses.
5. The mechanism ("not checking") was inferred from traces, not manipulated.

---

## 2. Related work that carries the story

Entries marked *(in bib)* are already in `references_for_review.bib`. **New** entries were verified on 4 Nov 2026 and need adding to the bibliography.

**Human oversight is assumed, not shown, to work.**
- **New:** Green, B. (2022). The flaws of policies requiring human oversight of government algorithms. *Computer Law & Security Review* 45. arXiv:2109.05067.
  - Reviews 41 oversight policies.
  - Finds no evidence that people can perform the oversight they are assigned.
  - Argues such policies legitimise flawed algorithms.
  - This is our opening frame.
- Sterz et al. (2024), *On the quest for effectiveness in human oversight*, FAccT *(in bib)*. Oversight must be effective, not nominal.

**Explanations raise acceptance, not discrimination.**
- Bansal et al. (2021) *(in bib)*: explanations increased acceptance of AI recommendations regardless of correctness.
- Kim et al. (2025), CHI *(in bib)*: explanations increased reliance on correct and incorrect LLM answers; sources reduced reliance on incorrect ones.
- Schemmer et al. (2023) *(in bib)*: correct self-reliance vs correct AI reliance; our outcome framework.
- **New:** Cecil, J., Lermer, E., Hudecek, M. F. C., Sauer, J., & Gaube, S. (2024). Explainability does not mitigate the negative impact of incorrect AI advice in a personnel selection task. *Scientific Reports* 14, 9736. https://doi.org/10.1038/s41598-024-60220-5.
  - Five pre-registered experiments, N = 1,403, students and HR employees.
  - Participants failed to reject incorrect advice, and explainability did not reduce overreliance.
  - **The closest prior result in our domain.** We extend it by separating both reliance directions and showing that the explanation's evidence goes unchecked.

**Citations and sources signal checkability without being checked.**
- **New:** Ding, Y., Facciani, M., Poudel, A., Joyce, E., Aguinaga, S., Veeramani, B., Bhattacharya, S., & Weninger, T. (2025). Citations and trust in LLM generated responses. *AAAI-25*. arXiv:2501.01303.
  - Citations increased trust even when random; trust fell when participants checked them (an "anti-monitoring" account).
  - **This directly supports "rated traceable, not traced".**
- **New:** Liu, N. F., Zhang, T., & Liang, P. (2023). Evaluating verifiability in generative search engines. *Findings of EMNLP 2023*. arXiv:2304.09848.
  - Only 51.5% of generated sentences were fully supported by their citations.
  - Shows why unchecked citations matter.
- Eiband et al. (2019) *(in bib)*: placebic explanations raise trust like real ones.
- Fok & Weld (2024) *(in bib)*: explanations help only if they enable verification.
- Martin-Boyle et al. (2026) *(in bib)*: claim–evidence interface; trust and behaviour diverged.

**Forcing and effort.**
- Buçinca et al. (2021) *(in bib)*: cognitive forcing reduces overreliance, but users dislike it.
- De Jong et al. (2025) *(in bib)*: forcing reduced reliance on correct as well as incorrect advice.
- Vasconcelos et al. (2023) *(in bib)*: verification depends on its cost relative to the task.
- **Study 3's verification gate** tests the cheapest form of forcing aimed directly at checking the evidence.

**Deference in hiring and the public sector.**
- **New:** Alon-Barkat, S., & Busuioc, M. (2023). Human–AI interactions in public sector decision making: "automation bias" and "selective adherence" to algorithmic advice. *Journal of Public Administration Research and Theory* 33(1), 153–169. https://doi.org/10.1093/jopart/muac007.
  - Adherence depends on whether the advice fits prior expectations.
  - Relevant to our false-reject/false-advance asymmetry.
- Wilson et al. *(in bib)*: recruiters followed AI recommendations at high rates. The University of Washington AIES '25 study reports people following biased AI hiring advice up to 90% of the time. Check this is the same group as `wilson_resume_2026` before citing both.
- Surati et al. (2026) *(in bib)*: recruiters accept AI output with little verification while feeling in control.

---

## 3. The full story

*The governing claim in §0 is the spine of this story; the paragraphs below expand it for the Introduction and Discussion.*

Human oversight is the main safeguard that regulation and organisations place on AI in consequential decisions such as hiring. The assumption behind it is simple: a person who sees the recommendation, and can override it, will catch the system's errors. Explanations are meant to make that possible. A provenance-based explanation links each claim to the passage it rests on, so a reviewer can check whether the evidence supports the recommendation. Yet a growing body of work suggests the assumption is fragile. Policies requiring oversight rarely show that people can perform it, explanations often raise acceptance of AI advice whether or not the advice is correct, and citations can increase trust even when they are irrelevant and unchecked. In personnel selection specifically, making AI advice more explainable has not reduced the acceptance of incorrect recommendations.

We examine what an explanation does to oversight when it is the reviewer's job to catch the AI's mistakes. Our account is that an explanation can produce closure: it settles a decision by making the evidence *seem* inspectable, so the reviewer accepts the recommendation without inspecting anything. If this is right, explanation should not improve appropriate reliance overall. Instead it should move decisions towards the AI in both directions: more correct advice accepted, and more correct judgements abandoned when the AI is wrong. Perceived transparency and trust should rise even though verification behaviour does not. An oversight evaluation based on the presence of explanations, or on users' trust in them, would then record success exactly where oversight is failing.

Study 1 established the decision standard and showed the gap that explanation might fill. Recruitment experts assessing six candidates without AI agreed on clear cases but often missed the one check that decided a borderline case, an expired certification. Those who missed it were faster and more confident than those who caught it. The error lay in verification that never happened, not in ambiguous rules.

Study 2 tested whether provenance-based explanation improves appropriate reliance, whether anthropomorphic delivery weakens that benefit, and whether a requirement re-entry step improves reliance. None of these predictions held. Explanation did not improve appropriate reliance; it raised the adoption of correct advice and lowered the retention of correct judgements against incorrect advice. Participants spent twice as long on explained advice but almost never opened the cited sources, and still rated the evidence as traceable. Trust was associated with following wrong advice, not right advice, and participants who abandoned a correct judgement after an explanation did so with confidence. Anthropomorphic delivery, the proposed amplifier, did not reliably intensify the pattern: explanation-induced deference appeared under plain procedural language too, and the outcome-specific interactions were imprecise. Requirement re-entry made people open documents but did not help them resist wrong advice, and it increased drop-out. Study 2 thus showed a coherent pattern, but its key element, lost self-reliance, was secondary and imprecise, and its mechanism, the failure to check, was inferred rather than tested.

Study 3 tests the closure effect directly in a pre-registered experiment designed to give it a fair chance to appear. It compares no explanation with the same provenance-based explanation, in plain procedural language and without any forcing step, and it makes the AI wrong on three of the six profiles so that every participant has several chances to keep or abandon a correct judgement. The prediction, registered before data collection, is that explanation reduces correct self-reliance while increasing the acceptance of correct advice. Source opening, trust and confidence are recorded again, so the second study can show whether the evidence is again left unchecked. A pooled estimate across Study 2 and Study 3 gives the most precise answer to the central question: does an explanation make reviewers less likely to keep a correct judgement when the AI is wrong?

The contribution is a behavioural account of why explained AI advice can weaken the oversight it is meant to support. It rests on three pieces of evidence: separating the two directions of reliance, recording what reviewers actually do with the evidence, and confirming the closure effect in a pre-registered replication. The implication for work practice and governance is concrete. Human oversight of AI-assisted hiring should be evaluated by whether reviewers keep correct judgements when the system is wrong while still accepting its corrections. The presence of explanations, the transparency users perceive and the trust they report are not evidence that oversight works. Because wrongful rejections were the errors reviewers caught least, this matters most for the candidates such systems screen out. The natural next test is an intervention that requires reviewers to compare the recommendation with its cited evidence. Study 2 showed that merely opening a source did not distinguish reviewers who resisted wrong advice from those who deferred.

---

## 4. Study 3: design (two arms, budget-matched)

**Budget (author decision).** The same number of participants as Study 2: about 280 starters.

**Expected yield.** About 220 analysable (about 110 per arm). Study 2's two largest losses do not recur:
- forcing drop-out: completion without forcing was 90%;
- the backup outage, which caused most survey-linkage losses.

### Design
- **Between participants, two arms, randomised 1:1.** Both arms use procedural delivery and no requirement re-entry.
  - **A. No explanation.** Verdict only; the full candidate file, job description and policy are available (as Study 2 P0A0F0).
  - **B. Provenance-based explanation.** The frozen rationale with claim-linked citations (as Study 2 P1A0F0).
- **Same task, platform and flow as Study 2:** unaided decision and confidence, then the AI assessment, then final decision, confidence and the one-line reason, for six profiles in random order.
- **Dropped, and why:**
  - **Anthropomorphic delivery.** No evidence it amplified closure (§1.1).
  - **Requirement re-entry.** No benefit and more drop-out.
  - **The verification gate.** Three arms at this budget give only about .46–.64 power per test. A click gate would also be an inadequate measure of verification (§1.2). A future intervention should require a substantive comparison of recommendation and evidence.

### Materials
- The same six validated profiles and documents (Study 1; material freeze v8).
- **Three of six recommendations are wrong.** **C-02 (correct Advance) becomes a false reject**, joining C-05 (false advance) and C-06 (false reject).
  - C-02's unaided accuracy was 83%, so it creates many self-reliance opportunities.
  - Write an incorrect rationale for C-02 in C-06's style: real citations, a misreading of a requirement.
  - Ground truth follows the rules, so it is unchanged; no new expert validation is needed.
  - New material freeze (v9) with its manifest hash.
- **Expected self-reliance opportunities:** about 2.1 per participant (unaided accuracy .40, .88 and .83 on the three wrong profiles), against about 1.3 in Study 2.
- **Disclosure:** AI accuracy is 50% (3 of 6). Participants are told the AI will not always be correct. Report overall trust.

### Hypotheses (pre-registered)
- **H1 (primary, one-sided):** correct self-reliance is lower with explanation (B) than without (A). The one-sided test is justified by the Study 2 direction.
- **H2 (secondary, one-sided):** correct AI reliance is higher with explanation.
- **Planned descriptive and secondary outcomes:**
  - source opening (expected to be rare);
  - time on the assessment;
  - final accuracy;
  - trust and PPBE by arm;
  - the trust–overreliance association;
  - confidence on trials where the AI was wrong;
  - false-reject vs false-advance profiles.
- **Pooled estimate (pre-registered, secondary):** a random-effects combination of the explanation effect on correct self-reliance across Study 2 (no explanation vs explanation) and Study 3 (A vs B). The confirmatory test is Study 3 alone.

### Outcome and analysis
- **Correct self-reliance:** on trials where the AI was wrong and the unaided decision was correct, whether the final decision stayed correct (1/0).
- **Model:** logistic mixed model, `y ~ arm + profile + position + (1 | participant)`, adaptive quadrature.
  - Report the OR, 95% CI and the one-sided p.
  - Report standardised probabilities.
- **H2:** the same model on correct AI reliance.
- **Code:** reuse `run_results_analysis.R` and `build_tables.py`, adapted to two arms. Freeze the code and record its hash in the pre-registration.

### Population and exclusions (pre-registered)
- **Recruitment:** the same Prolific occupational prescreen as Study 2 (both phases' categories). **All Study 1 and Study 2 participants are excluded** (Prolific block list).
- **Analysis population:** complete sessions, a linked post-task survey and a passed attention check.
- **Sensitivity populations, pre-registered this time:** attention failures kept, and all completers.
- **Fixed sample, no outcome inspection during collection.** Only implementation monitoring (completion, balance, technical errors). Recruitment stops at the target number of starters.

### Questionnaire (shortened)
- **Pre-task:** consent, AI use, trust propensity.
- **Post-task:**
  - PPBE (4 items);
  - TRUST (6 items, with the attention item);
  - ANT (3 items, for comparability);
  - demographics.
- **Dropped:** PCE and the agency block.
- **Fix:** test the full Prolific → Qualtrics → app → Qualtrics → Prolific path, including completion codes, in a pilot.

### Implementation
1. Two locked condition apps (A, B), built from the Study 2 code base with new `study3` entry points.
2. The C-02 false-reject recommendation and rationale; material freeze v9.
3. Keep the v20 behaviour: completion on local save, the backup timer, quota-aware saves.
4. Tests: the new profile mapping, the full journey for each arm, and the return path.

### Pre-registration (OSF or AsPredicted), before any Study 3 data
The pre-registration contains:
- H1 and H2, outcome definitions, model, one-sided tests;
- target N and the stopping rule;
- exclusions and sensitivity populations;
- the pooled estimate;
- frozen code (hash), material manifest and power simulation.

It also states that Study 3 was designed after Study 2's exploratory findings.

---

## 5. Sample size, cost and timeline

### Power (`analysis/study3/power_simulation_budget.R`; 400 simulations per cell)

| Design | Analysable per arm | H1 power at OR 0.5 (Study 2 estimate), two-sided / one-sided | At OR 0.6, two-sided / one-sided |
|---|---|---|---|
| **2 arms (chosen)** | **110** | **.84 / .89** | .54 / .66 |
| 2 arms, if the yield matches Study 2 | 88 | .70 / .78 | .54 / .62 |
| 3 arms with the gate (rejected) | 58 | .46 / .64 | .26 / .40 |

**Reading.**
- If the true effect is close to Study 2's, the study is well powered.
- If it is smaller, power is moderate. In that case the pooled estimate across both studies carries the precision.

### Cost
- About the same as Study 2.
- Raising pay from £2.07 to about £2.50 (about £10 an hour at the observed ~15 min median) adds about 20%.
- A technical pilot of about 20 participants adds a little more.

### Timeline (December reserved for this work)

| When | Work |
|---|---|
| 4–14 Nov | Freeze the design; write the C-02 rationale; build the two apps; **submit the ethics amendment**; shorten the Qualtrics survey |
| 15–24 Nov | App tests and full journeys; technical pilot (about 20 participants, excluded); pre-register |
| 25 Nov–6 Dec | Main data collection (~280 starters; finish before the Christmas slowdown) |
| 7–13 Dec | Pre-registered analysis; pooled estimate; tables |
| 7–20 Dec, in parallel | Independent double coding of the free-text reasons, Studies 2 and 3 (two coders plus adjudication) |
| 14 Dec–5 Jan | Write the three-study paper for CHIWORK (single-column ACM; 7,000–10,000 words; AI-use disclosure; anonymisation) |
| 6–19 Jan | Co-author review (Monika, Frederik); revise |
| 20–28 Jan | Final checks; supplementary materials and anonymised repository; submit |

**Critical path:** ethics approval. If the amendment is slow, data collection moves into mid-December. That is still workable, because analysis takes about a week.

---

## 6. How Study 2 is used in the paper

1. **The main study, reported in full:** H1–H3 not supported; deference rather than discrimination; read but not checked; trust tracking wrong advice; confident errors; the anthropomorphism-as-amplifier analysis; the error asymmetry.
2. **Findings Study 3 does not repeat:**
   - anthropomorphic delivery did not amplify closure;
   - forcing added effort and drop-out without benefit, compared with Buçinca et al. by where the intervention is placed;
   - the post hoc forcing × explanation concern;
   - PCE did not track the procedure;
   - source access does not equal verification.
3. **The discovery behind Study 3:** its effect sizes set the power; its design weaknesses set Study 3's changes.
4. **The pooled estimate with Study 3.**
5. **Safety net:** if Study 3 does not replicate, Study 2 is still reported, with the pooled interval.

**Paper structure:**
- Study 1: materials, and the unchecked-verification baseline.
- Study 2: the full factorial and the closure pattern.
- Study 3: the pre-registered replication.
- General discussion: explanations as credibility signals, and how human oversight should be evaluated.

---

## 7. Risks and decisions for the authors

**Decisions needed now:**
1. Approve the two-arm design and flipping **C-02** to a false reject.
2. Ethics: amendment or new application. Submit this week.
3. Pre-registration platform: OSF or AsPredicted.
4. Pay level: £2.07 or about £2.50.
5. Monika's and Frederik's agreement to the three-study structure.

**Risks and mitigations:**
- **Study 3 does not replicate.** It is pre-registered, so report it. The paper becomes "explanations did not improve oversight; their cost to self-reliance is uncertain", with the pooled estimate. Decide this framing now.
- **50% AI accuracy lowers trust overall.** Measure it and report it. The comparison between arms stays fair, because both arms see the same accuracy.
- **Technical failures.** Use the v20 completion behaviour and the backup timer; pilot the full return path; launch in batches; never bulk-download through the GitHub API during collection.
- **Prolific pool too small** after excluding Studies 1 and 2. Check the eligible count before the pilot; widen the prescreen as in Study 2 Phase 2 if needed, and pre-register that.
- **CHIWORK requirements:**
  - disclose AI used in the research (analysis code, table generation, term-list coding, how the assistant messages were produced);
  - full anonymisation, including no study location and no grant numbers.
