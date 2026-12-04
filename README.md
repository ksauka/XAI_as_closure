# XAI as Closure

Research software for studying how AI explanations affect verification and
reliance in candidate screening.

## Scope

- **Study 1 — expert validation:** one shared application presents the role
  materials and six candidate profiles without an AI recommendation. Experts
  record screening decisions, mandatory-criterion judgements, confidence and
  stimulus-quality assessments.
- **Study 2 — AI-assisted screening:** eight condition-locked applications
  implement the between-subjects explanation × anthropomorphic delivery ×
  cognitive-forcing design. Participants screen six randomized profiles.

Participant-facing recommendations, source documents, condition mappings and
case ground truth are frozen. The agent retrieves only from the supplied
materials and renders registered recommendation cards; it does not rewrite
stimuli with a live model.

## Repository layout

| Path | Role |
|---|---|
| `apps/` | Streamlit launchers: Study 1 and eight Study 2 conditions |
| `src/xai_as_closure/` | Shared application, agent, evidence, state, logging and storage code |
| `study_CHI/materials/current/` | Canonical job description, policy and six-profile case set |
| `study_CHI/manifests/` | Versioned material and operational manifests |
| `analysis/` | Reimplementation analysis scripts and utilities |
| `tests/` | Application, material, logging and analysis regression tests |
| `deploy/` | Service and release configuration |
| `outputs/` | Generated tables, figures and run artefacts; ignored by Git |
| `data/` | Local research data; ignored by Git |

## Requirements

Python 3.11 is supported. R is required for the final mixed-model pipeline.

## Installation

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

Copy local configuration examples when needed:

```bash
cp .env.example .env
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Keep the resulting files, survey exports, session logs, identifiers and
credentials outside version control.

## Quick start

Study 1:

```bash
streamlit run apps/study1_validation_v2.py
```

Study 2 example:

```bash
streamlit run apps/study2_01_lowP_lowA_noF.py
```

All condition launchers and IDs are listed in [apps/README.md](apps/README.md).
Local rehearsals use synthetic identifiers:

```bash
python tools/local_study1_round2.py
python tools/local_study2.py
```

## Test and audit

```bash
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python -m xai_as_closure.release_audit
```

## Reproduce the analysis

The final pipeline reads study exports, writes de-identified data under
`data/processed/study2/` and aggregate outputs under `outputs/study2/final/`:

```bash
PYTHONPATH=src RSCRIPT=/home/suvh/miniconda3/envs/xai-r/bin/Rscript \
  bash analysis/study2/final/run_final.sh \
  data/processed/study2 outputs/study2/final
```

## Citation

If you use this repository, cite the associated unpublished work:

```bibtex
@unpublished{sauka2026closure,
  author = {Sauka, Kudzai and Situmeang, Frederik B. I. and Kackovic, Monika},
  title = {When Explanation Becomes Closure: Cited AI Advice and the Work of Oversight in Recruitment Screening},
  year = {2026},
  note = {Unpublished work}
}
```

## Privacy boundary

This repository contains research software and a fictional hiring scenario. It
must not be used for real employment decisions. Participant data and linkage
keys belong in restricted private storage.
