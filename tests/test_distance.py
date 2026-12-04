import unittest

from pyjarowinkler import JaroDistanceError, distance

__author__ = "Jean-Bernard Ratte - jean.bernard.ratte@unary.ca"


class TestDistance(unittest.TestCase):
    def test_get_prefix_no_prefix(self) -> None:
        self.assertEqual(distance._get_prefix("1234", "9876"), 0)

    def test_get_prefix_zero_length(self) -> None:
        self.assertEqual(distance._get_prefix("", ""), 0)

    def test_get_prefix_small_length(self) -> None:
        self.assertEqual(distance._get_prefix("aa", "aaaaa"), 2)

    def test_get_prefix_long_length(self) -> None:
        self.assertEqual(distance._get_prefix("123456", "123456789"), 4)

    def test_get_prefix_full_prefix(self) -> None:
        self.assertEqual(distance._get_prefix("vache", "vacheron"), 4)

    def test_get_prefix_partial_prefix(self) -> None:
        self.assertEqual(distance._get_prefix("vache", "vagabon"), 2)

    def test_similarity_window_excludes_far_character(self) -> None:
        # The window reaches 6 // 2 - 1 = 2 positions on either side: 'a' at index 3 is out of it.
        self.assertEqual(distance._similarity("abcdef", "xxxaxx"), 0.0)

    def test_similarity_window_includes_near_character(self) -> None:
        self.assertAlmostEqual(distance._similarity("abcdef", "xxaxxx"), (1 / 6 + 1 / 6 + 1) / 3)

    def test_similarity_window_is_empty_for_two_characters(self) -> None:
        self.assertEqual(distance._similarity("ab", "ba"), 0.0)

    def test_similarity_one_transposition(self) -> None:
        self.assertAlmostEqual(distance._similarity("abcd", "abdc"), (1 + 1 + 3 / 4) / 3)

    def test_similarity_no_transposition(self) -> None:
        self.assertAlmostEqual(distance._similarity("2700", "27000"), (1 + 4 / 5 + 1) / 3)

    def test_similarity_character_matches_once(self) -> None:
        # Only one 'a' of the first string finds a partner.
        self.assertAlmostEqual(distance._similarity("aa", "ab"), (1 / 2 + 1 / 2 + 1) / 3)

    def test_similarity_repeated_character_skips_matched(self) -> None:
        # The second 'a' must match the second 'a' of the other string, not the first again.
        self.assertAlmostEqual(distance._similarity("aab", "aax"), (2 / 3 + 2 / 3 + 1) / 3)

    def test_similarity_repeated_character_behind_window(self) -> None:
        # Seven 'a' match, the eighth has no partner left inside its window.
        self.assertAlmostEqual(distance._similarity("xaaaaaaaa", "aaaaaaaxx"), (7 / 9 + 7 / 9 + 1) / 3)

    def test_similarity_non_bmp_characters(self) -> None:
        self.assertAlmostEqual(distance._similarity("a\U0001f600b", "a\U0001f600c"), (2 / 3 + 2 / 3 + 1) / 3)

    def test_get_jaro_winkler_similarity_empty(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("", ""), 1.0)

    def test_get_jaro_winkler_similarity_equal(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("foo", "foo"), 1.0)

    def test_get_jaro_winkler_similarity_half_empty(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("", "a"), 0.0)

    def test_get_jaro_winkler_similarity_half_empty_reversed(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("aaapppp", ""), 0.0)

    def test_get_jaro_winkler_similarity_zero_similarity(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("fly", "ant"), 0.0)

    def test_get_jaro_winkler_similarity_zero_similarity_long(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("hippo", "zzzzzzzz"), 0.0)

    def test_get_jaro_winkler_similarity_martha(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("MARTHA", "MARHTA"), 0.96)

    def test_get_jaro_winkler_similarity_dwayne(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("DWAYNE", "DUANE"), 0.84)

    def test_get_jaro_winkler_similarity_dixon(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("DIXON", "DICKSONX"), 0.81)

    def test_get_jaro_winkler_similarity_75000(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("75000", "75020", decimals=3), 0.907)

    def test_get_jaro_winkler_similarity_elephant(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("elephant", "hippo"), 0.44)

    def test_get_jaro_winkler_similarity_hippo(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("hippo", "elephant"), 0.44)

    def test_get_jaro_winkler_similarity_pennsylvania(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("PENNSYLVANIA", "PENNCISYLVNIA", decimals=2), 0.90)

    def test_get_jaro_winkler_similarity_frog(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("frog", "fog", decimals=3), 0.925)

    def test_get_jaro_winkler_similarity_hello(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("hello", "hallo"), 0.88)

    def test_get_jaro_winkler_similarity_abc_corporation(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("ABC Corporation", "ABC Corp"), 0.91)

    def test_get_jaro_winkler_similarity_apple(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("apple", "applet"), 0.97)

    def test_get_jaro_similarity_jake(self) -> None:
        self.assertEqual(distance.get_jaro_similarity("jake", "joe"), 0.72)

    def test_get_jaro_similarity_amy(self) -> None:
        self.assertEqual(distance.get_jaro_similarity("amy", "mary"), 0.81)

    def test_get_jaro_similarity_hello_no_change(self) -> None:
        self.assertEqual(distance.get_jaro_similarity("hello", "Haloa", norm_case=False), 0.6)

    def test_get_jaro_similarity_hello_changed(self) -> None:
        self.assertEqual(distance.get_jaro_similarity("hello", "HaLoA", norm_case=True), 0.73)

    def test_get_jaro_faremviel(self) -> None:
        self.assertEqual(distance.get_jaro_distance("faremviel", "farmville"), 0.12)

    def test_get_jaro_similarity_faremviel(self) -> None:
        self.assertEqual(distance.get_jaro_similarity("faremviel", "farmville"), 0.88)

    def test_get_jaro_winkler_similarity_unicode_normalization(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("café", "cafe\u0301", norm_utf8=True), 1.0)

    def test_get_jaro_winkler_similarity_zero_width(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_similarity("pay\u200bpal", "paypal", norm_ambiguous=True), 1.0)

    def test_get_jaro_similarity_homoglyph_with_diacritic(self) -> None:
        self.assertEqual(distance.get_jaro_similarity("\u03bf\u0301", "\u00f3", norm_ambiguous=True), 1.0)
        self.assertEqual(distance.get_jaro_similarity("\u03cc", "\u00f3", norm_ambiguous=True), 1.0)

    def test_get_jaro_winkler_distance_equal(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_distance("foo", "foo"), 0.0)

    def test_get_jaro_winkler_distance_zero_similarity(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_distance("fly", "ant"), 1.0)

    def test_get_jaro_winkler_distance_martha(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_distance("MARTHA", "MARHTA"), 0.04)

    def test_get_jaro_winkler_distance_dwayne(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_distance("DWAYNE", "DUANE"), 0.16)

    def test_get_jaro_winkler_distance_dixon(self) -> None:
        self.assertEqual(distance.get_jaro_winkler_distance("DIXON", "DICKSONX"), 0.19)

    def test_get_jaro_similarity_non_string(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_similarity(123, "abc")  # type: ignore

    def test_get_jaro_distance_non_string(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_distance(123, "abc")  # type: ignore

    def test_get_jaro_winkler_similarity_non_string(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_winkler_similarity(123, "abc")  # type: ignore

    def test_get_jaro_winkler_distance_non_string(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_winkler_distance(123, "abc")  # type: ignore

    def test_non_string_error_message(self) -> None:
        for function in (
            distance.get_jaro_similarity,
            distance.get_jaro_distance,
            distance.get_jaro_winkler_similarity,
            distance.get_jaro_winkler_distance,
        ):
            with self.subTest(function=function.__name__):
                with self.assertRaises(JaroDistanceError) as context:
                    function(123, "abc")  # type: ignore
                self.assertEqual(str(context.exception), "Argument must be a string.")

    def test_get_jaro_winkler_similarity_scaling_too_high(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_winkler_similarity("foo", "bar", scaling=0.3)

    def test_get_jaro_winkler_similarity_scaling_negative(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_winkler_similarity("foo", "bar", scaling=-0.1)

    def test_get_jaro_winkler_similarity_scaling_zero(self) -> None:
        self.assertIsInstance(distance.get_jaro_winkler_similarity("foo", "bar", scaling=0.0), float)

    def test_get_jaro_winkler_similarity_scaling_max(self) -> None:
        self.assertIsInstance(distance.get_jaro_winkler_similarity("foo", "bar", scaling=0.25), float)

    def test_get_jaro_winkler_distance_scaling_too_high(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_winkler_distance("foo", "bar", scaling=0.3)

    def test_get_jaro_winkler_distance_scaling_negative(self) -> None:
        with self.assertRaises(JaroDistanceError):
            distance.get_jaro_winkler_distance("foo", "bar", scaling=-0.1)


if __name__ == "__main__":
    unittest.main()
