"""Run tests and write results to file"""
import sys
import subprocess

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module3b.py", "-v"],
    capture_output=True,
    text=True,
    cwd=r"c:\Users\ASUS\Workspaces\FinnacleDesk"
)

output = result.stdout + "\n" + result.stderr

with open("test_results.txt", "w", encoding="utf-8") as f:
    f.write(output)

print("Tests completed. Results written to test_results.txt")
print("\n" + "="*60)
print(output[-2000:])  # Print last 2000 chars
