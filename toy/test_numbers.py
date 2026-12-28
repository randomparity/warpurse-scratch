"""The locked test: every file in toy/numbers holds a whole number below 100."""

import pathlib
import re
import unittest


class Numbers(unittest.TestCase):
    def test_every_file_holds_a_whole_number_below_100(self):
        for file in sorted((pathlib.Path(__file__).parent / "numbers").glob("*")):
            with self.subTest(file.name):
                self.assertTrue(re.fullmatch(r"[0-9]{1,2}\n?", file.read_text()), "not a number below 100")
