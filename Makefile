.PHONY: all validate clean

all: validate publications.json
	latexmk -pdf -shell-escape -g -halt-on-error \
		BiblioBLreverse.tex anotatedbibWRBL.tex

validate:
	python3 validate_categories.py

publications.json: mypubls-ordered.bib research-categories.tex export_publications_json.py
	python3 export_publications_json.py

clean:
	latexmk -c BiblioBLreverse.tex anotatedbibWRBL.tex
	rm -f publications.json
