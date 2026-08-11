import unittest
import argparse
from cli import parse_size, parse_orientation, parse_original_mode


class TestCLIArgumentParsing(unittest.TestCase):
    def test_case_insensitive_size_parser(self):
        self.assertEqual(parse_size("a4"), "A4")
        self.assertEqual(parse_size("A4"), "A4")
        self.assertEqual(parse_size("letter"), "Letter")
        self.assertEqual(parse_size("LEGAL"), "Legal")
        self.assertEqual(parse_size("original"), "Original")

        with self.assertRaises(argparse.ArgumentTypeError):
            parse_size("invalid_size")

    def test_case_insensitive_orientation_parser(self):
        self.assertEqual(parse_orientation("portrait"), "Portrait")
        self.assertEqual(parse_orientation("PORTRAIT"), "Portrait")
        self.assertEqual(parse_orientation("landscape"), "Landscape")

        with self.assertRaises(argparse.ArgumentTypeError):
            parse_orientation("invalid_ori")

    def test_case_insensitive_original_mode_parser(self):
        self.assertEqual(parse_original_mode("fit_width"), "fit_width")
        self.assertEqual(parse_original_mode("FIT_WIDTH"), "fit_width")
        self.assertEqual(parse_original_mode("max_1920"), "max_1920")
        self.assertEqual(parse_original_mode("raw"), "raw")

        with self.assertRaises(argparse.ArgumentTypeError):
            parse_original_mode("invalid_mode")


if __name__ == "__main__":
    unittest.main()
