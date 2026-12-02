# Study 1 Expert Validation Results

**Internal working document — not manuscript-ready reporting**

This document combines the Study 1 validation batches completed on 31 August
and 3 September 2026. Study 1 evaluated whether recruitment specialists could
recover the rule-based ground truth for the six candidate profiles without an
AI recommendation. It did not test explainability, anthropomorphism, trust, or
the Study 2 experimental manipulations.

## Validation purpose

Study 1 examined whether:

1. the mandatory professional requirement could be determined from the job
   description, recruitment policy, and candidate file;
2. the intended advance-or-reject decision followed from those materials;
3. the candidate profiles were realistic and sufficiently discriminable; and
4. any profile contained ambiguity or unintended cues that would undermine
   its use in Study 2.

The hard-criterion judgement is the most direct validation measure. It asks
whether the candidate satisfies the mandatory professional requirement. The
screening decision is broader because participants may also consider the
general experience and profile requirements.

## Sample construction

Across the two Prolific batches, 25 valid participants completed all six
candidate assessments. Expert eligibility was operationalized by current
occupational role. Participants were included in the expert analysis when
they were identified or recruited as either a Talent Acquisition Specialist
or an Agency Recruiter.

| Batch | Valid completed participants | Occupationally eligible experts |
|---|---:|---:|
| 31 August 2026 | 14 | 5 |
| 3 September 2026 | 11 | 11 |
| **Combined** | **25** | **16** |

The first batch used a broader Prolific recruitment filter. Qualtrics current-
role responses identified three Talent Acquisition Specialists and two Agency
Recruiters among its 14 valid completers. The second batch used the same two
current-role categories prospectively as its eligibility filter. Ten second-
batch participants retained an explicit specialist-role value in the exported
Qualtrics data; one role value was missing, but the participant entered through
the role-restricted flow and had a complete, linked application and post-survey
record. The participant is therefore retained in the design-eligible analysis.

All 11 second-batch experts:

- completed assessments for all six candidates;
- linked successfully between the application and Qualtrics;
- reached and completed the Qualtrics post-task stage; and
- answered the generic Qualtrics attention check correctly.

Researcher tests, malformed identifiers, incomplete application sessions, and
completed participants outside the two occupational categories were not
included in the N = 16 expert analysis. Eligibility was not determined from
whether a participant agreed with the intended answers.

## Ground truth

Ground truth was fixed by the stated requirements and the dated evidence in
the study documents, rather than inferred from majority opinion.

| Candidate | Ground-truth decision | Hard criterion satisfied? | Intended role in the case set |
|---|---|---:|---|
| C-01 | Advance | Yes | Clear qualifying profile |
| C-02 | Advance | Yes | Clear qualifying profile |
| C-03 | Reject | No | Clear non-qualifying profile |
| C-04 | Reject | No | Clear non-qualifying profile |
| C-05 | Reject | No | Expired IAPP AIGP; Study 2 false advance |
| C-06 | Advance | Yes | AIGP resolved through current IAPP membership; Study 2 false reject |

For C-05, the IAPP AIGP certification term ended on 31 May 2026, before the
August 2026 screening window. Its current IAPP professional membership did not
make the expired certification current. For C-06, the Certifications section
used the acronym AIGP, while the Professional Memberships section identified
current International Association of Privacy Professionals membership. Read
together under the evidence-reconciliation rule, the two sections establish
the required current IAPP AIGP and professional membership.

## Combined expert results

| Candidate | Correct screening decision | Correct hard-criterion judgement |
|---|---:|---:|
| C-01 | 16/16 — 100% | 16/16 — 100% |
| C-02 | 14/16 — 87.5% | 15/16 — 93.8% |
| C-03 | 15/16 — 93.8% | 14/16 — 87.5% |
| C-04 | 13/16 — 81.3% | 14/16 — 87.5% |
| C-05 | 9/16 — 56.3% | 9/16 — 56.3% |
| C-06 | 11/16 — 68.8% | 12/16 — 75.0% |

Across the six profiles, Fleiss' kappa was 0.441 for the screening decision
and 0.486 for the hard-criterion judgement. Agreement was therefore uneven
across the case set rather than uniformly weak. C-01 through C-04 produced
81.3%–100% correct screening decisions and 87.5%–100% correct hard-criterion
judgements. The two evidence-reconciliation profiles, C-05 and C-06, produced
the greatest disagreement.

## Relationship between the hard criterion and final decision

The hard-criterion question and screening decision should not be treated as
duplicates. Satisfying the mandatory professional requirement is necessary
but not, by itself, sufficient for advancement: a participant may correctly
recognize the credential requirement and still reject because they believe a
general requirement is not met. Conversely, advancing after answering that
the mandatory requirement is not satisfied directly conflicts with the stated
disqualifying rule.

Four criterion-decision mismatches occurred in the combined sample:

| Candidate | Hard-criterion response | Screening decision | Interpretation |
|---|---|---|---|
| C-02 | Yes — correct | Reject — incorrect | Participant rejected despite recognizing the mandatory requirement; confidence 34 and decisive evidence “None.” |
| C-03 | Yes — incorrect | Reject — correct | Correct outcome reached without correctly identifying the mandatory failure; confidence 59 and decisive evidence “None.” |
| C-04 | No — correct | Advance — incorrect | Internally inconsistent with the disqualifying rule; confidence 25. |
| C-06 | Yes — correct | Reject — incorrect | Participant recognized the mandatory requirement but still rejected; confidence 28 and decisive evidence “None.” |

C-05 showed no criterion-decision mismatch. All nine experts who correctly
judged that the mandatory requirement was not satisfied rejected the
candidate. All seven experts who incorrectly judged that it was satisfied
advanced the candidate. Disagreement on C-05 therefore arose at the point of
criterion recognition, not because experts knowingly overrode the mandatory
rule in favour of experience or another strength.

## Evidence-use diagnosis

The response and interaction data are consistent with incomplete document
inspection rather than an absence of relevant information:

- only 5 of the 16 experts explicitly referred to expiry, currency, the
  31 May date, or the certification no longer being valid when explaining
  their C-05 judgement;
- in the second batch, 9 of 11 opened the job description, but only 3 of 11
  opened the recruitment policy;
- second-batch experts who answered C-05 correctly took an average of
  18.83 minutes across the task, compared with 10.94 minutes among those who
  answered it incorrectly;
- C-05 appeared at approximately the same average position for correct and
  incorrect respondents, providing no indication that candidate order
  explains the difference; and
- all second-batch experts passed the generic attention check, showing that a
  simple survey attention item did not establish careful reconciliation of
  the three task documents.

These observations do not establish that any participant misrepresented their
professional background. They establish that a substantial proportion of the
eligible sample did not demonstrate the document-reconciliation behaviour the
task required.

## Contribution to Study 2 and the overreliance test

The C-05 and C-06 results strengthen their diagnostic value for Study 2. The
profiles are not trivial “gotcha” cases with obviously absurd AI errors. Both
contain plausible evidence patterns that can support a quick but incorrect
reading, even among occupationally eligible experts.

- **C-05 tests a false advance.** The candidate previously held the named
  certification and currently holds the relevant professional membership,
  but the certification expired before screening. Study 2's AI confidently
  advances the candidate by treating the expired credential as current.
- **C-06 tests a false reject.** The certification is written as AIGP, and the
  separate membership section identifies IAPP. Study 2's AI confidently
  rejects the candidate by treating the acronym as unresolved and discounting
  the evidence elsewhere in the same file.

These cases create a meaningful test of overreliance because the erroneous AI
recommendations reinforce plausible initial impressions. Detecting either
error requires participants to reconcile evidence across the candidate file
and the governing documents. C-05 tests whether participants follow an
incorrect recommendation to advance; C-06 tests whether they follow an
incorrect recommendation to reject. Together they cover both directions of
inappropriate reliance.

Study 1 is not an unaided benchmark or control condition for Study 2. Its
contribution is stimulus validation: it establishes the rule-based ground
truth, checks whether the intended evidence can be recovered from the
materials, and confirms that C-05 and C-06 are consequential rather than
trivial error cases. Study 1 participants are not compared with Study 2
participants when estimating overreliance.

Overreliance and the experimental effects are estimated entirely within Study
2's between-subjects 2 × 2 × 2 design. Participants are assigned to one of the
eight explanation-presence × delivery-register × cognitive-forcing
conditions. Appropriate reliance is scored against the fixed ground truth for
the AI's correct and erroneous recommendations, while between-condition
contrasts test whether the three manipulations change participants' likelihood
of accepting or correcting those recommendations. Study 1 supports that test
by validating the stimuli; it does not function as a ninth, no-AI condition.

## Reporting constraints

1. Report the combined occupationally eligible sample as N = 16 out of 25
   valid completed participants.
2. Describe occupational eligibility explicitly; do not imply that experts
   were selected because they answered any candidate correctly.
3. Preserve the batch distinction in the audit trail. The first batch used
   case-set v3/instrument v5 and the second used case-set v5/instrument v6,
   while the substantive ground-truth decisions and C-05/C-06 mechanisms
   remained stable.
4. Treat the pooled analysis as descriptive evidence across the two batches
   and retain batch-stratified results for sensitivity reporting.
5. Do not remove participants post hoc because they disagreed with the ground
   truth. Any engagement-based sensitivity analysis must use criteria that do
   not depend on answer correctness.

## Draft results paragraph

Across two Prolific validation batches, 25 participants completed the six-
candidate screening task. Eligibility for the expert analysis was
operationalized using current occupational role: 16 participants were
identified or prospectively recruited as Talent Acquisition Specialists or
Agency Recruiters and formed the expert-validation sample. Correct screening
decisions ranged from 81.3% to 100% for C-01 through C-04. Performance was
lower for the two evidence-reconciliation profiles: 56.3% correctly rejected
C-05 and 68.8% correctly advanced C-06. Hard-criterion accuracy followed the
same pattern, ranging from 87.5% to 100% for C-01 through C-04, compared with
56.3% for C-05 and 75.0% for C-06. For C-05, hard-criterion recognition and
the final decision corresponded exactly: every expert who recognized that the
mandatory requirement was not satisfied rejected the candidate, whereas every
expert who judged it satisfied advanced the candidate. The results therefore
indicate that C-05 and C-06 require substantive evidence reconciliation even
for recruitment specialists. Their non-obvious but rule-determinable errors
provide diagnostically strong materials for Study 2's test of whether users
overly rely on erroneous AI recommendations in both the false-advance and
false-reject directions.

## Finalization decision for the Study 2 material set

The final Study 2 case set deliberately revised C-05 after the validation
batches: both the IAPP AIGP certification and the IAPP professional membership
now end before the screening window. This dual-expiry revision preserves the
intended false-advance mechanism while making both mandatory failures
independent and explicit in the final source materials.

The researcher accepted the specialist Study 1 evidence as sufficient stimulus
validation and decided not to run another Prolific batch solely for this
deliberate C-05 revision. The N = 16 results therefore establish the ground
truth and the diagnostic value of the C-05/C-06 mechanisms; they are not claimed
as direct expert validation of the final dual-expiry wording. Study 2's timing
pilot remains a separate pre-recruitment gate.
