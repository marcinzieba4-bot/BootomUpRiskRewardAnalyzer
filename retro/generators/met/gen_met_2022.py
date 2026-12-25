#!/usr/bin/env python3
"""
Extend retro/facts/MET.json to 2022-2026 from MetLife, Inc.'s own SEC filings (CIK 1099219).

    python3 -I retro/generators/met/gen_met_2022.py --filings <dir> [--out retro/facts/MET.json]

It first runs gen_met_2018.py (2008-2021), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads:
those of the four earlier generators' docstrings, then

    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-K/A 10-Q 10-Q/A

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_met.json (all ranges). No filing accepted after 2026-12-18 is opened.

What the range adds to the rules of the earlier generators (retro/README.md, "MET 2022-2026"; decided before any model of the range was built):
  - every year from 2021 to 2025 passes the one-off test on its own Q4 release and 10-K and is in at GAAP;
  - the insurance accounting standard of 2023 (long-duration contracts): a year takes the figure of the latest filing that reports it. The
    supplement of 2023-04-17 restates 2022, the FY2023 10-K 2021 too: a vintage each, from its own day; no filing restates an earlier year;
  - the fourth quarter of 2022 stays as released: the supplement restates it without its year-ago quarter, so a rate would mix two standards;
    the change on the quarter before in the Q1 2023 print uses the restated revenue, which is on that print's own standard;
  - from Q1 2023 the statement takes remeasurement gains and losses out of benefits into lines of their own: the benefit ratio stays policyholder
    benefits and claims alone, in both columns;
  - blocks ceded to reinsurers, the acquisition of an asset manager, repurchases and targets on adjusted earnings are text.
"""
import argparse
import contextlib
import glob
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_met as G  # noqa: E402
import gen_met_2010 as H  # noqa: E402
import gen_met_2018 as J  # noqa: E402

BASE_SHA = "c5ac4852aa15e3873c324f25c9ed44645c5ce241ced37af505a079aad9976148"      # the 2008-2021 sheet
REL, XB, NR, E8, E9 = G.REL, H.XB, J.NR, J.E8, J.E9
# market holidays that could follow a filing used here
CLOSED = {"2022-01-17", "2022-02-21", "2022-04-15", "2022-05-30", "2022-06-20", "2022-07-04", "2022-12-26", "2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29",
          "2023-06-19", "2023-07-04", "2023-12-25", "2024-01-01", "2024-01-15", "2024-02-19", "2024-05-27", "2024-06-19", "2024-07-04", "2024-12-25", "2025-01-01", "2025-01-09",
          "2025-01-20", "2025-02-17", "2025-05-26", "2025-06-19", "2025-07-04", "2025-12-25", "2026-01-01", "2026-01-19", "2026-02-16", "2026-05-25", "2026-06-19", "2026-07-03", "2026-12-25"}
E4 = "EX-99.4__*"
OUTL = "MetLife slides of {} (8-K, exhibit 99.{})"
YR = lambda y, more="": f"{y - 2}-{y} EPS and revenue, the {y - 2}-{y} diluted share counts, the business{more}"
BUY = "the $3 billion repurchase authorization of {}"
NEW = {
    "ME164": ("0001099219-22-000003", "eightk", E8, REL.format("Q4 2021"), "the Q4 2021 print and the 2021 year"),
    "ME165": ("0001099219-22-000003", "eightk", "EX-99.3__*", OUTL.format("2022-02-02", 3), "the 2022 outlook (display only)"),
    "ME166": ("0001099219-22-000014", "tenk", "10-K__*", "MetLife FY2021 10-K", YR(2021)),
    "ME167": ("0001099219-22-000106", "eightk", E8, REL.format("Q1 2022"), "the Q1 2022 print"),
    "ME168": ("0001099219-22-000106", "eightk", E9, XB.format("2022-05-04", "Items 2.02, 7.01 and 8.01"), BUY.format(2022)),
    "ME169": ("0001099219-22-000112", "eightk", E8, REL.format("Q2 2022"), "the Q2 2022 print"),
    "ME170": ("0001099219-22-000116", "tenq", "10-Q__*", "MetLife Q2 2022 10-Q", "the second quarter 2022 dividend"),
    "ME171": ("0001099219-22-000172", "eightk", E8, REL.format("Q3 2022"), "the Q3 2022 print"),
    "ME172": ("0001099219-23-000039", "eightk", E8, REL.format("Q4 2022"), "the Q4 2022 print and the 2022 year"),
    "ME173": ("0001099219-23-000039", "eightk", "EX-99.3__*", OUTL.format("2023-02-01", 3), "the 2023 outlook (display only)"),
    "ME174": ("0001099219-23-000045", "tenk", "10-K__*", "MetLife FY2022 10-K", YR(2022)),
    "ME175": ("0001099219-23-000141", "eightk", E8, "MetLife historical financial supplement for 2022 (8-K of 2023-04-17, exhibit 99.1)", "2022 and its quarters restated for the insurance accounting standard of 2023"),
    "ME176": ("0001099219-23-000156", "eightk", E8, REL.format("Q1 2023"), "the Q1 2023 print"),
    "ME177": ("0001099219-23-000156", "eightk", E9, XB.format("2023-05-03", "Items 2.02, 7.01 and 8.01"), BUY.format(2023)),
    "ME178": ("0001193125-23-153472", "eightk", E9, XB.format("2023-05-25", "Items 7.01 and 8.01"), "a block of life insurance and annuities to be reinsured; a further $1 billion repurchase authorization"),
    "ME179": ("0001099219-23-000207", "eightk", E8, REL.format("Q2 2023"), "the Q2 2023 print"),
    "ME180": ("0001099219-23-000209", "tenq", "10-Q__*", "MetLife Q2 2023 10-Q", "the second quarter 2023 dividend"),
    "ME181": ("0001099219-23-000266", "eightk", E8, REL.format("Q3 2023"), "the Q3 2023 print"),
    "ME182": ("0001193125-23-278316", "eightk", E8, NR.format("2023-11-16", "8-K", "99.1"), "the reinsurance of the block completed"),
    "ME183": ("0001099219-24-000028", "eightk", E8, REL.format("Q4 2023"), "the Q4 2023 print and the 2023 year"),
    "ME184": ("0001099219-24-000028", "eightk", E4, OUTL.format("2024-01-31", 4), "the 2024 outlook (display only); the 2023 effect of the reinsured assets"),
    "ME185": ("0001099219-24-000035", "tenk", "10-K__*", "MetLife FY2023 10-K", YR(2023, "; 2021 restated for the insurance accounting standard of 2023")),
    "ME186": ("0001099219-24-000139", "eightk", E8, REL.format("Q1 2024"), "the Q1 2024 print"),
    "ME187": ("0001099219-24-000139", "eightk", E9, XB.format("2024-05-01", "Items 2.02, 7.01 and 8.01"), BUY.format(2024)),
    "ME188": ("0001099219-24-000196", "eightk", E8, REL.format("Q2 2024"), "the Q2 2024 print"),
    "ME189": ("0001099219-24-000201", "tenq", "10-Q__*", "MetLife Q2 2024 10-Q", "the second quarter 2024 dividend"),
    "ME190": ("0001099219-24-000255", "eightk", E8, REL.format("Q3 2024"), "the Q3 2024 print"),
    "ME191": ("0001193125-24-274879", "eightk", E9, XB.format("2024-12-11", "Item 7.01"), "a reinsurance company to be launched with a partner"),
    "ME192": ("0001099219-24-000264", "eightk", E8, NR.format("2024-12-12", "8-K", "99.1"), "the five-year strategy and its targets (display only)"),
    "ME193": ("0001099219-25-000039", "eightk", E8, REL.format("Q4 2024"), "the Q4 2024 print and the 2024 year"),
    "ME194": ("0001099219-25-000039", "eightk", E4, OUTL.format("2025-02-05", 4), "the 2025 outlook (display only)"),
    "ME195": ("0001099219-25-000044", "tenk", "10-K__*", "MetLife FY2024 10-K", YR(2024)),
    "ME196": ("0001099219-25-000133", "eightk", E8, REL.format("Q1 2025"), "the Q1 2025 print"),
    "ME197": ("0001099219-25-000133", "eightk", E9, XB.format("2025-04-30", "Items 2.02, 7.01 and 8.01"), BUY.format(2025)),
    "ME198": ("0001193125-25-107504", "eightk", E8, NR.format("2025-04-30", "8-K", "99.1"), "variable annuities to be reinsured"),
    "ME199": ("0001193125-25-154039", "eightk", E8, NR.format("2025-07-01", "8-K", "99.1"), "the first cession to the reinsurance company launched with a partner"),
    "ME200": ("0001099219-25-000191", "eightk", E8, REL.format("Q2 2025"), "the Q2 2025 print"),
    "ME201": ("0001099219-25-000193", "tenq", "10-Q__*", "MetLife Q2 2025 10-Q", "the second quarter 2025 dividend"),
    "ME202": ("0001099219-25-000227", "eightk", E8, REL.format("Q3 2025"), "the Q3 2025 print"),
    "ME203": ("0001099219-25-000234", "eightk", E9, XB.format("2025-12-01", "Item 7.01"), "the reinsurance of variable annuities completed"),
    "ME204": ("0001099219-25-000239", "eightk", E9, XB.format("2025-12-22", "Item 7.01"), "repurchases of 2025 and those anticipated for 2026"),
    "ME205": ("0001099219-25-000241", "eightk", E8, NR.format("2025-12-30", "8-K", "99.1"), "the acquisition of an asset manager closed"),
    "ME206": ("0001099219-26-000008", "eightk", E8, REL.format("Q4 2025"), "the Q4 2025 print and the 2025 year"),
    "ME207": ("0001099219-26-000008", "eightk", E4, OUTL.format("2026-02-04", 4), "the 2026 outlook (display only)"),
    "ME208": ("0001099219-26-000013", "tenk", "10-K__*", "MetLife FY2025 10-K", YR(2025)),
    "ME209": ("0001099219-26-000032", "eightk", E8, REL.format("Q1 2026"), "the Q1 2026 print"),
    "ME210": ("0001099219-26-000048", "eightk", E8, REL.format("Q2 2026"), "the Q2 2026 print"),
    "ME211": ("0001099219-26-000048", "eightk", E9, XB.format("2026-08-05", "Items 2.02, 7.01 and 8.01"), BUY.format(2026)),
    "ME212": ("0001099219-26-000050", "tenq", "10-Q__*", "MetLife Q2 2026 10-Q", "the second quarter 2026 dividend"),
    "ME213": ("0001099219-26-000058", "eightk", E8, REL.format("Q3 2026"), "the Q3 2026 print"),
    "ME214": ("0001099219-26-000069", "eightk", E9, XB.format("2026-12-15", "Item 8.01"), "a security event at the group benefits portals"),
}
TENQ = {"Q1 2022": "0001099219-22-000108", "Q2 2022": "0001099219-22-000116", "Q3 2022": "0001099219-22-000174", "Q1 2023": "0001099219-23-000159", "Q2 2023": "0001099219-23-000209",
        "Q3 2023": "0001099219-23-000268", "Q1 2024": "0001099219-24-000141", "Q2 2024": "0001099219-24-000201", "Q3 2024": "0001099219-24-000257", "Q1 2025": "0001099219-25-000135",
        "Q2 2025": "0001099219-25-000193", "Q3 2025": "0001099219-25-000230", "Q1 2026": "0001099219-26-000035", "Q2 2026": "0001099219-26-000050", "Q3 2026": "0001099219-26-000062"}
r1, pct, M, US, line = G.r1, G.pct, G.M, G.US, H.line
LAB = {**J.LAB, "nci": r"Less: Net income \(loss\) attributable to noncontrolling interests(?: and redeemable noncontrolling interests)?", "cont": r"Net income \(loss\)"}
RED, NI, ADJ, W = J.RED, J.NI, J.ADJ, J.W
SUM6 = ("prem", "fees", "nii", "other", "gains", "deriv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MET.json"))
    ap.add_argument("--base", help="a saved 2008-2021 sheet, held to the same hash, to skip the four earlier generators while working on this one (the checklist then holds this range only)")
    a = ap.parse_args()

    # ── the 2008-2021 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_met_2018.py", "--filings", a.filings, "--out", tmp]
    if a.base:
        shutil.copyfile(a.base, tmp)
    else:
        with contextlib.redirect_stdout(io.StringIO()):
            J.main()
    sys.argv = argv
    raw = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2008-2021 facts must stay as built"
    facts, base = json.loads(raw), json.loads(raw)

    # ── dates from the acceptance times ──
    acc_t = {x[3]: x[1] for x in json.load(open(os.path.join(a.filings, "allrows.json")))}

    def dated(acc):
        t = datetime.fromisoformat(acc_t[acc].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        stamp, day, hour = t.strftime("%Y-%m-%d %H:%M"), t.date(), t.hour + t.minute / 60
        assert day.weekday() < 5 and day.isoformat() not in CLOSED, (acc, stamp)
        if hour < 9.5:
            return day.isoformat(), G.BEFORE.format(stamp)
        assert hour >= 16, (acc, stamp, "during market hours: decide its date first")
        while True:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in CLOSED:
                return day.isoformat(), G.AFTER.format(stamp)

    last = max(s["published"] for s in base["sources"].values())
    for sid, (acc, sub, pat, title, sup) in NEW.items():
        G.SRC[sid] = (acc, sub, pat, *dated(acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("ME10", *NEW)}
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in NEW] == sorted(pub(s) for s in NEW) and pub("ME164") > last and pub("ME214") <= "2026-12-18", "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"

    # ── the annual tables: T[sid][key] = {year: value}, the three years of the statement of operations ──
    T, ROWS, SHR = {}, {}, {}
    TENK = {"ME166": 2021, "ME174": 2022, "ME185": 2023, "ME195": 2024, "ME208": 2025}
    for sid, y in TENK.items():
        f, ROWS[sid], T[sid] = F[sid], [], {}
        yrs = [y, y - 1, y - 2]
        s0 = next(i for i, x in enumerate(f.lines) if re.match(r"Premiums \| \$? ?[\d,]+( \| \$? ?[\d,]+){2}$", x) and f.lines[i - 2] == " | ".join(map(str, yrs))
                  and any("Consolidated Statements of Operations" in z for z in f.lines[i - 6:i]))
        for key, lab in {**LAB, "prem_red": RED}.items():
            if key == "prem_red" and not any(re.match(RED + r" \|", x) for x in f.lines[s0:s0 + 40]):
                T[sid][key] = dict.fromkeys(yrs, 0.0)
                continue
            row, v = line(f, lab, 3, s0, s0 + 40)
            T[sid][key] = dict(zip(yrs, v))
            ROWS[sid].append(row)
        d0 = next(i for i in range(s0, s0 + 60) if re.match(NI + r" per common share:", f.lines[i]))
        row, v = line(f, "Diluted", 3, d0, d0 + 4)
        T[sid]["eps"] = dict(zip(yrs, v))
        ROWS[sid].append(row)
        t = T[sid]
        for yy in yrs:
            assert abs(sum(t[k][yy] for k in SUM6) - t["rev"][yy]) <= 1, (sid, yy, "revenue components")
            assert abs(t["pre"][yy] - t["tax"][yy] - t["cont"][yy]) <= 1, (sid, yy, "pre-tax income less tax")
        row, v = line(f, "Weighted average common stock outstanding - diluted", 3)
        SHR[sid] = {yy: (x, sid, row) for yy, x in zip(yrs, v)}
        for yy, (sh, _, _) in SHR[sid].items():
            assert abs((t["cont"][yy] - t["nci"][yy] - t["pref"][yy] - t["prem_red"][yy]) / sh - t["eps"][yy]) < 0.011, (sid, yy)
    inc = lambda t, y: t["cont"][y] - t["nci"][y] - t["pref"][y] - t["prem_red"][y]

    # the supplement of 2023-04-17: 2022 and its quarters on the new standard
    f = F["ME175"]
    hdr = "Unaudited (In millions) | March 31, 2022 | June 30, 2022 | September 30, 2022 | December 31, 2022 | December 31, 2022"
    s0 = f.lines.index(hdr)
    R22, ROWS["ME175"] = {}, []
    for k, lab in {**LAB, "red": RED, "ni": NI}.items():
        row, R22[k] = line(f, lab, 5, s0, s0 + 40)
        ROWS["ME175"].append(row)
    f.quote(hdr)
    for i in range(5):
        assert abs(sum(R22[k][i] for k in SUM6) - R22["rev"][i]) <= 1 and abs(R22["pre"][i] - R22["tax"][i] - R22["cont"][i]) <= 1
    bv22, bx22 = line(f, "Book value per common share", 4), line(f, "Book value per common share, excluding AOCI other than FCTA", 4)
    eq22, op22 = line(f, NI + " per diluted common share", 4), line(f, ADJ + " per diluted common share", 4)
    f.quote("The results herein are updated to reflect the adoption of this LDTI guidance.")
    T22 = {k: {2022: R22[k][4]} for k in LAB}
    sh22 = SHR["ME174"][2022][0]                        # the year's diluted shares do not change with the accounting
    e22 = round(R22["ni"][4] / sh22 + 1e-9, 2)
    assert (e22, T["ME185"]["eps"][2022], T["ME174"]["eps"][2022]) == (6.30, 6.30, 2.91) and all(T["ME185"][k][2022] == R22[k][4] for k in LAB) and SHR["ME185"][2022][0] == sh22

    # each 10-K repeats the years before it; only the FY2023 10-K restates (2021 and 2022, as its note on the standard shows)
    b0 = base["history_vintages"][-1]
    assert b0["fy_label"] == "FY20" and all(T["ME166"]["eps"][yy] == b0["eps_normalized"][str(yy)] and round(T["ME166"]["rev"][yy] / 1000, 3) == b0["revenue_usd_b"][str(yy)] for yy in (2019, 2020))
    for s1, s2 in (("ME166", "ME174"), ("ME185", "ME195"), ("ME195", "ME208")):
        for k in ("rev", "pre", "tax", "cont", "eps"):
            assert all(T[s1][k][yy] == T[s2][k][yy] for yy in set(T[s1][k]) & set(T[s2][k])), (s1, s2, k)
    note23 = [F["ME185"].quote("Diluted | 2.91 | 3.39 | 6.30 | 7.31 | 0.34 | 7.65"), F["ME185"].quote("Total revenues | 69,898 | (1,128) | 68,770 | 71,080 | (2,384) | 68,696")]
    assert T["ME185"]["eps"][2021] == 7.65 and T["ME185"]["rev"][2021] == 68696
    ROWS["ME185"] += note23

    # ── the one-off tests, each year on its own release and 10-K ──
    F["ME166"].quote("the 2021 gain on the disposition of MetLife P&C")
    assert inc(T["ME166"], 2021) == 6353 and T["ME166"]["gains"][2021] == 1529, "every net investment gain of the year, before tax, is under a quarter of its income"
    ga = "including adjustments of $73 million and $(982) million related to the impairment of assets related to the Global Atlantic Financial Group reinsurance transaction, respectively"
    F["ME184"].quote(ga), F["ME184"].quote("Net Income (Loss) $574 $0.77 $1,380 $1.81 Less: Global Atlantic Assets2 73 0.10 (982) (1.29)")
    assert inc(T["ME185"], 2023) == 1380 > 982, "the listed one-off is smaller than the year's income: reported EPS is 58% of the year without it"
    assert (inc(T["ME174"], 2022), inc(T["ME195"], 2024), inc(T["ME208"], 2025)) == (2354, 4226, 3173)

    # ── the vintages: the ten fiscal years to the latest; each year from the latest filing that reports it ──
    eps = {int(y): (e, b0["eps_sources"][y]) for y, e in b0["eps_normalized"].items()}
    rev = {int(y): r for y, r in b0["revenue_usd_b"].items()}
    shs = {int(y): (s, b0["shares_sources"][y], b0["shares_rows"][y]) for y, s in b0["diluted_shares_m"].items()}
    DOC = {"ME120": "8-K of 2017-11-20", "ME127": "FY2017 10-K", "ME138": "FY2018 10-K", "ME146": "FY2019 10-K", "ME156": "FY2020 10-K",
           **{s: f"FY{y} 10-K" for s, y in TENK.items()}, "ME175": "supplement of 2023-04-17"}
    swing = "both of which can fluctuate significantly from period to period"
    F["ME10"].quote(swing)
    basis = b0["normalization"].split("; 2")[0]
    assert basis.endswith("which recur, so they are not used")
    lead = "MetLife is one of the world’s leading financial services companies, providing insurance, annuities, employee benefits and asset management."
    COMP = {s: "The life insurance industry remains highly competitive." for s in TENK}
    COMP["ME208"] = "The life insurance and institutional asset management industries are highly competitive."
    shop = "increasing consumer preferences for e-commerce may harm the profitability of some businesses"
    ENERGY, ENE = "changes in energy technology and " + shop, {"ME166", "ME174", "ME185"}
    STR, CLIM = "suffer stranded assets", "Climate change regulation may harm the value of investments we hold"
    GEN = {"ME185": "presents significant opportunities but also complex challenges", "ME195": "presents significant opportunities but also complex challenges", "ME208": "We may fail to adopt new technologies as effectively or efficiently as others, leading to competitive harm"}
    WHY, CLOUD, TN = {}, {}, {}
    for sid in TENK:
        flat, d = F[sid].flat, DOC[sid]
        for q in (lead, COMP[sid], shop, STR, *([ENERGY, CLIM] if sid in ENE else [])):
            F[sid].quote(q)
        bonds = flat.replace("Includes consumer cyclical and consumer non-cyclical", "").replace("Consumer (cyclical and non-cyclical)", "")     # the industries of the bonds held
        assert not re.search(r"\bcyclical", bonds) and not re.search(r"\b(streaming|cord-cutting|decarboni[sz]|low(er)?-carbon|energy transition|electric vehicles?|autonomous vehicles?|bitcoin|blockchain|crypto\w*|digital assets?|digital currenc\w*|virtual currenc\w*|stablecoins?|fintech|insurtech|GLP-1|obesity|weight.loss|cloud)\b", flat, re.I), (sid, "read it")
        assert len(re.findall(r"\be-commerce\b", flat)) == 1 and ("energy technology" in flat) == (sid in ENE), (sid, "read the e-commerce and energy wording")
        WHY[sid] = f"'{lead}' ({d}); '{COMP[sid]}' (Item {'7' if sid != 'ME208' else '1A'}); the filing calls neither the company nor its business cyclical, so DURABLE (label only)"
        CLOUD[sid] = f"the {d} does not mention cloud computing"
        if sid in GEN:
            i = flat.index("the growth and availability of")
            F[sid].quote(GEN[sid])
            assert "including generative AI" in flat[i:i + 120], sid
            ai = (f"the {d} names generative AI as an opportunity and as a matter of control and regulation" + (", and slower adoption than others as a competitive risk" if sid == "ME208" else "")
                  + ", never as a substitute for insurance")
        else:
            assert not re.search(r"\bAI\b|artificial intelligence|chatbot", flat, re.I), (sid, "read the AI wording")
            ai = f"the {d} has no word on it"
        TN[sid] = {"ECOMMERCE": f"the {d} names e-commerce only as a risk to businesses it invests in",
                   "STREAMING": f"the {d} has no word on it: insurance is no television network",
                   "ENERGY_TRANSITION": f"the {d} names " + ("climate rules and changes in energy technology" if sid in ENE else "stranded assets") + " only as a risk to its investments: the company owns no reserves or refineries",
                   "EV": f"the {d} has no word on it: insurance sells no powertrains, parts or fuel", "CRYPTO": f"the {d} has no word on it",
                   "GENAI": ai, "GLP1": f"the {d} has no word on it: insurance sells no snacks, drinks or devices"}
    assert COMP["ME208"] in F["ME208"].flat[:F["ME208"].flat.index("Item 7. Management’s Discussion and Analysis of Financial Condition", 20000)]
    vs = []

    def where(years):
        by = {}
        for yy in years:
            by.setdefault(eps[yy][1], []).append(yy)
        out = []
        for s, ys in sorted(by.items(), key=lambda x: -max(x[1])):
            runs = [[ys[0], ys[0]]]
            for yy in ys[1:]:
                if yy == runs[-1][1] + 1:
                    runs[-1][1] = yy
                else:
                    runs.append([yy, yy])
            out.append(" and ".join(f"{p}-{q}" if q > p else str(p) for p, q in runs) + f" from the {DOC[s]}")
        return ", ".join(out)

    LINES = [("prem", "Premiums"), ("fees", "Policy fees"), ("nii", "Net investment income"), ("other", "Other revenues"), ("gains", "Net investment gains (losses)"), ("deriv", "Net derivative gains (losses)")]
    pfo = lambda t, yy: t["prem"][yy] + t["fees"][yy] + t["other"][yy]

    def vintage(sid, y, bvps, t, words, growth=None, text=None):
        """The ten years to y. `growth`: the table the year's growth rates come from where the vintage restates the year alone."""
        doc, lbl, years, g = DOC[sid], f"FY{y % 100:02d}", range(y - 9, y + 1), growth or t
        text = text or sid
        assert all(eps[yy][0] > 0 for yy in years)
        note = f"{lbl} income (loss) before income tax {M(t['pre'][y])} / total revenues {M(t['rev'][y])} ({doc})"
        m = round(t["pre"][y] / t["rev"][y] * 100, 2)
        groups = [[n, round(t[k][y] / 1000, 3), r1(pct(g[k][y - 1], g[k][y])) if min(g[k][y], g[k][y - 1]) > 0 else None] for k, n in LINES]
        assert abs(sum(x[1] for x in groups) - t["rev"][y] / 1000) < 0.0065
        vs.append({"published": pub(sid), "sources": [sid], "company": "MetLife, Inc.", "exchange": "NYSE", "fy_label": lbl,
                   "eps_normalized": {str(yy): eps[yy][0] for yy in years}, "eps_sources": {str(yy): eps[yy][1] for yy in years}, "eps_excluded": {}, "eps_first_excluded": {},
                   "revenue_usd_b": {str(yy): rev[yy] for yy in years}, "diluted_shares_m": {str(yy): shs[yy][0] for yy in years},
                   "shares_sources": {str(yy): shs[yy][1] for yy in years}, "shares_rows": {str(yy): shs[yy][2] for yy in years},
                   "margin_signal_name": "Pre-tax margin change", "prev_fy_op_margin": m, "prev_fy_op_margin_note": note, "prev_fy_benefit_ratio": round(t["ben"][y] / (t["prem"][y] + t["fees"][y]) * 100, 1),
                   "prev_fy_sales_growth": r1(pct(g["rev"][y - 1], g["rev"][y])), "prev_fy_pfo_growth": r1(pct(pfo(g, y - 1), pfo(g, y))),
                   "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax {M(t['tax'][y])} on pre-tax {M(t['pre'][y])} ({doc})",
                   "prev_fy_pretax_margin": m, "prev_fy_pretax_margin_note": note, "groups": groups, "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": ROWS[sid],
                   "groups_basis": f"{lbl} total revenues by line ({lbl} growth" + (", as the FY2022 10-K gives it on the older standard" if growth else "") + ")", "business_line": b0["business_line"], "kind": "DURABLE",
                   "why": WHY[text], "normalization": f"{basis}; {where(years)}: all ten years are without Brighthouse Financial, separated in August 2017; {words}years taken from earlier filings keep businesses since reclassified",
                   "book_value_ps": bvps, "cloud_note": CLOUD[text], "theme_notes": TN[text], "without": "Brighthouse Financial"})

    def take(sid):
        for yy, e in T[sid]["eps"].items():
            eps[yy], rev[yy] = (e, sid), round(T[sid]["rev"][yy] / 1000, 3)
        shs.update(SHR[sid])

    # ── the prints ──
    prints = list(base["prints"])
    BENG = "the ratio counts policyholder benefits and claims alone, in both columns"
    NEWSTD = BENG + "; both columns follow the insurance accounting standard adopted on January 1, 2023, with remeasurement gains and losses in lines of their own"

    def add(q, y, sid, next_print, note="", table=None, prev_q=None):
        f, lab_q, n = F[sid], f"Q{q} {y}", 4 if q == 4 else 2
        t0 = next(i for i, x in enumerate(f.lines) if x.startswith("Premiums |"))
        assert any(f.lines[t0 - k].startswith(f"{y} | {y - 1}") for k in (1, 2)), (sid, "columns")
        st, rows = {}, []
        for k, lab in LAB.items():
            row, st[k] = line(f, lab, n, t0, t0 + 45)
            rows.append(row)
        red = next((x for x in f.lines[t0:t0 + 45] if re.match(RED + r" \|", x)), None)
        st["red"] = H.cells(f.quote(red))[:n] if red else [0.0] * n
        rows += [red] if red else []
        for i in range(n):
            assert abs(sum(st[k][i] for k in SUM6) - st["rev"][i]) <= 1.5, (sid, i, "revenue components")
            assert abs(st["pre"][i] - st["tax"][i] - st["cont"][i]) <= 1.5, (sid, i, "pre-tax income less tax")
        if q < 4:                                      # the 10-Q's own statement, later than the print: compared, never cited
            g_ = open(glob.glob(os.path.join(a.filings, "tenq", TENQ[lab_q], "10-Q__*.rows.txt"))[0], encoding="utf-8").read().split("\n")
            s = next(i for i, x in enumerate(g_) if re.match(r"Premiums \| [\d,$ ]+ \|", x))
            for k in ("prem", "fees", "nii", "other", "rev", "ben", "pre", "tax"):
                got = next(H.cells(x)[:2] for x in g_[s:s + 45] if re.match(LAB[k] + r" \|", x))
                assert st[k][:2] == got, (sid, k, st[k][:2], got)
        exa = "Book value per common share, excluding AOCI other than FCTA" if (y, q) < (2024, 4) else "Adjusted book value per common share"
        bv, bx = line(f, "Book value per common share", 2, t0)[::-1], line(f, exa, 2, t0)[::-1]
        per = lambda lab: next((f.quote(x), [H.cells(x)[1], H.cells(x)[3]]) for x in f.lines[t0:] if re.match(lab + r" \| \$?\(?[\d,]+\)? \| \$?\(?\d+\.\d\d\)? \|", x))
        opq, epq, shr = per(ADJ), per(NI), line(f, W, n, t0)
        # the year-ago column repeats the earlier release or, in 2023, the supplement on the new standard
        ya = next(x for x in prints if x["quarter"] == f"Q{q} {y - 1}")
        was = (R22["rev"][q - 1], bv22[1][q - 1], eq22[1][q - 1], op22[1][q - 1]) if y == 2023 else (ya["raw"]["revenue_m"], ya["bvps_now"], ya["eps_q"], ya["op_eps_q"])
        assert was == (st["rev"][1], bv[0][1], epq[1][1], opq[1][1]), (lab_q, "year-ago column", was, st["rev"][1], bv[0][1], epq[1][1], opq[1][1])
        two = lambda k, n_: {f"{n_}_m": st[k][0], f"{n_}_prior_m": st[k][1]}
        raw_ = {**two("rev", "revenue"), "revenue_prev_q_m": prev_q or prints[-1]["raw"]["revenue_m"], **two("prem", "premiums"), **two("fees", "fees"), **two("other", "other"), **two("nii", "nii"),
                **two("ben", "benefits"), **two("pre", "pretax"), "bvps": bv[0][0], "bvps_prior": bv[0][1]}
        d = G.derived(raw_)
        p_ = raw_["premiums_m"] + raw_["fees_m"] + raw_["other_m"]
        p = {"quarter": lab_q, "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": G.SRC[sid][4], "raw": raw_, **d,
             "bvps_now": bv[0][0], "eps_q": epq[1][0], "eps_q_prior": epq[1][1], "op_eps_q": opq[1][0], "op_eps_q_prior": opq[1][1],
             "sales_note": f"total revenues {M(raw_['revenue_m'])} vs {M(raw_['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%; the release's statement of operations), net investment gains (losses) of "
                           f"{M(st['gains'][0])} vs {M(st['gains'][1])} and net derivative gains (losses) of {M(st['deriv'][0])} vs {M(st['deriv'][1])} in",
             "pfo_note": f"premiums, fees and other revenues {M(p_)} ({d['pfo_pct']:+.1f}%), premiums alone {M(raw_['premiums_m'])} ({d['prem_pct']:+.1f}%); net investment income {M(raw_['nii_m'])} ({d['nii_pct']:+.1f}%); "
                         f"policyholder benefits and claims {M(raw_['benefits_m'])}, {d['ben']:.1f}% of premiums and policy fees",
             "eps_note": f"quarter net income (loss) per diluted share {US(epq[1][0])} vs {US(epq[1][1])}; the company's adjusted figure {US(opq[1][0])} vs {US(opq[1][1])}; pre-tax income (loss) {M(raw_['pretax_m'])} vs {M(raw_['pretax_prior_m'])}",
             "shares_note": f"{shr[1][0]:,.1f}M average diluted shares in the quarter; book value per share {US(bv[0][0])} vs {US(bv[0][1])} a year earlier ({US(bx[0][0])} vs {US(bx[0][1])} without accumulated other comprehensive income "
                            "other than foreign currency translation adjustments)",
             "diluted_shares_m": shr[1][0], "next_print": next_print, "rows": rows + [bv[1], bx[1], epq[0], opq[0], shr[0]], "note": "; ".join(x for x in (note, NEWSTD if y == 2023 else BENG) if x)}
        if q == 4:                                      # the year: income for the common shareholders over the release's own shares
            sy, lbl, tt = shr[1][2], f"FY{y % 100:02d}", T[table]
            ann = lambda k: st[k][2]
            e = round((ann("cont") - ann("nci") - ann("pref") - ann("red")) / sy + 1e-9, 2)
            assert all(ann(k) == tt[k][y] for k in LAB) and ann("red") == tt["prem_red"][y] and e == tt["eps"][y], (y, e, "the release's year against the 10-K")
            assert y != 2023 or (st["rev"][3], st["pre"][3]) == (R22["rev"][4], R22["pre"][4]), "2022 as the supplement restates it"
            words = (f"{lbl} from the Q4 release: net income (loss) {M(ann('cont'))} less noncontrolling interests {M(ann('nci'))}, preferred dividends {M(ann('pref'))}"
                     + (f" and a preferred stock redemption premium of {M(ann('red'))}" if ann("red") else "") + f", over {sy:,.1f}M diluted shares, {US(e)}")
            note_m = f"{lbl} income (loss) before income tax {M(ann('pre'))} / total revenues {M(ann('rev'))} (Q4 release)"
            mg, s3 = round(ann("pre") / ann("rev") * 100, 2), lambda i: sum(st[k][i] for k in ("prem", "fees", "other"))
            p["fy_actual"] = {
                "fy": y, "fy_label": lbl, "eps_normalized": e, "revenue_usd_b": round(ann("rev") / 1000, 3), "diluted_shares_m": sy, "normalization_note": words,
                "op_margin": mg, "op_margin_note": note_m, "benefit_ratio": round(ann("ben") / (ann("prem") + ann("fees")) * 100, 1), "sales_growth": r1(pct(st["rev"][3], st["rev"][2])),
                "pfo_growth": r1(pct(s3(3), s3(2))), "book_value_ps": bv[0][0], "tax_rate": round(ann("tax") / ann("pre"), 4), "tax_note": f"{lbl} income tax {M(ann('tax'))} on pre-tax {M(ann('pre'))}",
                "pretax_margin": mg, "pretax_margin_note": note_m}
        prints.append(p)

    MAY, AUG, NOV, FEB = "start of May", "start of August", "start of November", "early February"
    # the next release is expected when the company has usually published that quarter, never when it did
    nx = lambda q, y, when: f"Q{q} {y} earnings ({when})"
    add(4, 2021, "ME164", nx(1, 2022, MAY), table="ME166", note="the property and casualty business, sold in April 2021, is in the year-ago quarter")
    add(1, 2022, "ME167", nx(2, 2022, AUG))
    add(2, 2022, "ME169", nx(3, 2022, NOV), note="the year-ago net investment gains hold the gain from the sale of the property and casualty business")
    add(3, 2022, "ME171", nx(4, 2022, FEB), note="a large pension transfer lifts the quarter's premiums and benefits: " + Q("ME171", "up 134 percent, primarily driven by higher pension risk transfer sales"))
    add(4, 2022, "ME172", nx(1, 2023, MAY), table="ME174", note="pension transfers were larger in the year-ago quarter")
    add(1, 2023, "ME176", nx(2, 2023, AUG), prev_q=R22["rev"][3], note="the change on the quarter before uses that quarter as restated on April 17, 2023 for the new standard")
    ga2 = "primarily the result of certain required accounting adjustments associated with the pending reinsurance transaction with Global Atlantic Financial Group"
    add(2, 2023, "ME179", nx(3, 2023, NOV), note="net investment losses are " + Q("ME179", ga2))
    add(3, 2023, "ME181", nx(4, 2023, FEB), note="the year-ago premiums hold a large pension transfer; net investment losses are "
        + Q("ME181", "primarily driven by certain required accounting adjustments associated with the pending reinsurance transaction with Global Atlantic Financial Group"))
    add(4, 2023, "ME183", nx(1, 2024, MAY), table="ME185")
    add(1, 2024, "ME186", nx(2, 2024, AUG))
    add(2, 2024, "ME188", nx(3, 2024, NOV))
    add(3, 2024, "ME190", nx(4, 2024, FEB))
    add(4, 2024, "ME193", nx(1, 2025, MAY), table="ME195")
    add(1, 2025, "ME196", nx(2, 2025, AUG))
    add(2, 2025, "ME200", nx(3, 2025, NOV))
    add(3, 2025, "ME202", nx(4, 2025, FEB))
    add(4, 2025, "ME206", nx(1, 2026, MAY), table="ME208")
    add(1, 2026, "ME209", nx(2, 2026, AUG))
    add(2, 2026, "ME210", nx(3, 2026, NOV))
    add(3, 2026, "ME213", nx(4, 2026, FEB))
    P = {p["quarter"]: p for p in prints}

    # ── the vintages in order ──
    rs = lambda a_: f"{a_}-2017 are as revised for reserve errors in the FY2017 10-K; " if a_ < 2017 else "2017 is as revised for reserve errors in the FY2017 10-K; "
    std = "the insurance accounting standard for long-duration contracts adopted on January 1, 2023"
    take("ME166")
    vintage("ME166", 2021, P["Q4 2021"]["bvps_now"], T["ME166"], rs(2013))
    take("ME174")
    vintage("ME174", 2022, P["Q4 2022"]["bvps_now"], T["ME174"], rs(2013))
    eps[2022], rev[2022] = (e22, "ME175"), round(R22["rev"][4] / 1000, 3)
    ROWS["ME175"] += [bv22[0], bx22[0], eq22[0], op22[0]]
    vintage("ME175", 2022, bv22[1][3], T22, rs(2013) + f"2022 is restated for {std}, and the years before it are not; the quarters of 2022 keep the figures of their releases, before that standard; ", growth=T["ME174"], text="ME174")
    take("ME185")
    vintage("ME185", 2023, P["Q4 2023"]["bvps_now"], T["ME185"], rs(2014) + f"the years from 2021 follow {std}, and the years before them do not; ")
    take("ME195")
    vintage("ME195", 2024, P["Q4 2024"]["bvps_now"], T["ME195"], rs(2015) + f"the years from 2021 follow {std}, and the years before them do not; ")
    take("ME208")
    vintage("ME208", 2025, P["Q4 2025"]["bvps_now"], T["ME208"], rs(2016) + f"the years from 2021 follow {std}, and the years before them do not; ")

    # ── guides: no filing of the range gives net income or EPS for a year in numbers; the outlooks are text ──
    def outlook(sid, fy, label, *qs):
        assert not re.search(r"(net income|EPS|earnings per share)[^.]{0,60}(expected|between|range|guidance)[^.]{0,40}\$\d", F[sid].flat), (sid, "an EPS outlook: read it")
        assert f"Corporate guidance for {fy}" in F[sid].flat
        return {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None,
                "text": f"the outlook slides of {label} give targets on adjusted earnings ({', '.join(Q(sid, q) for q in qs)}) and no figure for the year's net income or EPS: display only"}
    guides = [outlook("ME165", 2022, "2022-02-02", "Adjusted return on equity3 of 12-14%"), outlook("ME173", 2023, "2023-02-01", "Adjusted return on equity2 of 13-15%"),
              outlook("ME184", 2024, "2024-01-31", "Adjusted return on equity2 of 13-15%"), outlook("ME194", 2025, "2025-02-05", "Double-digit adjusted EPS growth", "Adjusted return on equity2 of 15-17%"),
              outlook("ME207", 2026, "2026-02-04", "Double-digit adjusted EPS growth", "Adjusted return on equity2 of 15-17%")]
    for g in guides:                                   # the footnote mark of the slide is no part of the words
        g["text"] = re.sub(r"equity\d of", "equity of", g["text"])

    def dq(sid, x, s):
        return {"published": pub(sid), "annual": round(4 * x, 4), "source": sid, "note": f"${4 * x:.2f} a year, four times the quarterly ${x:.3f}".rstrip("0") + " (" + Q(sid, s) + ")"}
    dividends = [dq(sid, x, f"Dividends on common stock (declared per share of ${x:.3f}") for sid, x in (("ME170", 0.50), ("ME180", 0.52), ("ME189", 0.545), ("ME201", 0.568), ("ME212", 0.593))]
    for d in dividends:
        d["note"] = d["note"].replace("quarterly $0.5 (", "quarterly $0.50 (").replace("')", ")')")
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    auth = lambda sid, n: C(sid, "the Board approved {0}", f"a new ${n} billion authorization to repurchase its common stock")
    capital = [
        auth("ME168", "3"), auth("ME177", "3"),
        C("ME178", "a block of retail life insurance and annuities is to be reinsured for {0}, and the Board approved {1}", "an aggregate ceding commission of $1,770 million, in the case of MLIC, and $480 million, in the case of MTL", "an additional $1 billion authorization to repurchase its common stock"),
        C("ME182", "the reinsurance of a closed block is completed: {0}", "it has completed its risk transfer transaction with Global Atlantic Financial Group"),
        auth("ME187", "3"),
        C("ME191", "a reinsurance company is to be launched with a partner: {0}", "MetLife is targeting initially ceding approximately $10 billion of statutory reserves of structured settlement and group annuity contracts"),
        C("ME192", "a five-year strategy, with targets on adjusted earnings: {0}", "double-digit adjusted earnings per share growth1 and 15-17% adjusted return on equity2"),
        auth("ME197", "3.0"),
        C("ME198", "variable annuities are to be reinsured: {0}", "to reinsure approximately $10 billion of U.S. retail variable annuity and rider reserves"),
        C("ME199", "annuities are ceded to a reinsurance company launched with a partner: {0}", "will reinsure approximately $10 billion of liabilities, including structured settlement annuity contracts and group annuity contracts"),
        C("ME203", "the company {0}", "has completed its previously announced transaction with Talcott Resolution Life Insurance Company to reinsure approximately $10 billion of U.S. retail variable annuity and rider reserves"),
        C("ME204", "on repurchases: {0}, and {1}", "the Company expects its total common stock repurchases will be approximately $2.85 billion", "The Company anticipates a similar level of common stock repurchases in 2026"),
        C("ME205", "the asset management business {0}", "closed today on its acquisition of PineBridge Investments"),
        auth("ME211", "3.0"),
        C("ME214", "a security event at the group benefits portals: {0}; {1}", "certain data within our U.S. Group Benefits portals was exposed", "MetLife does not believe the incident has had, or is reasonably likely to have, a material impact on its financial condition or results of operations"),
    ]
    for c in capital:
        c["text"] = c["text"].replace("growth1 and", "growth and").replace("equity2'", "equity'")
    facts["history_vintages"] += vs
    facts["prints"] = prints
    for key, new in (("guides", guides), ("dividends", dividends), ("capital", capital)):
        facts[key] = facts[key] + new
        assert facts[key][:len(base[key])] == base[key] and [x["published"] for x in facts[key][len(base[key]):]] == sorted(x["published"] for x in new)
    n0 = len(base["history_vintages"])
    assert facts["prints"][:len(base["prints"])] == base["prints"] and facts["history_vintages"][:n0] == base["history_vintages"]
    assert facts["rule_t"] == base["rule_t"] and facts["distributions"] == base["distributions"] and all(facts["sources"][k] == s for k, s in base["sources"].items())
    facts["_doc"] = facts["_doc"].replace("gen_met_2014.py and gen_met_2018.py from", "gen_met_2014.py, gen_met_2018.py and gen_met_2022.py from")
    assert "gen_met_2022.py" in facts["_doc"]
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_met.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(facts['history_vintages'])} vintages, {len(prints)} prints, {len(facts['guides'])} guides, {len(facts['dividends'])} dividends, {len(facts['sources'])} sources; {sum(map(len, G.CHECK.values()))} strings to verify")
    for v in vs:
        print(v["published"], v["fy_label"], v["eps_normalized"], "rev", v["revenue_usd_b"][max(v["revenue_usd_b"])], "g", v["prev_fy_sales_growth"], "tax", v["tax_rate"], "mgn", v["prev_fy_op_margin"], "bv", v["book_value_ps"], "\n  ", v["normalization"][len(basis):])
    for p in prints[len(base["prints"]):]:
        print(p["published"], p["quarter"], p["sales_pct"], p["seq_pct"], "pfo", p["pfo_pct"], "ben", p["ben"], p["ben_bp"], "nii", p["nii_pct"], "bv", p["bvps_now"], p["bvps_pct"], "mgn", p["pretax_margin"], p["pretax_margin_bp"], "eps", p["eps_q"], p["op_eps_q"], "sh", p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized", ""))
    for x in guides + dividends + capital:
        print(x["published"], x.get("text") or x["note"])


if __name__ == "__main__":
    main()
