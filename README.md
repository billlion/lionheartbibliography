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
pdflatex -shell-escape BiblioBLreverse
biber BiblioBLreverse
pdflatex -shell-escape BiblioBLreverse
pdflatex -shell-escape BiblioBLreverse
```

The validator checks coverage, category names, unknown or repeated keys,
multiple primary categories and duplicate secondary tags. Duplicate DOI
and normalised-title matches are reported as warnings for manual review;
it does not automatically delete or merge bibliographic records.
The existing publication list has been classified without adding or
removing records; reconciliation with external citation indexes is a
separate task.


## Annotated research guide

The thematic guide in `anotatedbibWRBL.tex` is a selective historical
account with author–year references; it uses the same master BibTeX
file as the reverse-chronological list. Build it from the repository root:

```sh
pdflatex -shell-escape anotatedbibWRBL
biber anotatedbibWRBL
pdflatex -shell-escape anotatedbibWRBL
pdflatex -shell-escape anotatedbibWRBL
```

The guide is an initial draft for author review and is credited to
William R. B. Lionheart, with an acknowledgement of ChatGPT 6.2 Sol's
assistance. The additional milestone records are not a comprehensive
reconciliation with OpenAlex.

## Automated builds and releases

The **Build bibliography PDFs** GitHub Actions workflow validates the
categories and compiles both documents with LaTeX/Biber. It runs on
pull requests, pushes to master, and manually from the Actions tab.
Both PDFs can be downloaded from each successful run's
`bibliography-pdfs` artifact. Shell escape is needed for the gitver
package; the CI build uses the checked-out Git history and tags.

To prepare a new release, start with a clean, up-to-date master and use
a new version tag (for example, `v1.1.0`):

```sh
git switch master
git pull --ff-only origin master
git status
git tag -a v1.1.0 -m "Winter 2026 bibliography and annotated research guide"
git push origin v1.1.0
```

The tag triggers the build and, if successful, creates a **draft** GitHub
release with `BiblioBLreverse.pdf` and `anotatedbibWRBL.pdf` attached.
Review the PDFs and release notes in GitHub before clicking Publish
release. The workflow does not publish releases itself or overwrite
existing release assets. If a draft already exists (for example after
an interrupted upload), inspect it and obtain the PDFs from the build
artifact if necessary. Do not move or reuse a published tag.

If the repository is connected to Zenodo, publishing the release via
the GitHub website should trigger its normal archival integration.
Verify the new record, DOI and actual archived files on Zenodo after
publication: GitHub release attachments may not be included in the
source archive. No Zenodo credentials are needed by this workflow.
