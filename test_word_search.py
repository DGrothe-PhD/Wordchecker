import io
import unittest
from unittest.mock import patch

from WordToolBox import TextToolBox


class WordSearchTests(unittest.TestCase):
    def test_count_words_containing_each_term(self):
        toolbox = TextToolBox([], "")
        toolbox.SetSearchWords("card", "cards", "missing")
        text = "card cards, postcard discard!\ncardcard Cards"
        with patch("builtins.open", return_value=io.StringIO(text)):
            toolbox.CollectData("input.txt", OnlySearchWords=True)
        self.assertEqual(toolbox.CountingWords, {"card": 5, "cards": 1, "missing": 0})

    def test_empty_term_does_not_match_every_word(self):
        toolbox = TextToolBox([], "")
        toolbox.SetSearchWords("")
        self.assertEqual(toolbox.SearchWordFinder("cards", {}), {"": 0})

    def test_regular_word_counts_keep_distinct_words(self):
        toolbox = TextToolBox([], "")
        with patch("builtins.open", return_value=io.StringIO("card cards")):
            toolbox.CollectData("input.txt")
        self.assertEqual(toolbox.CountingWords, {"card": 1, "cards": 1})
