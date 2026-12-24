#!/usr/bin/env python3
"""Extend retro/facts/CSCO.json to 2010-2013 from Cisco Systems, Inc.'s own filings (edgar.py's converted documents).

Reads the 2008-2009 sheet (--facts-in, as gen_csco.py writes it), keeps every earlier fact unchanged (asserted at the end) and appends
this range's sources (CSC29 on), history vintages (the FY2010-FY2013 10-Ks and the 8-K of 2011-03-09 that recasts the FY2010 10-K's
segments), prints (Q2 FY10 to Q1 FY14), 10-Q words and dividends. Every raw figure is read from its own filing's labelled row (the row text
is kept in the fact and written to the verbatim checklist); every rate, margin and change is computed, never typed; every quotation is
asserted word for word in its own filing. Only filings accepted on or before 2013-12-31 are read. The downloads, beside gen_csco.py's:

    python3 retro/tools/edgar.py index 858877 <dir>
    python3 retro/tools/edgar.py fetch 858877 <dir> --from 2006-07-01 --to 2014-01-10 --forms 8-K 8-K/A 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 858877 <dir> --from 2010-02-01 --to 2013-12-31 --forms 10-K 10-K/A

    python3 -I retro/generators/csco/gen_csco.py --filings <dir> --out <dir>/csco_0809.json
    python3 -I retro/generators/csco/gen_csco_1013.py --filings <dir> --facts-in <dir>/csco_0809.json [--out retro/facts/CSCO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_csco_1013.json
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
CUT = "2013-12-31"
CIK = 858877
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert len(OLD["sources"]) == 28 and len(OLD["history_vintages"]) == 3 and len(OLD["prints"]) == 10 and len(OLD["guides"]) == 3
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

# ── sources ─────────────────────────────────────────────────────────────────────────────────
R = {"Q209": ("CSC22", "0001193125-09-018793"), "Q309": ("CSC24", "0001193125-09-101570"), "Q409": ("CSC27", "0001193125-09-165404"),
     "Q110": ("CSC28", "0001193125-09-223763")}                      # the 2008-2009 sheet's releases the year-ago columns are read against
R = {k: (sid, path(acc, "EX-99.1__*.rows.txt"), acc) for k, (sid, acc) in R.items()}
K = {}
N = 28


def nxt():
    global N
    N += 1
    return f"CSC{N}"


for kind, key, acc, title, sup in [
        ("R", "Q210", "0001193125-10-020775", "Cisco Q2 fiscal 2010 results (8-K exhibit 99.1)", "the Q2 FY10 print"),
        ("R", "Q310", "0001193125-10-117509", "Cisco Q3 fiscal 2010 results (8-K exhibit 99.1)", "the Q3 FY10 print"),
        ("R", "Q410", "0001193125-10-186042", "Cisco Q4 fiscal 2010 results (8-K exhibit 99.1)", "the Q4 FY10 print and FY2010"),
        ("K", "F2010", "0001193125-10-213400", "Cisco FY2010 10-K (with exhibit 13.1, the annual report)",
         "history vintage FY2010 (selected data: FY2006-FY2010); the 'why'"),
        ("R", "Q111", "0001193125-10-256001", "Cisco Q1 fiscal 2011 results (8-K exhibit 99.1)", "the Q1 FY11 print"),
        ("W", "W1110", "0001193125-10-266844", "Cisco 10-Q for the quarter ended October 30, 2010", None),
        ("R", "Q211", "0001193125-11-028987", "Cisco Q2 fiscal 2011 results (8-K exhibit 99.1)", "the Q2 FY11 print"),
        ("W", "W0211", "0001193125-11-042813", "Cisco 10-Q for the quarter ended January 29, 2011", None),
        ("K", "F2010R", "0001193125-11-060123", "Cisco 8-K of 2011-03-09 (exhibit 99.1: the FY2010 10-K's Items 7 and 8 on four segments)",
         "the FY2010 net sales by theater on the segments of fiscal 2011; the consolidated statements unchanged"),
        ("D", "D0311", "0001193125-11-071279", "Cisco 8-K of 2011-03-18 (the first cash dividend)", "the quarterly dividend of $0.06"),
        ("R", "Q311", "0001193125-11-135913", "Cisco Q3 fiscal 2011 results (8-K exhibit 99.1)", "the Q3 FY11 print"),
        ("W", "W0511", "0001193125-11-149590", "Cisco 10-Q for the quarter ended April 30, 2011", None),
        ("R", "Q411", "0001193125-11-218133", "Cisco Q4 fiscal 2011 results (8-K exhibit 99.1)", "the Q4 FY11 print and FY2011"),
        ("K", "F2011", "0001193125-11-247394", "Cisco FY2011 10-K", "history vintage FY2011 (selected data: FY2007-FY2011); the 'why'"),
        ("R", "Q112", "0001193125-11-304587", "Cisco Q1 fiscal 2012 results (8-K exhibit 99.1)", "the Q1 FY12 print"),
        ("R", "Q212", "0001193125-12-046545", "Cisco Q2 fiscal 2012 results (8-K exhibit 99.1)",
         "the Q2 FY12 print; the quarterly dividend of $0.08"),
        ("R", "Q312", "0001193125-12-222045", "Cisco Q3 fiscal 2012 results (8-K exhibit 99.1)", "the Q3 FY12 print"),
        ("R", "Q412", "0001193125-12-357479", "Cisco Q4 fiscal 2012 results (8-K exhibit 99.1)", "the Q4 FY12 print and FY2012"),
        ("K", "F2012", "0001193125-12-388590", "Cisco FY2012 10-K",
         "history vintage FY2012 (selected data: FY2008-FY2012); the 'why'; the quarterly dividend of $0.14; the cloud words"),
        ("R", "Q113", "0001193125-12-467422", "Cisco Q1 fiscal 2013 results (8-K exhibit 99.1)", "the Q1 FY13 print"),
        ("R", "Q213", "0001193125-13-055377", "Cisco Q2 fiscal 2013 results (8-K exhibit 99.1)", "the Q2 FY13 print"),
        ("R", "Q313", "0001193125-13-222377", "Cisco Q3 fiscal 2013 results (8-K exhibit 99.1)",
         "the Q3 FY13 print; the quarterly dividend of $0.17"),
        ("R", "Q413", "0001193125-13-334648", "Cisco Q4 fiscal 2013 results (8-K exhibit 99.1)", "the Q4 FY13 print and FY2013"),
        ("K", "F2013", "0000858877-13-000049", "Cisco FY2013 10-K",
         "history vintage FY2013 (selected data: FY2009-FY2013); the 'why'; the quarterly dividend of $0.17; the cloud words"),
        ("R", "Q114", "0001193125-13-440194", "Cisco Q1 fiscal 2014 results (8-K exhibit 99.1)", "the Q1 FY14 print"),
        ("W", "W1113", "0000858877-13-000057", "Cisco 10-Q for the quarter ended October 26, 2013", None)]:
    sid = src(nxt(), acc, title, sup or "the MD&A's words on the revenue of the quarter to come")
    if kind == "R":
        R[key] = (sid, path(acc, "EX-99.1__*.rows.txt"), acc)
    elif kind == "K":
        ex = {"F2010": "EX-13.1__*.rows.txt", "F2010R": "EX-99.1__*.rows.txt"}.get(key)
        body = path(acc, "10-K__*.rows.txt") if key != "F2010R" else None
        K[key] = (sid, path(acc, ex) if ex else body, body, acc)
    elif kind == "W":
        K[key] = (sid, path(acc, "10-Q__*.rows.txt"), None, acc)
    else:
        K[key] = (sid, path(acc, "8-K__*.rows.txt"), None, acc)
K["F2010R"] = (*K["F2010R"][:2], K["F2010"][2], K["F2010R"][3])       # the business and risk words stay the FY2010 10-K's

# ── the selected data and the statements of operations of each annual report ─────────────────────────────────────────────────────
STMT = r"(?i)^consolidated statements of operations"
BAL = r"(?i)^(condensed )?consolidated balance sheets"
OLDV = {v["fy_label"]: v for v in OLD["history_vintages"]}
SEL, ST = {}, {}
for key, fy in [(f"F{y}", y) for y in range(2010, 2014)]:
    p = K[key][1]
    an = r"^(Net sales|Revenue) \|"
    rev, a = row(p, r"Net sales|Revenue", an, n=5)
    eps, b = row(p, r"Net income per share—diluted", an, n=5)
    sh, c = row(p, r"Shares used in per-share calculation—diluted", an, n=5)
    SEL[key] = {fy - i: dict(rev_m=rev[i], eps_net=eps[i], shares_m=sh[i], rows=[a, b, c]) for i in range(5)}
LAB = dict(rev=r"Total net sales|Total revenue", gm=r"GROSS MARGIN", rd=r"Research and development", sm=r"Sales and marketing",
           ga=r"General and administrative", oi=r"OPERATING INCOME", pti=r"INCOME BEFORE PROVISION FOR INCOME TAXES",
           tax=r"Provision for income taxes", ni=r"NET INCOME")
for key in ("F2010", "F2010R", "F2011", "F2012", "F2013"):
    y = int(key[1:5])
    v = {k: row(K[key][1], r, STMT, n=3) for k, r in LAB.items()}
    ST[key] = {y - i: {k: x[0][i] for k, x in v.items()} | {"rows": {k: x[1] for k, x in v.items()}} for i in range(3)}
    if key in SEL:                       # the statements' net sales equal the selected data's
        assert all(ST[key][z]["rev"] == SEL[key][z]["rev_m"] for z in ST[key]), key
# the 8-K of 2011-03-09 moves no consolidated figure of the FY2010 10-K (asserted), only the segment lines
assert all(ST["F2010R"][y][k] == ST["F2010"][y][k] for y in ST["F2010"] for k in LAB)
quote(path(K["F2010R"][3], "8-K__*.rows.txt"), "There is no change to Cisco’s previously reported consolidated operating results, financial "
      "condition or cash flows contained in the Form 10-K.")

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
SBC = "There was no employee share-based compensation expense under Statement of Financial Accounting Standards No. 123, “Accounting for " \
      "Stock-Based Compensation” (“SFAS 123”), prior to fiscal 2006"
FOOT04 = re.search(r"\$0\.62 after it: '(.*?)'\)", OLDV["FY09"]["normalization"]).group(1)
assert SBC in OLDV["FY09"]["normalization"]                      # both quotations as the 2008-2009 sheet holds them, from its own sources
LEAD1 = ("We design, manufacture, and sell Internet Protocol (IP)-based networking and other products related to the communications and "
         "information technology (IT) industry and provide services associated with these products and their use.")
LEAD = {"F2010": LEAD1, "F2010R": LEAD1, "F2011": LEAD1,
        "F2012": LEAD1.replace("(IP)-based", "(“IP”) based").replace("(IT)", "(“IT”)"), "F2013": LEAD1.replace("(IP)-based", "(IP) based")}
CHAR = ("These markets are characterized by rapid change, converging technologies, and a migration to networking and communications "
        "solutions that offer relative advantages.")
SLOW = {"F2010": "To the extent that an economic slowdown or economic uncertainty and related reduction in capital spending adversely affect "
                 "spending on Internet infrastructure, as we have recently seen, we could experience material harm to our business, operating "
                 "results, and financial condition.",
        "F2011": "To the extent that an economic slowdown or economic uncertainty and related reduction in capital spending adversely affect "
                 "spending on Internet infrastructure we could experience material harm to our business, operating results, and financial "
                 "condition.",
        "F2013": "To the extent that an economic slowdown or uncertainty and related reduction in capital spending adversely affect spending "
                 "on Internet infrastructure we could experience material harm to our business, operating results, and financial condition."}
SLOW["F2010R"], SLOW["F2012"] = SLOW["F2010"], SLOW["F2011"]
WEEKS = {"F2010": "Fiscal 2010 was a 53-week fiscal year, while fiscal 2009 and 2008 were 52-week fiscal years.",
         "F2011": "Fiscal 2011 and fiscal 2009 were each 52-week fiscal years, while fiscal 2010 was a 53-week fiscal year.",
         "F2012": "Fiscal 2012 and fiscal 2011 are each 52-week fiscal years, while fiscal 2010 is a 53-week fiscal year.",
         "F2013": "Fiscal 2013, fiscal 2012, and fiscal 2011 are each 52-week fiscal years."}
WEEKS["F2010R"] = WEEKS["F2010"]
ENDS = {2006: "2006-07-29", 2007: "2007-07-28", 2008: "2008-07-26", 2009: "2009-07-25", 2010: "2010-07-31", 2011: "2011-07-30",
        2012: "2012-07-28", 2013: "2013-07-27"}
NODIV = ("The Company has never paid cash dividends on its common stock. The Company intends to begin paying a cash dividend on its common "
         "stock during fiscal 2011.")
CH11 = "Net income for the year ended July 30, 2011 included restructuring and other charges of $694 million, net of tax."
TAX13 = "As a result of the settlement, Cisco recorded a net tax benefit of $794 million."
DISRUPT = ("We believe that disruption in the enterprise data center market is accelerating, due to changing technology trends such as the "
           "increasing adoption of virtualization, the rise in scalable processing, and the advent of cloud computing and cloud-based IT "
           "resource deployments and business models.")
OWN13 = ("We are also seeking to capitalize on this market transition through the development of other cloud-based product and service "
         "offerings through which we intend to enable customers to develop and deploy their own cloud-based IT solutions, including "
         "software-as-a-service (SaaS) and other-as-a-service (XaaS) solutions.")
CLOUD = {"F2012": (DISRUPT, OWN13.replace("(SaaS)", "(“SaaS”)").replace("(XaaS)", "(“XaaS”)")), "F2013": (DISRUPT, OWN13)}
LINE = {"F2010": "networking equipment maker: routers, switches, advanced technologies, and services",
        "F2010R": "networking equipment maker: routers, switches, new products (collaboration, data center, security, wireless, video "
                  "connected home), and services",
        "F2012": "networking equipment maker: switches, routers, collaboration, service provider video, wireless, security and data center "
                 "products, and services"}
LINE["F2011"], LINE["F2013"] = LINE["F2010R"], LINE["F2012"]
SEG = {"F2010": (("United States and Canada", "European Markets", "Emerging Markets", "Asia Pacific", "Japan"),
                 "FY10 net sales by theater, the company's five segments (FY2010 10-K)"),
       "F2010R": (("United States and Canada", "European Markets", "Emerging Markets", "Asia Pacific Markets"),
                  "FY10 net sales by theater on the company's four segments since fiscal 2011 (8-K of 2011-03-09)"),
       "F2011": (("United States and Canada", "European Markets", "Emerging Markets", "Asia Pacific Markets"),
                 "FY11 net sales by theater, the company's four segments (FY2011 10-K)"),
       "F2012": (("Americas", "EMEA", "APJC"), "FY12 net sales by geography, the company's three segments (FY2012 10-K)"),
       "F2013": (("Americas", "EMEA", "APJC"), "FY13 revenue by geography, the company's three segments (FY2013 10-K)")}
YEAR11 = "During fiscal 2011, cash dividends of $0.12 per share, or $658 million, were declared on our outstanding common stock"
QDIV = {"F2012": (
    0.14, "On August 14, 2012, the Company’s Board of Directors declared a quarterly dividend of $0.14 per common share to be paid on October "
    "24, 2012"), "F2013": (0.17, "On September 3, 2013, the Company’s Board of Directors declared a quarterly dividend of $0.17 per common "
                           "share to be paid on October 23, 2013")}


def carried(y, field, srcfield):
    """A year older than the new 10-Ks' five-year tables: the figure and source of the FY2009 vintage (the latest filing that reports it)."""
    v = OLDV["FY09"]
    return v[field][str(y)], v[srcfield][str(y)]


def vintage(key):
    fy = int(key[1:5])
    sid, p, body, acc = K[key]
    first = max(2002, fy - 9)                              # ten fiscal years, from FY2002 (after the FY2001 loss) at the earliest
    years = list(range(first, fy + 1))
    ks = [f"F{z}" for z in range(fy, 2009, -1)]
    eps, esrc, rev, rsrc, shs, ssrc, rows_ = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = next((k for k in ks if y in SEL[k]), None)
        if k:
            d = SEL[k][y]
            eps[y], rev[y], shs[y], rows_[y] = d["eps_net"], round(d["rev_m"] / 1000, 6), d["shares_m"], d["rows"]
            esrc[y] = rsrc[y] = ssrc[y] = K[k][0]
            if str(y) in OLDV["FY09"]["eps_normalized"]:   # no 10-K of the range changes a figure of an earlier year (asserted)
                o = OLDV["FY09"]
                assert (o["eps_normalized"][str(y)], o["revenue_usd_b"][str(y)], o["diluted_shares_m"][str(y)]) == (eps[y], rev[y], shs[y]), y
        else:
            eps[y], esrc[y] = carried(y, "eps_normalized", "eps_sources")
            rev[y], rsrc[y] = carried(y, "revenue_usd_b", "revenue_sources")
            shs[y], ssrc[y] = carried(y, "diluted_shares_m", "shares_sources")
            rows_[y] = OLDV["FY09"]["eps_rows"][str(y)]
    doc = {s: re.search(r"FY(\d{4}) 10-K", SOURCES[s]["title"]).group(0) for s in set(esrc.values())}
    q = [quote(body, LEAD[key]), quote(body, CHAR), quote(body, SLOW[key])]
    quote(p, "Cisco common stock is traded on the NASDAQ Global Select Market under the symbol CSCO.")
    quote(p, "is the 52 or 53 weeks ending on the last Saturday in July.")
    quote(p, WEEKS[key])
    for d in (p, body):                                    # no Cisco 10-K read calls its own business cyclical (asserted)
        assert not re.search(r"(?i)cyclical", text(d)[0]), (key, d)
    why = (f"'{q[0]}' '{q[1]}' '{q[2]}' (FY{fy} 10-K); DURABLE: no Cisco 10-K of FY2007-FY{fy} calls its own business cyclical (the MU and "
           "INTC rule: the word does not appear); no theme in taxonomy_eras.json is live for a networking equipment maker on these dates "
           "(OFFSHORE is scoped to IT services), so the watch list is empty and the slowdown words stay here (the PEP obesity rule)")
    d, prev = ST[key][fy], ST[key][fy - 1]
    ocf, rf = row(p, r"Net cash provided by operating activities", r"(?i)^consolidated statements of cash flows", n=3)
    capex, rg = row(p, r"Acquisition of property and equipment", r"(?i)^consolidated statements of cash flows", n=3)
    names, basis = SEG[key]
    lines, groups, i = text(p)[1], [], 0
    for name in names:                                     # the MD&A's table: amounts, then changes and percentages
        i = next(k for k in range(i, len(lines)) if lines[k].startswith(name + " |") and NUMCELL.match(cells_of(lines[k])[1]))
        c = cells_of(lines[i])
        CHECK.setdefault(p, []).append(lines[i])
        groups.append([name, round(num(c[1]) / 1000, 4), r1(pctu(num(c[2]), num(c[1])))])
    assert round(sum(g[1] for g in groups), 4) == round(d["rev"] / 1000, 4), (key, groups)
    groups.sort(key=lambda g: -g[1])
    FY, dn = f"FY{fy % 100:02d}", f"FY{fy} 10-K"
    if fy == 2010:
        quote(p, NODIV)
        divd = dict(dividend_annual=0.0, dividend_note=f"none: '{NODIV}' ({dn}; no rate)", cash_return_text=f"no dividend ('{NODIV}', {dn})")
    elif fy == 2011:                                       # the year's total, no quarterly rate: the 8-K's declared rate stands
        divd = dict(dividend_annual=None, dividend_note=f"no quarterly rate: '{quote(p, YEAR11)}' ({dn})",
                    cash_return_text=f"'{YEAR11}' ({dn})")
    else:
        rate, w = QDIV[key]
        note = f"4 x the ${rate:.2f} quarterly dividend: '{quote(p, w)}' ({dn})"
        divd = dict(dividend_annual=round(rate * 4, 2), dividend_note=note, cash_return_text=f"a ${rate:.2f} quarterly dividend ({dn})")
    norm = ("GAAP diluted EPS before the cumulative effect of an accounting change, each year from the latest filing that reports it: " +
            ", ".join(f"FY{y % 100:02d} {doc[esrc[y]]}" for y in years) +
            f" (FY04 $0.70 before the cumulative effect, $0.62 after it: '{FOOT04}'); the releases' non-GAAP EPS removes share-based "
            "compensation and the amortization of purchased intangible assets, which recur (not used: the AVGO and PFE rule), and no figure "
            f"excluding only one-offs is published; a seam as published: '{SBC}' (FY2008 10-K), so FY{first % 100:02d}-FY05 carry none")
    if fy <= 2012:
        norm += f"; FY10 has 53 weeks: '{WEEKS[key]}'"
    if fy >= 2011:
        norm += f"; FY11 stays as published: '{quote(p, CH11)}', about a tenth of its net income"
    if fy == 2013:
        norm += f"; FY13 stays as published: '{quote(p, TAX13)}' (the Internal Revenue Service settlement), under a tenth of its net income"
    rows = d["rows"]
    srcs = set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()) | {sid} | ({"CSC4", "CSC8"} if fy == 2010 else set())
    out = {
        "published": SOURCES[sid]["published"], "sources": sorted(srcs, key=sidn),
        "fy_label": FY, "kind": "DURABLE", "why": why,
        "eps_normalized": {str(y): eps[y] for y in years}, "eps_sources": {str(y): esrc[y] for y in years},
        "eps_published": {str(y): SOURCES[esrc[y]]["published"] for y in years}, "eps_excluded": {},
        # FY2001, the loss that starts the history at FY2002, is out of the ten years from the FY2011 10-K on
        "eps_first_excluded": copy.deepcopy(OLDV["FY09"]["eps_first_excluded"]) if fy == 2010 else {},
        "revenue_usd_b": {str(y): rev[y] for y in years}, "revenue_sources": {str(y): rsrc[y] for y in years},
        "diluted_shares_m": {str(y): shs[y] for y in years}, "shares_sources": {str(y): ssrc[y] for y in years},
        "shares_published": {str(y): SOURCES[ssrc[y]]["published"] for y in years},
        "eps_rows": {str(y): rows_[y] for y in years},
        "fiscal_year_ends": {str(y): ENDS[y] for y in range(fy - 4, fy + 1)}, "normalization": norm,
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": r2(d["oi"] / d["rev"] * 100),
        "prev_fy_op_margin_note": f"{FY} operating income {m0(d['oi'])} / net sales {m0(d['rev'])} ({dn})",
        "prev_fy_pretax_margin": r2(d["pti"] / d["rev"] * 100),
        "prev_fy_pretax_margin_note": f"{FY} income before provision for income taxes {m0(d['pti'])} / net sales {m0(d['rev'])} ({dn})",
        "prev_fy_gross_margin": r2(d["gm"] / d["rev"] * 100), "prev_fy_sales_growth": r1(r2(pctu(prev["rev"], d["rev"]))),
        "tax_rate": round(d["tax"] / d["pti"], 4),
        "tax_note": f"{FY} provision for income taxes {m0(d['tax'])} / income before it {m0(d['pti'])} ({dn})",
        "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": FY,
        "fcf_note": f"net cash provided by operating activities {m0(ocf[0])} less acquisition of property and equipment {m0(abs(capex[0]))}",
        **divd, "business_line": LINE[key], "groups": groups, "groups_basis": basis,
        "company": "Cisco Systems, Inc.", "exchange": "NASDAQ Global Select Market",
        "pe_window_start": "2001-07-29" if fy == 2010 else None,
        "rows": [rows[k] for k in ("rev", "gm", "oi", "pti", "tax", "ni")] + [rf, rg]}
    if key in CLOUD:
        out["cloud"] = {"doc": dn, "change": quote(body, CLOUD[key][0]), "offering": quote(body, CLOUD[key][1])}
    return out


NEWV = [vintage(k) for k in ("F2010", "F2010R", "F2011", "F2012", "F2013")]
VFY = {2010: NEWV[0], 2011: NEWV[2], 2012: NEWV[3], 2013: NEWV[4]}

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
SLAB = dict(sales=LAB["rev"], gp=LAB["gm"], rd=LAB["rd"], sm=LAB["sm"], ga=LAB["ga"], op=LAB["oi"],
            pti=r"INCOME BEFORE PROVISION FOR (\(BENEFIT FROM\) )?INCOME TAXES", tax=r"Provision for (\(benefit from\) )?income taxes",
            ni=LAB["ni"])
WORDS = dict(sales="net sales", gp="gross margin", rd="research and development", sm="sales and marketing", ga="general and administrative",
             op="operating income")


def qtr(key, quarter, fy, q, period_end, release, yago_key, prev_key, next_print, *notes):
    sid, p, acc = R[key]
    day, when = pub(acc)
    n = 2 if q == 1 else 4
    g = {k: row(p, r, STMT, n=n) for k, r in SLAB.items()}
    g["eps"] = row(p, r"Diluted", STMT, r"^(Net i|I)ncome per share", n=n)
    g["shares"] = row(p, r"Diluted", STMT, r"^Shares used in per-share calculation", n=n)
    inv, inv_row = row(p, r"Inventories", BAL, n=2)
    cash, c1 = row(p, r"Cash and cash equivalents", BAL, n=2)
    ivst, c2 = row(p, r"Investments", BAL, n=2)
    ltd, c3 = row(p, r"Long-term debt", BAL, n=2)
    try:
        cur, c4 = row(p, r"Short-term debt", BAL, n=2)
    except AssertionError:
        cur, c4 = [0.0, 0.0], None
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
    m = re.search(r"(During the \w+ quarter of fiscal \d{4}, )?Cisco repurchased (approximately )?\d+ million shares of common stock [^.]*?at an "
                  r"average price of \$[\d.]+ per share for an aggregate purchase price of (approximately )?\$[\d.]+ (b|m)illion[^.]*\.",
                  text(p)[0])
    buy = quote(p, m.group(0))
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw,
          "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=c2, ltd=c3) | ({"cur": c4} if c4 else {}),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]}, "sales_prev_q_row": {"source": R[prev_key][0], "row": prow},
          "extra_sources": sorted({ip[1], R[prev_key][0]} - {sid}, key=sidn),
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1(sg), "seq_pct": r1(pctu(prev[0], raw["sales_m"])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])), "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg),
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "diluted_shares_m": v["shares"][0],
          "cash_b": round((cash[0] + ivst[0]) / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3),
          "debt_note": f"debt ${(ltd[0] + cur[0]) / 1000:.3f}B",
          "sales_note": f"net sales {m0(raw['sales_m'])} vs {m0(raw['sales_prior_m'])} a year earlier, {m0(prev[0])} the quarter before",
          "inventory_note": f"inventories {m0(inv[0])} ({period_end}) vs {m0(ip[0])} a year earlier (" +
                            ("the release's prior year-end column)" if q == 4 else "the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS ${v['eps'][0]:.2f} vs ${v['eps'][1]:.2f}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print,
          # the builder puts 'no dividend' or the dividend declared by AS_OF in front of the repurchases
          "cash_return_text": f"no dividend; '{buy}' ({quarter} release)"}
    ns = [f"{a}'{quote(p, s)}'{b}" for a, s, b in notes]
    if moved:
        ns.append("year-ago lines as this release gives them: " + ", ".join(moved))
    if ns:
        pr["note"] = "; ".join(ns)
    if q == 4:                             # the full year extends the history from the release until the 10-K
        f, rel = f"FY{fy % 100:02d}", f"{quarter} release"
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f, "eps_normalized": v["eps"][2], "revenue_usd_b": round(v["sales"][2] / 1000, 6),
            "diluted_shares_m": v["shares"][2], "normalization_note": f"{f} from the {rel} (GAAP)",
            "op_margin": r2(v["op"][2] / v["sales"][2] * 100),
            "op_margin_note": f"{f} operating income {m0(v['op'][2])} / net sales {m0(v['sales'][2])} ({rel})",
            "pretax_margin": r2(v["pti"][2] / v["sales"][2] * 100),
            "pretax_margin_note": f"{f} income before provision for income taxes {m0(v['pti'][2])} / net sales {m0(v['sales'][2])} ({rel})",
            "gross_margin": r2(v["gp"][2] / v["sales"][2] * 100), "sales_growth": r1(r2(pctu(v["sales"][3], v["sales"][2]))),
            "tax_rate": round(v["tax"][2] / v["pti"][2], 4),
            "tax_note": f"{f} provision for income taxes {m0(v['tax'][2])} / income before it {m0(v['pti'][2])}",
            "rows": [x[1] for x in g.values()]}
        vk, y = VFY[fy], str(fy)           # the 10-K that follows agrees with the release (asserted)
        assert (vk["eps_normalized"][y], vk["diluted_shares_m"][y], vk["revenue_usd_b"][y], vk["prev_fy_op_margin"], vk["tax_rate"]) == (
            v["eps"][2], v["shares"][2], round(v["sales"][2] / 1000, 6), pr["fy_actual"]["op_margin"], pr["fy_actual"]["tax_rate"]), fy
    assert dt.date.fromisoformat(period_end).weekday() == 5, quarter
    end = dt.date.fromisoformat(period_end)
    assert f"{end:%B} {end.day}, {end.year}" in text(p)[0], (quarter, period_end)
    PR.append(pr)


ONE = " (no figure excluding only it is published)"
qtr("Q210", "Q2 FY10", 2010, 2, "2010-01-23", "Feb 3", "Q209", "Q110", "Q3 FY10 print (May)")
qtr("Q310", "Q3 FY10", 2010, 3, "2010-05-01", "May 12", "Q309", "Q210", "Q4 FY10 print (August)",
    ("an extra week, as published: ", "The third quarter of fiscal 2010 had 14 weeks compared with 13 weeks in the third quarter of fiscal 2009.", ""),
    ("the tax benefit stays in: ", "GAAP net income and GAAP earnings per share for the third quarter and first nine months of fiscal 2010 "
     "include a tax benefit as a reduction of the provision for income taxes of $158 million or $0.03 per share.", ONE))
qtr("Q410", "Q4 FY10", 2010, 4, "2010-07-31", "Aug 11", "Q409", "Q310", "Q1 FY11 print (November)",
    ("the charge stays in: ", "GAAP net income and GAAP earnings per share for the fourth quarter and fiscal year of 2010 included a pretax "
     "charge of $120 million or $0.02 per share related to impairments and other charges related to excess facilities.", ONE))
qtr("Q111", "Q1 FY11", 2011, 1, "2010-10-30", "Nov 10", "Q110", "Q410", "Q2 FY11 print (February)")
qtr("Q211", "Q2 FY11", 2011, 2, "2011-01-29", "Feb 9", "Q210", "Q111", "Q3 FY11 print (May)",
    ("the impairment stays in: ", "Amortization of acquisition-related intangible assets for the second quarter and first six months of fiscal "
     "2011 includes impairment charges of approximately $155 million, with $63 million recorded in product cost of sales and $92 million in "
     "operating expenses.", ""))
qtr("Q311", "Q3 FY11", 2011, 3, "2011-04-30", "May 11", "Q310", "Q211", "Q4 FY11 print (August)",
    ("a week fewer, as published: ", "The third quarter of fiscal 2011 had 13 weeks compared with 14 weeks in the third quarter of fiscal 2010.", ""),
    ("the charges stay in: ", "Significant asset impairments and restructurings for the third quarter and first nine months of fiscal 2011 "
     "primarily consist of charges for exiting, realigning and restructuring certain aspects of our consumer business.", ""))
qtr("Q411", "Q4 FY11", 2011, 4, "2011-07-30", "Aug 10", "Q410", "Q311", "Q1 FY12 print (November)",
    ("the charges stay in: ", "GAAP net income for the fourth quarter and fiscal year 2011 included pretax charges of $772 million and $923 "
     "million, respectively, related to restructuring and other charges.", " (no EPS excluding only them is published)"))
qtr("Q112", "Q1 FY12", 2012, 1, "2011-10-29", "Nov 9", "Q111", "Q411", "Q2 FY12 print (February)")
qtr("Q212", "Q2 FY12", 2012, 2, "2012-01-28", "Feb 8", "Q211", "Q112", "Q3 FY12 print (May)")
qtr("Q312", "Q3 FY12", 2012, 3, "2012-04-28", "May 9", "Q311", "Q212", "Q4 FY12 print (August)")
qtr("Q412", "Q4 FY12", 2012, 4, "2012-07-28", "Aug 15", "Q411", "Q312", "Q1 FY13 print (November)",
    ("the charges stay in: ", "In the fourth quarter of fiscal 2012, significant asset impairments and restructurings consists of net charges of "
     "$202 million related primarily to real estate held for sale (which is reported in general and administrative expenses), and $79 million "
     "for restructuring charges", " (no EPS excluding only them is published)"))
qtr("Q113", "Q1 FY13", 2013, 1, "2012-10-27", "Nov 13", "Q112", "Q412", "Q2 FY13 print (February)")
qtr("Q213", "Q2 FY13", 2013, 2, "2013-01-26", "Feb 13", "Q212", "Q113", "Q3 FY13 print (May)",
    ("the tax benefits stay in: ", "GAAP net income and GAAP earnings per share for the second quarter of fiscal 2013 included total tax "
     "benefits of approximately $926 million or $0.17 per share, related to a tax settlement with the Internal Revenue Service and related to "
     "the reinstatement of the U.S. federal research and development (R&D) tax credit on January 2, 2013.",
     " (no figure excluding only them is published)"))
qtr("Q313", "Q3 FY13", 2013, 3, "2013-04-27", "May 15", "Q312", "Q213", "Q4 FY13 print (August)")
qtr("Q413", "Q4 FY13", 2013, 4, "2013-07-27", "Aug 14", "Q412", "Q313", "Q1 FY14 print (November)",
    ("the charge stays in: ", "GAAP net income and GAAP earnings per share for the fourth quarter and fiscal year ended July 27, 2013 include "
     "the previously disclosed charge of $0.03 per share for the TiVo, Inc. (“TiVo”) patent litigation settlement.", ONE))
qtr("Q114", "Q1 FY14", 2014, 1, "2013-10-26", "Nov 13", "Q113", "Q413", "Q2 FY14 print (February)",
    ("the charges stay in: ", "GAAP net income for the first quarter of fiscal 2014 included pre-tax charges of $237 million related to the "
     "workforce reduction plan announced in August 2013, and a pre-tax charge of $257 million related to compensation expense in connection with "
     "Cisco’s acquisition of the remaining interest in Insieme Networks, Inc. (“Insieme”).", " (no EPS excluding only them is published)"))

# ── the 10-Qs' words on the revenue of the quarter to come. 'relatively flat compared to the prior year period' is 0% (the "flat is 0"
# rule of RCL, LOW, SPGI, NVDA and MU), the one figure any filing of the range gives; the others are words, display only ─────────────
G = []
for key, quarter, fy, w, yoy in [
        ("W1110", "Q2 FY11", 2011, "we expect that our revenue for the second quarter of fiscal 2011 will grow at a slower rate than we had "
         "previously anticipated at the beginning of fiscal 2011", None),
        ("W0211", "Q3 FY11", 2011, "we expect that our revenue for the second half of fiscal 2011 will grow at a slower rate than we had "
         "previously anticipated at the beginning of fiscal 2011.", None),
        ("W0511", "Q4 FY11", 2011, "we expect that our revenue for the fourth quarter of fiscal 2011 will be relatively flat compared to the "
         "prior year period", [0.0, 0.0]),
        ("W1113", "Q2 FY14", 2014, "we announced that we expected our revenue and earnings per share to decline on a year-over-year basis in "
         "the second quarter of fiscal 2014.", None)]:
    sid, p, _, acc = K[key]
    g = {"fy": fy, "published": pub(acc)[0], "source": sid, "doc": f"10-Q of {pub(acc)[0]}", "quarter": quarter, "words": quote(p, w)}
    G.append(g | ({"yoy_pct": yoy} if yoy else {}))
for key in [k for k in R if k not in ("Q209", "Q309", "Q409", "Q110")]:     # every release leaves the outlook to the call
    p = R[key][1]
    quote(p, re.search(r"Cisco will discuss [^.]*business outlook (on|in) a conference call", text(p)[0]).group(0))
    assert not re.search(r"(?i)\bguidance\b.{0,80}\d+%", text(p)[0]), key

# ── dividends: the quarterly rate, from the first filing that states it (the INTC rule); $0.14 is in the FY2012 10-K vintage ──
DV = []
for sid, p, acc, rate, w, doc in [
        (K["D0311"][0], K["D0311"][1], K["D0311"][3], 0.06, "A quarterly dividend of $0.06 per share will be paid on April 20, 2011 to "
         "shareholders of record as of the close of business on March 31, 2011.", "8-K of 2011-03-18"),
        (*R["Q212"], 0.08, "Cisco also announced that on February 7, 2012 its Board of Directors declared a quarterly dividend of $0.08 per common "
         "share, a two-cent increase over the previous quarter’s dividend, to be paid on April 25, 2012", "Q2 FY12 release"),
        (*R["Q313"], 0.17, "Cisco paid a cash dividend of $0.17 per common share, or $905 million.", "Q3 FY13 release")]:
    DV.append({"published": pub(acc)[0], "source": sid, "quarterly": rate, "doc": doc,
               "note": f"4 x the ${rate:.2f} quarterly dividend: '{quote(p, w)}' ({doc})"})

facts["_doc"] = ("Dated fact sheet for the CSCO retrospectives (retro/README.md, 'CSCO'), generated by retro/generators/csco/gen_csco.py "
                 "(2008-2009) and gen_csco_1013.py (2010-2013) from Cisco's own filings. Every value carries a source id and its publication "
                 "date; the builder reads nothing published after AS_OF.")
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0])))
facts["history_vintages"] += NEWV
facts["prints"] += PR
facts["guides"] += G
facts["dividends"] += DV
for k, x in OLD.items():                   # every earlier fact unchanged
    if k == "sources":
        assert all(facts[k][s] == x[s] for s in x)
    elif isinstance(x, list):
        assert facts[k][:len(x)] == x, k
    elif k != "_doc":
        assert facts[k] == x, k
for k in ("history_vintages", "prints", "guides", "dividends"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "CSCO.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_csco_1013.json")
with open(chk, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, "
      f"{len(facts['guides'])} guides, {len(DV)} dividends")
for v in NEWV:
    print(v["published"], v["eps_normalized"], v["sources"], v["groups"], v["dividend_annual"], v["fcf_b"], v["tax_rate"], v["prev_fy_op_margin"])
for p in PR:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp",
          "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "cash_b", "debt_note")))
for x in G + DV:
    print(x["published"], x["source"], x.get("quarter", x.get("quarterly")), x["doc"])
