#!/usr/bin/env python3
"""Extend retro/facts/AWK.json with 2014-2017 (retro/README.md, "AWK 2014-2017"), from American Water Works Company, Inc.'s own filings.

Reads the sheet gen_awk.py and gen_awk_1013.py wrote (2008-2013) and asserts every earlier fact unchanged (the FANG, TRGP, PYPL, MRNA, DOW
and AWK 2010-2013 pattern), then appends, from the filings accepted from 2014-01-01 to 2017-12-31:
  - the FY2013-FY2016 10-K vintages: Item 6's five years (operating revenues, income from continuing operations and its diluted EPS; the
    goodwill impairment charges and operating income while Item 6 prints them) with the statements of operations' three years
    (operation and maintenance, operating income, interest, pre-tax income, the provision, diluted shares); a year Item 6 prints but
    the statements do not carries its diluted shares from the latest earlier vintage that prints them; from the FY2014 10-K the years
    are restated to continuing operations without Terratec (the Class B biosolids business sold in November 2014), as published, and
    from the FY2015 10-K the figures are in millions (rounded figures replacing the exact ones, as published); each 10-K's own words for
    durability and for every live theme (`theme_reads`);
  - the 16 earnings releases (Q4 2013 to Q3 2017) as prints, each figure read from its own statement of operations by label, the
    year-ago quarter as the release shows it (the Q4 ones with their full year until the 10-K: `fy_actual`); the Q3 2015 print from the
    8-K/A of the next morning, which corrects only the quarter's year captions;
  - the company's EPS excluding only listed one-offs, where a filing prints it per share (the ACN rule, as decided in 2008): FY2013 $2.20
    without the debt tender offer charge (then $2.21 on the Terratec basis), FY2014 $2.43 without the Freedom Industries chemical spill
    costs, FY2016 $2.84 without the Freedom Industries settlement; FY2015 is GAAP (no item);
  - the EPS guides: every numeric range for a fiscal year in a release or guidance 8-K (field), and the words that restate one (no field);
  - the dividends, each rate from the first filing that states it as declared or raised (the Q1 releases);
  - the non-earnings 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/awk/gen_awk_1417.py --filings <dir> [--checklist <dir>/checklist_awk_1417.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_awk_1417.json

<dir> is an edgar.py folder with the 2014-2017 filings:
    edgar.py index 1410636 <dir>
    edgar.py fetch 1410636 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A
    edgar.py fetch 1410636 <dir> --from 2014-05-01 --to 2014-05-31 --forms 10-Q
Extending it (2018 on): a gen_awk_1821.py that reads this sheet, asserts every earlier fact unchanged and appends the later filings; the
8-K of 2018-01-02 (the Tax Cuts and Jobs Act, Items 2.02 and 7.01), the 8-K of 2018-01-16, the FY2017 10-K and the Q4 2017 release
(both 2018-02-20, after the close) come first; the FY2018 range of the 8-K of 2017-12-11 ($3.22-3.32) is already on the sheet.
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
_ap.add_argument("--filings", required=True)
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "AWK.json"))
_ap.add_argument("--out", help="fact sheet to write (default: --sheet)")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1410636
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}

with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
EARLIER = {k: json.dumps(v, sort_keys=True) for k, v in facts.items()}
assert max(p["published"] for p in facts["prints"]) <= "2013-12-31", "the sheet already holds later prints"
assert "theme_reads_note" not in facts, "the sheet already holds the 2014-2017 batch"
SOURCES = dict(facts["sources"])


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
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def quote_acc(acc, s):
    """Quote a sentence from whichever converted document of the filing holds it (the first, in file order)."""
    for p in sorted(glob.glob(os.path.join(SP, "*", acc, "*.rows.txt"))):
        if norm(s) in norm(" ".join(lines(p))):
            return quote(p, s)
    raise AssertionError((acc, s[:120]))


def absent(p, word):
    """Assert a word is nowhere in a filing (a reading that rests on its absence)."""
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def row(p, labels, start=0, cols=None, stop=None):
    """The first row from line `start` whose first cell is one of `labels` (exact), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0].replace(" ", "") in [x.replace(" ", "") for x in labels] and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip() and c.strip() != "(a)"]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def has_row(p, labels, start=0, stop=None):
    labels = [labels] if isinstance(labels, str) else labels
    return any(x.split("|")[0].strip().replace(" ", "") in [y.replace(" ", "") for y in labels] and "|" in x
               for x in lines(p)[start:stop])


def first(p, pred, start=0):
    return next(i for i, x in enumerate(lines(p)) if i >= start and pred(x))


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= day <= CUT, (acc, day)
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


def source(sid, acc, p, title, supports):
    assert sid not in SOURCES, sid
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


r2 = lambda x: round(x, 2)
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
EX = "EX-99.1__*.rows.txt"


def unit(p, st):
    """Thousands or millions, from the statement's own heading (the factor to millions)."""
    head = " ".join(lines(p)[st:st + 3]).lower()
    if "in thousands" in head:
        return 1000.0
    assert "in millions" in head, (p, lines(p)[st:st + 3])
    return 1.0


# ── the earnings releases (8-K, Item 2.02, exhibit 99.1) and the guidance 8-Ks, in date order (10-K source ids interleaved) ────────
REL = [  # sid, accession, fy, q (None: not a print), title
    ("AW51", "0001193125-14-070089", 2013, 4, None),
    ("AW53", "0001193125-14-187516", 2014, 1, None),
    ("AW54", "0001193125-14-298226", 2014, 2, None),
    ("AW55", "0001564590-14-005035", 2014, 3, None),
    ("AW56", "0001193125-14-453386", None, None, "American Water announces next year's earnings guidance (8-K of 2014-12-24, Item 7.01, exhibits "
                                                 "99.1 and 99.2: the press release and slides of 2014-12-15)"),
    ("AW57", "0001564590-15-000893", 2014, 4, None),
    ("AW59", "0001564590-15-003442", 2015, 1, None),
    ("AW60", "0001564590-15-006256", 2015, 2, None),
    ("AW61", "0001564590-15-009508", 2015, 3, None),
    ("AW62", "0001193125-15-402615", None, None, "American Water issues next year's earnings guidance, reaffirms the current year's (8-K of "
                                                 "2015-12-14, Item 7.01, exhibits 99.1 and 99.2)"),
    ("AW64", "0001564590-16-013286", 2015, 4, None),
    ("AW65", "0001564590-16-017702", 2016, 1, None),
    ("AW66", "0001564590-16-022389", 2016, 2, None),
    ("AW67", "0001564590-16-027036", 2016, 3, None),
    ("AW68", "0001193125-16-793684", None, None, "American Water announces next year's earnings guidance, reaffirms the current year's (8-K of 2016-12-15, Item 7.01, "
                                                 "exhibits 99.1 and 99.2)"),
    ("AW70", "0001564590-17-001903", 2016, 4, None),
    ("AW71", "0001564590-17-008434", 2017, 1, None),
    ("AW72", "0001564590-17-014971", 2017, 2, None),
    ("AW73", "0001410636-17-000012", 2017, 3, None),
    ("AW74", "0001193125-17-365541", None, None, "American Water announces next year's earnings guidance, affirms the current year's (8-K of 2017-12-11, Item 7.01, "
                                                 "exhibits 99.1 and 99.2)"),
]
QN = ["first", "second", "third", "fourth"]
P = {}
for sid, acc, fy, q, title in REL:
    ex = glob.glob(os.path.join(SP, "eightk", acc, EX))
    p = ex[0] if ex else path(acc, "8-K__*.rows.txt")
    P[sid] = p
    if q:
        source(sid, acc, p, f"American Water {QN[q - 1]} quarter {fy} results (8-K{'/A' if acc == '0001564590-15-009508' else ''}, "
                            "Item 2.02, exhibit 99.1)",
               f"Q{q} {fy} operating revenues, operation and maintenance, operating income, interest, income before income taxes, EPS "
               "and shares (the consolidated statement of operations, the year-ago quarter as the release shows it), the EPS guide, "
               "the dividend")
    else:
        source(sid, acc, p, title, "the EPS guide (a numeric range or words; no revenue or margin guide in numbers)")
SOURCES["AW61"]["title"] += ("; the 8-K/A of the next morning replaces the release of 2015-11-04 after the close, whose only error was "
                             "the quarter's year captions ('2014 | 2013' for '2015 | 2014'), so the print is read from it")

# ── the prints ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
Q_ROWS = {
    "rev": ["Operating revenues"], "om": ["Operation and maintenance"], "imp": ["Impairment charges", "Impairment charge"],
    "oi": ["Operating income"], "int": ["Interest, net"],
    "pti": ["Income from continuing operations before income taxes", "Income before income taxes"],
    "tax": ["Provision for income taxes"],
}
# the company's adjusted diluted EPS, where the release reconciles both quarters and every reconciling line is a listed one-off
ADJ = {"AW57": "Adjusted income from continuing operations per diluted common share",
       "AW59": "Adjusted income from continuing operations per diluted common share",
       "AW64": "Adjusted income from continuing operations per diluted common share",
       "AW67": "Adjusted diluted earnings per share:", "AW70": "Adjusted diluted earnings per share:",
       "AW73": "Adjusted diluted earnings per share (non-GAAP)"}
ONE_OFF_WORDS = ("add:", "less:", "plus", "tax impact", "net adjustment", "freedom industries", "tender offer", "extinguishment", "income tax impact", "net non-gaap adjustment",
                 "non-gaap adjustments", "settlement", "loss on extinguishment")
# the releases whose adjusted figures also remove the weather (recurring): GAAP stands for the print's EPS
WEATHER_ADJ = {"AW54": "After-tax impact of 2013 weather", "AW55": "After-tax impact of weather (mid-point of range)"}


def eps_print(p, st):
    """GAAP diluted EPS from continuing operations (the statement's diluted row, or the first row after its 'Diluted ...' heading)."""
    L = lines(p)
    i = first(p, lambda x: x.startswith("Diluted earnings per"), st)
    lab = L[i].split("|")[0].strip()
    if "|" in L[i]:
        return row(p, lab, i)
    nxt = L[i + 1].split("|")[0].strip()
    assert nxt in ("Income from continuing operations", "Net income attributable to common stockholders"), (p, nxt)
    return row(p, nxt, i + 1)


def adjusted(sid, p, gaap):
    if sid not in ADJ:
        return None
    L = lines(p)
    k = first(p, lambda x: x.startswith(ADJ[sid] + " |") or x == ADJ[sid])
    vals = row(p, ADJ[sid], k)
    if len(vals) == 6:          # the summary table: quarter, year-ago, change, period, year-ago, change
        vals = [vals[0], vals[1], vals[3], vals[4]]
    # the reconciling lines between the GAAP per-share row and the adjusted one: listed one-offs only (asserted)
    j = max(i for i in range(k) if re.match(r"^(Income from continuing operations per diluted common share|Net income attributable to "
                                             r"common stockholders|Diluted earnings per share)", L[i]) and "|" in L[i])
    for x in L[j + 1:k]:
        lab = x.split("|")[0].strip().lower()
        assert "weather" not in lab and (not lab or any(w in lab for w in ONE_OFF_WORDS)), (sid, x)
    assert abs(row(p, L[j].split("|")[0].strip(), j)[0] - gaap[0]) < 1e-9, (sid, "the reconciliation starts from the statement's EPS")
    return vals


prints = []
for sid, acc, fy, q, title in REL:
    if not q:
        continue
    p = P[sid]
    quarter = f"Q{q} {fy}"
    day, filed = published(acc)
    st = first(p, lambda x: x.startswith("Consolidated Statements of Operations") or x.startswith("Consolidated Statements of Income"))
    k = unit(p, st)
    g = {kk: row(p, labs, st) for kk, labs in Q_ROWS.items() if kk != "imp"}
    assert not has_row(p, Q_ROWS["imp"], st, st + 25), (sid, "an impairment line: its encoding first")
    g["imp"] = [0.0] * len(g["rev"])
    gaap = eps_print(p, st)
    ex = adjusted(sid, p, gaap)
    if sid in WEATHER_ADJ:
        assert any(x.startswith(WEATHER_ADJ[sid]) for x in lines(p)), sid
    sh_at = first(p, lambda x: re.match(r"^(Average common shares outstanding|Weighted[- ]average common shares outstanding)", x) is not None, st)
    g["sh"] = row(p, "Diluted", sh_at)
    cash = row(p, "Cash and cash equivalents", st) if any(x.startswith("Cash and cash equivalents |") for x in lines(p)[st:]) else None
    rv, om, im, oi, it, pt = g["rev"], g["om"], g["imp"], g["oi"], g["int"], g["pti"]
    assert len(rv) >= 2 and len(pt) == len(g["tax"]) == len(rv)
    m = lambda v: v / k
    raw = {"rev_m": m(rv[0]), "rev_prior_m": m(rv[1]), "om_m": m(om[0]), "om_prior_m": m(om[1]),
           "imp_m": 0.0, "imp_prior_m": 0.0, "oi_m": m(oi[0]), "oi_prior_m": m(oi[1]),
           "int_m": -m(it[0]), "int_prior_m": -m(it[1]), "pti_m": m(pt[0]), "pti_prior_m": m(pt[1]),
           "eps_q": gaap[0], "eps_q_prior": gaap[1], "eps_x": ex[0] if ex else gaap[0], "eps_x_prior": ex[1] if ex else gaap[1],
           "dil_sh_m": m(g["sh"][0]), "cash_m": m(cash[0]) if cash else None}
    raw = {kk: (round(v, 3) if isinstance(v, float) and not kk.startswith("eps") else v) for kk, v in raw.items()}
    opm = lambda o, i_, r: (o + i_) / r * 100
    om_g, rev_g, int_g = (om[0] / om[1] - 1) * 100, (rv[0] / rv[1] - 1) * 100, (it[0] / it[1] - 1) * 100
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": filed, "raw": raw,
          "sales_b": round(m(rv[0]) / 1000, 4), "sales_pct": pct(rv[1], rv[0]),
          "om_gap_pp": round(om_g - rev_g, 1), "int_gap_pp": round(int_g - rev_g, 1),
          "op_margin_x": r2(opm(oi[0], im[0], rv[0])),
          "op_margin_x_bp": round((opm(oi[0], im[0], rv[0]) - opm(oi[1], im[1], rv[1])) * 100, 1),
          "pretax_margin_x": r2(opm(pt[0], im[0], rv[0])),
          "pretax_margin_x_bp": round((opm(pt[0], im[0], rv[0]) - opm(pt[1], im[1], rv[1])) * 100, 1),
          "eps_basis": ("the company's adjusted diluted EPS from continuing operations, excluding only listed one-offs (its "
                        "reconciliation)" if ex and ex[:2] != gaap[:2] else
                        "GAAP diluted EPS from continuing operations (the release's statement; no listed one-off in either quarter, or an "
                        "adjusted figure that also removes the weather)"),
          "next_print": ""}
    if q == 4:      # the Q4 release's full year (the twelve-month columns) until the 10-K
        assert len(rv) == 4 and len(gaap) == 4, (sid, rv, gaap)
        yr = {kk: v[2:4] for kk, v in g.items()}
        pr["fy_actual"] = {
            "fy": fy, "eps_gaap": gaap[2], "eps_company": ex[2] if ex else gaap[2], "revenue_m": m(yr["rev"][0]),
            "revenue_usd_b": round(m(yr["rev"][0]) / 1000, 3), "pretax_m": m(yr["pti"][0]), "impairment_m": 0.0,
            "pretax_x_m": m(yr["pti"][0]), "tax_x_m": m(yr["tax"][0]), "net_income_x_m": m(yr["pti"][0] - yr["tax"][0]),
            "diluted_shares_m": m(yr["sh"][0]), "pretax_margin_x": r2(yr["pti"][0] / yr["rev"][0] * 100),
            "company_basis": "", "headline": "", "gaap_line": "",
            "restates": {"fy": fy - 1, "eps_company": ex[3] if ex else gaap[3], "eps_gaap": gaap[3], "quote": ""}}
    prints.append(pr)
for a, b in zip(prints, prints[1:] + [None]):
    a["next_print"] = f"the {b['quarter']} release" if b else "the Q4 2017 release"

# the Q4 releases' company figures (the ACN rule): FY2013 and FY2016 from the headline, FY2014 from the reconciliation (above)
HEAD = {
    "AW51": ("Adjusted net income (a non-GAAP financial measure) for continuing operations totaled $394.0 million, or $2.20 per diluted "
             "common share for 2013, excluding an approximate $0.14 per share one-time charge associated with the completed debt tender "
             "offer. Net income including this one-time charge was $369.3 million, or $2.06 per diluted common share.",
             "the company's adjusted diluted EPS from continuing operations excluding the debt tender offer charge (a listed one-off)", 2.20),
    "AW57": ("Adjusted income from continuing operations (a non-GAAP financial measure) was up 10 percent over 2013 to $436.8 million, or "
             "$2.43 per diluted share.",
             "the company's adjusted diluted EPS from continuing operations excluding the Freedom Industries chemical spill costs (a "
             "listed one-off)", 2.43),
    "AW64": ("2015 diluted earnings per share from continuing operations increased 10.5 percent to $2.64 compared to full year 2014",
             "diluted EPS from continuing operations (GAAP; the company's adjusted figure equals it: no listed item in the year)", 2.64),
    "AW70": ("2016 GAAP diluted earnings per share were $2.62; adjusted diluted earnings per share were $2.84 (a non-GAAP measure), "
             "excluding the $0.22 per share impact of the Freedom Industries chemical spill binding global agreement in principle (the "
             "“Settlement”)",
             "the company's adjusted diluted EPS excluding the Freedom Industries settlement charge (a listed one-off)", 2.84),
}
for pr in prints:
    if pr["q"] == 4:
        h, basis, v = HEAD[pr["source"]]
        a = pr["fy_actual"]
        a["headline"] = quote(P[pr["source"]], h)
        a["company_basis"] = basis
        a["eps_company"] = v
Q4 = {pr["fy"]: pr for pr in prints if pr["q"] == 4}
assert (Q4[2013]["fy_actual"]["eps_gaap"], Q4[2013]["fy_actual"]["restates"]["eps_gaap"]) == (2.06, 2.11)
assert (Q4[2014]["fy_actual"]["eps_gaap"], Q4[2014]["fy_actual"]["restates"]["eps_company"], Q4[2014]["fy_actual"]["restates"]["eps_gaap"]) \
    == (2.39, 2.21, 2.07)
assert (Q4[2015]["fy_actual"]["eps_gaap"], Q4[2016]["fy_actual"]["eps_gaap"]) == (2.64, 2.62)
Q4[2013]["fy_actual"]["gaap_line"] = quote(P["AW51"], "For the year, the company reported net income of $369.3 million, or $2.06 per diluted "
                                                      "common share, including an approximate $0.14 per share one-time, after-tax charge "
                                                      "related to the completed debt tender offer")
Q4[2016]["fy_actual"]["gaap_line"] = quote(P["AW70"], "The Settlement resulted in a $39 million, or $0.22 per share, after-tax charge "
                                                      "recognized in the third quarter.")
Q4[2014]["fy_actual"]["restates"]["quote"] = quote(P["AW57"], "Adjusted income from continuing operations per diluted common share | 0.52 | "
                                                              "0.48 | 2.43 | 2.21")

# ── the company's figures excluding only listed one-offs (the ACN rule, as decided in 2008), each with the AAPL FY2002 test ──────────
CE = [  # fy, eps, eps_gaap, sid, quote, excluding, the item after tax per share (the test: under half the year's EPS without it)
    (2013, 2.20, 2.06, "AW51", HEAD["AW51"][0], "the debt tender offer charge", 0.14),
    (2013, 2.21, 2.07, "AW57", Q4[2014]["fy_actual"]["restates"]["quote"],
     "the debt tender offer charge (on the continuing operations the FY2014 10-K restates without Terratec)", 0.14),
    (2014, 2.43, 2.39, "AW57", HEAD["AW57"][0], "the Freedom Industries chemical spill costs", 0.04),
    (2016, 2.84, 2.62, "AW70", HEAD["AW70"][0], "the Freedom Industries settlement charge", 0.22),
]
company_eps = []
for fy, v, gv, sid, q, what, item in CE:
    assert abs(gv + item - v) < 0.015 and item < v / 2, (fy, v, gv, item)
    company_eps.append({"fy": fy, "eps": v, "eps_gaap": gv, "published": SOURCES[sid]["published"], "source": sid, "quote": q,
                        "excluding": what,
                        "one_off_test": f"the item, about ${item:.2f} a share after tax, is under half of the year's ${v:.2f} without it "
                                        "(the AAPL FY2002 test and its mirror not met), so the year is kept at the company's figure"})
ONE_OFF_WORDS_Q = {
    "AW57": quote(P["AW57"], "For the year, the company reported income from continuing operations of $429.8 million, or $2.39 per diluted "
                             "common share, compared with income from continuing operations of $370.8 million, or $2.07 per diluted common "
                             "share, in 2013."),
    "AW53": quote(P["AW53"], "Excluding the one-time impact of the Freedom Industries chemical spill in West Virginia, the company’s "
                             "adjusted net income (a non-GAAP financial measure) for the three months ended March 31, 2014, totaled $71.7 "
                             "million, or $0.40 per diluted common share."),
    "AW73": quote(P["AW73"], "2017 GAAP earnings included a $0.07 per diluted share benefit from an insurance settlement related to the "
                             "Freedom Industries chemical spill and a $0.02 per diluted share charge from early debt extinguishment at the "
                             "parent company."),
}

# ── the 10-K vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
TK = [  # sid, accession, fy
    ("AW52", "0001564590-14-000381", 2013),
    ("AW58", "0001564590-15-000905", 2014),
    ("AW63", "0001564590-16-013247", 2015),
    ("AW69", "0001564590-17-001899", 2016),
]
I6 = {"rev": ["Operating revenues"], "imp": ["Goodwill impairment charges"], "oi": ["Operating income (loss)", "Operating income"],
      "inc": ["Income (loss) from continuing operations", "Income from continuing operations"],
      "eps": ["Income (loss) from continuing operations per diluted common share (1)",
              "Income from continuing operations per diluted common share"]}
ST = {"om": ["Operation and maintenance"], "oi": ["Operating income"], "int": ["Interest, net"],
      "pti": ["Income from continuing operations before income taxes"], "tax": ["Provision for income taxes"],
      "inc": ["Income from continuing operations"]}
DUR_Q = {   # (usage, weather, regulation): the builder's 'why' reads them in this order
    "AW52": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Summer weather that is cooler and wetter than average generally serves to suppress customer water demand and can reduce "
             "water operating revenues and operating income.",
             "Our subsidiaries that provide these services are generally subject to economic regulation by certain state commissions or "
             "other entities engaged in economic regulation, hereafter referred to as “PUCs,” in the states in which they operate."],
    "AW58": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Summer weather that is cooler and/or wetter than average generally serves to suppress customer water demand and can reduce "
             "water operating revenues and operating income.",
             "Our subsidiaries that provide these services are generally subject to economic regulation by certain state commissions or "
             "other entities engaged in economic regulation, hereafter referred to as Public Utility Commissions, or “PUCs,” of the "
             "states in which we operate."],
    "AW63": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Summer weather that is cooler and/or wetter than average generally serves to suppress customer water demand and can reduce "
             "water operating revenues and operating income.",
             "Our Regulated Businesses that provide these services are generally subject to economic regulation by state regulatory "
             "agencies in the states in which they operate."],
    "AW69": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Summer weather that is cooler and/or wetter than average generally serves to suppress customer water demand and can reduce "
             "water operating revenues and operating income.",
             "Our Regulated Businesses that provide these services are generally subject to economic regulation by certain state utility "
             "commissions or other entities engaged in utility regulation."],
}
DISC_Q = {"AW58": "In November 2014, the Company completed the sale of Terratec, previously included in the Market-Based Operations "
                  "segment."}
# each live theme read on the vintage's own words (`theme_reads`): absences asserted, presences quoted
SHALE = {"AW52": "Strategic investments could include opportunities in the unregulated shale arena or a major concession.",
         "AW58": "Strategic investments could include opportunities in the unregulated shale arena, or investments related to the "
                 "water/energy nexus, and/or concession agreements or acquisitions.",
         "AW63": "Keystone, which provides customized water sourcing, transfer services, pipeline construction, water and equipment hauling "
                 "and water storage solutions, for natural gas exploration and production companies.",
         "AW69": "Keystone primarily provides customized water sourcing, transfer, storage and transport services, along with pipeline "
                 "construction services for natural gas exploration and production companies."}
CLIMATE = ("The issue of climate change is receiving increased attention worldwide. Many climate change predictions, if true, present "
           "several potential challenges to water and wastewater utilities, such as: increased frequency and duration of droughts, "
           "increased precipitation and flooding, potential degradation of water quality, and changes in demand for services.")
CLOUD_STD = {"AW63": "Accounting for Fees Paid in a Cloud Computing Arrangement",
             "AW69": "Accounting for Fees Paid in a Cloud Computing Arrangement"}
OUTSOURCE = {"AW69": "In many cases, we outsource administration of certain functions to vendors that could be targets of cyber attacks."}
LISTING_FY = int(facts["listing_date"][:4])
assert LISTING_FY == 2008
prev = facts["history_vintages"][-1]
shares_known = {y: (p["diluted_shares_m"], prev["source"]) for y, p in prev["periods"].items()}
vintages = []
for sid, acc, fy in TK:
    p = path(acc, "10-K__*.rows.txt")
    source(sid, acc, p, f"American Water Works Company, Inc. Form 10-K for the year ended December 31, {fy}",
           f"Item 6's selected financial data {fy - 4}-{fy}, the statements of operations {fy - 2}-{fy}, the segment revenues, the "
           "business and risk-factor words")
    s6 = first(p, lambda x: x == "ITEM 6. | SELECTED FINANCIAL DATA")
    hdr6 = " | ".join(str(y) for y in range(fy, fy - 5, -1))
    assert lines(p)[s6 + 2] == hdr6, lines(p)[s6:s6 + 4]
    CHECK.setdefault(p, []).append(hdr6)
    k6 = 1000.0 if "thousands" in lines(p)[s6 + 3].lower() else 1.0
    assert ("millions" in lines(p)[s6 + 3].lower()) == (k6 == 1.0), lines(p)[s6 + 3]
    years6 = list(range(fy, fy - 5, -1))
    stop6 = first(p, lambda x: x.startswith("ITEM 7."), s6)
    i6 = {kk: dict(zip(years6, [v / (k6 if kk != "eps" else 1) for v in row(p, labs, s6, 5, stop6)]))
          for kk, labs in I6.items() if has_row(p, labs, s6, stop6)}
    assert set(i6) >= {"rev", "inc", "eps"}, (sid, sorted(i6))
    hdr3 = f"{fy} | {fy - 1} | {fy - 2}"
    L = lines(p)
    t8 = first(p, lambda x: x in ("Consolidated Statements of Operations and Comprehensive Income",
                                  "Consolidated Statements of Operations"), first(p, lambda x: x.startswith("ITEM 8.")))
    sst = next(i for i in range(t8, len(L) - 2) if L[i] == hdr3 and L[i + 1].startswith("Operating revenues |")
               and any(z.startswith("Operation and maintenance |") for z in L[i + 2:i + 4]))
    CHECK.setdefault(p, []).append(hdr3)
    k3 = 1000.0 if "thousands" in " ".join(L[t8:sst]).lower() else 1.0
    assert ("millions" in " ".join(L[t8:sst]).lower()) == (k3 == 1.0), L[t8:sst]
    yrs3 = [fy, fy - 1, fy - 2]
    st = {kk: dict(zip(yrs3, [v / k3 for v in row(p, labs, sst, 3)])) for kk, labs in ST.items()}
    st["rev"] = dict(zip(yrs3, [v / k3 for v in row(p, "Operating revenues", sst, 3)]))
    assert not has_row(p, ["Impairment charge", "Impairment charges", "Goodwill impairment charges"], sst, sst + 15), sid
    sh_at = first(p, lambda x: re.match(r"^(Average common shares outstanding|Weighted[- ]average common shares outstanding)", x)
                  is not None, sst)
    st["sh"] = dict(zip(yrs3, [v / k3 for v in row(p, "Diluted", sh_at, 3)]))
    periods = {}
    for y in years6:
        for kk in ("rev", "inc", "oi"):        # Item 6 and the statements agree on every year both print (asserted, to the unit)
            if kk in i6 and y in st[kk]:
                assert abs(i6[kk][y] - st[kk][y]) < 0.5 / (k6 if k6 > 1 else 1) + 1e-6, (sid, kk, y, i6[kk][y], st[kk][y])
        in_st = y in yrs3
        if in_st:
            shares_known[str(y)] = (st["sh"][y], sid)
        sh, sh_src = shares_known[str(y)]
        old = prev["periods"].get(str(y))
        imp = i6["imp"][y] if "imp" in i6 else 0.0
        if "imp" not in i6 and old is not None:
            assert old["impairment_m"] == 0.0, (sid, y, "an impairment the later Item 6 no longer prints")
        oi_v = i6["oi"][y] if "oi" in i6 else (st["oi"][y] if in_st else None)
        q_ = {"revenue_m": i6["rev"][y], "om_m": st["om"][y] if in_st else None, "impairment_m": imp, "operating_income_m": oi_v,
              "interest_m": -st["int"][y] if in_st else None, "pretax_m": st["pti"][y] if in_st else None,
              "tax_m": st["tax"][y] if in_st else None, "income_cont_m": i6["inc"][y], "eps_gaap": i6["eps"][y],
              "diluted_shares_m": sh}
        q_ = {kk: (round(v, 3) if isinstance(v, float) and kk != "eps_gaap" else v) for kk, v in q_.items()}
        loss = q_["eps_gaap"] <= 0
        if not in_st and not loss:     # a positive year outside the statements: an earlier vintage's statements tested it (kept)
            assert old is not None and old["one_off_test"]["kept"], (sid, y)
        if loss:
            assert not in_st and old is not None and old["one_off_test"]["loss"], (sid, y)
        distorted = in_st and q_["impairment_m"] > q_["pretax_m"]
        q_["one_off_test"] = {"impairment_m": r2(q_["impairment_m"]), "pretax_m": r2(q_["pretax_m"]) if in_st else None,
                              "pretax_without_m": r2(q_["pretax_m"] + q_["impairment_m"]) if in_st else None,
                              "loss": loss, "distorted": distorted, "kept": not loss and not distorted}
        if sh_src != sid:
            q_["shares_from"] = sh_src
        periods[str(y)] = q_
    # the years from the listing's fiscal year (2008) that Item 6 no longer prints: carried from the latest earlier vintage that reports
    # them (each year from the latest filing that reports it; the P/E window runs from the 2008 listing and needs each year's EPS)
    for y in range(LISTING_FY, min(years6)):
        q_ = dict(prev["periods"][str(y)])
        q_["carried_from"] = q_.get("carried_from", prev["source"])
        periods[str(y)] = q_
    # the segment revenues (display): the segment note's two latest years
    segs = []
    for i, x in enumerate(L):
        c = [z.strip() for z in x.split("|")]
        if c[0] in ("Net operating revenues", "Operating revenues", "Net operating revenues (1)") and len(c) == 5 and i > sst:
            v = [num(z) for z in c[1:]]
            if abs(v[3] / k3 - st["rev"].get(fy, -1)) < 1e-6 or abs(v[3] / k3 - st["rev"][fy - 1]) < 1e-6:
                segs.append((i, v))
    assert len(segs) >= 2, (sid, segs, st["rev"], k3, sst)
    (i1, a1), (i2, a2) = segs[0], segs[1]
    assert abs(a1[3] / k3 - st["rev"][fy]) < 1e-6 and abs(a2[3] / k3 - st["rev"][fy - 1]) < 1e-6, (sid, a1, a2)
    CHECK.setdefault(p, []).extend([L[i1], L[i2]])
    other = "Market-Based Operations" if fy <= 2014 else "Market-Based Businesses"
    assert any(other in x for x in L[i1 - 4:i1]) or any(other.replace(" ", "") in x.replace(" ", "") for x in L[i1 - 4:i1]) or \
        (fy == 2013 and any("Operations" in x for x in L[i1 - 2:i1])), (sid, L[i1 - 4:i1])
    for w in ("cyclical", "offshore", "e-commerce", "ecommerce", "streaming", "greenhouse"):
        absent(p, w)
    reads = {
        "OFFSHORE": ("the 10-K does not use the words 'offshore' or 'outsourcing' (asserted)" if sid not in OUTSOURCE else
                     f"the 10-K's one 'outsource' is American Water's own use of vendors: '{quote(p, OUTSOURCE[sid])}' (no 'offshore', "
                     "asserted): out of scope"),
        "CLOUD": ("the 10-K does not use the word 'cloud' (asserted)" if sid not in CLOUD_STD else
                  f"the 10-K's cloud words are an accounting standard it lists, '{quote(p, CLOUD_STD[sid])}': out of scope"),
        "ECOMMERCE": "the 10-K does not use the words 'e-commerce' or 'ecommerce' (asserted): out of scope",
        "STREAMING": "the 10-K does not use the word 'streaming' (asserted): out of scope",
        "ENERGY_TRANSITION": ("American Water holds no oil, gas or coal reserves and no refinery (the 10-K does not use 'greenhouse', "
                              f"asserted); its exposure is water services for gas producers, '{quote(p, SHALE[sid])}', a service "
                              "provider's (the BKR, TRGP and OKE reading)"
                              + (f", and its climate words are a water utility's weather risk: '{quote(p, CLIMATE)}'"
                                 if norm(CLIMATE) in norm(" ".join(L)) else "") + ": out of scope"),
    }
    for w in ("outsourc", "cloud"):
        if (w == "outsourc" and sid not in OUTSOURCE) or (w == "cloud" and sid not in CLOUD_STD):
            absent(p, w)
    v = {"published": SOURCES[sid]["published"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": dict(sorted(periods.items())),
         "eps_basis": "",
         "groups": [["Regulated Businesses", r2(a1[0] / k3 / 1000), round((a1[0] / a2[0] - 1) * 100, 1)],
                    [other, r2(a1[1] / k3 / 1000), round((a1[1] / a2[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy} operating revenues by segment ({sid}; before inter-segment eliminations)",
         "revenue_note": f"operating revenues ({sid}, Item 6, continuing operations" + (", in millions" if k6 == 1.0 else "")
                         + f"; {LISTING_FY}-{min(years6) - 1} carried from the latest earlier vintage that reports them)",
         "carried_note": f"{LISTING_FY}-{min(years6) - 1}, which Item 6 no longer prints, carried from the latest earlier vintage that "
                         "reports them (`carried_from`; the P/E window runs from the 2008 listing)",
         "shares_note": f"diluted weighted average common shares ({sid}'s statements of operations for {fy - 2}-{fy}"
                        + (", in millions" if k3 == 1.0 else "") + "; earlier years carried from the latest earlier vintage that prints "
                        "them)",
         "durability_quotes": [quote(p, s) for s in DUR_Q[sid]],
         "no_cyclical": "the 10-K does not use the word 'cyclical' (asserted)",
         "absent_words": ["offshore"] + (["outsourcing"] if sid not in OUTSOURCE else []) + (["cloud"] if sid not in CLOUD_STD else []),
         "theme_reads": reads}
    if fy >= 2014:
        v["eps_basis"] = (prev["eps_basis"] + "; from the FY2014 10-K the years are restated to continuing operations without Terratec "
                          "(sold in November 2014), as published, and the company's figures excluding only listed one-offs are used where "
                          "a filing prints them per share (FY2013 without the debt tender offer charge, FY2014 without the Freedom "
                          "Industries chemical spill costs, FY2016 without the Freedom Industries settlement)") \
            if fy == 2014 else vintages[-1]["eps_basis"]
    else:
        v["eps_basis"] = (prev["eps_basis"] + "; FY2013 at the company's figure without the debt tender offer charge (the Q4 2013 "
                          "release's $2.20)")
    if sid in DISC_Q:
        v["discontinued_quote"] = quote(p, DISC_Q[sid])
    vintages.append(v)
    prev = v
assert [vintages[0]["periods"][str(y)]["eps_gaap"] for y in range(2009, 2014)] == [-1.31, 1.46, 1.73, 2.11, 2.06]
assert [vintages[1]["periods"][str(y)]["eps_gaap"] for y in range(2010, 2015)] == [1.46, 1.72, 2.10, 2.07, 2.39]
assert [vintages[3]["periods"][str(y)]["eps_gaap"] for y in range(2012, 2017)] == [2.10, 2.07, 2.39, 2.64, 2.62]
assert [vintages[3]["periods"][str(y)]["eps_gaap"] for y in range(2008, 2012)] == [-3.31, -1.31, 1.46, 1.72]
assert [vintages[3]["periods"][str(y)]["carried_from"] for y in range(2008, 2012)] == ["AW45", "AW52", "AW58", "AW63"]

# ── the guides: each numeric EPS range for a fiscal year (field), and the words that restate one (no field) ──────────────────────────
SPILL = ("excluding the Freedom Industries chemical spill costs (a listed one-off), the basis of the history's FY2014 (the company's "
         "$2.43)")
G = [  # sid, fy, kind, lo, hi, quote, basis/why
    ("AW51", 2014, "range", 2.35, 2.45, "The company estimates its 2014 ongoing earnings to be in the range of $2.35 to $2.45 per share, "
                                       "excluding the impact of the Freedom Industries chemical spill in West Virginia, which is estimated "
                                       "to be $0.02 per share through Feb. 26, 2014.", SPILL),
    ("AW53", 2014, "range", 2.35, 2.45, "Company affirms its 2014 ongoing earnings to be in the range of $2.35 to $2.45 per share, excluding "
                                       "the impact of the Freedom Industries chemical spill in West Virginia.", SPILL),
    ("AW54", 2014, "range", 2.35, 2.45, "American Water estimates its 2014 ongoing earnings to be in the range of $2.35 to $2.45 per share.",
     SPILL),
    ("AW54", 2014, "words", None, None, "Management further states that the company’s performance is currently trending toward the upper "
                                       "end of the range, assuming normal weather patterns for August and through the remainder of the "
                                       "year.", "words: the last numeric range stands"),
    ("AW55", 2014, "range", 2.38, 2.44, "American Water has narrowed annual adjusted earnings guidance from continuing operations (a "
                                       "non-GAAP financial measure) to be in the range of $2.38 to $2.44 per share, not adjusted for the "
                                       "adverse weather impact of approximately $0.04-$0.06 per share.",
     "adjusted: without the chemical spill costs, the weather in (as published)"),
    ("AW56", 2015, "range", 2.55, 2.65, "American Water estimates its 2015 earnings from continuing operations will be in the range of "
                                       "$2.55 to $2.65 per share.",
     "FY2015: the year after the current one (FY2014 stays current until its Q4 release adds it to the history): no field before then"),
    ("AW57", 2015, "range", 2.55, 2.65, "Company affirmed 2015 earnings guidance from continuing operations in the range of $2.55 to $2.65 "
                                       "per diluted share.", ""),
    ("AW59", 2015, "range", 2.55, 2.65, "Company affirmed 2015 earnings guidance from continuing operations in the range of $2.55 to $2.65 "
                                       "per diluted share.", ""),
    ("AW60", 2015, "range", 2.55, 2.65, "Affirmed 2015 earnings guidance from continuing operations in the range of $2.55 to $2.65 per "
                                       "diluted share.", ""),
    ("AW61", 2015, "range", 2.60, 2.65, "Company narrows 2015 earnings guidance from continuing operations to a range of $2.60 to $2.65 per "
                                       "diluted share.", ""),
    ("AW62", 2015, "range", 2.60, 2.65, "The company reaffirmed its 2015 expected earnings from continuing operations to be in the range of "
                                       "$2.60 to $2.65 per diluted share, based on the company’s performance year-to-date.", ""),
    ("AW62", 2016, "range", 2.75, 2.85, "2016 diluted earnings per share from continuing operations estimated to be in the range of $2.75 to "
                                       "$2.85.", "FY2016: the year after the current one (FY2015 stays current until its Q4 release adds it to the history): no field before then"),
    ("AW64", 2016, "range", 2.75, 2.85, "Company affirms 2016 earnings guidance from continuing operations of $2.75 to $2.85 per diluted "
                                       "share", ""),
    ("AW65", 2016, "range", 2.75, 2.85, "Affirms 2016 earnings from continuing operations guidance of $2.75 to $2.85 per diluted common "
                                       "share.", ""),
    ("AW66", 2016, "range", 2.75, 2.85, "Affirmed 2016 earnings from continuing operations guidance of $2.75 to $2.85 per diluted common "
                                       "share", ""),
    ("AW67", 2016, "range", 2.81, 2.86, "The revised adjusted guidance without the Settlement is $2.81 - $2.86 per share (a non-GAAP "
                                       "measure), which is the upper end of the prior range, plus a penny.",
     "adjusted: without the Freedom Industries settlement charge, beside the GAAP $2.59-$2.64 with it (the figure excluding the "
     "announced one-off where a filing gives both: the ACN, PG and AXP rule)"),
    ("AW68", 2016, "range", 2.81, 2.86, "The earnings guidance without the effect of the binding global agreement in principle is $2.81 "
                                       "-$2.86 per share (a non-GAAP measure).", "adjusted, as before (GAAP $2.59-$2.64 beside it)"),
    ("AW68", 2017, "range", 2.98, 3.08, "American Water estimates its 2017 diluted earnings per share from continuing operations to be in "
                                       "the range of $2.98 to $3.08.", "FY2017: the year after the current one (FY2016 stays "
                                                                       "current until its Q4 release adds it to the history): no field before then"),
    ("AW70", 2017, "range", 2.98, 3.08, "American Water has affirmed its 2017 earnings guidance from continuing operations to be in the "
                                       "range of $2.98 - $3.08 per diluted share.", ""),
    ("AW71", 2017, "range", 2.98, 3.08, "Company affirms 2017 earnings guidance from continuing operations of $2.98 to $3.08 per diluted "
                                       "share", ""),
    ("AW72", 2017, "range", 2.98, 3.08, "Company affirms 2017 earnings guidance range from continuing operations of $2.98 to $3.08 per "
                                       "diluted share", ""),
    ("AW73", 2017, "range", 3.00, 3.06, "As a result, we have narrowed our GAAP earnings guidance to $3.05 - $3.11 per share and adjusted "
                                       "(non-GAAP) earnings guidance to $3.00 - $3.06 per share.",
     "adjusted: without the Freedom Industries insurance settlement benefit and the parent's early debt extinguishment charge, beside the "
     "GAAP $3.05-$3.11 (the figure excluding the announced one-offs where a filing gives both: the ACN, PG and AXP rule)"),
    ("AW74", 2017, "range", 3.00, 3.06, "The company also affirmed its narrowed 2017 earnings guidance GAAP range of $3.05 - $3.11 per "
                                       "diluted share and an adjusted (non-GAAP) range of $3.00 - $3.06 per diluted share.",
     "adjusted, as before (GAAP $3.05-$3.11 beside it)"),
    ("AW74", 2018, "range", 3.22, 3.32, "American Water estimates its 2018 diluted EPS to be in the range of $3.22 to $3.32.",
     "FY2018: the year after the current one (FY2017 stays current until its Q4 release adds it to the history): no field before then"),
]
GAAP_RANGE = {("AW67", 2016): [2.59, 2.64], ("AW68", 2016): [2.59, 2.64], ("AW73", 2017): [3.05, 3.11], ("AW74", 2017): [3.05, 3.11]}
quote(P["AW67"], "If the Settlement charge of $0.22 per share is included in the range, the revised GAAP guidance is $2.59 - $2.64 per share.")
quote_acc("0001193125-17-365541", "The adjusted range excludes a $0.07 per diluted share benefit from the insurance settlement related to "
                                  "the Freedom Industries chemical spill and a $0.02 per diluted share charge from early extinguishment of "
                                  "debt at the parent company.")
guides = []
for sid, fy, kind, lo, hi, q, why in G:
    acc = SOURCES[sid]["accession"]
    rec = {"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "kind": f"eps_{kind}", "field": kind != "words",
           "quote": quote_acc(acc, q), "why": why or "a numeric range for the fiscal year (its midpoint, the CRM, LLY and HON rule)"}
    if kind != "words":
        assert f"{lo:.2f}" in q and f"{hi:.2f}" in q, (sid, q)
        rec.update(lo=lo, hi=hi)
        if (sid, fy) in GAAP_RANGE:
            rec["gaap_range"] = GAAP_RANGE[(sid, fy)]
    guides.append(rec)

# ── dividends: each rate from the first filing that states it as declared or raised (the Q1 releases) ─────────────────────────────
DIV = [
    ("AW53", 0.31, "On April 29, 2014, in recognition of the company’s performance, the board of directors increased its quarterly cash "
                   "dividend payment from $0.28 per common share to $0.31 per common share"),
    ("AW59", 0.34, "On April 28, 2015, American Water’s board of directors increased the company’s quarterly cash dividend payment from "
                   "$0.31 to $0.34 per share"),
    ("AW65", 0.375, "On April 22, 2016, American Water’s board of directors declared a quarterly cash dividend payment of 37.5 cents per "
                    "share of common stock, an increase of 10.3 percent compared to the previous quarterly dividend payment"),
    ("AW71", 0.415, "On April 21, 2017, American Water’s board of directors declared a quarterly cash dividend payment of 41.5 cents per "
                    "share of common stock, an increase of 10.7 percent compared to the previous quarterly dividend payment"),
]
dividends = [{"published": SOURCES[s]["published"], "source": s, "per_share_q": v, "quote": quote(P[s], q)} for s, v, q in DIV]
# the Q1 2014 10-Q (accepted after the Q1 2014 release, the same evening) states the same rate: the release comes first
quote(path("0001564590-14-001874", "10-Q__*.rows.txt"), "On April 29, 2014, the Company declared a quarterly cash dividend of $0.31 per "
                                                       "share, payable on June 2, 2014 to all shareholders of record as of May 12, 2014.")

# ── the non-earnings 8-Ks of the range: each read by its items and exhibits for a guided number (none) ───────────────────────────
BOILER = "its only 'outlook' is the forward-looking statements' word list"
NONE8K = [  # accession, why, words allowed: o 'outlook' (the forward-looking boilerplate), e 'earnings per share' (a compensation measure)
    ("0001193125-14-095589", "Item 5.02: the new chief financial officer", ""),
    ("0001193125-14-199099", "Items 5.02, 5.07, 8.01: the 2014 annual meeting and an officer's compensation", "e"),
    ("0001193125-14-304061", "Item 8.01: the ratio of earnings to fixed charges (a financing)", ""),
    ("0001193125-14-309521", "Item 8.01: $500 million of Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001193125-14-407520", "Item 5.02: an officer's agreement", ""),
    ("0001193125-15-015404", "Item 7.01: California-American Water's cost of capital filing deferred a year (no figure for a fiscal year)",
     ""),
    ("0001193125-15-055686", "Item 5.02: a new director", ""),
    ("0001193125-15-085365", "Item 5.02: the annual incentive plan", ""),
    ("0001193125-15-214388", "Item 5.07: the results of the 2015 annual meeting", ""),
    ("0001564590-15-005154", "Item 2.02: the agreement to acquire Keystone Clearwater Solutions from Rex Energy (a pending deal: text)",
     ""),
    ("0001193125-15-246803", "Item 1.01: the amended and restated credit agreement of American Water Capital Corp. (a financing)", ""),
    ("0001193125-15-249147", "Item 7.01: the same Keystone Clearwater Solutions agreement", ""),
    ("0001193125-15-284015", "Item 8.01: the ratio of earnings to fixed charges (a financing)", ""),
    ("0001193125-15-290164", "Item 8.01: $225 million of Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001193125-15-318445", "Item 8.01: the New Jersey Board of Public Utilities' approval of a rate case settlement (no figure for a "
                             "fiscal year's EPS)", ""),
    ("0001564590-15-009412", "the Q3 2015 release of 2015-11-04 after the close, replaced the next morning by the 8-K/A (AW61) whose only "
                             "correction is the quarter's year captions: the same published date, so the print reads the 8-K/A", ""),
    ("0001564590-16-012708", "Item 5.02: a director not standing for re-election", ""),
    ("0001564590-16-013483", "Item 5.02: a new director", ""),
    ("0001564590-16-013782", "Item 5.02: the controller's resignation", ""),
    ("0001564590-16-015142", "Items 2.03, 8.01: the commercial paper program (a financing)", ""),
    ("0001564590-16-015560", "Items 7.01, 8.01: Pennsylvania-American Water's agreement to buy the Scranton sewer assets (a pending deal: "
                             "text)", "o"),
    ("0001564590-16-019366", "Item 5.07: the results of the 2016 annual meeting", ""),
    ("0001564590-16-020982", "Item 5.02: a new controller", ""),
    ("0001193125-16-706106", "Items 7.01, 8.01: Pennsylvania-American Water's agreement to buy the McKeesport wastewater assets (a pending "
                             "deal: text)", "o"),
    ("0001564590-16-026597", "Item 1.01: the binding agreement in principle to settle the Freedom Industries chemical spill claims (the "
                             "prints carry its charge as published; the company's figures exclude it)", "o"),
    ("0001193125-16-767048", "Item 8.01: the ratio of earnings to fixed charges (a financing)", ""),
    ("0001564590-16-029433", "Item 8.01: $550 million of Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001564590-16-030182", "Item 5.02: a director's resignation", ""),
    ("0001564590-16-030525", "Items 7.01, 8.01: the Scranton sewer acquisition closed (in the figures from then, as published)", "o"),
    ("0001564590-17-010754", "Items 5.02, 5.07: the 2017 annual meeting and its compensation plans", "e"),
    ("0001564590-17-014081", "Item 5.02: a director's retirement", ""),
    ("0001564590-17-015827", "Item 8.01: the ratio of earnings to fixed charges (a financing)", ""),
    ("0001564590-17-017181", "Item 8.01: $1.35 billion of Senior Notes of American Water Capital Corp. (a financing)", "o"),
    ("0001564590-17-018796", "Item 8.01: the settlement with a general liability insurance carrier over the Freedom Industries claims (the "
                             "prints carry its benefit as published; the company's figures exclude it)", "o"),
    ("0001410636-17-000003", "Item 8.01: the court's preliminary approval of the Freedom Industries settlement", "o"),
    ("0001410636-17-000005", "Item 8.01: a proposed settlement of Pennsylvania-American Water's rate case (no figure for a fiscal year's EPS)",
     "o"),
    ("0001410636-17-000025", "Items 8.01, 9.01: the Pennsylvania commission's order approving that settlement", ""),
    ("0001410636-17-000029", "Items 7.01, 8.01: the McKeesport acquisition closed (in the figures from then, as published)", "o"),
]
listed = {r[3] for r in FILINGS.values() if r[2] in ("8-K", "8-K/A") and START <= r[0] <= CUT}
read = {acc for _, acc, *_ in REL} | {acc for acc, *_ in NONE8K}
assert listed == read, (sorted(listed - read), sorted(read - listed))
adds_nothing = []
for acc, why, ok in NONE8K:
    day, filed = published(acc)
    docs = glob.glob(os.path.join(SP, "eightk", acc, "8-K*.rows.txt")) + glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt"))
    if acc == "0001564590-15-009412":
        why_words = "; the release's words are the 8-K/A's"
    else:
        for pth in docs:
            absent(pth, "earnings guidance")
            absent(pth, "per diluted")
            if "e" not in ok:
                absent(pth, "earnings per share")
            else:
                assert all(x in ("growth of the company’s earnings per share (as adjusted)", "net income or earnings per share")
                           for x in re.findall(r"growth of the company’s earnings per share \(as adjusted\)|net income or earnings per share",
                                               " ".join(lines(pth)).lower())), (acc, pth)
            if "o" not in ok:
                absent(pth, "outlook")
            else:
                n_o = " ".join(lines(pth)).lower().count("outlook")
                assert n_o == 0 or (n_o == 1 and "“outlook,”" in " ".join(lines(pth))), (acc, pth)
        why_words = ("; no revenue, EPS or margin guide (the words 'earnings guidance' and 'per diluted' absent from the 8-K and its "
                     "press releases, asserted" + ("; its 'earnings per share' is a compensation performance measure" if "e" in ok else
                                                   "; 'earnings per share' absent too")
                     + (f"; {BOILER})" if "o" in ok else "; 'outlook' absent too)"))
    adds_nothing.append({"published": day, "accession": acc, "filed": filed, "why": why + why_words})
adds_nothing.sort(key=lambda x: (x["published"], x["accession"]))

# no revenue or margin guide in numbers in any release or guidance 8-K of the range (asserted on the words): the guides are EPS only
for sid in P:
    for w in ("revenue guidance", "margin guidance", "revenues are estimated", "revenue growth is expected", "revenues to be in the range"):
        for pth in sorted(glob.glob(os.path.join(SP, "eightk", SOURCES[sid]["accession"], "*.rows.txt"))):
            absent(pth, w)
# the O&M efficiency ratio targets of the releases and slides are a cost ratio of the Regulated Businesses (a component): words
OM_RATIO = quote(P["AW64"], "For the 12-month period ended Dec. 31, 2015, the adjusted O&M efficiency ratio (a non-GAAP financial measure) "
                            "improved to 35.9 percent, compared to 36.7 percent for the 12-month period ended Dec. 31, 2014.")

# ── append, then assert every earlier fact unchanged ─────────────────────────────────────────────────────────────────────────────
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["guides"] = facts["guides"] + guides
facts["dividends"] = facts["dividends"] + dividends
facts["company_eps"] = facts["company_eps"] + company_eps
facts["adds_nothing"] = facts["adds_nothing"] + adds_nothing
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
facts["guides_1417_note"] = ("every year of 2014-2017 has an EPS guide in numbers (a range in the releases and the December guidance 8-Ks, "
                             "its midpoint the current year's EPS; words keep the last range), on the basis of the history's company "
                             "figures where it differs from GAAP (2014 without the chemical spill costs, 2016 without the settlement, "
                             "2017 without the insurance benefit and the parent's debt extinguishment charge); no revenue or margin guide "
                             "in numbers (the adjusted O&M efficiency ratio is a cost ratio of the Regulated Businesses, words: '"
                             + OM_RATIO + "')")
facts["one_off_words_1417"] = {s: {"source": s, "published": SOURCES[s]["published"], "quote": q} for s, q in ONE_OFF_WORDS_Q.items()}
facts["print_notes_1417"] = {
    "eps_x": ("from Q4 2013 a print's EPS shown is the company's adjusted diluted EPS where the release reconciles both quarters and every "
              "reconciling line is a listed one-off (Q4 2014, Q1 2015, Q4 2015, Q3 2016, Q4 2016, Q3 2017); the Q2 and Q3 2014 adjusted "
              "figures also remove the weather (recurring), so GAAP stands there (display only: no signal reads it)"),
    "margins": ("the operating and pre-tax margins and the O&M gap stay as each release prints them, the impairment charge being the only "
                "item the frozen definition excludes (none in 2014-2017): the tender offer charge (Q4 2013, in other income), the "
                "settlement (Q3 2016, in operation and maintenance) and the insurance benefit (Q3 2017, in operation and maintenance) "
                "are in them as published"),
    "units": "the releases print thousands to Q3 2015 and millions from Q4 2015 (diluted shares in whole millions), as published"}
facts["theme_reads_note"] = ("from 2014 each 10-K vintage carries `theme_reads`, its own words read for every live theme (OFFSHORE, CLOUD, "
                             "ECOMMERCE from 2015-01-01, STREAMING from 2015-08-04, ENERGY_TRANSITION from 2015-12-12): absences "
                             "asserted, presences quoted")
for kk, s in EARLIER.items():
    if kk in ("sources", "history_vintages", "prints", "guides", "dividends", "company_eps", "adds_nothing"):
        continue
    assert json.dumps(facts[kk], sort_keys=True) == s, kk
e = json.loads(EARLIER["sources"])
assert all(facts["sources"][x] == e[x] for x in e)
for kk in ("history_vintages", "prints", "guides", "dividends", "company_eps", "adds_nothing"):
    old = json.loads(EARLIER[kk])
    assert facts[kk][:len(old)] == old, kk
for kk in ("history_vintages", "prints", "guides", "dividends", "company_eps", "adds_nothing"):
    ds = [x["published"] for x in facts[kk]]
    assert ds == sorted(ds), (kk, "not in date order")

out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_awk_1417.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints; checklist "
      f"{cl}: {sum(len(v) for v in CHECK.values())} strings")
for v in vintages:
    print(v["source"], v["published"], {y: (p["eps_gaap"], p["one_off_test"]["kept"], p["diluted_shares_m"]) for y, p in v["periods"].items()},
          v["groups"])
for pr in prints:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["om_gap_pp"], pr["int_gap_pp"], pr["op_margin_x_bp"],
          pr["pretax_margin_x_bp"], pr["raw"]["eps_q"], pr["raw"]["eps_x"], pr["raw"]["eps_x_prior"], pr["raw"]["dil_sh_m"],
          pr.get("fy_actual", {}).get("eps_gaap", ""))
for g in guides:
    print(g["published"], g["source"], g["fy"], g["kind"], g.get("lo"), g.get("hi"))
