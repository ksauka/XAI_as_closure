# CHIWORK Study Materials

This directory contains the study materials used by the CHIWORK manuscript; the folder name is retained for compatibility.

## Folder structure

- `materials/current/`: the canonical job description, recruitment policy, readable profiles and structured six-profile case set used by both applications.
- `manifests/study1/`: Study 1 material hashes, rounds and instrument identities.
- `manifests/study2/`: the executable Study 2 material freeze and operational specification.
- `docs/study1/`: Study 1 guide, validation protocol and validation results.
- `docs/study2/`: Study 2 guide, conditions, questionnaire, evidence coding and frozen analysis plan.
- `docs/operations/`: application linkage, logging and storage architecture.
- `participant_information/`: participant-facing survey and launch blocks.
- `materials_review/`: review drafts and versioned historical material sets.

The frozen LowA/HighA delivery specification is `../src/xai_as_closure/study2_delivery.py`. Superseded migration and interface-comparison records are retained outside Git under `~/.local/share/xai-as-closure/repository_archive/2026-11-09/`.

## Application architecture

The current candidate entry point is `apps/study1_validation_v2.py`, alongside historical Study 1 routes and the eight
condition-locked `apps/study2_*.py` applications listed in `apps/README.md`.
Their domain, agent, state, linkage, and logging modules are under
`src/xai_as_closure/`.

Before a release, verify the frozen materials and all eight condition mappings:

```bash
PYTHONPATH=src python -m xai_as_closure.release_audit
```

The programme uses one Study 1 application and eight Study 2 applications:

- The **Study 1 validation app** is one shared application for multiple experts.
  The focused instrument presented C-05 and C-06 in random order and recorded a locked independent judgement, mandatory-requirements judgement, confidence and brief evidence reason for each. Its final review contained Q7 with follow-ups and optional Q8. It never displayed an AI recommendation. The same shared v8 shortened documents served Study 2, whose six-profile case set was unchanged. Earlier six-profile and longer-document validation rounds remain separate. No automatic time limit was imposed. The completed instrument is retained for audit and demonstration, not as a current recruitment route.
- Each **Study 2 experimental app** is permanently locked to one
  between-subjects condition and delivers six randomized unaided-then-aided
  candidate trials. A Qualtrics `cond` parameter must match that app's condition.
  Its bounded agent executes a plan, retrieves the configured evidence, evaluates
  the case, and renders the frozen recommendation under the assigned explanation
  and delivery conditions. Explanation-absent cells show only the verdict;
  explanation-present cells show the full rationale and inspectable evidence.
  The complete LowA/HighA cards are deterministic,
  preserve the validated AnthroKit-Hiring token contrast, and never call an LLM
  to rewrite participant-facing stimuli.
  In explanation-present conditions, citations open the relevant complete
  source document. In explanation-absent conditions, verification requires
  independent use of the complete source documents.
  Cognitive forcing, when assigned, occurs after the unaided decision and gates
  the still-hidden recommendation until the participant re-enters the mandatory
  certification and professional-membership requirements from the complete job
  description. A neutral
  evidence-recall prompt follows every trial.

For Study 1, Qualtrics is limited to consent, pseudonymous linkage, completion,
closing information, and debrief. Study 2 retains the HAI Prolific/Qualtrics
linkage and uses Qualtrics for condition assignment and questionnaire measures.
Study 2's private event log contains the Prolific ID needed by the retained
cleaning and merge pipeline.

The Markdown and JSON materials above supersede unresolved or provisional design
language in `Methodology_CHI2027_SUPERSEDED.docx` (retained in the external recovery archive under `~/.local/share/xai-as-closure/repository_archive/2026-11-09/previous_repo_archive_2026-11-04/study_CHI/`). The DOCX is retained only as
design history and must not be used as the implementation or manuscript source of
truth.

The duplicate material files formerly kept under `new experiment material 23_08_2026/` are retained only in the external recovery archive. They are not alternative participant-facing sources.

The authoritative manuscript is in `../manuscript/`, with one set of Markdown/LaTeX section pairs, `main.tex`, the bibliography and figures. Supplementary materials are in `../supplementary_materials/`, and analysis reports are in `../analysis/study2/reports/`. Superseded drafting material is retained outside the repository.


## Study 2 analysis record

The [analysis plan](docs/study2/STUDY2_ANALYSIS_PLAN.md) specifies the H1/H3 Holm family, H2 interaction estimation, diagnostic disagreements and profile fixed effects. The [operational specification](manifests/study2/STUDY2_OPERATIONAL_SPEC.json) records scoring and version details, while [evidence coding](docs/study2/STUDY2_EVIDENCE_CODING.md) defines decisive evidence. Reproducible analysis and historical planning files are under [analysis/study2](../analysis/study2/README.md).
