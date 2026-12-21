.PHONY: all validate clean

all: validate
	latexmk -pdf -shell-escape -g -halt-on-error \
		BiblioBLreverse.tex anotatedbibWRBL.tex

validate:
	python3 validate_categories.py

clean:
	latexmk -c BiblioBLreverse.tex anotatedbibWRBL.tex
