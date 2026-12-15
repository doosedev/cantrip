#!/usr/bin/env python3
"""Check that every non-ignored file in ecad/cantrip_fc is listed in its README."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

EXCLUDED_FILES = {"README.md", ".gitignore"}
EXCLUDED_PREFIXES = ("scripts/ci/",)


def get_ignored_paths(root: Path, rel_paths: list[str]) -> set[str]:
    if not rel_paths:
        return set()

    payload = "\0".join(rel_paths).encode("utf-8") + b"\0"
    proc = subprocess.run(
        ["git", "-C", str(root), "check-ignore", "-z", "--no-index", "--stdin"],
        input=payload,
        capture_output=True,
        check=False,
    )
    if proc.returncode not in (0, 1):
        stderr = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git check-ignore failed ({proc.returncode}): {stderr}")

    raw = proc.stdout.decode("utf-8", errors="replace")
    return {p for p in raw.split("\0") if p}


def get_non_gitignored_files(root: Path) -> list[str]:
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
    candidates = [
        p for p in raw.split("\0") if p and (root / p).is_file()
    ]
    ignored = get_ignored_paths(root, candidates)
    return sorted(p for p in candidates if p not in ignored)


def is_excluded(rel_path: str) -> bool:
    if rel_path in EXCLUDED_FILES:
        return True
    return any(rel_path.startswith(prefix) for prefix in EXCLUDED_PREFIXES)


def is_listed_in_readme(rel_path: str, readme_text: str) -> bool:
    variants = {rel_path, quote(rel_path, safe="/")}
    for variant in variants:
        pattern = re.compile(
            rf"(?<![A-Za-z0-9_./-])(?:\./)?{re.escape(variant)}(?![A-Za-z0-9_./-])"
        )
        if pattern.search(readme_text):
            return True
    return False


def main() -> int:
    cantrip_fc_dir = Path(__file__).resolve().parents[2]
    readme_path = cantrip_fc_dir / "README.md"

    if not readme_path.is_file():
        print(f"ERROR: README not found at {readme_path}", file=sys.stderr)
        return 1

    readme_text = readme_path.read_text(encoding="utf-8")
    files = get_non_gitignored_files(cantrip_fc_dir)

    missing = [
        rel_path
        for rel_path in files
        if not is_excluded(rel_path) and not is_listed_in_readme(rel_path, readme_text)
    ]

    if missing:
        print(
            "ERROR: The following non-gitignored files in ecad/cantrip_fc are not "
            "listed in ecad/cantrip_fc/README.md:",
            file=sys.stderr,
        )
        for rel_path in missing:
            print(f"  - {rel_path}", file=sys.stderr)
        return 1

    checked_count = sum(1 for f in files if not is_excluded(f))
    print(f"OK: All {checked_count} files in ecad/cantrip_fc are listed in README.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
