"""Tests for reading the framework version from the spreadsheet file name (issue #10).

Run from the repository root: python -m unittest tests/test_make_json_version.py
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "framework"))
from make_json import find_framework  # noqa: E402


class FindFrameworkTest(unittest.TestCase):
    def make(self, *names):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name in names:
            (Path(tmp.name) / name).write_bytes(b"")
        return tmp.name

    def test_reads_version_from_file_name(self):
        folder = self.make("LLMevalmonitorframework_v1.4.10.xlsx", "README.md")
        path, version = find_framework(folder)
        self.assertEqual(version, "1.4.10")
        self.assertEqual(path.name, "LLMevalmonitorframework_v1.4.10.xlsx")

    def test_current_repository_spreadsheet(self):
        folder = Path(__file__).resolve().parent.parent / "framework"
        _, version = find_framework(folder)
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")

    def test_no_spreadsheet_is_an_error(self):
        with self.assertRaises(FileNotFoundError):
            find_framework(self.make("notes.xlsx"))

    def test_two_spreadsheets_are_an_error(self):
        folder = self.make("LLMevalmonitorframework_v0.2.2.xlsx", "LLMevalmonitorframework_v0.3.0.xlsx")
        with self.assertRaises(ValueError):
            find_framework(folder)

    def test_badly_named_file_is_ignored(self):
        folder = self.make("LLMevalmonitorframework_v0.2.xlsx", "LLMevalmonitorframework_v0.2.2.xlsx.bak")
        with self.assertRaises(FileNotFoundError):
            find_framework(folder)


if __name__ == "__main__":
    unittest.main()
