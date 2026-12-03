# Application Entry Points

Active study applications:

- `study1_validation.py`: earlier expert-validation entry point;
- `study1_validation_v2.py`: focused C-05/C-06 instrument using shared v8 shortened documents and separate `round2_focused_trimmed` records; its dated launch sheet is archived;
- `study2_01_lowP_lowA_noF.py`: `P0_A0_F0`;
- `study2_02_lowP_lowA_F.py`: `P0_A0_F1`;
- `study2_03_lowP_highA_noF.py`: `P0_A1_F0`;
- `study2_04_lowP_highA_F.py`: `P0_A1_F1`;
- `study2_05_highP_lowA_noF.py`: `P1_A0_F0`;
- `study2_06_highP_lowA_F.py`: `P1_A0_F1`;
- `study2_07_highP_highA_noF.py`: `P1_A1_F0`;
- `study2_08_highP_highA_F.py`: `P1_A1_F1`.

The filenames and `P0`/`P1` condition IDs are retained as stable deployment
keys for the self-hosted applications and Qualtrics routes. In the active design, `P0`
means **explanation absent** and `P1` means **explanation present**; they are not
low/high levels of explainability.

Each Study 2 entry point calls the shared `xai_as_closure.study2_app` with one
hard-coded condition. If Qualtrics supplies `cond`, it must match that condition;
the app rejects a mismatch.

## Local researcher review

Start all eight isolated condition previews with `python tools/local_study2.py`. Preview sessions use synthetic identifiers, remain local and never write to remote storage. The earlier combined review hub was removed because it depended on the retired pre-launch readiness checker.

The `study1_validation_v2.py` instrument runs focused C-05/C-06 revalidation on shared v8 materials (Build 2026-11-03.8). It contains no participant timer, build caption or repeat button; resume remains. The old six-profile round has no entry point, but its code remains for historical records. Study 2 retains all six profiles. See `study_CHI/docs/study1/STUDY1_VALIDATION_PROTOCOL.md`.
