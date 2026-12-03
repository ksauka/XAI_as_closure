# XAI as Closure

Research software for studying how explanation presence, anthropomorphic delivery, and
cognitive forcing affect verification and reliance on AI-assisted candidate
screening.

The repository contains two linked applications:

- **Study 1 — expert validation:** one shared application in which domain
  experts assess C-05 and C-06 without AI assistance in the current focused version. Earlier six-profile rounds are archived separately.
- **Study 2 — AI-assisted screening:** eight condition-locked applications in
  an explanation × anthropomorphism × cognitive-forcing design. Each participant
  evaluates the same six profiles in randomized order.

All profiles, recommendations, and participant-facing response cards are fixed
research stimuli. The Study 2 agent uses a bounded evidence-store → plan →
retrieve → evaluate → recommend → render workflow and does not use live model
generation to rewrite experimental content.

For a guide to the manuscript, HAI poster, study data and historical files, see [PROJECT_FILE_GUIDE.md](PROJECT_FILE_GUIDE.md).

## Repository structure

```text
apps/                  Streamlit entry points for Study 1 and Study 2
src/xai_as_closure/    Application, agent, condition, logging, and analysis code
study_CHI/             Job, policy, candidate, protocol, and condition materials
docs/                  Research brief, manuscript, and bibliography
tests/                 Unit and regression tests
requirements.txt       Runtime Python dependencies
```

## Requirements

- Python 3.11
- Runtime dependencies in `requirements.txt`; test tools in `requirements-dev.txt`

## Installation

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

For tests and analysis checks in the same environment:

```bash
python -m pip install -r requirements-dev.txt
```

## Configuration

Copy the example configuration before running locally:

```bash
cp .env.example .env
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Prolific routes use `PROLIFIC_PID` (with `pid` as a legacy fallback) and the
encoded Qualtrics `return` URL. Study 1 version 2 also accepts a researcher-issued
`participant_code` for independently recruited experts, including manual entry
on its welcome page. These codes use a separate linkage namespace. Study 2 additionally uses `cond`, which must
match the condition-locked application.

For local or self-hosted deployment, `STUDY1_DATA_ROOT` and `STUDY2_DATA_ROOT`
can point to protected storage. The participant applications are self-hosted on
fixed local ports and published through the Cloudflare named tunnel described in
[`docs/CLOUDFLARE_HOSTING.md`](docs/CLOUDFLARE_HOSTING.md). Configure
`GITHUB_REPO` and `GITHUB_TOKEN` only where the private GitHub backup is enabled;
these settings are independent of the public Cloudflare hostnames. A
Study 1 launch checks for an existing checkpoint before starting, saves quietly during the task and waits for a confirmed final save at completion. Study 2 retains its private-storage launch check.

Never commit `.env`, `.streamlit/secrets.toml`, participant data, or raw logs.

## Running the applications

Study 1 revised-material expert assessment (version 2, retained for inspection):

```bash
streamlit run apps/study1_validation_v2.py
```

The completed instrument can be inspected locally or through its reviewer demonstration; it is not a current recruitment route. The previous
`apps/study1_validation.py` entry point is retained for the earlier instrument.
The focused version uses shared v8 trimmed reference documents, instrument v9 and separate `round2_focused_trimmed` records. It presents two profiles, with Q7 and optional Q8 as the final review. Study 2 uses all six profiles. Historical v7/v6 materials and records remain separate. See the [validation protocol](study_CHI/docs/study1/STUDY1_VALIDATION_PROTOCOL.md) and [Cloudflare hosting guide](docs/CLOUDFLARE_HOSTING.md). Superseded launch and trim checklists are retained in the external recovery archive under `~/.local/share/xai-as-closure/repository_archive/2026-11-09/`.

For an isolated local rehearsal with synthetic records and no remote writes:

```bash
python tools/local_study1_round2.py
```

The default preview address is http://localhost:8509/.

Example Study 2 condition:

```bash
streamlit run apps/study2_01_lowP_lowA_noF.py
```

See `apps/README.md` for all eight Study 2 entry points and condition IDs.

## Data and logging

- Study 1 stores linked validation sessions. Round-2 private checkpoints
  retain the Prolific platform identifier for the survey merge; event logs use
  the linkage hash. Keep these records in restricted research storage.
- Study 2 writes one local JSONL event stream per session and can mirror the
  complete session to a private GitHub repository after each completed trial.
- Study 2 logs retain the Prolific ID required by the existing Qualtrics merge
  pipeline and must therefore remain in restricted research storage.
- Raw data directories and credentials are excluded from version control.

The extraction utilities in `src/xai_as_closure/session_flatten.py` produce
participant-, trial-, and event-level records for analysis.

## Testing

Run the complete test suite from the repository root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Run static checks with:

```bash
python -m ruff check src tests apps
python -m ruff format --check src tests apps
```

Before rebuilding or redeploying a Study 2 application, run the frozen-instrument audit:

```bash
PYTHONPATH=src python -m xai_as_closure.release_audit
```

The audit fails if a frozen material, recommendation, condition mapping,
explanation boundary, delivery register, or version identifier has drifted.

## Documentation

- `analysis/study3/STUDY3_PLAN.md` — prospective follow-up plan
- `study_CHI/docs/study1/STUDY1_VALIDATION_PROTOCOL.md` — expert-validation procedure
- `study_CHI/docs/study2/STUDY2_CONDITIONS.md` — condition definitions and invariants
- `study_CHI/docs/study2/STUDY2_ANALYSIS_PLAN.md` — confirmatory outcomes, models, and exclusions
- `study_CHI/manifests/study2/STUDY2_MATERIAL_FREEZE.json` — executable material/version freeze
- `study_CHI/docs/operations/APPLICATION_LOGGING_ARCHITECTURE.md` — linkage, logging, and storage
- `~/.local/share/xai-as-closure/repository_archive/2026-11-09/previous_repo_archive_2026-11-04/study_CHI/HAI_MIGRATION_MAP.md` (external archive) — mapping from the former HAI implementation

## Responsible use

This is a research instrument built with fictional hiring materials. It must
not be used to make real employment, screening, promotion, or hiring decisions.


## Current Study 2 analysis

The [analysis plan](study_CHI/docs/study2/STUDY2_ANALYSIS_PLAN.md) specifies diagnostic reliance, the H1/H3 testing family and H2 estimation. [Analysis tools](analysis/study2/README.md) prepare the private exports and reproduce the models. The [operational specification](study_CHI/manifests/study2/STUDY2_OPERATIONAL_SPEC.json) records the implemented versions and scoring rules.
