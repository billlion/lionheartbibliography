#!/usr/bin/env python3
"""Export the curated BibTeX database to a small JSON file for the research site."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import bibtexparser


def split_top_level(value: str, delimiter: str) -> list[str]:
    """Split on delimiter text outside BibTeX brace groups."""
    parts: list[str] = []
    start = 0
    depth = 0
    i = 0
    while i < len(value):
        char = value[i]
        if char == "{":
            depth += 1
        elif char == "}":
            depth = max(0, depth - 1)
        if depth == 0 and value[i : i + len(delimiter)].lower() == delimiter.lower():
            parts.append(value[start:i].strip())
            i += len(delimiter)
            start = i
            continue
        i += 1
    parts.append(value[start:].strip())
    return [part for part in parts if part]


def load_categories(path: Path) -> dict[str, dict[str, object]]:
    """Read the primary and secondary research tags from research-categories.tex."""
    categories: dict[str, dict[str, object]] = {}
    pattern = re.compile(r"\\Research(Primary|Secondary)\{([^{}]+)\}\{([^{}]+)\}")
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.search(line)
        if not match:
            continue
        kind, category, key = match.groups()
        record = categories.setdefault(key, {"primary": None, "secondary": []})
        if kind == "Primary":
            record["primary"] = category
        else:
            record["secondary"].append(category)
    return categories


def year_number(value: str | None) -> int | None:
    if not value:
        return None
    match = re.search(r"\b(\d{4})\b", value)
    return int(match.group(1)) if match else None


def export(bib_path: Path, categories_path: Path, output_path: Path) -> None:
    parser = bibtexparser.bparser.BibTexParser(common_strings=True)
    with bib_path.open(encoding="utf-8") as bib_file:
        database = bibtexparser.load(bib_file, parser=parser)
    categories = load_categories(categories_path)
    publications = []
    for entry in database.entries:
        key = entry.get("ID", "")
        author_text = entry.get("author", "").strip()
        author_names = split_top_level(author_text, " and ") if author_text else []
        raw_year = entry.get("year", "").strip()
        year = year_number(raw_year)
        keyword_text = entry.get("keywords", "").strip()
        keyword_list = split_top_level(keyword_text, ",") if keyword_text else []
        category = categories.get(key, {"primary": None, "secondary": []})
        doi = entry.get("doi", "").strip()
        url = entry.get("url", "").strip()
        publication = {
            "id": key,
            "type": entry.get("ENTRYTYPE", "").lower(),
            "title": entry.get("title", "").strip(),
            "authors": author_names,
            "year": year,
            "year_text": raw_year,
            "journal": entry.get("journal", "").strip(),
            "booktitle": entry.get("booktitle", "").strip(),
            "publisher": entry.get("publisher", "").strip(),
            "volume": entry.get("volume", "").strip(),
            "number": entry.get("number", "").strip(),
            "pages": entry.get("pages", "").strip(),
            "keywords": keyword_list,
            "primary_category": category["primary"],
            "secondary_categories": category["secondary"],
            "doi": doi,
            "doi_url": "https://doi.org/" + doi if doi else "",
            "url": url,
        }
        publications.append(publication)
    publications.sort(
        key=lambda item: (item["year"] is not None, item["year"] or 0, item["title"].casefold()),
        reverse=True,
    )
    document = {"schema_version": 1, "publications": publications}
    output_path.write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(publications)} records to {output_path}")


def main() -> None:
    argument_parser = argparse.ArgumentParser(description=__doc__)
    argument_parser.add_argument("--bib", type=Path, default=Path("mypubls-ordered.bib"))
    argument_parser.add_argument("--categories", type=Path, default=Path("research-categories.tex"))
    argument_parser.add_argument("--output", type=Path, default=Path("publications.json"))
    args = argument_parser.parse_args()
    export(args.bib, args.categories, args.output)


if __name__ == "__main__":
    main()
