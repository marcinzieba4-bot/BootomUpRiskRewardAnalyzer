#!/usr/bin/env python3
"""
Extend retro/facts/MO.json (Altria Group, Inc., NYSE: MO, CIK 764180) with 2022-2026 from the filings' converted rows.

    python3 retro/tools/edgar.py index 764180 DIR
    python3 retro/tools/edgar.py fetch 764180 DIR --from 2021-10-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/mo/gen_mo_2022.py DIR            # appends to the 2008-2021 sheet (gen_mo.py, gen_mo_2010.py, gen_mo_2014.py, gen_mo_2018.py)
    python3 -I retro/generators/mo/gen_mo_2022.py DIR --check    # compares with the committed sheet
    python3 -I retro/tools/verbatim.py DIR/checklist_mo_2022.json

The 2008-2021 sheet is the base: its part of the sheet must hash to BASE_SHA, and this script only appends. As before every figure is read
from its own labelled row, every rate is computed, every quoted sentence is asserted in its own filing. Each source's date is EDGAR's
acceptance time in ET: at or after 16:00, the next trading day. Only filings accepted by 2026-12-18 are read. Every figure is on the basis
'altria' (without Kraft Foods and Philip Morris International).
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
START, CUT = "2022-01-01", "2026-12-18"
BASE_SHA = "f177eeb30a4da4b3224f794647880b41b6a36afc7650c18375388a00f26b4e21"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, _TXT = {}, {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MO")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}
DOC5 = " Extended to 2026 by retro/generators/mo/gen_mo_2022.py (retro/README.md, \"MO 2022-2026\"); every 2008-2021 fact unchanged."
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
LISTS = ("distributions", "history_vintages", "one_off_tests", "prints", "guides", "dividends", "deals", "events", "buyback_programs", "theme_reads")


def base_of(f):
    """The 2008-2021 sheet inside a longer one: every fact published before 2022, the words this range adds removed."""
    f = copy.deepcopy(f)
    f["_doc"] = f["_doc"].split(" Extended to 2026")[0]
    f["sources"] = {k: v for k, v in f["sources"].items() if v["published"] < START}
    for k in LISTS:
        f[k] = [x for x in f[k] if x["published"] < START]
    return f


with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
BASE = base_of(json.loads(COMMITTED))
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs from gen_mo_2018.py's sheet"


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
_K = lambda y, sup: (f"Form 10-K for fiscal {y}", f"statements {y - 2}-{y}, segments, business and risk factors" + sup)
ACC = {   # id: (accession, form folder, document, title, supports)
    "MO120": ("0000764180-22-000007", "eightk", _E, *_R("Q4 2021", "quarter and year to 2021-12-31, FY2022 adjusted EPS guidance")),
    "MO121": ("0000764180-22-000019", "tenk", "10-K__*.rows.txt", *_K(2021, "; dismissal of the Federal Trade Commission's complaint by the administrative law judge")),
    "MO122": ("0000764180-22-000042", "eightk", _E, *_R("Q1 2022", "quarter to 2022-03-31, FY2022 adjusted EPS guidance")),
    "MO123": ("0000764180-22-000090", "eightk", _E, *_R("Q2 2022", "quarter to 2022-06-30, FY2022 adjusted EPS guidance, estimated fair value of the JUUL investment")),
    "MO124": ("0000764180-22-000094", "eightk", "8-K__*.rows.txt", "Form 8-K, release from the JUUL non-competition obligations", "option exercised on 2022-09-29"),
    "MO125": ("0001193125-22-265499", "eightk", _E, "Form 8-K, agreement with Philip Morris International Inc. on the IQOS system", "U.S. commercialization rights assigned for approximately $2.7 billion"),
    "MO126": ("0000764180-22-000100", "eightk", _E, *_R("Q3 2022", "quarter to 2022-09-30, FY2022 adjusted EPS guidance narrowed, $3.76 annualized dividend, impairment of the ABI investment")),
    "MO127": ("0000764180-22-000100", "eightk", "8-K__*.rows.txt", "Form 8-K, joint venture with Japan Tobacco Inc.", "Horizon Innovations LLC, heated tobacco stick products"),
    "MO128": ("0000764180-23-000012", "eightk", _E, *_R("Q4 2022", "quarter and year to 2022-12-31, FY2023 adjusted EPS guidance, $1 billion share repurchase program")),
    "MO129": ("0000764180-23-000020", "tenk", "10-K__*.rows.txt", *_K(2022, "")),
    "MO130": ("0000764180-23-000041", "eightk", _E, "Form 8-K, exchange of the investment in JUUL Labs, Inc.", "the stake exchanged for a license to heated tobacco intellectual property"),
    "MO131": ("0000764180-23-000041", "eightk", "EX-99.2__*.rows.txt", "Form 8-K, agreement to acquire NJOY Holdings, Inc.", "approximately $2.75 billion in cash"),
    "MO132": ("0000764180-23-000058", "eightk", _E, *_R("Q1 2023", "quarter to 2023-03-31, FY2023 adjusted EPS guidance")),
    "MO133": ("0000764180-23-000063", "eightk", _E, "Form 8-K, settlement of JUUL-related litigation", "at least 6,000 cases for $235 million"),
    "MO134": ("0000764180-23-000089", "eightk", _E, "Form 8-K, completion of the acquisition of NJOY Holdings, Inc.", "FY2023 adjusted EPS guidance updated"),
    "MO135": ("0000764180-23-000112", "eightk", _E, *_R("Q2 2023", "quarter to 2023-06-30, FY2023 adjusted EPS guidance")),
    "MO136": ("0000764180-23-000113", "tenq", "10-Q__*.rows.txt", "Form 10-Q for the quarter to 2023-06-30", "dismissal of the Federal Trade Commission's complaint"),
    "MO137": ("0000764180-23-000125", "eightk", _E, *_R("Q3 2023", "quarter to 2023-09-30, FY2023 adjusted EPS guidance narrowed, $3.92 annualized dividend")),
    "MO138": ("0000764180-24-000007", "eightk", _E, *_R("Q4 2023", "quarter and year to 2023-12-31, FY2024 adjusted EPS guidance, $1 billion share repurchase program")),
    "MO139": ("0000764180-24-000018", "tenk", "10-K__*.rows.txt", *_K(2023, "")),
    "MO140": ("0001193125-24-067555", "eightk", _E, "Form 8-K, sale of part of the investment in Anheuser-Busch InBev SA/NV", "35 million shares offered, share repurchase program increased by $2.4 billion, FY2024 adjusted EPS guidance raised"),
    "MO141": ("0001193125-24-071340", "eightk", "8-K__*.rows.txt", "Form 8-K, completion of the sale and accelerated share repurchase", "approximately 159 million Anheuser-Busch InBev shares left; $2.4 billion accelerated share repurchase"),
    "MO142": ("0000764180-24-000056", "eightk", _E, *_R("Q1 2024", "quarter to 2024-03-31, FY2024 adjusted EPS guidance")),
    "MO143": ("0000764180-24-000091", "eightk", _E, *_R("Q2 2024", "quarter to 2024-06-30, FY2024 adjusted EPS guidance narrowed, gain on the IQOS rights, impairment of the Skoal trademark")),
    "MO144": ("0000764180-24-000100", "eightk", _E, *_R("Q3 2024", "quarter to 2024-09-30, FY2024 adjusted EPS guidance, $4.08 annualized dividend, Optimize & Accelerate initiative")),
    "MO145": ("0000764180-25-000006", "eightk", _E, *_R("Q4 2024", "quarter and year to 2024-12-31, FY2025 adjusted EPS guidance, $1 billion share repurchase program, International Trade Commission's determination on NJOY ACE")),
    "MO146": ("0000764180-25-000019", "tenk", "10-K__*.rows.txt", *_K(2024, "")),
    "MO147": ("0000764180-25-000047", "eightk", _E, *_R("Q1 2025", "quarter to 2025-03-31, FY2025 adjusted EPS guidance recast without amortization of intangibles, e-vapor goodwill impairment")),
    "MO148": ("0000764180-25-000109", "eightk", _E, *_R("Q2 2025", "quarter to 2025-06-30, FY2025 adjusted EPS guidance narrowed")),
    "MO149": ("0000764180-25-000128", "eightk", _E, *_R("Q3 2025", "quarter to 2025-09-30, FY2025 adjusted EPS guidance narrowed, $4.24 annualized dividend, share repurchase program expanded to $2 billion")),
    "MO150": ("0000764180-26-000007", "eightk", _E, *_R("Q4 2025", "quarter and year to 2025-12-31, FY2026 adjusted EPS guidance, e-vapor impairments, a new reportable segment")),
    "MO151": ("0000764180-26-000017", "tenk", "10-K__*.rows.txt", *_K(2025, "")),
    "MO152": ("0000764180-26-000056", "eightk", _E, *_R("Q1 2026", "quarter to 2026-03-31, FY2026 adjusted EPS guidance")),
    "MO153": ("0000764180-26-000093", "eightk", _E, *_R("Q2 2026", "quarter to 2026-06-30, FY2026 adjusted EPS guidance narrowed")),
    "MO154": ("0000764180-26-000112", "eightk", _E, *_R("Q3 2026", "quarter to 2026-09-30, FY2026 adjusted EPS guidance raised, $4.44 annualized dividend, share repurchase program expanded by $1 billion")),
}
REL = {k: f"{v[1]}/{v[0]}/{v[2]}" for k, v in ACC.items()}
PUB = {k: dated(v[0])[0] for k, v in ACC.items()}
assert all(START <= p <= CUT for p in PUB.values()) and list(PUB.values()) == sorted(PUB.values())
SOURCES = {k: {"published": PUB[k], "filed": dated(v[0])[1], "title": "Altria Group, Inc. " + v[3],
               "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{v[0].replace('-', '')}/{v[0]}-index.htm", "supports": v[4]}
           for k, v in ACC.items()}
assert not set(SOURCES) & set(BASE["sources"])
TENK = {"MO121": 2021, "MO129": 2022, "MO139": 2023, "MO146": 2024, "MO151": 2025}
b = lambda x: round(x / 1000, 4)
pct = lambda a, c: round((c / a - 1) * 100, 1)
STMT = ("Consolidated Statements of Earnings", "Consolidated Statements of Earnings (Losses)")
ABI_ROW = "ABI-related special items"
ABI_NOTE = "without the $%sM of pre-tax ABI-related special items, nearly all the impairment of the investment in Anheuser-Busch InBev, and their $%sM tax benefit, both in reported earnings"
PRETAX = ("Earnings before income taxes",)
TAXES = ("Provision for income taxes",)

# ── vintages: five 10-Ks ──
_B = "Total smokeable products segment’s cigarettes shipment volume in the United States was %s"
Q_BUS = {"MO121": _B % "93.8 billion units in 2021, a decrease of 7.5% from 2020.", "MO129": _B % "84.7 billion units in 2022, a decrease of 9.7% from 2021.",
         "MO139": _B % "76.3 billion units in 2023, a decrease of 9.9% from 2022.", "MO146": _B % "68.6 billion units in 2024, a decrease of 10.2% from 2023.",
         "MO151": _B % "61.8 billion units in 2025, a decrease of 10.0% from 2024."}
Q_LIT = "Various types of claims may be raised in these proceedings, including product liability, unfair trade practices, antitrust, tax, contraband-related claims,"
Q_COMP = "The market for tobacco products is highly competitive, characterized by brand recognition and loyalty"
_G = "Significant federal, state and local governmental actions, including %s, and various private sector actions may continue to have %s"
_M = "a material adverse impact on our operating companies’ sales volumes and our business."
Q_REG = {"MO121": _G % ("actions by the FDA", "an adverse impact on Altria and its tobacco operating companies’ or its investees’ businesses"),
         "MO129": _G % ("FDA regulatory actions", _M), **{k: _G % ("FDA regulatory actions and inaction", _M) for k in ("MO139", "MO146", "MO151")}}
LINES = {2021: ("Smokeable products", "Oral tobacco products", "Wine", "All other"), 2025: ("Smokeable products", "Oral tobacco products", "E-vapor products", "All other"),
         **{y: ("Smokeable products", "Oral tobacco products", "All other") for y in (2022, 2023, 2024)}}


def without_abi(rel, pt, tax):
    """Display only: FY2021's pre-tax earnings and taxes without the ABI-related special items, from the table of special items."""
    x = next(x for x in text(rel).split("\n") if x.startswith(ABI_ROW + " |") and x.endswith("| 2.66") and len(nums(x[len(ABI_ROW):])) == 5)
    CHECKLIST.setdefault(path(rel), []).append(x.strip())
    z = nums(x[len(ABI_ROW):])
    assert z[0] - z[1] == z[2], x
    return pt + z[0], tax + z[1], {"margin_note": ABI_NOTE % (f"{z[0]:,.0f}", f"{z[1]:,.0f}")}


def vintage(sid, fy):
    """A 10-K's three reported years, its segments, its cash flow and its own words."""
    rel = REL[sid]
    for s in (Q_BUS[sid], Q_LIT, Q_COMP, Q_REG[sid]):
        quote(rel, s)
    assert "cyclical" not in text(rel).lower(), (sid, "needs another reading")
    stmt = (next(s for s in STMT if "\n" + s + "\n" in text(rel)),)
    nr, ex, oi, pt, tax, eps = (pick(rel, labs, *stmt)[:3] for labs in (
        ("Net revenues",), ("Excise taxes on products",), ("Operating income",), PRETAX, TAXES,
        ("Basic and diluted earnings (losses) per share attributable to Altria", "Basic and diluted earnings per share attributable to Altria", "Basic and diluted earnings per share")))
    sh = row(rel, "Weighted-average shares for diluted EPS" if fy <= 2022 else "Weighted-average shares for basic and diluted EPS")
    assert all(len(v) == 3 for v in (nr, ex, oi, pt, tax, eps, sh)), sid
    cfo = pick(rel, ("Net cash provided by (used in) operating activities",), "Consolidated Statements of Cash Flows")[0]
    capex = -row(rel, "Capital expenditures", "Consolidated Statements of Cash Flows")[0]
    assert cfo > 0 and capex > 0
    val = {g: row(rel, g, "Net revenues:") for g in LINES[fy]}
    assert all(len(v) == 3 for v in val.values()) and abs(sum(v[0] for v in val.values()) - nr[0]) < 0.5, (sid, val)
    x = [n - e for n, e in zip(nr, ex)]
    d = lambda v, f: {str(y): f(z) for y, z in sorted(zip(range(fy, fy - 3, -1), v))}
    g = [[n, b(v[0]), pct(v[1], v[0]) if min(v[:2]) > 0 else None] for n, v in val.items()]
    pt0, tax0, extra = without_abi(rel, pt[0], tax[0]) if fy == 2021 else (pt[0], tax[0], {})
    wine = "; the wine business was sold on 2021-10-01" if fy == 2021 else ""
    return {"published": PUB[sid], "source": sid, "fy_label": f"FY{fy % 100}", "kind": "vintage", "basis": "altria",
            "eps_normalized": d(eps, float), "revenue_usd_b": d(x, b), "op_margin": d([o / z * 100 for o, z in zip(oi, x)], lambda z: round(z, 2)),
            "diluted_shares_m": d(sh, float), "doc": f"the FY{fy} 10-K", "words_source": sid, "business_quote": Q_BUS[sid],
            "litigation_quote": Q_LIT, "competition_quote": Q_COMP, "regulation_quote": Q_REG[sid], "groups": g,
            "groups_basis": f"FY{fy % 100:02d} net revenues including excise taxes, by segment (FY{fy} 10-K{wine})", "check_year": fy,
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


ATTR = ("Diluted earnings per share attributable to Altria", "Diluted earnings (losses) per share attributable to Altria", "Diluted earnings per share")
EXCISE = "Excise taxes on products 1"                      # the footnote mark is in the label


def scope(q, y):
    k = y * 4 + q
    if 2021 * 4 + 4 <= k <= 2022 * 4 + 3:
        s = "Ste. Michelle Wine Estates (sold on 2021-10-01) in the prior year's figures only"
    elif k == 2023 * 4 + 2:
        s = "NJOY (acquired on 2023-06-01) in this year's figures only, for one month"
    elif 2023 * 4 + 3 <= k <= 2024 * 4 + 1:
        s = "NJOY (acquired on 2023-06-01) in this year's figures only"
    elif k == 2024 * 4 + 2:
        s = "NJOY (acquired on 2023-06-01) for the whole quarter this year and for one month of the prior year's"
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
    wine, vapor = "Wine | " if y * 4 + q <= 2022 * 4 + 3 else "", "E-Vapor Products | " if quarter == "Q4 2025" else ""
    assert next(x for x in head if x.endswith("| Total")) == f"Smokeable Products | Oral Tobacco Products | {wine}{vapor}All Other | Total", quarter
    now, pri = (row(rel, str(k), s2, "Net Revenues", exact=False) for k in (y, y - 1))
    oc1, oc0 = (row(rel, str(k), s2, "Operating Companies Income", exact=False) for k in (y, y - 1))
    e = row(rel, "Smokeable products", "The segment detail of excise taxes on products sold is as follows:")
    v = row(rel, "Total cigarettes" if y <= 2025 else "Total domestic cigarettes 1")[:3]
    r = {"nr_m": nr[0], "nr_prior_m": nr[1], "ex_m": ex[0], "ex_prior_m": ex[1], "oi_m": oi[0], "oi_prior_m": oi[1], "fx_m": 0.0,
         "cig_nr_m": now[0], "cig_nr_prior_m": pri[0], "cig_ex_m": e[0], "cig_ex_prior_m": e[1], "cig_oci_m": oc1[0], "cig_oci_prior_m": oc0[0],
         "vol_b": v[0] / 1000, "vol_prior_b": v[1] / 1000, "vol_stated_pct": v[2], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": dil[0]}
    assert abs(now[-1] - nr[0]) < 0.5 and abs(pri[-1] - nr[1]) < 0.5 and abs((v[0] / v[1] - 1) * 100 - v[2]) < 0.35, (quarter, now, v)
    # the reconciliation of net revenues: operations, and the special items the release itself takes out of them (acquisition-related, from Q1 2025)
    i = next(k for k, x in enumerate(head) if x.startswith("Net Revenues"))
    rec = head[i:next(k for k in range(i, len(head)) if head[k].startswith("Operating Companies Income"))]
    sp = {k: 0.0 for k in (y, y - 1)}
    for x in rec:
        m = re.match(r"Acquisition(?: and disposition)?-related items - (\d{4}) \|", x)
        if m:
            sp[int(m.group(1))] += nums(x[m.end() - 2:])[-1]
            CHECKLIST.setdefault(path(rel), []).append(x.strip())
        else:
            assert re.match(r"Net Revenues|Smokeable Products|\d{4} \||% Change|Reconciliation|For the quarter|Operations \||$", x), (quarter, x)
    op = row(rel, "Operations", s2, "Net Revenues", exact=False)[-1]
    assert abs(nr[0] - nr[1] - op - sum(sp.values())) < 0.5, (quarter, op, sp)
    note = "the release states no currency effect: the business sells in the United States"
    if sp[y]:
        r["one_off_m"] = sp[y]
        note += f"; the {'reduction' if sp[y] < 0 else 'increase'} of ${abs(sp[y]):.0f}M for acquisition-related items that the release's reconciliation takes out is left out"
    if sp[y - 1]:                                          # the line adds the year-ago item back, so its sign turns
        r["one_off_prior_m"] = -sp[y - 1]
        note += f"; the year-ago {'reduction' if sp[y - 1] > 0 else 'increase'} of ${abs(sp[y - 1]):.0f}M for acquisition-related items that the release's reconciliation takes out is left out"
    p = {"quarter": quarter, "fy": y, "q": q, "published": PUB[sid], "source": sid, "release": when(ACC[sid][0]).date().isoformat(),
         "release_time": SOURCES[sid]["filed"], "basis": "altria", "raw": r, **derived(r), "next_print": next_print, "segment": "Smokeable products",
         "scope_note": scope(q, y), "xc_note": note}
    assert "before the open" in p["release_time"], quarter
    return p


IDS = {"Q4 2021": "MO120", "Q1 2022": "MO122", "Q2 2022": "MO123", "Q3 2022": "MO126", "Q4 2022": "MO128", "Q1 2023": "MO132", "Q2 2023": "MO135", "Q3 2023": "MO137",
       "Q4 2023": "MO138", "Q1 2024": "MO142", "Q2 2024": "MO143", "Q3 2024": "MO144", "Q4 2024": "MO145", "Q1 2025": "MO147", "Q2 2025": "MO148", "Q3 2025": "MO149",
       "Q4 2025": "MO150", "Q1 2026": "MO152", "Q2 2026": "MO153", "Q3 2026": "MO154"}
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
print("one-offs in net revenues:", {p["quarter"]: (p["raw"].get("one_off_m"), p["raw"].get("one_off_prior_m"), p["sales_pct"], p["sales_xc_pct"]) for p in P if {"one_off_m", "one_off_prior_m"} & set(p["raw"])})


def actual(sid, sch, fy):
    """A Q4 release's full-year statement, both years."""
    rel = REL[sid]
    nr, ex, oi, eps, pt, tax = (pick(rel, labs, sch) for labs in (("Net revenues",), (EXCISE,), ("Operating income",), ATTR, PRETAX, TAXES))
    ex, sh = ex[-2:], diluted(rel, sch)
    f = lambda i: {"eps_normalized": eps[i], "revenue_usd_b": b(nr[i] - ex[i]), "diluted_shares_m": sh[i]}
    nx = [nr[i] - ex[i] for i in (0, 1)]
    pt0, tax0, extra = without_abi(rel, pt[0], tax[0]) if fy == 2021 else (pt[0], tax[0], {})
    return {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "basis": "altria", **f(0), "restates": {str(fy - 1): f(1)},
            "op_margin": round(oi[0] / nx[0] * 100, 2), "sales_growth": pct(nx[1], nx[0]), "pretax_margin": round(pt0 / nx[0] * 100, 2),
            "tax_rate": round(tax0 / pt0, 4), **extra}


for fy, v in zip(range(2021, 2026), VINT):                 # the 10-K repeats the release's year
    a = by_q[f"Q4 {fy}"]["fy_actual"] = actual(IDS[f"Q4 {fy}"], "Schedule 3", fy)
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        assert v[k][str(fy)] == a[k] and v[k][str(fy - 1)] == a["restates"][str(fy - 1)][k], (fy, k, v[k], a)
    assert v["check_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["prev_fy_op_margin"] == a["op_margin"], (fy, v["check_pretax_margin"], a)
_old = {}
for v in BASE["history_vintages"] + VINT:                  # a year on the basis 'altria' that a later 10-K restates
    if v["basis"] == "altria":
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            for y, z in v[k].items():
                if (k, y) in _old and _old[(k, y)] != z and v in VINT:
                    print("restated by", v["source"], k, y, _old[(k, y)], "->", z)
                _old[(k, y)] = z

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each Q4 release's own table of special items, cents per share ──
T = []
usd = lambda c: f"${c / 100:.2f}" if c >= 0 else f"$({-c / 100:.2f})"
for fy in range(2021, 2026):
    sid = IDS[f"Q4 {fy}"]
    ls = text(REL[sid]).split("\n")
    rep = next(x for x in ls if x.startswith("Reported diluted EPS |") and "$" not in x and len(re.findall(r"\d\.\d\d", x)) == 4 and "| to |" not in x)
    i = ls.index(rep)
    j = next(k for k in range(i, len(ls)) if ls[k].startswith("Adjusted diluted EPS"))
    # drop the change columns, then the last two figures are the full year and the year before it
    cents = lambda x: [round(z * 100) for z in nums(re.sub(r" \| (—|\(?[\d.]+\+?( \| )?\)?)%\+?", "", "|" + x.split("|", 1)[1]))][-2]
    items = [re.sub(r"^(.*?) \d \|", r"\1 |", x) for x in ls[i + 1:j]]
    ann = [cents(x) for x in items]
    r_, a_ = cents(rep), cents(ls[j])
    assert r_ == round(by_q[f"Q4 {fy}"]["fy_actual"]["eps_normalized"] * 100) and abs(r_ + sum(ann) - a_) <= 1, (fy, r_, ann, a_)
    CHECKLIST.setdefault(path(REL[sid]), []).extend(x.strip() for x in ls[i:j + 1])
    ch, be = sum(z for z in ann if z > 0), -sum(z for z in ann if z < 0)
    out = ch > r_
    assert r_ > 0 and be <= r_ - be, (fy, "a loss year, or a year distorted by benefits, needs its encoding")
    assert out == (fy == 2021), (fy, ch, be, r_)
    t = {"fy": fy, "basis": "altria", "published": PUB[sid], "source": sid, "listed_items_m": float(ch), "earnings_m": float(r_), "benefit": False, "distorted": out}
    if out:
        abi = cents(next(x for x in items if x.startswith(ABI_ROW)))
        t["words"] = (f"{usd(r_)} a share as reported, after listed one-off charges of {usd(ch)} a share ({usd(abi)} of it ABI-related special items, nearly all the impairment of the investment in "
                      f"Anheuser-Busch InBev) and benefits of {usd(be)}; the company's adjusted {usd(a_)} also leaves out asset impairment, exit, implementation, acquisition and disposition-related "
                      "costs and litigation items, which recur, so no figure without the one-offs alone is published")
    else:
        t["words"] = f"the charges the release's table of special items lists, in cents per share, against reported diluted EPS (listed benefits: {be})"
    T.append(t)
    print("one-offs", fy, "charges", ch, "benefits", be, "reported", r_, "adjusted", a_, "distorted", out)


# ── guides: each filing that prints a new fiscal-year EPS range, and each quarter's release; adjusted EPS only, as from 2015 ──
def G(sid, fy, rng, q, doc, note):
    lo, hi = (f"{x:.2f}" for x in rng)
    assert re.search(rf"\${lo} to \${hi}", q), q
    assert not re.search(r"reported diluted (EPS|earnings per share)[^.]{0,60}range of", norm(text(REL[sid]))), (sid, "a reported range is given")
    return {"published": PUB[sid], "source": sid, "doc": doc, "fy": fy, "basis": "altria", "measure": "adjusted", "eps_guide": list(rng), "eps_quote": quote(REL[sid], q), "note": note}


NR = "no range for reported EPS is given; the adjusted figure leaves out the special items the release lists"
NA = NR + ", and amortization of intangibles"
_E1, _R1, _N1 = "We expect our %d full-year adjusted diluted EPS to be in a range of $%.2f to $%.2f,", "We reaffirm our guidance to deliver %d full-year adjusted diluted EPS in a range of $%.2f to $%.2f,", \
    "We narrow our guidance for %d full-year adjusted diluted EPS to be in a range of $%.2f to $%.2f,"
_D1 = "We expect to deliver %d full-year adjusted diluted EPS in a range of $%.2f to $%.2f,"
g = lambda sid, fy, lo, hi, w, doc, note=NR: G(sid, fy, (lo, hi), w % (fy, lo, hi), doc, note)
GUIDES = [
    g("MO120", 2022, 4.79, 4.93, "Altria expects its %d full-year adjusted diluted EPS to be in a range of $%.2f to $%.2f,", "Q4 2021 release"),
    g("MO122", 2022, 4.79, 4.93, _R1, "Q1 2022 release"),
    g("MO123", 2022, 4.79, 4.93, _R1, "Q2 2022 release"),
    g("MO126", 2022, 4.81, 4.89, _N1, "Q3 2022 release"),
    g("MO128", 2023, 4.98, 5.13, _E1, "Q4 2022 release"),
    g("MO132", 2023, 4.98, 5.13, _R1, "Q1 2023 release"),
    g("MO134", 2023, 4.89, 5.03, "As a result of the Transaction, we expect to deliver %d full-year adjusted diluted EPS in a range of $%.2f to $%.2f,", "8-K of 2023-06-01",
      "no range for reported EPS is given; the adjusted figure leaves out special items; lowered for planned investments in NJOY"),
    g("MO135", 2023, 4.89, 5.03, _R1, "Q2 2023 release"),
    g("MO137", 2023, 4.91, 4.98, _N1, "Q3 2023 release"),
    g("MO138", 2024, 5.00, 5.15, _D1, "Q4 2023 release"),
    g("MO140", 2024, 5.05, 5.17, "we raise our guidance for %d full-year adjusted diluted EPS to be in a range of $%.2f to $%.2f,", "8-K of 2024-03-14",
      "no range for reported EPS is given; the adjusted figure leaves out special items; raised for the lower share count expected from the repurchase"),
    g("MO142", 2024, 5.05, 5.17, "We reaffirm our %d full-year adjusted diluted EPS guidance range of $%.2f to $%.2f,", "Q1 2024 release"),
    g("MO143", 2024, 5.07, 5.15, _N1, "Q2 2024 release"),
    g("MO144", 2024, 5.07, 5.15, _R1, "Q3 2024 release"),
    g("MO145", 2025, 5.22, 5.37, _D1, "Q4 2024 release"),
    g("MO147", 2025, 5.30, 5.45, _D1, "Q1 2025 release", NA + ": '" + quote(REL["MO147"], "Our guidance range and 2024 base have been recast to exclude amortization of intangibles, which was previously included in our adjusted results.") + "'"),
    g("MO148", 2025, 5.35, 5.45, _N1, "Q2 2025 release", NA),
    g("MO149", 2025, 5.37, 5.45, _N1, "Q3 2025 release", NA),
    g("MO150", 2026, 5.56, 5.72, _D1, "Q4 2025 release", NA),
    g("MO152", 2026, 5.56, 5.72, _R1, "Q1 2026 release", NA),
    g("MO153", 2026, 5.61, 5.72, _N1, "Q2 2026 release", NA),
    g("MO154", 2026, 5.66, 5.74, _E1, "Q3 2026 release", NA),
]

# ── dividends, share repurchase programs and deals: the first filing that states each ──
DV = lambda sid, q, s: {"published": PUB[sid], "source": sid, "quarterly": q, "basis": "altria", "kind": "declared", "quote": quote(REL[sid], s)}
DIV = [DV(s, q, f"Our current annualized dividend rate is ${q * 4:.2f} per share") for s, q in (("MO126", 0.94), ("MO137", 0.98), ("MO144", 1.02), ("MO149", 1.06), ("MO154", 1.11))]
BP = lambda sid, w, s: {"published": PUB[sid], "source": sid, "words": w, "quote": quote(REL[sid], s)}
_P = "Our Board of Directors (Board) authorized a new $1 billion share repurchase program, which we expect to complete by December 31, %d."
PROGRAMS = [BP("MO128", "a new $1 billion program", _P % 2023),
            BP("MO138", "a new $1 billion program", _P % 2024),
            BP("MO140", "the program increased by $2.4 billion", "we announce a $2.4 billion increase to our existing $1 billion share repurchase program."),
            BP("MO141", "the program expanded to $3.4 billion, with a $2.4 billion accelerated share repurchase", "The ASR transactions are part of Altria’s existing share repurchase program, which was expanded to $3.4 billion"),
            BP("MO145", "a new $1 billion program", _P % 2025),
            BP("MO149", "the program expanded to $2 billion", "authorized the expansion of our existing share repurchase program from $1 billion to $2 billion, which now expires on December 31, 2026."),
            BP("MO154", "the program expanded by $1 billion", "our Board authorized a $1 billion expansion of our existing share repurchase program, which now expires on December 31, 2027.")]
# 'closed_in': the quarter the deal closed (or the charge was booked) in; the text ends with the print whose year-ago quarter also holds it.
# 'ends_with': a matter that ended leaves the text with the print of that quarter
DL = lambda sid, deal, kind, words, s, closed=None, ends=None: {"published": PUB[sid], "source": sid, "deal": deal, "kind": kind, "words": words, **({"closed_in": closed} if closed else {}),
                                                                **({"ends_with": ends} if ends else {}), "quote": quote(REL[sid], s)}
JU, FTC, NJ, AB, IQ = ("JUUL Labs, Inc.", "the Federal Trade Commission on the JUUL investment", "NJOY Holdings, Inc.", "the investment in Anheuser-Busch InBev",
                       "the U.S. rights to the IQOS system")
HZ, LT, SK, OA = "Horizon Innovations LLC, with Japan Tobacco Inc.", "the JUUL-related litigation", "the Skoal trademark", "the Optimize & Accelerate initiative"
assert {JU, FTC} <= {x["deal"] for x in BASE["deals"]}
DEALS = [DL("MO121", FTC, "complaint dismissed, on appeal", "an open proceeding, on appeal: text only", "In February 2022, the administrative law judge dismissed the FTC’s complaint."),
         DL("MO124", JU, "non-competition ended", "an equity investment: no revenues from it", "We exercised our option to be released from our JUUL non-competition obligations on September 29, 2022"),
         DL("MO125", IQ, "agreed", "rights to be assigned in April 2024, the payments a deferred gain: text only", "Altria will receive cash payments from PMI totaling approximately $2.7 billion (pre-tax) in exchange for assigning exclusive U.S. commercialization rights to the IQOS Tobacco Heating System® effective April 30, 2024."),
         DL("MO126", AB, "impairment", "a non-cash charge below operating income", "we recorded a non-cash, pre-tax impairment charge of approximately $2.5 billion for the three and nine months ended September 30, 2022", "Q3 2022"),
         DL("MO127", HZ, "agreed", "a joint venture entered into on 2022-10-26: text only", "PM USA holds a 75% economic interest in Horizon, with JTIUH having a 25% economic interest.", "Q4 2022"),
         DL("MO130", JU, "exchanged", "an equity investment given up on 2023-03-03: no revenues from it", "we have exchanged our entire minority economic investment in JUUL Labs, Inc. (JUUL) for a non-exclusive, irrevocable global license to certain of JUUL’s heated tobacco intellectual property", "Q1 2023"),
         DL("MO131", NJ, "agreed", "pending: text only", "we have entered into a definitive agreement to acquire NJOY Holdings, Inc. (NJOY) for approximately $2.75 billion in cash payable at closing"),
         DL("MO133", LT, "settlement agreed", "a charge for litigation", "we have reached agreement on terms to resolve at least 6,000 JUUL-related state and federal cases for $235 million.", "Q2 2023"),
         DL("MO134", NJ, "completed", "completed on 2023-06-01", "we have completed our acquisition of NJOY Holdings, Inc.", "Q2 2023"),
         DL("MO136", FTC, "complaint dismissed", "the proceeding ended: text only", "In June 2023, the FTC issued an order dismissing its complaint, which concluded the matter.", None, "Q3 2023"),
         DL("MO140", AB, "sale priced", "a sale of part of the stake, pending: text only", "it has agreed to sell 35 million shares of Anheuser-Busch InBev SA/NV (ABI)"),
         DL("MO141", AB, "sale completed", "a sale of part of the stake completed on 2024-03-19: no revenues from it", "upon completion of the Secondary Offering and the Share Repurchase, Altria owned approximately 159 million shares of ABI", "Q1 2024"),
         DL("MO143", IQ, "completed", "a gain below operating income", "a pre-tax gain of $2.7 billion upon the assignment of the IQOS Tobacco Heating System commercialization rights to Philip Morris International Inc. in April 2024", "Q2 2024"),
         DL("MO143", SK, "impairment", "a non-cash charge in operating income", "we recorded a non-cash, pre-tax charge of $354 million (or $0.15 per share) for an impairment of the Skoal trademark.", "Q2 2024"),
         DL("MO144", OA, "announced", "charges in operating income as they are booked", "We expect the initial phases of the Initiative will deliver at least $600 million in cumulative cost savings over the next five years", "Q4 2024"),
         DL("MO145", NJ, "import ban ordered", "under review: text only", "As a remedy, the ITC issued an exclusion order and cease-and-desist orders barring the importation and sale of ACE."),
         DL("MO147", NJ, "import ban in effect, goodwill impairment", "a non-cash charge in operating income", "As a result of the ITC orders going into effect, we recorded a non-cash impairment charge of $873 million to the e-vapor reporting unit goodwill in the first quarter of 2025.", "Q1 2025"),
         DL("MO150", NJ, "second impairment", "non-cash charges in operating income", "For the fourth quarter and full-year 2025, we recorded pre-tax charges of $1.3 billion (or $0.61 per share) and $2.2 billion (or $1.14 per share), respectively, primarily due to non-cash impairments of the e-vapor reporting unit goodwill and definite-lived intangible assets in our e-vapor products reportable segment.", "Q4 2025"),
         DL("MO150", OA, "final phases", "charges in operating income as they are booked", "We are now adding the final phases of the Initiative and continue to expect to deliver cumulative savings of at least $600 million by the end of 2029.")]

# ── the live themes, read on each 10-K in force (GENAI goes live on 2022-11-30 under the FY2021 10-K, GLP1 on 2023-08-08 under the FY2022 10-K) ──
READS = []
for sid, y in TENK.items():
    t, k = norm(text(REL[sid])), f"the FY{y} 10-K"
    assert not re.search(r"(?i)streaming|amazon|petroleum reserves|crude oil|crypto|bitcoin|blockchain|digital currenc|electric vehicle|battery-electric", t), sid
    assert not re.search(r"(?i)\bGLP|semaglutide|obesity|weight[- ]loss|\bgenerative\b|large language|chatbot|machine learning|\bGenAI\b", t), sid
    it = quote(REL[sid], "managed by third-party service providers (such as cloud providers)" if y == 2021 else "managed by third-party service providers (such as cloud data service providers)")
    clouds = re.findall(r"(?i)\bcloud\w*(?: \w+)?", t)
    assert set(clouds) <= {"cloud providers", "cloud data"}, (sid, clouds)
    shop = re.findall(r"(?i)e-commerce|electronic commerce|online retail", t)
    third = quote(REL[sid], "the sale of cigarettes by third parties over the Internet and by other means designed to avoid collection of applicable taxes")
    assert shop and set(shop) <= {"e-commerce"}, (sid, shop)
    ecom = (f"Altria makes tobacco products and is no retailer or distributor of others' goods; {k} names e-commerce as an activity of its own "
            f"('{quote(REL[sid], 'engaging in marketing and e-commerce activities')}') and names '{third}' as a source of competition for PM USA")
    climate = quote(REL[sid], "can be influenced by variations in weather patterns" + (" and natural disasters" if y >= 2024 else "") + ", including those caused by climate change")
    n = len(re.findall(r"(?i)climate change|greenhouse|paris agreement|decarboni", t))
    assert (n == 1) == (y == 2021), (sid, n)
    energy = f"Altria holds no oil, gas or coal reserves and no refining, and {k} names climate change only for tobacco leaf, whose supply '{climate}'"
    if n > 1:
        law = quote(REL[sid], "legal and regulatory requirements related to climate change and other environmental" if y >= 2024 else "Legal and regulatory requirements related to climate change and other environmental")
        energy = (f"Altria holds no oil, gas or coal reserves and no refining, and {k} names climate change for tobacco leaf, whose supply '{climate}', and for its own compliance "
                  f"('{law[0].lower() + law[1:]} ... sustainability matters'), not for demand")
    ai = re.findall(r"(?i)artificial intelligence|\bAI\b", t)
    assert bool(ai) == (y >= 2023), (sid, ai)
    genai = f"Altria makes tobacco products, no software, content or services, and {k} does not name artificial intelligence"
    if ai:
        w = quote(REL[sid], "the rapid evolution and increased adoption of artificial intelligence technologies may intensify our and our service providers’, key suppliers’ and trade customers’ cybersecurity risks.")
        genai = f"Altria makes tobacco products, no software, content or services, and {k} names artificial intelligence as a risk to its information systems and data ('{w}'), not to demand for its products"
    rs = [("CLOUD", f"{k} names cloud providers only as suppliers of the company's own information systems ('{it}')"), ("ECOMMERCE", ecom),
          ("STREAMING", f"the word 'streaming' is not in {k}, and Altria has no television or media business"), ("ENERGY_TRANSITION", energy),
          ("EV", f"Altria makes no vehicles or vehicle parts and sells no fuel, and {k} does not name electric vehicles"),
          ("CRYPTO", f"Altria runs no payments network, bank, exchange or remittance business, and {k} does not name cryptocurrencies"), ("GENAI", genai)]
    if y >= 2022:
        rs.append(("GLP1", f"Altria makes no food, beverages or medical devices, and {k} does not name GLP-1, obesity or weight-loss drugs"))
    for th, w in rs:
        READS.append({"published": PUB[sid], "source": sid, "theme": th, "applies": False, "words": w})

F = copy.deepcopy(BASE)
F["_doc"] += DOC5
F["sources"].update(SOURCES)
for k, add in (("history_vintages", VINT), ("one_off_tests", T), ("prints", P), ("guides", GUIDES), ("dividends", DIV), ("deals", DEALS), ("buyback_programs", PROGRAMS),
               ("theme_reads", READS)):
    F[k] += add
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]) or k == "one_off_tests", k
assert dump(base_of(F)) == dump(BASE), "an earlier fact changed"
new = dump(F)
with open(os.path.join(D, "checklist_mo_2022.json"), "w", encoding="utf-8") as fh:
    json.dump({k: list(dict.fromkeys(v)) for k, v in CHECKLIST.items()}, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical to the committed sheet" if COMMITTED == new else "DIFFERS from the committed sheet")
    sys.exit(0 if COMMITTED == new else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: {len(SOURCES)} sources, {len(VINT)} 10-Ks, {len(P)} prints, {len(GUIDES)} guides added")
