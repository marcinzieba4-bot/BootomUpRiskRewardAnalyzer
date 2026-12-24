#!/usr/bin/env python3
"""
Extend retro/facts/SNW.json (Sanofi; Euronext Paris: SAN; SEC CIK 1121404) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from the company's own 20-Fs and results releases (6-K).

    python3 -I retro/generators/snw/gen_snw.py DIR                 # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/snw/gen_snw_2010.py DIR            # appends 2010-2013
    python3 -I retro/generators/snw/gen_snw_2014.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_snw_2014.json

DIR is an edgar.py download directory (session scratchpad, never committed). For this script alone:
    python3 retro/tools/edgar.py index 1121404 DIR
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2014-01-01 --to 2018-01-02 --forms 6-K 6-K/A 20-F 20-F/A
Every earlier source, vintage, print, guide, dividend and record is asserted unchanged: this script only appends. Every figure is read
from its own labelled row, every rate is computed, every quotation is asserted in its own filing. A print's date is the release's own
dateline, a 20-F counts from EDGAR's acceptance in Paris time (after the 17:30 close, the next trading day). A year-ago quarter is the
one the same release prints, so a comparative restated later (IFRIC 21 in 2014, Animal Health and VaxServe in 2015-2016) enters only with
the release that restates it. While Animal Health is held for exchange (Q4 2015 to Q3 2016) the releases comment on 'aggregate' sales with
it; the regions here are those of the release's own total without it, the net sales of its income statement (the Merial reading of 2010).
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
FIRST, CUT, BASE_SOURCES = "2014-01-01", "2017-12-31", 41
D, CHECK = sys.argv[1], "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SAN.PA")
DAY = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
DAYS = sorted({DAY(t) for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

# ── the base: the 2008-2013 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
BASE = json.loads(SHEET)
for k in ("_doc_2014_2017", "price_basis_2014_2017"):
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
BASE["sixk_accepted"] = {k: v for k, v in BASE["sixk_accepted"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert (len(BASE["sources"]), len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["guides"]), len(BASE["dividends"])) == (
    41, 26, 7, 25, 6)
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
# 1. The documents, in order of publication: SW42 on
# ══════════════════════════════════════════════════════════════════
DOCS = [("Q4 2013", "0001104659-14-007021", "EX-99.1", "February 6, 2014"), (2013, "0001047469-14-001951", "20-F", None),
        ("Q1 2014", "0001104659-14-031781", "EX-99.1", "April 29, 2014"), ("Q2 2014", "0001104659-14-055323", "EX-99.1", "July 31, 2014"),
        ("Q3 2014", "0001104659-14-074327", "EX-99.1", "October 28, 2014"), ("Q4 2014", "0001104659-15-006892", "EX-99.1", "February 5, 2015"),
        (2014, "0001047469-15-001974", "20-F", None), ("Q1 2015", "0001104659-15-032081", "EX-99.1", "April 30, 2015"),
        ("Q2 2015", "0001104659-15-054731", "EX-99.1", "July 30, 2015"), ("Q3 2015", "0001104659-15-073971", "EX-99.1", "October 29, 2015"),
        ("Q4 2015", "0001193125-16-454913", "EX-99.1", "February 9, 2016"), (2015, "0001193125-16-493072", "20-F", None),
        ("Q1 2016", "0001193125-16-568682", "EX-99.1", "April 29, 2016"), ("Q2 2016", "0001193125-16-664025", "EX-99.1", "July 29, 2016"),
        ("Q3 2016", "0001193125-16-751115", "EX-99.1", "October 28, 2016"), ("Q4 2016", "0001193125-17-034246", "EX-99.3", "February 8, 2017"),
        (2016, "0001193125-17-069257", "20-F", None), ("Q1 2017", "0001193125-17-150279", "EX-99.1", "April 28, 2017"),
        ("Q2 2017", "0001193125-17-242074", "EX-99.1", "July 31, 2017"), ("Q3 2017", "0001193125-17-330595", "EX-99.1", "November 2, 2017")]
# the four releases made on a Friday (Q1 2015's 6-K, on its week's last trading day, dates itself), whose models are dated that day: a public copy or report stamped before that day's close (the 6-Ks
# were accepted after it, or on the Monday), found by web search on 2026-12-22 and opened but for the third
HOUR = {"Q1 2016": "a newswire copy of the release is stamped 09:11 GMT, 11:11 in Paris",
        "Q2 2016": "a newswire copy of the release is stamped 08:00 ET, 14:00 in Paris",
        "Q3 2016": "a news report on the results and the shares' morning trading in Paris is stamped 11:27 that day",
        "Q1 2017": "a news report on the results is stamped 1:45 am EDT, 07:45 in Paris"}
P, SID, PUB = {}, {}, {}
for i, (key, acc, ex, line) in enumerate(DOCS, BASE_SOURCES + 1):
    sid = SID[key] = f"SW{i}"
    if isinstance(key, int):
        P[key] = source(sid, acc, ex, f"Sanofi FY{key} 20-F",
                        "selected financial data, income statement, net sales by geographic region (IFRS), business description and risk factors")
    else:
        day = dt.datetime.strptime(line, "%B %d, %Y").date().isoformat()
        t = accepted(acc)
        assert day in DAYS and t.date().isoformat() >= day, (key, day)
        friday = max(d for d in DAYS if d < (dt.date.fromisoformat(day) + dt.timedelta(7 - dt.date.fromisoformat(day).weekday())).isoformat())
        in_time = t.date().isoformat() == day and t.strftime("%H:%M") < "17:30"      # its own 6-K was accepted before that day's close
        assert (day == friday) == (key in HOUR or key == "Q1 2015"), (key, "a release on its week's last trading day needs evidence of the hour")
        assert key != "Q1 2015" or in_time, key                                     # Thursday 2015-04-30: Euronext closed on May 1
        fl = (f"release dated {day}, public by that day's Paris close ({HOUR[key]}, before that day's close)" if key in HOUR
              else f"release dated {day}, public by that day's Paris close (its 6-K was accepted at {t.strftime('%H:%M')} Paris time that day)"
              if key == "Q1 2015" else f"release dated {day}, no hour given, so used from the next trading day")
        P[key] = source(sid, acc, ex, f"Sanofi {key} results release (6-K)",
                        "net sales by region, consolidated (IFRS) income statement, outlook", day, fl)
        quote(P[key], f"Paris, {line}")
        F["sixk_accepted"][sid] = dated(acc)[1]
    PUB[key] = F["sources"][sid]["published"]
assert list(PUB.values()) == sorted(PUB.values())

# ══════════════════════════════════════════════════════════════════
# 2. The history vintages (FY2013-FY2016 20-Fs)
# ══════════════════════════════════════════════════════════════════
FYS = (2013, 2014, 2015, 2016)


def statement(fy):
    """The IFRS consolidated income statement of the FY20-F, three years: {year: {field: value}} (EUR millions, shares millions). From
    FY2015 the lines above net income leave out Animal Health; net income and EPS include it (the EPS basis of every earlier year)."""
    p = P[fy]
    ls = text(p).split("\n")
    lo = max(i for i, l in enumerate(ls) if re.match(r"Net sales \| D\.3[45]", l) and ls[i - 2].startswith("CONSOLIDATED INCOME STATEMENTS"))
    years = [fy, fy - 1, fy - 2]
    assert re.findall(r"\| (20\d\d)", ls[lo - 1]) == [str(y) for y in years], (fy, ls[lo - 1])
    quote(p, ls[lo - 1])
    get = lambda rx: row(p, rx, 0, lo, lo + 38)[0]
    out = {"sales": get(r"Net sales"), "gp": get(r"Gross profit"), "pretax": get(r"Income before tax and associates and joint ventures"),
           "tax": get(r"Income tax expense"), "restructuring": get(r"Restructuring costs( and similar items)?"),
           "impairment": get(r"Impairment of intangible assets"), "gains": get(r"Other gains and losses, and litigation"),
           "ni": get(r"Net income attributable to equity holders of Sanofi"),
           "basic_shares": get(r"Average number of shares outstanding \(million\)"),
           "shares": get(r"Average number of shares outstanding after dilution \(million\)"),
           "basic": get(r"[-–] Basic earnings per share \(in euros\)"), "eps": get(r"[-–] Diluted earnings per share \(in euros\)"),
           "contingent": get(r"Fair value remeasurement of contingent consideration liabilities")}
    clo = max(i for i, l in enumerate(ls) if l.startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS") and "CONTINUED" not in l)
    out["workdown"] = row(p, r"Impact of the workdown of acquired inventories remeasured at fair value", 0, clo, clo + 60)[0]
    for k, v in out.items():
        assert len(v) == 3, (fy, k, v)
    res = {y: {k: out[k][i] for k in out} for i, y in enumerate(years)}
    for y, r in res.items():                    # the statement's own arithmetic
        assert abs(r["ni"] / r["shares"] - r["eps"]) < 0.0056 and abs(r["ni"] / r["basic_shares"] - r["basic"]) < 0.0056, (fy, y)
    # the two older years of the five-year selected data
    s = next(i for i, l in enumerate(ls) if l.startswith("(€ million, except per share data)") and len(re.findall(r"20\d\d", l)) == 5)
    assert re.findall(r"20\d\d", ls[s]) == [str(fy - j) for j in range(5)], (fy, ls[s])
    quote(p, ls[s])
    ns = row(p, r"Net sales(\([a-h]\))?", 0, s, s + 5)[0]
    b = next(i for i in range(s, s + 30) if ls[i].startswith("Basic earnings per share"))
    dl = next(i for i in range(s, s + 30) if ls[i].startswith("Diluted earnings per share"))
    who = r"Net income attributable to equity holders of Sanofi"
    be, de = row(p, who, 0, b, dl)[0], row(p, who, 0, dl, dl + 5)[0]
    dil = sentence(p, r"potentially dilutive effect; i\.e\., [\d,.]+ million shares in 20\d\d, .{60,180}?million shares in " + str(fy - 4)).group(0)
    sh = {int(y): num(v) for v, y in re.findall(r"([\d,]+\.\d) million shares in (20\d\d)", dil)}
    assert all(len(x) == 5 for x in (ns, be, de)) and sorted(sh) == list(range(fy - 4, fy + 1)), (fy, ns, be, de, sh)
    for j, y in enumerate(range(fy, fy - 5, -1)):
        x = {"sales": ns[j], "basic": be[j], "eps": de[j], "shares": sh[y]}
        if y in res:
            assert all(abs(x[k] - res[y][k]) < (0.11 if k == "shares" else 1e-9) for k in x), (fy, y, x, "selected data against the statement")
        else:
            res[y] = x
    return res


ST = {fy: statement(fy) for fy in FYS}
v12 = BASE["history_vintages"][-1]
assert v12["fy_label"] == "FY12"
KEYS = {"eps_normalized": lambda r: r["eps"], "eps_basic": lambda r: r["basic"], "revenue_eur_b": lambda r: r["sales"] / 1000,
        "diluted_shares_m": lambda r: r["shares"]}
last = lambda y, fy: max(f for f in FYS if f <= fy and y in ST[f])           # the latest 20-F that reports the year
# what the 20-Fs restate, in full: IAS 19R (2011, 2012), IFRIC 21 (2013), Animal Health out of sales (2013-2014), VaxServe (2012-2015)
assert [v12["eps_normalized"][str(y)] for y in (2009, 2010, 2011, 2012)] == [4.03, 4.18, 4.29, 3.74]
assert [ST[2013][y]["eps"] for y in (2009, 2010, 2011, 2012, 2013)] == [4.03, 4.18, 4.26, 3.68, 2.78]
assert [ST[2014][y]["eps"] for y in (2010, 2011, 2012, 2013, 2014)] == [4.18, 4.26, 3.68, 2.77, 3.30]
assert [ST[2015][y]["eps"] for y in (2011, 2012, 2013, 2014, 2015)] == [4.26, 3.68, 2.77, 3.30, 3.25]
assert [ST[2016][y]["eps"] for y in (2012, 2013, 2014, 2015, 2016)] == [3.68, 2.77, 3.30, 3.25, 3.63]
assert [ST[f][2013]["sales"] for f in FYS] == [32951, 32951, 30966, 30693] and [ST[f][2012]["sales"] for f in FYS] == [34947, 34947, 34947, 34743]
assert all(abs(ST[f][y]["sales"] - v12["revenue_eur_b"][str(y)] * 1000) < 1e-6 for f in (2013, 2014) for y in (2010, 2011, 2012) if y in ST[f])
quote(P[2013], "Includes the impacts of applying the revised IAS 19")
quote(P[2014], "Includes the impacts of applying IFRIC 21")
AH = quote(P[2015], "For 2012 and 2011, it is not practicable to provide information excluding the Animal Health business without unreasonable effort or expense.")
quote(P[2016], "Due to a change in accounting presentation, VaxServe sales of non-Sanofi products are included in Other revenues from 2016 onwards")

OLD_TESTS = v12["normalization"].split("listed items against net income: ")[1].split(": no year fails")[0]
OLD_TESTS = dict(zip(range(2004, 2013), re.split(r"; (?=20\d\d: )", OLD_TESTS)))
assert all(OLD_TESTS[y].startswith(f"{y}: ") for y in range(2004, 2013))


def one_off(y, fy):
    """the frozen one-off test of a year on the latest 20-F whose income statement reports it"""
    fs = [f for f in FYS if f <= fy and y in ST[f] and "restructuring" in ST[f][y]]
    if not fs:
        return OLD_TESTS[y]
    r = ST[max(fs)][y]
    tot = -r["restructuring"] - r["impairment"] - r["gains"] - r["contingent"] + r["workdown"]
    assert 0 < tot < r["ni"], (y, tot, r["ni"], "fails the one-off test")
    g, c, i = 0.0 - r["gains"], 0.0 - r["contingent"], 0.0 - r["impairment"]
    return (f"{y}: restructuring €{-r['restructuring']:,.0f}M, impairment {'' if i >= 0 else 'reversal '}€{abs(i):,.0f}M, other "
            f"{'losses' if g >= 0 else 'gains'} and litigation €{abs(g):,.0f}M, inventory workdown €{r['workdown']:,.0f}M"
            + (f", contingent consideration {'loss' if c > 0 else 'gain'} €{abs(c):,.0f}M" if c else "")
            + f" (each before tax): €{tot:,.0f}M against net income of €{r['ni']:,.0f}M")


GEN = "and engaged in the research, development, manufacture and marketing of "
OPEN = {2013: f"We are a global healthcare company focused on patient needs {GEN}healthcare products.",
        2014: f"Sanofi is a leading global healthcare company, focused on patient needs {GEN}healthcare products.",
        **{fy: f"Sanofi is a leading global healthcare company, focused on patient needs {GEN}therapeutic solutions." for fy in (2015, 2016)}}
GENERIC = "We also face competition from generic drugs that enter the market when our patent protection or regulatory exclusivity expires"
PATENT = {2013: "We are faced with intense competition from generic products and brand-name drugs including from retails chains and distributors.",
          **{fy: "We are faced with intense competition from generic products, biosimilars and brand-name drugs including from retail chains and "
                 "distributors." for fy in (2014, 2015, 2016)}}
LINE = {2013: "pharmaceuticals, human vaccines and animal health", 2014: "pharmaceuticals, human vaccines and animal health",
        2015: "pharmaceuticals and human vaccines", 2016: "pharmaceuticals and human vaccines"}
EU = lambda key: "Europe" if key in ("Q1 2016", "Q2 2016", "Q3 2016", "Q4 2016", 2016) or str(key).endswith("2017") else "Western Europe"
quote(P[2016], "Sanofi now has two operating segments: Pharmaceuticals and Human Vaccines (Vaccines)")
JAPAN = {2013: "The J-MHLW will give the green light for online sales of such OTC drugs",
         **{fy: "The J-MHLW gives the green light for online sales of such OTC drugs" for fy in (2014, 2015, 2016)}}
LOGO = "a common EU logo for online pharmacies"
GHG = "reductions in energy consumption, greenhouse gas emissions control"
CLOUDS = "our information systems, including cloud-based computing"
TV = "products are also marketed directly to patients by way of television, radio, newspapers and magazines"

for fy in FYS:
    p, sid, st = P[fy], SID[fy], ST[fy]
    for s in (OPEN[fy], GENERIC, PATENT[fy], JAPAN[fy], TV):
        quote(p, s)
    n = lambda w: len(re.findall(rf"\b{w}", text(p), re.I))
    assert not any(n(w) for w in ("cyclical", "offshor", "off-shor", "e-commerce", "ecommerce", "electronic commerce", "amazon", "streaming",
                                  "cord-cutting", "fossil", "energy transition", "decarboni")), (fy, "read the wording first")
    assert (n("cloud"), n("online")) == {2013: (0, 1), 2014: (0, 2), 2015: (1, 3), 2016: (1, 4)}[fy], (fy, n("cloud"), n("online"))
    cur, prev = st[fy], st[fy - 1]
    ls = text(p).split("\n")
    lo = max(i for i, l in enumerate(ls) if l.startswith("CONSOLIDATED STATEMENTS OF CASH FLOWS") and "CONTINUED" not in l)
    ex = " excluding the held-for-exchange Animal Health business" if fy > 2014 else ""
    cfo = row(p, r"Net cash provided by/\(used in\) operating activities" + ex + r"(\([a-z\d]\))?", 0, lo, lo + 30)[0][0]
    capex = row(p, r"Acquisitions of property, plant and equipment and intangible assets", 0, lo, lo + 30)[0][0]
    cash = row(p, r"Cash and cash equivalents, end of period", 0, lo, lo + 60)[0][0]
    buy = row(p, r"Acquisitions? ?of treasury shares", 0, lo, lo + 60)[0][0]
    dl = next(l for l in ls if re.match(r"Cash dividend paid per share \(€\)", l))
    quote(p, dl)
    dv = float(re.match(r"\s*(\d\.\d\d)(?!\d)", dl.split("|")[1]).group(1))
    # sales by segment and by region: the tables whose Total row starts with the year's and the prior year's net sales
    pharm, vac = (r"Pharmaceuticals", r"Vaccines") if fy < 2016 else (r"Total Pharmaceuticals", r"Total Vaccines segment\(a\)")
    gi = next(i for i, l in enumerate(ls) if re.match(pharm + r" \|", l) and len(cells(l)) >= 4 and cells(l)[0] > 20000)
    grp = {"Pharmaceuticals": row(p, pharm, 0, gi, gi + 1)[0]}
    i_v = next(i for i in range(gi, len(ls)) if re.match(vac + r" \|", ls[i]) and len(cells(ls[i])) >= 4)
    grp["Vaccines"] = row(p, vac, 0, i_v, i_v + 1)[0]
    if fy < 2015:
        grp["Animal Health"] = row(p, "Animal Health", 0, gi, gi + 4)[0]
    top = next(i for i in range(gi, len(ls)) if re.match(r"United States \|", ls[i]) and len(cells(ls[i])) == 4 and any(
        re.match(EU(fy) + r"(\([a-z\d]\))? \|", l) for l in ls[i - 9:i + 9]))
    reg = {n_: row(p, rx, 0, top - 9, top + 10)[0] for n_, rx in (("us", "United States"), ("eu", EU(fy) + r"(\([a-z\d]\))?"),
           ("em", r"Emerging Markets(\([a-z\d]\))?"), ("rest", r"Rest of the [Ww]orld(\([a-z\d]\))?"))}
    assert abs(sum(g[0] for g in grp.values()) - cur["sales"]) < 1.5 and abs(sum(r[0] for r in reg.values()) - cur["sales"]) < 2.5, (fy, grp, reg)
    for r in (*reg.values(), *grp.values()):    # [year, prior year, reported change, change at constant exchange rates]
        assert len(r) == 4 and abs(pct(r[0], r[1]) - r[2]) < 0.15, (fy, r)
    ys = list(range(fy - 9, fy + 1))            # the ten fiscal years to the latest one
    seen = lambda y: any(f <= fy and y in ST[f] for f in FYS)
    where = {y: (SID[last(y, fy)] if seen(y) else v12["eps_sources"][str(y)]) for y in ys}
    get = lambda k: {str(y): (KEYS[k](ST[last(y, fy)][y]) if seen(y) else v12[k][str(y)]) for y in ys}
    recast = {2013: "; 2011 and 2012 are restated for the revised IAS 19 in the FY2013 20-F, earlier years as last published",
              2014: "; 2011 and 2012 are restated for the revised IAS 19 and 2013 for IFRIC 21, earlier years as last published",
              2015: "; 2011-2013 are restated for the revised IAS 19 and IFRIC 21; EPS includes Animal Health throughout; sales exclude it from "
                    "2013 (the 20-F restates no earlier year)",
              2016: "; 2011-2013 are restated for the revised IAS 19 and IFRIC 21; EPS includes Animal Health throughout; sales exclude it from "
                    "2013, and VaxServe's sales of other companies' products from 2012"}[fy]
    online = ("the approval of online sales of non-prescription drugs in Japan" + (" and a common EU logo for online pharmacies" if fy > 2013 else ""))
    if fy == 2014:
        quote(p, LOGO)
    v = {
        "published": PUB[fy], "sources": sorted(set(where.values()) | {sid}, key=lambda s: int(s[2:])), "company": "Sanofi",
        "exchange": "Euronext Paris", "listed_symbol": "SAN", "fy_label": f"FY{fy % 100:02d}", "business_line": LINE[fy], "eu_label": EU(fy),
        "eps_normalized": get("eps_normalized"), "eps_sources": {str(y): where[y] for y in ys}, "eps_basic": get("eps_basic"),
        "revenue_eur_b": get("revenue_eur_b"), "revenue_label": "net sales", "diluted_shares_m": get("diluted_shares_m"),
        "shares_sources": {str(y): where[y] for y in ys}, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before tax and associates €{cur['pretax']:,.0f}M / net sales €{cur['sales']:,.0f}M (FY{fy} 20-F)",
        "prev_fy_gross_margin": round(cur["gp"] / cur["sales"] * 100, 2), "prev_fy_sales_growth": pct(cur["sales"], prev["sales"]),
        "prev_fy_us_pct": reg["us"][3], "prev_fy_eu_pct": reg["eu"][3],
        "tax_rate": round(-cur["tax"] / cur["pretax"], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense €{-cur['tax']:,.0f}M / €{cur['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo + capex) / 1000, 2),
        "fcf_note": f"net cash provided by operating activities{' excluding Animal Health' if ex else ''} €{cfo:,.0f}M less acquisitions of property, plant and equipment and intangibles €{-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "dividend_annual": dv,
        "dividend_note": f"the FY{fy} dividend put to the annual general meeting (FY{fy} 20-F, selected financial data)",
        "cash_return_text": f"€{-buy:,.0f}M of treasury shares acquired in {fy}",
        "groups": [[n_, g[0] / 1000, g[3]] for n_, g in grp.items()],
        "groups_basis": f"FY{fy % 100:02d} net sales by segment, growth at constant exchange rates (FY{fy} 20-F)",
        "why": (f"'{OPEN[fy]}' (FY{fy} 20-F, Item 4); its words on generics: '{PATENT[fy].rstrip('.')}' and '{GENERIC}'; "
                f"the FY{fy} 20-F nowhere calls the business cyclical"),
        "pe_window_start": "2004-01-01",
        "normalization": ("IFRS diluted EPS attributable to equity holders as the 20-F's income statement prints it, each year from the latest "
                          "20-F that reports it; the company's own 'business' EPS also removes the recurring amortization of acquired intangible "
                          "assets, so it does not exclude only one-offs and is shown only; one-off tests, listed items against net income: "
                          f"{'; '.join(one_off(y, fy) for y in ys)}: no year fails, all kept{recast}"),
        "theme_reads": {
            "CLOUD": ("read as out of scope: its registered scope names no pharmaceutical business, and the "
                      + (f"FY{fy} 20-F nowhere contains the word cloud" if fy < 2015 else
                         f"FY{fy} 20-F names the cloud once, as part of its own information systems ('{quote(p, CLOUDS)}')")),
            "ECOMMERCE": (f"read as out of scope: the company makes medicines and sells them mainly to wholesalers, pharmacies and hospitals; the "
                          f"FY{fy} 20-F nowhere contains the word e-commerce, and its words on online sales are {online}")}}
    quote(p, "we sell prescription drugs primarily to wholesale drug distributors, independent and chain retail drug outlets, hospitals")
    if fy >= 2014:                               # the vintages in force once these are live (2015-08-04, 2015-12-12)
        v["theme_reads"]["STREAMING"] = (f"read as out of scope: the FY{fy} 20-F names television as a channel for marketing medicines "
                                         "to patients only")
        v["theme_reads"]["ENERGY_TRANSITION"] = (f"read as out of scope: the company holds no oil, gas or coal reserves, and the FY{fy} 20-F "
                                                 f"names greenhouse gases for its own environmental protection only ('{quote(p, GHG)}')")
        assert n("greenhouse") <= 2 and n("carbon") <= 7, (fy, "read the wording first")
    F["history_vintages"].append(v)

# ══════════════════════════════════════════════════════════════════
# 3. The prints
# ══════════════════════════════════════════════════════════════════
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {"Q1": "Q2 {y} print (end of July)", "Q2": "Q3 {y} print (end of October)", "Q3": "Q4 {y} print (early February)",
        "Q4": "Q1 {n} print (end of April)"}
PRETAX = r"Income before tax and associates and joint ventures"
AGG = ("Q4 2015", "Q1 2016", "Q2 2016", "Q3 2016")   # Animal Health held for exchange: the release's region table is on 'aggregate' sales


def ifrs(q):
    """the consolidated (IFRS) figures of the release: (quarter, year-ago quarter, full year or None), each {sales, gp, pretax, tax, eps, shares}"""
    p = P[q]
    pt, i = row(p, PRETAX, 0)
    assert len([l for l in text(p).split("\n") if re.match(PRETAX + r" \|", l)]) == 1, (q, "consolidated statements")
    ncol = 2 if q.startswith("Q1") else 4
    got = {"pretax": pt, "gp": above(p, "Gross profit", i, 18), "sales": above(p, "Net sales", i, 21),
           "tax": row(p, r"Income tax expense(\(\d\))?", 0, i, i + 3)[0], "eps": row(p, r"(IFRS e|E)arnings per share \(in euros\)", 0, i, i + 12)[0],
           "shares": row(p, r"Average number of shares outstanding \(million\)", 0, i, i + 12)[0],
           "ni": row(p, r"Net income attributable to equity holders of Sanofi", 0, i, i + 12)[0]}
    assert all(len(v) == ncol for v in got.values()), (q, got)
    col = lambda k: {f: v[k] for f, v in got.items()}
    for k in range(ncol):
        assert abs(col(k)["ni"] / col(k)["shares"] - col(k)["eps"]) < 0.0056, (q, k)
    return col(0), col(1), (col(2) if q.startswith("Q4") else None)


def regions(q, total, k=0):
    """the regions of the release's own total that equals its net sales: {region: [EUR M, % CER]}, for column pair k (1: the year)"""
    p = P[q]
    ls = text(p).split("\n")
    if q in AGG:                                 # Appendix 1's total without Animal Health: total, CER, (reported,) then region pairs
        rx = r"Total (Group( net Sales)?|Company)"
        i = next(i for i, l in enumerate(ls) if re.fullmatch(rx, l.split("|")[0].strip()) and cells(l) and cells(l)[0] == total)
        h = next(j for j in range(i, 0, -1) if re.match(r"(Q[1-4]|FY|Full[- ]year|Twelve months|12M)? ?201[56] ?(net sales )?\(€ million\)", ls[j]))
        quote(p, ls[h]); quote(p, ls[i])
        heads = [re.sub(r"[ ()\d]", "", c) for c in ls[h].split("|")[1:]]
        toks = [num(re.sub(r"(?<=\d) (?=\d{3}\b)", "", c.strip())) for c in ls[i].split("|")[1:]]
        if heads[1] == "%CER%":                  # one header cell over two columns: constant rates, then as reported
            heads.insert(2, "%reported")
        assert len(heads) == len(toks) and heads[2] == "%reported", (q, heads, toks)
        at = lambda n: toks[heads.index(n):heads.index(n) + 2]
        out = {"us": at("UnitedStates"), "eu": at(EU(q).replace(" ", "")), "em": at("EmergingMarkets"), "rest": at("RestoftheWorld"), "total": toks[:2]}
        agg = next(cells(l)[0] for l in ls[i:i + 8] if l.startswith("Total Aggregate"))
        assert agg > total, (q, "the aggregate total holds Animal Health")
    else:
        per = 3 if q.endswith("2017") else 2     # 2017 adds the change at constant structure, not used
        ti = [i for i, l in enumerate(ls) if re.match(r"(TOTAL|Total Sanofi sales) \|", l) and cells(l) and total in cells(l)[::per]]
        assert len(ti) == 1, (q, ti)
        ti = ti[0]
        top = max(i for i, l in enumerate(ls[:ti]) if re.fullmatch(r"(Net|Company) sales by geographic region", l.strip()))
        quote(p, ls[ti]); quote(p, ls[top + 1])
        rx = {"us": "United States", "eu": EU(q) + r"\([a-e]\)", "em": r"Emerging Markets\([a-e]\)", "rest": r"Rest of the [wW]orld\([a-e]\)"}
        pick = lambda c: c[per * k:per * k + 2]
        out = {n: pick(row(p, r, 0, top, ti)[0]) for n, r in rx.items()}
        out["total"] = pick(cells(ls[ti]))
    parts = [v[0] for n, v in out.items() if n != "total"]
    assert out["total"][0] == total and abs(sum(parts) - total) <= 1.5, (q, k, out)
    return out


OLDP = {x["quarter"]: x for x in BASE["prints"]}
WHY = {"Q4 2013": "IAS 19R", "Q1 2014": "IFRIC 21", "Q2 2014": "IFRIC 21", "Q3 2014": "IFRIC 21", "Q4 2014": "IFRIC 21",
       "Q4 2015": "Animal Health out of sales", **{f"Q{i} 2016": "Animal Health and VaxServe's sales of other companies' products out of sales"
                                                  for i in (1, 2, 3)}, "Q4 2016": "VaxServe's sales of other companies' products out of sales"}
QS = [k for k in SID if isinstance(k, str)]
for q in QS:
    p, sid, qn, y = P[q], SID[q], int(q[1]), int(q[3:])
    cur, old, full = ifrs(q)
    g = regions(q, cur["sales"])
    us, eu, tot = g["us"], g["eu"], g["total"]
    o = {**OLDP, **{x["quarter"]: x for x in F["prints"]}}[f"Q{qn} {y - 1}"]["raw"]
    same = (old["sales"], old["gp"], old["pretax"]) == (o["rev_m"], o["gp_m"], o["pretax_m"])
    assert same == (q not in WHY), (q, old, o, "a restated year-ago quarter needs its reason")
    others = [("Emerging Markets", g["em"]), ("rest of the world", g["rest"])]
    rep = pct(cur["sales"], old["sales"])
    gm, gm0 = cur["gp"] / cur["sales"] * 100, old["gp"] / old["sales"] * 100
    pt, pt0 = cur["pretax"] / cur["sales"] * 100, old["pretax"] / old["sales"] * 100
    day = PUB[q]
    note = f"; the year-ago quarter as this release restates it ({WHY[q]})" if q in WHY else ""
    gain = ""
    if q == "Q1 2017":
        ah = row(p, r"Net income from the held for exchange Animal Health business")[0]
        assert ah == [4427, 100]
        gain = f"; IFRS EPS €{cur['eps']:.2f} includes €{ah[0]:,.0f}M net income of the Animal Health business, its exchange gain included"
        quote(p, "Animal Health results in 2016 and gain on disposal in 2017 reported separately")
    pr = {"quarter": q, "fy": y, "q": qn, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}",
          "release_time": F["sources"][sid]["filed"],
          "raw": {"rev_m": cur["sales"], "rev_prior_m": old["sales"], "gp_m": cur["gp"], "gp_prior_m": old["gp"], "pretax_m": cur["pretax"],
                  "pretax_prior_m": old["pretax"], "shares_m": cur["shares"], "us_m": us[0], "eu_m": eu[0],
                  "other_m": sum(v[0] for _, v in others), "us_stated_pct": us[1], "eu_stated_pct": eu[1], "total_stated_pct": tot[1],
                  "fx_points": None},
          "sales_b": round(cur["sales"] / 1000, 3), "sales_pct": rep, "us_pct": us[1], "eu_pct": eu[1], "eu_label": EU(q),
          "geo_note": (f"U.S. €{us[0]:,.0f}M {us[1]:+.1f}%, {EU(q)} €{eu[0]:,.0f}M {eu[1]:+.1f}%, "
                       + ", ".join(f"{n} €{v[0]:,.0f}M {v[1]:+.1f}%" for n, v in others) + ", at constant exchange rates, as stated"
                       + ("; Europe is Western and Eastern Europe without Russia, Ukraine, Georgia, Belarus, Armenia and Turkey"
                          if EU(q) == "Europe" else "")
                       + ("; without Animal Health, held for exchange" if q in AGG else "")),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pt, 2),
          "pretax_margin_bp": round((pt - pt0) * 100, 1), "eps_q": cur["eps"], "eps_q_prior": old["eps"], "shares_m": cur["shares"],
          "lc_pct": tot[1], "lc_note": f"net sales {tot[1]:+.1f}% at constant exchange rates, as stated ({rep:+.1f}% reported{note}{gain})",
          "next_print": NEXT[q[:2]].format(y=y, n=y + 1), "prior_source": sid}
    if EU(q) == "Europe":
        quote(p, "Western Europe + Eastern Europe except Eurasia")
        quote(p, "Russia, Ukraine, Georgia, Belarus, Armenia and Turkey")
    if full:                                     # the full year extends the history until the 20-F (basic EPS and average shares outstanding)
        st = ST[y][y]
        assert (full["sales"], full["gp"], full["pretax"], full["tax"], full["eps"], full["shares"]) == (
            st["sales"], st["gp"], st["pretax"], st["tax"], st["basic"], st["basic_shares"]), (q, full, st)
        a = regions(q, full["sales"], 1)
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
                                   "average shares outstanding (the release prints no diluted figure)"
                                   + ("; EPS includes Animal Health, sales do not" if y in (2015, 2016) else ""))}
    F["prints"].append(pr)
NEWP = {x["quarter"]: x for x in F["prints"]}
for y, s, kk in ((2013, 2013, ""), (2014, 2014, ""), (2016, 2016, ""), (2015, 2016, "prior_")):   # the quarters add up to the year
    for k, f in (("rev", "sales"), ("gp", "gp"), ("pretax", "pretax")):                  # (2015: as 2016's releases restate its quarters)
        tot_ = sum(NEWP[f"Q{i} {y + bool(kk)}"]["raw"][f"{k}_{kk}m"] for i in range(1, 5))
        assert abs(tot_ - ST[s][y][f]) <= 3, (y, k, tot_, ST[s][y][f])

# ══════════════════════════════════════════════════════════════════
# 4. Guides (business EPS at constant exchange rates: shown, no field), dividends
# ══════════════════════════════════════════════════════════════════
CER = " (constant exchange rates)"
STG = r"2015 Business EPS\(1\) to be stable to slightly growing versus 2014(\(4\))? at constant average exchange rates"
G = [("Q4 2013", 2014, r"should lead to a 2014 business EPS\(1\) growth between 4% and 7% at CER", "+4% to +7%"),
     ("Q1 2014", 2014, r"is expected to lead to 2014 business EPS\(1\) growth between 4% and 7% at CER", "+4% to +7%"),
     ("Q2 2014", 2014, r"2014 business EPS is expected to be between 6% to 8% higher than 2013 at CER\(1\)", "+6% to +8%"),
     ("Q3 2014", 2014, r"2014 business EPS\(1\) is expected to be between 6% to 8% higher than 2013 at CER", "+6% to +8%"),
     ("Q4 2014", 2015, r"2015 Business EPS\(1\) is expected to be stable to slightly growing versus 2014 at constant average exchange rates", "stable to slightly growing"),
     ("Q1 2015", 2015, "continues to expect " + STG, "stable to slightly growing"), ("Q2 2015", 2015, "expects " + STG, "stable to slightly growing"),
     ("Q3 2015", 2015, "reaffirms that it expects " + STG, "stable to slightly growing"),
     ("Q4 2015", 2016, r"expects 2016 Business EPS\(1\) to be broadly stable\(5\) at CER", "broadly stable"),
     ("Q1 2016", 2016, r"continues to expect 2016 Business EPS\(1\) to be broadly stable\(5\) at CER", "broadly stable"),
     ("Q2 2016", 2016, r"continues to expect 2016 Business EPS\(2\) to be broadly stable\(4\) at CER", "broadly stable"),
     ("Q3 2016", 2016, r"now expects 2016 Business EPS\(2\) to grow between 3% and 5%\(4\) at CER", "+3% to +5%"),
     ("Q4 2016", 2017, r"expects 2017 Business EPS\(1\) to be stable to -3%\(5\) at constant exchange rates", "stable to -3%"),
     ("Q1 2017", 2017, r"continues to expect 2017 Business EPS\(2\) to be stable to -3%\(6\) at CER", "stable to -3%"),
     ("Q2 2017", 2017, r"now expects 2017 business EPS\(1\) to be broadly stable\(6\) at CER", "broadly stable"),
     ("Q3 2017", 2017, r"continues to expect 2017 business EPS\(1\) to be broadly stable\(6\) at CER", "broadly stable")]
assert [g[0] for g in G] == QS
for q, fy, rx, short in G:
    F["guides"].append({"fy": fy, "published": PUB[q], "source": SID[q], "doc": f"{q} release", "adj_growth": short + CER,
                        "adj_quote": sentence(P[q], rx).group(0), "measure": "business EPS",
                        "excludes": "amortization and impairment of intangible assets and restructuring costs"})
for q, fy, amt in (("Q4 2013", 2013, 2.80), ("Q4 2014", 2014, 2.85), ("Q4 2015", 2015, 2.93), ("Q4 2016", 2016, 2.96)):
    F["dividends"].append({"published": PUB[q], "source": SID[q], "annual": amt,
                           "note": f"the FY{fy} dividend the Board proposes ({q} release: '{sentence(P[q], rf'Board proposes dividend of €{amt:.2f}'.replace('.', chr(92) + '.')).group(0)}')"})
    assert amt == next(v for v in F["history_vintages"] if v["fy_label"] == f"FY{fy % 100:02d}")["dividend_annual"], (q, "the 20-F's dividend")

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
F["price_basis_2014_2017"] = {"sources": [SID[fy] for fy in FYS], "yearly_high_low": {str(y): v for y, v in table.items()},
                              "note": BASE["price_basis"]["note"]}
docs = {k: F.pop(k) for k in ("_doc_2008_2009", "_doc_2010_2013")}
F = {**docs, "_doc_2014_2017": ("Sanofi (Euronext Paris: SAN) 2014-2017, appended by retro/generators/snw/gen_snw_2014.py from the 20-F and 6-K "
                                "filings of CIK 1121404 (retro/README.md, 'SNW 2014-2017'). Method r2. Do not edit by hand."), **F}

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
with open(os.path.join(D, "checklist_snw_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
