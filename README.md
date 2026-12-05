# Did Queensland's ambulance ramping really improve, or did the queue just move inside?

In August 2026 Queensland Health reported that ambulance ramping at its 26 largest hospitals had fallen to 35.5% in the June 2026 quarter, "well down from 44.8 per cent in the same period last year." Over the same period, my [ED performance project](https://github.com/ZachStreet/qld-ed-performance) showed patients spending longer in those same emergency departments.

So which is it? I joined monthly ambulance off-stretcher data for the 26 hospitals to their quarterly ED performance, hospital by hospital, from March 2023 to June 2026.

**Short answer:** ramping really did fall. Ambulance crews are handing patients over faster, and that matters, because it gets them back on the road. But the rest of the hospital didn't speed up, and on the measures that reflect hospital capacity, patients waited longer. The fall in ramping looks like faster handover, not a hospital that's less full. Two other details make the headline look better than it is:

- The "44.8%" in the media release matches the single **month** of June 2025 (44.7% in this data), not the June 2025 **quarter** (42.6%). Like for like, the fall was 7.2 points, not 9.3.
- Fewer ambulances are being delayed, but those that are delayed now wait longer.

![Share of patients missing each target](figures/fig1_targets_missed.png)

## Key numbers: June 2025 quarter vs June 2026 quarter, 26 major EDs combined

| | Jun 2025 | Jun 2026 | Change | Direction |
|---|---|---|---|---|
| Ambulance patients waiting >30 min (ramping) | 42.6% | 35.4% | −7.2 pts | Better |
| Patients leaving the ED within 4 hours | 49.7% | 47.1% | −2.6 pts | Worse |
| Admitted patients getting a bed within 4 hours | 30.4% | 28.5% | −1.9 pts | Worse |
| Average minutes past 30, per delayed ambulance | 29.0 | 33.5 | +4.5 min | Worse |
| Ambulance arrivals | | | +4.1% | |
| ED attendances | | | −0.6% | |

In patient numbers: about **8,600 fewer** ambulance patients waited more than 30 minutes, while about **10,100 more** patients spent more than 4 hours in the ED, and about **4,000 more** admitted patients waited more than 4 hours for a bed. These are not necessarily the same patients; the numbers show where the waiting grew and shrank.

## Why the ED clock matters

Under the national definition, an ED stay starts at the patient's **first recorded contact with ED staff** ([AIHW METEOR](https://meteor.aihw.gov.au/content/716197)). For an ambulance patient that is usually triage, which happens on arrival while they're still on the stretcher. So time spent on the ramp is already counted inside ED length of stay.

That makes the two explanations testable:

- **If hospitals got genuinely less full** (more beds, faster admissions), ramping and ED length of stay should both improve, because ramping happens when the ED has nowhere to put people.
- **If the handover process just got faster** (patients moved off the stretcher into chairs, corridors or a holding area sooner), ramping falls but ED length of stay doesn't improve, because the clock was already running.

The data looks like the second: ramping fell while the 4-hour rate and access to a ward bed both got worse.

## Findings

### 1. The ED got worse almost everywhere, whatever happened to ramping

From June 2025 to June 2026, ramping fell at 17 of the 26 hospitals and rose at 9. The share of patients leaving the ED within 4 hours fell at 19. Of the 9 hospitals where ramping got **worse**, 8 still saw their ED 4-hour rate fall. The ED decline looks like a system-wide trend that was happening regardless of ramping.

### 2. There's no simple hospital-by-hospital trade-off

If ambulance patients were simply being moved from the ramp into the ED, the hospitals with the biggest ramping falls should show the biggest ED declines. They don't: the correlation between the two changes is **r = 0.06**, essentially zero.

![Hospital-level change](figures/fig2_hospital_change.png)

A panel model across all 14 quarters points the same way. With hospital and quarter fixed effects, quarters where a hospital offloaded ambulances faster had slightly *better* ED performance, not worse: +0.09 points on the 4-hour rate per point of POST (95% CI −0.001 to 0.19, p = 0.054) and median waits 0.18 minutes shorter (p = 0.013). That fits ramping and ED crowding being driven by the same thing, hospital occupancy, rather than one being traded for the other.

So "the queue moved inside" is too strong as a general claim, and some of the largest single-hospital falls have local explanations (see below). The better summary is that **ramping improved without the hospital-flow improvement that would normally drive it.**

### 3. The two biggest single-hospital falls have specific local explanations

**Gold Coast.** The two biggest ramping falls were at Gold Coast University Hospital (49.0% → 20.1%) and Robina (48.1% → 11.6%). Most of the drop happened in one quarter, between September and December 2025. Their ED 4-hour rates barely moved: Gold Coast University 39.7% → 39.5%, Robina 53.4% → 55.0% (September 2025 to June 2026). At Gold Coast University, the share of admitted patients getting a bed within 4 hours stayed around 18–20%. Meanwhile its ambulance arrivals *rose*: about 10,400 in the June 2026 quarter, up 15% on the June 2025 quarter (about 9,100). That's partly a recovery, because arrivals had dipped through 2025 from about 10,000 a quarter in 2023–24.

The timing lines up with a capacity change: a 70-bed sub-acute expansion at Gold Coast University Hospital was announced on 10 September 2025 and opened in stages from late that month, with the last 24-bed unit due in early 2026 ([timeline](docs/context_timeline.md)). An ED triage and ambulance offload upgrade had already finished in June 2025, and ramping didn't move after that. But if the new beds had eased the hospital's congestion, bed access and the 4-hour rate should have improved too, and they didn't. More ambulances, faster handover and unchanged ED flow is more consistent with a change in how ambulance patients are received, or where they're sent, than with a less crowded hospital. This data can't confirm which.

![Gold Coast](figures/fig3_gold_coast.png)

**Ipswich** had the third-biggest fall (−17.9 points). Mater Hospital Springfield, a new 186-bed public hospital with an ED in Ipswich's catchment, opened on 20 May 2026, and its ED opened on 25 May. In June 2026 Ipswich's ambulance arrivals fell 16% (from about 3,200 to 2,700 a month) and the share offloaded within 30 minutes jumped from 50% to 65%, and both have stayed there since. Ipswich had been improving since February, but part of its June-quarter result reflects ambulances going somewhere else.

### 4. Fewer delays, but longer ones

Queensland Health also publishes "lost minutes per ambulance": minutes past the 30-minute target, averaged across all ambulances. Dividing by the share of ambulances delayed gives the average overrun for the ones that actually waited. It fell from 39 minutes (March 2023 quarter) to 27 (March 2025), then rose again to 33.5 in June 2026 and 39 in September 2026. The improvement in the headline rate has come with longer waits for the patients still stuck on the ramp.

![Delay depth](figures/fig4_delay_depth.png)

## Checking the media release

My reconstructed figures match Queensland Health's published numbers: 35.4% for the June 2026 quarter (release: 35.5%), and an exact match for all eight hospital rates quoted in the release (Gympie, Nambour, Queensland Children's, Redcliffe, Rockhampton, RBWH, Gold Coast University, Robina).

The "44.8% in the same period last year" doesn't match the June 2025 quarter, which is 42.6% in this data. It does match the **month** of June 2025 (44.7%; the 0.1 gap is rounding in how arrivals are reconstructed). The release's Gold Coast claim works the same way: ramping "plunged 32.7 percentage points to 16.7 per cent in June" matches June 2025 (49.4%) to June 2026 (16.7%) as single months. Comparing a quarter with a single month inflates the year-on-year fall from 7.2 to 9.3 points. I can't be sure that's how 44.8% was calculated, but it's the only month or quarter of 2025 in this data that produces it. (A few earlier periods also come out near 44.7%, such as the June 2023 quarter, but none of them is "the same period last year".)

## What else was going on

I checked Queensland news, government statements, Hansard and union sources for everything over the study period that could affect these numbers: policy changes, new beds and transit lounges, industrial action, disease seasons, disasters and incidents. The full list with sources is in **[docs/context_timeline.md](docs/context_timeline.md)**. The main points:

- **The September 2025 quarter is a spike.** It combined Queensland's record flu season (peak July–August) with the first statewide nurses' and midwives' industrial action in about 20 years (5 June – 29 August). The government blamed the industrial action for the record July figure. Part of the large fall into December 2025, which the government called the "biggest single drop in a decade", is a recovery from that spike, which is why this analysis compares June quarters.
- **Bed block worsened throughout.** Patients medically ready to leave but waiting for aged care or NDIS support rose to about 1,400, around a tenth of all public hospital beds. That matches ED flow and bed access getting worse while ramping improved.
- **New incentives from July 2025.** The 24-hour ED directive withholds funding for ED stays over 24 hours. It targets the longest stays rather than the 4-hour measure, but it's a reminder that what's measured and penalised shapes what hospitals prioritise.
- **New capacity was mostly small or late.** Transit lounges opened from November 2025 (Gladstone) through to after the study period (Ipswich, November 2026). Most Hospital Rescue Plan beds arrive after 2026.

![Timeline](figures/fig5_timeline.png)

## What this can't tell us

- **This is aggregate data.** It shows hospital-level rates, not individual patients, so it can't show whether a specific patient taken off the stretcher sooner then waited longer in a corridor.
- **Correlation, not cause.** The panel model controls for fixed hospital differences and statewide shocks, but not for things that changed within one hospital, like a new transit lounge opening or a new hospital nearby taking ambulances (see Ipswich).
- **Ambulance arrivals are reconstructed** as patients offloaded within 30 minutes ÷ the POST rate. Because POST is rounded to one decimal place, they're accurate to about ±0.1%.
- **Lost minutes is an operational measure,** not a formal performance indicator.
- **The ED data ends in June 2026.** Ramping data for the September 2026 quarter is included (40.9%, still below September 2025's 45.4%), but there's no ED data to compare it with yet.
- **The combined median wait** is an attendance-weighted average of hospital medians, not a true median. It's only used as a rough guide.

## Data and method

| Source | What | Period |
|---|---|---|
| Queensland Health, [*Our Performance*](https://www.performance.health.qld.gov.au/) website | Monthly POST %, patients offloaded within 30 min, lost minutes per ambulance, for each of the 26 largest EDs | Jan 2023 – Sep 2026 |
| Queensland Health, [ED quarterly open data](https://www.data.qld.gov.au/dataset/emergency-departments-quarterly-data) | Attendances, 4-hour rate, admission within 4 hours, median wait | Mar 2023 – Jun 2026 |

There's no download for POST. It's shown in Power BI reports on the *Our Performance* site, so `src/scrape_post_powerbi.js` uses Power BI's built-in chart export to pull every hospital and month. See `data/raw/README.md` for details and checks.

Method notes:
- **Quarterly rates are pooled.** Total patients offloaded within 30 minutes ÷ total ambulance arrivals, not an average of the three monthly rates. Combining the 26 hospitals works the same way, so large hospitals count for more, matching how Queensland Health reports the top 26.
- **Hospital matching** uses a hand-written lookup from the POST report's short names to the ED files' facility codes, with checks that all 26 match in both directions.
- **ED file format drift:** the 2023–2026 ED files aren't consistent. Some quarters write facility codes zero-padded ("00011") and later quarters shorten names ("Princess Alexandra" for "Princess Alexandra Hospital"), so matching uses the numeric code.
- **Validation:** the overlap with my earlier ED project (286 hospital-quarters) is identical, and the reconstructed ramping rates match Queensland Health's published figures (see above).

## Ethics

All data is published, aggregate and at hospital level. It contains no patient-level or identifiable information. Queensland Health already declines to release POST detail for small facilities where patients could be identified, and this project only uses the 26 largest hospitals.

## Run it

```
pip install -r requirements.txt
python src/build_dataset.py   # joins POST to ED -> data/processed/
python src/analysis.py        # every number in this README -> results/key_numbers.json
python src/make_figures.py    # -> figures/
```

`requirements.txt` pins every package (direct and transitive) used with Python 3.13. With those versions the CSVs and `key_numbers.json` rebuild byte-identical. The figures rebuild pixel-identical; the PNG bytes can still differ on another platform, because PNG compression depends on the zlib build that Pillow links against.

## Repository

```
data/raw/          source data and notes on how it was collected
data/processed/    hospital_quarter.csv (joined), top26_quarter.csv, post_quarterly.csv
src/               scrape_post_powerbi.js, build_dataset.py, analysis.py, make_figures.py
results/           key_numbers.json and supporting tables
figures/           charts used above
```

Author: Zachary Street · [zachstreet.github.io](https://zachstreet.github.io) · [LinkedIn](https://www.linkedin.com/in/zachary-street/)
