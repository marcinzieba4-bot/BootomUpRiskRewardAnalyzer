#!/usr/bin/env python3
"""Extend retro/facts/HPQ.json to 2022-2026 from the company's own filings (edgar.py's converted documents).

Reads the committed 2008-2021 sheet (--facts-in, as gen_hpq_2018.py writes it), keeps every earlier fact unchanged (asserted at the end) and
appends this range's sources (HQ144 on), history vintages (the FY2022-FY2026 10-Ks and the 10-K/A of September 2023, which revises fiscal
2020-2022), prints (Q1 FY22 to Q4 FY26), guides (one of them non-GAAP only), notes and dividend rates. Every raw figure is read from its own
filing's labelled row (the row text is kept in the fact and written to the verbatim checklist); guided figures are read out of the quoted
sentence by pattern; every rate, margin and change is computed, never typed; every quotation is asserted word for word in its own filing. Only
filings accepted on or before 2026-12-18 are read. The downloads:

    python3 retro/tools/edgar.py index 47217 <dir>
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 2021-11-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    git show d8ace14289:retro/facts/HPQ.json > <dir>/hpq_0821.json
    python3 -I retro/generators/hpq/gen_hpq_2022.py --filings <dir> --facts-in <dir>/hpq_0821.json [--out retro/facts/HPQ.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hpq_2022.json
"""
import argparse
import copy
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-12-18"
CIK = 47217
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert (len(OLD["sources"]), len(OLD["history_vintages"]), len(OLD["prints"]), len(OLD["guides"]), len(OLD["fy_guides"]), len(OLD["notes"])) == (
    143, 17, 58, 22, 71, 58)
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HPQ")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
SOURCES = facts["sources"]


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), None, raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?$|^[—–-]$")
FOOT = re.compile(r"\(\d\)$")          # a footnote mark glued to a figure ('$ 7,333(2)')


def cells_of(line):
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (a tuple: one after the other, and then `after`), whose other cells are numbers; returns (numbers, the row's text)."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (*(anchor if isinstance(anchor, tuple) else (anchor,)), after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        c = cells_of(lines[k])
        body = [FOOT.sub("", x).strip() for x in c[1:] if x]
        if re.fullmatch(label, c[0]) and body and all(NUMCELL.match(x) for x in body):
            vals = [num(x) for x in body]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert day <= CUT
    return day, when


def src(sid, acc, title, supports):
    assert sid not in SOURCES, sid
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pctu = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
sidn = lambda s: int(s[2:])
money = lambda x: f"${x:,.0f}M"
loss = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
usd_m = lambda x: money(x) if x >= 0 else f"$({-x:,.0f})M"

# ── sources, in the order they became public ───────────────────────────────────────────────────────────────────────────────────────
D = {}     # key -> (sid, the main document read, accession)
n = 144
E1 = "EX-99.1__*"
REL = lambda q, fy: f"HP Inc. Q{q} fiscal {fy} results (8-K exhibit 99.1)"
QS = {"Q122": "22-000006", "Q222": "22-000032", "Q322": "22-000047", "Q422": "22-000061", "Q123": "23-000015", "Q223": "23-000035", "Q323": "23-000060",
      "Q423": "23-000091", "Q124": "24-000022", "Q224": "24-000039", "Q324": "24-000068", "Q424": "24-000075", "Q125": "25-000023", "Q225": "25-000041",
      "Q325": "25-000060", "Q425": "25-000068", "Q126": "26-000009", "Q226": "26-000027", "Q326": "26-000048", "Q426": "26-000054"}
SUP = {"Q422": "; the $0.2625 quarterly dividend; a restructuring plan", "Q324": "; the repurchase authorization", "Q424": "; the $0.2894 quarterly dividend",
       "Q125": "; the restructuring plan amended", "Q425": "; the $0.30 quarterly dividend; a restructuring plan", "Q426": "; the $0.31 quarterly dividend"}
LIST = []
for k, acc in QS.items():
    q, y = int(k[1]), 2000 + int(k[2:])
    what = (f"the Q{q} FY{y % 100} print, FY{y} and the FY{y + 1} outlook" if q == 4 else f"the Q{q} FY{y % 100} print" + ("" if k == "Q325" else f" and the FY{y} outlook"))
    LIST.append((k, "0000047217-" + acc, E1, REL(q, y), what + SUP.get(k, "")))
K_ = lambda y, more="": f"history vintage FY{y} (statements: FY{y - 2}-FY{y}); the 'why'" + more
LIST += [("POLY", "0000950103-22-005264", "EX-99.1__*", "HP Inc. and Plantronics, Inc. joint release on their merger agreement (8-K exhibit 99.1)", "the agreement (display)"),
         ("CLOSE", "0000950103-22-014548", "8-K__*", "HP Inc. 8-K on the completion of its acquisition of Plantronics, Inc.", "the completion (display)"),
         ("K22", "0000047217-22-000068", "10-K__*", "HP Inc. FY2022 10-K", K_(2022)),
         ("K22A", "0000047217-23-000075", "10-K_A__*", "HP Inc. FY2022 10-K/A (amendment 1)", "history vintage FY2022 as revised (statements: FY2020-FY2022)"),
         ("SAM23", "0000047217-23-000086", E1, "HP Inc. 8-K of October 2023: fiscal 2024 outlook and dividend", "the FY2024 outlook; the $0.2756 quarterly dividend"),
         ("K23", "0000047217-23-000100", "10-K__*", "HP Inc. FY2023 10-K", K_(2023)),
         ("K24", "0000047217-24-000080", "10-K__*", "HP Inc. FY2024 10-K", K_(2024)),
         ("K25", "0000047217-25-000071", "10-K__*", "HP Inc. FY2025 10-K", K_(2025)),
         ("FEB26", "0001140361-26-003514", E1, "HP Inc. release of February 2026: interim chief executive and outlook (8-K exhibit 99.1)", "the FY2026 outlook; the change of chief executive (display)"),
         ("SEP26", "0001140361-26-037170", "8-K__*", "HP Inc. 8-K of September 2026 on its planning for fiscal 2027", "no guidance for fiscal 2027; its assumption for PC units (display)"),
         ("K26", "0000047217-26-000057", "10-K__*", "HP Inc. FY2026 10-K", K_(2026))]
for key, acc, pat, title, sup in sorted(LIST, key=lambda x: ROWS[x[1]][1]):          # in the order EDGAR accepted them
    D[key] = (src(f"HQ{n}", acc, title, sup), path(acc, pat), acc)
    n += 1
_d = [SOURCES[D[k][0]]["published"] for k in D]
assert _d == sorted(_d), "sources out of order"
sidday = lambda key: SOURCES[D[key][0]]["published"]
P8 = lambda key: path(D[key][2], "8-K__*")
E = lambda key: D[key][1]

# ── dividends: the quarterly rate, from the first filing that states it (the INTC rule) ─────────────────────────────────────────────
DV = []
for key, rate, w in [
        ("Q422", 0.2625, "which would result in a quarterly dividend of $0.2625 per share."),
        ("SAM23", 0.2756, "This will result in an annual cash dividend amount of $1.1024 per share."),
        ("Q424", 0.2894, "which would result in a quarterly dividend of $0.2894 per share."),
        ("Q425", 0.30, "which would result in a quarterly dividend of $0.30 per share."),
        ("Q426", 0.31, "which would result in a quarterly dividend of $0.31 per share.")]:
    doc = f"8-K of {SOURCES[D[key][0]]['filed'][9:19]}"
    stated = float(re.search(r"\$(\d\.\d+)", w)[1])
    assert round(stated / 4 if "annual" in w else stated, 6) == rate
    lead = f"${stated:g} a year, a quarter of it each quarter" if "annual" in w else f"4 x ${max(f'{rate:.2f}', f'{rate:g}', key=len)}"
    DV.append({"published": sidday(key), "source": D[key][0], "quarterly": rate, "doc": doc, "note": f"{lead}: '{quote(P8(key), w)}' ({doc})"})

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
STMT = (r"(?i)^Consolidated Statements of Earnings$|CONSOLIDATED STATEMENTS OF EARNINGS", r"^(Total n|N)et revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$")
WPS = r"(?i)^Weighted[- ]average shares used to compute net earnings"
COMPQ = "are characterized by strong competition among major corporations with long-established positions and a large number of new and rapidly growing firms."
SEGS3 = ("Personal Systems", "Printing", "Corporate Investments")
LEAD = {"K22": "HP is a leading global provider of personal computing and other access devices, imaging and printing products, and related technologies, solutions and services.",
        "K23": "We are a leading global provider of personal computing and other digital access devices, imaging and printing products, and related technologies, solutions and services.",
        "K24": "HP is a global technology leader and creator of solutions that enable people to bring their ideas to life and connect to the things that matter most.",
        "K26": "HP is a global technology leader redefining the Future of Work."}
LEAD["K25"] = LEAD["K24"]
ECON = {"K22": "Global, regional and local economic weakness and uncertainty could adversely affect our demand for our products and services and our business and financial performance.",
        "K23": "Economic weakness and uncertainty is expected to continue to adversely affect demand for our products and services and our business and financial performance.",
        "K24": "Economic weakness and uncertainty is expected to continue to adversely affect demand for our products and services and, as a result, our business and financial performance.",
        "K26": "Economic weakness and uncertainty are expected to continue to adversely affect demand for our products and services and may impact our expenses or our customers and, "
               "as a result, our business and financial performance."}
ECON["K25"] = ECON["K24"]
# GENAI (live from 2022-11-30) on the company's own words, recorded either way: its scope is products that generative AI replaces
AI1 = "We expect the proliferation of AI to have a significant impact on our industry and the markets in which we compete, and the development and use of AI presents competitive, reputational, and liability risks."
AI2 = {"K24": "Moreover, our actions to drive demand to AI products may result in cannibalization of demand for our traditional, non-AI products.",
       "K25": "Moreover, our actions to drive demand to AI products may result in cannibalization of demand for our traditional, non-AI products, which may result in lower net revenues and/or profit margins."}
AI2["K26"] = AI2["K25"]
TENK_OF = {"HQ72": "FY2013 10-K", "HQ81": "FY2014 10-K", "HQ96": "8-K of 2016-04-27", "HQ103": "FY2016 10-K", "HQ110": "FY2017 10-K"}
for s, x in SOURCES.items():
    m = re.search(r"FY(20(1[89]|2\d)) (10-K(/A)?)", x["title"])
    if m and s not in TENK_OF:
        TENK_OF[s] = f"FY{m[1]} {m[3]}"
VDOC = {"K22": 2022, "K22A": 2022, "K23": 2023, "K24": 2024, "K25": 2025, "K26": 2026}


def statements(p, fy):
    """The three-year statement of earnings: revenue, cost of revenue, operating and pre-tax earnings, tax, earnings, diluted shares and EPS."""
    one = lambda r, after=None: row(p, r, STMT, after, n=3)
    v, rows = {}, {}
    for k, r in dict(rev=r"(Total n|N)et revenue", cos=r"(Total c|C)ost of (net )?revenue", oi=r"Earnings from operations", pti=r"Earnings before taxes",
                     tax=r"(?i).*(provision for|benefit from).* taxes", ni=r"Net earnings").items():
        v[k], ln = one(r, r"before taxes \|" if k == "ni" else None)
        rows[k] = [ln]
    v["sh"], ln = one(r"Diluted", WPS)
    rows["sh"] = [ln]
    v["eps"], ln = one(r"Diluted", r"(?i)^Net earnings per share")
    rows["eps"] = [ln]
    assert v["tax"] == [b - a for a, b in zip(v["pti"], v["ni"])], (fy, v)     # these filings print a charge in brackets
    v["tax"] = [-x for x in v["tax"]]                                          # a charge is positive in the sheet
    return {fy - i: {k: x[i] for k, x in v.items()} | {"rows": rows} for i in range(3)}


SEL, ST = {}, {}
for key, y in VDOC.items():                    # no five-year table: the three years of the statements
    ST[key] = statements(E(key), y)
    SEL[key] = {z: dict(rev_m=d["rev"], eps=d["eps"], rows=[d["rows"]["rev"][0], d["rows"]["eps"][0]]) for z, d in ST[key].items()}
    for z, d in ST[key].items():
        assert abs(d["ni"] / d["sh"] - d["eps"]) < 0.0051, (key, z)
o_ = OLD["history_vintages"][-1]
SEL["K21"] = {y: dict(rev_m=round(o_["revenue_usd_b"][str(y)] * 1000), eps=o_["eps_normalized"][str(y)]) for y in (2019, 2020, 2021)}
SAME = lambda a, b: all(SEL[a][y][k] == SEL[b][y][k] for y in SEL[a] if y in SEL[b] for k in ("rev_m", "eps"))
assert SAME("K21", "K22") and SAME("K22A", "K23") and SAME("K23", "K24") and SAME("K24", "K25") and SAME("K25", "K26")       # no 10-K restates an earlier year ...
assert [SEL["K22A"][y]["eps"] - SEL["K22"][y]["eps"] != 0 for y in (2020, 2021, 2022)] == [True] * 3                         # ... but the 10-K/A of September 2023
NEWV = []


def one_off(key, fy, own_ni):
    """A year's listed one-off items in the Q4 release's reconciliation: the charges before taxes (amortization of intangible assets included) and the
    benefits: the credits it lists before taxes and its tax adjustments, which net the tax effect of all of them
    (a tax adjustment that lowers the year counts with the charges)."""
    q, lines = E(f"Q4{fy - 2000}"), text(E(f"Q4{fy - 2000}"))[2]
    i = next(k for k, x in enumerate(lines) if re.match(r"GAAP net earnings \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+$", x))
    assert any(re.search("Twelve months ended", x) for x in lines[i - 4:i]), (key, lines[i - 4:i])
    got, rows = {}, []
    for ln in lines[i + 1:i + 14]:
        c = cells_of(ln)
        if c[0].startswith("Non-GAAP net"):
            break
        if len(c) == 5:
            got[re.sub(r"(\([a-z]\))+$", "", c[0])] = num(c[1])
            rows.append(ln)
    ng = num(c[1])
    rows += [lines[i], ln]
    CHECK.setdefault(q, []).extend(rows)
    first = num(cells_of(lines[i])[1])
    assert first + sum(got.values()) == ng, (key, first, got, ng)              # the reconciliation adds up, so no row is missed
    tax = got.pop("Tax adjustments")
    am = got["Amortization of intangible assets"]
    return {"net_earnings_m": own_ni, "charges_before_taxes_m": sum(x for x in got.values() if x > 0) + max(tax, 0), "amortization_before_taxes_m": am,
            "benefit_net_of_tax_m": -sum(x for x in got.values() if x < 0) - min(tax, 0), "rows": rows}


def segments(p):
    lines, groups, rows = text(p)[2], [], []
    i = next(k for k in range(len(lines)) if re.match(r"Total segment net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$", lines[k]))
    dash = lambda x: 0.0 if x in ("—", "-") else num(x)
    for name in SEGS3:
        ln = next(x for x in lines[i - 45:i] if re.match(re.escape(name) + r" \| [\d,]+ \| [\d,—]+ \| [\d,]+$", x))
        c = cells_of(ln)
        CHECK.setdefault(p, []).append(ln)
        rows.append(ln)
        groups.append([name, round(num(c[1]) / 1000, 4), r1(pctu(dash(c[2]), num(c[1]))) if dash(c[2]) else None])       # no growth on a zero
    tot, _ = row(p, r"Total segment net revenue", n=3)
    ln = lines[i + 1]                          # the line below the total (read here: row() takes a bracketed single digit for a footnote mark)
    c = cells_of(ln)
    assert c[0] == "Other" and len(c) == 4, ln
    CHECK.setdefault(p, []).append(ln)
    return groups, rows, tot[0], num(c[1])


def vintage(key):
    fy, p = VDOC[key], E(key)
    sid = D[key][0]
    FY, prevv, doc = f"FY{fy % 100:02d}", (NEWV or OLD["history_vintages"])[-1], TENK_OF[sid]
    years = list(range(fy - 9, fy + 1))
    sel, st = SEL[key], ST[key]
    main = "K22" if key == "K22A" else key     # the amendment holds the statements and notes only: the business text stays that of the 10-K
    if key == "K22A":
        doc = "FY2022 10-K/A"
    assert not prevv["eps_excluded"]
    g = {k: {} for k in ("eps", "epss", "rev", "revs", "sh", "shs", "rows")}
    for y in years:            # the latest filing by this vintage's date that reports the year; an older year keeps its earlier source
        s = str(y)
        if y in sel:
            g["rev"][s], g["revs"][s] = round(sel[y]["rev_m"] / 1000, 6), sid
            g["eps"][s], g["epss"][s] = sel[y]["eps"], sid
        else:
            g["rev"][s], g["revs"][s] = prevv["revenue_usd_b"][s], prevv["revenue_sources"][s]
            g["eps"][s], g["epss"][s] = prevv["eps_normalized"][s], prevv["eps_sources"][s]
        g["sh"][s], g["shs"][s] = (st[y]["sh"], sid) if y in st else (prevv["diluted_shares_m"][s], prevv["shares_sources"][s])
        old = prevv["eps_rows"].get(s, [])
        g["rows"][s] = (sel[y]["rows"] if y in sel else old[:2]) + (st[y]["rows"]["sh"] if y in st else old[2:])
        if y != fy and key != "K22A":                                 # only the amendment revises an earlier year
            assert (g["eps"][s], g["rev"][s], g["sh"][s]) == (prevv["eps_normalized"][s], prevv["revenue_usd_b"][s], prevv["diluted_shares_m"][s]), (key, y)
    mp, mdoc = E(main), TENK_OF[D[main][0]]
    t = text(mp)[0]
    lead = quote(mp, LEAD[main])
    econ = quote(mp, ECON[main])
    comp = quote(mp, "The markets for each of our key business segments " + COMPQ if main != "K26" else "We encounter strong competition across all areas of our business.")
    assert not re.search(r"(?i)cyclical", t + text(p)[0]), key
    why = (f"'{lead}' '{comp}' '{econ}' ({mdoc}); DURABLE: no 10-K of the company of FY2007-FY{fy} calls its own business cyclical (the MU, INTC and CSCO rule: the word "
           "does not appear); of the themes in taxonomy_eras.json only OFFSHORE is live on this date, and its scope covers the services business (watch list)")
    ai = len(re.findall(r"\bAI\b|(?i:artificial intelligence)", t))
    if main == "K22":
        assert ai == 0
        genai = f"the {mdoc} does not mention artificial intelligence"
    else:
        assert ai > 20 and not re.search(r"(?i)generative AI", t), key         # and no sentence in which AI replaces a computer or a printer
        genai = (f"the {mdoc} speaks of AI as competition over new products and as a source of risk, and nowhere says that it replaces a computer or a printer: '{quote(mp, AI1)}'"
                 + (f" '{quote(mp, AI2[main])}'" if main in AI2 else ""))
    d, prev = st[fy], st[fy - 1]
    ocf, rf = row(p, r"Net cash provided by operating activities", r"^Cash flows from operating activities", n=3)
    capex, rg = row(p, r"Investment in property, plant(,| and) equipment( and purchased intangibles)?(, net)?", r"^Cash flows from operating activities", n=3)
    groups, segrows, tot, oth = segments(p)
    assert round(sum(x[1] for x in groups) * 1000) == tot and tot + oth == sel[fy]["rev_m"], (key, groups, tot, oth)
    tests = {k: x for k, x in prevv["one_off_test"].items() if int(k) in years}
    tests[str(fy)] = one_off(key, fy, d["ni"])
    for y in (2020, 2021):                     # net earnings as the latest filing gives them (the amendment revises three years)
        if str(y) in tests and y in st:
            tests[str(y)] = {**tests[str(y)], "net_earnings_m": st[y]["ni"]}
    listed = []
    for y, x in tests.items():
        ch = x.get("charges_net_of_tax_m", x["charges_before_taxes_m"])
        assert ch < x["net_earnings_m"] and x.get("benefit_net_of_tax_m", 0) < x["net_earnings_m"] - x.get("benefit_net_of_tax_m", 0), (key, y)
        listed.append(f"FY{int(y) % 100:02d} ${ch:,.0f}M{'' if 'charges_net_of_tax_m' in x else ' before taxes'} against ${x['net_earnings_m']:,.0f}M")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it: " + ", ".join(f"FY{int(y) % 100:02d} {TENK_OF[s]}" for y, s in g["epss"].items())
            + "; the releases' non-GAAP EPS leaves out the amortization of intangible assets, which recurs (not used: the AVGO, PFE and CSCO rule), and no figure "
              "excluding only one-offs is published, so restructuring and acquisition charges and the tax items stay in; every year kept passes the AAPL FY2002 test: "
              f"the charges that the filings list, net of taxes and amortization included, are {', '.join(listed)}")
    mir = []                                   # the mirror test for one-off benefits, for the years whose listed benefits are over a tenth of the year
    for y, x in tests.items():
        b = x.get("benefit_net_of_tax_m", 0)
        if int(y) > 2017 and b > 0.1 * x["net_earnings_m"]:
            mir.append(f"FY{int(y) % 100:02d}'s ${g['eps'][y]:.2f} holds ${b:,.0f}M against ${x['net_earnings_m'] - b:,.0f}M without them"
                       + (" (tax adjustments)" if y == "2018" else " (the Oracle litigation proceeds among them)" if y == "2021" else ""))
    norm += ("; and its mirror for one-off benefits, the credits and tax adjustments that the Q4 releases list: " + "; ".join(mir))
    if key == "K22A":
        norm += (f"; the {doc} revises FY20-FY22 for an error on a revenue contract in Personal Systems and other immaterial errors: "
                 + ", ".join(f"FY{y % 100} {loss(prevv['eps_normalized'][str(y)])} to {loss(sel[y]['eps'])}" for y in (2020, 2021, 2022)))
    norm += "; every year is from continuing operations, without the enterprise businesses distributed on 2015-11-01"
    dv = [x for x in OLD["dividends"] + DV if x["published"] <= SOURCES[sid]["published"]][-1]            # the rate standing on the vintage's day
    word = "earnings from operations"
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(g["epss"].values()) | set(g["revs"].values()) | set(g["shs"].values()) | {sid, D[f"Q4{fy - 2000}"][0], D[main][0]}, key=sidn),
        "fy_label": FY, "tenk": f"FY{fy}", "kind": "DURABLE", "why": why, "genai": genai,
        "eps_normalized": g["eps"], "eps_sources": g["epss"], "eps_published": {y: SOURCES[s]["published"] for y, s in g["epss"].items()},
        "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": g["rev"], "revenue_sources": g["revs"], "diluted_shares_m": g["sh"], "shares_sources": g["shs"],
        "shares_published": {y: SOURCES[s]["published"] for y, s in g["shs"].items()}, "eps_rows": g["rows"],
        "one_off_test": tests, "normalization": norm, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": r2(d["oi"] / d["rev"] * 100),
        "prev_fy_op_margin_note": f"{FY} {word} {usd_m(d['oi'])} / net revenue {money(d['rev'])} ({doc})",
        "prev_fy_pretax_margin": r2(d["pti"] / d["rev"] * 100),
        "prev_fy_pretax_margin_note": f"{FY} earnings before taxes {usd_m(d['pti'])} / net revenue {money(d['rev'])} ({doc})",
        "prev_fy_gross_margin": r2((d["rev"] - d["cos"]) / d["rev"] * 100), "prev_fy_sales_growth": r1(pctu(prev["rev"], d["rev"])),
        "tax_rate": round(d["tax"] / d["pti"], 4),
        "tax_note": f"{FY} {'provision for' if d['tax'] > 0 else 'benefit from'} taxes {money(abs(d['tax']))} / earnings before taxes {usd_m(d['pti'])} ({doc})",
        "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": FY,
        "fcf_note": f"net cash provided by operating activities {money(ocf[0])} less {cells_of(rg)[0].replace("Investment", "investment")} {money(abs(capex[0]))}",
        "dividend_annual": round(4 * dv["quarterly"], 4), "dividend_note": dv["note"],
        "business_line": OLD["separation_updates"][-1]["business_line"],
        "groups": sorted(groups, key=lambda x: -x[1]), "groups_rows": segrows,
        "groups_basis": f"{FY} net revenue by segment before inter-segment eliminations ({doc})",
        "company": "HP Inc.", "exchange": "New York Stock Exchange", "pe_window_start": "2002-11-01", "basis": "continuing operations",
        "rows": [x for k in ("rev", "cos", "oi", "pti", "tax", "ni") for x in d["rows"][k]] + [rf, rg]}
    # readings of the themes that go live in the range, on the filing's own words (recorded either way)
    v["theme_words"] = {w: len(re.findall(r"(?i)\b" + w, t)) for w in ("e-commerce", "streaming", "cable television", "oil", "coal", "cloud", "electric vehicle",
                                                                       "cryptocurrenc", "blockchain", "generative AI", "GLP-1")}
    assert not any(v["theme_words"][w] for w in ("streaming", "electric vehicle", "cryptocurrenc", "blockchain", "generative AI", "GLP-1")), v["theme_words"]
    NEWV.append(v)


for key in VDOC:
    vintage(key)

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
QTR = r"^(Total n|N)et revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$"               # the three-month statement: the quarter, the quarter before, a year ago
YTD = r"^(Total n|N)et revenue \| [\d,]+ \| [\d,]+$"
BS = r"^Current assets:"
FN = r"(\([ab]\))?"


def stmt(p, at, n):
    def one(label, after=None):
        lines = text(p)[2]
        i = next(k for k in range(len(lines)) if re.search(at, lines[k]))
        if after:
            i = next(k for k in range(i, len(lines)) if re.search(after, lines[k]))
        for ln in lines[i:]:
            c = cells_of(ln)
            body = [x for x in c[1:] if x]
            if re.fullmatch(label, c[0]) and len(body) == n and all(NUMCELL.match(x) for x in body):
                CHECK.setdefault(p, []).append(ln)
                return [num(x) for x in body], ln
        raise AssertionError((p, label))
    g = {k: one(r) for k, r in dict(sales=r"(Total n|N)et revenue", cos=r"(Total c|C)ost of (net )?revenue" + FN, rd=r"Research and development", sga=r"Selling, general and administrative" + FN,
                                    op=r"Earnings from operations", pti=r"Earnings before taxes").items()}
    g["ni"] = one(r"Net (\(loss\) )?earnings( \(loss\))?", r"before taxes \|")
    g["tax"] = one(r"(?i).*(provision for|benefit from).* taxes" + FN, r"before taxes \|")
    g["eps"] = one(r"Diluted", r"(?i)^Net earnings (\(loss\) )?per share")
    g["shares"] = one(r"Diluted", WPS)
    for a, b, c in zip(g["pti"][0], g["tax"][0], g["ni"][0]):       # a charge is printed in brackets
        assert a + b == c, (p, a, b, c)
    return g


UP = r"(up|down)? ?([\d.]+)% in constant currency"


def qtr(key, q, fy, period_end, release, inv_key, next_print, lead, note=()):
    sid, p, acc = D[key]
    quarter = f"Q{q} FY{fy % 100:02d}"
    day, when = pub(acc)
    g = stmt(p, QTR, 3)
    v = {k: x[0] for k, x in g.items()}
    inv, inv_row = row(p, r"Inventory", BS, n=2)
    cash, c1 = row(p, r"Cash and cash equivalents|Cash, cash equivalents and restricted cash", BS, n=2)
    npay, c3 = row(p, r"Notes payable and short-term borrowings", BS, n=2)
    ltd, c4 = row(p, r"Long-term debt" + FN, BS, n=2)
    if inv_key == key:                         # a Q4: the release's prior year-end column
        ip = (inv[1], sid, inv_row)
    elif inv_key in D:
        x, ln = row(E(inv_key), r"Inventory", BS, n=2)
        ip = (x[0], D[inv_key][0], ln)
    else:                                      # a quarter of fiscal 2021: that print's own row in the earlier sheet
        o = next(x for x in OLD["prints"] if x["quarter"] == inv_key)
        ip = (o["raw"]["inventory_m"], o["source"], o["rows"]["inv"])
    s = v["sales"]
    raw = dict(sales_m=s[0], sales_prior_m=s[2], gross_profit_m=s[0] - v["cos"][0], gross_profit_prior_m=s[2] - v["cos"][2],
               rd_m=v["rd"][0], rd_prior_m=v["rd"][2], sga_m=v["sga"][0], sga_prior_m=v["sga"][2],
               op_income_m=v["op"][0], op_income_prior_m=v["op"][2], inventory_m=inv[0], inventory_prior_m=ip[0], sales_prev_q_m=s[1])
    gm, gm0 = raw["gross_profit_m"] / s[0] * 100, raw["gross_profit_prior_m"] / s[2] * 100
    om, om0 = raw["op_income_m"] / s[0] * 100, raw["op_income_prior_m"] / s[2] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    sg = pctu(s[2], s[0])
    t = text(p)[0]
    pat = r"HP.s dividend payment of \$[\d.]+ per share in the \w+ quarter resulted in cash usage of \$[\d.]+ (?:billion|million)\.(?: HP (?:also )?utilized \$[\d.,]+ (?:billion|million) of cash during the quarter to repurchase [^|]{0,80}? open market\.)?"
    buy = quote(p, re.search(pat, t).group(0))
    quote(p, lead)
    m = re.search(UP, lead)                    # growth without currency, a decimal rounded half up (the ACN rule); the sentence keeps the published figure
    cc = math.floor(float(m[2]) * (-1 if m[1] == "down" else 1) + 0.5)
    rt = (f"during the session: 8-K {when}, public before that day's close" if when.endswith("during the session") else
          f"after the close: 8-K {when}; public before the open of the next trading day")
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": rt,
          "period_end": period_end, "raw": raw, "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=None, notes_payable=c3, ltd=c4),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]}, "extra_sources": sorted(({ip[1]} | {D[k.lstrip("@")][0] for k, _, _ in note}) - {sid}, key=sidn),
          "sales_b": round(s[0] / 1000, 4), "sales_pct": r1(sg), "sales_cc_pct": cc, "seq_pct": r1(pctu(s[1], s[0])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])), "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg),
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][2], "diluted_shares_m": v["shares"][0],
          "cash_b": round(cash[0] / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3), "debt_note": f"debt ${(ltd[0] + npay[0]) / 1000:.3f}B",
          "cash_label": cells_of(c1)[0],
          "sales_note": f"net revenue {money(s[0])} vs {money(s[2])} a year earlier, {money(s[1])} the quarter before; '{lead}'",
          "inventory_note": f"inventory {money(inv[0])} ({period_end}) vs {money(ip[0])} a year earlier (" +
                            ("the release's prior year-end column)" if inv_key == key else "the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS {loss(v['eps'][0])} vs {loss(v['eps'][2])}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print, "cash_return_text": f"'{buy}' ({quarter} release)",
          "basis": "continuing operations"}
    if note:
        pr["note"] = "; ".join(f"{a}'{quote(P8(k[1:]) if k[0] == '@' else E(k), x)}'" for k, a, x in note)
    if q == 4:                                 # the full year extends the history from the release until the 10-K
        f, rel = f"FY{fy % 100:02d}", f"{quarter} release"
        yy = stmt(p, YTD, 2)
        y = {k: x[0] for k, x in yy.items()}
        tax = y["pti"][0] - y["ni"][0]
        w, pw = "earnings from operations", "earnings before taxes"
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f, "eps_normalized": y["eps"][0], "revenue_usd_b": round(y["sales"][0] / 1000, 6),
            "diluted_shares_m": y["shares"][0], "normalization_note": f"{f} from the {rel} (GAAP)" + YEAR_NOTE.get(fy, ""),
            "op_margin": r2(y["op"][0] / y["sales"][0] * 100), "op_margin_note": f"{f} {w} {usd_m(y['op'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "pretax_margin": r2(y["pti"][0] / y["sales"][0] * 100),
            "pretax_margin_note": f"{f} {pw} {usd_m(y['pti'][0])} / net revenue {money(y['sales'][0])} ({rel})",
            "gross_margin": r2((1 - y["cos"][0] / y["sales"][0]) * 100), "sales_growth": r1(pctu(y["sales"][1], y["sales"][0])),
            "tax_rate": round(tax / y["pti"][0], 4),
            "tax_note": f"{f} {'provision for' if tax > 0 else 'benefit from'} taxes {money(abs(tax))} / {pw} {usd_m(y['pti'][0])}", "rows": [x[1] for x in yy.values()]}
        k = f"K{fy - 2000}"
        d = ST[k][fy]                          # the 10-K that follows agrees with the release (asserted)
        assert (d["sh"], d["rev"], SEL[k][fy]["eps"], d["oi"], d["pti"], d["tax"]) == (
            y["shares"][0], y["sales"][0], y["eps"][0], y["op"][0], y["pti"][0], tax), fy
        k0 = "K21" if fy == 2022 else "K22A" if fy == 2023 else f"K{fy - 2001}"
        assert (y["eps"][1], y["sales"][1]) == (SEL[k0][fy - 1]["eps"], SEL[k0][fy - 1]["rev_m"]), fy     # and the prior-year column is the standing vintage's
    PR.append(pr)


YEAR_NOTE = {2022: "; its restructuring and acquisition charges stay in, as published"}
W2 = lambda y, q, b, x: f"announced fiscal {y} {q} quarter net revenue of ${b} billion, {x} from the prior-year period"
W4 = lambda b, x: f"Fourth quarter net revenue was ${b} billion, {x} from the prior-year period"
CC = lambda a, b: f"{a} ({b} in constant currency)"
qtr("Q122", 1, 2022, "2022-01-31", "Feb 28", "Q1 FY21", "Q2 FY22 print (May)", W2(2022, "first", "17.0", CC("up 8.8%", "up 8.2%")))
qtr("Q222", 2, 2022, "2022-04-30", "May 31", "Q2 FY21", "Q3 FY22 print (August)", W2(2022, "second", "16.5", CC("up 3.9%", "up 4.9%")))
qtr("Q322", 3, 2022, "2022-07-31", "Aug 30", "Q3 FY21", "Q4 FY22 print (November)", W2(2022, "third", "14.7", CC("down 4.1%", "down 1.9%")),
    [("CLOSE", "the day before: ", "issued a press release announcing the completion of HP’s acquisition of Plantronics, Inc.")])
qtr("Q422", 4, 2022, "2022-10-31", "Nov 22", "Q422", "Q1 FY23 print (February)", W4("14.8", CC("down 11.2%", "down 8.0%")),
    [("@Q422", "a restructuring plan: ", "HP anticipates incurring approximately $1.0 billion in restructuring and other charges due to both labor and non-labor actions")])
qtr("Q123", 1, 2023, "2023-01-31", "Feb 28", "Q122", "Q2 FY23 print (May)", W2(2023, "first", "13.8", CC("down 18.8%", "down 14.7%")))
qtr("Q223", 2, 2023, "2023-04-30", "May 30", "Q222", "Q3 FY23 print (August)", W2(2023, "second", "12.9", CC("down 21.7%", "down 18.0%")))
qtr("Q323", 3, 2023, "2023-07-31", "Aug 29", "Q322", "Q4 FY23 print (November)", W2(2023, "third", "13.2", CC("down 9.9%", "down 7.4%")),
    [("Q323", "", "HP revised its prior period financial statements for an accounting correction related to a revenue contract in the Personal Systems segment.")])
qtr("Q423", 4, 2023, "2023-10-31", "Nov 21", "Q423", "Q1 FY24 print (February)", W4("13.8", CC("down 6%", "down 5%")))
qtr("Q124", 1, 2024, "2024-01-31", "Feb 28", "Q123", "Q2 FY24 print (May)", W2(2024, "first", "13.2", CC("down 4.4%", "down 4.9%")))
qtr("Q224", 2, 2024, "2024-04-30", "May 29", "Q223", "Q3 FY24 print (August)", W2(2024, "second", "12.8", CC("down 0.8%", "down 1.2%")))
qtr("Q324", 3, 2024, "2024-07-31", "Aug 28", "Q323", "Q4 FY24 print (November)", W2(2024, "third", "13.5", CC("up 2%", "up 3%")),
    [("@Q324", "", "increased HP's authorization to repurchase shares of its common stock to $10.0 billion in total")])
qtr("Q424", 4, 2024, "2024-10-31", "Nov 26", "Q424", "Q1 FY25 print (February)", W4("14.1", CC("up 1.7%", "up 2.3%")))
TRF = lambda x: f"HP’s outlook reflects the added cost driven by the current U.S. {x}, and associated mitigations."
qtr("Q125", 1, 2025, "2025-01-31", "Feb 27", "Q124", "Q2 FY25 print (May)", W2(2025, "first", "13.5", CC("up 2.4%", "up 3.3%")),
    [("Q125", "", TRF("tariff increases on China")),
     ("@Q125", "the restructuring plan amended: ", "HP anticipates incurring approximately $150 million in additional restructuring and other charges in connection with the plan amendment")])
qtr("Q225", 2, 2025, "2025-04-30", "May 28", "Q224", "Q3 FY25 print (August)", W2(2025, "second", "13.2", CC("up 3.3%", "up 4.5%")), [("Q225", "", TRF("tariffs in place"))])
qtr("Q325", 3, 2025, "2025-07-31", "Aug 27", "Q324", "Q4 FY25 print (November)", W2(2025, "third", "13.9", CC("up 3.1%", "up 3.3%")),
    [("Q325", "", TRF("trade-related regulations in place"))])
qtr("Q425", 4, 2025, "2025-10-31", "Nov 25", "Q425", "Q1 FY26 print (February)", W4("14.6", CC("up 4.2%", "up 3.8%")),
    [("Q425", "", TRF("trade-related regulations in place")),
     ("@Q425", "a restructuring plan: ", "HP anticipates incurring approximately $650 million in restructuring and other charges due to both labor and non-labor actions.")])
qtr("Q126", 1, 2026, "2026-01-31", "Feb 24", "Q125", "Q2 FY26 print (May)", W2(2026, "first", "14.4", CC("up 6.9%", "up 5.2%")),
    [("Q126", "in words, so the range stands: ", "at this time HP expects to be at the lower end of the fiscal 2026 guidance range for GAAP diluted net EPS")])
qtr("Q226", 2, 2026, "2026-04-30", "May 27", "Q225", "Q3 FY26 print (August)", W2(2026, "second", "14.4", CC("up 9.0%", "up 6.3%")))
qtr("Q326", 3, 2026, "2026-07-31", "Aug 26", "Q325", "Q4 FY26 print (November)", W2(2026, "third", "15.7", CC("up 12.5%", "up 10.9%")),
    [("Q326", "", "Both GAAP and non-GAAP diluted net EPS included an $0.11 favorable impact from tariff refunds.")])
qtr("Q426", 4, 2026, "2026-10-31", "Nov 24", "Q426", "Q1 FY27 print (February)", W4("16.0", CC("up 9.3%", "up 8.6%")),
    [("Q426", "for the year: ", "Both GAAP and non-GAAP diluted net EPS included a $0.26 favorable impact from tariff refunds")])
BYQ = {p["quarter"]: p for p in OLD["prints"] + PR}
REVISED = {}                                     # a release's quarter-before and year-ago revenue are those of the earlier releases, but for the revision of August 2023
for a, b in zip([OLD["prints"][-1]] + PR, PR):
    for k, x in (("sales_prev_q_m", a), ("sales_prior_m", BYQ[f"{b['quarter'][:5]}{b['fy'] - 2001:02d}"])):
        if b["raw"][k] != x["raw"]["sales_m"]:
            REVISED[(b["quarter"], x["quarter"])] = (x["raw"]["sales_m"], b["raw"][k])
assert set(REVISED) == {("Q3 FY23", "Q2 FY23"), ("Q3 FY23", "Q3 FY22"), ("Q4 FY23", "Q4 FY22"), ("Q1 FY24", "Q1 FY23"), ("Q2 FY24", "Q2 FY23")}, REVISED

# ── guides: GAAP EPS for the fiscal year, in numbers; no filing of the range guides revenue in numbers ─────────────────────────────
FG = []
NN = r"\$(\d+(?:\.\d+)?)"


def fyguide(key, doc, fy, q):
    g = {"fy": fy, "published": sidday(key), "source": D[key][0], "doc": doc, "eps_quote": quote(E(key), q)}
    m = re.search(r"(?<!non-)GAAP diluted net EPS (?:to be )?in the range of " + NN + r" to \$?(\d+(?:\.\d+)?)", q)
    assert float(m[1]) < float(m[2]) and not re.search("non-GAAP", q) and str(fy) in q, q
    g["eps_range"] = [float(m[1]), float(m[2])]
    FG.append(g)


R_ = lambda y, b, v="HP estimates", f="For fiscal": f"{f} {y}, {v} GAAP diluted net EPS to be in the range of {b}"
UPD = "HP is updating its estimate of"
fyguide("Q122", "Q1 FY22 release", 2022, R_(2022, "$3.87 to $4.07", UPD))
fyguide("Q222", "Q2 FY22 release", 2022, R_(2022, "$3.79 to $3.93", UPD))
fyguide("Q322", "Q3 FY22 release", 2022, R_(2022, "$3.46 to $3.56", f="For the fiscal year") + ", which includes a GAAP-only charge of approximately $0.27 towards acquisition-related charges for Poly")
fyguide("Q422", "Q4 FY22 release", 2023, R_(2023, "$2.22 to $2.62"))
fyguide("Q123", "Q1 FY23 release", 2023, R_(2023, "$2.22 to $2.62", "HP reaffirms"))
fyguide("Q223", "Q2 FY23 release", 2023, R_(2023, "$2.91 to $3.11"))
fyguide("Q323", "Q3 FY23 release", 2023, R_(2023, "$2.95 to $3.07"))
fyguide("SAM23", "8-K of 2023-10-10", 2024, R_(2024, "$2.75 to $3.15", "the company estimates"))
fyguide("Q423", "Q4 FY23 release", 2024, R_(2024, "$2.68 to $3.08"))
fyguide("Q124", "Q1 FY24 release", 2024, R_(2024, "$2.61 to $3.01"))
fyguide("Q224", "Q2 FY24 release", 2024, R_(2024, "$2.60 to $2.90"))
fyguide("Q324", "Q3 FY24 release", 2024, R_(2024, "$2.62 to $2.72"))
fyguide("Q424", "Q4 FY24 release", 2025, R_(2025, "$3.06 to $3.36"))
fyguide("Q125", "Q1 FY25 release", 2025, R_(2025, "$2.86 to 3.16"))
fyguide("Q225", "Q2 FY25 release", 2025, R_(2025, "$2.32 to $2.62"))
assert not re.search(r"For (the )?fiscal (year )?2025, HP [^.]*EPS", text(E("Q325"))[0])                 # no yearly range in the Q3 FY25 release
fyguide("Q425", "Q4 FY25 release", 2026, R_(2026, "$2.47 to $2.77"))
fyguide("FEB26", "8-K of 2026-02-03", 2026, "For fiscal 2026, HP continues to expect GAAP diluted net EPS in the range of $2.47 to $2.77")
fyguide("Q126", "Q1 FY26 release", 2026, R_(2026, "$2.47 to $2.77", "HP maintains its annual guidance with estimated"))
fyguide("Q226", "Q2 FY26 release", 2026, R_(2026, "$2.15 to $2.45", UPD))
fyguide("Q326", "Q3 FY26 release", 2026, R_(2026, "$2.52 to $2.62", "HP is raising its estimate of"))
assert not re.search(r"(?<!non-)GAAP diluted net EPS to be", text(E("Q426"))[0])                         # the first release with no GAAP range: non-GAAP only, for the next year
FG.append({"fy": 2027, "published": sidday("Q426"), "source": D["Q426"][0], "doc": "Q4 FY26 release", "nongaap_only": True,
           "eps_quote": quote(E("Q426"), "For fiscal 2027, HP estimates non-GAAP diluted net EPS to be in the range of $3.15 to $3.45."),
           "reason": quote(E("Q426"), "Other than these known adjustments, certain items such as certain litigation charges (benefits) and tax adjustments cannot be reasonably "
                                      "estimated or predicted or is dependent on future events outside of our control and reconciliation is not available without unreasonable effort.")})
FG.sort(key=lambda g: g["published"])
for k in [k for k in D if k[0] == "Q" or k in ("SAM23", "FEB26")]:
    t = text(E(k))[0]                          # no outlook sentence on revenue in numbers
    assert not re.search(r"(?i)\b(now )?(expects|estimates|anticipates) [^.]*(revenue of approximately|revenue (to be )?in the range|revenue growth of|revenue will be|revenue to (grow|decline))[^.]*\d", t), k

# ── notes: what a filing between two releases says (display only, until the next release) ─────────────────────────────────────────
NOTES = []
for key, lead, t, p in [
        ("POLY", "an all-cash agreement to buy Plantronics, Inc.: ", "valued at approximately $3.3 billion, inclusive of Poly’s net debt.", P8("POLY")),
        ("CLOSE", "", "issued a press release announcing the completion of HP’s acquisition of Plantronics, Inc.", None),
        ("K22A", "why it is amended: ", "the Company identified an accounting error related to a revenue contract in the Personal Systems segment.", None),
        ("SAM23", "fiscal 2024 outlook: ", "GAAP diluted net EPS to be in the range of $2.75 to $3.15", None),
        ("FEB26", "fiscal 2026 outlook: ", "HP continues to expect GAAP diluted net EPS in the range of $2.47 to $2.77", None),
        ("SEP26", "", "HP continues to remain in its planning period for fiscal 2027 and is not providing financial guidance for fiscal 2027 in this report.", None),
        ("SEP26", "", "HP’s preliminary planning assumption is that industry-wide personal computer unit volumes decline roughly mid-single-digits in percentage terms in "
         "calendar year 2027 as compared to calendar year 2026.", None)]:
    sid = D[key][0]
    form = SOURCES[sid]["title"]
    kind = "10-K/A" if key == "K22A" else "8-K"
    NOTES.append({"published": SOURCES[sid]["published"], "source": sid, "text": f"{lead}'{quote(p or E(key), t)}' ({kind} accepted {SOURCES[sid]['filed'][9:19]})"})

facts["_doc"] = ("Dated fact sheet for the HPQ retrospectives (retro/README.md, 'HPQ'), generated by retro/generators/hpq/gen_hpq.py (2008-2009), gen_hpq_2010.py "
                 "(2010-2013), gen_hpq_2014.py (2014-2017), gen_hpq_2018.py (2018-2021) and gen_hpq_2022.py (2022-2026) from the company's own filings. Every value carries a source id and its publication date; the builder "
                 "reads nothing published after AS_OF.")
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0])))
for k, x in (("history_vintages", NEWV), ("prints", PR), ("fy_guides", FG), ("notes", NOTES), ("dividends", DV)):
    facts[k] = facts[k] + x
for k, x in OLD.items():                       # every earlier fact unchanged
    if k == "sources":
        assert all(facts[k][s] == x[s] for s in x)
    elif isinstance(x, list):
        assert facts[k][:len(x)] == x, k
    elif k != "_doc":
        assert facts[k] == x, k
for k in ("history_vintages", "prints", "guides", "fy_guides", "notes", "dividends", "separation_updates"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "HPQ.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_hpq_2022.json")
with open(chk, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, {len(facts['guides'])} quarter "
      f"guides, {len(facts['fy_guides'])} fiscal-year guides, {len(facts['notes'])} notes, {len(facts['dividends'])} dividends")
for v in NEWV:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["sources"], v["groups"], v["fcf_b"], v["tax_rate"], v["prev_fy_op_margin"],
          v["theme_words"], {y: [x.get(k) for k in ("charges_net_of_tax_m", "charges_before_taxes_m", "benefit_net_of_tax_m", "net_earnings_m")] for y, x in v["one_off_test"].items()})
for p in PR:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "sales_cc_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
          "op_margin_bp", "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "cash_b", "debt_note")))
for g in FG:
    print(g["published"], g["fy"], g.get("eps_range", "non-GAAP only"))
