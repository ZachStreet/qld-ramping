"""Build the hospital-quarter dataset: ambulance ramping (POST) joined to ED performance.

Inputs (data/raw):
  post_by_hospital_monthly_2023-2026.csv         monthly POST, long format (from scrape_post_powerbi.js)
  ed_quarterly_all_triage_2023-03_to_2026-06.csv quarterly ED performance, all triage categories

Outputs (data/processed):
  post_quarterly.csv      quarterly ramping per hospital, Mar 2023 - Sep 2026
  hospital_quarter.csv    POST joined to ED, one row per hospital per quarter, Mar 2023 - Jun 2026
  top26_quarter.csv       the 26 hospitals combined, one row per quarter

Usage: python src/build_dataset.py
"""
import pandas as pd

RAW, OUT = "data/raw", "data/processed"

# The POST report uses short names; the ED files use numeric facility codes.
# Hand-written lookup: 26 hospitals, each checked by eye.
POST_NAME_TO_CODE = {
    "Bundaberg": 62, "Caboolture": 30, "Cairns": 214, "Gladstone": 136,
    "Gold Coast University": 936, "Gympie": 68, "Hervey Bay": 69, "Ipswich": 15,
    "Logan": 29, "Mackay": 172, "Maryborough": 71, "Mater": 1, "Mount Isa": 246,
    "Nambour": 49, "Prince Charles": 4, "Princess Alexandra": 11,
    "Queen Elizabeth II": 22, "Queensland Children's": 202, "Redcliffe": 16,
    "Redland": 28, "Robina": 934, "Rockhampton": 141, "Royal Brisbane & Women's": 201,
    "Sunshine Coast University": 32, "Toowoomba": 104, "Townsville": 200,
}
CODE_TO_FACILITY = {
    1: "Mater Hospital Brisbane Public", 4: "The Prince Charles Hospital",
    11: "Princess Alexandra Hospital", 15: "Ipswich Hospital", 16: "Redcliffe Hospital",
    22: "Queen Elizabeth II Jubilee Hospital", 28: "Redland Hospital", 29: "Logan Hospital",
    30: "Caboolture Hospital", 32: "Sunshine Coast University Hospital", 49: "Nambour Hospital",
    62: "Bundaberg Hospital", 68: "Gympie Hospital", 69: "Hervey Bay Hospital",
    71: "Maryborough Hospital", 104: "Toowoomba Hospital", 136: "Gladstone Hospital",
    141: "Rockhampton Hospital", 172: "Mackay Base Hospital", 200: "Townsville University Hospital",
    201: "Royal Brisbane & Women's Hospital", 202: "Queensland Children's Hospital",
    214: "Cairns Hospital", 246: "Mount Isa Base Hospital", 934: "Robina Hospital",
    936: "Gold Coast University Hospital",
}
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def quarterly_post():
    """Monthly POST -> quarterly ramping per hospital, pooled over arrivals."""
    m = pd.read_csv(f"{RAW}/post_by_hospital_monthly_2023-2026.csv")
    w = m.pivot_table(index=["area", "year", "month"], columns="metric", values="value").reset_index()
    assert len(w) == 26 * 45 and w[["pct30", "n30", "lostmin"]].notna().all().all()

    # Ambulance arrivals aren't exported, but n30 / pct30 recovers them (pct30 is rounded
    # to 0.1, so this is accurate to about +/-0.1%).
    w["arrivals"] = w.n30 / (w.pct30 / 100)
    w["lost_total"] = w.lostmin * w.arrivals
    month = w.month.map(MONTHS)
    w["quarter"] = w.year.astype(str) + "-" + (((month - 1) // 3 + 1) * 3).astype(str).str.zfill(2)

    q = (w.groupby(["area", "quarter"])
           .agg(months=("month", "size"), offloaded_30=("n30", "sum"),
                amb_arrivals=("arrivals", "sum"), lost_total=("lost_total", "sum"))
           .reset_index())
    assert (q.months == 3).all(), "every quarter should have 3 months"
    # A quarterly rate is a ratio of totals, not an average of three monthly rates.
    q["post_pct"] = q.offloaded_30 / q.amb_arrivals * 100
    q["ramping_pct"] = 100 - q.post_pct
    q["lost_min_per_amb"] = q.lost_total / q.amb_arrivals
    q["code"] = q.area.map(POST_NAME_TO_CODE)
    assert q.code.notna().all(), q.loc[q.code.isna(), "area"].unique()
    q["facility"] = q.code.map(CODE_TO_FACILITY)
    return q.drop(columns=["months", "lost_total"])


def load_ed():
    e = pd.read_csv(f"{RAW}/ed_quarterly_all_triage_2023-03_to_2026-06.csv")
    assert not e.duplicated(["quarter", "code"]).any()
    e["admissions"] = e.attendances * e.admitted_pct / 100
    return e


def combine(x):
    """Combine hospitals into one figure per quarter, weighting each measure by its own base."""
    adm = x.admissions
    return pd.Series({
        "ramping_pct": 100 - x.offloaded_30.sum() / x.amb_arrivals.sum() * 100,
        "lost_min_per_amb": (x.lost_min_per_amb * x.amb_arrivals).sum() / x.amb_arrivals.sum(),
        "amb_arrivals": x.amb_arrivals.sum(),
        "attendances": x.attendances.sum(),
        "stay_within_4h_pct": (x.stay_within_4h_pct * x.attendances).sum() / x.attendances.sum(),
        "admit_within_4h_pct": (x.admit_within_4h_pct * adm).sum() / adm.sum(),
        "admitted_pct": adm.sum() / x.attendances.sum() * 100,
        # Rough: an attendance-weighted mean of hospital medians is not a true median.
        "median_wait_min_wtd": (x.median_wait_min * x.attendances).sum() / x.attendances.sum(),
        "hospitals": x.code.nunique(),
    })


def main():
    post = quarterly_post()
    ed = load_ed()

    hq = post.merge(ed, on=["code", "quarter"], how="inner", validate="one_to_one")
    # Every ED hospital-quarter must find its POST match (POST runs one quarter longer).
    ed26 = ed[ed.code != 99999]
    assert len(hq) == len(ed26) == 26 * 14, (len(hq), len(ed26))
    assert set(hq.code) == set(POST_NAME_TO_CODE.values())

    top = hq.groupby("quarter").apply(combine, include_groups=False).reset_index()
    # Quarters after the last ED file (Sep 2026): ramping only, ED columns left blank.
    extra = post[~post.quarter.isin(top.quarter)]
    if len(extra):
        ramp_only = (extra.groupby("quarter")
                     .apply(lambda x: pd.Series({
                         "ramping_pct": 100 - x.offloaded_30.sum() / x.amb_arrivals.sum() * 100,
                         "lost_min_per_amb": (x.lost_min_per_amb * x.amb_arrivals).sum() / x.amb_arrivals.sum(),
                         "amb_arrivals": x.amb_arrivals.sum(),
                         "hospitals": x.code.nunique()}), include_groups=False)
                     .reset_index())
        top = pd.concat([top, ramp_only], ignore_index=True)

    post.to_csv(f"{OUT}/post_quarterly.csv", index=False, float_format="%.3f")
    hq.to_csv(f"{OUT}/hospital_quarter.csv", index=False, float_format="%.3f")
    top.to_csv(f"{OUT}/top26_quarter.csv", index=False, float_format="%.3f")
    print(top.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
