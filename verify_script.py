"""Verify TIMESTAMP_PATTERN regex captures correctly."""

import re
from shader_profiler import TIMESTAMP_PATTERN


def main():
    # Define test samples - all properly quoted with double quotes
    test_cases = [
        ("2026-11-27T23:10:26.082867Z INFO victory_gpu::streamline: library=C:\\Users\\matti...", "With Z suffix"),
        ("2026-11-27T23:10:26.082867 INFO victory_gpu::streamline: library=C:\\Users\\matti", "Without Z suffix"),
        ("2026-01-01T12:00:00.000000 WARN test_module: content", "WARN level with colon"),
        ("2026-01-01T12:00:00.000000 ERROR test_module content", "ERROR level without colon"),
        ("2026-11-27T23:10:26.1 INFO victory_gpu::streamline: library=test", "Single digit fraction"),
        ("2026-11-27T23:10:26.123456789 INFO victory_gpu::streamline: library=test", "Multiple digit fraction")
    ]

    print("TIMESTAMP_PATTERN:", repr(TIMESTAMP_PATTERN))
    print()
    
    for line, desc in test_cases:
        match = TIMESTAMP_PATTERN.match(line)
        if match:
            groups = match.groups()
            print(f"{desc}: MATCH - timestamp={groups[0]}, level={groups[1]}, module={groups[2]}")
        else:
            print(f"{desc}: NO MATCH")


if __name__ == "__main__":
    main()
