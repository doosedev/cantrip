#!/usr/bin/env python3
"""Check that every file in ecad/docs (excluding scripts/ci) is a .md or .pdf file."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ALLOWED_EXTENSIONS = {".md", ".pdf"}
EXCLUDED_PREFIXES = ("scripts/ci/",)


def get_docs_files(root: Path) -> list[str]:
    proc = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            ".",
        ],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        stderr = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git ls-files failed ({proc.returncode}): {stderr}")

    raw = proc.stdout.decode("utf-8", errors="replace")
    return sorted(p for p in raw.split("\0") if p and (root / p).is_file())


def is_excluded(rel_path: str) -> bool:
    return any(rel_path.startswith(prefix) for prefix in EXCLUDED_PREFIXES)


def main() -> int:
    docs_dir = Path(__file__).resolve().parents[2]
    files = get_docs_files(docs_dir)

    invalid = [
        rel_path
        for rel_path in files
        if not is_excluded(rel_path)
        and Path(rel_path).suffix.lower() not in ALLOWED_EXTENSIONS
    ]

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

    checked_count = sum(1 for f in files if not is_excluded(f))
    print(f"OK: All {checked_count} files in ecad/docs are .md or .pdf.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
