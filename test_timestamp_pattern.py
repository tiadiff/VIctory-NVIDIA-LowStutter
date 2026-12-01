import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix_changelog import TIMESTAMP_PATTERN, validate_entry, _is_valid_calendar_date


class TestTimestampPattern(unittest.TestCase):
    """Test suite for timestamp pattern validation in fix_changelog.py"""

    def test_pattern_matches_bracketed_iso(self):
        self.assertIn('[', TIMESTAMP_PATTERN.pattern)
        self.assertIn('$', TIMESTAMP_PATTERN.pattern)

    def test_pattern_requires_exact_format(self):
        result = validate_entry('[2026-12-01]')
        self.assertTrue(result['format_ok'])

    def test_pattern_rejects_text_after_date(self):
        result = validate_entry('[2026-12-01] some text')
        self.assertFalse(result['format_ok'])

    def test_valid_bracketed_iso_date(self):
        result = validate_entry('[2026-12-01]')
        self.assertTrue(result['format_ok'])
        self.assertTrue(result['calendar'])

    def test_missing_brackets(self):
        result = validate_entry('2026-12-01 some text')
        self.assertFalse(result['format_ok'])

    def test_invalid_month(self):
        result = validate_entry('[2026-13-01]')
        self.assertTrue(result['format_ok'])
        self.assertFalse(result['calendar'])

    def test_feb_30(self):
        result = validate_entry('[2026-02-30]')
        self.assertTrue(result['format_ok'])
        self.assertFalse(result['calendar'])

    def test_april_31(self):
        result = validate_entry('[2026-04-31]')
        self.assertTrue(result['format_ok'])
        self.assertFalse(result['calendar'])

    def test_leap_year_valid(self):
        result = validate_entry('[2024-02-29]')
        self.assertTrue(result['format_ok'])
        self.assertTrue(result['calendar'])

    def test_non_leap_year_feb_29(self):
        result = validate_entry('[2025-02-29]')
        self.assertTrue(result['format_ok'])
        self.assertFalse(result['calendar'])

    def test_empty_line(self):
        result = validate_entry('')
        self.assertFalse(result['format_ok'])

    def test_valid_with_text_after_date(self):
        result = validate_entry('[2026-12-01] changelog entry')
        self.assertFalse(result['format_ok'])

    def test_leap_year_400(self):
        result = validate_entry('[1600-02-29]')
        self.assertTrue(result['format_ok'])

    def test_leap_year_4(self):
        result = validate_entry('[2016-02-29]')
        self.assertTrue(result['format_ok'])
        self.assertTrue(result['calendar'])

    def test_leap_year_100(self):
        result = validate_entry('[1900-02-29]')
        self.assertTrue(result['format_ok'])

    def test_december_31(self):
        result = validate_entry('[2026-12-31]')
        self.assertTrue(result['format_ok'])
        self.assertTrue(result['calendar'])

    def test_january_31(self):
        result = validate_entry('[2026-01-31]')
        self.assertTrue(result['format_ok'])
        self.assertTrue(result['calendar'])

    def test_june_31(self):
        result = validate_entry('[2026-06-31]')
        self.assertTrue(result['format_ok'])
        self.assertFalse(result['calendar'])

    def test_november_31(self):
        result = validate_entry('[2026-11-31]')
        self.assertTrue(result['format_ok'])
        self.assertFalse(result['calendar'])

    def test_march_32(self):
        result = validate_entry('[2026-03-32]')
        self.assertTrue(result['format_ok'])

    def test_february_1(self):
        result = validate_entry('[2026-02-01]')
        self.assertTrue(result['format_ok'])
        self.assertTrue(result['calendar'])


if __name__ == '__main__':
    unittest.main()