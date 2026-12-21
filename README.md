# lionheartbibliography
An anotated bibliography of my publications


## Research categories

The reverse-chronological bibliography is built from `BiblioBLreverse.tex` and
`mypubls-ordered.bib`. The classifications live in `research-categories.tex`,
separate from the publication metadata. Each key has exactly one primary
category, and may have zero or more secondary categories:

```tex
\ResearchPrimary{STRAIN}{lionheart2015diffraction}
\ResearchSecondary{RT}{lionheart2015diffraction}
```

The primary category colours the reference number and is shown as a bold
tag; secondary tags appear in normal weight at the end of the entry.
The category names and colours are defined in the main TeX file, with
`TEXTURE` available for future ODF and scattering tomography papers.
Use the primary category for mutually exclusive statistics, and all the
tags for cross-disciplinary searches.

When adding a BibTeX record, add its corresponding primary assignment
(and optional secondary assignments) to `research-categories.tex`.
Run the standard-library-only validation script before building:

```sh
python3 validate_categories.py
pdflatex BiblioBLreverse
biber BiblioBLreverse
pdflatex BiblioBLreverse
pdflatex BiblioBLreverse
```

The validator checks coverage, category names, unknown or repeated keys,
multiple primary categories and duplicate secondary tags. Duplicate DOI
and normalised-title matches are reported as warnings for manual review;
it does not automatically delete or merge bibliographic records.
The existing publication list has been classified without adding or
removing records; reconciliation with external citation indexes is a
separate task.
