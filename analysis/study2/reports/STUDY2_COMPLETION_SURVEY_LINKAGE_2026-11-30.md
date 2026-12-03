# Study 2 completion and survey-linkage reconciliation

Date checked: 30 November 2026

This report contains aggregate counts only. Participant identifiers were used
in memory as linkage keys and are not reproduced here.

## Inputs

- Local Study 2 store: `~/.local/share/xai-as-closure/data/study2`
- Frozen app export: `~/.local/share/xai-as-closure/analysis_exports/2026-11-04/study2_analysis_data/participants.csv`
- Frozen pre-task Qualtrics export: `CHI study 2_November 4, 2026_04.21.csv`
- Frozen post-task Qualtrics export: `CHI study 2_November 4, 2026_04.24.csv`
- Intermediate post-task Qualtrics export: `CHI study 2_November 9, 2026_04.13.csv`
- Complete combined Qualtrics export: `analysis/study2/CHI study 2_November 30, 2026_05.00.csv`

Qualtrics metadata rows were removed, Prolific identifiers were validated, and
duplicate post-task responses were resolved using the Study 2 analysis loader,
which selects `stage=post` before deduplication. App attempts were consolidated
using the existing analysis pipeline.

## App records and the three additional completions

The current local store contains 291 session archives. Eight are researcher
test sessions and are excluded. The remaining 283 real sessions comprise 224
completed sessions and 59 incomplete sessions. There are no snapshot conflicts
and no excluded non-test duplicate attempts.

The frozen 4 November export contained 280 real sessions, of which 221 were
complete. The three additional completed records are not duplicate participant
attempts and are not new sessions. Each is the same session that was incomplete
in the frozen export and later reached completion on 4 November 2026.

| Condition | Late same-session completions |
|---|---:|
| P0_A0_F0 | 1 |
| P1_A0_F0 | 1 |
| P1_A1_F0 | 1 |
| **Total** | **3** |

All 224 real completions occurred on 4 November 2026 in both UTC and Europe/
Amsterdam calendar dates.

## Post-task survey linkage

The frozen post-task export contains 195 unique `stage=post` responses after
Qualtrics deduplication. One belongs to a researcher test session. Therefore,
194 of the 221 frozen real completers have a linked post-task survey, and 27 do
not. All 27 have a pre-task Qualtrics record under the same participant key;
what is absent is the `stage=post` response.

The complete 30 November export contains 498 valid response rows: 293 pre-task
rows and 205 `stage=post` rows. After stage-specific deduplication, it contains
284 unique participants, comprising one researcher test participant and 283
real Qualtrics participant identifiers. The app also contains 283 retained real
sessions, but these are not identical sets: 278 identifiers match between the
pre-task survey and the app, five pre-task survey identifiers have no app
session, and five incomplete app sessions have no Qualtrics record. Two hundred
app participants have a valid, finished post-task response. The remaining 83
app participants comprise 59 incomplete sessions and 24 completed sessions
without `stage=post`. Of the 59 incomplete sessions, 54 have a matching
pre-task record and five have no Qualtrics record. All 24 completed sessions
without `stage=post` do have a matching pre-task record.

Relative to the frozen export, six additional real `stage=post` responses are
available: three for the late same-session completers and three for people who
were already completers but unlinked in the frozen analysis. The complete
export therefore links 200 of the current 224 real completers and leaves 24
without a post-task response. All 24 have a pre-task Qualtrics record under the
same participant key.

| Condition | Frozen completers | Frozen missing `stage=post` | Current completers | Missing in latest export |
|---|---:|---:|---:|---:|
| P0_A0_F0 | 29 | 3 | 30 | 3 |
| P0_A0_F1 | 24 | 3 | 24 | 3 |
| P0_A1_F0 | 32 | 6 | 32 | 5 |
| P0_A1_F1 | 26 | 4 | 26 | 3 |
| P1_A0_F0 | 30 | 4 | 31 | 4 |
| P1_A0_F1 | 28 | 0 | 28 | 0 |
| P1_A1_F0 | 32 | 2 | 33 | 2 |
| P1_A1_F1 | 20 | 5 | 20 | 4 |
| **Total** | **221** | **27** | **224** | **24** |

Every unlinked completion in both comparisons was completed on 4 November
2026. The earlier estimate of about 30 is therefore directionally correct but
not the exact frozen count: the exact frozen loss is 27, and the latest
available export reduces the unresolved count to 24.

Of the 200 currently linked real completers, 178 pass the instructed-response
item and 22 fail it. Including all valid later returns would therefore change
the attention-screened analysis population from the frozen 173 to 178. This is
an analysis-population decision and should be resolved explicitly before the
results are refreshed; the frozen and updated populations must not be mixed.

The generic `qualtrics_clean.load_and_clean` helper must not be used directly
on this combined export. It keeps the row with the latest `RecordedDate` before
considering survey stage. Qualtrics recorded the unfinished pre-task records on
10--11 November, after most completed post-task records, so that generic rule
would incorrectly retain 283 blank-stage records and only one post-task record.
The main Study 2 results pipeline is not affected: `load_qualtrics_s2` filters
`stage=post` first and returns the correct 200 real post-task participants.

The participant-level join is stored outside the repository at
`~/.local/share/xai-as-closure/reconciliation/study2_participant_linkage_2026-11-30.csv`.
It has owner-only file permissions (`0600`) and contains the app state, pre/post
linkage, attention result and an empty Prolific-status field for all 283 app
participants. All 283 local records report no pending private-GitHub backup;
this is the application's recorded backup state, not a fresh bulk download from
the private repository.

## Prolific submission status

Prolific submission status could not be classified from the available local
files. No Prolific submission export or Prolific API credential is present.
Qualtrics `Status` is a survey-response field and must not be treated as a
Prolific submission status.

To complete this part of the reconciliation, export the relevant Prolific study
submissions with participant identifier and submission status. Those statuses
can be joined directly into the private reconciliation file. Only aggregate
status counts should be retained in this report.

## Current return path

The deployed source checkout contains Study 2 application version v20. Release
`6e23d52`, which introduced non-blocking completion, is an ancestor of the
current deployed checkout.

The current completion path writes the local checkpoint synchronously, starts
the private-GitHub backup on a worker thread, and renders the completion state
and Qualtrics return button without waiting for the GitHub request. A failed or
rate-limited GitHub backup is left pending for the server-side retry process.
With a valid Qualtrics return route, the return URL preserves `stage=post` and
adds the participant, session, condition, and `done=1` linkage fields.

The regression test now explicitly verifies that the **Return to survey** link,
including `stage=post` and `done=1`, is rendered while GitHub saving is mocked
as failed. The test passed against both the working source and the exact source
in the deployed checkout. This confirms that GitHub cannot block the current
return control. It does not replace the required browser-level Qualtrics test,
which must still verify that the returned response is recorded and that the
Prolific completion code is reached.
