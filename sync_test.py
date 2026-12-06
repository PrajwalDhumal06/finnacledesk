import os
import sys

os.chdir(r"c:\Users\ASUS\Workspaces\FinnacleDesk")
sys.exit(os.system("uv run pytest tests/test_module3b.py -v"))
