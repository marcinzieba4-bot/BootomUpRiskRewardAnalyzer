#!/usr/bin/env python3
"""
Extend retro/facts/SNW.json (Sanofi; Euronext Paris: SAN; SEC CIK 1121404) with 2022-2026: the facts public from 2022-01-01 to
2026-12-18, from the company's own 20-Fs and results releases (6-K). The last range of the series.

    python3 -I retro/generators/snw/gen_snw.py DIR                 # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/snw/gen_snw_2010.py DIR            # appends 2010-2013; then gen_snw_2014.py and gen_snw_2018.py
    python3 -I retro/generators/snw/gen_snw_2022.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_snw_2022.json

DIR is an edgar.py download directory (session scratchpad, never committed). For this script alone:
    python3 retro/tools/edgar.py index 1121404 DIR
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2022-01-01 --to 2026-12-18 --forms 6-K 6-K/A 20-F 20-F/A
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2020-03-01 --to 2020-03-31 --forms 20-F     (the FY2019 tax reconciliation)
    python3 retro/tools/edgar.py fetch 1121404 DIR --from 2021-03-01 --to 2021-03-31 --forms 20-F     (the FY2020 one)
Every earlier fact is asserted unchanged: this script only appends. Every figure is read from its own labelled row, every rate is
computed, every quotation is asserted in its own filing. Dates as in gen_snw_2014.py.
EPS: 2017-2021 without the Animal Health line (empty from 2020), 2022-2024 the total (Opella, held for sale from the Q4 2024 release, was
still a business of the group: the Merial reading), from 2025 from continuing operations, the statement's own line without the gain on
Opella (the FY2017 rule). Sales, margins, tax and free cash flow leave Opella out from the release that says so.
--check compares the output with the committed sheet (cut back to its base first).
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
FIRST, CUT, BASE_SOURCES = "2022-01-01", "2026-12-18", 81
D, CHECK = sys.argv[1], "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SAN.PA")
DAY = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
DAYS = sorted({DAY(t) for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

# ── the base: the 2008-2021 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits", "distributions")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
BASE = json.loads(SHEET)
for k in ("_doc_2022_2026", "price_basis_2022_2026"):
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
BASE["sixk_accepted"] = {k: v for k, v in BASE["sixk_accepted"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert (len(BASE["sources"]), len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["guides"]), len(BASE["dividends"])) == (
    81, 58, 15, 57, 14)
BASE0 = copy.deepcopy(BASE)
F = copy.deepcopy(BASE)

norm = lambda s: re.sub(r"\s+", " ", s)
_TXT, _NORM = {}, {}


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


def ntext(p):
    if p not in _NORM:
        _NORM[p] = norm(text(p))
    return _NORM[p]


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in ntext(p), (p, s[:140])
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
    m = re.search(regex, ntext(p))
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
# 1. The documents, in order of publication: SW82 on
# ══════════════════════════════════════════════════════════════════
DOCS = [("Q4 2021", "0001121404-22-000002", "February 4, 2022"), (2021, "0001121404-22-000007", None),
        ("Q1 2022", "0001121404-22-000009", "April 28, 2022"), ("AGM 2022", "0001193125-22-144789", "May 3, 2022"),
        ("Q2 2022", "0001121404-22-000016", "July 28, 2022"), ("Q3 2022", "0001121404-22-000018", "October 28, 2022"),
        ("Q4 2022", "0001121404-23-000002", "February 3, 2023"), (2022, "0001121404-23-000008", None),
        ("Q1 2023", "0001121404-23-000010", "April 27, 2023"), ("Q2 2023", "0001121404-23-000021", "July 28, 2023"),
        ("Q3 2023", "0001121404-23-000026", "October 27, 2023"), ("Q4 2023", "0001121404-24-000003", "February 1, 2024"),
        (2023, "0001121404-24-000009", None), ("Q1 2024", "0001121404-24-000011", "April 25, 2024"),
        ("Q2 2024", "0001121404-24-000018", "July 25, 2024"), ("Q3 2024", "0001121404-24-000020", "October 25, 2024"),
        ("Q4 2024", "0001121404-25-000002", "January 30, 2025"), (2024, "0001121404-25-000010", None),
        ("Q1 2025", "0001121404-25-000013", "April 24, 2025"), ("Q2 2025", "0001121404-25-000020", "July 31, 2025"),
        ("Q3 2025", "0001121404-25-000026", "October 24, 2025"), ("Q4 2025", "0001121404-26-000001", "January 29, 2026"),
        (2025, "0001628280-26-008403", None), ("Q1 2026", "0001121404-26-000004", "April 23, 2026"),
        ("Q2 2026", "0001121404-26-000008", "July 30, 2026"), ("Q3 2026", "0001121404-26-000009", "October 30, 2026")]
# eight releases were made on their week's last trading day, a Friday, whose models are dated that day. Four 6-Ks were accepted before that
# day's close; the other four rest on the time stamp in the data of the release's page on the company's own site, opened on 2026-12-22 (UTC)
HOUR = {"Q4 2022": "the release's page on the company's own site is stamped 06:30 UTC, 07:30 in Paris",
        "Q2 2023": "the release's page on the company's own site is stamped 05:30 UTC, 07:30 in Paris",
        "Q3 2023": "the release's page on the company's own site is stamped 05:31 UTC, 07:31 in Paris",
        "Q3 2024": "the release's page on the company's own site is stamped 05:30 UTC, 07:30 in Paris"}
SESSION = ("Q4 2021", "Q3 2022", "Q3 2025", "Q3 2026")
P, SID, PUB = {}, {}, {}
for i, (key, acc, line) in enumerate(DOCS, BASE_SOURCES + 1):
    sid = SID[key] = f"SW{i}"
    if isinstance(key, int):
        P[key] = source(sid, acc, "20-F", f"Sanofi FY{key} 20-F",
                        "income statement, cash flow statement, net sales by geographic region (IFRS), business description and risk factors")
    else:
        day = dt.datetime.strptime(line, "%B %d, %Y").date().isoformat()
        t = accepted(acc)
        assert day in DAYS and t.date().isoformat() >= day, (key, day)
        friday = max(d for d in DAYS if d < (dt.date.fromisoformat(day) + dt.timedelta(7 - dt.date.fromisoformat(day).weekday())).isoformat())
        assert (day == friday) == (key in HOUR or key in SESSION), (key, "a release on its week's last trading day needs evidence of the hour")
        assert key not in SESSION or (t.date().isoformat() == day and t.strftime("%H:%M") < "17:30"), (key, t)
        fl = (f"release dated {day}, public by that day's Paris close ({HOUR[key]}, before that day's close)" if key in HOUR
              else f"release dated {day}, public by that day's Paris close (its 6-K was accepted at {t.strftime('%H:%M')} Paris time that day)"
              if key in SESSION else f"release dated {day}, no hour given, so used from the next trading day")
        agm = key.startswith("AGM")
        P[key] = source(sid, acc, "EX-99.1", "Sanofi release on the annual general meeting of May 3, 2022 (6-K)" if agm else f"Sanofi {key} results release (6-K)",
                        "the cash dividend and the distribution of EUROAPI shares in kind" if agm else
                        "net sales by region, consolidated (IFRS) income statement, outlook", day, fl)
        quote(P[key], line if key in ("Q2 2026", "Q3 2026") else f"Paris, {line}")
        F["sixk_accepted"][sid] = dated(acc)[1]
    PUB[key] = F["sources"][sid]["published"]
assert list(PUB.values()) == sorted(PUB.values())
P_TAX = {2019: path("0001121404-20-000006", "20-F"), 2020: path("0001121404-21-000004", "20-F")}     # already sources of the base sheet
assert {F["sources"][s]["title"] for s in ("SW73", "SW78")} == {"Sanofi FY2019 20-F", "Sanofi FY2020 20-F"}

# ══════════════════════════════════════════════════════════════════
# 2. The history vintages (FY2021-FY2025 20-Fs)
# ══════════════════════════════════════════════════════════════════
FYS = (2021, 2022, 2023, 2024, 2025)
AHX = r"excluding the exchanged/held-for-exchange Animal Health business"
EUR = r"\((in euros|€)\)"
BUL = r"([-–•▪◾◆∎] ?)?"
CFO = {2021: rf"Net cash provided by/\(used in\) operating activities {AHX}(\([a-z]\))?", 2022: r"Net cash provided by/\(used in\) operating activities\([a-z]\)",
       2023: r"Net cash provided by/\(used in\) operating activities\([a-z]\)", 2024: r"Net cash provided by/\(used in\) continuing operating activities",
       2025: r"Net cash provided by/\(used in\) continuing operating activities"}
WORK = r"Impact of the workdown of acquired inventories remeasured at fair value"


def cash_flow(fy):
    """the line index of the consolidated cash flow statement's workdown row (three years)"""
    return next(i for i, l in enumerate(text(P[fy]).split("\n")) if re.match(WORK, l) and len(cells(l)) == 3)


def statement(fy):
    """The IFRS consolidated income statement of the FY20-F, three years: {year: {field: value}} (EUR millions, shares millions)."""
    p = P[fy]
    ls = text(p).split("\n")
    lo = next(i for i, l in enumerate(ls) if re.match(r"Net sales \| D\.3[45]\.", l))
    years = [fy, fy - 1, fy - 2]
    hd = next(ls[k] for k in range(lo - 1, lo - 4, -1) if re.search(r"\| .*20\d\d", ls[k]))
    assert re.findall(r"\| (20\d\d)", hd) == [str(y) for y in years], (fy, hd)
    quote(p, hd)
    get = lambda rx: row(p, rx, 0, lo, lo + 40)[0]
    zero = [0.0] * 3
    out = {"sales": get(r"Net sales"), "gp": get(r"Gross profit"),
           "pretax": get(r"Income before tax and investments accounted for using the equity method"), "tax": get(r"Income tax expense"),
           "restructuring": get(r"Restructuring costs and similar items"), "impairment": get(r"Impairment of intangible assets"),
           "gains": get(r"Other gains and losses, and litigation"), "contingent": get(r"Fair value remeasurement of contingent consideration"),
           "ni": get(r"Net income attributable to equity holders of Sanofi"),
           "ah": get(r"Net income/\(loss\) of the exchanged/held-for-exchange Animal Health business(\([a-z]\))?") if fy == 2021 else zero,
           "disc": get(r"Net income from discontinued operations") if fy >= 2024 else zero,
           "basic_shares": get(r"Average number of shares outstanding \(million\)"), "shares": get(r"Average number of shares after dilution \(million\)"),
           "basic_total": get(BUL + rf"Basic earnings per share {EUR}"), "eps_total": get(BUL + rf"Diluted earnings per share {EUR}"),
           "regeneron": get(r"Gain on Regeneron investment arising from transaction of May 29, 2020") if fy <= 2022 else zero}
    word = f" {AHX}" if fy == 2021 else " from continuing operations" if fy >= 2024 else ""
    out["basic"], out["eps"] = get(BUL + rf"Basic earnings per share{word} {EUR}"), get(BUL + rf"Diluted earnings per share{word} {EUR}")
    clo = cash_flow(fy)
    out["workdown"] = row(p, WORK, 0, clo, clo + 1)[0]
    for k, v in out.items():
        assert len(v) == 3, (fy, k, v)
    res = {y: {k: out[k][i] for k in out} for i, y in enumerate(years)}
    for y, r in res.items():                    # the statement's own arithmetic, with and without the Animal Health or Opella line
        for ni, e, b in ((r["ni"], "eps_total", "basic_total"), (r["ni"] - r["ah"] - r["disc"], "eps", "basic")):
            tol = 0.0061 if e == "eps_total" or not r["disc"] else 0.035      # (some minority interests belong to the discontinued line)
            assert abs(ni / r["shares"] - r[e]) < tol and abs(ni / r["basic_shares"] - r[b]) < tol, (fy, y, ni, r)
    assert not any(l.startswith("Diluted earnings per share (€) |") and len(cells(l)) == 5 for l in ls), (fy, "five-year data")
    return res


ST = {fy: statement(fy) for fy in FYS}
v20 = BASE["history_vintages"][-1]
assert v20["fy_label"] == "FY20"
# IFRS EPS by year: 2017-2021 without the Animal Health line, 2022-2024 the total (Opella was a business of the group), from 2025 the
# continuing operations' figure, as the discontinued line then holds the gain on Opella
AH_FROM, OP_FROM = 2017, 2025
part = lambda y: "" if AH_FROM <= y <= 2021 or y >= OP_FROM else "_total"
KEYS = {"eps_normalized": lambda r, y: r["eps" + part(y)], "eps_basic": lambda r, y: r["basic" + part(y)],
        "revenue_eur_b": lambda r, y: r["sales"] / 1000, "diluted_shares_m": lambda r, y: r["shares"]}
last = lambda y, fy: max(f for f in FYS if f <= fy and y in ST[f])           # the latest 20-F that reports the year
# what the 20-Fs restate, in full: the IFRIC agenda decision on SaaS costs (2019 and 2020, in the FY2021 20-F) and Opella (sales of 2022
# and 2023, in the FY2024 20-F; total EPS unchanged)
assert [(v20["eps_normalized"][y], ST[2021][int(y)]["eps"]) for y in ("2019", "2020")] == [(2.31, 2.27), (9.77, 9.76)]
assert ST[2022][2020]["eps_total"] == 9.76 and [ST[f][2021]["eps_total"] for f in (2021, 2022, 2023)] == [4.95] * 3
assert [ST[f][2022]["eps_total"] for f in (2022, 2023, 2024)] == [6.66] * 3 and [ST[f][2023]["eps_total"] for f in (2023, 2024, 2025)] == [4.30] * 3
assert [ST[f][2024]["eps_total"] for f in (2024, 2025)] == [4.43] * 2 and (ST[2025][2025]["eps_total"], ST[2025][2025]["eps"]) == (6.37, 4.03)
assert [ST[f][2022]["sales"] for f in (2022, 2023, 2024)] == [42997, 42997, 37651] and [ST[f][2023]["sales"] for f in (2023, 2024, 2025)] == [43070, 37817, 37817]
assert all(ST[f][y]["sales"] == v20["revenue_eur_b"][str(y)] * 1000 for f in FYS for y in ST[f] if y <= 2020)
sentence(P[2021], r"Includes the impacts of the IFRIC final agenda decisions of March 2021 on the costs of configuring or customising application software")
sentence(P[2024], r"have been re-presented on a consistent basis to reflect the classification of Opella as a discontinued operation")
OPGAIN = sentence(P[2025], r"this line includes €2\.6 billion related to the net gain on the Opella divestment, recognized on the date of loss of control").group(0)

OLD = v20["normalization"].split("listed items against net income: ")[1].split(": no year fails")[0]
OLD = dict(zip(range(2011, 2021), re.split(r"; (?=20\d\d: )", OLD)))
assert all(OLD[y].startswith(f"{y}: ") for y in range(2011, 2021))


def after_tax(p, reg_net, r):
    """Net one-off items after tax (EUR millions, a charge positive) from the reconciliation's own tax effects in file p, its first column:
    the one line for amortization and impairment is apportioned by amount (the PFE and MRK reading), amortization itself recurs"""
    ls = text(p).split("\n")
    i = max(k for k, l in enumerate(ls) if re.match(r"Tax effects? of (the )?items listed above ?(\([\d/() ]+\))?:? \|", l) and cells(l))
    quote(p, ls[i])
    t = lambda rx, must=True: next((row(p, r"[•▪]?" + rx, 0, i, i + 9)[0][0] for _ in (1,) if must or any(
        re.match(r"[•▪]?" + rx, l) for l in ls[i:i + 9])), 0.0)
    am, im = (row(p, rf"{n} of intangible assets ?(\([a-z\d]\))?", 0, i - 12, i)[0][0] for n in ("Amortization", "Impairment"))
    assert im == -r["impairment"], (p, im, r)
    share = t(r"[Aa]mortization and impairment of intangible assets") * im / (am + im)
    tax = (share + t(r"[Ff]air value remeasurement of contingent consideration") + t(r"[Ee]xpenses arising from the impact of acquisitions on inventories", False)
           + t(r"[Rr]estructuring costs and similar items") + t(r"[Oo]ther (tax effects|items)"))
    pre = im - r["restructuring"] - r["gains"] - r["contingent"] + r["workdown"]
    return pre + tax - reg_net


def verdict(net, ni):
    """kept while the net items leave the year's EPS between half and double the EPS without them (method r2, per share, after tax)"""
    ratio = ni / (ni + net)
    assert 0.5 <= ratio <= 2, (net, ni, ratio, "the year is distorted")
    return (f"after tax €{abs(net):,.0f}M of net {'charges' if net > 0 else 'gains'}, so the year's EPS is {ratio:.2f} times the EPS without them: "
            "kept, a near case")


def one_off(y, fy):
    """the frozen one-off test of a year, on its income statement without the Animal Health line (to 2021) or Opella (from 2025)"""
    if y <= 2018:
        return OLD[y]
    r = ST[last(y, fy)][y]
    ni = r["ni"] - r["ah"] - (r["disc"] if y >= OP_FROM else 0)
    tot = -r["restructuring"] - r["impairment"] - r["gains"] - r["contingent"] + r["workdown"] - r["regeneron"]
    side = lambda v, a, b: f"{a if v >= 0 else b} €{abs(v):,.0f}M"
    s = (f"{y}: restructuring €{-r['restructuring']:,.0f}M, {side(-r['impairment'], 'impairment', 'impairment reversal')}, other "
         f"{side(-r['gains'], 'losses and litigation', 'gains and litigation')}, inventory workdown €{r['workdown']:,.0f}M, contingent consideration "
         f"{side(-r['contingent'], 'loss', 'gain')}" + (f", gain on the Regeneron shares €{r['regeneron']:,.0f}M" if r["regeneron"] else "")
         + f" (each before tax): {'a net gain of ' if tot < 0 else ''}€{abs(tot):,.0f}M against net income"
         + (" without the Animal Health line" if y == 2019 else " from continuing operations" if y >= OP_FROM else "") + f" of €{ni:,.0f}M")
    if 0 < tot < ni:
        return s
    assert y in (2019, 2020), (y, tot, ni)
    return s + "; " + verdict(after_tax(P_TAX[y], 6880 if y == 2020 else 0.0, r), ni)


OPEN = {**{fy: "Sanofi is a leading global healthcare company, focused on patient needs and engaged in the research, development, manufacture and marketing of therapeutic solutions."
           for fy in (2021, 2022, 2023, 2024)},
        2025: "Sanofi is an R&D driven, AI-powered biopharma company committed to improving people’s lives and delivering compelling growth."}
FLAG = {2021: "Among our flagship products, Lantus®, Lovenox® and Plavix® already face generic competition on the market.",
        2022: "Among our flagship products, Lantus®, Lovenox® and Plavix® already face generic competition on the market.",
        2023: "Among our flagship products, LANTUS, LOVENOX, PLAVIX and JEVTANA already face generic competition on the market.",
        2024: "Among our flagship products, Lantus, Lovenox, Plavix, Jevtana and Aubagio already face generic competition on the market.",
        2025: "Among our key medicines, Lantus, Lovenox, Plavix, Jevtana and Aubagio face generic or biosimilar competition on the market."}
LOSS = {fy: f"may result in significant competition from generic {'products' if fy < 2023 else 'or biosimilar products'} and can result in a dramatic reduction in sales of the original branded product"
        for fy in FYS}
CLOUDS = {fy: f"{'dependent on' if fy < 2024 else 'largely dependent on'} our information systems (including cloud-based" for fy in FYS}
GHG = "greenhouse gas emissions and climate disruption"
TV = "television, radio, newspapers and magazines, and digital channels (such as the "
ECOM = "Our Consumer Healthcare products are also sold and distributed through e-commerce, which is a growing trend in consumer behavior."
GENAI = {2023: "We are increasingly using generative artificial intelligence to enhance our business processes.",
         2024: "We are increasingly using generative artificial intelligence (AI) to enhance our business processes.",
         2025: "We are increasingly using generative AI to enhance our business processes."}
OWKIN = "leveraging Exscientia’s end-to-end AI-driven platform"
GLP = "a long-acting analog of human insulin, and lixisenatide, a GLP-1 receptor agonist"
TRANS = "risks related to the effects of climate change and energy transition"
LINE = {2021: "pharmaceuticals, consumer healthcare and vaccines", 2022: "pharmaceuticals, consumer healthcare and vaccines",
        2023: "biopharmaceuticals and consumer healthcare", 2024: "biopharmaceuticals", 2025: "biopharmaceuticals"}
SEGS = {2021: (("Pharmaceuticals", r"Pharmaceuticals segment"), ("Vaccines", r"Vaccines GBU/segment"), ("Consumer Healthcare", r"Consumer Healthcare GBU/segment")),
        2023: (("Biopharma", r"Biopharma segment"), ("Consumer Healthcare", r"Consumer Healthcare segment")), 2024: (("Biopharma", r"Biopharma segment"),)}
SEGS[2022], SEGS[2025] = SEGS[2021], SEGS[2024]

for fy in FYS:
    p, sid, st = P[fy], SID[fy], ST[fy]
    for s in (OPEN[fy], FLAG[fy], LOSS[fy], TV, CLOUDS[fy], GHG, GLP):
        quote(p, s)
    t_ = ntext(p)
    n = lambda w: len(re.findall(rf"\b{w}", t_, re.I))
    assert not any(n(w) for w in ("cyclical", "offshor", "off-shor", "ecommerce", "electronic commerce", "amazon", "streaming", "cord-cutting", "fossil",
                                  "decarboni", "electric vehicle", "electric car", "battery", "blockchain", "bitcoin", "digital currenc", "defi\\b",
                                  "semaglutide", "weight loss")), (fy, "read the wording first")
    assert n("crypto") == n("cryptograph") + n("cryptology") and n("generative AI") + n("generative artificial") == {2023: 2, 2024: 3, 2025: 3}.get(fy, 0), (fy, n("crypto"))
    assert (n("e-commerce") > 0) == (fy < 2024) and n("energy transition") == (fy in (2023, 2024)) and n("obesity") == (fy == 2023), fy
    cur, prev = st[fy], st[fy - 1]
    ls = text(p).split("\n")
    clo = cash_flow(fy)
    cfo = row(p, CFO[fy], 0, clo, clo + 14)[0][0]
    capex = row(p, r"Acquisitions? of property, plant and equipment and intangible assets", 0, clo, clo + 16)[0][0]
    cash = row(p, r"Cash and cash equivalents, end of period", 0, clo, clo + 65)[0][0]
    buy = row(p, r"Acquisitions? ?of treasury shares( and related tax effect)?", 0, clo, clo + 65)[0][0]
    dv = float(sentence(p, r"ask our shareholders to approve a dividend of €(\d\.\d\d) per share").group(1))
    # sales by segment (the first table by segment) and by region
    grp = {}
    for n_, rx in SEGS[fy]:
        i = next(i for i, l in enumerate(ls) if re.fullmatch(rx, l.split("|")[0].strip()) and len(cells(l)) == 4)
        grp[n_] = row(p, rx, 0, i, i + 1)[0]
    top = next(i for i, l in enumerate(ls) if re.match(r"United States \|", l) and len(cells(l)) == 4 and cells(l)[0] > 9000)
    reg = {"us": row(p, "United States", 0, top, top + 1)[0], "eu": row(p, r"Europe(\([a-z\d]\))?", 0, top, top + 11)[0],
           "rest": row(p, r"Rest of the [Ww]orld(\([a-z\d]\))?", 0, top, top + 11)[0]}
    assert abs(sum(g[0] for g in grp.values()) - cur["sales"]) < 1.5 and abs(sum(r[0] for r in reg.values()) - cur["sales"]) < 2.5, (fy, grp, reg)
    for r in (*reg.values(), *grp.values()):    # [year, prior year, reported change, change at constant exchange rates]
        assert len(r) == 4 and abs(pct(r[0], r[1]) - r[2]) < 0.15, (fy, r)
    ys = list(range(fy - 9, fy + 1))            # the ten fiscal years to the latest one
    seen = lambda y: any(f <= fy and y in ST[f] for f in FYS)
    where = {y: (SID[last(y, fy)] if seen(y) else v20["eps_sources"][str(y)]) for y in ys}
    get = lambda k: {str(y): (KEYS[k](ST[last(y, fy)][y], y) if seen(y) else v20[k][str(y)]) for y in ys}
    cur25 = ST[2025][2025]
    recast = ("; to 2016 EPS is the total, with Animal Health; from 2017 to 2021 it is the diluted EPS 'excluding the exchanged/held-for-exchange Animal "
              "Health business' that the income statement prints; 2016 and 2017 sales are restated for IFRS 15; 2019 and 2020 are restated for the "
              "IFRIC agenda decision on software-as-a-service costs"
              + ("; to 2024 EPS is the total, with Opella, held for sale and shown as discontinued; sales exclude Opella from 2022 only, as this and the "
                 "latest 20-Fs restate no earlier year" if fy >= 2024 else "")
              + (f"; from 2025 EPS is the diluted EPS 'from continuing operations' that the income statement prints, as the discontinued line then holds "
                 f"€{cur25['disc']:,.0f}M of Opella ('{OPGAIN}'), €{cur25['eps_total']:.2f} a share with it" if fy >= 2025 else ""))
    if fy == 2023:
        quote(p, "providing better e-commerce capabilities")
    v = {
        "published": PUB[fy], "sources": sorted(set(where.values()) | {sid}, key=lambda s: int(s[2:])), "company": "Sanofi",
        "exchange": "Euronext Paris", "listed_symbol": "SAN", "fy_label": f"FY{fy % 100:02d}",
        "business_line": LINE[fy], "eu_label": "Europe",
        "eps_normalized": get("eps_normalized"), "eps_sources": {str(y): where[y] for y in ys}, "eps_basic": get("eps_basic"),
        "revenue_eur_b": get("revenue_eur_b"), "revenue_label": "net sales", "diluted_shares_m": get("diluted_shares_m"),
        "shares_sources": {str(y): where[y] for y in ys}, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before tax and equity-accounted investments €{cur['pretax']:,.0f}M / net sales €{cur['sales']:,.0f}M (FY{fy} 20-F)"
                                      + (", without Opella" if fy >= 2024 else ""),
        "prev_fy_gross_margin": round(cur["gp"] / cur["sales"] * 100, 2), "prev_fy_sales_growth": pct(cur["sales"], prev["sales"]),
        "prev_fy_us_pct": reg["us"][3], "prev_fy_eu_pct": reg["eu"][3],
        "tax_rate": round(-cur["tax"] / cur["pretax"], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense €{-cur['tax']:,.0f}M / €{cur['pretax']:,.0f}M (FY{fy} 20-F)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo + capex) / 1000, 2),
        "fcf_note": f"net cash provided by {'continuing ' if fy >= 2024 else ''}operating activities €{cfo:,.0f}M less acquisitions of property, plant and equipment and intangibles €{-capex:,.0f}M",
        "cash_b": round(cash / 1000, 2), "dividend_annual": dv,
        "dividend_note": f"the FY{fy} dividend put to the annual general meeting (FY{fy} 20-F, Item 5)",
        "cash_return_text": f"€{-buy:,.0f}M of treasury shares acquired in {fy}",
        "groups": [[n_, g[0] / 1000, g[3]] for n_, g in grp.items()],
        "groups_basis": f"FY{fy % 100:02d} net sales by segment, growth at constant exchange rates (FY{fy} 20-F)",
        "why": (f"'{OPEN[fy]}' (FY{fy} 20-F, Item 4); its words on generics: '{FLAG[fy].rstrip('.')}' and '{LOSS[fy]}'; "
                f"the FY{fy} 20-F nowhere calls the business cyclical"),
        "pe_window_start": "2004-01-01",
        "normalization": ("IFRS diluted EPS attributable to equity holders as the 20-F's income statement prints it, each year from the latest "
                          "20-F that reports it; the company's own 'business' EPS also removes the recurring amortization of acquired intangible "
                          "assets, so it does not exclude only one-offs and is shown only; one-off tests, listed items against net income: "
                          f"{'; '.join(one_off(y, fy) for y in ys)}: no year fails, all kept{recast}"),
        "theme_reads": {
            "CLOUD": ("read as out of scope: its registered scope names no pharmaceutical business, and the "
                      f"FY{fy} 20-F names the cloud as part of its own information systems ('{CLOUDS[fy]}')"),
            "ECOMMERCE": ("read as out of scope: the company makes medicines and sells them mainly to wholesalers, pharmacies and hospitals; the "
                          f"FY{fy} 20-F " + (f"names e-commerce as a further channel for its consumer products ('{quote(p, ECOM)}'), and as a capability to provide, "
                                             "not as a threat to them" if fy < 2024 else "nowhere contains the word e-commerce")),
            "STREAMING": f"read as out of scope: the FY{fy} 20-F names television as a channel for marketing medicines to patients only",
            "EV": f"read as out of scope: the company makes no vehicles, parts or fuel, and the FY{fy} 20-F nowhere names electric vehicles or batteries",
            "CRYPTO": f"read as out of scope: the company runs no payments, banking or exchange business, and the FY{fy} 20-F nowhere names a crypto-asset or blockchain",
            "ENERGY_TRANSITION": (f"read as out of scope: the company holds no oil, gas or coal reserves, and the FY{fy} 20-F names greenhouse gases as an "
                                  f"environmental challenge of its own operations ('{GHG}')"
                                  + (f" and, in its accounting policies, '{quote(p, TRANS)}'" if fy in (2023, 2024) else "")),
            "GENAI": ("read as out of scope: its registered scope names software seats, IT services and BPO hours, professional information, search, education "
                      f"content and mobility, no drug maker; " + (f"the FY{fy} 20-F names no generative AI, and artificial intelligence only as a tool of drug research "
                      f"('{quote(p, OWKIN)}')" if fy < 2023 else f"the FY{fy} 20-F's words are the company's own use of it ('{quote(p, GENAI[fy])}') and that use's risks")),
            "GLP1": ("read as out of scope: its registered scope names snacks, beverages and sleep-apnea, diabetes and cardiovascular devices, no drug maker; the "
                     f"FY{fy} 20-F names GLP-1 only as an ingredient of its own diabetes medicine Soliqua ('{GLP}')")}}
    quote(p, "we sell prescription drugs primarily to wholesale drug distributors")
    F["history_vintages"].append(v)

# ══════════════════════════════════════════════════════════════════
# 3. The prints
# ══════════════════════════════════════════════════════════════════
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {"Q1": "Q2 {y} print (end of July)", "Q2": "Q3 {y} print (end of October)", "Q3": "Q4 {y} print (early February)",
        "Q4": "Q1 {n} print (end of April)"}
PRETAX = r"Income before tax and (associates and joint ventures|investments accounted for using the equity method)"
QS = [k for k in SID if isinstance(k, str) and k[0] == "Q"]


def ifrs(q):
    """the consolidated (IFRS) figures of the release: (quarter, year-ago quarter, full year, prior full year; the years None but in Q4)"""
    p = P[q]
    pt, i = row(p, PRETAX, 0)
    ncol = 2 if q.startswith("Q1") else 4
    lines = text(p).split("\n")
    has = lambda rx: any(re.fullmatch(rx, l.split("|")[0].strip()) and cells(l) for l in lines[i:i + 14])
    dis = r"Net income from discontinued operations"
    split_ = has(dis)
    assert split_ == (PUB[q] >= PUB["Q4 2024"]), (q, "Opella as discontinued from the Q4 2024 release")
    tot = rf"Basic earnings per share {EUR}" if split_ else r"IFRS [eE]arnings per share \(in euros\)"
    get = lambda rx: row(p, rx, 0, i, i + 14)[0]
    got = {"pretax": pt, "gp": above(p, "Gross profit", i, 22), "sales": above(p, "Net sales", i, 25), "tax": get(r"Income tax expense(\(\d\))?"),
           "eps": get(tot), "shares": get(r"Average number of shares outstanding \(million\)"), "ni": get(r"Net income attributable to equity holders of Sanofi"),
           "restructuring": above(p, "Restructuring costs and similar items", i, 12), "impairment": above(p, r"Impairment of intangible assets ?(\(\d\))?", i, 14),
           "gains": above(p, r"Other gains and losses,? and litigation ?(\(\d\))?", i, 12), "contingent": above(p, r"Fair value remeasurement of contingent consideration", i, 14)}
    got["disc"] = get(dis) if split_ else [0.0] * ncol
    got["eps_x"] = get(rf"Basic earnings per share from continuing operations {EUR}") if split_ else got["eps"]
    assert all(len(v) == ncol for v in got.values()), (q, got)
    col = lambda k: {f: v[k] for f, v in got.items()}
    for k in range(ncol):
        c = col(k)
        assert abs(c["ni"] / c["shares"] - c["eps"]) < 0.0061 and abs((c["ni"] - c["disc"]) / c["shares"] - c["eps_x"]) < 0.035, (q, k, c)
    return col(0), col(1), (col(2) if q.startswith("Q4") else None), (col(3) if q.startswith("Q4") else None)


def regions(q, total, k=0):
    """the regions of the release: {region: [EUR M, % CER]}, for column pair k (1: the year); the total's growth is the headline's"""
    p = P[q]
    ls = text(p).split("\n")
    top = next(i for i, l in enumerate(ls) if re.match(r"United States( \(US\))? \|", l) and cells(l))
    assert re.search(r"Change at CER", ls[top - 1]) and re.search("geograph", ls[top - 2]), (q, ls[top - 2:top])
    quote(p, ls[top - 1])
    rx = {"us": r"United States( \(US\))?", "eu": r"Europe", "rest": r"Rest of (the )?[wW]orld"}
    out = {n: row(p, r, 0, top, top + 3)[0][2 * k:2 * k + 2] for n, r in rx.items()}
    # the headline table: 'net sales | €M | change | change at CER', the quarter's then the period's
    h = next(l for l in ls[:top] if re.match(r"(IFRS )?[Nn]et sales( reported)? \|", l))
    quote(p, h)
    c = [num(x) for x in re.findall(r"[+\-–−]?[\d,]+(?:\.\d+)?", h.replace("|", " "))]
    out["total"] = [c[3 * k], c[3 * k + 2]]
    assert out["total"][0] == total and abs(sum(v[0] for n, v in out.items() if n != "total") - total) <= 1.5, (q, k, out)
    return out


SAAS, OPX = "the IFRIC agenda decisions of 2021 on software costs and benefit periods", "Opella out of the figures, as a discontinued operation"
WHY = {"Q4 2021": SAAS, "Q2 2022": SAAS, "Q3 2022": SAAS, "Q4 2023": "the reversal of the ALTUVIIIO impairment, booked after the Q4 2022 release",
       **{q: OPX for q in ("Q4 2024", "Q1 2025", "Q2 2025", "Q3 2025")}, "Q4 2025": "an impairment booked after the Q4 2024 release"}
for q in QS:
    p, sid, qn, y = P[q], SID[q], int(q[1]), int(q[3:])
    cur, old, full, before = ifrs(q)
    g = regions(q, cur["sales"])
    us, eu, tot, rest = g["us"], g["eu"], g["total"], g["rest"]
    o = {x["quarter"]: x for x in F["prints"]}[f"Q{qn} {y - 1}"]["raw"]
    same = (old["sales"], old["gp"], old["pretax"]) == (o["rev_m"], o["gp_m"], o["pretax_m"])
    assert same == (q not in WHY), (q, old, o, "a restated year-ago quarter needs its reason")
    rep = pct(cur["sales"], old["sales"])
    gm, gm0 = cur["gp"] / cur["sales"] * 100, old["gp"] / old["sales"] * 100
    pt, pt0 = cur["pretax"] / cur["sales"] * 100, old["pretax"] / old["sales"] * 100
    day = PUB[q]
    note = f"; the year-ago quarter as this release restates it ({WHY[q]})" if q in WHY else ""
    gain = ""
    for c, w in ((cur, "IFRS EPS"), (old, "the year-ago IFRS EPS")):
        if abs(c["disc"]) >= 50:
            gain += f"; {w} €{c['eps']:.2f} includes €{c['disc']:,.0f}M from the discontinued Opella business".replace("€-", "-€")
    if PUB[q] >= PUB["Q4 2024"]:
        gain += "; sales and margins without Opella"
    if WHY.get(q) == SAAS:
        sentence(p, r"Includes the impacts of the IFRIC final agenda decisions of March 2021")
    pr = {"quarter": q, "fy": y, "q": qn, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}",
          "release_time": F["sources"][sid]["filed"],
          "raw": {"rev_m": cur["sales"], "rev_prior_m": old["sales"], "gp_m": cur["gp"], "gp_prior_m": old["gp"], "pretax_m": cur["pretax"],
                  "pretax_prior_m": old["pretax"], "shares_m": cur["shares"], "us_m": us[0], "eu_m": eu[0],
                  "other_m": rest[0], "us_stated_pct": us[1], "eu_stated_pct": eu[1], "total_stated_pct": tot[1], "fx_points": None},
          "sales_b": round(cur["sales"] / 1000, 3), "sales_pct": rep, "us_pct": us[1], "eu_pct": eu[1], "eu_label": "Europe",
          "geo_note": (f"U.S. €{us[0]:,.0f}M {us[1]:+.1f}%, Europe €{eu[0]:,.0f}M {eu[1]:+.1f}%, rest of the world €{rest[0]:,.0f}M {rest[1]:+.1f}%"
                       ", at constant exchange rates, as stated"),
          "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pt, 2),
          "pretax_margin_bp": round((pt - pt0) * 100, 1), "eps_q": cur["eps"], "eps_q_prior": old["eps"], "shares_m": cur["shares"],
          "lc_pct": tot[1], "lc_note": f"net sales {tot[1]:+.1f}% at constant exchange rates, as stated ({rep:+.1f}% reported{note}{gain})",
          "next_print": NEXT[q[:2]].format(y=y, n=y + 1), "prior_source": sid}
    if full:                                     # the full year extends the history until the 20-F (basic EPS and average shares outstanding)
        st = ST[y][y]
        agree = (full["sales"], full["gp"], full["pretax"], full["tax"], full["eps"], full["eps_x"], full["shares"]) == (
            st["sales"], st["gp"], st["pretax"], st["tax"], st["basic_total"], st["basic"], st["basic_shares"])
        # two 20-Fs hold a later event: FY2022 the reversal of the ALTUVIIIO impairment, FY2024 an impairment; the release's own figures stand until then
        assert agree == (y not in (2022, 2024)) and full["sales"] == st["sales"] and full["shares"] == st["basic_shares"], (q, full, st)
        a = regions(q, full["sales"], 1)
        cont = y >= OP_FROM
        e, ni = (full["eps_x"], full["ni"] - full["disc"]) if cont else (full["eps"], full["ni"])
        wd = next(c for c in (cells(l) for l in text(p).split("\n") if l.startswith("Expenses arising from the impact of acquisitions on inventories |")) if len(c) == 4)[2]
        assert wd == st["workdown"], (q, wd, st["workdown"])
        tot_ = -full["restructuring"] - full["impairment"] - full["gains"] - full["contingent"] + wd
        assert 0 < tot_ < ni, (q, tot_, ni)
        pr["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e, "revenue_eur_b": full["sales"] / 1000,
            "diluted_shares_m": full["shares"], "pretax_margin": round(full["pretax"] / full["sales"] * 100, 2),
            "gross_margin": round(full["gp"] / full["sales"] * 100, 2),
            "pretax_margin_note": f"FY{y % 100:02d} income before tax and associates €{full['pretax']:,.0f}M / net sales €{full['sales']:,.0f}M ({q} release)"
                                  + (", without Opella" if y >= 2024 else ""),
            "sales_growth": pct(full["sales"], before["sales"]), "us_pct": a["us"][1], "eu_pct": a["eu"][1], "eu_label": "Europe",
            "tax_rate": round(-full["tax"] / full["pretax"], 4),
            "tax_note": f"FY{y % 100:02d} income tax expense €{-full['tax']:,.0f}M / €{full['pretax']:,.0f}M",
            "normalization_note": (f"FY{y % 100:02d} from the {q} release: consolidated basic EPS €{e:.2f}"
                                   + (f" from continuing operations, as the release prints it (€{full['eps']:.2f} with the discontinued Opella business, €{full['disc']:,.0f}M, "
                                      "its disposal gain included)" if cont else
                                      f", the total, €{full['disc']:,.0f}M of the Opella business held for sale included" if y == 2024 else "")
                                   + f" on {full['shares']:,.1f}M average shares outstanding (the release prints no diluted figure)"
                                   + f"; one-off test on this release: €{tot_:,.0f}M of listed items before tax against €{ni:,.0f}M of net income"
                                   + (" from continuing operations" if cont else "") + ": kept")}
        pr["_full"] = full
    F["prints"].append(pr)
NEWP = {x["quarter"]: x for x in F["prints"]}
FULL = {y: NEWP[f"Q4 {y}"].pop("_full") for y in range(2021, 2026)}
for y in (2022, 2023, 2025):                     # the quarters add up to the year of the Q4 release (2021 and 2024 are restated in it)
    for k, f in (("rev", "sales"), ("gp", "gp"), ("pretax", "pretax")):
        tot_ = sum(NEWP[f"Q{i} {y}"]["raw"][f"{k}_m"] for i in range(1, 5))
        assert abs(tot_ - FULL[y][f]) <= 4, (y, k, tot_, FULL[y][f])
for k, f in (("rev", "sales"), ("gp", "gp"), ("pretax", "pretax")):      # 2024 as 2025's releases restate it, against the FY2024 20-F
    tot_ = sum(NEWP[f"Q{i} 2025"]["raw"][f"{k}_prior_m"] for i in range(1, 5))
    assert abs(tot_ - ST[2024][2024][f]) <= 4, (k, tot_)

# ══════════════════════════════════════════════════════════════════
# 4. Guides (business EPS: shown, no field; sales: words, but for one figure), dividends, the EUROAPI distribution
# ══════════════════════════════════════════════════════════════════
CER = " (constant exchange rates)"
N = r"(\(\d\)|\d)?"
LOWDD = rf"strong (rebound in business EPS|business EPS rebound) with growth at a low double-digit percentage at CER \(before share buyback\)"
G = [("Q4 2021", 2022, rf"expects 2022 business EPS{N} to grow low double-digit{N} at CER", "low double digit"),
     ("Q1 2022", 2022, rf"expects 2022 business EPS{N} to grow low double-digit{N} at CER", "low double digit"),
     ("Q2 2022", 2022, rf"now expects 2022 business EPS{N} to grow approximately 15%{N} at CER", "about +15%"),
     ("Q3 2022", 2022, rf"now expects 2022 business EPS{N} to grow approximately 16%{N} at CER", "about +16%"),
     ("Q4 2022", 2023, rf"expects 2023 business EPS{N} to grow low single digit{N} at CER", "low single digit"),
     ("Q1 2023", 2023, rf"expects 2023 business EPS{N} to grow low single digit{N} at CER", "low single digit"),
     ("Q2 2023", 2023, rf"now expects 2023 business EPS{N} to grow mid single-digit{N} at CER", "mid single digit"),
     ("Q3 2023", 2023, rf"expects 2023 business EPS{N} to grow mid single-digit{N} at CER", "mid single digit"),
     ("Q4 2023", 2024, rf"expects 2024 business EPS{N} to remain roughly stable excluding the impact of an expected effective tax rate increase to 21% and decrease low single-digit{N} at CER including the higher expected tax rate",
      "a low single-digit decrease, roughly stable before a higher tax rate"),
     ("Q1 2024", 2024, rf"expects 2024 business EPS{N} to remain roughly stable excluding the impact of an expected effective tax rate increase to 21% and decrease low single-digit{N} at CER including the higher expected tax rate",
      "a low single-digit decrease, roughly stable before a higher tax rate"),
     ("Q2 2024", 2024, rf"2024 business EPS{N} to be stable at CER{N}, an upgrade from a low single-digit percentage decrease previously", "stable"),
     ("Q3 2024", 2024, rf"the 2024 business EPS{N} guidance was upgraded to growth of at least a low single-digit percentage at CER{N}", "at least low single digit"),
     ("Q4 2024", 2025, LOWDD, "low double digit, before share buybacks"), ("Q1 2025", 2025, LOWDD, "low double digit, before share buybacks"),
     ("Q2 2025", 2025, LOWDD, "low double digit, before share buybacks"), ("Q3 2025", 2025, LOWDD, "low double digit, before share buybacks"),
     ("Q4 2025", 2026, r"Business EPS at CER is expected to grow slightly faster than sales \(before share buyback\)", "slightly faster than sales, before share buybacks"),
     ("Q1 2026", 2026, r"Business EPS at CER is expected to grow slightly faster than sales \(before share buyback\)", "slightly faster than sales, before share buybacks"),
     ("Q2 2026", 2026, r"Business EPS at CER is expected to grow slightly faster than sales", "slightly faster than sales"),
     ("Q3 2026", 2026, r"Business EPS at CER is expected to grow by a mid-teens percentage", "mid-teens")]
assert [g[0] for g in G] == QS
# net sales: guided from the Q4 2024 release, in words (no figure, the UNP 2016 rule) but for 'around 10%' in the Q2 2026 release; the Q3 2026
# release replaces that figure by words, so it no longer holds (the 3M 2020 rule: a new guide in words, not a restated range)
SALES = {"Q4 2024": (r"In 2025, sales are anticipated to grow by a mid-to-high single-digit percentage at CER", "words"),
         "Q1 2025": (r"In 2025, sales are anticipated to grow by a mid-to-high single-digit percentage at CER", "words"),
         "Q2 2025": (r"In 2025, sales are anticipated to grow by a high single-digit percentage at CER", "words"),
         "Q3 2025": (r"In 2025, sales are anticipated to grow by a high single-digit percentage at CER", "words"),
         "Q4 2025": (r"In 2026, sales are expected to grow by a high single-digit percentage at CER", "words"),
         "Q1 2026": (r"In 2026, sales are expected to grow by a high single-digit percentage at CER", "words"),
         "Q2 2026": (r"In 2026, sales are now expected to grow by around 10% at CER", [10.0, 10.0]),
         "Q3 2026": (r"2026 guidance is upgraded: sales are expected to grow by a low-teens percentage at CER", "replaced")}
for q in QS:
    assert (q in SALES) == bool(re.search(r"sales are (now )?(anticipated|expected) to grow by", ntext(P[q]))), (q, "a sales guide?")
for q, fy, rx, short in G:
    x = {"fy": fy, "published": PUB[q], "source": SID[q], "doc": f"{q} release", "adj_growth": short + CER,
         "adj_quote": sentence(P[q], rx).group(0), "measure": "business EPS",
         "excludes": "amortization and impairment of intangible assets and restructuring costs"}
    if q in SALES:
        s = sentence(P[q], SALES[q][0]).group(0)
        x.update({"sales_growth": SALES[q][1], "sales_quote": s} if isinstance(SALES[q][1], list) else {"sales_words": s})
        if SALES[q][1] == "replaced":
            x["sales_withdrawn"] = True
    F["guides"].append(x)
for q, fy, amt, rx in (("Q4 2021", 2021, 3.33, "proposes annual dividend of €"), ("Q4 2022", 2022, 3.56, "proposes annual dividend of €"),
                       ("Q4 2023", 2023, 3.76, "proposes annual dividend of €"), ("Q4 2024", 2024, 3.92, "proposes a dividend of €"),
                       ("Q4 2025", 2025, 4.12, "Proposed dividend of €")):
    s = sentence(P[q], rx + f"{amt:.2f}".replace(".", r"\.")).group(0)
    F["dividends"].append({"published": PUB[q], "source": SID[q], "annual": amt, "note": f"the FY{fy} dividend the Board proposes ({q} release: '{s}')"})
    assert amt == next(v for v in F["history_vintages"] if v["fy_label"] == f"FY{fy % 100:02d}")["dividend_annual"], (q, "the 20-F's dividend")

# the distribution of EUROAPI shares (ex-date 2022-05-06): a distribution, not a split (the MRK Organon encoding)
EX = "2022-05-06"
plan = path("0001193125-22-093331", "EX-99.1")
quote(plan, "The admission to trading of the EUROAPI shares and the ex-date (détachement) of the Distribution will occur at 9.00 am (CET) on May 6, 2022")
dq = quote(P["AGM 2022"], "an additional dividend in kind in the form of an allocation of EUROAPI shares, at a ratio of one (1) EUROAPI share per twenty-three (23) Sanofi shares held")
assert PUB["AGM 2022"] < EX and EX in DAYS
F["distributions"].append({
    "published": EX, "effective": EX, "yahoo_factor": 1.005463, "source": SID["AGM 2022"], "kind": "distribution in kind",
    "note": (f"the distribution of EUROAPI shares, detached with the €3.33 cash dividend on {EX}: '{dq}' ({SID['AGM 2022']}); it is not a split, so the closes "
             "before that day stay as traded, EUROAPI included, and no per-share fact is restated")})

# ── the closes as traded against the filings: no 20-F of the range prints a price table, but each employee offer states a price 20% under the
# average of 20 opening prices, from 2022-05-09 on: after the distribution Yahoo's prices are the prices as traded ──
Q0 = _c["indicators"]["quote"][0]
OPENS = {DAY(t): Q0["open"][i] * retro_tool.split_factor(_c, DAY(t)) for i, t in enumerate(_c["timestamp"]) if Q0["open"][i] is not None}
OFFERS = [("0001193125-22-169162", "80.21€", "from May 9 to June 3, 2022", "2022-05-09", "2022-06-03"),
          ("0001193125-23-159555", "79,58€", "from May 3 to May 30th, 2023", "2023-05-03", "2023-05-30"),
          ("0001193125-24-158972", "72.87€", "from May 2 to May 29, 2024", "2024-05-02", "2024-05-29"),
          ("0001193125-25-136654", "€72.97", "from May 7 to June 3, 2025", "2025-05-07", "2025-06-03"),
          ("0001193125-26-268874", "€59.87", "from May 6 to June 2, 2026", "2026-05-06", "2026-06-02")]
offers = {}
for acc, price, words, a_, b_ in OFFERS:
    hit = [f for f in sorted(glob.glob(os.path.join(D, "other", acc, "EX-99.*__*.rows.txt"))) if "20 opening prices of Sanofi shares " + words in ntext(f)]
    assert len(hit) == 1, (acc, hit)
    quote(hit[0], f"at a subscription price of {price}")
    quote(hit[0], f"the average of the 20 opening prices of Sanofi shares {words}")
    o_ = [v for d, v in OPENS.items() if a_ <= d <= b_]
    want = float(price.strip("€").replace(",", "."))
    offers[a_[:4]] = {"filing": acc, "price": want, "from_yahoo": round(0.8 * sum(o_) / len(o_), 3), "days": len(o_)}
print("offers", offers, file=sys.stderr)
assert all(abs(v["price"] - v["from_yahoo"]) < 0.02 for v in offers.values()), offers
F["price_basis_2022_2026"] = {"sources": [], "yearly_high_low": {},
                              "note": ("no 20-F of the range prints a price table; each year's employee offer (6-K) states a price 20% under the average of the 20 opening "
                                       "prices of a stated period in May and June, and Yahoo's opening prices give it to a cent or two, the first period starting the "
                                       "trading day after the EUROAPI ex-date; asserted by gen_snw_2022.py, never read by a model"),
                              "employee_offers": offers}
docs = {k: F.pop(k) for k in ("_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021")}
F = {**docs, "_doc_2022_2026": ("Sanofi (Euronext Paris: SAN) 2022-2026, appended by retro/generators/snw/gen_snw_2022.py from the 20-F and 6-K "
                                "filings of CIK 1121404 (retro/README.md, 'SNW 2022-2026'). Method r2. Do not edit by hand."), **F}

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
with open(os.path.join(D, "checklist_snw_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", n, "strings")
