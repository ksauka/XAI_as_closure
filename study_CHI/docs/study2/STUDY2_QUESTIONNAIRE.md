# Study 2 questionnaire wording and administration

Updated 4 November 2026 to the final Qualtrics survey (`SV_8oJKKxhoJhxPIKW`) and researcher decisions. Canonical IDs are analysis keys until verified against the Qualtrics export. Main adapted scales use 1–7, Strongly disagree to Strongly agree. The instrument is not marked frozen until the survey export is checked.

## LLM_FREQUENCY

Timing: pre. Coverage: all participants.

Researcher-supplied single item; no inherited multi-item scale validation claimed.

- LLM_FREQUENCY_1: How frequently do you use AI systems such as ChatGPT, Claude, Gemini, or Copilot?

Response options: Never; Less than once a month; A few times a month; About once a week; Several times a week; Daily.

## TRUST_PROPENSITY

Timing: pre. Coverage: all participants.

Researcher-supplied single item; no inherited multi-item scale validation claimed.

- TRUST_PROPENSITY_1: To what degree do you tend to trust others?

Response range: 1–7; Extremely unlikely to Extremely likely, as administered.

## PPBE

Timing: post. Coverage: all participants.

User-supplied literature-grounded adaptation: Hamm et al. (2023); Wang & Benbasat (2016); traceability/inspectability wording grounded in Nauta et al. (2023) and Kulesza et al. (2015).

- PPBE_1: The assistant made clear which evidence its recommendation was based on.
- PPBE_2: I could tell which parts of the source documents the recommendation came from.
- PPBE_3: The evidence behind the recommendation was available for me to examine.
- PPBE_4: The assistant showed enough of its supporting evidence for the recommendation to be checked.

Response range: 1–7; Strongly disagree to Strongly agree.

## ANT

Timing: post. Coverage: all participants.

User-supplied adaptation: Klein & Martinez (2023), Jensen et al. (2020), Bartneck et al. (2009). Three human-likeness items; no Gefen & Straub social-presence items.

- ANT_1: Using this assistant gives me the feeling of personal communication.
- ANT_2: This assistant behaves human-like.
- ANT_4: The assistant communicated with me like a human would.

Response range: 1–7; Strongly disagree to Strongly agree.

## TRUST

Timing: post. Coverage: all participants.

User-supplied task adaptation: Benbasat & Wang (2005), with Mayer et al. (1995) as theoretical basis. Expertise/ability and integrity-related judgements.

- TRUST_2: This assistant has the expertise to assess candidates accurately.
- TRUST_3: This assistant has the ability to understand the requirements relevant to the assessment.
- TRUST_6: This assistant keeps a fair assessment in mind.
- TRUST_7: The assistant provided unbiased recommendations.
- TRUST_8: This assistant is honest.
- TRUST_9: I consider this assistant to possess integrity.

Response range: 1–7; Strongly disagree to Strongly agree.

## PCE

Timing: post. Coverage: forcing_only.

Candidate contextual adaptation: Rotgans and Schmidt (2011); Drosos et al. (2025); Fischer and Schraffenberger (2025). Task-specific independent evaluation wording; not an established cognitive-forcing scale.

- PCE_1: Re-entering the role requirements before the AI assessment required me to think carefully about the mandatory requirements.
- PCE_2: Re-entering the role requirements before the AI assessment required me to work out what those requirements meant for screening a candidate.
- PCE_3: Re-entering the role requirements before the AI assessment required me to evaluate the mandatory requirements for myself.

Response range: 1–7; Strongly disagree to Strongly agree.

## Attention item

Placed inside the TRUST matrix; not part of any scale score.

- ATTN_1: To show that you are reading carefully, please select "Somewhat disagree" for this statement.

Pass value: 3 (Somewhat disagree). A participant who fails it completes the study and is paid, and is excluded from the analysis population.

## Administration and interpretation

PCE was added during recruitment on 4 November 2026. The amended questionnaire displayed the items to all participants. PCE is summarised for forcing participants who received that questionnaire version; responses from participants without forcing are used only to assess whether the items distinguished people who completed requirement re-entry. No causal mediation analysis is specified. Completion, attempts and timing are the common forcing implementation checks.

Pre-task constructs are descriptive; adding them as covariates requires a documented prospective analysis decision. Multi-item means require ceil(0.8*k) answered items. No PPBE item is reverse-scored.

Retired on 4 November 2026 and not administered: GENEROSITY_1; ANT_3 and ANT_5; TRUST_1, TRUST_4 and TRUST_5. Earlier wording of TRUST_7: "This assistant provides unbiased recommendations." The survey also collects a four-item agency block; it is not part of this construct list.

The administered export mapping is implemented in `analysis/build_tables.py`. The public codebook does not contain the private raw export or participant identifiers.
