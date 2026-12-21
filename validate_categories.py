#!/usr/bin/env python3
"""Check publication taxonomy; warn about possible duplicate records.

Run from any directory with python3 validate_categories.py.  No third-party
packages are needed. Warnings are deliberately not errors: preprints and
journal publications may be retained intentionally.
"""
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
ENTRY = re.compile(r"@([A-Za-z]+)\s*\{\s*([^,\s{}]+)\s*,")
ASSIGNMENT = re.compile(r"\\Research(Primary|Secondary)\{([A-Z]+)\}\{([^{}\s]+)\}")
DECLARATION = re.compile(r"^\\ResearchDeclare\{([A-Z]+)\}\{[0-9A-Fa-f]{6}\}\{[^}]+\}", re.M)


def uncomment(text):
    # Ignore full-line comments. TeX's escaped percent signs are legitimate
    # data in a BibTeX field, so do not strip percent signs inside records.
    return "\n".join(line for line in text.splitlines()
                     if not line.lstrip().startswith("%"))


def field(body, name):
    """Read a braced or quoted field, respecting nested braces."""
    match = re.search(r"\b" + re.escape(name) + r"\s*=\s*([{\"])", body, re.I)
    if not match:
        return ""
    opening = match.group(1)
    depth = 0
    start = match.end()
    for i in range(start, len(body)):
        char = body[i]
        if char == "{" and (i == 0 or body[i-1] != "\\"):
            depth += 1
        elif char == "}" and (i == 0 or body[i-1] != "\\"):
            if opening == "{" and depth == 0:
                return body[start:i]
            depth -= 1
        elif char == '"' and opening == '"' and depth == 0 and body[i-1] != "\\":
            return body[start:i]
    return ""


def normalize_title(value):
    return re.sub(r"[\W_]+", "", value.casefold())


def validate(bib, tex, assignments):
    errors, warnings = [], []
    bib = uncomment(bib)
    matches = list(ENTRY.finditer(bib))
    records = defaultdict(list)
    for i, match in enumerate(matches):
        if match[1].lower() in {"comment", "string", "preamble"}:
            continue
        end = matches[i+1].start() if i+1 < len(matches) else len(bib)
        records[match[2]].append(bib[match.end():end])
    for key, bodies in records.items():
        if len(bodies) != 1:
            errors.append(f"duplicate BibTeX key: {key}")

    codes = DECLARATION.findall(tex)
    allowed = set(codes)
    if not codes or len(allowed) != len(codes):
        errors.append("missing or duplicate ResearchDeclare codes")
    loop = re.search(r"\\forcsvlist\{#1\}\{([A-Z,]+)\}", tex)
    if not loop or loop[1].split(",") != codes:
        errors.append("category rendering order differs from ResearchDeclare list")

    primary, secondary = defaultdict(list), defaultdict(list)
    for lineno, line in enumerate(assignments.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("%"):
            continue
        m = ASSIGNMENT.fullmatch(line)
        if not m:
            errors.append(f"invalid assignment on line {lineno}: {line}")
            continue
        kind, category, key = m.groups()
        if category not in allowed:
            errors.append(f"unknown category {category}: {key}")
        if key not in records:
            errors.append(f"unknown BibTeX key: {key}")
        (primary if kind == "Primary" else secondary)[key].append(category)

    for key in records:
        if len(primary[key]) != 1:
            errors.append(f"{key}: expected exactly one primary, got {primary[key]}")
        if len(secondary[key]) != len(set(secondary[key])):
            errors.append(f"{key}: duplicate secondary tag")
        if set(primary[key]) & set(secondary[key]):
            errors.append(f"{key}: primary category repeated as secondary")

    titles, dois = defaultdict(list), defaultdict(list)
    for key, bodies in records.items():
        for body in bodies:
            title = normalize_title(field(body, "title"))
            doi = field(body, "doi").strip().casefold()
            doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi)
            if title:
                titles[title].append(key)
            if doi:
                dois[doi].append(key)
    for label, values in (("title", titles), ("DOI", dois)):
        for value, keys in values.items():
            if len(keys) > 1:
                warnings.append(f"possible duplicate {label}: {', '.join(keys)}")

    counts = Counter(c for key in records for c in primary[key])
    return errors, warnings, len(records), counts, sum(len(secondary[k]) for k in records), codes


def main():
    result = validate(
        (ROOT / "mypubls-ordered.bib").read_text(encoding="utf-8"),
        (ROOT / "BiblioBLreverse.tex").read_text(encoding="utf-8"),
        (ROOT / "research-categories.tex").read_text(encoding="utf-8"),
    )
    errors, warnings, records, counts, secondary, codes = result
    for warning in warnings:
        print("WARNING:", warning)
    for error in errors:
        print("ERROR:", error, file=sys.stderr)
    print(f"{records} BibTeX entries; {secondary} secondary assignments")
    for code in codes:
        print(f"  {code:12} {counts[code]:3}")
    print("FAIL" if errors else "PASS: every entry has one valid primary category")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
