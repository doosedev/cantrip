#!/usr/bin/env python3
"""Check that every file in ecad/docs (excluding scripts/ci) is a .md or .pdf file.

Housekeeping files (.gitignore, .gitkeep) are allowed at any depth.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts" / "ci"))
import ci_common  # noqa: E402

ALLOWED_EXTENSIONS = {".md", ".pdf"}
EXCLUDED_PREFIXES = ("scripts/ci/",)


def is_excluded(rel_path: str) -> bool:
    return ci_common.is_housekeeping(rel_path) or ci_common.has_prefix(
        rel_path, EXCLUDED_PREFIXES
    )


def find_invalid(files: list[str]) -> list[str]:
    return [
        f
        for f in files
        if not is_excluded(f) and Path(f).suffix.lower() not in ALLOWED_EXTENSIONS
    ]


def check(docs_dir: Path) -> int:
    files = ci_common.list_files(docs_dir)
    invalid = find_invalid(files)

    if invalid:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        print(
            f"ERROR: Found files in ecad/docs with disallowed extensions "
            f"(allowed: {allowed}):",
            file=sys.stderr,
        )
        for rel_path in invalid:
            print(f"  - {rel_path}", file=sys.stderr)
        return 1

    checked = sum(1 for f in files if not is_excluded(f))
    print(f"OK: All {checked} files in ecad/docs are .md or .pdf.")
    return 0


def main() -> int:
    return ci_common.run(lambda: check(Path(__file__).resolve().parents[2]))


if __name__ == "__main__":
    sys.exit(main())
