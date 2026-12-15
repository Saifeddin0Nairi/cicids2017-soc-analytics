"""Rebuild the project report: redraw every figure, then print report.html to PDF.

    python report/source/build.py

Needs pillow and playwright (then: python -m playwright install chromium).
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent

for script in sorted((HERE / "figures").glob("fig_*.py")):
    print("drawing", script.name)
    subprocess.run([sys.executable, script.name], cwd=script.parent, check=True)

pdf = HERE.parent / "CICIDS2017_SOC_Analytics_Report.pdf"
subprocess.run([sys.executable, "render.py", "report.html", str(pdf)], cwd=HERE, check=True)
print("written", pdf)
