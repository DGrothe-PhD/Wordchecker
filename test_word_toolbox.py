"""Regression tests for TextToolBox and Issue #8 fixes."""
import os
import tempfile
import unittest

from WordToolBox import TextToolBox


class TextToolBoxTests(unittest.TestCase):
    """Verify TextToolBox modes, UTF-8 handling, and initialized counters."""

    def test_textual_mode_handles_utf8_and_resets_between_files(self):
        """Textual mode reads UTF-8 files and writes per-file summaries."""
        with tempfile.TemporaryDirectory() as tmpdir:
            file_one = os.path.join(tmpdir, "one.txt")
            file_two = os.path.join(tmpdir, "two.txt")
            out_file = os.path.join(tmpdir, "out.txt")
            with open(file_one, "w", encoding="utf-8") as handle:
                handle.write("Übung macht (Meister).\n")
            with open(file_two, "w", encoding="utf-8") as handle:
                handle.write("Hallo Welt\n")

            toolbox = TextToolBox([file_one, file_two], out_file)
            toolbox.WordStatistics("textual")

            with open(out_file, "r", encoding="utf-8") as handle:
                output = handle.read()

            self.assertIn("Übung\t1\n", output)
            self.assertIn("(Meister)\t1\n", output)
            self.assertIn(
                "1 lines ==> 3 words (estimated), 3 findings of 3 different words.",
                output,
            )
            self.assertIn(
                "1 lines ==> 2 words (estimated), 2 findings of 2 different words.",
                output,
            )

    def test_programmer_mode_handles_utf8_without_missing_counters(self):
        """Programmer mode writes code/comment counts without AttributeError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            src_file = os.path.join(tmpdir, "sample.py")
            out_file = os.path.join(tmpdir, "out.txt")
            with open(src_file, "w", encoding="utf-8") as handle:
                handle.write("x = obj.attr # Kommentar über Umlaute\n")

            toolbox = TextToolBox([src_file], out_file)
            toolbox.WordStatistics("programmer")

            with open(out_file, "r", encoding="utf-8") as handle:
                output = handle.read()

            self.assertIn("obj.attr\t1\n", output)
            self.assertIn("Kommentar\t1\n", output)
            self.assertIn("Umlaute\t1\n", output)
            self.assertIn("0 lines ==> 0 words (estimated)", output)

    def test_public_word_attributes_accessible(self):
        """Backwards-compatible public attributes remain accessible on TextToolBox."""
        toolbox = TextToolBox(["a.txt"], "out.txt")
        self.assertEqual(toolbox.list_of_files, ["a.txt"])
        self.assertEqual(toolbox.file_out, "out.txt")
        self.assertEqual(toolbox.WordList, [])
        self.assertEqual(toolbox.alphlist, [])
        self.assertEqual(toolbox.kalphlist, [])
        self.assertEqual(toolbox.CountingWords, {})
        self.assertEqual(toolbox.KCountingWords, {})
