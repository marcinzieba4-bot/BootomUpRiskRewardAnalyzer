#!/usr/bin/env python3
"""
Extend retro/facts/MET.json to 2014-2017 from MetLife, Inc.'s own SEC filings (CIK 1099219).

    python3 -I retro/generators/met/gen_met_2014.py --filings <dir> [--out retro/facts/MET.json]

It first runs gen_met_2010.py (2008-2013), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads:
those of gen_met.py's and gen_met_2010.py's docstrings, then

    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_met.json (all ranges). No filing accepted after 2017-12-31 is opened.

What the range adds to the rules of the earlier generators (retro/README.md, "MET 2014-2017"; decided before any model of the range was built):
  - every year passes or fails the one-off test on its own Q4 release and 10-K: 2013 to 2016 are in at GAAP, 2016 by a small margin;
  - to Q1 2016 a release prints operating lines and adjustments (each GAAP line is their sum, benefits with policyholder dividends); from Q2
    2016 it prints the GAAP statement again, and the benefit ratio is benefits and claims alone, in both columns, as before Q2 2012;
  - the distribution of Brighthouse Financial (2017-08-04, after the close) is a 'distributions' record: the prices before it stay as traded;
  - 2016 is restated without it from the quarters of the supplement of 2017-11-01, 2012-2016 from the 8-K of 2017-11-20: a vintage each; no
    filing restates an earlier year. 2012 passes the one-off test on the restated figures, so it returns to the history with that filing;
  - book value per share has no year-ago figure without the distributed business in the Q3 2017 release, so its growth has no value there.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_met as G  # noqa: E402
import gen_met_2010 as H  # noqa: E402

BASE_SHA = "bf6c08bfb4247d20ef41e50be62cb3ad859d12514528de150ad9fe96e953539d"      # the 2008-2013 sheet
REL, XB = G.REL, H.XB
NR = "MetLife release of {} ({}, exhibit {})"
# market holidays that could follow a filing used here
CLOSED = {"2014-02-17", "2014-05-26", "2015-01-19", "2015-02-16", "2016-01-18", "2016-02-15", "2017-02-20", "2017-07-04", "2017-11-23", "2017-12-25"}
E8, E9 = "EX-99.1__*", "8-K__*"
NEW = {
    "ME76": ("0001193125-14-048270", "eightk", E8, REL.format("Q4 2013"), "the Q4 2013 print and the 2013 year"),
    "ME77": ("0001193125-14-062984", "eightk", E9, XB.format("2014-02-21", "Item 8.01"), "the sale of MetLife Assurance Limited agreed, with its expected loss"),
    "ME78": ("0000937834-14-000011", "tenk", "10-K__*", "MetLife FY2013 10-K", "2009-2013 EPS and revenue, the 2011-2013 diluted share counts, the business; the first quarter 2014 dividend"),
    "ME79": ("0001193125-14-173406", "eightk", E8, REL.format("Q1 2014"), "the Q1 2014 print"),
    "ME80": ("0000937834-14-000029", "tenq", "10-Q__*", "MetLife Q1 2014 10-Q", "the second quarter 2014 dividend"),
    "ME81": ("0001193125-14-231086", "eightk", E8, "MetLife investor day slides of 2014-06-10 (8-K, exhibit 99.1)", "share repurchases resumed"),
    "ME82": ("0001193125-14-286999", "eightk", E8, REL.format("Q2 2014"), "the Q2 2014 print"),
    "ME83": ("0001193125-14-335519", "eightk", E9, XB.format("2014-09-08", "Items 7.01 and 8.01"), "the preliminary designation as systemically important"),
    "ME84": ("0001193125-14-387302", "eightk", E8, REL.format("Q3 2014"), "the Q3 2014 print"),
    "ME85": ("0001193125-14-440610", "eightk", E8, "MetLife outlook slides of 2014-12-12 (8-K, exhibit 99.1)", "the 2015 to 2017 outlook, by segment (display only)"),
    "ME86": ("0001193125-14-440610", "eightk", E9, XB.format("2014-12-12", "Items 2.02, 7.01 and 8.01"), "the $1 billion repurchase authorization"),
    "ME87": ("0001193125-14-446924", "eightk", E8, NR.format("2014-12-18", "8-K", "99.1"), "the final designation as systemically important"),
    "ME88": ("0001193125-15-044328", "eightk", E8, REL.format("Q4 2014"), "the Q4 2014 print and the 2014 year"),
    "ME89": ("0000937834-15-000009", "tenk", "10-K__*", "MetLife FY2014 10-K", "2010-2014 EPS and revenue, the 2012-2014 diluted share counts, the business; the first quarter 2015 dividend"),
    "ME90": ("0001193125-15-174529", "eightk", E8, REL.format("Q1 2015"), "the Q1 2015 print"),
    "ME91": ("0000937834-15-000027", "tenq", "10-Q__*", "MetLife Q1 2015 10-Q", "the second quarter 2015 dividend"),
    "ME92": ("0001193125-15-268520", "eightk", E8, REL.format("Q2 2015"), "the Q2 2015 print"),
    "ME93": ("0001193125-15-321431", "eightk", E9, XB.format("2015-09-16", "Item 8.01"), "a tax charge expected in the third quarter of 2015"),
    "ME94": ("0001193125-15-325538", "eightk", E8, NR.format("2015-09-22", "8-K", "99.1"), "the repurchase authorization raised to $1 billion"),
    "ME95": ("0001193125-15-366295", "eightk", E8, REL.format("Q3 2015"), "the Q3 2015 print"),
    "ME96": ("0001193125-15-400755", "eightk", E8, "MetLife outlook slides of 2015-12-11 (8-K, exhibit 99.1)", "the 2016 to 2018 outlook, by segment (display only)"),
    "ME97": ("0001193125-16-427997", "eightk", E8, NR.format("2016-01-12", "8-K", "99.1"), "the plan to separate the U.S. retail business"),
    "ME98": ("0001193125-16-449387", "eightk", E8, REL.format("Q4 2015"), "the Q4 2015 print and the 2015 year"),
    "ME99": ("0000937834-16-000077", "tenk", "10-K__*", "MetLife FY2015 10-K", "2011-2015 EPS and revenue, the 2013-2015 diluted share counts, the business; the first quarter 2016 dividend"),
    "ME100": ("0001193125-16-483473", "eightk", E9, XB.format("2016-02-28", "Items 1.01 and 7.01"), "the U.S. advisor force to be sold"),
    "ME101": ("0001193125-16-577784", "eightk", E8, REL.format("Q1 2016"), "the Q1 2016 print"),
    "ME102": ("0000937834-16-000099", "tenq", "10-Q__*", "MetLife Q1 2016 10-Q", "the second quarter 2016 dividend; the designation rescinded by a court"),
    "ME103": ("0001193125-16-670266", "eightk", E8, REL.format("Q2 2016"), "the Q2 2016 print"),
    "ME104": ("0001193125-16-732830", "eightk", E8, NR.format("2016-10-05", "8-K", "99.1"), "the registration of Brighthouse Financial"),
    "ME105": ("0001193125-16-757271", "eightk", E8, REL.format("Q3 2016"), "the Q3 2016 print"),
    "ME106": ("0001193125-16-765107", "eightk", "EX-99.2__*", NR.format("2016-11-10", "8-K", "99.2"), "the $3 billion repurchase authorization"),
    "ME107": ("0001193125-16-794462", "eightk", E8, "MetLife outlook slides of 2016-12-15 (8-K, exhibit 99.1)", "the 2017 outlook, by segment (display only)"),
    "ME108": ("0001193125-17-027624", "eightk", E8, REL.format("Q4 2016"), "the Q4 2016 print and the 2016 year"),
    "ME109": ("0000937834-17-000003", "tenk", "10-K__*", "MetLife FY2016 10-K", "2012-2016 EPS and revenue, the 2014-2016 diluted share counts, the business; the one-off items of 2016"),
    "ME110": ("0001193125-17-156266", "eightk", E8, REL.format("Q1 2017"), "the Q1 2017 print"),
    "ME111": ("0000937834-17-000012", "tenq", "10-Q__*", "MetLife Q1 2017 10-Q", "the second quarter 2017 dividend"),
    "ME112": ("0001193125-17-218443", "eightk", E8, NR.format("2017-06-29", "8-K", "99.1"), "the spin-off approved, its ratio and dates"),
    "ME113": ("0001193125-17-245833", "eightk", E8, REL.format("Q2 2017"), "the Q2 2017 print"),
    "ME114": ("0001193125-17-249328", "eightk", E8, NR.format("2017-08-07", "8-K", "99.1"), "the spin-off completed"),
    "ME115": ("0001193125-17-252880", "eightk", E9, XB.format("2017-08-09", "Items 2.01 and 8.01"), "the shares distributed and the losses expected on the separation"),
    "ME116": ("0001193125-17-329468", "eightk", E8, REL.format("Q3 2017"), "the Q3 2017 print"),
    "ME117": ("0001193125-17-329468", "eightk", "EX-99.2__*", NR.format("2017-11-01", "8-K", "99.2"), "the $2 billion repurchase authorization and the exchange offer planned"),
    "ME118": ("0001193125-17-329468", "eightk", "EX-99.3__*", "MetLife financial supplement for the third quarter of 2017 (8-K of 2017-11-01, exhibit 99.3)", "the quarters of 2016 and 2017 without the separated business"),
    "ME119": ("0000937834-17-000031", "tenq", "10-Q__*", "MetLife Q3 2017 10-Q", "the fourth quarter 2017 dividend"),
    "ME120": ("0000937834-17-000036", "eightk", E8, "MetLife 8-K of 2017-11-20 (Item 8.01, exhibit 99.1: the FY2016 10-K revised)", "2012-2016 EPS and revenue without the separated business"),
    "ME121": ("0001193125-17-370778", "eightk", E9, XB.format("2017-12-15", "Item 8.01"), "reserves for annuitants to be strengthened"),
}
# filed before the range and read for its 2014 figures only: no source id of the earlier sheet moves, so this one comes last
EARLIER = {"ME122": ("0001193125-13-470681", "eightk", E8, "MetLife outlook slides of 2013-12-12 (8-K, exhibit 99.1)", "the 2014 to 2016 outlook, by segment (display only)")}
TENQ = {"Q1 2014": "0000937834-14-000029", "Q2 2014": "0000937834-14-000041", "Q3 2014": "0000937834-14-000066", "Q1 2015": "0000937834-15-000027",
        "Q2 2015": "0000937834-15-000046", "Q3 2015": "0000937834-15-000059", "Q1 2016": "0000937834-16-000099", "Q2 2016": "0000937834-16-000121",
        "Q3 2016": "0000937834-16-000140", "Q1 2017": "0000937834-17-000012", "Q2 2017": "0000937834-17-000024", "Q3 2017": "0000937834-17-000031"}
num, pct, r1, M, US, line = G.num, G.pct, G.r1, G.M, G.US, H.line
NI = r"Net income \(loss\) available to MetLife, Inc.’s common shareholders"
LAB = {"prem": "Premiums", "fees": "Universal life and investment-type product policy fees", "nii": "Net investment income", "other": "Other revenues",
       "gains": r"Net investment gains \(losses\)", "deriv": r"Net derivative gains \(losses\)", "rev": "Total revenues", "ben": "Policyholder benefits and claims",
       "pre": r"Income \(loss\) from continuing operations before provision for income tax", "tax": r"Provision for income tax expense \(benefit\)",
       "cont": r"Income \(loss\) from continuing operations, net of income tax", "nci": r"Less: Net income \(loss\) attributable to noncontrolling interests",
       "pref": "Less: Preferred stock dividends"}
TQ = {"pre": r"Income \(loss\) (?:from continuing operations )?before provision for income tax"}      # the 10-Qs' label
RED = r"(?:Less: )?Preferred stock (?:redemption|repurchase) premium"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MET.json"))
    a = ap.parse_args()

    # ── the 2008-2013 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_met_2010.py", "--filings", a.filings, "--out", tmp]
    H.main()
    sys.argv = argv
    raw = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2008-2013 facts must stay as built"
    facts, base = json.loads(raw), json.loads(raw)

    # ── dates from the acceptance times ──
    acc_t = {x[3]: x[1] for x in json.load(open(os.path.join(a.filings, "allrows.json")))}

    def dated(acc):
        t = datetime.fromisoformat(acc_t[acc].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        stamp, day = t.strftime("%Y-%m-%d %H:%M"), t.date()
        assert not (9.5 <= t.hour + t.minute / 60 < 16) and day.weekday() < 5, (acc, stamp, "filed during market hours or on a weekend: decide its date")
        if t.hour < 16:
            return day.isoformat(), G.BEFORE.format(stamp)
        while True:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in CLOSED:
                return day.isoformat(), G.AFTER.format(stamp)

    for sid, (acc, sub, pat, title, sup) in {**NEW, **EARLIER}.items():
        G.SRC[sid] = (acc, sub, pat, *dated(acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("ME10", "ME32", "ME63", "ME69", *NEW, *EARLIER)}
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in G.SRC if s not in EARLIER] == sorted(pub(s) for s in G.SRC if s not in EARLIER), "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"

    # ── the five-year tables: T[sid][key] = {year: value} ──
    T, ROWS, SHR = {}, {}, {}
    for sid, y in {"ME78": 2013, "ME89": 2014, "ME99": 2015, "ME109": 2016, "ME120": 2016}.items():
        f, ROWS[sid], T[sid] = F[sid], [], {}
        yrs = list(range(y, y - 5, -1))
        s0 = next(i for i, x in enumerate(f.lines) if re.match(r"Premiums \| [\d,]+( \| [\d,]+){4}$", x))
        assert any(f.lines[s0 - k].startswith(" | ".join(map(str, yrs))) for k in range(2, 6)), (sid, "years of the table")
        for key, lab in {**LAB, "prem_red": RED}.items():
            row, v = line(f, lab, 5, s0, s0 + 60)
            T[sid][key] = dict(zip(yrs, v))
            ROWS[sid].append(row)
        d0 = next(i for i in range(s0, s0 + 130) if f.lines[i].lower().startswith("income (loss) from continuing operations") and "per common share" in f.lines[i])
        row, v = line(f, "Diluted", 5, d0, d0 + 4)
        T[sid]["eps"] = dict(zip(yrs, v))
        ROWS[sid].append(row)
        t = T[sid]
        for yy in yrs:
            assert abs(sum(t[k][yy] for k in ("prem", "fees", "nii", "other", "gains", "deriv")) - t["rev"][yy]) <= 1, (sid, yy, "revenue components")
            assert abs(t["pre"][yy] - t["tax"][yy] - t["cont"][yy]) <= 1, (sid, yy, "pre-tax income less tax")
        row, v = line(f, r"Weighted average common stock outstanding for diluted earnings per common share ?(?:\(1\))?", 3)
        SHR[sid] = {yy: (round(x / 1e6 if x > 1e6 else x, 3), sid, row) for yy, x in zip((y, y - 1, y - 2), v)}
        for yy, (sh, _, _) in SHR[sid].items():
            assert abs((t["cont"][yy] - t["nci"][yy] - t["pref"][yy] - t["prem_red"][yy]) / sh - t["eps"][yy]) < 0.011, (sid, yy)
    # the 8-Ks that recast the segments repeat every consolidated figure, so they are no vintages
    for acc, y in (("0000937834-15-000042", 2014), ("0000937834-16-000149", 2015)):
        k = open(glob.glob(os.path.join(a.filings, "eightk", acc, "EX-99.1__*.rows.txt"))[0], encoding="utf-8").read().replace("$ ", "")
        t = T["ME99"]
        assert f"Total revenues | {t['rev'][y]:,.0f} | {t['rev'][y - 1]:,.0f} | {t['rev'][y - 2]:,.0f}" in k and f"Diluted | {t['eps'][y]} | {t['eps'][y - 1]} | {t['eps'][y - 2]}" in k, acc

    # ── the quarters of 2016 without the separated business (the supplement of 2017-11-01): the year is their sum ──
    f = F["ME118"]
    s0 = next(i for i, x in enumerate(f.lines) if x.startswith("Unaudited (In millions) | March 31, 2016 | June 30, 2016 | September 30, 2016 | December 31, 2016 | March 31, 2017") and f.lines[i + 2].startswith("Premiums |"))
    f.quote(f.lines[s0])
    S, rows118 = {}, []
    for k, lab in LAB.items():
        row, v = line(f, lab, 7, s0, s0 + 40)
        S[k], q217 = sum(v[:4]), v[5]
        if k == "rev":
            prev_rev, prev_row = q217, row              # Q2 2017 on the same basis, for the change on the quarter before
        rows118.append(row)
    row, v = line(f, RED, 7, s0, s0 + 40) if any(re.match(RED, x) for x in f.lines[s0:s0 + 40]) else (None, [0.0] * 7)
    assert sum(v[:4]) == 0
    S["eps"] = round((S["cont"] - S["nci"] - S["pref"]) / SHR["ME109"][2016][0], 2)
    # compared with the filing of 2017-11-20 (later, so not cited there)
    assert S["eps"] == T["ME120"]["eps"][2016] == 3.04 and all(abs(S[k] - T["ME120"][k][2016]) <= 3 for k in LAB), S

    # ── the years left out, and the one-off tests ──
    F["ME32"].quote("Operating earnings for the full year 2009 were $2.4 billion, or $2.87 per share.")
    loss = lambda e: (f"a loss: {US(e)} a share from continuing operations; the company's operating earnings of $2.87 also leave out net investment gains and losses, which recur, "
                      "so no filing gives the year without only its one-offs")
    t = T["ME109"]
    inc = lambda t, y: t["cont"][y] - t["nci"][y] - t["pref"][y] - t["prem_red"][y]
    assert inc(t, 2012) == 1154
    dist = lambda e: (f"a distorted year: {US(e)} a share from continuing operations, {M(1154)} for the common shareholders, after a $1,868M goodwill impairment ($1.6 billion after tax) "
                      "and a $324M deferred tax benefit from converting the Japan branch, a net charge above that income; no filing gives EPS without only them")
    # 2012 without the separated business: the impairment left in it, even before tax, net of the tax benefit is under the year's income
    gw12 = line(F["ME120"], "Goodwill impairment", 5)[1][4]
    assert gw12 == 1473 and inc(T["ME120"], 2012) == 1462 and gw12 - 324 < inc(T["ME120"], 2012)
    # 2014: a loss on a sale; 2015: a tax charge; 2016: goodwill, loss recognition once the segment stood alone, separation costs (all after tax but the first)
    F["ME89"].quote("$633 million")
    assert 633 < inc(t, 2014) and 792 < inc(t, 2015)
    F["ME93"].quote("a non-cash charge to operating earnings and net income of $792 million, after tax, ($0.70 per share)")
    f = F["ME109"]
    f.quote("The year ended December 31, 2016 includes $260 million ($223 million, net of income tax) of non-cash charges for goodwill impairment associated with our Brighthouse Financial segment.")
    f.quote("resulted in a $340 million, net of income tax, charge to earnings in 2016, all in the Brighthouse Financial segment")
    f.quote("for 2016 includes Separation-related costs of $73 million, net of income tax.")
    assert inc(t, 2016) == 697 and 223 + 340 + 73 == 636 < 697, "2016's listed one-offs against the year"

    # ── the vintages: the ten fiscal years to the latest; each year from the latest filing that reports it ──
    v0 = base["history_vintages"][-1]
    eps = {int(y): (e, v0["eps_sources"][y]) for y, e in v0["eps_normalized"].items()}
    eps.update({2009: (T["ME78"]["eps"][2009], "ME78"), 2012: (T["ME78"]["eps"][2012], "ME78")})
    rev = {int(y): r for y, r in v0["revenue_usd_b"].items()}
    shs = {int(y): (s, v0["shares_sources"][y], v0["shares_rows"][y]) for y, s in v0["diluted_shares_m"].items()}
    DOC = {"ME22": "8-K of 2008-11-13", "ME25": "FY2008 10-K", "ME33": "FY2009 10-K", "ME43": "FY2010 10-K", "ME55": "FY2011 10-K", "ME61": "8-K of 2012-05-22", "ME70": "FY2012 10-K",
           "ME78": "FY2013 10-K", "ME89": "FY2014 10-K", "ME99": "FY2015 10-K", "ME109": "FY2016 10-K", "ME118": "supplement of 2017-11-01", "ME120": "8-K of 2017-11-20"}
    comp = "The life insurance industry remains highly competitive."
    swing = "both of which can fluctuate significantly from period to period"
    F["ME10"].quote(swing)
    basis = ("diluted EPS from continuing operations available to common shareholders, GAAP; the company's operating "
             f"earnings also leave out net investment gains and losses, net of tax ('{swing}'), which recur, so they are not used")
    L14 = "MetLife is a global provider of life insurance, annuities, employee benefits and asset management."
    LEAD = {"ME78": "MetLife is a leading global provider of insurance, annuities and employee benefit programs throughout the United States, Japan, Latin America, Asia, Europe and the Middle East.",
            "ME89": L14, "ME99": L14, "ME109": L14}
    CLOUD, WHY, TN = {}, {}, {}
    for sid, s in LEAD.items():
        flat = F[sid].flat
        F[sid].quote(s), F[sid].quote(comp)
        assert not re.search(r"\bcyclical", flat), (sid, "read it")
        WHY[sid] = f"'{s}' ({DOC[sid]}); '{comp}' (Item 7); the filing calls neither the company nor its business cyclical, so DURABLE (label only)"
        hits = re.findall(r"[^.]*\bcloud[^.]*\.", flat, re.I)
        assert all("arrangement" in h and ("guidance" in h or "software license" in h or "Fees Paid" in h) for h in hits), (sid, "read the cloud wording", hits)
        CLOUD[sid] = f"the {DOC[sid]} mentions cloud computing only in an accounting standard on its fees" if hits else f"the {DOC[sid]} does not mention cloud computing"
        ec = re.findall(r"[^.]*\be-commerce\b[^.]*\.", flat)
        for h in ec:
            F[sid].quote(h.strip())
        if sid == "ME78":
            F[sid].quote("career agency, bancassurance, direct marketing, brokerage, other third-party distribution, and e-commerce.")
        assert all("direct marketing" in h and "bancassurance" in h for h in ec) and not re.search(r"\b(streaming|cord-cutting|decarboni[sz]|low-carbon|stranded assets?|energy transition)", flat, re.I), sid
        TN[sid] = {"ECOMMERCE": (f"the {DOC[sid]} names e-commerce only as one of the company's own distribution channels" if ec else f"the {DOC[sid]} does not mention e-commerce"),
                   "STREAMING": f"the {DOC[sid]} has no word on it: insurance is no television network",
                   "ENERGY_TRANSITION": f"the {DOC[sid]} has no word on it: the company owns no reserves or refineries"}
    TN["ME78"] = {"ECOMMERCE": TN["ME78"]["ECOMMERCE"]}   # the other two go live after the next 10-K
    BL13, BL14 = "life insurance, annuities, employee benefits, and property and casualty insurance", "life insurance, annuities, employee benefits and asset management"
    vs = []

    def where(years):
        """'2012-2016 from the ..., 2011 from the ...', the latest filing first."""
        by = {}
        for yy in years:
            by.setdefault(eps[yy][1], []).append(yy)
        return ", ".join(f"{min(ys)}{'-' + str(max(ys)) if len(ys) > 1 else ''} from the {DOC[s]}" for s, ys in sorted(by.items(), key=lambda x: -max(x[1])))

    def vintage(sid, y, bvps, business, t, words="", growth=None, docs=None):
        doc, lbl = DOC[sid], f"FY{y % 100:02d}"
        docs = docs or sid
        g_ = growth or t
        years = range(y - 9, y + 1)
        out = {"2009": loss(eps[2009][0])}
        if eps[2012][1] != "ME120":
            out["2012"] = dist(eps[2012][0])
        assert all(eps[yy][0] > 0 for yy in years if str(yy) not in out)
        ben, pfo = t["ben"][y] / (t["prem"][y] + t["fees"][y]) * 100, lambda x, yy: x["prem"][yy] + x["fees"][yy] + x["other"][yy]
        lines_ = [("prem", "Premiums"), ("fees", "Policy fees"), ("nii", "Net investment income"), ("other", "Other revenues"), ("gains", "Net investment gains (losses)"), ("deriv", "Net derivative gains (losses)")]
        groups = [[n, round(t[k][y] / 1000, 3), r1(pct(g_[k][y - 1], g_[k][y])) if min(g_[k][y], g_[k][y - 1]) > 0 else None] for k, n in lines_]
        assert abs(sum(g[1] for g in groups) - t["rev"][y] / 1000) < 0.0065
        note = f"{lbl} income (loss) from continuing operations before income tax {M(t['pre'][y])} / total revenues {M(t['rev'][y])} ({doc})"
        old = "earlier years on the accounting for acquisition costs before 2012, and " if min(years) < 2007 else ""
        v = {"published": pub(sid), "sources": [sid], "company": "MetLife, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {str(yy): eps[yy][0] for yy in years if str(yy) not in out}, "eps_sources": {str(yy): eps[yy][1] for yy in years},
             "eps_excluded": out, "eps_first_excluded": {},
             "revenue_usd_b": {str(yy): rev[yy] for yy in years}, "diluted_shares_m": {str(yy): shs[yy][0] for yy in years},
             "shares_sources": {str(yy): shs[yy][1] for yy in years}, "shares_rows": {str(yy): shs[yy][2] for yy in years},
             "margin_signal_name": "Pre-tax margin change", "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2), "prev_fy_op_margin_note": note,
             "prev_fy_benefit_ratio": round(ben, 1), "prev_fy_sales_growth": r1(pct(g_["rev"][y - 1], g_["rev"][y])), "prev_fy_pfo_growth": r1(pct(pfo(g_, y - 1), pfo(g_, y))),
             "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax {M(t['tax'][y])} on pre-tax {M(t['pre'][y])} ({doc})",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": ROWS[sid],
             "prev_fy_pretax_margin": round(t["pre"][y] / t["rev"][y] * 100, 2), "prev_fy_pretax_margin_note": note,
             "groups": groups, "groups_basis": f"{lbl} total revenues by line ({lbl} growth{', as the FY2016 10-K gives it with the separated business' if growth else ''})",
             "business_line": business, "kind": "DURABLE", "why": WHY[docs],
             "normalization": f"{basis}; {where(years)}: {words}{old}years taken from earlier filings keep businesses since reclassified", "book_value_ps": bvps,
             "cloud_note": CLOUD[docs], "theme_notes": TN[docs]}
        if "without Brighthouse Financial" in words:
            v["without"] = "Brighthouse Financial"
        vs.append(v)

    def take(sid):
        for yy, e in T[sid]["eps"].items():
            eps[yy], rev[yy] = (e, sid), round(T[sid]["rev"][yy] / 1000, 3)
        shs.update(SHR[sid])

    take("ME78")
    vintage("ME78", 2013, 53.04, BL13, T["ME78"])
    take("ME89")
    vintage("ME89", 2014, 61.85, BL14, T["ME89"])
    take("ME99")
    vintage("ME99", 2015, 60.00, BL14, T["ME99"])
    take("ME109")
    vintage("ME109", 2016, 59.56, BL14, T["ME109"])
    # 2017-11-02: only the quarters of 2016 are restated without the separated business; its growth rates stay those of the 10-K, both years with it
    eps[2016], rev[2016] = (S["eps"], "ME118"), round(S["rev"] / 1000, 3)
    ROWS["ME118"] = rows118
    t118 = {k: {**T["ME109"][k], 2016: S[k]} for k in LAB}
    vintage("ME118", 2016, 59.56, BL14, t118, "2016 is without Brighthouse Financial, separated in August 2017 (the sum of the quarters, over the FY2016 10-K's shares), and the years before it are with it; ",
            growth=T["ME109"], docs="ME109")
    take("ME120")
    F["ME120"].quote(comp)
    vintage("ME120", 2016, 59.56, BL14, T["ME120"], docs="ME109", words="2012-2016 are without Brighthouse Financial, separated in August 2017, and the years before them are with it; 2012 is back in the history, as its impairment without that business no longer exceeds the year's income; ")

    # ── the prints ──
    prints = list(base["prints"])
    BENE = "the statement prints operating lines and their adjustments (each line here is their sum) and policyholder benefits only together with policyholder dividends: the ratio counts both, in both columns"
    BENG = "since the Q2 2016 release the statement printed is the GAAP one: the ratio counts policyholder benefits and claims alone, in both columns"

    def statement(f, n, t0):
        """The GAAP statement of income: {line: [n values]}, rows."""
        st, rows = {}, []
        for k, lab in LAB.items():
            if k == "cont" and not any(re.match(lab + r" \|", x) for x in f.lines[t0:t0 + 40]):
                lab = r"Net income \(loss\)"                   # no discontinued operations, no such line: net income
            row, st[k] = line(f, lab, n, t0, t0 + 45)
            rows.append(row)
        red = next((x for x in f.lines[t0:t0 + 45] if re.match(RED + r" \|", x)), None)
        st["red"] = H.cells(f.quote(red))[:n] if red else [0.0] * n
        return st, rows + ([red] if red else [])

    def operating(f, n, t0):
        """The operating statement plus its adjustments line by line: the same GAAP lines, benefits with policyholder dividends."""
        adj = next(i for i in range(t0, t0 + 60) if f.lines[i].startswith("Adjustments from operating earnings to income"))
        st, rows = {}, []

        def get(lab, s, e):
            row, v = line(f, lab, n, s, e)
            rows.append(row)
            return v

        add2 = lambda x, y, sgn=1: [round(p + sgn * q, 1) for p, q in zip(x, y)]
        for k in ("prem", "fees", "nii", "other", "ben"):
            lab = LAB[k] + (" and policyholder dividends" if k == "ben" else "")
            op, ad = get(lab, t0, adj), get(lab, adj, adj + 25)
            st[k] = add2(op, ad, -1 if k == "ben" else 1)      # the adjustments are printed as effects on income
        st["gains"], st["deriv"] = get(LAB["gains"], adj, adj + 25), get(LAB["deriv"], adj, adj + 25)
        st["tax"] = add2(get(LAB["tax"], t0, adj), get(r"Provision for income tax \(expense\) benefit", adj, adj + 25), -1)
        st["cont"] = get(LAB["cont"], adj, adj + 30)
        st["nci"], st["pref"] = get(LAB["nci"], adj, adj + 30), get(LAB["pref"], adj, adj + 30)
        red = next((x for x in f.lines[adj:adj + 30] if re.match(RED + r" \|", x)), None)
        st["red"] = H.cells(f.quote(red))[:n] if red else [0.0] * n
        st["pre"] = add2(st["cont"], st["tax"])
        row, st["rev"] = line(f, "Total revenues", n, adj)
        rows.append(row)
        return st, rows + ([red] if red else [])

    def add(q, y, sid, next_print, note="", table=None):
        f, lab_q = F[sid], f"Q{q} {y}"
        t0 = next(i for i, x in enumerate(f.lines) if x.startswith("Premiums |"))
        n = 2 if q == 1 else 4
        op_fmt = (y, q) < (2016, 2)
        st, rows = (operating if op_fmt else statement)(f, n, t0)
        for i in range(n):
            assert abs(sum(st[k][i] for k in ("prem", "fees", "nii", "other", "gains", "deriv")) - st["rev"][i]) <= 1.5, (sid, i, "revenue components")
            assert abs(st["pre"][i] - st["tax"][i] - st["cont"][i]) <= 1.5, (sid, i, "pre-tax income less tax")
        if q < 4:                                      # the 10-Q's own statement, later than the print: compared, never cited
            g_ = open(glob.glob(os.path.join(a.filings, "tenq", TENQ[lab_q], "10-Q__*.rows.txt"))[0], encoding="utf-8").read().split("\n")
            s = next(i for i, x in enumerate(g_) if re.match(r"Premiums \| [\d,$ ]+ \|", x))
            row = lambda lab: next(H.cells(x)[:2] for x in g_[s:s + 45] if re.match(lab + r" \|", x))
            for k in ("prem", "fees", "nii", "other", "rev", "pre", "tax"):
                assert all(abs(p - r) <= 1.5 for p, r in zip(st[k], row(TQ.get(k, LAB[k])))), (sid, k, st[k][:2])
            b, d_ = row(LAB["ben"]), row("Policyholder dividends")
            both = [p + r for p, r in zip(b, d_)] if op_fmt else b
            assert all(abs(p - r) <= 1.5 for p, r in zip(st["ben"], both)), (sid, "benefits", st["ben"], both)
        early = (y, q) <= (2014, 2)
        tail = r" ?[-—]? ?\(actual common shares outstanding\)" if early else ""
        xw = r", excluding accumulated other comprehensive income \(loss\)" if early else ", excluding AOCI other than FCTA"
        bv, bx = line(f, "Book value per common share" + tail, 2), line(f, "Book value per common share" + xw + tail, 2)
        per = lambda lab: next((f.quote(x), H.cells(x)[:4]) for x in f.lines[t0:] if re.match(lab + r" \| \(?[\d,]+\)? \| \(?\d+\.\d\d\)? \|", x))
        o, e = per("Operating earnings available to common shareholders"), per(NI)
        opq, epq = (o[0], [o[1][1], o[1][3]]), (e[0], [e[1][1], e[1][3]])
        W = r"Weighted average common shares outstanding ?[-—–] ?diluted"
        shr = line(f, W, 2, t0)
        apart = (y, q) == (2017, 3)                      # the first statement without the separated business
        pr = prints[-1]["raw"]
        raw_ = {"revenue_m": st["rev"][0], "revenue_prior_m": st["rev"][1], "revenue_prev_q_m": prev_rev if apart else pr["revenue_m"], "premiums_m": st["prem"][0], "premiums_prior_m": st["prem"][1],
                "fees_m": st["fees"][0], "fees_prior_m": st["fees"][1], "other_m": st["other"][0], "other_prior_m": st["other"][1], "nii_m": st["nii"][0], "nii_prior_m": st["nii"][1],
                "benefits_m": st["ben"][0], "benefits_prior_m": st["ben"][1], "pretax_m": st["pre"][0], "pretax_prior_m": st["pre"][1], "bvps": bv[1][0], "bvps_prior": None if apart else bv[1][1]}
        d = G.derived(raw_)
        ya = next((x for x in prints if x["quarter"] == f"Q{q} {y - 1}"), None)
        if ya and not apart:                               # the year-ago column repeats the earlier release
            assert abs(ya["raw"]["revenue_m"] - st["rev"][1]) <= 1.5 and ya["bvps_now"] == bv[1][1] and ya["eps_q"] == epq[1][1], (lab_q, "year-ago column", ya["raw"]["revenue_m"], st["rev"][1], ya["bvps_now"], bv[1][1])
        pfo = raw_["premiums_m"] + raw_["fees_m"] + raw_["other_m"]
        gains = f"net investment gains (losses) of {M(st['gains'][0])} vs {M(st['gains'][1])} and net derivative gains (losses) of {M(st['deriv'][0])} vs {M(st['deriv'][1])} in"
        xt = "without accumulated other comprehensive income" + ("" if early else " other than foreign currency translation adjustments")
        yb = f"{US(bv[1][0])} vs {US(bv[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} {xt})"
        p = {"quarter": lab_q, "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": G.SRC[sid][4], "raw": raw_, **d,
             "bvps_now": raw_["bvps"], "eps_q": epq[1][0], "eps_q_prior": epq[1][1], "op_eps_q": opq[1][0], "op_eps_q_prior": opq[1][1], "diluted_shares_m": shr[1][0], "next_print": next_print,
             "sales_note": f"total revenues {M(raw_['revenue_m'])} vs {M(raw_['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%; " + ("the release's reconciliation to GAAP" if op_fmt else "the release's statement of operations") + f"), {gains}",
             "pfo_note": f"premiums, fees and other revenues {M(pfo)} ({d['pfo_pct']:+.1f}%), premiums alone {M(raw_['premiums_m'])} ({d['prem_pct']:+.1f}%); net investment income {M(raw_['nii_m'])} ({d['nii_pct']:+.1f}%); "
                         f"policyholder benefits and claims {'and policyholder dividends ' if op_fmt else ''}{M(raw_['benefits_m'])}, {d['ben']:.1f}% of premiums and policy fees",
             "eps_note": f"quarter net income (loss) per diluted share {US(epq[1][0])} vs {US(epq[1][1])}; the company's operating figure {US(opq[1][0])} vs {US(opq[1][1])}; pre-tax income (loss) from continuing operations {M(raw_['pretax_m'])} vs {M(raw_['pretax_prior_m'])}",
             "shares_note": f"{shr[1][0]:,.1f}M average diluted shares in the quarter; book value per share " + (yb if not apart else yb + ", the year-ago figures with Brighthouse Financial, so no growth rate"),
             "rows": rows + [bv[0], bx[0], epq[0], opq[0], shr[0]]}
        p["note"] = "; ".join(x for x in (note, BENE if op_fmt else BENG) if x)
        if q == 4:                                      # the year: EPS from continuing operations over the release's own shares
            sy = line(f, W, 4, t0)[1][2]
            ann = lambda k: st[k][2]
            red = ann("red")
            e = round((ann("cont") - ann("nci") - ann("pref") - red) / sy + 1e-9, 2)
            lbl, tt = f"FY{y % 100:02d}", T[table]
            assert all(abs(ann(k) - tt[k][y]) <= 1.5 for k in ("rev", "pre", "cont", "nci", "pref")) and red == tt["prem_red"][y] and abs(e - tt["eps"][y]) <= 0.011, (y, "the release's year against the 10-K", e)
            words = (f"{lbl} from the Q4 release: income (loss) from continuing operations {M(ann('cont'))} less noncontrolling interests {M(ann('nci'))}, preferred dividends {M(ann('pref'))}"
                     + (f" and a preferred stock repurchase premium of {M(red)}" if red else "") + f", over {sy:,.1f}M diluted shares, {US(e)}")
            note_m = f"{lbl} income (loss) from continuing operations before income tax {M(ann('pre'))} / total revenues {M(ann('rev'))} (Q4 release)"
            p["fy_actual"] = {
                "fy": y, "fy_label": lbl, "eps_normalized": e, "revenue_usd_b": round(ann("rev") / 1000, 3), "diluted_shares_m": sy, "normalization_note": words,
                "op_margin": round(ann("pre") / ann("rev") * 100, 2), "op_margin_note": note_m, "benefit_ratio": round(ann("ben") / (ann("prem") + ann("fees")) * 100, 1),
                "sales_growth": r1(pct(st["rev"][3], st["rev"][2])), "pfo_growth": r1(pct(sum(st[k][3] for k in ("prem", "fees", "other")), sum(st[k][2] for k in ("prem", "fees", "other")))),
                "book_value_ps": bv[1][0], "tax_rate": round(ann("tax") / ann("pre"), 4), "tax_note": f"{lbl} income tax {M(ann('tax'))} on pre-tax {M(ann('pre'))}",
                "pretax_margin": round(ann("pre") / ann("rev") * 100, 2), "pretax_margin_note": note_m}
        prints.append(p)

    add(4, 2013, "ME76", "Q1 2014 earnings (end of April)", table="ME78")
    add(1, 2014, "ME79", "Q2 2014 earnings (end of July)", note="net income is after " + Q("ME79", "an investment loss of $343 million, after tax"))
    add(2, 2014, "ME82", "Q3 2014 earnings (end of October)")
    add(3, 2014, "ME84", "Q4 2014 earnings (mid-February)")
    add(4, 2014, "ME88", "Q1 2015 earnings (start of May)", table="ME89")
    add(1, 2015, "ME90", "Q2 2015 earnings (end of July)")
    add(2, 2015, "ME92", "Q3 2015 earnings (start of November)")
    add(3, 2015, "ME95", "Q4 2015 earnings (early February)", note="net income is after the $792M tax charge announced in September 2015")
    add(4, 2015, "ME98", "Q1 2016 earnings (start of May)", table="ME99")
    add(1, 2016, "ME101", "Q2 2016 earnings (start of August)")
    add(2, 2016, "ME103", "Q3 2016 earnings (start of November)")
    add(3, 2016, "ME105", "Q4 2016 earnings (early February)", note="pre-tax income is after a $260M goodwill impairment")
    line(F["ME105"], "Goodwill impairment", 2)
    add(4, 2016, "ME108", "Q1 2017 earnings (start of May)", table="ME109",
        note="the company says of the quarter's derivative losses: " + Q("ME108", "Approximately 94 percent of the net derivative losses in the quarter were attributable to asymmetrical and non-economic accounting."))
    add(1, 2017, "ME110", "Q2 2017 earnings (start of August)")
    add(2, 2017, "ME113", "Q3 2017 earnings (start of November)")
    add(3, 2017, "ME116", "Q4 2017 earnings (early February)", note="Brighthouse Financial, distributed on August 4, 2017, is in discontinued operations in both columns, and the change on the quarter before is on the same basis, from the supplement")
    prints[-1]["extra_sources"] = ["ME118"]
    prints[-1]["rows_supplement"] = [prev_row]
    bvs = {p["quarter"]: p["bvps_now"] for p in prints}
    assert [v["book_value_ps"] for v in vs] == [bvs["Q4 2013"], bvs["Q4 2014"], bvs["Q4 2015"]] + [bvs["Q4 2016"]] * 3

    # ── guides: no filing of the range gives net income or EPS for a year in numbers; the outlooks are text ──
    def outlook(sid, fy, label, first, last):
        flat = F[sid].flat
        assert not re.search(r"(net income|EPS|earnings per share)[^.]{0,60}(expected|between|range|guidance)[^.]{0,40}\$\d", flat), (sid, "an EPS outlook: read it")
        return {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None,
                "text": f"the outlook slides of {label} speak of operating earnings and of growth and margins by segment for {first} to {last}, with no figure for the year's net income or EPS: display only"}
    F["ME85"].quote("Near-term is 2015-2017"), F["ME96"].quote("Focus of This Year’s Outlook Call is 2016 to 2018")
    F["ME122"].quote("Expect mid-single digit growth in PFOs1 in 2014, with acceleration in 2015-2016")
    guides = [outlook("ME122", 2014, "2013-12-12", 2014, 2016), outlook("ME85", 2015, "2014-12-12", 2015, 2017), outlook("ME96", 2016, "2015-12-11", 2016, 2018), outlook("ME107", 2017, "2016-12-15", 2017, 2019)]

    D = lambda sid, x, text: {"published": pub(sid), "annual": x, "source": sid, "note": text}
    dq = lambda sid, x, qq, s: D(sid, round(4 * x, 4), f"${4 * x:.2f} a year, four times the quarterly ${f'{x:.3f}'.rstrip('0') if x != 0.4 else '0.40'} (" + Q(sid, s) + ")")
    dividends = [
        dq("ME78", 0.275, "", "declared a first quarter 2014 common stock dividend of $0.275 per share"),
        dq("ME80", 0.35, "", "declared a second quarter 2014 common stock dividend of $0.35 per share"),
        dq("ME89", 0.35, "", "declared a first quarter 2015 common stock dividend of $0.35 per share"),
        dq("ME91", 0.375, "", "declared a second quarter 2015 common stock dividend of $0.375 per share"),
        dq("ME99", 0.375, "", "declared a first quarter 2016 common stock dividend of $0.375 per share"),
        dq("ME102", 0.40, "", "declared a second quarter 2016 common stock dividend of $0.400 per share"),
        dq("ME111", 0.40, "", "declared a second quarter 2017 common stock dividend of $0.40 per share"),
        dq("ME119", 0.40, "", "declared a fourth quarter 2017 common stock dividend of $0.40 per share"),
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    capital = [
        C("ME77", "a subsidiary is to be sold at a loss: {0}", "The Company expects to record a charge of between $350 million and $390 million, net of tax, reflecting the estimated loss on sale, in the first quarter of 2014."),
        C("ME81", "share repurchases are to resume: {0}", "Plan to repurchase up to $1 billion"),
        C("ME83", "the Financial Stability Oversight Council notified the company {0}", "that it has been preliminarily designated a non-bank SIFI."),
        C("ME86", "the Board approved {0}", "a new $1 billion share repurchase authorization"),
        C("ME87", "the company was notified {0}", "that it has been designated a non-bank systemically important financial institution (SIFI)"),
        C("ME93", "a tax charge is expected in the third quarter of 2015: {0}", "a non-cash charge to operating earnings and net income of $792 million, after tax, ($0.70 per share)"),
        C("ME94", "more share repurchases are authorized, {0}", "bringing MetLife’s available repurchase authorization to $1 billion"),
        C("ME97", "the company announced {0}, in a form not yet decided: {1}", "a plan to pursue the separation of a substantial portion of its U.S. Retail segment", "a public offering of shares in an independent, publicly traded company, a spin-off, or a sale"),
        C("ME100", "the U.S. retail advisor force is to be sold to Massachusetts Mutual: {0}", "The purchase price is approximately $300 million, subject to customary adjustments."),
        C("ME102", "a court rescinded the company's designation as systemically important, and the government appealed: {0}", "On April 8, 2016, the FSOC filed a notice of appeal of the D.C. District Court’s order."),
        C("ME104", "the retail business to be separated, Brighthouse Financial, filed its registration: {0}", "a pro-rata distribution of at least 80.1 percent of the shares of Brighthouse Financial’s common stock to MetLife’s shareholders."),
        C("ME106", "the Board approved a new repurchase authorization: {0}", "$3 billion"),
        C("ME112", "the separation is approved: {0}", "MetLife common shareholders will receive a distribution of one share of Brighthouse Financial common stock for every 11 shares of MetLife common stock they own as of the close of business on the July 19 record date."),
        C("ME114", "MetLife said {0}", "it has completed the spin-off of Brighthouse Financial, Inc."),
        C("ME115", "Brighthouse Financial was distributed on August 4, 2017: {0}; {1}", "MetLife common shareholders received one share of Brighthouse common stock for every 11 shares of MetLife common stock they owned.",
          "MetLife now anticipates 2017 third quarter realized net investment losses of approximately $1.4 billion, net of income tax, related to the Separation."),
        C("ME117", "the Board approved {0}, and the company intends to give up the rest of its Brighthouse Financial shares {1}", "a new $2 billion authorization for the company to repurchase its common stock", "through an exchange offer for MetLife common stock during 2018"),
        C("ME121", "reserves for annuitants who could not be reached are to be strengthened: {0}", "Taking these actions would result in strengthening reserves, which in the period recorded may be material to our results of operations"),
    ]
    F["ME112"].quote("the distribution date will be 5 p.m. New York City time on Friday, Aug. 4, 2017.")
    F["ME115"].quote("Brighthouse common stock began trading on The NASDAQ Stock Market LLC under the symbol “BHF” on August 7, 2017.")
    distributions = [{"published": pub("ME114"), "source": "ME114", "effective": "2017-08-07", "yahoo_factor": [1122, 1000], "name": "Brighthouse Financial", "distributed": "2017-08-04",
                      "text": "one Brighthouse Financial share for every 11 MetLife shares, distributed on 2017-08-04 after the close; the shares trade without it from the next trading day"}]
    facts["history_vintages"] += vs
    facts["prints"] = prints
    for key, new in (("guides", guides), ("dividends", dividends), ("capital", capital), ("distributions", distributions)):
        facts[key] = facts[key] + new
        assert facts[key][:len(base[key])] == base[key] and [x["published"] for x in facts[key][len(base[key]):]] == sorted(x["published"] for x in new)
    assert facts["prints"][:len(base["prints"])] == base["prints"] and facts["history_vintages"][:len(base["history_vintages"])] == base["history_vintages"]
    assert facts["rule_t"] == base["rule_t"] and all(facts["sources"][k] == s for k, s in base["sources"].items())
    facts["_doc"] = facts["_doc"].replace("gen_met.py and gen_met_2010.py from", "gen_met.py, gen_met_2010.py and gen_met_2014.py from")
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_met.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(facts['history_vintages'])} vintages, {len(prints)} prints, {len(facts['guides'])} guides, {len(facts['dividends'])} dividends, {len(facts['sources'])} sources; {sum(map(len, G.CHECK.values()))} strings to verify")
    for v in vs:
        print(v["published"], v["fy_label"], v["eps_normalized"], "out", list(v["eps_excluded"]), "rev", v["revenue_usd_b"][max(v["revenue_usd_b"])], "tax", v["tax_rate"], "mgn", v["prev_fy_op_margin"], "\n  ", v["normalization"][330:], "\n  ", v["cloud_note"], v["theme_notes"].get("ECOMMERCE"))
    for p in prints[len(base["prints"]):]:
        print(p["published"], p["quarter"], p["sales_pct"], p["seq_pct"], "pfo", p["pfo_pct"], "ben", p["ben"], p["ben_bp"], "nii", p["nii_pct"], "bv", p["bvps_pct"], "mgn", p["pretax_margin"], p["pretax_margin_bp"], "eps", p["eps_q"], p["op_eps_q"], "sh", p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized", ""))


if __name__ == "__main__":
    main()
