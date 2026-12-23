#!/usr/bin/env python3
"""
Extend retro/facts/MO.json (Altria Group, Inc., NYSE: MO, CIK 764180) with 2014-2017 from the filings' converted rows.

    python3 retro/tools/edgar.py index 764180 DIR
    python3 retro/tools/edgar.py fetch 764180 DIR --from 2013-10-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/mo/gen_mo_2014.py DIR            # appends to the 2008-2013 sheet (gen_mo.py, then gen_mo_2010.py)
    python3 -I retro/generators/mo/gen_mo_2014.py DIR --check    # compares with the committed sheet
    python3 -I retro/tools/verbatim.py DIR/checklist_mo_2014.json

The 2008-2013 sheet is the base: its part of the sheet must hash to BASE_SHA, and this script only appends. As before every figure is read
from its own labelled row, every rate is computed, every quoted sentence is asserted in its own filing. Each source's date is EDGAR's
acceptance time in ET: at or after 16:00, the next trading day. Only filings accepted by 2017-12-31 are read. Every figure is on the basis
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
START, CUT = "2014-01-01", "2017-12-31"
BASE_SHA = "4230b7ec71dfbc3e7922e78d34ecd3d65cbc6e33a6c5028a885b26c61b8027ee"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, _TXT = {}, {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MO")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}
DOC3 = " Extended to 2017 by retro/generators/mo/gen_mo_2014.py (retro/README.md, \"MO 2014-2017\"); every 2008-2013 fact unchanged."
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
LISTS = ("distributions", "history_vintages", "one_off_tests", "prints", "guides", "dividends", "deals", "events", "buyback_programs", "theme_reads")


def base_of(f):
    """The 2008-2013 sheet inside a longer one: every fact published before 2014, the words this range adds removed."""
    f = copy.deepcopy(f)
    f["_doc"] = f["_doc"].split(" Extended to 2017")[0]
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] < START]
    return f


with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
BASE = base_of(json.loads(COMMITTED))
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs from gen_mo_2010.py's sheet"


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
    "MO65": ("0000764180-14-000011", "eightk", "EX-99.1__*.rows.txt", "Q4 2013 results, Form 8-K exhibit 99.1", "quarter and year to 2013-12-31, FY2014 EPS guidance"),
    "MO66": ("0000764180-14-000020", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, investor conference remarks of 2014-02-19", "agreement to buy the e-vapor business of Green Smoke"),
    "MO67": ("0000764180-14-000025", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2013", "five-year review 2009-2013, business and risk factors"),
    "MO68": ("0000764180-14-000033", "eightk", "EX-99.1__*.rows.txt", "Q1 2014 results, Form 8-K exhibit 99.1", "quarter to 2014-03-31, FY2014 reported EPS guidance raised, Green Smoke completed"),
    "MO69": ("0000764180-14-000057", "eightk", "EX-99.1__*.rows.txt", "Q2 2014 results, Form 8-K exhibit 99.1", "quarter to 2014-06-30, FY2014 EPS guidance narrowed, $1 billion share repurchase program"),
    "MO70": ("0000764180-14-000071", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, investor conference remarks of 2014-09-03", "$2.08 annual dividend, FY2014 adjusted guidance reaffirmed"),
    "MO71": ("0000764180-14-000080", "eightk", "EX-99.1__*.rows.txt", "Q3 2014 results, Form 8-K exhibit 99.1", "quarter to 2014-09-30, FY2014 EPS guidance"),
    "MO72": ("0000764180-15-000006", "eightk", "EX-99.1__*.rows.txt", "Q4 2014 results, Form 8-K exhibit 99.1", "quarter and year to 2014-12-31, FY2015 adjusted EPS guidance"),
    "MO73": ("0000764180-15-000022", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2014", "five-year review 2010-2014, business and risk factors"),
    "MO74": ("0000764180-15-000033", "eightk", "EX-99.1__*.rows.txt", "Q1 2015 results, Form 8-K exhibit 99.1", "quarter to 2015-03-31, FY2015 adjusted EPS guidance"),
    "MO75": ("0000764180-15-000070", "eightk", "EX-99.1__*.rows.txt", "Q2 2015 results, Form 8-K exhibit 99.1", "quarter to 2015-06-30, FY2015 adjusted EPS guidance raised, $1 billion share repurchase program"),
    "MO76": ("0000764180-15-000078", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, investor conference remarks of 2015-09-09", "$2.26 annual dividend, FY2015 adjusted guidance reaffirmed"),
    "MO77": ("0000764180-15-000082", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, statement on Anheuser-Busch InBev's proposal for SABMiller", "the proposal and Altria's holding in SABMiller"),
    "MO78": ("0000764180-15-000093", "eightk", "EX-99.1__*.rows.txt", "Q3 2015 results, Form 8-K exhibit 99.1", "quarter to 2015-09-30, FY2015 adjusted EPS guidance"),
    "MO79": ("0000764180-15-000096", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, Anheuser-Busch InBev's firm offer for SABMiller", "terms of the offer Altria supports"),
    "MO80": ("0000764180-16-000110", "eightk", "EX-99.1__*.rows.txt", "Q4 2015 results, Form 8-K exhibit 99.1", "quarter and year to 2015-12-31, FY2016 adjusted EPS guidance"),
    "MO81": ("0000764180-16-000128", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2015", "five-year review 2011-2015, business and risk factors"),
    "MO82": ("0000764180-16-000141", "eightk", "EX-99.1__*.rows.txt", "Q1 2016 results, Form 8-K exhibit 99.1", "quarter to 2016-03-31, FY2016 adjusted EPS guidance"),
    "MO83": ("0000764180-16-000186", "eightk", "EX-99.1__*.rows.txt", "Q2 2016 results, Form 8-K exhibit 99.1", "quarter to 2016-06-30, FY2016 adjusted EPS guidance raised"),
    "MO84": ("0000764180-16-000196", "eightk", "EX-99.1__*.rows.txt", "Form 8-K, completion of the Anheuser-Busch InBev and SABMiller combination", "FY2016 adjusted EPS guidance lowered for the reporting lag, share repurchase program expanded to $3 billion"),
    "MO85": ("0000764180-16-000209", "eightk", "EX-99.1__*.rows.txt", "Q3 2016 results, Form 8-K exhibit 99.1", "quarter to 2016-09-30, FY2016 adjusted EPS guidance, $0.61 quarterly dividend"),
    "MO86": ("0000764180-17-000010", "eightk", "EX-99.1__*.rows.txt", "Q4 2016 results, Form 8-K exhibit 99.1", "quarter and year to 2016-12-31, FY2017 adjusted EPS guidance, Nat Sherman acquired"),
    "MO87": ("0000764180-17-000028", "tenk", "10-K__*.rows.txt", "Form 10-K for fiscal 2016", "five-year review 2012-2016, business and risk factors"),
    "MO88": ("0000764180-17-000047", "eightk", "EX-99.1__*.rows.txt", "Q1 2017 results, Form 8-K exhibit 99.1", "quarter to 2017-03-31, FY2017 adjusted EPS guidance"),
    "MO89": ("0000764180-17-000096", "eightk", "EX-99.1__*.rows.txt", "Q2 2017 results, Form 8-K exhibit 99.1", "quarter to 2017-06-30, FY2017 adjusted EPS guidance, share repurchase program expanded to $4 billion"),
    "MO90": ("0000764180-17-000123", "eightk", "EX-99.1__*.rows.txt", "Q3 2017 results, Form 8-K exhibit 99.1", "quarter to 2017-09-30, FY2017 adjusted EPS guidance, $0.66 quarterly dividend"),
}
REL = {k: f"{v[1]}/{v[0]}/{v[2]}" for k, v in ACC.items()}
COVER = {k: f"eightk/{v[0]}/8-K__*.rows.txt" for k, v in ACC.items() if v[1] == "eightk"}
PUB = {k: dated(v[0])[0] for k, v in ACC.items()}
assert all(START <= p <= CUT for p in PUB.values()) and list(PUB.values()) == sorted(PUB.values())
SOURCES = {k: {"published": PUB[k], "filed": dated(v[0])[1], "title": "Altria Group, Inc. " + v[3],
               "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{v[0].replace('-', '')}/{v[0]}-index.htm", "supports": v[4]}
           for k, v in ACC.items()}
assert not set(SOURCES) & set(BASE["sources"])
TENK = {"MO67": 2013, "MO73": 2014, "MO81": 2015, "MO87": 2016}
b = lambda x: round(x / 1000, 4)
pct = lambda a, c: round((c / a - 1) * 100, 1)
FIVE = "Summary of Operations:"
GAIN = "Gain on AB InBev/SABMiller business combination"
GAIN_NOTE = "without the $%sM pre-tax gain on the AB InBev/SABMiller business combination, which is in reported earnings"
first = lambda rel, labels: next(x for x in labels if "\n" + x + " |" in text(rel))

# ── vintages: four 10-Ks ──
_B = "PM USA is the largest cigarette company in the United States, with total cigarette shipment volume in the United States of approximately %s"
Q_BUS = {"MO67": _B % "129.3 billion units in 2013, a decrease of 4.1% from 2012.", "MO73": _B % "125.4 billion units in 2014, a decrease of 3.0% from 2013.",
         "MO81": _B % "126.0 billion units in 2015, an increase of 0.5% from 2014.", "MO87": _B % "122.9 billion units in 2016, a decrease of 2.5% from 2015."}
Q_LIT = "Various types of claims may be raised in these proceedings, including product liability, consumer protection, antitrust, tax, contraband-related claims,"
Q_COMP = "The market for tobacco products is highly competitive, characterized by brand recognition and loyalty"
Q_REG = {k: "Significant federal, state and local governmental actions, including actions by the FDA, and various private sector actions may continue to have an "
            "adverse impact on our tobacco subsidiaries’ businesses" for k in TENK}
Q_REG["MO67"] = "Our tobacco subsidiaries face significant governmental and private sector action, including efforts aimed at reducing the incidence of tobacco use"
GROUPS = ("Smokeable products", "Smokeless products", "Wine", "All other")


def vintage(sid, fy):
    """A 10-K's five-year review, its segments, its cash flow and its own words."""
    rel, years = REL[sid], range(fy, fy - 5, -1)
    for s in (Q_BUS[sid], Q_LIT, Q_COMP, Q_REG[sid]):
        quote(rel, s)
    assert "cyclical" not in text(rel).lower(), (sid, "needs another reading")
    nr, ex, oi, pt, tax, eps, sh = (row(rel, first(rel, labs), FIVE) for labs in (
        ("Net revenues",), ("Excise taxes on products",), ("Operating income",), ("Earnings before income taxes (1)", "Earnings before income taxes"),
        ("Provision for income taxes (1)", "Provision for income taxes"),
        ("Diluted EPS — net earnings attributable to Altria Group, Inc.", "Basic and Diluted EPS — net earnings attributable to Altria Group, Inc. (1)",
         "Basic and Diluted EPS — net earnings attributable to Altria Group, Inc."),
        ("Weighted average shares (millions) — Diluted", "Weighted average shares (millions) — Basic and Diluted")))
    pt, tax, eps = pt[-5:], tax[-5:], eps[-5:]                    # the FY2016 rows carry the footnote mark (1)
    assert all(len(v) == 5 for v in (nr, ex, oi, pt, tax, eps, sh)), sid
    cfo = row(rel, "Net cash provided by operating activities", FIVE)[0]
    capex = row(rel, "Capital expenditures", FIVE)[0]
    assert capex == abs(row(rel, "Capital expenditures", FIVE, nth=1)[0])
    val = {g: row(rel, g, "Net Revenues:") for g in GROUPS}
    assert all(len(v) == 3 for v in val.values()) and abs(sum(v[0] for v in val.values()) - nr[0]) < 0.5, (sid, val)
    x = [n - e for n, e in zip(nr, ex)]
    ys = [str(y) for y in years][::-1]
    d = lambda v, f: {y: f(z) for y, z in zip(ys, v[::-1])}
    g = [[n, b(v[0]), pct(v[1], v[0])] for n, v in val.items()]
    pt0, tax0, extra = pt[0], tax[0], {}
    if fy == 2016:                                                 # display only: the margin and tax rate without the gain
        gain, net = row(rel, GAIN, FIVE)[0], row(rel, "2016 " + GAIN, FIVE)[0]
        pt0, tax0, extra = pt0 - gain, tax0 - (gain - net), {"margin_note": GAIN_NOTE % f"{gain:,.0f}"}
    return {"published": PUB[sid], "source": sid, "fy_label": f"FY{fy % 100}", "kind": "vintage", "basis": "altria",
            "eps_normalized": d(eps, float), "revenue_usd_b": d(x, b), "op_margin": {y: round(o / z * 100, 2) for y, o, z in zip(ys, oi[::-1], x[::-1])},
            "diluted_shares_m": d(sh, float), "doc": f"the FY{fy} 10-K", "words_source": sid, "business_quote": Q_BUS[sid],
            "litigation_quote": Q_LIT, "competition_quote": Q_COMP, "regulation_quote": Q_REG[sid], "groups": g,
            "groups_basis": f"FY{fy % 100:02d} net revenues including excise taxes, by segment (FY{fy} 10-K)", "check_year": fy,
            "check_pretax_margin": round(pt0 / x[0] * 100, 2), "tax_rate": round(tax0 / pt0, 4), **extra, "prev_fy_op_margin": round(oi[0] / x[0] * 100, 2),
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



ATTR = "Basic and diluted earnings per share attributable to Altria Group, Inc."
EXCISE = "Excise taxes on products 1"                      # the footnote mark is in the label


def scope(q, y):
    if (y, q) in ((2014, 2), (2014, 3), (2014, 4), (2015, 1)):
        s = "Green Smoke (completed in April 2014) in this year's figures only"
    elif y == 2017:
        s = "Nat Sherman (acquired in January 2017) in this year's figures only"
    else:
        s = "the same businesses in both quarters"
    return s + "; smokeable products are cigarettes and cigars"


def prnt(sid, quarter, next_print):
    """A quarter from the release: Schedule 1 (statement), Schedule 2 (segments), the excise tax detail and the cigarette volume table."""
    rel, q, y = REL[sid], int(quarter[1]), int(quarter[-4:])
    s1, s2 = "Schedule 1", "Schedule 2"
    nr, ex, oi, eps = (row(rel, lab, s1) for lab in ("Net revenues", EXCISE, "Operating income", ATTR))
    dil = diluted(rel, s1)
    ex = ex[-2:]
    head = text(rel).split("\n")
    head = head[head.index(s2):]
    assert next(x for x in head if x.endswith("| Total")) == "Smokeable Products | Smokeless Products | Wine | All Other | Total", quarter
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


IDS = {"Q4 2013": "MO65", "Q1 2014": "MO68", "Q2 2014": "MO69", "Q3 2014": "MO71", "Q4 2014": "MO72", "Q1 2015": "MO74", "Q2 2015": "MO75", "Q3 2015": "MO78",
       "Q4 2015": "MO80", "Q1 2016": "MO82", "Q2 2016": "MO83", "Q3 2016": "MO85", "Q4 2016": "MO86", "Q1 2017": "MO88", "Q2 2017": "MO89", "Q3 2017": "MO90"}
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
    nr, ex, oi, eps, pt, tax = (row(rel, lab, sch) for lab in ("Net revenues", EXCISE, "Operating income", ATTR if fy < 2016 else first(rel, (ATTR + " 2", ATTR)),
                                                                "Earnings before income taxes", "Provision for income taxes"))
    ex, sh = ex[-2:], diluted(rel, sch)
    f = lambda i: {"eps_normalized": eps[i], "revenue_usd_b": b(nr[i] - ex[i]), "diluted_shares_m": sh[i]}
    nx = [nr[i] - ex[i] for i in (0, 1)]
    pt0, tax0, extra = pt[0], tax[0], {}
    if fy == 2016:                                         # display only: without the gain, from the full-year table of special items
        lines = text(rel).split("\n")
        g = [x for x in lines[lines.index("Schedule 9"):] if x.startswith(GAIN + " |")][0]
        CHECKLIST.setdefault(path(rel), []).append(g.strip())
        g = nums(g[len(GAIN):])
        assert g[0] == row(rel, GAIN, sch)[0]
        pt0, tax0, extra = pt0 + g[0], tax0 + g[1], {"margin_note": GAIN_NOTE % f"{-g[0]:,.0f}"}
    return {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "basis": "altria", **f(0), "restates": {str(fy - 1): f(1)},
            "op_margin": round(oi[0] / nx[0] * 100, 2), "sales_growth": pct(nx[1], nx[0]), "pretax_margin": round(pt0 / nx[0] * 100, 2),
            "tax_rate": round(tax0 / pt0, 4), **extra}


for fy, v in zip(range(2013, 2017), VINT):                 # the 10-K repeats the release's year
    a = by_q[f"Q4 {fy}"]["fy_actual"] = actual(IDS[f"Q4 {fy}"], "Schedule 3", fy)
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        assert v[k][str(fy)] == a[k] and v[k][str(fy - 1)] == a["restates"][str(fy - 1)][k], (fy, k)
    assert v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["prev_fy_op_margin"] == a["op_margin"], fy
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
for fy in range(2013, 2017):
    sid = IDS[f"Q4 {fy}"]
    ls = text(REL[sid]).split("\n")
    rep = next(x for x in ls if x.startswith("Reported diluted EPS |") and len(re.findall(r"\d\.\d\d", x)) == 4 and "| to |" not in x)
    i = ls.index(rep)
    j = next(k for k in range(i, len(ls)) if ls[k].startswith("Adjusted diluted EPS |"))
    cents = lambda x: [round(z * 100) for z in nums(re.sub(r"\(?[\d.]+( \| )?\)?%\+?", "", "|" + x.split("|", 1)[1]))][-2]
    ann = [cents(re.sub(r"^(.*?) \d \|", r"\1 |", x)) for x in ls[i + 1:j]]
    r_, a_ = cents(rep), cents(ls[j])
    assert r_ == round(by_q[f"Q4 {fy}"]["fy_actual"]["eps_normalized"] * 100) and r_ + sum(ann) == a_, (fy, r_, ann, a_)
    CHECKLIST.setdefault(path(REL[sid]), []).extend(x.strip() for x in ls[i:j + 1])
    ch, be = sum(z for z in ann if z > 0), -sum(z for z in ann if z < 0)
    ben = be > r_ - be
    assert not ch > r_ and ben == (fy == 2016), (fy, ch, be)
    if ben:
        gain = -cents(next(x for x in ls[i:j] if x.startswith(GAIN)))
        T.append({"fy": fy, "basis": "altria", "published": PUB[sid], "source": sid, "listed_items_m": float(be), "earnings_m": float(r_ - be), "benefit": True, "distorted": True,
                  "words": f"listed one-off benefits of ${be / 100:.2f} a share (${gain / 100:.2f} of it the gain on the AB InBev/SABMiller business combination) are more than "
                           f"the ${(r_ - be) / 100:.2f} the year earned without them; reported diluted EPS ${r_ / 100:.2f}"})
    else:
        T.append({"fy": fy, "basis": "altria", "published": PUB[sid], "source": sid, "listed_items_m": float(ch), "earnings_m": float(r_), "benefit": False, "distorted": False,
                  "words": f"the charges the release's table of special items lists, in cents per share, against reported diluted EPS (listed benefits: {be})"})
    print("one-offs", fy, "charges", ch, "benefits", be, "reported", r_, "distorted", T[-1]["distorted"])


# ── guides: each filing that prints a new fiscal-year EPS range, and each quarter's release; the reported range where given, else the adjusted ──
def G(sid, fy, rng, q, doc, note, adj=None):
    lo, hi = (f"{x:.2f}" for x in rng)
    assert re.search(rf"\${lo} to \${hi}", q), q
    g = {"published": PUB[sid], "source": sid, "doc": doc, "fy": fy, "basis": "altria", "measure": "reported" if adj else "adjusted", "eps_guide": list(rng),
         "eps_quote": quote(REL[sid], q)}
    if adj:
        quote(REL[sid], f"range of ${adj[0]:.2f} to ${adj[1]:.2f}")
        return {**g, "note": f"adjusted ${adj[0]:.2f} to ${adj[1]:.2f} beside it, shown only; {note}", "adjusted_guide": list(adj)}
    assert not re.search(r"reported diluted (EPS|earnings per share)[^.]{0,60}range of", norm(text(REL[sid]))), (sid, "a reported range is given")
    return {**g, "note": note}


NR = "no range for reported EPS is given; the adjusted figure leaves out the special items the release lists"
GUIDES = [
    G("MO65", 2014, (2.51, 2.58), "Altria thus forecasts that 2014 full-year reported diluted EPS will be in the range of $2.51 to $2.58", "Q4 2013 release", "the reported range includes estimated SABMiller special items", (2.52, 2.59)),
    G("MO68", 2014, (2.53, 2.60), "from a range of $2.51 to $2.58 to a range of $2.53 to $2.60 to reflect the impact of interest income related to the NPM Arbitration Panel Decision.", "Q1 2014 release", "the reported range includes that interest income", (2.52, 2.59)),
    G("MO69", 2014, (2.54, 2.59), "Altria revises its guidance for 2014 full-year reported diluted EPS from a range of $2.53 to $2.60 to a range of $2.54 to $2.59.", "Q2 2014 release", "special items net to nothing in it", (2.54, 2.59)),
    G("MO71", 2014, (2.54, 2.59), "Altria reaffirms its guidance for 2014 full-year reported diluted EPS to be in a range of $2.54 to $2.59.", "Q3 2014 release", "special items net to nothing in it", (2.54, 2.59)),
    G("MO72", 2015, (2.75, 2.80), "Altria forecasts its 2015 full-year adjusted diluted EPS to be in the range of $2.75 to $2.80,", "Q4 2014 release", NR),
    G("MO74", 2015, (2.75, 2.80), "to be in a range of $2.75 to $2.80, representing a growth rate of 7% to 9% from an adjusted diluted EPS base of $2.57 in 2014", "Q1 2015 release", NR),
    G("MO75", 2015, (2.76, 2.81), "Altria raises its guidance for 2015 full-year adjusted diluted EPS to a range of $2.76 to $2.81,", "Q2 2015 release", NR),
    G("MO78", 2015, (2.76, 2.81), "Altria reaffirms its guidance for 2015 full-year adjusted diluted EPS to be in a range of $2.76 to $2.81", "Q3 2015 release", NR),
    G("MO80", 2016, (3.00, 3.05), "Altria forecasts its 2016 full-year adjusted diluted EPS to be in a range of $3.00 to $3.05,", "Q4 2015 release", NR),
    G("MO82", 2016, (3.00, 3.05), "Altria reaffirms its 2016 full-year adjusted diluted EPS guidance to be in a range of $3.00 to $3.05,", "Q1 2016 release", NR),
    G("MO83", 2016, (3.01, 3.07), "Altria raises its guidance for 2016 full-year adjusted diluted EPS, which excludes the special items for the first half of 2016 as shown in Table 2, to a range of $3.01 to $3.07", "Q2 2016 release", NR),
    G("MO84", 2016, (2.98, 3.04), "To reflect the reporting lag described above, Altria revises its guidance for 2016 full-year adjusted diluted EPS from a range of $3.01 to $3.07 to a range of $2.98 to $3.04,", "8-K of 2016-10-11", "no range for reported EPS is given; the adjusted figure leaves out the gain on the AB InBev/SABMiller business combination"),
    G("MO85", 2016, (2.98, 3.04), "Altria reaffirms its most recent guidance for 2016 full-year adjusted diluted EPS, which reflects the reporting lag, to be in a range of $2.98 to $3.04.", "Q3 2016 release", "no range for reported EPS is given; the adjusted figure leaves out the gain on the AB InBev/SABMiller business combination"),
    G("MO86", 2017, (3.26, 3.32), "Altria forecasts 2017 full-year adjusted diluted EPS to be in a range of $3.26 to $3.32,", "Q4 2016 release", NR),
] + [G(s, 2017, (3.26, 3.32), "Altria reaffirms its guidance for 2017 full-year adjusted diluted EPS to be in a range of $3.26 to $3.32.", f"Q{k} 2017 release", NR) for k, s in ((1, "MO88"), (2, "MO89"), (3, "MO90"))]

# ── dividends, share repurchase programs and deals: the first filing that states each ──
DV = lambda sid, q, s: {"published": PUB[sid], "source": sid, "quarterly": q, "basis": "altria", "kind": "declared", "quote": quote(REL[sid], s)}
DIV = [DV("MO70", 0.52, "In August, we raised our dividend 8.3% to an annualized dividend rate of $2.08 per share."),
       DV("MO76", 0.565, "in August, we raised our dividend 8.7% to an annualized rate of $2.26 per share"),
       DV("MO85", 0.61, "increased the regular quarterly dividend by 8.0% to $0.61 per share."),
       DV("MO90", 0.66, "increased the regular quarterly dividend by 8.2% to $0.66 per share.")]
BP = lambda sid, w, s: {"published": PUB[sid], "source": sid, "words": w, "quote": quote(REL[sid], s)}
PROGRAMS = [BP("MO69", "a new $1 billion program", "Altria announces a new $1 billion share repurchase program to be completed by the end of 2015."),
            BP("MO75", "a new $1 billion program", "Altria announces a new $1 billion share repurchase program to be completed by the end of 2016"),
            BP("MO84", "the program expanded to $3 billion", "Altria announces the expansion of its $1 billion share repurchase program to $3 billion"),
            BP("MO89", "the program expanded to $4 billion", "Altria announces the expansion of its $3 billion share repurchase program to $4 billion")]
# 'closed_in': the quarter the deal closed in; the text ends with the print whose year-ago quarter also holds it (the rule used for UST)
DL = lambda sid, deal, kind, words, s, closed=None: {"published": PUB[sid], "source": sid, "deal": deal, "kind": kind, "words": words,
                                                     **({"closed_in": closed} if closed else {}), "quote": quote(REL[sid], s)}
SAB = "Altria's equity investment in SABMiller plc"
DEALS = [DL("MO66", "Green Smoke", "agreed", "pending: text only", "Nu Mark signed an agreement to acquire the e-vapor business of Green Smoke for approximately $110 million"),
         DL("MO68", "Green Smoke", "completed", "completed in April 2014", "Nu Mark completed its acquisition of the e-vapor business of Green Smoke, Inc. and its affiliates.", "Q2 2014"),
         DL("MO77", SAB, "proposed", "a proposal: text only", "Anheuser-Busch InBev (AB InBev) has announced today a proposal for a cash offer for SABMiller at £42.15 per ordinary share"),
         DL("MO79", SAB, "offered", "a firm offer: text only", "At closing, Altria expects to receive an approximately 10.5% stake in the new, combined company and approximately $2.5 billion in cash, subject to proration."),
         DL("MO84", SAB, "completed", "exchanged on 2016-10-10 for a stake in Anheuser-Busch InBev and cash", "Altria expects to record a total estimated pre-tax gain in its reported earnings of approximately $13.7 billion, or $4.55 per share", "Q4 2016"),
         DL("MO86", "Nat Sherman", "completed", "acquired in January 2017", "On January 17, 2017, Altria acquired privately-held Sherman Group Holdings, LLC and its subsidiaries (Nat Sherman).", "Q1 2017")]

# ── the live themes (CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION), read on each 10-K in force ──
READS = []
for sid, y in TENK.items():
    t, k = norm(text(REL[sid])), f"the FY{y} 10-K"
    assert not re.search(r"(?i)cloud|streaming|amazon|petroleum reserves|crude oil", t), sid
    shop = re.findall(r"(?i)e-commerce|electronic commerce|online retail", t)
    third = quote(REL[sid], "the sale of cigarettes by third parties over the Internet and by other means designed to avoid collection of applicable taxes")
    assert bool(shop) == (y >= 2015) and set(shop) <= {"e-commerce"}, (sid, shop)
    ecom = (f"Altria makes tobacco products and wine and is no retailer or distributor of others' goods; {k} " + (
            f"names e-commerce as its own channel ('{quote(REL[sid], 'Ste. Michelle also sells to domestic consumers through retail and e-commerce channels')}') and "
            if shop else "does not name e-commerce and ") + f"names '{third}' as a source of competition for PM USA")
    climate = quote(REL[sid], "can be influenced by variations in weather patterns, including those caused by climate change")
    assert len(re.findall(r"(?i)climate change|greenhouse|paris agreement|decarboni", t)) == 1, sid
    for th, w in (("CLOUD", f"the word 'cloud' is not in {k}"), ("ECOMMERCE", ecom), ("STREAMING", f"the word 'streaming' is not in {k}, and Altria has no television or media business"),
                  ("ENERGY_TRANSITION", f"Altria holds no oil, gas or coal reserves and no refining, and {k} names climate change only for tobacco leaf, whose supply '{climate}'")):
        READS.append({"published": PUB[sid], "source": sid, "theme": th, "applies": False, "words": w})

F = copy.deepcopy(BASE)
F["_doc"] += DOC3
F["sources"].update(SOURCES)
for k, add in (("history_vintages", VINT), ("one_off_tests", T), ("prints", P), ("guides", GUIDES), ("dividends", DIV), ("deals", DEALS), ("buyback_programs", PROGRAMS),
               ("theme_reads", READS)):
    F[k] += add
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]) or k == "one_off_tests", k
assert dump(base_of(F)) == dump(BASE), "an earlier fact changed"
new = dump(F)
with open(os.path.join(D, "checklist_mo_2014.json"), "w", encoding="utf-8") as fh:
    json.dump({k: list(dict.fromkeys(v)) for k, v in CHECKLIST.items()}, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical to the committed sheet" if COMMITTED == new else "DIFFERS from the committed sheet")
    sys.exit(0 if COMMITTED == new else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: {len(SOURCES)} sources, {len(VINT)} 10-Ks, {len(P)} prints, {len(GUIDES)} guides added")
