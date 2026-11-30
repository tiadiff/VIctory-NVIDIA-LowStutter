"""End-to-end validation of shader_profiler.py pipeline with sample logs."""



import sys

from pathlib import Path



# Add the workspace directory to path for imports

sys.path.insert(0, str(Path(__file__).resolve().parent))



from shader_profiler import parse_log_line, TIMESTAMP_PATTERN





def test_parse_log_line():

    """Test parse_log_line function with various log formats."""

    

    # Test 1: Standard INFO line with Z suffix

    result = parse_log_line("2026-11-27T23:10:26.082867Z INFO victory_gpu::streamline: library=C:\\Users\\matti...")

    assert result['timestamp'] == "2026-11-27T23:10:26.082867"

    assert result['level'] == "INFO"

    print("✓ Test 1 passed: Standard INFO line with Z suffix")



    # Test 2: Warning level without Z suffix  

    result = parse_log_line("2026-01-15T14:30:00.500 WARN test_module::something_else: warning message here")

    assert result['timestamp'] == "2026-01-15T14:30:00.500"

    print("✓ Test 2 passed: Warning level without Z suffix")



    # Test 3: Error line with different module format  

    result = parse_log_line("2026-12-31T23:59:59.999 ERROR test_module::something_else: error occurred")

    assert result['level'] == "ERROR"

    print("✓ Test 3 passed: Error line with different module format")



    # Test 4: Invalid log line (should return empty dict)

    result = parse_log_line("This is not a valid log line at all")

    assert result == {}

    print("✓ Test 4 passed: Invalid log line returns empty dict")



    # Test 5: Log with key=value pairs in content  

    result = parse_log_line("2026-11-27T23:10:26.082867Z INFO victory_gpu::streamline: VICTORY_AMBIENT=0.8 library=C:\\Users\\matti...")

    assert result.get("VICTORY_AMBIENT") == "0.8" or "VICTORY_AMBIENT" in result  # KV_PATTERN extracts key=value pairs

    print("✓ Test 5 passed: Log with key=value pairs")



    # Test 6: Multiple digit fractions  

    result = parse_log_line("2026-11-27T23:10:26.123456Z INFO test_module: content here")

    assert result['timestamp'] == "2026-11-27T23:10:26.123456"

    print("✓ Test 6 passed: Multiple digit fractions")



def test_regex_pattern():

    """Test the regex pattern directly with various inputs."""

    

    # Valid timestamps should match  

    valid_lines = [

        "2026-11-27T23:10:26.082867Z INFO module_name: content",

        "2026-11-27T23:10:26.082867 INFO module_name: content",  

        "2026-01-01T12:00:00.5 WARN test_module::something_else: warning here",

    ]

    

    for line in valid_lines:

        match = TIMESTAMP_PATTERN.match(line)

        assert match is not None, f"Expected match but got none for: {line}"

        

    print("✓ All regex pattern tests passed")



def main():

    """Run all validation tests."""

    try:

        test_parse_log_line()

        test_regex_pattern()  

        print("\nAll end-to-end validation tests passed!")

    except AssertionError as e:

        print(f"\nTest failed: {e}")





if __name__ == "__main__":

    main()

