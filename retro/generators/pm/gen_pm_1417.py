#!/usr/bin/env python3
"""Extend retro/facts/PM.json (Philip Morris International Inc., CIK 1413329, NYSE: PM) with 2014-2017 from the company's own filings.

The 2008-2013 sheet (gen_pm.py, then gen_pm_1013.py) is the base: every earlier source, vintage, print, restatement, guide, dividend,
program, theme reading and the rule-T block are asserted unchanged, and this script only appends (retro/README.md, "PM 2014-2017"). As in
the earlier generators, every figure is read from its own labelled row under an anchored heading (the row string goes on the verbatim
checklist), every rate, margin and one-off test is computed here, never typed, every identity a statement carries is asserted, and every
quoted sentence is asserted word for word in its own filing. Only filings accepted on or before 2017-12-31 are read. Read: the sixteen
earnings releases from Q4 2013 to Q3 2017 (each statement of earnings, the currency schedule, the shipment volume table, the EPS
footnote's share counts, the special items of the Q4 releases and the full-year forecast), the four 8-Ks of audited statements filed beside
each Q4 release (vintages of their own, the PM17 pattern), the FY2013-FY2016 10-Ks (the FY2013 exhibit 13's five-year review, from FY2014
the 10-K's own Item 6 and statements; the business words, risk factor headings and the words the live themes name), and every other 8-K
of the range by its item text and exhibits (four numeric guide revisions, five reaffirmations in words, the rest add nothing).

    python3 retro/tools/edgar.py index 1413329 DIR
    python3 retro/tools/edgar.py fetch 1413329 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K
    python3 -I retro/generators/pm/gen_pm_1417.py --filings DIR                         # appends to retro/facts/PM.json
    python3 -I retro/generators/pm/gen_pm_1417.py --filings DIR --check                 # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py DIR/checklist_pm_1417.json

Later ranges (2018-2021 on) append with their own generator, asserting this sheet's facts unchanged.
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--check", action="store_true", help="compare with the committed sheet instead of writing it")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(REPO, "retro", "facts", "PM.json")
START, CUT = "2014-01-01", "2017-12-31"
ET = ZoneInfo("America/New_York")
CIK = 1413329
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "dividends", "no_dividend", "adds_nothing", "guides",
         "buyback_programs", "theme_reads")


def base_of(f):
    """The 2008-2013 part of a sheet: every fact published before 2014."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        b[k] = [x for x in b[k] if x["published"] < START]
    b["_doc"] = b["_doc"].split(" Extended to 2017")[0]
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2014-2017: run with --check"
BASE0 = copy.deepcopy(BASE)
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def alltext(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    assert norm(s) in alltext(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    """The numeric cells of a row (the label left out); percentages and the ')%' tails of split negative percentages are skipped."""
    out = []
    parts = x.split("|")[1:]
    for k, c in enumerate(parts):
        c = c.strip()
        nxt = parts[k + 1].strip() if k + 1 < len(parts) else ""
        if not c or c.endswith("%") or c.startswith(")") or nxt.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


FOOT = re.compile(r"\s*\(\d\)$")   # a label's footnote marker, 'Operating income (3)' (from the Q4 2013 release)


def row(p, labels, start=0, n=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels`, as numbers; the row goes on the checklist."""
    labels = (labels,) if isinstance(labels, str) else labels
    low = {x.lower() for x in labels}   # from Q1 2016 the statements capitalize 'Net Revenues', 'Operating Income', ...
    ls = lines(p)
    for i in range(start, stop or len(ls)):
        x = ls[i]
        if FOOT.sub("", x.split("|")[0].strip()).lower() in low:
            v = cells(x)
            assert n is None or len(v) >= n, (p, labels, v)
            CHECK.setdefault(p, []).append(x)
            return v
    raise AssertionError((p, labels, start))


def pcts(x):
    """The percentage cells of a row, a negative split as '(0.8 | )%' read whole."""
    parts = [c.strip() for c in x.split("|")[1:]]
    out = []
    for k, c in enumerate(parts):
        nxt = parts[k + 1] if k + 1 < len(parts) else ""
        if c.startswith("(") and nxt.startswith(")") and nxt.endswith("%"):
            out.append(-float(c.strip("(")))
        elif c.endswith("%") and not c.startswith(")"):
            out.append(-float(c.strip("()%")) if c.startswith("(") else float(c.rstrip("%")))
    return out


def find(p, pred, start=0):
    ls = lines(p)
    return next(i for i in range(start, len(ls)) if pred(ls[i]))


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SOURCES = {}
_sid = [max(int(k[2:]) for k in BASE["sources"]) + 1]
assert _sid[0] == 64, _sid


def source(acc, doc, title):
    sid = f"PM{_sid[0]}"
    _sid[0] += 1
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return sid, day


def one_off(fy, ni_m, eps, items, src):
    """The AAPL FY2002 test and its mirror on the items the release lists (after tax, net earnings attributable to PMI)."""
    charges = round(sum(v for v in items.values() if v > 0), 1)
    benefits = round(-sum(v for v in items.values() if v < 0), 1)
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    return {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items,
            "eps_gaap": eps, "loss": loss, "distorted": distorted, "kept": not loss and not distorted, "source": src}


# ── the earnings releases ───────────────────────────────────────────────────────────────────────────────────────────────────────
RELEASES = [("Q4 2013", "0001413329-14-000004"), ("Q1 2014", "0001413329-14-000018"), ("Q2 2014", "0001413329-14-000036"),
            ("Q3 2014", "0001413329-14-000044"), ("Q4 2014", "0001413329-15-000005"), ("Q1 2015", "0001413329-15-000024"),
            ("Q2 2015", "0001413329-15-000045"), ("Q3 2015", "0001413329-15-000055"), ("Q4 2015", "0001413329-16-000067"),
            ("Q1 2016", "0001413329-16-000079"), ("Q2 2016", "0001413329-16-000094"), ("Q3 2016", "0001413329-16-000102"),
            ("Q4 2016", "0001413329-17-000004"), ("Q1 2017", "0001413329-17-000020"), ("Q2 2017", "0001413329-17-000040"),
            ("Q3 2017", "0001413329-17-000050")]
# the audited statements filed by 8-K (Item 8.01) beside each Q4 release, the same day, and the 10-Ks
AUDITED = {2013: "0001413329-14-000006", 2014: "0001413329-15-000007", 2015: "0001413329-16-000069", 2016: "0001413329-17-000006"}
TENK = {2013: "0001413329-14-000012", 2014: "0001413329-15-000016", 2015: "0001413329-16-000076", 2016: "0001413329-17-000014"}

def sched(p, n):
    return find(p, lambda x: x == f"Schedule {n}")


def statement(p, start):
    """A condensed statement of earnings from line `start` (each row: current, prior)."""
    g = lambda lab: row(p, lab, start, 2)
    nr, cos, gp = g("Net revenues"), g("Cost of sales"), g("Gross profit")
    ex = g(("Excise taxes on products(1)", "Excise taxes on products"))
    mar = g("Marketing, administration and research costs")
    oi = g("Operating income")
    io = find(p, lambda x: FOOT.sub("", x.split("|")[0].strip()).lower() == "operating income", start)
    if any(lines(p)[k].startswith("General corporate expenses |") for k in range(start, io)):
        corp = g("General corporate expenses")
    else:   # from the Q4 2013 release the statement includes them in marketing, administration and research costs
        k = find(p, lambda x: "General corporate expenses (included in marketing, administration and research costs above)" in x, io)
        CHECK.setdefault(p, []).append(lines(p)[k])
        corp = [0.0, 0.0]
    pti = g(("Earnings before income taxes", "Earnings before income taxes and minority interest"))
    tax, ni, eps = g("Provision for income taxes"), g("Net earnings attributable to PMI"), g("Diluted earnings per share")
    for k in range(2):
        assert abs(nr[k] - cos[k] - ex[k] - gp[k]) < 0.5, (p, k)
    return dict(nr=nr, ex=ex, gp=gp, cos=cos, opex=[mar[k] + corp[k] for k in range(2)], oi=oi, pti=pti, tax=tax, ni=ni, eps=eps)


def derive(st, vol, fx_m):
    x = lambda k, i: st[k][i]
    nrx_c, nrx_p = x("nr", 0) - x("ex", 0), x("nr", 1) - x("ex", 1)
    gm = lambda i: (x("nr", i) - x("ex", i) - x("cos", i)) / (x("nr", i) - x("ex", i)) * 100
    om = lambda i: x("oi", i) / (x("nr", i) - x("ex", i)) * 100
    return {"sales_b": round(nrx_c / 1000, 4), "sales_pct": pct(nrx_p, nrx_c), "sales_xc_pct": pct(nrx_p, nrx_c - fx_m),
            "vol_pct": pct(vol[1], vol[0]), "gross_margin": round(gm(0), 2), "gross_margin_bp": round((gm(0) - gm(1)) * 100, 1),
            "opex_gap_pp": round(round((x("opex", 0) / x("opex", 1) - 1) * 100, 2) - round((nrx_c / nrx_p - 1) * 100, 2), 1),
            "op_margin": round(om(0), 2), "op_margin_bp": round((om(0) - om(1)) * 100, 1)}


def rawd(st, vol, fx_m, sh):
    return {"nr_m": st["nr"][0], "nr_prior_m": st["nr"][1], "ex_m": st["ex"][0], "ex_prior_m": st["ex"][1],
            "cos_m": st["cos"][0], "cos_prior_m": st["cos"][1], "opex_m": st["opex"][0], "opex_prior_m": st["opex"][1],
            "oi_m": st["oi"][0], "oi_prior_m": st["oi"][1], "pti_m": st["pti"][0], "pti_prior_m": st["pti"][1],
            "ni_m": st["ni"][0], "eps_q": st["eps"][0], "eps_q_prior": st["eps"][1], "dil_sh_m": sh,
            "vol_m": vol[0], "vol_prior_m": vol[1], "fx_m": fx_m}


def year_first(p, i):
    """Whether the table headed at line i puts the full year before the fourth quarter (its column header says which)."""
    h = next(x for x in lines(p)[i:i + 4] if "Full-Year" in x and "Fourth-Quarter" in x)   # from Q4 2015 the title line holds it
    CHECK.setdefault(p, []).append(h)
    return h.index("Full-Year") < h.index("Fourth-Quarter")


def year_statement(p):
    """The full-year statement of a Q4 release: the 'Condensed Statements of Earnings' headed 'For the Years Ended December 31,'."""
    ls = lines(p)
    i = next(i for i in range(len(ls) - 1) if ls[i] == "Condensed Statements of Earnings" and ls[i + 1].startswith("For the Years Ended"))
    return i


SH_LABELS = ("Weighted-average shares for diluted EPS", "Weighted average shares for diluted EPS",
             "Weighted-average shares for basic and diluted EPS")
GUIDE_HEAD = re.compile(r"^(?:(\d{4}) Full-Year Forecast|Full-Year (\d{4}) Forecast)$")
GUIDE_LINE = re.compile(r"(\d{4}) full-year reported diluted earnings per share (?:\(\S+\) )?(?:forecast )?(?:for currency only )?"
                        r"(?:to be in a|to a) range of|"
                        r"^(?:• \| )?Forecasts (\d{4}) full-year reported diluted earnings per share to be in a range of")
RANGE = re.compile(r"range of \$([\d.]+?) to \$([\d.]+?)(?=[,\s]|$)")
BULLET = lambda x: x[4:] if x.startswith("• | ") else x


def guide(p, sid, quarter):
    """The release's fiscal-year reported diluted EPS forecast: the first line under '<year> Full-Year Forecast' (or, in the Q4 2014 and
    Q4 2015 releases, which print no such heading, the bullet 'Forecasts <year> full-year reported diluted earnings per share ...') that
    states the range, cut at the range's end; then the 'This forecast ...' lines that follow, in their own words (what the forecast
    includes or excludes, as published: no range without them is given). A revenue growth the forecast 'reflects', 'assumes' or
    'anticipates' is a one-sided bound ('in excess of', 'over'): text only ('revenue_words'), no field."""
    ls = lines(p)
    try:
        i = find(p, lambda x: bool(GUIDE_HEAD.match(x)))
        j = find(p, lambda x: bool(GUIDE_LINE.search(x)), i + 1)
        assert j <= i + 2, (quarter, i, j)
    except StopIteration:
        j = find(p, lambda x: bool(GUIDE_LINE.search(x)) and x.startswith("• | Forecasts"))
    x = BULLET(ls[j])
    m = GUIDE_LINE.search(x)
    fy = int(m.group(1) or m.group(2))
    r = RANGE.search(x, m.end() - len("range of"))
    lo, hi = r.groups()
    head = x[:r.end()]
    g = {"fy": fy, "eps": [float(lo), float(hi)], "basis": "reported", "quotes": [quote(p, head)]}
    rev = []
    for k in range(j + 1, min(j + 12, len(ls))):
        y = BULLET(ls[k])
        if y.startswith("NEW YORK") or GUIDE_HEAD.match(y):
            break
        for s_ in re.findall(r"This (?:guidance|forecast) (?:excludes|includes|does not include|reflects|assumes|anticipates)[^.]*(?:\.\d[^.]*)*(?:\.|$)", y):
            g["quotes"].append(quote(p, s_))
            if "net revenue growth" in s_:
                rev.append(s_)
    if rev:
        g["revenue_words"] = rev[-1]
    return g

prints = []
FX_STATED = {}
for quarter, acc in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    sid, day = source(acc, p, f"Philip Morris International Inc. {quarter} earnings release (8-K, exhibit 99.1)")
    fy, q = int(quarter[-4:]), int(quarter[1])
    i1 = sched(p, 1)
    assert lines(p)[i1 + 3].startswith("Condensed Statements of Earnings") and "For the Quarters Ended" in lines(p)[i1 + 4], quarter
    st = statement(p, i1)
    iv = find(p, lambda x: x.startswith("PMI Cigarette Shipment Volume") or x.startswith("PMI Shipment Volume by Region"))
    vol_all = None
    if lines(p)[iv].startswith("PMI Shipment Volume"):   # from Q1 2017: cigarettes, heated tobacco units, then both together
        ic = find(p, lambda x: x == "Cigarettes", iv)
        ih = find(p, lambda x: x == "Heated Tobacco Units", ic)
        ib = find(p, lambda x: x == "Cigarettes and Heated Tobacco Units", ih)
        assert ic <= iv + 3 and find(p, lambda x: x.startswith("Total PMI"), ic) < ih, quarter
        vol_all = row(p, "Total PMI", ib, 2)
    vol = row(p, "Total PMI", iv, 2)
    if q == 4:   # the Q4 releases' tables hold the quarter and the year, in the order their header states
        vol_y, vol = (vol[:2], vol[2:4]) if year_first(p, iv) else (vol[2:4], vol[:2])
    i2 = sched(p, 2)
    k = find(p, lambda x: x.startswith("Variance | Currency"), i2)
    CHECK.setdefault(p, []).append(lines(p)[k])
    fx = cells(lines(p)[k].replace("Variance | Currency", "Variance"))[-1]
    k2 = find(p, lambda x: x.startswith("Variance excluding Currency (%)"), i2)
    CHECK.setdefault(p, []).append(lines(p)[k2])
    stated = pcts(lines(p)[k2])[-1]
    d = derive(st, vol, fx)
    _u = ((st["nr"][0] - st["ex"][0] - fx) / (st["nr"][1] - st["ex"][1]) - 1) * 100   # unrounded: Q2 2015's 4.553% prints as 4.6%
    assert abs(d["sales_xc_pct"] - stated) < 0.051 or abs(_u - stated) <= 0.0501, (quarter, d["sales_xc_pct"], stated)
    ish = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS, i1)
    sh = row(p, SH_LABELS, ish, 2)[0]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": None,
          "raw": {**rawd(st, vol, fx, sh), **({"vol_cig_htu_m": vol_all[0], "vol_cig_htu_prior_m": vol_all[1]} if vol_all else {})},
          **d,
          "xc_note": f"excluding currency as the release's currency schedule states it ({d['sales_xc_pct']:+.1f}%)",
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": guide(p, sid, quarter)}
    assert pr["guide"]["fy"] == fy + (1 if q == 4 else 0), (quarter, pr["guide"]["fy"])
    call = re.search(r"webcast at (\d+:\d\d [ap])\.m\.,? Eastern Time", alltext(p)).group(1)
    # the Q4 2013 and Q4 2014 calls at 1:00 p.m. (the releases during the session), every other at 9:00 a.m. (before the open)
    assert call == ("1:00 p" if quarter in ("Q4 2013", "Q4 2014") else "9:00 a"), (quarter, call)
    assert ("during the session" if call == "1:00 p" else "before the open") in SOURCES[sid]["filed"], (quarter, SOURCES[sid]["filed"])
    pr["release_time"] = SOURCES[sid]["filed"] + f"; the conference call at {call}.m. Eastern Time"
    if q == 4:
        iy = year_statement(p)
        sty = statement(p, iy)
        iys = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS, iy)
        shy = row(p, SH_LABELS, iys, 2)
        # the special items of the year's EPS reconciliation (net earnings attributable to PMI, after tax): the current year's are
        # shown as reductions (a charge negative), the prior year's as add-backs (a charge positive)
        i8 = max(j for j in range(iy, iys) if lines(p)[j].startswith("Special Items:"))
        cur, pri, rows_ = {}, {}, []
        for j in range(i8 + 1, iys):
            x = lines(p)[j]
            lab = x.split("|")[0].strip()
            if lab.startswith("Currency") or lab.startswith("Subtotal"):
                break
            m = re.match(r"^(\d{4}) (.+)$", lab)
            if not m:
                continue
            v = cells(x)[0]
            rows_.append(x)
            if int(m.group(1)) == fy:
                cur[m.group(2)] = -v
            else:
                assert int(m.group(1)) == fy - 1, (quarter, lab)
                pri[m.group(2)] = v
        for x in rows_:
            CHECK.setdefault(p, []).append(x)
        # from the Q4 2011 release the reconciliation is per share only: the items are converted at each year's diluted shares
        # (millions, after tax; the test is then the per-share one: the items against the year's EPS)
        hdr = next(lines(p)[j] for j in range(i8 - 12, i8) if "E.P.S." in lines(p)[j])
        per_share = "Net" not in hdr
        CHECK.setdefault(p, []).append(hdr)
        if per_share:
            cur = {k_: round(v_ * shy[0], 1) for k_, v_ in cur.items()}
            pri = {k_: round(v_ * shy[1], 1) for k_, v_ in pri.items()}
        nrxy = [sty["nr"][k] - sty["ex"][k] for k in range(2)]
        # the year's segment net revenues excluding excise taxes: the release's opening 'PMI Net Revenues' table (full-year columns)
        # 'PMI Net Revenues ($ Millions)'; from Q4 2015 'PMI Net Revenues | Fourth-Quarter | Full-Year', Q4 2016 '(Excl. Excise Taxes)'
        ig = find(p, lambda x: x == "PMI Net Revenues ($ Millions)" or (x.startswith("PMI Net Revenues") and "| Fourth-Quarter | Full-Year" in x))
        it = find(p, lambda x: x.startswith("Total PMI"), ig)
        segs = []
        for j in range(ig + 1, it + 1):
            x = lines(p)[j]
            v = cells(x)
            if len(v) >= 4 and not x.startswith("Full-Year") and not re.match(r"^\d{4} \|", x):
                CHECK.setdefault(p, []).append(x)
                v = v[:2] if year_first(p, ig) else v[2:4]
                segs.append([x.split("|")[0].strip(), v[0], pct(v[1], v[0])])
        assert segs[-1][0] == "Total PMI" and segs[-1][1] == nrxy[0] and abs(sum(s[1] for s in segs[:-1]) - nrxy[0]) < 0.5, (quarter, segs)
        pr["fy_actual"] = {"fy": fy, "eps_gaap": sty["eps"][0], "revenue_m": nrxy[0], "revenue_prior_m": nrxy[1],
                           "diluted_shares_m": shy[0], "pretax_m": sty["pti"][0], "net_income_m": sty["ni"][0], "op_m": sty["oi"][0],
                           "revenue_usd_b": round(nrxy[0] / 1000, 4), "pretax_margin": round(sty["pti"][0] / nrxy[0] * 100, 2),
                           "op_margin": round(sty["oi"][0] / nrxy[0] * 100, 2), "sales_growth": pct(nrxy[1], nrxy[0]),
                           "tax_rate": round(sty["tax"][0] / sty["pti"][0], 4), "fcf_note": "the release prints no cash flow statement",
                           "groups": segs[:-1], "vol_year_m": vol_y,
                           "items_basis": ("the reconciliation's per-share items times the year's diluted shares (millions, after tax)"
                                           if per_share else "the reconciliation's net earnings attributable to PMI (millions, after tax)"),
                           "one_off_test": one_off(fy, sty["ni"][0], sty["eps"][0], cur, sid),
                           "prior_year": {"fy": fy - 1, "eps_gaap": sty["eps"][1], "revenue_m": nrxy[1], "net_income_m": sty["ni"][1],
                                          "diluted_shares_m": shy[1], "one_off_test": one_off(fy - 1, sty["ni"][1], sty["eps"][1], pri, sid)}}
        assert pr["fy_actual"]["one_off_test"]["kept"] and pr["fy_actual"]["prior_year"]["one_off_test"]["kept"], quarter
    prints.append(pr)
    FX_STATED[quarter] = stated

# ── fiscal-year guides published outside the releases: numeric revisions (a field of their own) and words (display only) ─────────
guides, guide_words = [], []
for acc, kind, title, text in [
        ("0001413329-14-000023", "words", "8-K of 2014-05-07 (Item 8.01, the annual meeting), exhibit 99.1",
         "The company reaffirms its 2014 full-year reported diluted earnings per share (EPS) forecast to be in a range of $5.09 to $5.19, versus $5.26 in 2013, as previously announced on April 17, 2014."),
        ("0001413329-14-000033", "range", "8-K of 2014-06-26 (Item 8.01, the 2014 Investor Day), exhibit 99.1",
         "The company revises its 2014 full-year reported diluted earnings per share (“EPS”) forecast to be in a range of $4.87 to $4.97"),
        ("0001413329-14-000050", "words", "8-K of 2014-11-19 (Item 9.01, the Morgan Stanley conference), exhibit 99.1",
         "The Company reaffirms its 2014 full-year reported diluted earnings per share (“EPS”) forecast to be in a range of $4.76 to $4.81 versus $5.26 in 2013."),
        ("0001413329-15-000011", "words", "8-K of 2015-02-18 (Item 8.01, CAGNY), exhibit 99.1",
         "PMI also reaffirms its guidance, announced on February 5, for 2015 full-year reported diluted earnings per share to be in a range of $4.27 to $4.37"),
        ("0001413329-15-000032", "words", "8-K of 2015-05-06 (Item 8.01, the annual meeting), exhibit 99.1",
         "The company reaffirmed its 2015 full-year reported diluted earnings per share (EPS) forecast to be in a range of $4.32 to $4.42, versus $4.76 in 2014, as previously announced on April 16, 2015."),
        ("0001413329-15-000060", "words", "8-K of 2015-11-18 (Item 9.01, the Morgan Stanley conference), exhibit 99.1",
         "PMI reaffirms its 2015 full-year reported diluted EPS forecast to be in a range of $4.35 to $4.40, at prevailing exchange rates, versus $4.76 in 2014."),
        ("0001413329-16-000099", "range", "8-K of 2016-09-29 (Item 7.01, the 2016 Investor Day), exhibit 99.1",
         "PMI revises for currency only, and narrows, its 2016 full-year reported diluted EPS forecast to a range of $4.53 to $4.58"),
        ("0001413329-16-000107", "range", "8-K of 2016-11-16 (Item 7.01, the Morgan Stanley conference), exhibit 99.1",
         "PMI revises, for currency only, its 2016 full-year reported diluted earnings per share forecast to be in a range of $4.46 to $4.51"),
        ("0001413329-17-000017", "range", "8-K of 2017-02-22 (Item 7.01, CAGNY), exhibit 99.1",
         "PMI also increases, for currency only, its 2017 full-year reported diluted earnings per share guidance to a range of $4.80 to $4.95")]:
    docs = sorted(glob.glob(os.path.join(SP, "eightk", acc, "*.rows.txt")))
    hits = [dd for dd in docs if norm(text) in alltext(dd)]
    assert hits, (acc, text[:60])
    p = next((dd for dd in hits if "/EX-99" in dd), hits[0])
    sid, day = source(acc, p, "Philip Morris International Inc. " + title)
    fy = int(re.search(r"(20\d\d) (?:full-year )?reported diluted", text).group(1))
    if kind == "range":
        lo, hi = RANGE.findall(text)[-1]
        guides.append({"published": day, "source": sid, "fy": fy, "eps": [float(lo), float(hi)], "basis": "reported",
                       "quotes": [quote(p, text)]})
    else:
        guide_words.append({"published": day, "source": sid, "fy": fy, "quote": quote(p, text)})
# each word reaffirmation must restate the range in force (the latest print's or 8-K's) on its date
for w in guide_words:
    cur = [x for x in prints if x["published"] < w["published"]][-1]["guide"]
    rv = [x for x in guides if x["published"] < w["published"] and x["fy"] == w["fy"]]
    rng = rv[-1]["eps"] if rv and rv[-1]["published"] > [x for x in prints if x["published"] < w["published"]][-1]["published"] else cur["eps"]
    assert f"${rng[0]:.2f} to ${rng[1]:.2f}" in w["quote"], (w["published"], rng)

# ── dividends: each rate from the first filing that states it as declared (the Q3 releases: each increase came in September) ─────
dividends = []
DIVQ = {q_: (r_, r"Increased the regular quarterly dividend by [\d.]+% to an annualized rate of \$" + re.escape(f"{r_ * 4:.2f}") + " per common share")
        for q_, r_ in (("Q3 2014", 1.00), ("Q3 2015", 1.02), ("Q3 2016", 1.04), ("Q3 2017", 1.07))}
for quarter, (rate, pat) in DIVQ.items():
    pr = next(x for x in prints if x["quarter"] == quarter)
    p = path(dict(RELEASES)[quarter], "EX-99.1__*.rows.txt")
    m = re.search(pat, alltext(p))
    assert m, quarter
    dividends.append({"published": pr["published"], "source": pr["source"], "quarterly": rate, "annual": round(rate * 4, 2),
                      "quote": quote(p, m.group(0).strip()), "note": f"an annualized rate of ${rate * 4:.2f}"})

# ── share repurchase programs: text in the model (the BASE buyback term is the diluted share counts) ─────────────────────────────
buyback_programs = []
for quarter, pat, text in [
        ("Q4 2013", r"Forecast includes a share repurchase target for 2014 of \$4\.0 billion",
         "the $18 billion three-year share repurchase program of August 2012, with a 2014 repurchase target of $4.0 billion"),
        ("Q4 2014", r"This forecast does not include any share repurchases in 2015",
         "no share repurchases in the 2015 forecast (the $18 billion program of August 2012: $12.7 billion spent to 2014)"),
        ("Q4 2015", r"This forecast does not include any share repurchases in 2016",
         "no share repurchases in the 2016 forecast"),
        ("Q4 2016", r"This forecast does not include any share repurchases in 2017",
         "no share repurchases in the 2017 forecast")]:
    pr = next(x for x in prints if x["quarter"] == quarter)
    p = path(dict(RELEASES)[quarter], "EX-99.1__*.rows.txt")
    m = re.search(pat, alltext(p))
    assert m, quarter
    buyback_programs.append({"published": pr["published"], "source": pr["source"], "text": text, "quote": quote(p, m.group(0))})
_q414 = path(dict(RELEASES)["Q4 2014"], "EX-99.1__*.rows.txt")
quote(_q414, "Under the current $18 billion share repurchase program, PMI has spent $12.7 billion to repurchase 144.6 million shares")

# ── the history vintages: the audited-statements 8-K beside each Q4 release (3 years) and the 10-K (five years: exhibit 13 for FY2013,
#    from FY2014 the 10-K's own Item 6, the statements in the 10-K itself) ──────────────────────────────────────────────────────────
BUSINESS = ("Our subsidiaries and affiliates and their licensees are engaged in the manufacture and sale of cigarettes and other tobacco "
            "products in markets outside of the United States of America.",
            # from the FY2014 10-K
            "Our subsidiaries and affiliates and their licensees are engaged in the manufacture and sale of cigarettes, other tobacco products "
            "and other nicotine-containing products in markets outside of the United States of America.")
K_QUOTES = {"challenge_quote": "We may be unable to anticipate changes in consumer preferences or to respond to consumer behavior influenced "
                               "by economic downturns.",
            "competition_quote": "We face intense competition, and our failure to compete effectively could have a material adverse effect "
                                 "on our profitability and results of operations."}
REG = re.compile(r"Our business faces significant governmental action aimed at increasing regulatory requirements with the goal of "
                 r"(?:reducing or )?preventing the use of tobacco products\.")
vintages = []
prev = BASE["history_vintages"][-1]


def eps_note_shares(p, n):
    """The EPS note's diluted share counts (the most recent year first)."""
    i = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS)
    return row(p, SH_LABELS, i, n)


def vintage(fy, kind, prev):
    acc = AUDITED[fy] if kind == "8-K" else TENK[fy]
    if kind == "8-K":
        p = path(acc, "EX-99.1__*.rows.txt")
        sid, day = source(acc, p, f"Philip Morris International Inc. 8-K of {FILINGS[acc][0]} (Item 8.01): the audited consolidated "
                                  f"financial statements for {fy - 2}-{fy}, exhibit 99.1")
        i0 = find(p, lambda x: x.upper() == "CONSOLIDATED STATEMENTS OF EARNINGS")
        n = 3
        hdr_years = [fy - k for k in range(3)]
    elif fy == 2013:
        p = path(acc, "EX-13__*.rows.txt")
        sid, day = source(acc, p, f"Philip Morris International Inc. Form 10-K for fiscal {fy}, exhibit 13 ({fy} Annual Report: Selected "
                                  "Financial Data, Five-Year Review)")
        i0 = find(p, lambda x: re.match(r"^Selected Financial Data\s*[—–-]\s*Five-Year Review$", x) is not None)
        n = 5
    else:   # from FY2014 the 10-K carries the selected data (Item 6) and the statements itself; no exhibit 13
        p = path(acc, "10-K__*.rows.txt")
        sid, day = source(acc, p, f"Philip Morris International Inc. Form 10-K for fiscal {fy} (Item 6. Selected Financial Data; Item 8)")
        i0 = find(p, lambda x: x == "Item 6. Selected Financial Data")
        n = 5
    if kind == "10-K":
        hdr = lines(p)[i0 + 2]
        hdr_years = [int(re.match(r"(\d{4})", c.strip()).group(1)) for c in hdr.split("|")]
        assert hdr_years == [fy - k for k in range(5)], (fy, hdr)
    ys = hdr_years
    g = lambda lab: dict(zip(ys, row(p, lab, i0, n)))
    nr, ex, cos, oi = g("Net revenues"), g("Excise taxes on products"), g("Cost of sales"), g("Operating income")
    pti = g(("Earnings before income taxes", "Earnings before income taxes and minority interest"))
    tax, ni, eps = g("Provision for income taxes"), g("Net earnings attributable to PMI"), g("Diluted earnings per share")
    nrx = {y: nr[y] - ex[y] for y in ys}
    if kind == "8-K":
        ic = find(p, lambda x: x.upper() == "CONSOLIDATED STATEMENTS OF CASH FLOWS")
        ocf = row(p, "Net cash provided by operating activities", ic, 3)[0]
        capex = abs(row(p, "Capital expenditures", ic, 3)[0])
    else:
        ic = find(p, lambda x: x == "Consolidated Statements of Cash Flows" or x.upper() == "CONSOLIDATED STATEMENTS OF CASH FLOWS",
                  i0 + 30)
        ocf = row(p, "Net cash provided by operating activities", ic, 3)[0]
        capex = abs(row(p, "Capital expenditures", i0, 5)[0])
    shs = dict(zip(ys[:3], eps_note_shares(p, 3)))
    # the Q4 release of the same day carries the one-off tests of the year and the prior year
    rel = next(x for x in prints if x["quarter"] == f"Q4 {fy}")
    a = rel["fy_actual"]
    assert eps[fy] == a["eps_gaap"] and ni[fy] == a["net_income_m"] and nrx[fy] == a["revenue_m"], (fy, kind)
    assert eps[fy - 1] == a["prior_year"]["eps_gaap"], (fy, kind, eps[fy - 1], a["prior_year"]["eps_gaap"])
    keep = {y: v for y, v in prev["periods"].items() if int(y) < min(ys)}
    periods = {**keep, **{str(y): {"issuer": "Philip Morris International Inc." if y >= 2008 else "PMI (a wholly owned subsidiary of Altria Group, Inc.)",
                                   "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": nrx[y], "net_income_m": ni[y],
                                   "eps_diluted": eps[y], "eps_basis": "GAAP diluted EPS (two-class method from 2009; before 2008 on the shares distributed by Altria)",
                                   "eps_pro_forma": None} for y in ys}}
    # the ten fiscal years to the latest one
    tenth = fy - 9
    periods = {k: v for k, v in periods.items() if int(k) >= tenth}
    tests = {}
    for y in sorted(periods, key=int):
        yi = int(y)
        if yi == fy:
            tests[y] = a["one_off_test"]
        elif yi == fy - 1:
            tests[y] = a["prior_year"]["one_off_test"]
        else:
            tests[y] = {**prev["one_off_tests"][y], "eps_gaap": periods[y]["eps_diluted"], "net_income_m": periods[y]["net_income_m"]}
        assert tests[y]["kept"], (fy, y)
    shares = {**{k: v for k, v in prev["diluted_shares_m"].items() if int(k) >= 2008}, **{str(y): s for y, s in shs.items() if y >= 2008}}
    v = {"published": day, "source": sid, "kind": "8-K recast" if kind == "8-K" else "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": periods,
         "eps_basis": ("GAAP diluted EPS: from 2009 on the two-class method (unvested share-based awards with dividend rights as "
                       "participating securities), 2008 as restated on it; before 2008 on the shares Altria distributed"),
         "carried_from": {**{k: prev.get("carried_from", {}).get(k, prev["source"]) for k in keep if int(k) >= tenth}},
         "eps_normalized": {k: p_["eps_diluted"] for k, p_ in periods.items()}, "eps_excluded": {},
         "one_off_tests": tests,
         "revenue_usd_b": {k: round(p_["revenue_m"] / 1000, 4) for k, p_ in periods.items()},
         "diluted_shares_m": shares,
         "distributed_shares_m": {str(y): s for y, s in shs.items() if y < 2008},
         "op_margin": {**{k: prev["op_margin"][k] for k in keep if int(k) >= tenth}, **{str(y): round(oi[y] / nrx[y] * 100, 2) for y in ys}},
         "prev_fy_op_margin": round(oi[fy] / nrx[fy] * 100, 2),
         "check_pretax_margin": round(pti[fy] / nrx[fy] * 100, 2), "check_year": fy,
         "tax_rate": round(tax[fy] / pti[fy], 4), "prev_fy_sales_growth": pct(nrx[fy - 1], nrx[fy]),
         "fcf_b": round((ocf - capex) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "groups": a["groups"], "groups_basis": f"{fy} net revenues excluding excise taxes by segment (the Q4 {fy} release)",
         "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it (two-class method from 2009; before 2008 on "
                           "the shares Altria distributed; " + ", ".join(sorted(k for k in keep if int(k) >= tenth)) + " carried from the "
                           "earlier vintages); every year kept by the one-off tests on the items the filings list"),
         "revenue_note": (f"net revenues excluding excise taxes, the {'8-K of ' + FILINGS[acc][0] if kind == '8-K' else 'FY' + str(fy) + ' 10-K'} "
                          f"for {min(ys)}-{fy}, earlier years carried; the ten fiscal years to the latest one"),
         "shares_note": "diluted weighted shares from 2008 (each filing's EPS note; the shares Altria distributed before it are not a count)",
         "business_quote": prev["business_quote"], "competition_quote": prev["competition_quote"],
         "challenge_quote": prev["challenge_quote"], "regulation_quote": prev["regulation_quote"]}
    if kind == "10-K":
        K = path(acc, "10-K__*.rows.txt")
        v["business_quote"] = quote(K, BUSINESS[0] if fy == 2013 else BUSINESS[1])
        for key, s in K_QUOTES.items():
            v[key] = quote(K, s)
        v["regulation_quote"] = quote(K, REG.search(alltext(K)).group(0))
        txt = (alltext(K) + " " + alltext(p)).lower()
        assert "cyclical" not in txt, fy
        v["cloud_words"] = "cloud" in txt
        assert not v["cloud_words"], fy
    return v


for fy in (2013, 2014, 2015, 2016):
    for kind in ("8-K", "10-K"):
        v = vintage(fy, kind, prev)
        vintages.append(v)
        prev = v

# ── non-earnings 8-Ks that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────
adds_nothing = []
READ = {a for _, a in RELEASES} | set(AUDITED.values()) | {x for x in FILINGS if x.replace("-", "") in
                                                            {s["url"].split("/")[-2] for s in SOURCES.values()}}
WHY = {
    "0001413329-14-000008": "officers' compensation (Item 5.02)",
    "0001193125-14-079437": "a credit agreement (Items 1.01, 1.02, 2.03, 8.01)",
    "0001413329-14-000014": "a director's arrangements and a by-law amendment (Items 5.02, 5.03)",
    "0001413329-14-000025": "the annual meeting's votes and an officer's retirement (Items 5.02, 5.07)",
    "0001193125-14-196163": "a notes offering (Item 8.01)",
    "0001413329-14-000041": "directors' elections and a by-law amendment (Items 5.02, 5.03)",
    "0001193125-14-405209": "a notes offering (Item 8.01)",
    "0001413329-14-000052": "the chairman's retirement from employment and a by-law amendment (Items 5.02, 5.03)",
    "0001193125-15-024725": "a credit agreement extended (Items 1.01, 2.03)",
    "0001413329-15-000009": "officers' compensation (Item 5.02)",
    "0001413329-15-000019": "a director's retirement and a by-law amendment (Items 5.02, 5.03)",
    "0001413329-15-000026": "an officer's arrangement (Item 5.02)",
    "0001413329-15-000035": "the annual meeting's votes (Item 5.07)",
    "0001413329-15-000047": "an officer's early retirement (Item 5.02)",
    "0001193125-15-285916": "a notes offering (Item 8.01)",
    "0001413329-15-000053": "a by-law amendment for proxy access (Item 5.03)",
    "0001193125-15-337340": "a credit agreement (Items 1.01, 1.02, 2.03)",
    "0001193125-16-441581": "a credit agreement amended and extended (Items 1.01, 2.03)",
    "0001413329-16-000072": "officers' compensation (Item 5.02)",
    "0001193125-16-477380": "a notes offering (Item 8.01)",
    "0001413329-16-000085": "the annual meeting's votes (Item 5.07)",
    "0001193125-16-583336": "a notes offering (Item 8.01)",
    "0001193125-16-584988": "a notes offering (Item 8.01)",
    "0001193125-16-697917": "a credit agreement extended (Items 1.01, 2.03)",
    "0001413329-16-000110": "a director's election and a by-law amendment (Items 5.02, 5.03)",
    "0001193125-17-023055": "a credit agreement extended (Items 1.01, 2.03)",
    "0001413329-17-000011": "officers' compensation (Item 5.02)",
    "0001193125-17-050007": "a notes offering (Item 8.01)",
    "0001413329-17-000029": "the annual meeting's votes and the compensation plans it approved (Items 5.02, 5.07)",
    "0001193125-17-260865": "a notes offering (Item 8.01)",
    "0001193125-17-271735": "a credit agreement extended (Items 1.01, 2.03)",
    "0001413329-17-000047": "officers' appointments and a by-law amendment (Items 5.02, 5.03)",
    "0001193125-17-330465": "a notes offering (Item 8.01)",
    "0001193125-17-336780": "a notes offering (Item 8.01)",
    "0001413329-17-000057": "an officer's arrangement, amended (Item 5.02, 8-K/A)"}
for r in sorted(FILINGS.values(), key=lambda r: (r[1], r[3])):
    if not (START <= r[0] <= CUT and r[2].startswith("8-K")) or r[3] in READ:
        continue
    assert r[3] in WHY, (r[3], r[0], "an 8-K not yet read")
    day, filed = published(r[3])
    adds_nothing.append({"accession": r[3], "published": day, "filed": filed, "why": WHY[r[3]]})
assert set(WHY) == {x["accession"] for x in adds_nothing}

# ── the live themes read on the filings: CLOUD (from 2012-10-30), ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and
#    ENERGY_TRANSITION (2015-12-12), each on every 10-K of the range (the reading of the latest 10-K public on a date stands) ─────────
CLIMATE = ("Government mandated prices, production control programs, shifts in crops driven by economic conditions and the impact of "
           "climate change may increase the cost or reduce the quality of the tobacco and other agricultural products used to manufacture "
           "our products.")
ECOM16 = ("Such programs include, but are not limited to, discounts, rebates, in-store display incentives, e-commerce, mobile and other "
          "digital platforms, adult consumer activation and promotion activities, as well as costs associated with adult consumer "
          "experience outlets and other adult consumer touchpoints and volume-based incentives.")
theme_reads = []
for v, fy in zip([x for x in vintages if x["kind"] == "10-K"], (2013, 2014, 2015, 2016)):
    K = path(TENK[fy], "10-K__*.rows.txt")
    ex = glob.glob(os.path.join(SP, "tenk", TENK[fy], "EX-13__*.rows.txt"))
    txt = (alltext(K) + " " + (alltext(ex[0]) if ex else "")).lower()
    tenk = f"the FY{fy} 10-K"
    assert "cloud" not in txt and "streaming" not in txt, fy
    clim = quote(K, CLIMATE)
    assert ("e-commerce" in txt) == (fy == 2016), fy
    ecom = (f"out of scope: a tobacco manufacturer, not a retailer or distributor, and "
            + (f"{tenk} names e-commerce only among its own marketing programs: '{quote(K, ECOM16)}'" if fy == 2016 else
               f"{tenk} does not contain the word 'e-commerce' (asserted)"))
    for theme, reading in [
            ("CLOUD", f"out of scope: an international tobacco company, and {tenk} does not contain the word 'cloud' (asserted)"),
            ("ECOMMERCE", ecom),
            ("STREAMING", f"out of scope: no pay-TV or media business, and {tenk} does not contain the word 'streaming' (asserted)"),
            ("ENERGY_TRANSITION", f"out of scope: PMI holds no oil, gas or coal reserves and no refining; {tenk}'s climate words are its "
                                  f"own leaf costs and footprint: '{clim}'")]:
        theme_reads.append({"theme": theme, "published": v["published"], "source": v["source"], "reading": reading})
theme_reads.sort(key=lambda x: x["published"])

# ── assemble: append, every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2017 by retro/generators/pm/gen_pm_1417.py (retro/README.md, \"PM 2014-2017\"): the Q4 2013 to "
                            "Q3 2017 releases, the audited-statements 8-Ks and the FY2013-FY2016 10-Ks, four numeric 8-K guide revisions, the "
                            "dividends, the repurchase texts and the theme readings, appended; every 2008-2013 fact unchanged.")
F["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
F["history_vintages"] = BASE["history_vintages"] + vintages
F["prints"] = BASE["prints"] + prints
F["guide_words"] = BASE["guide_words"] + guide_words
F["dividends"] = BASE["dividends"] + dividends
F["adds_nothing"] = BASE["adds_nothing"] + adds_nothing
F["guides"] = BASE["guides"] + guides
F["buyback_programs"] = BASE["buyback_programs"] + buyback_programs
F["theme_reads"] = BASE["theme_reads"] + theme_reads
for k in ("history_vintages", "prints", "guide_words", "dividends", "guides", "buyback_programs", "theme_reads"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert base_of(F) == BASE0, "an earlier fact changed"
out = json.dumps(F, indent=1, ensure_ascii=False) + "\n"
if A.check:   # the committed sheet cut back to 2017 (later ranges append after it: PM 2018-2021 on)
    _c = copy.deepcopy(COMMITTED)
    _c["sources"] = {k: v for k, v in _c["sources"].items() if v["published"] <= CUT}
    for k in LISTS:
        _c[k] = [x for x in _c[k] if x["published"] <= CUT]
    _c["_doc"] = _c["_doc"].split(" Extended to 2021")[0]
    assert out == json.dumps(_c, indent=1, ensure_ascii=False) + "\n", "the committed sheet differs from the regenerated one"
    print("--check: the committed sheet is reproduced byte for byte")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
ck = os.path.join(SP, "checklist_pm_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{len(prints)} prints, {len(vintages)} vintages, {len(guides)} guides, {len(guide_words)} guide words, {len(dividends)} dividends, "
      f"{len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    print(pr["quarter"], pr["published"], {k: pr[k] for k in ("sales_pct", "sales_xc_pct", "vol_pct", "gross_margin_bp", "opex_gap_pp",
                                                              "op_margin_bp")}, pr["raw"]["dil_sh_m"], pr["guide"]["fy"], pr["guide"]["eps"],
          (pr["fy_actual"]["eps_gaap"], pr["fy_actual"]["one_off_test"]["items_m"]) if "fy_actual" in pr else "")
for v in vintages:
    print(v["source"], v["published"], v["kind"], v["eps_normalized"], v["diluted_shares_m"], v["fcf_b"])
