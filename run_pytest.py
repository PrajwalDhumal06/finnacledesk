import subprocess
import sys

result = subprocess.run(
    ["uv", "run", "pytest", "tests/test_module3b.py", "-v", "--tb=short"],
    capture_output=True,
    text=True
)

# Write to file
with open("pytest_output.txt", "w", encoding="utf-8") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write(f"\n\nReturn code: {result.returncode}")

# Print summary
lines = result.stdout.split("\n")
print("Test run completed. Last 40 lines:")
for line in lines[-40:]:
    print(line)
