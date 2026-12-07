#!/usr/bin/env python
"""Run tests and output results to a file."""
import subprocess
import sys

def run_command(cmd, desc):
    print(f"\n{'='*60}")
    print(f"{desc}")
    print('='*60)
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    print(f"Exit code: {result.returncode}")
    return result.returncode

# Test 1: Module 4 tests
run_command("uv run pytest tests/test_module4.py", "TEST 1: Module 4 tests")

# Test 2: All tests
run_command("uv run pytest", "TEST 2: All tests")

# Test 3: check.py
run_command("uv run python check.py", "TEST 3: Code quality checks")
