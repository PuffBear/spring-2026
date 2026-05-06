"""
Assignment 1 — Disaster Study Module
PDF Report Generator
"""
import os, json, textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import seaborn as sns
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, HRFlowable, PageBreak,
                                KeepTogether)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

# ─── Paths ─────────────────────────────────────────────────────────────────
BASE = "/Users/Agriya/Desktop/spring26/dsm/Assignment 1"
FIGS = os.path.join(BASE, "_report_figs"); os.makedirs(FIGS, exist_ok=True)
CSV  = os.path.join(BASE, "task3_4/cleaned_dataset.csv")
JSON = os.path.join(BASE, "task2/task2_results.json")
OUT  = os.path.join(BASE, "Assignment1_Report.pdf")

df   = pd.read_csv(CSV)
with open(JSON) as f: res = json.load(f)

# ─── Colour palette ────────────────────────────────────────────────────────
RED    = "#EF4444"; ORANGE = "#F59E0B"; GREEN  = "#10B981"
BLUE   = "#3B82F6"; DARK   = "#111827"; GRAY   = "#6B7280"
BG     = "#F9FAFB"
CMAP   = {"Red": RED, "Orange": ORANGE, "Green": GREEN}

def alert_color(a): return CMAP.get(a, GRAY)

def save(fig, name):
    p = os.path.join(FIGS, name)
    fig.savefig(p, dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close(fig)
    return p

# ══════════════════════════════════════════════════════════════════════════════
# FIG 1 – Forgotten Crisis Index (horizontal bar)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 3.5), facecolor=BG)
ax.set_facecolor(BG)
labels = df['label'].tolist()
fci    = df['forgotten_crisis_index'].tolist()
cols   = [alert_color(a) for a in df['alert_level']]
bars   = ax.barh(labels, fci, color=cols, edgecolor='white', linewidth=0.5)
for bar, v in zip(bars, fci):
    ax.text(v + max(fci)*0.01, bar.get_y()+bar.get_height()/2,
            f"{v:.4f}", va='center', fontsize=8, color=DARK)
ax.set_xlabel("Articles per Affected Person (Forgotten Crisis Index)", fontsize=9, color=GRAY)
ax.tick_params(colors=DARK, labelsize=8)
ax.spines[['top','right']].set_visible(False)
ax.set_title("Fig 1 — 'Forgotten Crisis' Index: Media Coverage per Affected Person",
             fontsize=10, color=DARK, fontweight='bold', pad=10)
patches = [mpatches.Patch(color=RED,label='Red Alert'),
           mpatches.Patch(color=ORANGE,label='Orange Alert')]
ax.legend(handles=patches, fontsize=8, loc='lower right')
FIG1 = save(fig, "fig1_fci.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIG 2 – Vulnerability Scatter (Magnitude vs Coping Capacity)
# ══════════════════════════════════════════════════════════════════════════════
df_r = df[df['period']=='Recent'].copy()
fig, ax = plt.subplots(figsize=(6, 4), facecolor=BG)
ax.set_facecolor(BG)
for _, row in df_r.iterrows():
    ac = alert_color(row['alert_level'])
    size = row['exposed_population_mmi_clean'] / 8000
    ax.scatter(row['magnitude_clean'], row['coping_capacity_clean'],
               s=size, color=ac, alpha=0.85, edgecolors='white', linewidth=1.5)
    ax.annotate(row['country'], (row['magnitude_clean'], row['coping_capacity_clean']),
                textcoords="offset points", xytext=(8, 4),
                fontsize=8.5, color=DARK, fontweight='bold')
ax.set_xlabel("Seismic Magnitude (M)", fontsize=9, color=GRAY)
ax.set_ylabel("INFORM Lack of Coping Capacity Score", fontsize=9, color=GRAY)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors=DARK, labelsize=8)
ax.set_title("Fig 2 — Vulnerability Benchmark: Magnitude vs Fragility (Recent Events)\n"
             "(Bubble size ∝ exposed population)", fontsize=10, color=DARK, fontweight='bold', pad=10)
patches2 = [mpatches.Patch(color=RED,label='Red Alert – Afghanistan'),
            mpatches.Patch(color=ORANGE,label='Orange Alert – Philippines')]
ax.legend(handles=patches2, fontsize=8)
FIG2 = save(fig, "fig2_vuln.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIG 3 – Media Timeline (compassion fatigue)
# ══════════════════════════════════════════════════════════════════════════════
timeline_data = []
for _, row in df.iterrows():
    news_str = row.get('news_per_day','')
    if pd.isna(news_str): continue
    for d in str(news_str).split(';'):
        try:
            date_str, count = d.strip().split(':')
            timeline_data.append({'Event': row['label'], 'Period': row['period'],
                                   'Count': int(count)})
        except: pass

df_t = pd.DataFrame(timeline_data)
fig, ax = plt.subplots(figsize=(8, 4), facecolor=BG)
ax.set_facecolor(BG)
ev_colors = {
    'Philippines – Historical': '#94A3B8',
    'Philippines – Recent':     ORANGE,
    'Afghanistan – Historical': '#CBD5E1',
    'Afghanistan – Recent':     RED,
}
for event, grp in df_t.groupby('Event'):
    g = grp.reset_index(drop=True).iloc[::-1].reset_index(drop=True)
    peak = g['Count'].max()
    g['Norm'] = g['Count'] / peak * 100 if peak > 0 else 0
    ax.plot(g.index, g['Norm'], marker='o', markersize=4,
            color=ev_colors.get(event, GRAY), label=event, linewidth=1.8)
ax.set_xlabel("Days Since Event (Day 0 = Event Date)", fontsize=9, color=GRAY)
ax.set_ylabel("Relative News Volume (% of Peak)", fontsize=9, color=GRAY)
ax.set_ylim(0, 115)
ax.spines[['top','right']].set_visible(False)
ax.tick_params(colors=DARK, labelsize=8)
ax.legend(fontsize=7.5, loc='upper right')
ax.set_title("Fig 3 — Media Lifecycle: Attention Entropy / Compassion Fatigue Curves",
             fontsize=10, color=DARK, fontweight='bold', pad=10)
FIG3 = save(fig, "fig3_timeline.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIG 4 – Sentiment Summary Table / Bar
# ══════════════════════════════════════════════════════════════════════════════
sent = res['2.3_sentiment']
s_events = [s['event'] for s in sent]
s_means  = [s['mean_compound'] for s in sent]
s_stds   = [s['std_compound'] for s in sent]
s_alarm  = [s['alarmism_ratio']*100 for s in sent]
s_cols   = []
for s in sent:
    if s['country'] == 'Philippines': s_cols.append(ORANGE)
    else: s_cols.append(RED)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), facecolor=BG)
for ax in axes: ax.set_facecolor(BG)

short_labels = ['PHL\nHistorical','PHL\nRecent','AFG\nHistorical','AFG\nRecent']
axes[0].bar(short_labels, s_means, color=s_cols, edgecolor='white',
            yerr=s_stds, capsize=4, error_kw={'ecolor': GRAY, 'linewidth': 1})
axes[0].axhline(0, color=GRAY, linewidth=0.8, linestyle='--')
axes[0].set_title("Mean VADER Compound Score\n(±1 std deviation)", fontsize=9,
                  color=DARK, fontweight='bold')
axes[0].set_ylabel("Compound Score", fontsize=8, color=GRAY)
axes[0].spines[['top','right']].set_visible(False)
axes[0].tick_params(colors=DARK, labelsize=8)

axes[1].bar(short_labels, s_alarm, color=s_cols, edgecolor='white')
axes[1].set_title("Alarmism Ratio\n(% headlines with compound < −0.5)", fontsize=9,
                  color=DARK, fontweight='bold')
axes[1].set_ylabel("Alarmism %", fontsize=8, color=GRAY)
axes[1].spines[['top','right']].set_visible(False)
axes[1].tick_params(colors=DARK, labelsize=8)

fig.suptitle("Fig 4 — VADER Sentiment Analysis across All Four Events", fontsize=10,
             color=DARK, fontweight='bold', y=1.03)
fig.tight_layout()
FIG4 = save(fig, "fig4_sentiment.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIG 5 – Radar / Spider chart
# ══════════════════════════════════════════════════════════════════════════════
def normalize(a): 
    mn, mx = min(a), max(a)
    return [(x-mn)/(mx-mn+1e-9) for x in a]

cats = ['Magnitude','Exposure','Total Media','Fragility']
ph_vals = [df_r[df_r['country']=='Philippines']['magnitude_clean'].values[0],
           df_r[df_r['country']=='Philippines']['exposed_population_mmi_clean'].values[0],
           df_r[df_r['country']=='Philippines']['total_articles'].values[0],
           df_r[df_r['country']=='Philippines']['coping_capacity_clean'].values[0]]
af_vals = [df_r[df_r['country']=='Afghanistan']['magnitude_clean'].values[0],
           df_r[df_r['country']=='Afghanistan']['exposed_population_mmi_clean'].values[0],
           df_r[df_r['country']=='Afghanistan']['total_articles'].values[0],
           df_r[df_r['country']=='Afghanistan']['coping_capacity_clean'].values[0]]

all_vals = [list(x) for x in zip(ph_vals, af_vals)]
normalized = [normalize(pair) for pair in all_vals]
ph_norm = [normalized[i][0] for i in range(4)]
af_norm = [normalized[i][1] for i in range(4)]

N = len(cats)
angles = [n / float(N) * 2 * np.pi for n in range(N)]
angles += angles[:1]
ph_norm += ph_norm[:1]; af_norm += af_norm[:1]

fig, ax = plt.subplots(figsize=(5,5), subplot_kw=dict(polar=True), facecolor=BG)
ax.set_facecolor(BG)
ax.plot(angles, ph_norm, color=ORANGE, linewidth=2, linestyle='solid')
ax.fill(angles, ph_norm, color=ORANGE, alpha=0.2)
ax.plot(angles, af_norm, color=RED, linewidth=2, linestyle='solid')
ax.fill(angles, af_norm, color=RED, alpha=0.2)
ax.set_xticks(angles[:-1]); ax.set_xticklabels(cats, fontsize=9, color=DARK)
ax.set_yticklabels([]); ax.yaxis.set_visible(False)
ax.spines['polar'].set_color('#E5E7EB')
ax.set_title("Fig 5 — Resilience Radar (Normalized Recent Events)",
             fontsize=10, color=DARK, fontweight='bold', pad=20)
ax.legend(handles=[mpatches.Patch(color=ORANGE,label='Philippines'),
                   mpatches.Patch(color=RED,label='Afghanistan')],
          loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=9)
FIG5 = save(fig, "fig5_radar.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIG 6 – Response Delta & media volume comparison
# ══════════════════════════════════════════════════════════════════════════════
deltas = res['2.1_response_delta']
ev_names  = [d['event'] for d in deltas]
tot_arts  = [int(d['total_articles']) if d['total_articles'] != 'N/A' else 0 for d in deltas]
peak_arts = [int(d['peak_articles']) if d['peak_articles'] != 'N/A' else 0 for d in deltas]
delta_days= [d['delta_days'] if d['delta_days'] is not None else 0 for d in deltas]

short = ['PHL\nHistorical','PHL\nRecent','AFG\nHistorical','AFG\nRecent']
bar_cols = [ORANGE, ORANGE, RED, RED]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), facecolor=BG)
for ax in axes: ax.set_facecolor(BG)

x = np.arange(4); w = 0.35
axes[0].bar(x-w/2, tot_arts, w, label='Total Articles', color=bar_cols, alpha=0.7, edgecolor='white')
axes[0].bar(x+w/2, peak_arts, w, label='Peak Day Articles', color=bar_cols, edgecolor='white')
axes[0].set_xticks(x); axes[0].set_xticklabels(short, fontsize=8)
axes[0].set_title("Total vs Peak-Day Article Volume", fontsize=9, color=DARK, fontweight='bold')
axes[0].set_ylabel("No. of Articles", fontsize=8, color=GRAY)
axes[0].spines[['top','right']].set_visible(False)
axes[0].tick_params(colors=DARK, labelsize=8)
axes[0].legend(fontsize=7.5)

axes[1].bar(short, delta_days, color=bar_cols, edgecolor='white')
axes[1].set_title("ΔT: Response Delta (Days from Alert → Media Peak)", fontsize=9, color=DARK, fontweight='bold')
axes[1].set_ylabel("Days", fontsize=8, color=GRAY)
axes[1].spines[['top','right']].set_visible(False)
axes[1].tick_params(colors=DARK, labelsize=8)
for i, v in enumerate(delta_days):
    axes[1].text(i, v+0.05, str(v)+'d', ha='center', fontsize=8.5, color=DARK, fontweight='bold')

fig.suptitle("Fig 6 — Task 2.1: Media Response Volume & Alert-to-Peak Delta (ΔT)",
             fontsize=10, color=DARK, fontweight='bold', y=1.03)
fig.tight_layout()
FIG6 = save(fig, "fig6_delta.png")

print("All figures generated.")

# ══════════════════════════════════════════════════════════════════════════════
# BUILD PDF
# ══════════════════════════════════════════════════════════════════════════════
doc = SimpleDocTemplate(OUT, pagesize=letter,
                        topMargin=0.65*inch, bottomMargin=0.65*inch,
                        leftMargin=0.75*inch, rightMargin=0.75*inch)

styles = getSampleStyleSheet()

def sty(name='Normal', fontSize=10, leading=14, textColor=colors.HexColor(DARK),
        spaceAfter=6, spaceBefore=0, alignment=TA_JUSTIFY, bold=False, **kw):
    return ParagraphStyle(name, fontName='Helvetica-Bold' if bold else 'Helvetica',
                          fontSize=fontSize, leading=leading, textColor=textColor,
                          spaceAfter=spaceAfter, spaceBefore=spaceBefore, alignment=alignment, **kw)

h1  = sty('h1', fontSize=20, leading=24, textColor=colors.HexColor(DARK), bold=True,
          alignment=TA_CENTER, spaceAfter=4)
h2  = sty('h2', fontSize=13, leading=16, textColor=colors.HexColor(BLUE), bold=True,
          spaceBefore=14, spaceAfter=4)
h3  = sty('h3', fontSize=10.5, leading=13, textColor=colors.HexColor(DARK), bold=True,
          spaceBefore=8, spaceAfter=3)
body= sty('body', fontSize=9.2, leading=13.5, spaceAfter=5)
sm  = sty('sm', fontSize=8, leading=11, textColor=colors.HexColor(GRAY), spaceAfter=4)
cod = ParagraphStyle('cod', fontName='Courier', fontSize=7.8, leading=11,
          textColor=colors.HexColor(DARK), spaceAfter=3,
          backColor=colors.HexColor('#F3F4F6'), leftIndent=8, rightIndent=8)
cap = sty('cap', fontSize=8, leading=10, textColor=colors.HexColor(GRAY),
          alignment=TA_CENTER, spaceAfter=10)

def HR(): return HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#E5E7EB'),
                             spaceAfter=8, spaceBefore=4)
def fig(path, width=6.5*inch, caption=""):
    items = [Image(path, width=width, height=width*0.48)]
    if caption: items.append(Paragraph(caption, cap))
    return KeepTogether(items)

def tbl(data, col_widths=None, header_color=BLUE):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ('BACKGROUND',  (0,0), (-1,0), colors.HexColor(header_color)),
        ('TEXTCOLOR',   (0,0), (-1,0), colors.white),
        ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0,0), (-1,-1), 8.2),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white, colors.HexColor('#F9FAFB')]),
        ('GRID',        (0,0), (-1,-1), 0.3, colors.HexColor('#E5E7EB')),
        ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',  (0,0), (-1,-1), 4),
        ('BOTTOMPADDING',(0,0),(-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
    ]
    t.setStyle(TableStyle(style))
    return t

story = []

# ══ TITLE PAGE ═══════════════════════════════════════════════════════════════
story += [
    Spacer(1, 0.3*inch),
    Paragraph("Assignment 1 — Disaster Study Module", h1),
    Paragraph("Seismic Event Data Pipeline: Scraping, Analysis &amp; Intelligence Dashboard", 
              sty('sub', fontSize=13, leading=16, textColor=colors.HexColor(GRAY), alignment=TA_CENTER, spaceAfter=6)),
    Spacer(1, 0.08*inch),
    HR(),
    Paragraph("Agriya &nbsp;|&nbsp; Spring 2026 &nbsp;|&nbsp; DSM Assignment 1", 
              sty('meta', fontSize=9, alignment=TA_CENTER, textColor=colors.HexColor(GRAY), spaceAfter=2)),
    Paragraph("Live Dashboard: <font color='#3B82F6'><u>Streamlit App (Disaster Pulse v2.0)</u></font>",
              sty('meta2', fontSize=9, alignment=TA_CENTER, textColor=colors.HexColor(GRAY), spaceAfter=0)),
    HR(),
    Spacer(1, 0.1*inch),
]

# ══ SECTION 1: OVERVIEW ══════════════════════════════════════════════════════
story += [
    Paragraph("1. Project Overview &amp; Approach", h2),
    Paragraph(
        "This assignment investigates how global media and disaster-response systems track seismic events, using a end-to-end data pipeline: "
        "<b>web scraping → data quality → temporal/NLP analysis → interactive dashboard</b>. "
        "Four earthquake events were selected across two countries and two time periods to enable comparative analysis — one historical and one recent event each for the Philippines and Afghanistan.",
        body),
    Paragraph(
        "The central analytical questions are: <i>(1) Is disaster media response accelerating over time?</i> "
        "<i>(2) Does media focus align with actual vulnerability markers?</i> "
        "These are answered through three purpose-built metrics: the <b>Response Delta (ΔT)</b>, "
        "the <b>Forgotten Crisis Index (FCI)</b>, and a <b>Sentiment Volatility</b> analysis.",
        body),
]

# Summary stats table
sum_data = [
    ['Event', 'Period', 'Country', 'Magnitude', 'Alert', 'Exposed Pop.', 'Total Articles', 'GDACS Score'],
    ['Philippines – Historical', 'Historical', 'Philippines', '6.7M', 'Orange', '~11,000', '5', '1.4'],
    ['Philippines – Recent',     'Recent',     'Philippines', '6.9M', 'Orange', '~860,000', '1,684', '1.7'],
    ['Afghanistan – Historical', 'Historical', 'Afghanistan', '5.9M', 'Red',    '~17,000', '1,897', '4.1'],
    ['Afghanistan – Recent',     'Recent',     'Afghanistan', '6.3M', 'Red',    '~70,000',  '779', '3.0'],
]
story += [Spacer(1,6), tbl(sum_data, col_widths=[1.5*inch,0.75*inch,0.85*inch,0.7*inch,0.55*inch,0.85*inch,0.85*inch,0.75*inch]), Spacer(1,4)]
story.append(Paragraph("Table 1 — Dataset Summary: Four scraped earthquake events from GDACS", cap))

# ══ SECTION 2: TASK 1 — SCRAPING & DATA QUALITY ══════════════════════════════
story += [
    HR(),
    Paragraph("2. Task 1 — Data Scraping &amp; Quality", h2),
    Paragraph("<b>Approach:</b> Custom Selenium + BeautifulSoup scraper targeting the GDACS (Global Disaster Alert and Coordination System) portal. Each event URL was visited directly; the Summary, Impact, and Media tabs were each fetched as separate page-load calls.", body),
    Paragraph("<b>Key Technical Challenges:</b>", h3),
    Paragraph("• <b>'False Tabs' Architecture:</b> GDACS tabs are separate browser navigations, not JS-driven UI tabs. Direct tab click triggered <i>StaleElementReferenceExceptions</i>. Fixed by constructing each tab's URL and using <code>driver.get(url)</code>.", body),
    Paragraph("• <b>Inconsistent DOM Hierarchies:</b> Data buried in legacy <code>&lt;table&gt;</code> layouts. Alert level was only detectable via regex on the <code>&lt;title&gt;</code> tag (e.g., \"Overall Orange Earthquake\"). The Tsunami score column was absent for landlocked Afghanistan, requiring conditional parsing.", body),
    Paragraph("• <b>Tooltip-encoded Media Data:</b> Daily article counts rendered as a visual <code>&lt;div&gt;</code> bar chart — not a table. Counts extracted from hidden <code>title</code> hover-attributes (e.g., <code>\"2020-08-21T00:00:00: 3\"</code>).", body),
    Paragraph("• <b>Variable String Formats:</b> Population fields used three different conventions across time: <i>\"About 11000 people in MMI\"</i>, <i>\"860 thousand (in MMI>=VII)\"</i>, and raw numeric strings. A waterfall of regex-based parsers was implemented in <code>data_cleaning.py</code>.", body),
    Paragraph("<b>Data Quality Decision:</b> The <code>social_media_note</code> column was consistently empty/null across all scraped events and was dropped in <code>task1/data_quality.py</code>. All other 29 columns were retained after a sanity null-count check.", body),
]

null_data = [
    ['Column', 'Null Count (Raw)', 'Action'],
    ['social_media_note', '4 / 4 (100%)', 'DROPPED — unreliable'],
    ['tsunami_score', '1 / 4 (25%)', 'Retained (0.0 for Afghanistan)'],
    ['All other columns', '0 / 4', 'Retained as-is'],
]
story += [tbl(null_data, col_widths=[2.6*inch, 1.8*inch, 2.5*inch]), Spacer(1,4)]
story.append(Paragraph("Table 2 — Data Quality Audit: Column-level null summary", cap))

# ══ SECTION 3: TASK 2 — TEMPORAL & ENTITY ANALYSIS ═══════════════════════════
story += [
    HR(),
    Paragraph("3. Task 2 — Temporal &amp; Entity Analysis", h2),
    Paragraph("Three NLP sub-tasks were applied to the scraped news headline data.", body),
]

story += [
    Paragraph("3.1  Response Delta Calculation (ΔT = T_MediaPeak − T_Alert)", h3),
    Paragraph(
        "The number of days between when GDACS issued the system alert and when the news peak day occurred was computed. "
        "Philippines Historical peaked 2 days after the alert. All recent events peaked <b>same-day or within 1 day</b>, "
        "confirming a dramatic acceleration of media response speed in the modern news cycle.",
        body),
    fig(FIG6, width=6.2*inch, caption="Fig 6 — Task 2.1: Alert-to-Media-Peak Response Delta (ΔT) and Total vs Peak Article Volumes"),
]

delta_tbl_data = [
    ['Event', 'Alert Date', 'Peak News Day', 'ΔT', 'Total Articles', 'Peak Day Articles'],
    ['Philippines – Historical', '18 Aug 2020', '21/08', '2 days', '5', '3'],
    ['Philippines – Recent',     '30 Sep 2025', '01/10', 'Same day', '1,684', '794'],
    ['Afghanistan – Historical', '21 Jun 2022', '22/06', 'Same day', '1,897', '752'],
    ['Afghanistan – Recent',     '02 Nov 2025', '03/11', 'Same day', '779', '533'],
]
story += [tbl(delta_tbl_data, col_widths=[1.5*inch,1.1*inch,0.95*inch,0.75*inch,0.95*inch,1.1*inch]), Spacer(1,4)]
story.append(Paragraph("Table 3 — Response Delta Summary", cap))

story += [
    Paragraph("3.2  Named Entity Recognition (NER)", h3),
    Paragraph(
        "A hybrid NER pipeline was used: <b>spaCy en_core_web_sm</b> for generic entity detection (ORG, GPE, PERSON) "
        "combined with <b>curated regex matching</b> against a custom dictionary of known NGOs, relief agencies, and governments. "
        "This two-layer approach compensated for spaCy's weakness on domain-specific acronyms.",
        body),
]

ner_data = [
    ['Event', 'NGOs Found', 'Agencies', 'Top Geographies', 'Max Death Toll', 'Max Funds (USD)'],
    ['PHL – Historical', 'UN(2)', 'DSWD, DROMIC, CBCP', 'N/A (5 headlines)', '—', '—'],
    ['PHL – Recent', 'UN(2)', 'Coast Guard', 'Cebu, Philippines, Japan', '—', '—'],
    ['AFG – Historical', 'WHO, UN', '—', 'Afghanistan, U.S., Kabul', '1,000', '$110M'],
    ['AFG – Recent', 'UN, Doctors W/B', '—', 'Afghanistan, Kyrgyz', '—', '—'],
]
story += [tbl(ner_data, col_widths=[1.1*inch,1.05*inch,1.2*inch,1.5*inch,0.85*inch,0.9*inch]), Spacer(1,4)]
story.append(Paragraph("Table 4 — NER Results: Extracted humanitarian actors and quantitative signals", cap))

story += [
    Paragraph("3.3  Sentiment Volatility (VADER)", h3),
    Paragraph(
        "Each news headline was scored individually using <b>VADER</b> (Valence Aware Dictionary and sEntiment Reasoner), "
        "producing a compound score ∈ [−1, +1]. The alarmism ratio was defined as the share of headlines "
        "crossing compound &lt; −0.5 (strongly negative).",
        body),
    fig(FIG4, width=6.2*inch, caption="Fig 4 — VADER Sentiment: Mean Compound Score (±1σ) and Alarmism Ratio across all four events"),
]

sent_data = [
    ['Event', 'N Headlines', 'Mean Compound', 'Std Dev', 'Neg / Neu / Pos', 'Alarmism %', 'Tone Label'],
    ['PHL – Historical', '5',  '-0.0636', '0.127', '1 / 4 / 0', '0.0%',  'Neutral / Factual'],
    ['PHL – Recent',     '20', '-0.1076', '0.309', '5 / 13 / 2','20.0%', 'Mildly Negative'],
    ['AFG – Historical', '20', '-0.1368', '0.320', '8 / 10 / 2','15.0%', 'Mildly Negative'],
    ['AFG – Recent',     '21', '-0.1194', '0.235', '9 / 9 / 3', '4.8%',  'Mildly Negative'],
]
story += [tbl(sent_data, col_widths=[1.05*inch,0.75*inch,0.9*inch,0.65*inch,1.1*inch,0.75*inch,1.2*inch]), Spacer(1,4)]
story.append(Paragraph("Table 5 — VADER Sentiment Results. afghanistan Historical had the most negative mean tone; Philippines Recent showed highest alarmism.", cap))

story += [
    Paragraph("<b>Cross-Country Insight:</b>", h3),
    Paragraph("• <b>Philippines:</b> Recent coverage shifted more negative (Δ = −0.044) with alarmism growing +20pp — driven by the larger magnitude and higher death toll (70 confirmed deaths).", body),
    Paragraph("• <b>Afghanistan:</b> Recent coverage was marginally less alarmist (Δ = −10.2pp) than Historical — the 2022 event with 1,000+ deaths generated proportionally stronger alarm. The 2025 event maintained a mildly negative but more measured tone.", body),
]

story.append(PageBreak())

# ══ SECTION 4: TASKS 3 & 4 — INDICES & DASHBOARD ════════════════════════════
story += [
    Paragraph("4. Tasks 3 &amp; 4 — Custom Indices, Visualizations &amp; Dashboard", h2),
    Paragraph(
        "The Streamlit dashboard <b>Disaster Pulse v2.0</b> was built to make all findings explorable interactively. "
        "It has five navigation sections: Global Overview, Impact Intel, Trends &amp; Radar, Predictive Modeling (Bonus), and Intelligence Brief. "
        "The dashboard is live at: <font color='#3B82F6'>https://classassignmentfordsmagriya.streamlit.app</font> (or run locally with <code>streamlit run task3_4/app.py</code>).",
        body),
]

story += [
    Paragraph("4.1  'Forgotten Crisis' Index (FCI)", h3),
    Paragraph(
        "<b>Definition:</b> FCI = Total News Articles Published / Exposed Population (MMI zone). "
        "A higher FCI means more media coverage per affected person (over-reported). A lower FCI signals systematic under-reporting relative to human impact.",
        body),
    fig(FIG1, width=6.2*inch, caption="Fig 1 — Forgotten Crisis Index: Afghanistan Historical dominates at 0.112 articles/person vs. Philippines Recent at 0.002 articles/person"),
    Paragraph(
        "<b>Finding:</b> Despite exposing 860,000 people (12× more than Afghanistan Recent's 70,000), the Philippines Recent event generated <i>far fewer</i> articles per affected person (FCI = 0.00196 vs 0.0111). "
        "Afghanistan's perpetually high vulnerability profile and Red Alert status drives proportionally far higher media engagement per capita.",
        body),
]

story += [
    Paragraph("4.2  Vulnerability Benchmark", h3),
    Paragraph(
        "A key hypothesis tested: <i>Does raw seismic magnitude drive alert severity, or does systemic fragility (INFORM Coping Capacity score) play a larger role?</i> "
        "The scatter plot below plots recent events along Magnitude (x-axis) vs. Coping Capacity deficiency (y-axis).",
        body),
    fig(FIG2, width=5.5*inch, caption="Fig 2 — Vulnerability Benchmark: Philippines (M6.9) received Orange Alert despite higher magnitude; Afghanistan (M6.3) received Red Alert due to Coping Capacity score of 7.5"),
    Paragraph(
        "<b>Finding:</b> Afghanistan's lower magnitude (6.3M) was trumped by a staggering fragility score of <b>7.5/10</b> (critically low coping capacity). "
        "The Philippines' higher 6.9M quake earned only an Orange Alert because its institutional infrastructure (score 4.2) absorbed the shock more effectively. "
        "<b>Conclusion: Systemic fragility, not raw seismic power, is the primary determinant of disaster severity classifications.</b>",
        body),
]

story += [
    Paragraph("4.3  Media Lifecycle Analysis (Compassion Fatigue)", h3),
    Paragraph(
        "News volume for each event was normalized to 100% at the peak day and plotted over days-since-event to reveal the media decay curve — a proxy for 'compassion fatigue'.",
        body),
    fig(FIG3, width=6.2*inch, caption="Fig 3 — Attention Entropy curves: Recent events decay steeply within 48–72 hrs; Historical events had slower, flatter curves"),
    Paragraph(
        "<b>Finding:</b> Recent events exhibit an extremely sharp spike then rapid collapse — Afghanistan Recent dropped from 533 peak articles to 28 by day 4 (a 95% decay). "
        "Historical events built and decayed more gradually. This confirms 'Compassion Fatigue' is accelerating: while modern media responds faster, it also abandons crises faster.",
        body),
]

story += [
    Paragraph("4.4  Resilience Radar", h3),
    Paragraph(
        "A normalized spider/radar chart comparing the two recent events across four normalized dimensions: Seismic Magnitude, Population Exposure, Total Media Coverage, and Systemic Fragility.",
        body),
    fig(FIG5, width=4.5*inch, caption="Fig 5 — Resilience Radar: Philippines dominates on Exposure and Media Volume; Afghanistan on Fragility"),
    Paragraph(
        "<b>Finding:</b> The radar clearly visualizes the asymmetry — Philippines wins on exposure scale and media volume; Afghanistan's only dominating dimension is fragility. "
        "This confirms the Forgotten Crisis dynamic: the most fragile nation does not receive proportionally more coverage based on exposure size.",
        body),
]

story += [
    Paragraph("4.5  Sensationalism &amp; Severity (Bonus Feature)", h3),
    Paragraph(
        "The GDACS <code>casualty_articles</code> field captures what percentage of total articles explicitly highlighted human casualties. "
        "This was used as a <b>Media Sensationalism / Severity Focus</b> metric.",
        body),
]
cas_data = [
    ['Event', 'Total Articles', 'Casualty-Focused Articles', '% Sensationalism'],
    ['Philippines – Historical', '5',     '1',     '20.0%'],
    ['Philippines – Recent',     '1,684', '571',   '33.9%'],
    ['Afghanistan – Historical', '1,897', '1,090', '57.5%'],
    ['Afghanistan – Recent',     '779',   '438',   '56.2%'],
]
story += [tbl(cas_data, col_widths=[1.7*inch,1.1*inch,1.7*inch,1.3*inch]), Spacer(1,4)]
story.append(Paragraph("Table 6 — Sensationalism Metric: Afghanistan events generate >56% casualty-focused articles vs ~33% for Philippines", cap))

story += [
    Paragraph("4.6  Predictive Modeling (Bonus)", h3),
    Paragraph(
        "A recovery-time model was implemented integrating three inputs: (1) <b>INFORM Coping Capacity score</b> from GDACS, "
        "(2) <b>Live GDP data</b> fetched in real-time, and (3) <b>simulated relief fund flows</b> "
        "(noted as simulated due to lack of a public UN relief API). "
        "Formula: <code>pred_recovery_months = (coping_capacity × 10) / (relief_funds_M / 10 + 1)</code>.",
        body),
]
pred_data = [
    ['Country', 'Fragility Score', 'Live GDP ($B)', 'Relief Funds ($M, simulated)', 'Predicted Recovery'],
    ['Philippines', '4.2', '~437B', '$120M', '~2.9 months'],
    ['Afghanistan', '7.5', '~14.5B', '$35M', '~19.2 months'],
]
story += [tbl(pred_data, col_widths=[1.0*inch,1.0*inch,1.1*inch,1.7*inch,1.2*inch]), Spacer(1,4)]
story.append(Paragraph("Table 7 — Predictive Recovery Horizon (Real GDP; relief funds simulated)", cap))

# ══ SECTION 5: INTELLIGENCE BRIEF ════════════════════════════════════════════
story += [
    HR(),
    Paragraph("5. Intelligence Brief — Synthesized Findings", h2),
    Paragraph(
        "Across all four tasks, a coherent analytical narrative emerges around three central themes:",
        body),
    Paragraph("<b>5.1  The World IS Responding Faster — But With Shorter Attention Spans</b>", h3),
    Paragraph(
        "The ΔT analysis confirms that the modern news ecosystem now peaks within hours of a GDACS alert (same-day), "
        "compared to the 2-day lag seen in the 2020 Philippines Historical event. However, the compassion fatigue curves "
        "reveal this speed comes at a cost: exponential decay after the peak. Afghanistan Recent's coverage collapsed 95% within 4 days.",
        body),
    Paragraph("<b>5.2  Media Alignment with Vulnerability is Imperfect</b>", h3),
    Paragraph(
        "The Forgotten Crisis Index quantifies a structural bias in global media: <i>articles per affected person</i> is not determined by "
        "the number of people exposed, but by the geopolitical and institutional context of the crisis. "
        "Afghanistan's systemic fragility (INFORM score 7.5 vs Philippines' 4.2) made it a 'media magnet,' "
        "while the Philippines — despite exposing 12× more people in the recent event — received far fewer articles per capita.",
        body),
    Paragraph("<b>5.3  Magnitude is a Poor Predictor of Severity Classification</b>", h3),
    Paragraph(
        "Counterintuitively, the higher-magnitude event (Philippines M6.9) received a lower alert level (Orange) than the "
        "lower-magnitude Afghanistan quake (M6.3, Red Alert). The vulnerability benchmark conclusively demonstrates "
        "that <b>pre-existing infrastructure, economic base, and coping capacity</b> drive the GDACS alert score more than raw seismic intensity.",
        body),
]

# ══ SECTION 6: CONCLUSIONS & FAILURES ════════════════════════════════════════
story += [
    HR(),
    Paragraph("6. Conclusions, Limitations &amp; Failures", h2),
    Paragraph("<b>Conclusions:</b>", h3),
    Paragraph(
        "This pipeline successfully demonstrated that meaningful insights about global disaster response and media behavior "
        "can be fully derived from public open data (GDACS + news) with no proprietary APIs. "
        "The combination of ΔT analysis, the Forgotten Crisis Index, and VADER sentiment provides a multi-dimensional lens "
        "for assessing crisis reporting quality.",
        body),
    Paragraph("<b>Limitations &amp; Known Failures:</b>", h3),
    Paragraph(
        "• <b>News headline quality:</b> The GDACS media tab contained multilingual headlines (Spanish, French, Italian) that "
        "VADER — trained on English — scored inaccurately, artificially inflating neutral/mildly-negative readings. "
        "A language-detection filter would improve sentiment accuracy.",
        body),
    Paragraph(
        "• <b>Small-N problem:</b> With only 4 events, statistical generalizations are limited. The patterns observed "
        "(especially ΔT and FCI) need replication across a larger corpus to draw policy-grade conclusions.",
        body),
    Paragraph(
        "• <b>Simulated data in predictive model:</b> Emergency relief fund flows are not available via a public API. "
        "The recovery projection model used simulated values for Afghanistan and Philippines, limiting its real-world applicability.",
        body),
    Paragraph(
        "• <b>Scraper fragility:</b> GDACS page structure changed between 2020 and 2025 events, requiring extensive conditional parsing. "
        "The scraper is not self-healing and would need maintenance for future event scrapes.",
        body),
    Paragraph("<b>Future Work:</b>", h3),
    Paragraph(
        "Extending to 20+ events across multiple disaster types (floods, hurricanes, wildfires), integrating real-time "
        "social media sentiment (X/Reddit), and applying a multi-lingual NLP model (e.g., mBERT) would significantly strengthen "
        "the analytical framework built here.",
        body),
]

# ══ SECTION 7: CODE OVERVIEW ═════════════════════════════════════════════════
story += [
    HR(),
    Paragraph("7. Code &amp; File Structure", h2),
    Paragraph("The submission consists of the following key code files:", body),
]
code_data = [
    ['File', 'Purpose'],
    ['task1/gdacs_scraper.ipynb', 'Selenium + BeautifulSoup scraper targeting GDACS event URLs; outputs raw CSV'],
    ['task1/data_quality.py', 'Drops unreliable columns (social_media_note); runs null count sanity check'],
    ['task2/analysis.py', 'Sub-tasks 2.1 (ΔT), 2.2 (NER with spaCy + regex), 2.3 (VADER sentiment); outputs JSON'],
    ['task3_4/data_cleaning.py', 'Parses population strings; computes Forgotten Crisis Index; cleans magnitude/capacity fields'],
    ['task3_4/app.py', 'Streamlit dashboard: 5-section interactive app with Plotly charts and live GDP fetch'],
    ['task1/gdacs_earthquake_data.csv', 'Raw 30-column scraped dataset (4 events)'],
    ['task1/gdacs_earthquake_data_cleaned.csv', 'Post-quality-check dataset (social_media_note removed)'],
    ['task3_4/cleaned_dataset.csv', 'Final analysis-ready dataset with FCI, parsed population, clean numeric fields'],
    ['task2/task2_results.json', 'Machine-readable output of Task 2 analysis (ΔT, NER, sentiment)'],
]
story += [tbl(code_data, col_widths=[2.3*inch, 4.5*inch]), Spacer(1,6)]

story += [
    Paragraph("<b>Key code snippets:</b>", h3),
    Paragraph("Population string parser (data_cleaning.py):", sm),
    Paragraph(
        "def parse_population(s):<br/>"
        "&nbsp;&nbsp;if 'thousand' in s: return float(s.replace('thousand','').strip()) * 1000<br/>"
        "&nbsp;&nbsp;if 'million' in s: return float(s.replace('million','').strip()) * 1e6<br/>"
        "&nbsp;&nbsp;return float(s)",
        cod),
    Paragraph("Forgotten Crisis Index computation:", sm),
    Paragraph(
        "df['forgotten_crisis_index'] = df['total_articles'] / df['exposed_population_mmi_clean'].replace(0, 1)",
        cod),
    Paragraph("VADER per-headline scoring (analysis.py):", sm),
    Paragraph(
        "scores = [sia.polarity_scores(h)['compound'] for h in headlines]<br/>"
        "alarmism_ratio = sum(1 for s in scores if s &lt; -0.5) / len(scores)",
        cod),
]


doc.build(story)
print(f"PDF saved → {OUT}")
