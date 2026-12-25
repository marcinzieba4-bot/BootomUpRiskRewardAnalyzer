#!/usr/bin/env python3
"""
Generate retro/facts/EBAY.json (the 2008-2009 sheet) from eBay Inc.'s own filings (CIK 1065088).

    python3 retro/tools/edgar.py index 1065088 DIR
    python3 retro/tools/edgar.py fetch 1065088 DIR --from 1998-09-01 --to 2007-03-01 --forms 10-K 10-K405 10-K/A 424B4
    python3 retro/tools/edgar.py fetch 1065088 DIR --from 2006-06-01 --to 2009-12-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1065088 DIR --from 2007-03-02 --to 2009-12-31 --forms 10-K 10-Q 10-Q/A
    python3 -I retro/generators/ebay/gen_ebay.py DIR            # writes retro/facts/EBAY.json and DIR/checklist_ebay.json
    python3 -I retro/generators/ebay/gen_ebay.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_ebay.json

Every raw figure is read from its own row by label (the row is written to the checklist and checked word for word against its filing by
verbatim.py), every growth rate, margin, gap and rule-T value is computed here, never typed, and the identities the statements carry
are asserted (gross profit, operating income, net income, each year-ago column against the filing that first printed it). Quoted
sentences are asserted present in their own filing. Run with python3 -I: the filings are untrusted input and are only read as text.

A later range extends this sheet with its own generator, appending to what this script writes.
"""
import glob
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "facts", "EBAY.json"))
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/1065088/"


def note(path, s):
    """Record a string that must appear word for word in its own filing."""
    CHECKLIST.setdefault(path, [])
    if s not in CHECKLIST[path]:
        CHECKLIST[path].append(s)
    return s


def doc(acc, kind, pattern):
    hits = glob.glob(os.path.join(DIR, kind, acc, pattern))
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


_T = {}


def text(path):
    if path not in _T:
        with open(path, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        _T[path] = (raw.split("\n"), re.sub(r"\s+", " ", raw))
    return _T[path][1]


def lines(path):
    text(path)
    return _T[path][0]


def quote(path, s):
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:90])
    return note(path, s)


def num(cell):
    c = cell.strip().replace("$", "").replace(",", "").strip()
    if c in ("—", "-", "--", "---"):
        return 0.0
    neg = c.startswith("(")
    c = c.strip("()").strip()
    return -float(c) if neg else float(c)


def nums(ln):
    out = []
    for c in ln.split(" | ")[1:]:
        try:
            out.append(num(c))
        except ValueError:
            pass
    return out


def label(ln):
    return re.sub(r"([\s,]*\(\d+\))+$", "", ln.split(" | ")[0].strip()).strip()


def row(path, labels, n, start=0, end=None):
    """The first row in lines[start:end] whose label (footnote marks dropped) is one of `labels` with at least n numbers."""
    labels = (labels,) if isinstance(labels, str) else labels
    for ln in lines(path)[start:end]:
        if " | " in ln and label(ln) in labels:
            v = nums(ln)
            if len(v) >= n:
                note(path, ln)
                return ln, v[:n]
    raise AssertionError((path, labels, start, end))


def opt(path, labels, n, start=0, end=None):
    try:
        return row(path, labels, n, start, end)
    except AssertionError:
        return None, [0.0] * n


def trow(t0, path, lab, n):
    """The same in the plain-text 10-K of fiscal 2000 (dotted leaders, no table cells), in the passage t0 of its text."""
    m = re.search(re.escape(lab) + r"\s*\.{2,}\s*((?:\$?\s*(?:\(?[\d,]+\)?|--)\s+){%d})" % n, t0 + " ")
    assert m, (path, lab)
    note(path, m.group(0).rstrip())
    return m.group(0).rstrip(), [num(x) for x in re.findall(r"\(?[\d,]+\)?|--", m.group(1))][:n]


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
M = lambda k: f"${k / 1000:,.1f}M" if k >= 0 else f"$({-k / 1000:,.1f})M"
E = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
DAY = "(EDGAR gives the date only)"
TENK = {  # fiscal year: (id, accession, file pattern, published, acceptance in ET or None)
    1998: ("EB1", "0001012870-99-000878", "10-K405__1.rows.txt", "1999-03-29", None),
    1999: ("EB2", "0001012870-00-001759", "10-K__1.rows.txt", "2000-03-30", None),
    2000: ("EB3", "0001095811-01-001836", "10-K__*10-k.rows.txt", "2001-03-28", None),
    2001: ("EB4", "0000891618-02-001364", "10-K__*10-k.rows.txt", "2002-03-25", None),
    2002: ("EB5", "0000891618-03-001538", "10-K__*10vk.rows.txt", "2003-03-31", "2003-03-31 08:17"),
    2003: ("EB6", "0000891618-04-000676", "10-K__*10vk.rows.txt", "2004-03-08", "2004-03-05 19:41"),
    2004: ("EB7", "0000950134-05-003827", "10-K__*10vk.rows.txt", "2005-02-28", "2005-02-28 06:02"),
    2005: ("EB8", "0000950134-06-003678", "10-K__*10vk.rows.txt", "2006-02-24", "2006-02-23 20:30"),
    2006: ("EB9", "0000950134-07-004291", "10-K__*10vk.rows.txt", "2007-02-28", "2007-02-28 06:02"),
    2007: ("EB10", "0000950134-08-003741", "10-K__*10vk.rows.txt", "2008-02-29", "2008-02-28 20:39"),
    2008: ("EB11", "0000950134-09-003306", "10-K__*10vk.rows.txt", "2009-02-20", "2009-02-19 18:24"),
}
REL = {  # quarter: (id, accession, published, acceptance in ET)
    "Q2 FY07": ("EB12", "0000891618-07-000421", "2007-07-19", "2007-07-18 16:34"),
    "Q3 FY07": ("EB13", "0000891618-07-000598", "2007-10-18", "2007-10-17 17:00"),
    "Q4 FY07": ("EB14", "0000891618-08-000046", "2008-01-24", "2008-01-23 16:32"),
    "Q1 FY08": ("EB15", "0000950134-08-006722", "2008-04-17", "2008-04-16 16:36"),
    "Q2 FY08": ("EB16", "0000891618-08-000351", "2008-07-17", "2008-07-16 16:22"),
    "Q3 FY08": ("EB17", "0000950134-08-018015", "2008-10-16", "2008-10-15 16:27"),
    "Q4 FY08": ("EB18", "0000891618-09-000008", "2009-01-22", "2009-01-21 16:54"),
    "Q1 FY09": ("EB19", "0001193125-09-084618", "2009-04-23", "2009-04-22 16:37"),
    "Q2 FY09": ("EB20", "0001193125-09-153149", "2009-07-23", "2009-07-22 16:30"),
    "Q3 FY09": ("EB21", "0001193125-09-211138", "2009-10-22", "2009-10-21 16:29"),
}
OTHER = {  # notices: (id, accession, exhibit pattern, published, acceptance in ET, title)
    "q3_words": ("EB22", "0001299933-08-004651", "EX-99.1*.rows.txt", "2008-10-06", "2008-10-06 08:12",
                 "eBay press release of October 6, 2008: the Bill Me Later agreement, a reduction of the workforce and words on the third quarter (8-K exhibit 99.1)"),
    "plan_2011": ("EB23", "0001299933-09-001155", "EX-99.1*.rows.txt", "2009-03-12", "2009-03-11 17:56",
                  "eBay press release of March 11, 2009: a financial outlook for 2011 (8-K exhibit 99.1)"),
    "skype_deal": ("EB24", "0001193125-09-185513", "EX-99.1*.rows.txt", "2009-09-02", "2009-09-01 17:29",
                   "eBay press release of September 1, 2009: the agreement to sell Skype (8-K exhibit 99.1)"),
    "skype_close": ("EB25", "0001193125-09-238625", "8-K__*.rows.txt", "2009-11-20", "2009-11-19 19:29",
                    "eBay 8-K of November 19, 2009: the sale of Skype completed"),
}


def filed(acc_t, pub):
    if acc_t is None:
        return f"filed {pub} {DAY}"
    day, hm = acc_t.split(" ")
    if hm >= "16:00":
        assert day < pub
        return f"accepted {acc_t} ET (after the close); public before the open of {pub}"
    assert day == pub
    return f"accepted {acc_t} ET ({'before the open' if hm < '09:30' else 'during the session'})"


with open(os.path.join(DIR, "allrows.json"), encoding="utf-8") as fh:      # each acceptance time against EDGAR's index (UTC, less 4 or 5 hours)
    IDX = {r[3]: r for r in json.load(fh)}
SRC, K, R, N = {}, {}, {}, {}
for fy, (sid, acc, pat, pub, at) in TENK.items():
    form = "10-K405" if "10-K405" in pat else "10-K"
    SRC[sid] = dict(published=pub, filed=filed(at, pub), title=f"eBay Inc. {form} for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
    K[fy] = doc(acc, "tenk", pat)
for q, (sid, acc, pub, at) in REL.items():
    SRC[sid] = dict(published=pub, filed=filed(at, pub), title=f"eBay {q} earnings release (8-K exhibit 99.1)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the {q} statement of income, balance sheet, operating data and guidance")
    R[q] = doc(acc, "eightk", "EX-99.1*.rows.txt")
for k, (sid, acc, pat, pub, at, title) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=filed(at, pub), title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
    N[k] = doc(acc, "eightk", pat)
for acc, at in [(v[1], v[4]) for v in TENK.values()] + [(v[1], v[3]) for v in REL.values()] + [(v[1], v[4]) for v in OTHER.values()]:
    u = IDX[acc][1]
    if at:
        assert u[14:16] == at[14:16] and (int(u[11:13]) - int(at[11:13])) % 24 in (4, 5), (acc, u, at)
KID = {fy: v[0] for fy, v in TENK.items()}
KPUB = {fy: v[3] for fy, v in TENK.items()}

# ── the ten-year record: the five-year tables of the 10-Ks ──────────────────────────────────────────────────────────────────────────
KEYS = {"rev": ("Net revenues",), "cost": ("Cost of net revenues",), "gp": ("Gross profit",), "ms": ("Sales and marketing",),
        "pd": ("Product development",), "ga": ("General and administrative",),
        "payroll": ("Payroll expense on employee stock options", "Payroll taxes on stock option gains", "Payroll tax on employee stock options"),
        "loss": ("Provision for transaction and loan losses",), "patent": ("Patent litigation expense",),
        "amort": ("Amortization of acquired intangible assets",), "merger": ("Merger related costs",),
        "restr": ("Restructuring",), "gw": ("Impairment of goodwill",), "tot": ("Total operating expenses",),
        "op": ("Income (loss) from operations", "Income from operations", "(Loss) income from operations"),
        "inv": ("Impairment of certain equity investments",),
        "net": ("Net income", "Net income (loss)", "Net (loss) income")}
OPTIONAL = {"payroll", "loss", "patent", "amort", "merger", "restr", "gw", "inv"}


def statement(path, n, start, end):
    d = {k: (opt if k in OPTIONAL else row)(path, labs, n, start, end) for k, labs in KEYS.items()}
    out = []
    for j in range(n):
        g = {k: v[1][j] for k, v in d.items()}
        assert abs(g["rev"] - g["cost"] - g["gp"]) < 1.5, (path, j, "gross profit")
        parts = sum(g[k] for k in ("ms", "pd", "ga", "payroll", "loss", "patent", "amort", "merger", "restr", "gw"))
        assert abs(parts - g["tot"]) < 1.5 and abs(g["gp"] - g["tot"] - g["op"]) < 1.5, (path, j, parts, g["tot"], "operating income")
        g["opex"] = g["ms"] + g["pd"] + g["ga"] + g["payroll"] + g["loss"] + g["patent"]       # the recurring operating expense lines
        out.append(g)
    return out


FIVE = {}
for fy in range(2001, 2009):
    path = K[fy]
    L = lines(path)
    years = [fy - 4 + k for k in range(5)]
    hdr = next(k for k, ln in enumerate(L) if [re.sub(r"\(\d\)", "", c.strip()) for c in ln.split(" | ")] == [str(y) for y in years]
               and any(label(x) == "Net revenues" for x in L[k:k + 5]))
    note(path, L[hdr])
    st = statement(path, 5, hdr, hdr + 45)
    i = next(k for k in range(hdr, hdr + 60) if re.match(r"(Net income per diluted share:|Per share diluted amounts:|Net income per share:|Per basic share amounts:)", L[k])
             or L[k].startswith("Per share"))
    if fy <= 2002 or fy == 2008:      # basic and diluted rows, no accounting change shown between them
        eps = row(path, "Diluted", 5, i, i + 6)
        sh = row(path, "Diluted", 5, L.index(eps[0], i) + 1, i + 10)
    else:                             # before the cumulative effect of the 2003 accounting change
        i = next(k for k in range(hdr, hdr + 60) if L[k].strip().lower().rstrip(":") in ("net income per diluted share", "per share diluted amounts") and " | " not in L[k])
        eps = row(path, "Income before cumulative effect of accounting change", 5, i, i + 5)
        sh = row(path, "Diluted", 5, i, i + 16)
    FIVE[fy] = {y: dict(st[k], eps=eps[1][k], shares_k=sh[1][k]) for k, y in enumerate(years)}
    for y in years:
        d = FIVE[fy][y]
        accounting = 5413 if y == 2003 else 0
        assert abs((d["net"] + accounting) / d["shares_k"] - d["eps"]) < 0.0051, (fy, y, "EPS against net income over shares")
for a in range(2001, 2008):           # two consecutive 10-Ks: the same revenue, operating income and net income, the same EPS but for a split
    for y in range(a - 3, a + 1):
        for k in ("rev", "op", "net", "gp"):
            assert FIVE[a][y][k] == FIVE[a + 1][y][k], (a, y, k)
# the fiscal 2000 10-K, plain text: 1996 to 2000
t = text(K[2000])
i = t.index("SELECTED CONSOLIDATED FINANCIAL DATA The following selected consolidated financial data")
t0 = t[i:i + 6000]
Y0 = [1996, 1997, 1998, 1999, 2000]
g0 = {k: trow(t0, K[2000], lab, 5)[1] for k, lab in (("rev", "Net revenues"), ("cost", "Cost of net revenues"), ("gp", "Gross profit"),
      ("ms", "Sales and marketing"), ("pd", "Product development"), ("ga", "General and administrative"), ("op", "Income (loss) from operations"),
      ("gmv", "millions(2)"))}
g0["payroll"] = trow(t0, K[2000], "stock options", 5)[1]
T2000 = {y: {k: v[j] for k, v in g0.items()} for j, y in enumerate(Y0)}
for y in Y0:
    d = T2000[y]
    d["opex"] = d["ms"] + d["pd"] + d["ga"] + d["payroll"]
    assert d["rev"] - d["cost"] == d["gp"], y
    if y >= 1997:
        assert (d["rev"], d["op"], d["opex"]) == (FIVE[2001][y]["rev"], FIVE[2001][y]["op"], FIVE[2001][y]["opex"]), y

GMV = {2000: {y: T2000[y]["gmv"] for y in Y0}}       # $ millions; "gross merchandise sales" to the fiscal 2003 10-K, then "volume"
for fy, n in ((2001, 5), (2002, 5), (2003, 5), (2004, 5), (2005, 3), (2006, 3), (2007, 3), (2008, 3)):
    s, v = row(K[fy], ("Gross merchandise sales", "Gross merchandise volume"), n)
    GMV[fy] = {fy - n + 1 + j: x for j, x in enumerate(v)}
for a in range(2000, 2008):
    assert all(GMV[a][y] == GMV[a + 1][y] for y in GMV[a] if y in GMV[a + 1]), a

# ── rule T over 1997-2006, the decade of the fiscal 2006 10-K: each change from the latest 10-K public on 2008-01-04 with both years ───────
RT = {k: {} for k in ("rev", "gmv", "gross_margin", "opex_gap", "op_margin")}
for y in range(1997, 2007):
    src = min(y + 3, 2006)            # the last five-year table that holds y-1 and y
    A = T2000 if y == 1997 else FIVE[src]
    src = 2000 if y == 1997 else src
    a, b = A[y - 1], A[y]
    rv = [a["rev"], b["rev"]]
    RT["rev"][y] = dict(source=KID[src], revenue_k=rv)
    RT["gross_margin"][y] = dict(source=KID[src], gross_profit_k=[a["gp"], b["gp"]], revenue_k=rv)
    RT["op_margin"][y] = dict(source=KID[src], op_income_k=[a["op"], b["op"]], revenue_k=rv)
    RT["opex_gap"][y] = dict(source=KID[src], opex_k=[a["opex"], b["opex"]], revenue_k=rv)
    gs = max(f for f in GMV if f <= 2006 and y in GMV[f] and y - 1 in GMV[f])
    RT["gmv"][y] = dict(source=KID[gs], gmv_m=[GMV[gs][y - 1], GMV[gs][y]])


def rt_value(k, r):
    if k == "rev":
        return r2(pct(*r["revenue_k"]))
    if k == "gmv":
        return r2(pct(*r["gmv_m"]))
    if k == "opex_gap":
        return r2(pct(*r["opex_k"]) - pct(*r["revenue_k"]))
    (x0, x1), (a0, a1) = r["gross_profit_k" if k == "gross_margin" else "op_income_k"], r["revenue_k"]
    return r1((x1 / a1 - x0 / a0) * 10000)


META = {"rev": ("net revenue growth, % YoY", 1, False), "gmv": ("gross merchandise volume growth, % YoY", 1, False),
        "gross_margin": ("gross margin change, bp YoY", 10, False),
        "opex_gap": ("growth of sales and marketing, product development, general and administrative (with payroll tax on options, transaction and loan losses "
                     "and the 2003 patent verdict; without amortization, merger, restructuring and impairment charges) less net revenue growth, pp", 1, True),
        "op_margin": ("operating margin change, bp YoY (GAAP)", 10, False)}
RULE_T = {}
for k, (desc, unit, lower) in META.items():
    vals = {str(y): rt_value(k, r) for y, r in RT[k].items()}
    v = sorted(vals.values())
    med = (v[4] + v[5]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RULE_T[k] = dict(measure=desc, unit=unit, lower_is_better=lower, raw={str(y): r for y, r in RT[k].items()}, values=vals,
                     thresholds=dict(BEAR=rr(worst + worst - med), BASE=rr(worst), BULL=rr(med), XBULL=rr(best)))

# ── one-off tests, 1998 to 2008 (the AAPL FY2002 test and its mirror) on the items the five-year tables list ─────────────────────────────
ONE_OFF = {}
for y in range(1997, 2009):
    src = max(f for f in FIVE if y in FIVE[f])
    src = {1999: 2003, 2000: 2004, 2001: 2004, 2002: 2004, 2003: 2004}.get(y, src)       # the last table that lists the year's own items
    d = FIVE[src][y]
    ch = {k: v for k, v in (("merger related costs", d["merger"]), ("impairment of certain equity investments", -d["inv"]), ("patent litigation", d["patent"]),
                            ("restructuring", d["restr"]), ("impairment of goodwill", d["gw"])) if v}
    c, net = sum(ch.values()), d["net"] + (5413 if y == 2003 else 0)
    bad = c > net and net < 0.5 * (net + c)
    assert bad == (y == 2007), (y, c, net)
    ONE_OFF[str(y)] = dict(source=KID[src], charges_k=ch, net_income_k=net, kept=not bad,
                           verdict="the AAPL FY2002 test: the listed one-off item exceeds the year's net income" if bad else "kept")
IMP = FIVE[2007][2007]["gw"]
assert FIVE[2007][2007]["net"] == 348251 and IMP == 1390938
Q_EFFECT = quote(K[2007], "The goodwill impairment charge related to Skype of $1.4 billion reduced our diluted earnings per share by $1.01.")
Q_MARGIN = quote(K[2007], "Our operating margin was 8% in 2007, which reflected the significant impact of the goodwill impairment charge related to Skype of $1.4 billion, "
                          "which represented 18% of net revenues.")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
WORDS = {
    2006: dict(business="Our purpose is to pioneer new communities around the world built on commerce, sustained by trust and inspired by opportunity.",
               rivals="We encounter vigorous competition in our businesses from numerous sources.",
               cycle="We expect transaction activity patterns on our websites to increasingly mirror general consumer buying patterns as our business continues to mature.",
               dividend="We have never paid cash dividends on our stock and currently anticipate that we will continue to retain any future earnings for the foreseeable future.",
               buyback="In January 2007, our Board authorized the expansion of the stock repurchase program to provide for the repurchase of up to an additional $2.0 billion of our "
                       "common stock by January 2009."),
    2007: dict(business="Our purpose is to pioneer new communities around the world built on commerce, sustained by trust and inspired by opportunity.",
               rivals="We encounter vigorous competition in our businesses from numerous sources.",
               cycle="Our growth rates in our most mature markets have significantly slowed and we are losing market share in some segments.",
               dividend="We have never paid cash dividends on our stock and do not anticipate paying cash dividends in the foreseeable future.",
               buyback="We announced another stock repurchase program in January 2008 for $2.0 billion, giving us the ability to repurchase up to $2.85 billion of our common stock "
                       "under our combined stock repurchase programs."),
    2008: dict(business="Our purpose is to pioneer new communities around the world built on commerce, sustained by trust and inspired by opportunity.",
               rivals="We encounter vigorous competition in our businesses from numerous sources.",
               cycle="The current economic downturn has resulted in reduced selling prices and may reduce the volume of purchases on our Marketplaces platforms and the volume of "
                     "transactions paid for using our PayPal payment service, and adversely affect our business.",
               dividend="We have never paid cash dividends on our stock and do not anticipate paying cash dividends in the foreseeable future.",
               buyback="In January 2008, our Board approved an additional stock repurchase program to repurchase an additional $2.0 billion of our common stock."),
}


def segments(path, n_years, fy):
    """Net revenues by segment: the three rows directly above a 'Total net revenues' row (years with growth columns between them)."""
    L = lines(path)
    for k in range(3, len(L)):
        if label(L[k]) == "Total net revenues" and [label(x) for x in L[k - 3:k]] == ["Marketplaces", "Payments", "Communications"]:
            cells = [[num(c) for c in ln.split(" | ")[1:] if re.fullmatch(r"\s*[\d,]{5,}\s*|\s*—\s*", c)] for ln in L[k - 3:k + 1]]
            if cells[3][-1] == FIVE[fy][fy]["rev"] and abs(sum(c[-1] for c in cells[:3]) - cells[3][-1]) < 1.5:
                for ln in L[k - 3:k + 1]:
                    note(path, ln)
                return [(nm, c[-1], c[-2]) for nm, c in zip(("Marketplaces", "Payments", "Communications"), cells)]
    raise AssertionError((path, "segments"))


def record_sources(vfy):
    """Year -> the latest 10-K, up to the vintage's own, whose five-year table holds it."""
    return {y: max(f for f in FIVE if f <= vfy and y in FIVE[f]) for y in range(vfy - 9, vfy + 1)}


VINT = []
for fy in (2006, 2007, 2008):
    rs = record_sources(fy)
    p = K[fy]
    t = text(p)
    assert "cyclical" not in t.lower(), fy
    d, d0 = FIVE[fy][fy], FIVE[fy][fy - 1]
    seg = segments(p, 3, fy)
    cf = row(p, ("Net cash provided by operating activities",), 3)
    cx = row(p, ("Purchases of property and equipment, net",), 3)
    rp = row(p, ("Repurchases of common stock", "Repurchases of common stock, net"), 3)
    out = [y for y in rs if y == 2007]                 # FY2007 leaves the EPS history alone (the NKE FY2018 rule)
    pre = row(p, ("Income before cumulative effect of accounting change, income taxes and minority interests", "Income before cumulative effect of accounting change and income taxes",
                  "Income before income taxes"), 5)[1][-1]
    tax = -row(p, "Provision for income taxes", 5)[1][-1]
    imp = d["gw"]
    w = {k: quote(p, v) for k, v in WORDS[fy].items()}
    ex_note = ""
    if out:
        ex_note = (f"; FY2007 is left out: GAAP $0.25 after a {M(IMP)} impairment of the goodwill of Skype, more than the year's {M(FIVE[2007][2007]['net'])} of net income (the AAPL "
                   f"FY2002 test). The FY2007 10-K gives the charge's effect ('{Q_EFFECT}'), not an EPS without it, and none is derived (the NKE FY2018 rule); the "
                   "non-GAAP $1.53 also leaves out stock-based compensation and amortization")
    v = dict(published=KPUB[fy], published_note=f"FY{fy} 10-K", fiscal_year="the calendar year", company="eBay Inc.", exchange="Nasdaq", fy_label=f"FY{fy % 100:02d}",
             business_line="online marketplaces, payments (PayPal) and communications (Skype)",
             sources=[KID[f] for f in sorted(set(rs.values()), reverse=True)],
             eps_normalized={str(y): FIVE[f][y]["eps"] for y, f in rs.items() if y not in out},
             eps_published={str(y): KPUB[f] for y, f in rs.items() if y not in out},
             revenue_usd_b={str(y): FIVE[f][y]["rev"] / 1e6 for y, f in rs.items()},
             diluted_shares_m={str(y): FIVE[f][y]["shares_k"] / 1000 for y, f in rs.items()},
             shares_published={str(y): KPUB[f] for y, f in rs.items()},
             normalization=("GAAP diluted EPS before the cumulative effect of accounting changes, to the cent as printed, each year from the latest 10-K that reports it"
                            + ex_note),
             pe_window_start="1998-09-24",
             prev_fy_op_margin=r2(d["op"] / d["rev"] * 100), prev_fy_op_margin_note=f"{M(d['op'])} of {M(d['rev'])} (FY{fy} 10-K)",
             prev_fy_op_margin_like=r2((d["op"] + imp) / d["rev"] * 100),
             prev_fy_pretax_margin=r2((pre + imp) / d["rev"] * 100),
             prev_fy_pretax_margin_note=f"income before income taxes {M(pre)}" + (f" before the {M(imp)} goodwill impairment" if imp else ""),
             prev_fy_gross_margin=r2(d["gp"] / d["rev"] * 100), prev_fy_sales_growth=r1(pct(d0["rev"], d["rev"])),
             tax_rate=round(tax / (pre + imp), 4), tax_note=f"provision {M(tax)} over the same pre-tax income",
             groups=[[nm, round(x / 1e6, 6), None if not x0 else r1(pct(x0, x))] for nm, x, x0 in seg], groups_basis=f"FY{fy % 100:02d} net revenues by segment ({KID[fy]})",
             fcf_label=f"FY{fy % 100:02d}", fcf_b=round((cf[1][-1] + cx[1][-1]) / 1e6, 4),
             fcf_note=f"cash from operations {M(cf[1][-1])} less purchases of property and equipment {M(-cx[1][-1])}",
             cash_return_text=f"FY{fy % 100:02d} stock repurchases {M(-rp[1][-1])}; no dividend ('{w['dividend']}', FY{fy} 10-K); '{w['buyback']}'",
             dividend_annual=0.0, dividend_note=f"none: '{w['dividend']}' (FY{fy} 10-K)",
             kind="DURABLE",
             why=(f"the FY{fy} 10-K opens 'Our purpose is ...', and describes its trade so: '{w['business']}'".replace("opens 'Our purpose is ...', and ", "")
                  + f"; rivals: '{w['rivals']}'; demand: '{w['cycle']}'; the word cyclical is not in that 10-K"))
    if out:
        v["eps_excluded"] = {"2007": dict(gaap=0.25, reason="the AAPL FY2002 test", impairment_k=IMP, net_income_k=FIVE[2007][2007]["net"])}
    VINT.append(v)

# ── the quarterly prints ──────────────────────────────────────────────────────────────────────────────────────────────────────────
NEXT = {q: r for q, r in zip(list(REL), ["Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09", "Q4 FY09"])}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PRINTS, GUIDES, SALES = [], [], {}
for q, (sid, acc, pub, at) in REL.items():
    p, L = R[q], lines(R[q])
    n, fy = int(q[1]), 2000 + int(q[-2:])
    h = next(k for k, ln in enumerate(L) if re.match(r"Unaudited Condensed Consolidated Statement of (\(Loss\) )?Income", ln.strip()))
    a, b = statement(p, 2, h, h + 30)                                # year-ago quarter, latest quarter
    cols = next(x for x in L[h:h + 8] if re.match(rf"{fy - 1} \| {fy}\b", x))
    note(p, cols)
    eps = row(p, "Diluted", 2, h, h + 32)
    j = L.index(eps[0], h)
    sh = row(p, "Diluted", 2, j + 1, j + 6)
    five = row(p, "Total net revenues", 5)[1]
    assert (five[0], five[4]) == (a["rev"], b["rev"]), q
    seg = {}
    for nm in ("Marketplaces", "Payments", "Communications"):        # the segment table: the last row of that name before the table's own total
        k = next(k for k in range(len(L)) if label(L[k]) == "Marketplaces" and len(nums(L[k])) >= 5 and any(
            label(x) == "Total net revenues" for x in L[k + 1:k + 14]) and not any("Total net transaction" in x or "Total marketing" in x for x in L[k + 1:k + 14]))
        s = row(p, nm, 5, k, k + 14)
        seg[nm] = s[1]
    assert abs(sum(v[4] for v in seg.values()) - b["rev"]) < 1.5, (q, seg)
    g1 = opt(p, "Gross Merchandise Volume", 5)
    if g1[0] is None:                                                # from January 2009 the releases print it without vehicles, and vehicles beside it
        x1 = row(p, ("Gross Merchandise Volume (excluding vehicles)", "Gross Merchandise Volume (excludingvehicles)"), 5)[1]
        x2 = row(p, "Vehicles Gross Merchandise Volume", 5)[1]
        gmv, gmv_note = [u + w for u, w in zip(x1, x2)], f"${x1[4]:,.0f}M without vehicles and ${x2[4]:,.0f}M of vehicles"
    else:
        gmv, gmv_note = g1[1], "vehicles included"
    tpv = row(p, ("Net total payment volume", "Total payment volume"), 5)
    tname = label(tpv[0]).lower()
    act = row(p, "Active Users", 5)[1]
    bs = next(k for k, ln in enumerate(L) if "Condensed Consolidated Balance Sheet" in ln)
    cash = [row(p, x, 2, bs, bs + 32)[1][1] for x in ("Cash and cash equivalents", "Short-term investments", "Long-term investments")]
    debt = opt(p, "Borrowings from credit agreement", 2, bs, bs + 32)
    fxs = next(m.group(0) for m in [re.search(r"[^.|]*foreign currency (?:translation of|movements against the dollar negatively)[^.]*?approximately \$[\d.]+ million"
                                               r"(?: and \$[\d.]+ million, respectively)?", x) for x in L] if m and "et revenues" in m.group(0)).strip()
    fxs = re.sub(r"^\(\d\) ", "", fxs)
    quote(p, fxs)
    SALES[q] = b["rev"]
    if f"{q[:4]}{q[4:6]}" and f"Q{n} FY{(fy - 1) % 100:02d}" in SALES:
        assert SALES[f"Q{n} FY{(fy - 1) % 100:02d}"] == a["rev"], q
    raw = dict(sales_k=b["rev"], sales_prior_k=a["rev"], sales_prev_q_k=five[3], gross_profit_k=b["gp"], gross_profit_prior_k=a["gp"],
               op_income_k=b["op"], op_income_prior_k=a["op"], opex_k=b["opex"], opex_prior_k=a["opex"], gmv_m=gmv[4], gmv_prior_m=gmv[0])
    gm, gm0, om, om0 = b["gp"] / b["rev"] * 100, a["gp"] / a["rev"] * 100, b["op"] / b["rev"] * 100, a["op"] / a["rev"] * 100
    notes = []
    if b["gw"]:
        notes.append(f"operating income holds the {M(b['gw'])} impairment of Skype's goodwill; without it {M(b['op'] + b['gw'])}")
    if a["gw"]:
        notes.append(f"the year-ago quarter holds the {M(a['gw'])} impairment of Skype's goodwill")
    if b["restr"]:
        notes.append(f"restructuring {M(b['restr'])} in operating income, not in the expense signal")
    pr = dict(quarter=q, q=n, fy=fy, published=pub, source=sid, release=f"{sid}, released after the close of {at[:10]}", raw=raw,
              sales_b=round(b["rev"] / 1e6, 4), sales_pct=r1(pct(a["rev"], b["rev"])), seq_pct=r1(pct(five[3], b["rev"])),
              gmv_b=round(gmv[4] / 1000, 3), gmv_pct=r1(pct(gmv[0], gmv[4])),
              gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
              opex_pct=r1(pct(a["opex"], b["opex"])), opex_gap_pp=r1(pct(a["opex"], b["opex"]) - pct(a["rev"], b["rev"])),
              eps_q=eps[1][1], eps_q_prior=eps[1][0], diluted_shares_m=sh[1][1] / 1000,
              cash_b=round(sum(cash) / 1e6, 3),
              debt_note=(f"borrowings of {M(debt[1][1])} under the credit agreement" if debt[0] else "no line for borrowings on the release's balance sheet"),
              sales_note=(f"{M(b['rev'])} against {M(a['rev'])}; " + ", ".join(f"{nm} {M(v[4])} ({pct(v[0], v[4]):+.0f}%)" for nm, v in seg.items()) + f"; '{fxs}'"),
              gmv_note=(f"gross merchandise volume ${gmv[4]:,.0f}M against ${gmv[0]:,.0f}M ({gmv_note}); {tname} ${tpv[1][4]:,.0f}M against ${tpv[1][0]:,.0f}M "
                        f"({pct(tpv[1][0], tpv[1][4]):+.0f}%); active users {act[4]:g}M against {act[0]:g}M"),
              eps_note=f"GAAP diluted EPS {E(eps[1][1])} against {E(eps[1][0])}",
              shares_note=f"{sh[1][1] / 1000:,.1f}M diluted shares" + (" (a loss: the basic count)" if b["net"] < 0 else ""),
              note="; ".join(notes),
              next_print=f"{NEXT[q]} release, for the quarter ending {QEND[n % 4 + 1]}, {fy + (1 if n == 4 else 0)}")
    if n == 4:
        x = statement(p, 4, h, h + 30)
        A, B = x[2], x[3]
        fe, fs = row(p, "Diluted", 4, h, h + 32)[1][3], row(p, "Diluted", 4, j + 1, j + 6)[1][3]
        cf = row(p, "Net cash provided by operating activities", 4)[1][3]
        ptx = row(p, "Income before income taxes", 4, h, h + 30)[1][3]
        tax = -row(p, "Provision for income taxes", 4, h, h + 30)[1][3]
        fa = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", revenue_usd_b=B["rev"] / 1e6, diluted_shares_m=fs / 1000,
                  op_margin=r2(B["op"] / B["rev"] * 100), op_margin_note=f"{M(B['op'])} of {M(B['rev'])} ({q} release)",
                  op_margin_like=r2((B["op"] + B["gw"]) / B["rev"] * 100),
                  pretax_margin=r2((ptx + B["gw"]) / B["rev"] * 100),
                  pretax_margin_note=f"income before income taxes {M(ptx)}" + (f" before the {M(B['gw'])} goodwill impairment" if B["gw"] else ""),
                  gross_margin=r2(B["gp"] / B["rev"] * 100), sales_growth=r1(pct(A["rev"], B["rev"])),
                  tax_rate=round(tax / (ptx + B["gw"]), 4), tax_note=f"provision {M(tax)} over the same pre-tax income")
        if fy == 2007:
            assert fe == 0.25 and B["gw"] == IMP
            fa.update(eps_normalized=None, eps_gaap=fe,
                      excluded_note=(f"FY2007 is left out: GAAP $0.25 after a {M(IMP)} impairment of the goodwill of Skype, more than the year's {M(B['net'])} of net income (the AAPL "
                                     "FY2002 test); the release gives no EPS without that charge alone, and its non-GAAP $1.53 also leaves out stock-based compensation and amortization"))
            fa["normalization_note"] = fa["excluded_note"]
            assert row(p, "Non-GAAP", 4)[1][3] == 1.53
        else:
            fa.update(eps_normalized=fe, normalization_note=f"FY{fy % 100:02d} ${fe:.2f} as reported in the {q} release")
        assert (B["rev"], fe, fs) == (FIVE[fy][fy]["rev"], FIVE[fy][fy]["eps"], FIVE[fy][fy]["shares_k"]), q
        pr["fy_actual"] = fa
    PRINTS.append(pr)

    # ── the guidance of the same release: the table of GAAP and non-GAAP ranges, the sentences quoted ──
    i = next(k for k, ln in enumerate(L) if ln.startswith("The guidance figures provided below"))
    blocks = [k for k in range(i, i + 16) if re.match(r"(Three months|Three Months|Year) ending", L[k], re.I)]
    nq = NEXT[q]

    def guide_row(k, lab):
        end = min([b for b in blocks if b > k] + [k + 7])
        ln = next((x for x in L[k:end] if re.sub(r"\s*\([a-z]\)$", "", x.split(" | ")[0].strip()) in lab), None)
        if ln is None:
            return None, None
        note(p, ln)
        v = [float(x.replace(",", "")) for x in re.findall(r"[\d,]*\.?\d+", " | ".join(ln.split(" | ")[1:]))]
        return ln, v

    qe = QEND[int(nq[1])]
    kq = next(k for k in blocks if L[k].lower().startswith("three") and f"{qe}, 20{nq[-2:]}" in L[k])
    note(p, L[kq])
    lv = guide_row(kq, ("Net revenues", "Revenues"))
    eq = guide_row(kq, ("Diluted EPS",))
    assert len(lv[1]) == 4 and lv[1][:2] == lv[1][2:] and len(eq[1]) == 4, (q, lv, eq)
    sent = [m.group(0) for ln in L[:i] for m in [re.search(r"eBay (?:now )?expects (?:consolidated )?net revenues.*?billion(?: to \$[\d.]+ billion)?(?= with|\.)", ln)] if m]
    qs = [s for s in sent if len({f"{x / 1000:.3f}" for x in lv[1][:2]} & set(re.findall(r"\d\.\d{3}", re.sub(r"(\d\.\d\d)\b(?!\d)", r"\g<1>0", s)))) == 2]
    assert len(qs) == 1, (q, sent, lv)
    quote(p, qs[0])
    prior = five[1] / 1000                   # the release's own five-quarter row: the quarter a year before the guided one
    g = dict(fy=2000 + int(nq[-2:]), published=pub, source=sid, doc=f"{q} release, {at[:10]}", quarter=nq, level_m=lv[1][:2],
             prior_label=f"Q{nq[1]} FY{int(nq[-2:]) - 1:02d}", prior_sales_m=prior, yoy_pct=[r1(pct(prior, x)) for x in lv[1][:2]], quote=qs[0],
             eps_q_gaap=eq[1][:2], eps_q_non_gaap=eq[1][2:])
    ky = [k for k in blocks if L[k].lower().startswith("year")]
    if ky:
        k = ky[0]
        yy = int(L[k][-4:])
        assert yy == g["fy"] or (n == 3 and yy == g["fy"]), (q, yy)
        note(p, L[k])
        rv, mg, ep = guide_row(k, ("Net revenues",)), guide_row(k, ("Operating margin",)), guide_row(k, ("Diluted EPS",))
        ys = [s for s in sent if s != qs[0]]
        assert len(ys) == 1 and len(rv[1]) == 4 and len(ep[1]) == 4 and len(mg[1]) == 2, (q, sent, rv, ep, mg)
        quote(p, ys[0])
        g.update(rev_guide_m=rv[1][:2], rev_quote=ys[0], op_margin_guide_pct=mg[1][0], margin_row=mg[0], eps_guide=ep[1][:2], eps_row=ep[0], eps_non_gaap=ep[1][2:])
        if yy == 2007 and q == "Q3 FY07":          # the only fiscal-year guide with the goodwill impairment in it
            share = IMP / (sum(rv[1][:2]) / 2 * 1000) * 100
            g.update(margin_charge_k=IMP, margin_like_pct=r2(mg[1][0] + share),
                     eps_guide_note=f"the range holds the {M(IMP)} goodwill impairment of the quarter; the July range, before it, was $1.08-1.12")
            assert GUIDES[-1]["eps_guide"] == [1.08, 1.12]
    if q == "Q3 FY09":
        g["quarter_note"] = quote(p, "These amounts assume a mid-quarter close date for the pending sale of Skype and do not reflect the gain on the pending sale of Skype of approximately $1.0 billion.")
    GUIDES.append(g)
for g, nxt in zip(GUIDES, PRINTS[1:]):       # each guided quarter's year-ago figure equals the year-ago column of its own release
    assert g["quarter"] == nxt["quarter"] and abs(g["prior_sales_m"] - nxt["raw"]["sales_prior_k"] / 1000) < 1e-9, g["quarter"]

# ── notices: words that give no number for a field a model reads (text only) ────────────────────────────────────────────────────────────
NOTICES = []
for k, until, s, intro in (
        ("q3_words", "next print", "it expects to hit the low end of its Q3 2008 revenue guidance and exceed GAAP and non-GAAP earnings per share guidance",
         "on October 6, 2008 the company said {q}: words, so the numeric ranges stand"),
        ("plan_2011", "end", "Total company revenues are expected to reach $10 billion to $12 billion in 2011, up from $8.5 billion in 2008, led by strong PayPal growth, Skype and other ecommerce formats.",
         "the outlook of March 11, 2009 is for 2011 ({q}), so it sets no field of the current year"),
        ("skype_deal", "skype_close", "eBay is expected to receive approximately $1.9 billion in cash upon the completion of the sale and a note from the buyer in the principal amount of $125 million.",
         "on September 1, 2009 the company agreed to sell Skype ({q}); its revenues stay in the figures as published"),
        ("skype_close", "end", "completed the previously announced sale of the share capital of Skype Luxembourg Holdings S.à.r.l.",
         "the sale of Skype closed on November 19, 2009 ({q}); the figures up to the latest release include it")):
    sid, acc, pat, pub, at, title = OTHER[k]
    p = N[k]
    quote(p, s)
    NOTICES.append(dict(id=k, published=pub, source=sid, until=until, text=intro.format(q=f"'{s}'")))

# ── the price tables the 10-Ks print (price_check_ebay.py): high and low sale prices by quarter, each on its own filing's share basis ─────────
PRICES = {}
RAWTXT = {1998: "10-K405__1", 1999: "10-K__1", 2000: "10-K__f70837e10-k.txt"}
for fy in range(1998, 2009):
    sid = KID[fy]
    q4 = {}
    if fy <= 2000:
        with open(os.path.join(DIR, "tenk", TENK[fy][1], RAWTXT[fy]), encoding="utf-8", errors="replace") as fh:
            t = fh.read()
        t = t[re.search(r"high\s+and\s+low\s+sales?\s+prices", t).start():][:2600]
        for ys, body in re.findall(r"Year Ended December 31, (\d{4})(.*?)(?=Year Ended December 31|</TABLE>)", t, re.S):
            for nm, hi, lo in re.findall(r"(First|Second|Third|Fourth) Quarter[^.\d]*(?:\(from September 24, 1998\))?\.*\s*\$?\s*([\d.]+)\s+\$?\s*([\d.]+)", body):
                q4[f"{ys}Q{['First', 'Second', 'Third', 'Fourth'].index(nm) + 1}"] = [float(hi), float(lo)]
    else:
        L = lines(K[fy])
        i = next(k for k, ln in enumerate(L) if ln.strip() == "High | Low")
        y = None
        for ln in L[i:i + 12]:
            m = re.match(r"Year [Ee]nded December 31, (\d{4})", ln)
            y = m.group(1) if m else y
            m = re.match(r"(First|Second|Third|Fourth) Quarter \| ([\d.]+) \| ([\d.]+)", ln)
            if m:
                note(K[fy], ln)
                q4[f"{y}Q{['First', 'Second', 'Third', 'Fourth'].index(m.group(1)) + 1}"] = [float(m.group(2)), float(m.group(3))]
    assert len(q4) == (2 if fy == 1998 else 6 if fy == 1999 else 8), (fy, q4)
    PRICES[sid] = dict(filed=KPUB[fy], quarters=q4)

SPLITS = [  # effective dates as Yahoo books them (asserted by the builder), each ratio from a filing's own words
    ("1999-03-02", 3, "three-for-one", KID[1998]), ("2000-05-25", 2, "two-for-one", KID[2000]),
    ("2003-08-29", 2, "two-for-one", KID[2003]), ("2005-02-17", 2, "two-for-one", KID[2004])]
for y in range(1997, 2009):          # the EPS basis: a year's figure times the later splits' ratio equals the figure on the earlier basis, to the cent
    fs = [f for f in FIVE if y in FIVE[f]]
    for a, b in zip(fs, fs[1:]):
        k = math.prod(r for d, r, *_ in SPLITS if KPUB[a] < d <= KPUB[b])
        assert abs(FIVE[b][y]["shares_k"] / FIVE[a][y]["shares_k"] - k) < 1e-4, (y, a, b, k)

SHEET = {
    "_doc": ("Dated facts for eBay Inc. (Nasdaq: EBAY, CIK 1065088), written by retro/generators/ebay/gen_ebay.py from the filings; do not edit by hand. $ thousands in 'raw' "
             "and '_k' fields, $ millions in '_m', $ billions in '_b'. See retro/README.md, EBAY."),
    "ticker": "EBAY", "sources": SRC, "splits": [dict(effective=d, ratio=r, label=l, source=s) for d, r, l, s in SPLITS],
    "history_vintages": VINT, "prints": PRINTS, "guides": GUIDES, "notices": NOTICES, "events": [], "dividends": [], "distributions": [], "company_names": [],
    "rule_t": RULE_T, "one_off_tests": ONE_OFF, "printed_prices": PRICES,
}
new = json.dumps(SHEET, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_ebay.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == new
    print("EBAY.json", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print("wrote", OUT, f"{len(PRINTS)} prints, {len(GUIDES)} guides, {len(VINT)} vintages, {sum(map(len, CHECKLIST.values()))} strings to check")
