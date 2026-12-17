#!/usr/bin/env python3
"""Extend retro/facts/DUK.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is unchanged.

The discipline of the earlier sheets (gen_duk.py to gen_duk_1821.py; retro/README.md, "DUK" to "DUK 2022-2026"): every raw figure from its
own row by label, every growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and a
verbatim checklist written. Run (the downloads, CIK 1326160):

    python3 retro/tools/edgar.py index 1326160 <dir>
    python3 retro/tools/edgar.py fetch 1326160 <dir> --from 2022-01-01 --to 2026-12-11 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 1326160 <dir> --from 2021-01-01 --to 2021-12-31 --acc 0001326160-21-000228   # the Q3 2021 release
    python3 -I retro/generators/duk/gen_duk_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/DUK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_duk_2226.json

--facts-in is the 2008-2021 sheet (default: retro/facts/DUK.json, which must then hold no fact published in 2022 or later). What it appends:
five history vintages (the FY2021-FY2025 10-Ks, whose Item 6 is 'not applicable': each statement of operations' three years of revenue,
continuing EPS, pre-tax income, tax and diluted shares, the dividend from the EPS note, the years no longer printed carried with their own
sources and dates), each year from 2021 at the company's adjusted EPS from the latest Q4 release that prints it, as the measure still removes
only special items and every special item of 2021-2025 is a listed one-off (the ACN rule, as 2006-2007 and 2017-2020 were read): FY2021 at
$5.24 from the Q4 2021 release, then at $4.99 from the Q4 2022 release, which restates it without the Commercial Renewables business
(discontinued operations from that release; 'restates'); the twenty earnings releases of Q4 2021 to Q3 2026 (each a print, the Q4 ones with
their full year until the 10-K; adjusted EPS from each release's earnings variances table; the franchise segment's EBIT on the old definition
from the condensed consolidating statements of operations; Duke Energy Carolinas' GWh sales from the electric operating statistics); every
adjusted EPS guidance range ('measure_note'), the 8-K of 2023-06-12's reaffirmation included; the dividend rates (the Q3 10-Qs); the year
notes; and each vintage's reading of every live theme on its own 10-K's words ('theme_reads', GENAI and GLP1 added).
"""
import argparse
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/DUK.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/DUK.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_duk_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-11"
CIK = 1326160
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "DUK.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))
assert all(s["published"] < START for s in old["sources"].values()), "the input sheet already holds a fact of 2022 or later"
OLD_ID = {s["accession"]: k for k, s in old["sources"].items()}
COMPANY = "Duke Energy Corporation"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sentence(p, pattern):
    """The first sentence of the filing matching `pattern` (a regex), quoted and on the checklist."""
    t = " ".join(lines(p))
    m = re.search(pattern, t)          # the match, then its sentence (no '.' on either side up to the next period): linear time
    assert m, (p, pattern)
    a = t.rfind(".", 0, m.start()) + 1
    b = t.find(".", m.end())
    assert b > 0, (p, pattern)
    return quote(p, t[a:b + 1].strip())


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "---", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


FOOT = re.compile(r"\s*\([a-z]\)(\s*\([a-z]\))*$")


def label_of(cell):
    return FOOT.sub("", cell.strip()).strip()


def row(p, labels, start=0, cols=None, stop=None, take=None):
    """The first row from `start` whose label (footnote marks dropped, case ignored) is one of `labels`: its numeric cells (the first
    `take` cells only, when given)."""
    labels = [labels] if isinstance(labels, str) else labels
    want = {x.lower() for x in labels}
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if label_of(cells[0]).lower() in want and len(cells) > 1:
            raw = [c for c in cells[1:] if c.strip()]
            vals = [num(c) for c in (raw[:take] if take else raw)]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels, start))


def rowr(p, regex, start=0, stop=None):
    """The first row from `start` whose label matches `regex`: (label, numeric cells; '(3.5 | %)' pairs joined)."""
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if re.match(regex, label_of(cells[0])) and len(cells) > 1:
            CHECK.setdefault(p, []).append(x)
            vals = []
            for c in cells[1:]:
                if c in ("%)",) or not c:
                    continue
                vals.append(c)
            return label_of(cells[0]), vals
    raise AssertionError((p, regex, start))


def find(p, exact, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def findp(p, prefix, start=0, nth=0, ci=False):
    f = (lambda x: x.lower().startswith(prefix.lower())) if ci else (lambda x: x.startswith(prefix))
    return [i for i, x in enumerate(lines(p)) if i >= start and f(x)][nth]


def findr(p, regex, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and re.match(regex, x, re.I)][nth]


def published(acc, lo=START):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert lo <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})", when


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


PENDING = []


def source(acc, p, title, supports):
    PENDING.append((published(acc)[0], acc, p, title, supports))
    return acc


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
# a negative year-ago figure: growth measured on its absolute value (the CAT and SPGI rule, as build_duk.py's EPS growth)
gpct = lambda a, b: pct(a, b) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2021: "0001326160-22-000072", 2022: "0001326160-23-000073", 2023: "0001326160-24-000037", 2024: "0001326160-25-000072",
        2025: "0001326160-26-000014"}
P_K = {fy: path(acc, "10-K__*.rows.txt") for fy, acc in TENK.items()}
for fy, acc in TENK.items():
    source(acc, P_K[fy], f"Duke Energy Corporation FY{fy} Form 10-K",
           "Item 6 'not applicable', so the statement of operations' three years (revenue, continuing EPS, pre-tax income, tax, diluted "
           "shares) and the EPS note's dividends; the statement of cash flows, the segment note, Item 7's franchise segment tables, Items 1, "
           "1A and 5")
RELEASES = [((2021, 4), "0001326160-22-000007"), ((2022, 1), "0001326160-22-000177"), ((2022, 2), "0001326160-22-000244"),
            ((2022, 3), "0001326160-22-000277"), ((2022, 4), "0001326160-23-000031"), ((2023, 1), "0001326160-23-000146"),
            ((2023, 2), "0001326160-23-000171"), ((2023, 3), "0001326160-23-000188"), ((2023, 4), "0001326160-24-000031"),
            ((2024, 1), "0001326160-24-000103"), ((2024, 2), "0001326160-24-000164"), ((2024, 3), "0001326160-24-000179"),
            ((2024, 4), "0001326160-25-000040"), ((2025, 1), "0001326160-25-000148"), ((2025, 2), "0001326160-25-000165"),
            ((2025, 3), "0001326160-25-000190"), ((2025, 4), "0001326160-26-000007"), ((2026, 1), "0001326160-26-000022"),
            ((2026, 2), "0001326160-26-000037"), ((2026, 3), "0001326160-26-000048")]
REL_P, REL_ACC = {}, {}
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    REL_P[(fy, q)], REL_ACC[(fy, q)] = p, acc
    source(acc, p, f"Duke Energy Q{q} {fy} earnings release (8-K Item 2.02, exhibit 99.1)",
           f"Q{q} {fy} reported and adjusted EPS (the earnings variances table), the reconciliation of reported to adjusted EPS and its "
           "special items, shares, the franchise segments' operating income and total other income and expenses (the condensed "
           "consolidating statements of operations), Duke Energy Carolinas' GWh sales, the consolidated statement of operations and every "
           "guidance sentence" + (", the full year" if q == 4 else ""))
P_Q321 = path("0001326160-21-000228", "EX-99.1__*.rows.txt")        # the Q3 2021 release (an earlier source), for Q4 2021's net income
TENQ_DIV = {(2022, 3): "0001326160-22-000279", (2023, 3): "0001326160-23-000191", (2024, 3): "0001326160-24-000181",
            (2025, 3): "0001326160-25-000192", (2026, 3): "0001326160-26-000051"}
P_Q = {k: path(acc, "10-Q__*.rows.txt") for k, acc in TENQ_DIV.items()}
for (fy, q), acc in TENQ_DIV.items():
    source(acc, P_Q[(fy, q)], f"Duke Energy Q{q} {fy} Form 10-Q",
           f"the dividends declared per common share for the three months ended September 30, {fy} (the first filing that states the rate)")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def statement10k(p, fy):
    """The 10-K's consolidated statement of operations: revenue, pre-tax income, tax, continuing EPS (diluted), diluted shares for its
    three years."""
    h0 = [i for i, x in enumerate(lines(p)) if x == "CONSOLIDATED STATEMENTS OF OPERATIONS" and lines(p)[i - 1] == "DUKE ENERGY CORPORATION"][0]
    st = [i for i, x in enumerate(lines(p)) if i > h0 and label_of(x.split("|")[0]).lower() == "income from continuing operations before income taxes"][0]
    assert st < h0 + 40, (fy, h0, st)
    hdr = [x for x in lines(p)[st - 40:st] if re.match(r"^\(in millions, except per.share amounts\) \| 20\d\d \| 20\d\d \| 20\d\d$", x, re.I)][-1]
    assert [int(y) for y in re.findall(r"20\d\d", hdr)] == [fy, fy - 1, fy - 2], (fy, hdr)
    CHECK.setdefault(p, []).append(hdr)
    rv = row(p, "Total operating revenues", st - 30, 3, st)
    pt = row(p, "Income From Continuing Operations Before Income Taxes", st, 3, st + 1)
    tax = row(p, ["Income Tax Expense From Continuing Operations", "Income Tax (Benefit) Expense From Continuing Operations",
                  "Income Tax Expense (Benefit) From Continuing Operations"], st, 3, st + 2)
    k = findr(p, r"Income from continuing operations (attributable|available) to Duke Energy Corporation common stockholders$", st)
    assert k < st + 16, (fy, k)
    eps = row(p, ["Diluted", "Basic and Diluted"], k, 3, k + 3)
    w = findp(p, "Weighted average shares outstanding", k, 0, True)
    assert w < k + 12, (fy, w)
    sh = row(p, ["Diluted", "Basic and Diluted"], w, 3, w + 3)
    return {fy - j: {"rev_m": rv[j], "pt_m": pt[j], "tax_m": tax[j], "eps": eps[j], "shares": sh[j]} for j in range(3)}


def selected(p, fy):
    """Item 6 is 'not applicable' in every 10-K of the range: the statement of operations' three years, the dividends from the EPS note."""
    out = statement10k(p, fy)
    s = [i for i, x in enumerate(lines(p)) if x.upper().startswith("ITEM 6. SELECTED FINANCIAL DATA")][-1]
    assert lines(p)[s + 1] == quote(p, "This is not applicable for any of the Duke Energy Registrants."), (fy, lines(p)[s + 1])
    n = findp(p, "Dividends declared per common share")
    d = row(p, "Dividends declared per common share", n, 3, n + 1)
    e = findr(p, r"EPS from continuing operations available to Duke Energy (Corporation )?common stockholders$", n - 12)
    assert e < n and row(p, ["Basic and Diluted", "Basic and diluted"], e, 3, e + 2) == [out[y]["eps"] for y in (fy, fy - 1, fy - 2)], fy
    for j, y in enumerate((fy, fy - 1, fy - 2)):
        out[y]["div"] = d[j]
    return out


SEL = {fy: selected(P_K[fy], fy) for fy in P_K}
for fy in SEL:
    print("SEL", fy, {y: (d["eps"], d["rev_m"], d["shares"], d["div"]) for y, d in SEL[fy].items()})
OLDV = old["history_vintages"][-1]
assert {y: round(SEL[2021][y]["rev_m"] / 1000, 3) for y in (2019, 2020)} == {int(k): v for k, v in OLDV["revenue_usd_b"].items() if k in ("2019", "2020")}


def segtable(p, fy):
    """Item 7's franchise tables: EBIT on the old definition (operating income plus other income and expenses) of Electric Utilities and
    Infrastructure plus Gas Utilities and Infrastructure, and Duke Energy Carolinas' GWh sales, for fy and fy-1 (variance columns skipped)."""
    s = [i for i, x in enumerate(lines(p)) if re.match(r"Duke Energy Carolinas.{0,2} (GWh sales|Gigawatt-[Hh]ours \(GWh\) sales)", x)][0]
    g = row(p, label_of(lines(p)[s].split("|")[0]), s, None, s + 1)
    oi = row(p, ["Operating Income"], s - 14, None, s)
    ot = row(p, ["Other Income and Expenses, net", "Other Income and Expenses"], s - 14, None, s)
    k = find(p, "Gas Utilities and Infrastructure", s)
    oi2 = row(p, "Operating Income", k, None, k + 16)
    ot2 = row(p, ["Other Income and Expenses", "Other Income and Expenses, net"], k, None, k + 16)
    e = {fy: oi[0] + ot[0] + oi2[0] + ot2[0], fy - 1: oi[1] + ot[1] + oi2[1] + ot2[1]}
    return {"ebit": e, "gwh": {fy: g[0], fy - 1: g[1]},
            "parts": "Electric Utilities and Infrastructure plus Gas Utilities and Infrastructure"}


UT = {fy: segtable(P_K[fy], fy) for fy in P_K}


def segblock(p, fy):
    """The segment note's unaffiliated revenues for fy and fy-1: {segment: revenue} with the consolidated total."""
    out = {}
    for y in (fy, fy - 1):
        s = find(p, f"Year Ended December 31, {y}", findp(p, "Unaffiliated", 0, 0, True) - 40)
        k = [i for i in range(s, s + 8) if lines(p)[i].lower().startswith("unaffiliated revenues")][0]
        hdr = " ".join(lines(p)[s + 1:k])
        assert "Electric" in hdr, (fy, hdr)
        cr = "Commercial" in hdr          # the Commercial Renewables column, to the FY2021 10-K
        v = row(p, ["Unaffiliated revenues", "Unaffiliated Revenues"], k, 7 if cr else 6, k + 1)
        names = ["Electric Utilities and Infrastructure", "Gas Utilities and Infrastructure"] + (["Commercial Renewables"] if cr else [])
        out[y] = dict(zip(names + ["Total reportable", "Other", "Eliminations", "Total consolidated"], v))
        assert out[y]["Total consolidated"] == SEL[fy][y]["rev_m"], (fy, y, v)
    return out


SEG = {fy: segblock(P_K[fy], fy) for fy in P_K}


def cashflow(p):
    h0 = [i for i, x in enumerate(lines(p)) if x == "CONSOLIDATED STATEMENTS OF CASH FLOWS" and lines(p)[i - 1] == "DUKE ENERGY CORPORATION"][0]
    s = findp(p, "CASH FLOWS FROM OPERATING ACTIVITIES", h0, 0, True)
    g = lambda labels: row(p, labels, s, 3)[0]
    rep = 0.0
    for x in lines(p)[s:s + 120]:
        if label_of(x.split("|")[0]).lower() in ("repurchase of common shares", "purchases of treasury shares", "repurchase of common stock"):
            rep = -row(p, label_of(x.split("|")[0]), s, 3)[0]
            break
    return {"ocf": g("Net cash provided by operating activities"), "capex": -g("Capital expenditures"),
            "div": -g("Dividends paid"), "rep": rep,
            "cash": g(["Cash and cash equivalents at end of period", "Cash, cash equivalents and restricted cash at end of period"])}


CF = {fy: cashflow(P_K[fy]) for fy in P_K}
for fy in P_K:
    assert not re.search(r"cyclical", " ".join(lines(P_K[fy])), re.I), fy               # DURABLE: no business called cyclical
Q_BIZ = {fy: sentence(P_K[fy], r"Duke Energy Corporation \(collectively with its subsidiaries, Duke Energy\)|Duke Energy is an energy company headquartered")
         for fy in P_K}
Q_GHG = {fy: sentence(P_K[fy], r"(greenhouse gas|GHG emissions|carbon dioxide)") for fy in P_K}
Q_LIST = {fy: sentence(P_K[fy], r"(common stock is listed for trading on the New York Stock Exchange|common stock of Duke Energy is listed and traded on the (New York Stock Exchange|NYSE)|is listed and traded on the New York Stock Exchange)") for fy in P_K}
Q_COAL = {fy: sentence(P_K[fy], r"(Large amounts of coal are purchased under (long-term|supply) contracts with mining operators|coal (is|are) purchased (primarily )?under (long-term|supply) contracts)") for fy in P_K}
WORDS = {fy: {w: len(re.findall(pat, " ".join(lines(P_K[fy])), re.I)) for w, pat in (
    ("cloud", r"\bcloud"), ("e-commerce", r"e-?commerce|online retail"), ("streaming", r"streaming"),
    ("own reserves", r"proved reserves|natural gas reserves|oil reserves|refiner"), ("coal reserves", r"coal reserves"),
    ("electric vehicle", r"electric vehicle"), ("crypto", r"crypto|bitcoin|blockchain|digital currenc"),
    ("artificial intelligence", r"artificial intelligence"), ("generative", r"generative"), ("GLP-1", r"GLP-1|obesity|weight.loss"))}
    for fy in P_K}
assert WORDS == {fy: {"cloud": 2 if fy == 2025 else 1, "e-commerce": 0, "streaming": 0, "own reserves": 0, "coal reserves": 1,
                      "electric vehicle": {2021: 2, 2022: 3, 2023: 5, 2024: 6, 2025: 5}[fy], "crypto": 0,
                      "artificial intelligence": {2024: 3, 2025: 1}.get(fy, 0), "generative": 3 if fy == 2025 else 0, "GLP-1": 0}
                 for fy in P_K}, WORDS
Q_CLOUD = {fy: sentence(P_K[fy], r"cloud service providers") for fy in P_K}
Q_CLOUD2 = sentence(P_K[2025], r"cloud computing and AI innovation campus")
Q_EV = {2021: sentence(P_K[2021], r"invest \$100 million in electric vehicle charging"),
        2022: sentence(P_K[2022], r"lease an eligible electric vehicle"),
        2023: sentence(P_K[2023], r"transformational electric vehicle and battery manufacturing facilities"),
        2024: sentence(P_K[2024], r"exclusion of electric vehicle revenue from the residential decoupling mechanism"),
        2025: sentence(P_K[2025], r"exclusion of electric vehicle revenue from the residential decoupling mechanism")}
Q_COALRES = {fy: sentence(P_K[fy], r"adequate domestic coal reserves") for fy in P_K}
Q_AI = {2024: sentence(P_K[2024], r"expected artificial intelligence revolution"),
        2025: sentence(P_K[2025], r"AI, including generative AI, may be used")}
Q_AI_DC = sentence(P_K[2025], r"capacity demands for AI expansion")
Q_AI_TECH = {2024: quote(P_K[2024], "Advancements in technology, including artificial intelligence;"),
             2025: quote(P_K[2025], "Advancements in technology, including AI;")}
EUI = "Electric Utilities and Infrastructure (regulated electric utilities in the Carolinas, Florida, Indiana, Ohio and Kentucky)"
BUSINESS = {
    2021: (EUI + ", Gas Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, gas storage and pipeline "
           "investments) and Commercial Renewables"),
    2022: (EUI + " and Gas Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, gas storage and pipeline "
           "investments); the Commercial Renewables business held for sale, in discontinued operations"),
    2023: (EUI + " and Gas Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, gas storage and pipeline "
           "investments); the Commercial Renewables business sold in 2023, in discontinued operations"),
    2024: (EUI + " and Gas Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, gas storage and pipeline "
           "investments)"),
    2025: (EUI + " and Gas Utilities and Infrastructure (Piedmont Natural Gas, gas distribution in Ohio and Kentucky, gas storage and pipeline "
           "investments)")}

PT_LABELS = ["Income From Continuing Operations Before Income Taxes", "(Loss) Income From Continuing Operations Before Income Taxes",
             "Income (Loss) From Continuing Operations Before Income Taxes", "Income Before Income Taxes", "(Loss) Income Before Income Taxes",
             "Income (Loss) Before Income Taxes", "Loss Before Income Taxes"]
NI_LABELS = ["Net Income Attributable to Duke Energy Corporation", "Net (Loss) Income Attributable to Duke Energy Corporation",
             "Net Income (Loss) Attributable to Duke Energy Corporation",
             "Segment Income / Other Net Loss / Net Income Attributable to Duke Energy Corporation"]
# ── releases ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def statement(p, q):
    """The (condensed) consolidated statement of operations: operating revenues, pre-tax income and net income attributable to Duke per
    column (quarter, year-ago quarter[, year to date, year-ago]; a Q4 release: three years)."""
    s = [i for i, x in enumerate(lines(p)) if re.search(r"CONSOLIDATED STATEMENTS OF OPERATIONS$", x.upper()) and "CONSOLIDATING" not in x.upper()][0]
    n = {1: 2, 2: 4, 3: 4, 4: 3}[q]
    rv = row(p, "Total operating revenues", s, n, s + 30)
    pt = row(p, PT_LABELS, s, n, s + 45)
    ni = row(p, NI_LABELS, s, n, s + 52)
    return rv, pt, ni


def consolidating(p):
    """The (condensed) consolidating statements of operations: {period title: {line: values by column}}, the columns asserted (the
    Commercial Renewables column to Q3 2022; from the Q4 2022 release the business is in discontinued operations and the column is gone,
    the year-ago columns as the release recasts them). Index 0 is Electric Utilities and Infrastructure, 1 Gas Utilities and
    Infrastructure, -1 the consolidated Duke Energy column."""
    out = {}
    for i, x in enumerate(lines(p)):
        if x.upper() not in ("CONDENSED CONSOLIDATING STATEMENTS OF OPERATIONS", "CONSOLIDATING STATEMENTS OF OPERATIONS"):
            continue
        title = next(y for y in lines(p)[i + 1:i + 4] if re.match(r"(Three|Six|Nine|Twelve) Months Ended|Years? Ended", y))
        h = next(j for j in range(i + 1, i + 6) if lines(p)[j].lower().startswith("(in millions)"))
        cols = [c.strip() for c in lines(p)[h].split("|")[1:]]
        cr = ["Commercial Renewables"] if "Commercial Renewables" in cols else []
        assert cols == ["Electric Utilities and Infrastructure", "Gas Utilities and Infrastructure"] + cr + ["Other",
                        "Eliminations/Adjustments", "Duke Energy"], (p, cols)
        n = len(cols)
        CHECK.setdefault(p, []).append(lines(p)[h])
        end = h + 40
        rv = row(p, "Total operating revenues", h, n, end)
        oi = row(p, ["Operating Income", "Operating Income (Loss)", "Operating (Loss) Income"], h, n, end)
        ot = row(p, ["Total Other Income and Expenses", "Total other income and expenses"], h, n, end)
        pt = row(p, PT_LABELS, h, n, end)
        assert title not in out, (p, title)
        out[title] = {"rev": rv, "oi": oi, "ot": ot, "pt": pt, "cols": cols}
    return out


def blocks(p, n):
    """To Q1 2018: the quarterly highlights' segment blocks: operating income plus other income and expenses of the two franchise segments
    (n columns)."""
    s = find(p, "QUARTERLY HIGHLIGHTS")
    ue = [0.0] * n
    for h_ in ("ELECTRIC UTILITIES AND INFRASTRUCTURE", "GAS UTILITIES AND INFRASTRUCTURE"):
        u = find(p, h_, s)
        oi = row(p, ["Operating Income", "Operating Income (Loss)"], u, n, u + 18)
        ot = row(p, ["Total other income and expenses", "Other Income and Expenses"], u, n, u + 19)
        ue = [ue[j] + oi[j] + ot[j] for j in range(n)]
    return ue


def shares(p, n):
    w = [i for i, x in enumerate(lines(p)) if x.lower() == "weighted average shares outstanding"][0]
    return row(p, ["Diluted", "Basic and Diluted"], w, n, w + 3)


def gwh(p):
    """Duke Energy Carolinas' GWh sales: the electric operating statistics' total consolidated sales row (quarter, year-ago[, period,
    year-ago period])."""
    lab, cells = rowr(p, r"Total Consolidated Electric Sales . Duke Energy Carolinas$")
    vals = [num(c) for c in cells if re.match(r"^[\d,]+$", c)]
    assert len(vals) in (2, 4), (p, cells)
    return vals


def variances(p, fy, q):
    """The earnings variances table's consolidated EPS (its last column) for the quarter and the year-ago quarter: reported, and adjusted
    where printed (a year without special items prints its reported row only, its adjusted equal). Q4: the year too."""
    out = {}
    for y in (fy, fy - 1):
        for per in (("QTD",) if q > 1 else ("YTD", "QTD")) + (("YTD",) if q == 4 else ()):
            for kind in ("Reported", "Adjusted", "Reported and Adjusted"):
                for word in ("Earnings", "Earnings (Loss)"):
                    lab = f"{y} {per} {kind} {word} Per Share"
                    hit = [x for x in lines(p) if x.startswith(lab + " |") or x.startswith(lab + ", Diluted |")]
                    if hit:
                        CHECK.setdefault(p, []).append(hit[0])
                        key = (y, "Q" if (per == "QTD" or q == 1) else "Y")
                        for k_ in (("Reported", "Adjusted") if kind == "Reported and Adjusted" else (kind,)):   # a year with no special item
                            assert key + (k_,) not in out, (p, key, k_)
                            out[key + (k_,)] = num(hit[0].split("|")[-1])
    for y in (fy, fy - 1):
        for per in ("Q",) + (("Y",) if q == 4 else ()):
            assert (y, per, "Reported") in out, (p, y, per, out)
            out.setdefault((y, per, "Adjusted"), out[(y, per, "Reported")])
    return out


ST, CONS, SH, GW, VAR = {}, {}, {}, {}, {}
for k in REL_P:
    p = REL_P[k]
    ST[k] = statement(p, k[1])
    CONS[k] = consolidating(p)
    SH[k] = shares(p, {1: 2, 2: 4, 3: 4, 4: 3}[k[1]])      # a Q4 release prints its three years only
    GW[k] = gwh(p)
    VAR[k] = variances(p, *k)
assert all(CONS[k] for k in REL_P)
ST321 = statement(P_Q321, 3)
# the Commercial Renewables column: in every release to Q3 2022, in none from the Q4 2022 release (discontinued operations)
assert [k for k in REL_P if any("Commercial Renewables" in c["cols"] for c in CONS[k].values())] == [k for k in REL_P if k <= (2022, 3)]

MEAS_SENT = {}
for k in REL_P:
    m = re.search(r"Adjusted earnings and adjusted (diluted )?EPS represent income (\(loss\) )?from continuing operations (attributable|available) to Duke "
                  r"Energy[^.]*?adjusted for the dollar and per.share impact of special items\.", " ".join(lines(REL_P[k])))
    assert m, k
    MEAS_SENT[k] = quote(REL_P[k], m.group(0))
Q_CRDISC = sentence(REL_P[(2022, 3)], r"segment will be presented as discontinued operations in Q4")
Q_CRDISC4 = sentence(REL_P[(2022, 4)], r"Discontinued operations primarily includes the estimated impairment on the sale of the Commercial Renewables business")
Q_NOFCST = {k: quote(REL_P[k], "Management does not forecast reported GAAP EPS and related long-term growth rates.") for k in REL_P
            if "Management does not forecast reported GAAP EPS" in " ".join(lines(REL_P[k]))}

NEXT = {(2021, 4): "Q1 2022 print (early May)", (2022, 1): "Q2 2022 print (early August)", (2022, 2): "Q3 2022 print (early November)",
        (2022, 3): "Q4 2022 print (February)", (2022, 4): "Q1 2023 print (early May)", (2023, 1): "Q2 2023 print (early August)",
        (2023, 2): "Q3 2023 print (early November)", (2023, 3): "Q4 2023 print (February)", (2023, 4): "Q1 2024 print (early May)",
        (2024, 1): "Q2 2024 print (early August)", (2024, 2): "Q3 2024 print (early November)", (2024, 3): "Q4 2024 print (February)",
        (2024, 4): "Q1 2025 print (early May)", (2025, 1): "Q2 2025 print (early August)", (2025, 2): "Q3 2025 print (early November)",
        (2025, 3): "Q4 2025 print (February)", (2025, 4): "Q1 2026 print (early May)", (2026, 1): "Q2 2026 print (early August)",
        (2026, 2): "Q3 2026 print (early November)", (2026, 3): "Q4 2026 print (February)"}
QT = {1: "Three Months Ended March 31, {y}", 2: "Three Months Ended June 30, {y}", 3: "Three Months Ended September 30, {y}",
      4: "Three Months Ended December 31, {y}"}
YT = ["Year Ended December 31, {y}", "Years Ended December 31, {y}", "Twelve Months Ended December 31, {y}",
      "Year Ended December {y}"]   # the Q4 2020 release prints "Year Ended December 2020"


def taxtable_pt(p):
    ks = [i for i, x in enumerate(lines(p)) if x.startswith("Reported Income From Continuing Operations Before Income Taxes")]
    assert len(ks) == 2, (p, ks)
    a = row(p, "Reported Income From Continuing Operations Before Income Taxes", ks[0], 2, ks[0] + 1)
    b = row(p, "Reported Income From Continuing Operations Before Income Taxes", ks[1], 2, ks[1] + 1)
    return a, b


def cons_get(k, title):
    return CONS[k][title]


def year_title(k, y):
    hit = [t.format(y=y) for t in YT if t.format(y=y) in CONS[k]]
    assert len(hit) == 1, (k, y, list(CONS[k]))
    return hit[0]


PRINTS = []
for (fy, q), acc in RELEASES:
    p = REL_P[(fy, q)]
    day, filed, when = published(acc)
    rv, pt, ni = ST[(fy, q)]
    v = VAR[(fy, q)]
    if True:
        c0, c1 = cons_get((fy, q), QT[q].format(y=fy)), cons_get((fy, q), QT[q].format(y=fy - 1))
        seg = (c0["oi"][0] + c0["ot"][0] + c0["oi"][1] + c0["ot"][1], c1["oi"][0] + c1["ot"][0] + c1["oi"][1] + c1["ot"][1])
        if q == 4:
            rev, revp, ptv, ptp = c0["rev"][-1], c1["rev"][-1], c0["pt"][-1], c1["pt"][-1]
            s3 = ST321 if fy == 2021 else ST[(fy, 3)]
            niv, nip = ni[0] - s3[2][2], ni[1] - s3[2][3]
            # the Q4 2022 release presents both years without the Commercial Renewables business (discontinued operations), so its
            # columns differ from the Q3 2022 release's nine months (with it): the release's own fourth quarters are used
            assert (rev, revp) == (rv[0] - s3[0][2], rv[1] - s3[0][3]) or fy == 2022, (fy, rev, revp)
            fig_src = ("the release's consolidating statements of operations for the two fourth quarters (the Duke Energy column, equal to the "
                       "year less the Q3 release's nine months" + ("; the year-ago quarter as the release recasts it without the Commercial "
                       "Renewables business" if fy == 2022 else "") + "; the franchise segments' columns); net income the year less the nine months")
        else:
            rev, revp, ptv, ptp, niv, nip = rv[0], rv[1], pt[0], pt[1], ni[0], ni[1]
            assert (c0["rev"][-1], c1["rev"][-1], c0["pt"][-1], c1["pt"][-1]) == (rev, revp, ptv, ptp), ((fy, q), c0, c1)
            fig_src = ("the release's condensed consolidated statement of operations; the franchise segments from its condensed consolidating "
                       "statements of operations")
    g = GW[(fy, q)]
    rep, repp = v[(fy, "Q", "Reported")], v[(fy - 1, "Q", "Reported")]
    adj, adjp = v[(fy, "Q", "Adjusted")], v[(fy - 1, "Q", "Adjusted")]
    m, m0 = ptv / rev * 100, ptp / revp * 100
    if True:
        eq, eqp, basis, opm = adj, adjp, "adjusted", "special items"
        note = (f"adjusted EPS ${adj:.2f} vs ${adjp:.2f} (the release's earnings variances table, the year-ago quarter as the release shows it; "
                f"reported ${rep:.2f} vs ${repp:.2f}): the company's measure ('{MEAS_SENT[(fy, q)]}') removes special items only, each a listed "
                "one-off, so the adjusted figure is the quarterly EPS signal (the series' reading of the company's earlier ongoing figures)")
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": day, "filed": filed, "release_time": when, "release": day,
          "source": acc,
          "raw": {"rev_m": rev, "rev_prior_m": revp, "usfeg_m": seg[0], "usfeg_prior_m": seg[1], "gwh": g[0], "gwh_prior": g[1],
                  "pt_m": ptv, "pt_prior_m": ptp, "ni_m": niv, "ni_prior_m": nip},
          "sales_b": round(rev / 1000, 3), "sales_pct": pct(revp, rev), "usfeg_pct": gpct(seg[1], seg[0]),
          "gwh_pct": pct(g[1], g[0]), "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eq, "eps_q_prior": eqp,
          "eps_pct": pct(eqp, eq) if eqp > 0 else round(round((eq - eqp) / abs(eqp) * 100, 2), 1),
          "eps_basis": basis, "eps_gaap": eq if basis == "as-reported" else rep, "eps_gaap_prior": eqp if basis == "as-reported" else repp,
          "eps_op": adj, "eps_op_prior": adjp, "op_measure": opm,
          "diluted_shares_m": SH[(fy, q)][0], "next_print": NEXT[(fy, q)], "eps_note": note,
          "seg_label": "Electric Utilities and Infrastructure plus Gas Utilities and Infrastructure",
          "figures_source": fig_src + ("; the franchise segment's EBIT (the old definition) as Electric Utilities and Infrastructure plus Gas "
                                       "Utilities and Infrastructure's operating income plus total other income and expenses; Duke Energy "
                                       "Carolinas' GWh sales from the electric operating statistics' 'Total Consolidated Electric Sales' row; "
                                       "EPS from the earnings variances table")}
    if basis == "adjusted":
        pr["eps_gaap_note"] = f"reported (GAAP) EPS ${rep:.2f} vs ${repp:.2f}"
    if seg[1] < 0:
        pr["usfeg_note"] = (f"the year-ago franchise EBIT is negative (${seg[1]:,.0f}M), so its growth is measured on its absolute value "
                            "(the CAT and SPGI rule, as the EPS growth)")
    if eqp < 0:
        pr["eps_note"] += (f"; the year-ago quarter is a loss, so EPS growth is measured on its absolute value ((${eq:.2f} - ${eqp:.2f}) / "
                           f"${abs(eqp):.2f}; the CAT and SPGI rule)")
    PRINTS.append(pr)

# Q4 full years (until the 10-K): the company's adjusted EPS for the year (every special item a listed one-off); a Q4 release that prints
# the previous year's adjusted EPS on a new basis restates it from its own date ('restates': the Q4 2022 release's FY2021 without the
# Commercial Renewables business, discontinued operations from that release)
PREV_Q4_ADJ = {2020: float(old["history_vintages"][-1]["eps_normalized"]["2020"])}
for (fy, q) in sorted(REL_P):
    if q == 4:
        PREV_Q4_ADJ[fy] = VAR[(fy, 4)][(fy, "Y", "Adjusted")]
for pr in PRINTS:
    fy, q = pr["fy"], pr["q"]
    if q != 4:
        continue
    p = REL_P[(fy, 4)]
    rv, pt, ni = ST[(fy, 4)]
    v = VAR[(fy, 4)]
    yadj, yrep = v[(fy, "Y", "Adjusted")], v[(fy, "Y", "Reported")]
    if CONS[(fy, 4)] is None:
        ue = blocks(p, 4)
        ye, yep = ue[2], ue[3]
    else:
        c0, c1 = CONS[(fy, 4)][year_title((fy, 4), fy)], CONS[(fy, 4)][year_title((fy, 4), fy - 1)]
        ye, yep = c0["oi"][0] + c0["ot"][0] + c0["oi"][1] + c0["ot"][1], c1["oi"][0] + c1["ot"][0] + c1["oi"][1] + c1["ot"][1]
        assert (c0["rev"][-1], c1["rev"][-1]) == (rv[0], rv[1]), fy
    g = GW[(fy, 4)]
    assert len(g) == 4, (fy, g)
    m = pt[0] / rv[0] * 100
    a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": yadj, "eps_basis": "adjusted",
         "normalization_note": (f"FY{fy % 100:02d} adjusted EPS ${yadj:.2f} from the Q4 {fy} release ({pr['source']}; reported ${yrep:.2f}): "
                                "the company's measure removes special items only, each a listed one-off (the year notes), so the adjusted "
                                "figure is the year's EPS (the ACN rule, the series' reading of 2006-2007 and 2017-2020); the 10-K replaces the "
                                "reported figures, not this one"
                                + (f"; the release prints FY{(fy - 1) % 100:02d}'s adjusted EPS as ${v[(fy - 1, 'Y', 'Adjusted')]:.2f} (${PREV_Q4_ADJ[fy - 1]:.2f} "
                                   f"in the Q4 {fy - 1} release), without the Commercial Renewables business ('{Q_CRDISC4}'), so it restates "
                                   "that year from this date" if v[(fy - 1, "Y", "Adjusted")] != PREV_Q4_ADJ[fy - 1] else "")),
         "restates": ({"eps": {str(fy - 1): v[(fy - 1, "Y", "Adjusted")]}} if v[(fy - 1, "Y", "Adjusted")] != PREV_Q4_ADJ[fy - 1] else {}),
         "revenue_usd_b": round(rv[0] / 1000, 3), "diluted_shares_m": SH[(fy, 4)][0], "margin": round(m, 2),
         "margin_note": f"FY{fy % 100:02d} pre-tax margin {m:.2f}%: income before income taxes ${pt[0]:,.0f}M on operating revenues "
                        f"${rv[0]:,.0f}M (the release's statement of operations, {pr['source']})",
         "sales_growth": pct(rv[1], rv[0]), "usfeg_pct": gpct(yep, ye), "usfeg_m": ye, "gwh_pct": pct(g[3], g[2]),
         "carried_note": "the tax rate for the EPS check stays the vintage's: the release prints no tax note",
         "raw": {"rev_m": [rv[1], rv[0]], "pt_m": pt[0], "usfeg_m": [yep, ye], "gwh": [g[3], g[2]]}}
    pr["fy_actual"] = a

# ── the year notes: each year's special items as its Q4 release's year table lists them (discontinued operations left out) ──────────
def year_items(p, fy):
    t = lines(p)
    s = [i for i, x in enumerate(t) if x in (f"Full-Year {fy}", f"• Full-Year {fy}")][0]
    out = {}
    for x in t[s + 1:s + 12]:
        c = [y.strip() for y in x.split("|")]
        if c[0].startswith("Full-Year") or c[0].startswith("Total") or len(c) < 3:
            break
        out[label_of(c[0].lstrip("• ").strip())] = num(c[-1])
        CHECK.setdefault(p, []).append(x)
    return out


ADJ_FY = {}
TESTS = {}
for fy in (2021, 2022, 2023, 2024, 2025):
    items = year_items(REL_P[(fy, 4)], fy)
    src = REL_ACC[(fy, 4)]
    one = {k: v for k, v in items.items() if not k.lower().startswith("discontinued")}
    v = VAR[(fy, 4)]
    yadj, yrep = v[(fy, "Y", "Adjusted")], v[(fy, "Y", "Reported")]
    cont = SEL[fy][fy]["eps"]       # the year's own 10-K, on the basis of the items its Q4 release lists
    ADJ_FY[fy] = yadj
    net = round(sum(one.values()), 2)
    TESTS[str(fy)] = {"items_per_share": one, "net_charges_per_share": net, "eps_continuing": cont, "eps_adjusted": yadj, "source": src,
                      "basis": "adjusted",
                      "note": (f"FY{fy}'s special items per share (the Q4 release's year table, discontinued operations left out) are "
                               + (", ".join(f"{k} {v:+.2f}" for k, v in one.items()) if one else "none")
                               + f": each a listed one-off on the company's special-items-only measure, so the year is the company's "
                                 f"adjusted ${yadj:.2f} (GAAP continuing ${cont:.2f}; the ACN rule, as 2006-2007 and 2017-2020 were read)"
                               + (f"; read at GAAP instead, the items' net ${net:.2f} would exceed half the year's ${cont:.2f} (the AAPL "
                                  "FY2002 test), so the year would be excluded" if net > cont / 2 else ""))}
assert ADJ_FY == {2021: 5.24, 2022: 5.27, 2023: 5.56, 2024: 5.90, 2025: 6.31}, ADJ_FY
ADJ_LATEST = {**ADJ_FY, 2021: VAR[(2022, 4)][(2021, "Y", "Adjusted")]}       # FY2021 restated without Commercial Renewables
assert ADJ_LATEST[2021] == 4.99 and all(VAR[(y + 1, 4)][(y, "Y", "Adjusted")] == ADJ_FY[y] for y in (2022, 2023, 2024))

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def groups(fy):
    b, b0 = SEG[fy][fy], SEG[fy][fy - 1]
    names = [k for k in b if k not in ("Total reportable", "Other", "Eliminations", "Total consolidated")]
    out, rest, rest0 = [], b["Total consolidated"], b0["Total consolidated"]
    for n in names:
        a, a0 = b[n], b0[n]
        rest, rest0 = rest - a, rest0 - a0
        out.append([n, round(a / 1000, 3), pct(a0, a) if a0 > 0 else None])
    out.append(["Other and eliminations", round(rest / 1000, 3), pct(rest0, rest) if rest0 > 0 and rest > 0 else None])
    return out


VINTAGES = []
prev = OLDV
Q4ACC = {fy: REL_ACC[(fy, 4)] for fy in (2021, 2022, 2023, 2024, 2025)}
for fy in (2021, 2022, 2023, 2024, 2025):
    acc = TENK[fy]
    S_ = SEL[fy]
    pub_day = published(acc)[0]
    eps, eps_src, eps_pub = {}, {}, {}
    rev, rev_src = {}, {}
    sh, sh_src, sh_pub = {}, {}, {}
    for y, v in prev["eps_normalized"].items():
        eps[y], eps_src[y] = v, prev["eps_sources"][y]
        eps_pub[y] = prev.get("eps_published", {}).get(y, prev["published"])
    for y, v in prev["revenue_usd_b"].items():
        rev[y], rev_src[y] = v, prev["revenue_sources"][y]
    for y, v in prev["diluted_shares_m"].items():
        sh[y], sh_src[y] = v, prev["shares_sources"][y]
        sh_pub[y] = prev["shares_published"][y]
    for y, d in S_.items():
        ys = str(y)
        if y == fy:          # the company's adjusted EPS from the year's Q4 release (every special item a listed one-off)
            eps[ys], eps_src[ys], eps_pub[ys] = ADJ_FY[y], Q4ACC[y], published(Q4ACC[y])[0]
        elif y == 2021:      # from the FY2022 vintage, FY2021 as the Q4 2022 release restates it (without Commercial Renewables)
            eps[ys], eps_src[ys], eps_pub[ys] = ADJ_LATEST[y], Q4ACC[2022], published(Q4ACC[2022])[0]
        else:                # the carried adjusted figures (2019-2020: no filing prints them without Commercial Renewables)
            assert ys in eps and (y < 2021 or eps[ys] == ADJ_LATEST[y]), (fy, y)
        if "rev_m" in d:
            rev[ys], rev_src[ys] = round(d["rev_m"] / 1000, 3), acc
        if "shares" in d:
            sh[ys], sh_src[ys], sh_pub[ys] = d["shares"], acc, pub_day
    keep = lambda dd: {k: v for k, v in dd.items() if int(k) > fy - 10}
    eps, eps_pub, rev, sh, sh_pub = keep(eps), keep(eps_pub), keep(rev), keep(sh), keep(sh_pub)
    eps_src = {k: eps_src[k] for k in eps}
    rev_src = {k: rev_src[k] for k in rev}
    sh_src = {k: sh_src[k] for k in sh}
    excluded = dict(prev["eps_excluded"]) if "2004" in eps else {}
    assert not excluded
    pt_last, rev_last = S_[fy]["pt_m"], S_[fy]["rev_m"]
    m = pt_last / rev_last * 100
    cf, ue = CF[fy], UT[fy]
    why = (f"'{Q_BIZ[fy]}' ({acc}); no sentence of the FY{fy} 10-K calls a business of Duke's cyclical (asserted); the greenhouse gas words: "
           f"'{Q_GHG[fy]}' ({acc})")
    norm_note = ("EPS: diluted EPS from continuing operations attributable (available, after the preferred dividends, from 2019) to Duke's "
                 "common stockholders, each year from the latest filing that reports it, GAAP to 2016 as decided in 2008-2017; from 2017 each "
                 "year is the company's adjusted EPS from its Q4 release (basic from 2020), as the measure removes special items only and every "
                 "special item of the year is a listed one-off (the ACN rule, the 2008 reading of 2006-2007): "
                 + ", ".join(f"FY{int(y) % 100:02d} ${eps[y]:.2f}" for y in sorted(eps) if int(y) >= 2017)
                 + "; the 10-K's GAAP continuing figures ("
                 + ", ".join(f"FY{y % 100:02d} ${SEL[fy][y]['eps']:.2f}" for y in sorted(SEL[fy]))
                 + ") shown here only; the FY" + str(fy) + " 10-K has no selected financial data ('This is not applicable for any of the Duke "
                 f"Energy Registrants.'), so {fy - 2}-{fy} come from its statement of operations and the years before are carried")
    if fy >= 2022:
        norm_note += ("; FY21 is the Q4 2022 release's $4.99, which leaves out the Commercial Renewables business (discontinued operations "
                      "from that release; $5.24 in the Q4 2021 release), while FY17-FY20 keep the figures with it, as no filing prints them "
                      "without it (a seam, as published); the revenue of the statement's years is without it")
    themes = {"CLOUD": (f"the FY{fy} 10-K's cloud words are Duke's own information technology ('{Q_CLOUD[fy]}')"
                        + (f" and a customer's data center campus in its territory ('{Q_CLOUD2}')" if fy == 2025 else "")
                        + ": a service it buys and load it serves, not a business the theme displaces"),
              "ECOMMERCE": f"the FY{fy} 10-K does not contain 'e-commerce', 'ecommerce' or 'online retail' (asserted)",
              "STREAMING": f"the FY{fy} 10-K does not contain the word 'streaming' (asserted)",
              "ENERGY_TRANSITION": (f"Duke holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names no proved, natural gas or "
                                    f"oil reserves of its own and no refining, asserted; its one 'coal reserves' sentence is the domestic "
                                    f"market's: '{Q_COALRES[fy]}'): its fuel is bought ('{Q_COAL[fy]}'), so the theme's stranded reserves and "
                                    "refining do not describe it (the ETR, EIX and PCG reading); its coal-fired fleet's exposure to greenhouse "
                                    "gas rules stays in the 'why'"),
              "EV": (f"the FY{fy} 10-K's electric vehicle words are Duke's own utility programs and its customers' load ('{Q_EV[fy]}'): "
                     "electric vehicles are load an electric utility serves, not a business the theme displaces (the AEP, D and PCG reading)"),
              "CRYPTO": f"the FY{fy} 10-K contains no crypto, bitcoin, blockchain or digital currency words (asserted), and the theme's scope names no utility",
              "GENAI": ((f"the FY{fy} 10-K's artificial intelligence words are a technology change and a cyber risk Duke names ('{Q_AI_TECH[fy]}'; "
                         f"'{Q_AI[fy]}')" + (f" and data center load it serves ('{Q_AI_DC}')" if fy == 2025 else "")
                         + ": the theme's scope names no utility, and AI is a technology Duke adopts and load it serves (the AEP, D and "
                         "PCG reading)") if fy in Q_AI else
                        f"the FY{fy} 10-K does not contain 'artificial intelligence' or 'generative' (asserted), and the theme's scope names no utility"),
              "GLP1": f"the FY{fy} 10-K contains no GLP-1, obesity or weight-loss words (asserted), and the theme's scope names no utility"}
    v = {"published": pub_day, "sources": [acc], "company": COMPANY, "exchange": "NYSE", "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in range(int(min(eps)), fy + 1)},
         "eps_normalized": eps, "eps_sources": eps_src, "eps_published": eps_pub,
         "eps_excluded": excluded, "normalization": norm_note,
         "revenue_usd_b": rev, "revenue_sources": rev_src, "diluted_shares_m": sh, "shares_sources": sh_src, "shares_published": sh_pub,
         "shares_note": f"weighted average diluted shares, each year from the latest filing that reports it ({acc}'s statement of operations for its last three years)",
         "carried_from": {k: eps_src[k] for k in eps if eps_src[k] != acc},
         "prev_fy_margin": round(m, 2),
         "prev_fy_margin_note": f"FY{fy % 100:02d} pre-tax margin {m:.2f}%: income from continuing operations before income taxes "
                                f"${pt_last:,.0f}M on operating revenues ${rev_last:,.0f}M ({acc})",
         "check_pretax_margin": round(m, 2),
         "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${pt_last:,.0f}M on ${rev_last:,.0f}M ({acc})",
         "tax_rate": round(S_[fy]["tax_m"] / pt_last, 3),
         "tax_note": f"FY{fy % 100:02d} income tax expense from continuing operations ${S_[fy]['tax_m']:,.0f}M on pre-tax ${pt_last:,.0f}M ({acc})",
         "prev_fy_sales_growth": pct(S_[fy - 1]["rev_m"], rev_last),
         "prev_fy_usfeg_m": ue["ebit"][fy], "prev_fy_usfeg_pct": gpct(ue["ebit"][fy - 1], ue["ebit"][fy]),
         "prev_fy_gwh_pct": pct(ue["gwh"][fy - 1], ue["gwh"][fy]),
         "seg_label": ue["parts"],
         "dividend_annual": S_[fy]["div"],
         "dividend_note": f"FY{fy % 100:02d} dividends declared per share ${S_[fy]['div']:.2f} (the EPS note of {acc})",
         "cash_b": round(cf["cash"] / 1000, 3), "fcf_b": round((cf["ocf"] - cf["capex"]) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less capital expenditures ${cf['capex']:,.0f}M ({acc})",
         "cash_return_text": (f"repurchases of common shares ${cf['rep']:,.0f}M and dividends paid ${cf['div']:,.0f}M in {fy} ({acc} cash flows)"
                              if cf["rep"] else f"dividends paid ${cf['div']:,.0f}M in {fy}, no share repurchases ({acc} cash flows)"),
         "groups": groups(fy),
         "groups_basis": f"FY{fy % 100:02d} unaffiliated revenues by segment ({acc}'s segment note; Other and eliminations the rest of the total)",
         "margin_signal_name": "Pre-tax margin", "why": why,
         "listing_quote": Q_LIST[fy],
         "theme_note": themes["CLOUD"], "theme_reads": themes}
    assert all(int(y) > fy - 10 for y in v["eps_normalized"]), v["eps_normalized"]
    assert min(v["eps_normalized"]) == min(v["revenue_usd_b"]) == min(v["diluted_shares_m"]), (fy, "history spans")
    VINTAGES.append(v)
    prev = v

# ── guides: every range on the special-items-only measure ────────────────────────────────────────────────────────────────────────
Q_G = {
    (2022, "a"): quote(REL_P[(2021, 4)], "Established 2022 adjusted EPS guidance range of $5.30 to $5.60"),
    (2022, "b"): quote(REL_P[(2022, 3)], "2022 guidance range of $5.20 to $5.30, with a midpoint of $5.25"),
    (2023, "a"): quote(REL_P[(2022, 3)], "2023 guidance range of $5.55 to $5.75, with a midpoint of $5.65"),
    (2023, "b"): quote(REL_P[(2023, 3)], "The company is narrowing the adjusted 2023 EPS guidance range to $5.55 to $5.65"),
    (2024, "a"): quote(REL_P[(2023, 4)], "The company is introducing 2024 adjusted EPS guidance of $5.85 to $6.10"),
    (2024, "b"): quote(REL_P[(2024, 3)], "The company is reaffirming its 2024 adjusted EPS guidance range of $5.85 to $6.10 and trending to the lower half of the range."),
    (2025, "a"): quote(REL_P[(2024, 4)], "The company is introducing 2025 adjusted EPS guidance of $6.17 to $6.42"),
    (2025, "b"): quote(REL_P[(2025, 3)], "The company is narrowing its 2025 adjusted EPS guidance range to $6.25 to $6.35"),
    (2026, "a"): quote(REL_P[(2025, 4)], "The company is introducing 2026 adjusted EPS guidance of $6.55 to $6.80"),
    (2026, "b"): quote(REL_P[(2026, 3)], "Company narrows 2026 adjusted EPS guidance range to $6.70 to $6.80; strong year-to-date performance positions company to deliver results near the top end"),
}
Q_EXCR = quote(REL_P[(2022, 3)], "Updated 2022 adjusted EPS guidance range and introduced 2023 adjusted EPS guidance range, both excluding Commercial Renewables")
Q_NOT_SI = {k: sentence(REL_P[k], r"management is unable to project (all )?special items") for k in ((2021, 4), (2022, 3), (2023, 4), (2024, 4), (2025, 4))}
BASIS_SI_B = "adjusted EPS, basic (special items excluded)"


def mnote(k, doc):
    return (f"{doc}'s measure is '{MEAS_SENT[k]}': it removes special items only, each a listed one-off in the reconciliations of the year, "
            "so the range is usable (the ACN rule, the special-items reading carried)")


EXCR_NOTE = (f"; both ranges leave out the Commercial Renewables business the release puts up for sale ('{Q_EXCR}'; '{Q_CRDISC}'): "
             "the pending-deal rule (UPS, OKE), the business being a discontinued operation, outside the measure, from the next release")
GUIDE_LIST = [
    (2022, (2021, 4), 5.30, 5.60, Q_G[(2022, "a")], mnote((2021, 4), "the Q4 2021 release") + f"; its guidance note: '{Q_NOT_SI[(2021, 4)]}'", None),
    (2022, (2022, 3), 5.20, 5.30, Q_G[(2022, "b")], mnote((2022, 3), "the Q3 2022 release") + EXCR_NOTE, None),
    (2023, (2022, 3), 5.55, 5.75, Q_G[(2023, "a")], mnote((2022, 3), "the Q3 2022 release") + EXCR_NOTE, None),
    (2023, (2023, 3), 5.55, 5.65, Q_G[(2023, "b")], mnote((2023, 3), "the Q3 2023 release"), None),
    (2024, (2023, 4), 5.85, 6.10, Q_G[(2024, "a")], mnote((2023, 4), "the Q4 2023 release") + f"; its guidance note: '{Q_NOT_SI[(2023, 4)]}'", None),
    (2024, (2024, 3), 5.85, 6.10, Q_G[(2024, "b")], mnote((2024, 3), "the Q3 2024 release"), "'trending to the lower half of the range' is words: the range stands"),
    (2025, (2024, 4), 6.17, 6.42, Q_G[(2025, "a")], mnote((2024, 4), "the Q4 2024 release") + f"; its guidance note: '{Q_NOT_SI[(2024, 4)]}'", None),
    (2025, (2025, 3), 6.25, 6.35, Q_G[(2025, "b")], mnote((2025, 3), "the Q3 2025 release"), None),
    (2026, (2025, 4), 6.55, 6.80, Q_G[(2026, "a")], mnote((2025, 4), "the Q4 2025 release") + f"; its guidance note: '{Q_NOT_SI[(2025, 4)]}'", None),
    (2026, (2026, 3), 6.70, 6.80, Q_G[(2026, "b")], mnote((2026, 3), "the Q3 2026 release"), "'near the top end' is words: the range stands"),
]
GUIDES = []
for fy, k, lo, hi, q_, mk, words in GUIDE_LIST:
    acc, doc = REL_ACC[k], f"the Q{k[1]} {k[0]} release"
    g = {"fy": fy, "published": published(acc)[0], "source": acc, "doc": doc, "eps_lo": lo, "eps_hi": hi, "display": f"'{q_}'",
         "basis": BASIS_SI_B, "measure_note": mk + (f"; '{Q_NOFCST[k]}'" if k in Q_NOFCST else ""), "eps_kind": "adjusted EPS (basic)"}
    if words:
        g["words"] = words
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], FILINGS[g["source"]][1]))      # the builder reads a year's latest guide by list order

# ── dividends: the Q3 10-Qs, the first filings that state each new rate ──────────────────────────────────────────────────────────
DIVIDENDS = []
for k, acc in TENQ_DIV.items():
    p = P_Q[k]
    d = row(p, "Dividends declared per common share", 0, 4)
    DIVIDENDS.append({"published": published(acc)[0], "source": acc, "quarterly": d[0],
                      "note": (f"the Q3 {k[0]} 10-Q's dividends declared per common share for the quarter ${d[0]:.4g} (${d[1]:.4g} a year "
                               f"earlier; {acc}), the first filing that states the rate: ${d[0] * 4:.2f} a year")})
print("DIV", [d["quarterly"] for d in DIVIDENDS])

# ── the 8-Ks and the 10-K/A read that add no fact ────────────────────────────────────────────────────────────────────────────────
NO_CHANGE = [
    ("0001104659-22-026619", "a director appointed (Item 5.02): no number"),
    ("0001104659-22-033597", "the Indiana Court of Appeals' coal ash opinion and its charge (Items 2.06, 7.01): regulatory text, a special item in the releases"),
    ("0001104659-22-035700", "a credit agreement amendment (Item 1.01): financing"),
    ("0001104659-22-036199", "a 364-day term loan (Item 8.01): financing"),
    ("0001326160-22-000213", "the annual meeting's votes (Item 5.07): no number"),
    ("0001104659-22-061283", "the proposed Carbon Plan filed with the North Carolina Utilities Commission (Item 7.01): regulatory text"),
    ("0001104659-22-071324", "a securities issuance (Item 8.01): financing"),
    ("0001104659-22-084711", "an officer's departure (Item 5.02): no number"),
    ("0001104659-22-089094", "a securities issuance (Item 8.01): financing"),
    ("0001104659-22-103713", "the by-laws amended (Item 5.03): no number"),
    ("0001104659-22-105599", "the Energy Transition update presentation (Item 7.01): capital, emissions and incentive-plan slides, no EPS or revenue guide"),
    ("0001104659-22-106782", "Duke Energy Progress's North Carolina rate case filing (Item 8.01): regulatory text"),
    ("0001104659-22-117164", "an equity distribution agreement (Item 1.01): financing, the shares in the counts as issued"),
    ("0001104659-22-124536", "an officer's retirement (Item 5.02): no number"),
    ("0001104659-22-125405", "a securities issuance (Item 8.01): financing"),
    ("0001104659-22-129992", "the second closing of GIC's minority investment in Duke Energy Indiana (Item 2.01): a noncontrolling interest, in the figures as published"),
    ("0001104659-23-000086", "the North Carolina Utilities Commission's order on the Carbon Plan (Item 8.01): regulatory text"),
    ("0001104659-23-004955", "Duke Energy Carolinas' North Carolina rate case filing (Item 7.01): regulatory text"),
    ("0001326160-23-000101", "an officer's transition (Item 5.02 amendment): no number"),
    ("0001104659-23-040516", "credit agreement amendments (Item 8.01): financing"),
    ("0001104659-23-041207", "the convertible notes' pricing (Item 8.01): financing"),
    ("0001104659-23-042547", "the convertible notes issued (Items 2.03, 3.02): financing"),
    ("0001326160-23-000113", "Duke Energy Progress's partial rate case settlement (Item 7.01): regulatory text"),
    ("0001104659-23-057738", "the long-term incentive plan and the annual meeting's votes (Items 5.02, 5.07, 8.01): no number"),
    ("0001104659-23-070360", "the utility-scale solar and wind sale with its impairment, in discontinued operations, and the 2023 range reaffirmed (Items 2.06, 7.01): the range already in force, no new number"),
    ("0001104659-23-093663", "the order on Duke Energy Progress's North Carolina rate case (Item 7.01): regulatory text"),
    ("0001104659-23-094252", "Duke Energy Carolinas' partial rate case settlement and its charge (Item 7.01): regulatory text, a special item in the releases"),
    ("0001326160-23-000181", "Duke Energy Carolinas' second partial settlement (Item 7.01): regulatory text"),
    ("0001104659-23-099198", "a securities issuance (Item 8.01): financing"),
    ("0001104659-23-126586", "the order on Duke Energy Carolinas' North Carolina rate case (Item 7.01): regulatory text"),
    ("0001104659-23-127338", "the by-laws amended (Item 5.03): no number"),
    ("0001104659-24-001699", "a securities issuance (Item 8.01): financing"),
    ("0001104659-24-003582", "a securities issuance (Item 8.01): financing"),
    ("0001104659-24-008614", "Duke Energy Florida's notice of a rate case (Item 8.01): regulatory text"),
    ("0001104659-24-034815", "an officer appointed (Item 5.02): no number"),
    ("0001104659-24-046618", "a securities issuance (Item 8.01): financing"),
    ("0001140361-24-025705", "the by-laws amended and the annual meeting's votes (Items 5.03, 5.07): no number"),
    ("0001104659-24-069672", "a securities issuance (Item 8.01): financing"),
    ("0001104659-24-078218", "the order on Duke Energy Carolinas' South Carolina rate case and its charge (Item 7.01): regulatory text, a special item in the releases"),
    ("0001104659-24-079888", "Duke Energy Florida's rate settlement (Item 7.01): regulatory text"),
    ("0001104659-24-092007", "a securities issuance (Item 8.01): financing"),
    ("0001104659-25-002897", "the principal executive officer appointed (Item 5.02): no number"),
    ("0001326160-25-000013", "the order on Duke Energy Indiana's rate case (Item 8.01): regulatory text"),
    ("0001104659-25-024497", "a credit agreement amendment (Item 1.01): financing"),
    ("0001104659-25-044364", "an officer's departure and the annual meeting's votes (Items 5.02, 5.07): no number"),
    ("0001104659-25-071391", "the agreement to sell Piedmont's Tennessee business (Items 1.01, 7.01): a pending sale, text until it closes; the 2025 range already in force, reaffirmed"),
    ("0001104659-25-073897", "the agreement for a minority investment in Florida Progress (Items 1.01, 7.01): pending, text until it closes; the 2025 range already in force, reaffirmed"),
    ("0001410578-25-002058", "a securities issuance (Item 8.01): financing"),
    ("0001410578-25-002261", "a director appointed (Items 5.02, 8.01): no number"),
    ("0001104659-25-103832", "Duke Energy Progress's South Carolina partial rate case settlement (Item 7.01): regulatory text"),
    ("0001104659-25-109638", "Duke Energy Carolinas' South Carolina partial rate case settlement (Item 7.01): regulatory text"),
    ("0001104659-25-114640", "Duke Energy Carolinas' and Duke Energy Progress's North Carolina rate case filings (Item 7.01): regulatory text"),
    ("0001104659-25-120496", "an officer's retirement (Item 5.02): no number"),
    ("0001104659-26-017086", "the first closing date of the Florida Progress investment (Item 7.01): text"),
    ("0001104659-26-022610", "the Florida Progress investment's first closing (Items 1.01, 2.01): a noncontrolling interest, in the figures as published"),
    ("0001104659-26-024729", "an equity distribution agreement (Item 1.01): financing"),
    ("0001104659-26-024945", "the convertible notes' launch (Item 8.01): financing"),
    ("0001104659-26-025530", "the convertible notes' pricing (Item 8.01): financing"),
    ("0001104659-26-027080", "the convertible notes issued (Items 2.03, 3.02): financing"),
    ("0001104659-26-028490", "a credit agreement amendment (Item 1.01): financing"),
    ("0001104659-26-038007", "the sale of Piedmont's Tennessee business completed (Items 2.01, 7.01): in the figures as published, the pro forma statements unused"),
    ("0001104659-26-060251", "the annual meeting's votes (Item 5.07): no number"),
    ("0001104659-26-080476", "Duke Energy Carolinas' partial rate case settlement and its charge (Item 7.01): regulatory text"),
    ("0001104659-26-084653", "Duke Energy Carolinas' comprehensive rate case settlement and its charges, special items (Item 7.01): regulatory text"),
    ("0001104659-26-091159", "Duke Energy Progress's comprehensive rate case settlement and its charges, special items (Item 7.01): regulatory text"),
    ("0001104659-26-095903", "a securities issuance (Item 8.01): financing"),
    ("0001104659-26-110588", "a director appointed (Items 5.02, 8.01): no number"),
    ("0001104659-26-124699", "a credit agreement amendment (Item 1.01): financing"),
    ("0001104659-26-128747", "the North Carolina orders approving the comprehensive settlements (Item 8.01): regulatory text"),
    ("0001104659-26-130154", "a securities issuance (Item 8.01): financing"),
    ("0001104659-26-132820", "Duke Energy Indiana's multi-year rate plan filing (Item 8.01): regulatory text")]
for a, _t in NO_CHANGE:
    assert a in FILINGS and START <= FILINGS[a][0] <= CUT, a
listed8k = sorted(r[3] for r in FILINGS.values() if START <= r[0] <= CUT and r[2].startswith("8-K") and "2.02" not in (r[5] or ""))
assert listed8k == sorted(a for a, _ in NO_CHANGE), set(listed8k) ^ {a for a, _ in NO_CHANGE}
assert not [r for r in FILINGS.values() if START <= r[0] <= CUT and r[2] in ("10-K/A", "10-Q/A")], "an amended 10-K or 10-Q needs its reading"

# ── sources: ids in publication order ────────────────────────────────────────────────────────────────────────────────────────────
start_id = max(int(k[2:]) for k in old["sources"]) + 1
ID = {}
for i, (day, acc, p, title, supports) in enumerate(sorted(PENDING, key=lambda x: (x[0], FILINGS[x[1]][1]))):
    sid = f"DK{start_id + i}"
    ID[acc] = sid
    d, filed, _ = published(acc)
    SOURCES[sid] = {"published": d, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}


def remap(x):
    if isinstance(x, dict):
        return {k: remap(v) for k, v in x.items()}
    if isinstance(x, list):
        return [remap(v) for v in x]
    if isinstance(x, str):
        for acc, sid in ID.items():
            x = x.replace(acc, sid)
        return x
    return x


PRINTS, VINTAGES, GUIDES, DIVIDENDS, TESTS = map(remap, (PRINTS, VINTAGES, GUIDES, DIVIDENDS, TESTS))

f = json.loads(json.dumps(old))
f["sources"] = {**old["sources"], **SOURCES}
f["history_vintages"] += VINTAGES
f["prints"] += PRINTS
f["guides"] += GUIDES
f["dividends"] += DIVIDENDS
f["one_off_tests"].update(TESTS)
f["no_change_8k"] = old["no_change_8k"] + [{"published": published(a)[0], "accession": a, "note": t} for a, t in NO_CHANGE]
for k, v in old.items():                     # every earlier fact unchanged
    if isinstance(v, list):
        assert f[k][:len(v)] == v, k
    elif isinstance(v, dict) and k not in ("sources", "one_off_tests"):
        assert f[k] == v, k
assert all(f["sources"][s] == old["sources"][s] for s in old["sources"])
assert all(f["one_off_tests"][s] == old["one_off_tests"][s] for s in old["one_off_tests"])
f["_doc"] = old["_doc"] + (" The 2022-2026 facts were appended by retro/generators/duk/gen_duk_2226.py (every earlier fact asserted unchanged; "
                           "retro/README.md, 'DUK 2022-2026'): each year's EPS is the company's adjusted figure from the latest Q4 release that "
                           "prints it (a Q4 print's fy_actual 'restates' the previous year where its release prints it on a new basis: FY2021 "
                           "without Commercial Renewables), and each vintage reads GENAI and GLP1 too.")
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
out = A.out or os.path.join(REPO, "retro", "facts", "DUK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_duk_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: +{len(VINTAGES)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["release_time"], p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["sales_pct"], p["usfeg_pct"],
          p["raw"]["usfeg_m"], p["raw"]["usfeg_prior_m"], p["gwh_pct"], p["margin_bp"], p["diluted_shares_m"],
          p.get("fy_actual", {}).get("eps_normalized"))
for v in VINTAGES:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_usfeg_pct"], v["prev_fy_gwh_pct"], v["prev_fy_margin"], v["dividend_annual"])
for k, t in TESTS.items():
    print(k, t["net_charges_per_share"], t["eps_continuing"], t["eps_adjusted"], t["items_per_share"])
for g in GUIDES:
    print(g["fy"], g["published"], g["doc"], g["eps_lo"], g["eps_hi"])
