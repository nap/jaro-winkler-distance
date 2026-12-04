import unittest

from pyjarowinkler.glyph import AMBIGUOUS


class TestGlyph(unittest.TestCase):
    def test_replacements_are_not_ambiguous(self) -> None:
        remapped = {hex(code): value for code, value in AMBIGUOUS.items() if value.translate(AMBIGUOUS) != value}
        self.assertEqual(remapped, {})

    def test_ascii_is_not_ambiguous(self) -> None:
        self.assertEqual([hex(code) for code in AMBIGUOUS if chr(code).isascii()], [])

    def test_angstrom_sign(self) -> None:
        self.assertEqual("\u212b".translate(AMBIGUOUS), "\u00c5".translate(AMBIGUOUS))
