"""
04_dashboard.py
---------------
Builds a self-contained HTML dashboard (output/dashboard.html)
embedding all charts and key metrics as KPI cards.
"""

import os
import base64
import pandas as pd

BASE    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT  = os.path.join(BASE, "output")
CHARTS  = os.path.join(OUTPUT, "charts")

ga   = pd.read_csv(os.path.join(OUTPUT, "ga_clean.csv"),   parse_dates=["Date"])
gads = pd.read_csv(os.path.join(OUTPUT, "gads_clean.csv"))
fb   = pd.read_csv(os.path.join(OUTPUT, "fb_clean.csv"))

ga_agg = ga.groupby("Source/Medium").agg(
    Sessions    = ("Sessions",              "sum"),
    Conversions = ("Conversions",           "sum"),
    Conv_Value  = ("Conversion Value ($)",  "sum"),
    Bounce_Rate = ("Bounce Rate (%)",        "mean"),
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

gads_roi = round((gads["Conversion Value ($)"].sum() - gads["Cost ($)"].sum()) /
                  gads["Cost ($)"].sum() * 100, 1)
fb_roi   = round((fb["Conversion Value ($)"].sum()   - fb["Cost ($)"].sum()) /
                  fb["Cost ($)"].sum() * 100, 1)
gads_cpa = round(gads["Cost ($)"].sum() / gads["Conversions"].sum(), 2)
fb_cpa   = round(fb["Cost ($)"].sum()   / fb["Conversions"].sum(), 2)

# ── Embed image as base64 ─────────────────────────────────────────────────────
def img_tag(filename, alt="chart", width="100%"):
    path = os.path.join(CHARTS, filename)
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f'<img src="data:image/png;base64,{data}" alt="{alt}" style="width:{width};border-radius:6px;">'

# ── HTML helpers ──────────────────────────────────────────────────────────────
def kpi(label, value, sub="", color="#4285F4"):
    return f"""
    <div class="kpi-card">
      <div class="kpi-value" style="color:{color}">{value}</div>
      <div class="kpi-label">{label}</div>
      {"<div class='kpi-sub'>" + sub + "</div>" if sub else ""}
    </div>"""

def section_header(title, icon="📊"):
    return f'<h2 class="section-title">{icon} {title}</h2>'

def chart_grid(*filenames, cols=2):
    items = "".join(
        f'<div class="chart-item">{img_tag(fn)}</div>' for fn in filenames
    )
    return f'<div class="chart-grid cols-{cols}">{items}</div>'

def df_table(df):
    return df.to_html(index=False, classes="data-table", border=0, float_format="{:.2f}".format)

# ── Pre-compute table HTML (avoids dict literals inside f-strings) ────────────
ga_table_html = df_table(
    ga_agg[["Source/Medium","Sessions","Conversions","Conv_Value","Bounce_Rate","Conv_Rate"]]
    .rename(columns={"Conv_Value":"Conv. Value ($)","Bounce_Rate":"Avg Bounce Rate (%)","Conv_Rate":"Conv. Rate (%)"})
    .sort_values("Sessions", ascending=False).round(2)
)
gads_table_html = df_table(
    gads[["Campaign","Impressions","Clicks","CTR (%)","Cost ($)","Conversions","Conversion Value ($)","CPC","CPA","ROI_%"]]
    .rename(columns={"ROI_%":"ROI (%)"}).round(2)
)
fb_table_html = df_table(
    fb[["Campaign","Reach","Impressions","Clicks","CTR (%)","Cost ($)","Conversions","Conversion Value ($)","CPA","Conv_Value_per_$","ROI_%"]]
    .rename(columns={"Conv_Value_per_$":"Conv Val/$","ROI_%":"ROI (%)"}).round(2)
)

all_df = pd.concat([
    gads[["Campaign","ROI_%"]].assign(Channel="Google Ads"),
    fb[["Campaign","ROI_%"]].assign(Channel="Facebook Ads")
])
best_overall  = all_df.sort_values("ROI_%", ascending=False).iloc[0]
worst_overall = all_df.sort_values("ROI_%").iloc[0]

# ── Build HTML ────────────────────────────────────────────────────────────────
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Digital Marketing Analytics Dashboard</title>
<style>
  :root {{
    --bg: #f5f7fa;
    --card: #ffffff;
    --border: #e2e8f0;
    --text: #1a202c;
    --muted: #718096;
    --google: #4285F4;
    --facebook: #1877F2;
    --green: #38a169;
    --red: #e53e3e;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
          background: var(--bg); color: var(--text); padding: 24px; }}
  .header {{ background: linear-gradient(135deg,#4285F4,#1877F2);
             color:#fff; border-radius:12px; padding:32px 36px; margin-bottom:28px; }}
  .header h1 {{ font-size:26px; font-weight:700; }}
  .header p  {{ font-size:14px; opacity:.85; margin-top:6px; }}
  .section-title {{ font-size:18px; font-weight:700; margin:32px 0 16px;
                    padding-left:10px; border-left:4px solid var(--google); }}
  .kpi-row {{ display:flex; gap:16px; flex-wrap:wrap; margin-bottom:24px; }}
  .kpi-card {{ background:var(--card); border:1px solid var(--border);
               border-radius:10px; padding:18px 22px; flex:1; min-width:160px; }}
  .kpi-value {{ font-size:28px; font-weight:800; }}
  .kpi-label {{ font-size:12px; color:var(--muted); margin-top:4px; text-transform:uppercase; letter-spacing:.5px; }}
  .kpi-sub   {{ font-size:11px; color:var(--muted); margin-top:2px; }}
  .chart-grid {{ display:grid; gap:20px; margin-bottom:24px; }}
  .chart-grid.cols-2 {{ grid-template-columns:repeat(2,1fr); }}
  .chart-grid.cols-3 {{ grid-template-columns:repeat(3,1fr); }}
  .chart-grid.cols-1 {{ grid-template-columns:1fr; }}
  .chart-item {{ background:var(--card); border:1px solid var(--border);
                 border-radius:10px; padding:16px; }}
  .data-table {{ width:100%; border-collapse:collapse; font-size:13px;
                 background:var(--card); border-radius:10px; overflow:hidden; }}
  .data-table th {{ background:#f0f4ff; padding:10px 14px; text-align:left;
                    font-weight:600; border-bottom:2px solid var(--border); }}
  .data-table td {{ padding:9px 14px; border-bottom:1px solid var(--border); }}
  .data-table tr:last-child td {{ border-bottom:none; }}
  .table-wrap {{ overflow-x:auto; margin-bottom:24px; border-radius:10px;
                 border:1px solid var(--border); }}
  .tag {{ display:inline-block; padding:3px 10px; border-radius:20px;
          font-size:11px; font-weight:600; margin:2px; }}
  .tag-green {{ background:#c6f6d5; color:#276749; }}
  .tag-red   {{ background:#fed7d7; color:#9b2c2c; }}
  .tag-blue  {{ background:#bee3f8; color:#2b6cb0; }}
  .insight-box {{ background:#fffbeb; border:1px solid #f6d860;
                  border-radius:8px; padding:16px 20px; margin-bottom:20px;
                  font-size:13.5px; line-height:1.6; }}
  .insight-box strong {{ color:#744210; }}
  @media(max-width:700px) {{
    .chart-grid.cols-2, .chart-grid.cols-3 {{ grid-template-columns:1fr; }}
  }}
</style>
</head>
<body>

<div class="header">
  <h1>📊 Digital Marketing Analytics Dashboard</h1>
  <p>Google Analytics · Google Ads · Facebook Ads — Full Case Study Analysis</p>
</div>

<!-- ═══════════════════ SECTION A: GOOGLE ANALYTICS ═══════════════════ -->
{section_header("Section A – Google Analytics", "🌐")}

<div class="kpi-row">
  {kpi("Total Sessions",    f"{ga['Sessions'].sum():,}",          color="#4285F4")}
  {kpi("Total Conversions", f"{ga['Conversions'].sum():,}",       color="#34A853")}
  {kpi("Total Conv. Value", f"${ga['Conversion Value ($)'].sum():,.2f}", color="#FBBC05")}
  {kpi("Avg Bounce Rate",   f"{ga['Bounce Rate (%)'].mean():.1f}%",color="#EA4335")}
  {kpi("Date Range",        f"{ga['Date'].min().date()}",          sub=f"→ {ga['Date'].max().date()}", color="#666")}
</div>

{chart_grid("01_sessions_by_source.png","02_bounce_rate_by_source.png")}
{chart_grid("03_conversion_value_by_source.png","04_conversion_rate_by_source.png")}
{chart_grid("05_sessions_over_time.png", cols=1)}

<div class="table-wrap">
{ga_table_html}
</div>

<div class="insight-box">
  <strong>Key Insights:</strong><br>
  • <strong>Highest sessions:</strong> {ga_agg.sort_values("Sessions",ascending=False).iloc[0]["Source/Medium"]}
    ({ga_agg.sort_values("Sessions",ascending=False).iloc[0]["Sessions"]:,} sessions)<br>
  • <strong>Lowest bounce rate:</strong> {ga_agg.sort_values("Bounce_Rate").iloc[0]["Source/Medium"]}
    ({ga_agg.sort_values("Bounce_Rate").iloc[0]["Bounce_Rate"]:.1f}%) — most engaged users<br>
  • <strong>Best conversion rate:</strong> {ga_agg.sort_values("Conv_Rate",ascending=False).iloc[0]["Source/Medium"]}
    ({ga_agg.sort_values("Conv_Rate",ascending=False).iloc[0]["Conv_Rate"]:.2f}%)<br>
  • <strong>Recommended investment:</strong> {ga_agg.sort_values("Conv_Rate",ascending=False).iloc[0]["Source/Medium"]}
    — highest ROI per session
</div>

<!-- ═══════════════════ SECTION B: GOOGLE ADS ═══════════════════ -->
{section_header("Section B – Google Ads", "🔍")}

<div class="kpi-row">
  {kpi("Total Spend",       f"${gads['Cost ($)'].sum():,.2f}",              color="#4285F4")}
  {kpi("Total Conversions", f"{gads['Conversions'].sum():,}",               color="#34A853")}
  {kpi("Total Conv. Value", f"${gads['Conversion Value ($)'].sum():,.2f}",  color="#FBBC05")}
  {kpi("Overall CPA",       f"${gads_cpa}",                                 color="#EA4335")}
  {kpi("Overall ROI",       f"{gads_roi}%",                                 color="#34A853" if gads_roi>0 else "#EA4335")}
</div>

{chart_grid("06_gads_ctr.png","08_gads_roi.png")}
{chart_grid("07_gads_cpc_cpa.png","15_gads_heatmap.png")}

<div class="table-wrap">
{gads_table_html}
</div>

<div class="insight-box">
  <strong>Key Insights:</strong><br>
  • <strong>Highest CTR:</strong> {gads.sort_values("CTR (%)",ascending=False).iloc[0]["Campaign"]}
    ({gads.sort_values("CTR (%)",ascending=False).iloc[0]["CTR (%)"]:.2f}%)<br>
  • <strong>Best ROI:</strong> {gads.sort_values("ROI_%",ascending=False).iloc[0]["Campaign"]}
    ({gads.sort_values("ROI_%",ascending=False).iloc[0]["ROI_%"]:.1f}%)<br>
  • <strong>Lowest CPA:</strong> {gads.sort_values("CPA").iloc[0]["Campaign"]}
    (${gads.sort_values("CPA").iloc[0]["CPA"]:.2f})<br>
  • <strong>Cut budget from:</strong> {gads.sort_values("ROI_%").iloc[0]["Campaign"]}
    — lowest ROI ({gads.sort_values("ROI_%").iloc[0]["ROI_%"]:.1f}%) and highest CPA
</div>

<!-- ═══════════════════ SECTION C: FACEBOOK ADS ═══════════════════ -->
{section_header("Section C – Facebook Ads", "📘")}

<div class="kpi-row">
  {kpi("Total Spend",       f"${fb['Cost ($)'].sum():,.2f}",             color="#1877F2")}
  {kpi("Total Reach",       f"{fb['Reach'].sum():,}",                    color="#42B72A")}
  {kpi("Total Conversions", f"{fb['Conversions'].sum():,}",              color="#1877F2")}
  {kpi("Overall CPA",       f"${fb_cpa}",                                color="#F02849")}
  {kpi("Overall ROI",       f"{fb_roi}%",                                color="#42B72A" if fb_roi>0 else "#F02849")}
</div>

{chart_grid("09_fb_ctr.png","10_fb_cpa.png")}
{chart_grid("11_fb_reach_vs_conversions.png","12_fb_roi.png")}
{chart_grid("16_fb_heatmap.png", cols=1)}

<div class="table-wrap">
{fb_table_html}
</div>

<div class="insight-box">
  <strong>Key Insights:</strong><br>
  • <strong>Highest CTR:</strong> {fb.sort_values("CTR (%)",ascending=False).iloc[0]["Campaign"]}
    ({fb.sort_values("CTR (%)",ascending=False).iloc[0]["CTR (%)"]:.2f}%)<br>
  • <strong>Cheapest CPA:</strong> {fb.sort_values("CPA").iloc[0]["Campaign"]}
    (${fb.sort_values("CPA").iloc[0]["CPA"]:.2f})<br>
  • <strong>Best awareness→conversion:</strong>
    {fb.assign(r=fb["Conversions"]/fb["Reach"]).sort_values("r",ascending=False).iloc[0]["Campaign"]}<br>
  • <strong>Priority campaign:</strong> {fb.sort_values("ROI_%",ascending=False).iloc[0]["Campaign"]}
    (ROI: {fb.sort_values("ROI_%",ascending=False).iloc[0]["ROI_%"]:.1f}%)
</div>

<!-- ═══════════════════ SECTION D: CROSS-CHANNEL ═══════════════════ -->
{section_header("Section D – Cross-Channel Evaluation", "⚡")}

<div class="kpi-row">
  {kpi("Google Ads ROI",    f"{gads_roi}%",  color="#4285F4")}
  {kpi("Facebook Ads ROI",  f"{fb_roi}%",    color="#1877F2")}
  {kpi("Google Ads CPA",    f"${gads_cpa}",  color="#4285F4")}
  {kpi("Facebook Ads CPA",  f"${fb_cpa}",    color="#1877F2")}
</div>

{chart_grid("13_cross_channel_cpa.png","14_cross_channel_roi.png")}

<div class="insight-box">
  <strong>Cross-Channel Verdict:</strong><br>
  • <strong>More cost-effective channel:</strong>
    {"Google Ads" if gads_roi > fb_roi else "Facebook Ads"}
    (ROI: {"Google Ads "+str(gads_roi)+"% vs Facebook Ads "+str(fb_roi)+"%" if gads_roi>fb_roi else "Facebook Ads "+str(fb_roi)+"% vs Google Ads "+str(gads_roi)+"%"})<br>
  • <strong>Budget reallocation (20%):</strong> Increase spend on
    {best_overall["Campaign"]} ({best_overall["Channel"]}),
    reduce from {worst_overall["Campaign"]} ({worst_overall["Channel"]}).
</div>

<p style="text-align:center;color:#aaa;font-size:12px;margin-top:40px;">
  Generated by Digital Marketing Analytics Pipeline · All metrics computed from raw campaign data
</p>

</body>
</html>
"""

out_path = os.path.join(OUTPUT, "dashboard.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"✓  Dashboard saved → {out_path}")
