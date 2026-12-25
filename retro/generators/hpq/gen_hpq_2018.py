#!/usr/bin/env python3
"""Extend retro/facts/HPQ.json to 2018-2021 from the company's own filings (edgar.py's converted documents).

Reads the committed 2008-2017 sheet (--facts-in, as gen_hpq_2014.py writes it), keeps every earlier fact unchanged (asserted at the end) and
appends this range's sources (HQ111 on), history vintages (the FY2018-FY2021 10-Ks), prints (Q1 FY18 to Q4 FY21), guides (one of them the
fiscal 2020 outlook withdrawn), notes and dividend rates. Every raw figure is read from its own filing's labelled row (the row text is kept in
the fact and written to the verbatim checklist); guided figures are read out of the quoted sentence by pattern; every rate, margin and change is
computed, never typed; every quotation is asserted word for word in its own filing. Only filings accepted on or before 2021-12-31 are read. The
downloads:

    python3 retro/tools/edgar.py index 47217 <dir>
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 2017-11-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 retro/tools/edgar.py fetch 47217 <dir> --from 2019-12-20 --to 2020-04-07 --forms DEFA14A "SC 14D9" "SC 14D9/A"

    git show df04615974:retro/facts/HPQ.json > <dir>/hpq_0817.json
    python3 -I retro/generators/hpq/gen_hpq_2018.py --filings <dir> --facts-in <dir>/hpq_0817.json [--out retro/facts/HPQ.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hpq_2018.json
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
CUT = "2021-12-31"
CIK = 47217
with open(A.facts_in, encoding="utf-8") as fh:
    OLD = json.load(fh)
facts = copy.deepcopy(OLD)
assert (len(OLD["sources"]), len(OLD["history_vintages"]), len(OLD["prints"]), len(OLD["guides"]), len(OLD["fy_guides"]), len(OLD["notes"])) == (
    110, 13, 42, 22, 53, 44)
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
n = 111
E1 = "EX-99.1__*"
REL = lambda q, fy: f"HP Inc. Q{q} fiscal {fy} results (8-K exhibit 99.1)"
for key, acc, pat, title, sup in [
        ("Q118", "0000047217-18-000004", E1, REL(1, 2018), "the Q1 FY18 print and the FY2018 outlook"),
        ("Q218", "0000047217-18-000020", E1, REL(2, 2018), "the Q2 FY18 print and the FY2018 outlook"),
        ("BB18", "0000047217-18-000029", "8-K__*", "HP Inc. 8-K of June 2018 on its share repurchase authorization", "the authorization (display)"),
        ("Q318", "0000047217-18-000038", E1, REL(3, 2018), "the Q3 FY18 print and the FY2018 outlook"),
        ("SAM18", "0001193125-18-292030", E1, "HP Inc. 8-K of October 2018: fiscal 2019 outlook and dividend", "the FY2019 outlook; the $0.1602 quarterly dividend"),
        ("Q418", "0000047217-18-000048", E1, REL(4, 2018), "the Q4 FY18 print, FY2018 and the FY2019 outlook"),
        ("K18", "0000047217-18-000052", "10-K__*", "HP Inc. FY2018 10-K", "history vintage FY2018 (selected data: FY2014-FY2018); the 'why'"),
        ("Q119", "0000047217-19-000011", E1, REL(1, 2019), "the Q1 FY19 print and the FY2019 outlook"),
        ("Q219", "0000047217-19-000025", E1, REL(2, 2019), "the Q2 FY19 print and the FY2019 outlook"),
        ("Q319", "0000047217-19-000044", E1, REL(3, 2019), "the Q3 FY19 print and the FY2019 outlook"),
        ("SAM19", "0000047217-19-000052", E1, "HP Inc. 8-K of October 2019: fiscal 2020 outlook, dividend and restructuring plan",
         "the FY2020 outlook; the $0.1762 quarterly dividend"),
        ("TMA", "0000047217-19-000054", "8-K__*", "HP Inc. 8-K on the end of its tax matters agreement with Hewlett Packard Enterprise", "the payments (display)"),
        ("Q419", "0000047217-19-000061", E1, REL(4, 2019), "the Q4 FY19 print, FY2019 and the FY2020 outlook"),
        ("K19", "0000047217-19-000071", "10-K__*", "HP Inc. FY2019 10-K", "history vintage FY2019 (selected data: FY2015-FY2019); the 'why'; the proposal of Xerox (display)"),
        ("NOM", "0000930413-20-000138", "DEFA14A__*", "HP Inc. statement on the nominations by Xerox (DEFA14A)", "the proposal rejected (display)"),
        ("RIGHTS", "0000930413-20-000467", "8-K__*", "HP Inc. 8-K on its shareholder rights plan", "the terms (display)"),
        ("Q120", "0000047217-20-000004", "EX-99__*", REL(1, 2020), "the Q1 FY20 print and the FY2020 outlook"),
        ("PLAN", "0001140361-20-003924", E1, "HP Inc. 8-K on its strategic and financial value creation plan", "the repurchase authorization and the fiscal 2022 target (display)"),
        ("OFFER", "0001140361-20-004535", "DEFA14A__*", "HP Inc. statement on the exchange offer by Xerox (DEFA14A)", "the offer commenced (display)"),
        ("REJ", "0001140361-20-004886", "EX-99.(A)(1)__*", "HP Inc. release rejecting the exchange offer by Xerox (Schedule 14D-9 exhibit)", "the recommendation (display)"),
        ("MAR20", "0001140361-20-007086", "8-K__*", "HP Inc. 8-K of March 2020 on its guidance", "no comment on the outlook (display)"),
        ("TERM", "0001140361-20-008112", "SC 14D9_A__*", "HP Inc. Schedule 14D-9, amendment 4", "the offer terminated (display)"),
        ("Q220", "0000047217-20-000012", E1, REL(2, 2020), "the Q2 FY20 print; no outlook for FY2020"),
        ("RTEND", "0001140361-20-014890", "8-K__*", "HP Inc. 8-K on the end of its shareholder rights plan", "the end of the rights (display)"),
        ("Q320", "0000047217-20-000027", E1, REL(3, 2020), "the Q3 FY20 print and the FY2020 outlook"),
        ("Q420", "0000047217-20-000039", E1, REL(4, 2020), "the Q4 FY20 print and FY2020; the $0.1938 quarterly dividend"),
        ("K20", "0000047217-20-000045", "10-K__*", "HP Inc. FY2020 10-K", "history vintage FY2020 (selected data: FY2016-FY2020); the 'why'"),
        ("Q121", "0000047217-21-000003", E1, REL(1, 2021), "the Q1 FY21 print and the FY2021 outlook"),
        ("Q221", "0000047217-21-000024", E1, REL(2, 2021), "the Q2 FY21 print and the FY2021 outlook"),
        ("Q321", "0000047217-21-000043", E1, REL(3, 2021), "the Q3 FY21 print and the FY2021 outlook"),
        ("SAM21", "0001140361-21-035009", E1, "HP Inc. 8-K of October 2021: fiscal 2022 outlook and dividend", "the FY2022 outlook; the $0.25 quarterly dividend"),
        ("Q421", "0000047217-21-000055", E1, REL(4, 2021), "the Q4 FY21 print, FY2021 and the FY2022 outlook"),
        ("K21", "0000047217-21-000060", "10-K__*", "HP Inc. FY2021 10-K", "history vintage FY2021 (statements: FY2019-FY2021); the 'why'")]:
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
        ("SAM18", 0.1602, "which would result in a quarterly dividend of $0.1602 per share."),
        ("SAM19", 0.1762, "which would result in a quarterly dividend of $0.1762 per share."),
        ("Q420", 0.1938, "which would result in a quarterly dividend of $0.1938 per share."),
        ("SAM21", 0.25, "This will result in an annual cash dividend amount of $1.00 per share")]:
    doc = f"8-K of {SOURCES[D[key][0]]['filed'][9:19]}"
    stated = float(re.search(r"\$(\d\.\d+)", w)[1])
    assert (stated / 4 if "annual" in w else stated) == rate
    lead = f"${stated:.2f} a year, a quarter of it each quarter" if "annual" in w else f"4 x ${rate:g}"
    DV.append({"published": sidday(key), "source": D[key][0], "quarterly": rate, "doc": doc, "note": f"{lead}: '{quote(P8(key), w)}' ({doc})"})

# ── the history vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────
NUM5 = r" \| [\d,()]+ \| [\d,()]+ \| [\d,()]+ \| [\d,()]+ \| [\d,()]+$"
SELA = r"^Net revenue" + NUM5
STMT = (r"(?i)^Consolidated Statements of Earnings$", r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$")
WPS = r"(?i)^Weighted[- ]average shares used to compute net earnings"
COMPQ = "are characterized by strong competition among major corporations with long-established positions and a large number of new and rapidly growing firms."
SEGS3 = ("Personal Systems", "Printing", "Corporate Investments")
ECON = {"K18": r"Recent economic weakness and uncertainty[^.]* have resulted, and may result in the future[^.]*\.",
        "K19": r"Recent economic weakness and uncertainty[^.]* have resulted, and may result in the future[^.]*\.",
        "K20": r"The COVID-19 pandemic is adversely impacting, and is expected to continue to adversely impact, our operations and financial performance\.",
        "K21": r"The COVID-19 pandemic, including its resurgence in key markets, has impacted, and could adversely impact, our operations and financial performance\."}
TENK_OF = {"HQ72": "FY2013 10-K", "HQ81": "FY2014 10-K", "HQ96": "8-K of 2016-04-27", "HQ103": "FY2016 10-K", "HQ110": "FY2017 10-K",
           D["K18"][0]: "FY2018 10-K", D["K19"][0]: "FY2019 10-K", D["K20"][0]: "FY2020 10-K", D["K21"][0]: "FY2021 10-K"}
assert all(TENK_OF[k].split()[0] in OLD["sources"][k]["title"] for k in ("HQ72", "HQ81", "HQ103", "HQ110")) and "discontinued" in OLD["sources"]["HQ96"]["title"]
VDOC = {"K18": 2018, "K19": 2019, "K20": 2020, "K21": 2021}


def years5(p, fy):
    """The five-year table (the FY2018-FY2020 10-Ks): net revenue and diluted EPS from continuing operations of fy-4 .. fy."""
    rev, a = row(p, r"Net revenue", SELA, n=5)
    eps, b = row(p, r"Continuing operations", SELA, r"^Diluted$", n=5)
    return {fy - i: dict(rev_m=rev[i], eps=eps[i], rows=[a, b]) for i in range(5)}


def statements(p, fy):
    """The three-year statement of earnings: revenue, cost of revenue, operating and pre-tax earnings, tax, earnings and diluted shares."""
    one = lambda r, after=None: row(p, r, STMT, after, n=3)
    v, rows = {}, {}
    for k, r in dict(rev=r"Net revenue", cos=r"Cost of revenue", oi=r"Earnings from (continuing )?operations", pti=r"Earnings (from continuing operations )?before taxes",
                     tax=r"(?i).*(provision for|benefit from).* taxes", ni=r"Net earnings( from continuing operations)?").items():
        v[k], ln = one(r, r"before taxes \|" if k == "ni" else None)
        rows[k] = [ln]
    v["sh"], ln = one(r"Diluted", WPS)
    rows["sh"] = [ln]
    assert v["tax"] == [b - a for a, b in zip(v["pti"], v["ni"])], fy           # these filings print a charge in brackets
    v["tax"] = [-x for x in v["tax"]]                                          # a charge is positive in the sheet
    return {fy - i: {k: x[i] for k, x in v.items()} | {"rows": rows} for i in range(3)}


SEL, ST = {}, {}
for key, y in VDOC.items():
    p = E(key)
    ST[key] = statements(p, y)
    if key != "K21":
        SEL[key] = years5(p, y)
    else:                                      # no five-year table any more: the three years of its statements
        assert not re.search(SELA, "\n".join(text(p)[2]), re.M)
        SEL[key] = {}
        for z, d in ST[key].items():
            e, ln = row(p, r"Diluted", STMT, r"(?i)^Net earnings per share", n=3)
            SEL[key][z] = dict(rev_m=d["rev"], eps=e[y - z], rows=[d["rows"]["rev"][0], ln])
    for z, d in ST[key].items():
        assert d["rev"] == SEL[key][z]["rev_m"] and abs(d["ni"] / d["sh"] - SEL[key][z]["eps"]) < 0.0051, (key, z)
for a, b in (("K18", "K19"), ("K19", "K20"), ("K20", "K21")):                  # no 10-K of the range restates revenue or EPS of an earlier year
    assert all(SEL[a][y][k] == SEL[b][y][k] for y in SEL[a] if y in SEL[b] for k in ("rev_m", "eps"))
NEWV = []


def one_off(key, fy, own_ni):
    """A year's listed one-off items: the charges net of taxes in the selected data (the FY2018 and FY2019 10-Ks) or before taxes in the Q4 release's
    reconciliation (amortization of intangible assets included either way), and the benefits net of what the filings book against them."""
    p, q = E(key), E(f"Q4{fy - 2000}")
    full = lambda r: row(q, r, r"^Twelve months ended|^Three months ended", r"^GAAP net earnings \| [\d,]+ \| [\d.]+ \| [\d,]+ \| [\d.]+$", n=4)
    out, rows = {"net_earnings_m": own_ni}, []
    if fy < 2020:
        (v, a), (pre, b), (am, c) = (row(p, r, SELA, n=5) for r in (r"Total charges, net of taxes", r"Total charges before taxes", r"Amortization of intangible assets"))
        out.update(charges_net_of_tax_m=v[0], charges_before_taxes_m=pre[0], amortization_before_taxes_m=am[0])
        rows += [a, b, c]
    else:
        got = [full(r) for r in (r"Restructuring and other charges", r"Acquisition-related charges", r"Amortization of intangible assets", r"Debt extinguishment costs")]
        if fy == 2020:
            got.append(full(r"Defined benefit plan settlement (\(gains\) )?charges"))
        out.update(charges_before_taxes_m=sum(x[0][0] for x in got), amortization_before_taxes_m=got[2][0][0])
        rows += [x[1] for x in got]
    (t, *_), ln = full(r"Tax adjustments(\(a\))?")
    rows.append(ln)
    if fy < 2021:
        out["benefit_net_of_tax_m"] = -t
    else:                                      # the litigation proceeds net of their tax, the pension gain and the other tax benefits
        (o, *_), l1 = full(r"Oracle litigation proceeds")
        (g_, *_), l2 = full(r"Defined benefit plan settlement \(gains\) charges")
        otax = float(re.search(r"\$(\d+) million", quote(p, "income tax charges of $533 million related to the Oracle litigation proceeds"))[1])
        net = float(re.search(r"\$([\d,]+) million", quote(q, "net Oracle litigation proceeds of $1,771 million"))[1].replace(",", ""))
        assert -o - otax == net
        out["benefit_net_of_tax_m"] = net - g_ + (otax - t)
        rows += [l1, l2]
    if fy == 2018:
        out["discrete_tax_benefits"] = quote(p, "In fiscal year 2018, HP recorded $2.8 billion of net income tax benefits related to discrete items in the provision for taxes")
        (ind, *_), l3 = row(p, r"Tax indemnifications\(1\)", n=3)
        out["indemnification_m"] = ind
        rows.append(l3)
    return out | {"rows": rows}


def segments(p):
    lines, groups, rows = text(p)[2], [], []
    i = next(k for k in range(len(lines)) if re.match(r"Total segment net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$", lines[k]))
    for name in SEGS3:
        ln = next(x for x in lines[i - 45:i] if re.match(re.escape(name) + r" \| [\d,]+ \| [\d,]+ \| [\d,]+$", x))
        c = cells_of(ln)
        CHECK.setdefault(p, []).append(ln)
        rows.append(ln)
        groups.append([name, round(num(c[1]) / 1000, 4), r1(pctu(num(c[2]), num(c[1])))])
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
        if y != fy:                                                   # no 10-K of the range restates an earlier year
            assert (g["eps"][s], g["rev"][s], g["sh"][s]) == (prevv["eps_normalized"][s], prevv["revenue_usd_b"][s], prevv["diluted_shares_m"][s]), (key, y)
    t = text(p)[0]
    lead = quote(p, re.search(r"HP is a leading global provider of personal computing[^.]*solutions and services\.", t).group(0))
    econ = quote(p, re.search(ECON[key], t).group(0))
    comp = quote(p, "The markets for each of our key business segments " + COMPQ)
    assert not re.search(r"(?i)cyclical", t), key
    why = (f"'{lead}' '{comp}' '{econ}' ({doc}); DURABLE: no 10-K of the company of FY2007-FY{fy} calls its own business cyclical (the MU, INTC and CSCO rule: the word "
           "does not appear); of the themes in taxonomy_eras.json only OFFSHORE is live on this date, and its scope covers the services business (watch list)")
    d, prev = st[fy], st[fy - 1]
    ocf, rf = row(p, r"Net cash provided by operating activities", r"^Cash flows from operating activities", n=3)
    capex, rg = row(p, r"Investment in property, plant and equipment", r"^Cash flows from operating activities", n=3)
    groups, segrows, tot, oth = segments(p)
    assert round(sum(x[1] for x in groups) * 1000) == tot and tot + oth == sel[fy]["rev_m"], (key, groups, tot, oth)
    tests = {k: x for k, x in prevv["one_off_test"].items() if int(k) in years}
    tests[str(fy)] = one_off(key, fy, d["ni"])
    listed = []
    for y, x in tests.items():
        ch = x.get("charges_net_of_tax_m", x["charges_before_taxes_m"])
        assert ch < x["net_earnings_m"] and x.get("benefit_net_of_tax_m", 0) < x["net_earnings_m"] - x.get("benefit_net_of_tax_m", 0), (key, y)
        listed.append(f"FY{int(y) % 100:02d} ${ch:,.0f}M{'' if 'charges_net_of_tax_m' in x else ' before taxes'} against ${x['net_earnings_m']:,.0f}M")
    norm = ("GAAP diluted EPS, each year from the latest filing that reports it: " + ", ".join(f"FY{int(y) % 100:02d} {TENK_OF[s]}" for y, s in g["epss"].items())
            + "; the releases' non-GAAP EPS leaves out the amortization of intangible assets, which recurs (not used: the AVGO, PFE and CSCO rule), and no figure "
              "excluding only one-offs is published, so restructuring and acquisition charges and the tax items stay in; every year kept passes the AAPL FY2002 test: "
              f"the charges that the filings list, net of taxes and amortization included, are {', '.join(listed)}")
    x = tests["2018"]
    norm += (f"; and its mirror for one-off benefits: FY18's $3.26 holds tax adjustments of ${x['benefit_net_of_tax_m']:,.0f}M in the Q4 FY18 release, less than the "
             f"${x['net_earnings_m'] - x['benefit_net_of_tax_m']:,.0f}M without them (the 10-K's $2.8 billion of discrete tax benefits comes with "
             f"${-x['indemnification_m']:,.0f}M of tax indemnifications written off in interest and other)")
    if fy == 2021:
        x = tests["2021"]
        norm += (f"; FY21's $5.33 holds the Oracle litigation proceeds: with the other listed benefits ${x['benefit_net_of_tax_m']:,.0f}M net of taxes, less than the "
                 f"${x['net_earnings_m'] - x['benefit_net_of_tax_m']:,.0f}M without them")
    with_e = [y for y in years if y < 2011]
    if with_e:
        span = "FY09-FY10 hold" if len(with_e) == 2 else "FY10 holds"
        norm += (f"; a seam, as published: {span} the enterprise businesses distributed on 2015-11-01, and FY11 on are from continuing operations without them "
                 "(no filing to date restates FY10 or an earlier year)")
    else:
        norm += "; every year is from continuing operations, without the enterprise businesses distributed on 2015-11-01"
    dv = [x for x in OLD["dividends"] + DV if x["published"] <= SOURCES[sid]["published"]][-1]            # the rate standing on the vintage's day
    word = "earnings from operations"
    v = {
        "published": SOURCES[sid]["published"],
        "sources": sorted(set(g["epss"].values()) | set(g["revs"].values()) | set(g["shs"].values()) | {sid, D["Q418"][0], D[f"Q4{fy - 2000}"][0]}, key=sidn),
        "fy_label": FY, "tenk": f"FY{fy}", "kind": "DURABLE", "why": why,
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
        "fcf_note": f"net cash provided by operating activities {money(ocf[0])} less investment in property, plant and equipment {money(abs(capex[0]))}",
        "dividend_annual": round(4 * dv["quarterly"], 4), "dividend_note": dv["note"],
        "business_line": OLD["separation_updates"][-1]["business_line"],
        "groups": sorted(groups, key=lambda x: -x[1]), "groups_rows": segrows,
        "groups_basis": f"{FY} net revenue by segment before inter-segment eliminations ({doc})",
        "company": "HP Inc.", "exchange": "New York Stock Exchange", "pe_window_start": "2002-11-01", "basis": "continuing operations",
        "rows": [x for k in ("rev", "cos", "oi", "pti", "tax", "ni") for x in d["rows"][k]] + [rf, rg]}
    if fy == 2021:             # the proceeds are in the year's operating cash flow: said, not taken out
        v["fcf_note"] += ", the net Oracle litigation proceeds of $1,771M included"
    # readings of the themes that go live in the range, on the filing's own words (recorded either way)
    v["theme_words"] = {w: len(re.findall(r"(?i)\b" + w, t)) for w in ("e-commerce", "streaming", "cable television", "oil", "coal", "cloud", "electric vehicle",
                                                                       "cryptocurrenc", "blockchain")}
    assert not any(v["theme_words"][w] for w in ("streaming", "electric vehicle", "cryptocurrenc", "blockchain")), v["theme_words"]
    NEWV.append(v)


for key in VDOC:
    vintage(key)

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
QTR = r"^Net revenue \| [\d,]+ \| [\d,]+ \| [\d,]+$"               # the three-month statement: the quarter, the quarter before, a year ago
YTD = r"^Net revenue \| [\d,]+ \| [\d,]+$"
BS = r"^Current assets:"
FN = r"(\(a\))?"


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
    g = {k: one(r) for k, r in dict(sales=r"Net revenue", cos=r"Cost of revenue", rd=r"Research and development", sga=r"Selling, general and administrative" + FN,
                                    op=r"Earnings from operations", pti=r"Earnings before taxes").items()}
    g["ni"] = one(r"Net earnings", r"before taxes \|")
    g["tax"] = one(r"(?i).*(provision for|benefit from).* taxes" + FN, r"before taxes \|")
    g["eps"] = one(r"Diluted", r"(?i)^Net earnings per share")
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
    cash, c1 = row(p, r"Cash and cash equivalents", BS, n=2)
    npay, c3 = row(p, r"Notes payable and short-term borrowings", BS, n=2)
    ltd, c4 = row(p, r"Long-term debt" + FN, BS, n=2)
    if inv_key == key:                         # a Q4: the release's prior year-end column
        ip = (inv[1], sid, inv_row)
    elif inv_key in D:
        x, ln = row(E(inv_key), r"Inventory", BS, n=2)
        ip = (x[0], D[inv_key][0], ln)
    else:                                      # a quarter of fiscal 2017: that print's own row in the 2014-2017 sheet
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
    pat = (r"HP.s dividend payment of \$[\d.]+ per share in the .*? open market\." if (q, fy) not in ((4, 2020), (4, 2021)) else
           r"HP utilized \$[\d.,]+ (?:billion|million) of cash during the quarter to repurchase [^|]*? open market and paid a cash dividend of \$\d+ million\.")
    buy = quote(p, re.search(pat, t).group(0))
    quote(p, lead)
    m = re.search(UP, lead)                    # growth without currency, a decimal rounded half up (the ACN rule); the sentence keeps the published figure
    cc = math.floor(float(m[2]) * (-1 if m[1] == "down" else 1) + 0.5)
    rt = (f"during the session: 8-K {when}, public before that day's close" if when.endswith("during the session") else
          f"after the close: 8-K {when}; public before the open of the next trading day")
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": rt,
          "period_end": period_end, "raw": raw, "rows": {k: x[1] for k, x in g.items()} | dict(inv=inv_row, cash=c1, investments=None, notes_payable=c3, ltd=c4),
          "inventory_prior_row": {"source": ip[1], "row": ip[2]}, "extra_sources": sorted(({ip[1]} | {D[k][0] for k, _, _ in note}) - {sid}, key=sidn),
          "sales_b": round(s[0] / 1000, 4), "sales_pct": r1(sg), "sales_cc_pct": cc, "seq_pct": r1(pctu(s[1], s[0])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pctu(ox0, ox)), "opex_gap_pp": r1(pctu(ox0, ox) - sg),
          "inventory_b": round(inv[0] / 1000, 4), "inventory_pct": r1(pctu(ip[0], inv[0])), "inventory_gap_pp": r1(pctu(ip[0], inv[0]) - sg),
          "eps_q": v["eps"][0], "eps_q_prior": v["eps"][2], "diluted_shares_m": v["shares"][0],
          "cash_b": round(cash[0] / 1000, 3), "ltd_b": round(ltd[0] / 1000, 3), "debt_note": f"debt ${(ltd[0] + npay[0]) / 1000:.3f}B",
          "cash_label": "Cash and cash equivalents",
          "sales_note": f"net revenue {money(s[0])} vs {money(s[2])} a year earlier, {money(s[1])} the quarter before; '{lead}'",
          "inventory_note": f"inventory {money(inv[0])} ({period_end}) vs {money(ip[0])} a year earlier (" +
                            ("the release's prior year-end column)" if inv_key == key else "the year-ago quarter's release)"),
          "eps_note": f"GAAP diluted EPS {loss(v['eps'][0])} vs {loss(v['eps'][2])}",
          "shares_note": f"diluted shares {v['shares'][0]:,.0f}M", "next_print": next_print, "cash_return_text": f"'{buy}' ({quarter} release)",
          "basis": "continuing operations"}
    if note:
        pr["note"] = "; ".join(f"{a}'{quote(f, x)}'" for (k, a, x), f in ((z, E(z[0]) if z[0] != "Q218" else P8("Q218")) for z in note))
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
        assert (y["eps"][1], y["sales"][1]) == (SEL[k][fy - 1]["eps"], SEL[k][fy - 1]["rev_m"]), fy       # and the prior-year column restates nothing
    PR.append(pr)


_t18, _t21 = NEWV[0]["one_off_test"]["2018"], NEWV[3]["one_off_test"]["2021"]
_o21 = row(E("Q421"), r"Oracle litigation proceeds", r"^GAAP net earnings \| 6,503", n=4)[0][0]
YEAR_NOTE = {2018: f"; its tax adjustments of ${_t18['benefit_net_of_tax_m']:,.0f}M in that release are less than the "
                   f"${_t18['net_earnings_m'] - _t18['benefit_net_of_tax_m']:,.0f}M without them, so the year stays",
             2020: "; FY10, the last year with the distributed enterprise businesses, leaves the ten years",
             2021: f"; its Oracle litigation proceeds of ${-_o21:,.0f}M before taxes are less than the year's earnings without them, so the year stays"}
W2 = lambda y, q, b, x: f"announced {y} {q} quarter net revenue of ${b} billion, {x} from the prior-year period"
W4 = lambda b, x: f"Fourth quarter net revenue was ${b} billion, {x} from the prior-year period"
qtr("Q118", 1, 2018, "2018-01-31", "Feb 22", "Q1 FY17", "Q2 FY18 print (May)", W2("Fiscal 2018", "first", "14.5", "up 14% (up 13% in constant currency)"))
qtr("Q218", 2, 2018, "2018-04-30", "May 29", "Q2 FY17", "Q3 FY18 print (August)", W2("Fiscal 2018", "second", "14.0", "up 13% (up 10% in constant currency)"),
    [("Q218", "the restructuring plan amended: ", "The Company anticipates incurring an additional approximately $150 million to $200 million in restructuring and other charges")])
qtr("Q318", 3, 2018, "2018-07-31", "Aug 23", "Q3 FY17", "Q4 FY18 print (November)", W2("fiscal 2018", "third", "14.6", "up 12% (up 9% in constant currency)"))
qtr("Q418", 4, 2018, "2018-10-31", "Nov 29", "Q418", "Q1 FY19 print (February)", W4("15.4", "up 10% (up 9% in constant currency)"))
qtr("Q119", 1, 2019, "2019-01-31", "Feb 27", "Q118", "Q2 FY19 print (May)", W2("fiscal 2019", "first", "14.7", "up 1% (up 2% in constant currency)"))
qtr("Q219", 2, 2019, "2019-04-30", "May 23", "Q218", "Q3 FY19 print (August)", W2("fiscal 2019", "second", "14.0", "up 0.2% (up 2% in constant currency)"))
qtr("Q319", 3, 2019, "2019-07-31", "Aug 22", "Q318", "Q4 FY19 print (November)", W2("fiscal 2019", "third", "14.6", "up 0.1% (up 2% in constant currency)"))
qtr("Q419", 4, 2019, "2019-10-31", "Nov 26", "Q419", "Q1 FY20 print (February)", W4("15.4", "up 0.3% (up 1.8% in constant currency)"))
qtr("Q120", 1, 2020, "2020-01-31", "Feb 24", "Q119", "Q2 FY20 print (May)", W2("fiscal 2020", "first", "14.6", "down 0.6% (up 0.5% in constant currency)"),
    [("PLAN", "the same day's plan: ", "Announces $15 billion total share repurchase authorization program"),
     ("PLAN", "its target for fiscal 2022: ", "Expects to deliver non-GAAP diluted net Earnings Per Share of $3.25 to $3.65 in fiscal 2022")])
qtr("Q220", 2, 2020, "2020-04-30", "May 27", "Q219", "Q3 FY20 print (August)", W2("fiscal 2020", "second", "12.5", "down 11.2% (down 10.1% in constant currency)"))
qtr("Q320", 3, 2020, "2020-07-31", "Aug 27", "Q319", "Q4 FY20 print (November)", W2("fiscal 2020", "third", "14.3", "down 2.1% (down 0.2% in constant currency)"))
qtr("Q420", 4, 2020, "2020-10-31", "Nov 24", "Q420", "Q1 FY21 print (February)", W4("15.3", "down 1.0% (up 0.1% in constant currency)"))
qtr("Q121", 1, 2021, "2021-01-31", "Feb 25", "Q120", "Q2 FY21 print (May)", W2("fiscal 2021", "first", "15.6", "up 7.0% (up 6.6% in constant currency)"))
qtr("Q221", 2, 2021, "2021-04-30", "May 27", "Q220", "Q3 FY21 print (August)", W2("fiscal 2021", "second", "15.9", "up 27.3% (up 25.4% in constant currency)"))
qtr("Q321", 3, 2021, "2021-07-31", "Aug 26", "Q320", "Q4 FY21 print (November)", W2("fiscal 2021", "third", "15.3", "up 7.0% (up 4.1% in constant currency)"))
qtr("Q421", 4, 2021, "2021-10-31", "Nov 23", "Q421", "Q1 FY22 print (February)", W4("16.7", "up 9.3% (up 6.9% in constant currency)"))
BYQ = {p["quarter"]: p for p in OLD["prints"] + PR}
for a, b in zip([OLD["prints"][-1]] + PR, PR):             # a release's quarter-before and year-ago revenue are those of the earlier releases
    assert b["raw"]["sales_prev_q_m"] == a["raw"]["sales_m"], b["quarter"]
    assert b["raw"]["sales_prior_m"] == BYQ[f"{b['quarter'][:5]}{b['fy'] - 2001:02d}"]["raw"]["sales_m"], b["quarter"]

# ── guides: GAAP EPS for the fiscal year, in numbers; no filing of the range guides revenue in numbers ─────────────────────────────
FG = []
NN = r"\$(\d+(?:\.\d+)?)"


def fyguide(key, doc, fy, q):
    g = {"fy": fy, "published": sidday(key), "source": D[key][0], "doc": doc, "eps_quote": quote(E(key), q)}
    m = re.search(r"(?<!non-)GAAP diluted net EPS to be in the range of " + NN + " to " + NN, q)
    assert float(m[1]) < float(m[2]) and not re.search("non-GAAP", q) and str(fy) in q, q
    g["eps_range"] = [float(m[1]), float(m[2])]
    FG.append(g)


R_ = lambda y, b, v="HP estimates", f="For fiscal": f"{f} {y}, {v} GAAP diluted net EPS to be in the range of {b}"
UPD = "HP is updating its estimate of"
fyguide("Q118", "Q1 FY18 release", 2018, R_(2018, "$2.53 to $2.63", "HP raises estimates for"))
fyguide("Q218", "Q2 FY18 release", 2018, R_(2018, "$2.75 to $2.82", "HP raises estimates for", "For Fiscal"))
fyguide("Q318", "Q3 FY18 release", 2018, R_(2018, "$2.82 to $2.85", "HP raises estimates for"))
fyguide("SAM18", "8-K of 2018-10-03", 2019, R_(2019, "$2.04 to $2.14", "the company estimates"))
fyguide("Q418", "Q4 FY18 release", 2019, R_(2019, "$2.04 to $2.14"))
fyguide("Q119", "Q1 FY19 release", 2019, R_(2019, "$2.00 to $2.10", UPD))
fyguide("Q219", "Q2 FY19 release", 2019, R_(2019, "$2.04 to $2.11", UPD))
fyguide("Q319", "Q3 FY19 release", 2019, R_(2019, "$2.31 to $2.35", UPD))
fyguide("SAM19", "8-K of 2019-10-03", 2020, R_(2020, "$1.98 to $2.10", "the company estimates"))
fyguide("Q419", "Q4 FY19 release", 2020, R_(2020, "$2.00 to $2.10"))
fyguide("Q120", "Q1 FY20 release", 2020, R_(2020, "$2.03 to $2.13", UPD))
FG.append({"fy": 2020, "published": sidday("Q220"), "source": D["Q220"][0], "doc": "Q2 FY20 release", "withdrawn": True,
           "eps_quote": quote(E("Q220"), "For fiscal 2020, given the level of uncertainty around the duration of the pandemic, the timing and pace of economic recovery and the "
                              "potential impact of a resurgence in cases, HP anticipates a much wider range of outcomes for the year. As a result, HP will not be "
                              "providing an outlook for the fiscal year 2020.")})
fyguide("Q320", "Q3 FY20 release", 2020, R_(2020, "$1.83 to $1.87"))
fyguide("Q121", "Q1 FY21 release", 2021, R_(2021, "$2.98 to $3.08"))
fyguide("Q221", "Q2 FY21 release", 2021, R_(2021, "$3.24 to $3.34"))
fyguide("Q321", "Q3 FY21 release", 2021, R_(2021, "$3.56 to $3.62"))
fyguide("SAM21", "8-K of 2021-10-20", 2022, R_(2022, "$3.86 to $4.06", "the company estimates"))
fyguide("Q421", "Q4 FY21 release", 2022, R_(2022, "$3.86 to $4.06"))
assert not re.search(r"(?i)for (the )?(full year )?fiscal (year )?2021, (HP|the company) (now )?(expects|estimates)", text(E("Q420"))[0])        # no yearly range for fiscal 2021
for k in [k for k in D if k[0] == "Q" or k[:3] == "SAM"]:
    t = text(E(k))[0]                          # no outlook sentence on revenue in numbers
    assert not re.search(r"(?i)\b(now )?(expects|estimates|anticipates) [^.]*(revenue of approximately|revenue (to be )?in the range|revenue growth of|revenue will be|revenue to (grow|decline))[^.]*\d", t), k

# ── notes: what a filing between two releases says (display only, until the next release) ─────────────────────────────────────────
NOTES = []
for key, lead, t, p in [
        ("BB18", "", "authorized an additional $4.0 billion for future repurchases of its outstanding shares of common stock.", None),
        ("SAM18", "fiscal 2019 outlook: ", "GAAP diluted net EPS to be in the range of $2.04 to $2.14", None),
        ("SAM19", "", "HP expects approximately 7,000 to 9,000 employees to exit by the end of fiscal 2022", P8("SAM19")),
        ("SAM19", "fiscal 2020 outlook: ", "GAAP diluted net EPS to be in the range of $1.98 to $2.10", None),
        ("TMA", "the end of the tax matters agreement: ", "HP has agreed to pay Hewlett Packard Enterprise (i) $200.0 million on or before October 31, 2019, (ii) $50.0 million "
         "on or before October 31, 2020, and (iii) $50.0 million on or before October 31, 2021.", None),
        ("K19", "among the risks to its share price the 10-K names ", "developments relating to the acquisition proposal made to us by Xerox Holdings Corporation", None),
        ("NOM", "", "Xerox has previously submitted an unsolicited proposal to acquire HP, that the HP Board unanimously rejected.", None),
        ("RIGHTS", "a rights plan: ", "imposing a significant penalty upon any person or group that acquires 20% or more of the outstanding shares of HP Common Stock without "
         "the approval of the Board.", None),
        ("OFFER", "", "Xerox Holdings Corporation (“Xerox”) has commenced an unsolicited exchange offer to acquire all outstanding shares of HP common stock for consideration "
         "consisting of cash, Xerox common stock, or a combination thereof", None),
        ("REJ", "", "The HP Board unanimously recommends that HP shareholders reject the Offer and NOT tender their HP shares pursuant to the Offer.", None),
        ("MAR20", "", "When I said we are not changing our guidance my intent was to say we are not commenting on guidance.", None),
        ("TERM", "", "On March 31, 2020, Xerox announced that the Offer had been terminated", None),
        ("RTEND", "", "all Rights distributed to holders of the Company’s common stock pursuant to the Rights Agreement expired.", None),
        ("SAM21", "fiscal 2022 outlook: ", "GAAP diluted net EPS to be in the range of $3.86 to $4.06", None)]:
    sid = D[key][0]
    form = SOURCES[sid]["title"]
    kind = "10-K" if key == "K19" else "DEFA14A" if "DEFA14A" in form else "Schedule 14D-9" if "14D-9" in form else "8-K"
    NOTES.append({"published": SOURCES[sid]["published"], "source": sid, "text": f"{lead}'{quote(p or E(key), t)}' ({kind} accepted {SOURCES[sid]['filed'][9:19]})"})

facts["_doc"] = ("Dated fact sheet for the HPQ retrospectives (retro/README.md, 'HPQ'), generated by retro/generators/hpq/gen_hpq.py (2008-2009), gen_hpq_2010.py "
                 "(2010-2013), gen_hpq_2014.py (2014-2017) and gen_hpq_2018.py (2018-2021) from the company's own filings. Every value carries a source id and its publication date; the builder "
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
chk = A.checklist or os.path.join(SP, "checklist_hpq_2018.json")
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
    print(g["published"], g["fy"], g.get("eps_range", "withdrawn"))
