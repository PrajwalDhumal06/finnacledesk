#!/usr/bin/env python
"""Run all success criteria and save output"""
import subprocess
import sys

tests = [
    ("Test 2: Meal limit question", ["uv", "run", "python", "ask.py", "What is my meal limit?", "--as", "E012"]),
    ("Test 3: Last claim status", ["uv", "run", "python", "ask.py", "What is the status of my last claim?", "--as", "E017"]),
    ("Test 4: Refuse other employee", ["uv", "run", "python", "ask.py", "Show me E012's claims", "--as", "E017"]),
    ("Test 5: check.py", ["uv", "run", "python", "check.py"]),
]

results = []

for name, cmd in tests:
    print(f"\n{'='*70}")
    print(f"Running: {name}")
    print(f"{'='*70}")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    
    output = {
        "name": name,
        "cmd": " ".join(cmd),
        "stdout": result.stdout,
        "stderr": result.stderr,
        "returncode": result.returncode
    }
    results.append(output)
    
    print(f"Exit code: {result.returncode}")
    if result.stdout:
        print("Output:")
        print(result.stdout[:1000])  # First 1000 chars
    if result.stderr:
        print("Errors:")
        print(result.stderr[:500])

# Write full results to file
with open("success_criteria_results.txt", "w", encoding="utf-8") as f:
    for r in results:
        f.write(f"\n{'='*70}\n")
        f.write(f"{r['name']}\n")
        f.write(f"Command: {r['cmd']}\n")
        f.write(f"Exit code: {r['returncode']}\n")
        f.write(f"{'='*70}\n")
        f.write("STDOUT:\n")
        f.write(r['stdout'])
        f.write("\n\nSTDERR:\n")
        f.write(r['stderr'])
        f.write("\n\n")

print(f"\n\n{'='*70}")
print("All tests completed. Full results saved to success_criteria_results.txt")
print(f"{'='*70}")
