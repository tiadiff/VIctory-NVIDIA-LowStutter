"""Validate and fix changelog entries.

This module provides a date-validation regex for changelog entries,
a function to validate a single entry format, and a script that
reads CHANGELOG.md, validates every line, and reports any malformed
entries or missing brackets.

The timestamp pattern follows the AGENTS.md convention:
    [YYYY-MM-DD]  - square-bracketed ISO date with calendar validation.
"""

import re
import sys
from datetime import date

# Regex for a bracketed ISO date
TIMESTAMP_PATTERN = re.compile(r"^\[\d{4}-\d{2}-\d{2}\]$")


def _is_valid_calendar_date(text: str) -> bool:
    """Return True when text is a valid calendar date (e.g. rejects Feb 30)."""
    try:
        year, month, day = text[1:-1].split("-")
        date(int(year), int(month), int(day))
        return True
    except ValueError:
        return False


def validate_entry(line: str) -> dict:
    """Validate a single changelog entry."""
    stripped = line.strip()
    return {
        "format_ok": bool(TIMESTAMP_PATTERN.match(stripped)),
        "calendar": _is_valid_calendar_date(stripped) if TIMESTAMP_PATTERN.match(stripped) else False,
        "has_bracket": "[" in stripped and "]" in stripped,
    }


def fix_changelog(path: str = "CHANGELOG.md") -> list:
    """Read path, validate every line, return a list of validation results."""
    with open(path, "r") as f:
        lines = f.readlines()

    results = []
    for idx, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        results.append({"line": idx, "entry": line.rstrip("\n"), **validate_entry(line)})

    return results


if __name__ == "__main__":
    import sys
    results = fix_changelog()
    bad = [r for r in results if not r["format_ok"] or not r["calendar"]]
    if bad:
        print("Malformed entries found:")
        for r in bad:
            print(f"  Line {r['line']}: {r['entry']}")
        sys.exit(1)
    print("All changelog entries validated successfully.")
