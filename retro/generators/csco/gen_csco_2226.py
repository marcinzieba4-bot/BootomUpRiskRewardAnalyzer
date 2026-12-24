#!/usr/bin/env python3
"""Extend retro/facts/CSCO.json to 2022-2026 from Cisco Systems, Inc.'s own filings (edgar.py's converted documents).

Reads the 2008-2021 sheet (--facts-in, as gen_csco_1821.py writes it), keeps every earlier fact unchanged (asserted at the end) and
appends this range's sources (CSC96 on), history vintages (the FY2022-FY2026 10-Ks), prints (Q2 FY22 to Q1 FY27; the FY2025 10-K revises
the Q4 FY25 release: 'restated'), guides (each release's next-quarter revenue range, in percent to May 2023 and in dollars from August
2023), fiscal-year guides (GAAP EPS and revenue, in every release) and dividends. Every raw figure is read from its own filing's
labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin and change is computed, never
typed; every quotation is asserted word for word in its own filing. Only filings accepted on or before 2026-12-18 are read. The
downloads, beside those of the four earlier generators:

    python3 retro/tools/edgar.py index 858877 <dir>
    python3 retro/tools/edgar.py fetch 858877 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    (gen_csco.py, gen_csco_1013.py, gen_csco_1417.py and gen_csco_1821.py as their docstrings say, the last with --out <dir>/csco_1821.json)
    python3 -I retro/generators/csco/gen_csco_2226.py --filings <dir> --facts-in <dir>/csco_1821.json [--out retro/facts/CSCO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_csco_2226.json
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
CUT = "2026-12-18"
CIK = 858877
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert (len(OLD["sources"]), len(OLD["history_vintages"]), len(OLD["prints"]), len(OLD["guides"]), len(OLD["fy_guides"])) == (95, 16, 58, 34, 2)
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
     for k in ("Q221", "Q321", "Q421", "Q122")}                     # the 2018-2021 sheet's releases the year-ago columns are read against
K = {}
N = 95
S25, S77 = "0001193125", "0000858877"


def nxt():
    global N
    N += 1
    return f"CSC{N}"


NTH = ("first", "second", "third", "fourth")
for kind, key, acc, extra in [
        ("R", "Q222", f"{S25}-22-044372", "; the quarterly dividend of $0.38"), ("R", "Q322", f"{S25}-22-154039", ""),
        ("R", "Q422", f"{S25}-22-223250", ""), ("K", "F2022", f"{S77}-22-000013", ""),
        ("R", "Q123", f"{S25}-22-286782", ""), ("R", "Q223", f"{S25}-23-040212", "; the quarterly dividend of $0.39"),
        ("R", "Q323", f"{S25}-23-147021", ""), ("R", "Q423", f"{S25}-23-214316", ""), ("K", "F2023", f"{S77}-23-000023", ""),
        ("R", "Q124", f"{S25}-23-277891", ""), ("R", "Q224", f"{S25}-24-036201", "; the quarterly dividend of $0.40"),
        ("R", "Q324", f"{S25}-24-139371", ""), ("R", "Q424", f"{S25}-24-200636", ""), ("K", "F2024", f"{S77}-24-000017", ""),
        ("R", "Q125", f"{S25}-24-257224", ""), ("R", "Q225", f"{S25}-25-025114", "; the quarterly dividend of $0.41"),
        ("R", "Q325", f"{S25}-25-119864", ""), ("R", "Q425", f"{S25}-25-179820", ""),
        ("K", "F2025", f"{S77}-25-000111", "; the Q4 FY25 figures it revises"),
        ("R", "Q126", f"{S25}-25-277624", ""), ("R", "Q226", f"{S77}-26-000006", "; the quarterly dividend of $0.42"),
        ("R", "Q326", f"{S77}-26-000075", ""), ("R", "Q426", f"{S77}-26-000106", ""), ("K", "F2026", f"{S77}-26-000132", ""),
        ("R", "Q127", f"{S77}-26-000170", "")]:
    if kind == "R":
        q, y = int(key[1]), int(key[2:])
        nq, ny = q % 4 + 1, y + (q == 4)
        sid = src(nxt(), acc, f"Cisco Q{q} fiscal 20{y} results (8-K exhibit 99.1)",
                  f"the Q{q} FY{y} print{f' and FY20{y}' if q == 4 else ''}; the Q{nq} FY{ny} revenue guide; the FY20{ny} GAAP EPS and revenue guides{extra}")
        R[key] = (sid, path(acc, "EX-99.1__*.rows.txt"), acc)
    else:
        y = int(key[1:])
        sid = src(nxt(), acc, f"Cisco FY{y} 10-K", f"history vintage FY{y} (statements of operations: FY{y - 2}-FY{y}); the 'why'{extra}")
        K[key] = (sid, path(acc, "10-K__*.rows.txt"), acc)

# ── the selected data and the statements of operations of each annual report ─────────────────────────────────────────────────────
STMT = r"(?i)^consolidated statements of operations"
BAL = r"(?i)^(condensed )?consolidated balance sheets"
OV = OLD["history_vintages"][-1]                       # the FY2021 10-K's vintage: each older year from the latest filing that reports it
assert OV["fy_label"] == "FY21"
SEL, ST = {}, {}
LAB = dict(rev=r"Total net sales|Total revenue", gm=r"GROSS MARGIN", rd=r"Research and development", sm=r"Sales and marketing",
           ga=r"General and administrative", oi=r"OPERATING INCOME", pti=r"INCOME BEFORE PROVISION FOR INCOME TAXES",
           tax=r"Provision for income taxes", ni=r"NET INCOME",
           rst=r"Restructuring and other charges", oth=r"Other income \(loss\), net")
for fy in range(2022, 2027):
    p, key = K[f"F{fy}"][1], f"F{fy}"
    v = {k: row(p, r, STMT, n=3) for k, r in LAB.items()}
    ST[key] = {fy - i: {k: x[0][i] for k, x in v.items()} | {"rows": {k: x[1] for k, x in v.items()}} for i in range(3)}
    assert "Selected Financial Data" not in text(p)[0]     # no selected data: the years in its statements of operations
    n = 3
    rev, a = v["rev"]
    eps, b = row(p, r"Diluted", STMT, r"^Net income per share", n=3)
    sh, c = row(p, r"Diluted", STMT, r"^Shares used in per-share calculation", n=3)
    SEL[key] = {fy - i: dict(rev_m=rev[i], eps_net=eps[i], shares_m=sh[i], rows=[a, b, c]) for i in range(n)}
    assert all(ST[key][z]["rev"] == SEL[key][z]["rev_m"] for z in ST[key]), key      # the statements' revenue equals the selected data's
    for z in ST[key]:                                  # no year's operating income, taxes or net income moves between 10-Ks (asserted)
        for j in range(2022, fy):
            assert z not in ST[f"F{j}"] or all(ST[f"F{j}"][z][k] == ST[key][z][k] for k in LAB), (key, z)

# ── FY2018 stays a gap, the distorted year the 2018-2021 generator left out (its words come from the FY2021 vintage) ─────────
EXCL18 = OV["eps_excluded"]["2018"]
assert EXCL18.startswith("GAAP $0.02") and EXCL18.count("(FY2020 10-K)") == 1

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
CL = re.split(r"; (?=FY\d\d (?:has|stays|is)|so has FY)", OV["normalization"])[1:]        # the FY2021 vintage's words on each year, as they stand
CLY = [(int(re.match(r"(?:so has )?FY(\d\d)", s).group(1)) + 2000, s) for s in CL]
assert [y for y, _ in CLY] == [2018, 2013, 2014, 2015, 2016, 2016, 2017, 2021, 2019, 2020, 2021], CLY
SIDOF = {re.search(r"FY\d{4} 10-K", x["title"]).group(0): s for s, x in SOURCES.items() if re.search(r"FY\d{4} 10-K", x["title"])}
LEAD = {2022: "Cisco designs and sells a broad range of technologies that power the Internet."}
LEAD[2023] = LEAD[2022]
LEAD[2024] = LEAD[2025] = "Cisco designs and sells a broad range of technologies that help to power, secure, and draw insights from the Internet."
LEAD[2026] = ("Cisco designs and sells a broad range of technologies including hardware, software, and artificial intelligence (AI) powered digital "
              "infrastructure to power, help secure, and draw insights from the Internet.")
CHAR = {y: "The markets in which we compete are characterized by rapid change, converging technologies, and a migration to networking and "
           "communications solutions that offer relative advantages." for y in range(2022, 2026)}
CHAR[2026] = CHAR[2025][:-1] + ", all of which are factors that pose competitive threats."
SLOWT = ("Weakness in orders from this industry, including as a result of any slowdown in capital expenditures by service providers (which may be more "
         "prevalent during a global economic downturn, or periods of economic, political or regulatory uncertainty), could ")
SLOW = {2022: SLOWT + "have a material adverse effect on our business, operating results, and financial condition.",
        2024: SLOWT + "materially harm our business, operating results, and financial condition.",
        2026: SLOWT + "materially harm our business, results of operations, or financial condition."}
SLOW[2023], SLOW[2025] = SLOW[2022], SLOW[2024]
WEEKS = {2022: "Fiscal 2022 and fiscal 2020 were each 52-week fiscal years, and fiscal 2021 was a 53-week fiscal year.",
         2023: "Fiscal 2023 and fiscal 2022 were each 52-week fiscal years, and fiscal 2021 was a 53-week fiscal year.",
         2024: "Fiscal 2024, fiscal 2023 and fiscal 2022 were each 52-week fiscal years.",
         2025: "Fiscal 2025, fiscal 2024 and fiscal 2023 were each 52-week fiscal years.",
         2026: "Fiscal 2026, fiscal 2025 and fiscal 2024 were each 52-week fiscal years."}
ENDS = {2018: "2018-07-28", 2019: "2019-07-27", 2020: "2020-07-25", 2021: "2021-07-31", 2022: "2022-07-30", 2023: "2023-07-29", 2024: "2024-07-27",
        2025: "2025-07-26", 2026: "2026-07-25"}
# FY2025's listed items besides its restructuring: a tax benefit, and a supplier settlement booked after the Q4 release
TAX25 = ("we recorded a tax benefit of $720 million as a reduction to the provision for income taxes in fiscal 2025 due to this U.S. Tax Court opinion.")
SUP25 = ("As a result of this settlement, we recorded a charge in the fourth quarter of fiscal 2025 of approximately $355 million to product cost of "
         "sales and a corresponding income tax benefit of approximately $82 million.")
SUPERSEDES = "The information in this Annual Report on Form 10-K supersedes the information contained in our earnings release."
CLOUDT = ("The process of developing new technology, including more programmable, flexible and virtual networks, and technology related to other market "
          "transitions— such as {}, and cloud— is complex and uncertain, and if we fail to accurately predict customers’ changing needs and emerging "
          "technological trends our business could be harmed.")
DCS = ("Our data center switching offerings, led by the Nexus 9000 series, provide the foundation for mission critical data centers with high "
       "availability, scalability, and security across traditional data centers and private and public cloud data centers.")
HYB = "We believe we are uniquely positioned to enable successful business outcomes for customers in hybrid and multicloud environments."
CLOUD = {2022: (CLOUDT.format("security, digital transformation and IoT"), HYB), 2023: (CLOUDT.format("security, digital transformation and IoT"), HYB),
         2024: (CLOUDT.format("artificial intelligence, security, observability"), DCS), 2025: (CLOUDT.format("AI, security, observability"), DCS),
         2026: ("Developing new technologies, including more programmable, flexible and virtual networks, and technology related to other market transitions— "
                "such as AI, security, observability, and cloud— is complex and uncertain, and if we fail to deliver on our customers’ changing needs, "
                "including our hyperscaler and other customers’ performance, cost and power efficiency requirements, or accurately predict emerging "
                "technology trends our business could be harmed.",
                "Under our Nexus One strategy, we deliver a unified on-premises and cloud-managed operational experience.")}
# the themes' reading: words no 10-K uses, and its own words where it uses one ('climate change', 'electric vehicles', AI)
ABSENT = ["e-commerce", "streaming", "climate change", "fossil", "electric vehicle", "crypto", "cryptocurrenc", "obesity", "glp-1"]
HAZ = ("global climate change may result in significant natural disasters occurring more frequently {} with greater intensity, such as drought, "
       "wildfires, storms, sea-level rise, {}flooding.")
CLIMATE = {2022: ("a cost of its own", "For example, new laws and regulations in response to climate change could result in increased energy efficiency "
                  "requirements for our products and increased compliance and energy costs."),
           2023: ("a hazard to its own operations", HAZ.format("and/or", "changing precipitation, and ")),
           2026: ("a hazard to its own operations", "Global climate change may increase the frequency or severity of certain natural disasters and related "
                  "disruptions.")}
CLIMATE[2024] = CLIMATE[2025] = CLIMATE[2023]
VEHICLE = {2024: "First, we provide the underlying network connectivity for our customers, whether they are connecting traditional branch offices, data "
                 "centers, smart grids, video devices, electric vehicles, or other devices."}
AI = {2022: "Artificial intelligence (AI) and machine learning capabilities are embedded across the Webex portfolio, providing collaboration experiences that "
            "integrate people insights, relationship and audio intelligence to help improve productivity.",
      2023: "We are continuing to incorporate Artificial Intelligence (AI) and Machine Learning (ML) across our portfolio to enable further innovation and to "
            "empower our customers to drive increased productivity and better user experiences.",
      2024: "We provide network infrastructure to power AI training and inference workloads for both webscalers and enterprises.",
      2025: "We provide network infrastructure to power AI training and inference workloads for both webscale providers and enterprises.",
      2026: "We are incorporating AI into our product portfolios across networking, security, collaboration and observability, as well as integrating our "
            "products more tightly together into a platform."}
CATS = {2022: "Our products and technologies are grouped into the following categories: Secure, Agile Networks; Internet for the Future; Collaboration; "
              "End-to-End Security; Optimized Application Experiences; and Other Products.",
        2024: "Our products and technologies are grouped into the following categories: Networking, Security, Collaboration and Observability."}
CATS[2023], CATS[2025], CATS[2026] = CATS[2022], CATS[2024], CATS[2024]
LINE = {y: ("networking equipment maker: secure, agile networks (switching, routing, wireless and servers), internet for the future, collaboration, security "
            "and other products, and services" if y < 2024 else
            "networking equipment maker: networking (switching, routing, wireless and servers), security, collaboration and observability products, and "
            "services") for y in range(2022, 2027)}
BOARD = ("our Board of Directors declared a quarterly dividend of ${:.2f} per common share to be paid on October {}, {}, to all stockholders of record as of "
         "the close of business on October {}, {}.")
RATE = {2022: (0.38, 26, 5), 2023: (0.39, 25, 4), 2024: (0.40, 23, 2), 2025: (0.41, 22, 3), 2026: (0.42, 21, 2)}


def vintage(fy):
    sid, p, acc = K[f"F{fy}"]
    years = list(range(fy - 9, fy + 1))                    # ten fiscal years
    ks = [f"F{z}" for z in range(fy, 2021, -1)]
    eps, esrc, rev, rsrc, shs, ssrc, rows_ = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        k = next((k for k in ks if y in SEL[k]), None)
        if k:
            d = SEL[k][y]
            eps[y], rev[y], shs[y], rows_[y] = d["eps_net"], round(d["rev_m"] / 1000, 6), d["shares_m"], d["rows"]
            esrc[y] = rsrc[y] = ssrc[y] = K[k][0]
            if str(y) in OV["eps_normalized"]:             # no 10-K of the range changes a figure of an earlier year (asserted)
                assert (OV["eps_normalized"][str(y)], OV["revenue_usd_b"][str(y)], OV["diluted_shares_m"][str(y)]) == (eps[y], rev[y], shs[y]), y
            for j in range(2022, fy):
                assert y not in SEL[f"F{j}"] or all(SEL[f"F{j}"][y][q] == d[q] for q in ("rev_m", "eps_net", "shares_m")), (fy, j, y)
        else:
            eps[y], esrc[y] = OV["eps_normalized"].get(str(y)), OV["eps_sources"][str(y)]
            assert (eps[y] is None) == (y == 2018), y
            rev[y], rsrc[y] = OV["revenue_usd_b"][str(y)], OV["revenue_sources"][str(y)]
            shs[y], ssrc[y] = OV["diluted_shares_m"][str(y)], OV["shares_sources"][str(y)]
            rows_[y] = OV["eps_rows"][str(y)]
    doc = {s: re.search(r"FY(\d{4}) 10-K", SOURCES[s]["title"]).group(0) for s in set(esrc.values())}
    kept = [y for y in years if y != 2018]
    q = [quote(p, LEAD[fy]), quote(p, CHAR[fy]), quote(p, SLOW[fy])]
    quote(p, "Cisco common stock is traded on the Nasdaq Global Select Market under the symbol CSCO.")
    quote(p, "is the 52 or 53 weeks ending on the last Saturday in July.")
    quote(p, WEEKS[fy])
    assert not re.search(r"(?i)cyclical", text(p)[0]), fy   # no Cisco 10-K read calls its own business cyclical (asserted)
    used = {"climate change"} | ({"electric vehicle"} if fy in VEHICLE else set()) | ({"crypto"} if fy >= 2025 else set())
    if fy >= 2025:                                         # 'crypto' only inside 'cryptography' and the like (asserted)
        assert not re.search(r"(?i)crypto(?!graph)", text(p)[0]), fy
    absent = [w for w in ABSENT if w not in used]
    quote(p, CATS[fy])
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
    rate, paid, held = RATE[fy]
    assert len(re.findall(r"declared a quarterly dividend of \$[\d.]+", text(p)[0])) == len(re.findall(rf"declared a quarterly dividend of \${rate:.2f}", text(p)[0])) > 0
    note = f"4 x the ${rate:.2f} quarterly dividend: '{quote(p, BOARD.format(rate, paid, fy, held, fy))}' ({dn})"
    divd = dict(dividend_annual=round(rate * 4, 2), dividend_note=note, cash_return_text=f"a ${rate:.2f} quarterly dividend ({dn})")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it: " +
            ", ".join(f"FY{y % 100:02d} {doc[esrc[y]]}" for y in kept) +
            "; the releases' non-GAAP EPS removes share-based compensation and the amortization of acquisition-related intangible assets, which "
            "recur (not used: the AVGO and PFE rule), and no EPS excluding only one-offs is published")
    norm += f"; FY18 is excluded (a distorted year): {EXCL18}"
    extra = set()
    for y, s in CLY[1:]:                                   # the FY2021 vintage's words on the years still in the ten
        if y in years:
            if s.startswith("so has FY21") and 2016 not in years:
                s = s.replace("so has FY21", "FY21 has 53 weeks")
            norm += "; " + s
            extra |= {SIDOF[x] for x in re.findall(r"FY\d{4} 10-K", s)}
    for y in range(2022, fy + 1):                          # each later year's listed items, from its own 10-K, each under a tenth of it
        z, own, pk = ST[f"F{y}"][y], f"FY{y} 10-K", K[f"F{y}"][1]
        it = f"restructuring and other charges of {m0(z['rst'])}"
        assert z["rst"] < z["pti"] / 10
        if y == 2025:
            assert 720 < z["ni"] / 10 and 355 < z["pti"] / 10
            it += f", '{quote(pk, TAX25)}' and '{quote(pk, SUP25)}'"
        if y == 2026:
            assert z["oth"] < z["pti"] / 10
            it += f" and other income, net, of {m0(z['oth'])} (mostly gains on its investments)"
        norm += f"; FY{y % 100} stays as published: {it} ({own}), " + ("each " if y >= 2025 else "") + "under a tenth of " + (
            "its pre-tax income" if y != 2025 else "the year")
        extra.add(K[f"F{y}"][0])
    rows = d["rows"]
    srcs = set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()) | {sid} | extra
    tw = {"doc": dn, "absent": absent, "climate": quote(p, CLIMATE[fy][1]), "ai": quote(p, AI[fy])}
    if fy > 2022:                                          # the builder's own words before that: a cost of its own
        tw["climate_lead"] = CLIMATE[fy][0]
    if fy in VEHICLE:
        tw["vehicle"] = quote(p, VEHICLE[fy])
    return {
        "published": SOURCES[sid]["published"], "sources": sorted(srcs, key=sidn),
        "fy_label": FY, "kind": "DURABLE", "why": why,
        "eps_normalized": {str(y): eps[y] for y in kept}, "eps_sources": {str(y): esrc[y] for y in years},
        "eps_published": {str(y): SOURCES[esrc[y]]["published"] for y in years},
        "eps_excluded": {"2018": EXCL18}, "eps_first_excluded": {},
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
        **divd, "business_line": LINE[fy], "groups": groups,
        "groups_basis": f"{FY} revenue by geography, the company's three segments ({dn})",
        "company": "Cisco Systems, Inc.", "exchange": "Nasdaq Global Select Market", "pe_window_start": None,
        "rows": [rows[k] for k in ("rev", "gm", "oi", "pti", "tax", "ni")] + [rf, rg],
        "cloud": {"doc": dn, "change": quote(p, CLOUD[fy][0]), "offering": quote(p, CLOUD[fy][1])},
        # the themes' reading: the terms this 10-K does not use (asserted) and its own words on climate change, AI and, in FY2024, electric vehicles
        "theme_words": tw}


NEWV = [vintage(y) for y in range(2022, 2027)]
VFY = {y: v for y, v in zip(range(2022, 2027), NEWV)}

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
    m = re.search(r"((For the \w+ quarter of fiscal \d{4}, )?Cisco )?repurchased approximately \d+ million shares of common stock under (?:its|our) stock "
                  r"repurchase program at an average price of \$[\d.]+ per share for an aggregate purchase price of \$[\d.]+ (b|m)illion", text(p)[0])
    assert m, key
    buy = f"'{quote(p, m.group(0))}'"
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
        assert (SEL[f"F{fy}"][fy]["eps_net"], vk["diluted_shares_m"][y], vk["revenue_usd_b"][y], vk["prev_fy_op_margin"], vk["tax_rate"]) == (
            v["eps"][2], v["shares"][2], round(v["sales"][2] / 1000, 6), pr["fy_actual"]["op_margin"], pr["fy_actual"]["tax_rate"]) or fy == 2025, fy
        if fy == 2025:                     # the FY2025 10-K revises the release: a supplier settlement reached after it, in product cost of sales
            ks, kp, z = K["F2025"][0], K["F2025"][1], ST["F2025"][2025]
            assert (z["rev"], z["rd"], z["sm"], z["ga"]) == tuple(v[k][2] for k in ("sales", "rd", "sm", "ga"))
            gp, op, ni = (v[a][0] - (v[a][2] - z[b]) for a, b in (("gp", "gm"), ("op", "oi"), ("ni", "ni")))      # the year's change is the quarter's
            assert v["gp"][2] - z["gm"] == v["op"][2] - z["oi"] == 355 and gp > op > ni
            rg, ro = gp / raw["sales_m"] * 100, op / raw["sales_m"] * 100
            row10, inv10 = row(kp, r"Inventories", r"(?i)^consolidated balance sheets", n=2)
            i10, isg = row10[0], pctu(ip[0], row10[0])
            assert (row10[1], inv[0], i10) == (ip[0], 3095, 3164), inv10        # the 10-K's year-end inventories differ from the release's too
            pr["restated"] = [{
                "published": SOURCES[ks]["published"], "sources": [ks], "raw": {"gross_profit_m": gp, "op_income_m": op, "inventory_m": i10}, "gross_margin": r2(rg),
                "gross_margin_bp": r1((rg - gm0) * 100), "op_margin": r2(ro), "op_margin_bp": r1((ro - om0) * 100), "eps_q": r2(ni / v["shares"][0]),
                "inventory_b": round(i10 / 1000, 4), "inventory_pct": r1(isg), "inventory_gap_pp": r1(isg - sg), "rows": [inv10],
                "inventory_note": f"inventories {m0(i10)} ({period_end}; {m0(inv[0])} in the release) vs {m0(ip[0])} a year earlier (the FY2025 10-K)",
                "note": f"the FY2025 10-K revises the release: '{quote(kp, SUPERSEDES)}' '{quote(kp, SUP25)}' So the quarter's gross margin is {m0(gp)} "
                        f"({m0(v['gp'][0])} in the release) and its operating income {m0(op)} ({m0(v['op'][0])}), the release's figures less the change in "
                        f"the year's; diluted EPS {usd(r2(ni / v['shares'][0]))} is net income of {m0(ni)} over the release's {v['shares'][0]:,.0f}M shares"}]
    assert dt.date.fromisoformat(period_end).weekday() == 5, quarter
    end = dt.date.fromisoformat(period_end)
    assert f"{end:%B} {end.day}, {end.year}" in text(p)[0], (quarter, period_end)
    PR.append(pr)


def n(label, quote_, tail=""):
    return (label, quote_, tail)


RST = "Restructuring and other charges | {}"
qtr("Q222", "Q2 FY22", 2022, 2, "2022-01-29", "Feb 16", "Q221", "Q122", "Q3 FY22 print (May)")
qtr("Q322", "Q3 FY22", 2022, 3, "2022-04-30", "May 18", "Q321", "Q222", "Q4 FY22 print (August)",
    n("a week fewer, as published: ", "The third quarter of fiscal 2022 had 13 weeks compared with 14 weeks in the third quarter of fiscal 2021. The total "
      "additional revenue associated with the extra week in the third quarter of fiscal 2021 was approximately 3% of revenue growth."))
qtr("Q422", "Q4 FY22", 2022, 4, "2022-07-30", "Aug 17", "Q421", "Q322", "Q1 FY23 print (November)")
qtr("Q123", "Q1 FY23", 2023, 1, "2022-10-29", "Nov 16", "Q122", "Q422", "Q2 FY23 print (February)")
qtr("Q223", "Q2 FY23", 2023, 2, "2023-01-28", "Feb 15", "Q222", "Q123", "Q3 FY23 print (May)",
    n("restructuring and other charges of $243M stay in operating expenses", RST.format("243 | 3 | 241 | 8")))
qtr("Q323", "Q3 FY23", 2023, 3, "2023-04-29", "May 17", "Q322", "Q223", "Q4 FY23 print (August)")
qtr("Q423", "Q4 FY23", 2023, 4, "2023-07-29", "Aug 16", "Q422", "Q323", "Q1 FY24 print (November)")
qtr("Q124", "Q1 FY24", 2024, 1, "2023-10-28", "Nov 15", "Q123", "Q423", "Q2 FY24 print (February)")
qtr("Q224", "Q2 FY24", 2024, 2, "2024-01-27", "Feb 14", "Q223", "Q124", "Q3 FY24 print (May)")
qtr("Q324", "Q3 FY24", 2024, 3, "2024-04-27", "May 15", "Q323", "Q224", "Q4 FY24 print (August)",
    n("an acquisition, as published: ", "Cisco completed the acquisition of Splunk Inc. (“Splunk”) in the third quarter of fiscal 2024. Splunk contributed $413 "
      "million of total revenue for the third quarter of fiscal 2024."),
    n("restructuring and other charges of $542M stay in operating expenses", RST.format("542 | 87 | 677 | 328")))
qtr("Q424", "Q4 FY24", 2024, 4, "2024-07-27", "Aug 14", "Q423", "Q324", "Q1 FY25 print (November)",
    n("an acquisition, as published: ", "Splunk contributed approximately $960 million of total revenue for the fourth quarter of fiscal 2024."))
qtr("Q125", "Q1 FY25", 2025, 1, "2024-10-26", "Nov 13", "Q124", "Q424", "Q2 FY25 print (February)",
    n("an acquisition, as published: ", "Excluding the contribution from Splunk, total revenue was down 14%."),
    n("the benefit stays in the quarter: ", "Q1 FY 2025 GAAP results include a tax benefit of $720 million due to a recent U.S. Tax Court decision regarding the "
      "U.S. taxation of deemed foreign dividends in the transition year of the Tax Cuts and Jobs Act.", " (no EPS excluding only it is published)"),
    n("restructuring and other charges of $665M stay in operating expenses", RST.format("665 | 123")))
qtr("Q225", "Q2 FY25", 2025, 2, "2025-01-25", "Feb 12", "Q224", "Q125", "Q3 FY25 print (May)",
    n("an acquisition, as published: ", "Excluding the contribution from Splunk, total revenue was down 1%."))
qtr("Q325", "Q3 FY25", 2025, 3, "2025-04-26", "May 14", "Q324", "Q225", "Q4 FY25 print (August)")
qtr("Q425", "Q4 FY25", 2025, 4, "2025-07-26", "Aug 13", "Q424", "Q325", "Q1 FY26 print (November)")
qtr("Q126", "Q1 FY26", 2026, 1, "2025-10-25", "Nov 12", "Q125", "Q425", "Q2 FY26 print (February)")
qtr("Q226", "Q2 FY26", 2026, 2, "2026-01-24", "Feb 11", "Q225", "Q126", "Q3 FY26 print (May)")
qtr("Q326", "Q3 FY26", 2026, 3, "2026-04-25", "May 13", "Q325", "Q226", "Q4 FY26 print (August)")
qtr("Q426", "Q4 FY26", 2026, 4, "2026-07-25", "Aug 12", "Q425", "Q326", "Q1 FY27 print (November)",
    n("restructuring and other charges of $511M stay in operating expenses", RST.format("511 | 35 | 693 | 744")),
    n("other income, net, of $822M stays in the quarter's EPS", "Other income (loss), net | 822 | 53 | 1,245 | (68)", " (no EPS excluding only it is published)"))
qtr("Q127", "Q1 FY27", 2027, 1, "2026-10-24", "Nov 12", "Q126", "Q426", "Q2 FY27 print (February)")

# ── guides: each release's own range for the next quarter's revenue growth (method r2's next-quarter guide); the table's non-GAAP margins and
# EPS, and the quarter's GAAP EPS, display only. From the Q4 FY21 release a second table guides the fiscal year: GAAP EPS (the current-FY
# EPS, its midpoint) and revenue growth (the segment bridge's year, r2's table) ───────────────────────────────────────────────
BASIS = {"Q222": ["The third quarter of fiscal 2021 included an extra week."],      # what a range compares or includes, in the release's own words
         "Q324": ["Our Q4 FY 2024 guidance includes $950 million to $1 billion in revenue from Splunk and a negative impact to non-GAAP EPS of approximately "
                  "($0.03) as the interest impact from financing the acquisition more than offsets the operating benefit."]}
FYBASIS = {"Q322": "Our fiscal 2022 has 52 weeks compared with 53 weeks in fiscal 2021 which is reflected in the guidance."}
NUM = r"(\()?(\d+(?:\.\d+)?)\)?%"


def rng_of(rng):
    """The percent form: '3% - 5% growth Y/Y', '(1.5)% - (3.5)% decline Y/Y', '0% - (2)% decline Y/Y' -> [low, high]."""
    v = sorted((-1 if a else 1) * float(b) + 0.0 for a, b in re.findall(NUM, rng))
    assert len(v) == 2 and ((max(v) <= 0 and "decline" in rng) or (min(v) >= 0 and "growth" in rng)), rng
    return v


def dollars(rng, base_m):
    """The dollar form, '$14.5 billion - $14.7 billion' (the Q4 FY24 release leaves out the first '$'): ([low, high] in $bn, the growth on
    the reported year-ago figure, to a decimal)."""
    m = re.fullmatch(r"\$?([\d.]+) billion - \$([\d.]+) billion", rng)
    lo, hi = float(m.group(1)), float(m.group(2))
    assert 0 < lo <= hi
    return [lo, hi], [r1(pctu(base_m, x * 1000)) for x in (lo, hi)]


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
    starts = [k for k, ln in enumerate(lines) if re.search(r"(expects to achieve|estimates) the following results for", ln)]
    assert len(starts) == 2, key
    tab = table(p, starts[0])
    label, rng = tab[0][0], tab[0][1]
    nq, ny = x["q"] % 4 + 1, x["fy"] + (x["q"] == 4)
    nth = ("first", "second", "third", "fourth")[nq - 1]
    assert re.search(rf"the following results for the {nth} quarter of fiscal {ny}\b", lines[starts[0]]), key
    gaap = quote(p, re.search(rf"Cisco estimates that GAAP EPS will be \$[\d.]+ to \$[\d.]+ (in|for) the {nth} quarter of fiscal {ny}", t).group(0))
    assert [c[0] for c in tab[1:] if "tax" not in c[0]] == [f"Non-GAAP {w} margin{'' if x['published'] >= '2024-08-01' else ' rate'}" for w in ("gross", "operating")] + ["Non-GAAP EPS"], tab
    g = {"fy": ny, "published": x["published"], "source": sid, "doc": f"{x['quarter']} release", "quarter": f"Q{nq} FY{ny % 100:02d}",
         "words": f"{label}: {rng}", "yoy_pct": None, "row": " | ".join(tab[0]),
         "display": "; ".join(f"{c[0]} {c[1]}" for c in tab[1:] if "tax" not in c[0]) + f"; '{gaap}'"}
    if "billion" in rng:                   # (from August 2023) a dollar range, read on the year-ago quarter as its own release reports it
        ago = next(y for y in OLD["prints"] + PR if (y["q"], y["fy"]) == (nq, ny - 1))
        g["usd_b"], g["yoy_pct"] = dollars(rng, ago["raw"]["sales_m"])
        g["year_ago_m"] = ago["raw"]["sales_m"]
    else:
        g["yoy_pct"] = rng_of(rng)
    if key in BASIS:
        g["basis"] = " ".join(quote(p, s) for s in BASIS[key])
    G.append(g)
    if len(starts) == 2:                   # the fiscal year's table
        assert re.search(rf"the following results for fiscal {x['fy'] + (x['q'] == 4)}\b", lines[starts[1]]), key
        yt = table(p, starts[1])
        fy = x["fy"] + (x["q"] == 4)
        assert [c[0] for c in yt] == ["Revenue", "Non-GAAP EPS"], yt
        m = re.search(rf"Cisco estimates that GAAP EPS will be \$([\d.]+) to \$([\d.]+) for fiscal {fy}\.", t)
        lo, hi = float(m.group(1)), float(m.group(2))
        fg = {"fy": fy, "published": x["published"], "source": sid, "doc": f"{x['quarter']} release", "eps_range": [lo, hi],
              "eps_center": round((lo + hi) / 2, 4), "eps_quote": quote(p, m.group(0)), "revenue_row": " | ".join(yt[0]),
              "revenue_yoy_pct": None, "display": f"{yt[1][0]} {yt[1][1]}"}
        if "billion" in yt[0][1]:
            base = next(v for y, v in [(y, ST[k][y]["rev"]) for k in ST for y in ST[k]] if y == fy - 1)
            fg["revenue_usd_b"], fg["revenue_yoy_pct"] = dollars(yt[0][1], base)
            fg["year_ago_m"] = base
        else:
            fg["revenue_yoy_pct"] = rng_of(yt[0][1])
        if key in FYBASIS:
            fg["display"] += f"; '{quote(p, FYBASIS[key])}'"
        FG.append(fg)
assert [g["fy"] for g in FG] == [2022] * 2 + [2023] * 4 + [2024] * 4 + [2025] * 4 + [2026] * 4 + [2027] * 2

# ── dividends: the quarterly rate, from the first filing that states it (the INTC rule) ──
DV = []
for key, rate, w in [
        ("Q222", 0.38, "a 1-cent increase or up 3% over the previous quarter’s dividend, to be paid on April 27, 2022"),
        ("Q223", 0.39, "a 1-cent increase or up 3%, over the previous quarter’s dividend, to be paid on April 26, 2023"),
        ("Q224", 0.40, "a 1-cent increase or up 3%, over the previous quarter’s dividend, to be paid on April 24, 2024"),
        ("Q225", 0.41, "a 1-cent increase or up 3% over the previous quarter’s dividend, to be paid on April 23, 2025"),
        ("Q226", 0.42, "a 1-cent increase or up 2% over the previous quarter's dividend, to be paid on April 22, 2026")]:
    sid, p, acc = R[key]
    doc = f"Q2 FY{key[2:]} release"
    s = f"Cisco has declared a quarterly dividend of ${rate:.2f} per common share, {w}"
    DV.append({"published": pub(acc)[0], "source": sid, "quarterly": rate, "doc": doc,
               "note": f"4 x the ${rate:.2f} quarterly dividend: '{quote(p, s)}' ({doc})"})
for x in PR:                               # every rate another release states is the one already standing (asserted)
    key = x["quarter"].replace(" FY", "")
    said = {float(v) for v in re.findall(r"declared a quarterly dividend of \$([\d.]+\d)", text(R[key][1])[0])}
    assert said <= {[d["quarterly"] for d in OLD["dividends"][-1:] + DV if d["published"] <= x["published"]][-1]}, (key, said)

facts["_doc"] = ("Dated fact sheet for the CSCO retrospectives (retro/README.md, 'CSCO'), generated by retro/generators/csco/gen_csco.py "
                 "(2008-2009), gen_csco_1013.py (2010-2013), gen_csco_1417.py (2014-2017), gen_csco_1821.py (2018-2021) and gen_csco_2226.py (2022-2026) "
                 "from Cisco's own filings. "
                 "Every value carries a source id and its publication date; the builder reads nothing published after AS_OF.")
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: sidn(kv[0])))
facts["history_vintages"] += NEWV
facts["prints"] += PR
facts["guides"] += G
facts["fy_guides"] += FG
facts["dividends"] += DV
for k, x in OLD.items():                   # every earlier fact unchanged
    if k == "sources":
        assert all(facts[k][s] == x[s] for s in x)
    elif isinstance(x, list):
        assert facts[k][:len(x)] == x, k
    elif k != "_doc":
        assert facts[k] == x, k
for k in ("history_vintages", "prints", "guides", "fy_guides", "dividends"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "CSCO.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
chk = A.checklist or os.path.join(SP, "checklist_csco_2226.json")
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
