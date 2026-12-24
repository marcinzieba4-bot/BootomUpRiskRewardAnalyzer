#!/usr/bin/env python3
"""Extend retro/facts/CSCO.json to 2018-2021 from Cisco Systems, Inc.'s own filings (edgar.py's converted documents).

Reads the 2008-2017 sheet (--facts-in, as gen_csco_1417.py writes it), keeps every earlier fact unchanged (asserted at the end) and
appends this range's sources (CSC76 on), history vintages (the FY2018-FY2021 10-Ks; FY2018 excluded, the Tax Act year), prints (Q2 FY18
to Q1 FY22), guides (each release's next-quarter revenue range), fiscal-year guides (GAAP EPS and revenue, from the Q4 FY21 release) and
dividends. Every raw figure is read from its own filing's labelled row (the row text is kept in the fact and written to the verbatim
checklist); every rate, margin and change is computed, never typed; every quotation is asserted word for word in its own filing. Only
filings accepted on or before 2021-12-31 are read. The downloads, beside those of the three earlier generators:

    python3 retro/tools/edgar.py index 858877 <dir>
    python3 retro/tools/edgar.py fetch 858877 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    (gen_csco.py, gen_csco_1013.py and gen_csco_1417.py as their docstrings say, the last with --out <dir>/csco_1417.json)
    python3 -I retro/generators/csco/gen_csco_1821.py --filings <dir> --facts-in <dir>/csco_1417.json [--out retro/facts/CSCO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_csco_1821.json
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
_ap.add_argument("--facts-in", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2021-12-31"
CIK = 858877
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert len(OLD["sources"]) == 75 and len(OLD["history_vintages"]) == 12 and len(OLD["prints"]) == 42 and len(OLD["guides"]) == 18
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("CSCO")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
SOURCES = facts["sources"]


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if h.endswith(".rows.txt")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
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
    return -float(t.strip("()")) if t.startswith("(") else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?$|^[—–-]$")
cells_of = lambda line: [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None):
    """The first row whose label matches `label` (a regex on the first cell), at or after the first line matching `anchor` (and then
    `after`), whose other cells are all numbers; returns (numbers, the row's text)."""
    lines, i = text(p)[1], 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        c = cells_of(lines[k])
        body = [x for x in c[1:] if x]
        if re.fullmatch(label, c[0]) and body and all(NUMCELL.match(x) for x in body) and (n is None or len(body) == n):
            CHECK.setdefault(p, []).append(lines[k])
            return [num(x) for x in body], lines[k]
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
sidn = lambda s: int(s[3:])
m0 = lambda x: f"${x:,.0f}M"
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources ─────────────────────────────────────────────────────────────────────────────────
OLDP = {p["quarter"].replace(" FY", ""): p for p in OLD["prints"]}
acc_of = lambda sid: re.search(r"/([\d-]+)\.txt$", SOURCES[sid]["url"]).group(1)
R = {k: (OLDP[k]["source"], path(acc_of(OLDP[k]["source"]), "EX-99.1__*.rows.txt"), acc_of(OLDP[k]["source"]))
     for k in ("Q217", "Q317", "Q417", "Q118")}                     # the 2014-2017 sheet's releases the year-ago columns are read against
K = {}
N = 75
S25, S77 = "0001193125", "0000858877"


def nxt():
    global N
    N += 1
    return f"CSC{N}"


for kind, key, acc, title, sup in [
        ("R", "Q218", f"{S25}-18-045716", "Cisco Q2 fiscal 2018 results (8-K exhibit 99.1)",
         "the Q2 FY18 print; the Q3 FY18 revenue guide; the quarterly dividend of $0.33"),
        ("R", "Q318", f"{S25}-18-165248", "Cisco Q3 fiscal 2018 results (8-K exhibit 99.1)", "the Q3 FY18 print; the Q4 FY18 revenue guide"),
        ("R", "Q418", f"{S25}-18-249746", "Cisco Q4 fiscal 2018 results (8-K exhibit 99.1)", "the Q4 FY18 print and FY2018; the Q1 FY19 revenue guide"),
        ("K", "F2018", f"{S77}-18-000011", "Cisco FY2018 10-K", "history vintage FY2018 (selected data: FY2014-FY2018); the 'why'"),
        ("R", "Q119", f"{S25}-18-326716", "Cisco Q1 fiscal 2019 results (8-K exhibit 99.1)", "the Q1 FY19 print; the Q2 FY19 revenue guide"),
        ("R", "Q219", f"{S25}-19-037964", "Cisco Q2 fiscal 2019 results (8-K exhibit 99.1)",
         "the Q2 FY19 print; the Q3 FY19 revenue guide; the quarterly dividend of $0.35"),
        ("R", "Q319", f"{S25}-19-147994", "Cisco Q3 fiscal 2019 results (8-K exhibit 99.1)", "the Q3 FY19 print; the Q4 FY19 revenue guide"),
        ("R", "Q419", f"{S25}-19-221195", "Cisco Q4 fiscal 2019 results (8-K exhibit 99.1)", "the Q4 FY19 print and FY2019; the Q1 FY20 revenue guide"),
        ("K", "F2019", f"{S77}-19-000012", "Cisco FY2019 10-K", "history vintage FY2019 (selected data: FY2015-FY2019); the 'why'"),
        ("R", "Q120", f"{S25}-19-291002", "Cisco Q1 fiscal 2020 results (8-K exhibit 99.1)", "the Q1 FY20 print; the Q2 FY20 revenue guide"),
        ("R", "Q220", f"{S25}-20-033208", "Cisco Q2 fiscal 2020 results (8-K exhibit 99.1)",
         "the Q2 FY20 print; the Q3 FY20 revenue guide; the quarterly dividend of $0.36"),
        ("R", "Q320", f"{S25}-20-141598", "Cisco Q3 fiscal 2020 results (8-K exhibit 99.1)", "the Q3 FY20 print; the Q4 FY20 revenue guide"),
        ("R", "Q420", f"{S25}-20-217658", "Cisco Q4 fiscal 2020 results (8-K exhibit 99.1)", "the Q4 FY20 print and FY2020; the Q1 FY21 revenue guide"),
        ("K", "F2020", f"{S77}-20-000010", "Cisco FY2020 10-K", "history vintage FY2020 (selected data: FY2016-FY2020); the 'why'"),
        ("R", "Q121", f"{S25}-20-291658", "Cisco Q1 fiscal 2021 results (8-K exhibit 99.1)", "the Q1 FY21 print; the Q2 FY21 revenue guide"),
        ("R", "Q221", f"{S25}-21-034339", "Cisco Q2 fiscal 2021 results (8-K exhibit 99.1)",
         "the Q2 FY21 print; the Q3 FY21 revenue guide; the quarterly dividend of $0.37"),
        ("R", "Q321", f"{S25}-21-166614", "Cisco Q3 fiscal 2021 results (8-K exhibit 99.1)", "the Q3 FY21 print; the Q4 FY21 revenue guide"),
        ("R", "Q421", f"{S25}-21-250360", "Cisco Q4 fiscal 2021 results (8-K exhibit 99.1)",
         "the Q4 FY21 print and FY2021; the Q1 FY22 revenue guide; the FY2022 GAAP EPS and revenue guides"),
        ("K", "F2021", f"{S77}-21-000013", "Cisco FY2021 10-K", "history vintage FY2021 (statements of operations: FY2019-FY2021); the 'why'"),
        ("R", "Q122", f"{S25}-21-332467", "Cisco Q1 fiscal 2022 results (8-K exhibit 99.1)",
         "the Q1 FY22 print; the Q2 FY22 revenue guide; the FY2022 GAAP EPS and revenue guides")]:
    sid = src(nxt(), acc, title, sup)
    if kind == "R":
        R[key] = (sid, path(acc, "EX-99.1__*.rows.txt"), acc)
    else:
        K[key] = (sid, path(acc, "10-K__*.rows.txt"), acc)

# ── the selected data and the statements of operations of each annual report ─────────────────────────────────────────────────────
STMT = r"(?i)^consolidated statements of operations"
BAL = r"(?i)^(condensed )?consolidated balance sheets"
OV = OLD["history_vintages"][-1]                       # the FY2017 10-K's vintage: each older year from the latest filing that reports it
assert OV["fy_label"] == "FY17"
SEL, ST = {}, {}
LAB = dict(rev=r"Total net sales|Total revenue", gm=r"GROSS MARGIN", rd=r"Research and development", sm=r"Sales and marketing",
           ga=r"General and administrative", oi=r"OPERATING INCOME", pti=r"INCOME BEFORE PROVISION FOR INCOME TAXES",
           tax=r"Provision for income taxes", ni=r"NET INCOME")
for fy in range(2018, 2022):
    p, key = K[f"F{fy}"][1], f"F{fy}"
    v = {k: row(p, r, STMT, n=3) for k, r in LAB.items()}
    ST[key] = {fy - i: {k: x[0][i] for k, x in v.items()} | {"rows": {k: x[1] for k, x in v.items()}} for i in range(3)}
    if fy < 2021:
        an, n = r"^Revenue \|", 5
        rev, a = row(p, r"Revenue", an, n=5)
        eps, b = row(p, r"Net income per share—diluted", an, n=5)
        sh, c = row(p, r"Shares used in per-share calculation—diluted", an, n=5)
    else:                                              # no selected data in the FY2021 10-K: the years in its statements of operations
        assert "Selected Financial Data" not in text(p)[0] and n == 5
        n = 3
        rev, a = v["rev"]
        eps, b = row(p, r"Diluted", STMT, r"^Net income per share", n=3)
        sh, c = row(p, r"Diluted", STMT, r"^Shares used in per-share calculation", n=3)
    SEL[key] = {fy - i: dict(rev_m=rev[i], eps_net=eps[i], shares_m=sh[i], rows=[a, b, c]) for i in range(n)}
    assert all(ST[key][z]["rev"] == SEL[key][z]["rev_m"] for z in ST[key]), key      # the statements' revenue equals the selected data's
    for z in ST[key]:                                  # no year's operating income, taxes or net income moves between 10-Ks (asserted)
        for j in range(2018, fy):
            assert z not in ST[f"F{j}"] or all(ST[f"F{j}"][z][k] == ST[key][z][k] for k in LAB), (key, z)

# ── FY2018, a distorted year (the AAPL FY2002 test, the NKE FY2018 encoding): the Tax Act's charge exceeds the year's net income, and no
# filing prints an EPS that excludes only it (the non-GAAP $2.60 also removes share-based compensation and amortization) ─────────
TAX_M = 10400
assert ST["F2018"][2018]["ni"] == 110 and TAX_M > 110
TAX18 = ("GAAP results include a $10.4 billion charge related to the enactment of the Tax Cuts and Jobs Act comprised of $8.1 billion for the U.S. "
         "transition tax, $1.2 billion for foreign withholding tax and $1.1 billion for the re-measurement of net deferred tax assets.")
quote(R["Q418"][1], TAX18)
quote(K["F2018"][1], "In fiscal 2018, Cisco recorded a provisional tax expense of $10.4 billion related to the enactment of the Tax Cuts and Job Act")
for y in (2019, 2020):
    quote(K[f"F{y}"][1], "In fiscal 2018, Cisco recorded a provisional tax expense of $10.4 billion related to the enactment of the Tax Act")
EXCL = {2018: lambda doc: (f"GAAP $0.02 after the Tax Cuts and Jobs Act's $10.4 billion charge, against $110M of net income ({doc}); no filing prints "
                           "an EPS excluding only it")}

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
SEG = re.split(r"; (?=FY\d\d (?:has|stays)|so has FY16)", OV["normalization"])      # the FY2017 vintage's words on each year, as they stand
SEGY = {(16.5 if s.startswith("so has FY16") else int(re.match(r"FY(\d\d)", s).group(1))): s for s in SEG[1:]}
assert sorted(SEGY) == [10, 11, 13, 14, 15, 16, 16.5, 17]      # two-digit years; 16.5 is FY2016's 53 weeks
CHAR = {y: "These markets are characterized by rapid change, converging technologies, and a migration to networking and communications "
           "solutions that offer relative advantages." for y in (2018, 2019, 2020)}
CHAR[2021] = CHAR[2018].replace("These markets", "The markets in which we compete")
LEAD = {y: "Cisco designs and sells a broad range of technologies that have been powering the Internet since 1984." for y in (2018, 2019, 2020)}
LEAD[2021] = "Cisco designs and sells a broad range of technologies that power the Internet."
SLOW = {y: "To the extent that an economic slowdown or uncertainty and related reduction in capital spending adversely affect spending on "
           "Internet infrastructure, including spending or investment related to anticipated market transitions, we could experience material harm "
           "to our business, operating results, and financial condition." for y in (2018, 2019, 2020)}
SLOW[2021] = ("Weakness in orders from this industry, including as a result of any slowdown in capital expenditures by service providers (which may "
              "be more prevalent during a global economic downturn, or periods of economic, political or regulatory uncertainty), could have a "
              "material adverse effect on our business, operating results, and financial condition.")
WEEKS = {2018: "Fiscal 2018 and fiscal 2017 were each 52-week fiscal years, while fiscal 2016 was a 53-week fiscal year.",
         2019: "Fiscal 2019, fiscal 2018 and fiscal 2017 were each 52-week fiscal years.",
         2020: "Fiscal 2020, fiscal 2019 and fiscal 2018 were each 52-week fiscal years.",
         2021: "Fiscal 2021 was a 53-week fiscal year, and each of fiscal 2020 and fiscal 2019 were 52-week fiscal years."}
ENDS = {2014: "2014-07-26", 2015: "2015-07-25", 2016: "2016-07-30", 2017: "2017-07-29", 2018: "2018-07-28", 2019: "2019-07-27",
        2020: "2020-07-25", 2021: "2021-07-31"}
# FY2019-FY2021 at GAAP: the listed one-offs, each a small part of the year (tested in ONEOFF)
TAX19 = {2019: "we recorded an $872 million charge which was the reversal of the previously recorded benefit associated with the U.S. taxation of deemed "
               "foreign dividends recorded in fiscal 2018"}
TAX19[2020] = TAX19[2019]
TAX19[2021] = "During fiscal 2019, we recorded an $872 million charge related to the Tax Act."
ARISTA = "G&A expenses decreased due to a benefit from the $400 million litigation settlement with Arista Networks"
CH20 = "We incurred total restructuring and other charges of $481 million in fiscal 2020."
CH21 = "We incurred total restructuring and other charges of $886 million in fiscal 2021."
CLOUDT = ("The process of developing new technology, including {}more programmable, flexible and virtual networks, and technology related to other "
          "market transitions— such as security, digital transformation and IoT, and cloud— is complex and uncertain, and if we fail to accurately "
          "predict customers’ changing needs and emerging technological trends our business could be harmed.")
OWN = ("We believe that customers and partners view our approach to the cloud as differentiated and unique, recognizing that we offer a solution for all "
       "cloud environments, including private, hybrid{} and public clouds.")
CLOUD = {2018: (CLOUDT.format("intent-based networking, "), OWN.format(",")), 2019: (CLOUDT.format("intent-based networking, "), OWN.format(",")),
         2020: (CLOUDT.format("intent-based networking, "), OWN.format("")),
         2021: (CLOUDT.format(""), "We believe we are uniquely positioned to enable successful business outcomes for customers in hybrid and multicloud "
                "environments.")}
# the words each 10-K has on its video products for service providers: sold, or being sold (STREAMING's reading)
VIDEO = {2018: ("its video software for service providers was being sold", "We announced a definitive agreement to sell our Service Provider Video "
                "Software and Solutions business in the fourth quarter of fiscal 2018."),
         2019: ("its video software for service providers was sold", "In the second quarter of fiscal 2019, we completed the sale of the Service "
                "Provider Video Software Solutions (SPVSS) business."),
         2021: ("its video software for service providers was sold", "During the second quarter of fiscal 2019, we completed the divestiture of the "
                "Service Provider Video Software Solutions (SPVSS) business.")}
VIDEO[2020] = VIDEO[2019]
ABSENT = ["e-commerce", "streaming", "climate change", "fossil", "electric vehicle", "crypto"]
CLIMATE = {2021: "For example, new laws and regulations in response to climate change could result in increased energy efficiency for our products and "
                 "increased compliance and energy costs."}
LINE = ("networking equipment maker: infrastructure platforms (switching, routing, wireless and data center products), applications, security and other "
        "products, and services")
DIVY = {2018: "We declared and paid cash dividends of $1.24, $1.10 and $0.94 per common share, or $6.0 billion, $5.5 billion and $4.8 billion, on our "
              "outstanding common stock during fiscal 2018, 2017, and 2016, respectively.",
        2019: "We declared and paid cash dividends of $1.36, $1.24 and $1.10 per common share, or $6.0 billion, $6.0 billion and $5.5 billion, on our "
              "outstanding common stock during fiscal 2019, 2018, and 2017, respectively.",
        2020: "We declared and paid cash dividends of $1.42, $1.36 and $1.24 per common share, or $6.0 billion each year, on our outstanding common "
              "stock during fiscal 2020, 2019, and 2018, respectively.",
        2021: "We declared and paid cash dividends of $1.46, $1.42 and $1.36 per common share, or $6.2 billion during fiscal 2021 and $6.0 billion, on "
              "our outstanding common stock during each of fiscal 2020 and 2019."}


def vintage(fy):
    sid, p, acc = K[f"F{fy}"]
    years = list(range(fy - 9, fy + 1))                    # ten fiscal years
    ks = [f"F{z}" for z in range(fy, 2017, -1)]
    eps, esrc, rev, rsrc, shs, ssrc, rows_ = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = next((k for k in ks if y in SEL[k]), None)
        if k:
            d = SEL[k][y]
            eps[y], rev[y], shs[y], rows_[y] = d["eps_net"], round(d["rev_m"] / 1000, 6), d["shares_m"], d["rows"]
            esrc[y] = rsrc[y] = ssrc[y] = K[k][0]
            if str(y) in OV["eps_normalized"]:             # no 10-K of the range changes a figure of an earlier year (asserted)
                assert (OV["eps_normalized"][str(y)], OV["revenue_usd_b"][str(y)], OV["diluted_shares_m"][str(y)]) == (eps[y], rev[y], shs[y]), y
            for j in range(2018, fy):
                assert y not in SEL[f"F{j}"] or all(SEL[f"F{j}"][y][q] == d[q] for q in ("rev_m", "eps_net", "shares_m")), (fy, j, y)
        else:
            eps[y], esrc[y] = OV["eps_normalized"][str(y)], OV["eps_sources"][str(y)]
            rev[y], rsrc[y] = OV["revenue_usd_b"][str(y)], OV["revenue_sources"][str(y)]
            shs[y], ssrc[y] = OV["diluted_shares_m"][str(y)], OV["shares_sources"][str(y)]
            rows_[y] = OV["eps_rows"][str(y)]
    doc = {s: re.search(r"FY(\d{4}) 10-K", SOURCES[s]["title"]).group(0) for s in set(esrc.values())}
    kept = [y for y in years if y not in EXCL]
    q = [quote(p, LEAD[fy]), quote(p, CHAR[fy]), quote(p, SLOW[fy])]
    quote(p, "Cisco common stock is traded on the Nasdaq Global Select Market under the symbol CSCO.")
    quote(p, "is the 52 or 53 weeks ending on the last Saturday in July.")
    quote(p, WEEKS[fy])
    assert not re.search(r"(?i)cyclical", text(p)[0]), fy   # no Cisco 10-K read calls its own business cyclical (asserted)
    absent = [w for w in ABSENT if not (w == "climate change" and fy in CLIMATE)]
    for w in absent:
        assert w not in text(p)[0].lower(), (fy, w)
    why = (f"'{q[0]}' '{q[1]}' '{q[2]}' (FY{fy} 10-K); DURABLE: no Cisco 10-K of FY2007-FY{fy} calls its own business cyclical (the MU and "
           "INTC rule: the word does not appear); no theme in taxonomy_eras.json is live for a networking equipment maker on these dates "
           "(OFFSHORE is scoped to IT services), so the watch list is empty and the slowdown words stay here (the PEP obesity rule)")
    d, prev = ST[f"F{fy}"][fy], ST[f"F{fy}"][fy - 1]
    ocf, rf = row(p, r"Net cash provided by operating activities", r"(?i)^consolidated statements of cash flows", n=3)
    capex, rg = row(p, r"Acquisition of property and equipment", r"(?i)^consolidated statements of cash flows", n=3)
    lines, groups, i = text(p)[1], [], 0
    for name in ("Americas", "EMEA", "APJC"):              # the MD&A's table: amounts, then changes and percentages
        i = next(k for k in range(i, len(lines)) if lines[k].startswith(name + " |") and NUMCELL.match(cells_of(lines[k])[1]))
        c = cells_of(lines[i])
        CHECK.setdefault(p, []).append(lines[i])
        groups.append([name, round(num(c[1]) / 1000, 4), r1(pctu(num(c[2]), num(c[1])))])
    assert abs(sum(g[1] for g in groups) - d["rev"] / 1000) < 0.0021, (fy, groups)     # the segments add up to the revenue within rounding
    groups.sort(key=lambda g: -g[1])
    FY, dn = f"FY{fy % 100:02d}", f"FY{fy} 10-K"
    assert not re.search(r"declared a quarterly dividend", text(p)[0]), fy
    divd = dict(dividend_annual=None, dividend_note=f"no quarterly rate: '{quote(p, DIVY[fy])}' ({dn})", cash_return_text=f"'{DIVY[fy]}' ({dn})")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it: " +
            ", ".join(f"FY{y % 100:02d} {doc[esrc[y]]}" for y in kept) +
            "; the releases' non-GAAP EPS removes share-based compensation and the amortization of acquisition-related intangible assets, which "
            "recur (not used: the AVGO and PFE rule), and no EPS excluding only one-offs is published")
    norm += f"; FY18 is excluded (a distorted year): {EXCL[2018](doc[esrc[2018]] if fy > 2018 else dn)}"
    extra = {"CSC74"}                                      # the FY2017 10-K's words on FY13-FY17
    for y in sorted(SEGY):
        if 2000 + int(y) in years:
            norm += "; " + SEGY[y].replace("so has FY16", "so has FY16" if 2010 in years else "FY16 has 53 weeks")
            extra |= {{"FY2012 10-K": "CSC47", "FY2015 10-K": "CSC64", "FY2017 10-K": "CSC74"}[x] for x in re.findall(r"FY\d{4} 10-K", SEGY[y])}
    if fy == 2021:
        norm += f"; so has FY21: '{WEEKS[fy]}' ({dn})"
    ni19 = ST["F2019"][2019]
    if fy >= 2019:
        norm += (f"; FY19 stays as published: '{quote(p, TAX19[fy])}' ({dn}) and '{quote(K['F2019'][1], ARISTA)}' (FY2019 10-K), each under a tenth "
                 "of its net income")
        assert 872 < ni19["ni"] / 10 and 400 < ni19["ni"] / 10
        extra.add(K["F2019"][0])
    if fy >= 2020:
        norm += f"; FY20 stays as published: '{quote(K['F2020'][1], CH20)}' (FY2020 10-K), under a tenth of its pre-tax income"
        assert 481 < ST["F2020"][2020]["pti"] / 10
        extra.add(K["F2020"][0])
    if fy == 2021:
        norm += f"; FY21 stays as published: '{quote(p, CH21)}' ({dn}), under a tenth of its pre-tax income"
        assert 886 < d["pti"] / 10
    rows = d["rows"]
    srcs = set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()) | {sid} | extra
    tw = {"doc": dn, "absent": absent, "video": quote(p, VIDEO[fy][1]), "video_lead": VIDEO[fy][0]}
    if fy in CLIMATE:
        tw["climate"] = quote(p, CLIMATE[fy])
    return {
        "published": SOURCES[sid]["published"], "sources": sorted(srcs, key=sidn),
        "fy_label": FY, "kind": "DURABLE", "why": why,
        "eps_normalized": {str(y): eps[y] for y in kept}, "eps_sources": {str(y): esrc[y] for y in years},
        "eps_published": {str(y): SOURCES[esrc[y]]["published"] for y in years},
        "eps_excluded": {str(y): EXCL[y](doc[esrc[y]]) for y in years if y in EXCL}, "eps_first_excluded": {},
        "revenue_usd_b": {str(y): rev[y] for y in years}, "revenue_sources": {str(y): rsrc[y] for y in years},
        "diluted_shares_m": {str(y): shs[y] for y in years}, "shares_sources": {str(y): ssrc[y] for y in years},
        "shares_published": {str(y): SOURCES[ssrc[y]]["published"] for y in years},
        "eps_rows": {str(y): rows_[y] for y in years},
        "fiscal_year_ends": {str(y): ENDS[y] for y in range(fy - 4, fy + 1)}, "normalization": norm,
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": r2(d["oi"] / d["rev"] * 100),
        "prev_fy_op_margin_note": f"{FY} operating income {m0(d['oi'])} / revenue {m0(d['rev'])} ({dn})",
        "prev_fy_pretax_margin": r2(d["pti"] / d["rev"] * 100),
        "prev_fy_pretax_margin_note": f"{FY} income before provision for income taxes {m0(d['pti'])} / revenue {m0(d['rev'])} ({dn})",
        "prev_fy_gross_margin": r2(d["gm"] / d["rev"] * 100), "prev_fy_sales_growth": r1(r2(pctu(prev["rev"], d["rev"]))),
        "tax_rate": round(d["tax"] / d["pti"], 4),
        "tax_note": f"{FY} provision for income taxes {m0(d['tax'])} / income before it {m0(d['pti'])} ({dn})",
        "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": FY,
        "fcf_note": f"net cash provided by operating activities {m0(ocf[0])} less acquisition of property and equipment {m0(abs(capex[0]))}",
        **divd, "business_line": LINE, "groups": groups,
        "groups_basis": f"{FY} revenue by geography, the company's three segments ({dn})",
        "company": "Cisco Systems, Inc.", "exchange": "Nasdaq Global Select Market", "pe_window_start": None,
        "rows": [rows[k] for k in ("rev", "gm", "oi", "pti", "tax", "ni")] + [rf, rg],
        "cloud": {"doc": dn, "change": quote(p, CLOUD[fy][0]), "offering": quote(p, CLOUD[fy][1])},
        # the themes' reading: the terms no 10-K uses (asserted), its own words on video for service providers and, in FY2021, on climate change
        "theme_words": tw}


NEWV = [vintage(y) for y in range(2018, 2022)]
VFY = {y: v for y, v in zip(range(2018, 2022), NEWV)}

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
SLAB = dict(sales=LAB["rev"], gp=LAB["gm"], rd=LAB["rd"], sm=LAB["sm"], ga=LAB["ga"], op=LAB["oi"],
            pti=r"INCOME BEFORE PROVISION FOR (\(BENEFIT FROM\) )?INCOME TAXES", tax=r"Provision for (\(benefit from\) )?income taxes( \(\d\))?",
            ni=r"NET INCOME( \(LOSS\))?")
WORDS = dict(sales="revenue", gp="gross margin", rd="research and development", sm="sales and marketing", ga="general and administrative",
             op="operating income")


def qtr(key, quarter, fy, q, period_end, release, yago_key, prev_key, next_print, *notes):
    sid, p, acc = R[key]
    day, when = pub(acc)
    n = 2 if q == 1 else 4
    g = {k: row(p, r, STMT, n=n) for k, r in SLAB.items()}
    g["eps"] = row(p, r"Diluted", STMT, r"^(Net i|I)ncome( \(loss\))? per share", n=n)
    g["shares"] = row(p, r"Diluted", STMT, r"^Shares used in per-share calculation", n=n)
    inv, inv_row = row(p, r"Inventories", BAL, n=2)
    cash, c1 = row(p, r"Cash and cash equivalents", BAL, n=2)
    ivst, c2 = row(p, r"Investments", BAL, n=2)
    ltd, c3 = row(p, r"Long-term debt", BAL, n=2)
    cur, c4 = row(p, r"Short-term debt", BAL, n=2)
    if q == 4:                             # a Q4: the release's prior year-end column
        ip = (inv[1], sid, inv_row)
    else:
        v0, ln0 = row(R[yago_key][1], r"Inventories", BAL, n=2)
        ip = (v0[0], R[yago_key][0], ln0)
    prev, prow = row(R[prev_key][1], LAB["rev"], STMT)
    v = {k: x[0] for k, x in g.items()}
    assert v["sales"][0] > 0 and prev[0] == (PR[-1]["raw"]["sales_m"] if PR else OLD["prints"][-1]["raw"]["sales_m"]), key
    raw = dict(sales_m=v["sales"][0], sales_prior_m=v["sales"][1], gross_profit_m=v["gp"][0], gross_profit_prior_m=v["gp"][1],
               rd_m=v["rd"][0], rd_prior_m=v["rd"][1], sga_m=v["sm"][0] + v["ga"][0], sga_prior_m=v["sm"][1] + v["ga"][1],
               op_income_m=v["op"][0], op_income_prior_m=v["op"][1], inventory_m=inv[0], inventory_prior_m=ip[0], sales_prev_q_m=prev[0])
    # the year-ago column is the release's own; where a line differs from the year-ago quarter's release, the note says so
    moved = []
    for k, w in WORDS.items():
        own = row(R[yago_key][1], SLAB[k], STMT)[0][0]
        if own != v[k][1]:
            moved.append(f"{w} {m0(v[k][1])} ({m0(own)} in the {yago_key[:2]} FY{yago_key[2:]} release)")
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    sg = pctu(raw["sales_prior_m"], raw["sales_m"])
    m = re.search(r"((For the \w+ quarter of fiscal \d{4}, )?Cisco )?repurchased approximately \d+ million shares of common stock under (its|our) stock "
                  r"repurchase program at an average price of \$[\d.]+ per share for an aggregate purchase price of \$[\d.]+ (b|m)illion", text(p)[0])
    if m:                                  # the quarter's own sentence, from its verb where the release puts the dividend in front
        buy = f"'{quote(p, m.group(0))}'"
    else:                                  # Q4 FY20: the release's capital-allocation sentence names the dividend alone (its table: no repurchases)
        assert key == "Q420", key
        buy = "no repurchases in the quarter: '" + quote(p, "In the fourth quarter of fiscal 2020, we declared and paid a cash dividend of $0.36 per common share, or $1.5 billion.") + "'"
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw,
          "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=c2, ltd=c3, cur=c4),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]}, "sales_prev_q_row": {"source": R[prev_key][0], "row": prow},
          "extra_sources": sorted({ip[1], R[prev_key][0]} - {sid}, key=sidn),
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1(sg), "seq_pct": r1(pctu(prev[0], raw["sales_m"])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])), "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg),
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "diluted_shares_m": v["shares"][0],
          "cash_b": round((cash[0] + ivst[0]) / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3),
          "debt_note": f"debt ${(ltd[0] + cur[0]) / 1000:.3f}B",
          "sales_note": f"total revenue {m0(raw['sales_m'])} vs {m0(raw['sales_prior_m'])} a year earlier, {m0(prev[0])} the quarter before",
          "inventory_note": f"inventories {m0(inv[0])} ({period_end}) vs {m0(ip[0])} a year earlier (" +
                            ("the release's prior year-end column)" if q == 4 else "the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS {usd(v['eps'][0])} vs {usd(v['eps'][1])}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print,
          # the builder puts 'no dividend' or the dividend declared by AS_OF in front of the repurchases
          "cash_return_text": f"no dividend; {buy} ({quarter} release)"}
    ns = [f"{a}'{quote(p, s)}'{b}" if " | " not in s else (quote(p, s), a + b)[1] for a, s, b in notes]   # a table row: named in our words
    if moved:
        ns.append("year-ago lines as this release gives them: " + ", ".join(moved))
    if ns:
        pr["note"] = "; ".join(ns)
    if q == 4:                             # the full year extends the history from the release until the 10-K
        f, rel = f"FY{fy % 100:02d}", f"{quarter} release"
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f, "eps_normalized": None if fy in EXCL else v["eps"][2], "revenue_usd_b": round(v["sales"][2] / 1000, 6),
            "diluted_shares_m": v["shares"][2], "normalization_note": f"{f} is excluded: {EXCL[fy](rel)}" if fy in EXCL else f"{f} from the {rel} (GAAP)",
            "op_margin": r2(v["op"][2] / v["sales"][2] * 100),
            "op_margin_note": f"{f} operating income {m0(v['op'][2])} / revenue {m0(v['sales'][2])} ({rel})",
            "pretax_margin": r2(v["pti"][2] / v["sales"][2] * 100),
            "pretax_margin_note": f"{f} income before provision for income taxes {m0(v['pti'][2])} / revenue {m0(v['sales'][2])} ({rel})",
            "gross_margin": r2(v["gp"][2] / v["sales"][2] * 100), "sales_growth": r1(r2(pctu(v["sales"][3], v["sales"][2]))),
            "tax_rate": round(v["tax"][2] / v["pti"][2], 4),
            "tax_note": f"{f} provision for income taxes {m0(v['tax'][2])} / income before it {m0(v['pti'][2])}",
            "rows": [x[1] for x in g.values()]}
        if fy in EXCL:                     # the AAPL FY2002 test, on the release's own figures
            assert v["eps"][2] == 0.02 and v["ni"][2] == 110 and TAX_M > v["ni"][2]
            pr["fy_actual"]["excluded_note"] = EXCL[fy](rel)
        vk, y = VFY[fy], str(fy)           # the 10-K that follows agrees with the release (asserted)
        assert (SEL[f"F{fy}"][fy]["eps_net"], vk["diluted_shares_m"][y], vk["revenue_usd_b"][y], vk["prev_fy_op_margin"], vk["tax_rate"]) == (
            v["eps"][2], v["shares"][2], round(v["sales"][2] / 1000, 6), pr["fy_actual"]["op_margin"], pr["fy_actual"]["tax_rate"]), fy
    assert dt.date.fromisoformat(period_end).weekday() == 5, quarter
    end = dt.date.fromisoformat(period_end)
    assert f"{end:%B} {end.day}, {end.year}" in text(p)[0], (quarter, period_end)
    PR.append(pr)


ONE = " (no EPS excluding only it is published)"
ALL = " (no EPS excluding only them is published)"
qtr("Q218", "Q2 FY18", 2018, 2, "2018-01-27", "Feb 14", "Q217", "Q118", "Q3 FY18 print (May)",
    ("the charge stays in the quarter: ", "GAAP results include an $11.1 billion charge related to the enactment of the Tax Cuts and Jobs Act comprised of "
     "$9.0 billion for the U.S. transition tax, $1.2 billion for foreign withholding tax and $0.9 billion for the re-measurement of net deferred "
     "tax assets.", ONE),
    ("the diluted share count of a loss quarter is the basic one: ", "GAAP net loss per share for the three and six months ended January 27, 2018 is "
     "calculated using basic shares of 4,924 million and 4,942 million respectively, due to the net loss resulting from the tax charge", ""))
qtr("Q318", "Q3 FY18", 2018, 3, "2018-04-28", "May 16", "Q317", "Q218", "Q4 FY18 print (August)")
qtr("Q418", "Q4 FY18", 2018, 4, "2018-07-28", "Aug 15", "Q417", "Q318", "Q1 FY19 print (November)",
    ("the benefit stays in the quarter: ", "Q4 GAAP results include an $863 million benefit related to the Tax Cuts and Jobs Act.", ONE))
qtr("Q119", "Q1 FY19", 2019, 1, "2018-10-27", "Nov 14", "Q118", "Q418", "Q2 FY19 print (February)",
    ("a 'Legal and indemnification settlements' credit of $395M stays in operating expenses (the settlement with Arista Networks)",
     "Legal and indemnification settlements | (395) | —", ONE),
    ("", "Operating cash flow includes the receipt of $0.4 billion in relation to the litigation settlement with Arista Networks.", ""))


def spv(key, nth, fy, amt, rel):
    """The sold video software business in the year-ago quarter: the size the release before gave for it, quoted from that release."""
    s = (f"The corresponding revenue in the {nth} quarter of fiscal {fy} for the SPVSS business was ${amt} million." if key == "Q119" else
         f"Revenue for the divested SPVSS business for the {nth} quarter of fiscal {fy} was ${amt} million.")
    PR[-1]["note"] = "; ".join(x for x in [PR[-1].get("note"), "as published, with a business since sold in the year-ago quarter: "
                                           f"'{quote(R[key][1], s)}' ({rel} release)"] if x)


qtr("Q219", "Q2 FY19", 2019, 2, "2019-01-26", "Feb 13", "Q218", "Q119", "Q3 FY19 print (May)",
    ("the year-ago quarter holds the Tax Act's charge: ", "The provision for income taxes for the three and six months ended January 27, 2018 includes an "
     "$11.1 billion charge related to the enactment of the Tax Cuts and Jobs Act.", ""))
spv("Q119", "second", 2018, 230, "Q1 FY19")
qtr("Q319", "Q3 FY19", 2019, 3, "2019-04-27", "May 15", "Q318", "Q219", "Q4 FY19 print (August)")
spv("Q219", "third", 2018, 219, "Q2 FY19")
qtr("Q419", "Q4 FY19", 2019, 4, "2019-07-27", "Aug 14", "Q418", "Q319", "Q1 FY20 print (November)",
    ("the charge and the year-ago benefit stay in: ", "For the three months ended July 27, 2019 and July 28, 2018, the provision for (benefit from) income "
     "taxes include a $0.9 billion charge and $0.9 billion benefit, respectively, related to the Tax Cuts and Jobs Act.", ALL))
spv("Q319", "fourth", 2018, 206, "Q3 FY19")
qtr("Q120", "Q1 FY20", 2020, 1, "2019-10-26", "Nov 13", "Q119", "Q419", "Q2 FY20 print (February)",
    ("the year-ago quarter holds a 'Legal and indemnification settlements' credit of $395M in operating expenses",
     "Legal and indemnification settlements | — | (395)", ONE))
spv("Q419", "first", 2019, 168, "Q4 FY19")
qtr("Q220", "Q2 FY20", 2020, 2, "2020-01-25", "Feb 12", "Q219", "Q120", "Q3 FY20 print (May)")
qtr("Q320", "Q3 FY20", 2020, 3, "2020-04-25", "May 13", "Q319", "Q220", "Q4 FY20 print (August)")
qtr("Q420", "Q4 FY20", 2020, 4, "2020-07-25", "Aug 12", "Q419", "Q320", "Q1 FY21 print (November)",
    ("the year-ago quarter's charge: ", "The provision for income taxes included a $0.9 billion charge for the three months and fiscal year ended July 27, "
     "2019 related to the Tax Cuts and Jobs Act.", ""))
qtr("Q121", "Q1 FY21", 2021, 1, "2020-10-24", "Nov 12", "Q120", "Q420", "Q2 FY21 print (February)",
    ("'Significant asset impairments and restructurings' of $602M stay in", "Significant asset impairments and restructurings | 602 | 184", ALL))
qtr("Q221", "Q2 FY21", 2021, 2, "2021-01-23", "Feb 9", "Q220", "Q121", "Q3 FY21 print (May)")
qtr("Q321", "Q3 FY21", 2021, 3, "2021-05-01", "May 19", "Q320", "Q221", "Q4 FY21 print (August)",
    ("an extra week, as published: ", "The third quarter of fiscal 2021 had 14 weeks compared with 13 weeks in the third quarter of fiscal 2020.", ""))
qtr("Q421", "Q4 FY21", 2021, 4, "2021-07-31", "Aug 18", "Q420", "Q321", "Q1 FY22 print (November)")
qtr("Q122", "Q1 FY22", 2022, 1, "2021-10-30", "Nov 17", "Q121", "Q421", "Q2 FY22 print (February)")

# ── guides: each release's own range for the next quarter's revenue growth (method r2's next-quarter guide); the table's non-GAAP margins and
# EPS, and the quarter's GAAP EPS, display only. From the Q4 FY21 release a second table guides the fiscal year: GAAP EPS (the current-FY
# EPS, its midpoint) and revenue growth (the segment bridge's year, r2's table) ───────────────────────────────────────────────
NORMED = "(normalized to exclude the divested SPVSS business)"
BASIS = {  # what a range compares or includes, in the release's own words
    "Q218": ["The impact of the BroadSoft acquisition is factored into our guidance."],
    "Q418": ["The guidance includes our SPVSS business that we recently agreed to sell and excludes the Duo Security acquisition since both transactions "
             "have not closed.", "The revenue guidance in the preceding table includes the impact of ASC 606 which we estimate to be a benefit of about 1% "
             "year over year."],
    "Q119": ["In order to provide a clear view of Cisco’s continuing expected performance, the revenue outlook for the second quarter of fiscal 2019 is "
             "normalized to exclude the SPVSS business for the second quarter of fiscal 2018."],
    "Q219": [NORMED], "Q319": [NORMED], "Q419": [NORMED],
    "Q221": ["Cisco’s third quarter of fiscal 2021 will have 14 weeks compared to 13 weeks for the third quarter of fiscal 2020 which is reflected in "
             "the guidance."]}
NUM = r"(\()?(\d+(?:\.\d+)?)\)?%"


def rng_of(rng):
    """'3% - 5% growth Y/Y', '(1.5)% - (3.5)% decline Y/Y', '0% - (2)% decline Y/Y' -> [low, high]."""
    v = sorted((-1 if a else 1) * float(b) + 0.0 for a, b in re.findall(NUM, rng))
    assert len(v) == 2 and ((max(v) <= 0 and "decline" in rng) or (min(v) >= 0 and "growth" in rng)), rng
    return v


def table(p, start):
    lines = text(p)[1]
    i = next(k for k in range(start, start + 6) if re.match(r"Revenue\b[^|]*\|", lines[k]))
    tab = []
    while " | " in lines[i]:
        tab.append(cells_of(lines[i]))
        quote(p, lines[i])
        i += 1
    return tab


G, FG = [], []
for x in PR:
    key = x["quarter"].replace(" FY", "")
    sid, p, acc = R[key]
    t, lines = text(p)
    starts = [k for k, ln in enumerate(lines) if re.search(r"expects to achieve the following results for", ln)]
    assert len(starts) == (2 if x["published"] >= "2021-08-01" else 1), key
    tab = table(p, starts[0])
    label, rng = tab[0][0], tab[0][1]
    nq, ny = x["q"] % 4 + 1, x["fy"] + (x["q"] == 4)
    nth = ("first", "second", "third", "fourth")[nq - 1]
    assert re.search(rf"expects to achieve the following results for the {nth} quarter of fiscal {ny}\b", lines[starts[0]]), key
    gaap = quote(p, re.search(rf"Cisco estimates that GAAP EPS will be \$[\d.]+ to \$[\d.]+ (in|for) the {nth} quarter of fiscal {ny}", t).group(0))
    assert [c[0] for c in tab[1:] if "tax" not in c[0]] == ["Non-GAAP gross margin rate", "Non-GAAP operating margin rate", "Non-GAAP EPS"], tab
    g = {"fy": ny, "published": x["published"], "source": sid, "doc": f"{x['quarter']} release", "quarter": f"Q{nq} FY{ny % 100:02d}",
         "words": f"{label}: {rng}", "yoy_pct": rng_of(rng), "row": " | ".join(tab[0]),
         "display": "; ".join(f"{c[0]} {c[1]}" for c in tab[1:] if "tax" not in c[0]) + f"; '{gaap}'"}
    if key in BASIS:
        g["basis"] = " ".join(quote(p, s) for s in BASIS[key])
    G.append(g)
    if len(starts) == 2:                   # the fiscal year's table
        assert re.search(rf"results for fiscal {x['fy'] + (x['q'] == 4)}\b", lines[starts[1]]), key
        yt = table(p, starts[1])
        fy = x["fy"] + (x["q"] == 4)
        assert [c[0] for c in yt] == ["Revenue", "Non-GAAP EPS"], yt
        m = re.search(rf"Cisco estimates that GAAP EPS will be \$([\d.]+) to \$([\d.]+) for fiscal {fy}\.", t)
        lo, hi = float(m.group(1)), float(m.group(2))
        FG.append({"fy": fy, "published": x["published"], "source": sid, "doc": f"{x['quarter']} release", "eps_range": [lo, hi],
                   "eps_center": round((lo + hi) / 2, 4), "eps_quote": quote(p, m.group(0)), "revenue_row": " | ".join(yt[0]),
                   "revenue_yoy_pct": rng_of(yt[0][1]), "display": f"{yt[1][0]} {yt[1][1]}"})
assert [g["fy"] for g in FG] == [2022, 2022]

# ── dividends: the quarterly rate, from the first filing that states it (the INTC rule) ──
DV = []
for key, rate, w in [
        ("Q218", 0.33, "Cisco has declared a quarterly dividend of $0.33 per common share, a 4-cent increase or up 14% over the previous quarter’s "
         "dividend, to be paid on April 25, 2018"),
        ("Q219", 0.35, "Cisco has declared a quarterly dividend of $0.35 per common share, a 2-cent increase or up 6% over the previous quarter’s "
         "dividend, to be paid on April 24, 2019"),
        ("Q220", 0.36, "Cisco has declared a quarterly dividend of $0.36 per common share, a $0.01 increase or up 3% over the previous quarter’s "
         "dividend, to be paid on April 22, 2020"),
        ("Q221", 0.37, "Cisco declared a quarterly dividend of $0.37 per common share, a $0.01 increase or up 3% over the previous quarter’s dividend, "
         "to be paid on April 28, 2021")]:
    sid, p, acc = R[key]
    doc = f"Q2 FY{key[2:]} release"
    DV.append({"published": pub(acc)[0], "source": sid, "quarterly": rate, "doc": doc,
               "note": f"4 x the ${rate:.2f} quarterly dividend: '{quote(p, w)}' ({doc})"})
for x in PR:                               # no other release of the range states a quarterly rate it declares (asserted)
    key = x["quarter"].replace(" FY", "")
    assert ("declared a quarterly dividend" in text(R[key][1])[0]) == (key in ("Q218", "Q219", "Q220", "Q221")), key

facts["_doc"] = ("Dated fact sheet for the CSCO retrospectives (retro/README.md, 'CSCO'), generated by retro/generators/csco/gen_csco.py "
                 "(2008-2009), gen_csco_1013.py (2010-2013), gen_csco_1417.py (2014-2017) and gen_csco_1821.py (2018-2021) from Cisco's own filings. "
                 "Every value carries a source id and its publication date; the builder reads nothing published after AS_OF.")
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0])))
facts["history_vintages"] += NEWV
facts["prints"] += PR
facts["guides"] += G
assert not OLD.get("fy_guides")
facts["fy_guides"] = FG
facts["dividends"] += DV
for k, x in OLD.items():                   # every earlier fact unchanged
    if k == "sources":
        assert all(facts[k][s] == x[s] for s in x)
    elif isinstance(x, list):
        assert facts[k][:len(x)] == x, k
    elif k not in ("_doc", "fy_guides"):
        assert facts[k] == x, k
for k in ("history_vintages", "prints", "guides", "fy_guides", "dividends"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "CSCO.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_csco_1821.json")
with open(chk, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, "
      f"{len(facts['guides'])} guides, {len(DV)} dividends")
for v in NEWV:
    print(v["published"], v["eps_normalized"], v["sources"], v["groups"], v["dividend_annual"], v["fcf_b"], v["tax_rate"], v["prev_fy_op_margin"])
for p in PR:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp",
          "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "cash_b", "debt_note")))
for x in G + FG + DV:
    print(x["published"], x["source"], x.get("quarter", x.get("quarterly")), x.get("yoy_pct", x.get("eps_center")), x["doc"])
