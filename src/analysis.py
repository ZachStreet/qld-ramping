"""Did ramping really improve, or did the queue move into the ED?

Reads data/processed/*.csv (run build_dataset.py first) and writes results/key_numbers.json.
Every number quoted in the README comes from this file.

Usage: python src/analysis.py
"""
import json
import pandas as pd
import statsmodels.formula.api as smf

P = "data/processed"
hq = pd.read_csv(f"{P}/hospital_quarter.csv")
top = pd.read_csv(f"{P}/top26_quarter.csv").set_index("quarter")
monthly = pd.read_csv("data/raw/post_by_hospital_monthly_2023-2026.csv")
R = {}

# 1. The headline comparison: June 2025 quarter vs June 2026 quarter, top 26 combined ----------
a, b = top.loc["2025-06"], top.loc["2026-06"]
for k in ["ramping_pct", "stay_within_4h_pct", "admit_within_4h_pct", "lost_min_per_amb",
          "median_wait_min_wtd", "admitted_pct"]:
    R[f"top26_{k}_2025Q2"], R[f"top26_{k}_2026Q2"] = round(a[k], 1), round(b[k], 1)
R["top26_amb_arrivals_change_pct"] = round((b.amb_arrivals / a.amb_arrivals - 1) * 100, 1)
R["top26_attendances_change_pct"] = round((b.attendances / a.attendances - 1) * 100, 1)

# Over the whole series
f, l = top.loc["2023-03"], top.loc["2026-06"]
for k in ["ramping_pct", "stay_within_4h_pct", "admit_within_4h_pct"]:
    R[f"top26_{k}_2023Q1"] = round(f[k], 1)
R["top26_ramping_pct_2026Q3"] = round(top.loc["2026-09", "ramping_pct"], 1)
R["top26_ramping_pct_2025Q3"] = round(top.loc["2025-09", "ramping_pct"], 1)

# Minutes beyond 30 per ambulance that was actually delayed. Lost minutes are averaged over ALL
# ambulances, so dividing by the share delayed gives the average overrun among those who waited.
top["overrun_min_per_delayed_amb"] = top.lost_min_per_amb / (top.ramping_pct / 100)
top[["ramping_pct", "lost_min_per_amb", "overrun_min_per_delayed_amb"]].round(1).to_csv("results/delay_depth_by_quarter.csv")
R["overrun_per_delayed_2025Q2"] = round(top.loc["2025-06", "overrun_min_per_delayed_amb"], 1)
R["overrun_per_delayed_2026Q2"] = round(top.loc["2026-06", "overrun_min_per_delayed_amb"], 1)
R["overrun_per_delayed_2023Q1"] = round(top.loc["2023-03", "overrun_min_per_delayed_amb"], 1)
R["overrun_per_delayed_2026Q3"] = round(top.loc["2026-09", "overrun_min_per_delayed_amb"], 1)

# 2. Patient accounting, June 2025 vs June 2026 quarter ----------------------------------------
def counts(q):
    x = hq[hq.quarter == q]
    return {
        "amb_waited_over_30": (x.amb_arrivals - x.offloaded_30).sum(),
        "ed_stays_over_4h": (x.attendances * (1 - x.stay_within_4h_pct / 100)).sum(),
        "admitted_waited_over_4h": (x.admissions * (1 - x.admit_within_4h_pct / 100)).sum(),
    }
c25, c26 = counts("2025-06"), counts("2026-06")
for k in c25:
    R[f"{k}_2025Q2"], R[f"{k}_2026Q2"] = round(c25[k]), round(c26[k])
    R[f"{k}_change"] = round(c26[k] - c25[k])

# 3. Hospital by hospital: did bigger ramping falls come with bigger ED declines? ---------------
x25 = hq[hq.quarter == "2025-06"].set_index("area")
x26 = hq[hq.quarter == "2026-06"].set_index("area")
chg = pd.DataFrame({
    "d_ramping": x26.ramping_pct - x25.ramping_pct,
    "d_stay4h": x26.stay_within_4h_pct - x25.stay_within_4h_pct,
    "d_admit4h": x26.admit_within_4h_pct - x25.admit_within_4h_pct,
}).sort_values("d_ramping")
chg.round(2).to_csv("results/hospital_change_2025Q2_to_2026Q2.csv")
R["hospitals_ramping_fell"] = int((chg.d_ramping < 0).sum())
R["hospitals_stay4h_fell"] = int((chg.d_stay4h < 0).sum())
R["hospitals_ramping_fell_and_stay4h_fell"] = int(((chg.d_ramping < 0) & (chg.d_stay4h < 0)).sum())
R["hospitals_ramping_rose_and_stay4h_fell"] = int(((chg.d_ramping > 0) & (chg.d_stay4h < 0)).sum())
R["hospitals_ramping_rose"] = int((chg.d_ramping > 0).sum())
R["corr_change_ramping_vs_stay4h"] = round(chg.d_ramping.corr(chg.d_stay4h), 2)
R["corr_change_ramping_vs_admit4h"] = round(chg.d_ramping.corr(chg.d_admit4h), 2)

# 4. Panel model: within a hospital, are quarters with faster offload worse inside the ED? -------
# Hospital fixed effects remove fixed differences between hospitals; quarter fixed effects remove
# statewide shocks (flu seasons, policy). Standard errors clustered by hospital.
for y in ["stay_within_4h_pct", "admit_within_4h_pct", "median_wait_min"]:
    m = smf.ols(f"{y} ~ post_pct + C(area) + C(quarter)", data=hq).fit(
        cov_type="cluster", cov_kwds={"groups": hq.area})
    lo, hi = m.conf_int().loc["post_pct"]
    R[f"panel_{y}"] = {"coef_per_1pt_post": round(m.params.post_pct, 3), "ci95": [round(lo, 3), round(hi, 3)],
                       "p": round(m.pvalues.post_pct, 3), "n": int(m.nobs)}

# 5. Gold Coast: the biggest ramping falls ------------------------------------------------------
gc = hq[hq.area.isin(["Gold Coast University", "Robina"])]
for area in ["Gold Coast University", "Robina"]:
    g = gc[gc.area == area].set_index("quarter")
    R[f"gc_{area}"] = {q: {"ramping": round(g.loc[q, "ramping_pct"], 1), "stay4h": round(g.loc[q, "stay_within_4h_pct"], 1)}
                       for q in ["2025-06", "2025-09", "2025-12", "2026-06"]}

g = hq[hq.area == "Gold Coast University"].set_index("quarter")
R["gcuh_amb_arrivals_2025Q3"] = round(g.loc["2025-09", "amb_arrivals"])
R["gcuh_amb_arrivals_2025Q4"] = round(g.loc["2025-12", "amb_arrivals"])
R["gcuh_amb_arrivals_2025Q2"] = round(g.loc["2025-06", "amb_arrivals"])
R["gcuh_amb_arrivals_2026Q2"] = round(g.loc["2026-06", "amb_arrivals"])
R["gcuh_admit4h_by_quarter"] = {q: round(g.loc[q, "admit_within_4h_pct"], 1) for q in ["2025-09", "2025-12", "2026-03", "2026-06"]}

# 5b. Ipswich around the opening of Mater Hospital Springfield (late May 2026) ---------------------
ip = monthly[monthly.area == "Ipswich"].pivot_table(index=["year", "month"], columns="metric", values="value")
ip["arr"] = ip.n30 / (ip.pct30 / 100)
R["ipswich_monthly_2026"] = {m: {"post_pct": ip.loc[(2026, m), "pct30"], "amb_arrivals": round(ip.loc[(2026, m), "arr"])}
                             for m in ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"]}

# 6. The 44.8% in the media release -------------------------------------------------------------
w = monthly.pivot_table(index=["area", "year", "month"], columns="metric", values="value").reset_index()
w["arr"] = w.n30 / (w.pct30 / 100)
def ramp(sel):
    s = w[sel]; return round(100 - s.n30.sum() / s.arr.sum() * 100, 1)
R["release_check"] = {
    "release_2026Q2": 35.5, "release_same_period_last_year": 44.8,
    "ours_2026Q2": ramp((w.year == 2026) & w.month.isin(["Apr", "May", "Jun"])),
    "ours_2025Q2": ramp((w.year == 2025) & w.month.isin(["Apr", "May", "Jun"])),
    "ours_June2025_month": ramp((w.year == 2025) & (w.month == "Jun")),
    "ours_June2026_month": ramp((w.year == 2026) & (w.month == "Jun")),
    "gc_June2025_month": ramp((w.year == 2025) & (w.month == "Jun") & w.area.isin(["Gold Coast University", "Robina"])),
    "gc_June2026_month": ramp((w.year == 2026) & (w.month == "Jun") & w.area.isin(["Gold Coast University", "Robina"])),
}

json.dump(R, open("results/key_numbers.json", "w"), indent=2)
print(json.dumps(R, indent=2))
print(chg.round(1).to_string())
