import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import support

import ci_common


class ListFilesTests(support.TempRepoTestCase):
    def test_lists_tracked_and_untracked_files_in_subdirs(self):
        root = self.make_repo({"a.txt": "", "sub/b.txt": "", "sub dir/c d.txt": ""})
        self.assertEqual(
            ci_common.list_files(root), ["a.txt", "sub dir/c d.txt", "sub/b.txt"]
        )

    def test_excludes_ignored_files(self):
        root = self.make_repo({".gitignore": "*.tmp\n", "a.txt": "", "x.tmp": ""})
        self.assertEqual(ci_common.list_files(root), [".gitignore", "a.txt"])

    def test_excludes_tracked_files_that_match_gitignore(self):
        root = self.make_repo(
            {".gitignore": "*.tmp\n", "a.txt": "", "x.tmp": ""}, force_add=("x.tmp",)
        )
        self.assertNotIn("x.tmp", ci_common.list_files(root))

    def test_empty_directory(self):
        self.assertEqual(ci_common.list_files(self.make_repo({})), [])

    def test_not_a_git_repo_raises_ci_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = str(Path(tmp).parent)
            with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": parent}):
                with self.assertRaises(ci_common.CIError):
                    ci_common.list_files(Path(tmp))

    def test_missing_git_raises_ci_error(self):
        with mock.patch("subprocess.run", side_effect=FileNotFoundError):
            with self.assertRaisesRegex(ci_common.CIError, "git executable"):
                ci_common.list_files(Path("."))


class HelperTests(unittest.TestCase):
    def test_is_housekeeping_matches_at_any_depth(self):
        for path in (".gitkeep", "a/b/.gitkeep", ".gitignore", "x/.gitignore"):
            self.assertTrue(ci_common.is_housekeeping(path), path)
        for path in ("README.md", "a/gitkeep", "a/.gitkeep.bak"):
            self.assertFalse(ci_common.is_housekeeping(path), path)

    def test_has_prefix(self):
        self.assertTrue(ci_common.has_prefix("scripts/ci/x.py", ("scripts/ci/",)))
        self.assertFalse(ci_common.has_prefix("other/scripts/ci/x.py", ("scripts/ci/",)))

    def test_run_converts_ci_error_to_exit_code_1(self):
        def failing():
            raise ci_common.CIError("boom")

        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(ci_common.run(failing), 1)
        self.assertEqual(err.getvalue(), "ERROR: boom\n")

    def test_run_passes_through_return_code(self):
        self.assertEqual(ci_common.run(lambda: 0), 0)


if __name__ == "__main__":
    unittest.main()
