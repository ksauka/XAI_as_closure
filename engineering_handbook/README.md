# XAI as Closure Engineering Handbook

This is a self-study textbook for rebuilding, operating, and extending the
`XAI_as_closure` software without relying on an AI coding assistant.

## Build the PDF

From this directory:

```bash
make
```

Or directly:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The result is `XAI_as_Closure_Engineering_Handbook.pdf`.

Use `make clean` to remove LaTeX build artefacts. The source is deliberately
split into chapters so that it is practical to study and edit.

The handbook documents the repository as it exists in November 2026. The
participant-facing study uses a deterministic, condition-locked decision
pipeline. Chapter 13 separately teaches how a live LLM could be integrated and
evaluated; that optional architecture is not a description of the frozen study.

