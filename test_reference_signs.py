"""Reference sign filtering in text and figure legends."""

import io
import sys
import unittest
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from WordOcc import main
from WordToolBox import TextToolBox


class ReferenceSignTests(unittest.TestCase):
    """Check the reference counts and the per-file warnings."""

    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.folder = Path(stack.enter_context(TemporaryDirectory()))
        self.output = self.folder / "report.txt"

    def report(self, *sources):
        """Run the same file processing path as the command line."""
        toolbox = TextToolBox([str(path) for path in sources], str(self.output))
        with redirect_stdout(io.StringIO()):
            toolbox.WordStatistics("refsigns")
        return self.output.read_text(encoding="utf-8")

    def test_example(self):
        """Count prose and legends, ignoring figure headings and explanatory notes."""
        source = Path(__file__).parent / "texte" / "Refsigns.txt"
        rows = [line for line in self.report(source).splitlines() if "\t" in line]
        self.assertEqual(rows, [
            "Antennendose (3A)\t2",
            "Antennenkabel (2)\t2",
            "Außenwand (99)\t1",
            "Fernseher (1)\t2",
            "Spezialteil (7)\t1",
            "Zweites Spezialteil (8)\t1",
        ])

    def test_conflicts_are_local_to_each_file(self):
        """Flag all conflicting pairs, never repeated uses of the same sign."""
        first = self.folder / "first.txt"
        second = self.folder / "second.txt"
        first.write_text(
            "câble (17), câble (18).\n17\tcâble\nbox (3A) box (3A)!",
            encoding="utf-8-sig",
        )
        second.write_text("câble (18)\n", encoding="utf-8")
        before, after = self.report(first, second).split(f"File: {second}\n")
        self.assertIn("câble (17)\t2\t[check reference sign]\n", before)
        self.assertIn("câble (18)\t1\t[check reference sign]\n", before)
        self.assertIn("box (3A)\t2\n", before)
        self.assertIn("câble (18)\t1\n", after)
        self.assertNotIn("check reference sign", after)
        self.assertNotIn("(17)", after)

    def test_ignore_non_references(self):
        """Ordinary parentheses, bare signs and empty files produce no pairs."""
        source = self.folder / "sample.txt"
        for text in ("Figur 1\n(17)\nbox (optional)\nloose\n(3A)\n", ""):
            with self.subTest(text=text):
                source.write_text(text, encoding="utf-8")
                self.assertIn("0 findings of 0 different word/sign pairs", self.report(source))

    def test_command_line_aliases(self):
        """Both switches should enter the normal file selection flow."""
        source = self.folder / "input.txt"
        source.write_text("cable (17)", encoding="utf-8")
        for flag in ("--refs", "/r"):
            output = self.folder / ("report" + flag[-1] + ".txt")
            answers = [str(self.folder), "input", str(output), "y"]
            with self.subTest(flag=flag), patch.object(sys, "argv", ["WordOcc.py", flag]):
                with patch("builtins.input", side_effect=answers), redirect_stdout(io.StringIO()):
                    main()
                self.assertIn("cable (17)\t1\n", output.read_text(encoding="utf-8"))
