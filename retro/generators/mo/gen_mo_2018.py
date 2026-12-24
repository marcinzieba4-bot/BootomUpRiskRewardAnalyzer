#!/usr/bin/env python3
"""
Extend retro/facts/MO.json (Altria Group, Inc., NYSE: MO, CIK 764180) with 2018-2021 from the filings' converted rows.

    python3 retro/tools/edgar.py index 764180 DIR
    python3 retro/tools/edgar.py fetch 764180 DIR --from 2017-10-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/mo/gen_mo_2018.py DIR            # appends to the 2008-2017 sheet (gen_mo.py, gen_mo_2010.py, gen_mo_2014.py)
    python3 -I retro/generators/mo/gen_mo_2018.py DIR --check    # compares with the committed sheet
    python3 -I retro/tools/verbatim.py DIR/checklist_mo_2018.json

The 2008-2017 sheet is the base: its part of the sheet must hash to BASE_SHA, and this script only appends. As before every figure is read
from its own labelled row, every rate is computed, every quoted sentence is asserted in its own filing. Each source's date is EDGAR's
acceptance time in ET: at or after 16:00, the next trading day. Only filings accepted by 2021-12-31 are read. Every figure is on the basis
'altria' (without Kraft Foods and Philip Morris International). Later ranges append with their own generator (retro/README.md, "MO").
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
START, CUT = "2018-01-01", "2021-12-31"
BASE_SHA = "470b0dbcc023bb0c1f28c2d616dbfaae8625143a8fe035681cabcee6a2b71bd5"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, _TXT = {}, {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MO")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}
DOC4 = " Extended to 2021 by retro/generators/mo/gen_mo_2018.py (retro/README.md, \"MO 2018-2021\"); every 2008-2017 fact unchanged."
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
LISTS = ("distributions", "history_vintages", "one_off_tests", "prints", "guides", "dividends", "deals", "events", "buyback_programs", "theme_reads")


def base_of(f):
    """The 2008-2017 sheet inside a longer one: every fact published before 2018, the words this range adds removed."""
    f = copy.deepcopy(f)
    f["_doc"] = f["_doc"].split(" Extended to 2021")[0]
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] < START]
    return f


with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
BASE = base_of(json.loads(COMMITTED))
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs from gen_mo_2014.py's sheet"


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


def pick(rel, labels, *after):
    """The row of the first line after the lines `after` whose first cell is one of `labels` (a line item's name changes with its sign)."""
    lines, i = text(rel).split("\n"), 0
    for a in after:
        i = next(k for k in range(i, len(lines)) if lines[k].strip() == a) + 1
    x = next(x for x in lines[i:] if x.split(" |")[0] in labels and " |" in x)
    CHECKLIST.setdefault(path(rel), []).append(x.strip())
    return nums(x[len(x.split(" |")[0]):])


_R = lambda q, sup: (f"{q} results, Form 8-K exhibit 99.1", sup)
_E = "EX-99.1__*.rows.txt"
ACC = {   # id: (accession, form folder, document, title, supports)
    "MO91": ("0000764180-18-000013", "eightk", _E, *_R("Q4 2017", "quarter and year to 2017-12-31, FY2018 adjusted EPS guidance, $1 billion share repurchase program")),
    "MO92": ("0000764180-18-000028", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2017", "five-year review 2013-2017, business and risk factors"),
    "MO93": ("0000764180-18-000036", "eightk", _E, *_R("Q1 2018", "quarter to 2018-03-31, FY2018 adjusted EPS guidance, $0.70 quarterly dividend")),
    "MO94": ("0000764180-18-000042", "eightk", _E, "Form 8-K, annual meeting of 2018-05-17", "share repurchase program expanded to $2 billion"),
    "MO95": ("0000764180-18-000070", "eightk", _E, *_R("Q2 2018", "quarter to 2018-06-30, FY2018 adjusted EPS guidance narrowed")),
    "MO96": ("0000764180-18-000092", "eightk", _E, *_R("Q3 2018", "quarter to 2018-09-30, FY2018 adjusted EPS guidance narrowed, $0.80 quarterly dividend")),
    "MO97": ("0001193125-18-344196", "eightk", _E, "Form 8-K, agreement to invest in Cronos Group Inc.", "45% stake for approximately $1.8 billion"),
    "MO98": ("0001193125-18-353970", "eightk", _E, "Form 8-K, investment in JUUL Labs, Inc.", "35% economic interest for $12.8 billion, signed and closed"),
    "MO99": ("0000764180-19-000010", "eightk", _E, *_R("Q4 2018", "quarter and year to 2018-12-31, FY2019 adjusted EPS guidance")),
    "MO100": ("0000764180-19-000023", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2018", "selected data 2014-2018, statements 2016-2018, business and risk factors"),
    "MO101": ("0001193125-19-068180", "eightk", _E, "Form 8-K, completion of the investment in Cronos Group Inc.", "approximately 45% interest"),
    "MO102": ("0000764180-19-000035", "eightk", _E, *_R("Q1 2019", "quarter to 2019-03-31, FY2019 adjusted EPS guidance")),
    "MO103": ("0000764180-19-000068", "eightk", _E, *_R("Q2 2019", "quarter to 2019-06-30, FY2019 adjusted EPS guidance, $1 billion share repurchase program, agreement on the on! oral nicotine pouches")),
    "MO104": ("0000764180-19-000074", "eightk", _E, "Form 8-K, discussions with Philip Morris International Inc.", "a potential all-stock merger of equals under discussion"),
    "MO105": ("0001193125-19-254165", "eightk", _E, "Form 8-K, end of the discussions with Philip Morris International Inc.", "FY2019 adjusted EPS guidance narrowed"),
    "MO106": ("0000764180-19-000080", "eightk", _E, *_R("Q3 2019", "quarter to 2019-09-30, FY2019 adjusted EPS guidance, $3.36 annualized dividend, impairment of the JUUL investment")),
    "MO107": ("0000764180-20-000005", "eightk", _E, *_R("Q4 2019", "quarter and year to 2019-12-31, FY2020 adjusted EPS guidance, impairment of the JUUL investment")),
    "MO108": ("0000764180-20-000018", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2019", "selected data 2015-2019, statements 2017-2019, business and risk factors"),
    "MO109": ("0000764180-20-000033", "eightk", _E, "Form 8-K, Federal Trade Commission complaint on the JUUL investment", "administrative complaint against Altria and JUUL"),
    "MO110": ("0000764180-20-000044", "eightk", _E, *_R("Q1 2020", "quarter to 2020-03-31, FY2020 adjusted EPS guidance withdrawn, share repurchase program rescinded")),
    "MO111": ("0000764180-20-000070", "eightk", _E, *_R("Q2 2020", "quarter to 2020-06-30, FY2020 adjusted EPS guidance re-established, $0.86 quarterly dividend")),
    "MO112": ("0000764180-20-000102", "eightk", _E, *_R("Q3 2020", "quarter to 2020-09-30, FY2020 adjusted EPS guidance narrowed, impairment of the JUUL investment")),
    "MO113": ("0000764180-21-000014", "eightk", _E, *_R("Q4 2020", "quarter and year to 2020-12-31, FY2021 adjusted EPS guidance, $2 billion share repurchase program")),
    "MO114": ("0000764180-21-000037", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2020", "statements 2018-2020, business and risk factors"),
    "MO115": ("0000764180-21-000064", "eightk", _E, *_R("Q1 2021", "quarter to 2021-03-31, FY2021 adjusted EPS guidance")),
    "MO116": ("0000764180-21-000102", "eightk", _E, "Form 8-K, agreement to sell Ste. Michelle Wine Estates", "all-cash sale for approximately $1.2 billion"),
    "MO117": ("0000764180-21-000106", "eightk", _E, *_R("Q2 2021", "quarter to 2021-06-30, FY2021 adjusted EPS guidance narrowed")),
    "MO118": ("0000764180-21-000116", "eightk", "8-K__*.rows.txt", "Form 8-K, completion of the sale of Ste. Michelle Wine Estates", "net cash proceeds of approximately $1.2 billion"),
    "MO119": ("0000764180-21-000125", "eightk", _E, *_R("Q3 2021", "quarter to 2021-09-30, FY2021 adjusted EPS guidance narrowed, $3.60 annualized dividend, share repurchase program expanded to $3.5 billion")),
}
REL = {k: f"{v[1]}/{v[0]}/{v[2]}" for k, v in ACC.items()}
PUB = {k: dated(v[0])[0] for k, v in ACC.items()}
assert all(START <= p <= CUT for p in PUB.values()) and list(PUB.values()) == sorted(PUB.values())
SOURCES = {k: {"published": PUB[k], "filed": dated(v[0])[1], "title": "Altria Group, Inc. " + v[3],
               "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{v[0].replace('-', '')}/{v[0]}-index.htm", "supports": v[4]}
           for k, v in ACC.items()}
assert not set(SOURCES) & set(BASE["sources"])
TENK = {"MO92": 2017, "MO100": 2018, "MO108": 2019, "MO114": 2020}
b = lambda x: round(x / 1000, 4)
pct = lambda a, c: round((c / a - 1) * 100, 1)
FIVE, ITEM6, STMT = "Summary of Operations:", "Item 6. Selected Financial Data.", ("Consolidated Statements of Earnings", "Consolidated Statements of Earnings (Losses)")
JUUL_ROW = "Impairment of JUUL equity securities"
JUUL_NOTE = "without the $%sM pre-tax impairment of JUUL equity securities, which carries no tax benefit and is in reported earnings"
TAX17_NOTE = "a net benefit for income taxes, after the enactment of the Tax Reform Act"
PRETAX = ("Earnings before income taxes", "Earnings before income taxes (2)", "Earnings (losses) before income taxes")
TAXES = ("Provision for income taxes", "(Benefit) provision for income taxes", "(Benefit) provision for income taxes (1)(2)", "Provision (benefit) for income taxes")

# ── vintages: four 10-Ks ──
_B = "Total smokeable products segment’s cigarettes shipment volume in the United States was %s"
Q_BUS = {"MO92": _B % "116.6 billion units in 2017, a decrease of 5.1% from 2016.", "MO100": _B % "109.8 billion units in 2018, a decrease of 5.8% from 2017.",
         "MO108": _B % "101.8 billion units in 2019, a decrease of 7.3% from 2018.", "MO114": _B % "101.4 billion units in 2020, a decrease of 0.4% from 2019."}
_L = "Various types of claims may be raised in these proceedings, including product liability, %s, antitrust, tax, contraband-related claims,"
Q_LIT = {k: _L % ("consumer protection" if y <= 2018 else "unfair trade practices") for k, y in TENK.items()}
Q_COMP = "The market for tobacco products is highly competitive, characterized by brand recognition and loyalty"
_G = "Significant federal, state and local governmental actions, including actions by the FDA, and various private sector actions may continue to have an adverse impact on "
Q_REG = {"MO92": _G + "our tobacco subsidiaries’ businesses", "MO100": _G + "us and our tobacco subsidiaries’ businesses",
         "MO108": _G + "us and our tobacco subsidiaries’ or our investees’ businesses", "MO114": _G + "us and our tobacco subsidiaries’ or our investees’ businesses"}


def vintage(sid, fy):
    """A 10-K's reported years (five with selected data, three where it gives statements only), its segments, its cash flow and its own words."""
    rel = REL[sid]
    for s in (Q_BUS[sid], Q_LIT[sid], Q_COMP, Q_REG[sid]):
        quote(rel, s)
    assert "cyclical" not in text(rel).lower(), (sid, "needs another reading")
    groups = ("Smokeable products", "Smokeless products" if fy <= 2019 else "Oral tobacco products", "Wine", "All other")
    stmt = (next(s for s in STMT if "\n" + s + "\n" in text(rel)),)
    if fy == 2017:
        nr, ex, oi, pt, tax, eps, sh = (pick(rel, labs, FIVE)[-5:] for labs in (
            ("Net revenues",), ("Excise taxes on products",), ("Operating income",), PRETAX, TAXES,
            ("Basic and Diluted EPS — net earnings attributable to Altria Group, Inc. (1)(2)",), ("Weighted average shares (millions) — Basic and Diluted",)))
        assert all(len(v) == 5 for v in (nr, ex, oi, pt, tax, eps, sh)), sid
    else:
        nr, ex, oi, pt, tax, eps = (pick(rel, labs, *stmt)[:3] for labs in (
            ("Net revenues",), ("Excise taxes on products",), ("Operating income",), PRETAX, TAXES,
            ("Diluted earnings per share attributable to Altria", "Diluted earnings (losses) per share attributable to Altria")))
        sh = row(rel, "Weighted-average shares for diluted EPS")
        assert all(len(v) == 3 for v in (nr, ex, oi, pt, tax, eps, sh)), sid
        if fy <= 2019:                                             # Item 6 still gives five years of EPS (and of revenues before excise taxes)
            five = pick(rel, ("Diluted EPS— net earnings attributable to Altria (1)(2)", "Diluted EPS — net earnings (losses) attributable to Altria (1)(2)(3)(4)"), ITEM6)[-5:]
            assert five[:3] == eps, (sid, five, eps)
            eps = five
        else:
            quote(rel, "Item 6 has been omitted because it is no longer required as a result of recent amendments to Regulation S-K.")
    cfo = pick(rel, ("Net cash provided by operating activities", "Net cash provided by (used in) operating activities"), "Consolidated Statements of Cash Flows")[0]
    capex = -row(rel, "Capital expenditures", "Consolidated Statements of Cash Flows")[0]
    assert cfo > 0 and capex > 0
    val = {g: row(rel, g, "Net Revenues:") for g in groups}
    assert all(len(v) == 3 for v in val.values()) and abs(sum(v[0] for v in val.values()) - nr[0]) < 0.5, (sid, val)
    x = [n - e for n, e in zip(nr, ex)]
    d = lambda v, f: {str(y): f(z) for y, z in sorted(zip(range(fy, fy - len(v), -1), v))}
    g = [[n, b(v[0]), pct(v[1], v[0]) if min(v[:2]) > 0 else None] for n, v in val.items()]
    pt0, extra = pt[0], {}
    if fy == 2017:
        assert tax[0] < 0
        extra = {"margin_note": TAX17_NOTE}
    if fy == 2019:                                                 # display only: the margin and tax rate without the impairment (no tax on it)
        imp = row(rel, JUUL_ROW, *stmt)[0]
        pt0, extra = pt0 + imp, {"margin_note": JUUL_NOTE % f"{imp:,.0f}"}
    return {"published": PUB[sid], "source": sid, "fy_label": f"FY{fy % 100}", "kind": "vintage", "basis": "altria",
            "eps_normalized": d(eps, float), "revenue_usd_b": d(x, b), "op_margin": d([o / z * 100 for o, z in zip(oi, x)], lambda z: round(z, 2)),
            "diluted_shares_m": d(sh, float), "doc": f"the FY{fy} 10-K", "words_source": sid, "business_quote": Q_BUS[sid],
            "litigation_quote": Q_LIT[sid], "competition_quote": Q_COMP, "regulation_quote": Q_REG[sid], "groups": g,
            "groups_basis": f"FY{fy % 100:02d} net revenues including excise taxes, by segment (FY{fy} 10-K)", "check_year": fy,
            "check_pretax_margin": round(pt0 / x[0] * 100, 2), "tax_rate": round(tax[0] / pt0, 4), **extra, "prev_fy_op_margin": round(oi[0] / x[0] * 100, 2),
            "prev_fy_sales_growth": pct(x[1], x[0]), "fcf_label": f"FY{fy % 100:02d}", "fcf_b": b(cfo - capex),
            "raw": {"pretax_m": pt[0], "tax_m": tax[0], "cfo_m": cfo, "capex_m": capex}}


VINT = [vintage(s, y) for s, y in TENK.items()]

# ── prints ──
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



ATTR = ("Basic and diluted earnings per share attributable to Altria Group, Inc.", "Basic and diluted earnings per share attributable to Altria",
        "Basic and diluted earnings (losses) per share attributable to Altria", "Diluted earnings per share attributable to Altria",
        "Diluted earnings (losses) per share attributable to Altria")
EXCISE = "Excise taxes on products 1"                      # the footnote mark is in the label


def scope(q, y):
    if y == 2017:
        s = "Nat Sherman (acquired in January 2017) in this year's figures only"
    elif (y, q) in ((2019, 3), (2019, 4), (2020, 1), (2020, 2)):
        s = "the on! oral nicotine pouches (acquired in August 2019) in this year's figures only"
    else:
        s = "the same businesses in both quarters"
    return s + "; smokeable products are cigarettes and cigars"


def prnt(sid, quarter, next_print):
    """A quarter from the release: Schedule 1 (statement), Schedule 2 (segments), the excise tax detail and the cigarette volume table."""
    rel, q, y = REL[sid], int(quarter[1]), int(quarter[-4:])
    s1, s2 = "Schedule 1", "Schedule 2"
    nr, ex, oi = (row(rel, lab, s1) for lab in ("Net revenues", EXCISE, "Operating income"))
    eps, dil = pick(rel, ATTR, s1), diluted(rel, s1)
    ex = ex[-2:]
    head = text(rel).split("\n")
    head = head[head.index(s2):]
    assert next(x for x in head if x.endswith("| Total")) == f"Smokeable Products | {'Smokeless' if y <= 2019 else 'Oral Tobacco'} Products | Wine | All Other | Total", quarter
    now, pri = (row(rel, str(k), s2, "Net Revenues", exact=False) for k in (y, y - 1))
    oc1, oc0 = (row(rel, str(k), s2, "Operating Companies Income", exact=False) for k in (y, y - 1))
    e = row(rel, "Smokeable products", "The segment detail of excise taxes on products sold is as follows:")
    v = row(rel, "Total cigarettes")[:3]
    r = {"nr_m": nr[0], "nr_prior_m": nr[1], "ex_m": ex[0], "ex_prior_m": ex[1], "oi_m": oi[0], "oi_prior_m": oi[1], "fx_m": 0.0,
         "cig_nr_m": now[0], "cig_nr_prior_m": pri[0], "cig_ex_m": e[0], "cig_ex_prior_m": e[1], "cig_oci_m": oc1[0], "cig_oci_prior_m": oc0[0],
         "vol_b": v[0] / 1000, "vol_prior_b": v[1] / 1000, "vol_stated_pct": v[2], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": dil[0]}
    assert abs(now[-1] - nr[0]) < 0.5 and abs(pri[-1] - nr[1]) < 0.5 and abs((v[0] / v[1] - 1) * 100 - v[2]) < 0.35, (quarter, now, v)
    op = row(rel, "Operations", s2, "Net Revenues", exact=False)[-1]
    assert abs(nr[0] - nr[1] - op) < 0.5, (quarter, "a special item in net revenues")        # the release's reconciliation lists none
    p = {"quarter": quarter, "fy": y, "q": q, "published": PUB[sid], "source": sid, "release": when(ACC[sid][0]).date().isoformat(),
         "release_time": SOURCES[sid]["filed"], "basis": "altria", "raw": r, **derived(r), "next_print": next_print, "segment": "Smokeable products",
         "scope_note": scope(q, y), "xc_note": "the release states no currency effect: the business sells in the United States"}
    assert "before the open" in p["release_time"], quarter
    return p


IDS = {"Q4 2017": "MO91", "Q1 2018": "MO93", "Q2 2018": "MO95", "Q3 2018": "MO96", "Q4 2018": "MO99", "Q1 2019": "MO102", "Q2 2019": "MO103", "Q3 2019": "MO106",
       "Q4 2019": "MO107", "Q1 2020": "MO110", "Q2 2020": "MO111", "Q3 2020": "MO112", "Q4 2020": "MO113", "Q1 2021": "MO115", "Q2 2021": "MO117", "Q3 2021": "MO119"}
WHEN = {1: "late April", 2: "late July", 3: "late October", 4: "late January"}
P = []
for q, sid in IDS.items():
    n, y = int(q[1]) % 4 + 1, int(q[-4:]) + (q[1] == "4")
    P.append(prnt(sid, q, f"Q{n} {y} results ({WHEN[n]} {y + (n == 4)})"))
by_q = {p["quarter"]: p for p in BASE["prints"] + P}
RECAST = []
for p in P:                                                # the year-ago column is the year-ago release's own, else listed
    o = by_q[f"Q{p['q']} {p['fy'] - 1}"]["raw"]
    for k in ("nr_m", "ex_m", "oi_m", "cig_nr_m", "cig_ex_m", "cig_oci_m", "vol_b", "eps_q"):
        now = p["raw"]["eps_q_prior" if k == "eps_q" else k.replace("_m", "_prior_m").replace("vol_b", "vol_prior_b")]
        if round(now, 3) != round(o[k], 3):
            RECAST.append((p["quarter"], k, o[k], now))
print("year-ago figures that differ from the year-ago release:", RECAST)


def actual(sid, sch, fy):
    """A Q4 release's full-year statement, both years."""
    rel = REL[sid]
    nr, ex, oi, eps, pt, tax = (pick(rel, labs, sch) for labs in (("Net revenues",), (EXCISE,), ("Operating income",), ATTR, PRETAX, TAXES))
    ex, sh = ex[-2:], diluted(rel, sch)
    f = lambda i: {"eps_normalized": eps[i], "revenue_usd_b": b(nr[i] - ex[i]), "diluted_shares_m": sh[i]}
    nx = [nr[i] - ex[i] for i in (0, 1)]
    pt0, extra = pt[0], {}
    if fy == 2017:
        extra = {"margin_note": TAX17_NOTE}
    if fy == 2019:                                         # display only: without the impairment, which the table of special items shows with no tax
        imp = row(rel, JUUL_ROW, sch)
        t = next(x for x in text(rel).split("\n") if x.startswith(JUUL_ROW + " |") and "| — |" in x and "4.60" in x and len(nums(x[len(JUUL_ROW):])) == 5)
        CHECKLIST.setdefault(path(rel), []).append(t.strip())
        assert nums(t[len(JUUL_ROW):])[:3] == [imp[0], 0.0, imp[0]], t
        pt0, extra = pt0 + imp[0], {"margin_note": JUUL_NOTE % f"{imp[0]:,.0f}"}
    return {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "basis": "altria", **f(0), "restates": {str(fy - 1): f(1)},
            "op_margin": round(oi[0] / nx[0] * 100, 2), "sales_growth": pct(nx[1], nx[0]), "pretax_margin": round(pt0 / nx[0] * 100, 2),
            "tax_rate": round(tax[0] / pt0, 4), **extra}


for fy, v in zip(range(2017, 2021), VINT):                 # the 10-K repeats the release's year
    a = by_q[f"Q4 {fy}"]["fy_actual"] = actual(IDS[f"Q4 {fy}"], "Schedule 3", fy)
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        assert v[k][str(fy)] == a[k] and v[k][str(fy - 1)] == a["restates"][str(fy - 1)][k], (fy, k, v[k], a)
    assert v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["prev_fy_op_margin"] == a["op_margin"], (fy, v["check_pretax_margin"], a)
_old = {}
for v in BASE["history_vintages"] + VINT:                  # a year on the basis 'altria' that a later 10-K restates
    if v["basis"] == "altria":
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            for y, z in v[k].items():
                if (k, y) in _old and _old[(k, y)] != z:
                    print("restated by", v["source"], k, y, _old[(k, y)], "->", z)
                _old[(k, y)] = z

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each Q4 release's own table of special items, cents per share ──
T = []
usd = lambda c: f"${c / 100:.2f}" if c >= 0 else f"$({-c / 100:.2f})"
for fy in range(2017, 2021):
    sid = IDS[f"Q4 {fy}"]
    ls = text(REL[sid]).split("\n")
    rep = next(x for x in ls if x.startswith("Reported diluted EPS |") and len(re.findall(r"\d\.\d\d", x)) == 4 and "| to |" not in x)
    i = ls.index(rep)
    j = next(k for k in range(i, len(ls)) if ls[k].startswith("Adjusted diluted EPS |"))
    # drop the change columns, then the last two figures are the full year and the year before it
    cents = lambda x: [round(z * 100) for z in nums(re.sub(r" \| \(?[\d.]+\+?( \| )?\)?%\+?", "", "|" + x.split("|", 1)[1]))][-2]
    items = [re.sub(r"^(.*?) \d \|", r"\1 |", x) for x in ls[i + 1:j]]
    ann = [cents(x) for x in items]
    r_, a_ = cents(rep), cents(ls[j])
    assert r_ == round(by_q[f"Q4 {fy}"]["fy_actual"]["eps_normalized"] * 100) and r_ + sum(ann) == a_, (fy, r_, ann, a_)
    CHECKLIST.setdefault(path(REL[sid]), []).extend(x.strip() for x in ls[i:j + 1])
    ch, be = sum(z for z in ann if z > 0), -sum(z for z in ann if z < 0)
    loss = ch > r_
    assert loss or be <= r_ - be, (fy, "a year distorted by benefits needs its encoding")
    assert loss == (fy == 2019) and (not loss or r_ < 0), (fy, ch, be, r_)
    t = {"fy": fy, "basis": "altria", "published": PUB[sid], "source": sid, "listed_items_m": float(ch), "earnings_m": float(r_), "benefit": False, "distorted": loss}
    if loss:
        juul = cents(next(x for x in items if x.startswith(JUUL_ROW)))
        t["words"] = (f"a loss of {usd(r_)} a share as reported, after listed one-off charges of {usd(ch)} a share ({usd(juul)} of it the impairment of JUUL equity securities) and "
                      f"benefits of {usd(be)}; the company's adjusted {usd(a_)} also leaves out asset impairment, exit, implementation and acquisition-related costs, which recur, "
                      "so no figure without the one-offs alone is published")
    else:
        t["words"] = f"the charges the release's table of special items lists, in cents per share, against reported diluted EPS (listed benefits: {be})"
    T.append(t)
    print("one-offs", fy, "charges", ch, "benefits", be, "reported", r_, "adjusted", a_, "distorted", loss)


# ── guides: each filing that prints a new fiscal-year EPS range, and each quarter's release; adjusted EPS only, as from 2015 ──
def G(sid, fy, rng, q, doc, note):
    lo, hi = (f"{x:.2f}" for x in rng)
    assert re.search(rf"\${lo} to \${hi}", q), q
    assert not re.search(r"reported diluted (EPS|earnings per share)[^.]{0,60}range of", norm(text(REL[sid]))), (sid, "a reported range is given")
    return {"published": PUB[sid], "source": sid, "doc": doc, "fy": fy, "basis": "altria", "measure": "adjusted", "eps_guide": list(rng), "eps_quote": quote(REL[sid], q), "note": note}


NR = "no range for reported EPS is given; the adjusted figure leaves out the special items the release lists"
WITHDRAWN = {"published": PUB["MO110"], "source": "MO110", "doc": "Q1 2020 release", "fy": 2020, "basis": "altria", "measure": "adjusted", "withdrawn": True,
             "eps_quote": quote(REL["MO110"], "Altria withdraws its full-year 2020 adjusted diluted EPS guidance of $4.39 to $4.51"),
             "note": "a withdrawal voids every earlier guide for the year"}
GUIDES = [
    G("MO91", 2018, (3.90, 4.03), "Altria forecasts 2018 full-year adjusted diluted EPS to be in a range of $3.90 to $4.03, which excludes a $0.09 tax expense for a tax basis adjustment related to the Deemed Repatriation Tax.", "Q4 2017 release", NR),
    G("MO93", 2018, (3.90, 4.03), "Altria reaffirms its guidance for 2018 full-year adjusted diluted EPS to be in a range of $3.90 to $4.03,", "Q1 2018 release", NR),
    G("MO95", 2018, (3.94, 4.03), "Altria tightens its guidance for 2018 full-year adjusted diluted EPS to be in a range of $3.94 to $4.03,", "Q2 2018 release", NR),
    G("MO96", 2018, (3.95, 4.03), "Altria tightens its guidance for 2018 full-year adjusted diluted EPS to be in a range of $3.95 to $4.03,", "Q3 2018 release", NR),
    G("MO99", 2019, (4.15, 4.27), "Altria forecasts its guidance for 2019 full-year adjusted diluted EPS to be in a range of $4.15 to $4.27,", "Q4 2018 release", NR),
    G("MO102", 2019, (4.15, 4.27), "Altria reaffirms its guidance for 2019 full-year adjusted diluted EPS to be in a range of $4.15 to $4.27,", "Q1 2019 release", NR),
    G("MO103", 2019, (4.15, 4.27), "Altria reaffirms its guidance for 2019 full-year adjusted diluted EPS to be in a range of $4.15 to $4.27,", "Q2 2019 release", NR),
    G("MO105", 2019, (4.19, 4.27), "Altria tightens its guidance for 2019 full-year adjusted diluted EPS to a range of $4.19 to $4.27 from a range of $4.15 to $4.27.", "8-K of 2019-09-25", "no range for reported EPS is given; the adjusted figure leaves out special items"),
    G("MO106", 2019, (4.19, 4.27), "Altria reaffirms its guidance for 2019 full-year adjusted diluted EPS to be in a range of $4.19 to $4.27,", "Q3 2019 release", NR),
    G("MO107", 2020, (4.39, 4.51), "Altria expects its 2020 full-year adjusted diluted EPS to be in a range of $4.39 to $4.51,", "Q4 2019 release", NR),
    WITHDRAWN,
    G("MO111", 2020, (4.21, 4.38), "Altria expects its 2020 full-year adjusted diluted EPS to be in a range of $4.21 to $4.38,", "Q2 2020 release", NR),
    G("MO112", 2020, (4.30, 4.38), "Altria now expects its 2020 full-year adjusted diluted EPS to be in a range of $4.30 to $4.38,", "Q3 2020 release", NR),
    G("MO113", 2021, (4.49, 4.62), "Altria expects its 2021 full-year adjusted diluted EPS to be in a range of $4.49 to $4.62,", "Q4 2020 release", NR),
    G("MO115", 2021, (4.49, 4.62), "Altria reaffirms its guidance for 2021 full-year adjusted diluted EPS to be in a range of $4.49 to $4.62,", "Q1 2021 release", NR),
    G("MO117", 2021, (4.56, 4.62), "Altria narrows its guidance for 2021 full-year adjusted diluted EPS to be in a range of $4.56 to $4.62,", "Q2 2021 release", NR),
    G("MO119", 2021, (4.58, 4.62), "Altria narrows its guidance for 2021 full-year adjusted diluted EPS to be in a range of $4.58 to $4.62,", "Q3 2021 release", NR),
]

# ── dividends, share repurchase programs and deals: the first filing that states each ──
DV = lambda sid, q, s: {"published": PUB[sid], "source": sid, "quarterly": q, "basis": "altria", "kind": "declared", "quote": quote(REL[sid], s)}
DIV = [DV("MO93", 0.70, "increased the regular quarterly dividend by 6.1% to $0.70 per share to reflect final 2017 financial results."),
       DV("MO96", 0.80, "increased the regular quarterly dividend by 14.3% to $0.80 per share."),
       DV("MO106", 0.84, "Altria’s current annualized dividend rate is $3.36 per share"),
       DV("MO111", 0.86, "declared an increase in the quarterly dividend to $0.86 per share from $0.84 per share."),
       DV("MO119", 0.90, "Altria’s current annualized dividend rate is $3.60 per share")]
BP = lambda sid, w, s: {"published": PUB[sid], "source": sid, "words": w, "quote": quote(REL[sid], s)}
PROGRAMS = [BP("MO91", "a new $1 billion program", "Altria’s Board has authorized a new $1 billion share repurchase program, which the company expects to complete by the end of 2018."),
            BP("MO94", "the program expanded to $2 billion", "Altria announces the expansion of its $1 billion share repurchase program to $2 billion, to be completed by the end of the second quarter of 2019."),
            BP("MO103", "a new $1 billion program", "Altria’s Board authorized a new $1 billion share repurchase program, which the company expects to complete by the end of 2020."),
            BP("MO110", "the program rescinded, none in force", "the Board rescinded Altria’s $1 billion share repurchase program that had a $500 million balance."),
            BP("MO113", "a new $2 billion program", "Altria’s Board authorized a new $2 billion share repurchase program, which Altria expects to complete by June 30, 2022."),
            BP("MO119", "the program expanded to $3.5 billion", "authorized the expansion of Altria’s existing $2 billion share repurchase program to $3.5 billion.")]
# 'closed_in': the quarter the deal closed (or the charge was booked) in; the text ends with the print whose year-ago quarter also holds it.
# 'ends_with': talks that ended leave the text with the print of that quarter
DL = lambda sid, deal, kind, words, s, closed=None, ends=None: {"published": PUB[sid], "source": sid, "deal": deal, "kind": kind, "words": words, **({"closed_in": closed} if closed else {}),
                                                                **({"ends_with": ends} if ends else {}), "quote": quote(REL[sid], s)}
CR, JU, PM_, ON, FTC, SM = ("Cronos Group Inc.", "JUUL Labs, Inc.", "Philip Morris International Inc.", "the on! oral nicotine pouches of the Burger Group",
                            "the Federal Trade Commission on the JUUL investment", "Ste. Michelle Wine Estates")
DEALS = [DL("MO97", CR, "agreed", "an equity investment, pending: text only", "The transaction represents a 45% equity stake in Cronos Group, at a price of CAD $16.25 per share, for an aggregate investment by Altria of approximately USD $1.8 billion"),
         DL("MO98", JU, "completed", "an equity investment signed and closed on 2018-12-20: no revenues from it", "Altria’s investment represents a 35% economic interest in JUUL, valuing the company at $38 billion.", "Q4 2018"),
         DL("MO101", CR, "completed", "an equity investment completed on 2019-03-08: no revenues from it", "Altria’s investment represents an approximate 45% economic and voting interest in Cronos Group with a warrant to acquire additional ownership at a price of CAD $19.00 per share", "Q1 2019"),
         DL("MO103", ON, "agreed", "pending: text only", "Altria entered into an agreement with Burger Söhne Holding AG (Burger Group) to acquire 80% ownership of certain companies of the Burger Group that will commercialize on! oral nicotine pouches."),
         DL("MO104", PM_, "discussions", "discussions: text only", "There can be no assurance that any agreement or transaction will result from these discussions."),
         DL("MO105", PM_, "ended", "the discussions ended: text only", "announced that merger discussions with Philip Morris International Inc. (PMI) (NYSE: PM) have ended.", None, "Q3 2019"),
         DL("MO106", JU, "impairment", "a non-cash charge below operating income", "Altria recorded a third-quarter non-cash pre-tax impairment charge of $4.5 billion related to its investment in JUUL.", "Q3 2019"),
         DL("MO106", ON, "completed", "completed in August 2019", "In August, Helix completed its acquisition of Burger Söhne Holding and its subsidiaries as well as certain affiliated companies (Burger Group) that commercialize on! oral nicotine pouches globally.", "Q3 2019"),
         DL("MO107", JU, "second impairment", "non-cash charges below operating income", "For 2019, Altria recorded a total of $8.6 billion in non-cash pre-tax impairment charges to its JUUL investment, bringing the value of its JUUL investment to $4.2 billion as of December 31, 2019.", "Q4 2019"),
         DL("MO109", FTC, "complaint", "an open proceeding: text only", "has filed an administrative complaint challenging Altria’s minority investment in JUUL Labs, Inc."),
         DL("MO112", JU, "third impairment", "a non-cash charge below operating income", "In the third quarter of 2020, Altria recorded a non-cash pre-tax impairment charge of $2.6 billion ($1.40 per share) due to the impairment of Altria’s equity securities in JUUL.", "Q3 2020"),
         DL("MO116", SM, "sale agreed", "a sale, pending: text only", "in an all-cash transaction with a purchase price of approximately $1.2 billion and the assumption of certain Ste. Michelle liabilities"),
         DL("MO118", SM, "sale completed", "a sale completed on 2021-10-01", "in exchange for net cash proceeds of approximately $1.2 billion and the assumption of certain liabilities", "Q4 2021")]

# ── the live themes, read on each 10-K in force (EV goes live on 2020-01-01, CRYPTO on 2020-10-21) ──
READS = []
for sid, y in TENK.items():
    t, k = norm(text(REL[sid])), f"the FY{y} 10-K"
    assert not re.search(r"(?i)streaming|amazon|petroleum reserves|crude oil|crypto|bitcoin|blockchain|digital currenc|electric vehicle|battery-electric", t), sid
    it = quote(REL[sid], "many of which are managed by third-party service providers (such as cloud providers)")
    clouds = re.findall(r"(?i)\bcloud\w*(?: \w+)?", t)
    assert set(clouds) <= {"cloud providers", "Cloud Computing"} and (y > 2017 or len(clouds) == 1), (sid, clouds)
    shop = re.findall(r"(?i)e-commerce|electronic commerce|online retail", t)
    third = quote(REL[sid], "the sale of cigarettes by third parties over the Internet and by other means designed to avoid collection of applicable taxes")
    assert shop and set(shop) <= {"e-commerce"}, (sid, shop)
    ecom = (f"Altria makes tobacco products and wine and is no retailer or distributor of others' goods; {k} names e-commerce as an activity of its own "
            f"('{quote(REL[sid], 'engaging in marketing and e-commerce activities')}') and names '{third}' as a source of competition for PM USA")
    climate = quote(REL[sid], "can be influenced by variations in weather patterns, including those caused by climate change")
    n = len(re.findall(r"(?i)climate change|greenhouse|paris agreement|decarboni", t))
    assert n == (2 if y == 2020 else 1), (sid, n)
    crops = "tobacco leaf" if n == 1 else "tobacco leaf and grapes"
    if n == 2:
        quote(REL[sid], "smoke damage from fires, including those caused by climate change.")
    rs = [("CLOUD", f"{k} names cloud providers only as suppliers of the company's own information systems ('{it}')"), ("ECOMMERCE", ecom),
          ("STREAMING", f"the word 'streaming' is not in {k}, and Altria has no television or media business"),
          ("ENERGY_TRANSITION", f"Altria holds no oil, gas or coal reserves and no refining, and {k} names climate change only for {crops}, whose supply '{climate}'"
           if n == 1 else f"Altria holds no oil, gas or coal reserves and no refining, and {k} names climate change only for {crops}: tobacco supply '{climate}'")]
    if y >= 2018:
        rs.append(("EV", f"Altria makes no vehicles or vehicle parts and sells no fuel, and {k} does not name electric vehicles"))
    if y >= 2019:
        rs.append(("CRYPTO", f"Altria runs no payments network, bank, exchange or remittance business, and {k} does not name cryptocurrencies"))
    for th, w in rs:
        READS.append({"published": PUB[sid], "source": sid, "theme": th, "applies": False, "words": w})

F = copy.deepcopy(BASE)
F["_doc"] += DOC4
F["sources"].update(SOURCES)
for k, add in (("history_vintages", VINT), ("one_off_tests", T), ("prints", P), ("guides", GUIDES), ("dividends", DIV), ("deals", DEALS), ("buyback_programs", PROGRAMS),
               ("theme_reads", READS)):
    F[k] += add
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]) or k == "one_off_tests", k
assert dump(base_of(F)) == dump(BASE), "an earlier fact changed"
new = dump(F)
with open(os.path.join(D, "checklist_mo_2018.json"), "w", encoding="utf-8") as fh:
    json.dump({k: list(dict.fromkeys(v)) for k, v in CHECKLIST.items()}, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical to the committed sheet" if COMMITTED == new else "DIFFERS from the committed sheet")
    sys.exit(0 if COMMITTED == new else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: {len(SOURCES)} sources, {len(VINT)} 10-Ks, {len(P)} prints, {len(GUIDES)} guides added")
