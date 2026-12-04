# XAI as Closure

Research software and analysis records for studying how AI explanations shape
verification and reliance in candidate screening.

The project has two linked studies:

- **Study 1: expert stimulus validation.** One shared application presents the
  recruitment materials and six candidate profiles without an AI recommendation.
  Experts record the screening decision, mandatory-criterion judgement,
  confidence, decisive information, ambiguity and realism. Qualtrics is used
  only for consent, linkage, closing information and debrief.
- **Study 2: AI-assisted screening experiment.** Eight condition-locked
  applications implement the between-subjects explanation × anthropomorphic
  delivery × cognitive-forcing design. Each participant screens six randomized
  profiles, first unaided and then with the assigned AI assessment.

The participant-facing recommendations, source documents, condition mappings and
case ground truth are frozen research stimuli. The bounded agent retrieves from
the supplied documents and renders the registered recommendation cards; it does
not use live generation to rewrite experimental content.

## Read first

| Document | Purpose |
|---|---|
| [study materials README](study_CHI/README.md) | Materials, manifests, study protocols and application architecture |
| `analysis/study2/` | Reimplementation analysis scripts; private narrative reports remain local |
| `study_CHI/manifests/` | Executable material and operational contracts needed for the applications |
| `docs/` deployment notes | Private local deployment details; not distributed in the public repository |
| `manuscript/` and `supplementary_materials/` | Private local writing files; intentionally excluded until publication |
| `engineering_handbook/` | Private local engineering tutorial; intentionally excluded from the public repository |

## Repository layout

| Path | Role | Version-control rule |
|---|---|---|
| `apps/` | Streamlit launchers: one Study 1 route and eight Study 2 conditions | Source; keep condition keys stable |
| `src/xai_as_closure/` | Shared application, agent, evidence, state, logging and storage code | Source |
| `study_CHI/materials/current/` | Canonical job description, policy and six-profile case set | Source of truth |
| `study_CHI/manifests/` | Material freezes and operational specifications | Versioned research record |
| `study_CHI/docs/` | Private protocols, questionnaires and operations notes | Ignored from the public repository |
| `analysis/` | Reimplementation analysis scripts; private reports and historical methods remain local | Source code only |
| `manuscript/` | Private LaTeX manuscript, bibliography, figures and archive | Ignored until publication |
| `supplementary_materials/` | Private supplementary LaTeX and content source | Ignored until publication |
| `tests/` | Application, material, logging and analysis regression tests | Source |
| `deploy/` | Cloudflare, systemd and release configuration | Source; change only deliberately |
| `docs/` | Private hosting and reviewer-deployment documentation | Ignored from the public repository |
| `engineering_handbook/` | Private LaTeX engineering tutorial | Ignored from the public repository |
| `outputs/` | Generated tables, figures, PDFs and run artefacts | Ignored; reproducible from source |
| `data/` | Local processed or private research data | Ignored; never commit participant records |

Historical material stays in explicitly named `archive/` directories or in the
private local repository archive. The manuscript,
supplement and engineering handbook remain local until publication or an
explicit release decision.

## Document and data ignore policy

The repository ignores new document and export files by default: LaTeX, text,
Markdown, PDF, Word, spreadsheet and CSV files, as well as local data folders.
README files remain allowed through the rule. Canonical documents that are
already tracked remain available and are not removed by `.gitignore`; a new
canonical document must be reviewed and added explicitly with `git add -f`.
Never force-add un-anonymized participant data, survey exports, session logs or
credentials.

## Requirements and installation

Python 3.11 is the supported runtime. R is required for the final mixed-model
pipeline, and LaTeX is required to build the manuscript and handbook.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

For local configuration, copy the examples and keep the resulting files private:

```bash
cp .env.example .env
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Never commit `.env`, `.streamlit/secrets.toml`, Prolific identifiers, Qualtrics
exports, session logs, tokens or private GitHub credentials.

## Run the applications

Study 1's focused validation instrument:

```bash
streamlit run apps/study1_validation_v2.py
```

Study 2 condition example:

```bash
streamlit run apps/study2_01_lowP_lowA_noF.py
```

All eight condition launchers and their stable condition IDs are listed in
[apps/README.md](apps/README.md). Local rehearsal tools use synthetic IDs and
do not write participant data:

```bash
python tools/local_study1_round2.py
python tools/local_study2.py
```

The deployed applications use private local service and tunnel configuration.
Do not publish deployment tokens, hostnames, or live-collection settings.

## Test and audit

Run the application and material regression suite:

```bash
PYTHONPATH=src python -m pytest -q
python -m ruff check analysis/study2/final/results_catalog.py tests/test_study2_final_pipeline.py
python -m ruff format --check analysis/study2/final/results_catalog.py tests/test_study2_final_pipeline.py
```

The repository-wide Ruff command is still useful as a legacy-code audit:
`python -m ruff check src tests apps analysis/study2/final`. It currently
reports pre-existing style findings in older application and test modules; the
cleanup does not silently present that debt as resolved or reformat unrelated
research code.

Before a Study 2 release, verify the frozen material and condition contract:

```bash
PYTHONPATH=src python -m xai_as_closure.release_audit
```

## Analysis and results

The final Study 2 pipeline reads private exports, writes de-identified derived
data under ignored `data/processed/study2/`, and writes generated outputs under
ignored `outputs/study2/final/`:

```bash
PYTHONPATH=src RSCRIPT=/home/suvh/miniconda3/envs/xai-r/bin/Rscript \
  bash analysis/study2/final/run_final.sh \
  data/processed/study2 outputs/study2/final
```

The private results catalogue and narrative reports are not distributed in this
repository. Generated aggregate outputs remain in the ignored `outputs/` tree.
Automated final-comment indicators are not semantic evidence coding; no human
coding or Cohen's kappa analysis is part of the current public pipeline.

## Private writing files

The manuscript, supplementary materials and engineering handbook are retained
locally but are intentionally excluded from this public reimplementation
repository. They can be released separately after publication.

## Research and privacy boundary

This repository contains a fictional hiring scenario and research software. It
must not be used to make real employment, promotion or hiring decisions.
Participant data and linkage keys remain in restricted local or private storage.
The public deployment is an application surface, not a public data store.
