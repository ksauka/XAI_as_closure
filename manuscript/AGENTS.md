# CHIWORK authoritative manuscript instructions

Current status override, 9 November 2026: Study 2 is complete. Use the realised data and current analysis records; do not treat prospective statements below as the present study status. Current status override, 3 December 2026: `main.tex` is the single authoritative manuscript file; the old split section files are in `archive/sections_2026-11-04/` and are not drafting sources. Earlier versions of `main.tex` in `archive/` are for comparison only.

These instructions apply to every file under this project. They govern academic drafting, revision, review, citation checking, and LaTeX editing. The user's instruction in the current conversation takes precedence when it explicitly changes a project decision.

## Mandatory writing modules

For academic prose, use the following modules together rather than treating any one of them as sufficient:

- `../audit/phrasebank/academic-flow/SKILL.md`
- `../audit/phrasebank/academic-flow/references/flow-principles.md`
- `../audit/phrasebank/baseline/academic-writing.txt`
- `../audit/phrasebank/baseline/machinic-writing-scan.txt`
- `/home/suvh/projects/writing_skill/academic-review.txt` when that WSL source is accessible

The Academic Phrasebank materials are references for communicative functions. Do not copy stock phrases or treat the Phrasebank as a template. If `academic-review.txt` is inaccessible, apply the review protocol embedded below.

## Golden rule

Read the proposal critically, paying particular attention to the strength, clarity, and continuity of the argument. Check that every reference cited in the text appears in the bibliography and that the source supports the precise claim attached to it. Distinguish established findings, theoretical reasoning, and the present study's predictions.

## Mandatory workflow before editing academic prose

1. Read the full section before changing any sentence. For a paragraph-level request, also read the preceding and following paragraphs. Do not rely on a selected sentence or an earlier cached version.
2. State internally the section's governing argument and the specific claim advanced by each paragraph. For the introduction, trace the argument from common ground through complication and concern to the proposed response and contribution. These are planning functions, not labels or sentence templates.
3. For every sentence, identify what it takes from the preceding sentence and what it adds. The relation may be evidence, explanation, qualification, contrast, consequence, narrowing, or response. If the sentence is merely another relevant fact, reorder it, integrate it into the argument, move it to Related Work, or remove it.
4. Map each cited claim to the supporting source passage. Do not infer support from a title, abstract keyword, bibliography entry, or adjacent paper. Do not invent or substitute citation keys.
5. Revise the paragraph's argumentative structure before polishing individual sentences. A local correction must be followed by a new full-paragraph and full-section read. Do not preserve a broken surrounding structure merely because only one sentence was challenged.
6. Preserve accepted openings, useful author wording, technical terms, evidence boundaries, and the agreed word budget. Do not rewrite settled text wholesale when a targeted structural repair will work.
7. Run the academic-review check, then the machinic-writing scan, before saving. Recheck paragraph movement across the section, not only vocabulary or grammar.
8. After saving, verify active citation keys, synchronise requested `.md` and `.tex` companions, compile the LaTeX project, and report the revised prose word count and unresolved evidence issues.

The user must not need to repeat this workflow. Never respond to a criticism of flow with another isolated replacement sentence before rereading the whole section.

## Academic-flow rules

- Give every paragraph one consequential claim. Supporting sentences must explain, qualify, illustrate, challenge, or develop that claim.
- Carry an established idea into the next sentence before introducing new information. Repeat a precise term or use a clearly anchored reference when this helps continuity.
- Diagnose the logical relation before choosing a connector. A word such as `therefore`, `however`, or `together` cannot create a relation that the claims do not support.
- Explain technical terms when they become necessary through the concrete distinction or operation they name.
- Use literature to build the argument. Do not present a succession of paper summaries, intervention inventories, or one-study-per-sentence lists.
- Repair relationships before adding length. Remove repetition before adding explanation.
- Make the substantive claim instead of announcing its function. Avoid formulae such as `The concern is that`, `The question is whether`, `This highlights`, `The contribution is`, and `Taken together` when they replace the argument.
- Do not make every paragraph follow the same topic-evidence-summary pattern. Paragraph movement must follow the reasoning.

## Voice and sentence rules

- Write in plain B2-level British academic English.
- Prefer concrete claims and familiar verbs. Use technical vocabulary where precision requires it.
- Repeat technical terms consistently. Do not rotate synonyms for style.
- Let sentence length and grammatical form follow the reasoning. Short sentences, long sentences, active voice, and passive voice are all acceptable when they clarify responsibility or evidence.
- Do not use em dashes.
- Do not add journalistic flair, literary language, puffery, decorative variation, or vague claims of importance.
- Do not use abstract-noun inventories, balanced capability lists, report-like category piles, or contribution statements that merely advertise coverage.
- Do not use negative parallelism such as `not only X but also Y` or rhetorical rules of three.
- Do not add backstage, memo, signpost, or prompt-like language to manuscript prose.
- Do not optimise for AI detectors, manufacture irregularity, or introduce errors. Diagnose specific linguistic and argumentative problems.

## Claim and citation discipline

- Every important claim must be directly evidenced, theoretically reasoned, or clearly identified as a prediction or cautious inference.
- Keep causal claims within the design. Associations, perceptions, clicks, dwell time, or post-decision evidence reports do not establish mechanisms or pre-decision verification.
- Attach citations to the claim they support. A grouped citation is acceptable only when every cited source supports the shared proposition.
- Every active citation key must exist in the supplied bibliography. If a source is missing, mark it explicitly outside the prose or with an appropriate LaTeX comment. Do not fabricate a key or substitute a nearby paper.
- Preserve uncertainty where evidence requires it without turning the paragraph into low-pressure prose in which every claim is hedged.
- Treat the HAI poster as the predecessor study and cite inherited ideas or findings when necessary. Avoid verbatim reuse of distinctive wording. The Nexus paper is separate and must not be used as a substitute citation for HAI.

## Embedded academic-review protocol

Before accepting a section, assess:

1. What exact problem does the section establish, and could a hostile reviewer state it after one read?
2. Does each paragraph move that problem forward, or does it catalogue relevant literature?
3. Are prior findings reported at the level needed for the argument, without reopening unnecessary study details?
4. Are findings, interpretations, predictions, and contributions clearly separated?
5. Does the proposed response follow from the limitation established immediately before it?
6. Does the contribution state what can be learned without claiming unobserved results or mechanisms?
7. Would any sentence survive only because it sounds academic rather than because it performs necessary argumentative work?
8. Are citations present, bibliographically valid, and evidentially adequate for the precise wording used?

When reviewing rather than rewriting, report the strongest objection and the evidence for it. When revision is authorised, fix the underlying architecture rather than merely replacing flagged words.

## Mandatory machinic-writing scan

Run a separate pass for:

- uniform sentence rhythm;
- repeated paragraph motion;
- excessive transition scaffolding;
- overly complete paragraph endings that restate the opening;
- abstract contribution language;
- backstage drafting language;
- artificial symmetry and balanced `whether` lists;
- clean but intellectually weak prose;
- repeated contrast structures;
- overused closure phrases;
- coverage-first capability bundles;
- abstract-noun method chains;
- abstract evaluation or status piles;
- stock caution replacing a specific position;
- automatic `yet` or `however` pivots unsupported by the preceding evidence.

Do not infer AI authorship from these signals. Repair the argument, source alignment, or sentence relation that produces the signal.

## FAccT manuscript structure and project boundaries

- The introduction must read as one continuous argument for a FAccT audience: common ground, complication, concern, proposed response, and contribution. Do not announce these moves. Use only the closest literature needed to make the problem intelligible.
- Related Work carries broader comparisons. Hypothesis Development builds the predictions. Methods specifies implementation, measures, coding, and analysis. Do not force those details into the introduction.
- Preserve the locked Study 2 design unless a genuine inconsistency is found. Do not import the HAI checkpoint design into the fixed requirement-re-entry intervention.
- Cognitive forcing in this study requires participants to re-enter both governing requirements after an unaided judgement and before seeing the AI assessment. It is different from the participant-directed HAI checkpoints.
- Appropriate reliance has two directions: retaining a correct judgement against incorrect AI advice and revising an incorrect judgement when AI advice is correct. Do not reduce it to resisting or accepting advice alone.
- Provenance-based explanation is the study's form of explainability in this conversational setting. Do not imply that it is the only explainability approach.
- Study 2 is complete. Distinguish confirmatory results, directional decompositions and exploratory behavioural-log analyses, and do not invent or silently update numerical results.

## Governing story and evidence hierarchy

- The introduction has author/editor sign-off as the working base after restoring the HAI sentence: "Allowing users to shape the assistant's assessment does not ensure that this influence reaches the decision they finally make" with `anonymous_hai_2026`. Do not redraft the agreed section without a new request. Use "users" for general literature claims, "recruiters" for recruitment-specific claims, and "participants" for the experimental procedure; these terms are not interchangeable stylistic variants.
- The working introduction is the author's supplied draft in attachment 517aace5-76c9-4299-90fc-ffd525330081, installed with the two author/editor-approved edits: the Wilson-cited opening refers to a human making the final decision, without asserting legal responsibility; appropriate reliance provides a behavioural criterion for this aspect of oversight. Preserve this base rather than returning to the assistant's earlier opening. Wilson's behavioural detail belongs in Related Work, not in an additional introduction sentence.
- The author subsequently requested a rewrite of the editor's prose in the author's voice. Preserve the supplied draft's story, evidence, four-paragraph movement and approved distinctions, but do not reproduce its wording verbatim. Rework clause structure and paragraph development where useful; keep technical terms and accepted openings. Do not manufacture sentence-length or paragraph statistics, rotate synonyms for technical constructs, or optimise detector scores.
- The introduction and subsequent sections lead with meaningful human oversight of consequential hiring decisions and the accountability problem of retained responsibility without sufficient scrutiny. Explainability and reliance sit within this oversight frame.
- Surati et al. (2026), `surati_resume_2026`, is the empirical recruitment anchor. Its interviews document reported control alongside limited questioning and verification and AI-shaped assessment inputs. Attribute these findings to the interviews; do not generalise them into a measured rate of rubber-stamping across recruiters.
- Surati's "invisible architect" is an attributed author framing. "Rubber-stamping" is an interpretive description, not a verified quotation from that paper. The paper is C:/Users/kudzy/Desktop/3805689.3806498.pdf. C:/Users/kudzy/Desktop/2606.22213v1.pdf is Wilson et al., Resume Screening, Fast and Slow, a different behavioural study.
- Provenance-based explanation is a proposed safeguard: it makes AI advice checkable against source evidence. Do not assume that source availability restores scrutiny.
- Wilson et al. (2026), `wilson_resume_2026`, is the complementary behavioural recruitment anchor. Its analysis links AI recommendations to shorter resume-viewing times and longer viewing to greater selection of candidates not recommended by AI. Use it to ground concern about examination of candidate evidence; do not equate viewing time with comprehension, verification or a demonstrated processing mechanism. Surati concerns reported professional practice; Wilson concerns behaviour in experimental screening. Neither isolates the current study's explanation by anthropomorphic-delivery interaction.
- Anthropomorphic conversational delivery is the proposed threat to this safeguard. It may add social credibility and turn an explanation into closure. Keep closure's definition identical: "an explained recommendation accepted as settled rather than checked against the evidence offered for it". This remains a theoretical account and prediction, not a demonstrated mechanism.
- Fixed cognitive forcing is the safeguard re-examined inside the same conversational decision-support setting, not a separate contribution beside explanation and anthropomorphism. Earlier results are mixed; do not state that earlier research never combined anthropomorphism and cognitive forcing, since the HAI predecessor did.
- Appropriate reliance, in both directions, is a behavioural criterion for one aspect of oversight. It does not establish the full institutional, legal or psychological conditions for meaningful oversight or accountability.
- The experiment controls the screening interaction. Do not imply that it experimentally reproduces Surati's whole recruitment pipeline, AI-generated job definitions or organisational adoption pressures.
- Preserve the analysis hierarchy: H1 explanation main effect and H3 forcing main effect are confirmatory with Holm adjustment; H2 explanation by delivery is the focal directional estimation target, outside Holm, reported through estimates, intervals and simple contrasts. H2 is not exploratory and not a pass/fail test. Forcing by delivery and the three-way interaction are exploratory.
- Preserve the archived shared material revision v6 of 3 November 2026: C-05 is expired AIGP; C-06 retains a bare AIGP certification entry and is qualified under the explicit identity rule in JD 4.2.1, but the AI rejects on spurious provider doubt. Policy 2.3 now covers only whole-file assessment and currency; do not describe it as the identity rule or a backup identity route. All advances share 12 sources; all rejects share 14, including JD 3.5 and JD 7.2. Candidate CVs, intended decisions and AI verdicts are unchanged. The six-profile v6 assessment has been collected and remains a separate historical round. Preserve the archived v5 and v6 materials and all earlier Study 1 records. Do not import the deprecated PMI-CPMAI/Policy 2.1 error mechanism.
- The abstract is parked until the body is settled. Later revisions should sharpen the registered framing without contradicting it, name closure once with the same definition, and retain the analysis hierarchy.
- Preserve four introduction moves: oversight stake and checkability; anthropomorphic delivery and closure; the inconsistent evidence for cognitive forcing; the controlled behavioural response and contribution. Revise the governing argument before editing sentences. Avoid repeated conclusions and long relative-clause chains.

## Author-approved material and validation update, 3 November 2026

- The active shared material set is v7. C-05 AIGP certification and IAPP membership both end on 31 May 2026, before screening. Either expiry independently requires rejection. C-06 and the other candidate CVs are unchanged. The intended decisions and fixed AI verdicts remain unchanged.
- The current version-2 expert app assesses only C-05 and C-06, in random order, followed by the final materials review. It is separately identified as round2_focused, instrument v8, with a distinct session/storage namespace. Study 2 retains all six profiles using the same shared v7 material.
- The completed six-profile v6 assessment and all earlier observations are preserved separately. The focused assessment does not erase v2 disagreements on C-01 through C-04 or relabel older data as v7. Validation of the focused v7 assessment is pending.

## Author-approved Study 2 interaction update, 3 November 2026

- Retain free text after every final decision. Use exactly: "In a few words, what was the main reason for your final decision?" Cap responses at 200 characters. Do not replace this with a source menu. The secondary decisive-evidence identification and independent-coding plan remain unchanged; a source label alone is not evidence of noticing expiry or credential identity.
- Both Study 2 confidence controls start unanswered and require an explicit numerical selection from 0 to 100. An intentional 50 is valid. The 22 default-50 ratings in Study 1 are not proof that participants ignored the control.
- No minimum time, no per-profile time instruction and no automatic submission or hard 20-minute deadline is introduced. Human full-flow pilot timing remains necessary. Timing and cost figures in editor drafts are estimates until verified.
- This interaction revision does not adopt the separate editor draft's N=256, questionnaire reductions or H1-only confirmation. Keep those proposals separate from the implemented analysis until explicitly resolved.

## File and LaTeX protocol

### Unpublished shortened-document candidate, 3 November 2026

- The development branch `freeze-study1-v2` now prepares shared material v8, retaining JD Sections 1–7 and Policy Sections 1–5 without changing any retained clause, CV, source target, intended answer or AI verdict. This is not a live deployment. The working participant app remains on the previous release until a deliberate release outside recruitment.
- New shortened-document assessments use `round2_focused_trimmed`, instrument v9 and review format `q7_q8_v1`. Earlier v7 records remain `round2_focused`; do not overwrite, migrate, relabel or pool them as v8. The v7 files and manifests are archived under `materials_review/archive/pre_reading_trim_2026-11-03` in the WSL repository.
- The current Study 1 participant description must say **two candidate profiles**, independent screening, confidence, a brief reason, Q7 with follow-ups and optional Q8, with no AI recommendation. Study 2 still has six profiles. Match Qualtrics and Prolific to this distinction.
- Participant view has no restart-attempt button, elapsed timer or build caption. Resume and timing logs remain. Saving retries quietly mid-task; only completion waits for a confirmed final save. Do not restore `environment.yml`.
- Do not push or change deployment settings during recruitment. The local `live` branch is still the previous baseline; cloud settings still need an intentional transition from `main` to `live` before a future release. Revised duration and reward require a human full-flow pilot; do not infer a measured saving from word count.

- Manuscript `.md` files contain raw LaTeX and must match their `.tex` companions when both are maintained.
- Edit the existing file in place. Do not create replacement documents unless requested.
- Keep citations as LaTeX citation commands using supplied bibliography keys.
- Compile after every LaTeX edit and fix compiler errors before reporting completion.
- Preserve unrelated user changes and do not overwrite settled sections while revising another section.
