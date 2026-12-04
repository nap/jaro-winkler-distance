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
                normalized using NFC form first, as the glyph table maps composed characters,
                then the diacritics carried by ASCII letters are removed.

        Returns:
            str: Sanitized string.

        """
        if not isinstance(word, str):
            raise ValueError("Argument must be a string.")

        word = word.strip()

        if norm_utf8 or norm_ambiguous:
            word = normalize("NFC", word)

        if norm_ambiguous:
            word = self._strip_marks(word.translate(AMBIGUOUS))

        if norm_case:
            word = word.casefold()

        return word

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
