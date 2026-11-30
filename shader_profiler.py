"""Minimal Shader Profiler for VIctory-NVIDIA

Captures compilation times, cache hit/miss rates at runtime without modifying game code.

Usage: python shader_profiler.py --attach-process <pid_or_name> or run as module: python -m shader_profiler
"""

import re
import argparse
import os
import sys
from pathlib import Path


# Use raw string for Windows path to avoid backslash escaping issues
LOGS_DIR = r"C:\Users\matti\AppData\Local\VIctory\logs"

# Regex patterns for parsing log format
# Matches lines like: "2026-11-27T23:10:26.082867Z  INFO victory_gpu::streamline: library=C:\Users\matti\..."
TIMESTAMP_PATTERN = re.compile(r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+)Z?\s+(INFO|WARN|ERROR)\s+(\S+):?\s*(.*)')

# Matches key=value pairs from header lines (e.g., VICTORY_AMBIENT=0.8)
KV_PATTERN = re.compile(r'(?:^|\s)(VICTORY_(?:[A-Z_]+))=(\S+)')

# Matches library path in log entries
LIBRARY_PATTERN = re.compile(r'library=([^\\]+)')

# Matches dlss, framegen, mode, preset values
DLSS_PATTERN = re.compile(r'dlss=(true|false)')
FRAMEGEN_PATTERN = re.compile(r'framegen=(true|false)')
MODE_PATTERN = re.compile(r'mode="(\w+)"')
PRESET_PATTERN = re.compile(r'preset=(\d+)')


def read_logs(log_dir: str) -> list[str]:
    """Read all .log files from the given directory and return a list of log lines."""
    logs_dir_path = Path(log_dir)
    if not logs_dir_path.exists():
        print(f"Error: Log directory '{log_dir}' does not exist.")
        return []

    log_files = [f for f in os.listdir(logs_dir_path) if f.endswith('.log')]
    if not log_files:
        print("Warning: No .log files found in the directory.")
        return []

    all_lines = []
    for file_name in log_files:
        with open(os.path.join(logs_dir_path, file_name), 'r') as f:
            lines = f.readlines()
            all_lines.extend(lines)

    print(f"Read {len(all_lines)} lines from {len(log_files)} log files.")
    return all_lines


def parse_log_line(line: str) -> dict:
    """Parse a single log line and extract key metrics."""
    result = {}
    # Strip ANSI escape sequences before regex matching (terminal formatting codes)
    clean_line = re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '', line)
    timestamp_match = TIMESTAMP_PATTERN.match(clean_line)
    if timestamp_match:
        timestamp, level, module, content = timestamp_match.groups()
        result['timestamp'] = timestamp
        result['level'] = level
        result['module'] = module
        result['content'] = content

        # Extract key=value pairs from the content
        kv_matches = KV_PATTERN.findall(content)
        for key, value in kv_matches:
            result[key] = value

    return result


def parse_all_logs(logs_dir: str) -> list[dict]:
    """Parse all log lines and return a list of parsed results."""
    logs_lines = read_logs(logs_dir)
    if not logs_lines:
        print("No log data to parse.")
        return []

    parsed_results = [parse_log_line(line) for line in logs_lines]
    return parsed_results


def attach_process(pid_or_name: str) -> None:
    """Attach to a running process and capture shader compilation metrics."""
    print(f"Attaching to process: {pid_or_name}")
    # Placeholder for actual process attachment logic
    # In a real implementation, this would use ctypes or similar to inject into the target process


def main():
    parser = argparse.ArgumentParser(description="Shader Profiler for VIctory-NVIDIA")
    parser.add_argument("--attach-process", type=str, help="PID or name of process to attach to")
    args = parser.parse_args()

    if args.attach_process:
        attach_process(args.attach_process)
    else:
        parsed_logs = parse_all_logs(LOGS_DIR)
        for result in parsed_logs:
            print(result)


if __name__ == "__main__":
    main()
