"""
01_clean_data.py
----------------
Loads the three raw CSV files, validates and cleans them,
then saves cleaned versions + a summary report to output/.
"""

import os
import pandas as pd

# ── Paths ────────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA   = os.path.join(BASE, "data")
OUTPUT = os.path.join(BASE, "output")
os.makedirs(OUTPUT, exist_ok=True)

# ── Load ─────────────────────────────────────────────────────────────────────
print("Loading raw data …")
ga   = pd.read_csv(os.path.join(DATA, "google_analytics_dummy.csv"))
gads = pd.read_csv(os.path.join(DATA, "google_ads_dummy.csv"))
fb   = pd.read_csv(os.path.join(DATA, "facebook_ads_dummy.csv"))

# ── Clean: Google Analytics ──────────────────────────────────────────────────
ga.columns = ga.columns.str.strip()
ga["Date"] = pd.to_datetime(ga["Date"])
ga["Source/Medium"] = ga["Source/Medium"].str.strip().str.lower()

# Round floats to 2dp
for col in ["Bounce Rate (%)", "Avg. Session Duration (s)", "Conversion Value ($)"]:
    ga[col] = ga[col].round(2)

ga.drop_duplicates(inplace=True)
ga.dropna(inplace=True)

# ── Clean: Google Ads ────────────────────────────────────────────────────────
gads.columns = gads.columns.str.strip()
gads["Campaign"] = gads["Campaign"].str.strip()
gads.drop_duplicates(inplace=True)
gads.dropna(inplace=True)

# ── Clean: Facebook Ads ──────────────────────────────────────────────────────
fb.columns = fb.columns.str.strip()
fb["Campaign"] = fb["Campaign"].str.strip()
fb.drop_duplicates(inplace=True)
fb.dropna(inplace=True)

# ── Save cleaned CSVs ─────────────────────────────────────────────────────────
ga.to_csv(os.path.join(OUTPUT, "ga_clean.csv"),   index=False)
gads.to_csv(os.path.join(OUTPUT, "gads_clean.csv"), index=False)
fb.to_csv(os.path.join(OUTPUT, "fb_clean.csv"),   index=False)
print("Cleaned CSVs saved to output/")

# ── Summary report ────────────────────────────────────────────────────────────
lines = []

def section(title):
    lines.append("\n" + "="*60)
    lines.append(f"  {title}")
    lines.append("="*60)

section("GOOGLE ANALYTICS – Summary")
lines.append(f"Date range  : {ga['Date'].min().date()}  →  {ga['Date'].max().date()}")
lines.append(f"Rows        : {len(ga)}")
lines.append(f"Sources     : {sorted(ga['Source/Medium'].unique().tolist())}")
lines.append(f"Total sessions       : {ga['Sessions'].sum():,}")
lines.append(f"Total conversions    : {ga['Conversions'].sum():,}")
lines.append(f"Total conv. value    : ${ga['Conversion Value ($)'].sum():,.2f}")
lines.append(f"Avg bounce rate      : {ga['Bounce Rate (%)'].mean():.2f}%")
lines.append(f"Missing values       : {ga.isnull().sum().sum()}")

section("GOOGLE ADS – Summary")
lines.append(f"Campaigns   : {gads['Campaign'].tolist()}")
lines.append(f"Total impressions    : {gads['Impressions'].sum():,}")
lines.append(f"Total clicks         : {gads['Clicks'].sum():,}")
lines.append(f"Total cost           : ${gads['Cost ($)'].sum():,.2f}")
lines.append(f"Total conversions    : {gads['Conversions'].sum():,}")
lines.append(f"Total conv. value    : ${gads['Conversion Value ($)'].sum():,.2f}")
lines.append(f"Missing values       : {gads.isnull().sum().sum()}")

section("FACEBOOK ADS – Summary")
lines.append(f"Campaigns   : {fb['Campaign'].tolist()}")
lines.append(f"Total reach          : {fb['Reach'].sum():,}")
lines.append(f"Total impressions    : {fb['Impressions'].sum():,}")
lines.append(f"Total clicks         : {fb['Clicks'].sum():,}")
lines.append(f"Total cost           : ${fb['Cost ($)'].sum():,.2f}")
lines.append(f"Total conversions    : {fb['Conversions'].sum():,}")
lines.append(f"Total conv. value    : ${fb['Conversion Value ($)'].sum():,.2f}")
lines.append(f"Missing values       : {fb.isnull().sum().sum()}")

report = "\n".join(lines)
print(report)

with open(os.path.join(OUTPUT, "data_summary.txt"), "w", encoding="utf-8") as f:
    f.write(report)

print("\n✓  data_summary.txt saved to output/")
