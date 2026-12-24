#!/usr/bin/env python3
"""Extend retro/facts/CSCO.json to 2014-2017 from Cisco Systems, Inc.'s own filings (edgar.py's converted documents).

Reads the 2008-2013 sheet (--facts-in, as gen_csco_1013.py writes it), keeps every earlier fact unchanged (asserted at the end) and
appends this range's sources (CSC55 on), history vintages (the FY2014-FY2017 10-Ks), prints (Q2 FY14 to Q1 FY18), guides (one 10-Q's
words, then the releases' own next-quarter revenue ranges from the Q4 FY15 release) and dividends. Every raw figure is read from its own
filing's labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin and change is computed,
never typed; every quotation is asserted word for word in its own filing. Only filings accepted on or before 2017-12-31 are read. The
downloads, beside gen_csco.py's and gen_csco_1013.py's:

    python3 retro/tools/edgar.py index 858877 <dir>
    python3 retro/tools/edgar.py fetch 858877 <dir> --from 2014-01-11 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/csco/gen_csco.py --filings <dir> --out <dir>/csco_0809.json
    python3 -I retro/generators/csco/gen_csco_1013.py --filings <dir> --facts-in <dir>/csco_0809.json --out <dir>/csco_1013.json
    python3 -I retro/generators/csco/gen_csco_1417.py --filings <dir> --facts-in <dir>/csco_1013.json [--out retro/facts/CSCO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_csco_1417.json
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
CUT = "2017-12-31"
CIK = 858877
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert len(OLD["sources"]) == 54 and len(OLD["history_vintages"]) == 8 and len(OLD["prints"]) == 26 and len(OLD["guides"]) == 7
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
OLDP = {p["quarter"].replace(" FY", ""): p for p in OLD["prints"]}
acc_of = lambda sid: re.search(r"/([\d-]+)\.txt$", SOURCES[sid]["url"]).group(1)
R = {k: (OLDP[k]["source"], path(acc_of(OLDP[k]["source"]), "EX-99.1__*.rows.txt"), acc_of(OLDP[k]["source"]))
     for k in ("Q213", "Q313", "Q413", "Q114")}                     # the 2010-2013 sheet's releases the year-ago columns are read against
K = {}
N = 54
S25, S77 = "0001193125", "0000858877"


def nxt():
    global N
    N += 1
    return f"CSC{N}"


for kind, key, acc, title, sup in [
        ("R", "Q214", f"{S25}-14-048150", "Cisco Q2 fiscal 2014 results (8-K exhibit 99.1)", "the Q2 FY14 print; the quarterly dividend of $0.19"),
        ("W", "W0214", f"{S77}-14-000009", "Cisco 10-Q for the quarter ended January 25, 2014", "the MD&A's words on the revenue of the quarter to come"),
        ("R", "Q314", f"{S25}-14-199056", "Cisco Q3 fiscal 2014 results (8-K exhibit 99.1)", "the Q3 FY14 print"),
        ("R", "Q414", f"{S25}-14-308403", "Cisco Q4 fiscal 2014 results (8-K exhibit 99.1)", "the Q4 FY14 print and FY2014"),
        ("K", "F2014", f"{S77}-14-000029", "Cisco FY2014 10-K",
         "history vintage FY2014 (selected data: FY2010-FY2014); the 'why'; the quarterly dividend of $0.19"),
        ("R", "Q115", f"{S25}-14-409258", "Cisco Q1 fiscal 2015 results (8-K exhibit 99.1)", "the Q1 FY15 print"),
        ("R", "Q215", f"{S25}-15-044175", "Cisco Q2 fiscal 2015 results (8-K exhibit 99.1)", "the Q2 FY15 print; the quarterly dividend of $0.21"),
        ("R", "Q315", f"{S25}-15-185905", "Cisco Q3 fiscal 2015 results (8-K exhibit 99.1)", "the Q3 FY15 print"),
        ("R", "Q415", f"{S25}-15-288099", "Cisco Q4 fiscal 2015 results (8-K exhibit 99.1)", "the Q4 FY15 print and FY2015; the Q1 FY16 revenue guide"),
        ("K", "F2015", f"{S77}-15-000070", "Cisco FY2015 10-K", "history vintage FY2015 (selected data: FY2011-FY2015); the 'why'"),
        ("R", "Q116", f"{S25}-15-375655", "Cisco Q1 fiscal 2016 results (8-K exhibit 99.1)", "the Q1 FY16 print; the Q2 FY16 revenue guide"),
        ("R", "Q216", f"{S25}-16-457586", "Cisco Q2 fiscal 2016 results (8-K exhibit 99.1)",
         "the Q2 FY16 print; the Q3 FY16 revenue guide; the quarterly dividend of $0.26"),
        ("R", "Q316", f"{S25}-16-594463", "Cisco Q3 fiscal 2016 results (8-K exhibit 99.1)", "the Q3 FY16 print; the Q4 FY16 revenue guide"),
        ("R", "Q416", f"{S25}-16-684126", "Cisco Q4 fiscal 2016 results (8-K exhibit 99.1)", "the Q4 FY16 print and FY2016; the Q1 FY17 revenue guide"),
        ("K", "F2016", f"{S77}-16-000117", "Cisco FY2016 10-K", "history vintage FY2016 (selected data: FY2012-FY2016); the 'why'"),
        ("R", "Q117", f"{S25}-16-769785", "Cisco Q1 fiscal 2017 results (8-K exhibit 99.1)", "the Q1 FY17 print; the Q2 FY17 revenue guide"),
        ("R", "Q217", f"{S25}-17-045265", "Cisco Q2 fiscal 2017 results (8-K exhibit 99.1)",
         "the Q2 FY17 print; the Q3 FY17 revenue guide; the quarterly dividend of $0.29"),
        ("R", "Q317", f"{S25}-17-173404", "Cisco Q3 fiscal 2017 results (8-K exhibit 99.1)", "the Q3 FY17 print; the Q4 FY17 revenue guide"),
        ("R", "Q417", f"{S25}-17-259825", "Cisco Q4 fiscal 2017 results (8-K exhibit 99.1)", "the Q4 FY17 print and FY2017; the Q1 FY18 revenue guide"),
        ("K", "F2017", f"{S77}-17-000016", "Cisco FY2017 10-K", "history vintage FY2017 (selected data: FY2013-FY2017); the 'why'"),
        ("R", "Q118", f"{S25}-17-344129", "Cisco Q1 fiscal 2018 results (8-K exhibit 99.1)", "the Q1 FY18 print; the Q2 FY18 revenue guide")]:
    sid = src(nxt(), acc, title, sup)
    if kind == "R":
        R[key] = (sid, path(acc, "EX-99.1__*.rows.txt"), acc)
    else:
        K[key] = (sid, path(acc, "10-K__*.rows.txt" if kind == "K" else "10-Q__*.rows.txt"), acc)

# ── the selected data and the statements of operations of each annual report ─────────────────────────────────────────────────────
STMT = r"(?i)^consolidated statements of operations"
BAL = r"(?i)^(condensed )?consolidated balance sheets"
OV = OLD["history_vintages"][-1]                       # the FY2013 10-K's vintage: each older year from the latest filing that reports it
assert OV["fy_label"] == "FY13"
SEL, ST = {}, {}
LAB = dict(rev=r"Total net sales|Total revenue", gm=r"GROSS MARGIN", rd=r"Research and development", sm=r"Sales and marketing",
           ga=r"General and administrative", oi=r"OPERATING INCOME", pti=r"INCOME BEFORE PROVISION FOR INCOME TAXES",
           tax=r"Provision for income taxes", ni=r"NET INCOME")
for fy in range(2014, 2018):
    p, key = K[f"F{fy}"][1], f"F{fy}"
    an = r"^Revenue \|"
    rev, a = row(p, r"Revenue", an, n=5)
    eps, b = row(p, r"Net income per share—diluted", an, n=5)
    sh, c = row(p, r"Shares used in per-share calculation—diluted", an, n=5)
    SEL[key] = {fy - i: dict(rev_m=rev[i], eps_net=eps[i], shares_m=sh[i], rows=[a, b, c]) for i in range(5)}
    v = {k: row(p, r, STMT, n=3) for k, r in LAB.items()}
    ST[key] = {fy - i: {k: x[0][i] for k, x in v.items()} | {"rows": {k: x[1] for k, x in v.items()}} for i in range(3)}
    assert all(ST[key][z]["rev"] == SEL[key][z]["rev_m"] for z in ST[key]), key      # the statements' revenue equals the selected data's

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
SBC = re.search(r"'(There was no employee share-based compensation[^']*)'", OV["normalization"]).group(1)   # as the earlier sheet holds it
W10 = "Fiscal 2012 and fiscal 2011 are each 52-week fiscal years, while fiscal 2010 is a 53-week fiscal year."
assert any(W10 in v["normalization"] for v in OLD["history_vintages"] if v["fy_label"] == "FY12")
LEAD = {2014: "We design, manufacture, and sell Internet Protocol (IP) based networking products and services related to the communications and "
              "information technology (IT) industry.",
        2015: "Cisco designs and sells broad lines of products, provides services and delivers integrated solutions to develop and connect "
              "networks around the world, building the Internet.",
        2016: "Cisco designs and sells broad lines of products, provides services and delivers integrated solutions to develop and connect "
              "networks around the world.",
        2017: "Cisco designs and sells a broad range of technologies that have been powering the Internet since 1984."}
CHAR = ("These markets are characterized by rapid change, converging technologies, and a migration to networking and communications "
        "solutions that offer relative advantages.")
SLOWT = ("To the extent that an economic slowdown or uncertainty and related reduction in capital spending adversely affect spending on "
         "Internet infrastructure, including spending or investment related to {}, we could experience material harm to our business, "
         "operating results, and financial condition.")
SLOW = {2014: SLOWT.format("IoE"), 2015: SLOWT.format("IoE"), 2016: SLOWT.format("anticipated market transitions"),
        2017: SLOWT.format("anticipated market transitions")}
WEEKS = {2014: "Fiscal 2014, fiscal 2013, and fiscal 2012 are each 52-week fiscal years.",
         2015: "Fiscal 2015, fiscal 2014, and fiscal 2013 are each 52-week fiscal years.",
         2016: "Fiscal 2016 was a 53-week fiscal year, and each of fiscal 2015 and fiscal 2014 were 52-week fiscal years.",
         2017: "Fiscal 2017 and fiscal 2015 were each 52-week fiscal years, while fiscal 2016 was a 53-week fiscal year."}
ENDS = {2010: "2010-07-31", 2011: "2011-07-30", 2012: "2012-07-28", 2013: "2013-07-27", 2014: "2014-07-26", 2015: "2015-07-25",
        2016: "2016-07-30", 2017: "2017-07-29"}
CH11 = "Net income for the year ended July 30, 2011 included restructuring and other charges of $694 million, net of tax."
TAX13 = "As a result of the settlement, Cisco recorded a net tax benefit of $794 million."
CH14 = ("In the second quarter of fiscal 2014, Cisco recorded a pre-tax charge of $655 million to product cost of sales, which corresponds to "
        "$526 million, net of tax, for the expected remediation cost for certain products sold in prior fiscal years containing memory "
        "components manufactured by a single supplier between 2005 and 2010.")
CH15 = {2015: "we incurred restructuring and other charges of $489 million during fiscal 2015"}
CH15[2016] = CH15[2017] = "we incurred restructuring and other charges of $267 million and $489 million during fiscal 2016 and 2015, respectively."
TAX16 = {2016: "As a result of the settlement, Cisco recorded a net tax benefit of $367 million.",
         2017: "In fiscal 2016 Cisco recognized total tax benefits of $593 million for the following"}
GAIN16 = {2016: "The sale resulted in a pre-tax gain of $253 million, net of certain transaction costs incurred in prior periods.",
          2017: "The sale resulted in a pre-tax gain of $253 million net of certain transaction costs."}
CH17 = "In connection with this restructuring plan, we incurred charges of $756 million during fiscal 2017."
CLOUDT = ("The process of developing new technology, including {} is complex and uncertain, and if we fail to accurately predict customers’ changing "
          "needs and emerging technological trends our business could be harmed.")
OWN = "We believe that customers and partners view our approach to the cloud as differentiated and unique, recognizing that we offer a solution {}"
PROG = "technology related to more programmable, flexible and virtual networks and technology related to other market transitions"
CLOUD = {2014: ("We believe that disruption in the enterprise data center market is accelerating, due to changing technology trends that, we "
                "believe, depend on an intelligent network—trends such as network virtualization, cloud, and the increased demands of "
                "applications.",
                OWN.format("to federated, private, hybrid, and public clouds that enables them to move their cloud workloads across heterogeneous "
                           "private and public clouds with the necessary policy, security, and management features.")),
         2015: (CLOUDT.format(PROG + ", including IoE and cloud,"),
                OWN.format("to different cloud environments including federated, private, hybrid, and public clouds that enables them to move their "
                           "cloud workloads across heterogeneous private and public clouds with the necessary policy, security, and management "
                           "features.")),
         2016: (CLOUDT.format(PROG + "— such as security, digital transformation and IoT, and cloud—"),
                OWN.format("to different cloud environments including private, hybrid, and public clouds that enables them to move their workloads "
                           "across heterogeneous private and public clouds with the necessary policy, security and management features.")),
         2017: (CLOUDT.format("intent-based networking, more programmable, flexible and virtual networks, and technology related to other market "
                              "transitions— such as security, digital transformation and IoT, and cloud—"),
                OWN.format("for all cloud environments, including private, hybrid, and public clouds."))}
# the words each 10-K has on its video products for service providers (STREAMING's reading: no 10-K names streaming, asserted)
VIDEO = {2014: "The revenue decline in Service Provider Video infrastructure products, which includes connected devices products, was due "
               "primarily to lower sales of set-top boxes.",
         2015: "On July 22, 2015, we entered into an exclusive agreement to sell the client premises equipment portion of our Service Provider "
               "Video connected devices business unit to French-based Technicolor.",
         2016: "These products enable service providers and content originators to deliver entertainment, information, and communication "
               "services to consumers and businesses."}
VIDEO[2017] = VIDEO[2016]
ABSENT = ["e-commerce", "streaming", "climate change", "fossil"]
LINE = ("networking equipment maker: switches, routers, collaboration, data center, service provider video, wireless and security products, "
        "and services")
DIV14 = ("On August 26, 2014, the Company’s Board of Directors declared a quarterly dividend of $0.19 per common share to be paid on October "
         "22, 2014")
DIVY = {2015: "During fiscal 2015, the Company declared and paid cash dividends of $0.80 per common share, or $4.1 billion, on the Company’s "
              "outstanding common stock.",
        2016: "During fiscal 2016, the Company declared and paid cash dividends of $0.94 per common share, or $4.8 billion, on the Company’s "
              "outstanding common stock.",
        2017: "During fiscal 2017, the Company declared and paid cash dividends of $1.10 per common share, or $5.5 billion, on the Company’s "
              "outstanding common stock."}


def vintage(fy):
    sid, p, acc = K[f"F{fy}"]
    years = list(range(fy - 9, fy + 1))                    # ten fiscal years
    ks = [f"F{z}" for z in range(fy, 2013, -1)]
    eps, esrc, rev, rsrc, shs, ssrc, rows_ = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = next((k for k in ks if y in SEL[k]), None)
        if k:
            d = SEL[k][y]
            eps[y], rev[y], shs[y], rows_[y] = d["eps_net"], round(d["rev_m"] / 1000, 6), d["shares_m"], d["rows"]
            esrc[y] = rsrc[y] = ssrc[y] = K[k][0]
            if str(y) in OV["eps_normalized"]:             # no 10-K of the range changes a figure of an earlier year (asserted)
                assert (OV["eps_normalized"][str(y)], OV["revenue_usd_b"][str(y)], OV["diluted_shares_m"][str(y)]) == (eps[y], rev[y], shs[y]), y
            for j in range(2014, fy):
                assert y not in SEL[f"F{j}"] or all(SEL[f"F{j}"][y][q] == d[q] for q in ("rev_m", "eps_net", "shares_m")), (fy, j, y)
        else:
            eps[y], esrc[y] = OV["eps_normalized"][str(y)], OV["eps_sources"][str(y)]
            rev[y], rsrc[y] = OV["revenue_usd_b"][str(y)], OV["revenue_sources"][str(y)]
            shs[y], ssrc[y] = OV["diluted_shares_m"][str(y)], OV["shares_sources"][str(y)]
            rows_[y] = OV["eps_rows"][str(y)]
    doc = {s: re.search(r"FY(\d{4}) 10-K", SOURCES[s]["title"]).group(0) for s in set(esrc.values())}
    q = [quote(p, LEAD[fy]), quote(p, CHAR), quote(p, SLOW[fy])]
    quote(p, "Cisco common stock is traded on the NASDAQ Global Select Market under the symbol CSCO.")
    quote(p, "is the 52 or 53 weeks ending on the last Saturday in July.")
    quote(p, WEEKS[fy])
    assert not re.search(r"(?i)cyclical", text(p)[0]), fy   # no Cisco 10-K read calls its own business cyclical (asserted)
    for w in ABSENT:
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
    assert round(sum(g[1] for g in groups), 4) == round(d["rev"] / 1000, 4), (fy, groups)
    groups.sort(key=lambda g: -g[1])
    FY, dn = f"FY{fy % 100:02d}", f"FY{fy} 10-K"
    if fy == 2014:
        note = f"4 x the $0.19 quarterly dividend: '{quote(p, DIV14)}' ({dn})"
        divd = dict(dividend_annual=0.76, dividend_note=note, cash_return_text=f"a $0.19 quarterly dividend ({dn})")
    else:                                                  # the year's total, no quarterly rate: the release's declared rate stands
        assert not re.search(r"declared a quarterly dividend", text(p)[0]), fy
        divd = dict(dividend_annual=None, dividend_note=f"no quarterly rate: '{quote(p, DIVY[fy])}' ({dn})",
                    cash_return_text=f"'{DIVY[fy]}' ({dn})")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it: " +
            ", ".join(f"FY{y % 100:02d} {doc[esrc[y]]}" for y in years) +
            "; the releases' non-GAAP EPS removes share-based compensation and the amortization of acquisition-related intangible assets, which "
            "recur (not used: the AVGO and PFE rule), and no EPS excluding only one-offs is published")
    extra = {"CSC47"}                                      # the FY2012 10-K's words on fiscal 2010
    if fy == 2014:
        norm += f"; a seam as published: '{SBC}' (FY2008 10-K), so FY05 carries none"
        extra.add("CSC17")
    norm += f"; FY10 has 53 weeks: '{W10}' (FY2012 10-K)"
    if fy >= 2016:
        norm += f"; so has FY16: '{WEEKS[fy]}' ({dn})"
    q11 = K[f"F{min(fy, 2015)}"]
    norm += f"; FY11 stays as published: '{quote(q11[1], CH11)}' (FY{min(fy, 2015)} 10-K), about a tenth of its net income"
    norm += f"; FY13 stays as published: '{quote(p, TAX13)}' ({dn}, the Internal Revenue Service settlement), under a tenth of its net income"
    norm += f"; FY14 stays as published: '{quote(p, CH14)}' ({dn}), under a tenth of its net income"
    if fy >= 2015:
        norm += f"; FY15 stays as published: '{quote(p, CH15[fy])}' ({dn}), under a tenth of its pre-tax income"
    if fy >= 2016:
        norm += (f"; FY16 stays as published: '{quote(p, TAX16[fy])}' and, on the sale of a video equipment business, '{quote(p, GAIN16[fy])}' "
                 f"({dn}), each under a tenth of its net income")
    if fy == 2017:
        norm += f"; FY17 stays as published: '{quote(p, CH17)}' ({dn}), under a tenth of its pre-tax income"
    rows = d["rows"]
    srcs = set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()) | {sid, q11[0]} | extra
    video = VIDEO[fy]
    return {
        "published": SOURCES[sid]["published"], "sources": sorted(srcs, key=sidn),
        "fy_label": FY, "kind": "DURABLE", "why": why,
        "eps_normalized": {str(y): eps[y] for y in years}, "eps_sources": {str(y): esrc[y] for y in years},
        "eps_published": {str(y): SOURCES[esrc[y]]["published"] for y in years}, "eps_excluded": {}, "eps_first_excluded": {},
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
        "company": "Cisco Systems, Inc.", "exchange": "NASDAQ Global Select Market", "pe_window_start": None,
        "rows": [rows[k] for k in ("rev", "gm", "oi", "pti", "tax", "ni")] + [rf, rg],
        "cloud": {"doc": dn, "change": quote(p, CLOUD[fy][0]), "offering": quote(p, CLOUD[fy][1])},
        # the reading of the themes live from 2015: the terms no 10-K uses (asserted) and its own words on video for service providers
        "theme_words": {"doc": dn, "absent": ABSENT, "video": quote(p, video)}}


NEWV = [vintage(y) for y in range(2014, 2018)]
VFY = {y: v for y, v in zip(range(2014, 2018), NEWV)}

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
SLAB = dict(sales=LAB["rev"], gp=LAB["gm"], rd=LAB["rd"], sm=LAB["sm"], ga=LAB["ga"], op=LAB["oi"],
            pti=r"INCOME BEFORE PROVISION FOR (\(BENEFIT FROM\) )?INCOME TAXES", tax=r"Provision for (\(benefit from\) )?income taxes",
            ni=LAB["ni"])
WORDS = dict(sales="revenue", gp="gross margin", rd="research and development", sm="sales and marketing", ga="general and administrative",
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
    m = re.search(r"(During the \w+ quarter of fiscal \d{4}, |For the \w+ quarter of fiscal \d{4}, )?Cisco repurchased (approximately )?\d+ million "
                  r"shares of common stock [^.]*?at an average price of \$[\d.]+ per share for an aggregate purchase price of (approximately )?"
                  r"\$[\d.]+ (b|m)illion[^.]*\.", text(p)[0])
    buy = quote(p, m.group(0))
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
          "eps_note": f"GAAP diluted EPS ${v['eps'][0]:.2f} vs ${v['eps'][1]:.2f}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print,
          # the builder puts 'no dividend' or the dividend declared by AS_OF in front of the repurchases
          "cash_return_text": f"no dividend; '{buy}' ({quarter} release)"}
    ns = [f"{a}'{quote(p, s)}'{b}" if " | " not in s else (quote(p, s), a + b)[1] for a, s, b in notes]   # a table row: named in our words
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
            "op_margin_note": f"{f} operating income {m0(v['op'][2])} / revenue {m0(v['sales'][2])} ({rel})",
            "pretax_margin": r2(v["pti"][2] / v["sales"][2] * 100),
            "pretax_margin_note": f"{f} income before provision for income taxes {m0(v['pti'][2])} / revenue {m0(v['sales'][2])} ({rel})",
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


ONE = " (no EPS excluding only it is published)"
ALL = " (no EPS excluding only them is published)"
CPE = ("as published, with a business since sold in the year-ago quarter: ",
       "SP Video CPE Business revenue was $519 million and $1,359 million for the three and nine months ended April 25, 2015, respectively.", "")
qtr("Q214", "Q2 FY14", 2014, 2, "2014-01-25", "Feb 12", "Q213", "Q114", "Q3 FY14 print (May)",
    ("the charge stays in: ", "GAAP net income for the second quarter of fiscal 2014 included a pre-tax charge of $655 million related to the "
     "expected cost of remediation of issues with memory components in certain products sold in prior fiscal years.", ONE))
qtr("Q314", "Q3 FY14", 2014, 3, "2014-04-26", "May 14", "Q313", "Q214", "Q4 FY14 print (August)")
qtr("Q414", "Q4 FY14", 2014, 4, "2014-07-26", "Aug 13", "Q413", "Q314", "Q1 FY15 print (November)")
qtr("Q115", "Q1 FY15", 2015, 1, "2014-10-25", "Nov 12", "Q114", "Q414", "Q2 FY15 print (February)",
    ("a 'Patent portfolio charge' of $188M stays in cost of sales", "Patent portfolio charge | 188 | —", ONE))
qtr("Q215", "Q2 FY15", 2015, 2, "2015-01-24", "Feb 11", "Q214", "Q115", "Q3 FY15 print (May)",
    ("the tax benefits stay in: ", "During the second quarter of fiscal 2015, Cisco recorded certain net tax benefits totaling $134 million "
     "related to prior year periods", ALL))
qtr("Q315", "Q3 FY15", 2015, 3, "2015-04-25", "May 13", "Q314", "Q215", "Q4 FY15 print (August)",
    ("a 'Supplier component remediation' adjustment of $164M stays in, lowering cost of sales", "Supplier component remediation charge (adjustment) | (164) | — | (164) | 655", ONE))
qtr("Q415", "Q4 FY15", 2015, 4, "2015-07-25", "Aug 12", "Q414", "Q315", "Q1 FY16 print (November)")
qtr("Q116", "Q1 FY16", 2016, 1, "2015-10-24", "Nov 12", "Q115", "Q415", "Q2 FY16 print (February)")
qtr("Q216", "Q2 FY16", 2016, 2, "2016-01-23", "Feb 10", "Q215", "Q116", "Q3 FY16 print (May)",
    ("the sale stays as published: ", "On November 20, 2015, during the second quarter of fiscal 2016, Cisco completed its divestiture of the SP "
     "Video CPE Business.", ""),
    ("the tax benefits stay in: ", "During the second quarter of fiscal 2016, Cisco recorded certain net tax benefits totaling $519 million "
     "related to prior-year periods", ALL))
qtr("Q316", "Q3 FY16", 2016, 3, "2016-04-30", "May 18", "Q315", "Q216", "Q4 FY16 print (August)",
    ("an extra week, as published: ", "The third quarter of fiscal 2016 had 14 weeks compared with 13 weeks in the third quarter of fiscal 2015.", ""),
    CPE)
qtr("Q416", "Q4 FY16", 2016, 4, "2016-07-30", "Aug 17", "Q415", "Q316", "Q1 FY17 print (November)",
    ("the gain stays in the year: ", "This sale resulted in a pre-tax gain of $253 million, net of certain transaction costs incurred to date.", ONE))
qtr("Q117", "Q1 FY17", 2017, 1, "2016-10-29", "Nov 16", "Q116", "Q416", "Q2 FY17 print (February)")
qtr("Q217", "Q2 FY17", 2017, 2, "2017-01-28", "Feb 15", "Q216", "Q117", "Q3 FY17 print (May)")
qtr("Q317", "Q3 FY17", 2017, 3, "2017-04-29", "May 17", "Q316", "Q217", "Q4 FY17 print (August)",
    ("a week fewer, as published: ", "The third quarter of fiscal 2017 had 13 weeks compared with 14 weeks in the third quarter of fiscal 2016.", ""))
qtr("Q417", "Q4 FY17", 2017, 4, "2017-07-29", "Aug 16", "Q416", "Q317", "Q1 FY18 print (November)")
qtr("Q118", "Q1 FY18", 2018, 1, "2017-10-28", "Nov 15", "Q117", "Q417", "Q2 FY18 print (February)",
    ("'Legal and indemnification settlements' of $122M stay in cost of sales", "Legal and indemnification settlements | 122 | —", ALL))

# ── guides. One 10-Q speaks of the revenue to come in words (display only); from the Q4 FY15 release the releases give the next quarter's
# revenue growth as a range in a 'Business Outlook' table: the next-quarter guide of method r2, as the company states it ('yoy_pct'). The
# table's non-GAAP margins and EPS, and the GAAP ones beside them, are for one quarter: display only ───────────────────────────────
BASIS = {  # what a range compares, in the release's own words
    "Q116": "In order to provide a clear view of Cisco’s continuing expected financial performance, the guidance for the second quarter of "
            "fiscal 2016 is normalized to exclude the CPE business for both the second quarter of fiscal 2016 and the second quarter of fiscal 2015.",
    "Q216": "Cisco’s third quarter of fiscal 2016 will have 14 weeks compared to 13 weeks for the third quarter of fiscal 2015 which is reflected in "
            "the guidance.",
    "Q217": "The third quarter of fiscal 2016 included an extra week which resulted in higher revenue of $265 million"}
sid, p, acc = K["W0214"]
G = [{"fy": 2014, "published": pub(acc)[0], "source": sid, "doc": f"10-Q of {pub(acc)[0]}", "quarter": "Q3 FY14", "words": quote(
    p, "we announced that we expected our revenue and earnings per share to decline on a year-over-year basis in the third quarter of fiscal 2014.")}]
for x in PR:                               # to Q3 FY15 each release leaves the outlook to the call; from Q4 FY15 each states one in numbers
    key = x["quarter"].replace(" FY", "")
    sid, p, acc = R[key]
    t, lines = text(p)
    if x["published"] < "2015-08-01":
        quote(p, re.search(r"Cisco will discuss [^.]*business outlook on a conference call", t).group(0))
        assert not re.search(r"(?i)business outlook for|\bguidance\b.{0,80}\d+%", t), key
        continue
    i = next(k for k, ln in enumerate(lines) if re.search(r"expects to achieve the following results for", ln))
    i = next(k for k in range(i, i + 6) if re.match(r"Revenue\b[^|]*\|", lines[k]))
    tab = []
    while " | " in lines[i]:
        tab.append(cells_of(lines[i]))
        quote(p, lines[i])
        i += 1
    label, rng = tab[0][0], tab[0][1]
    nums = [-float(a) if a else float(b) for a, b in re.findall(r"\((\d+)\)%|(-?\d+)%", rng)]
    assert len(nums) == 2 and ("decline" in rng) <= (max(nums) < 0) and ("growth" not in rng or max(nums) > 0), (key, rng)
    nq, ny = x["q"] % 4 + 1, x["fy"] + (x["q"] == 4)
    assert re.search(rf"expects to achieve the following results for the {('first', 'second', 'third', 'fourth')[nq - 1]} quarter of fiscal (year )?{ny}", t), key
    gaap = quote(p, re.search(r"Cisco estimates that GAAP EPS will be (\$[\d.]+ to \$[\d.]+|lower than non-GAAP EPS by \$[\d.]+ to \$[\d.]+)", t).group(0))
    assert [c[0] for c in tab[1:]] == ["Non-GAAP gross margin rate", "Non-GAAP operating margin rate", "Non-GAAP tax provision rate", "Non-GAAP EPS"], tab
    g = {"fy": ny, "published": x["published"], "source": sid, "doc": f"{x['quarter']} release", "quarter": f"Q{nq} FY{ny % 100:02d}",
         "words": f"{label}: {rng}", "yoy_pct": sorted(nums), "row": " | ".join(tab[0]),
         "display": "; ".join(f"{c[0]} {c[1]}" for c in (tab[1], tab[2], tab[4])) + f"; '{gaap}'"}
    if key in BASIS:
        g["basis"] = quote(p, BASIS[key])
    G.append(g)

# ── dividends: the quarterly rate, from the first filing that states it (the INTC rule) ──
DV = []
for key, rate, w in [
        ("Q214", 0.19, "its Board of Directors declared a quarterly dividend of $0.19 per common share, a two-cent increase over the previous "
         "quarter’s dividend, to be paid on April 23, 2014"),
        ("Q215", 0.21, "its Board of Directors declared a quarterly dividend of $0.21 per common share, a two-cent increase over the previous "
         "quarter’s dividend, to be paid on April 22, 2015"),
        ("Q216", 0.26, "Cisco has also declared a quarterly dividend of $0.26 per common share, a 24% or five-cent increase over the previous "
         "quarter’s dividend, to be paid on April 27, 2016"),
        ("Q217", 0.29, "Cisco has also declared a quarterly dividend of $0.29 per common share, a three-cent increase over the previous quarter’s "
         "dividend, to be paid on April 26, 2017")]:
    sid, p, acc = R[key]
    doc = f"Q2 FY{key[2:]} release"
    DV.append({"published": pub(acc)[0], "source": sid, "quarterly": rate, "doc": doc,
               "note": f"4 x the ${rate:.2f} quarterly dividend: '{quote(p, w)}' ({doc})"})

facts["_doc"] = ("Dated fact sheet for the CSCO retrospectives (retro/README.md, 'CSCO'), generated by retro/generators/csco/gen_csco.py "
                 "(2008-2009), gen_csco_1013.py (2010-2013) and gen_csco_1417.py (2014-2017) from Cisco's own filings. Every value carries a source id and its publication "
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
chk = A.checklist or os.path.join(SP, "checklist_csco_1417.json")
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
