#!/usr/bin/env python3
"""Extend retro/facts/PM.json (Philip Morris International Inc., CIK 1413329, NYSE: PM) with 2010-2013 from the company's own filings.

The 2008-2009 sheet (gen_pm.py) is the base: every earlier source, vintage, print, restatement, guide, dividend and the rule-T block are
asserted unchanged, and this script only appends (retro/README.md, "PM 2010-2013"). As in gen_pm.py, every figure is read from its own
labelled row under an anchored heading (the row string goes on the verbatim checklist), every rate, margin and one-off test is computed
here, never typed, every identity a statement carries is asserted, and every quoted sentence is asserted word for word in its own filing.
Only filings accepted on or before 2013-12-31 are read. Read: the sixteen earnings releases from Q4 2009 to Q3 2013 (each statement of
earnings, the currency schedule, the shipment volume table, the EPS footnote's share counts, the special items of the Q4 releases and the
full-year forecast), the four 8-Ks of audited statements filed beside each Q4 release (vintages of their own, the PM17 pattern), the
FY2009-FY2012 10-Ks (exhibit 13's five-year review and EPS note; the 10-K's business words and risk factor headings), and every other 8-K
of the range by its item text and exhibits (three numeric guide revisions, ten reaffirmations in words, the rest add nothing).

    python3 retro/tools/edgar.py index 1413329 DIR
    python3 retro/tools/edgar.py fetch 1413329 DIR --from 2007-09-01 --to 2013-12-31 --forms 10-12B 10-12B/A 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/pm/gen_pm.py --filings DIR --out DIR/PM_base.json      # the 2008-2009 sheet, byte for byte
    python3 -I retro/generators/pm/gen_pm_1013.py --filings DIR                         # appends to retro/facts/PM.json
    python3 -I retro/generators/pm/gen_pm_1013.py --filings DIR --check                 # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py DIR/checklist_pm_1013.json

Later ranges (2014-2017 on) append with their own generator, asserting this sheet's facts unchanged.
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
START, CUT = "2010-01-01", "2013-12-31"
ET = ZoneInfo("America/New_York")
CIK = 1413329
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)
NEW_KEYS = ("guides", "buyback_programs", "theme_reads")


def base_of(f):
    """The 2008-2009 part of a sheet: every fact published before 2010 (the keys this range adds removed)."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in ("history_vintages", "restatements", "prints", "guide_words", "dividends", "no_dividend", "adds_nothing"):
        b[k] = [x for x in b[k] if x["published"] < START]
    for k in NEW_KEYS:
        b.pop(k, None)
    b["_doc"] = b["_doc"].split(" Extended to 2013")[0]
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2010-2013: run with --check"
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


def row(p, labels, start=0, n=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels`, as numbers; the row goes on the checklist."""
    labels = (labels,) if isinstance(labels, str) else labels
    ls = lines(p)
    for i in range(start, stop or len(ls)):
        x = ls[i]
        if x.split("|")[0].strip() in labels:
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
_sid = [30]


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
RELEASES = [("Q4 2009", "0001193125-10-028437"), ("Q1 2010", "0001193125-10-089621"), ("Q2 2010", "0001193125-10-163411"),
            ("Q3 2010", "0001193125-10-233226"), ("Q4 2010", "0001193125-11-030317"), ("Q1 2011", "0001193125-11-104595"),
            ("Q2 2011", "0001193125-11-193134"), ("Q3 2011", "0001193125-11-275552"), ("Q4 2011", "0001193125-12-048652"),
            ("Q1 2012", "0001193125-12-169801"), ("Q2 2012", "0001193125-12-306923"), ("Q3 2012", "0001193125-12-426726"),
            ("Q4 2012", "0001413329-13-000005"), ("Q1 2013", "0001413329-13-000027"), ("Q2 2013", "0001413329-13-000053"),
            ("Q3 2013", "0001413329-13-000060")]
# the audited statements filed by 8-K (Item 8.01) beside each Q4 release, the same afternoon, and the 10-Ks
AUDITED = {2009: "0001193125-10-028499", 2010: "0001193125-11-030544", 2011: "0001193125-12-048877", 2012: "0001413329-13-000007"}
TENK = {2009: "0001193125-10-041735", 2010: "0001193125-11-046772", 2011: "0001193125-12-076983", 2012: "0001413329-13-000019"}


def sched(p, n):
    return find(p, lambda x: x == f"Schedule {n}")


def statement(p, start):
    """A condensed statement of earnings from line `start` (each row: current, prior)."""
    g = lambda lab: row(p, lab, start, 2)
    nr, cos, gp = g("Net revenues"), g("Cost of sales"), g("Gross profit")
    ex = g(("Excise taxes on products (1)", "Excise taxes on products(1)", "Excise taxes on products"))
    mar, corp = g("Marketing, administration and research costs"), g("General corporate expenses")
    oi = g("Operating income")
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
    h = next(x for x in lines(p)[i + 1:i + 4] if "Full-Year" in x and "Fourth-Quarter" in x)
    CHECK.setdefault(p, []).append(h)
    return h.index("Full-Year") < h.index("Fourth-Quarter")


def year_statement(p):
    """The full-year statement of a Q4 release: the 'Condensed Statements of Earnings' headed 'For the Years Ended December 31,'."""
    ls = lines(p)
    i = next(i for i in range(len(ls) - 1) if ls[i] == "Condensed Statements of Earnings" and ls[i + 1].startswith("For the Years Ended"))
    return i


SH_LABELS = ("Weighted-average shares for diluted EPS", "Weighted average shares for diluted EPS",
             "Weighted-average shares for basic and diluted EPS")
GUIDE_HEAD = re.compile(r"^(\d{4}) Full-Year Forecast$")
RANGE = re.compile(r"range of \$([\d.]+) to \$([\d.]+)")


def guide(p, sid, quarter):
    """The release's fiscal-year reported diluted EPS forecast: the paragraph under '<year> Full-Year Forecast', its last range."""
    i = find(p, lambda x: bool(GUIDE_HEAD.match(x)))
    fy = int(GUIDE_HEAD.match(lines(p)[i]).group(1))
    para = " ".join(lines(p)[i + 1:i + 8])
    assert para.startswith("PMI ") and "reported diluted earnings per share" in para.split(". ")[0], (quarter, para[:120])
    m = list(RANGE.finditer(para))
    m = [x for x in m if x.start() < (para.find(". ") if para.find(". ") > 0 else len(para)) + 40]
    lo, hi = m[-1].groups()
    head = para[:m[-1].end()]
    g = {"fy": fy, "eps": [float(lo), float(hi)], "basis": "reported", "quotes": [quote(p, head)]}
    # what the forecast includes or excludes, in its own words (as published; no range without them is given)
    for s_ in re.findall(r"(?:This (?:guidance|forecast) (?:excludes|includes)[^.]*?(?:\$\d+\.\d+[^.]*?)*\.)", lines(p)[i + 1] + " " + lines(p)[i + 2]):
        g["quotes"].append(quote(p, s_))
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
    iv = find(p, lambda x: x.startswith("PMI Cigarette Shipment Volume"))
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
    assert abs(d["sales_xc_pct"] - stated) < 0.051, (quarter, d["sales_xc_pct"], stated)
    ish = find(p, lambda x: x.split("|")[0].strip() in SH_LABELS, i1)
    sh = row(p, SH_LABELS, ish, 2)[0]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + ("; the conference call at 1:00 p.m. Eastern Time" if q == 4 else
                                                   "; the conference call at 9:00 a.m. Eastern Time"),
          "raw": rawd(st, vol, fx, sh), **d,
          "xc_note": f"excluding currency as the release's currency schedule states it ({d['sales_xc_pct']:+.1f}%)",
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": guide(p, sid, quarter)}
    assert pr["guide"]["fy"] == fy + (1 if q == 4 else 0), (quarter, pr["guide"]["fy"])
    call = re.search(r"webcast at (\d+:\d\d [ap])\.m\.,? Eastern Time", alltext(p)).group(1)
    assert call == ("1:00 p" if q == 4 else "9:00 a"), (quarter, call)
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
        ig = find(p, lambda x: x == "PMI Net Revenues ($ Millions)")
        it = find(p, lambda x: x.startswith("Total PMI"), ig)
        segs = []
        for j in range(ig + 1, it + 1):
            x = lines(p)[j]
            v = cells(x)
            if len(v) >= 4 and not x.startswith("Full-Year"):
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
        ("0001193125-10-032900", "words", "8-K of 2010-02-17 (Item 7.01, CAGNY), exhibit 99.3",
         "PMI also reaffirms its forecast, announced on February 11, for 2010 full-year reported diluted earnings per share to be in a range of $3.75 to $3.85"),
        ("0001193125-10-144465", "range", "8-K of 2010-06-23 (Items 7.01 and 8.01, the 2010 Investor Day), exhibit 99.1",
         "PMI revised its forecast for 2010 full-year reported diluted earnings per share to a range of $3.70 to $3.80"),
        ("0001193125-10-262796", "words", "8-K of 2010-11-17 (Item 8.01, the Morgan Stanley conference), exhibit 99.1",
         "PMI reaffirms its forecast, previously announced on October 21, for 2010 full-year reported diluted earnings per share to a range of $3.90 to $3.95"),
        ("0001193125-12-074177", "words", "8-K of 2012-02-23 (Item 8.01, CAGNY), exhibit 99.1",
         "PMI also reaffirms its guidance, announced on February 9, for 2012 full-year reported diluted earnings per share to be in a range of $5.25 to $5.35"),
        ("0001193125-12-277878", "range", "8-K of 2012-06-21 (Item 8.01, the 2012 Investor Day), exhibit 99.1",
         "PMI revises, for prevailing exchange rates only, its 2012 full-year reported diluted earnings per share forecast to be in a range of $5.10 to $5.20"),
        ("0001413329-12-000012", "words", "8-K of 2012-11-13 (Item 8.01, the Morgan Stanley conference), exhibit 99.1",
         "PMI reaffirms its 2012 reported diluted EPS guidance range of $5.12 to $5.18"),
        ("0001413329-13-000016", "words", "8-K of 2013-02-20 (Item 8.01, CAGNY), exhibit 99.1",
         "PMI also reaffirms its guidance, announced on February 7, for 2013 full-year reported diluted earnings per share to be in a range of $5.68 to $5.78"),
        ("0001413329-13-000034", "words", "8-K of 2013-05-08 (Item 8.01, the annual meeting), exhibit 99.1",
         "Calantzopoulos reaffirmed the company’s 2013 full-year reported diluted earnings per share forecast to be in a range of $5.55 to $5.65"),
        ("0001413329-13-000040", "words", "8-K of 2013-05-14 (Item 8.01, the Goldman Sachs conference), exhibit 99.1",
         "PMI reaffirmed its 2013 full-year reported diluted EPS forecast of April 18, 2013, to be in a range of $5.55 to $5.65"),
        ("0001413329-13-000066", "range", "8-K of 2013-11-20 (Item 8.01, the Morgan Stanley conference), exhibit 99.1",
         "PMI is revising its most recent 2013 reported diluted EPS guidance to a range of $5.37 to $5.42")]:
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
# the sentences that qualify the numeric 8-K revisions, in their own words
_g10 = path("0001193125-10-144465", "EX-99.1__*.rows.txt")
guides[0]["quotes"].append(quote(_g10, "This higher projection, compared to the April 2010 guidance, reflects an improved business outlook, in "
                                       "particular with regards to Japan, and the positive impact of the reversal of certain tax provisions, "
                                       "offset by adverse currency of $0.20 per share."))
# each range must match the next release's statement of the previous guidance where it restates it
q210 = path("0001193125-10-163411", "EX-99.2__*.rows.txt")
assert "$3.70 to $3.80" in alltext(q210) or "$3.70" in alltext(q210)

# ── dividends: each rate from the first filing that states it as declared (the Q3 releases: each increase came in September) ─────
dividends = []
DIVQ = {q_: (r_, r"Increased its regular quarterly dividend (?:during the quarter )?by [\d.]+% to an annualized rate of \$" + re.escape(f"{r_ * 4:.2f}"))
        for q_, r_ in (("Q3 2010", 0.64), ("Q3 2011", 0.77), ("Q3 2012", 0.85), ("Q3 2013", 0.94))}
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
        ("Q4 2009", r"Today, PMI announced the approval by the Board of Directors of a new share repurchase program of \$12 billion over 3 years[^.]*\.",
         "the $12 billion three-year share repurchase program, to run from May 2010"),
        ("Q2 2012", r"Announced, during the quarter, a new three-year share repurchase program of \$18 billion expected to commence August 1, 2012",
         "the $18 billion three-year share repurchase program, to run from August 1, 2012")]:
    pr = next(x for x in prints if x["quarter"] == quarter)
    p = path(dict(RELEASES)[quarter], "EX-99.1__*.rows.txt")
    m = re.search(pat, alltext(p))
    assert m, quarter
    buyback_programs.append({"published": pr["published"], "source": pr["source"], "text": text, "quote": quote(p, m.group(0))})

# ── the history vintages: the audited-statements 8-K beside each Q4 release (3 years) and the 10-K (exhibit 13, five years) ─────────
K_QUOTES = {"business_quote": "Our subsidiaries and affiliates and their licensees are engaged in the manufacture and sale of cigarettes and "
                              "other tobacco products in markets outside of the United States of America.",
            "challenge_quote": "We may be unable to anticipate changes in consumer preferences or to respond to consumer behavior influenced "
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
    else:
        p = path(acc, "EX-13__*.rows.txt")
        sid, day = source(acc, p, f"Philip Morris International Inc. Form 10-K for fiscal {fy}, exhibit 13 ({fy} Annual Report: Selected "
                                  "Financial Data, Five-Year Review)")
        i0 = find(p, lambda x: re.match(r"^Selected Financial Data\s*[—–-]\s*Five-Year Review$", x) is not None)
        n = 5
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
        for key, s in K_QUOTES.items():
            v[key] = quote(K, s)
        v["regulation_quote"] = quote(K, REG.search(alltext(K)).group(0))
        txt = (alltext(K) + " " + alltext(p)).lower()
        assert "cyclical" not in txt, fy
        v["cloud_words"] = "cloud" in txt
        assert not v["cloud_words"], fy
    return v


for fy in (2009, 2010, 2011, 2012):
    for kind in ("8-K", "10-K"):
        v = vintage(fy, kind, prev)
        vintages.append(v)
        prev = v

# ── non-earnings 8-Ks that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────
adds_nothing = []
READ = {a for _, a in RELEASES} | set(AUDITED.values()) | {x for x in FILINGS if x.replace("-", "") in
                                                            {s["url"].split("/")[-2] for s in SOURCES.values()}}
WHY = {
    "0001193125-10-009422": "an officer's retirement (Item 5.02)", "0001193125-10-016426": "an officer's retirement (Item 5.02)",
    "0001193125-10-033295": "officers' compensation (Item 5.02)",
    "0001193125-10-069755": "a credit agreement and notes (Items 1.01, 1.02, 2.03, 8.01)",
    "0001193125-10-118857": "the annual meeting's votes and a by-law amendment (Items 5.03, 5.07)",
    "0001193125-10-139536": "the Colombian competition authority's initial decision on the Protabaco acquisition (Item 8.01): a pending deal is text",
    "0001193125-10-193026": "an officer's arrangement (Item 5.02)",
    "0001193125-11-002638": "PMI no longer pursues the Protabaco acquisition (Item 8.01): a terminated deal adds nothing",
    "0001193125-11-032340": "officers' compensation (Item 5.02)", "0001193125-11-137114": "the annual meeting's votes (Items 5.07, 8.01)",
    "0001193125-11-142914": "a notes offering and a credit agreement (Items 1.01, 2.03, 8.01)",
    "0001193125-11-226652": "a notes offering (Item 8.01)", "0001193125-11-246350": "a director's election (Items 5.02, 5.03)",
    "0001193125-11-281294": "a credit agreement (Items 1.01, 1.02, 2.03)", "0001193125-11-312465": "a notes offering (Item 8.01)",
    "0001193125-11-313934": "the Morgan Stanley conference webcast (Item 8.01): no fiscal-year EPS figure in it",
    "0001193125-11-331721": "a director's election (Items 5.02, 5.03)", "0001193125-12-056707": "officers' compensation (Item 5.02)",
    "0001193125-12-122898": "a notes offering (Item 8.01)", "0001193125-12-224182": "the annual meeting's votes (Items 5.02, 5.07)",
    "0001193125-12-253150": "a notes offering (Item 8.01)", "0001193125-12-300919": "an officer's arrangement, amended (Item 5.02)",
    "0001193125-12-362967": "a notes offering (Item 8.01)", "0001413329-13-000010": "officers' compensation (Item 5.02)",
    "0001413329-13-000012": "a credit agreement (Items 1.01, 2.03)", "0001193125-13-089063": "a notes offering (Item 8.01)",
    "0001413329-13-000022": "the leadership changes and a by-law amendment (Items 5.02, 5.03)",
    "0001193125-13-114377": "a notes offering (Item 8.01)", "0001413329-13-000037": "the annual meeting's votes (Items 5.02, 5.07)",
    "0001413329-13-000043": "Grupo Carso's sale of its 20% of Philip Morris Mexico to PMI (Item 8.01): a pending transaction is text",
    "0001193125-13-244463": "a notes offering (Item 8.01)", "0001413329-13-000050": "an officer's arrangement, amended (Item 5.02)",
    "0001193125-13-437585": "a notes offering (Item 8.01)",
    "0001413329-13-000069": "the date of the next year's guidance (Item 8.01): 'The Company will provide its 2014 reported diluted earnings per share guidance on February 6, 2014, including the currency impact based on then prevailing exchange rates.'"}
for r in sorted(FILINGS.values(), key=lambda r: (r[1], r[3])):
    if not (START <= r[0] <= CUT and r[2].startswith("8-K")) or r[3] in READ:
        continue
    assert r[3] in WHY, (r[3], r[0], "an 8-K not yet read")
    day, filed = published(r[3])
    adds_nothing.append({"accession": r[3], "published": day, "filed": filed, "why": WHY[r[3]]})
assert set(WHY) == {x["accession"] for x in adds_nothing}
quote(path("0001413329-13-000069", "8-K__*.rows.txt"), "The Company will provide its 2014 reported diluted earnings per share guidance on "
                                                         "February 6, 2014, including the currency impact based on then prevailing exchange rates.")
_mx = path("0001413329-13-000043", "8-K__*.rows.txt")
quote(_mx, "On May 21, 2013, Philip Morris International Inc. (“PMI”) issued a press release announcing that")

# ── the live themes read on the filings (CLOUD from 2012-10-30): the 10-Ks never use the word ─────────────────────────────────────
theme_reads = [{"theme": "CLOUD", "published": vintages[-1]["published"], "source": vintages[-1]["source"],
                "reading": ("out of scope: an international tobacco company, and no PMI 10-K of FY2009-FY2012 contains the word 'cloud' "
                            "(asserted on the 10-K and its exhibit 13)")},
               {"theme": "CLOUD", "published": vintages[-3]["published"], "source": vintages[-3]["source"],
                "reading": ("out of scope: an international tobacco company, and no PMI 10-K of FY2009-FY2011 contains the word 'cloud' "
                            "(asserted on the 10-K and its exhibit 13)")}]
theme_reads.sort(key=lambda x: x["published"])

# ── assemble: append, every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2013 by retro/generators/pm/gen_pm_1013.py (retro/README.md, \"PM 2010-2013\"): the Q4 2009 to "
                            "Q3 2013 releases, the audited-statements 8-Ks and the FY2009-FY2012 10-Ks, three numeric 8-K guide revisions, the "
                            "dividends and repurchase programs, appended; every 2008-2009 fact unchanged.")
F["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
F["history_vintages"] = BASE["history_vintages"] + vintages
F["prints"] = BASE["prints"] + prints
F["guide_words"] = BASE["guide_words"] + guide_words
F["dividends"] = BASE["dividends"] + dividends
F["adds_nothing"] = BASE["adds_nothing"] + adds_nothing
F["guides"] = guides
F["buyback_programs"] = buyback_programs
F["theme_reads"] = theme_reads
for k in ("history_vintages", "prints", "guide_words", "dividends", "guides", "buyback_programs", "theme_reads"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert base_of(F) == BASE0, "an earlier fact changed"
out = json.dumps(F, indent=1, ensure_ascii=False) + "\n"
if A.check:   # the committed sheet cut back to 2013 (later ranges append after it: PM 2014-2017 on)
    _c = copy.deepcopy(COMMITTED)
    _c["sources"] = {k: v for k, v in _c["sources"].items() if v["published"] <= CUT}
    for k in ("history_vintages", "restatements", "prints", "guide_words", "dividends", "no_dividend", "adds_nothing", *NEW_KEYS):
        _c[k] = [x for x in _c[k] if x["published"] <= CUT]
    _c["_doc"] = _c["_doc"].split(" Extended to 2017")[0]
    assert out == json.dumps(_c, indent=1, ensure_ascii=False) + "\n", "the committed sheet differs from the regenerated one"
    print("--check: the committed sheet is reproduced byte for byte")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
ck = os.path.join(SP, "checklist_pm_1013.json")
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
