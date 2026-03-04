"""
03_visualizations.py
--------------------
Generates all charts for the case study and saves them
to output/charts/ as PNG files.
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

BASE    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT  = os.path.join(BASE, "output")
CHARTS  = os.path.join(OUTPUT, "charts")
os.makedirs(CHARTS, exist_ok=True)

ga   = pd.read_csv(os.path.join(OUTPUT, "ga_clean.csv"),   parse_dates=["Date"])
gads = pd.read_csv(os.path.join(OUTPUT, "gads_clean.csv"))
fb   = pd.read_csv(os.path.join(OUTPUT, "fb_clean.csv"))

# ── Derived metrics ───────────────────────────────────────────────────────────
ga_agg = ga.groupby("Source/Medium").agg(
    Sessions       = ("Sessions",              "sum"),
    Conversions    = ("Conversions",           "sum"),
    Conv_Value     = ("Conversion Value ($)",  "sum"),
    Bounce_Rate    = ("Bounce Rate (%)",        "mean"),
).reset_index()
ga_agg["Conv_Rate"] = (ga_agg["Conversions"] / ga_agg["Sessions"] * 100).round(2)

gads["CPC"]   = (gads["Cost ($)"] / gads["Clicks"]).round(2)
gads["CPA"]   = (gads["Cost ($)"] / gads["Conversions"]).round(2)
gads["ROI_%"] = ((gads["Conversion Value ($)"] - gads["Cost ($)"]) /
                  gads["Cost ($)"] * 100).round(2)

fb["CPA"]             = (fb["Cost ($)"] / fb["Conversions"]).round(2)
fb["Conv_Value_per_$"]= (fb["Conversion Value ($)"] / fb["Cost ($)"]).round(2)
fb["ROI_%"]           = ((fb["Conversion Value ($)"] - fb["Cost ($)"]) /
                          fb["Cost ($)"] * 100).round(2)

# ── Colour palette ────────────────────────────────────────────────────────────
PALETTE_GA   = ["#4285F4","#EA4335","#FBBC05","#34A853"]
PALETTE_GADS = ["#4285F4","#EA4335","#FBBC05"]
PALETTE_FB   = ["#1877F2","#42B72A","#F02849"]
PALETTE_CMP  = ["#4285F4","#1877F2"]

sns.set_theme(style="whitegrid", font_scale=1.05)

def save(fig, name):
    path = os.path.join(CHARTS, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  ✓ {name}")

print("Generating charts …\n")

# ── 1. Sessions by source ─────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(ga_agg["Source/Medium"], ga_agg["Sessions"], color=PALETTE_GA, edgecolor="white")
ax.bar_label(bars, fmt="{:,.0f}", padding=4, fontsize=9)
ax.set_title("Total Sessions by Traffic Source", fontsize=13, fontweight="bold")
ax.set_xlabel("Source / Medium"); ax.set_ylabel("Sessions")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"{x:,.0f}"))
plt.xticks(rotation=15, ha="right")
save(fig, "01_sessions_by_source.png")

# ── 2. Bounce rate by source ──────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
sorted_br = ga_agg.sort_values("Bounce_Rate")
bars = ax.barh(sorted_br["Source/Medium"], sorted_br["Bounce_Rate"],
               color=PALETTE_GA[::-1], edgecolor="white")
ax.bar_label(bars, fmt="{:.1f}%", padding=4, fontsize=9)
ax.set_title("Average Bounce Rate by Traffic Source (lower = better)", fontsize=13, fontweight="bold")
ax.set_xlabel("Bounce Rate (%)")
ax.set_xlim(0, sorted_br["Bounce_Rate"].max() * 1.15)
save(fig, "02_bounce_rate_by_source.png")

# ── 3. Conversion value by source ────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 5))
sorted_cv = ga_agg.sort_values("Conv_Value", ascending=False)
wedges, texts, autotexts = ax.pie(
    sorted_cv["Conv_Value"],
    labels=sorted_cv["Source/Medium"],
    autopct="%1.1f%%", startangle=140,
    colors=PALETTE_GA, pctdistance=0.75,
    wedgeprops=dict(edgecolor="white", linewidth=2))
for t in autotexts: t.set_fontsize(9)
ax.set_title("Total Conversion Value by Source ($)", fontsize=13, fontweight="bold")
save(fig, "03_conversion_value_by_source.png")

# ── 4. Conversion rate by source ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
sorted_cr = ga_agg.sort_values("Conv_Rate", ascending=False)
bars = ax.bar(sorted_cr["Source/Medium"], sorted_cr["Conv_Rate"],
              color=PALETTE_GA, edgecolor="white")
ax.bar_label(bars, fmt="{:.2f}%", padding=4, fontsize=9)
ax.set_title("Conversion Rate by Traffic Source", fontsize=13, fontweight="bold")
ax.set_xlabel("Source / Medium"); ax.set_ylabel("Conversion Rate (%)")
plt.xticks(rotation=15, ha="right")
save(fig, "04_conversion_rate_by_source.png")

# ── 5. Sessions over time (line chart) ───────────────────────────────────────
ga_time = ga.groupby(["Date","Source/Medium"])["Sessions"].sum().reset_index()
sources = ga_time["Source/Medium"].unique()
fig, ax = plt.subplots(figsize=(11, 5))
for src, color in zip(sources, PALETTE_GA):
    d = ga_time[ga_time["Source/Medium"] == src]
    ax.plot(d["Date"], d["Sessions"], label=src, color=color, linewidth=1.8)
ax.set_title("Daily Sessions by Source (30-Day Trend)", fontsize=13, fontweight="bold")
ax.set_xlabel("Date"); ax.set_ylabel("Sessions")
ax.legend(title="Source/Medium", fontsize=9)
fig.autofmt_xdate()
save(fig, "05_sessions_over_time.png")

# ── 6. Google Ads – CTR comparison ───────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(gads["Campaign"], gads["CTR (%)"], color=PALETTE_GADS, edgecolor="white")
ax.bar_label(bars, fmt="{:.2f}%", padding=4, fontsize=9)
ax.set_title("Google Ads: CTR (%) by Campaign", fontsize=13, fontweight="bold")
ax.set_ylabel("CTR (%)")
plt.xticks(rotation=10, ha="right")
save(fig, "06_gads_ctr.png")

# ── 7. Google Ads – CPC, CPA side-by-side ────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, col, label, color in zip(
        axes,
        ["CPC","CPA"],
        ["Cost per Click ($)","Cost per Acquisition ($)"],
        [PALETTE_GADS, PALETTE_GADS]):
    bars = ax.bar(gads["Campaign"], gads[col], color=color, edgecolor="white")
    ax.bar_label(bars, fmt="${:.2f}", padding=4, fontsize=9)
    ax.set_title(f"Google Ads: {label}", fontsize=11, fontweight="bold")
    ax.set_ylabel(label)
    ax.tick_params(axis="x", rotation=12)
plt.suptitle("Google Ads Efficiency Metrics", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
save(fig, "07_gads_cpc_cpa.png")

# ── 8. Google Ads – ROI ───────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
colors = ["#34A853" if r > 0 else "#EA4335" for r in gads["ROI_%"]]
bars = ax.bar(gads["Campaign"], gads["ROI_%"], color=colors, edgecolor="white")
ax.bar_label(bars, fmt="{:.1f}%", padding=4, fontsize=9)
ax.axhline(0, color="grey", linewidth=0.8, linestyle="--")
ax.set_title("Google Ads: ROI (%) by Campaign", fontsize=13, fontweight="bold")
ax.set_ylabel("ROI (%)")
plt.xticks(rotation=10, ha="right")
save(fig, "08_gads_roi.png")

# ── 9. Facebook Ads – CTR ────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(fb["Campaign"], fb["CTR (%)"], color=PALETTE_FB, edgecolor="white")
ax.bar_label(bars, fmt="{:.2f}%", padding=4, fontsize=9)
ax.set_title("Facebook Ads: CTR (%) by Campaign", fontsize=13, fontweight="bold")
ax.set_ylabel("CTR (%)")
save(fig, "09_fb_ctr.png")

# ── 10. Facebook Ads – CPA ───────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(fb["Campaign"], fb["CPA"], color=PALETTE_FB, edgecolor="white")
ax.bar_label(bars, fmt="${:.2f}", padding=4, fontsize=9)
ax.set_title("Facebook Ads: CPA ($) by Campaign (lower = better)", fontsize=13, fontweight="bold")
ax.set_ylabel("CPA ($)")
save(fig, "10_fb_cpa.png")

# ── 11. Facebook Ads – Reach vs Conversions ──────────────────────────────────
fig, ax1 = plt.subplots(figsize=(8, 5))
x = range(len(fb))
ax2 = ax1.twinx()
bars1 = ax1.bar([i - 0.2 for i in x], fb["Reach"], width=0.4,
                color=PALETTE_FB, alpha=0.7, label="Reach")
bars2 = ax2.bar([i + 0.2 for i in x], fb["Conversions"], width=0.4,
                color=["#0a4f8c","#1a7a30","#8b0d1e"], label="Conversions")
ax1.set_xticks(x); ax1.set_xticklabels(fb["Campaign"])
ax1.set_ylabel("Reach", color="steelblue"); ax2.set_ylabel("Conversions", color="#333")
ax1.set_title("Facebook Ads: Reach vs Conversions", fontsize=13, fontweight="bold")
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right")
save(fig, "11_fb_reach_vs_conversions.png")

# ── 12. Facebook Ads – ROI ───────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
colors = ["#34A853" if r > 0 else "#EA4335" for r in fb["ROI_%"]]
bars = ax.bar(fb["Campaign"], fb["ROI_%"], color=colors, edgecolor="white")
ax.bar_label(bars, fmt="{:.1f}%", padding=4, fontsize=9)
ax.axhline(0, color="grey", linewidth=0.8, linestyle="--")
ax.set_title("Facebook Ads: ROI (%) by Campaign", fontsize=13, fontweight="bold")
ax.set_ylabel("ROI (%)")
save(fig, "12_fb_roi.png")

# ── 13. Cross-channel: CPA comparison ────────────────────────────────────────
gads_cpa_total = gads["Cost ($)"].sum() / gads["Conversions"].sum()
fb_cpa_total   = fb["Cost ($)"].sum()   / fb["Conversions"].sum()

fig, ax = plt.subplots(figsize=(6, 4))
bars = ax.bar(["Google Ads","Facebook Ads"], [gads_cpa_total, fb_cpa_total],
              color=PALETTE_CMP, edgecolor="white", width=0.5)
ax.bar_label(bars, fmt="${:.2f}", padding=4, fontsize=10, fontweight="bold")
ax.set_title("Cross-Channel: Overall CPA ($)", fontsize=13, fontweight="bold")
ax.set_ylabel("CPA ($)")
save(fig, "13_cross_channel_cpa.png")

# ── 14. Cross-channel: ROI comparison ────────────────────────────────────────
gads_roi = (gads["Conversion Value ($)"].sum() - gads["Cost ($)"].sum()) / gads["Cost ($)"].sum() * 100
fb_roi   = (fb["Conversion Value ($)"].sum()   - fb["Cost ($)"].sum())   / fb["Cost ($)"].sum()   * 100

fig, ax = plt.subplots(figsize=(6, 4))
bars = ax.bar(["Google Ads","Facebook Ads"], [gads_roi, fb_roi],
              color=PALETTE_CMP, edgecolor="white", width=0.5)
ax.bar_label(bars, fmt="{:.1f}%", padding=4, fontsize=10, fontweight="bold")
ax.set_title("Cross-Channel: Overall ROI (%)", fontsize=13, fontweight="bold")
ax.set_ylabel("ROI (%)")
save(fig, "14_cross_channel_roi.png")

# ── 15. Heatmap – Google Ads metrics ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 3))
heat_data = gads[["Campaign","CTR (%)","CPC","CPA","ROI_%"]].set_index("Campaign")
heat_norm = (heat_data - heat_data.min()) / (heat_data.max() - heat_data.min())
sns.heatmap(heat_norm, annot=heat_data.round(2), fmt="g",
            cmap="RdYlGn", linewidths=0.5, ax=ax, cbar=False)
ax.set_title("Google Ads: Metric Heatmap (normalised)", fontsize=12, fontweight="bold")
plt.tight_layout()
save(fig, "15_gads_heatmap.png")

# ── 16. Heatmap – Facebook Ads metrics ───────────────────────────────────────
fig, ax = plt.subplots(figsize=(7, 3))
heat_fb = fb[["Campaign","CTR (%)","CPA","Conv_Value_per_$","ROI_%"]].set_index("Campaign")
heat_fb_norm = (heat_fb - heat_fb.min()) / (heat_fb.max() - heat_fb.min())
sns.heatmap(heat_fb_norm, annot=heat_fb.round(2), fmt="g",
            cmap="RdYlGn", linewidths=0.5, ax=ax, cbar=False)
ax.set_title("Facebook Ads: Metric Heatmap (normalised)", fontsize=12, fontweight="bold")
plt.tight_layout()
save(fig, "16_fb_heatmap.png")

print(f"\n✓  All charts saved to output/charts/")
