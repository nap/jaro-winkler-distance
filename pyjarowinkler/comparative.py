"""Utilities for preparing and sanitizing string pairs for Jaro-Winkler distance calculations."""

from typing import Final
from unicodedata import combining, normalize

from .glyph import AMBIGUOUS


class Comparative:
    """
    Helper container that sanitizes and stores two strings prepared for Jaro-Winkler calculations. See [ruff/rules/confusables](https://github.com/astral-sh/ruff/blob/69ace002102c7201f4514ffad87b87ce6a0d604f/crates/ruff_linter/src/rules/ruff/rules/confusables.rs#L5).

    Attributes:
        first (str): Sanitized first string (shortest) after normalization.
        second (str): Sanitized second string (longest) after normalization.

    """

    __ASCII_MAX__: Final[int] = 0x80

    def __init__(self, first: str, second: str, norm_case: bool = False, norm_utf8: bool = False, norm_ambiguous: bool = False):
        """
        Initialize Comparative with two input strings, optionally casefolding them if norm_case is True.

        Args:
            first (str): Original first input string.
            second (str): Original second input string.
            norm_case (bool, optional): If True, both strings are
                converted with casefold for case-insensitive comparison.
            norm_utf8 (bool, optional): If True, both strings are
                normalized from C (NFC).
            norm_ambiguous (bool, optional): Normalize ambiguous glyph.

        """
        self.first: str = self._sanitize(first, norm_case=norm_case, norm_utf8=norm_utf8, norm_ambiguous=norm_ambiguous)
        self.second: str = self._sanitize(second, norm_case=norm_case, norm_utf8=norm_utf8, norm_ambiguous=norm_ambiguous)

        if len(self.first) > len(self.second):
            self.first, self.second = self.second, self.first

    def _sanitize(self, word: str, norm_case: bool = False, norm_utf8: bool = False, norm_ambiguous: bool = False) -> str:
        """
        Sanitize input string.

        Args:
            word (str): Input string to sanitize.
            norm_case (bool, optional): If True, string is converted with casefold.
            norm_utf8 (bool, optional): If True, string is normalized using NFC form.
            norm_ambiguous (bool, optional): Normalize ambiguous glyphs. The string is
                decomposed first, so a look-alike carrying a diacritic is mapped like the bare
                look-alike. The diacritics carried by ASCII letters are then removed and the
                result is returned in NFC form.

        Returns:
            str: Sanitized string.

        """
        if not isinstance(word, str):
            raise ValueError("Argument must be a string.")

        # ASCII is already normalized and the glyph table maps no ASCII character.
        if (norm_ambiguous or norm_utf8) and not word.isascii():
            if norm_ambiguous:
                word = self._strip_marks(normalize("NFD", word).translate(AMBIGUOUS))
            else:
                word = normalize("NFC", word)

        if norm_case:
            word = word.casefold()

        return word.strip()

    @staticmethod
    def _strip_marks(word: str) -> str:
        """
        Remove the combining marks carried by ASCII letters, such as the caron of `ř`.

        Marks carried by any other character are kept.

        Args:
            word (str): Input string.

        Returns:
            str: String in NFC form where no ASCII letter carries a combining mark.

        """
        if word.isascii():
            return word

        stripped: list[str] = []
        strip: bool = False
        for character in normalize("NFD", word):
            if not combining(character):
                strip = character.isascii() and character.isalpha()
            elif strip:
                continue

            stripped.append(character)

        return normalize("NFC", "".join(stripped))
