#!/usr/bin/env python3
"""Check that ecad/cantrip_fc/README.md's "File Structure" table matches the files.

Every non-ignored file must have a row in the table, and every row must point at
a file that exists. Only the first column of the table is considered; mentions
elsewhere in the README do not count.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "ci"))
import ci_common  # noqa: E402

TABLE_HEADING = "File Structure"
EXCLUDED_FILES = {"README.md"}
EXCLUDED_PREFIXES = ("scripts/ci/",)

_HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
_SEPARATOR_RE = re.compile(r"^\|?[\s:|-]+\|?$")
_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def is_excluded(rel_path: str) -> bool:
    return (
        rel_path in EXCLUDED_FILES
        or ci_common.is_housekeeping(rel_path)
        or ci_common.has_prefix(rel_path, EXCLUDED_PREFIXES)
    )


def _cell_to_path(cell: str) -> str:
    cell = cell.strip()
    link = _LINK_RE.fullmatch(cell)
    path = unquote(link.group(1)) if link else cell.strip("`").strip()
    return path[2:] if path.startswith("./") else path


def parse_file_table(readme_text: str) -> list[str]:
    """Return the paths in the first column of the table under TABLE_HEADING."""
    lines = readme_text.splitlines()

    start = None
    for i, line in enumerate(lines):
        match = _HEADING_RE.match(line)
        if match and match.group(1).strip().lower() == TABLE_HEADING.lower():
            start = i + 1
            break
    if start is None:
        raise ci_common.CIError(f'README has no "{TABLE_HEADING}" heading')

    rows: list[str] = []
    for line in lines[start:]:
        stripped = line.strip()
        if stripped.startswith("|"):
            rows.append(stripped)
        elif rows or _HEADING_RE.match(stripped):
            break  # table ended, or the section ended without one

    if len(rows) < 2 or not _SEPARATOR_RE.match(rows[1]):
        raise ci_common.CIError(f'No markdown table found under "{TABLE_HEADING}"')

    return [_cell_to_path(row.strip("|").split("|")[0]) for row in rows[2:]]


def find_problems(files: list[str], listed: list[str]) -> tuple[list[str], list[str]]:
    """Return (files missing from the table, table entries with no such file)."""
    file_set, listed_set = set(files), set(listed)
    missing = sorted(f for f in file_set - listed_set if not is_excluded(f))
    stale = sorted(listed_set - file_set)
    return missing, stale


def check(cantrip_fc_dir: Path) -> int:
    readme_path = cantrip_fc_dir / "README.md"
    if not readme_path.is_file():
        raise ci_common.CIError(f"README not found at {readme_path}")

    listed = parse_file_table(readme_path.read_text(encoding="utf-8"))
    files = ci_common.list_files(cantrip_fc_dir)
    missing, stale = find_problems(files, listed)

    if missing or stale:
        if missing:
            print(
                f'ERROR: Files not listed in the README "{TABLE_HEADING}" table:',
                file=sys.stderr,
            )
            for rel_path in missing:
                print(f"  - {rel_path}", file=sys.stderr)
        if stale:
            print(
                f'ERROR: README "{TABLE_HEADING}" table lists files that do not exist:',
                file=sys.stderr,
            )
            for rel_path in stale:
                print(f"  - {rel_path}", file=sys.stderr)
        return 1

    checked = sum(1 for f in files if not is_excluded(f))
    print(f"OK: All {checked} files in ecad/cantrip_fc match the README table.")
    return 0


def main() -> int:
    return ci_common.run(lambda: check(Path(__file__).resolve().parents[2]))


if __name__ == "__main__":
    sys.exit(main())
