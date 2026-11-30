"""Unit tests for TIMESTAMP_PATTERN regex in shader_profiler.py.

Covers edge cases: timestamps with/without Z suffix, with/without colon separator,
varying whitespace, and invalid formats that should not match.
"""
import re
import sys
from pathlib import Path
import unittest

# Import the pattern from shader_profiler
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shader_profiler import TIMESTAMP_PATTERN


def make_log_line(timestamp, level="INFO", module="test_module", content="some content"):
    """Helper to construct a log line with given components."""
    return f"{timestamp} {level} {module}: {content}"


class TestTIMESTPattern(unittest.TestCase):
    """Tests for the TIMESTAMP_PATTERN regex in shader_profiler.py."""

    def test_valid_timestamp_with_z(self):
        """Test timestamp with Z suffix matches correctly."""
        line = make_log_line("2026-11-27T23:10:26.082867Z")
        match = TIMESTAMP_PATTERN.match(line)
        self.assertIsNotNone(match, "Should match timestamp with Z suffix")
        groups = match.groups()
        self.assertEqual(groups[0], "2026-11-27T23:10:26.082867")
        self.assertEqual(groups[1], "INFO")
        # Module name captured includes the colon if present in input line (make_log_line adds ": {content}")
        self.assertEqual(groups[2], "test_module:")

    def test_valid_timestamp_without_z(self):
        """Test timestamp without Z suffix matches correctly."""
        line = make_log_line("2026-11-27T23:10:26.082867")
        match = TIMESTAMP_PATTERN.match(line)
        self.assertIsNotNone(match, "Should match timestamp without Z suffix")
        groups = match.groups()
        self.assertEqual(groups[0], "2026-11-27T23:10:26.082867")
        self.assertEqual(groups[1], "INFO")

    def test_timestamp_with_different_levels(self):
        """Test all log levels (INFO, WARN, ERROR) are recognized."""
        for level in ["INFO", "WARN", "ERROR"]:
            line = make_log_line("2026-01-01T12:00:00.000000", level=level)
            match = TIMESTAMP_PATTERN.match(line)
            self.assertIsNotNone(match, f"Should match {level} log level")
            self.assertEqual(match.groups()[1], level)

    def test_timestamp_with_module_no_colon(self):
        """Test module name without colon separator."""
        line = make_log_line("2026-01-01T12:00:00.000000", level="INFO", module="victory_gpu::streamline")
        match = TIMESTAMP_PATTERN.match(line)
        self.assertIsNotNone(match, "Should match module without colon")

    def test_timestamp_with_module_with_colon(self):
        """Test module name with colon separator."""
        line = make_log_line("2026-01-01T12:00:00.000000", level="INFO", module="victory_gpu::streamline:")
        match = TIMESTAMP_PATTERN.match(line)
        self.assertIsNotNone(match, "Should match module with colon")

    def test_timestamp_with_extra_whitespace(self):
        """Test timestamp with extra whitespace between components."""
        line = f"2026-01-01T12:00:00.000000Z   INFO   victory_gpu::streamline:   some content"
        match = TIMESTAMP_PATTERN.match(line)
        self.assertIsNotNone(match, "Should handle extra whitespace")

    def test_timestamp_with_single_digit_fraction(self):
        """Test timestamp with single digit fraction."""
        line = make_log_line("2026-11-27T23:10:26.1")
        match = TIMESTAMP_PATTERN.match(line)
        self.assertIsNotNone(match, "Should match timestamp with single digit fraction")

    def test_timestamp_with_multiple_digits(self):
        """Test timestamp with multiple digits in fraction."""
        line = make_log_line("2026-11-27T23:10:26.123456789")
        match = TIMESTAMP_PATTERN.match(line)
        self.assertIsNotNone(match, "Should match timestamp with multiple digit fractions")

    def test_invalid_timestamp_format(self):
        """Test that completely invalid formats do not match."""
        invalid_lines = [
            "This is not a valid log line at all",
            "random text without any timestamp format",
            "2026/11/27 23:10:26.082867Z INFO test_module: content",  # Wrong separator format (slashes)
        ]
        for line in invalid_lines:
            match = TIMESTAMP_PATTERN.match(line)
            self.assertIsNone(match, f"Should not match invalid format: {line}")

    def test_parse_log_line_function(self):
        """Test the parse_log_line function with valid log lines."""
        from shader_profiler import parse_log_line
        
        # Test with Z suffix
        result = parse_log_line("2026-11-27T23:10:26.082867Z INFO victory_gpu::streamline: library=C:\\Users\\matti...")
        self.assertIsNotNone(result)
        self.assertEqual(result['timestamp'], "2026-11-27T23:10:26.082867")
        self.assertEqual(result['level'], "INFO")
        
        # Test without Z suffix
        result = parse_log_line("2026-11-27T23:10:26.082867 INFO victory_gpu::streamline: library=C:\\Users\\matti...")
        self.assertIsNotNone(result)
        self.assertEqual(result['timestamp'], "2026-11-27T23:10:26.082867")

    def test_parse_log_line_invalid(self):
        """Test parse_log_line with invalid log lines returns empty dict."""
        from shader_profiler import parse_log_line
        
        result = parse_log_line("This is not a valid log line")
        self.assertEqual(result, {})


if __name__ == "__main__":
    unittest.main()