#!/usr/bin/env python3
"""
Extend retro/facts/SNW.json (sanofi-aventis, from May 2011 Sanofi; Euronext Paris: SAN; SEC CIK 1121404) with 2010-2013: the facts
public from 2010-01-01 to 2013-12-31, from the company's own 20-Fs and results releases (6-K).

    python3 -I retro/generators/snw/gen_snw.py DIR                 # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/snw/gen_snw_2010.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_snw_2010.json

DIR is an edgar.py download directory (session scratchpad, never committed). For this script alone:
    python3 retro/tools/edgar.py index 1121404 DIR
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2010-01-15 --to 2013-12-31 --forms 6-K 6-K/A 20-F 20-F/A
Every earlier source, vintage, print, guide, dividend and record is asserted unchanged: this script only appends. Every figure is read
from its own labelled row, every rate is computed, every quotation is asserted in its own filing. A print's date is the release's own
dateline, a 20-F counts from EDGAR's acceptance in Paris time (after the 17:30 close, the next trading day). A year-ago quarter is the
one the same release prints, so a comparative restated later (Merial in 2011, IAS 19R in 2013) enters only with the release that restates it.
--check compares the output with the committed sheet (cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SNW.json")
PARIS = ZoneInfo("Europe/Paris")
FIRST, CUT, BASE_SOURCES = "2010-01-01", "2013-12-31", 20
D, CHECK = sys.argv[1], "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SAN.PA")
DAY = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
DAYS = sorted({DAY(t) for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

# ── the base: the 2008-2009 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
BASE = json.loads(SHEET)
for k in ("_doc_2010_2013", "price_basis_2010_2013"):
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
BASE["sixk_accepted"] = {k: v for k, v in BASE["sixk_accepted"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert (len(BASE["sources"]), len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["guides"]), len(BASE["dividends"])) == (20, 10, 3, 10, 2)
BASE0 = copy.deepcopy(BASE)
F = copy.deepcopy(BASE)

norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def accepted(acc):
    return dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(PARIS)


def dated(acc):
    """(published, filed text) by the acceptance time in Paris."""
    t = accepted(acc)
    day, hm, txt = t.date().isoformat(), t.strftime("%H:%M"), t.strftime("%Y-%m-%d %H:%M")
    if hm >= "17:30":
        return next(d for d in DAYS if d > day), f"accepted {txt} Paris time, after the close"
    return day, f"accepted {txt} Paris time, {'before the open' if hm < '09:00' else 'during the session'}"


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:140])
    if s not in CHECKLIST.setdefault(p, []):
        CHECKLIST[p].append(s)
    return s


def num(tok):
    """A figure; a decimal comma in a percentage ('-8,4%') is read as the point it stands for."""
    t = tok.strip().replace("€", "").replace(" ", "").replace("–", "-").replace("−", "-")
    if t in ("—", "-", ""):
        return 0.0
    if "%" in t and "." not in t:
        t = t.replace(",", ".")
    t = t.replace(",", "").replace("%", "")
    neg = t.startswith(("(", "-"))
    v = float(t.strip("()-+"))
    return -v if neg else v


def cells(r):
    """The numeric cells of a converted row after its label ('(3.4 | %)' and '(11.6 | )%' rejoined; note references dropped)."""
    r = re.sub(r"\(([\d.,]+) \| (%\)|\)%)", r"(\1%)", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip().rstrip("*")
        if re.fullmatch(r"€?\s*[(+\-–−]?\s*[\d,]+(\.\d+)?\s*%?\)?%?|—|-|–", c):
            out.append(num(c))
    return out


def row(p, regex, nth=0, lo=0, hi=None):
    """(cells, line index) of the nth row whose label matches regex (fullmatch) between lines lo and hi"""
    lines = text(p).split("\n")
    hits = [(i, l) for i, l in enumerate(lines[lo:hi], lo) if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]
    assert len(hits) > nth, (p, regex, nth, len(hits))
    i, l = hits[nth]
    quote(p, l)
    return cells(l), i


def above(p, regex, i, span=8):
    """the nearest row above line i whose label matches regex"""
    lines = text(p).split("\n")
    for k in range(i - 1, i - span - 1, -1):
        if "|" in lines[k] and re.fullmatch(regex, lines[k].split("|")[0].strip()):
            quote(p, lines[k])
            return cells(lines[k])
    raise AssertionError((p, regex, i, "no row above"))


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    quote(p, m.group(0))
    return m


def path(acc, pat):
    ps = sorted(glob.glob(os.path.join(D, "other", acc, pat + "__*.rows.txt")))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


def source(sid, acc, pat, title, supports, published=None, filed=None):
    p = path(acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, fl = dated(acc)
    assert sid not in F["sources"] and FIRST <= (published or pub) <= CUT, (sid, published or pub)
    F["sources"][sid] = {"published": published or pub, "filed": filed or fl, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/1121404/{acc.replace('-', '')}/{doc}", "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
NAME = lambda day: "sanofi-aventis" if day < "2011-05-09" else "Sanofi"

# ══════════════════════════════════════════════════════════════════
# 1. The documents, in order of publication: SW21 on
# ══════════════════════════════════════════════════════════════════
DOCS = [("Q4 2009", "0001193125-10-027130", "EX-99.3", "February 10, 2010"), (2009, "0001193125-10-054671", "20-F", None),
        ("Q1 2010", "0001193125-10-098458", "EX-99.2", "April 29, 2010"), ("Q2 2010", "0001193125-10-170490", "EX-99.2", "July 29, 2010"),
        ("Q3 2010", "0001193125-10-239176", "EX-99.3", "October 28, 2010"), ("Q4 2010", "0001193125-11-028635", "EX-99.2", "February 9, 2011"),
        (2010, "0001193125-11-050947", "20-F", None), ("Q1 2011", "0001193125-11-115014", "EX-99.2", "April 28, 2011"),
        ("name", "0001193125-11-131667", "EX-99.1", "May 6, 2011"), ("Q2 2011", "0001193125-11-200375", "EX-99.1", "July 28, 2011"),
        ("Q3 2011", "0001193125-11-294740", "EX-99.1", "November 3, 2011"), ("Q4 2011", "0001193125-12-046290", "EX-99.1", "February 8, 2012"),
        (2011, "0001193125-12-098598", "20-F", None), ("Q1 2012", "0001193125-12-189128", "EX-99.1", "April 27, 2012"),
        ("Q2 2012", "0001193125-12-316621", "EX-99.1", "July 26, 2012"), ("Q3 2012", "0001193125-12-434995", "EX-99.1", "October 25, 2012"),
        ("Q4 2012", "0001193125-13-042850", "EX-99.1", "February 7, 2013"), (2012, "0001047469-13-002333", "20-F", None),
        ("Q1 2013", "0001193125-13-195439", "EX-99.1", "May 2, 2013"), ("Q2 2013", "0001104659-13-058857", "EX-99.1", "August 1, 2013"),
        ("Q3 2013", "0001104659-13-079112", "EX-99.1", "October 30, 2013")]
# two exhibits carry no dateline: the 6-K's own exhibit list dates the release
LISTED = {"Q1 2011": "Press release dated April 28, 2011: Q1 2011", "Q3 2011": "Press release dated November 3, 2011: Third Quarter 2011 Results"}
P, SID, PUB = {}, {}, {}
for i, (key, acc, ex, line) in enumerate(DOCS, BASE_SOURCES + 1):
    sid = SID[key] = f"SW{i}"
    if isinstance(key, int):
        P[key] = source(sid, acc, ex, f"{NAME(dated(acc)[0])} FY{key} 20-F",
                        "selected financial data, income statement, net sales by geographic region (IFRS), business description and risk factors")
    else:
        day = dt.datetime.strptime(line, "%B %d, %Y").date().isoformat()
        t = accepted(acc)
        assert day in DAYS and t.date().isoformat() >= day, (key, day)
        friday = max(d for d in DAYS if d < (dt.date.fromisoformat(day) + dt.timedelta(7 - dt.date.fromisoformat(day).weekday())).isoformat())
        if key == "name":
            assert t.strftime("%H:%M") < "17:30"
            P[key] = source(sid, acc, ex, "sanofi-aventis release on its general meeting of May 6, 2011 (6-K)", "change of company name",
                            None, f"release dated {day}, the day of the meeting, no hour given, so counted from its 6-K: {dated(acc)[1]}")
        else:
            if day == friday:                    # the weekly date falls on the release day: the hour matters
                assert t.date().isoformat() == day and t.strftime("%H:%M") < "17:30", (key, "no evidence of the hour")
                fl = f"release dated {day}, public by that day's Paris close (its 6-K was accepted at {t.strftime('%H:%M')} Paris time that day)"
            else:
                fl = f"release dated {day}, no hour given, so used from the next trading day"
            P[key] = source(sid, acc, ex, f"{NAME(day)} {key} results release (6-K)",
                            "net sales by region, consolidated (IFRS) income statement, outlook", day, fl)
        if key in LISTED:
            quote(path(acc, "6-K"), LISTED[key])
        elif key == "name":
            quote(P[key], f"Paris, France - {line}")
        else:
            quote(P[key], f"Paris, {line}")
        F["sixk_accepted"][sid] = dated(acc)[1]
    PUB[key] = F["sources"][sid]["published"]
assert list(PUB.values()) == sorted(PUB.values())

# ══════════════════════════════════════════════════════════════════
# 2. The history vintages (FY2009-FY2012 20-Fs)
# ══════════════════════════════════════════════════════════════════
FYS = (2009, 2010, 2011, 2012)


def statement(fy):
    """The IFRS consolidated income statement of the FY20-F, three years: {year: {field: value}} (EUR millions, shares millions)."""
    p = P[fy]
    ls = text(p).split("\n")
    lo = max(i for i, l in enumerate(ls) if re.match(r"Net sales \| D\.34", l) and ls[i - 2].startswith("CONSOLIDATED INCOME STATEMENTS"))
    years = [fy, fy - 1, fy - 2]
    assert re.findall(r"31, ?(20\d\d)", ls[lo - 1]) == [str(y) for y in years], (fy, ls[lo - 1])
    quote(p, ls[lo - 1])
    get = lambda rx: row(p, rx, 0, lo, lo + 34)[0]
    out = {"sales": get(r"Net sales"), "gp": get(r"Gross profit"), "pretax": get(r"Income before tax and associates( and joint ventures)?"),
           "tax": get(r"Income tax expense"), "restructuring": get(r"Restructuring costs"),
           "impairment": get(r"Impairment of (property, plant and equipment and intangibles|intangible assets)"),
           "gains": get(r"(Gains and losses on disposals|Other gains and losses), and litigation( \(\d\))?"),
           "ni": get(r"Net income attributable to equity holders of (the Company|sanofi-aventis|Sanofi)"),
           "basic_shares": get(r"Average number of shares outstanding \(million\)"),
           "shares": get(r"Average number of shares outstanding after dilution \(million\)"),
           "basic": get(r"[-–] Basic earnings per share \(in euros\)"), "eps": get(r"[-–] Diluted earnings per share \(in euros\)"),
           "contingent": get(r"Fair value remeasurement of contingent consideration liabilities") if fy > 2010 else [0.0] * 3}
    clo = max(i for i, l in enumerate(ls) if l.startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS"))
    out["workdown"] = row(p, r"Impact of the workdown of acquired inventories remeasured at fair value", 0, clo, clo + 60)[0]
    for k, v in out.items():
        assert len(v) == 3, (fy, k, v)
    res = {y: {k: out[k][i] for k in out} for i, y in enumerate(years)}
    for y, r in res.items():                    # the statement's own arithmetic
        assert abs(r["ni"] / r["shares"] - r["eps"]) < 0.0051 and abs(r["ni"] / r["basic_shares"] - r["basic"]) < 0.0051, (fy, y)
    return res


ST = {fy: statement(fy) for fy in FYS}
v08 = BASE["history_vintages"][-1]
for y in (2007, 2008):                          # the FY2009 and FY2010 20-Fs restate neither year
    for fy in [f for f in FYS if y in ST[f]]:
        assert (ST[fy][y]["eps"], ST[fy][y]["sales"] / 1000, ST[fy][y]["shares"]) == tuple(
            v08[k][str(y)] for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m")), (fy, y)
for y in (2009, 2010, 2011):                    # EPS and shares are never restated; sales, tax and margins are, once, for Merial (FY2011 20-F)
    vs = [ST[fy][y] for fy in FYS if y in ST[fy]]
    assert all(v[k] == vs[0][k] for v in vs for k in ("eps", "basic", "shares", "ni")), y
assert (ST[2010][2009]["sales"], ST[2011][2009]["sales"], ST[2010][2010]["sales"], ST[2011][2010]["sales"]) == (29306, 29785, 30384, 32367)
MERIAL = sentence(P[2011], r"\(1\) \| The results of operations of Merial, previously reported as held-for-exchange, have been reclassified and "
                           r"included in net income of continuing operations").group(0)

BASE_TESTS = v08["normalization"].split("listed items against net income: ")[1].split(": no year fails")[0]
OLD_TESTS = dict(zip(range(2004, 2009), re.split(r"; (?=200\d: )", BASE_TESTS)))
assert all(OLD_TESTS[y].startswith(f"{y}: ") for y in range(2004, 2009)) and "; ".join(OLD_TESTS.values()) == BASE_TESTS


def one_off(y, fy):
    """the frozen one-off test of a year on the latest 20-F that reports it"""
    r = ST[max(f for f in FYS if f <= fy and y in ST[f])][y]
    tot = -r["restructuring"] - r["impairment"] - r["gains"] - r["contingent"] + r["workdown"]
    assert 0 < tot < r["ni"], (y, tot, r["ni"], "fails the one-off test")
    g, c = 0.0 - r["gains"], 0.0 - r["contingent"]
    return (f"{y}: restructuring €{-r['restructuring']:,.0f}M, impairment €{-r['impairment']:,.0f}M, other losses and litigation €{g:,.0f}M, "
            f"inventory workdown €{r['workdown']:,.0f}M" + (f", contingent consideration {'loss' if c > 0 else 'gain'} €{abs(c):,.0f}M" if c else "")
            + f" (each before tax): €{tot:,.0f}M against net income of €{r['ni']:,.0f}M")


OPEN = {**{fy: "We are a global pharmaceutical group engaged in the research, development, manufacture and marketing of healthcare products."
           for fy in (2009, 2010, 2011)},
        2012: "We are an integrated, global healthcare company focused on patient needs and engaged in the research, development, manufacture "
              "and marketing of healthcare products."}
GENERIC = "We also face competition from generic drugs that enter the market when our patent protection or regulatory exclusivity expires"
PATENT = {**{fy: "Generic versions of some of our products may be approved for sale in one or more of their major markets." for fy in (2009, 2010, 2011)},
          2012: "In 2012, our patented pharmaceutical business faced important patent expirations and generic competition."}
LINE = {2009: "pharmaceuticals and human vaccines", 2010: "pharmaceuticals and human vaccines",
        2011: "pharmaceuticals, human vaccines and animal health", 2012: "pharmaceuticals, human vaccines and animal health"}
quote(P[2010], "two operating segments: Pharmaceuticals and Human Vaccines (Vaccines)")
quote(P[2011], "three operating segments: Pharmaceuticals, Human Vaccines (Vaccines) and Animal Health")
EU = lambda key: "Europe" if key in ("Q4 2009", "Q1 2010", 2009) else "Western Europe"      # the company's own European line
eu_rx = lambda key: EU(key) + r"(\*{1,2}|\(b\)| \(1\))?"
BUSINESS_EPS = ("amortization of intangible assets,", "impairment of intangible assets,", "restructuring costs *,")
for s in ("Business net income is defined as Net income attributable to equity holders of the Company excluding:",) + BUSINESS_EPS:
    quote(P["Q1 2010"], s)
quote(P["Q4 2009"], "This indicator “business net income”, will replace “adjusted net income excluding selected items”")

for fy in FYS:
    p, sid, st = P[fy], SID[fy], ST[fy]
    for s in (OPEN[fy], GENERIC, PATENT[fy]):
        quote(p, s)
    words = {w: len(re.findall(rf"\b{w}", text(p), re.I)) for w in ("cyclical", "offshor", "off-shor", "cloud")}
    assert not any(words.values()), (fy, words, "read the wording first")
    cur, prev = st[fy], st[fy - 1]
    ls = text(p).split("\n")
    lo = max(i for i, l in enumerate(ls) if l.startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS"))
    cfo = row(p, r"Net cash provided by( / ?\(used in\)|/\(used in\))? operating activities.*", 0, lo, lo + 45)[0][0]
    capex = row(p, r"Acquisitions of property, plant and equipment and intangible assets", 0, lo, lo + 45)[0][0]
    cash = row(p, r"Cash and cash equivalents, end of period", 0, lo, lo + 60)[0][0]
    buy = row(p, r"Acquisition of treasury shares", 0, lo, lo + 60)[0][0]
    dv = row(p, r"Cash dividend paid per share \(€\) \(d\)")[0]
    # sales by segment and by region: the tables whose Total row starts with the year's and the prior year's net sales
    gi = next(i for i, l in enumerate(ls) if l.startswith("Pharmaceuticals |") and len(cells(l)) >= 4 and cells(l)[0] > 20000)
    names = ("Pharmaceuticals", "Vaccines") + (("Animal Health",) if fy > 2010 else ())
    grp = {n: row(p, n, 0, gi, gi + 4)[0] for n in names}
    ti = next(i for i in range(gi, len(ls)) if ls[i].startswith("Total |") and cells(ls[i])[0] == cur["sales"] and
              any(l.startswith("United States |") for l in ls[i - 12:i]))
    top = min(i for i in range(ti - 14, ti) if re.match(eu_rx(fy) + r" \|", ls[i]))
    eu, us = row(p, eu_rx(fy), 0, top, ti)[0], row(p, "United States", 0, top, ti)[0]
    assert abs(sum(g[0] for g in grp.values()) - cur["sales"]) < 1.5, (fy, "segments")
    for r in (eu, us, *grp.values()):            # [year, prior year, reported change, change at constant exchange rates, ...]
        assert abs(pct(r[0], r[1]) - r[2]) < 0.15, (fy, r)
    ys = list(range(2004, fy + 1))
    where = {y: (SID[max(f for f in FYS if f <= fy and y in ST[f])] if y >= 2007 else v08["eps_sources"][str(y)]) for y in ys}
    latest = lambda y: ST[max(f for f in FYS if f <= fy and y in ST[f])][y]
    old = lambda k, y, f: f(latest(y)) if y >= 2007 else v08[k][str(y)]
    tests = "; ".join(OLD_TESTS[y] if y < 2009 else one_off(y, fy) for y in ys)
    recast = ("; sales, tax and margins of 2009 and 2010 are those the FY2011 20-F reclassifies to include Merial, 2004-2008 as first published"
              if fy > 2010 else "")
    v = {
        "published": PUB[fy], "sources": sorted(set(where.values()), key=lambda s: int(s[2:])), "company": NAME(PUB[fy]),
        "exchange": "Euronext Paris", "listed_symbol": "SAN", "fy_label": f"FY{fy % 100:02d}", "business_line": LINE[fy], "eu_label": EU(fy),
        "eps_normalized": {str(y): old("eps_normalized", y, lambda r: r["eps"]) for y in ys}, "eps_sources": {str(y): where[y] for y in ys},
        "eps_basic": {str(y): old("eps_basic", y, lambda r: r["basic"]) for y in ys},
        "revenue_eur_b": {str(y): old("revenue_eur_b", y, lambda r: r["sales"] / 1000) for y in ys}, "revenue_label": "net sales",
        "diluted_shares_m": {str(y): old("diluted_shares_m", y, lambda r: r["shares"]) for y in ys},
        "shares_sources": {str(y): where[y] for y in ys}, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before tax and associates €{cur['pretax']:,.0f}M / net sales €{cur['sales']:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round(cur["gp"] / cur["sales"] * 100, 2), "prev_fy_sales_growth": pct(cur["sales"], prev["sales"]),
        "prev_fy_us_pct": us[3], "prev_fy_eu_pct": eu[3],
        "tax_rate": round(-cur["tax"] / cur["pretax"], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense €{-cur['tax']:,.0f}M / €{cur['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo + capex) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities €{cfo:,.0f}M less acquisitions of property, plant and equipment and intangibles €{-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "dividend_annual": dv[0],
        "dividend_note": f"the FY{fy} dividend put to the annual general meeting (FY{fy} 20-F, selected financial data)",
        "cash_return_text": f"€{-buy:,.0f}M of treasury shares acquired in {fy}" if buy else f"no treasury shares acquired in {fy}",
        "groups": [[n, g[0] / 1000, g[3]] for n, g in grp.items()],
        "groups_basis": f"FY{fy % 100:02d} net sales by segment, growth at constant exchange rates (FY{fy} 20-F)",
        "why": (f"'{OPEN[fy]}' (FY{fy} 20-F, Item 4); its words on generics: '{PATENT[fy].rstrip('.')}' and '{GENERIC}'; "
                f"the FY{fy} 20-F nowhere calls the business cyclical"),
        "pe_window_start": "2004-01-01",
        "normalization": ("IFRS diluted EPS as the 20-F's income statement prints it, from 2004, the first year reported under IFRS; the "
                          "company's own 'adjusted' EPS, and the 'business' EPS that replaces it from 2010, also remove the recurring "
                          "amortization of acquired intangible assets, so they do not exclude only one-offs and are shown only; one-off tests, "
                          f"listed items against net income: {tests}: no year fails, all kept{recast}")}
    if fy >= 2011:                               # the vintages in force once CLOUD is live (2012-10-30)
        v["theme_reads"] = {"CLOUD": (f"read as out of scope: its registered scope names no pharmaceutical business, and the FY{fy} 20-F nowhere "
                                      "contains the word cloud")}
    F["history_vintages"].append(v)

# ══════════════════════════════════════════════════════════════════
# 3. The prints
# ══════════════════════════════════════════════════════════════════
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {"Q1": "Q2 {y} print (end of July)", "Q2": "Q3 {y} print (end of October)", "Q3": "Q4 {y} print (mid-February)",
        "Q4": "Q1 {n} print (end of April)"}
PRETAX = r"Income before tax and associates( and joint ventures)?"
EPS_RX = r"(Consolidated [Ee]|E)arnings per share ?(\(\d\))? ?\(in euros\)"
b_q4 = next(x for x in BASE["prints"] if x["quarter"] == "Q4 2008")


def ifrs(q):
    """the consolidated (IFRS) figures of the release: (quarter, year-ago quarter, full year or None), each {sales, gp, pretax, tax, eps, shares}"""
    p = P[q]
    if q == "Q4 2009":        # the last release with the old three-step reconciliation, whose last column is the consolidated statement; it
        out = []              # prints only the EPS of the year-ago quarter, whose other figures stand as the Q4 2008 release gave them
        for nth, sh, e in ((2, 0, 0), (3, 1, 2)):
            pt, i = row(p, PRETAX, nth)
            x = {"pretax": pt[-1], "gp": above(p, "Gross profit", i, 14)[-1], "sales": above(p, "Net sales", i, 17)[-1],
                 "tax": row(p, r"Income tax expense", 0, i, i + 3)[0][-1],
                 "shares": row(p, r"Average number of shares outstanding \(millions\)", sh)[0][0]}
            eps = [k for k in (row(p, r"200[89] earnings per share \(in € ?\)(\*\*)?", n)[0][-1] for n in (e, e + 1))]
            x["eps"] = eps[0]
            out.append((x, eps[1]))
        r = b_q4["raw"]
        assert out[0][1] == b_q4["eps_q"] and out[1][1] == v08["eps_basic"]["2008"], out
        return out[0][0], {"sales": r["rev_m"], "gp": r["gp_m"], "pretax": r["pretax_m"], "eps": out[0][1]}, out[1][0]
    pt, i = row(p, PRETAX, 0)
    assert len([l for l in text(p).split("\n") if re.match(PRETAX + r" \|", l)]) == (2 if q == "Q2 2010" else 1), (q, "consolidated statements")
    ncol = 2 if q.startswith("Q1") or q == "Q2 2010" else 4      # Q2 2010 prints the quarter's statement, then the half year's
    got = {"pretax": pt, "gp": above(p, "Gross profit", i, 18), "sales": above(p, "Net sales", i, 21),
           "tax": row(p, r"Income tax expenses?( ?\(2\))?", 0, i, i + 3)[0]}
    got["eps"] = row(p, EPS_RX, 0, i, i + 12)[0]
    assert all(len(v) == ncol for v in got.values()), (q, got)
    if q[3:] == "2010":
        w = {"Q1": "first", "Q2": "second", "Q3": "third", "Q4": "fourth"}[q[:2]]
        sh = [float(sentence(p, rf"average number of shares outstanding of ([\d,]+\.\d) million in the {w} quarter of 2010").group(1).replace(",", ""))]
        if q == "Q4 2010":
            sh += [None, float(sentence(p, r"average number of shares outstanding of ([\d,]+\.\d) million in 2010").group(1).replace(",", ""))]
    else:
        sh = row(p, r"Average number of shares outstanding \(million\)", 0, i, i + 12)[0]
    col = lambda k: {f: v[k] for f, v in got.items()}
    c, o = col(0), col(1)
    c["shares"] = sh[0]
    full = {**col(2), "shares": sh[2]} if q.startswith("Q4") else None
    return c, o, full


F_OLD = {x["quarter"]: x for x in BASE["prints"]}


def regions(q, total, k=0):
    """the region table of the release whose TOTAL row starts with the quarter's net sales: {region: [EUR M, % CER]} for column pair k"""
    p = P[q]
    ls = text(p).split("\n")
    ti = [i for i, l in enumerate(ls) if l.startswith("TOTAL |") and cells(l) and cells(l)[0] == total]
    assert len(ti) == 1, (q, ti)
    top = max(i for i, l in enumerate(ls[:ti[0]]) if l.strip().startswith("Net sales by geographic region"))
    quote(p, ls[ti[0]])
    if EU(q) == "Europe":
        rx = {"us": "United States", "eu": "Europe", "other": "Other Countries"}
    else:
        rx = {"us": "United States", "eu": eu_rx(q), "em": r"Emerging Markets(\*{1,2}|\(a\))", "rest": r"Rest of the world(\*{2,3}|\(c\))"}
    rx["east"] = r"of which Eastern Europe(, Russia)? and Turkey"
    pick = lambda c: c[2 * k:2 * k + 2]
    out = {n: pick(row(p, r, 0, top, ti[0])[0]) for n, r in rx.items()}
    out["total"] = pick(cells(ls[ti[0]]))
    if q == "Q4 2009" and k == 0:                # the release prints Europe as 2,892, two digits transposed: the total less the other regions
        e = out["total"][0] - out["us"][0] - out["other"][0]          # and the year less its first three quarters both give 2,982
        assert out["eu"][0] == 2892 and e == 2982 == row(p, "Europe", 0, top, ti[0])[0][2] - sum(
            F_OLD[f"Q{i} 2009"]["raw"]["eu_m"] for i in (1, 2, 3)), (e, out)
        out["eu"] = [e, out["eu"][1]]
    parts = [v[0] for n, v in out.items() if n not in ("total", "east")]
    assert abs(sum(parts) - out["total"][0]) <= 1.5, (q, k, out)
    return out


FULL = {}
QS = [k for k in SID if isinstance(k, str) and k != "name"]
for q in QS:
    p, sid, qn, y = P[q], SID[q], int(q[1]), int(q[3:])
    cur, old, full = ifrs(q)
    FULL[q] = full
    g = regions(q, cur["sales"])
    us, eu, tot = g["us"], g["eu"], g["total"]
    if q[3:] == "2010" and qn < 4:               # not yet restated for Merial: the year-ago quarter is the one its own release printed
        o = F_OLD[f"Q{qn} 2009"]["raw"]
        assert (old["sales"], old["gp"], old["pretax"]) == (o["rev_m"], o["gp_m"], o["pretax_m"]), (q, old, o)
    others = ([("other countries", g["other"])] if "other" in g else [("Emerging Markets", g["em"]), ("rest of the world", g["rest"])])
    rep = pct(cur["sales"], old["sales"])
    gm, gm0 = cur["gp"] / cur["sales"] * 100, old["gp"] / old["sales"] * 100
    pt, pt0 = cur["pretax"] / cur["sales"] * 100, old["pretax"] / old["sales"] * 100
    day = PUB[q]
    note = ""
    if y == 2011:
        note = "; the year-ago quarter as this release restates it, with Merial"
    elif y == 2013:
        note = "; the year-ago quarter as this release restates it (IAS 19R)"
    pr = {"quarter": q, "fy": y, "q": qn, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}",
          "release_time": F["sources"][sid]["filed"],
          "raw": {"rev_m": cur["sales"], "rev_prior_m": old["sales"], "gp_m": cur["gp"], "gp_prior_m": old["gp"], "pretax_m": cur["pretax"],
                  "pretax_prior_m": old["pretax"], "shares_m": cur["shares"], "us_m": us[0], "eu_m": eu[0],
                  "other_m": sum(v[0] for _, v in others), "us_stated_pct": us[1], "eu_stated_pct": eu[1], "total_stated_pct": tot[1],
                  "fx_points": None, "east_m": g["east"][0], "east_stated_pct": g["east"][1]},
          "sales_b": round(cur["sales"] / 1000, 3), "sales_pct": rep, "us_pct": us[1], "eu_pct": eu[1], "eu_label": EU(q),
          "geo_note": (f"U.S. €{us[0]:,.0f}M {us[1]:+.1f}%, {EU(q)} €{eu[0]:,.0f}M {eu[1]:+.1f}%, "
                       + ", ".join(f"{n} €{v[0]:,.0f}M {v[1]:+.1f}%" for n, v in others) + ", at constant exchange rates, as stated"
                       + ("; the release prints Europe's sales as €2,892M, its total and the year's figures give €2,982M" if q == "Q4 2009" else "")),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pt, 2),
          "pretax_margin_bp": round((pt - pt0) * 100, 1), "eps_q": cur["eps"], "eps_q_prior": old["eps"], "shares_m": cur["shares"],
          "lc_pct": tot[1], "lc_note": f"net sales {tot[1]:+.1f}% at constant exchange rates, as stated ({rep:+.1f}% reported{note})",
          "next_print": NEXT[q[:2]].format(y=y, n=y + 1), "prior_source": "SW17" if q == "Q4 2009" else sid}
    if full:                                     # the full year extends the history until the 20-F (basic EPS and average shares outstanding)
        st = ST[y][y]
        assert (full["sales"], full["gp"], full["pretax"], full["tax"], full["eps"], full["shares"]) == (
            st["sales"], st["gp"], st["pretax"], st["tax"], st["basic"], st["basic_shares"]), (q, full, st)
        a = regions(q, cur["sales"], 1)
        assert a["total"][0] == st["sales"]
        prior = ST[y][y - 1]["sales"]
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": full["eps"], "revenue_eur_b": full["sales"] / 1000,
            "diluted_shares_m": full["shares"], "pretax_margin": round(full["pretax"] / full["sales"] * 100, 2),
            "gross_margin": round(full["gp"] / full["sales"] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} income before tax and associates €{full['pretax']:,.0f}M / net sales €{full['sales']:,.0f}M ({q} release)",
            "sales_growth": pct(full["sales"], prior), "us_pct": a["us"][1], "eu_pct": a["eu"][1], "eu_label": EU(q),
            "tax_rate": round(-full["tax"] / full["pretax"], 4),
            "tax_note": f"FY{y % 100:02d} income tax expense €{-full['tax']:,.0f}M / €{full['pretax']:,.0f}M",
            "normalization_note": (f"FY{y % 100:02d} from the {q} release: consolidated basic EPS €{full['eps']:.2f} on {full['shares']:,.1f}M "
                                   "average shares outstanding (the release prints no diluted figure)")}
    F["prints"].append(pr)
NEWP = {x["quarter"]: x for x in F["prints"]}
for y in (2010, 2011, 2012):                     # the four quarters as published add up to the year (2010: before Merial)
    for k, s in (("rev_m", "sales"), ("gp_m", "gp"), ("pretax_m", "pretax")):
        assert abs(sum(NEWP[f"Q{i} {y}"]["raw"][k] for i in range(1, 5)) - ST[y][y][s]) <= 2, (y, k)
for y in (2011, 2012):                           # and the restated year-ago quarters of 2011 to the recast 2010
    for k, s in (("rev_prior_m", "sales"), ("gp_prior_m", "gp"), ("pretax_prior_m", "pretax")):
        assert abs(sum(NEWP[f"Q{i} {y}"]["raw"][k] for i in range(1, 5)) - ST[y][y - 1][s]) <= 2, (y, k)
assert NEWP["Q1 2013"]["eps_q_prior"] == 1.37 and NEWP["Q1 2012"]["eps_q"] == 1.38   # IAS 19R: each release as published
sentence(P["Q2 2013"], r"Including impact of transition to IAS 19R")
sentence(P["Q1 2011"], r"Merial is now fully consolidated")

# ══════════════════════════════════════════════════════════════════
# 4. Guides (business EPS at constant exchange rates: shown, no field), dividends, the change of name
# ══════════════════════════════════════════════════════════════════
CER = " (constant exchange rates)"
G = [("Q4 2009", 2010, r"expects growth4 in Business EPS2 at constant exchange rates to be between 2% and 5% in 2010", "+2% to +5%"),
     ("Q1 2010", 2010, r"expects growth4 in business EPS1 at constant exchange rates to be between 2% and 5% in 2010", "+2% to +5%"),
     ("Q2 2010", 2010, r"expects business EPS1 for the year 2010 to be flat to minus 4% versus 2009 4, at constant exchange rates", "0% to -4%"),
     ("Q3 2010", 2010, r"now expects business EPS1 growth for 2010 to be between 0% and 2% versus 20094 business EPS, at constant exchange rates", "0% to +2%"),
     ("Q4 2010", 2011, r"should lead to 2011 business EPS1 5% to 10% lower at CER than 2010 business EPS7", "-5% to -10%"),
     ("Q2 2011", 2011, r"expects 2011 business EPS1 to be 2% to 5% lower than 2010 business EPS7 at CER", "-2% to -5%"),
     ("Q3 2011", 2011, r"continues to expect 2011 business EPS1 to be 2% to 5% lower than 2010 business EPS8 at CER", "-2% to -5%"),
     ("Q4 2011", 2012, r"should lead to a 2012 business EPS1 12% to 15% lower at CER than 20118", "-12% to -15%"),
     ("Q1 2012", 2012, r"2012 business EPS1 is expected to be 12% to 15% lower at CER than 20118", "-12% to -15%"),
     ("Q2 2012", 2012, r"2012 business EPS1 is expected to be 12% to 15% lower at CER than 20118", "-12% to -15%"),
     ("Q3 2012", 2012, r"2012 business EPS1 is now expected to be around 12% lower at CER than 20117", "around -12%"),
     ("Q4 2012", 2013, r"should lead to a 2013 business EPS flat to 5% lower than 20127 at CER", "0% to -5%"),
     ("Q1 2013", 2013, r"should lead to a 2013 business EPS\(1\) of flat to 5% lower than 2012\(6\) at CER", "0% to -5%"),
     ("Q2 2013", 2013, r"2013 business EPS is expected to be 7% to 10% lower than 2012 at CER\(9\)", "-7% to -10%"),
     ("Q3 2013", 2013, r"2013 business EPS is therefore expected to be around 10% lower than 2012 at CER\(6\)", "around -10%")]
for q, fy, rx, short in G:
    F["guides"].append({"fy": fy, "published": PUB[q], "source": SID[q], "doc": f"{q} release", "adj_growth": short + CER,
                        "adj_quote": sentence(P[q], rx).group(0), "measure": "business EPS",
                        "excludes": "amortization and impairment of intangible assets and restructuring costs"})
quote(P["Q1 2011"], "Full year 2011 guidance provided earlier this year will be reviewed at half-year results.")   # no numbers: the last ones stand
for q, fy, rx, amt in (("Q4 2009", 2009, r"Proposed dividend of €2\.40 per share", 2.40), ("Q4 2010", 2010, r"Proposed dividend of €2\.50", 2.50),
                       ("Q4 2011", 2011, r"The proposed dividend of €2\.65 per share", 2.65),
                       ("Q4 2012", 2012, r"The proposed dividend of €2\.77 per share", 2.77)):
    F["dividends"].append({"published": PUB[q], "source": SID[q], "annual": amt,
                           "note": f"the FY{fy} dividend the Board proposes ({q} release: '{sentence(P[q], rx).group(0)}')"})
    assert amt == next(v for v in F["history_vintages"] if v["fy_label"] == f"FY{fy % 100:02d}")["dividend_annual"], (q, "the 20-F's dividend")
F["company_names"].append({"published": PUB["name"], "source": SID["name"], "name": "Sanofi",
                           "quote": quote(P["name"], "The shareholders also approved the change of name of the company to « Sanofi »."),
                           "note": "the listing and its symbol (Euronext Paris: SAN) do not change"})
assert PUB["name"] == "2011-05-09"

# ── the closes as traded (retro_tool.split_factor) against the 20-Fs' price tables (Bloomberg) ──
Q0, HL = _c["indicators"]["quote"][0], {}
for i, t in enumerate(_c["timestamp"]):
    if Q0["close"][i] is not None:
        yr, x_ = int(DAY(t)[:4]), retro_tool.split_factor(_c, DAY(t))
        h, l = HL.get(yr, (0, 1e9))
        HL[yr] = (max(h, Q0["high"][i] * x_), min(l, Q0["low"][i] * x_))
table = {}
for fy in FYS:
    ls = text(P[fy]).split("\n")
    lo = next(i for i, l in enumerate(ls) if l.startswith("Calendar period | High | Low"))
    i = next(i for i in range(lo, len(ls)) if ls[i].strip() == str(fy))
    table[fy] = row(P[fy], r"Full Year", 0, i, i + 7)[0][:2]
gap = {y: [round(HL[y][j] - table[y][j], 3) for j in (0, 1)] for y in table}
assert all(abs(g) < 0.011 for v in gap.values() for g in v), ("the prices are not as traded", gap)
F["price_basis_2010_2013"] = {"sources": [SID[fy] for fy in FYS], "yearly_high_low": {str(y): v for y, v in table.items()},
                              "note": BASE["price_basis"]["note"]}
F = {"_doc_2008_2009": F.pop("_doc_2008_2009"),
     "_doc_2010_2013": ("sanofi-aventis, from May 2011 Sanofi (Euronext Paris: SAN) 2010-2013, appended by retro/generators/snw/gen_snw_2010.py "
                        "from the 20-F and 6-K filings of CIK 1121404 (retro/README.md, 'SNW 2010-2013'). Method r2. Do not edit by hand."), **F}

# ── every earlier fact is unchanged ──
for k, v in BASE0.items():
    if k in LISTS:
        assert F[k][:len(v)] == v and all(FIRST <= x["published"] <= CUT for x in F[k][len(v):]), k
        assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
    elif isinstance(v, dict) and k in ("sources", "sixk_accepted"):
        assert {i: F[k][i] for i in v} == v and list(F[k])[:len(v)] == list(v), k
    else:
        assert F[k] == v, k

out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(SHEET != out)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_snw_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
