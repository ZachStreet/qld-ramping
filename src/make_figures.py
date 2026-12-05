"""Make the README figures from data/processed/ and results/.

Usage: python src/make_figures.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

BLUE, RED, AMBER, GREY, INK = "#0b4f8a", "#c1121f", "#d97706", "#9aa2b1", "#10131a"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": GREY, "axes.titleweight": "bold", "axes.titlesize": 13})

top = pd.read_csv("data/processed/top26_quarter.csv")
top["date"] = pd.to_datetime(top.quarter + "-01")
hq = pd.read_csv("data/processed/hospital_quarter.csv")
hq["date"] = pd.to_datetime(hq.quarter + "-01")
chg = pd.read_csv("results/hospital_change_2025Q2_to_2026Q2.csv")
depth = pd.read_csv("results/delay_depth_by_quarter.csv")
depth["date"] = pd.to_datetime(depth.quarter + "-01")


def quarter_axis(ax):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[6, 12]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))


def label_end(ax, s, d, color, fmt="{:.1f}%"):
    s, d = s.dropna(), d[s.dropna().index]
    ax.annotate(fmt.format(s.iloc[-1]), (d.iloc[-1], s.iloc[-1]), xytext=(6, 0),
                textcoords="offset points", color=color, fontweight="bold", va="center")


# Figure 1: share of patients missing each target, top 26 combined ---------------------------
fig, ax = plt.subplots(figsize=(10, 5))
series = [
    (top.ramping_pct, RED, "Ambulance patients waiting >30 min to be handed over (ramping)"),
    (100 - top.stay_within_4h_pct, BLUE, "ED patients staying >4 hours"),
    (100 - top.admit_within_4h_pct, AMBER, "Admitted patients waiting >4 hours for a bed"),
]
for s, c, lab in series:
    ax.plot(top.date, s, color=c, lw=2.4, marker="o", ms=3.5, label=lab)
    label_end(ax, s, top.date, c)
for q in ["2025-06-01", "2026-06-01"]:
    ax.axvspan(pd.Timestamp(q) - pd.Timedelta(days=40), pd.Timestamp(q) + pd.Timedelta(days=40), color="#eef0f3", zorder=0)
ax.set_ylim(25, 80); ax.set_ylabel("% missing the target")
ax.set_title("Ramping fell, but patients kept waiting longer inside the ED", loc="left")
ax.legend(frameon=False, loc="upper left", fontsize=9.5); ax.grid(axis="y", color="#dfe2e7"); quarter_axis(ax)
fig.text(0.01, 0.01, "26 largest Queensland public EDs combined, by quarter. Shaded: Jun 2025 and Jun 2026 quarters. "
         "ED data for Sep 2026 not yet published.", fontsize=8.5, color="#5a6170")
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig("figures/fig1_targets_missed.png", dpi=160)

# Figure 2: hospital-level change, Jun 2025 -> Jun 2026 quarter ------------------------------
fig, ax = plt.subplots(figsize=(8.5, 6.2))
ax.axhline(0, color=GREY, lw=1); ax.axvline(0, color=GREY, lw=1)
ax.scatter(chg.d_ramping, chg.d_stay4h, s=46, color=BLUE, alpha=.85, zorder=3)
for _, r in chg.iterrows():
    if abs(r.d_ramping) > 10 or abs(r.d_stay4h) > 5:
        name = r.area.replace("Royal Brisbane & Women's", "RBWH").replace(" University", "")
        ax.annotate(name, (r.d_ramping, r.d_stay4h), xytext=(5, 4), textcoords="offset points", fontsize=8.5, color=INK)
r = chg.d_ramping.corr(chg.d_stay4h)
ax.set_xlabel("Change in ramping rate (percentage points)  ← ramping fell")
ax.set_ylabel("Change in % leaving ED within 4 hours (points)")
ax.set_title(f"No hospital-level trade-off (r = {r:.2f})", loc="left")
ax.text(0.02, 0.03, "Each dot is one of the 26 hospitals,\nJun 2025 quarter vs Jun 2026 quarter",
        transform=ax.transAxes, ha="left", va="bottom", fontsize=8.5, color="#5a6170")
ax.grid(color="#eef0f3"); fig.tight_layout(); fig.savefig("figures/fig2_hospital_change.png", dpi=160)

# Figure 3: Gold Coast -----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.3), sharey=True)
for ax, area, title in [(axes[0], "Gold Coast University", "Gold Coast University Hospital"),
                        (axes[1], "Robina", "Robina Hospital")]:
    g = hq[hq.area == area]
    ax.plot(g.date, g.ramping_pct, color=RED, lw=2.4, marker="o", ms=3, label="Ramping %")
    ax.plot(g.date, g.stay_within_4h_pct, color=BLUE, lw=2.4, marker="o", ms=3, label="% leaving ED within 4 h")
    ax.axvline(pd.Timestamp("2025-12-01"), color=INK, ls=":", lw=1, alpha=.6)
    ax.set_title(title, loc="left", fontsize=12); ax.grid(axis="y", color="#dfe2e7"); ax.set_ylim(0, 70)
    quarter_axis(ax)
axes[0].legend(frameon=False, loc="lower left", fontsize=9.5)
fig.suptitle("Gold Coast: ramping halved in one quarter; the ED 4-hour rate didn't move",
             x=0.01, ha="left", fontweight="bold", fontsize=13)
fig.tight_layout(); fig.savefig("figures/fig3_gold_coast.png", dpi=160)

# Figure 4: fewer delayed, but longer --------------------------------------------------------
fig, ax1 = plt.subplots(figsize=(10, 4.4))
ax1.bar(depth.date, depth.ramping_pct, width=60, color="#f3c9cc", label="Share of ambulances delayed >30 min (left)")
ax1.set_ylabel("% of ambulances delayed"); ax1.set_ylim(0, 75)
ax2 = ax1.twinx()
ax2.plot(depth.date, depth.overrun_min_per_delayed_amb, color=RED, lw=2.4, marker="o", ms=3.5,
         label="Average minutes past 30, per delayed ambulance (right)")
ax2.set_ylabel("Minutes past the 30-min target"); ax2.set_ylim(0, 60); ax2.spines["right"].set_visible(True)
label_end(ax2, depth.overrun_min_per_delayed_amb, depth.date, RED, "{:.0f} min")
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, frameon=False, loc="upper left", fontsize=9.5, ncol=1); quarter_axis(ax1)
ax1.set_title("Fewer ambulances delayed, but each delay is getting longer again", loc="left")
fig.text(0.01, 0.01, "Overrun = lost minutes per ambulance ÷ share delayed. Lost minutes are a Queensland Health "
         "operational measure, not a formal KPI.", fontsize=8.5, color="#5a6170")
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig("figures/fig4_delay_depth.png", dpi=160)
# Figure 5: monthly ramping with context events -------------------------------------------------
mm = pd.read_csv("data/raw/post_by_hospital_monthly_2023-2026.csv")
mm = mm.pivot_table(index=["area", "year", "month"], columns="metric", values="value").reset_index()
mm["arr"] = mm.n30 / (mm.pct30 / 100)
mm["date"] = pd.to_datetime(mm.year.astype(str) + "-" + mm.month + "-01", format="%Y-%b-%d")
mon = mm.groupby("date").apply(lambda x: 100 - x.n30.sum() / x.arr.sum() * 100, include_groups=False)

fig, ax = plt.subplots(figsize=(11, 5.2))
spans = [("2025-06-05", "2025-08-29", "#e8eef6", "Nurses' industrial action"),
         ("2025-07-01", "2025-08-31", "#fbe3e4", "Record flu peak")]
ax.axvspan(pd.Timestamp(spans[0][0]), pd.Timestamp(spans[0][1]), color=spans[0][2], zorder=0, label=spans[0][3])
ax.axvspan(pd.Timestamp(spans[1][0]), pd.Timestamp(spans[1][1]), ymin=0, ymax=0.18, color="#f3b7bb", zorder=1, label=spans[1][3])
ax.plot(mon.index, mon.values, color=RED, lw=2.2, marker="o", ms=3, zorder=3)
events = [("2023-06-15", "Putting Patients\nFirst plan"), ("2023-08-03", "Satellite\nhospitals open"),
          ("2023-11-17", "Ipswich\nramp death"), ("2024-10-26", "Change of\ngovernment"),
          ("2025-03-07", "Cyclone\nAlfred"), ("2025-07-01", "24-hour ED\ndirective"),
          ("2025-09-10", "GCUH +70\nsub-acute beds"), ("2025-11-15", "Gladstone transit\nlounge"),
          ("2026-05-20", "Mater\nSpringfield")]
for i, (d, lab) in enumerate(events):
    t = pd.Timestamp(d); y = 52.5 if i % 2 == 0 else 49.0
    ax.axvline(t, color=INK, ls=":", lw=0.9, alpha=.55, zorder=2)
    ax.text(t, y, lab, ha="center", va="bottom", fontsize=8, color=INK,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=.9))
ax.set_ylim(30, 57); ax.set_ylabel("Ramping, % (26 major EDs, monthly)")
ax.set_title("Ramping by month, with what else was happening", loc="left")
ax.legend(frameon=False, loc="lower left", fontsize=9); ax.grid(axis="y", color="#dfe2e7"); quarter_axis(ax)
fig.text(0.01, 0.01, "Sources for events: docs/context_timeline.md", fontsize=8.5, color="#5a6170")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("figures/fig5_timeline.png", dpi=160)
print("figures written")
