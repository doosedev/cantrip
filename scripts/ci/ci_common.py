"""Helpers shared by the repo's CI check scripts.

Stdlib only. Check scripts add this directory to ``sys.path`` and import it as
``ci_common``.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import PurePosixPath
from typing import Callable, Iterable

# Files that exist for git's benefit rather than as project content. They may
# appear at any depth and never need to be documented or type-checked.
HOUSEKEEPING_NAMES = frozenset({".gitignore", ".gitkeep"})


class CIError(Exception):
    """A problem running a check (as opposed to a check finding problems)."""


def _git(root, args: list[str], *, stdin: bytes | None = None, ok_codes=(0,)) -> bytes:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args],
            input=stdin,
            capture_output=True,
            check=False,
        )
    except FileNotFoundError:
        raise CIError("git executable not found on PATH") from None

    if proc.returncode not in ok_codes:
        stderr = proc.stderr.decode("utf-8", errors="replace").strip()
        raise CIError(f"`git {' '.join(args)}` failed ({proc.returncode}): {stderr}")
    return proc.stdout


def _split_nul(data: bytes) -> list[str]:
    return [p for p in data.decode("utf-8", errors="replace").split("\0") if p]


def list_files(root) -> list[str]:
    """Return sorted paths (relative to ``root``, POSIX separators) of every file
    under ``root`` that is tracked or untracked-but-not-ignored.

    Tracked files that match a .gitignore rule are excluded too, so results do
    not depend on whether a file was force-added.
    """
    raw = _git(
        root,
        ["ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "."],
    )
    candidates = [p for p in _split_nul(raw) if (root / p).is_file()]
    if not candidates:
        return []

    payload = "\0".join(candidates).encode("utf-8") + b"\0"
    # Exit code 1 just means "none of these paths are ignored".
    ignored_raw = _git(
        root,
        ["check-ignore", "-z", "--no-index", "--stdin"],
        stdin=payload,
        ok_codes=(0, 1),
    )
    ignored = set(_split_nul(ignored_raw))
    return sorted(p for p in candidates if p not in ignored)


def is_housekeeping(rel_path: str) -> bool:
    return PurePosixPath(rel_path).name in HOUSEKEEPING_NAMES


def has_prefix(rel_path: str, prefixes: Iterable[str]) -> bool:
    return any(rel_path.startswith(prefix) for prefix in prefixes)


def run(check: Callable[[], int]) -> int:
    """Run ``check`` and turn a CIError into a one-line message and exit code 1."""
    try:
        return check()
    except CIError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
