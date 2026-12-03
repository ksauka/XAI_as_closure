# CHIWORK 2027 manuscript

`main.tex` is the single working source of the paper. Edit it directly. There are no section files to keep in step with it.

| Path | What it is |
|---|---|
| [main.tex](main.tex) | The manuscript (CHIWORK 2027, ACM `manuscript,review,anonymous`). |
| [references.bib](references.bib) | Bibliography used by `main.tex`. |
| [figures/](figures/) | Figures and their editable sources. |
| [AGENTS.md](AGENTS.md) | Writing and review rules for this folder. |
| [archive/](archive/) | Earlier versions, kept for comparison only. Do not edit or draft from them. |

## Archive

| File | Saved |
|---|---|
| `archive/main_2026-11-09.tex`, `archive/references_2026-11-09.bib` | Before the 9 November rebuild. |
| `archive/sections_2026-11-04/` | Split `.md`/`.tex` section files from 4 November. `main.tex` no longer reads them. |
| `archive/main_2026-12-03_before_offloading.tex`, `archive/references_2026-12-03_before_offloading.bib` | Before the cognitive offloading and frictional AI framing (3 December). |
| `archive/main_2026-12-03_before_related_work_trim.tex` | After the offloading framing, before Related Work was cut from about 2,340 to 1,390 words (3 December). |
| `archive/main_2026-12-03_before_restoring_references.tex` | After the Related Work trim, before eight dropped references were restored (3 December). |

## Building

```bash
latexmk -pdf main.tex
```

PDFs worth keeping go to `../outputs/manuscript_builds/` with the date in the name. Supplementary materials are in `../supplementary_materials/`.
