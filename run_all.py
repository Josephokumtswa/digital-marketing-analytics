"""
run_all.py
----------
Runs the full pipeline in order:
  1. Clean & summarise data
  2. Answer all 17 analysis questions
  3. Generate charts
  4. Build HTML dashboard
"""

import subprocess
import sys
import os

BASE    = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(BASE, "scripts")

steps = [
    ("01_clean_data.py",      "Cleaning & summarising data"),
    ("02_analysis.py",        "Running analysis (17 questions)"),
    ("03_visualizations.py",  "Generating charts"),
    ("04_dashboard.py",       "Building HTML dashboard"),
]

print("=" * 60)
print("  Digital Marketing Analytics – Full Pipeline")
print("=" * 60)

for filename, description in steps:
    path = os.path.join(SCRIPTS, filename)
    print(f"\n▶  {description} …")
    result = subprocess.run([sys.executable, path], capture_output=False)
    if result.returncode != 0:
        print(f"\n✗  Failed at {filename}. Aborting.")
        sys.exit(1)

print("\n" + "=" * 60)
print("  ✓  Pipeline complete!")
print("  Output files:")
print("    output/data_summary.txt")
print("    output/analysis_report.txt")
print("    output/charts/  (16 PNG charts)")
print("    output/dashboard.html")
print("=" * 60)
