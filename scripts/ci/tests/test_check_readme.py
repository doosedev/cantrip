import contextlib
import io
import unittest

import support

import ci_common

check_readme = support.load_module(
    "check_readme",
    support.REPO_ROOT / "ecad" / "cantrip_fc" / "scripts" / "ci" / "check_readme.py",
)

README = """# Title

Prose mentioning prose_only.txt.

## File Structure
| File | Description |
| --- | --- |
| [a.txt](a.txt) | Plain link. |
| [sub/b c.txt](sub/b%20c.txt) | URL-encoded link. |
| `./c.txt` | Backticked with ./ prefix. |
| d.txt | Bare name. |

## Other
| File | Description |
| --- | --- |
| other_table.txt | Not part of the file structure table. |
"""


class ParseTableTests(unittest.TestCase):
    def test_parses_first_column_in_every_style(self):
        self.assertEqual(
            check_readme.parse_file_table(README),
            ["a.txt", "sub/b c.txt", "c.txt", "d.txt"],
        )

    def test_ignores_tables_in_other_sections(self):
        self.assertNotIn("other_table.txt", check_readme.parse_file_table(README))

    def test_missing_heading_raises(self):
        with self.assertRaises(ci_common.CIError):
            check_readme.parse_file_table("# Title\n\n| a | b |\n| - | - |\n| x | y |\n")

    def test_heading_without_table_raises(self):
        with self.assertRaises(ci_common.CIError):
            check_readme.parse_file_table("## File Structure\n\nNo table.\n\n## Next\n")


class FindProblemsTests(unittest.TestCase):
    def test_reports_missing_and_stale(self):
        missing, stale = check_readme.find_problems(
            ["a.txt", "new.txt"], ["a.txt", "gone.txt"]
        )
        self.assertEqual(missing, ["new.txt"])
        self.assertEqual(stale, ["gone.txt"])

    def test_excluded_files_need_no_row(self):
        files = [
            "README.md",
            ".gitignore",
            "sub/.gitignore",
            "sub/.gitkeep",
            "scripts/ci/check_readme.py",
        ]
        self.assertEqual(check_readme.find_problems(files, []), ([], []))

    def test_nested_readme_still_needs_a_row(self):
        missing, _ = check_readme.find_problems(["sub/README.md"], [])
        self.assertEqual(missing, ["sub/README.md"])


class CheckEndToEndTests(support.TempRepoTestCase):
    def run_check(self, files):
        root = self.make_repo(files)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_readme.check(root)
        return code, out.getvalue(), err.getvalue()

    def test_passes_when_table_matches(self):
        code, out, _ = self.run_check({"README.md": README, "a.txt": "", "sub/b c.txt": "",
                                       "c.txt": "", "d.txt": "", "sub/.gitkeep": ""})
        self.assertEqual(code, 0, out)

    def test_prose_mention_does_not_count(self):
        code, _, err = self.run_check(
            {"README.md": README, "a.txt": "", "sub/b c.txt": "", "c.txt": "",
             "d.txt": "", "prose_only.txt": ""}
        )
        self.assertEqual(code, 1)
        self.assertIn("prose_only.txt", err)

    def test_stale_row_fails(self):
        code, _, err = self.run_check({"README.md": README, "a.txt": ""})
        self.assertEqual(code, 1)
        self.assertIn("do not exist", err)


if __name__ == "__main__":
    unittest.main()
