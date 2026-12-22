#!/usr/bin/env python3
"""
Extend retro/facts/SNW.json (Sanofi; Euronext Paris: SAN; SEC CIK 1121404) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from the company's own 20-Fs and results releases (6-K).

    python3 -I retro/generators/snw/gen_snw.py DIR                 # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/snw/gen_snw_2010.py DIR            # appends 2010-2013
    python3 -I retro/generators/snw/gen_snw_2014.py DIR            # appends 2014-2017
    python3 -I retro/generators/snw/gen_snw_2018.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_snw_2018.json

DIR is an edgar.py download directory (session scratchpad, never committed). For this script alone:
    python3 retro/tools/edgar.py index 1121404 DIR
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2018-01-01 --to 2022-01-05 --forms 6-K 6-K/A 20-F 20-F/A
Every earlier source, vintage, print, guide, dividend and record is asserted unchanged: this script only appends. Every figure is read
from its own labelled row, every rate is computed, every quotation is asserted in its own filing. Dates as in gen_snw_2014.py.
EPS from FY2017 is the IFRS diluted EPS 'excluding the exchanged/held-for-exchange Animal Health business' that the income statement
prints: since the exchange closed on 2017-01-01 that line holds only its gain and later adjustments. To FY2016 EPS stays the total.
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
FIRST, CUT, BASE_SOURCES = "2018-01-01", "2021-12-31", 61
D, CHECK = sys.argv[1], "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SAN.PA")
DAY = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
DAYS = sorted({DAY(t) for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

# ── the base: the 2008-2017 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
BASE = json.loads(SHEET)
for k in ("_doc_2018_2021", "price_basis_2018_2021"):
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
BASE["sixk_accepted"] = {k: v for k, v in BASE["sixk_accepted"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert (len(BASE["sources"]), len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["guides"]), len(BASE["dividends"])) == (
    61, 42, 11, 41, 10)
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
        c = c.replace("—%", "0.0%")                                     # a dash with its percent sign: unchanged
        c = re.sub(r"(?<=\d) (?=\d{3}\b)", "", re.sub(r"\([a-h]\)$", "", c.strip().rstrip("*")).strip())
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

# ══════════════════════════════════════════════════════════════════
# 1. The documents, in order of publication: SW62 on
# ══════════════════════════════════════════════════════════════════
DOCS = [("Q4 2017", "0001193125-18-034550", "EX-99.1", "February 7, 2018"), (2017, "0001193125-18-073307", "20-F", None),
        ("Q1 2018", "0001193125-18-138290", "EX-99.1", "April 27, 2018"), ("Q2 2018", "0001193125-18-232871", "EX-99.1", "July 31, 2018"),
        ("Q3 2018", "0001193125-18-313798", "EX-99.1", "October 31, 2018"), ("Q4 2018", "0001193125-19-030709", "EX-99.1", "February 7, 2019"),
        (2018, "0001193125-19-068926", "20-F", None), ("Q1 2019", "0001193125-19-124231", "EX-99.4", "April 26, 2019"),
        ("Q2 2019", "0001193125-19-205456", "EX-99.1", "July 29, 2019"), ("Q3 2019", "0001193125-19-280117", "EX-99.1", "October 31, 2019"),
        ("Q4 2019", "0001193125-20-026621", "EX-99.1", "February 6, 2020"), (2019, "0001121404-20-000006", "20-F", None),
        ("Q1 2020", "0001193125-20-121046", "EX-99.1", "April 24, 2020"), ("Q2 2020", "0001121404-20-000017", "EX-99.1", "July 29, 2020"),
        ("Q3 2020", "0001121404-20-000020", "EX-99.1", "October 29, 2020"), ("Q4 2020", "0001121404-21-000002", "EX-99.1", "February 5, 2021"),
        (2020, "0001121404-21-000004", "20-F", None), ("Q1 2021", "0001121404-21-000006", "EX-99.1", "April 28, 2021"),
        ("Q2 2021", "0001121404-21-000011", "EX-99.1", "July 29, 2021"), ("Q3 2021", "0001121404-21-000017", "EX-99.1", "October 28, 2021")]
# the four releases made on a Friday, whose models are dated that day (their 6-Ks came after the close or on the Monday): the time stamp in
# the metadata of a public copy of the release, opened on 2026-12-22 (the page's own 'published' field, UTC)
HOUR = {"Q1 2018": "a republished copy of the release is stamped 11:26 UTC, 13:26 in Paris",
        "Q1 2019": "a republished copy of the release is stamped 12:06 UTC, 14:06 in Paris",
        "Q1 2020": "a republished copy of the release is stamped 08:30 UTC, 10:30 in Paris",
        "Q4 2020": "the release's page on the company's own site is stamped 06:30 UTC, 07:30 in Paris"}
P, SID, PUB = {}, {}, {}
for i, (key, acc, ex, line) in enumerate(DOCS, BASE_SOURCES + 1):
    sid = SID[key] = f"SW{i}"
    if isinstance(key, int):
        P[key] = source(sid, acc, ex, f"Sanofi FY{key} 20-F",
                        "income statement, cash flow statement, net sales by geographic region (IFRS), business description and risk factors")
    else:
        day = dt.datetime.strptime(line, "%B %d, %Y").date().isoformat()
        t = accepted(acc)
        assert day in DAYS and t.date().isoformat() >= day, (key, day)
        friday = max(d for d in DAYS if d < (dt.date.fromisoformat(day) + dt.timedelta(7 - dt.date.fromisoformat(day).weekday())).isoformat())
        assert (day == friday) == (key in HOUR), (key, "a release on its week's last trading day needs evidence of the hour")
        fl = (f"release dated {day}, public by that day's Paris close ({HOUR[key]}, before that day's close)" if key in HOUR
              else f"release dated {day}, no hour given, so used from the next trading day")
        P[key] = source(sid, acc, ex, f"Sanofi {key} results release (6-K)",
                        "net sales by region, consolidated (IFRS) income statement, outlook", day, fl)
        quote(P[key], f"Paris, {line}")
        F["sixk_accepted"][sid] = dated(acc)[1]
    PUB[key] = F["sources"][sid]["published"]
assert list(PUB.values()) == sorted(PUB.values())

# ══════════════════════════════════════════════════════════════════
# 2. The history vintages (FY2017-FY2020 20-Fs)
# ══════════════════════════════════════════════════════════════════
FYS = (2017, 2018, 2019, 2020)
AHX = r"excluding the exchanged/held-for-exchange Animal Health business"
BUL = r"[-–•▪◾◆∎] ?"
CFO = rf"Net cash provided by/\(used in\) operating activities {AHX}"


def statement(fy):
    """The IFRS consolidated income statement of the FY20-F, three years: {year: {field: value}} (EUR millions, shares millions)."""
    p = P[fy]
    ls = text(p).split("\n")
    lo = next(i for i, l in enumerate(ls) if re.match(r"Net sales \| D\.35", l))
    years = [fy, fy - 1, fy - 2]
    hd = next(ls[k] for k in range(lo - 1, lo - 4, -1) if re.search(r"\| .*20\d\d", ls[k]))
    assert re.findall(r"\| (20\d\d)", hd) == [str(y) for y in years], (fy, hd)
    quote(p, hd)
    get = lambda rx: row(p, rx, 0, lo, lo + 40)[0]
    out = {"sales": get(r"Net sales"), "gp": get(r"Gross profit"),
           "pretax": get(r"Income before tax and investments accounted for using the equity method"), "tax": get(r"Income tax expense"),
           "restructuring": get(r"Restructuring costs and similar items"), "impairment": get(r"Impairment of intangible assets"),
           "gains": get(r"Other gains and losses, and litigation"), "contingent": get(r"Fair value remeasurement of contingent consideration"),
           "ni": get(r"Net income attributable to equity holders of Sanofi"),
           "ah": get(r"Net income/\(loss\) of the exchanged/held-for-exchange Animal Health business(\([a-z]\))?"),
           "basic_shares": get(r"Average number of shares outstanding \(million\)"),
           "shares": get(r"Average number of shares (outstanding )?after dilution \(million\)"),
           "basic_total": get(BUL + r"Basic earnings per share \(in euros\)"), "eps_total": get(BUL + r"Diluted earnings per share \(in euros\)"),
           "basic": get(BUL + rf"Basic earnings per share {AHX} \(in euros\)"), "eps": get(BUL + rf"Diluted earnings per share {AHX} \(in euros\)")}
    out["regeneron"] = get(r"Gain on Regeneron investment arising from transaction of May 29, 2020") if fy == 2020 else [0.0] * 3
    clo = next(i for i, l in enumerate(ls) if i > lo and re.match(r"Net income attributable to equity holders of Sanofi \|", l)
               and any(re.match(CFO, x) for x in ls[i:i + 40]))
    out["workdown"] = row(p, r"Impact of the workdown of acquired inventories remeasured at fair value", 0, clo, clo + 60)[0]
    for k, v in out.items():
        assert len(v) == 3, (fy, k, v)
    res = {y: {k: out[k][i] for k in out} for i, y in enumerate(years)}
    for y, r in res.items():                    # the statement's own arithmetic, with and without the Animal Health line
        for ni, e, b in ((r["ni"], "eps_total", "basic_total"), (r["ni"] - r["ah"], "eps", "basic")):
            assert abs(ni / r["shares"] - r[e]) < 0.0061 and abs(ni / r["basic_shares"] - r[b]) < 0.0061, (fy, y, ni, r)
    if fy == 2020:                               # the FY2020 20-F has no five-year selected data
        assert not any(l.startswith("Diluted earnings per share (€)") for l in ls)
        return res
    s = next(i for i, l in enumerate(ls) if re.match(r"Net sales(\([a-h]\))? \|", l) and len(cells(l)) == 5)
    ns = row(p, r"Net sales(\([a-h]\))?", 0, s, s + 1)[0]
    b = next(i for i in range(s, s + 30) if ls[i].startswith("Basic earnings per share"))
    dl = next(i for i in range(s, s + 30) if ls[i].startswith("Diluted earnings per share"))
    who = r"Net income attributable to equity holders of Sanofi"
    be, de = row(p, who, 0, b, dl)[0], row(p, who, 0, dl, dl + 5)[0]
    dil = sentence(p, r"potentially dilutive effect(; i\.e\.,?|:) ?[\d,.]+ million shares in 20\d\d, .{60,220}?million shares in " + str(fy - 4)).group(0)
    sh = {int(y): num(v) for v, y in re.findall(r"([\d,]+\.\d) million shares in (20\d\d)", dil)}
    assert all(len(x) == 5 for x in (ns, be, de)) and sorted(sh) == list(range(fy - 4, fy + 1)), (fy, ns, be, de, sh)
    for j, y in enumerate(range(fy, fy - 5, -1)):
        x = {"sales": ns[j], "basic_total": be[j], "eps_total": de[j], "shares": sh[y]}
        if y in res:
            assert all(abs(x[k] - res[y][k]) < (0.11 if k == "shares" else 1e-9) for k in x), (fy, y, x, "selected data against the statement")
        else:
            res[y] = x
    return res


ST = {fy: statement(fy) for fy in FYS}
v16 = BASE["history_vintages"][-1]
assert v16["fy_label"] == "FY16"
# IFRS EPS: the total to FY2016 (Animal Health was a business of the group), without the Animal Health line from FY2017 (the gain alone)
AH_FROM = 2017
KEYS = {"eps_normalized": lambda r, y: r["eps" if y >= AH_FROM else "eps_total"], "eps_basic": lambda r, y: r["basic" if y >= AH_FROM else "basic_total"],
        "revenue_eur_b": lambda r, y: r["sales"] / 1000, "diluted_shares_m": lambda r, y: r["shares"]}
last = lambda y, fy: max(f for f in FYS if f <= fy and y in ST[f])           # the latest 20-F that reports the year
# what the 20-Fs restate, in full: IFRS 15 (2016 and 2017, in the FY2018 20-F); IFRS 9 and IFRS 16 restate no earlier year
assert [(ST[f][2017]["sales"], ST[f][2017]["eps_total"], ST[f][2017]["eps"]) for f in (2017, 2018, 2019)] == [
    (35055, 6.66, 2.99), (35072, 6.64, 2.98), (35072, 6.64, 2.98)]
assert [ST[f][2018]["eps"] for f in (2018, 2019, 2020)] == [3.44] * 3 and [ST[f][2019]["eps"] for f in (2019, 2020)] == [2.31] * 2
assert ST[2020][2020]["eps"] == ST[2020][2020]["eps_total"] == 9.77 and [ST[f][2016]["sales"] for f in (2017, 2018, 2019)] == [33821, 33809, 33809]
assert all(ST[f][y]["eps_total"] == v16["eps_normalized"][str(y)] for f in FYS for y in ST[f] if y <= 2016)
assert all(ST[f][y]["sales"] == v16["revenue_eur_b"][str(y)] * 1000 for y in (2013, 2014, 2015) for f in FYS if y in ST[f])
sentence(P[2018], r"Includes the effects of first-time application of IFRS 15 on revenue recognition")
sentence(P[2019], r"relating to the final settlement signed in September 2019 with Boehringer Ingelheim")

OLD = v16["normalization"].split("listed items against net income: ")[1].split(": no year fails")[0]
OLD = dict(zip(range(2007, 2017), re.split(r"; (?=20\d\d: )", OLD)))
assert all(OLD[y].startswith(f"{y}: ") for y in range(2007, 2017))


def after_tax(p, col, reg_net, r):
    """Net one-off items after tax (EUR millions, a charge positive) from the reconciliation's own tax effects in file p: its one line
    for amortization and impairment is apportioned by amount (the PFE and MRK reading), amortization itself recurs and stays out"""
    ls = text(p).split("\n")
    i = max(k for k, l in enumerate(ls) if re.match(r"Tax effects? of (the )?items listed above ?(\([\d/() ]+\))?:? \|", l) and len(cells(l)) > col)
    quote(p, ls[i])
    t = lambda rx: row(p, r"[•▪]?" + rx, 0, i, i + 9)[0][col]
    am, im = (row(p, rf"{n} of intangible assets ?(\([a-z\d]\))?", 0, i - 12, i)[0][col] for n in ("Amortization", "Impairment"))
    assert im == -r["impairment"], (p, im, r)
    share = t(r"[Aa]mortization and impairment of intangible assets") * im / (am + im)
    tax = (share + t(r"[Ff]air value remeasurement of contingent consideration") + t(r"[Ee]xpenses arising from the impact of acquisitions on inventories")
           + t(r"[Rr]estructuring costs and similar items") + t(r"[Oo]ther tax effects"))
    pre = im - r["restructuring"] - r["gains"] - r["contingent"] + r["workdown"]
    return pre + tax - reg_net


def verdict(net, ni):
    """kept while the net items leave the year's EPS between half and double the EPS without them (method r2, per share, after tax)"""
    ratio = ni / (ni + net)
    assert 0.5 <= ratio <= 2, (net, ni, ratio, "the year is distorted")
    return (f"after tax €{abs(net):,.0f}M of net {'charges' if net > 0 else 'gains'}, so the year's EPS is {ratio:.2f} times the EPS without them: "
            "kept, a near case")


def one_off(y, fy):
    """the frozen one-off test of a year, on its income statement without the Animal Health line"""
    if y < AH_FROM:
        return OLD[y]
    r = ST[last(y, fy)][y]
    ni = r["ni"] - r["ah"]
    tot = -r["restructuring"] - r["impairment"] - r["gains"] - r["contingent"] + r["workdown"] - r["regeneron"]
    side = lambda v, a, b: f"{a if v >= 0 else b} €{abs(v):,.0f}M"
    s = (f"{y}: restructuring €{-r['restructuring']:,.0f}M, impairment €{-r['impairment']:,.0f}M, other "
         f"{side(-r['gains'], 'losses and litigation', 'gains and litigation')}, inventory workdown €{r['workdown']:,.0f}M, contingent consideration "
         f"{side(-r['contingent'], 'loss', 'gain')}" + (f", gain on the Regeneron shares €{r['regeneron']:,.0f}M" if r["regeneron"] else "")
         + f" (each before tax): {'a net gain of ' if tot < 0 else ''}€{abs(tot):,.0f}M against net income"
         + f" without the Animal Health line of €{ni:,.0f}M")
    if 0 < tot < ni:
        return s
    assert y in (2019, 2020), (y, tot, ni)
    net_reg = 0.0
    if y == 2020:
        ls = text(P[2020]).split("\n")
        net_reg = -next(row(P[2020], re.escape(l.split("|")[0].strip()), 0, i, i + 1)[0] for i, l in enumerate(ls)
                        if l.startswith("Gain on Regeneron investment arising from transaction of May 29, 2020, net of tax"))[0]
        assert net_reg == 6880
    return s + "; " + verdict(after_tax(P[y], 0, net_reg, r), ni)


OPEN = "Sanofi is a leading global healthcare company, focused on patient needs and engaged in the research, development, manufacture and marketing of therapeutic solutions."
GENERIC = {**{fy: ("We are faced with intense competition from generic products, biosimilars and brand-name drugs including from retail chains and distributors.",
                   "We also face competition from generic drugs that enter the market when our patent protection or regulatory exclusivity expires") for fy in (2017, 2018)},
           **{fy: ("Among our flagship products, Lantus®, Lovenox® and Plavix® already face generic competition on the market.",
                   "may result in significant competition from generic products and can result in a dramatic reduction in sales of the original branded product")
              for fy in (2019, 2020)}}
CLOUDS = "dependent on our information systems (including cloud-based"
GHG = "greenhouse gas emissions and climate disruption"
TV = "television, radio, newspapers and magazines, and digital channels (such as the internet)"
ECOM = "Our Consumer Healthcare products are also sold and distributed through e-commerce, which is a growing trend in consumer behavior."
COUNTS = {2017: (1, 5, 0, 8), 2018: (1, 5, 1, 8), 2019: (2, 3, 1, 5), 2020: (1, 3, 2, 7)}      # cloud, online, e-commerce, carbon
EU_NOTE = "Israel and Ukraine are now included in the Europe region."

for fy in FYS:
    p, sid, st = P[fy], SID[fy], ST[fy]
    for s in (OPEN, *GENERIC[fy], TV, CLOUDS, GHG):
        quote(p, s)
    n = lambda w: len(re.findall(rf"\b{w}", text(p), re.I))
    assert not any(n(w) for w in ("cyclical", "offshor", "off-shor", "ecommerce", "electronic commerce", "amazon", "streaming", "cord-cutting", "fossil",
                                  "energy transition", "decarboni", "electric vehicle", "electric car", "battery", "crypto", "blockchain", "bitcoin",
                                  "digital currenc", "digital asset", "defi\\b")), (fy, "read the wording first")
    assert (n("cloud"), n("online"), n("e-commerce"), n("carbon")) == COUNTS[fy], (fy, n("cloud"), n("online"), n("e-commerce"), n("carbon"))
    cur, prev = st[fy], st[fy - 1]
    ls = text(p).split("\n")
    lo = next(i for i, l in enumerate(ls) if re.match(r"Net sales \| D\.35", l))
    lo = next(i for i, l in enumerate(ls) if i > lo and re.match(r"Net income attributable to equity holders of Sanofi \|", l)
               and any(re.match(CFO, x) for x in ls[i:i + 40]))
    cfo = row(p, CFO + r"(\([a-z\d]\))?", 0, lo, lo + 35)[0][0]
    capex = row(p, r"Acquisitions of property, plant and equipment and intangible assets", 0, lo, lo + 35)[0][0]
    cash = row(p, r"Cash and cash equivalents, end of period", 0, lo, lo + 65)[0][0]
    buy = row(p, r"Acquisitions? ?of treasury shares", 0, lo, lo + 65)[0][0]
    dv = float(sentence(p, rf"ask(ed)? (our shareholders )?to approve a dividend of €(\d\.\d\d) per share").group(3))
    # sales by segment (the first table by business unit) and by region
    gi = next(i for i, l in enumerate(ls) if re.match(r"Consumer Healthcare GBU", l) and len(cells(l)) == 4)
    grp = {n_: row(p, rx, 0, gi - 2, gi + 3)[0] for n_, rx in (("Pharmaceuticals", r"(Total Pharmaceuticals|Pharmaceuticals segment)(\([a-z]\))?"),
           ("Consumer Healthcare", r"Consumer Healthcare GBU(/segment)?(\([a-z]\))?"), ("Vaccines", r"(Sanofi Pasteur \(Vaccines\) GBU|Vaccines GBU/segment)"))}
    top = next(i for i, l in enumerate(ls) if re.match(r"United States \|", l) and len(cells(l)) == 4 and cells(l)[0] > 9000)
    reg = {"us": row(p, "United States", 0, top, top + 1)[0], "eu": row(p, r"Europe(\([a-z\d]\))?", 0, top, top + 11)[0],
           "rest": row(p, r"Rest of the [Ww]orld(\([a-z\d]\))?", 0, top, top + 11)[0]}
    if fy < 2020:
        reg["em"] = row(p, r"Emerging Markets(\([a-z\d]\))?", 0, top, top + 11)[0]
    else:
        quote(p, EU_NOTE)
    assert abs(sum(g[0] for g in grp.values()) - cur["sales"]) < 1.5 and abs(sum(r[0] for r in reg.values()) - cur["sales"]) < 2.5, (fy, grp, reg)
    for r in (*reg.values(), *grp.values()):    # [year, prior year, reported change, change at constant exchange rates]
        assert len(r) == 4 and abs(pct(r[0], r[1]) - r[2]) < 0.15, (fy, r)
    ys = list(range(fy - 9, fy + 1))            # the ten fiscal years to the latest one
    seen = lambda y: any(f <= fy and y in ST[f] for f in FYS)
    where = {y: (SID[last(y, fy)] if seen(y) else v16["eps_sources"][str(y)]) for y in ys}
    get = lambda k: {str(y): (KEYS[k](ST[last(y, fy)][y], y) if seen(y) else v16[k][str(y)]) for y in ys}
    gain = ST[last(2017, fy) if seen(2017) else fy][2017]
    recast = (f"; 2011-2013 are restated for the revised IAS 19 and IFRIC 21; to 2016 EPS is the total, with Animal Health; from 2017 it is the diluted EPS "
              f"'excluding the exchanged/held-for-exchange Animal Health business' that the income statement prints, as that line then holds only the "
              f"exchange's gain and its adjustments (2017: €{gain['ah']:,.0f}M, €{gain['eps_total']:.2f} a share with it)"
              + ("; sales exclude Animal Health from 2013" + ("; 2016 and 2017 are restated for IFRS 15" if fy > 2017 else "")))
    ecom = (f"nowhere contains the word e-commerce, and its words on online sales are the approval of online sales of non-prescription drugs in Japan and a "
            "common EU logo for online pharmacies" if fy == 2017 else
            f"names e-commerce as a further channel for its consumer products ('{quote(p, ECOM)}'), "
            + ("and as a capability to provide, " if fy == 2020 else "") + "not as a threat to them")
    if fy == 2020:
        quote(p, "providing better e-commerce capabilities")
    if fy == 2019:
        quote(p, "insulin titration apps and cloud software")
    v = {
        "published": PUB[fy], "sources": sorted(set(where.values()) | {sid}, key=lambda s: int(s[2:])), "company": "Sanofi",
        "exchange": "Euronext Paris", "listed_symbol": "SAN", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "pharmaceuticals, consumer healthcare and vaccines", "eu_label": "Europe",
        "eps_normalized": get("eps_normalized"), "eps_sources": {str(y): where[y] for y in ys}, "eps_basic": get("eps_basic"),
        "revenue_eur_b": get("revenue_eur_b"), "revenue_label": "net sales", "diluted_shares_m": get("diluted_shares_m"),
        "shares_sources": {str(y): where[y] for y in ys}, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before tax and equity-accounted investments €{cur['pretax']:,.0f}M / net sales €{cur['sales']:,.0f}M (FY{fy} 20-F)"
                                      + (f", the €{cur['regeneron']:,.0f}M Regeneron gain included" if cur["regeneron"] else ""),
        "prev_fy_gross_margin": round(cur["gp"] / cur["sales"] * 100, 2), "prev_fy_sales_growth": pct(cur["sales"], prev["sales"]),
        "prev_fy_us_pct": reg["us"][3], "prev_fy_eu_pct": reg["eu"][3],
        "tax_rate": round(-cur["tax"] / cur["pretax"], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense €{-cur['tax']:,.0f}M / €{cur['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo + capex) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities excluding Animal Health €{cfo:,.0f}M less acquisitions of property, plant and equipment and intangibles €{-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "dividend_annual": dv,
        "dividend_note": f"the FY{fy} dividend put to the annual general meeting (FY{fy} 20-F, Item 5)",
        "cash_return_text": f"€{-buy:,.0f}M of treasury shares acquired in {fy}",
        "groups": [[n_, g[0] / 1000, g[3]] for n_, g in grp.items()],
        "groups_basis": f"FY{fy % 100:02d} net sales by segment, growth at constant exchange rates (FY{fy} 20-F)",
        "why": (f"'{OPEN}' (FY{fy} 20-F, Item 4); its words on generics: '{GENERIC[fy][0].rstrip('.')}' and '{GENERIC[fy][1]}'; "
                f"the FY{fy} 20-F nowhere calls the business cyclical"),
        "pe_window_start": "2004-01-01",
        "normalization": ("IFRS diluted EPS attributable to equity holders as the 20-F's income statement prints it, each year from the latest "
                          "20-F that reports it; the company's own 'business' EPS also removes the recurring amortization of acquired intangible "
                          "assets, so it does not exclude only one-offs and is shown only; one-off tests, listed items against net income: "
                          f"{'; '.join(one_off(y, fy) for y in ys)}: no year fails, all kept{recast}"),
        "theme_reads": {
            "CLOUD": ("read as out of scope: its registered scope names no pharmaceutical business, and the "
                      f"FY{fy} 20-F names the cloud as part of its own information systems ('{CLOUDS}')"
                      + (" and in a partner's software for insulin users" if fy == 2019 else "")),
            "ECOMMERCE": (f"read as out of scope: the company makes medicines and sells them mainly to wholesalers, pharmacies and hospitals; the "
                          f"FY{fy} 20-F {ecom}"),
            "STREAMING": f"read as out of scope: the FY{fy} 20-F names television as a channel for marketing medicines to patients only",
            "EV": f"read as out of scope: the company makes no vehicles, parts or fuel, and the FY{fy} 20-F nowhere names electric vehicles or batteries",
            "CRYPTO": f"read as out of scope: the company runs no payments, banking or exchange business, and the FY{fy} 20-F nowhere names crypto or blockchain",
            "ENERGY_TRANSITION": (f"read as out of scope: the company holds no oil, gas or coal reserves, and the FY{fy} 20-F names greenhouse gases as an "
                                  f"environmental challenge of its own operations only ('{GHG}')")}}
    quote(p, "we sell prescription drugs primarily to wholesale drug distributors, independent and chain retail drug outlets, hospitals")
    F["history_vintages"].append(v)

# ══════════════════════════════════════════════════════════════════
# 3. The prints
# ══════════════════════════════════════════════════════════════════
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {"Q1": "Q2 {y} print (end of July)", "Q2": "Q3 {y} print (end of October)", "Q3": "Q4 {y} print (early February)",
        "Q4": "Q1 {n} print (end of April)"}
PRETAX = r"Income before tax and associates and joint ventures"


def ifrs(q):
    """the consolidated (IFRS) figures of the release: (quarter, year-ago quarter, full year or None)"""
    p = P[q]
    pt, i = row(p, PRETAX, 0)
    assert len([l for l in text(p).split("\n") if re.match(PRETAX + r" \|", l)]) == 1, (q, "consolidated statements")
    ncol = 2 if q.startswith("Q1") else 4
    got = {"pretax": pt, "gp": above(p, "Gross profit", i, 22), "sales": above(p, "Net sales", i, 25),
           "tax": row(p, r"Income tax expense(\(\d\))?", 0, i, i + 3)[0], "eps": row(p, r"IFRS [eE]arnings per share \(in euros\)", 0, i, i + 12)[0],
           "shares": row(p, r"Average number of shares outstanding \(million\)", 0, i, i + 12)[0],
           "ni": row(p, r"Net income attributable to equity holders of Sanofi", 0, i, i + 12)[0],
           "restructuring": above(p, "Restructuring costs and similar items", i, 12), "impairment": above(p, r"Impairment of intangible assets ?(\(\d\))?", i, 14),
           "gains": above(p, r"Other gains and losses,? and litigation ?(\(\d\))?", i, 12), "contingent": above(p, r"Fair value remeasurement of contingent consideration( liabilities)?", i, 14)}
    lines = text(p).split("\n")
    has = lambda rx: any(re.fullmatch(rx, l.split("|")[0].strip()) and cells(l) for l in lines[i:i + 12])
    ah = r"Net income(/\(loss\) of| from) the (exchanged/)?held[- ]for[- ]exchange Animal Health business ?(\(\d\))?"
    ex = r"Earnings per share( \(in euros\))? excluding the (exchanged/)?held[- ]for[- ]exchange Animal Health business( \(in euros\))?"
    got["ah"] = row(p, ah, 0, i, i + 12)[0] if has(ah) else [0.0] * ncol
    got["eps_x"] = row(p, ex, 0, i, i + 12)[0] if has(ex) else got["eps"]
    rg = r"Gain on Regeneron investment as result of transaction completed on May 29th, 2020 ?(\(\d\))?"
    got["regeneron"] = above(p, rg, i, 8) if any(re.fullmatch(rg, l.split("|")[0].strip()) for l in lines[i - 8:i]) else [0.0] * ncol
    assert all(len(v) == ncol for v in got.values()), (q, got)
    col = lambda k: {f: v[k] for f, v in got.items()}
    for k in range(ncol):
        c = col(k)
        assert abs(c["ni"] / c["shares"] - c["eps"]) < 0.0061 and (not has(ex) or abs((c["ni"] - c["ah"]) / c["shares"] - c["eps_x"]) < 0.0091), (q, k, c)
    return col(0), col(1), (col(2) if q.startswith("Q4") else None)


has_ex = lambda q: bool(re.search(r"Earnings per share( \(in euros\))? excluding the (exchanged/)?held", text(P[q])))


def regions(q, total, k=0):
    """the regions of the release's own total: {region: [EUR M, % CER]}, for column pair k (1: the year)"""
    p = P[q]
    ls = text(p).split("\n")
    per = 3 if q == "Q4 2017" else 2             # 2017 adds the change at constant structure, not used
    ti = [i for i, l in enumerate(ls) if re.match(r"Total Sanofi sales \|", l) and cells(l) and total in cells(l)[::per]]
    assert len(ti) == 1, (q, ti)
    ti = ti[0]
    top = max(i for i, l in enumerate(ls[:ti]) if re.fullmatch(r"Company sales by geographic region", l.strip()))
    quote(p, ls[ti]); quote(p, ls[top + 1])
    rx = {"us": "United States", "eu": r"Europe(\([a-e]\))?", "rest": r"Rest of the [wW]orld(\([a-e]\))?"}
    if int(q[3:]) < 2020:
        rx["em"] = r"Emerging Markets\([a-e]\)"
    assert any(l.startswith("Emerging Markets") for l in ls[top:ti]) == ("em" in rx), q
    pick = lambda c: c[per * k:per * k + 2]
    out = {n: pick(row(p, r, 0, top, ti)[0]) for n, r in rx.items()}
    out["total"] = pick(cells(ls[ti]))
    parts = [v[0] for n, v in out.items() if n != "total"]
    assert out["total"][0] == total and abs(sum(parts) - total) <= 1.5, (q, k, out)
    return out


OLDP = {x["quarter"]: x for x in BASE["prints"]}
WHY = {**{f"Q{i} 2018": "IFRS 15" for i in (1, 2, 3, 4)}}
QS = [k for k in SID if isinstance(k, str)]
for q in QS:
    p, sid, qn, y = P[q], SID[q], int(q[1]), int(q[3:])
    cur, old, full = ifrs(q)
    g = regions(q, cur["sales"])
    us, eu, tot = g["us"], g["eu"], g["total"]
    o = {**OLDP, **{x["quarter"]: x for x in F["prints"]}}[f"Q{qn} {y - 1}"]["raw"]
    same = (old["sales"], old["gp"], old["pretax"]) == (o["rev_m"], o["gp_m"], o["pretax_m"])
    assert same == (q not in WHY), (q, old, o, "a restated year-ago quarter needs its reason")
    others = ([("Emerging Markets", g["em"])] if "em" in g else []) + [("rest of the world", g["rest"])]
    rep = pct(cur["sales"], old["sales"])
    gm, gm0 = cur["gp"] / cur["sales"] * 100, old["gp"] / old["sales"] * 100
    pt, pt0 = cur["pretax"] / cur["sales"] * 100, old["pretax"] / old["sales"] * 100
    day = PUB[q]
    note = f"; the year-ago quarter as this release restates it ({WHY[q]})" if q in WHY else ""
    gain = ""
    for c, w in ((cur, "IFRS EPS"), (old, "the year-ago IFRS EPS")):
        if abs(c["ah"]) >= 50:
            gain += f"; {w} €{c['eps']:.2f} includes €{c['ah']:,.0f}M from the exchanged Animal Health business".replace("€-", "-€")
        if c["regeneron"]:
            gain += f"; {w} and pre-tax margin include the €{c['regeneron']:,.0f}M gain on the Regeneron shares"
    pr = {"quarter": q, "fy": y, "q": qn, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}",
          "release_time": F["sources"][sid]["filed"],
          "raw": {"rev_m": cur["sales"], "rev_prior_m": old["sales"], "gp_m": cur["gp"], "gp_prior_m": old["gp"], "pretax_m": cur["pretax"],
                  "pretax_prior_m": old["pretax"], "shares_m": cur["shares"], "us_m": us[0], "eu_m": eu[0],
                  "other_m": sum(v[0] for _, v in others), "us_stated_pct": us[1], "eu_stated_pct": eu[1], "total_stated_pct": tot[1],
                  "fx_points": None},
          "sales_b": round(cur["sales"] / 1000, 3), "sales_pct": rep, "us_pct": us[1], "eu_pct": eu[1], "eu_label": "Europe",
          "geo_note": (f"U.S. €{us[0]:,.0f}M {us[1]:+.1f}%, Europe €{eu[0]:,.0f}M {eu[1]:+.1f}%, "
                       + ", ".join(f"{n} €{v[0]:,.0f}M {v[1]:+.1f}%" for n, v in others) + ", at constant exchange rates, as stated"
                       + ("; Europe is Western and Eastern Europe without Russia, Ukraine, Georgia, Belarus, Armenia and Turkey" if "em" in g
                          else "; the releases of this year split sales into three regions, without an Emerging Markets line")),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pt, 2),
          "pretax_margin_bp": round((pt - pt0) * 100, 1), "eps_q": cur["eps"], "eps_q_prior": old["eps"], "shares_m": cur["shares"],
          "lc_pct": tot[1], "lc_note": f"net sales {tot[1]:+.1f}% at constant exchange rates, as stated ({rep:+.1f}% reported{note}{gain})",
          "next_print": NEXT[q[:2]].format(y=y, n=y + 1), "prior_source": sid}
    if "em" in g:
        quote(p, "Western Europe + Eastern Europe except Eurasia")
        quote(p, "Russia, Ukraine, Georgia, Belarus, Armenia and Turkey")
    if full:                                     # the full year extends the history until the 20-F (basic EPS and average shares outstanding)
        st = ST[y][y]
        assert (full["sales"], full["gp"], full["pretax"], full["tax"], full["eps"], full["eps_x"], full["shares"]) == (
            st["sales"], st["gp"], st["pretax"], st["tax"], st["basic_total"], st["basic"], st["basic_shares"]), (q, full, st)
        a = regions(q, full["sales"], 1)
        prior = ST[y][y - 1]["sales"]
        ni = full["ni"] - full["ah"]
        assert has_ex(q) or not full["ah"], (q, "the release prints no EPS without the Animal Health line")
        # the workdown is in the reconciliation only (its last table is the year's; in 2020 one table holds quarter and year)
        wd = [c for c in (cells(l) for l in text(p).split("\n") if l.startswith("Expenses arising from the impact of acquisitions on inventories |")) if c]
        wd = wd[-2][2 if y == 2020 else 0]           # the last two rows: the year's item and its tax effect
        assert wd == st["workdown"], (q, wd, st["workdown"])
        r_ = {**full, "workdown": wd}
        if y in (2019, 2020):                    # the near cases, on the release's own reconciliation
            tx = row(p, r"Gain on sale of Regeneron shares on May 29, 2020", 0)[0][2] if y == 2020 else 0.0
            test = "; one-off test on this release: " + verdict(after_tax(p, 2 if y == 2020 else 0, full["regeneron"] - tx, r_), ni)
        else:
            tot_ = -full["restructuring"] - full["impairment"] - full["gains"] - full["contingent"] + wd
            assert 0 < tot_ < ni, (q, tot_, ni)
            test = f"; one-off test on this release: €{tot_:,.0f}M of listed items before tax against €{ni:,.0f}M of net income without the Animal Health line: kept"
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": full["eps_x"], "revenue_eur_b": full["sales"] / 1000,
            "diluted_shares_m": full["shares"], "pretax_margin": round(full["pretax"] / full["sales"] * 100, 2),
            "gross_margin": round(full["gp"] / full["sales"] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} income before tax and associates €{full['pretax']:,.0f}M / net sales €{full['sales']:,.0f}M ({q} release)"
                                  + (f", the €{full['regeneron']:,.0f}M Regeneron gain included" if full["regeneron"] else ""),
            "sales_growth": pct(full["sales"], prior), "us_pct": a["us"][1], "eu_pct": a["eu"][1], "eu_label": "Europe",
            "tax_rate": round(-full["tax"] / full["pretax"], 4),
            "tax_note": f"FY{y % 100:02d} income tax expense €{-full['tax']:,.0f}M / €{full['pretax']:,.0f}M",
            "normalization_note": (f"FY{y % 100:02d} from the {q} release: consolidated basic EPS €{full['eps_x']:.2f}"
                                   + (f" excluding the Animal Health business, as the release prints it (€{full['eps']:.2f} with it, €{full['ah']:,.0f}M)".replace("€-", "-€")
                                      if full["ah"] else "")
                                   + f" on {full['shares']:,.1f}M average shares outstanding (the release prints no diluted figure)" + test)}
    F["prints"].append(pr)
NEWP = {x["quarter"]: x for x in F["prints"]}
for y, s, kk in ((2017, 2017, ""), (2017, 2018, "prior_"), (2018, 2018, ""), (2019, 2019, ""), (2020, 2020, "")):    # the quarters add up to the year
    for k, f in (("rev", "sales"), ("gp", "gp"), ("pretax", "pretax")):                              # (2017 again as 2018's releases restate it)
        tot_ = sum(NEWP[f"Q{i} {y + bool(kk)}"]["raw"][f"{k}_{kk}m"] for i in range(1, 5))
        assert abs(tot_ - ST[s][y][f]) <= 3, (y, k, tot_, ST[s][y][f])

# ══════════════════════════════════════════════════════════════════
# 4. Guides (business EPS at constant exchange rates: shown, no field), dividends
# ══════════════════════════════════════════════════════════════════
CER = " (constant exchange rates)"
N = r"(\(\d\))?"
G = [("Q4 2017", 2018, rf"expects 2018 business EPS{N} to grow between 2% and 5%{N} at CER", "+2% to +5%"),
     ("Q1 2018", 2018, rf"continues to expect 2018 Business EPS to grow between 2% and 5% at CER{N}", "+2% to +5%"),
     ("Q2 2018", 2018, rf"Business EPS{N} in 2018 now expected to grow 3% to 5% at CER{N}", "+3% to +5%"),
     ("Q3 2018", 2018, rf"Business EPS{N} in 2018 now expected to grow 4% to 5% at CER{N}", "+4% to +5%"),
     ("Q4 2018", 2019, rf"expects 2019 business EPS{N} to grow between 3% and 5%{N} at CER", "+3% to +5%"),
     ("Q1 2019", 2019, rf"continues to expect 2019 business EPS{N} to grow between 3% and 5% at CER{N}", "+3% to +5%"),
     ("Q2 2019", 2019, rf"Business EPS{N} in 2019 is now expected to grow approximately 5% at CER{N}", "about +5%"),
     ("Q3 2019", 2019, rf"expects 2019 business EPS{N} to grow approximately 5% at CER{N}", "about +5%"),
     ("Q4 2019", 2020, rf"expects 2020 business EPS{N} to grow around 5%{N} at CER", "about +5%"),
     ("Q1 2020", 2020, rf"continues to expect 2020 business EPS{N} to grow around 5%{N} at CER", "about +5%"),
     ("Q2 2020", 2020, rf"now expects 2020 business EPS{N} to grow between 6% and 7%{N} at CER", "+6% to +7%"),
     ("Q3 2020", 2020, rf"now expects 2020 business EPS{N} to grow between 7% and 8%{N} at CER", "+7% to +8%"),
     ("Q4 2020", 2021, rf"expects 2021 business EPS{N} to grow high single digit{N} at CER", "high single digit"),
     ("Q1 2021", 2021, rf"expects 2021 business EPS{N} to grow high single digit{N} at CER", "high single digit"),
     ("Q2 2021", 2021, rf"now expects 2021 business EPS{N} to grow around 12% at CER{N}", "about +12%"),
     ("Q3 2021", 2021, rf"now expects 2021 business EPS{N} to grow around 14% at CER{N}", "about +14%")]
assert [g[0] for g in G] == QS
for q, fy, rx, short in G:
    F["guides"].append({"fy": fy, "published": PUB[q], "source": SID[q], "doc": f"{q} release", "adj_growth": short + CER,
                        "adj_quote": sentence(P[q], rx).group(0), "measure": "business EPS",
                        "excludes": "amortization and impairment of intangible assets and restructuring costs"})
for q, fy, amt in (("Q4 2017", 2017, 3.03), ("Q4 2018", 2018, 3.07), ("Q4 2019", 2019, 3.15), ("Q4 2020", 2020, 3.20)):
    s = sentence(P[q], rf"proposes (annual )?dividend of €{amt:.2f}".replace(".", r"\.")).group(0)
    F["dividends"].append({"published": PUB[q], "source": SID[q], "annual": amt, "note": f"the FY{fy} dividend the Board proposes ({q} release: '{s}')"})
    assert amt == next(v for v in F["history_vintages"] if v["fy_label"] == f"FY{fy % 100:02d}")["dividend_annual"], (q, "the 20-F's dividend")

# ── the closes as traded (retro_tool.split_factor) against the 20-Fs' price tables (Bloomberg; the FY2020 20-F prints none) ──
Q0, HL = _c["indicators"]["quote"][0], {}
for i, t in enumerate(_c["timestamp"]):
    if Q0["close"][i] is not None:
        yr, x_ = int(DAY(t)[:4]), retro_tool.split_factor(_c, DAY(t))
        h, l = HL.get(yr, (0, 1e9))
        HL[yr] = (max(h, Q0["high"][i] * x_), min(l, Q0["low"][i] * x_))
table = {}
for fy in FYS[:3]:
    ls = text(P[fy]).split("\n")
    lo = next(i for i, l in enumerate(ls) if l.startswith("Calendar period |"))
    i = next(i for i in range(lo, len(ls)) if ls[i].strip() == str(fy))
    table[fy] = row(P[fy], r"Full Year", 0, i, i + 7)[0][:2]
assert "Calendar period |" not in text(P[2020])
gap = {y: [round(HL[y][j] - table[y][j], 3) for j in (0, 1)] for y in table}
assert all(abs(g) < 0.011 for v in gap.values() for g in v), ("the prices are not as traded", gap)
F["price_basis_2018_2021"] = {"sources": [SID[fy] for fy in FYS[:3]], "yearly_high_low": {str(y): v for y, v in table.items()},
                              "note": BASE["price_basis"]["note"]}
docs = {k: F.pop(k) for k in ("_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017")}
F = {**docs, "_doc_2018_2021": ("Sanofi (Euronext Paris: SAN) 2018-2021, appended by retro/generators/snw/gen_snw_2018.py from the 20-F and 6-K "
                                "filings of CIK 1121404 (retro/README.md, 'SNW 2018-2021'). Method r2. Do not edit by hand."), **F}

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
with open(os.path.join(D, "checklist_snw_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
