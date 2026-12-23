#!/usr/bin/env python3
"""
Extend retro/facts/MO.json (Altria Group, Inc., NYSE: MO, CIK 764180) with 2010-2013 from the filings' converted rows.

    python3 retro/tools/edgar.py index 764180 DIR
    python3 retro/tools/edgar.py fetch 764180 DIR --from 2009-10-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/mo/gen_mo_2010.py DIR            # appends to the 2008-2009 sheet (gen_mo.py's output)
    python3 -I retro/generators/mo/gen_mo_2010.py DIR --check    # compares with the committed sheet
    python3 -I retro/tools/verbatim.py DIR/checklist_mo_2010.json

The 2008-2009 sheet is the base: its part of the sheet must hash to BASE_SHA, and this script only appends. As in gen_mo.py every figure
is read from its own labelled row, every rate is computed, every quoted sentence is asserted in its own filing. Each source's date is
EDGAR's acceptance time in ET: at or after 16:00, the next trading day. Only filings accepted by 2013-12-31 are read. Every figure is on the
basis 'altria' (without Kraft Foods and Philip Morris International). Later ranges append with their own generator (retro/README.md, "MO").
"""
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MO.json")
ET = ZoneInfo("America/New_York")
CIK = "764180"
START, CUT = "2010-01-01", "2013-12-31"
BASE_SHA = "c6cc56cbd357627f84e6ff8b4694cdad6a75c95624bf6043f61a2a7608f6b6b7"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, _TXT = {}, {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MO")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}
DOC2 = " Extended to 2013 by retro/generators/mo/gen_mo_2010.py (retro/README.md, \"MO 2010-2013\"); every 2008-2009 fact unchanged."
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"


def base_of(f):
    """The 2008-2009 sheet inside a longer one: every fact published before 2010, the keys and words this range adds removed."""
    f = copy.deepcopy(f)
    f["_doc"] = f["_doc"].split(" Extended to 2013")[0]
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in ("distributions", "history_vintages", "one_off_tests", "prints", "guides", "dividends", "deals", "events"):
        f[k] = [x for x in f[k] if x["published"] < START]
    for k in ("buyback_programs", "theme_reads"):
        f.pop(k, None)
    return f


with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
BASE = base_of(json.loads(COMMITTED))
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_mo.py's sheet"


def when(acc):
    return dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)


def dated(acc):
    t = when(acc)
    day, hm = t.date().isoformat(), t.strftime("%H:%M")
    if hm >= "16:00":
        return next(d for d in DAYS if d > day), f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, " + ("before the open" if hm < "09:30" else "during the session")


def path(rel):
    ps = sorted(glob.glob(os.path.join(D, rel)))
    assert len(ps) == 1, (rel, ps)
    return ps[0]


norm = lambda s: re.sub(r"\s+", " ", s)


def text(rel):
    if rel not in _TXT:
        with open(path(rel), encoding="utf-8", errors="replace") as fh:
            _TXT[rel] = fh.read()
    return _TXT[rel]


def quote(rel, s):
    """s, asserted word for word in the filing and put on the checklist."""
    assert norm(s) in norm(text(rel)), ("not in the filing", rel, s)
    CHECKLIST.setdefault(path(rel), []).append(s)
    return s


def nums(s):
    """The numbers of a row's cells; parentheses are negative, a dash is 0."""
    out = []
    for m in re.finditer(r"\(\s*\$?\s*([\d,]*\.?\d+)|\$?\s*([\d,]*\.?\d+)|(?<=\| )(—|-)(?= \||$)", s):
        if m.group(3):
            out.append(0.0)
        else:
            v = float((m.group(1) or m.group(2)).replace(",", ""))
            out.append(-v if m.group(1) else v)
    return out


def row(rel, label, *after, nth=0, exact=True):
    """The numbers of the nth row whose first cell is `label`, after the lines that equal (or, exact=False, start with) each of `after` in turn."""
    lines, i = text(rel).split("\n"), 0
    for a in after:
        i = next(k for k in range(i, len(lines)) if (lines[k].strip() == a if exact else lines[k].startswith(a))) + 1
    hits = [x for x in lines[i:] if x.startswith(label + " |")]
    assert len(hits) > nth, (rel, label, after)
    CHECKLIST.setdefault(path(rel), []).append(hits[nth].strip())
    return nums(hits[nth][len(label):])


ACC = {   # id: (accession, form folder, document, title, supports)
    "MO30": ("0001193125-10-014847", "eightk", "EX-99.1__*.rows.txt", "Q4 2009 results, Form 8-K exhibit 99.1", "quarter and year to 2009-12-31, FY2010 EPS guidance"),
    "MO31": ("0001193125-10-039027", "tenk", "EX-13__*.rows.txt", "Form 10-K for fiscal 2009 and exhibit 13", "five-year review 2005-2009, business and risk factors, $0.35 quarterly dividend"),
    "MO32": ("0001193125-10-088258", "eightk", "EX-99.1__*.rows.txt", "Q1 2010 results, Form 8-K exhibit 99.1", "quarter to 2010-03-31, FY2010 EPS guidance"),
    "MO33": ("0001193125-10-162254", "eightk", "EX-99.1__*.rows.txt", "Q2 2010 results, Form 8-K exhibit 99.1", "quarter to 2010-06-30, FY2010 EPS guidance raised"),
    "MO34": ("0001193125-10-206238", "eightk", "EX-99.2__*.rows.txt", "Form 8-K, investor conference presentation of 2010-09-08", "$0.38 quarterly dividend, FY2010 guidance reaffirmed"),
    "MO35": ("0001193125-10-232160", "eightk", "EX-99.1__*.rows.txt", "Q3 2010 results, Form 8-K exhibit 99.1", "quarter to 2010-09-30, FY2010 reported EPS guidance raised"),
    "MO36": ("0001193125-11-015372", "eightk", "EX-99.1__*.rows.txt", "Q4 2010 results, Form 8-K exhibit 99.1", "quarter and year to 2010-12-31, FY2011 EPS guidance, $1.0 billion share repurchase program"),
    "MO37": ("0001193125-11-045778", "tenk", "EX-13__*.rows.txt", "Form 10-K for fiscal 2010 and exhibit 13", "five-year review 2006-2010, business and risk factors"),
    "MO38": ("0001193125-11-102980", "eightk", "EX-99.1__*.rows.txt", "Q1 2011 results, Form 8-K exhibit 99.1", "quarter to 2011-03-31, FY2011 EPS guidance"),
    "MO39": ("0001193125-11-162111", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, leveraged lease charge of Philip Morris Capital Corporation", "FY2011 reported EPS guidance lowered"),
    "MO40": ("0001193125-11-191774", "eightk", "EX-99.1__*.rows.txt", "Q2 2011 results, Form 8-K exhibit 99.1", "quarter to 2011-06-30, FY2011 EPS guidance"),
    "MO41": ("0001193125-11-241978", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, investor conference remarks of 2011-09-07", "$1.64 annual dividend, FY2011 guidance reaffirmed"),
    "MO42": ("0001193125-11-283038", "eightk", "EX-99.1__*.rows.txt", "Q3 2011 results, Form 8-K exhibit 99.1", "quarter to 2011-09-30, FY2011 reported EPS guidance lowered, second $1 billion share repurchase program"),
    "MO43": ("0001193125-11-328852", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, tobacco and health judgments", "FY2011 reported EPS guidance lowered"),
    "MO44": ("0001193125-12-026113", "eightk", "EX-99.1__*.rows.txt", "Q4 2011 results, Form 8-K exhibit 99.1", "quarter and year to 2011-12-31, FY2012 EPS guidance"),
    "MO45": ("0001193125-12-064660", "tenk", "EX-13__*.rows.txt", "Form 10-K for fiscal 2011 and exhibit 13", "five-year review 2007-2011, business and risk factors"),
    "MO46": ("0001193125-12-183779", "eightk", "EX-99.1__*.rows.txt", "Q1 2012 results, Form 8-K exhibit 99.1", "quarter to 2012-03-31, smokeable products segment, FY2012 EPS guidance"),
    "MO47": ("0001193125-12-236742", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, gains from SABMiller's transactions", "FY2012 reported EPS guidance raised"),
    "MO48": ("0001193125-12-243497", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, leveraged lease agreement with the Internal Revenue Service", "FY2012 reported EPS guidance raised"),
    "MO49": ("0000764180-12-000004", "eightk", "EX-99.1__*.rows.txt", "Q2 2012 results, Form 8-K exhibit 99.1", "quarter to 2012-06-30, FY2012 EPS guidance"),
    "MO50": ("0001193125-12-336340", "eightk", "EX-99.*__*.rows.txt", "Form 8-K, cash tender offer for notes", "FY2012 reported EPS guidance lowered"),
    "MO51": ("0000764180-12-000013", "eightk", "EX-99.*__*.rows.txt", "Form 8-K, results of the cash tender offer for notes", "FY2012 reported EPS guidance revised"),
    "MO52": ("0000764180-12-000021", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, investor conference remarks of 2012-09-05", "FY2012 reported EPS guidance raised, $1.76 annual dividend"),
    "MO53": ("0000764180-12-000025", "eightk", "EX-99.1__*.rows.txt", "Q3 2012 results, Form 8-K exhibit 99.1", "quarter to 2012-09-30, FY2012 EPS guidance, share repurchase program expanded"),
    "MO54": ("0000764180-13-000009", "eightk", "EX-99.1__*.rows.txt", "Q4 2012 results, Form 8-K exhibit 99.1", "quarter and year to 2012-12-31, FY2013 EPS guidance"),
    "MO55": ("0000764180-13-000024", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2012", "five-year review 2008-2012, business and risk factors"),
    "MO56": ("0000764180-13-000034", "eightk", "EX-99.1__*.rows.txt", "Q1 2013 results, Form 8-K exhibit 99.1", "quarter to 2013-03-31, FY2013 reported EPS guidance raised, $300 million share repurchase program"),
    "MO57": ("0000764180-13-000048", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, investor day remarks of 2013-06-11", "FY2013 reported EPS guidance raised"),
    "MO58": ("0000764180-13-000061", "eightk", "EX-99.1__*.rows.txt", "Q2 2013 results, Form 8-K exhibit 99.1", "quarter to 2013-06-30, FY2013 EPS guidance"),
    "MO59": ("0000764180-13-000074", "eightk", "8-K__*.rows.txt", "Form 8-K, credit agreement and share repurchase program", "share repurchase program expanded to $1 billion"),
    "MO60": ("0000764180-13-000078", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, investor conference remarks of 2013-09-03", "$1.92 annual dividend, FY2013 guidance reaffirmed"),
    "MO61": ("0000764180-13-000081", "eightk", "8-K__*.rows.txt", "Form 8-K, arbitration panel decision on the NPM adjustment", "FY2013 reported EPS guidance raised"),
    "MO62": ("0000764180-13-000089", "eightk", "EX-99.1__*.rows.txt", "Q3 2013 results, Form 8-K exhibit 99.1", "quarter to 2013-09-30, FY2013 EPS guidance"),
    "MO63": ("0001193125-13-412664", "eightk", "8-K__*.rows.txt", "Form 8-K, cash tender offer for notes", "FY2013 reported EPS guidance lowered"),
    "MO64": ("0001193125-13-438526", "eightk", "8-K__*.rows.txt", "Form 8-K, results of the cash tender offer for notes", "FY2013 reported EPS guidance revised"),
}
REL = {k: f"{v[1]}/{v[0]}/{v[2]}" for k, v in ACC.items()}
COVER = {k: f"eightk/{v[0]}/8-K__*.rows.txt" for k, v in ACC.items() if v[1] == "eightk"}
PUB = {k: dated(v[0])[0] for k, v in ACC.items()}
assert all(START <= p <= CUT for p in PUB.values()) and list(PUB.values()) == sorted(PUB.values())
SOURCES = {k: {"published": PUB[k], "filed": dated(v[0])[1], "title": "Altria Group, Inc. " + v[3],
               "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{v[0].replace('-', '')}/{v[0]}-index.htm", "supports": v[4]}
           for k, v in ACC.items()}
TENK = {k: f"tenk/{ACC[k][0]}/10-K__*.rows.txt" for k in ("MO31", "MO37", "MO45", "MO55")}
b = lambda x: round(x / 1000, 4)
pct = lambda a, c: round((c / a - 1) * 100, 1)
FIVE = "Summary of Operations:"

# ── vintages: four 10-Ks ──
Q_BUS = {"MO31": "PM USA is the largest cigarette company in the United States.", "MO37": "PM USA is the largest cigarette company in the United States.",
         "MO45": "PM USA is the largest cigarette company in the United States, with total cigarette shipment volume in the United States of approximately 135.1 billion units in 2011, a decrease of approximately 4.0% from 2010.",
         "MO55": "PM USA is the largest cigarette company in the United States, with total cigarette shipment volume in the United States of approximately 134.9 billion units in 2012, a decrease of 0.2% from 2011."}
_L = "Various types of claims %s raised in these proceedings, including product liability, consumer protection, antitrust, tax, contraband shipments,"
Q_LIT = {k: _L % ("may be" if k == "MO55" else "are") for k in TENK}
Q_COMP = "The market for tobacco products is highly competitive, characterized by brand recognition and loyalty"
Q_REG = "Our tobacco subsidiaries face significant governmental action, including efforts aimed at reducing the incidence of tobacco use"


def vintage(sid, fy, groups, na=()):
    """A 10-K's five-year review, its segments, its cash flow and its own words."""
    rel, years = REL[sid], range(fy, fy - 5, -1)
    for s in (Q_BUS[sid], Q_LIT[sid], Q_COMP, Q_REG):
        quote(TENK[sid], s)
    for r in {TENK[sid], rel}:
        assert "cyclical" not in text(r).lower() and "cloud" not in text(r).lower(), (sid, "needs another reading")
    nr, ex, oi, pt, tax, eps, sh = (row(rel, lab, FIVE) for lab in (
        "Net revenues", "Excise taxes on products", "Operating income", "Earnings from continuing operations before income taxes",
        "Provision for income taxes", "Diluted EPS — continuing operations", "Weighted average shares (millions) — Diluted"))
    assert all(len(v) == 5 for v in (nr, ex, oi, pt, tax, eps, sh)), sid
    cfo = row(rel, "Net cash provided by operating activities" + (", continuing operations" if fy < 2011 else ""), FIVE)[0]
    capex = abs(row(rel, "Capital expenditures", FIVE, nth=1)[0])
    assert capex == row(rel, "Capital expenditures", FIVE)[0]
    if fy < 2012:                              # the segment note
        val = {g: row(rel, g, "Segment data were as follows:") for g in groups}
    else:                                      # the segment table of the discussion ('Net revenues:' above the first segment)
        val = {g: next(v for v in (row(rel, g, nth=n) for n in range(9)) if len(v) == 3 and abs(v[0]) > 100 and "%" not in g) for g in groups}
    assert abs(sum(v[0] for v in val.values()) - nr[0]) < 0.5, (sid, val)
    x = [n - e for n, e in zip(nr, ex)]
    ys = [str(y) for y in years][::-1]
    d = lambda v, f: {y: f(z) for y, z in zip(ys, v[::-1])}
    g = [[n, b(v[0]), pct(v[1], v[0]) if len(v) > 1 and n not in na and v[1] else None] for n, v in val.items()]
    return {"published": PUB[sid], "source": sid, "fy_label": f"FY{fy % 100}" if fy > 2009 else "FY09", "kind": "vintage", "basis": "altria",
            "eps_normalized": d(eps, float), "revenue_usd_b": d(x, b), "op_margin": {y: round(o / z * 100, 2) for y, o, z in zip(ys, oi[::-1], x[::-1])},
            "diluted_shares_m": d(sh, float), "doc": f"the FY{fy} 10-K", "words_source": sid, "business_quote": Q_BUS[sid],
            "litigation_quote": Q_LIT[sid], "competition_quote": Q_COMP, "regulation_quote": Q_REG, "groups": g,
            "groups_basis": f"FY{fy % 100:02d} net revenues including excise taxes, by segment (FY{fy} 10-K)", "check_year": fy,
            "check_pretax_margin": round(pt[0] / x[0] * 100, 2), "tax_rate": round(tax[0] / pt[0], 4), "prev_fy_op_margin": round(oi[0] / x[0] * 100, 2),
            "prev_fy_sales_growth": pct(x[1], x[0]), "fcf_label": f"FY{fy % 100:02d}", "fcf_b": b(cfo - capex),
            "raw": {"pretax_m": pt[0], "tax_m": tax[0], "cfo_m": cfo, "capex_m": capex}}


G5 = ("Cigarettes", "Smokeless products", "Cigars", "Wine", "Financial services")
VINT = [vintage("MO31", 2009, G5, ("Smokeless products", "Wine")),                    # UST: no 2008 figure
        vintage("MO37", 2010, G5),
        vintage("MO45", 2011, G5, ("Financial services",)),                            # negative after the leveraged lease charge
        vintage("MO55", 2012, ("Smokeable products", "Smokeless products", "Wine", "Financial services"), ("Financial services",))]

# ── prints ──
PMCC = "PMCC leveraged lease charge - "


def derived(r):
    nx, n0 = r["nr_m"] - r["ex_m"], r["nr_prior_m"] - r["ex_prior_m"]
    cx, c0 = r["cig_nr_m"] - r["cig_ex_m"], r["cig_nr_prior_m"] - r["cig_ex_prior_m"]
    return {"sales_b": b(nx), "sales_pct": pct(n0, nx), "sales_xc_pct": pct(n0 - r.get("one_off_prior_m", 0), nx - r["fx_m"] - r.get("one_off_m", 0)),
            "vol_pct": r["vol_stated_pct"], "cig_pct": pct(c0, cx), "oci_pct": pct(r["cig_oci_prior_m"], r["cig_oci_m"]),
            "op_margin": round(r["oi_m"] / nx * 100, 2), "op_margin_bp": round((r["oi_m"] / nx - r["oi_prior_m"] / n0) * 10000, 1)}


def diluted(rel, sch):
    t = text(rel)
    for z in t[t.index("\n" + sch + "\n"):].split("\n"):
        if "diluted shares outstanding" in z:
            v = [x for x in nums(z.split("|", 1)[1]) if 1500 < x < 3000]
            assert len(v) == 2, z
            CHECKLIST.setdefault(path(rel), []).append(z.strip())
            return v
    raise AssertionError((rel, sch))


ATTR = "Diluted earnings per share attributable to Altria Group, Inc."


def prnt(sid, quarter, next_print):
    """A quarter from the release: Schedule 1 (statement), Schedule 2 (segments; 3 for the income to Q2 2010), the excise tax detail, volumes."""
    rel, q, y = REL[sid], int(quarter[1]), int(quarter[-4:])
    smoke = y >= 2012                                      # the cigarettes and cigars segments combined, both years recast in the same release
    seg = "Smokeable products" if smoke else "Cigarettes"
    s1, s2 = "Schedule 1", "Schedule 2"
    nr, ex, oi = (row(rel, lab, s1) for lab in ("Net revenues", next(x for x in ("Excise taxes on products (*)", "Excise taxes on products 1") if x + " |" in text(rel)),
                  "Operating income"))
    eps = row(rel, next(x for x in (ATTR, "Basic and diluted earnings per share attributable to Altria Group, Inc.", "Diluted earnings per share") if x + " |" in text(rel)), s1)
    dil = diluted(rel, s1)
    head = text(rel).split("\n")
    head = head[head.index(s2):]
    cols = next(x for x in head if x.endswith("| Total"))
    assert cols.startswith("Smokeable" if smoke else "Cigarettes"), cols
    now, pri = (row(rel, str(k), s2, "Net Revenues", exact=False) for k in (y, y - 1))
    oc1, oc0 = (row(rel, str(k), s2, "Operating Companies Income", exact=False) for k in (y, y - 1))
    e = row(rel, seg, "The segment detail of excise taxes on products sold is as follows:")
    v = next(row(rel, lab)[:3] for lab in ("Total Cigarettes", "Total cigarettes") if lab + " |" in text(rel))
    k = 1000 if v[0] > 1000 else 1                         # billions of units to Q4 2011, millions from Q1 2012
    r = {"nr_m": nr[0], "nr_prior_m": nr[1], "ex_m": ex[0], "ex_prior_m": ex[1], "oi_m": oi[0], "oi_prior_m": oi[1], "fx_m": 0.0,
         "cig_nr_m": now[0], "cig_nr_prior_m": pri[0], "cig_ex_m": e[0], "cig_ex_prior_m": e[1], "cig_oci_m": oc1[0], "cig_oci_prior_m": oc0[0],
         "vol_b": v[0] / k, "vol_prior_b": v[1] / k, "vol_stated_pct": v[2], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": dil[0]}
    assert abs(now[-1] - nr[0]) < 0.5 and abs(pri[-1] - nr[1]) < 0.5 and abs((v[0] / v[1] - 1) * 100 - v[2]) < 0.35, (quarter, now, v)
    opx = lambda i: next(x for x in head if x.startswith("Operations |"))
    seg_rows = head[:next(i for i, x in enumerate(head) if x.startswith("Operating Companies Income") or x.startswith("Schedule 3"))]
    cur, bef = [x for x in seg_rows if x.startswith(PMCC + str(y))], [x for x in seg_rows if x.startswith(PMCC + str(y - 1))]
    note = "the release states no currency effect: the business sells in the United States"
    if cur or bef:                                         # the reconciliation adds the year-ago charge back and takes this year's off
        r["one_off_m"] = nums(cur[0].split("|", 1)[1])[-1] if cur else 0.0
        r["one_off_prior_m"] = -nums(bef[0].split("|", 1)[1])[-1] if bef else 0.0
        for z in cur + bef:
            CHECKLIST.setdefault(path(rel), []).append(z.strip())
        assert r["one_off_m"] <= 0 and r["one_off_prior_m"] <= 0
        op = nums(next(x for x in seg_rows if x.startswith("Operations |")).split("|", 1)[1])[-1]
        assert abs((nr[0] - r["one_off_m"]) - (nr[1] - r["one_off_prior_m"]) - op) < 0.5, (quarter, "the release's own reconciliation")
        w = [f"${-r[a]:.0f}M {t}" for a, t in (("one_off_m", "this quarter"), ("one_off_prior_m", "a year earlier")) if r[a]]
        note += f"; without the leveraged lease charge the release's Schedule 2 lists in net revenues ({', '.join(w)})"
    p = {"quarter": quarter, "fy": y, "q": q, "published": PUB[sid], "source": sid, "release": when(ACC[sid][0]).date().isoformat(),
         "release_time": SOURCES[sid]["filed"], "basis": "altria", "raw": r, **derived(r), "next_print": next_print}
    if smoke:
        p["segment"] = "Smokeable products"
    p["scope_note"] = ("UST Inc. (acquired 2009-01-06) in this year's figures only" if quarter == "Q4 2009" else "the same businesses in both quarters"
                       + ("; smokeable products are cigarettes and cigars, both quarters recast" if smoke else ""))
    p["xc_note"] = note
    assert "before the open" in p["release_time"], quarter
    return p


IDS = {"Q4 2009": "MO30", "Q1 2010": "MO32", "Q2 2010": "MO33", "Q3 2010": "MO35", "Q4 2010": "MO36", "Q1 2011": "MO38", "Q2 2011": "MO40", "Q3 2011": "MO42",
       "Q4 2011": "MO44", "Q1 2012": "MO46", "Q2 2012": "MO49", "Q3 2012": "MO53", "Q4 2012": "MO54", "Q1 2013": "MO56", "Q2 2013": "MO58", "Q3 2013": "MO62"}
WHEN = {1: "late April", 2: "late July", 3: "late October", 4: "late January"}
P = []
for q, sid in IDS.items():
    n, y = int(q[1]) % 4 + 1, int(q[-4:]) + (q[1] == "4")
    P.append(prnt(sid, q, f"Q{n} {y} results ({WHEN[n]} {y + (n == 4)})"))
by_q = {p["quarter"]: p for p in BASE["prints"] + P}
s_ = "will record one-time non-cash gains of $240 million or $0.11 per share to its 2012 first-quarter reported earnings"
by_q["Q1 2012"]["revised"] = {"published": PUB["MO47"], "source": "MO47", "eps_q": round(by_q["Q1 2012"]["raw"]["eps_q"] + 0.11, 2), "quote": quote(REL["MO47"], s_)}
assert by_q["Q1 2013"]["raw"]["eps_q_prior"] == by_q["Q1 2012"]["revised"]["eps_q"]        # the next year's release prints it
RECAST = []
for p in P:                                                # the year-ago column is the year-ago release's own, else listed
    o = by_q[f"Q{p['q']} {p['fy'] - 1}"]["raw"]
    for k in ("nr_m", "ex_m", "oi_m", "cig_nr_m", "cig_ex_m", "cig_oci_m", "vol_b"):
        now = p["raw"][k.replace("_m", "_prior_m").replace("vol_b", "vol_prior_b")]
        if round(now, 1) != round(o[k], 1):
            RECAST.append((p["quarter"], k, o[k], now))
print("year-ago figures that differ from the year-ago release:", RECAST)
assert all(q.endswith("2012") and k.startswith("cig") for q, k, *_ in RECAST), "a year-ago figure restated outside the 2012 segment change"


def actual(sid, sch, fy):
    """A Q4 release's full-year statement, both years."""
    rel = REL[sid]
    nr, ex, oi = (row(rel, lab, sch) for lab in ("Net revenues", "Excise taxes on products (*)", "Operating income"))
    eps = row(rel, "Continuing operations", sch, nth=1) if fy == 2009 else row(rel, ATTR, sch)
    pt = row(rel, "Earnings from continuing operations before income taxes" if fy == 2009 else "Earnings before income taxes", sch)
    tax, sh = row(rel, "Provision for income taxes", sch), diluted(rel, sch)
    f = lambda i: {"eps_normalized": eps[i], "revenue_usd_b": b(nr[i] - ex[i]), "diluted_shares_m": sh[i]}
    nx = [nr[i] - ex[i] for i in (0, 1)]
    return {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "basis": "altria", **f(0), "restates": {str(fy - 1): f(1)},
            "op_margin": round(oi[0] / nx[0] * 100, 2), "sales_growth": pct(nx[1], nx[0]), "pretax_margin": round(pt[0] / nx[0] * 100, 2),
            "tax_rate": round(tax[0] / pt[0], 4)}


for fy, v in zip(range(2009, 2013), VINT):                 # the 10-K repeats the release's year
    a = by_q[f"Q4 {fy}"]["fy_actual"] = actual(IDS[f"Q4 {fy}"], "Schedule 4" if fy == 2009 else "Schedule 3", fy)
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        assert v[k][str(fy)] == a[k] and v[k][str(fy - 1)] == a["restates"][str(fy - 1)][k], (fy, k)

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each Q4 release's own table of special items, cents per share ──
T = []
for fy, lab in ((2009, "Reported diluted EPS from continuing operations"), (2010, "Reported diluted EPS"), (2011, "Reported diluted EPS"), (2012, "Reported diluted EPS")):
    sid = IDS[f"Q4 {fy}"]
    ls = text(REL[sid]).split("\n")
    rep = next(x for x in ls if x.startswith(lab + " |") and len(re.findall(r"\d\.\d\d", x)) == 4 and "to" not in x)
    i = ls.index(rep)
    j = next(k for k in range(i, len(ls)) if re.match(r"(Redefined a|A)djusted diluted EPS", ls[k]))
    cents = lambda x: [round(z * 100) for z in nums(re.sub(r"\([\d.]+ \| \)%|[\d.]+%", "", "|" + x.split("|", 1)[1]))]
    items = [cents(x) for x in ls[i + 1:j] if not x.startswith("Original")]
    ann = [x[2] for x in items]
    r_, a_ = cents(rep)[2], cents(ls[j])[2]
    assert r_ == round(by_q[f"Q4 {fy}"]["fy_actual"]["eps_normalized"] * 100) and r_ + sum(ann) == a_, (fy, r_, ann, a_)
    CHECKLIST.setdefault(path(REL[sid]), []).extend(x.strip() for x in ls[i:j + 1])
    ch, be = sum(z for z in ann if z > 0), -sum(z for z in ann if z < 0)
    dist = ch > r_ or be > r_ - be
    assert not dist, fy
    T.append({"fy": fy, "basis": "altria", "published": PUB[sid], "source": sid, "listed_items_m": float(ch), "earnings_m": float(r_), "benefit": False, "distorted": dist,
              "words": f"the charges the release's table of special items lists, in cents per share, against reported diluted EPS (listed benefits: {be})"})

# ── guides: each filing that prints a new fiscal-year reported EPS range, and each quarter's release ──
def G(sid, fy, rng, q, doc, adj, note, rel=None):
    r = rel or REL[sid]
    lo, hi = (f"{x:.2f}" for x in rng)
    assert re.search(rf"\${lo} to \${hi}", q), q
    a = f"range of ${adj[0]:.2f} to ${adj[1]:.2f}"          # in any document of the same filing
    quote(next(x for x in (f"{ACC[sid][1]}/{ACC[sid][0]}/{os.path.basename(z)}" for z in sorted(glob.glob(os.path.join(D, ACC[sid][1], ACC[sid][0], "*.rows.txt"))))
               if norm(a) in norm(text(x))), a)
    return {"published": PUB[sid], "source": sid, "doc": doc, "fy": fy, "basis": "altria", "measure": "reported", "eps_guide": list(rng), "eps_quote": quote(r, q),
            "note": f"adjusted ${adj[0]:.2f} to ${adj[1]:.2f} beside it, shown only; {note}", "adjusted_guide": list(adj)}


GUIDES = [
    G("MO30", 2010, (1.78, 1.82), "Altria forecasts that its 2010 full-year guidance for reported diluted EPS will be in the range of $1.78 to $1.82.", "Q4 2009 release", (1.85, 1.89), "the reported range includes estimated charges of $0.07 per share"),
    G("MO32", 2010, (1.78, 1.82), "Altria reaffirms that its 2010 full-year guidance for reported diluted EPS is expected to be in the range of $1.78 to $1.82.", "Q1 2010 release", (1.85, 1.89), "the reported range includes estimated charges of $0.07 per share"),
    G("MO33", 2010, (1.81, 1.85), "Altria raises its 2010 full-year guidance for reported diluted EPS from a range of $1.78 to $1.82 to a range of $1.81 to $1.85", "Q2 2010 release", (1.87, 1.91), "the reported range includes estimated net charges of $0.06 per share"),
    G("MO35", 2010, (1.83, 1.87), "Altria raises its 2010 full-year guidance for reported diluted EPS from a range of $1.81 to $1.85 to a range of $1.83 to $1.87", "Q3 2010 release", (1.87, 1.91), "the reported range includes estimated net charges of $0.04 per share"),
    G("MO36", 2011, (2.00, 2.06), "Altria forecasts that 2011 full-year guidance for reported diluted EPS will be in the range of $2.00 to $2.06.", "Q4 2010 release", (2.01, 2.07), "the reported range includes estimated net charges of $0.01 per share"),
    G("MO38", 2011, (2.00, 2.06), "Altria reaffirms its 2011 full-year guidance for reported diluted EPS to be in the range of $2.00 to $2.06.", "Q1 2011 release", (2.01, 2.07), "the reported range includes estimated net charges of $0.01 per share"),
    G("MO39", 2011, (1.70, 1.76), "Altria revises its 2011 full-year guidance for reported diluted EPS from a range of $2.00 to $2.06 to a range of $1.70 to $1.76, reflecting the charge associated with the leveraged lease transactions discussed above.", "8-K of 2011-06-09", (2.01, 2.07), "the reported range includes the leveraged lease charge of the quarter to June 2011"),
    G("MO40", 2011, (1.70, 1.76), "in connection with a Philip Morris Capital Corporation (PMCC) leveraged lease charge, to be in the range of $1.70 to $1.76.", "Q2 2011 release", (2.01, 2.07), "the reported range includes estimated net charges of $0.31 per share"),
    G("MO42", 2011, (1.60, 1.66), "Altria revises its 2011 full-year guidance for reported diluted EPS from a range of $1.70 to $1.76 to a range of $1.60 to $1.66", "Q3 2011 release", (2.01, 2.07), "the reported range includes estimated total net charges of $0.41 per share"),
    G("MO43", 2011, (1.58, 1.64), "Altria revises its 2011 full-year guidance for reported diluted EPS from a range of $1.60 to $1.66 to a range of $1.58 to $1.64", "8-K of 2011-12-02", (2.01, 2.07), "the reported range includes four cents per share of tobacco and health judgments", rel=COVER["MO43"] if "Altria revises its 2011 full-year guidance for reported diluted EPS" not in text(REL["MO43"]) else None),
    G("MO44", 2012, (2.14, 2.20), "Altria forecasts that 2012 full-year reported diluted EPS will be in the range of $2.14 to $2.20.", "Q4 2011 release", (2.17, 2.23), "the reported range includes estimated charges of $0.03 per share"),
    G("MO46", 2012, (2.14, 2.20), "Altria reaffirms its 2012 full-year guidance for reported diluted EPS to be in the range of $2.14 to $2.20.", "Q1 2012 release", (2.17, 2.23), "the reported range includes estimated charges of $0.03 per share"),
    G("MO47", 2012, (2.25, 2.31), "guidance from a range of $2.14 to $2.20 to a range of $2.25 to $2.31", "8-K of 2012-05-16", (2.17, 2.23), "the reported range includes gains of $0.11 per share from SABMiller’s transactions", rel=COVER["MO47"]),
    G("MO48", 2012, (2.28, 2.34), "guidance from a range of $2.25 to $2.31 to a range of $2.28 to $2.34", "8-K of 2012-05-22", (2.17, 2.23), "the reported range includes a further benefit of $0.03 per share from the leveraged lease agreement", rel=COVER["MO48"]),
    G("MO49", 2012, (2.29, 2.33), "Altria revises its 2012 full-year guidance for reported diluted EPS from a range of $2.28 to $2.34 to a range of $2.29 to $2.33.", "Q2 2012 release", (2.19, 2.23), "the reported range includes estimated total net income of $0.10 per share from special items"),
    G("MO50", 2012, (1.96, 2.00), "from a range of $2.29 to $2.33 to a range of $1.96 to $2.00, reflecting the Estimated Charge.", "8-K of 2012-08-06", (2.19, 2.23), "the reported range includes the estimated charge of the tender offer for notes", rel=COVER["MO50"]),
    G("MO51", 2012, (2.01, 2.05), "from a range of $1.96 to $2.00 to a range of $2.01 to $2.05, reflecting the Estimated Charge.", "8-K of 2012-08-20", (2.19, 2.23), "the reported range includes the estimated charge of the tender offer for notes", rel=COVER["MO51"]),
    G("MO52", 2012, (2.03, 2.07), "from a range of $2.01 to $2.05 to a range of $2.03 to $2.07, reflecting an income tax benefit", "8-K of 2012-09-05", (2.19, 2.23), "the reported range includes the charge of the tender offer for notes and an income tax benefit", rel=COVER["MO52"]),
    G("MO53", 2012, (2.03, 2.07), "Altria reaffirms its 2012 full-year guidance for reported diluted EPS in a range of $2.03 to $2.07.", "Q3 2012 release", (2.19, 2.23), "the reported range includes estimated total net expenses of $0.16 per share"),
    G("MO54", 2013, (2.34, 2.40), "Altria forecasts that 2013 full-year reported diluted EPS will be in the range of $2.34 to $2.40.", "Q4 2012 release", (2.35, 2.41), "the reported range includes estimated SABMiller special items"),
    G("MO56", 2013, (2.49, 2.55), "Altria has revised its guidance for 2013 full-year reported diluted EPS from a range of $2.34 to $2.40 to a range of $2.49 to $2.55 to reflect the impact of the NPM adjustment settlement described above.", "Q1 2013 release", (2.35, 2.41), "the reported range includes the credit of the NPM adjustment settlement"),
    G("MO57", 2013, (2.50, 2.56), "from a range of $2.49 to $2.55 to a range of $2.50 to $2.56 to reflect the impact of an additional $36 million credit", "8-K of 2013-06-11", (2.35, 2.41), "the reported range includes the credits of the NPM adjustment settlement", rel=COVER["MO57"]),
    G("MO58", 2013, (2.51, 2.56), "Altria revises its 2013 full-year guidance for reported diluted EPS from a range of $2.50 to $2.56 to a range of $2.51 to $2.56.", "Q2 2013 release", (2.36, 2.41), "the reported range includes the credits of the NPM adjustment settlement"),
    G("MO61", 2013, (2.57, 2.62), "from a range of $2.51 to $2.56 to a range of $2.57 to $2.62 to reflect the impact of the Arbitration Panel Decision.", "8-K of 2013-09-16", (2.36, 2.41), "the reported range includes the NPM adjustment credits"),
    G("MO62", 2013, (2.57, 2.62), "Altria reaffirms its guidance for 2013 full-year reported diluted EPS to be in a range of $2.57 to $2.62.", "Q3 2013 release", (2.36, 2.41), "the reported range includes the NPM adjustment credits"),
    G("MO63", 2013, (2.22, 2.27), "from a range of $2.57 to $2.62 to a range of $2.22 to $2.27, reflecting the Estimated Charge.", "8-K of 2013-10-28", (2.36, 2.41), "the reported range includes the estimated charge of the tender offer for notes and the NPM adjustment credits"),
    G("MO64", 2013, (2.23, 2.28), "from a range of $2.22 to $2.27 to a range of $2.23 to $2.28, reflecting the Estimated Charge.", "8-K of 2013-11-12", (2.36, 2.41), "the reported range includes the charge of the tender offer for notes and the NPM adjustment credits"),
]

# ── dividends and share repurchase programs: the first filing that states each ──
DV = lambda sid, q, s, rel=None, kind="declared": {"published": PUB[sid], "source": sid, "quarterly": q, "basis": "altria", "kind": kind, "quote": quote(rel or REL[sid], s)}
assert round(0.38 * 1.079, 2) == 0.41                      # the remarks of 2011-09-07 state the increase, not the new rate
DIV = [DV("MO31", 0.35, "Board of Directors approved a 2.9% increase in the quarterly dividend to $0.35 per common share.", TENK["MO31"]),
       DV("MO34", 0.38, "2010 annualized dividend rate is based on $0.38 per common share, declared Aug 27, 2010"),
       DV("MO41", 0.41, "with our most recent increase of 7.9% at the end of last month", kind="declared, 7.9% above $0.38"),
       DV("MO52", 0.44, "Last month, our Board increased Altria's dividend by 7.3% to an annualized rate of $1.76 per common share"),
       DV("MO60", 0.48, "increased Altria’s dividend by 9.1% to an annualized rate of $1.92 per share.")]
BP = lambda sid, w, s, rel=None: {"published": PUB[sid], "source": sid, "words": w, "quote": quote(rel or REL[sid], s)}
PROGRAMS = [BP("MO36", "a $1.0 billion program", "Altria announces a new $1.0 billion share repurchase program"),
            BP("MO42", "a second $1 billion program", "Altria’s Board authorized a new $1 billion share repurchase program, which Altria intends to complete by the end of 2012."),
            BP("MO53", "the program expanded to $1.5 billion", "authorized the expansion of the current share repurchase program from $1.0 billion to $1.5 billion."),
            BP("MO56", "a $300 million program", "Altria announces a new $300 million share repurchase program"),
            BP("MO59", "the program expanded to $1 billion", "authorized a $700 million expansion of Altria’s current April 2013 share repurchase program from $300 million to $1 billion.")]

# ── CLOUD (live from 2012-10-30): the reading of each 10-K in force from then ──
READS = [{"published": PUB[s], "source": s, "theme": "CLOUD", "applies": False, "words": f"the word 'cloud' is not in the FY{y} 10-K"}
         for s, y in (("MO45", 2011), ("MO55", 2012))]

F = copy.deepcopy(BASE)
F["_doc"] += DOC2
F["sources"].update(SOURCES)
F["history_vintages"] += VINT
F["one_off_tests"] += T
F["prints"] += P
F["guides"] += GUIDES
F["dividends"] += DIV
F["buyback_programs"], F["theme_reads"] = PROGRAMS, READS
assert dump(base_of(F)) == dump(BASE), "an earlier fact changed"
for lst in ("prints", "guides", "dividends", "history_vintages", "buyback_programs", "theme_reads"):
    assert [x["published"] for x in F[lst]] == sorted(x["published"] for x in F[lst]), lst
new = dump(F)
with open(os.path.join(D, "checklist_mo_2010.json"), "w", encoding="utf-8") as fh:
    json.dump({k: list(dict.fromkeys(v)) for k, v in CHECKLIST.items()}, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical to the committed sheet" if COMMITTED == new else "DIFFERS from the committed sheet")
    sys.exit(0 if COMMITTED == new else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: {len(SOURCES)} sources, {len(VINT)} 10-Ks, {len(P)} prints, {len(GUIDES)} guides added")
