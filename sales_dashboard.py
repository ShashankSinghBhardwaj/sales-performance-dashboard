import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io

OUTPUT = "/mnt/user-data/outputs/Sales_Performance_Dashboard.pdf"

# ── PALETTE ────────────────────────────────────────────────────────────────
BLUE        = "#1A56DB"
BLUE_LIGHT  = "#BFDBFE"
BLUE_DARK   = "#1E40AF"
NAVY        = "#0A0A0A"
GRAY        = "#6B7280"
BG          = "#F8FAFC"
WHITE       = "#FFFFFF"
RED         = "#EF4444"
GREEN       = "#10B981"
ORANGE      = "#F59E0B"
PURPLE      = "#8B5CF6"
TEAL        = "#14B8A6"

# ── SAMPLE DATASET ─────────────────────────────────────────────────────────
np.random.seed(7)

months     = ["Jan","Feb","Mar","Apr","May","Jun",
              "Jul","Aug","Sep","Oct","Nov","Dec"]
regions    = ["North","South","East","West"]
categories = ["Electronics","Clothing","Food","Furniture","Sports"]

# Monthly revenue (Q3 dip — matches resume bullet)
revenue = np.array([142000, 158000, 175000, 163000, 181000, 194000,
                    172000, 165000, 148000, 188000, 210000, 235000])

# Orders per month
orders = (revenue / np.random.uniform(420, 480, 12)).astype(int)

# Region sales
region_sales = {"North": 320000, "South": 285000,
                "East":  198000, "West":  247000}

# Category sales
cat_sales = {"Electronics": 380000, "Clothing": 210000,
             "Food": 175000, "Furniture": 145000, "Sports": 140000}

# Monthly target
target = np.array([150000]*6 + [180000]*6)

# KPIs
total_rev    = revenue.sum()
total_orders = orders.sum()
avg_order    = total_rev / total_orders
q3_drop      = ((revenue[8] - revenue[5]) / revenue[5]) * 100  # Sep vs Jun

df_monthly = pd.DataFrame({"Month": months, "Revenue": revenue,
                            "Orders": orders, "Target": target})

# ── HELPER ─────────────────────────────────────────────────────────────────
def fig_to_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    buf.seek(0)
    return buf

def style_ax(ax):
    ax.set_facecolor(BG)
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["left","bottom"]].set_color("#E2E8F0")
    ax.tick_params(colors=GRAY, labelsize=8)

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 1 — Monthly Revenue vs Target (line + area)
# ══════════════════════════════════════════════════════════════════════════════
def chart_revenue_line():
    fig, ax = plt.subplots(figsize=(6, 3.2), facecolor=BG)
    style_ax(ax)
    ax.fill_between(months, revenue/1000, alpha=0.15, color=BLUE)
    ax.plot(months, revenue/1000, color=BLUE, linewidth=2.2,
            marker="o", markersize=5, label="Actual Revenue")
    ax.plot(months, target/1000, color=ORANGE, linewidth=1.6,
            linestyle="--", marker="s", markersize=4, label="Target")
    # Highlight Q3 dip
    ax.axvspan(5.5, 8.5, alpha=0.08, color=RED, label="Q3 Dip Zone")
    ax.annotate(f"Q3 Drop\n{q3_drop:.0f}%",
                xy=(8, revenue[8]/1000), xytext=(9.2, 155),
                fontsize=7.5, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1))
    ax.set_title("Monthly Revenue vs Target (2024)", fontsize=11,
                 fontweight="bold", color=NAVY, pad=8)
    ax.set_ylabel("Revenue (₹ '000)", fontsize=8.5, color=GRAY)
    ax.set_xlabel("Month", fontsize=8.5, color=GRAY)
    ax.legend(fontsize=7.5, framealpha=0, loc="upper left")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"₹{x:.0f}K"))
    fig.tight_layout()
    return fig_to_bytes(fig)

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 2 — Sales by Region (horizontal bar)
# ══════════════════════════════════════════════════════════════════════════════
def chart_region():
    fig, ax = plt.subplots(figsize=(4.5, 3.2), facecolor=BG)
    style_ax(ax)
    rnames = list(region_sales.keys())
    rvals  = [v/1000 for v in region_sales.values()]
    bar_colors = [BLUE, BLUE_LIGHT, TEAL, PURPLE]
    bars = ax.barh(rnames, rvals, color=bar_colors,
                   edgecolor=WHITE, linewidth=0.8, height=0.55)
    for bar, val in zip(bars, rvals):
        ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height()/2,
                f"₹{val:.0f}K", va="center", fontsize=8.5,
                color=NAVY, fontweight="bold")
    ax.set_title("Revenue by Region", fontsize=11, fontweight="bold",
                 color=NAVY, pad=8)
    ax.set_xlabel("Revenue (₹ '000)", fontsize=8.5, color=GRAY)
    ax.set_xlim(0, max(rvals) * 1.25)
    fig.tight_layout()
    return fig_to_bytes(fig)

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 3 — Sales by Category (donut)
# ══════════════════════════════════════════════════════════════════════════════
def chart_category_donut():
    fig, ax = plt.subplots(figsize=(4, 3.2), facecolor=BG)
    ax.set_facecolor(BG)
    cnames = list(cat_sales.keys())
    cvals  = list(cat_sales.values())
    wcolors = [BLUE, BLUE_LIGHT, TEAL, ORANGE, PURPLE]
    wedges, texts, autotexts = ax.pie(
        cvals, labels=cnames, autopct="%1.0f%%", startangle=120,
        colors=wcolors,
        wedgeprops=dict(width=0.55, edgecolor=WHITE, linewidth=1.5),
        pctdistance=0.78, labeldistance=1.1,
        textprops={"fontsize": 7.5, "color": NAVY})
    for at in autotexts:
        at.set_fontsize(7.5)
        at.set_color(WHITE)
        at.set_fontweight("bold")
    ax.set_title("Sales by Category", fontsize=11, fontweight="bold",
                 color=NAVY, pad=8)
    fig.tight_layout()
    return fig_to_bytes(fig)

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 4 — Monthly Orders Bar
# ══════════════════════════════════════════════════════════════════════════════
def chart_orders():
    fig, ax = plt.subplots(figsize=(6, 3.2), facecolor=BG)
    style_ax(ax)
    bar_colors = [RED if m in ["Jul","Aug","Sep"] else BLUE for m in months]
    bars = ax.bar(months, orders, color=bar_colors,
                  edgecolor=WHITE, linewidth=0.6, width=0.65)
    ax.axhline(np.mean(orders), color=ORANGE, linewidth=1.5,
               linestyle="--", label=f"Avg: {np.mean(orders):.0f}")
    for bar, val in zip(bars, orders):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3,
                str(val), ha="center", fontsize=7, color=NAVY, fontweight="bold")
    ax.set_title("Monthly Order Volume (Red = Q3)", fontsize=11,
                 fontweight="bold", color=NAVY, pad=8)
    ax.set_ylabel("Number of Orders", fontsize=8.5, color=GRAY)
    ax.legend(fontsize=8, framealpha=0)
    fig.tight_layout()
    return fig_to_bytes(fig)

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 5 — Revenue Achievement % (gauge-style bar)
# ══════════════════════════════════════════════════════════════════════════════
def chart_achievement():
    achievement = (revenue / target * 100)
    fig, ax = plt.subplots(figsize=(4.5, 3.2), facecolor=BG)
    style_ax(ax)
    bar_colors = [GREEN if a >= 100 else RED if a < 90 else ORANGE
                  for a in achievement]
    bars = ax.bar(months, achievement, color=bar_colors,
                  edgecolor=WHITE, linewidth=0.6, width=0.65)
    ax.axhline(100, color=NAVY, linewidth=1.2, linestyle="--", label="100% Target")
    ax.set_title("Target Achievement %", fontsize=11, fontweight="bold",
                 color=NAVY, pad=8)
    ax.set_ylabel("Achievement (%)", fontsize=8.5, color=GRAY)
    ax.set_ylim(70, 135)
    ax.legend(fontsize=8, framealpha=0)
    patches = [mpatches.Patch(color=GREEN,  label="Achieved"),
               mpatches.Patch(color=ORANGE, label="Near Target"),
               mpatches.Patch(color=RED,    label="Below Target")]
    ax.legend(handles=patches, fontsize=7.5, framealpha=0, loc="upper left")
    fig.tight_layout()
    return fig_to_bytes(fig)

# ══════════════════════════════════════════════════════════════════════════════
#  CHART 6 — Quarter Comparison (grouped bar)
# ══════════════════════════════════════════════════════════════════════════════
def chart_quarters():
    quarters = ["Q1\n(Jan-Mar)", "Q2\n(Apr-Jun)",
                "Q3\n(Jul-Sep)", "Q4\n(Oct-Dec)"]
    q_rev = [revenue[0:3].sum()/1000, revenue[3:6].sum()/1000,
             revenue[6:9].sum()/1000, revenue[9:12].sum()/1000]
    q_tgt = [target[0:3].sum()/1000,  target[3:6].sum()/1000,
             target[6:9].sum()/1000,  target[9:12].sum()/1000]
    x = np.arange(4)
    fig, ax = plt.subplots(figsize=(4.5, 3.2), facecolor=BG)
    style_ax(ax)
    w = 0.35
    b1 = ax.bar(x - w/2, q_rev, w, label="Actual",
                color=[BLUE, BLUE, RED, GREEN], edgecolor=WHITE, linewidth=0.8)
    b2 = ax.bar(x + w/2, q_tgt, w, label="Target",
                color=ORANGE, alpha=0.7, edgecolor=WHITE, linewidth=0.8)
    for bar, val in zip(b1, q_rev):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                f"₹{val:.0f}K", ha="center", fontsize=7,
                color=NAVY, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(quarters, fontsize=8, color=GRAY)
    ax.set_title("Quarterly Revenue vs Target", fontsize=11,
                 fontweight="bold", color=NAVY, pad=8)
    ax.set_ylabel("Revenue (₹ '000)", fontsize=8.5, color=GRAY)
    ax.legend(fontsize=8, framealpha=0)
    fig.tight_layout()
    return fig_to_bytes(fig)

# ══════════════════════════════════════════════════════════════════════════════
#  BUILD PDF
# ══════════════════════════════════════════════════════════════════════════════
W, H = A4
c = canvas.Canvas(OUTPUT, pagesize=A4)
c.setTitle("Sales Performance Dashboard")
c.setAuthor("Shashank Singh Bhardwaj")

# ── HEADER BAR ─────────────────────────────────────────────────────────────
c.setFillColor(colors.HexColor(BLUE))
c.rect(0, H - 28*mm, W, 28*mm, fill=1, stroke=0)
c.setFont("Helvetica-Bold", 17)
c.setFillColor(colors.white)
c.drawString(14*mm, H - 17*mm, "Interactive Sales Performance Dashboard")
c.setFont("Helvetica", 9)
c.setFillColor(colors.HexColor(BLUE_LIGHT))
c.drawString(14*mm, H - 24*mm,
    "Annual Report 2024  •  Multi-Region  •  Shashank Singh Bhardwaj")

# ── KPI CARDS ──────────────────────────────────────────────────────────────
kpis = [
    (f"₹{total_rev/1e6:.2f}M",  "Total Revenue"),
    (f"{total_orders:,}",        "Total Orders"),
    (f"₹{avg_order:.0f}",        "Avg Order Value"),
    (f"{q3_drop:.1f}%",          "Q3 Revenue Drop"),
]
kpi_w = (W - 28*mm) / 4
kpi_y = H - 52*mm
kpi_accent = [BLUE, BLUE, GREEN, RED]
for i, ((val, label), acc) in enumerate(zip(kpis, kpi_accent)):
    kx = 14*mm + i * kpi_w
    c.setFillColor(colors.HexColor("#EFF6FF"))
    c.roundRect(kx, kpi_y, kpi_w - 3*mm, 18*mm, 3, fill=1, stroke=0)
    # top accent line
    c.setFillColor(colors.HexColor(acc))
    c.rect(kx, kpi_y + 15.5*mm, kpi_w - 3*mm, 2.5*mm, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.HexColor(acc))
    c.drawCentredString(kx + (kpi_w - 3*mm)/2, kpi_y + 9*mm, val)
    c.setFont("Helvetica", 7.5)
    c.setFillColor(colors.HexColor(GRAY))
    c.drawCentredString(kx + (kpi_w - 3*mm)/2, kpi_y + 4*mm, label)

# ── ROW 1: Revenue line (wide) + Region bar ─────────────────────────────
cy = H - 120*mm
img1 = ImageReader(chart_revenue_line())
img2 = ImageReader(chart_region())
c.drawImage(img1, 14*mm,   cy, width=118*mm, height=62*mm, preserveAspectRatio=True)
c.drawImage(img2, 135*mm,  cy, width=62*mm,  height=62*mm, preserveAspectRatio=True)

# ── ROW 2: Orders + Category donut ─────────────────────────────────────
cy = H - 190*mm
img3 = ImageReader(chart_orders())
img4 = ImageReader(chart_category_donut())
c.drawImage(img3, 14*mm,   cy, width=115*mm, height=62*mm, preserveAspectRatio=True)
c.drawImage(img4, 132*mm,  cy, width=65*mm,  height=62*mm, preserveAspectRatio=True)

# ── ROW 3: Achievement + Quarters ──────────────────────────────────────
cy = H - 260*mm
img5 = ImageReader(chart_achievement())
img6 = ImageReader(chart_quarters())
c.drawImage(img5, 14*mm,   cy, width=92*mm,  height=62*mm, preserveAspectRatio=True)
c.drawImage(img6, 109*mm,  cy, width=88*mm,  height=62*mm, preserveAspectRatio=True)

# ── FOOTER ─────────────────────────────────────────────────────────────────
c.setFillColor(colors.HexColor("#F1F5F9"))
c.rect(0, 0, W, 10*mm, fill=1, stroke=0)
c.setFont("Helvetica", 7.5)
c.setFillColor(colors.HexColor(GRAY))
c.drawCentredString(W/2, 3.5*mm,
    "Sales Performance Dashboard  •  Shashank Singh Bhardwaj  •  pubdashashank@gmail.com")

c.save()
print("Saved →", OUTPUT)
