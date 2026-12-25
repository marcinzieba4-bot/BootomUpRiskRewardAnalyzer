#!/usr/bin/env python3
"""
Extend retro/facts/MET.json to 2010-2013 from MetLife, Inc.'s own SEC filings (CIK 1099219).

    python3 -I retro/generators/met/gen_met_2010.py --filings <dir> [--out retro/facts/MET.json]

It first runs gen_met.py (2008-2009), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads: those of
gen_met.py's docstring, then

    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 10-Q/A
    python3 retro/tools/edgar.py fetch 1099219 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-Q

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_met.json (both ranges). No filing accepted after 2013-12-31 is opened.

What the range adds to the rules of gen_met.py (retro/README.md, "MET 2010-2013"; decided before any model of the range was scored):
  - FY2009 is out: a loss from continuing operations, and the company's figure (operating earnings) also leaves out net investment gains and
    losses, which recur, so no filing gives the year without only its one-offs;
  - FY2012 is out as distorted: the goodwill impairment, net of a one-off tax benefit, exceeds the year's income, with no figure without them;
  - EPS from continuing operations also leaves out noncontrolling interests and the preferred stock redemption premium, as the 10-Ks compute it;
  - each 10-K and each recast that moves a consolidated figure is a vintage of the ten fiscal years to its latest (never before 2002);
  - from Q2 2012 the release prints operating lines and their adjustments: each GAAP line is their sum, and benefits come with policyholder
    dividends in both columns. The 10-Qs' statements are compared here (never cited: they are later than the prints).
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

BASE_SHA = "144167dee52869aa84664b1f66c709417a44cfedbfb4d2b7775eb1125d3a7ac4"      # the 2008-2009 sheet
CLOSED = {"2012-10-29", "2012-10-30"}      # the only market holidays that could follow a filing used here
REL = G.REL
XB = "MetLife 8-K of {} ({})"
# id: (accession, folder, main-document glob, title, what it supports); the dates come from the acceptance times in <dir>/allrows.json
NEW = {
    "ME32": ("0000950123-10-007777", "eightk", "EX-99.1__*", REL.format("Q4 2009"), "the Q4 2009 print and the 2009 loss"),
    "ME33": ("0000950123-10-018284", "tenk", "10-K__*", "MetLife FY2009 10-K", "2005-2009 EPS and revenue, the 2007-2009 diluted share counts, the business"),
    "ME34": ("0000950123-10-021848", "eightk", "EX-99.1__*", "MetLife release of 2010-03-08 on American Life Insurance Company (8-K, exhibit 99.1)", "the acquisition agreed"),
    "ME35": ("0000950123-10-040647", "eightk", "EX-99.1__*", REL.format("Q1 2010"), "the Q1 2010 print"),
    "ME36": ("0000950123-10-069800", "eightk", "EX-99.1__*", REL.format("Q2 2010"), "the Q2 2010 print"),
    "ME37": ("0000950123-10-073439", "eightk", "8-K__*", XB.format("2010-08-05", "Item 8.01"), "the August 2010 common stock offering"),
    "ME38": ("0000950123-10-097569", "eightk", "EX-99.1__*", REL.format("Q3 2010"), "the Q3 2010 print"),
    "ME39": ("0000950123-10-097569", "eightk", "EX-99.3__*", "MetLife release of 2010-10-26 (8-K, exhibit 99.3)", "the 2010 annual dividend"),
    "ME40": ("0000950123-10-098393", "eightk", "EX-99.1__*", "MetLife release of 2010-11-01 (8-K, exhibit 99.1)", "the acquisition completed"),
    "ME41": ("0000950123-10-110992", "eightk", "EX-99.2__*", "MetLife investor day release of 2010-12-06 (8-K, exhibit 99.2)", "the 2010 net income per share range; the 2011 operating earnings outlook (display only)"),
    "ME42": ("0000950123-11-011071", "eightk", "EX-99.1__*", REL.format("Q4 2010"), "the Q4 2010 print and the 2010 year"),
    "ME43": ("0000950123-11-018077", "tenk", "10-K__*", "MetLife FY2010 10-K", "2006-2010 EPS and revenue, the 2008-2010 diluted share counts, the business"),
    "ME44": ("0000950123-11-021339", "eightk", "8-K__*", XB.format("2011-03-02", "Items 1.01 and 8.01"), "the convertible preferred stock repurchase"),
    "ME45": ("0000950123-11-044649", "eightk", "EX-99.1__*", REL.format("Q1 2011"), "the Q1 2011 print"),
    "ME46": ("0000950123-11-067483", "eightk", "EX-99.1__*", "MetLife release of 2011-07-21 (8-K, exhibit 99.1)", "the bank's depository business for sale"),
    "ME47": ("0000950123-11-069715", "eightk", "EX-99.1__*", REL.format("Q2 2011"), "the Q2 2011 print"),
    "ME48": ("0000950123-11-088935", "eightk", "8-K__*", XB.format("2011-10-06", "Item 7.01"), "charges expected in the third quarter of 2011"),
    "ME49": ("0000950123-11-090120", "eightk", "EX-99.1__*", "MetLife release of 2011-10-12 (8-K, exhibit 99.1)", "the bank's forward mortgage business for sale"),
    "ME50": ("0000950123-11-092545", "eightk", "EX-99.1__*", REL.format("Q3 2011"), "the Q3 2011 print"),
    "ME51": ("0000950123-11-095417", "tenq", "10-Q__*", "MetLife Q3 2011 10-Q", "the 2011 annual dividend"),
    "ME52": ("0000950123-11-101876", "eightk", "EX-99.2__*", "MetLife outlook release of 2011-12-05 (8-K, exhibit 99.2)", "the 2011 and 2012 operating earnings outlook (display only)"),
    "ME53": ("0001193125-11-352223", "eightk", "EX-99.1__*", "MetLife release of 2011-12-27 (8-K, exhibit 99.1)", "the bank's deposits to be sold"),
    "ME54": ("0001193125-12-061190", "eightk", "EX-99.1__*", REL.format("Q4 2011"), "the Q4 2011 print and the 2011 year"),
    "ME55": ("0001193125-12-085720", "tenk", "10-K__*", "MetLife FY2011 10-K", "2007-2011 EPS and revenue, the 2009-2011 diluted share counts, the business"),
    "ME56": ("0001193125-12-113089", "eightk", "EX-99.1__*", "MetLife release of 2012-03-13 (8-K, exhibit 99.1)", "the Federal Reserve's objection to the capital plan"),
    "ME57": ("0001193125-12-168620", "eightk", "EX-99.1__*", "MetLife 8-K of 2012-04-18 (exhibit 99.1: historical results financial supplement)", "2011 on the new accounting for acquisition costs"),
    "ME58": ("0001193125-12-171655", "eightk", "8-K__*", XB.format("2012-04-20", "Items 2.02 and 7.01"), "preliminary first quarter figures released early (text only)"),
    "ME59": ("0001193125-12-186361", "eightk", "EX-99.1__*", REL.format("Q1 2012"), "the Q1 2012 print"),
    "ME60": ("0001193125-12-191164", "eightk", "EX-99.1__*", "MetLife release of 2012-04-26 on reverse mortgages (8-K, exhibit 99.1)", "the bank's reverse mortgages given up"),
    "ME61": ("0001193125-12-243946", "eightk", "EX-99.1__*", "MetLife 8-K of 2012-05-22 (Item 8.01, exhibit 99.1: the FY2011 10-K revised)", "2007-2011 EPS and revenue on the new accounting for acquisition costs"),
    "ME62": ("0001193125-12-329109", "eightk", "EX-99.1__*", REL.format("Q2 2012"), "the Q2 2012 print"),
    "ME63": ("0001193125-12-443844", "eightk", "EX-99.1__*", REL.format("Q3 2012"), "the Q3 2012 print; the goodwill impairment after tax"),
    "ME64": ("0001193125-12-449670", "eightk", "EX-99.1__*", "MetLife release of 2012-11-02 (8-K, exhibit 99.1)", "the bank's mortgage servicing to be sold"),
    "ME65": ("0001193125-12-457730", "tenq", "10-Q__*", "MetLife Q3 2012 10-Q", "the 2012 annual dividend; the October 2012 share issue"),
    "ME66": ("0001193125-12-500835", "eightk", "EX-99.2__*", "MetLife outlook release of 2012-12-13 (8-K, exhibit 99.2)", "the 2012 and 2013 operating earnings outlook (display only)"),
    "ME67": ("0001193125-13-012030", "eightk", "EX-99.1__*", "MetLife release of 2013-01-14 (8-K, exhibit 99.1)", "the bank's deposits sold"),
    "ME68": ("0001193125-13-033501", "eightk", "EX-99.1__*", "MetLife release of 2013-02-01 (8-K, exhibit 99.1)", "the Provida acquisition agreed"),
    "ME69": ("0001193125-13-055776", "eightk", "EX-99.1__*", REL.format("Q4 2012"), "the Q4 2012 print and the 2012 year"),
    "ME70": ("0001193125-13-077792", "tenk", "10-K__*", "MetLife FY2012 10-K", "2008-2012 EPS and revenue, the 2010-2012 diluted share counts, the business; the first quarterly dividend"),
    "ME71": ("0001193125-13-192438", "eightk", "EX-99.1__*", REL.format("Q1 2013"), "the Q1 2013 print"),
    "ME72": ("0001193125-13-204734", "tenq", "10-Q__*", "MetLife Q1 2013 10-Q", "the second quarter 2013 dividend"),
    "ME73": ("0001193125-13-312599", "eightk", "EX-99.1__*", REL.format("Q2 2013"), "the Q2 2013 print"),
    "ME74": ("0001193125-13-418798", "eightk", "EX-99.1__*", REL.format("Q3 2013"), "the Q3 2013 print"),
    "ME75": ("0000737026-13-000010", "tenq", "10-Q__*", "MetLife Q3 2013 10-Q", "the fourth quarter 2013 dividend; the September 2013 share issue"),
}
num, pct, r1, M, US = G.num, G.pct, G.r1, G.M, G.US


def cells(ln):
    """A converted row's values after its label: numbers, 0 for a dash, footnote marks and stray signs dropped."""
    out = []
    for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]:
        c = c.replace("$", "").strip()
        v = 0.0 if c in ("—", "–", "-") else num(c)
        if v is not None:
            out.append(v)
    return out


def line(f, label, n, start=0, end=None):
    """The first row at or after `start` whose label matches in full, with at least n values: (row, the first n)."""
    for ln in f.lines[start:end]:
        if re.match(rf"(?:{label})(?: \(\d\))*(?:,? ?\(\d\))* \|", ln):
            v = cells(ln)
            if len(v) >= n:
                return f.quote(ln), v[:n]
    raise AssertionError((f.sid, "row not found", label))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MET.json"))
    a = ap.parse_args()

    # ── the 2008-2009 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_met.py", "--filings", a.filings, "--out", tmp]
    G.main()
    sys.argv = argv
    raw = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "the 2008-2009 facts must stay as built"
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

    for sid, (acc, sub, pat, title, sup) in NEW.items():
        G.SRC[sid] = (acc, sub, pat, *dated(acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("ME10", "ME31", *NEW)}
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in G.SRC] == sorted(pub(s) for s in G.SRC), "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"

    # ── the five-year tables: T[sid][key] = {year: value} ──
    T, ROWS = {}, {}
    LINES = (("prem", "Premiums"), ("fees", "Universal life and investment-type product policy fees"), ("nii", "Net investment income"),
             ("other", "Other revenues"), ("gains", r"Net investment gains \(losses\)"), ("deriv", r"Net derivative gains \(losses\)"), ("rev", "Total revenues"),
             ("ben", "Policyholder benefits and claims"), ("pre", r"Income \(loss\) from continuing operations before provision for income tax"),
             ("tax", r"Provision for income tax expense \(benefit\)"), ("cont", r"Income \(loss\) from continuing operations, net of income tax"),
             ("nci", r"Less: Net income \(loss\) attributable to noncontrolling interests"), ("pref", "Less: Preferred stock dividends"))
    for sid, y in {"ME33": 2009, "ME43": 2010, "ME55": 2011, "ME61": 2011, "ME70": 2012}.items():
        f, ROWS[sid], T[sid] = F[sid], [], {}
        yrs = list(range(y, y - 5, -1))
        s0 = next(i for i, x in enumerate(f.lines) if re.match(r"Premiums \| [\d,]+( \| [\d,]+){4}$", x))
        assert any(f.lines[s0 - k].startswith(" | ".join(map(str, yrs))) for k in range(2, 6)), (sid, "years of the table")
        for key, lab in LINES:
            if key == "deriv" and sid == "ME33":       # in the investment gains of that 10-K
                T[sid][key] = dict.fromkeys(yrs, 0.0)
                continue
            row, v = line(f, lab, 5, s0, s0 + 60)
            T[sid][key] = dict(zip(yrs, v))
            ROWS[sid].append(row)
        T[sid]["prem_red"] = dict.fromkeys(yrs, 0.0)
        if sid in ("ME55", "ME61", "ME70"):
            row, v = line(f, "Preferred stock redemption premium", 5, s0, s0 + 60)
            T[sid]["prem_red"] = dict(zip(yrs, v))
            ROWS[sid].append(row)
        d0 = next(i for i in range(s0, s0 + 130) if re.match(r"income \(loss\) from continuing operations available to metlife, inc\.’s common shareholders per common share", f.lines[i].lower()))
        row, v = line(f, "Diluted", 5, d0, d0 + 4)
        T[sid]["eps"] = dict(zip(yrs, v))
        ROWS[sid].append(row)
        t = T[sid]
        for yy in yrs:
            assert abs(sum(t[k][yy] for k in ("prem", "fees", "nii", "other", "gains", "deriv")) - t["rev"][yy]) <= 1, (sid, yy, "revenue components")
            assert abs(t["pre"][yy] - t["tax"][yy] - t["cont"][yy]) <= 1, (sid, yy, "pre-tax income less tax")

    SHR = {}
    for sid, y in {"ME33": 2009, "ME43": 2010, "ME55": 2011, "ME61": 2011, "ME70": 2012}.items():
        row, v = line(F[sid], r"Weighted average common stock outstanding for diluted earnings per common share ?(?:\(1\))?", 3)
        SHR[sid] = {yy: (round(x / 1e6, 3), sid, row) for yy, x in zip((y, y - 1, y - 2), v)}
        t = T[sid]
        for yy, (sh, _, _) in SHR[sid].items():         # the 10-K's EPS is income less noncontrolling interests, preferred dividends and the redemption premium
            if yy <= 2008:                              # most of those interests were in the reinsurance business, a discontinued operation
                continue
            assert abs((t["cont"][yy] - t["nci"][yy] - t["pref"][yy] - t["prem_red"][yy]) / sh - t["eps"][yy]) < 0.011, (sid, yy)

    # ── the quarters of 2011 revised on 2012-04-18: the year is their sum ──
    f = F["ME57"]
    s0 = next(i for i, x in enumerate(f.lines) if x.startswith("CONSOLIDATED STATEMENTS OF OPERATING EARNINGS AVAILABLE"))
    f.quote("Unaudited (In millions) | March 31, 2011 | June 30, 2011 | September 30, 2011 | December 31, 2011 | March 31, 2012")
    adj = next(i for i in range(s0, s0 + 60) if f.lines[i].startswith("Adjustments from operating earnings to income"))
    rows56, S = [], {}

    def yr(lab, start, end=None):
        row, v = line(f, lab, 4, start, end)
        rows56.append(row)
        return sum(v)

    for k, lab in (("prem", "Premiums"), ("fees", "Universal life and investment-type product policy fees"), ("nii", "Net investment income"), ("other", "Other revenues")):
        S[k] = yr(lab, s0, adj) + yr(lab, adj, adj + 20)
    S["gains"], S["deriv"] = yr(r"Net investment gains \(losses\)", adj), yr(r"Net derivative gains \(losses\)", adj)
    S["tax"] = yr(r"Provision for income tax expense \(benefit\)", s0, adj) - yr(r"Provision for income tax \(expense\) benefit", adj)
    S["cont"] = yr(r"Income \(loss\) from continuing operations, net of income tax", adj)
    S["nci"], S["pref"], S["red"] = yr(r"Less: Net income \(loss\) attributable to noncontrolling interest", adj), yr("Less: Preferred stock dividends", adj), yr("Less: Preferred stock redemption premium", adj)
    S["rev"], S["pre"] = sum(S[k] for k in ("prem", "fees", "nii", "other", "gains", "deriv")), S["cont"] + S["tax"]
    S["eps"] = round((S["cont"] - S["nci"] - S["pref"] - S["red"]) / SHR["ME55"][2011][0], 2)
    # compared with the filing of 2012-05-22 (later, so not cited there)
    assert S["eps"] == T["ME61"]["eps"][2011] == 5.74 and abs(S["rev"] - T["ME61"]["rev"][2011]) <= 5 and abs(S["pre"] - T["ME61"]["pre"][2011]) <= 5, S

    # ── the years left out ──
    f = F["ME32"]
    f.quote("MetLife today also reported a full year 2009 net loss of $2.4 billion, or $2.89 per share, reflecting net investment losses of $5.1 billion, after income tax.")
    f.quote("Operating earnings for the full year 2009 were $2.4 billion, or $2.87 per share.")
    loss = lambda e: (f"a loss: {US(e)} a share from continuing operations; the company's operating earnings of $2.87 also leave out net investment gains and losses, which recur, "
                      "so no filing gives the year without only its one-offs")
    F["ME63"].quote("including a $1.6 billion, after tax, goodwill impairment")
    F["ME69"].quote("a deferred tax benefit of $324 million related to the conversion of the company’s Japan branch to a subsidiary")
    gw = next(x for x in F["ME69"].lines if x.startswith("Goodwill impairment | — | — | (1,868)"))
    F["ME69"].quote(gw)
    t = T["ME70"]
    inc12 = t["cont"][2012] - t["nci"][2012] - t["pref"][2012]
    assert inc12 == 1154 and 1600 - 324 > inc12, "the listed one-offs against the year"
    dist = lambda e: (f"a distorted year: {US(e)} a share from continuing operations, {M(inc12)} for the common shareholders, after a $1,868M goodwill impairment ($1.6 billion after tax) "
                      "and a $324M deferred tax benefit from converting the Japan branch, a net charge above that income; no filing gives EPS without only them")
    # FY2010 and FY2011 pass the one-off test
    F["ME43"].quote("Income from continuing operations, net of income tax for 2010 includes $138 million of expenses related to the acquisition and integration of ALICO.")
    assert 138 < 0.1 * T["ME43"]["cont"][2010]

    # ── the vintages: the ten fiscal years to the latest, never before 2002; each year from the latest filing that reports it ──
    v0 = base["history_vintages"][-1]
    eps = {int(y): (e, v0["eps_sources"][y]) for y, e in v0["eps_normalized"].items()}
    rev = {int(y): r for y, r in v0["revenue_usd_b"].items()}
    shs = {int(y): (s, v0["shares_sources"][y], v0["shares_rows"][y]) for y, s in v0["diluted_shares_m"].items()}
    DOC = {"ME33": "FY2009 10-K", "ME43": "FY2010 10-K", "ME55": "FY2011 10-K", "ME57": "8-K of 2012-04-18", "ME61": "8-K of 2012-05-22", "ME70": "FY2012 10-K"}
    comp = "The life insurance industry remains highly competitive."
    notself = "the 10-K calls neither the company nor its business cyclical, so DURABLE (label only)"
    swing = "both of which can fluctuate significantly from period to period"
    basis = ("diluted EPS from continuing operations available to common shareholders, GAAP; the company's operating "
             f"earnings also leave out net investment gains and losses, net of tax ('{swing}'), which recur, so they are not used")
    F["ME10"].quote(swing)
    LEAD = {"ME33": "MetLife is a leading provider of insurance, employee benefits and financial services with operations throughout the United States and the Latin America, Asia Pacific and Europe, Middle East and India (“EMEI”) regions.",
            "ME43": "With a more than 140-year history, we have grown to become a leading global provider of insurance, annuities and employee benefit programs, serving 90 million customers in over 60 countries.",
            "ME55": "With a more than 140-year history, we have grown to become a leading global provider of insurance, annuities and employee benefit programs, serving 90 million customers in over 50 countries.",
            "ME70": "With a more than 140-year history, we have grown to become a leading global provider of insurance, annuities and employee benefit programs, serving 90 million customers."}
    WHY = {}
    for sid, s in LEAD.items():
        F[sid].quote(s), F[sid].quote(comp)
        hits = re.findall(r"[^.]*\b(?:is|are|historically|highly) cyclical[^.]*\.", F[sid].flat)
        assert all("cyclical within a month" in h for h in hits), (sid, hits)     # the bank's mortgage originations, not the insurer
        WHY[sid] = f"'{s}' ({DOC[sid]}); '{comp}' (Item 7); {notself}"
    for sid in ("ME55", "ME61", "ME70"):
        assert "cloud" not in F[sid].flat.lower(), (sid, "read the cloud wording")
    BL9 = "life insurance, annuities, group benefits, retirement and savings products, auto and home insurance, and retail banking"
    BL10 = "life insurance, annuities, employee benefit programs, and auto and home insurance"
    vs = []

    def vintage(sid, y, bvps, words, business, why, src_words, cloud=None, over=None, t=None):
        doc, lbl = DOC[sid], f"FY{y % 100:02d}"
        years = range(max(2002, y - 9), y + 1)
        out = {k: x for k, x in (("2009", loss(eps[2009][0])), ("2012", dist(eps[2012][0]) if 2012 in eps else None)) if x}
        assert all(eps[yy][0] > 0 for yy in years if str(yy) not in out)
        ben, pfo = t["ben"][y] / (t["prem"][y] + t["fees"][y]) * 100, lambda yy: t["prem"][yy] + t["fees"][yy] + t["other"][yy]
        lines_ = [("prem", "Premiums"), ("fees", "Policy fees"), ("nii", "Net investment income"), ("other", "Other revenues"), ("gains", "Net investment gains (losses)")]
        lines_ += [("deriv", "Net derivative gains (losses)")] if t["deriv"][y] else []
        groups = [[n, round(t[k][y] / 1000, 3), r1(pct(t[k][y - 1], t[k][y])) if min(t[k][y], t[k][y - 1]) > 0 else None] for k, n in lines_]
        assert abs(sum(g[1] for g in groups) - t["rev"][y] / 1000) < 0.0065
        note = f"{lbl} income (loss) from continuing operations before income tax {M(t['pre'][y])} / total revenues {M(t['rev'][y])} ({doc})"
        v = {"published": pub(sid), "sources": [sid], "company": "MetLife, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {str(yy): eps[yy][0] for yy in years if str(yy) not in out}, "eps_sources": {str(yy): eps[yy][1] for yy in years},
             "eps_excluded": out, "eps_first_excluded": v0["eps_first_excluded"] if years[0] == 2002 else {},
             "revenue_usd_b": {str(yy): rev[yy] for yy in years}, "diluted_shares_m": {str(yy): shs[yy][0] for yy in years},
             "shares_sources": {str(yy): shs[yy][1] for yy in years}, "shares_rows": {str(yy): shs[yy][2] for yy in years},
             "margin_signal_name": "Pre-tax margin change", "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2), "prev_fy_op_margin_note": note,
             "prev_fy_benefit_ratio": round(ben, 1), "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_pfo_growth": r1(pct(pfo(y - 1), pfo(y))),
             "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": f"{lbl} income tax {M(t['tax'][y])} on pre-tax {M(t['pre'][y])} ({doc})",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": ROWS[sid],
             "prev_fy_pretax_margin": round(t["pre"][y] / t["rev"][y] * 100, 2), "prev_fy_pretax_margin_note": note,
             "groups": groups, "groups_basis": f"{lbl} total revenues by line ({lbl} growth)", "business_line": business, "kind": "DURABLE", "why": why,
             "normalization": f"{basis}; {src_words}", "book_value_ps": bvps}
        if cloud:
            v["cloud_note"] = cloud
        vs.append(v)

    def take(sid):
        for yy, e in T[sid]["eps"].items():
            eps[yy], rev[yy] = (e, sid), round(T[sid]["rev"][yy] / 1000, 3)
        shs.update(SHR[sid])

    old = "2003 from the 8-K of 2008-11-13 and 2002 from the FY2006 10-K"
    old4 = "2004 from the FY2008 10-K, " + old
    seam = "years taken from earlier filings keep businesses since reclassified"
    take("ME33")
    vintage("ME33", 2009, 37.54, "", BL9, WHY["ME33"], f"2005-2009 from the FY2009 10-K; {old4}: {seam}", t=T["ME33"])
    take("ME43")
    vintage("ME43", 2010, 44.18, "", BL10, WHY["ME43"], f"2006-2010 from the FY2010 10-K; 2005 from the FY2009 10-K, {old4}: {seam}", t=T["ME43"])
    take("ME55")
    old5 = f"2006 from the FY2010 10-K, 2005 from the FY2009 10-K, {old4}: {seam}"
    vintage("ME55", 2011, 54.59, "", BL10, WHY["ME55"], f"2007-2011 from the FY2011 10-K; {old5}", t=T["ME55"])
    # 2012-04-18: only the quarters of 2011 are revised; benefits are printed with policyholder dividends there, so that ratio stays the 10-K's
    eps[2011], rev[2011] = (S["eps"], "ME57"), round(S["rev"] / 1000, 3)
    ROWS["ME57"] = rows56
    t56 = {k: dict(x) for k, x in T["ME55"].items()}
    for k in ("prem", "fees", "nii", "other", "gains", "deriv", "rev", "pre", "tax"):
        t56[k][2011] = S[k]
    acq = "the accounting for acquisition costs adopted in 2012"
    vintage("ME57", 2011, 52.43, "", BL10, WHY["ME55"], f"2011 from the revised quarters in the 8-K of 2012-04-18 ({acq}), their sum over the FY2011 10-K's shares; 2007-2010 from the FY2011 10-K on the accounting before it; {old5}", t=t56)
    take("ME61")
    vintage("ME61", 2011, 52.43, "", BL10, WHY["ME55"], f"2007-2011 from the 8-K of 2012-05-22 ({acq}); earlier years on the accounting before it: {old5}", t=T["ME61"],
            cloud="neither the FY2011 10-K nor its revision of 2012-05-22 mentions cloud computing")
    take("ME70")
    vintage("ME70", 2012, 57.17, "", BL10, WHY["ME70"], f"2008-2012 from the FY2012 10-K ({acq}); 2007 from the 8-K of 2012-05-22; earlier years on the accounting before it: 2006 from the FY2010 10-K, 2005 from the FY2009 10-K, "
            f"2004 from the FY2008 10-K, 2003 from the 8-K of 2008-11-13: {seam}", t=T["ME70"], cloud="the FY2012 10-K does not mention cloud computing")
    # recasts that repeat every consolidated EPS are no vintage: the supplements of 2010-01-25 and 2012-10-24 and the 8-K of 2012-11-16
    k = open(glob.glob(os.path.join(a.filings, "eightk", "0001193125-12-474227", "EX-99.1__*.rows.txt"))[0], encoding="utf-8").read()
    assert re.search(r"Diluted \| 5\.74 \| 2\.81 \| \(3\.17\)", k) and "Total revenues | 70,242 | 52,248 | 40,645" in k.replace("$ ", "")
    k = open(glob.glob(os.path.join(a.filings, "eightk", "0001193125-12-433527", "EX-99.1__*.rows.txt"))[0], encoding="utf-8").read()
    assert "| 3,426 | 959 | (174) | 2,264" in k and "Income (loss) from continuing operations, net of income tax | 6,391 |" in k
    k = open(glob.glob(os.path.join(a.filings, "eightk", "0000950123-10-005033", "EX-99.1__*.rows.txt"))[0], encoding="utf-8").read()
    assert "Net income (loss) available to MetLife, Inc.’s common shareholders | 954 | (574) | (1,433) | (650)" in k

    # ── the prints ──
    prints = list(base["prints"])
    ALICO = "American Life Insurance Company"
    BENE = "from the Q2 2012 release on, the statement prints operating lines and their adjustments (each line here is their sum) and policyholder benefits only together with policyholder dividends: the ratio counts both, in both columns"
    GAAP = {k: lab for k, lab in LINES if k not in ("gains", "deriv")}

    def statement(f, n, t0):
        """The GAAP statement of income: {line: [n values]}, rows."""
        st, rows = {}, []
        for k, lab in GAAP.items():
            if k == "nci" and f.sid == "ME59":
                lab = r"Less: Net income \(loss\) attributable to noncontrolling interests"
            row, v = line(f, lab, n, t0, t0 + 45)
            st[k] = v
            rows.append(row)
        row, st["gains"] = line(f, r"Total net investment gains \(losses\)", n, t0, t0 + 15)
        rows.append(row)
        try:
            row, st["deriv"] = line(f, r"Net derivatives? gains \(losses\)", n, t0, t0 + 15)
            rows.append(row)
        except AssertionError:
            st["deriv"] = None                          # in the investment gains until the Q3 2010 release
        return st, rows

    def operating(f, n, t0):
        """The operating statement plus its adjustments line by line: the same GAAP lines, benefits with policyholder dividends."""
        adj = next(i for i in range(t0, t0 + 60) if f.lines[i].startswith("Adjustments from operating earnings to income"))
        st, rows = {}, []

        def get(lab, s, e):
            row, v = line(f, lab, n, s, e)
            rows.append(row)
            return v

        add2 = lambda x, y, sgn=1: [round(p + sgn * q, 1) for p, q in zip(x, y)]
        for k, lab in (("prem", GAAP["prem"]), ("fees", GAAP["fees"]), ("nii", GAAP["nii"]), ("other", GAAP["other"]),
                       ("ben", "Policyholder benefits and claims and policyholder dividends")):
            op, ad = get(lab, t0, adj), get(lab, adj, adj + 25)
            st[k] = add2(op, ad, -1 if k == "ben" else 1)      # the adjustments are printed as effects on income
        st["gains"], st["deriv"] = get(r"Net investment gains \(losses\)", adj, adj + 25), get(r"Net derivative gains \(losses\)", adj, adj + 25)
        st["tax"] = add2(get(GAAP["tax"], t0, adj), get(r"Provision for income tax \(expense\) benefit", adj, adj + 25), -1)
        st["cont"] = get(GAAP["cont"], adj, adj + 30)
        st["nci"], st["pref"] = get(r"Less: Net income \(loss\) attributable to noncontrolling interests?", adj, adj + 30), get("Less: Preferred stock dividends", adj, adj + 30)
        st["pre"] = add2(st["cont"], st["tax"])
        row, st["rev"] = line(f, "Total revenues", n, adj)
        rows.append(row)
        return st, rows

    def add(q, y, sid, next_print, note="", tq=None, table=None):
        f = F[sid]
        t0 = next(i for i, x in enumerate(f.lines) if x.startswith("Premiums |"))
        n = 2 if q == 1 else 4
        op_fmt = (y, q) >= (2012, 2)
        st, rows = (operating if op_fmt else statement)(f, n, t0)
        for i in range(n):
            assert abs(sum(st[k][i] for k in ("prem", "fees", "nii", "other", "gains")) + (st["deriv"][i] if st["deriv"] else 0) - st["rev"][i]) <= 1.5, (sid, i, "revenue components")
            assert abs(st["pre"][i] - st["tax"][i] - st["cont"][i]) <= 1.5, (sid, i, "pre-tax income less tax")
        if tq:                                         # the 10-Q's own statement, later than the print: compared, never cited
            g_ = open(glob.glob(os.path.join(a.filings, "tenq", tq, "10-Q__*.rows.txt"))[0], encoding="utf-8").read().split("\n")
            s = next(i for i, x in enumerate(g_) if re.match(r"Premiums \| [\d,$ ]+ \|", x))
            row = lambda lab: next(cells(x)[:2] for x in g_[s:s + 45] if re.match(lab + r" \|", x))
            for k in ("prem", "fees", "nii", "other", "rev", "pre", "tax"):
                assert all(abs(p - r) <= 1.5 for p, r in zip(st[k], row(GAAP[k]))), (sid, k, st[k][:2], row(GAAP[k]))
            both = [p + r for p, r in zip(row("Policyholder benefits and claims"), row("Policyholder dividends"))]
            assert all(abs(p - r) <= 1.5 for p, r in zip(st["ben"], both)), (sid, "benefits and policyholder dividends")
        BV = "Book value per diluted common share" if (y, q) == (2009, 4) else r"Book value per common share ?[-—]? ?\(actual common shares outstanding\)"
        BX = r"Book value per (?:diluted )?common share, excluding accumulated other comprehensive ?income \(loss\)(?: ?[-—]? ?\(actual common shares outstanding\))?"
        bv, bx = line(f, BV, 2), line(f, BX, 2)
        if op_fmt:
            r0 = next(i for i, x in enumerate(f.lines) if re.match(r"Operating earnings available to common shareholders \| [\d,]+ \| \d\.\d\d \|", x))
            o, e = line(f, "Operating earnings available to common shareholders", 4, r0), line(f, r"Net income \(loss\) available to MetLife, Inc.’s common shareholders", 4, r0)
            opq, epq = (o[0], [o[1][1], o[1][3]]), (e[0], [e[1][1], e[1][3]])
        else:
            tail = r"(?: ?[-—] ?diluted)?(?: \(\d\)(?:,\(\d\))*)?"
            opq, epq = line(f, r"Operating earnings available to common shareholders per common share" + tail, 2, t0), line(f, r"Net income \(loss\) available to MetLife, Inc.[’']?s common shareholders per common share" + tail, 2, t0)
        W = r"Weighted average common shares outstanding(?: ?[-—] ?diluted)?(?: \(\d\)(?:, ?\(\d\))*)?"
        shr = line(f, W, 2, t0)
        raw_ = {"revenue_m": st["rev"][0], "revenue_prior_m": st["rev"][1], "revenue_prev_q_m": prints[-1]["raw"]["revenue_m"], "premiums_m": st["prem"][0], "premiums_prior_m": st["prem"][1],
                "fees_m": st["fees"][0], "fees_prior_m": st["fees"][1], "other_m": st["other"][0], "other_prior_m": st["other"][1], "nii_m": st["nii"][0], "nii_prior_m": st["nii"][1],
                "benefits_m": st["ben"][0], "benefits_prior_m": st["ben"][1], "pretax_m": st["pre"][0], "pretax_prior_m": st["pre"][1], "bvps": bv[1][0], "bvps_prior": bv[1][1]}
        d = G.derived(raw_)
        pfo = raw_["premiums_m"] + raw_["fees_m"] + raw_["other_m"]
        gains = f"net investment gains (losses) of {M(st['gains'][0])} vs {M(st['gains'][1])}" + (f" and net derivative gains (losses) of {M(st['deriv'][0])} vs {M(st['deriv'][1])}" if st["deriv"] else "") + " in"
        share = "diluted share" if (y, q) == (2009, 4) else "share"
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": G.SRC[sid][4], "raw": raw_, **d,
             "bvps_now": raw_["bvps"], "eps_q": epq[1][0], "eps_q_prior": epq[1][1], "op_eps_q": opq[1][0], "op_eps_q_prior": opq[1][1], "diluted_shares_m": shr[1][0], "next_print": next_print,
             "sales_note": f"total revenues {M(raw_['revenue_m'])} vs {M(raw_['revenue_prior_m'])} a year earlier ({d['sales_pct']:+.1f}%; " + ("the release's reconciliation to GAAP" if op_fmt else "the release's statement of operations") + f"), {gains}",
             "pfo_note": f"premiums, fees and other revenues {M(pfo)} ({d['pfo_pct']:+.1f}%), premiums alone {M(raw_['premiums_m'])} ({d['prem_pct']:+.1f}%); net investment income {M(raw_['nii_m'])} ({d['nii_pct']:+.1f}%); "
                         f"policyholder benefits and claims {'and policyholder dividends ' if op_fmt else ''}{M(raw_['benefits_m'])}, {d['ben']:.1f}% of premiums and policy fees",
             "eps_note": f"quarter net income (loss) per diluted share {US(epq[1][0])} vs {US(epq[1][1])}; the company's operating figure {US(opq[1][0])} vs {US(opq[1][1])}; pre-tax income (loss) from continuing operations {M(raw_['pretax_m'])} vs {M(raw_['pretax_prior_m'])}",
             "shares_note": f"{shr[1][0]:,.1f}M average diluted shares in the quarter; book value per {share} {US(bv[1][0])} vs {US(bv[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} without accumulated other comprehensive income)",
             "rows": rows + [bv[0], bx[0], epq[0], opq[0], shr[0]]}
        note = "; ".join(x for x in (note, BENE if op_fmt else "") if x)
        if note:
            p["note"] = note
        if q == 4:                                      # the year: EPS from continuing operations over the release's own shares
            sy = line(f, W, 4, t0)[1][2]
            ann = lambda k: st[k][2]
            red = T[table]["prem_red"][y]
            e = round((ann("cont") - ann("nci") - ann("pref") - red) / sy + 1e-9, 2)
            lbl, tt = f"FY{y % 100:02d}", T[table]
            assert all(abs(ann(k) - tt[k][y]) <= 1.5 for k in ("rev", "pre", "cont", "nci", "pref")) and abs(e - tt["eps"][y]) <= 0.011, (y, "the release's year against the 10-K", e)
            words = (f"{lbl} from the Q4 release: income (loss) from continuing operations {M(ann('cont'))} less noncontrolling interests {M(ann('nci'))}, preferred dividends {M(ann('pref'))}"
                     + (f" and a preferred stock redemption premium of {M(red)}" if red else "") + f", over {sy:,.1f}M diluted shares, {US(e)}")
            note_m = f"{lbl} income (loss) from continuing operations before income tax {M(ann('pre'))} / total revenues {M(ann('rev'))} (Q4 release)"
            fa = {"fy": y, "fy_label": lbl, "eps_normalized": e, "revenue_usd_b": round(ann("rev") / 1000, 3), "diluted_shares_m": sy, "normalization_note": words,
                  "op_margin": round(ann("pre") / ann("rev") * 100, 2), "op_margin_note": note_m, "benefit_ratio": round(ann("ben") / (ann("prem") + ann("fees")) * 100, 1),
                  "sales_growth": r1(pct(st["rev"][3], st["rev"][2])), "pfo_growth": r1(pct(sum(st[k][3] for k in ("prem", "fees", "other")), sum(st[k][2] for k in ("prem", "fees", "other")))),
                  "book_value_ps": bv[1][0], "tax_rate": round(ann("tax") / ann("pre"), 4), "tax_note": f"{lbl} income tax {M(ann('tax'))} on pre-tax {M(ann('pre'))}",
                  "pretax_margin": round(ann("pre") / ann("rev") * 100, 2), "pretax_margin_note": note_m}
            if y in (2009, 2012):
                fa.update(eps_normalized=None, excluded_note=(loss if y == 2009 else dist)(e), normalization_note=words + ", left out of the history")
            p["fy_actual"] = fa
        prints.append(p)

    add(4, 2009, "ME32", "Q1 2010 earnings (end of April)", table="ME33")
    add(1, 2010, "ME35", "Q2 2010 earnings (end of July)")
    add(2, 2010, "ME36", "Q3 2010 earnings (end of October)")
    add(3, 2010, "ME38", "Q4 2010 earnings (early February)")
    add(4, 2010, "ME42", "Q1 2011 earnings (start of May)", note=f"{ALICO} (Alico) is in from November 1, 2010: " + Q("ME42", "results for the fourth quarter of 2010 reflect one month of Alico operations"), table="ME43")
    alico = f"the year-ago quarter is without {ALICO} (Alico), acquired on November 1, 2010"
    add(1, 2011, "ME45", "Q2 2011 earnings (end of July)", note=alico + ": " + Q("ME45", "reflecting a full quarter of Alico results"))
    add(2, 2011, "ME47", "Q3 2011 earnings (end of October)", note=alico)
    add(3, 2011, "ME50", "Q4 2011 earnings (mid-February)", note=alico)
    add(4, 2011, "ME54", "Q1 2012 earnings (end of April)", note=f"the year-ago quarter has one month of {ALICO} (Alico)", table="ME55")
    add(1, 2012, "ME59", "Q2 2012 earnings (start of August)", note="both columns are on " + acq)
    add(2, 2012, "ME62", "Q3 2012 earnings (end of October)", tq="0001193125-12-341187")
    add(3, 2012, "ME63", "Q4 2012 earnings (mid-February)", note="pre-tax income is after a $1,868M goodwill impairment", tq="0001193125-12-457730")
    F["ME63"].quote(next(x for x in F["ME63"].lines if x.startswith("Goodwill impairment | (1,868) |")))
    add(4, 2012, "ME69", "Q1 2013 earnings (start of May)", table="ME70")
    prints[-1]["extra_sources"] = ["ME63"]
    add(1, 2013, "ME71", "Q2 2013 earnings (end of July)", tq="0001193125-13-204734")
    add(2, 2013, "ME73", "Q3 2013 earnings (end of October)", tq="0001193125-13-324494")
    add(3, 2013, "ME74", "Q4 2013 earnings (mid-February)", note="the year-ago pre-tax income is after a $1,868M goodwill impairment", tq="0000737026-13-000010")
    assert [v["book_value_ps"] for v in vs] == [prints[10]["bvps_now"], prints[14]["bvps_now"], prints[18]["bvps_now"], prints[19]["raw"]["bvps_prior"] and 52.43, 52.43, prints[22]["bvps_now"]]
    line(F["ME57"], r"Book value per common share - \(actual common shares outstanding\)", 4)

    # ── guides: a range of net income per share in numbers gives the year's EPS; every other outlook is text ──
    op_only = ", a figure without net investment gains and losses: display only"
    G_ = lambda sid, fy, text, lo=None, hi=None: {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": lo, "eps_hi": hi, "text": text}
    guides = [
        G_("ME31", 2010, "the investor day release of 2009-12-07 guides 2010 on operating earnings only (" + Q("ME31", "or $4.00 to $4.40 per share") + ")" + op_only),
        G_("ME41", 2010, Q("ME41", "MetLife expects full year 2010 net income to be between $2.8 billion and $3.2 billion ($3.13 to $3.57 per share), which reflects net investment and net derivative gains and losses.") +
           " (net income available to common shareholders per diluted share, discontinued operations in, as published; the investor day release of 2010-12-06)", 3.13, 3.57),
        G_("ME41", 2011, "the investor day release of 2010-12-06 guides 2011 on operating earnings only (" + Q("ME41", "between $5.1 billion and $5.5 billion ($4.75 to $5.15 per share)") +
           ")" + op_only + "; " + Q("ME41", "We plan to grow premiums, fees & other revenues 30% next year") + " is a component of revenues, with a full year of the acquired company"),
        G_("ME52", 2011, "the outlook release of 2011-12-05 estimates 2011 on operating earnings only (" + Q("ME52", "MetLife estimates its full year 2011 operating earnings will grow 32% to between $5.2 billion and $5.3 billion ($4.83 to $4.93 per share)") + ")" + op_only),
        G_("ME52", 2012, "the outlook release of 2011-12-05 guides 2012 on operating earnings only (" + Q("ME52", "($4.80 to $5.20 per share), up 7% over 2011 adjusted results") + ")" + op_only),
        G_("ME66", 2012, "the outlook release of 2012-12-13 estimates 2012 on operating earnings only (" + Q("ME66", "of between $5.5 billion and $5.6 billion ($5.15 per share and $5.25 per share)") + ")" + op_only),
        G_("ME66", 2013, "the outlook release of 2012-12-13 guides 2013 on operating earnings only (" + Q("ME66", "MetLife expects 2013 operating earnings to be between $5.5 billion and $5.9 billion ($4.95 to $5.35 per share).") + ")" + op_only),
    ]
    F["ME41"].quote("net income (loss) available to MetLife, Inc.’s common shareholders per diluted common share")

    D = lambda sid, x, text: {"published": pub(sid), "annual": x, "source": sid, "note": text}
    dividends = [
        D("ME39", 0.74, "$0.74 a year, paid once a year (" + Q("ME39", "today declared an annual dividend for 2010 of $0.74 per common share") + ")"),
        D("ME51", 0.74, "$0.74 a year, paid once a year (" + Q("ME51", "approved an annual dividend for 2011 of $0.74 per common share") + ")"),
        D("ME65", 0.74, "$0.74 a year, paid once a year (" + Q("ME65", "approved an annual dividend for 2012 of $0.74 per common share") + ")"),
        D("ME70", 0.74, "$0.74 a year, four times the quarterly $0.185 (" + Q("ME70", "approved a first quarter 2013 dividend of $0.185 per common share") + ")"),
        D("ME72", 1.10, "$1.10 a year, four times the quarterly $0.275 (" + Q("ME72", "approved a second quarter 2013 dividend of $0.275 per common share") + ")"),
        D("ME75", 1.10, "$1.10 a year, four times the quarterly $0.275 (" + Q("ME75", "declared a fourth quarter 2013 common stock dividend of $0.275 per share") + ")"),
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    capital = [
        C("ME34", "an acquisition agreed, of " + ALICO + ": {0}; {1}", "for approximately $15.5 billion", "The consideration will consist of $6.8 billion in cash and approximately $8.7 billion in MetLife equity securities, subject to closing adjustments."),
        C("ME37", "common stock sold in August 2010 to help pay for " + ALICO + ": {0}", "the sale of 75,000,000 shares of MetLife’s common stock"),
        C("ME40", ALICO + " acquired on November 1, 2010: {0}", "The securities portion of the purchase price consisted of 78.2 million shares of MetLife common stock, 6.9 million shares of contingent convertible preferred stock and 40 million equity units."),
        C("ME44", "the convertible preferred stock issued for " + ALICO + " is to be repurchased with the proceeds of a common stock offering: {0}", "MetLife agreed to repurchase from ALICO Holdings the number of shares of MetLife’s Series B Contingent Convertible Junior Participating Non-Cumulative Perpetual Preferred Stock"),
        C("ME46", "the bank is to be given up: {0}", "the company has decided that a bank holding company structure is no longer appropriate."),
        C("ME48", "charges expected in the third quarter of 2011, among them {0}", "a $115 million to $135 million, after tax, charge to adjust reserves"),
        C("ME49", "more of the bank is for sale: {0}", "the company will now also explore a sale of the Bank’s forward mortgage business."),
        C("ME53", "the bank's deposits are to be sold: {0}", "GE Capital will acquire approximately $7.5 billion in MetLife Bank deposits"),
        C("ME56", "the Federal Reserve objected to the capital plan: {0}", "we requested approval for $2 billion in stock repurchases and an increase of MetLife’s annual common stock dividend from $0.74 per share to $1.10 per share."),
        C("ME58", "preliminary figures for the first quarter of 2012 were released early by mistake; the company cautions {0} and gives the final results on April 26", "not to place undue reliance on them"),
        C("ME60", "more of the bank is given up: {0}", "it is exiting the reverse mortgage business."),
        C("ME64", "the bank's mortgage servicing is to be sold: {0}", "an agreement to sell MetLife Bank, N.A.’s approximately $70 billion mortgage servicing portfolio"),
        C("ME65", "equity units of 2010 settled in October 2012: {0}", "MetLife, Inc. delivered 28,231,956 shares of its newly issued common stock to settle the stock purchase contracts."),
        C("ME67", "the bank's deposits are sold: {0}", "MetLife has begun to take the necessary administrative steps to deregister as a bank holding company."),
        C("ME68", "an acquisition agreed: {0}", "it has entered into a definitive agreement with BBVA to acquire AFP Provida S.A. (“Provida”), the largest private pension fund administrator in Chile."),
        C("ME70", "MetLife is no longer a bank holding company: {0}", "MetLife, Inc. has de-registered as a bank holding company."),
        C("ME75", "equity units of 2010 settled in September 2013: {0}", "MetLife, Inc. issued 22,679,955 new shares of its common stock for $1.0 billion."),
    ]
    facts["history_vintages"] += vs
    facts["prints"] = prints
    for key, new in (("guides", guides), ("dividends", dividends), ("capital", capital)):
        facts[key] = facts[key] + new
        assert facts[key][:len(base[key])] == base[key] and [x["published"] for x in facts[key][len(base[key]):]] == sorted(x["published"] for x in new)
    assert facts["prints"][:len(base["prints"])] == base["prints"] and facts["history_vintages"][:4] == base["history_vintages"]
    assert facts["rule_t"] == base["rule_t"] and all(facts["sources"][k] == s for k, s in base["sources"].items())
    facts["_doc"] = facts["_doc"].replace("gen_met.py from", "gen_met.py and gen_met_2010.py from")
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_met.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(facts['history_vintages'])} vintages, {len(prints)} prints, {len(facts['guides'])} guides, {len(facts['dividends'])} dividends, {len(facts['sources'])} sources; {sum(map(len, G.CHECK.values()))} strings to verify")
    for v in vs:
        print(v["published"], v["fy_label"], v["eps_normalized"], "out", list(v["eps_excluded"]), "rev", v["revenue_usd_b"][max(v["revenue_usd_b"])], "tax", v["tax_rate"], "mgn", v["prev_fy_op_margin"])
    for p in prints[10:]:
        print(p["published"], p["quarter"], p["sales_pct"], "pfo", p["pfo_pct"], "ben", p["ben"], p["ben_bp"], "nii", p["nii_pct"], "bv", p["bvps_pct"], "mgn", p["pretax_margin"], p["pretax_margin_bp"], "eps", p["eps_q"], p["op_eps_q"], "sh", p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized", ""))


if __name__ == "__main__":
    main()
