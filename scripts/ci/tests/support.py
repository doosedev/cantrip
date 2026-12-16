"""Test helpers: load check scripts by path and build throwaway git repos."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CI_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CI_DIR.parents[1]
sys.path.insert(0, str(CI_DIR))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TempRepoTestCase(unittest.TestCase):
    """Provides ``self.make_repo(files)``: a fresh git repo in a temp directory."""

    def make_repo(self, files: dict[str, str], force_add: tuple[str, ...] = ()) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
        for rel, content in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        if force_add:
            subprocess.run(
                ["git", "-C", str(root), "add", "-f", *force_add], check=True
            )
        return root
