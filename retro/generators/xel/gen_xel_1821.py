#!/usr/bin/env python3
"""Extend retro/facts/XEL.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_xel.py, gen_xel_1013.py and gen_xel_1417.py: Xcel Energy Inc.'s consolidated figures and per-share data
only (the subsidiaries' own filings and securities never used); each raw figure is read from its own labelled row (the row text is kept
in the fact and written to the verbatim checklist); every rate, margin and change is computed, never typed; every quoted sentence or
table fragment is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 72903 <dir>
    python3 retro/tools/edgar.py fetch 72903 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/xel/gen_xel_1821.py --filings <dir> --facts-in <the 2008-2017 sheet> [--out retro/facts/XEL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_xel_1821.json

(The 2008-2017 sheet is retro/facts/XEL.json at 8a51385f78, or gen_xel.py, gen_xel_1013.py and gen_xel_1417.py rerun on their own
downloads.) From the Q4 2017 release and the FY2017 10-K the company prints whole millions of dollars and shares (thousands before): the
prints keep their raw fields in thousands (the printed millions x 1,000), so rates and margins carry the releases' rounding. What the
batch reads and decides is in retro/README.md, "XEL 2018-2021". Later ranges append the same way (a gen_xel_2226.py reading this sheet),
keeping every source id and fact written here.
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
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = 72903
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("XEL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "XEL.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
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
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").replace("¢", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(a)' dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def has_row(p, label, start=0):
    try:
        row(p, label, start=start)
        CHECK[p].pop()
        return True
    except (AssertionError, StopIteration):
        return False


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


S = f["sources"]


def src(sid, acc, title, supports):
    assert sid not in old["sources"], sid
    day, when = pub(acc)
    S[sid] = {"published": day, "filed": when, "title": title,
              "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the earnings releases (the prints). Fifteen of the sixteen 8-Ks were accepted after the close (17:41-19:08 ET), so they count from the
# next trading day; the Q3 2019 release (2019-10-24) was accepted before the open and counts from its own day; none counts from a Friday.
# The next print's season is the one the same quarter's release had a year earlier (never the date it later had) ─────────────────────
REL = [("XE67", "0000072903-18-000006", "Q4 2017", 2017, 4, "Feb 7", "Q1 print (late April)"),
       ("XE68", "0000072903-18-000014", "Q1 2018", 2018, 1, "Apr 26", "Q2 print (late July)"),
       ("XE69", "0000072903-18-000039", "Q2 2018", 2018, 2, "Jul 26", "Q3 print (late October)"),
       ("XE70", "0000072903-18-000053", "Q3 2018", 2018, 3, "Oct 25", "Q4 print (late January or early February)"),
       ("XE71", "0000072903-19-000003", "Q4 2018", 2018, 4, "Jan 31", "Q1 print (late April)"),
       ("XE72", "0000072903-19-000014", "Q1 2019", 2019, 1, "Apr 25", "Q2 print (late July)"),
       ("XE73", "0000072903-19-000042", "Q2 2019", 2019, 2, "Aug 1", "Q3 print (late October)"),
       ("XE74", "0000072903-19-000071", "Q3 2019", 2019, 3, "Oct 24", "Q4 print (late January or early February)"),
       ("XE75", "0000072903-20-000006", "Q4 2019", 2019, 4, "Jan 30", "Q1 print (late April)"),
       ("XE76", "0000072903-20-000020", "Q1 2020", 2020, 1, "May 7", "Q2 print (late July or early August)"),
       ("XE77", "0000072903-20-000050", "Q2 2020", 2020, 2, "Jul 30", "Q3 print (late October)"),
       ("XE78", "0000072903-20-000064", "Q3 2020", 2020, 3, "Oct 29", "Q4 print (late January or early February)"),
       ("XE79", "0000072903-21-000006", "Q4 2020", 2020, 4, "Jan 28", "Q1 print (late April or early May)"),
       ("XE80", "0000072903-21-000026", "Q1 2021", 2021, 1, "Apr 29", "Q2 print (late July)"),
       ("XE81", "0000072903-21-000059", "Q2 2021", 2021, 2, "Jul 29", "Q3 print (late October)"),
       ("XE82", "0000072903-21-000081", "Q3 2021", 2021, 3, "Oct 28", "Q4 print (late January)")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Xcel Energy {qtr} earnings release (8-K exhibit 99.01)", f"the {qtr} print")
RP = {r[2]: path(r[1], "EX-99*.rows.txt") for r in REL}
RSID = {r[2]: r[0] for r in REL}
for sid, acc, qtr, fy, qn, rel, nxt in REL:      # the release's own dateline (the date it counts from)
    head = text(RP[qtr])[0][:200].replace(" ", "").replace(".", "").replace("April", "Apr").replace("July", "Jul").replace("October", "Oct")
    assert f"{rel},{S[sid]['published'][:4]}".replace(" ", "") in head, (qtr, rel, head)
    assert dt.date.fromisoformat(S[sid]["published"]).day == int(rel.split()[1]), (qtr, "the dateline is the day it counts from")

TENK = {2017: ("XE83", "0000072903-18-000009"), 2018: ("XE84", "0000072903-19-000010"), 2019: ("XE85", "0000072903-20-000011"),
        2020: ("XE86", "0000072903-21-000012")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"Xcel Energy Inc. FY{fy} 10-K", f"history vintage FY{fy} (selected data, statement of income, cash flows); the 'why'")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}

# ── the company's ongoing EPS (the 2008 decision, year by year on its own Q4 release): 2017's one item is the Tax Act's revaluation of
# deferred taxes; 2018-2020 list none and state GAAP and ongoing earnings as one figure ──
Q17 = quote(RP["Q4 2017"], "Enactment of the Tax Cuts and Jobs Act had a negative impact of $0.05 per share in 2017.")
Q17r = quote(RP["Q4 2017"], "Estimated impact of the TCJA (a) | 0.05 | — | 0.05 | —")
Q17o = quote(RP["Q4 2017"], "an estimated one-time, non-cash, income tax expense of approximately $23 million")
SAME_Q = {2018: quote(RP["Q4 2018"], "today reported 2018 GAAP and ongoing earnings of $1,261 million, or $2.47 per share"),
          2019: quote(RP["Q4 2019"], "today reported 2019 GAAP and ongoing earnings of $1,372 million, or $2.64 per share"),
          2020: quote(RP["Q4 2020"], "today reported 2020 GAAP and ongoing earnings of $1.47 billion, or $2.79 per share")}
ONG_ROW = r"Ongoing diluted EPS"
SAME_ROW = lambda y: r"GAAP and [Oo]ngoing diluted EPS (—|-) " + str(y)
v17, r17, _ = row(RP["Q4 2017"], ONG_ROW)
v18, r18, _ = row(RP["Q4 2018"], ONG_ROW)
GAAP_FY = {2017: 2.25, 2018: 2.47, 2019: 2.64, 2020: 2.79}
ONG_FY = {2017: (v17[2], RSID["Q4 2017"], r17)}
for y, qtr in ((2018, "Q4 2018"), (2019, "Q4 2019"), (2020, "Q4 2020")):
    v_, r_, _ = row(RP[qtr], SAME_ROW(y))
    assert v_[1] == GAAP_FY[y], (y, v_)
    ONG_FY[y] = (v_[1], RSID[qtr], r_)
assert ONG_FY[2017][0] == 2.30 and v18[2:] == [2.47, 2.30]
ONG_NOTE = {
    2017: (f"2017 the company's ongoing $2.30 (GAAP $2.25), its one item '{Q17r}', the revaluation of deferred taxes at the Tax Cuts and Jobs "
           f"Act's lower rate: '{Q17}' ('{Q17o}')"),
    **{y: f"{y} GAAP {usd(GAAP_FY[y])}, equal to the ongoing figure (the Q4 {y} release: '{SAME_Q[y]}')" for y in SAME_Q}}

# ── the 10-K's words ──
WHY_HOLD = {2017: ("Xcel Energy Inc. is a public utility holding company. Xcel Energy’s operations included the activity of four utility "
                   "subsidiaries that serve electric and natural gas customers in eight states."),
            2018: ("Xcel Energy Inc. is a public utility holding company. Xcel Energy’s operations include the activity of four utility "
                   "subsidiaries that serve electric and natural gas customers in eight states."),
            2019: ("Xcel Energy is a major U.S. regulated electric and natural gas delivery company headquartered in Minneapolis, Minnesota "
                   "(incorporated in Minnesota in 1909). The Company serves customers in eight mid-western and western states, including "
                   "portions of Colorado, Michigan, Minnesota, New Mexico, North Dakota, South Dakota, Texas and Wisconsin."),
            2020: ("Xcel Energy (the “Company”) is a major U.S. regulated electric and natural gas delivery company headquartered in "
                   "Minneapolis, Minnesota (incorporated in Minnesota in 1909). Xcel Energy serves customers in eight mid-western and western "
                   "states, including portions of Colorado, Michigan, Minnesota, New Mexico, North Dakota, South Dakota, Texas and Wisconsin.")}
WHY_SEASON = "Our operating results may fluctuate on a seasonal and quarterly basis and can be adversely affected by milder weather."
MOVED = ("Xcel Energy Inc.’s common stock was listed on the New York Stock Exchange (NYSE) in 2017, but moved to the Nasdaq Global Select "
         "Market (Nasdaq) in 2018. The trading symbol is XEL.")
LISTING = {2017: MOVED, 2018: MOVED, 2019: MOVED,
           2020: "Xcel Energy Inc.’s common stock is listed on the Nasdaq Global Select Market (Nasdaq). The trading symbol is XEL."}
CLIMATE = ("We are subject to physical and financial risks associated with climate change and other weather, natural disaster and resource "
           "depletion impacts.")
CLOUD_NEW = "Extreme weather variations, windchill and cloud cover may not be reflected in weather-normalized estimates."
CLOUD_WORDS = {2017: "Extreme weather variations, windchill and cloud cover may not be reflected in weather-normalized and actual growth "
                     "(decline) estimates.", 2018: CLOUD_NEW, 2019: CLOUD_NEW, 2020: CLOUD_NEW}
BUSINESS = old["history_vintages"][-1]["business_line"]
THEME_WORDS = {"ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail"),
               "STREAMING": ("streaming", "cord-cutting", "cord cutting"), "OFFSHORE": ("offshore", "off-shore"),
               "CRYPTO": ("crypto", "bitcoin", "blockchain", "digital currenc")}
EV_WORDS = "develop nation-leading electric vehicle solutions for our customers"     # the same words in both 10-Ks
# the exact quarterly rate each 10-K announces weeks before the first release that reports it (the releases round $0.405 and $0.4575)
DIV_10K = {2017: (0.38, "In February 2018, Xcel Energy announced a quarterly dividend of $0.38 per share"),
           2018: (0.405, "In February 2019, Xcel Energy announced a quarterly dividend of $0.405 per share"),
           2019: (0.43, "In February 2020, Xcel Energy announced a quarterly dividend of $0.43 per share"),
           2020: (0.4575, "In February 2021, Xcel Energy announced a quarterly dividend of $0.4575 per share")}


def theme_reads(fy, p, low):
    """Each theme live while the vintage is in force, read on its own 10-K (the 2014-2017 encoding): EV (from 2020-01-01) from the FY2018
    vintage, CRYPTO (from 2020-10-21) from the FY2019 vintage; the climate risk factor quoted (text only)."""
    for k, ws in THEME_WORDS.items():
        assert not any(w in low for w in ws), (fy, k, "a theme's words are in the 10-K: read them first")
    assert not re.search(r"refiner(y|ies)|\bcoal reserves\b|\boil reserves\b|proved reserves|natural gas reserves|"
                         r"\bcoal mines? (owned|operated)", low), fy
    r = {"CLOUD": (f"out of scope: its scope names on-premise IT, and the FY{fy} 10-K's only 'cloud' words are 'cloud cover' in a weather note "
                   f"('{quote(p, CLOUD_WORDS[fy])}')"),
         "ECOMMERCE": (f"out of scope: its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no "
                       "e-commerce words"),
         "STREAMING": f"out of scope: its scope names linear TV and pay-TV, and the FY{fy} 10-K contains no streaming words",
         "ENERGY_TRANSITION": (f"out of scope: its scope names oil, gas and coal reserves and refining, and the FY{fy} 10-K names no reserves, "
                               "mine or refinery of the company's own (it buys the coal and natural gas its plants and customers use); its "
                               f"risk factor '{quote(p, CLIMATE)}' is a cost and weather risk of its own utilities (text only)")}
    ev = bool(re.search(r"electric vehicle|\bevs\b", low))
    assert ev == (fy >= 2019), (fy, "electric vehicle words: read them first")
    if fy >= 2018:
        r["EV"] = ("out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY"
                   + (f"{fy} 10-K's electric vehicle words are its own customer programs ('{quote(p, EV_WORDS)}'), a use of the power it sells"
                      if ev else f"{fy} 10-K contains no electric vehicle words"))
    if fy >= 2019:
        r["CRYPTO"] = (f"out of scope: its scope names payments networks, banks, exchanges and remittance, and the FY{fy} 10-K contains no "
                       "crypto, blockchain or digital currency words")
    return r


def selected(fy):
    """Item 6 (five years, latest first, millions of dollars): revenues, net income, diluted EPS and the dividends declared (diluted shares
    in the FY2017 10-K only, asserted equal to the statement's)."""
    p = D[fy]
    lines = text(p)[1]
    k0 = max(k for k, l in enumerate(lines) if re.search(r"^Item 6 — Selected Financial Data$", l, re.I))
    k7 = next(k for k in range(k0, len(lines)) if re.match(r"Item 7 ", lines[k], re.I))
    assert any("Millions of Dollars, Millions of Shares" in l for l in lines[k0:k7]), (fy, "the table's unit")
    assert not any("continuing operations" in l.lower() for l in lines[k0:k7]), (fy, "a continuing-operations line: encode it")
    out, rows_ = {}, {}
    for key, lab, aft in (("rev", r"Operating revenues", None), ("ni", r"Net income", None),
                          ("eps", *((r"Diluted", r"^GAAP EPS:$") if fy == 2017 else (r"Diluted earnings per common share", None))),
                          ("dps", r"Dividends declared per common share", None)):
        v_, r_, k = row(p, lab, start=k0, after=aft, n=5)
        assert k < k7, (fy, key)
        out[key], rows_[key] = v_, r_
    return out, rows_


def statement(fy):
    """The consolidated statements of income (three years, latest first, whole millions) and of cash flows."""
    p = D[fy]
    lines = text(p)[1]
    kt = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues") and len(cells_of(l)) == 4)
    ks = max(k for k in range(kt) if re.match(r"^Operating revenues$", lines[k]))
    assert any("(amounts in millions, except per share data)" in lines[k] for k in range(ks - 6, ks)), (fy, "the statement's unit")
    out, rows_ = {}, []
    for key, lab, aft in (("el", r"Electric", None), ("gas", r"Natural gas", None), ("oth", r"Other", None),
                          ("rev", r"Total operating revenues", None), ("oi", r"Operating income", None),
                          ("pti", r"Income before income taxes", None), ("tax", r"Income taxes|Income tax \(benefit\) expense", None),
                          ("ni", r"Net income", None), ("sh", r"Diluted", r"^Weighted average common shares outstanding:$"),
                          ("eps", r"Diluted", r"^Earnings per average common share:$")):
        v_, r_, k = row(p, lab, start=ks, after=aft, n=3)
        assert k < ks + 45, (fy, key)
        out[key] = v_
        rows_.append(r_)
    kc = next(k for k in range(ks, len(lines)) if re.match(r"^Operating activities$", lines[k]))
    for key, lab in (("ocf", r"Net cash provided by operating activities"), ("capex", r"(Utility c|C)apital/construction expenditures"),
                     ("divp", r"Dividends paid")):
        v_, r_, _ = row(p, lab, start=kc, n=3)
        out[key] = v_
        rows_.append(r_)
    assert out["el"][0] + out["gas"][0] + out["oth"][0] == out["rev"][0], (fy, "the revenue lines sum")
    assert abs(out["pti"][0] - out["tax"][0] - out["ni"][0]) <= 1, (fy, "pre-tax income less taxes")
    return out, rows_


money_m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


def vintage(fy, prev):
    sid = TENK[fy][0]
    p = D[fy]
    sel, srows = selected(fy)
    s, strows = statement(fy)
    assert s["rev"] == sel["rev"][:3] and s["ni"] == sel["ni"][:3] and s["eps"] == sel["eps"][:3], (fy, "the statement equals the selected data")
    if fy == 2017:
        v_, _, _ = row(p, r"Diluted", start=next(k for k, l in enumerate(text(p)[1]) if l.startswith("(Millions of Dollars, Millions of Shares")),
                       after=r"^Weighted average common shares outstanding:$", n=5)
        assert v_[:3] == s["sh"], (fy, "the statement's diluted shares equal the selected data's")
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical: decide the kind first")
    clouds = re.findall(r".{0,12}cloud.{0,6}", text(p)[0], re.I)
    assert clouds and all("cloud cover" in c for c in clouds), (fy, "a 'cloud' that is not the weather", clouds)
    why_hold, why_season = quote(p, WHY_HOLD[fy]), quote(p, WHY_SEASON)
    quote(p, LISTING[fy])
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    for i, y in enumerate(range(fy, fy - 5, -1)):
        k = str(y)
        assert k not in prev["eps_gaap"] or prev["eps_gaap"][k] == sel["eps"][i], (fy, y, "a restated EPS: encode it")
        eg[k] = sel["eps"][i]
        assert k not in prev["revenue_usd_b"] or abs(prev["revenue_usd_b"][k] - sel["rev"][i] / 1000) < 0.0015, \
            (fy, y, "a restated revenue: encode it")          # the FY2016 10-K rounds 2015's 11,024.5 up, the later ones down
        rv_[k], rs_[k] = sel["rev"][i] / 1000, sid
        if i < 3:       # the statement's three years (the FY2018-FY2020 selected data print no share count)
            assert k not in prev["diluted_shares_m"] or abs(prev["diluted_shares_m"][k] - s["sh"][i]) <= 0.5, (fy, y, "restated shares")
            sh_[k], ss_[k] = s["sh"][i], sid
        if y in ONG_FY:
            en[k], es[k] = ONG_FY[y][0], ONG_FY[y][1]
            assert sel["eps"][i] == GAAP_FY[y], (fy, y)
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    tests = {y: t for y, t in prev["one_off_tests"].items() if y in keep}
    for y in range(2017, fy + 1):
        tests[str(y)] = ONG_NOTE[y] + (": the company's figure, which excludes only a one-off (the ACN rule); the item, five cents a share, comes "
                                       "nowhere near the one-off tests" if y == 2017 else ": no item, kept at GAAP")
    reads = theme_reads(fy, p, low)
    rate, dq = DIV_10K[fy]
    quote(p, dq)
    earlier = old["history_vintages"][-1]["one_off_tests"]
    NOTES = {2013: "2013 the company's ongoing $1.95 (GAAP $1.91)", 2014: "2014 GAAP $2.03", 2015: "2015 the company's ongoing $2.09 (GAAP $1.94)",
             2016: "2016 GAAP $2.21"}
    for y, t in NOTES.items():         # the 2014-2017 decisions, restated from the sheet
        assert earlier[str(y)].startswith(t), (y, earlier[str(y)][:80])
        assert en.get(str(y)) in (None, float(re.search(r"\$([\d.]+\d)", t).group(1))), y
    v = {"published": S[sid]["published"],
         "sources": [sid] + sorted({s_ for y in keep for s_ in (es[y], rs_[y], ss_[y]) if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Xcel Energy Inc.", "exchange": "Nasdaq", "symbol": "XEL", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(en.items())), "eps_gaap": dict(sorted(eg.items())), "eps_sources": dict(sorted(es.items())),
         "eps_first_excluded": {},
         "one_off_tests": dict(sorted(tests.items())),
         "revenue_usd_b": dict(sorted(rv_.items())), "revenue_sources": dict(sorted(rs_.items())),
         "diluted_shares_m": dict(sorted(sh_.items())), "shares_sources": dict(sorted(ss_.items())),
         "shares_note": ("average common and potentially dilutive shares, millions (each year from the latest filing that reports it: whole "
                         "millions " + ("in the FY2017 10-K)" if fy == 2017 else f"in the FY2017-FY{fy} 10-Ks)")),
         "normalization": ("diluted EPS from continuing operations, each year from the latest filing that reports it (from the FY2013 10-K the "
                           "selected data print EPS on net income, no business being discontinued); "
                           + f"{fy - 9}-2012 the company's figures as decided in 2008-2013; " * (fy - 9 <= 2011)
                           + "; ".join(t for y, t in NOTES.items() if y >= fy - 9) + "; "
                           + "; ".join(t for y, t in sorted(ONG_NOTE.items()) if y <= fy)
                           + "; no year's listed one-offs come near the one-off tests"),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income {money_m(s['oi'][0])} / operating revenues {money_m(s['rev'][0])} "
                                    "(the statement of income)"),
         "check_pretax_margin": mg(s["pti"][0], s["rev"][0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes {money_m(s['pti'][0])} / operating revenues {money_m(s['rev'][0])}",
         "tax_rate": round(s["tax"][0] / s["pti"][0], 4),
         "tax_note": (f"FY{fy % 100:02d} income taxes {money_m(s['tax'][0])} / pre-tax income {money_m(s['pti'][0])}"
                      + (" (a benefit)" if s["tax"][0] < 0 else "")),
         "prev_fy_sales_growth": round((sel["rev"][0] / sel["rev"][1] - 1) * 100 + 0.0, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((s["ocf"][0] + s["capex"][0]) / 1e3, 2),
         "fcf_note": (f"net cash provided by operating activities {money_m(s['ocf'][0])} less "
                      + ("utility " if fy < 2020 else "") + f"capital/construction expenditures {money_m(-s['capex'][0])}"),
         "cash_return_text": f"dividends paid {money_m(-s['divp'][0])} in {fy} (${sel['dps'][0]:.2f} a share declared)",
         "dividend_annual": sel["dps"][0],
         "dividend_note": f"${sel['dps'][0]:.2f} a share declared in {fy} (the selected data)",
         "groups": [["Electric utility", round(s["el"][0] / 1e3, 4), g1(s["el"][1], s["el"][0])],
                    ["Natural gas utility", round(s["gas"][0] / 1e3, 4), g1(s["gas"][1], s["gas"][0])],
                    ["Nonregulated and other", round(s["oth"][0] / 1e3, 4), g1(s["oth"][1], s["oth"][0])]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": "An electric and natural gas utility holding company (rate-regulated utilities in eight states)",
         "why": (f"'{why_hold}' '{why_season}' (the FY{fy} 10-K's own words; no FY2006-FY{fy} 10-K uses the word cyclical, so DURABLE)"),
         "cloud_reading": (f"the FY{fy} 10-K contains no 'offshore', and its only 'cloud' words are 'cloud cover' in a weather note "
                           f"('{CLOUD_WORDS[fy]}')"),
         "theme_reads": reads,
         "rows": [srows[k] for k in ("rev", "ni", "eps", "dps")] + strows}
    return v


V = []
prev = old["history_vintages"][-1]
for fy in (2017, 2018, 2019, 2020):
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [2.30, 2.47, 2.64, 2.79]
f["history_vintages"] += V


# ── the prints ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def income(p):
    """The quarter's columns (current, year-ago) and, in a Q4 release, the years: whole millions; no discontinued operations (asserted),
    so continuing income is net income."""
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues"))
    assert any("(amounts in millions, except per share data)" in lines[k] for k in range(ks - 10, ks)), (p, "the statement's unit")
    ke = next(k for k in range(ks, len(lines)) if lines[k].startswith("Earnings per average common share"))
    assert ke < ks + 40 and not any("discontinued" in lines[k].lower() or "continuing" in lines[k].lower() for k in range(ks, ke + 4)), p
    rv, rrv, _ = row(p, r"Total operating revenues", start=ks)
    oi, roi, _ = row(p, r"Operating income", start=ks)
    pt, rpt, kp = row(p, r"Income before income taxes", start=ks)
    ic, ric, _ = row(p, r"Net income", start=kp + 1)
    sh, rsh, k1 = row(p, r"Diluted", start=ks, after=r"^Weighted average common shares outstanding:?$")
    eg, reg, k2 = row(p, r"Diluted", start=ke)
    assert k1 < ke < k2 < ke + 4, (p, "the per-share block")
    return {"rev": rv, "oi": oi, "pti": pt, "ic": ic, "sh": sh, "eps": eg}, \
        {"revenue": rrv, "op_income": roi, "pretax": rpt, "continuing": ric, "shares": rsh, "eps": reg}


def retail_sales(p):
    """Total retail electric sales growth, actual, for the quarter: the first sales growth table ('Three Months Ended', 'Actual'), the
    Xcel Energy column located by the table's own header."""
    lines = text(p)[1]
    i = next(i for i, l in enumerate(lines) if l.startswith("Total retail electric sales"))
    k0 = max(k for k in range(i) if re.match(r"^Sales( Growth \(Decline\))? — ", lines[k]))
    block = lines[k0:i]
    assert len(block) == 6 and block[1].startswith("Three Months Ended") and block[3] in ("Actual", "Actual (a)"), (p, block)
    head = cells_of(block[2])
    vals, r_, _ = row(p, r"Total retail electric sales", start=k0)
    assert len(head) == len(vals) == 5 and head[-1] == "Xcel Energy", (p, head)
    return vals[4], r_, "the Xcel Energy column"


def derive(r):
    return {"sales_b": round(r["rev_k"] / 1e6, 4), "sales_pct": g1(r["rev_prior_k"], r["rev_k"]),
            "opm": mg(r["oi_k"], r["rev_k"]), "opm_bp": round((mg(r["oi_k"], r["rev_k"]) - mg(r["oi_prior_k"], r["rev_prior_k"])) * 100, 1),
            "nm": mg(r["ic_k"], r["rev_k"]), "nm_bp": round((mg(r["ic_k"], r["rev_k"]) - mg(r["ic_prior_k"], r["rev_prior_k"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g1(r["eps_q_prior"], r["eps_q"]),
            "diluted_shares_m": round(r["dil_sh_k"] / 1000, 3)}


PRINTS, DIV = [], []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = RP[qtr]
    x, rows = income(p)
    ks = next(k for k, l in enumerate(text(p)[1]) if l.startswith("Total operating revenues"))
    dv, rdv, _ = row(p, r"Cash dividends declared per common share", start=ks)
    rse, rrs, col = retail_sales(p)
    if qtr in ("Q4 2017", "Q4 2018"):   # the ETR rule, as decided in 2008: ongoing where the release reconciles both quarters
        og, reps, _ = row(p, ONG_ROW)
        eps = og[:2]
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} ongoing, diluted (the release's reconciliation, whose one item is the Tax Cuts and Jobs Act's "
                    f"revaluation; GAAP {usd(x['eps'][0])} vs {usd(x['eps'][1])} on net income)")
    else:
        eps, reps = x["eps"][:2], rows["eps"]
        a_, _, _ = row(p, SAME_ROW(fy))
        b_, _, _ = row(p, SAME_ROW(fy - 1))
        assert [a_[0], b_[0]] == eps, (qtr, a_, b_, eps, "GAAP and ongoing alike in both quarters")
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} diluted, on net income (the release's GAAP figures, with no reconciling item in either "
                    "quarter; no business is discontinued)")
    K = lambda v: v * 1000.0
    raw = {"rev_k": K(x["rev"][0]), "rev_prior_k": K(x["rev"][1]), "oi_k": K(x["oi"][0]), "oi_prior_k": K(x["oi"][1]), "pti_k": K(x["pti"][0]),
           "pti_prior_k": K(x["pti"][1]), "ic_k": K(x["ic"][0]), "ic_prior_k": K(x["ic"][1]), "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_k": K(x["sh"][0]), "dps_q": dv[0]}
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": S[sid]["published"], "source": sid, "release": rel,
          "release_time": S[sid]["filed"], "raw": raw, "rows": {**rows, "eps": reps, "dividend": rdv, "retail_sales": rrs},
          **derive(raw), "rse_pct": rse,
          "sales_note": (f"operating revenues {money_m(x['rev'][0])} vs {money_m(x['rev'][1])}, operating income {money_m(x['oi'][0])} vs "
                         f"{money_m(x['oi'][1])}, net income (no discontinued operations) {money_m(x['ic'][0])} vs {money_m(x['ic'][1])} (the "
                         "release's income statement, in whole millions)"),
          "rse_note": f"total retail electric sales {rse:+.1f}% (actual, the release's sales growth table, {col})",
          "eps_note": eps_note, "next_print": nxt, "source_title": S[sid]["title"]}
    assert ("before the open" if qtr == "Q3 2019" else "after the close") in pr["release_time"], (qtr, "release timing")
    assert dt.date.fromisoformat(pr["published"]).weekday() != 4, (qtr, "a Friday")
    if qn == 4:
        assert x["eps"][2] == GAAP_FY[fy], (qtr, "the year's GAAP EPS")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ONG_FY[fy][0], "eps_gaap": x["eps"][2],
                           "revenue_usd_b": x["rev"][2] / 1e3, "diluted_shares_m": x["sh"][2],
                           "sales_growth": round((x["rev"][2] / x["rev"][3] - 1) * 100 + 0.0, 1),
                           "normalization_note": (f"{ONG_NOTE[fy]}, operating revenues {money_m(x['rev'][2])} and {x['sh'][2]:.0f} million diluted "
                                                  f"shares from the {qtr} release until the 10-K")}
    PRINTS.append(pr)
    # the dividend: the release's own rate, at the exact rate its last 10-K announced where the release rounds it to the cent
    rate = max((v_ for v_ in DIV_10K.items() if S[TENK[v_[0]][0]]["published"] <= S[sid]["published"]), default=None)
    q_, note = dv[0], f"${dv[0]:.4g} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's cash dividends declared per common share"
    if rate and dv[0] != rate[1][0]:
        q_ = rate[1][0]
        assert round(q_ * 100 + 1e-9) == round(dv[0] * 100) or abs(q_ - dv[0]) <= 0.00501, (qtr, dv[0], q_)
        note = (f"${q_:.4g} a quarter, ${q_ * 4:.2f} a year: the {qtr} release's cash dividends declared per common share (printed ${dv[0]:.2f}), at "
                f"the exact rate of the FY{rate[0]} 10-K ('{rate[1][1]}')")
    DIV.append({"published": S[sid]["published"], "quarterly": q_, "source": sid, "note": note})
assert [d["quarterly"] for d in DIV] == [0.36] + [0.38] * 4 + [0.405] * 4 + [0.43] * 4 + [0.4575] * 3
f["prints"] += PRINTS
f["dividends"] += DIV

# ── EPS guides: every range is 'GAAP and ongoing' (the releases' own guidance notes); the filing that first states each range, its raise or
# narrowing, and the Q4 release that reaffirms it once the year is current ──
GUIDE = [("Q4 2017", 2018, [2.37, 2.47], "Xcel Energy reaffirms 2018 GAAP and ongoing earnings guidance of $2.37 to $2.47 per share."),
         ("Q2 2018", 2018, [2.41, 2.51], "Xcel Energy revised upward its 2018 guidance range to $2.41 to $2.51 per share from its previous 2018 "
                                         "guidance range of $2.37 to $2.47 per share."),
         ("Q3 2018", 2018, [2.45, 2.49], "Xcel Energy narrows its 2018 EPS guidance range to $2.45 to $2.49 from previous EPS guidance of $2.41 "
                                         "to $2.51."),
         ("Q3 2018", 2019, [2.55, 2.65], "Xcel Energy initiates 2019 EPS guidance of $2.55 to $2.65."),
         ("Q4 2018", 2019, [2.55, 2.65], "Xcel Energy reaffirms 2019 earnings guidance of $2.55 to $2.65 per share."),
         ("Q3 2019", 2019, [2.60, 2.65], "Xcel Energy narrows its 2019 EPS guidance range to $2.60 to $2.65 from $2.55 to $2.65."),
         ("Q3 2019", 2020, [2.73, 2.83], "Xcel Energy initiates 2020 EPS guidance of $2.73 to $2.83."),
         ("Q4 2019", 2020, [2.73, 2.83], "Xcel Energy reaffirms 2020 EPS earnings guidance of $2.73 to $2.83 per share."),
         ("Q3 2020", 2020, [2.75, 2.81], "Xcel Energy narrows its 2020 EPS guidance range to $2.75 to $2.81 from $2.73 to $2.83 per share."),
         ("Q3 2020", 2021, [2.90, 3.00], "Xcel Energy initiates 2021 EPS guidance of $2.90 to $3.00."),
         ("Q4 2020", 2021, [2.90, 3.00], "Xcel Energy reaffirms 2021 EPS earnings guidance of $2.90 to $3.00 per share."),
         ("Q3 2021", 2021, [2.94, 2.98], "Xcel Energy narrows its 2021 EPS earnings guidance range to $2.94 to $2.98 from $2.90 to $3.00."),
         ("Q3 2021", 2022, [3.10, 3.20], "Xcel Energy initiates 2022 EPS earnings guidance of $3.10 to $3.20.")]
for qtr, gfy, rng, q_ in GUIDE:
    assert "%.2f to $%.2f" % tuple(rng) in q_, (qtr, gfy)
    f["eps_guides"].append({"fy": gfy, "published": S[RSID[qtr]]["published"], "source": RSID[qtr], "doc": f"{qtr} release", "eps_guide": rng,
                            "quote": quote(RP[qtr], q_)})
assert f["eps_guides"] == sorted(f["eps_guides"], key=lambda g: (g["published"], g["fy"]))
# the quarters whose release reaffirms a range already in force, words only (not encoded, as in 2008-2017); 2020's through COVID-19
for qtr, q_ in (("Q1 2018", "Xcel Energy reaffirms 2018 GAAP and ongoing earnings guidance of $2.37 to $2.47 per share."),
                ("Q1 2019", "Xcel Energy reaffirms 2019 earnings guidance of $2.55 to $2.65."),
                ("Q2 2019", "Xcel Energy reaffirms 2019 earnings guidance of $2.55 to $2.65 per share."),
                ("Q1 2020", "Xcel Energy reaffirms 2020 EPS earnings guidance of $2.73 to $2.83 per share, which assumes"),
                ("Q2 2020", "Xcel Energy reaffirms 2020 EPS earnings guidance of $2.73 to $2.83 per share, which assumes"),
                ("Q1 2021", "Xcel Energy reaffirms 2021 EPS earnings guidance of $2.90 to $3.00."),
                ("Q2 2021", "Xcel Energy reaffirms 2021 EPS earnings guidance of $2.90 to $3.00.")):
    quote(RP[qtr], q_)

f["_doc"] = ("Point-in-time fact sheet for XEL retrospectives (retro/build_xel.py): Xcel Energy Inc. (NYSE: XEL to 2017, Nasdaq: XEL from "
             "2018-01-02). Generated by retro/generators/xel/gen_xel.py (2008-2009), gen_xel_1013.py (2010-2013), gen_xel_1417.py (2014-2017) "
             "and gen_xel_1821.py (2018-2021) from the company's filings; do not edit by hand. Every value carries its source and the source's "
             "publication date (EDGAR's acceptance time, ET).")
SAME = ("sources", "history_vintages", "prints", "eps_guides", "dividends", "_doc")
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert f[k][:len(old[k])] == old[k], k
assert all(f["sources"][k] == v for k, v in old["sources"].items())
assert {k: v for k, v in f.items() if k not in SAME} == {k: v for k, v in old.items() if k not in SAME}

out = A.out or os.path.join(REPO, "retro", "facts", "XEL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_xel_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(S)} sources (+{len(S) - len(old['sources'])}), {len(V)} vintages, {len(PRINTS)} prints, "
      f"{len(GUIDE)} guides, {len(DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["opm_bp"], p_["nm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["rse_pct"],
          p_["raw"]["dps_q"], p_.get("fy_actual", {}).get("eps_normalized", ""))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["fcf_b"], v["diluted_shares_m"])
