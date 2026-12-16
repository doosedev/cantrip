import contextlib
import io
import unittest

import support

check_file_types = support.load_module(
    "check_file_types",
    support.REPO_ROOT / "ecad" / "docs" / "scripts" / "ci" / "check_file_types.py",
)


class FindInvalidTests(unittest.TestCase):
    def test_allows_md_and_pdf_case_insensitively(self):
        files = ["a.md", "b.pdf", "c.PDF", "sub/d.MD"]
        self.assertEqual(check_file_types.find_invalid(files), [])

    def test_flags_other_extensions_and_extensionless_files(self):
        files = ["a.txt", "b", "sub/c.png"]
        self.assertEqual(check_file_types.find_invalid(files), files)

    def test_housekeeping_dotfiles_allowed_at_any_depth(self):
        files = [".gitkeep", "sub/.gitkeep", ".gitignore", "sub/.gitignore"]
        self.assertEqual(check_file_types.find_invalid(files), [])

    def test_other_dotfiles_still_flagged(self):
        self.assertEqual(check_file_types.find_invalid([".DS_Store"]), [".DS_Store"])

    def test_scripts_ci_excluded(self):
        self.assertEqual(check_file_types.find_invalid(["scripts/ci/check.py"]), [])


class CheckEndToEndTests(support.TempRepoTestCase):
    def run_check(self, files):
        root = self.make_repo(files)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_file_types.check(root)
        return code, out.getvalue(), err.getvalue()

    def test_passes_for_docs_only(self):
        code, _, _ = self.run_check({"a.md": "", "b.pdf": "", "sub/.gitkeep": ""})
        self.assertEqual(code, 0)

    def test_fails_and_names_offender(self):
        code, _, err = self.run_check({"a.md": "", "bad.docx": ""})
        self.assertEqual(code, 1)
        self.assertIn("bad.docx", err)


if __name__ == "__main__":
    unittest.main()
