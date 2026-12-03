PDF=XAI_as_Closure_Engineering_Handbook.pdf

.PHONY: all clean

all: $(PDF)

$(PDF): main.tex chapters/*.tex
	latexmk -pdf -interaction=nonstopmode -halt-on-error -jobname=XAI_as_Closure_Engineering_Handbook main.tex

clean:
	latexmk -C -jobname=XAI_as_Closure_Engineering_Handbook main.tex

