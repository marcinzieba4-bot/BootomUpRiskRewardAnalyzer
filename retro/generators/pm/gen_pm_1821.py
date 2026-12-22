#!/usr/bin/env python3
"""Extend retro/facts/PM.json (Philip Morris International Inc., CIK 1413329, NYSE: PM) with 2018-2021 from the company's own filings.

The 2008-2017 sheet (gen_pm.py, gen_pm_1013.py, gen_pm_1417.py) is the base: every earlier source, vintage, print, guide, dividend,
program, theme reading and the rule-T block are asserted unchanged, and this script only appends (retro/README.md, "PM 2018-2021"). As in
the earlier generators, every figure is read from its own labelled row under an anchored heading (the row string goes on the verbatim
checklist), every rate, margin and one-off test is computed here, never typed, every identity a statement carries is asserted, and every
quoted sentence is asserted word for word in its own filing. Only filings accepted on or before 2021-12-31 are read. Read: the sixteen
earnings releases from Q4 2017 to Q3 2021 (each statement of earnings, the net revenues currency schedule, the shipment volume table, the
EPS schedule's share counts, the Q4 releases' adjusted-EPS reconciliation of the year and the full-year forecast with its assumptions),
the FY2017-FY2020 10-Ks (Item 6, the statements, the EPS note; the business words, risk factor headings and the words the live themes
name), and every other 8-K of the range by its item text and exhibits (EPS forecast revisions, reaffirmations, the 2021 repurchase
program, the rest add nothing). From Q4 2017 no 8-K of audited statements accompanies the Q4 release, so each Q4 release's year extends
the vintage until the 10-K (the 2008 encoding, `fy_actual`).

From the Q1 2018 release the layout changes: the statement of earnings is a schedule of its own, revenues are 'Revenues including Excise
Taxes' with 'Net Revenues' net of them (ASC 606, retrospective), the pension cost components other than service cost are below operating
income (ASU 2017-07, the year-ago columns as each release recasts them), the quarter's cells stand left of the row label and the year to
date's right of it, and the currency is the 'Total PMI' row of the net revenues currency schedule.

    python3 retro/tools/edgar.py index 1413329 DIR
    python3 retro/tools/edgar.py fetch 1413329 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K
    python3 -I retro/generators/pm/gen_pm_1821.py --filings DIR                         # appends to retro/facts/PM.json
    python3 -I retro/generators/pm/gen_pm_1821.py --filings DIR --check                 # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py DIR/checklist_pm_1821.json

Later ranges (2022-2026) append with their own generator, asserting this sheet's facts unchanged.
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
START, CUT = "2018-01-01", "2021-12-31"
ET = ZoneInfo("America/New_York")
CIK = 1413329
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "dividends", "no_dividend", "adds_nothing", "guides",
         "buyback_programs", "theme_reads")


def base_of(f):
    """The 2008-2017 part of a sheet: every fact published before 2018."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        b[k] = [x for x in b[k] if x["published"] < START]
    b["_doc"] = b["_doc"].split(" Extended to 2021")[0]
    return b


def cut_at(f, cut):
    """The sheet as it stood at the end of a later range (for --check: later ranges append after it)."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= cut}
    for k in LISTS:
        b[k] = [x for x in b[k] if x["published"] <= cut]
    b["_doc"] = b["_doc"].split(" Extended to 2026")[0]
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2018-2021: run with --check"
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


FOOT = re.compile(r"\s*\((?:\d|Notes? [\d, &]+)\)$")   # a footnote marker, or the 10-K statements' "(Note 11)"


def row(p, labels, start=0, n=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels`, as numbers; the row goes on the checklist."""
    labels = (labels,) if isinstance(labels, str) else labels
    low = {x.lower() for x in labels}
    ls = lines(p)
    for i in range(start, stop or len(ls)):
        x = ls[i]
        if FOOT.sub("", x.split("|")[0].strip()).lower() in low:
            v = cells(x)
            assert n is None or len(v) >= n, (p, labels, v)
            CHECK.setdefault(p, []).append(x)
            return v
    raise AssertionError((p, labels, start))


def mrow(p, labels, start=0, stop=None):
    """From the Q1 2018 layout: the first row from line `start` with a cell equal to one of `labels` (case aside); the numeric cells
    left of the label (the quarter, in the Q2-Q4 releases) and right of it (the year or year to date; the quarter in a Q1 release)."""
    labels = (labels,) if isinstance(labels, str) else labels
    low = {x.lower() for x in labels}
    ls = lines(p)
    for i in range(start, stop or len(ls)):
        parts = [c.strip() for c in ls[i].split("|")]
        for k, c in enumerate(parts):
            if FOOT.sub("", c).lower() in low:
                CHECK.setdefault(p, []).append(ls[i])
                return cells("x|" + "|".join(parts[:k])), cells("x|" + "|".join(parts[k + 1:])), parts[k + 1:], i
    raise AssertionError((p, labels, start))


def pcts(parts):
    """The percentage cells of a row's parts, a negative split as '(0.8 | )%' read whole, '(3.5)%' too."""
    out = []
    for k, c in enumerate(parts):
        nxt = parts[k + 1] if k + 1 < len(parts) else ""
        try:
            if c.startswith("(") and nxt.startswith(")") and nxt.endswith("%"):
                out.append(-float(c.strip("(")))
            elif c.endswith("%") and not c.startswith(")"):
                out.append(-float(c.strip("()%")) if c.startswith("(") else float(c.rstrip("%")))
        except ValueError:
            out.append(None)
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
assert _sid[0] == 97, _sid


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
RELEASES = [("Q4 2017", "0001413329-18-000003"), ("Q1 2018", "0001413329-18-000020"), ("Q2 2018", "0001413329-18-000036"),
            ("Q3 2018", "0001413329-18-000050"), ("Q4 2018", "0001413329-19-000005"), ("Q1 2019", "0001413329-19-000029"),
            ("Q2 2019", "0001413329-19-000051"), ("Q3 2019", "0001413329-19-000066"), ("Q4 2019", "0001413329-20-000004"),
            ("Q1 2020", "0001413329-20-000029"), ("Q2 2020", "0001413329-20-000049"), ("Q3 2020", "0001413329-20-000059"),
            ("Q4 2020", "0001413329-21-000003"), ("Q1 2021", "0001413329-21-000020"), ("Q2 2021", "0001413329-21-000055"),
            ("Q3 2021", "0001413329-21-000086")]
TENK = {2017: "0001413329-18-000007", 2018: "0001413329-19-000007", 2019: "0001413329-20-000007", 2020: "0001413329-21-000007"}
# the conference call of each release (the Q4 2018 and Q4 2020 releases were filed during the session, the rest before the open)
CALLS = {"Q4 2018": "1:00 p", "Q4 2020": "10:30 a"}


def year_first(p, i):
    """Whether the table headed at line i puts the full year before the fourth quarter (its column header says which)."""
    h = next(x for x in lines(p)[i:i + 4] if "Full-Year" in x and "Fourth-Quarter" in x)
    CHECK.setdefault(p, []).append(h)
    return h.index("Full-Year") < h.index("Fourth-Quarter")


SH_LABELS = ("Weighted-average shares for diluted EPS", "Weighted average shares for diluted EPS")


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


# ── the Q4 2017 release: the 2014-2017 layout (gen_pm_1417.py's readers) ─────────────────────────────────────────────────────────
def statement_old(p, start):
    g = lambda lab: row(p, lab, start, 2)
    nr, cos, gp = g("Net revenues"), g("Cost of sales"), g("Gross profit")
    ex = g(("Excise taxes on products(1)", "Excise taxes on products"))
    mar = g("Marketing, administration and research costs")
    oi = g("Operating income")
    io = find(p, lambda x: FOOT.sub("", x.split("|")[0].strip()).lower() == "operating income", start)
    k = find(p, lambda x: "General corporate expenses (included in marketing, administration and research costs above)" in x, io)
    CHECK.setdefault(p, []).append(lines(p)[k])
    pti = g("Earnings before income taxes")
    tax, ni, eps = g("Provision for income taxes"), g("Net earnings attributable to PMI"), g("Diluted earnings per share")
    for k in range(2):
        assert abs(nr[k] - cos[k] - ex[k] - gp[k]) < 0.5, (p, k)
    return dict(nr=nr, ex=ex, gp=gp, cos=cos, opex=mar, oi=oi, pti=pti, tax=tax, ni=ni, eps=eps)


def q4_2017(p, sid, pr):
    """The Q4 2017 release's quarter, year, special items and segments, read as gen_pm_1417.py reads the Q4 2016 release."""
    ls = lines(p)
    i1 = find(p, lambda x: x == "Schedule 1")
    assert ls[i1 + 3].startswith("Condensed Statements of Earnings") and "For the Quarters Ended" in ls[i1 + 4]
    st = statement_old(p, i1)
    iy = next(i for i in range(len(ls) - 1) if ls[i] == "Condensed Statements of Earnings" and ls[i + 1].startswith("For the Years Ended"))
    sty = statement_old(p, iy)
    ish = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS, i1)
    sh = row(p, SH_LABELS, ish, 2)[0]
    iys = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS, iy)
    shy = row(p, SH_LABELS, iys, 2)
    i8 = max(j for j in range(iy, iys) if ls[j].startswith("Special Items:"))
    cur, pri = {}, {}
    for j in range(i8 + 1, iys):
        x = ls[j]
        lab = x.split("|")[0].strip()
        if lab.startswith("Currency") or lab.startswith("Subtotal"):
            break
        m = re.match(r"^(\d{4}) (.+)$", lab)
        if not m:
            continue
        v = cells(x)[0]
        CHECK.setdefault(p, []).append(x)
        if not v:
            continue
        if int(m.group(1)) == 2017:
            cur[m.group(2)] = -v
        else:
            assert int(m.group(1)) == 2016
            pri[m.group(2)] = v
    hdr = next(ls[j] for j in range(i8 - 12, i8) if "E.P.S." in ls[j])
    assert "Net" not in hdr   # per share only (from the Q4 2011 release)
    CHECK.setdefault(p, []).append(hdr)
    cur = {k_: round(v_ * shy[0], 1) for k_, v_ in cur.items()}
    pri = {k_: round(v_ * shy[1], 1) for k_, v_ in pri.items()}
    return st, sty, sh, shy, cur, pri


# ── from the Q1 2018 release ────────────────────────────────────────────────────────────────────────────────────────────────────
def statement_new(p, q):
    """The statement of earnings schedule: (quarter, prior quarter) and, in Q2-Q4, (year to date, prior)."""
    i = find(p, lambda x: x == "Condensed Statements of Earnings")
    out_q, out_y = {}, {}
    for key, labs in [("nr", "Revenues including Excise Taxes"), ("ex", "Excise Taxes on products"), ("nrx", "Net Revenues"),
                      ("cos", "Cost of sales"), ("gp", "Gross profit"), ("opex", "Marketing, administration and research costs"),
                      ("oi", "Operating Income"), ("pti", "Earnings before income taxes"), ("tax", "Provision for income taxes"),
                      ("ni", "Net Earnings attributable to PMI"), ("eps", "Diluted Earnings Per Share")]:
        left, right, _, _ = mrow(p, labs, i)
        if q == 1:
            assert not left, (p, labs)
            out_q[key] = right[:2]
        else:
            out_q[key], out_y[key] = left[:2], right[:2]
    assert not any(lines(p)[k].startswith("General corporate expenses") for k in range(i, i + 40))
    for st in (out_q, out_y) if q > 1 else (out_q,):
        for k in range(2):
            assert abs(st["nr"][k] - st["ex"][k] - st["nrx"][k]) < 0.5 and abs(st["nrx"][k] - st["cos"][k] - st["gp"][k]) < 0.5, (p, k)
    return out_q, out_y


def fx_schedule(p, period):
    """The 'Total PMI' row of the net revenues currency schedule for the period ('Quarters Ended' or 'Years Ended')."""
    h = find(p, lambda x: x.startswith("NetRevenues | Currency") and period in x)
    left, right, rparts, k = mrow(p, "Total PMI", h)
    return h, k, left, right, rparts


def year_groups(p, nrx_y):
    """The year's net revenues by region: the six region rows before the year schedule's 'Total PMI' (the 'PMI' block)."""
    h, k, left, right, _ = fx_schedule(p, "Years Ended")
    assert left[0] == nrx_y, (p, left, nrx_y)
    rows = []
    for j in range(h + 1, k):
        parts = [c.strip() for c in lines(p)[j].split("|")]
        lab = next((c for c in parts if c and re.match(r"^[A-Za-z]", c)), None)
        if lab and not lab.startswith("Total") and len(cells("x|" + lines(p)[j])) >= 5 and lab not in ("Combustible Products", "PMI"):
            rows.append((j, lab))
    rows = rows[-6:]
    segs = []
    for j, lab in rows:
        l_, r_, _, _ = mrow(p, lab, j, j + 1)
        segs.append([lab, l_[0], pct(r_[0], l_[0])])
    assert len({s[0] for s in segs}) == 6 and abs(sum(s[1] for s in segs) - nrx_y) <= 3, (p, segs)
    return segs


def volume(p, q):
    """The cigarettes' 'Total PMI' row (the frozen volume signal) and the cigarettes and heated tobacco units together (display)."""
    iv = find(p, lambda x: x.startswith("PMI Shipment Volume by Region"))
    ic = find(p, lambda x: x == "Cigarettes", iv)
    ih = find(p, lambda x: x == "Heated Tobacco Units", ic)
    ib = find(p, lambda x: x == "Cigarettes and Heated Tobacco Units", ih)
    assert ic <= iv + 3 and find(p, lambda x: x.startswith("Total PMI"), ic) < ih, p
    vol = row(p, "Total PMI", ic, 2)
    vol_all = row(p, "Total PMI", ib, 2)
    vol_y = None
    if q == 4:
        yf = year_first(p, iv)
        vol_y, vol = (vol[:2], vol[2:4]) if yf else (vol[2:4], vol[:2])
        vol_all = vol_all[2:4] if yf else vol_all[:2]
    return vol[:2], vol_all[:2], vol_y


EPS_RX = re.compile(r"(?:reported diluted (?:earnings per share|EPS) (?:forecast|guidance))[^$]{0,60}?"
                    r"(?:(?:in a |to a |a )range of \$([\d.]+) to \$([\d.]+)|(at least) \$([\d.]+)|(approximately|around) \$([\d.]+))",
                    re.I)
REV_RX = re.compile(r"net revenue (?:growth|decline)[^%;]*? of (approximately |at least |over |more than )?([\d.]+)%(?: to ([\d.]+)%)?", re.I)
BULLET = lambda x: re.sub(r"^•\s*\|?\s*", "", x)


def eps_fields(text, m):
    """A forecast's EPS figures: a range, a point ('approximately', 'around') or a one-sided bound ('at least': no field)."""
    if m.group(1):
        return {"eps": [float(m.group(1)), float(m.group(2))]}
    if m.group(5):
        v = float(m.group(6))
        return {"eps": [v, v], "eps_point": True}
    return {"eps": None, "eps_bound": text}


def rev_fields(s):
    """A forecast's net revenue assumption: a range or a point is a field (method r2's BASE input); a bound or words is text."""
    m = REV_RX.search(s)
    if m and (m.group(1) or "").strip() in ("approximately", ""):
        lo = float(m.group(2))
        hi = float(m.group(3)) if m.group(3) else lo
        return {"rev_growth": [lo, hi], "rev_quote": s}
    return {"revenue_words": s}


def guide(p, quarter, fy):
    """The release's fiscal-year reported diluted EPS forecast and its net revenue assumption (the first bullet of the forecast's
    assumptions that names net revenue growth or decline, up to 'This forecast excludes'), or the Q1 2020 release's withdrawal."""
    ls = lines(p)
    g = {"fy": fy, "basis": "reported", "quotes": []}
    wd = [k for k in range(12, len(ls)) if "is therefore withdrawing its 2020 reported diluted EPS forecast" in ls[k]]
    if wd:
        s = re.search(r"PMI is therefore withdrawing its 2020 reported diluted EPS forecast of at least \$5\.50, originally provided on "
                      r"February 6, 2020\.", ls[wd[0]]).group(0)
        g.update(eps=None, withdrawn=quote(p, s))
        g["quotes"].append(s)
        return g
    j = next(k for k in range(12, len(ls)) if EPS_RX.search(ls[k]) and not ls[k].isupper() and "withdrew" not in ls[k])
    x = BULLET(ls[j])
    m = EPS_RX.search(x)
    head = x[:m.end()]
    yrs = re.findall(r"\b(20\d\d) full-year", head) + re.findall(r"full-year (20\d\d)", head)
    assert all(int(y) == fy for y in yrs), (quarter, yrs, fy)
    g.update(eps_fields(quote(p, head), m))
    g["quotes"].append(head)
    stop = find(p, lambda y: y.startswith("This forecast excludes") or BULLET(y).startswith("This forecast excludes"), j)
    for k in range(j + 1, stop):
        y = BULLET(ls[k])
        if re.search(r"net revenue (?:growth|decline)", y, re.I) and not y.startswith(("\"", "“")):
            s = y.rstrip(";").rstrip()
            s = re.sub(r";? and$", "", s)
            quote(p, s)
            g.update(rev_fields(s))
            break
    return g


prints = []
for quarter, acc in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    sid, day = source(acc, p, f"Philip Morris International Inc. {quarter} earnings release (8-K, exhibit 99.1)")
    fy, q = int(quarter[-4:]), int(quarter[1])
    vol, vol_all, vol_y = volume(p, q)
    if quarter == "Q4 2017":
        st, sty, sh, shy, cur, pri = q4_2017(p, sid, None)
        i2 = find(p, lambda x: x == "Schedule 2")
        k = find(p, lambda x: x.startswith("Variance | Currency"), i2)
        CHECK.setdefault(p, []).append(lines(p)[k])
        fx = cells(lines(p)[k].replace("Variance | Currency", "Variance"))[-1]
        k2 = find(p, lambda x: x.startswith("Variance excluding Currency (%)"), i2)
        CHECK.setdefault(p, []).append(lines(p)[k2])
        stated = pcts([c.strip() for c in lines(p)[k2].split("|")[1:]])[-1]
        nrxy = [sty["nr"][k_] - sty["ex"][k_] for k_ in range(2)]
        # the year's segments: the release's opening 'PMI Net Revenues' table (full-year columns)
        ig = find(p, lambda x: x.startswith("PMI Net Revenues") and "| Fourth-Quarter | Full-Year" in x)
        ig2 = find(p, lambda x: x == "Combustible Products and RRPs", ig)   # the block of both (combustibles and RRPs come first)
        it = find(p, lambda x: x.startswith("Total PMI"), ig2)
        segs = []
        CHECK.setdefault(p, []).append(lines(p)[ig2])
        for j in range(ig2 + 1, it + 1):
            x = lines(p)[j]
            v = cells(x)
            if len(v) >= 4:
                CHECK.setdefault(p, []).append(x)
                v = v[:2] if year_first(p, ig) else v[2:4]
                segs.append([x.split("|")[0].strip(), v[0], pct(v[1], v[0])])
        assert segs[-1][0] == "Total PMI" and segs[-1][1] == nrxy[0], segs
        segs = segs[:-1]
        basis_items = "the reconciliation's per-share items times the year's diluted shares (millions, after tax)"
    else:
        st, sty = statement_new(p, q)
        h, kq, left, right, rparts = fx_schedule(p, "Quarters Ended")
        assert left[0] == st["nrx"][0] and right[0] == st["nrx"][1], (quarter, left, right)
        fx = left[1]
        stated = [v for v in pcts(rparts) if v is not None][1]
        i1 = find(p, lambda x: x == "Schedule 1")
        l_, r_, _, _ = mrow(p, SH_LABELS, i1)
        sh = r_[0] if q == 1 else l_[0]
        if q == 4:
            shy = r_[:2]
            nrxy = sty["nrx"]
            # the year's items: Schedule 2's adjusted-EPS reconciliation (per share, charges positive), at each year's diluted shares
            i2 = find(p, lambda x: x == "Schedule 2")
            ja = find(p, lambda x: "Adjusted Diluted EPS" in [c.strip() for c in x.split("|")], i2)
            jr = max(k_ for k_ in range(i2, ja) if "Reported Diluted EPS" in [c.strip() for c in lines(p)[k_].split("|")])
            l0, r0, _, _ = mrow(p, "Reported Diluted EPS", jr, jr + 1)
            assert r0[:2] == sty["eps"], (quarter, r0, sty["eps"])
            cur, pri = {}, {}
            for j in range(jr + 1, ja):
                parts = [c.strip() for c in lines(p)[j].split("|")]
                lab = next(c for c in parts if c and re.match(r"^[A-Za-z]", c))
                l1, r1, _, _ = mrow(p, lab, j, j + 1)
                if r1[0]:
                    cur[lab.lower()] = round(r1[0] * shy[0], 1)
                if len(r1) > 1 and r1[1]:
                    pri[lab.lower()] = round(r1[1] * shy[1], 1)
            segs = year_groups(p, nrxy[0])
            basis_items = ("the adjusted diluted EPS reconciliation's per-share items (Schedule 2) times the year's diluted shares "
                           "(millions, after tax)")
    d = derive(st, vol, fx)
    _u = ((st["nr"][0] - st["ex"][0] - fx) / (st["nr"][1] - st["ex"][1]) - 1) * 100
    assert abs(d["sales_xc_pct"] - stated) < 0.051 or abs(_u - stated) <= 0.0501, (quarter, d["sales_xc_pct"], stated)
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": None,
          "raw": {**rawd(st, vol, fx, sh), "vol_cig_htu_m": vol_all[0], "vol_cig_htu_prior_m": vol_all[1]},
          **d,
          "xc_note": f"excluding currency as the release's currency schedule states it ({d['sales_xc_pct']:+.1f}%)",
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": guide(p, quarter, fy + (1 if q == 4 else 0))}
    call = re.search(r"webcast at (\d+:\d\d [ap])\.m\.,? Eastern Time", alltext(p)).group(1)
    assert call == CALLS.get(quarter, "9:00 a"), (quarter, call)
    assert ("during the session" if quarter in CALLS else "before the open") in SOURCES[sid]["filed"], (quarter, SOURCES[sid]["filed"])
    pr["release_time"] = SOURCES[sid]["filed"] + f"; the conference call at {call}.m. Eastern Time"
    if q == 4:
        pr["fy_actual"] = {"fy": fy, "eps_gaap": sty["eps"][0], "revenue_m": nrxy[0], "revenue_prior_m": nrxy[1],
                           "diluted_shares_m": shy[0], "pretax_m": sty["pti"][0], "net_income_m": sty["ni"][0], "op_m": sty["oi"][0],
                           "revenue_usd_b": round(nrxy[0] / 1000, 4), "pretax_margin": round(sty["pti"][0] / nrxy[0] * 100, 2),
                           "op_margin": round(sty["oi"][0] / nrxy[0] * 100, 2), "sales_growth": pct(nrxy[1], nrxy[0]),
                           "tax_rate": round(sty["tax"][0] / sty["pti"][0], 4), "fcf_note": "the release prints no cash flow statement",
                           "groups": segs, "vol_year_m": vol_y, "items_basis": basis_items,
                           "one_off_test": one_off(fy, sty["ni"][0], sty["eps"][0], cur, sid),
                           "prior_year": {"fy": fy - 1, "eps_gaap": sty["eps"][1], "revenue_m": nrxy[1], "net_income_m": sty["ni"][1],
                                          "diluted_shares_m": shy[1], "one_off_test": one_off(fy - 1, sty["ni"][1], sty["eps"][1], pri, sid)}}
        assert pr["fy_actual"]["one_off_test"]["kept"] and pr["fy_actual"]["prior_year"]["one_off_test"]["kept"], quarter
    prints.append(pr)

# ── fiscal-year guides published outside the releases: revisions (a field: a range or a point; a bound is text) and words ────────
guides, guide_words = [], []
G8 = [
    ("0001413329-18-000012", "words", "8-K of 2018-02-21 (Item 7.01, CAGNY), exhibit 99.1",
     "The company reaffirms its 2018 reported diluted EPS guidance, announced on February 8, for 2018 full-year reported diluted earnings per share to be in a range of $5.20 to $5.35, versus $3.88 in 2017."),
    ("0001413329-18-000026", "revision", "8-K of 2018-05-09 (Item 7.01, the annual meeting), exhibit 99.1",
     "PMI revises its 2018 full-year reported diluted EPS guidance, for currency only, to a range of $5.15 to $5.30"),
    ("0001413329-18-000045", "revision", "8-K of 2018-09-27 (Item 7.01, the 2018 Investor Day), exhibit 99.1",
     "PMI revises and narrows, only for currency, including the impact of moving to highly inflationary accounting in Argentina, its 2018 full-year reported diluted EPS forecast to a range of $4.97 to $5.02"),
    ("0001413329-18-000056", "words", "8-K of 2018-11-13 (Item 7.01, the Morgan Stanley conference), exhibit 99.1",
     "PMI reaffirms its 2018 full-year reported diluted earnings per share forecast, provided with its third-quarter earnings results on October 18, to be in a range of $4.97 to $5.02"),
    ("0001413329-19-000020", "words", "8-K of 2019-02-20 (Item 7.01, CAGNY), exhibit 99.1",
     "The company reaffirms its 2019 reported diluted EPS guidance, announced on February 7, for 2019 full-year reported diluted earnings per share to be at least $5.37 versus $5.08 in 2018."),
    ("0001413329-19-000022", "revision", "8-K of 2019-03-04 (Item 7.01, the Canadian judgment), exhibit 99.1",
     "As a result of this charge, PMI today revises its full-year 2019 reported diluted earnings per share forecast to be at least $5.28"),
    ("0001413329-19-000026", "revision", "8-K of 2019-03-25 (Item 7.01, the deconsolidation of RBH), exhibit 99.1",
     "As a result of the deconsolidation of RBH, PMI today revises its full-year 2019 reported diluted earnings per share forecast to be at least $4.90"),
    ("0001413329-19-000036", "words", "8-K of 2019-05-01 (Item 7.01, the annual meeting), exhibit 99.1",
     "PMI reaffirms its 2019 full-year reported diluted EPS guidance, provided on April 18, 2019, of at least $4.87 versus $5.08 in 2018."),
    ("0001413329-19-000073", "revision", "8-K of 2019-11-04 (Items 2.05, 7.01, restructuring in Germany), exhibit 99.1",
     "PMI revises its full-year 2019 reported diluted EPS forecast to be at least $4.53"),
    ("0001413329-19-000075", "revision", "8-K of 2019-12-03 (Item 7.01, the Morgan Stanley conference), exhibit 99.1",
     "PMI revises its full-year 2019 reported diluted EPS forecast to approximately $4.55"),
    ("0001413329-20-000013", "words", "8-K of 2020-02-19 (Item 7.01, CAGNY), exhibit 99.1",
     "The company reaffirms its 2020 reported diluted EPS guidance, announced on February 6th, for 2020 full-year reported diluted EPS to be at least $5.50 versus $4.61 in 2019."),
    ("0001413329-20-000055", "revision", "8-K of 2020-09-10 (Item 7.01, the Barclays conference), exhibit 99.1",
     "PMI revises and narrows its 2020 full-year reported diluted EPS forecast to a range of $4.92 to $4.99"),
    ("0001413329-20-000068", "revision", "8-K of 2020-12-02 (Item 7.01, the Morgan Stanley conference), exhibit 99.1",
     "PMI revises its full-year 2020 reported diluted EPS forecast to be around $5.08"),
    ("0001413329-21-000012", "words", "8-K of 2021-02-10 (Item 7.01, the 2021 Investor Day), exhibit 99.1",
     "PMI reaffirms its 2021 full-year reported diluted EPS forecast, provided on February 4th, to be in a range of $5.90 to $6.00"),
    ("0001413329-21-000034", "words_adjusted", "8-K of 2021-06-08 (Item 7.01, the Deutsche Bank conference), exhibit 99.1",
     "PMI reaffirms its full-year adjusted diluted EPS forecast, provided on April 20, 2021, to be in a range of $5.95 to $6.05"),
    ("0001413329-21-000075", "words", "8-K of 2021-09-08 (Item 7.01, the Barclays conference), exhibit 99.1",
     "PMI reaffirms its full-year reported diluted EPS forecast range of $5.76 to $5.86"),
    ("0001413329-21-000094", "revision", "8-K of 2021-12-01 (Item 7.01, the Morgan Stanley conference), exhibit 99.1",
     "PMI revises its full-year reported diluted EPS forecast, for currency only, to a range of $5.74 to $5.79")]
# the 2018 Investor Day also revises the net revenue assumption (the only 8-K of the range that changes it; the others restate the
# assumption in force)
REV8 = {"0001413329-18-000045": "Currency-neutral net revenue growth of approximately 3%, compared to the previously communicated range of "
                                "approximately 3% to 4%, primarily reflecting the move to highly inflationary accounting in Argentina "
                                "resulting in the treatment of the U.S. dollar as the functional currency of the company’s Argentinian affiliates"}
for acc, kind, title, text in G8:
    docs = sorted(glob.glob(os.path.join(SP, "eightk", acc, "*.rows.txt")))
    hits = [dd for dd in docs if norm(text) in alltext(dd)]
    assert hits, (acc, text[:60])
    p = next((dd for dd in hits if "/EX-99" in dd), hits[0])
    sid, day = source(acc, p, "Philip Morris International Inc. " + title)
    fy = int(day[:4])
    yrs = re.findall(r"\b(20\d\d) (?:full-year|reported)", text) + re.findall(r"full-year (20\d\d)", text)
    assert all(int(y) == fy for y in yrs), (acc, yrs)
    if kind == "revision":
        m = EPS_RX.search(text)
        g = {"published": day, "source": sid, "fy": fy, "basis": "reported", "quotes": [quote(p, text)], **eps_fields(text, m)}
        if acc in REV8:
            g.update(rev_fields(quote(p, REV8[acc])))
        guides.append(g)
    else:
        w = {"published": day, "source": sid, "fy": fy, "quote": quote(p, text)}
        if kind == "words_adjusted":
            w["note"] = "the company's adjusted diluted EPS forecast (the reported range in force stands)"
        guide_words.append(w)


def in_force(day, fy):
    """The latest print's or 8-K revision's EPS guide public before a date."""
    cand = [(x["published"], x["guide"]) for x in prints if x["published"] < day and x["guide"]["fy"] == fy]
    cand += [(x["published"], x) for x in guides if x["published"] < day and x["fy"] == fy]
    return max(cand, key=lambda c: c[0])[1]


for w in guide_words:
    if w.get("note"):
        continue
    g = in_force(w["published"], w["fy"])
    want = f"${g['eps'][0]:.2f} to ${g['eps'][1]:.2f}" if g["eps"] else re.search(r"at least \$[\d.]+", g["eps_bound"]).group(0)
    assert want in w["quote"], (w["published"], want)

# ── dividends: each rate from the first filing that states it as declared (the Q3 releases: each increase came in September) ─────
dividends = []
DIVQ = {"Q3 2018": (1.14, r"During the quarter, PMI declared a regular quarterly dividend of \$1\.14, representing an annualized rate of \$4\.56 per common share\."),
        "Q3 2019": (1.17, r"Increased the regular quarterly dividend by 2\.6% to an annualized rate of \$4\.68 per common share"),
        "Q3 2020": (1.20, r"Increased the regular quarterly dividend per share by 2\.6% to an annualized rate of \$4\.80"),
        "Q3 2021": (1.25, r"Increased its regular quarterly dividend by 4\.2% to an annualized rate of \$5\.00 per common share")}
for quarter, (rate, pat) in DIVQ.items():
    pr = next(x for x in prints if x["quarter"] == quarter)
    p = path(dict(RELEASES)[quarter], "EX-99.1__*.rows.txt")
    m = re.search(pat, alltext(p))
    assert m, quarter
    dividends.append({"published": pr["published"], "source": pr["source"], "quarterly": rate, "annual": round(rate * 4, 2),
                      "quote": quote(p, m.group(0).strip()), "note": f"an annualized rate of ${rate * 4:.2f}"})

# ── share repurchases: text in the model (the BASE buyback term is the diluted share counts) ─────────────────────────────────────
buyback_programs = []
for quarter, pat, text in [
        ("Q4 2017", r"No share repurchases\.", "no share repurchases in the 2018 forecast"),
        ("Q4 2018", r"No share repurchases\.", "no share repurchases in the 2019 forecast"),
        ("Q4 2019", r"No share repurchases\.", "no share repurchases in the 2020 forecast"),
        ("Q4 2020", r"No share repurchases; and", "no share repurchases in the 2021 forecast")]:
    pr = next(x for x in prints if x["quarter"] == quarter)
    p = path(dict(RELEASES)[quarter], "EX-99.1__*.rows.txt")
    m = re.search(pat, alltext(p))
    assert m, quarter
    buyback_programs.append({"published": pr["published"], "source": pr["source"], "text": text, "quote": quote(p, m.group(0))})
_acc = "0001413329-21-000039"
_p = path(_acc, "EX-99.1__*.rows.txt")
_s = ("The Board of Directors of Philip Morris International Inc. (NYSE: PM) today authorized a new share repurchase program of up to $7 "
      "billion, with target spending of $5 to $7 billion over a three-year period expected to commence after the company’s second-quarter "
      "2021 earnings call.")
_bsid, _day = source(_acc, _p, "Philip Morris International Inc. 8-K of 2021-06-11 (Item 8.01, the share repurchase program and the "
                              "quarterly dividend), exhibit 99.1")
buyback_programs.append({"published": _day, "source": _bsid, "quote": quote(_p, _s),
                         "text": "a three-year share repurchase program of up to $7 billion (target spending $5 to $7 billion) from the third quarter of 2021"})
buyback_programs.sort(key=lambda x: x["published"])

# ── the history vintages: the FY2017-FY2020 10-Ks (Item 6's five years; the statements for the latest year's pre-tax income and tax) ──
BUSINESS = {2017: r"Our subsidiaries and affiliates and their licensees are engaged in[^.]*\.",
            2018: r"We are a leading international tobacco company engaged in[^.]*\."}
CHALLENGE = r"We may be unable to anticipate changes in (?:adult )?consumer preferences[^.]*\."
COMPETITION = ("We face intense competition, and our failure to compete effectively could have a material adverse effect on our "
               "profitability and results of operations.")
REG = re.compile(r"Our business faces significant governmental action aimed at increasing regulatory requirements with the goal of "
                 r"(?:reducing or )?preventing the use of tobacco products\.")
vintages = []
prev = BASE["history_vintages"][-1]


def eps_note_shares(p, n):
    i = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS)
    return row(p, SH_LABELS, i, n)


def vintage(fy, prev):
    acc = TENK[fy]
    p = path(acc, "10-K__*.rows.txt")
    sid, day = source(acc, p, f"Philip Morris International Inc. Form 10-K for fiscal {fy} (Item 6. Selected Financial Data; Item 8)")
    i0 = max(i for i, x in enumerate(lines(p)) if re.match(r"^Item 6\. Selected Financial Data\.?$", x))
    hdr = lines(p)[i0 + 2]
    ys = [int(re.match(r"(\d{4})", c.strip()).group(1)) for c in hdr.split("|")]
    assert ys == [fy - k for k in range(5)], (fy, hdr)
    CHECK.setdefault(p, []).append(hdr)
    g = lambda lab, n=5, st=i0: dict(zip(ys, row(p, lab, st, n)))
    if fy == 2017:   # the old layout: 'Net revenues' include excise taxes, and the summary carries every line
        nr, ex = g("Net revenues"), g("Excise taxes on products")
        nrx = {y: nr[y] - ex[y] for y in ys}
        oi, pti, tax = g("Operating income"), g("Earnings before income taxes"), g("Provision for income taxes")
        capex_i6 = abs(row(p, "Capital expenditures", i0, 5)[0])
    else:            # from FY2018: revenues including excise taxes, net revenues net of them; pre-tax income and tax from the statements
        gross, ex, nrx = g("Revenues including excise taxes"), g("Excise taxes on products"), g("Net revenues")
        assert all(abs(gross[y] - ex[y] - nrx[y]) < 0.5 for y in ys), fy
        oi = g("Operating income")
        ist = find(p, lambda x: x == "Consolidated Statements of Earnings", i0)
        pti = dict(zip(ys[:3], row(p, "Earnings before income taxes", ist, 3)))
        tax = dict(zip(ys[:3], row(p, "Provision for income taxes", ist, 3)))
        capex_i6 = None
    ni, eps = g("Net earnings attributable to PMI"), g("Diluted earnings per share")
    ic = find(p, lambda x: x.lower() == "consolidated statements of cash flows", i0 + 20)
    ocf = row(p, "Net cash provided by operating activities", ic, 3)[0]
    capex = abs(row(p, "Capital expenditures", ic, 3)[0])
    assert capex_i6 is None or capex_i6 == capex, fy
    shs = dict(zip(ys[:3], eps_note_shares(p, 3)))
    rel = next(x for x in prints if x["quarter"] == f"Q4 {fy}")
    a = rel["fy_actual"]
    assert eps[fy] == a["eps_gaap"] and ni[fy] == a["net_income_m"] and nrx[fy] == a["revenue_m"], fy
    assert eps[fy - 1] == a["prior_year"]["eps_gaap"] and shs[fy] == a["diluted_shares_m"], fy
    keep = {y: v for y, v in prev["periods"].items() if int(y) < min(ys)}
    periods = {**keep, **{str(y): {"issuer": "Philip Morris International Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12,
                                   "revenue_m": nrx[y], "net_income_m": ni[y], "eps_diluted": eps[y],
                                   "eps_basis": "GAAP diluted EPS (two-class method from 2009; before 2008 on the shares distributed by Altria)",
                                   "eps_pro_forma": None} for y in ys}}
    tenth = fy - 9
    periods = {k: v for k, v in periods.items() if int(k) >= tenth}
    for y in ys:   # every year the 10-K republishes is as the earlier vintages had it (EPS and net revenues: no restatement)
        if str(y) in prev["periods"]:
            assert prev["periods"][str(y)]["eps_diluted"] == eps[y] and prev["periods"][str(y)]["revenue_m"] == nrx[y], (fy, y)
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
    shares = {**{k: v for k, v in prev["diluted_shares_m"].items() if int(k) >= tenth}, **{str(y): s for y, s in shs.items()}}
    K = p
    txt = alltext(K)
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}", "periods": periods,
         "eps_basis": prev["eps_basis"],
         "carried_from": {k: prev.get("carried_from", {}).get(k, prev["source"]) for k in keep if int(k) >= tenth},
         "eps_normalized": {k: p_["eps_diluted"] for k, p_ in periods.items()}, "eps_excluded": {},
         "one_off_tests": tests,
         "revenue_usd_b": {k: round(p_["revenue_m"] / 1000, 4) for k, p_ in periods.items()},
         "diluted_shares_m": shares, "distributed_shares_m": {},
         "op_margin": {**{k: prev["op_margin"][k] for k in keep if int(k) >= tenth}, **{str(y): round(oi[y] / nrx[y] * 100, 2) for y in ys}},
         "prev_fy_op_margin": round(oi[fy] / nrx[fy] * 100, 2),
         "check_pretax_margin": round(pti[fy] / nrx[fy] * 100, 2), "check_year": fy,
         "tax_rate": round(tax[fy] / pti[fy], 4), "prev_fy_sales_growth": pct(nrx[fy - 1], nrx[fy]),
         "fcf_b": round((ocf - capex) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "groups": a["groups"], "groups_basis": f"{fy} net revenues excluding excise taxes by segment (the Q4 {fy} release)",
         "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it (two-class method from 2009; before 2008 on "
                           "the shares Altria distributed; " + ", ".join(sorted(k for k in keep if int(k) >= tenth)) + " carried from the "
                           "earlier vintages); every year kept by the one-off tests on the items the filings list"),
         "revenue_note": (f"net revenues excluding excise taxes, the FY{fy} 10-K for {min(ys)}-{fy}, earlier years carried; the ten fiscal "
                          "years to the latest one" + ("" if fy == 2017 else "; operating income from the FY2018 10-K on ASU 2017-07 "
                                                         "(pension costs other than service cost below it), as published")),
         "shares_note": "diluted weighted shares from 2008 (each filing's EPS note; the shares Altria distributed before it are not a count)",
         "business_quote": quote(K, re.search(BUSINESS[2017 if fy == 2017 else 2018], txt).group(0)),
         "competition_quote": quote(K, COMPETITION),
         "challenge_quote": quote(K, re.search(CHALLENGE, txt).group(0)),
         "regulation_quote": quote(K, REG.search(txt).group(0))}
    assert "cyclical" not in txt.lower(), fy
    v["cloud_words"] = "cloud" in txt.lower()
    return v


for fy in (2017, 2018, 2019, 2020):
    v = vintage(fy, prev)
    vintages.append(v)
    prev = v

# ── non-earnings 8-Ks that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────
adds_nothing = []
READ = {a for _, a in RELEASES} | {x for x in FILINGS if x.replace("-", "") in {s["url"].split("/")[-2] for s in SOURCES.values()}}
WHY = {
    "0001193125-18-023225": "a credit facility extended (Items 1.01, 2.03)",
    "0001413329-18-000009": "officers' equity awards (Item 5.02)",
    "0001413329-18-000015": ("the recast 2016-2017 quarterly schedules for the six segments, ASC 606 and ASU 2017-07 (Item 7.01): "
                             "unaudited supplemental information, 'not a restatement' of the 10-K; each 2018 release shows the year-ago "
                             "quarter on the new basis, read from it"),
    "0001413329-18-000018": "a by-law amendment (Item 5.03)",
    "0001413329-18-000028": "the annual meeting's votes (Item 5.07)",
    "0001413329-18-000047": "a director's retirement (Item 5.02)",
    "0001193125-19-020088": "a credit facility extended (Items 1.01, 2.03)",
    "0001413329-19-000017": "officers' equity awards (Item 5.02)",
    "0001413329-19-000024": "a by-law amendment (Item 5.03)",
    "0001193125-19-131398": "a notes offering (Item 8.01)",
    "0001413329-19-000038": "the annual meeting's votes (Item 5.07)",
    "0001413329-19-000043": "an officer's departure and its press release (Items 5.02, 7.01)",
    "0001193125-19-210974": "a notes offering (Item 8.01)",
    "0001413329-19-000059": "merger discussions with Altria Group, Inc. confirmed (Item 7.01): a possible deal is text",
    "0001413329-19-000062": "the merger discussions with Altria Group, Inc. ended (Item 7.01)",
    "0001193125-20-022719": "a credit facility amended and extended (Items 1.01, 2.03)",
    "0001193125-20-030787": "a credit agreement (Items 1.01, 1.02, 2.03)",
    "0001413329-20-000010": "officers' equity awards (Item 5.02)",
    "0001413329-20-000016": "a new chief financial officer (Items 5.02, 7.01)",
    "0001413329-20-000021": "directors' retirements and a by-law amendment (Items 5.02, 5.03)",
    "0001413329-20-000025": "a temporary suspension of the Bologna factory (Item 7.01)",
    "0001193125-20-129951": "a notes offering (Item 8.01)",
    "0001413329-20-000034": "an officer's departure (Item 5.02)",
    "0001413329-20-000036": "the annual meeting's votes (Item 5.07)",
    "0001413329-20-000044": ("a conference presentation (Item 7.01): the second quarter's EPS toward the upper end of its range, a quarter "
                             "guide (no field; the full-year forecast stays withdrawn)"),
    "0001413329-20-000046": "an officer's retirement (Items 5.02, 7.01)",
    "0001193125-20-283585": "a notes offering (Item 8.01)",
    "0001413329-20-000066": "an officer's arrangement (Item 5.02)",
    "0001413329-20-000071": "the chief executive officer's succession announced (Items 5.02, 7.01)",
    "0001193125-20-317646": "a notes redemption (Item 8.01)",
    "0001193125-21-025605": "a credit facility amended and extended (Items 1.01, 2.03)",
    "0001413329-21-000010": "officers' equity awards and a by-law amendment (Items 5.02, 5.03, 7.01)",
    "0001413329-21-000015": "a director's departure (Item 5.02)",
    "0001413329-21-000027": "the annual meeting's votes and the chief executive officer's transition (Items 5.07, 7.01, 8.01)",
    "0001413329-21-000045": "an officer's retirement (Item 5.02)",
    "0001413329-21-000048": "the relocation of the corporate headquarters (Items 7.01, 8.01)",
    "0001413329-21-000051": "an agreement to acquire Fertin Pharma (Items 1.01, 7.01): a pending deal is text",
    "0001413329-21-000053": "an agreed offer for Vectura Group plc (Item 7.01): a pending deal is text",
    "0001413329-21-000060": "the acquisition of OtiTopic (Item 7.01)",
    "0001413329-21-000062": "the tender offer for Vectura Group plc commenced (Item 7.01)",
    "0001413329-21-000065": "a tender offer announcement (Item 7.01)",
    "0001413329-21-000067": "a tender offer announcement (Item 7.01)",
    "0001413329-21-000070": "an officer's separation agreement (Item 5.02)",
    "0001413329-21-000073": "a financing framework published (Item 7.01)",
    "0001413329-21-000078": "the acquisition of Fertin Pharma completed and offer announcements (Items 2.01, 7.01): in the figures as published",
    "0001413329-21-000080": "a tender offer announcement (Item 7.01)",
    "0001193125-21-287277": "a credit agreement (Items 1.01, 1.02, 2.03, 7.01)",
    "0001413329-21-000082": "a tender offer announcement (Item 7.01)",
    "0001413329-21-000089": "organizational changes (Item 7.01)",
    "0001413329-21-000096": "a director's election and a press release (Items 5.02, 7.01)",
    "0001413329-21-000098": "a notes redemption (Item 8.01)"}
for r in sorted(FILINGS.values(), key=lambda r: (r[1], r[3])):
    if not (START <= r[0] <= CUT and r[2].startswith("8-K")) or r[3] in READ:
        continue
    assert r[3] in WHY, (r[3], r[0], "an 8-K not yet read")
    day, filed = published(r[3])
    adds_nothing.append({"accession": r[3], "published": day, "filed": filed, "why": WHY[r[3]]})
assert set(WHY) == {x["accession"] for x in adds_nothing}

# ── the live themes read on the filings: CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV (live 2020-01-01) and CRYPTO (live
#    2020-10-21), each on every 10-K of the range (the reading of the latest 10-K public on a date stands) ─────────────────────────
CLIMATE = ("Government mandated prices, production control programs, shifts in crops driven by economic conditions and the impact of "
           "climate change may increase the cost or reduce the quality of the tobacco and other agricultural products used to manufacture "
           "our products.")
ECOM_DIST = "Our own brand retail and e-commerce infrastructures for our RRP products and accessories"
ECOM_MKT = "Such programs include, but are not limited to, discounts, rebates, in-store display incentives, e-commerce, mobile and other digital platforms"
CLOUD19 = ("Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract")
theme_reads = []
for v, fy in zip(vintages, (2017, 2018, 2019, 2020)):
    K = path(TENK[fy], "10-K__*.rows.txt")
    txt = alltext(K).lower()
    tenk = f"the FY{fy} 10-K"
    assert "streaming" not in txt and "electric vehicle" not in txt and not re.search(r"crypto|blockchain|bitcoin|digital currenc", txt), fy
    assert (txt.count("cloud") > 0) == (fy == 2019), fy
    clim = quote(K, CLIMATE)
    cloud = (f"out of scope: an international tobacco company; {tenk} names the cloud only in an accounting standard it adopted: "
             f"'{quote(K, CLOUD19)}'" if fy == 2019 else
             f"out of scope: an international tobacco company, and {tenk} does not contain the word 'cloud' (asserted)")
    for theme, reading in [
            ("CLOUD", cloud),
            ("ECOMMERCE", f"out of scope: a tobacco manufacturer, not a retailer or distributor, and {tenk} names e-commerce only as its own "
                          f"channel and marketing program: '{quote(K, ECOM_DIST)}'; '{quote(K, ECOM_MKT)}'"),
            ("STREAMING", f"out of scope: no pay-TV or media business, and {tenk} does not contain the word 'streaming' (asserted)"),
            ("ENERGY_TRANSITION", f"out of scope: PMI holds no oil, gas or coal reserves and no refining; {tenk}'s climate words are its "
                                  f"own leaf costs and footprint: '{clim}'"),
            ("EV", f"out of scope: no powertrain, auto parts or fuel retail business, and {tenk} does not contain 'electric vehicle' "
                   "(asserted; its 'electronic devices' are its own heated tobacco and e-vapor products)"),
            ("CRYPTO", f"out of scope: no payments network, bank, exchange or remittance business, and {tenk} contains no 'crypto', "
                       "'blockchain', 'bitcoin' or 'digital currency' (asserted)")]:
        theme_reads.append({"theme": theme, "published": v["published"], "source": v["source"], "reading": reading})
theme_reads.sort(key=lambda x: x["published"])

# ── assemble: append, every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2021 by retro/generators/pm/gen_pm_1821.py (retro/README.md, \"PM 2018-2021\"): the Q4 2017 to "
                            "Q3 2021 releases (each Q4 release's year until its 10-K), the FY2017-FY2020 10-Ks, the 8-K forecast revisions "
                            "(ranges, points and bounds), the 2020 withdrawal, the net revenue assumptions, the dividends, the repurchase "
                            "texts and the theme readings, appended; every 2008-2017 fact unchanged.")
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
if A.check:
    assert out == json.dumps(cut_at(COMMITTED, CUT), indent=1, ensure_ascii=False) + "\n", "the committed sheet differs from the regenerated one"
    print("--check: the committed sheet is reproduced byte for byte")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
ck = os.path.join(SP, "checklist_pm_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{len(prints)} prints, {len(vintages)} vintages, {len(guides)} guides, {len(guide_words)} guide words, {len(dividends)} dividends, "
      f"{len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    g = pr["guide"]
    print(pr["quarter"], pr["published"], {k: pr[k] for k in ("sales_pct", "sales_xc_pct", "vol_pct", "gross_margin_bp", "opex_gap_pp",
                                                              "op_margin_bp")}, pr["raw"]["dil_sh_m"], g["fy"], g["eps"],
          g.get("rev_growth"), "bound" if g.get("eps_bound") else "", "WITHDRAWN" if g.get("withdrawn") else "",
          (pr["fy_actual"]["eps_gaap"], pr["fy_actual"]["one_off_test"]["items_m"]) if "fy_actual" in pr else "")
for x in guides:
    print("8-K", x["published"], x["fy"], x["eps"], x.get("rev_growth"))
for v in vintages:
    print(v["source"], v["published"], v["kind"], v["eps_normalized"], v["diluted_shares_m"], v["fcf_b"], v["op_margin"])
