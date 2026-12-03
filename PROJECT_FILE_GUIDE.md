# Project file guide

This guide identifies working material and historical records. Existing paths are retained because applications, analyses and manuscript builds may depend on them.

## HAI poster

The accepted HAI poster, its workflow source and review bundle are preserved in the external research archive under `~/.local/share/xai-as-closure/repository_archive/2026-11-09/study_CHI_cleanup/manuscript_history/audit/hai_review/`. They are evidence for the predecessor study, not manuscript-authoring files. The current Study 2 framework is `manuscript/figures/study2_framework.drawio`.

## Current study and manuscript

- `manuscript/`: the only working manuscript folder. `main.tex` is the single source; `references.bib`, `figures/` and local instructions sit beside it, and earlier versions are in `manuscript/archive/` for comparison only.
- `supplementary_materials/`: separate supplement source linked to the authoritative manuscript figures.
- `study_CHI/materials/current/`: canonical job description, recruitment policy and six-profile case set read by both study applications.
- `study_CHI/manifests/`: executable Study 1 and Study 2 version and material-freeze records.
- `study_CHI/docs/`: Study 1, Study 2 and operational documentation.
- `study_CHI/participant_information/`: participant-facing Qualtrics blocks and information.
- `study_CHI/materials_review/`: validation materials and historical versions. Keep rounds and records separate.
- `apps/`, `src/`, `tests/`, `deploy/`: study applications, implementation, checks and deployment.
- `analysis/`: analysis scripts and documentation; `outputs/`: generated results.
- `docs/`: operational documentation.

## Historical material

- Superseded drafts, checklists and migration notes are retained outside Git under `~/.local/share/xai-as-closure/repository_archive/2026-11-09/`. They are recovery records, not alternative project sources.
- `analysis/study2/`: `final/` (final analysis and data preparation), `monitoring/` (ID-free recruitment counts), `planning/` (pre-registered simulations and frozen scoring rules), `reports/` (dated plans and reports).
- `analysis/archive/interim_analysis_2026-11/`: the November interim pipeline (N = 173), kept for reference only.
- `data/processed/study2/`: de-identified analysis files (local only, ignored by Git).
- `analysis/archive/study3_superseded_2026-12-02/`: the Study 3 plan and power scripts. Study 3 is not being run.
- `manuscript/archive/`: dated earlier versions of `main.tex` and `references.bib`, and the old split section files.
- `docs/incoming/`: local, untracked inputs: `survey/` (Qualtrics survey exports as .docx) and `literature/` (papers being read).

The repository contains ongoing uncommitted work and supports live studies. Check dependencies and version status before moving, renaming or deleting files; do not push or change deployment during recruitment.

## Intentional duplication

- `study_CHI/materials_review/archive/` retains versioned material sets used by earlier assessment rounds. Identical clauses across versions are evidence of unchanged material, not disposable copies.
- `audit/phrasebank/` retains source extractions as well as the installed `academic-flow` reference bundle. The duplicated TEI files support validation of the installed writing resources.

## Code, data and outputs

- `src/xai_as_closure/`: shared application code, including study screens, decision logic, storage and logging. `apps/` contains the launchers for each study condition. These are active application paths.
- `deploy/`: service and release configuration. Preserve during recruitment.
- `tests/`: the canonical executable test suite. Historical test copies inside material and audit snapshots are records, not collection targets; `pytest.ini` restricts collection accordingly.
- Study 2 session data normally lives outside the repository at `~/.local/share/xai-as-closure/data/study2/`; Qualtrics exports belong under `~/.local/share/xai-as-closure/qualtrics/study2/`. De-identified analysis files are built from them into `data/processed/study2/` (ignored by Git) by `analysis/study2/final/prepare_data.py`.
- `analysis/`: scripts, settings and compact reproducibility records. Raw survey exports do not belong in this directory.
- Historical Study 1 Qualtrics exports are stored under `~/.local/share/xai-as-closure/qualtrics/study1/` and were read there by the archived `analysis/archive/interim_analysis_2026-11/build_tables.py`. `outputs/tables/` contains generated tables and is ignored by Git.
- `study_CHI/materials_review/`: versioned materials and historical material sets. Raw Study 1 survey exports are stored in the private Qualtrics directory described above.
- Python `__pycache__` folders are generated caches and ignored by Git. They are not source or research data.

Large Zotero database snapshots and superseded working-directory copies were
removed from the repository on 9 November 2026. They are retained outside Git
under `~/.local/share/xai-as-closure/repository_archive/2026-11-09/`. Extracted
literature text, source-check notes and the canonical bibliography remain in the
repository. Generated manuscript PDFs that need to be retained belong under
`outputs/manuscript_builds/`; the LaTeX and Markdown sources remain canonical.

Several scripts use these paths directly, including historical materials under `study_CHI/materials_review/archive/`. Any future rename requires updating and testing those references, and verifying that live services remain unaffected.
