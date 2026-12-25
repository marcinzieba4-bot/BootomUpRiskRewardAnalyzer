#!/usr/bin/env python3
"""
Extend retro/facts/PRU.json to 2010-2013 from Prudential Financial, Inc.'s own SEC filings (CIK 1137774).

    python3 -I retro/generators/pru/gen_pru_2010.py --filings <dir> [--out retro/facts/PRU.json]

It first runs gen_pru.py (2008-2009), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads: those of
gen_pru.py's docstring, then

    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K
    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_pru.json (both ranges). No filing accepted after 2013-12-31 is opened.

What the range adds to the rules of gen_pru.py (retro/README.md, "PRU 2010-2013"; decided before any model of the range was built or scored):
  - a vintage holds the ten fiscal years to its latest, never before 2002, each year from the latest filing that reports it;
  - FY2009 stays at GAAP in the 10-Ks of FY2009 to FY2011: its two listed one-off benefits (the joint venture gain and a tax benefit, $1,661M) are
    less than the year's income without them. The supplement of 2012-04-26 restates that income for the accounting of acquisition costs, and
    then they are more: the year leaves the history from that filing on (the mirror test of one-off benefits, applied to each vintage);
  - that supplement is a vintage of its own; its four quarters of 2010 and 2011 add up to the two years' EPS (the MET 2010-2013 encoding);
  - FY2012 stays at GAAP: the $639M long-term care charge comes from the company's annual review of assumptions, which recurs, and so do the
    currency and derivative marks; the year's one-offs are far below its income;
  - a fourth quarter is still the 10-K's year less the third quarter 10-Q's nine months; where the 10-K has moved a business to discontinued
    operations since, its quarterly table differs a little (Q4 2009, $11M and $12M), which the print says.
"""
import argparse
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
import gen_pru as G  # noqa: E402
from gen_pru import M, US, combining, derived, norm, pct, r1  # noqa: E402

BASE_SHA = "9e92dfc26ec5a3eaf99b7489414392aaea5087e3638e157e8202be2ddc522809"      # the 2008-2009 sheet
CLOSED = {"2010-09-06", "2010-11-25", "2011-02-21", "2011-07-04", "2012-01-16", "2012-02-20", "2012-10-29", "2012-10-30", "2013-02-18"}
REL, TENQ, STMT, EPSB = G.REL, G.TENQ, G.STMT, G.EPSB
XB = "Prudential Financial 8-K of {} ({})"
# id: (accession, folder, main-document glob, title, what it supports); the dates come from the acceptance times in <dir>/allrows.json
NEW = {
    "PR40": ("0001193125-10-027194", "eightk", "EX-99.0__*", REL.format("Q4 2009"), EPSB.format("Q4 2009")),
    "PR41": ("0001193125-10-043048", "tenk", "10-K__*", "Prudential Financial FY2009 10-K", "2005-2009 EPS, 2008-2009 revenue, the 2007-2009 diluted share counts, the business, the 2009 dividend; the Q4 2009 print"),
    "PR42": ("0001193125-10-070152", "eightk", "8-K__*", XB.format("2010-03-29", "Items 2.06 and 8.01"), "the first quarter 2010 tax charge of the health care act"),
    "PR43": ("0001193125-10-108979", "eightk", "EX-99.0__*", REL.format("Q1 2010"), EPSB.format("Q1 2010")),
    "PR44": ("0001193125-10-113040", "tenq", "10-Q__*", TENQ.format("Q1 2010"), STMT.format("Q1 2010")),
    "PR45": ("0001193125-10-177221", "eightk", "EX-99.0__*", REL.format("Q2 2010"), EPSB.format("Q2 2010")),
    "PR46": ("0001193125-10-181360", "tenq", "10-Q__*", TENQ.format("Q2 2010"), STMT.format("Q2 2010")),
    "PR47": ("0001193125-10-220169", "eightk", "8-K__*", XB.format("2010-09-30", "Item 7.01"), "the acquisition of AIG Star and AIG Edison agreed"),
    "PR48": ("0001193125-10-246136", "eightk", "EX-99.0__*", REL.format("Q3 2010"), EPSB.format("Q3 2010")),
    "PR49": ("0001193125-10-247097", "eightk", "EX-99.1__*", "Prudential Financial slides of 2010-11-04 (8-K, exhibit 99.1)", "the 2011 outlook (display only)"),
    "PR50": ("0001193125-10-250347", "tenq", "10-Q__*", TENQ.format("Q3 2010"), STMT.format("Q3 2010")),
    "PR51": ("0001193125-10-255261", "eightk", "8-K__*", XB.format("2010-11-10", "Item 7.01"), "the 2010 annual dividend"),
    "PR52": ("0001193125-10-257796", "eightk", "8-K__*", XB.format("2010-11-12", "Item 8.01"), "the common stock offering priced"),
    "PR53": ("0001193125-10-263063", "eightk", "8-K__*", XB.format("2010-11-17", "Item 8.01"), "the common stock offering completed"),
    "PR54": ("0001193125-11-019590", "eightk", "8-K__*", XB.format("2011-02-01", "Item 8.01"), "the acquisition of Star and Edison completed"),
    "PR55": ("0001193125-11-028989", "eightk", "EX-99.0__*", REL.format("Q4 2010"), EPSB.format("Q4 2010")),
    "PR56": ("0001193125-11-047467", "tenk", "10-K__*", "Prudential Financial FY2010 10-K", "2006-2010 EPS, 2009-2010 revenue, the 2008-2010 diluted share counts, the business; the Q4 2010 print"),
    "PR57": ("0001193125-11-090796", "eightk", "8-K__*", XB.format("2011-04-07", "Item 8.01"), "the global commodities business to be sold"),
    "PR58": ("0001193125-11-126129", "eightk", "EX-99.0__*", REL.format("Q1 2011"), EPSB.format("Q1 2011")),
    "PR59": ("0001193125-11-130767", "tenq", "10-Q__*", TENQ.format("Q1 2011"), STMT.format("Q1 2011")),
    "PR60": ("0001193125-11-160384", "eightk", "8-K__*", XB.format("2011-06-07", "Item 8.01"), "the share repurchase programme of June 2011"),
    "PR61": ("0001193125-11-208192", "eightk", "EX-99.0__*", REL.format("Q2 2011"), EPSB.format("Q2 2011")),
    "PR62": ("0001193125-11-212600", "tenq", "10-Q__*", TENQ.format("Q2 2011"), STMT.format("Q2 2011")),
    "PR63": ("0001193125-11-292833", "eightk", "EX-99.0__*", REL.format("Q3 2011"), EPSB.format("Q3 2011")),
    "PR64": ("0001193125-11-292833", "eightk", "8-K__*", XB.format("2011-11-02", "Item 8.01"), "the new accounting for acquisition costs expected"),
    "PR65": ("0001193125-11-294082", "eightk", "EX-99.1__*", "Prudential Financial slides of 2011-11-03 (8-K, exhibit 99.1)", "the 2012 outlook (display only)"),
    "PR66": ("0001193125-11-297410", "tenq", "10-Q__*", TENQ.format("Q3 2011"), STMT.format("Q3 2011")),
    "PR67": ("0001193125-11-302200", "eightk", "8-K__*", XB.format("2011-11-08", "Item 7.01"), "the 2011 annual dividend"),
    "PR68": ("0001193125-11-332169", "eightk", "8-K__*", XB.format("2011-12-06", "Item 8.01"), "the real estate brokerage and relocation business sold"),
    "PR69": ("0001193125-12-046709", "eightk", "EX-99.0__*", REL.format("Q4 2011"), EPSB.format("Q4 2011")),
    "PR70": ("0001193125-12-078116", "tenk", "10-K__*", "Prudential Financial FY2011 10-K", "2007-2011 EPS, 2010-2011 revenue, the 2009-2011 diluted share counts, the business; the Q4 2011 print"),
    "PR71": ("0001193125-12-186207", "eightk", "EX-99.1__*", "Prudential Financial 8-K of 2012-04-26 (exhibit 99.1: restated financial information)", "2008-2011 EPS and the end-2011 book value on the new accounting for acquisition costs"),
    "PR72": ("0001193125-12-204704", "eightk", "EX-99.0__*", REL.format("Q1 2012"), EPSB.format("Q1 2012")),
    "PR73": ("0001193125-12-211938", "tenq", "10-Q__*", TENQ.format("Q1 2012"), STMT.format("Q1 2012")),
    "PR74": ("0001193125-12-268298", "eightk", "8-K__*", XB.format("2012-06-12", "Item 8.01"), "the share repurchase programme of June 2012"),
    "PR75": ("0001193125-12-328811", "eightk", "EX-99.0__*", REL.format("Q2 2012"), EPSB.format("Q2 2012")),
    "PR76": ("0001193125-12-334825", "tenq", "10-Q__*", TENQ.format("Q2 2012"), STMT.format("Q2 2012") + "; the General Motors pension transfer agreed"),
    "PR77": ("0001193125-12-406699", "eightk", "8-K__*", XB.format("2012-09-27", "Item 8.01"), "The Hartford's individual life business to be acquired"),
    "PR78": ("0001193125-12-457490", "eightk", "EX-99.1__*", REL.format("Q3 2012"), EPSB.format("Q3 2012")),
    "PR79": ("0001193125-12-457490", "eightk", "8-K__*", XB.format("2012-11-07", "Item 7.01"), "the 2012 annual dividend"),
    "PR80": ("0001193125-12-459021", "eightk", "EX-99.1__*", "Prudential Financial slides of 2012-11-08 (8-K, exhibit 99.1)", "the 2013 outlook (display only)"),
    "PR81": ("0001193125-12-460503", "tenq", "10-Q__*", TENQ.format("Q3 2012"), STMT.format("Q3 2012") + "; the General Motors pension transfer closed, the Verizon one agreed"),
    "PR82": ("0001193125-13-001014", "eightk", "8-K__*", XB.format("2013-01-02", "Item 8.01"), "The Hartford's individual life business acquired"),
    "PR83": ("0001193125-13-041151", "eightk", "EX-99.1__*", REL.format("Q4 2012"), EPSB.format("Q4 2012")),
    "PR84": ("0001193125-13-071582", "tenk", "10-K__*", "Prudential Financial FY2012 10-K", "2008-2012 EPS, 2011-2012 revenue, the 2010-2012 diluted share counts, the business, the quarterly dividend; the Q4 2012 print"),
    "PR85": ("0001193125-13-192436", "eightk", "EX-99.1__*", REL.format("Q1 2013"), EPSB.format("Q1 2013")),
    "PR86": ("0001193125-13-199098", "tenq", "10-Q__*", TENQ.format("Q1 2013"), STMT.format("Q1 2013")),
    "PR87": ("0001193125-13-245706", "eightk", "8-K__*", XB.format("2013-06-03", "Item 8.01"), "the proposed designation by the Financial Stability Oversight Council"),
    "PR88": ("0001193125-13-254792", "eightk", "8-K__*", XB.format("2013-06-11", "Item 8.01"), "the share repurchase programme of June 2013"),
    "PR89": ("0001193125-13-324256", "eightk", "EX-99.1__*", REL.format("Q2 2013"), EPSB.format("Q2 2013")),
    "PR90": ("0001193125-13-326827", "tenq", "10-Q__*", TENQ.format("Q2 2013"), STMT.format("Q2 2013")),
    "PR91": ("0001193125-13-371726", "eightk", "8-K__*", XB.format("2013-09-19", "Item 8.01"), "the final designation by the Financial Stability Oversight Council"),
    "PR92": ("0001193125-13-430201", "eightk", "EX-99.1__*", REL.format("Q3 2013"), EPSB.format("Q3 2013")),
    "PR93": ("0001193125-13-431965", "eightk", "8-K__*", XB.format("2013-11-07", "Item 7.01"), "the 2014 outlook (display only)"),
    "PR94": ("0001193125-13-432887", "tenq", "10-Q__*", TENQ.format("Q3 2013"), STMT.format("Q3 2013")),
}
SESSION = {"PR93"}        # accepted while the market was open: public before that day's close


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "PRU.json"))
    a = ap.parse_args()

    # ── the 2008-2009 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_pru.py", "--filings", a.filings, "--out", tmp]
    G.main()
    sys.argv = argv
    raw0 = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw0).hexdigest() == BASE_SHA, "the 2008-2009 facts must stay as built"
    facts, base = json.loads(raw0), json.loads(raw0)

    # ── dates from the acceptance times ──
    acc_t = {x[3]: x[1] for x in json.load(open(os.path.join(a.filings, "allrows.json")))}

    def dated(sid, acc):
        t = datetime.fromisoformat(acc_t[acc].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        stamp, day, hour = t.strftime("%Y-%m-%d %H:%M"), t.date(), t.hour + t.minute / 60
        assert day.weekday() < 5 and (9.5 <= hour < 16) == (sid in SESSION), (sid, stamp, "filed during market hours or on a weekend: decide its date")
        if hour < 9.5:
            return day.isoformat(), G.BEFORE.format(stamp)
        if sid in SESSION:
            return day.isoformat(), G.DURING.format(stamp)
        while True:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in CLOSED:
                return day.isoformat(), G.AFTER.format(stamp)

    for sid, (acc, sub, pat, title, sup) in NEW.items():
        G.SRC[sid] = (acc, sub, pat, *dated(sid, acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("PR26", "PR36", "PR37", *NEW)}
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in G.SRC] == sorted(pub(s) for s in G.SRC), "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"
    day = lambda sid: G.SRC[sid][4].split()[1]          # the day the filing was accepted
    TENK = {"PR41": 2009, "PR56": 2010, "PR70": 2011, "PR84": 2012}

    # ── the annual combining statements and the five-year EPS ──
    Y = {sid: {**combining(F[sid], f"Years Ended December 31, {y} and {y - 1}", (y, y - 1)), "fy": y} for sid, y in TENK.items()}
    EPS, SH = {}, {}
    for sid, y in TENK.items():
        f = F[sid]
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Income Statement Data"))
        assert any(x.startswith(" | ".join(str(y - k) for k in range(5))) for x in f.lines[i - 4:i]), (sid, "years of the table")
        if sid == "PR84":
            j = next(k for k in range(i, i + 60) if f.lines[k].startswith("Diluted earnings per share—Common Stock"))
            row, v = f.row(r"Income \(loss\) from continuing operations attributable to", 5, j, j + 3)
        elif sid == "PR70":
            row, v = f.row(r"Diluted income \(loss\) from continuing operations attributable to Prudential Financial, Inc\. per share—Common Stock", 5, i, i + 60)
        else:                                           # the label runs over two rows
            j = next(k for k in range(i, i + 60) if f.lines[k].startswith("Diluted income (loss) from continuing operations attributable to"))
            row, v = f.row(r"Prudential Financial, Inc\. per share—Common Stock", 5, j, j + 2)
        EPS[sid] = {"v": dict(zip(range(y, y - 5, -1), v)), "row": row}
        i = next(k for k, x in enumerate(f.lines) if re.match(r"Diluted earnings per share ?(\(1\))?$", x.strip()))
        row, v = f.row(r"Income (\(loss\) )?from continuing operations attributable to the Financial Services Businesses available", 9, i, i + 4)
        assert [v[2], v[5], v[8]] == [EPS[sid]["v"][y - k] for k in range(3)], (sid, "the note's EPS against the selected data")
        for k in range(3):
            SH[(sid, y - k)] = (v[1 + 3 * k], row)

    # ── 2008-2011 on the new accounting for acquisition costs: years 2009 and 2008, then the quarters of 2010 and 2011 ──
    f = F["PR71"]
    assert any(x == "2009 | 2008 | 1Q | 2Q | 3Q | 4Q | 1Q | 2Q | 3Q | 4Q" for x in f.lines)

    def supp(label):
        ln = next(x for x in f.lines if re.search(r"\| " + label + r" \|", x))
        v = [x for x in (G.num(c) for c in ln.split("|")) if x is not None]
        assert len(v) == 10, ln
        return f.quote(ln), v
    rE, vE = supp(r"Income \(loss\) from continuing operations \(after-tax\) of Financial Services Businesses attributable to Prudential Financial, Inc\.")
    assert vE[:2] == [7.19, -3.20]
    rI, vI = supp(r"Income \(loss\) from continuing operations attributable to Prudential Financial, Inc\.")
    rP, vP = supp(r"Income \(loss\) from continuing operations before income taxes and equity in earnings of operating joint ventures")
    k = next(i for i, x in enumerate(f.lines) if x.startswith("Book value per share of Common Stock"))
    rB = f.quote(f.lines[k + 1])
    assert "Including accumulated other comprehensive income" in rB
    bv11 = [x for x in (G.num(c) for c in rB.split("|")) if x is not None][-1]
    EPS["PR71"] = {"v": {2011: round(sum(vE[6:10]), 2), 2010: round(sum(vE[2:6]), 2), 2009: vE[0], 2008: vE[1]}, "row": rE}
    pre11 = sum(vP[6:10])

    # ── FY2009: the mirror test of one-off benefits, on each filing's own income ──
    gain, tax = 1389, 272
    for sid in TENK:
        F[sid].quote("The total of these items is an after-tax gain of $1.389 billion, or $2.95 per share of Common Stock.")
        F[sid].quote("includes a benefit of $272 million from a reduction to the liability for unrecognized tax benefits and related interest")
    inc = {}
    for sid, col in (("PR41", 0), ("PR56", 3)):         # income from continuing operations less noncontrolling interests, Financial Services Businesses
        g = F[sid]
        i = max(k for k, x in enumerate(g.lines) if x.startswith("Supplemental Combining Statements of Operations"))
        c, n = g.row(r"INCOME \(LOSS\) FROM CONTINUING OPERATIONS(?! BEFORE)", 6, i, i + 50), g.row(r"Less: Income \(loss\) attributable to noncontrolling interests", 6, i, i + 50)
        inc[sid] = c[1][col] - n[1][col]
    inc["PR71"] = vI[0]
    assert inc == {"PR41": 3392.0, "PR56": 3450.0, "PR71": 3211.0}, inc
    without = {s: x - gain - tax for s, x in inc.items()}
    assert without["PR41"] > gain + tax and without["PR56"] > gain + tax > without["PR71"]
    items = f"the brokerage joint venture sale (${gain:,}M after tax, its costs deducted) and a tax liability released (${tax}M)"
    kept09 = {s: f"FY2009 holds two one-off benefits, {items}: together {M(gain + tax)}, less than the {M(without[s])} the year earned without them, and no filing gives a year's EPS without only them, so it stays at GAAP"
              for s in ("PR41", "PR56")}
    kept09["PR70"] = f"FY2009 stays at GAAP although it holds two one-off benefits, {items}: they are less than what the year earned without them"
    ex09 = (f"distorted by one-off benefits: {items} are {M(gain + tax)}, more than the {M(without['PR71'])} the year earned without them once restated for the accounting of acquisition costs "
            f"(8-K of 2012-04-26); $7.19 as restated there")
    ex09b = f"{ex09}, ${EPS['PR84']['v'][2009]:.2f} in the FY2012 10-K"

    # ── the vintages ──
    FILED = {"PR7": "8-K of 2007-10-04", "PR14": "FY2007 10-K", "PR26": "FY2008 10-K", "PR41": "FY2009 10-K", "PR56": "FY2010 10-K", "PR70": "FY2011 10-K",
             "PR71": "8-K of 2012-04-26", "PR84": "FY2012 10-K"}
    v0 = base["history_vintages"][-1]
    order = ["PR41", "PR56", "PR70", "PR71", "PR84"]

    def spans(src):
        """'2005-2009 from the FY2009 10-K, 2004 from ...', newest first."""
        out = []
        for y in sorted(src, reverse=True):
            if out and out[-1][0] == src[y]:
                out[-1][1] = y
            else:
                out.append([src[y], y, y])
        return ", ".join((f"{lo}" if lo == hi else f"{lo}-{hi}") + f" from the {FILED[s]}" for s, lo, hi in out)

    BL = v0["business_line"]
    lead = "Prudential Financial, Inc., a financial services leader with approximately ${} of assets under management as of December 31, {}, has operations in the United States, Asia, Europe and Latin America."
    comp = "In each of our businesses we face intense competition"
    AUM = {"PR41": "667 billion", "PR56": "784 billion", "PR70": "901 billion", "PR84": "1.060 trillion"}
    # the word appears in the 10-Ks only for a bank capital buffer, for industry sectors of the bond portfolio
    CYC = re.compile(r"(counter-|non-|consumer |Consumer Non-)cyclical|cyclical sectors", re.I)
    why = {}
    for sid, y in TENK.items():
        q = F[sid].quote(lead.format(AUM[sid], y))
        F[sid].quote(comp)
        left = [m.start() for m in re.finditer("cyclical", F[sid].flat, re.I) if not CYC.search(F[sid].flat[max(0, m.start() - 12):m.end() + 9])]
        assert not left, (sid, "the filing calls something cyclical: read it", [F[sid].flat[k - 80:k + 40] for k in left])
        why[sid] = f"'{q}' ({FILED[sid]}); '{comp}' (Item 1); the filing calls neither the company nor its business cyclical, so DURABLE (label only)"
        assert not re.search(r"\bcloud", F[sid].flat, re.I)
    why["PR71"] = why["PR70"]
    head = v0["normalization"].split("; 2004-2008 from")[0]
    assert head != v0["normalization"]

    def vintage(sid, y, extra):
        years, seen = range(max(2002, y - 9), y + 1), order[:order.index(sid) + 1]
        es = {yy: next((s for s in reversed(seen) if yy in EPS[s]["v"]), None) or v0["eps_sources"][str(yy)] for yy in years}
        eps = {yy: EPS[s]["v"][yy] if s in EPS else v0["eps_normalized"][str(yy)] for yy, s in es.items()}
        ks = [s for s in seen if s in Y]
        rs = {yy: next((s for s in reversed(ks) if yy in (Y[s]["fy"], Y[s]["fy"] - 1)), None) or v0["revenue_sources"][str(yy)] for yy in years}
        rev = {yy: round(Y[s]["v"]["rev"][Y[s]["fy"] - yy] / 1000, 3) if s in Y else v0["revenue_usd_b"][str(yy)] for yy, s in rs.items()}
        hs = {yy: next((s for s in reversed(ks) if (s, yy) in SH), None) or v0["shares_sources"][str(yy)] for yy in years}
        out = {}
        if 2008 in eps:
            assert eps[2008] < 0
            out["2008"] = f"a loss, $({-eps[2008]:.2f}) a share from continuing operations ({FILED[es[2008]]})"
        if sid in ("PR71", "PR84"):
            out["2009"] = ex09 if sid == "PR71" else ex09b
        k_ = ks[-1]
        t, lbl, doc = Y[k_]["v"], f"FY{y % 100:02d}", FILED[k_]
        pf = [t["prem"][k] + t["fees"][k] for k in (0, 1)]
        pre = pre11 if sid == "PR71" else t["pre"][0]
        note = f"{lbl} income (loss) from continuing operations before income taxes and equity in earnings of operating joint ventures {M(pre)} / total revenues {M(t['rev'][0])}, Financial Services Businesses ({'the income as restated, 8-K of 2012-04-26; the revenues, ' if sid == 'PR71' else ''}{doc})"
        margin = round(pre / t["rev"][0] * 100, 2)
        v = {"published": pub(sid), "sources": [sid] if sid != "PR71" else ["PR71", "PR70"], "company": "Prudential Financial, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": {str(yy): x for yy, x in eps.items() if str(yy) not in out}, "eps_sources": {str(yy): s for yy, s in es.items()},
             "eps_excluded": out, "eps_first_excluded": v0["eps_first_excluded"] if years[0] == 2002 else {},
             "revenue_usd_b": {str(yy): x for yy, x in rev.items()}, "revenue_sources": {str(yy): s for yy, s in rs.items()},
             "diluted_shares_m": {str(yy): SH[(s, yy)][0] if (s, yy) in SH else v0["diluted_shares_m"][str(yy)] for yy, s in hs.items()}, "shares_sources": {str(yy): s for yy, s in hs.items()},
             "shares_rows": {str(yy): SH[(s, yy)][1] if (s, yy) in SH else v0["shares_rows"][str(yy)] for yy, s in hs.items()}, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": margin, "prev_fy_op_margin_note": note, "prev_fy_pretax_margin": margin, "prev_fy_pretax_margin_note": note,
             "prev_fy_benefit_ratio": round(t["ben"][0] / pf[0] * 100, 1), "prev_fy_sales_growth": r1(pct(t["rev"][1], t["rev"][0])), "prev_fy_pf_growth": r1(pct(pf[1], pf[0])),
             "tax_rate": round(t["tax"][0] / t["pre"][0], 4), "tax_note": f"{lbl} income tax {M(t['tax'][0])} on pre-tax {M(t['pre'][0])} ({doc})",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31",
             "rows": ([rE, rI, rP, rB] if sid == "PR71" else [EPS[sid]["row"]] + Y[sid]["rows"])}
        assert max(years) == y and str(y) not in out
        v["groups"] = [[n, round(t[k][0] / 1000, 3), r1(pct(t[k][1], t[k][0])) if min(t[k]) > 0 else None] for k, n in
                       (("prem", "Premiums"), ("fees", "Policy charges and fees"), ("nii", "Net investment income"), ("other", "Asset mgmt fees and other"), ("gains", "Realized investment gains"))]
        assert abs(sum(g[1] for g in v["groups"]) - t["rev"][0] / 1000) < 0.003
        v.update(groups_basis=f"{lbl} total revenues by line ({lbl} growth)", business_line=BL, kind="DURABLE", why=why[sid], normalization=f"{head}; {spans(es)}{extra['norm']}", book_value_ps=extra["bv"])
        if "cloud" in extra:
            v["cloud_note"] = extra["cloud"]
        return v

    # ── the prints: the statement from the 10-Q or 10-K, per-share figures from the results release before it ──
    prints, releases = facts["prints"], facts["releases"]
    KEYS = ("prem", "fees", "nii", "gains", "other", "rev", "ben", "pre")
    WORDS = {1: "Three Months Ended March 31, {} and {}", 2: "Three Months Ended June 30, {} and {}", 3: "Three Months Ended September 30, {} and {}", 9: "Nine Months Ended September 30, {} and {}"}
    NINE = {2009: combining(F["PR36"], WORDS[9].format(2009, 2008), (2009, 2008))}
    PFI = " attributable to Prudential Financial, Inc"

    def add(q, y, rel, doc, next_print, note=""):
        g, what = F[doc], "10-K" if q == 4 else "10-Q"
        if q < 4:
            c = combining(g, WORDS[q].format(y, y - 1), (y, y - 1))
            v, rows, how = c["v"], c["rows"], "the 10-Q's combining statement"
            if q == 3:
                NINE[y] = combining(g, WORDS[9].format(y, y - 1), (y, y - 1))
        else:                                              # the year less the nine months, both columns; the consolidated quarter is the check
            n, t = NINE[y], Y[doc]
            v = {k: [t["v"][k][i] - n["v"][k][i] for i in (0, 1)] for k in KEYS}
            rows, how = t["rows"] + n["rows"], "the 10-K's year less the third quarter 10-Q's nine months"
            i = next(k for k, x in enumerate(g.lines) if x.startswith("March 31 | June 30 | September 30 | December 31") or x.startswith("First Quarter | Second"))
            gaps = []
            for col, yy in ((0, y), (1, y - 1)):
                j = next(k for k in range(i, i + 45) if g.lines[k].strip() == str(yy))
                qr = g.row("Total revenues", 4, j)
                gaps.append(t["cons"][col] - n["cons"][col] - qr[1][3])
                rows.append(qr[0])
            assert max(map(abs, gaps)) <= (12 if y == 2009 else 1), (y, gaps, "the fourth quarter against the 10-K's quarterly table")
            if y == 2009:
                assert gaps == [11, -12], gaps
                note = (note + "; " if note else "") + "the 10-K's quarterly table gives consolidated revenues $11M below this subtraction for the quarter and $12M above it for the year before, because a business has moved to discontinued operations"
        f = F[rel]
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Earnings per share of Common Stock (diluted)"))
        n_ = 4 if q in (2, 3, 4) else 2
        eps = f.row(r"Income (\(loss\) )?from continuing operations \(after-tax\) of Financial Services Businesses" + PFI, n_, i)
        ni = f.row(r"Net income (\(loss\) )?of Financial Services Businesses" + PFI, 2, i)
        op = f.row(r"Financial Services Businesses after-tax adjusted operating income", 2, i)
        sh = f.row(r"Weighted average number of outstanding Common shares \(diluted", 2, i)
        k = next(k for k in range(i, len(f.lines)) if f.lines[k].startswith("Total attributed equity"))
        eq, bv1 = f.row("Total attributed equity", 2, k), f.row(r"Per share of Common Stock ?[-—] ?diluted", 2, k)
        ex = next(k for k in range(i, len(f.lines)) if f.lines[k].startswith("Attributed equity excluding"))
        whole = "excluding accumulated other comprehensive income |" in f.lines[ex]
        assert whole == ((y, q) >= (2012, 1)), (y, q, "which part of other comprehensive income the second book value leaves out")
        bx = f.row(r"Per share of Common Stock ?[-—] ?diluted", 2, ex)
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": prints[-1]["raw"]["revenue_m"],
               "premiums_m": v["prem"][0], "premiums_prior_m": v["prem"][1], "fees_m": v["fees"][0], "fees_prior_m": v["fees"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1],
               "other_m": v["other"][0], "other_prior_m": v["other"][1], "benefits_m": v["ben"][0], "benefits_prior_m": v["ben"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "bvps": bv1[1][0], "bvps_prior": bv1[1][1]}
        d = derived(raw)
        if q == 4:
            assert eps[1][2] == EPS[doc]["v"][y], (y, "the release's EPS for the year against the 10-K")
        sg = lambda x: "n/r" if x is None else f"{x:+.1f}%"
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(doc), "source": doc, "extra_sources": [rel], "release": pub(doc), "release_time": G.SRC[doc][4], "raw": raw, **d,
             "bvps_now": raw["bvps"], "eps_q": eps[1][0], "eps_q_prior": eps[1][1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": sh[1][0],
             "next_print": next_print,
             "sales_note": f"total revenues of the Financial Services Businesses {M(raw['revenue_m'])} vs {M(raw['revenue_prior_m'])} a year earlier ({sg(d['sales_pct'])}; {how}), realized investment gains (losses) of {M(v['gains'][0])} vs {M(v['gains'][1])} in",
             "pf_note": f"premiums and policy charges {M(raw['premiums_m'] + raw['fees_m'])} ({sg(d['pf_pct'])}), premiums alone {M(raw['premiums_m'])} ({sg(d['prem_pct'])}); net investment income {M(raw['nii_m'])} ({sg(d['nii_pct'])}); "
                        f"asset management fees and other income {M(raw['other_m'])} vs {M(raw['other_prior_m'])}; policyholders' benefits {M(raw['benefits_m'])}, {d['ben']:.1f}% of premiums and policy charges",
             "eps_note": f"quarter income (loss) from continuing operations per diluted share of Common Stock {US(eps[1][0])} vs {US(eps[1][1])}, net income (loss) {US(ni[1][0])} vs {US(ni[1][1])}; on the company's adjusted operating basis {US(op[1][0])} vs {US(op[1][1])}; "
                         f"pre-tax income (loss) from continuing operations {M(raw['pretax_m'])} vs {M(raw['pretax_prior_m'])}",
             "shares_note": f"{sh[1][0]:,.1f}M average diluted shares in the quarter; attributed equity per diluted share {US(bv1[1][0])} vs {US(bv1[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} without {'accumulated other comprehensive income' if whole else 'unrealized gains and losses'})",
             "rows": list(dict.fromkeys(rows)) + [eps[0], ni[0], op[0], sh[0], eq[0], bv1[0], bx[0]]}
        if note:
            p["note"] = note
        prints.append(p)
        year = f" and {US(eps[1][2])} for {y}" if q == 4 else ""
        releases.append({"published": pub(rel), "source": rel, "quarter": p["quarter"], "tag": f"({p['quarter']} release public, its {what} not yet)",
                         "text": f"the release of {day(rel)} gives {p['quarter']} at {US(eps[1][0])} a share from continuing operations{year}; it prints revenues on the adjusted basis only, so the "
                                 f"quarter{' and the year' if q == 4 else ''} count{'' if q == 4 else 's'} from the {what}",
                         "next": f"the {what} for {p['quarter']}, whose results release is public"})

    NEXT = {1: "Q2 {} earnings (early August)", 2: "Q3 {} earnings (early November)", 3: "Q4 {} earnings (early February)"}
    nx = lambda q, y: f"Q1 {y + 1} earnings (early May)" if q == 4 else NEXT[q].format(y)
    aca = "income tax of the quarter includes " + Q("PR42", "a charge for the impairment of deferred tax assets in an amount of approximately $100 million for the quarter ending March 31, 2010") + ", from the health care act"
    jv = "the quarter's EPS holds the gain on the brokerage joint venture: " + Q("PR41", "The total of these items is an after-tax gain of $1.389 billion, or $2.95 per share of Common Stock.")
    star = "Star and Edison are in from their acquisition on February 1, 2011"
    dac = "both years are on the accounting for acquisition costs adopted on January 1, 2012"
    prt = "the premiums hold two pension risk transfers: " + Q("PR84", "Results for the year ended December 31, 2012 include approximately $32 billion of premiums reflecting two recently completed significant pension risk transfer transactions.") + \
          " They were " + Q("PR84", "largely offset by a corresponding increase in policyholders’ benefits, including the change in policy reserves.")
    ltc = "the loss holds " + Q("PR78", "a $698 million charge related to long term care insurance to reflect updates of actuarial assumptions based on our annual review.")
    for q, y, rel, doc, note in ((4, 2009, "PR40", "PR41", jv), (1, 2010, "PR43", "PR44", aca), (2, 2010, "PR45", "PR46", ""), (3, 2010, "PR48", "PR50", ""), (4, 2010, "PR55", "PR56", ""),
                                 (1, 2011, "PR58", "PR59", star), (2, 2011, "PR61", "PR62", ""), (3, 2011, "PR63", "PR66", ""), (4, 2011, "PR69", "PR70", ""),
                                 (1, 2012, "PR72", "PR73", dac), (2, 2012, "PR75", "PR76", ""), (3, 2012, "PR78", "PR81", ltc), (4, 2012, "PR83", "PR84", prt),
                                 (1, 2013, "PR85", "PR86", ""), (2, 2013, "PR89", "PR90", ""), (3, 2013, "PR92", "PR94", "")):
        add(q, y, rel, doc, nx(q, y), note)

    bv = lambda q, y: next(p["bvps_now"] for p in prints if (p["q"], p["fy"]) == (q, y))
    cl = "the FY{} 10-K does not mention cloud computing"
    integ = F["PR84"].quote("$138 million was in 2012")
    l12 = F["PR84"].quote("include a $639 million net charge, before taxes, from an increase in reserves for our long-term care products")
    kept12 = (f"; FY2012's $0.91 stays at GAAP: its largest listed charge, for long-term care ('{l12}'), comes from the annual review of assumptions, which recurs, as do the currency and derivative marks, and its one-offs "
              f"(integration costs, of which '{integ}' before tax) are far below the year's income")
    facts["history_vintages"] += [
        vintage("PR41", 2009, {"norm": f"; {kept09['PR41']}", "bv": bv(4, 2009)}),
        vintage("PR56", 2010, {"norm": f"; {kept09['PR56']}", "bv": bv(4, 2010)}),
        vintage("PR70", 2011, {"norm": f"; {kept09['PR70']}", "bv": bv(4, 2011)}),
        vintage("PR71", 2011, {"norm": "; that filing restates 2008-2011 for the new accounting of acquisition costs and gives 2010 and 2011 by quarter, so each of those two years is the sum of its quarters; years before 2008 are not restated, a seam",
                               "bv": bv11, "cloud": cl.format(2011)}),
        vintage("PR84", 2012, {"norm": "; years before 2008 are not restated for the accounting of acquisition costs, a seam" + kept12, "bv": bv(4, 2012), "cloud": cl.format(2012)}),
    ]

    # ── guides: every one is on after-tax adjusted operating income, so all are text ──
    AOI = "based on after-tax adjusted operating income of the Financial Services Businesses"
    only = "a figure without realized investment gains and losses: display only"
    gd = lambda sid, fy, text: {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None, "text": text}
    for s in ("PR49", "PR65", "PR80"):
        assert re.search(r"[Oo]ur guidance for Common Stock earnings per share and (ROE|our expectations of ROE) are based on after-tax adjusted operating income", F[s].flat), s
    facts["guides"] += [
        gd("PR37", 2010, "the 8-K of 2009-12-10 guides adjusted operating income only (" + Q("PR37", "Common Stock earnings per share in the range of $5.40 to $5.70 for 2010, " + AOI) + f"), {only}"),
        gd("PR49", 2011, "the slides of 2010-11-04 guide adjusted operating income only (a chart headed " + Q("PR49", "2011 FSB Earnings Guidance") + " ends at " + Q("PR49", "$5.60- $6.00") + f" a share), {only}"),
        gd("PR65", 2012, "the slides of 2011-11-03 guide adjusted operating income only (a chart headed " + Q("PR65", "2012 FSB Earnings Guidance") + " shows " + Q("PR65", "$6.20 - $6.60") + " and " + Q("PR65", "$6.50 - $6.90") +
           f" a share, with and without integration costs), {only}"),
        gd("PR80", 2013, "the slides of 2012-11-08 guide adjusted operating income only (a chart headed " + Q("PR80", "2013 Guidance AOI Basis") + " shows " + Q("PR80", "$7.70 - $8.10") + " as a baseline and " + Q("PR80", "$7.50 - $7.90") +
           f" a share with unusual items), {only}"),
        gd("PR93", 2013, "the slides of 2012-11-08 gave 2013 on adjusted operating income only; the 8-K of 2013-11-07 gives 2014 on the same basis (" +
           Q("PR93", "the Company will achieve Common Stock earnings per share in the range of $ 8.75 to $ 9.25 for 2014, " + AOI) + f"), {only}"),
    ]

    F["PR41"].quote("Dividends declared per share—Common Stock | 0.70 | 0.58 | 1.15 | 0.95 | 0.78")
    F["PR84"].quote("Beginning in the first quarter of 2013, Prudential Financial will move to a quarterly Common Stock dividend schedule.")
    dv = lambda sid, x, q: {"published": pub(sid), "annual": x, "source": sid, "note": f"${x:.2f} a year, paid once a year ({q})"}
    facts["dividends"] += [
        dv("PR41", 0.70, "'Dividends declared per share—Common Stock' of $0.70 for 2009 in the selected data"),
        dv("PR51", 1.15, Q("PR51", "its Board of Directors has declared an annual dividend for 2010 of $1.15 per share of Common Stock.")),
        dv("PR67", 1.45, Q("PR67", "its Board of Directors has declared an annual dividend for 2011 of $1.45 per share of Common Stock.")),
        dv("PR79", 1.60, Q("PR79", "the declaration of an annual dividend for 2012 of $1.60 per share of Common Stock.")),
        {"published": pub("PR84"), "annual": 1.60, "source": "PR84", "note": "$1.60 a year, four times the quarterly $0.40 (" + Q("PR84", "On February 12, 2013, Prudential Financial declared a dividend for the first quarter of 2013 of $0.40 per share of Common Stock") + ")"},
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    facts["capital"] += [
        C("PR42", "the health care act of March 2010 costs {0}", "a charge for the impairment of deferred tax assets in an amount of approximately $100 million for the quarter ending March 31, 2010"),
        C("PR47", "a purchase in Japan agreed: {0}", "its agreement to acquire AIG Star Life Insurance Co., Ltd. (“Star”) and AIG Edison Life Insurance Company (“Edison”) from American International Group, Inc."),
        C("PR52", "common stock offered in November 2010: {0}", "it has priced a public offering of 18,348,624 shares of its common stock at $54.50 per share."),
        C("PR53", "common stock sold in November 2010: {0}", "it completed the issuance and sale of 18,348,624 shares of its common stock, par value $0.01 per share, in a public offering at a price of $54.50 per share"),
        C("PR54", "Star and Edison are bought: {0}", "The total purchase price was approximately $4.8 billion, comprised of approximately $4.2 billion in cash and $0.6 billion in the assumption of third-party debt"),
        C("PR57", "the global commodities business is to be sold to Jefferies: {0}", "The purchase price for the transaction will be approximately equal to the book value of the Global Commodities Business as of the closing date"),
        C("PR60", "the company {0}", "has authorized the repurchase of up to $1.5 billion of its outstanding Common Stock through June 30, 2012 under the program."),
        C("PR64", "the accounting for acquisition costs changes on January 1, 2012: {0}", "expects to apply the retrospective method of adoption."),
        C("PR68", "the company {0}", "simultaneously sold to Brookfield the Company’s real estate brokerage franchise and relocation services business."),
        C("PR74", "the Board {0}", "has authorized the repurchase of up to $1.0 billion of its outstanding Common Stock during the period from July 1, 2012 through June 30, 2013."),
        C("PR76", "a pension transfer agreed: {0}", "On June 1, 2012, we signed an agreement with General Motors Co., pursuant to which we will assume certain of its pension benefit obligations to salaried retiree plan participants that are covered by the agreement."),
        C("PR77", "an acquisition agreed: {0}", "Prudential entered into a definitive agreement to acquire The Hartford’s individual life insurance business through a reinsurance transaction."),
        C("PR81", "pension transfers: {0}; {1}", "At closing on November 1, 2012, we issued a group annuity contract to the General Motors Salaried Pension Trust, and assumed responsibility for providing specified benefits to certain participants.",
          "on October 17, 2012, we signed an agreement with Verizon Communications Inc., pursuant to which we will assume certain of its pension benefit obligations"),
        C("PR82", "The Hartford’s individual life insurance business is bought: {0}", "The total cash consideration was $615 million consisting primarily of a ceding commission to provide reinsurance for approximately 700,000 Hartford life insurance policies with face amount in force of approximately $135 billion."),
        C("PR87", "the company {0} that it should be supervised by the Federal Reserve", "received notice of a proposed determination by the Financial Stability Oversight Council"),
        C("PR88", "the Board {0}", "has authorized the repurchase of up to $1.0 billion of the Company’s outstanding Common Stock during the period from July 1, 2013 through June 30, 2014."),
        C("PR91", "the company {0}", "received notice that the Financial Stability Oversight Council has made a final determination that the Company is to be supervised by the Board of Governors of the Federal Reserve System"),
    ]
    facts["_doc"] = base["_doc"].replace("generated by retro/generators/pru/gen_pru.py", "generated by retro/generators/pru/gen_pru.py and gen_pru_2010.py")

    # ── the earlier facts are unchanged ──
    for k, x in base.items():
        if isinstance(x, list):
            assert facts[k][:len(x)] == x, (k, "an earlier fact changed")
        elif k == "sources":
            assert all(facts[k][s] == y for s, y in x.items())
        elif k != "_doc":
            assert facts[k] == x, k
    for k in ("history_vintages", "prints", "releases", "dividends", "capital"):
        assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), (k, "publication order")
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_pru.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: " + ", ".join(f"{len(facts[k])} {k}" for k in ("history_vintages", "prints", "releases", "guides", "dividends", "capital", "sources")) + f"; {sum(map(len, G.CHECK.values()))} strings to verify")
    for v in facts["history_vintages"][3:]:
        print(v["published"], v["fy_label"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["book_value_ps"])
    for p in prints[10:]:
        print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "pf_pct", "ben_bp", "nii_pct", "bvps_pct", "pretax_margin_bp", "eps_q")))


if __name__ == "__main__":
    main()
