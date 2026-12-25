#!/usr/bin/env python3
"""Extend retro/facts/MDT.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_mdt_2014.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own
filing; the row or sentence goes to the verbatim checklist; every rate, margin and change is computed. Only Medtronic plc files now:

    python3 retro/tools/edgar.py index 1613103 <dir>/plc
    python3 retro/tools/edgar.py fetch 1613103 <dir>/plc --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A

    python3 -I retro/generators/mdt/gen_mdt_2018.py <dir> [--check]    # -> retro/facts/MDT.json, <dir>/checklist_mdt_2018.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_mdt_2018.json

The script loads the sheet on disk, drops everything published after 2017-12-31 and requires the rest to be the sheet of gen_mdt_2014.py, by
its digest. --check compares instead of writing. What the range reads and decides is in retro/README.md, "MDT 2018-2021".
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("filings")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2017-12-31", "2021-12-31"
CIK = 1613103
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "plc", "allrows.json")))}
chart = retro_tool.chart("MDT")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
OUT = os.path.join(REPO, "retro", "facts", "MDT.json")
BASE_SHA = "d4c44a0e964e36e99fce80a82838400a0e4275c0aac68000b4d9c1cd8a2a1a6a"      # the 2008-2017 sheet of gen_mdt_2014.py, without its _doc


# ── the 2008-2017 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events"):
        b[k] = [x for x in b[k] if x.get("published", "") <= START]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, "the 2008-2017 facts differ from gen_mdt_2014.py's sheet"
SOURCES = {}


def path(acc, pat):
    """The converted rows of an HTML exhibit, or the plain text of an exhibit filed as text."""
    hits = glob.glob(os.path.join(SP, "plc", "*", acc, pat + "*.rows.txt")) or glob.glob(os.path.join(SP, "plc", "*", acc, pat + "*"))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:160])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[,$%\s)]", "", t)
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    return -float(t[1:]) if t.startswith("(") else float(t)


NUM = re.compile(r"\(?\$?\s*\(?-?\d[\d,]*\.?\d*\s*\)?%?|\(?\$?\s*\(?\.\d+\)?%?|—|–|--")


def cells(line, plain):
    """[label, number text, ...] of a table row: '|' cells of a converted row (footnote marks dropped), or the columns of a text table."""
    if plain:
        m = re.match(r"^\s*(.*?)(?:\.{2,}|\s{2,}|\s(?=\$))\s*(.*)$", line)
        if not m:
            return [line.strip()]
        return [m.group(1).strip()] + [x.group(0) for x in NUM.finditer(m.group(2).replace("*", ""))]
    out = [c.strip() for c in line.split("|")]
    out = [out[0]] + [c for c in out[1:] if c and not re.fullmatch(r"\)?%?\s*(\([a-z0-9]\))?\s*", c)]
    return out


def row(p, label, anchor=None, after=None, n=None, pct=True):
    """The first row at or after the line matching `anchor` (then `after`) whose label matches and whose other cells are numbers."""
    plain = not p.endswith(".rows.txt")
    lines, i = text(p)[1], 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cs = cells(lines[k], plain)
        if len(cs) > 1 and re.fullmatch(label, cs[0]) and all(re.fullmatch(r"[\s$(),.\d%—–-]+", c) for c in cs[1:]) and (not n or len(cs) - 1 >= n) and \
                (pct or "%" not in lines[k]):
            CHECK.setdefault(p, []).append(lines[k].strip())
            return [num(c) for c in cs[1:]], re.sub(r"\s+", " ", lines[k].strip())
    raise AssertionError((p, label, anchor, after))


def pub(acc):
    """The date a filing counts from: EDGAR's acceptance time in ET; at or after 16:00, the next trading day; a filing for which EDGAR
    gives a date only counts from that day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only)"
    if t.hour >= 16:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert day <= CUT
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert day > START
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Medtronic plc {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
growth = lambda a, b: pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)        # over a year-ago loss's absolute value (the CAT rule)
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"

# ── the filings, numbered by date ────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q3 FY18": "0001613103-18-000005", "Q4 FY18": "0001613103-18-000020", "Q1 FY19": "0001613103-18-000028", "Q2 FY19": "0001613103-18-000039",
       "Q3 FY19": "0001613103-19-000008", "Q4 FY19": "0001613103-19-000023", "Q1 FY20": "0001613103-19-000032", "Q2 FY20": "0001613103-19-000053",
       "Q3 FY20": "0001613103-20-000002", "Q4 FY20": "0001613103-20-000018", "Q1 FY21": "0001613103-20-000026", "Q2 FY21": "0001613103-20-000047",
       "Q3 FY21": "0001613103-21-000005", "Q4 FY21": "0001613103-21-000020", "Q1 FY22": "0001613103-21-000037", "Q2 FY22": "0001613103-21-000058"}
TK = {2018: "0001613103-18-000024", 2019: "0001613103-19-000028", 2020: "0001613103-20-000021", 2021: "0001613103-21-000027"}
TQ, COVID = "0001613103-19-000038", "0001613103-20-000010"       # the 10-Q of Q1 FY20 (dividend) and the 8-K with the release of 2020-04-21
QS = list(REL)
SOLD = QS[:3]                                                    # releases whose year-ago base leaves out the businesses sold to Cardinal Health
IDS = {acc: f"MD{72 + i}" for i, acc in enumerate(sorted([*REL.values(), *TK.values(), TQ, COVID], key=lambda a: ROWS[a][1]))}
RP, SID = {}, {}
SAYS = {"Q4 FY20": "; no outlook given; the dividend", "Q4 FY21": "; the outlook; the dividend", "Q1 FY19": "; the outlook; the dividend declared",
        **{q: "; no outlook given" for q in ("Q1 FY21", "Q2 FY21", "Q3 FY21")}}
for q, acc in REL.items():
    RP[q] = path(acc, "EX-99__" if q == "Q2 FY20" else "EX-99.1")
    SID[q] = src(IDS[acc], acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99.1",
                 f"{q} print: net sales, cost, currency effect, cardiac rhythm revenue, diluted EPS as reported only (the company's own figure also leaves out "
                 "amortization)" + SAYS.get(q, "; the outlook"))
K10 = {}
for y, acc in TK.items():
    K10[y] = path(acc, "10-K__")
    SID[y] = src(IDS[acc], acc, f"FY{y} 10-K", f"history vintage fiscal {y}")
SID["TQ"] = src(IDS[TQ], TQ, "10-Q for Q1 FY20", "the dividend of the quarter")
SID["COVID"] = src(IDS[COVID], COVID, "8-K (Item 7.01): release of April 21, 2020, exhibit 99.1", "the effect of COVID-19 on sales, in words (display only)")
SOURCES = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
pub_of = lambda sid: SOURCES[sid]["published"]

# the company's figure leaves out amortization in every release, as since the Q4 FY15 release
for q in QS:
    am = [l for l in text(RP[q])[1] if re.match(r"Amortization of intangible assets", l) and len(cells(l, False)) >= 4 and re.search(r"\| \(?\d\.\d\d( \||$)", l)]
    assert am, q
    CHECK.setdefault(RP[q], []).append(am[0])


def company_figure(q):
    """The company's figure for the quarter, amortization out: display only."""
    x = [l for l in text(RP[q])[1] if re.match(r"Non-GAAP \| \d", l)][0]
    CHECK.setdefault(RP[q], []).append(x)
    v = [float(t) for t in re.findall(r"(?<![\d.,])\d\.\d\d(?!\d)", x)]
    assert v, (q, x)
    return v[0]


# the one-off test (method r2) on each year at reported EPS: the listed items but amortization, after tax, against net income
ONEOFF = {}
for y, q, hd in ((2018, "Q4 FY18", "April 27, 2018"), (2019, "Q4 FY19", "April 26, 2019"), (2020, "Q4 FY20", "April 24, 2020"), (2021, "Q4 FY21", "April 30, 2021")):
    L = text(RP[q])[1]
    i = next(k for k, l in enumerate(L) if l.strip() == f"Fiscal year ended {hd}")
    j = next(k for k in range(i, len(L)) if re.match(r"Non-GAAP \|", L[k]))
    ni = {}
    for l in L[i + 2:j + 1]:
        c = [x.strip() for x in l.split(" | ")]
        if len(c) > 6:
            ni[re.sub(r" \(\d+\)$", "", c[0])] = num(c[7])                   # net income attributable to Medtronic, the seventh column
            CHECK.setdefault(RP[q], []).append(l.strip())
    assert L[i + 1].split(" | ")[7].lower() == "net income attributable to medtronic", L[i + 1]
    am = ni.pop("Amortization of intangible assets")
    g, a = ni.pop("GAAP"), ni.pop("Non-GAAP")
    assert abs(g + am + sum(ni.values()) - a) <= 3, (y, g, am, ni, a)
    up, down = sum(x for x in ni.values() if x > 0), -sum(x for x in ni.values() if x < 0)
    assert up < g and down < g / 2, (y, up, down, g)                          # charges under the year's net income, gains under half of it
    ONEOFF[y] = (g, up, down, am)

# ── statements, share counts, cash flows, business lines ─────────────────────────────────────────────────────────────────────


def years_of(y):
    """The five-year table of the FY2018-FY2020 10-Ks; the FY2021 10-K has none, so its three-year statement of income."""
    n = 5 if y < 2021 else 3
    out, anchor = {y - k: {} for k in range(n)}, r"^Operating Results" if y < 2021 else r"^Consolidated Statements of Income$"
    for key, lab in (("sales", r"Net sales"), ("cost", r"Cost of products sold"), ("pretax", r"Income before income taxes"),
                     ("tax", r"Income tax (provision|\(benefit\) provision|provision \(benefit\))"),
                     ("eps", r"Diluted (- Net income attributable to Medtronic|earnings per share)")):
        v, _ = row(K10[y], lab, anchor, n=n)
        assert len(v) == n, (y, key, v)
        for k, x in enumerate(v):
            out[y - k][key] = x
    return out


I6 = {y: years_of(y) for y in TK}
SH = {}
for y in TK:
    v, _ = row(K10[y], r"Diluted weighted average shares outstanding", r"^Consolidated Statements of Income$", n=3)
    assert len(v) == 3 and all(1300 < x < 1500 for x in v), (y, v)
    SH[y] = {y - k: x for k, x in enumerate(v)}
RGR = "Respiratory, Gastrointestinal, & Renal"
LINES = {2018: ["Cardiac Rhythm & Heart Failure", "Coronary & Structural Heart", "Aortic & Peripheral Vascular", "Surgical Innovations", RGR, "Spine", "Brain Therapies",
                "Specialty Therapies", "Pain Therapies", "Diabetes Group"],
         2021: ["Cardiac Rhythm & Heart Failure", "Structural Heart & Aortic", "Coronary & Peripheral Vascular", "Surgical Innovations", RGR,
                "Cranial & Spinal Technologies", "Specialty Therapies", "Neuromodulation", "Diabetes"]}
LINES[2019] = LINES[2020] = [s if s != "Aortic & Peripheral Vascular" else "Aortic, Peripheral & Venous" for s in LINES[2018]]
NAMES = {"Diabetes Group": "Diabetes", "Cardiac Rhythm & Heart Failure": "Cardiac Rhythm"}


def lines(y):
    out = []
    for s in LINES[y]:
        l = next(l for l in text(K10[y])[1] if re.match(re.escape(s) + r"(\(1\))? \| \d", l))
        CHECK.setdefault(K10[y], []).append(l.strip())
        v = [num(c) for c in l.split(" | ")[1:3]]
        out.append([NAMES.get(s, s), round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in out) - I6[y][y]["sales"] / 1000) < 0.0025, (y, out)
    return out


# ── the history vintages: four 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────
WHY = {y: "Medtronic plc, headquartered in Dublin, Ireland, is among the world's largest medical technology, services, and solutions companies - alleviating pain, restoring "
          "health, and extending life for millions of people around the world." for y in (2018, 2019, 2020)}
WHY[2021] = "Medtronic plc, headquartered in Dublin, Ireland, is among the world's largest medical technology, services, and solutions companies."
RISK = {2018: "We have experienced, and may continue to experience, decreasing prices for our goods and services due to pricing pressure from managed care organizations and other "
              "third-party payers"}
RISK[2019] = RISK[2018]
RISK[2020] = RISK[2021] = RISK[2018].replace("prices for our", "prices for certain of our")
DEAL = {2018: ("the 10-K names a completed sale", "On July 29, 2017, we completed the divestiture of our Patient Care, Deep Vein Thrombosis, and Nutritional Insufficiency businesses."),
        2019: ("the 10-K names a purchase in surgical robotics", "On December 18, 2018, the Company's Restorative Therapies Group acquired Mazor Robotics (Mazor), a pioneer in the "
               "field of robotic guidance systems."),
        2020: ("the 10-K names the pandemic", "In addition, some people are avoiding seeking treatment for non-COVID-19 emergency procedures, resulting in an impact to those emergent "
               "product lines."),
        2021: ("the 10-K names a product withdrawn", "On June 3, 2021, the Company announced the decision to stop the distribution and sale of the Medtronic HVAD System")}
CENTS = {2018: ("46.0", "43.0"), 2019: ("50.0", "46.0"), 2020: ("54.0", "50.0"), 2021: ("58.0", "54.0")}
BUYN = {2018: ("25", "43"), 2019: ("31", "25"), 2020: ("12", "31"), 2021: ("4", "12")}
LINE = {y: "Medical technology: cardiac and vascular, minimally invasive, restorative and diabetes devices and supplies" for y in (2018, 2019, 2020)}
LINE[2021] = "Medical technology: cardiovascular, medical surgical, neuroscience and diabetes devices and supplies"
TAIL = "Cardiac rhythm devices are {} of the four {};\n  the bear needs them and the surgical, spinal and vascular lines to slow at once."
TAILS = {2018: TAIL.format("the largest line", "groups"), 2019: TAIL.format("the largest line", "groups"),
         2020: TAIL.format("the second-largest line", "groups"), 2021: TAIL.format("the largest line", "portfolios")}
ENDS = {2018: "2018-04-27", 2019: "2019-04-26", 2020: "2020-04-24", 2021: "2021-04-30"}
WRIT = {2018: "April 27, 2018", 2019: "April 26, 2019", 2020: "April 24, 2020", 2021: "April 30, 2021"}
quote(K10[2021], "Fiscal year 2021 was a 53-week year")
CLIMATE = "Concern over climate change could result in new legal or regulatory requirements designed to mitigate the effects of climate change on the environment"
V17 = BASE["history_vintages"][-1]
assert V17["fy_label"] == "FY17" and V17["source"] == "MD69"
EPSV = {int(y): (v, V17["eps_sources"][y], V17["eps_published"][y]) for y, v in V17["eps_normalized"].items()}
QOF = {2009: "Q4 FY10", 2010: "Q4 FY11", 2011: "Q4 FY12", 2012: "Q4 FY13", 2013: "Q4 FY14", 2014: "Q4 FY14"}


TAX18 = (f"; FY18 holds a net tax charge of $1,907 million, which the Q4 FY18 release says '{quote(RP['Q4 FY18'], 'primarily relates to the impact of U.S. tax reform')}', less than "
         "the year's net income of $3,104 million")


def normal(fy):
    """The basis note of one vintage, in words that stop at the vintage's year."""
    parts = []
    for y in range(fy - 9, 2015):
        rep = f" (${I6[fy][y]['eps']:.2f} as reported in the FY{fy} 10-K)" if y in I6[fy] else ""
        parts.append(f"{F(y)} ${EPSV[y][0]:.2f} the {QOF[y]} release{rep}")
    return ("diluted EPS at the company's figure without the charges and gains each filing lists (special, restructuring, certain litigation, acquisition-related "
            "and in-process research and development items) and without the non-cash interest that the standard adopted in fiscal 2010 adds on convertible debt: "
            + "; ".join(parts) + "; " + ", ".join(f"{F(y)} ${EPSV[y][0]:.2f}" for y in range(2015, fy + 1)) +
            " as reported, charges in, because from the Q4 FY15 release on the company's own figure also leaves out the amortization of intangible assets, which recurs "
            "(a seam between FY14 and FY15, as published)" +
            TAX18)


def raw_row(p, label, anchor):
    """Every cell of a converted row as a number. Not cells(): a value such as "(7)" is no footnote mark, and "(2 | )%" is one value."""
    lines_ = text(p)[1]
    i = next(k for k, l in enumerate(lines_) if re.search(anchor, l))
    l = next(l for l in lines_[i:] if re.match(label + r" \| [\d(—]", l))
    CHECK.setdefault(p, []).append(l.strip())
    return [num(c) for c in l.split(" | ")[1:] if not re.fullmatch(r"\s*\)?%?\s*", c)], re.sub(r"\s+", " ", l.strip())


WW = r"^WORLD ?WIDE REVENUE"
# Q4 releases' constant-currency growth of the year: (the year-ago base, the year at last year's rates, the year)
CCY = {}
for y in TK:
    v, _ = raw_row(RP[f"Q4 {F(y)}"], r"TOTAL", WW)
    t = v[7:] if y == 2020 else v[6:]                                        # an organic column follows each half in fiscal 2020
    if y <= 2019:                                                            # reported, prior, growth, currency, prior without the sold businesses, growth
        cur, cb, cc, g = t[0], t[4], t[0] - t[3], t[5]
    else:                                                                    # reported, prior, growth, currency, year at constant currency, growth
        cur, cb, cc, g = t[0], t[1], t[4], t[5]
        assert cc == cur - t[3], (y, t)
    assert cur == I6[y][y]["sales"] and t[1] == I6[y][y - 1]["sales"] and abs((cc / cb - 1) * 100 - g) < 0.51, (y, v)
    CCY[y] = (cb, cc, cur)
assert CCY[2019][0] == 29403

VINT = []
REV = {int(y): (v, {2008: "MD41", 2009: "MD47", 2010: "MD52", 2011: "MD58", 2012: "MD64"}.get(int(y), "MD69")) for y, v in V17["revenue_usd_b"].items()}
SRC_OF = {v["published"]: k for k, v in BASE["sources"].items() if "10-K" in v["title"]}
SHARES = {int(y): (v, V17["shares_published"][y], SRC_OF[V17["shares_published"][y]]) for y, v in V17["diluted_shares_m"].items()}
OLDREP = {int(y): v for y, v in V17["eps_reported"].items()}
OLDEND = {**{int(y): v for y, v in V17["fiscal_year_ends"].items()}, **ENDS}
THEME = r"\bcloud|e-commerce|ecommerce|electronic commerce|online retail|streaming|cable television|fossil|electric vehicle|electric car|crypto|bitcoin|blockchain|digital currenc"
for fy in TK:
    s, yrs, p = SID[fy], range(fy - 9, fy + 1), K10[fy]
    for y in I6[fy]:                                                         # as reported, from the latest 10-K that prints the year
        if y >= 2015:
            EPSV[y] = (I6[fy][y]["eps"], s, pub_of(s))
        assert abs(OLDREP.get(y, I6[fy][y]["eps"]) - I6[fy][y]["eps"]) < 1e-9, (fy, y, "a year's reported EPS is restated")
        assert y not in REV or REV[y][0] == round(I6[fy][y]["sales"] / 1000, 4), (fy, y, "a year's net sales are restated")
        REV[y], OLDREP[y] = (round(I6[fy][y]["sales"] / 1000, 4), s), I6[fy][y]["eps"]
    for y, x in SH[fy].items():
        SHARES[y] = (x, pub_of(s), s)
    cur, prev = I6[fy][fy], I6[fy][fy - 1]
    for k in (WHY[fy], RISK[fy]):
        quote(p, k)
    quote(p, f"{WRIT[fy]} (fiscal year {fy})")
    dq = quote(p, f"Ordinary cash dividends declared and paid totaled {CENTS[fy][0]} cents per share for each quarter of fiscal year {fy}")
    quote(p, f"During fiscal years {fy} and {fy - 1}, we repurchased a total of {BUYN[fy][0]} million and {BUYN[fy][1]} million shares")
    t = text(p)[0].lower()
    assert "cyclical" not in t and not re.search(THEME, t), fy
    assert ("climate change" in t) == ("greenhouse" in t) == (fy == 2021), fy
    quote(p, "Ordinary shares, par value $0.0001 per share | " + ("" if fy == 2018 else "MDT | ") + "New York Stock Exchange" + (", Inc." if fy < 2020 else ""))
    ocf, _ = row(p, r"Net cash provided by operating activities")
    cap, _ = row(p, r"Additions to property, plant, and equipment", r"^Net cash provided by operating activities")
    ocf, cap = ocf[0], -cap[0]
    assert ocf > 3000 and 300 < cap < 1500, (fy, ocf, cap)
    ids = {EPSV[y][1] for y in yrs} | {REV[y][1] for y in yrs} | {SHARES[y][2] for y in yrs} | {s, SID[f"Q4 {F(fy)}"]}
    notes = {"ECOMMERCE": "nor electronic commerce", "STREAMING": "nor streaming",
             "ENERGY_TRANSITION": "nor climate change" if fy < 2021 else "and has climate change only in risk factors on natural disasters, water, rules and costs: '" + CLIMATE + "'"}
    if fy >= 2019:
        notes["EV"] = "nor electric vehicles" if fy < 2021 else "nor does it name electric vehicles"
    if fy >= 2020:
        notes["CRYPTO"] = "nor cryptocurrency"
    if fy == 2021:
        quote(p, CLIMATE)
    g = lines(fy)
    top = [x[0] for x in sorted(g, key=lambda x: -x[1])]
    assert top.index("Cardiac Rhythm") == (1 if fy == 2020 else 0), (fy, top)
    VINT.append({
        "fy_label": F(fy), "published": pub_of(s), "source": s, "sources": sorted(ids, key=lambda x: int(x[2:])),
        "company": "Medtronic plc", "exchange": "NYSE", "business_line": LINE[fy],
        "eps_normalized": {str(y): EPSV[y][0] for y in yrs}, "eps_reported": {str(y): OLDREP[y] for y in yrs},
        "eps_published": {str(y): EPSV[y][2] for y in yrs}, "eps_sources": {str(y): EPSV[y][1] for y in yrs},
        "revenue_usd_b": {str(y): REV[y][0] for y in yrs},
        "diluted_shares_m": {str(y): SHARES[y][0] for y in yrs}, "shares_published": {str(y): SHARES[y][1] for y in yrs},
        "fiscal_year_ends": {str(y): OLDEND[y] for y in yrs}, "normalization": normal(fy),
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of products sold, on net sales, as reported ({s})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4),
        "tax_note": f"{F(fy)} {'tax benefit' if cur['tax'] < 0 else 'provision'} on income before income taxes ({s})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]), "prev_fy_cc_growth": pct1(*CCY[fy][:2]),
        "prev_fy_cc_note": f"{F(fy)} constant-currency growth of the total revenue line of the Q4 {F(fy)} release" +
                           (", the sold businesses out of the year before" if fy < 2020 else ""),
        "dividend_annual": round(float(CENTS[fy][0]) * 4 / 100, 4), "dividend_note": f"four times the quarterly rate of fiscal {fy}: '{dq}' ({s})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": f"{BUYN[fy][0]} million shares repurchased in fiscal {fy}", "groups": g, "groups_basis": f"FY{fy} net sales by division",
        "why": f"'{WHY[fy]}' ({s}); {DEAL[fy][0]}: '{quote(p, DEAL[fy][1]).rstrip('.')}'; the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur "
               f"in the FY{fy} 10-K.",
        "cloud_note": f"the FY{fy} 10-K does not name cloud computing", "theme_notes": notes, "pe_window_start": None, "key_tail": TAILS[fy],
        "one_off_test": dict(zip(("net_income_m", "listed_charges_m", "listed_gains_m", "amortization_m"), ONEOFF[fy]))})

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
TAXQ = quote(RP["Q3 FY18"], "GAAP results included a $2.2 billion net charge primarily related to the U.S. transition tax charge as part of U.S. tax reform")
PANQ = quote(RP["Q4 FY20"], "Medtronic’s results were also consistent with the impact felt across the MedTech industry from deferred procedures as a result of the pandemic")
WEEK21 = quote(RP["Q1 FY21"], "the company estimates that it resulted in a benefit to revenue as stated above and an approximate $0.06 to $0.10 benefit to non-GAAP diluted "
                              "earnings per share (EPS) in the first quarter of this fiscal year")
WEEK21R = quote(RP["Q1 FY21"], "the approximate $360 to $390 million benefit the company received from an extra week compared to the first quarter of fiscal year 2020")
WEEK22 = quote(RP["Q1 FY22"], "Revenue growth rates have not been adjusted for the negative impact of the extra selling week in the first quarter of last fiscal year")
BASEQ = "; constant-currency growth leaves the businesses sold to Cardinal Health out of the year-ago quarter"
EXTRA = {"Q3 FY18": f"; a net loss, on which '{TAXQ}'" + BASEQ, "Q4 FY18": BASEQ, "Q1 FY19": BASEQ,
         "Q2 FY19": "; the year-ago EPS holds the gain on the businesses sold to Cardinal Health",
         "Q3 FY19": "; growth against a year-ago loss is measured on the loss's absolute value",
         "Q4 FY20": f"; '{PANQ}'",
         "Q1 FY21": f"; a quarter of 14 weeks against 13, with '{WEEK21R}', on which '{WEEK21}'",
         "Q4 FY21": "; against the quarter that the pandemic cut",
         "Q1 FY22": f"; 13 weeks against 14: '{WEEK22}'"}
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
ST = r"CONSOLIDATED STATEMENTS? OF INCOME"
PRINTS = []
for q in REL:
    sid, acc, p = SID[q], REL[q], RP[q]
    qn, fy = int(q[1]), 2000 + int(q[5:])
    s, rs = row(p, r"Net sales", ST)
    c, rc = row(p, r"Cost of products sold", ST)
    e, re_ = row(p, r"Diluted (\(loss\) )?earnings (\(loss\) )?per share", ST)
    sh, rsh = row(p, r"Diluted weighted average shares outstanding", ST)
    tot, rcomp = raw_row(p, r"TOTAL", WW)
    crdm, rcrdm = raw_row(p, r"Cardiac Rhythm & Heart Failure", WW)
    assert (tot[0], tot[1]) == (s[0], s[1]), (q, tot, s)
    if q in SOLD:                                                            # reported, prior, growth, currency, prior without the sold businesses, growth
        cb, cc, g = tot[4], s[0] - tot[3], tot[5]
        assert cb < s[1], (q, tot)
    else:                                                                    # reported, prior, growth, currency, quarter at constant currency, growth
        cb, cc, g = s[1], tot[4], tot[5]
        assert cc == s[0] - tot[3], (q, tot)
    assert abs((cc / cb - 1) * 100 - g) < 0.51, (q, tot)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid}
    day, when = pub(acc)
    released = re.search(r"DUBLIN\s*[—–-]+\s*([A-Z][a-z]+\.? \d{1,2}, \d{4})", text(p)[0]).group(1)
    call = re.search(r"webcast today, [A-Z][a-z]+\.? \d+, at (\d(?::\d\d)? a\.m\.) E[SD]T", text(p)[0]).group(1)
    assert "before the open" in when, (q, when)
    n = f"diluted EPS as reported, charges in (the company's ${company_figure(q):.2f} also leaves out the amortization of intangible assets, which recurs)"
    r = {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "comparable_m": cc, "crdm_m": crdm[0], "crdm_prior_m": crdm[1],
         "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": e[0], "eps_reported_prior": e[1], "dil_sh_m": sh[0]}
    if cb != s[1]:
        r["comparable_prior_m"] = cb                                         # the year-ago base of the company's constant-currency growth
    pr.update(published=day, release_time=when, release=f"released {released} before the open (webcast {call} ET)", raw=r,
              rows=[rs, rc, rcomp, rcrdm, re_, rsh], next_print=f"{nxt(q)} print", note=n + EXTRA.get(q, ""))
    if qn == 4:
        pt, rpt = row(p, r"Income before income taxes", ST)
        tx, rtx = row(p, r"Income tax (provision|\(benefit\) provision|provision \(benefit\))", ST)
        x = I6[fy][fy]                                                       # the 10-K that follows agrees with the release
        assert (s[2], c[2], pt[2], tx[2], e[2], sh[2]) == (x["sales"], x["cost"], x["pretax"], x["tax"], x["eps"], SH[fy][fy]), (q, s, x)
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": e[2], "revenue_usd_b": round(s[2] / 1000, 4), "diluted_shares_m": sh[2],
            "gross_margin": margin(c[2], s[2]), "pretax_margin": round(pt[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
            "tax_rate": round(tx[2] / pt[2], 4), "tax_note": f"{F(fy)} {'tax benefit' if tx[2] < 0 else 'provision'} on income before income taxes",
            "sales_growth": pct1(s[3], s[2]), "cc_growth": pct1(*CCY[fy][:2]),
            "normalization_note": f"{F(fy)} ${e[2]:.2f} as reported in the {q} release, charges in, because the company's own figure also leaves out the amortization of "
                                  "intangible assets, which recurs" + (TAX18 if fy == 2018 else ""), "rows": [rpt, rtx, re_]}
    PRINTS.append(pr)
ALL = BASE["prints"] + PRINTS
RECAST = {}
for i, p in enumerate(PRINTS):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=pct1(r.get("comparable_prior_m", r["rev_prior_m"]), r["comparable_m"]),
             crdm_pct=pct1(r["crdm_prior_m"], r["crdm_m"]), gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=growth(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
    o = ALL[len(BASE["prints"]) + i - 4]                         # each year-ago column is that quarter's own release
    assert o["quarter"][:2] == p["quarter"][:2] and o["fy"] == p["fy"] - 1
    for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("crdm_prior_m", "crdm_m"), ("eps_reported_prior", "eps_reported")):
        if r[a] != o["raw"][b]:
            RECAST[p["quarter"], a] = (o["raw"][b], r[a])
# from fiscal 2019 the releases move $3 million a quarter of last year's pension cost into cost of products sold; the release's own column is used
assert RECAST == {(f"Q{k} FY19", "cost_prior_m"): (x, x + 3) for k, x in ((1, 2349), (2, 2120), (3, 2191), (4, 2395))}, RECAST

# ── guides in numbers ────────────────────────────────────────────────────────────────────────────────────────────────────────
FY = lambda y: f"full year {F(y)}"
ORG = "organic revenue growth guidance from a range of {} to {} percent to a range of {} to {} percent"
GD = [("Q3 FY18", 2018, "growth of 9 to 10 percent", "the company continues to expect diluted non-GAAP EPS growth to be in the range of 9 to 10 percent",
       [4, 5], "the company continues to expect comparable, constant currency revenue growth to be in the range of 4 to 5 percent.", FY(2018)),
      ("Q4 FY18", 2019, "$5.10 to $5.15", "the company expects diluted non-GAAP EPS in the range of $5.10 to $5.15",
       [4, 4.5], "In fiscal year 2019, the company expects organic revenue growth to be in the range of 4.0 to 4.5 percent.", FY(2019)),
      ("Q1 FY19", 2019, "$5.10 to $5.15", "the company is maintaining its diluted non-GAAP EPS guidance in the range of $5.10 to $5.15",
       [4.5, 5], ORG.format("4.0", "4.5", "4.5", "5.0"), FY(2019)),
      ("Q2 FY19", 2019, "$5.10 to $5.15", "the company is maintaining its fiscal year 2019 diluted non-GAAP EPS guidance in the range of $5.10 to $5.15",
       [5, 5.5], ORG.format("4.5", "5.0", "5.0", "5.5"), FY(2019)),
      ("Q3 FY19", 2019, "$5.14 to $5.16", "from the prior range of $5.10 to $5.15 to the new range of $5.14 to $5.16",
       [5.25, 5.5], ORG.format("5.0", "5.5", "5.25", "5.5"), FY(2019)),
      ("Q4 FY19", 2020, "$5.44 to $5.50", "In fiscal year 2020, the company expects diluted non-GAAP EPS in the range of $5.44 to $5.50",
       [4, 4], "The company expects revenue growth in its fiscal year 2020 to approximate 4.0 percent on an organic basis.", FY(2020)),
      ("Q1 FY20", 2020, "$5.54 to $5.60", "from the prior range of $5.44 to $5.50 to the new range of $5.54 to $5.60",
       [4, 4], "The company continues to expect revenue growth in its fiscal year 2020 to approximate 4.0 percent on an organic basis.", FY(2020)),
      ("Q2 FY20", 2020, "$5.57 to $5.63", "from the prior range of $5.54 to $5.60 to a new range of $5.57 to $5.63",
       [4, 4], "The company continues to expect revenue growth in its fiscal year 2020 to approximate 4.0 percent on an organic basis", FY(2020)),
      ("Q3 FY20", 2020, "$5.63 to $5.65", "from the prior range of $5.57 to $5.63 to a new range of $5.63 to $5.65",
       [4.5, 4.5], "The company indicated that it is comfortable with current Street consensus calling for fourth quarter organic revenue growth of approximately 4.5 percent and EPS "
                   "of $1.64, excluding any impact from COVID-19.", "fourth quarter of FY20, without any effect of COVID-19"),
      ("COVID", 2020, None, None, None, None, None),
      ("Q4 FY20", 2021, None, None, None, None, None), ("Q1 FY21", 2021, None, None, None, None, None), ("Q2 FY21", 2021, None, None, None, None, None),
      ("Q3 FY21", 2021, None, None, None, None, None),
      ("Q4 FY21", 2022, "$5.60 to $5.75", "In fiscal year 2022, the company expects diluted non-GAAP EPS in the range of $5.60 to $5.75",
       [9, 9], "The company expects revenue growth in its fiscal year 2022 to approximate 9 percent on an organic basis.", FY(2022)),
      ("Q1 FY22", 2022, "$5.65 to $5.75", "from the prior range of $5.60 to $5.75 to the new range of $5.65 to $5.75",
       [9, 9], "The company continues to expect revenue growth in its fiscal year 2022 to approximate 9% on an organic basis.", FY(2022)),
      ("Q2 FY22", 2022, "$5.65 to $5.75", "The company reiterated its fiscal year 2022 diluted non-GAAP EPS guidance range of $5.65 to $5.75",
       [7, 8], "the company now expects fiscal year 2022 revenue growth of 7-8% on an organic basis versus the prior expectation of approximately 9%.", FY(2022))]
RP["COVID"] = path(COVID, "EX-99")
WORDS = {"COVID": "Medtronic continues to expect COVID-19 to negatively affect its fiscal fourth quarter financial results, which ends on April 24, 2020."}
NONE = "Given the uncertainty on near-term financial results caused by the COVID-19 pandemic, the company is not providing formal annual or quarterly financial guidance at this time."
assert not re.search(r"guidance|outlook", text(RP["COVID"])[0], re.I)          # that release neither repeats nor withdraws an outlook
DECK = path(REL["Q4 FY18"], "EX-99.2")
quote(DECK, "REVENUE $29,403M 4.0 – 4.5%")
guides = []
for q, fy, e, eq, r, rq, per in GD:
    p = RP[q]
    g = {"fy": fy, "published": pub_of(SID[q]), "source": SID[q], "doc": "release of April 21, 2020" if q == "COVID" else f"{q} release"}
    if e:                                                              # on a basis that also leaves out amortization: display only (the SYK 2014 rule)
        g.update(eps_guide_amort=e, eps_quote=quote(p, eq))
    if r:
        g.update(rev_guide_cc=r, rev_quote=quote(p, rq), rev_period=per)
        if fy == 2019:
            g.update(rev_base_b=29.403, rev_base_note="fiscal 2018 net sales without the businesses sold to Cardinal Health, the base of that outlook (Q4 FY18 earnings presentation)")
    if q in WORDS:
        g["update_words"] = quote(p, WORDS[q])
    if fy == 2021:
        g["no_guide"] = quote(p, NONE)
    guides.append(g)
assert len(guides) == len(REL) + 1

# ── dividends: the quarter's rate as declared, from the first filing read that states it ─────────────────────────────────────
dividends = []
v, r = row(RP["Q1 FY19"], r"Cash dividends declared per ordinary share")
assert v[0] == 0.50, v
dividends.append({"published": pub_of(SID["Q1 FY19"]), "source": SID["Q1 FY19"], "quarterly": 0.50, "quote": r, "note": "the quarter's dividend, as printed", "fy": 2019})
dividends.append({"published": pub_of(SID["TQ"]), "source": SID["TQ"], "quarterly": 0.54, "quote": quote(path(TQ, "10-Q__"), "Dividends to shareholders ($0.54 per ordinary share)"),
                  "note": "the quarter's dividend, as printed", "fy": 2020})
for q, d, x, y in (("Q4 FY20", "May 20, 2020", 0.58, 2021), ("Q4 FY21", "May 26, 2021", 0.63, 2022)):
    k = (f"on {d}, the Medtronic board of directors approved an increase in Medtronic’s cash dividend for the first quarter of fiscal year {y}, raising the quarterly amount to "
         f"${x:.2f} per ordinary share")
    dividends.append({"published": pub_of(SID[q]), "source": SID[q], "quarterly": x, "quote": quote(RP[q], k), "note": f"declared for the first quarter of fiscal {y}", "fy": y})

facts = {"_doc": "Medtronic plc (NYSE: MDT, CIK 1613103), before 2015-01-27 Medtronic, Inc. (CIK 64670): dated facts for the 2008-2021 retrospective, generated by "
                 "retro/generators/mdt/gen_mdt.py, gen_mdt_2010.py, gen_mdt_2014.py and gen_mdt_2018.py from the company's own filings; every value carries its source and the "
                 "source's publication date (EDGAR acceptance time). Read by retro/build_mdt.py."}
for k, v in BASE.items():
    facts[k] = v
facts["sources"] = {**BASE["sources"], **SOURCES}
for k, v in (("history_vintages", VINT), ("prints", PRINTS), ("guides", guides), ("dividends", dividends)):
    facts[k] = BASE[k] + v
    assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
with open(os.path.join(SP, "checklist_mdt_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{OUT}: {len(SOURCES)} new sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(guides)} guides; checklist {sum(map(len, CHECK.values()))} strings")
print("one-off tests (net income, listed charges, listed gains, amortization; $M after tax):", ONEOFF)
for v in VINT:
    print(v["published"], v["fy_label"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_gross_margin"],
          v["prev_fy_pretax_margin"], v["tax_rate"], v["prev_fy_cc_growth"], sep="\n   ")
for p in PRINTS:
    print({k: p[k] for k in ("quarter", "published", "sales_pct", "cc_pct", "crdm_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release", "note")})
