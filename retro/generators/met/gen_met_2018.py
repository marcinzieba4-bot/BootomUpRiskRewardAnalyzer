#!/usr/bin/env python3
"""
Extend retro/facts/MET.json to 2018-2021 from MetLife, Inc.'s own SEC filings (CIK 1099219).

    python3 -I retro/generators/met/gen_met_2018.py --filings <dir> [--out retro/facts/MET.json]

It first runs gen_met_2014.py (2008-2017), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads:
those of the three earlier generators' docstrings, then

    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_met.json (all ranges). No filing accepted after 2021-12-31 is opened.

What the range adds to the rules of the earlier generators (retro/README.md, "MET 2018-2021"; decided before any model of the range was built):
  - every year from 2017 passes the one-off test on its own Q4 release and 10-K and is in at GAAP from continuing operations;
  - the reserve errors: a year takes the figure of the latest filing that reports it. The Q4 2017 release revises 2016, the FY2017 10-K
    2013-2017: a vintage each, from its own day; no filing revises an earlier year;
  - the Q4 2017 quarter is 'restated' by the FY2017 10-K (income) and by the revised supplement of 2018-03-29 (book value);
  - a release prints the GAAP statement, and the benefit ratio is benefits and claims alone, as since Q2 2016;
  - book value per share has no growth rate until the year-ago figure is one without the business distributed in August 2017 (Q3 2018);
  - the property and casualty business stays in the history: no filing restates a year without it (it is no discontinued operation).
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
import gen_met_2014 as I  # noqa: E402

BASE_SHA = "990e05aebd56f755345139db66e944e1f1d89467cd203b5ab4143b2e69d433f3"      # the 2008-2017 sheet
REL, XB, NR = G.REL, H.XB, I.NR
# market holidays that could follow a filing used here
CLOSED = {"2018-01-15", "2018-02-19", "2018-03-30", "2018-05-28", "2018-07-04", "2018-12-05", "2018-12-25", "2019-02-18", "2019-05-27", "2019-07-04", "2019-12-25",
          "2020-02-17", "2020-05-25", "2020-07-03", "2020-12-25", "2021-02-15", "2021-05-31", "2021-07-05", "2021-12-24"}
E8, E9 = "EX-99.1__*", "8-K__*"
NEW = {
    "ME123": ("0001193125-18-013961", "eightk", E9, XB.format("2018-01-18", "Item 8.01"), "the appeal on the designation as systemically important to be dismissed"),
    "ME124": ("0001193125-18-019750", "eightk", E9, XB.format("2018-01-23", "Item 8.01"), "the appeal on the designation dismissed"),
    "ME125": ("0001193125-18-024380", "eightk", E8, NR.format("2018-01-29", "8-K", "99.1"), "preliminary fourth quarter 2017 ranges, the reserve increase and the material weakness (text only)"),
    "ME126": ("0001193125-18-042752", "eightk", E8, REL.format("Q4 2017"), "the Q4 2017 print and the 2017 year; 2016 revised"),
    "ME127": ("0000937834-18-000005", "tenk", "10-K__*", "MetLife FY2017 10-K", "2013-2017 EPS and revenue, revised, the 2015-2017 diluted share counts, the business; the fourth quarter of 2017 revised; the first quarter 2018 dividend"),
    "ME128": ("0000937834-18-000014", "eightk", E8, "MetLife revised financial supplement for the fourth quarter of 2017 (8-K of 2018-03-29, exhibit 99.1)", "the fourth quarter of 2017 revised, book value per share in"),
    "ME129": ("0000937834-18-000018", "eightk", E8, REL.format("Q1 2018"), "the Q1 2018 print"),
    "ME130": ("0000937834-18-000022", "tenq", "10-Q__*", "MetLife Q1 2018 10-Q", "the second quarter 2018 dividend"),
    "ME131": ("0001193125-18-170830", "eightk", E9, XB.format("2018-05-22", "Item 8.01"), "the $1.5 billion repurchase authorization"),
    "ME132": ("0001193125-18-196569", "eightk", E9, XB.format("2018-06-19", "Item 8.01"), "the remaining Brighthouse Financial shares exchanged for debt"),
    "ME133": ("0000937834-18-000032", "eightk", E8, REL.format("Q2 2018"), "the Q2 2018 print"),
    "ME134": ("0000937834-18-000045", "eightk", E8, REL.format("Q3 2018"), "the Q3 2018 print"),
    "ME135": ("0000937834-18-000045", "eightk", "EX-99.4__*", NR.format("2018-11-01", "8-K", "99.4"), "the $2 billion repurchase authorization of 2018"),
    "ME136": ("0001193125-18-348929", "eightk", E8, "MetLife outlook slides of 2018-12-13 (8-K, exhibit 99.1)", "the 2019 to 2021 outlook, by segment (display only)"),
    "ME137": ("0001099219-19-000004", "eightk", E8, REL.format("Q4 2018"), "the Q4 2018 print and the 2018 year"),
    "ME138": ("0001099219-19-000008", "tenk", "10-K__*", "MetLife FY2018 10-K", "2014-2018 EPS and revenue, the 2016-2018 diluted share counts, the business; the first quarter 2019 dividend"),
    "ME139": ("0001099219-19-000023", "eightk", E8, REL.format("Q1 2019"), "the Q1 2019 print"),
    "ME140": ("0001099219-19-000028", "tenq", "10-Q__*", "MetLife Q1 2019 10-Q", "the second quarter 2019 dividend"),
    "ME141": ("0001099219-19-000133", "eightk", E8, REL.format("Q2 2019"), "the Q2 2019 print"),
    "ME142": ("0001099219-19-000133", "eightk", "EX-99.4__*", NR.format("2019-07-31", "8-K", "99.4"), "the $2 billion repurchase authorization of 2019"),
    "ME143": ("0001099219-19-000220", "eightk", E8, REL.format("Q3 2019"), "the Q3 2019 print"),
    "ME144": ("0001193125-19-311518", "eightk", E8, "MetLife outlook slides of 2019-12-11 (8-K, exhibit 99.1)", "the 2020 to 2022 outlook, by segment (display only)"),
    "ME145": ("0001099219-20-000050", "eightk", E8, REL.format("Q4 2019"), "the Q4 2019 print and the 2019 year"),
    "ME146": ("0001099219-20-000064", "tenk", "10-K__*", "MetLife FY2019 10-K", "2015-2019 EPS and revenue, the 2017-2019 diluted share counts, the business; the first quarter 2020 dividend"),
    "ME147": ("0001193125-20-082968", "eightk", E9, XB.format("2020-03-23", "Item 7.01"), "cash and liquid assets expected at the end of March 2020"),
    "ME148": ("0001099219-20-000200", "eightk", E8, REL.format("Q1 2020"), "the Q1 2020 print"),
    "ME149": ("0001099219-20-000203", "tenq", "10-Q__*", "MetLife Q1 2020 10-Q", "the second quarter 2020 dividend"),
    "ME150": ("0001099219-20-000285", "eightk", E8, REL.format("Q2 2020"), "the Q2 2020 print"),
    "ME151": ("0001099219-20-000319", "eightk", E8, "MetLife slides of 2020-09-17 on an acquisition (8-K, exhibit 99.1)", "the acquisition of a vision insurer agreed"),     # its name is another company's from 2025 (taxonomy_eras.json)
    "ME152": ("0001099219-20-000355", "eightk", E8, REL.format("Q3 2020"), "the Q3 2020 print"),
    "ME153": ("0001099219-20-000371", "eightk", E9, XB.format("2020-12-11", "Item 8.01"), "the property and casualty business to be sold; the $3 billion repurchase authorization of 2020"),
    "ME154": ("0001099219-21-000036", "eightk", E8, REL.format("Q4 2020"), "the Q4 2020 print and the 2020 year"),
    "ME155": ("0001099219-21-000036", "eightk", "EX-99.3__*", "MetLife slides of 2021-02-03 (8-K, exhibit 99.3)", "the 2021 to 2023 outlook, by segment (display only)"),
    "ME156": ("0001099219-21-000050", "tenk", "10-K__*", "MetLife FY2020 10-K", "2018-2020 EPS and revenue, the 2018-2020 diluted share counts, the business"),
    "ME157": ("0001099219-21-000173", "eightk", E8, REL.format("Q1 2021"), "the Q1 2021 print"),
    "ME158": ("0001099219-21-000177", "tenq", "10-Q__*", "MetLife Q1 2021 10-Q", "the first quarter 2021 dividend; the property and casualty business sold"),
    "ME159": ("0001099219-21-000265", "eightk", E9, XB.format("2021-07-06", "Item 7.01"), "the businesses in Greece and Poland to be sold"),
    "ME160": ("0001099219-21-000268", "eightk", E8, REL.format("Q2 2021"), "the Q2 2021 print"),
    "ME161": ("0001099219-21-000268", "eightk", E9, XB.format("2021-08-04", "Items 2.02, 7.01 and 8.01"), "the $3 billion repurchase authorization of 2021"),
    "ME162": ("0001099219-21-000270", "tenq", "10-Q__*", "MetLife Q2 2021 10-Q", "the second quarter 2021 dividend"),
    "ME163": ("0001099219-21-000330", "eightk", E8, REL.format("Q3 2021"), "the Q3 2021 print"),
}
TENQ = {"Q1 2018": "0000937834-18-000022", "Q2 2018": "0000937834-18-000036", "Q3 2018": "0000937834-18-000052", "Q1 2019": "0001099219-19-000028",
        "Q2 2019": "0001099219-19-000138", "Q3 2019": "0001099219-19-000225", "Q1 2020": "0001099219-20-000203", "Q2 2020": "0001099219-20-000287",
        "Q3 2020": "0001099219-20-000359", "Q1 2021": "0001099219-21-000177", "Q2 2021": "0001099219-21-000270", "Q3 2021": "0001099219-21-000337"}
num, pct, r1, M, US, line = G.num, G.pct, G.r1, G.M, G.US, H.line
PRE = r"Income \(loss\) (?:from continuing operations )?before provision for income tax"
CONT = r"Income \(loss\) from continuing operations, net of income tax"
LAB = {**{k: I.LAB[k] for k in ("prem", "fees", "nii", "other", "gains", "deriv", "rev", "ben", "tax", "nci", "pref")}, "pre": PRE}
RED = r"(?:Less: )?Preferred stock (?:redemption|repurchase) premium"
NI = r"Net income \(loss\) available to MetLife, Inc.[’']s common shareholders"
ADJ = "Adjusted earnings available to common shareholders"
W = r"Weighted average common shares outstanding ?[-—–] ?diluted"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MET.json"))
    ap.add_argument("--base", help="a saved 2008-2017 sheet, held to the same hash, to skip the three earlier generators while working on this one (the checklist then holds this range only)")
    a = ap.parse_args()

    # ── the 2008-2017 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_met_2014.py", "--filings", a.filings, "--out", tmp]
    if a.base:
        shutil.copyfile(a.base, tmp)
    else:
        with contextlib.redirect_stdout(io.StringIO()):
            I.main()
    sys.argv = argv
    raw = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2008-2017 facts must stay as built"
    facts, base = json.loads(raw), json.loads(raw)

    # ── dates from the acceptance times ──
    acc_t = {x[3]: x[1] for x in json.load(open(os.path.join(a.filings, "allrows.json")))}

    def dated(acc):
        t = datetime.fromisoformat(acc_t[acc].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        stamp, day, hour = t.strftime("%Y-%m-%d %H:%M"), t.date(), t.hour + t.minute / 60
        assert day.weekday() < 5 and day.isoformat() not in CLOSED, (acc, stamp)
        if hour < 9.5:
            return day.isoformat(), G.BEFORE.format(stamp)
        if hour < 16:                                  # public before that day's close (the FY19 10-K rule of ACN)
            return day.isoformat(), f"accepted {stamp} ET, during market hours"
        while True:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in CLOSED:
                return day.isoformat(), G.AFTER.format(stamp)

    last = max(s["published"] for k, s in base["sources"].items())
    for sid, (acc, sub, pat, title, sup) in NEW.items():
        G.SRC[sid] = (acc, sub, pat, *dated(acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("ME10", *NEW)}
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in NEW] == sorted(pub(s) for s in NEW) and pub("ME123") > last, "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"

    # ── the annual tables: T[sid][key] = {year: value}, five years of selected data, or the three of the statement (FY2020 10-K) ──
    T, ROWS, SHR = {}, {}, {}
    for sid, y, n in (("ME127", 2017, 5), ("ME138", 2018, 5), ("ME146", 2019, 5), ("ME156", 2020, 3)):
        f, ROWS[sid], T[sid] = F[sid], [], {}
        yrs = list(range(y, y - n, -1))
        s0 = next(i for i, x in enumerate(f.lines) if re.match(rf"Premiums \| [\d,]+( \| [\d,]+){{{n - 1}}}$", x) and any(f.lines[i - k] == " | ".join(map(str, yrs)) for k in range(1, 6)))
        for key, lab in {**LAB, "cont": CONT if n == 5 else r"Net income \(loss\)", "prem_red": RED}.items():
            if key == "prem_red" and not any(re.match(RED + r" \|", x) for x in f.lines[s0:s0 + 40]):
                T[sid][key] = dict.fromkeys(yrs, 0.0)
                continue
            row, v = line(f, lab, n, s0, s0 + 40)
            T[sid][key] = dict(zip(yrs, v))
            ROWS[sid].append(row)
        head = (r"Income \(loss\) from continuing operations, net of income tax, available" if n == 5 else NI) + r".*per common share:"
        d0 = next(i for i in range(s0, s0 + 60) if re.match(head, f.lines[i]))
        row, v = line(f, "Diluted", n, d0, d0 + 4)
        T[sid]["eps"] = dict(zip(yrs, v))
        ROWS[sid].append(row)
        t = T[sid]
        for yy in yrs:
            assert abs(sum(t[k][yy] for k in ("prem", "fees", "nii", "other", "gains", "deriv")) - t["rev"][yy]) <= 1, (sid, yy, "revenue components")
            assert abs(t["pre"][yy] - t["tax"][yy] - t["cont"][yy]) <= 1, (sid, yy, "pre-tax income less tax")
        row, v = line(f, r"Weighted average common stock outstanding (?:for diluted earnings per common share|- diluted)", 3)
        SHR[sid] = {yy: (x, sid, row) for yy, x in zip((y, y - 1, y - 2), v)}
        for yy, (sh, _, _) in SHR[sid].items():
            assert abs((t["cont"][yy] - t["nci"][yy] - t["pref"][yy] - t["prem_red"][yy]) / sh - t["eps"][yy]) < 0.011, (sid, yy)
    # each later 10-K repeats the consolidated figures of the years before it: nothing but the FY2017 10-K revises a year
    for s1, s2 in (("ME127", "ME138"), ("ME138", "ME146"), ("ME146", "ME156")):
        for k in ("rev", "pre", "tax", "cont", "eps"):
            assert all(T[s1][k][yy] == T[s2][k][yy] for yy in set(T[s1][k]) & set(T[s2][k])), (s1, s2, k)

    # ── the one-off tests: 2017's benefits and charges in continuing operations, on the 10-K and on the release ──
    f = F["ME127"]
    f.quote("The impact of U.S. Tax Reform was a net benefit of $1.3 billion in 2017.")
    f.quote("(ii) a tax-related benefit of $540 million related to the Separation, (iii) a $41 million tax benefit from the finalization of certain tax audits, (iv) a net tax charge of $180 million")
    inc = lambda t, y: t["cont"][y] - t["nci"][y] - t["pref"][y] - t["prem_red"][y]
    assert inc(T["ME127"], 2017) == 4893 and inc(T["ME127"], 2017) < 2 * (4893 - 1300 - 540 - 41 - 9), "the mirror of the AAPL FY2002 test, no charge netted"
    F["ME126"].quote("$1.2 billion, after tax, benefit related to the impact of the U.S. tax reform")
    assert min(inc(T["ME138"], 2018), inc(T["ME146"], 2019), inc(T["ME156"], 2020)) > 4900

    # ── the vintages: the ten fiscal years to the latest; each year from the latest filing that reports it ──
    v0 = base["history_vintages"][-1]
    assert v0["fy_label"] == "FY16" and v0["without"] == "Brighthouse Financial"
    eps = {int(y): (e, v0["eps_sources"][y]) for y, e in v0["eps_normalized"].items()}
    eps[2009] = (None, v0["eps_sources"]["2009"])
    rev = {int(y): r for y, r in v0["revenue_usd_b"].items()}
    shs = {int(y): (s, v0["shares_sources"][y], v0["shares_rows"][y]) for y, s in v0["diluted_shares_m"].items()}
    DOC = {"ME33": "FY2009 10-K", "ME43": "FY2010 10-K", "ME55": "FY2011 10-K", "ME61": "8-K of 2012-05-22", "ME70": "FY2012 10-K", "ME78": "FY2013 10-K", "ME89": "FY2014 10-K", "ME99": "FY2015 10-K", "ME109": "FY2016 10-K", "ME120": "8-K of 2017-11-20",
           "ME126": "release of 2018-02-13", "ME127": "FY2017 10-K", "ME138": "FY2018 10-K", "ME146": "FY2019 10-K", "ME156": "FY2020 10-K"}
    swing = "both of which can fluctuate significantly from period to period"
    basis = ("diluted EPS from continuing operations available to common shareholders, GAAP; the company's adjusted earnings (operating earnings "
             f"until 2017) also leave out net investment gains and losses, net of tax ('{swing}'), which recur, so they are not used")
    F["ME10"].quote(swing)
    lead = "MetLife is one of the world’s leading financial services companies, providing insurance, annuities, employee benefits and asset management."
    comp = "The life insurance industry remains highly competitive."
    WHY, CLOUD, TN = {}, {}, {}
    CH = "digitally-enabled "
    RETAIL = {"ME127": "increasing consumer preferences for e-commerce may negatively impact the profitability of retail and commercial real estate", "ME138": "increasing consumer preferences for e-commerce may negatively impact the profitability of retail and commercial real estate",
              "ME146": "changes in energy technology and increasing consumer preferences for e-commerce may harm the profitability of some businesses", "ME156": "changes in energy technology and increasing consumer preferences for e-commerce may harm the profitability of some businesses"}
    ENERGY = {"ME127": "changes in energy technology may impact the relative attractiveness of investments in a variety of energy sources", "ME138": "changes in energy technology may impact the relative attractiveness of investments in a variety of energy sources",
              "ME146": RETAIL["ME146"], "ME156": "We may fail to adjust our investments accordingly or suffer stranded assets."}
    CLIM = {"ME138": "climate change regulation may affect the prospects of companies and other entities whose securities we hold", "ME146": "Climate change regulation may harm the value of investments we hold", "ME156": "Climate change regulation may harm the value of investments we hold"}
    for sid in ("ME127", "ME138", "ME146", "ME156"):
        flat, d = F[sid].flat, DOC[sid]
        F[sid].quote(lead), F[sid].quote(comp), F[sid].quote(RETAIL[sid]), F[sid].quote(ENERGY[sid])
        if sid in CLIM:
            F[sid].quote(CLIM[sid])
        assert not re.search(r"\bcyclical", flat) and not re.search(r"\b(streaming|cord-cutting|decarboni[sz]|low-carbon|energy transition|electric vehicles?|autonomous vehicles?|bitcoin|blockchain|crypto\w*|digital assets?|digital currenc\w*|virtual currenc\w*|fintech)\b", flat, re.I), (sid, "read it")
        WHY[sid] = f"'{lead}' ({d}); '{comp}' (Item 7); the filing calls neither the company nor its business cyclical, so DURABLE (label only)"
        hits = [h for h in flat.split(".") if re.search(r"\bcloud", h, re.I)]     # by sentence: the inline tags hold no full stop
        assert all("Cloud Computing Arrangement" in h or "cloud computing arrangement" in h for h in hits), (sid, "read the cloud wording", hits)
        CLOUD[sid] = f"the {d} mentions cloud computing only in an accounting standard on its costs" if hits else f"the {d} does not mention cloud computing"
        channel = any("direct marketing" in h and "e-commerce" in h for h in flat.split("."))
        assert len(re.findall(r"\be-commerce\b", flat)) == 1 + 2 * channel, (sid, "read the e-commerce wording")
        TN[sid] = {"ECOMMERCE": f"the {d} names e-commerce only " + ("as one of the company's own distribution channels and " if channel else "") + "as a risk to businesses it invests in",
                   "STREAMING": f"the {d} has no word on it: insurance is no television network",
                   "ENERGY_TRANSITION": f"the {d} names {'climate rules and ' if sid in CLIM else ''}changes in energy technology only as a risk to its investments: the company owns no reserves or refineries",
                   "EV": f"the {d} has no word on it: insurance sells no powertrains, parts or fuel",
                   "CRYPTO": f"the {d} has no word on it"}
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
    BL = "insurance, annuities, employee benefits and asset management"

    def numbers(t, y, lbl, doc):
        """The year's margin, ratios, growth rates, tax rate and revenue lines, from a table of both years."""
        pfo = lambda yy: t["prem"][yy] + t["fees"][yy] + t["other"][yy]
        note = f"{lbl} income (loss) from continuing operations before income tax {M(t['pre'][y])} / total revenues {M(t['rev'][y])} ({doc})"
        m = round(t["pre"][y] / t["rev"][y] * 100, 2)
        groups = [[n, round(t[k][y] / 1000, 3), r1(pct(t[k][y - 1], t[k][y])) if min(t[k][y], t[k][y - 1]) > 0 else None] for k, n in LINES]
        assert abs(sum(g[1] for g in groups) - t["rev"][y] / 1000) < 0.0065
        return {"prev_fy_op_margin": m, "prev_fy_op_margin_note": note, "prev_fy_benefit_ratio": round(t["ben"][y] / (t["prem"][y] + t["fees"][y]) * 100, 1),
                "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_pfo_growth": r1(pct(pfo(y - 1), pfo(y))),
                "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax {M(t['tax'][y])} on pre-tax {M(t['pre'][y])} ({doc})",
                "prev_fy_pretax_margin": m, "prev_fy_pretax_margin_note": note, "groups": groups}

    BHF = "without Brighthouse Financial, separated in August 2017"

    def vintage(sid, y, bvps, t, words, docs=None, basis_words=""):
        doc, lbl, years = DOC[sid], f"FY{y % 100:02d}", range(y - 9, y + 1)
        out = {"2009": v0["eps_excluded"]["2009"]} if 2009 in years else {}
        assert all(eps[yy][0] > 0 for yy in years if str(yy) not in out)
        n = numbers(t, y, lbl, doc)
        order = {"published": pub(sid), "sources": [sid], "company": "MetLife, Inc.", "exchange": "NYSE", "fy_label": lbl,
                 "eps_normalized": {str(yy): eps[yy][0] for yy in years if str(yy) not in out}, "eps_sources": {str(yy): eps[yy][1] for yy in years},
                 "eps_excluded": out, "eps_first_excluded": {},
                 "revenue_usd_b": {str(yy): rev[yy] for yy in years}, "diluted_shares_m": {str(yy): shs[yy][0] for yy in years},
                 "shares_sources": {str(yy): shs[yy][1] for yy in years}, "shares_rows": {str(yy): shs[yy][2] for yy in years},
                 "margin_signal_name": "Pre-tax margin change", **n, "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": ROWS[sid],
                 "groups_basis": f"{lbl} total revenues by line ({lbl} growth{basis_words})", "business_line": BL if docs is None else v0["business_line"], "kind": "DURABLE",
                 "why": WHY[sid] if docs is None else v0["why"], "normalization": f"{basis}; {where(years)}: {words}years taken from earlier filings keep businesses since reclassified",
                 "book_value_ps": bvps, "cloud_note": CLOUD[sid] if docs is None else v0["cloud_note"], "theme_notes": TN[sid] if docs is None else v0["theme_notes"],
                 "without": "Brighthouse Financial"}
        vs.append(order)

    def take(sid):
        for yy, e in T[sid]["eps"].items():
            eps[yy], rev[yy] = (e, sid), round(T[sid]["rev"][yy] / 1000, 3)
        shs.update(SHR[sid])

    # ── the prints ──
    prints = list(base["prints"])

    def statement(f, n, t0):
        """The GAAP statement of income: {line: [n values]}, rows."""
        st, rows = {}, []
        seg = f.lines[t0:t0 + 45]
        for k, lab in {**LAB, "cont": CONT if any(re.match(CONT + r" \|", x) for x in seg) else r"Net income \(loss\)"}.items():
            row, st[k] = line(f, lab, n, t0, t0 + 45)
            rows.append(row)
        red = next((x for x in seg if re.match(RED + r" \|", x)), None)
        st["red"] = H.cells(f.quote(red))[:n] if red else [0.0] * n
        for i in range(n):
            assert abs(sum(st[k][i] for k in ("prem", "fees", "nii", "other", "gains", "deriv")) - st["rev"][i]) <= 1.5, (f.sid, i, "revenue components")
            assert abs(st["pre"][i] - st["tax"][i] - st["cont"][i]) <= 1.5, (f.sid, i, "pre-tax income less tax")
        return st, rows + ([red] if red else [])

    BENG = "the ratio counts policyholder benefits and claims alone, in both columns"
    HELD = "the year-ago figures with Brighthouse Financial, so no growth rate"

    def raws(st, bv, prev_q, held):
        two = lambda k, n: {f"{n}_m": st[k][0], f"{n}_prior_m": st[k][1]}
        return {**two("rev", "revenue"), "revenue_prev_q_m": prev_q, **two("prem", "premiums"), **two("fees", "fees"), **two("other", "other"), **two("nii", "nii"),
                **two("ben", "benefits"), **two("pre", "pretax"), "bvps": bv[0], "bvps_prior": None if held else bv[1]}

    def fields(raw_, st, bv, bx, epq, opq, shares, held, where_, gains=True):
        """What a print says of a quarter: the derived rates and the notes."""
        d = G.derived(raw_)
        pfo = raw_["premiums_m"] + raw_["fees_m"] + raw_["other_m"]
        g_ = (f", net investment gains (losses) of {M(st['gains'][0])} vs {M(st['gains'][1])} and net derivative gains (losses) of {M(st['deriv'][0])} vs {M(st['deriv'][1])} in" if gains else
              ", net investment and derivative gains (losses) in")
        return {"raw": raw_, **d, "bvps_now": bv[0], "eps_q": epq[0], "eps_q_prior": epq[1], "op_eps_q": opq[0], "op_eps_q_prior": opq[1],
                "sales_note": f"total revenues {M(raw_['revenue_m'])} vs {M(raw_['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%; {where_}){g_}",
                "pfo_note": f"premiums, fees and other revenues {M(pfo)} ({d['pfo_pct']:+.1f}%), premiums alone {M(raw_['premiums_m'])} ({d['prem_pct']:+.1f}%); net investment income {M(raw_['nii_m'])} ({d['nii_pct']:+.1f}%); "
                            f"policyholder benefits and claims {M(raw_['benefits_m'])}, {d['ben']:.1f}% of premiums and policy fees",
                "eps_note": f"quarter net income (loss) per diluted share {US(epq[0])} vs {US(epq[1])}; the company's adjusted figure {US(opq[0])} vs {US(opq[1])}; pre-tax income (loss) from continuing operations {M(raw_['pretax_m'])} vs {M(raw_['pretax_prior_m'])}",
                "shares_note": f"{shares:,.1f}M average diluted shares in the quarter; book value per share {US(bv[0])} vs {US(bv[1])} a year earlier ({US(bx[0])} vs {US(bx[1])} without accumulated other comprehensive income "
                               "other than foreign currency translation adjustments)" + (", " + HELD if held else "")}

    def add(q, y, sid, next_print, note="", table=None, prev_q=None):
        f, lab_q, n = F[sid], f"Q{q} {y}", 4 if q == 4 or (y, q) in ((2018, 2), (2018, 3)) else 2
        t0 = next(i for i, x in enumerate(f.lines) if x.startswith("Premiums |"))
        assert any(f.lines[t0 - k].startswith(f"{y} | {y - 1}") for k in (1, 2)), (sid, "columns")
        st, rows = statement(f, n, t0)
        if q < 4:                                      # the 10-Q's own statement, later than the print: compared, never cited
            g_ = open(glob.glob(os.path.join(a.filings, "tenq", TENQ[lab_q], "10-Q__*.rows.txt"))[0], encoding="utf-8").read().split("\n")
            s = next(i for i, x in enumerate(g_) if re.match(r"Premiums \| [\d,$ ]+ \|", x))
            for k in ("prem", "fees", "nii", "other", "rev", "ben", "pre", "tax"):
                got = next(H.cells(x)[:2] for x in g_[s:s + 45] if re.match(LAB[k] + r" \|", x))
                assert st[k][:2] == got, (sid, k, st[k][:2], got)
        bv, bx = line(f, "Book value per common share", 2, t0), line(f, "Book value per common share, excluding AOCI other than FCTA", 2, t0)
        per = lambda lab: next((f.quote(x), [H.cells(x)[1], H.cells(x)[3]]) for x in f.lines[t0:] if re.match(lab + r" \| \(?[\d,]+\)? \| \(?\d+\.\d\d\)? \|", x))
        opq, epq, shr = per(ADJ), per(NI), line(f, W, n, t0)
        held = (y, q) < (2018, 3)
        raw_ = raws(st, bv[1], prev_q or prints[-1]["raw"]["revenue_m"], held)
        ya = next(x for x in prints if x["quarter"] == f"Q{q} {y - 1}")
        if y > 2018 and (y, q) != (2018, 4):           # the year-ago column repeats the earlier release
            assert (ya["raw"]["revenue_m"], ya["bvps_now"], ya["eps_q"], ya["op_eps_q"]) == (st["rev"][1], bv[1][1], epq[1][1], opq[1][1]), (lab_q, "year-ago column")
        elif y == 2018:                                # a quarter of 2017, as the revised supplement prints it
            assert abs(R17[f"Q{q}"]["rev"] - st["rev"][1]) <= 1 and R17[f"Q{q}"]["bv"] == bv[1][1], (lab_q, "year-ago column")
        p = {"quarter": lab_q, "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": G.SRC[sid][4],
             **fields(raw_, st, bv[1], bx[1], epq[1], opq[1], shr[1][0], held, "the release's statement of operations"),
             "diluted_shares_m": shr[1][0], "next_print": next_print, "rows": rows + [bv[0], bx[0], epq[0], opq[0], shr[0]], "note": "; ".join(x for x in (note, BENG) if x)}
        if q == 4:                                      # the year: EPS from continuing operations over the release's own shares
            sy, lbl, tt = shr[1][2], f"FY{y % 100:02d}", T[table]
            ann = lambda k: st[k][2]
            e = round((ann("cont") - ann("nci") - ann("pref") - ann("red")) / sy + 1e-9, 2)
            fix = 214 if y == 2017 else 0               # the 10-K takes 2017's derivative losses from $804M to $590M after the release
            assert ann("rev") + fix == tt["rev"][y] and ann("pre") + fix == tt["pre"][y] and (ann("nci"), ann("pref"), ann("red")) == (tt["nci"][y], tt["pref"][y], tt["prem_red"][y]), (y, "the release's year against the 10-K")
            assert (e, tt["eps"][y]) == (4.29, 4.53) if fix else abs(e - tt["eps"][y]) <= 0.011, (y, e)
            words = (f"{lbl} from the Q4 release: income (loss) from continuing operations {M(ann('cont'))} less noncontrolling interests {M(ann('nci'))}, preferred dividends {M(ann('pref'))}"
                     + (f" and a preferred stock redemption premium of {M(ann('red'))}" if ann("red") else "") + f", over {sy:,.1f}M diluted shares, {US(e)}")
            note_m = f"{lbl} income (loss) from continuing operations before income tax {M(ann('pre'))} / total revenues {M(ann('rev'))} (Q4 release)"
            mg = round(ann("pre") / ann("rev") * 100, 2)
            p["fy_actual"] = {
                "fy": y, "fy_label": lbl, "eps_normalized": e, "revenue_usd_b": round(ann("rev") / 1000, 3), "diluted_shares_m": sy, "normalization_note": words,
                "op_margin": mg, "op_margin_note": note_m, "benefit_ratio": round(ann("ben") / (ann("prem") + ann("fees")) * 100, 1),
                "sales_growth": r1(pct(st["rev"][3], st["rev"][2])), "pfo_growth": r1(pct(sum(st[k][3] for k in ("prem", "fees", "other")), sum(st[k][2] for k in ("prem", "fees", "other")))),
                "book_value_ps": bv[1][0], "tax_rate": round(ann("tax") / ann("pre"), 4), "tax_note": f"{lbl} income tax {M(ann('tax'))} on pre-tax {M(ann('pre'))}",
                "pretax_margin": mg, "pretax_margin_note": note_m}
        prints.append(p)
        return st

    # the quarters of 2017 as the revised supplement of 2018-03-29 prints them (compared with the later year-ago columns, cited for Q4 2017 only)
    f = F["ME128"]
    hdr = "Unaudited (In millions) | December 31, 2016 | March 31, 2017 | June 30, 2017 | September 30, 2017 | December 31, 2017 | December 31, 2016 | December 31, 2017"
    s0 = next(i for i, x in enumerate(f.lines) if x == hdr and any(y.startswith("Premiums |") for y in f.lines[i:i + 4]))
    S, rows128 = {}, []
    for k, lab in {**LAB, "cont": CONT}.items():
        row, v = line(f, lab, 7, s0, s0 + 40)
        S[k] = [v[4], v[0]]
        rows128.append(row)
        if k == "rev":
            r17 = dict(zip(("Q1", "Q2", "Q3", "Q4"), v[1:5]))
    bvr, bxr = line(f, "Book value per common share", 5), line(f, "Book value per common share, excluding AOCI other than FCTA", 5)
    R17 = {q: {"rev": r17[q], "bv": bvr[1][i + 1]} for i, q in enumerate(r17)}

    st = add(4, 2017, "ME126", "Q1 2018 earnings (start of May)", table="ME127",
             note="both columns are without Brighthouse Financial, distributed on August 4, 2017, and with a reserve error of earlier years corrected; a deferred tax benefit of the U.S. tax law of December 2017 is in the quarter: "
                  + Q("ME126", "$1.2 billion, after tax, benefit related to the impact of the U.S. tax reform") + "; the company names " + Q("ME126", "the material weakness that led us to delay our earnings announcement"))
    p = prints[-1]
    # the FY2017 10-K's note on quarters revises the quarter's revenue and income; every other line keeps the release's year
    f = F["ME127"]
    assert all(st[k][2] == T["ME127"][k][2017] and st[k][3] == T["ME127"][k][2016] for k in ("prem", "fees", "nii", "other", "ben", "gains"))
    i0 = next(i for i, x in enumerate(f.lines) if x.startswith("March 31, 2017 | June 30, 2017 | September 30, 2017 | December 31, 2017"))
    i1 = next(i for i, x in enumerate(f.lines) if x.startswith("March 31, 2016 | June 30, 2016 | September 30, 2016 | December 31, 2016"))
    i0, i1 = (next(i for i in range(i0, len(f.lines)) if f.lines[i].startswith("March 31, 2017 | June 30, 2017 | September") and "Prior to Revision" in f.lines[i + 1]),
              next(i for i in range(i1, len(f.lines)) if f.lines[i].startswith("March 31, 2016 | June 30, 2016 | September") and "AsPreviouslyReported" in f.lines[i + 1]))
    qrows, X = [], {}
    for k, lab in (("rev", "Total revenues"), ("exp", "Total expenses")):
        (r_a, va), (r_b, vb) = line(f, lab, 12, i0, i0 + 8), line(f, lab, 12, i1, i1 + 8)
        X[k], X[k + "_was"] = [va[11], vb[11]], va[9]
        qrows += [r_a, r_b]
        if k == "rev":
            q3 = va[8]
    dl = next(i for i in range(i1, i1 + 30) if f.lines[i].startswith("Diluted earnings per common share"))
    dk = next(i for i in range(i0, i1) if f.lines[i].startswith("Diluted earnings per common share"))
    (r_a, va), (r_b, vb) = line(f, NI, 12, dk, dk + 8), line(f, NI, 12, dl, dl + 8)
    qrows += [r_a, r_b]
    assert X["rev_was"] == st["rev"][0] and va[9] == p["eps_q"] and X["rev"] == S["rev"] and [round(x - y, 1) for x, y in zip(X["rev"], X["exp"])] == S["pre"] and q3 == r17["Q3"]
    st1 = {**{k: st[k][:2] for k in st}, "rev": X["rev"], "pre": [x - y for x, y in zip(X["rev"], X["exp"])]}
    bv0, bx0 = [p["bvps_now"], 59.35], [42.24, 49.61]
    assert f"book value per share $53.57 vs $59.35 a year earlier ($42.24 vs $49.61 " in p["shares_note"]
    opq = [p["op_eps_q"], p["op_eps_q_prior"]]
    why17 = "the quarter as revised once a second reserve error, on guarantees assumed in Japan, was found after the release"
    r_1 = {"published": pub("ME127"), "source": "ME127", **fields(raws(st1, bv0, q3, True), st1, bv0, bx0, [va[11], vb[11]], opq, p["diluted_shares_m"], True, "the FY2017 10-K's note on quarters", gains=False),
           "note": p["note"] + "; " + why17 + ", the change on the quarter before too; the book value is still the release's", "rows": qrows}
    f = F["ME128"]
    assert S["ben"] == st["ben"][:2] and S["prem"] == st["prem"][:2] and S["nii"] == st["nii"][:2]
    r_2 = {"published": pub("ME128"), "source": "ME128", **fields(raws(S, [bvr[1][4], bvr[1][0]], q3, True), S, [bvr[1][4], bvr[1][0]], [bxr[1][4], bxr[1][0]], [va[11], vb[11]], opq, p["diluted_shares_m"], True,
                                                                  "the revised supplement of 2018-03-29"),
           "note": p["note"] + "; " + why17, "rows": rows128 + [bvr[0], bxr[0]]}
    F["ME127"].quote("In reviewing the model inputs, the Company determined that customer withdrawals were not properly incorporated into this valuation model, resulting in an overstatement of the reserve.")
    p["restated"] = [r_1, r_2]
    assert (r_1["sales_pct"], r_2["sales_pct"], p["sales_pct"]) == (27.9, 27.9, 24.7)

    add(1, 2018, "ME129", "Q2 2018 earnings (start of August)", prev_q=r17["Q4"])
    add(2, 2018, "ME133", "Q3 2018 earnings (start of November)", note="one pension transfer lifts the quarter's premiums and benefits: "
        + Q("ME133", "up 86 percent, driven by a large pension risk transfer transaction in Retirement and Income Solutions"))
    add(3, 2018, "ME134", "Q4 2018 earnings (early February)", note="the first year-ago book value without Brighthouse Financial")
    add(4, 2018, "ME137", "Q1 2019 earnings (start of May)", table="ME138")
    add(1, 2019, "ME139", "Q2 2019 earnings (end of July)")
    add(2, 2019, "ME141", "Q3 2019 earnings (end of October)", note="the year-ago premiums hold a large pension transfer")
    add(3, 2019, "ME143", "Q4 2019 earnings (early February)")
    add(4, 2019, "ME145", "Q1 2020 earnings (start of May)", table="ME146")
    add(1, 2020, "ME148", "Q2 2020 earnings (start of August)")
    add(2, 2020, "ME150", "Q3 2020 earnings (start of November)")
    add(3, 2020, "ME152", "Q4 2020 earnings (early February)")
    add(4, 2020, "ME154", "Q1 2021 earnings (start of May)", table="ME156")
    add(1, 2021, "ME157", "Q2 2021 earnings (start of August)")
    add(2, 2021, "ME160", "Q3 2021 earnings (start of November)", note="net investment gains hold " + Q("ME160", "a gain from the sale of the Property and Casualty business") + "; that business, sold in April 2021, is in the year-ago quarter")
    add(3, 2021, "ME163", "Q4 2021 earnings (early February)", note="the property and casualty business, sold in April 2021, is in the year-ago quarter")
    P = {p_["quarter"]: p_ for p_ in prints}

    # 2018-02-14: the release revises 2016 (its growth rates stay those of the 8-K of 2017-11-20, both years before the revision)
    s4, n0 = {k: v[3] for k, v in st.items()}, len(base["history_vintages"])
    e16 = round((s4["cont"] - s4["nci"] - s4["pref"]) / line(F["ME126"], W, 4)[1][3] + 1e-9, 2)
    assert e16 == 3.03 and v0["eps_normalized"]["2016"] == 3.04
    eps[2016], rev[2016] = (e16, "ME126"), round(s4["rev"] / 1000, 3)
    ROWS["ME126"] = P["Q4 2017"]["rows"]
    vintage("ME126", 2016, 59.35, {k: {2016: s4[k], 2015: s4[k]} for k in LAB}, f"2012-2016 are {BHF}, and the years before them are with it; 2016 is revised for a reserve error; ", docs="v0",
            basis_words=", as the 8-K of 2017-11-20 gives it")
    v = vs[-1]
    v.update({k: v0[k] for k in ("prev_fy_sales_growth", "prev_fy_pfo_growth")})
    v["groups"] = [[g[0], g[1], g0[2]] for g, g0 in zip(v["groups"], v0["groups"])]
    take("ME127")
    since = "2013-{} are revised for reserve errors; "
    vintage("ME127", 2017, 53.57, T["ME127"], f"2012-2017 are {BHF}, and the years before them are with it; " + since.format(2017))
    take("ME138")
    vintage("ME138", 2018, 51.53, T["ME138"], f"the years from 2012 are {BHF}, and the years before them are with it; 2013-2017 are as revised for reserve errors in the FY2017 10-K; ")
    take("ME146")
    vintage("ME146", 2019, 68.62, T["ME146"], f"the years from 2012 are {BHF}, and the years before them are with it; 2013-2017 are as revised for reserve errors in the FY2017 10-K; ")
    F["ME156"].quote("Item 6. Selected Financial Data")
    take("ME156")
    vintage("ME156", 2020, 78.67, T["ME156"], f"the years from 2012 are {BHF}, and 2011 is with it; 2013-2017 are as revised for reserve errors in the FY2017 10-K; ")
    assert [v["book_value_ps"] for v in vs[1:]] == [P[f"Q4 {y}"]["bvps_now"] for y in (2017, 2018, 2019, 2020)]

    # ── guides: no filing of the range gives net income or EPS for a year in numbers; the outlooks are text ──
    def outlook(sid, fy, label, first, last_, *qs):
        flat = F[sid].flat
        assert not re.search(r"(net income|EPS|earnings per share)[^.]{0,60}(expected|between|range|guidance)[^.]{0,40}\$\d", flat), (sid, "an EPS outlook: read it")
        for q in qs:
            F[sid].quote(q)
        return {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None,
                "text": f"the outlook slides of {label} speak of adjusted earnings and of growth and margins by segment for {first} to {last_}, with no figure for the year's net income or EPS: display only"}
    T_ = lambda sid, fy, text: {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None, "text": text}
    guides = [
        T_("ME125", 2017, "the release of 2018-01-29 gives preliminary fourth quarter ranges, which are no fiscal-year guide (" + Q("ME125", "On a per share basis, net income is expected to be between $1.91 and $1.96 per share.") + "): display only"),
        T_("ME127", 2018, "the FY2017 10-K gives a target on adjusted earnings (" + Q("ME127", "we target an adjusted return on equity, excluding AOCI other than FCTA, of 800 to 900 basis points above the risk-free rate") + ") and no figure for the year's net income or EPS: display only"),
        outlook("ME136", 2019, "2018-12-13", 2019, 2021, "Adjusted PFO growth of 2-4% in 2019 and 5-7% in 2020-2021"),
        outlook("ME144", 2020, "2019-12-11", 2020, 2022, "Corporate guidance for 2020", "Adjusted PFO growth of 1-3% in 2020 and 4-6% in 2021-2022"),
        outlook("ME155", 2021, "2021-02-03", 2021, 2023, "Corporate guidance for 2021"),
    ]
    F["ME155"].quote("Near-term1 targets")

    dq = lambda sid, x, s: {"published": pub(sid), "annual": round(4 * x, 4), "source": sid, "note": f"${4 * x:.2f} a year, four times the quarterly ${x:.2f} (" + Q(sid, s) + ")"}
    dd = lambda q, y, x: f"declared a {q} quarter {y} common stock dividend of ${x} per share"
    dividends = [
        dq("ME127", 0.40, dd("first", 2018, "0.40")), dq("ME130", 0.42, dd("second", 2018, "0.42")), dq("ME138", 0.42, dd("first", 2019, "0.42")), dq("ME140", 0.44, dd("second", 2019, "0.44")),
        dq("ME146", 0.44, dd("first", 2020, "0.44")), dq("ME149", 0.46, dd("second", 2020, "0.46")), dq("ME158", 0.46, "Dividends on common stock (declared per share of $0.460)"),
        dq("ME162", 0.48, "Dividends on common stock (declared per share of $0.480)"),
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    capital = [
        C("ME123", "the appeal on the company's designation as systemically important is to end: {0}", "a joint motion to dismiss the Financial Stability Oversight Council’s appeal of the district court decision rescinding MetLife, Inc.’s designation"),
        C("ME124", "the court case on the company's designation as systemically important has ended with {0}", "the court of appeals decision to dismiss the Financial Stability Oversight Council’s appeal"),
        C("ME125", "a reserve error and a late report: {0}; {1}", "the prior release of group annuity reserves resulted from a material weakness in internal control over financial reporting",
          "MetLife expects to increase reserves in total between $525 million and $575 million pre-tax"),
        C("ME127", "two reserve errors corrected in earlier years: {0}, and {1}", "the Company increased reserves by $510 million, before income tax", "the Company reduced these reserves by $896 million ($582 million, net of income tax)"),
        C("ME131", "the Board approved {0}", "a new $1.5 billion authorization for the Company to repurchase its common stock"),
        C("ME132", "the remaining Brighthouse Financial shares went to banks for MetLife's own debt, with no change in its share count: {0}", "completed an exchange of its remaining 23,155,177 shares of Brighthouse Financial, Inc. common stock for $943,638,000 in aggregate principal amount of MetLife indebtedness"),
        C("ME135", "the Board approved {0}", "a new $2 billion authorization for the company to repurchase its common stock"),
        C("ME142", "the Board approved {0}", "a new $2 billion authorization for the company to repurchase its common stock"),
        C("ME147", "on its resources in the market fall of March 2020: {0}", "MetLife expects to have more than $5 billion of cash and liquid assets as of March 31, 2020 at the holding company level."),
        C("ME151", "an acquisition agreed, of a managed vision care company: {0}", "Purchase price of $1.675 billion in cash"),
        C("ME153", "the company {0}, and the Board approved {1}", "agreed to sell its property & casualty business to Farmers Group, Inc. (\"Farmers Group\"), a subsidiary of Zurich Insurance Group, for approximately $3.94 billion in cash",
          "a new $3 billion authorization to repurchase its common stock"),
        C("ME158", "the property and casualty business is sold: {0}", "In April 2021, the Company completed the sale of MetLife P&C. As a result of the sale, the Company expects to recognize a gain of approximately $1 billion, net of income tax"),
        C("ME159", "two businesses are to be sold: {0}", "agreements to sell its subsidiaries in Greece and Poland to NN Group N.V. for total consideration of $738 million"),
        C("ME161", "the Board approved {0}", "a new $3 billion authorization to repurchase its common stock"),
    ]
    facts["history_vintages"] += vs
    facts["prints"] = prints
    for key, new in (("guides", guides), ("dividends", dividends), ("capital", capital)):
        facts[key] = facts[key] + new
        assert facts[key][:len(base[key])] == base[key] and [x["published"] for x in facts[key][len(base[key]):]] == sorted(x["published"] for x in new)
    assert facts["prints"][:len(base["prints"])] == base["prints"] and facts["history_vintages"][:n0] == base["history_vintages"]
    assert facts["rule_t"] == base["rule_t"] and facts["distributions"] == base["distributions"] and all(facts["sources"][k] == s for k, s in base["sources"].items())
    facts["_doc"] = facts["_doc"].replace("gen_met_2010.py and gen_met_2014.py from", "gen_met_2010.py, gen_met_2014.py and gen_met_2018.py from")
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_met.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(facts['history_vintages'])} vintages, {len(prints)} prints, {len(facts['guides'])} guides, {len(facts['dividends'])} dividends, {len(facts['sources'])} sources; {sum(map(len, G.CHECK.values()))} strings to verify")
    for v in vs:
        print(v["published"], v["fy_label"], v["eps_normalized"], "out", list(v["eps_excluded"]), "rev", v["revenue_usd_b"][max(v["revenue_usd_b"])], "tax", v["tax_rate"], "mgn", v["prev_fy_op_margin"], "\n  ", v["normalization"][330:], "\n  ", v["cloud_note"], v["theme_notes"]["ECOMMERCE"])
    for p in prints[len(base["prints"]):]:
        print(p["published"], p["quarter"], p["sales_pct"], p["seq_pct"], "pfo", p["pfo_pct"], "ben", p["ben"], p["ben_bp"], "nii", p["nii_pct"], "bv", p["bvps_now"], p["bvps_pct"], "mgn", p["pretax_margin"], p["pretax_margin_bp"], "eps", p["eps_q"], p["op_eps_q"], "sh", p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized", ""))


if __name__ == "__main__":
    main()
