"""
02_analysis.py
--------------
Answers all 17 case-study questions and writes a full
analysis report to output/analysis_report.txt.
"""

import os
import pandas as pd

BASE   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(BASE, "output")
os.makedirs(OUTPUT, exist_ok=True)

# ── Load cleaned data ─────────────────────────────────────────────────────────
ga   = pd.read_csv(os.path.join(OUTPUT, "ga_clean.csv"),   parse_dates=["Date"])
gads = pd.read_csv(os.path.join(OUTPUT, "gads_clean.csv"))
fb   = pd.read_csv(os.path.join(OUTPUT, "fb_clean.csv"))

lines = []

def h(text):
    lines.append("\n" + "="*60)
    lines.append(f"  {text}")
    lines.append("="*60)

def q(num, question):
    lines.append(f"\nQ{num}. {question}")
    lines.append("-" * 50)

def ans(text):
    lines.append(f"   {text}")

# ════════════════════════════════════════════════════════════
h("SECTION A – GOOGLE ANALYTICS")
# ════════════════════════════════════════════════════════════

# Aggregate by source
ga_agg = ga.groupby("Source/Medium").agg(
    Total_Sessions    = ("Sessions",          "sum"),
    Total_Conversions = ("Conversions",       "sum"),
    Total_Conv_Value  = ("Conversion Value ($)", "sum"),
    Avg_Bounce_Rate   = ("Bounce Rate (%)",   "mean"),
    Avg_Session_Dur   = ("Avg. Session Duration (s)", "mean"),
).reset_index()

ga_agg["Conversion_Rate_%"] = (
    ga_agg["Total_Conversions"] / ga_agg["Total_Sessions"] * 100
).round(2)

# Q1
q(1, "Which traffic source generated the highest number of sessions?")
top_sessions = ga_agg.sort_values("Total_Sessions", ascending=False).iloc[0]
ans(f"Top source: '{top_sessions['Source/Medium']}' with {top_sessions['Total_Sessions']:,} sessions.")
lines.append("")
lines.append(ga_agg[["Source/Medium","Total_Sessions"]]
             .sort_values("Total_Sessions", ascending=False)
             .to_string(index=False))

# Q2
q(2, "Which source has the lowest bounce rate? What does this imply?")
low_bounce = ga_agg.sort_values("Avg_Bounce_Rate").iloc[0]
ans(f"Lowest bounce rate: '{low_bounce['Source/Medium']}' at {low_bounce['Avg_Bounce_Rate']:.2f}%.")
ans(f"Implication: Users from this source engage most with the site content —")
ans(f"they explore multiple pages rather than leaving immediately.")
lines.append("")
lines.append(ga_agg[["Source/Medium","Avg_Bounce_Rate"]]
             .sort_values("Avg_Bounce_Rate")
             .round(2).to_string(index=False))

# Q3
q(3, "Which source contributed the highest total conversion value ($)?")
top_val = ga_agg.sort_values("Total_Conv_Value", ascending=False).iloc[0]
ans(f"Highest conv. value: '{top_val['Source/Medium']}' → ${top_val['Total_Conv_Value']:,.2f}")
lines.append("")
lines.append(ga_agg[["Source/Medium","Total_Conv_Value"]]
             .sort_values("Total_Conv_Value", ascending=False)
             .round(2).to_string(index=False))

# Q4
q(4, "Average conversion rate per source (Conversions ÷ Sessions × 100)")
lines.append("")
lines.append(ga_agg[["Source/Medium","Total_Sessions","Total_Conversions","Conversion_Rate_%"]]
             .sort_values("Conversion_Rate_%", ascending=False)
             .to_string(index=False))

# Q5
q(5, "Which traffic source would you recommend investing more in, and why?")
best_cvr = ga_agg.sort_values("Conversion_Rate_%", ascending=False).iloc[0]
best_val = ga_agg.sort_values("Total_Conv_Value",   ascending=False).iloc[0]
ans(f"Recommendation: '{best_cvr['Source/Medium']}'")
ans(f"Rationale:")
ans(f"  • Highest conversion rate at {best_cvr['Conversion_Rate_%']:.2f}%.")
if best_cvr["Source/Medium"] == best_val["Source/Medium"]:
    ans(f"  • Also generates the highest total conversion value (${best_val['Total_Conv_Value']:,.2f}).")
ans(f"  • Strongest direct ROI signal — more spend here should yield proportionally")
ans(f"    more conversions with proven efficiency.")


# ════════════════════════════════════════════════════════════
h("SECTION B – GOOGLE ADS")
# ════════════════════════════════════════════════════════════

gads["CPC"]  = (gads["Cost ($)"] / gads["Clicks"]).round(2)
gads["CPA"]  = (gads["Cost ($)"] / gads["Conversions"]).round(2)
gads["ROI_%"] = ((gads["Conversion Value ($)"] - gads["Cost ($)"]) /
                  gads["Cost ($)"] * 100).round(2)

# Q6
q(6, "Which Google Ads campaign had the highest CTR (%)?")
top_ctr = gads.sort_values("CTR (%)", ascending=False).iloc[0]
ans(f"Highest CTR: '{top_ctr['Campaign']}' at {top_ctr['CTR (%)']:.2f}%")
lines.append("")
lines.append(gads[["Campaign","CTR (%)"]].sort_values("CTR (%)", ascending=False).to_string(index=False))

# Q7
q(7, "Cost per Click (CPC = Cost ÷ Clicks) for each campaign")
lines.append("")
lines.append(gads[["Campaign","Cost ($)","Clicks","CPC"]].to_string(index=False))

# Q8
q(8, "Cost per Acquisition (CPA = Cost ÷ Conversions) for each campaign")
lines.append("")
lines.append(gads[["Campaign","Cost ($)","Conversions","CPA"]].to_string(index=False))

# Q9
q(9, "Which campaign achieved the highest ROI? (ROI = (Conv. Value – Cost) ÷ Cost × 100)")
top_roi = gads.sort_values("ROI_%", ascending=False).iloc[0]
ans(f"Highest ROI: '{top_roi['Campaign']}' at {top_roi['ROI_%']:.2f}%")
lines.append("")
lines.append(gads[["Campaign","Conversion Value ($)","Cost ($)","ROI_%"]]
             .sort_values("ROI_%", ascending=False).to_string(index=False))

# Q10
q(10, "Which campaign should budget be cut from? Justify with ≥2 metrics.")
worst = gads.sort_values("ROI_%").iloc[0]
worst_cpa = gads.sort_values("CPA", ascending=False).iloc[0]
ans(f"Least efficient campaign: '{worst['Campaign']}'")
ans(f"  • Lowest ROI: {worst['ROI_%']:.2f}%")
ans(f"  • Highest CPA: ${worst_cpa['CPA']:.2f} (cost per acquisition)")
ans(f"  • Despite high impressions, it converts poorly relative to spend.")
ans(f"  Recommendation: Pause or significantly reduce its budget and reallocate")
ans(f"  to the highest-ROI campaign.")


# ════════════════════════════════════════════════════════════
h("SECTION C – FACEBOOK ADS")
# ════════════════════════════════════════════════════════════

fb["CPA"]           = (fb["Cost ($)"] / fb["Conversions"]).round(2)
fb["Conv_per_Reach"]= (fb["Conversions"] / fb["Reach"] * 100).round(4)
fb["Conv_Value_per_$"] = (fb["Conversion Value ($)"] / fb["Cost ($)"]).round(2)
fb["ROI_%"]         = ((fb["Conversion Value ($)"] - fb["Cost ($)"]) /
                        fb["Cost ($)"] * 100).round(2)

# Q11
q(11, "Which Facebook campaign had the highest CTR (%)?")
top_fb_ctr = fb.sort_values("CTR (%)", ascending=False).iloc[0]
ans(f"Highest CTR: '{top_fb_ctr['Campaign']}' at {top_fb_ctr['CTR (%)']:.2f}%")
lines.append("")
lines.append(fb[["Campaign","CTR (%)"]].sort_values("CTR (%)", ascending=False).to_string(index=False))

# Q12
q(12, "CPA for each Facebook campaign. Which is cheapest?")
cheapest_cpa = fb.sort_values("CPA").iloc[0]
ans(f"Cheapest CPA: '{cheapest_cpa['Campaign']}' at ${cheapest_cpa['CPA']:.2f}")
lines.append("")
lines.append(fb[["Campaign","Cost ($)","Conversions","CPA"]]
             .sort_values("CPA").to_string(index=False))

# Q13
q(13, "Reach vs. conversions — which campaign best turned awareness into results?")
best_reach = fb.sort_values("Conv_per_Reach", ascending=False).iloc[0]
ans(f"Best awareness-to-conversion: '{best_reach['Campaign']}'")
ans(f"  → {best_reach['Conv_per_Reach']:.4f}% of reached users converted.")
lines.append("")
lines.append(fb[["Campaign","Reach","Conversions","Conv_per_Reach"]]
             .sort_values("Conv_per_Reach", ascending=False).to_string(index=False))

# Q14
q(14, "Highest conversion value per dollar spent (Conv. Value ÷ Cost)?")
best_vps = fb.sort_values("Conv_Value_per_$", ascending=False).iloc[0]
ans(f"Best value per $1 spent: '{best_vps['Campaign']}' → ${best_vps['Conv_Value_per_$']:.2f} per $1")
lines.append("")
lines.append(fb[["Campaign","Conversion Value ($)","Cost ($)","Conv_Value_per_$"]]
             .sort_values("Conv_Value_per_$", ascending=False).to_string(index=False))

# Q15
q(15, "Which Facebook campaign should be prioritised based on ROI and efficiency?")
top_fb_roi = fb.sort_values("ROI_%", ascending=False).iloc[0]
ans(f"Priority campaign: '{top_fb_roi['Campaign']}'")
ans(f"  • ROI: {top_fb_roi['ROI_%']:.2f}%")
ans(f"  • CPA: ${top_fb_roi['CPA']:.2f}")
ans(f"  • Conv. value per $1 spent: ${top_fb_roi['Conv_Value_per_$']:.2f}")
ans(f"  This campaign consistently outperforms on revenue efficiency.")


# ════════════════════════════════════════════════════════════
h("SECTION D – CROSS-CHANNEL EVALUATION")
# ════════════════════════════════════════════════════════════

total_gads_cost   = gads["Cost ($)"].sum()
total_gads_conv   = gads["Conversions"].sum()
total_gads_value  = gads["Conversion Value ($)"].sum()
gads_cpa_overall  = round(total_gads_cost / total_gads_conv, 2)
gads_roi_overall  = round((total_gads_value - total_gads_cost) / total_gads_cost * 100, 2)

total_fb_cost     = fb["Cost ($)"].sum()
total_fb_conv     = fb["Conversions"].sum()
total_fb_value    = fb["Conversion Value ($)"].sum()
fb_cpa_overall    = round(total_fb_cost / total_fb_conv, 2)
fb_roi_overall    = round((total_fb_value - total_fb_cost) / total_fb_cost * 100, 2)

# Q16
q(16, "Google Ads vs Facebook Ads — which is more cost-effective? (CPA + ROI)")
lines.append(f"""
   {'Metric':<30} {'Google Ads':>15} {'Facebook Ads':>15}
   {'-'*60}
   {'Total Cost ($)':<30} {total_gads_cost:>15,.2f} {total_fb_cost:>15,.2f}
   {'Total Conversions':<30} {total_gads_conv:>15,} {total_fb_conv:>15,}
   {'Total Conv. Value ($)':<30} {total_gads_value:>15,.2f} {total_fb_value:>15,.2f}
   {'Overall CPA ($)':<30} {gads_cpa_overall:>15,.2f} {fb_cpa_overall:>15,.2f}
   {'Overall ROI (%)':<30} {gads_roi_overall:>15,.2f} {fb_roi_overall:>15,.2f}
""")
if gads_roi_overall > fb_roi_overall:
    winner = "Google Ads"
    loser  = "Facebook Ads"
    w_roi, l_roi = gads_roi_overall, fb_roi_overall
    w_cpa, l_cpa = gads_cpa_overall, fb_cpa_overall
else:
    winner = "Facebook Ads"
    loser  = "Google Ads"
    w_roi, l_roi = fb_roi_overall, gads_roi_overall
    w_cpa, l_cpa = fb_cpa_overall, gads_cpa_overall

ans(f"More cost-effective channel: {winner}")
ans(f"  • Higher ROI: {w_roi:.2f}% vs {l_roi:.2f}% for {loser}")
ans(f"  • Lower/comparable CPA: ${w_cpa:.2f} vs ${l_cpa:.2f}")

# Q17
q(17, "Reallocate 20% of budget — where to increase, where to cut?")
# Find best campaign overall by ROI across both channels
all_campaigns = []
for _, row in gads.iterrows():
    all_campaigns.append({
        "Channel": "Google Ads", "Campaign": row["Campaign"],
        "ROI_%": row["ROI_%"], "CPA": row["CPA"], "Cost ($)": row["Cost ($)"]
    })
for _, row in fb.iterrows():
    all_campaigns.append({
        "Channel": "Facebook Ads", "Campaign": row["Campaign"],
        "ROI_%": row["ROI_%"], "CPA": row["CPA"], "Cost ($)": row["Cost ($)"]
    })
all_df = pd.DataFrame(all_campaigns).sort_values("ROI_%", ascending=False)
best_c  = all_df.iloc[0]
worst_c = all_df.iloc[-1]

total_budget = total_gads_cost + total_fb_cost
realloc = round(total_budget * 0.20, 2)

ans(f"Total combined budget: ${total_budget:,.2f}")
ans(f"20% reallocation amount: ${realloc:,.2f}")
ans(f"")
ans(f"  INCREASE → '{best_c['Campaign']}' ({best_c['Channel']})")
ans(f"    ROI: {best_c['ROI_%']:.2f}% | CPA: ${best_c['CPA']:.2f}")
ans(f"    Rationale: Highest ROI across both channels — extra spend expected to")
ans(f"    yield proportionally strong returns.")
ans(f"")
ans(f"  REDUCE   → '{worst_c['Campaign']}' ({worst_c['Channel']})")
ans(f"    ROI: {worst_c['ROI_%']:.2f}% | CPA: ${worst_c['CPA']:.2f}")
ans(f"    Rationale: Lowest ROI and least efficient use of budget.")

# ── Save report ───────────────────────────────────────────────────────────────
report = "\n".join(lines)
print(report)

path = os.path.join(OUTPUT, "analysis_report.txt")
with open(path, "w", encoding="utf-8") as f:
    f.write(report)

print(f"\n✓  Analysis report saved → {path}")
