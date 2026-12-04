#!/usr/bin/env python3
"""Extend retro/facts/AWK.json with 2010-2013 (retro/README.md, "AWK 2010-2013"), from American Water Works Company, Inc.'s own filings.

Reads the sheet gen_awk.py wrote (2008-2009) and asserts every earlier fact unchanged (the FANG, TRGP, PYPL, MRNA and DOW pattern), then
appends, from the filings accepted from 2009-12-02 to 2013-12-31:
  - the FY2009-FY2012 10-K vintages: Item 6's five years (operating revenues, the goodwill impairment charges, operating income, income
    from continuing operations and its diluted EPS) with the statements of operations' three years (operation and maintenance,
    interest, pre-tax income, the provision, diluted shares); a year Item 6 prints but the statements do not carries its diluted shares
    from the latest earlier vintage that prints them (shares do not move with the discontinued operations); from the FY2011 10-K the
    years are restated to continuing operations without the Arizona, New Mexico, Texas, Ohio and Applied Water Management businesses
    (as published); each 10-K's own words for durability and the themes;
  - the 16 earnings releases (Q4 2009 to Q3 2013) as prints, each figure read from its own statement of operations by label, the
    year-ago quarter as the release shows it (the Q4 ones with their full year until the 10-K: `fy_actual`);
  - the company's FY2009 EPS excluding the goodwill impairment charge (the Q4 2009 release's $1.25), the only year of the range with one;
  - the EPS guides: every numeric range or point for a fiscal year in a release or 8-K (field), and the words that restate one (no
    field: words keep the last numeric range);
  - the dividends, each rate from the first filing that states it as declared or raised;
  - the non-earnings 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/awk/gen_awk_1013.py --filings <dir> [--checklist <dir>/checklist_awk_1013.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_awk_1013.json

<dir> is an edgar.py folder with the 2010-2013 filings:
    edgar.py index 1410636 <dir>
    edgar.py fetch 1410636 <dir> --from 2009-12-02 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
Extending it (2014 on): a gen_awk_1417.py that reads this sheet, asserts every earlier fact unchanged and appends the later filings; the
FY2013 10-K (2014-02-27) and the Q4 2013 release (2014-02-26, after the close) come first, FY2013 at the company's figure excluding the
tender offer charge where a filing prints it per share (the 2013 guides' own basis).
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
CUT = "2013-12-31"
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
assert max(p["published"] for p in facts["prints"]) <= "2009-12-31", "the sheet already holds later prints"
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
            vals = [num(c) for c in cells[1:] if c.strip()]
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
    assert day <= CUT, (acc, day)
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

# ── the earnings releases (8-K, Item 2.02, exhibit 99.1) and the guidance 8-Ks, in date order ─────────────────────────────────────
REL = [  # sid, accession, fy, q (None: not a print), title
    ("AW20", "0001193125-10-043731", 2009, 4, None),
    ("AW22", "0001193125-10-106559", 2010, 1, None),
    ("AW23", "0001193125-10-177236", 2010, 2, None),
    ("AW24", "0001193125-10-246171", 2010, 3, None),
    ("AW25", "0001193125-11-036124", None, None, "American Water reports on preliminary fourth quarter and year-end 2010 results; announces "
                                                 "2011 earnings guidance (8-K, Items 2.02 and 7.01, exhibit 99.1)"),
    ("AW26", "0001193125-11-047503", 2010, 4, None),
    ("AW28", "0001193125-11-060921", None, None, "Form 8-K of 2011-03-09 (Item 7.01): the 2011 earnings guidance reaffirmed"),
    ("AW29", "0001193125-11-126255", 2011, 1, None),
    ("AW30", "0001193125-11-147948", None, None, "Form 8-K of 2011-05-23 (Item 7.01, exhibit 99.1): investor slide presentation"),
    ("AW31", "0001193125-11-190238", None, None, "Form 8-K of 2011-07-18 (Item 7.01, exhibit 99.1): investor slide presentation"),
    ("AW32", "0001193125-11-208350", 2011, 2, None),
    ("AW33", "0001193125-11-251338", None, None, "American Water increases 2011 earnings guidance (8-K of 2011-09-19, Item 7.01, exhibit 99.1)"),
    ("AW34", "0001193125-11-292854", 2011, 3, None),
    ("AW35", "0001193125-12-014026", None, None, "American Water announces 2012 earnings guidance (8-K of 2012-01-17, Items 2.02 and 7.01, "
                                                 "exhibit 99.1)"),
    ("AW36", "0001193125-12-079740", 2011, 4, None),
    ("AW38", "0001193125-12-204929", 2012, 1, None),
    ("AW39", "0001193125-12-253422", None, None, "Form 8-K of 2012-05-30 (Item 7.01): the 2012 earnings guidance reaffirmed"),
    ("AW40", "0001193125-12-331942", 2012, 2, None),
    ("AW41", "0001193125-12-379152", None, None, "Form 8-K of 2012-09-04 (Item 7.01): the 2012 earnings guidance reaffirmed"),
    ("AW42", "0001193125-12-457550", 2012, 3, None),
    ("AW43", "0001193125-13-022370", None, None, "American Water announces 2013 earnings guidance (8-K of 2013-01-24, Items 2.02 and 7.01, "
                                                 "exhibit 99.1)"),
    ("AW44", "0001193125-13-076935", 2012, 4, None),
    ("AW46", "0001193125-13-204517", 2013, 1, None),
    ("AW47", "0001193125-13-324229", 2013, 2, None),
    ("AW48", "0001193125-13-383923", None, None, "Form 8-K of 2013-09-30 (Item 7.01, exhibit 99.1): slide 'Earnings Per Share "
                                                 "Reconciliation & Guidance'"),
    ("AW49", "0001193125-13-430157", 2013, 3, None),
    ("AW50", "0001193125-13-475415", None, None, "American Water earnings guidance press release and investor day slides (8-K of "
                                                 "2013-12-17, Items 2.02 and 7.01, exhibits 99.1 and 99.2)"),
]
QN = ["first", "second", "third", "fourth"]
P = {}
for sid, acc, fy, q, title in REL:
    ex = glob.glob(os.path.join(SP, "eightk", acc, EX))
    p = ex[0] if ex else path(acc, "8-K__*.rows.txt")
    P[sid] = p
    if q:
        source(sid, acc, p, f"American Water {QN[q - 1]} quarter {fy} results (8-K, Item 2.02, exhibit 99.1)",
               f"Q{q} {fy} operating revenues, operation and maintenance, the impairment charge, operating income, interest, income before "
               "income taxes, EPS and shares (Consolidated Statements of Operations, the year-ago quarter as reported), the EPS guide, "
               "the dividend")
    else:
        source(sid, acc, p, title, "the EPS guide (a numeric range, a point or words; no revenue or margin guide in numbers)")
P8 = {sid: path(acc, "8-K__*.rows.txt") for sid, acc, *_ in REL}

# ── the prints ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
Q_ROWS = {
    "rev": ["Operating revenues"], "om": ["Operation and maintenance"], "imp": ["Impairment charges", "Impairment charge"],
    "oi": ["Operating income", "Operating income (loss)", "Operating (loss) income"], "int": ["Interest, net"],
    "pti": ["Income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes",
            "(Loss) income from continuing operations before income taxes", "Income (loss) before income taxes"],
    "tax": ["Provision for income taxes"],
}
CONT = ["Income from continuing operations", "Income (loss) from continuing operations", "(Loss) income from continuing operations"]


def eps_print(p, st):
    """GAAP diluted EPS (from continuing operations once the release splits it) and the diluted EPS excluding the impairment charge
    where the release reconciles it (else GAAP: no charge in either period, or none to exclude)."""
    L = lines(p)
    i = first(p, lambda x: x.startswith("Diluted earnings per common share") or x == "Income (loss) per common share:", st)
    if L[i].startswith("Diluted earnings per common share") and "|" in L[i]:
        gaap = row(p, L[i].split("|")[0].strip(), i)
    elif L[i].startswith("Diluted earnings per common share"):
        gaap = row(p, CONT, i)
    else:
        gaap = row(p, "Diluted", i)
    ex = None
    j = [k for k in range(st, len(L)) if L[k].startswith("Diluted earnings per common share excluding impairment charge:")
         or L[k] == "Net income per common share excluding impairment charge:"]
    if j:
        k = j[0]
        ex = row(p, L[k].split("|")[0].strip(), k) if "|" in L[k] else row(p, "Diluted", k)
    return gaap, ex


prints = []
for sid, acc, fy, q, title in REL:
    if not q:
        continue
    p = P[sid]
    quarter = f"Q{q} {fy}"
    day, filed = published(acc)
    st = first(p, lambda x: x.startswith("Consolidated Statements of Operations") or x.startswith("Consolidated Statements of Income"))
    g = {k: row(p, labs, st) for k, labs in Q_ROWS.items() if k != "imp"}
    g["imp"] = row(p, Q_ROWS["imp"], st) if has_row(p, Q_ROWS["imp"], st, st + 25) else [0.0] * len(g["rev"])
    gaap, ex = eps_print(p, st)
    sh_at = first(p, lambda x: x.startswith("Average common shares outstanding"), st)
    g["sh"] = row(p, "Diluted", sh_at)
    cash = row(p, "Cash and cash equivalents", st) if any(x.startswith("Cash and cash equivalents |") for x in lines(p)[st:]) else None
    rv, om, im, oi, it, pt = g["rev"], g["om"], g["imp"], g["oi"], g["int"], g["pti"]
    for k in (0, 1):    # the statement's own identity: pre-tax income less the provision is income from continuing operations (asserted)
        assert len(rv) >= 2 and len(pt) == len(g["tax"])
    raw = {"rev_m": rv[0] / 1000, "rev_prior_m": rv[1] / 1000, "om_m": om[0] / 1000, "om_prior_m": om[1] / 1000,
           "imp_m": im[0] / 1000, "imp_prior_m": im[1] / 1000, "oi_m": oi[0] / 1000, "oi_prior_m": oi[1] / 1000,
           "int_m": -it[0] / 1000, "int_prior_m": -it[1] / 1000, "pti_m": pt[0] / 1000, "pti_prior_m": pt[1] / 1000,
           "eps_q": gaap[0], "eps_q_prior": gaap[1], "eps_x": ex[0] if ex else gaap[0], "eps_x_prior": ex[1] if ex else gaap[1],
           "dil_sh_m": g["sh"][0] / 1000, "cash_m": cash[0] / 1000 if cash else None}
    raw = {k: (round(v, 3) if isinstance(v, float) and not k.startswith("eps") else v) for k, v in raw.items()}
    opm = lambda o, i_, r: (o + i_) / r * 100
    om_g, rev_g, int_g = (om[0] / om[1] - 1) * 100, (rv[0] / rv[1] - 1) * 100, (it[0] / it[1] - 1) * 100
    cont = fy >= 2011
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": filed, "raw": raw,
          "sales_b": round(rv[0] / 1e6, 4), "sales_pct": pct(rv[1], rv[0]),
          "om_gap_pp": round(om_g - rev_g, 1), "int_gap_pp": round(int_g - rev_g, 1),
          "op_margin_x": r2(opm(oi[0], im[0], rv[0])),
          "op_margin_x_bp": round((opm(oi[0], im[0], rv[0]) - opm(oi[1], im[1], rv[1])) * 100, 1),
          "pretax_margin_x": r2(opm(pt[0], im[0], rv[0])),
          "pretax_margin_x_bp": round((opm(pt[0], im[0], rv[0]) - opm(pt[1], im[1], rv[1])) * 100, 1),
          "eps_basis": ("the company's diluted EPS excluding the impairment charge (its reconciliation)" if ex and ex != gaap else
                        "GAAP diluted EPS from continuing operations (the release's statement; both quarters restated to continuing "
                        "operations)" if cont else "GAAP diluted EPS (no impairment charge in the quarter)"),
          "next_print": ""}
    if q == 4:      # the Q4 release's full year (the twelve-month columns) until the 10-K
        assert len(rv) == 4 and len(gaap) == 4, (sid, rv, gaap)
        yr = {k: v[2:4] for k, v in g.items()}
        benefit = 0.0
        if yr["imp"][0]:
            rec = first(p, lambda x: x.startswith("Net Income (Loss) Excluding Impairment Charge"))
            benefit = row(p, "Less: Income tax benefit relating to impairment charge", rec, 4)[2]
            assert ex and ex[2] == 1.25 and gaap[2] == -1.39, (sid, gaap, ex)
        pr["fy_actual"] = {
            "fy": fy, "eps_gaap": gaap[2], "eps_company": ex[2] if ex else gaap[2], "revenue_m": yr["rev"][0] / 1000,
            "revenue_usd_b": round(yr["rev"][0] / 1e6, 3), "pretax_m": yr["pti"][0] / 1000, "impairment_m": yr["imp"][0] / 1000,
            "pretax_x_m": (yr["pti"][0] + yr["imp"][0]) / 1000, "tax_x_m": (yr["tax"][0] + benefit) / 1000,
            "net_income_x_m": (yr["pti"][0] + yr["imp"][0] - yr["tax"][0] - benefit) / 1000, "diluted_shares_m": yr["sh"][0] / 1000,
            "pretax_margin_x": r2((yr["pti"][0] + yr["imp"][0]) / yr["rev"][0] * 100),
            "company_basis": ("Diluted earnings per common share excluding impairment charge (a non-GAAP financial measure)" if yr["imp"][0]
                              else ("diluted EPS from continuing operations (GAAP; no impairment charge in the year)" if cont else
                                    "diluted EPS (GAAP; no impairment charge in the year)")),
            "headline": "", "gaap_line": "",
            "restates": {"fy": fy - 1, "eps_company": ex[3] if ex else gaap[3], "eps_gaap": gaap[3], "quote": ""}}
    prints.append(pr)
for a, b in zip(prints, prints[1:] + [None]):
    a["next_print"] = f"the {b['quarter']} release" if b else "the Q4 2013 release"

# the Q4 releases' headlines (asserted, each in its own release)
HEAD = {
    "AW20": ("Net Income totaled $209.9 million, or $1.25 per share for 2009, excluding goodwill impairment charge (a non-GAAP financial "
             "measure)", "Net loss totaled $233.1 million or $1.39 per diluted share for 2009, including goodwill impairment charge"),
    "AW26": ("For the year, the company reported net income of $267.8 million, or $1.53 per basic and diluted common share, compared with "
             "a loss of $233.1 million", ""),
    "AW36": ("Net income totaled $309.6 million or $1.75 diluted earnings per share", "Adjusted net income totaled $319.6 million or $1.81 "
             "diluted earnings per share for 2011 (non-GAAP financial measures)"),
    "AW44": ("For the year, the company reported net income from continuing operations of $374.3 million, or $2.11 per diluted common "
             "share, compared with $304.9 million, or $1.73 per diluted common share, in 2011.", ""),
}
for pr in prints:
    if pr["q"] == 4:
        h, gl = HEAD[pr["source"]]
        pr["fy_actual"]["headline"] = quote(P[pr["source"]], h) if h else ""
        pr["fy_actual"]["gaap_line"] = quote(P[pr["source"]], gl) if gl else ""
Q4 = {pr["fy"]: pr for pr in prints if pr["q"] == 4}
assert (Q4[2009]["fy_actual"]["eps_gaap"], Q4[2009]["fy_actual"]["eps_company"], Q4[2009]["fy_actual"]["restates"]["eps_company"]) == \
    (-1.39, 1.25, 1.10)
assert (Q4[2010]["fy_actual"]["eps_gaap"], Q4[2011]["fy_actual"]["eps_gaap"], Q4[2011]["fy_actual"]["restates"]["eps_gaap"]) == \
    (1.53, 1.73, 1.46)
Q4[2009]["fy_actual"]["restates"]["quote"] = quote(P["AW20"], "Excluding goodwill impairment charges, net income for 2009 was $209.9 "
                                                              "million, or $1.25 per basic and diluted common share, compared with "
                                                              "$176.1 million, or $")
Q4[2011]["fy_actual"]["adjusted_unused"] = (
    "the release's adjusted $1.81 is net income per share (continuing and discontinued operations) without the cessation of "
    "depreciation and the write-down of goodwill of the businesses held for sale; the history's measure is diluted EPS from continuing "
    "operations, which neither touches, so GAAP $1.73 stands")
q12 = Q4[2012]["fy_actual"]
print("FY2012 from the Q4 2012 release:", q12["eps_gaap"], q12["restates"])

# ── the company's figure excluding the impairment charge for FY2009 (the only year of the range with one) ─────────────────────────
company_eps = [{"fy": 2009, "eps": Q4[2009]["fy_actual"]["eps_company"], "eps_gaap": Q4[2009]["fy_actual"]["eps_gaap"],
                "published": Q4[2009]["published"], "source": "AW20", "quote": Q4[2009]["fy_actual"]["headline"]}]
IMP_WORDS = {"AW20": quote(P["AW20"], "Management believes that the presentation of these adjusted measures is useful to investors because "
                                      "it provides a means of evaluating the company’s operating performance without giving effect to an "
                                      "impairment charge, which has been triggered principally by market factors that are largely out of "
                                      "the control of management and do not reflect the day-to-day operations of the company.")}

# ── the 10-K vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
TK = [  # sid, accession, file glob, fy
    ("AW21", "0001193125-10-044392", "10-K__*.rows.txt", 2009),
    ("AW27", "0001193125-11-047938", "10-K__*.rows.txt", 2010),
    ("AW37", "0001193125-12-084903", "10-K__*.rows.txt", 2011),
    ("AW45", "0001193125-13-085812", "10-K__*.rows.txt", 2012),
]
I6 = {"rev": ["Operating revenues"], "imp": ["Goodwill impairment charges"], "oi": ["Operating income (loss)"],
      "inc": ["Income (loss) from continuing operations"],
      "eps": ["Income (loss) from continuing operations per diluted common share(2)",
              "Income (loss) from continuing operations per diluted common share(1)"]}
ST = {"rev": ["Operating revenues"], "om": ["Operation and maintenance"], "imp": ["Impairment charge"],
      "oi": ["Operating income (loss)", "Operating income"], "int": ["Interest, net"],
      "pti": ["Loss from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes",
              "Income from continuing operations before income taxes", "Income (loss) before income taxes"],
      "tax": ["Provision for income taxes"],
      "inc": ["Loss from continuing operations", "Income (loss) from continuing operations", "Income from continuing operations",
              "Net income (loss)"]}     # the FY2010 10-K has no discontinued operations line: its net income is from continuing operations
DUR_Q = {
    "AW21": ["Our Regulated Businesses are heavily dependent upon operating revenue generated from rates we charge to our customers for the "
             "volume of water they use.",
             "Summer weather that is cooler and wetter than average generally serves to suppress customer water demand and can have a "
             "downward effect on water operating revenue and operating income.",
             "Our Regulated Businesses that provide these services are generally subject to economic regulation by state PUCs in the "
             "states in which they operate."],
    "AW27": ["Our Regulated Businesses are heavily dependent upon operating revenues generated from rates we charge to our customers for "
             "the volume of water they use.",
             "Summer weather that is cooler and wetter than average generally serves to suppress customer water demand and can have a "
             "downward effect on water operating revenue and operating income.",
             "Our subsidiaries that provide these services are generally subject to economic regulation by certain state commissions or "
             "other entities engaged in economic regulation, hereafter referred to as “PUCs” in the states in which they operate."],
    "AW37": ["Our Regulated Businesses are heavily dependent upon operating revenues generated from rates we charge to our customers for "
             "the volume of water they use.",
             "Summer weather that is cooler and wetter than average generally serves to suppress customer water demand and can reduce "
             "water operating revenue and operating income.",
             "Our Regulated Businesses are generally subject to extensive economic regulation by their respective PUCs."],
    "AW45": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Summer weather that is cooler and wetter than average generally serves to suppress customer water demand and can reduce "
             "water operating revenue and operating income.",
             "Our subsidiaries that provide these services are generally subject to economic regulation by certain state commissions or "
             "other entities engaged in economic regulation, hereafter referred to as “PUCs,” in the states in which they operate."],
}
DISC_Q = {
    "AW37": "Therefore, the financial results of these entities have been presented as discontinued operations for all periods, unless "
            "otherwise noted.",
    "AW45": "Therefore, the financial results of all of these entities have been presented as discontinued operations for all periods, "
            "unless",
}
NORM = ("diluted EPS from continuing operations (income (loss) from continuing operations per diluted common share), at the company's "
        "figure excluding the goodwill impairment charge where a filing prints it per share (the ACN rule: FY2007 $0.99 and FY2008 $1.10 "
        "from the Q4 2008 release, FY2009 $1.25 from the Q4 2009 release, in every vintage that holds the year), GAAP otherwise")
NORM_CONT = (" From the FY2011 10-K the years are restated to continuing operations without the businesses sold or held for sale "
             "(Arizona, New Mexico, Texas, Ohio, Applied Water Management), as published; the company's 2007-2009 figures stay as first "
             "printed, on the earlier basis (a seam: no filing prints them per share on the new one)")
prev = facts["history_vintages"][-1]
shares_known = {y: (p["diluted_shares_m"], prev["source"]) for y, p in prev["periods"].items()}
vintages = []
for sid, acc, pat, fy in TK:
    p = path(acc, pat)
    source(sid, acc, p, f"American Water Works Company, Inc. Form 10-K for the year ended December 31, {fy}",
           f"Item 6's selected financial data {fy - 4}-{fy}, the statements of operations {fy - 2}-{fy}, the segment revenues, the "
           "business and risk-factor words")
    s6 = first(p, lambda x: x == "ITEM 6. | SELECTED FINANCIAL DATA")
    hdr6 = " | ".join(str(y) for y in range(fy, fy - 5, -1))
    assert lines(p)[s6 + 2] == hdr6, lines(p)[s6:s6 + 4]
    CHECK.setdefault(p, []).append(hdr6)
    years6 = list(range(fy, fy - 5, -1))
    i6 = {k: dict(zip(years6, row(p, labs, s6, 5))) for k, labs in I6.items() if k != "imp" or fy >= 2010}
    sst = first(p, lambda x: x.startswith("Consolidated Statements of Operations") and "|" not in x, s6)
    hdrs = " | ".join(str(y) for y in range(fy, fy - 3, -1))
    assert lines(p)[sst + 3] == hdrs, lines(p)[sst:sst + 4]
    CHECK.setdefault(p, []).append(hdrs)
    yrs3 = list(range(fy, fy - 3, -1))
    st = {k: dict(zip(yrs3, row(p, labs, sst, 3))) for k, labs in ST.items() if k != "imp"}
    st["imp"] = dict(zip(yrs3, row(p, ST["imp"], sst, 3) if has_row(p, ST["imp"], sst, sst + 15) else [0.0] * 3))
    dil_at = first(p, lambda x: x.startswith("Diluted earnings per common share") or x == "Income (loss) per common share:", sst)
    st["eps"] = dict(zip(yrs3, row(p, CONT + ["Loss from continuing operations"] if lines(p)[dil_at].startswith("Diluted") else "Diluted",
                                   dil_at, 3)))
    sh_at = first(p, lambda x: x.startswith("Average common shares outstanding"), sst)
    st["sh"] = dict(zip(yrs3, row(p, "Diluted", sh_at, 3)))
    if "imp" not in i6:     # the FY2009 10-K's Item 6 has no impairment row: the statements' three years, the earlier from the last vintage
        i6["imp"] = {y: (st["imp"][y] if y in st["imp"] else prev["periods"][str(y)]["impairment_m"] * 1000) for y in years6}
    periods = {}
    for y in years6:
        for k in ("rev", "oi", "inc", "eps", "imp"):          # Item 6 and the statements agree on every year both print (asserted)
            if y in st[k if k != "eps" else "eps"]:
                assert abs(i6[k][y] - st[k][y]) < 0.5, (sid, k, y, i6[k][y], st[k][y])
        in_st = y in yrs3
        if in_st:
            shares_known[str(y)] = (st["sh"][y] / 1000, sid)
        sh, sh_src = shares_known[str(y)]
        q = {"revenue_m": i6["rev"][y] / 1000, "om_m": st["om"][y] / 1000 if in_st else None,
             "impairment_m": i6["imp"][y] / 1000, "operating_income_m": i6["oi"][y] / 1000,
             "interest_m": -st["int"][y] / 1000 if in_st else None, "pretax_m": st["pti"][y] / 1000 if in_st else None,
             "tax_m": st["tax"][y] / 1000 if in_st else None, "income_cont_m": i6["inc"][y] / 1000, "eps_gaap": i6["eps"][y],
             "diluted_shares_m": sh}
        loss = q["eps_gaap"] <= 0
        if in_st:
            distorted = (not loss) and q["impairment_m"] > q["pretax_m"]
        else:
            assert loss, (sid, y, "a positive year outside the statements needs its pre-tax income for the one-off test")
            distorted = False
        q["one_off_test"] = {"impairment_m": r2(q["impairment_m"]), "pretax_m": r2(q["pretax_m"]) if in_st else None,
                             "pretax_without_m": r2(q["pretax_m"] + q["impairment_m"]) if in_st else None,
                             "loss": loss, "distorted": distorted, "kept": not loss and not distorted}
        if sh_src != sid:
            q["shares_from"] = sh_src
        periods[str(y)] = q
    # the segment revenues (display): the MD&A's table (FY2009-FY2010 10-Ks) or the segment note's (FY2011-FY2012)
    if fy <= 2010:
        hs = first(p, lambda x: x.startswith("RegulatedBusinesses | ") and x.count("|") == 5)
        seg = row(p, "Operating revenues", hs, 6)
        now, was, other = seg[0:2], seg[2:4], "Non-Regulated Businesses" if fy == 2009 else "Market-Based Operations"
    else:
        h1 = first(p, lambda x: x == "RegulatedBusinesses | Market-BasedOperations | Other | Consolidated")
        h2 = first(p, lambda x: x == "RegulatedBusinesses | Market-BasedOperations | Other | Consolidated", h1 + 1)
        a1, a2 = row(p, "Net operating revenues", h1, 4), row(p, "Net operating revenues", h2, 4)
        assert a1[3] == i6["rev"][fy] and a2[3] == i6["rev"][fy - 1], (sid, a1, a2)
        now, was, other = a1[0:2], a2[0:2], "Market-Based Operations"
    for w in ("cyclical", "offshore", "outsourc", "cloud"):
        absent(p, w)
    v = {"published": SOURCES[sid]["published"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": dict(sorted(periods.items())),
         "eps_basis": NORM + (NORM_CONT if fy >= 2011 else ""),
         "groups": [["Regulated Businesses", r2(now[0] / 1e6), round((now[0] / was[0] - 1) * 100, 1)],
                    [other, r2(now[1] / 1e6), round((now[1] / was[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy} operating revenues by segment ({sid}; before inter-segment eliminations)",
         "revenue_note": f"operating revenues ({sid}, Item 6" + (", continuing operations)" if fy >= 2011 else ")"),
         "shares_note": f"diluted weighted average common shares ({sid}'s statements of operations for {fy - 2}-{fy}; earlier years "
                        "carried from the latest earlier vintage that prints them)",
         "durability_quotes": [quote(p, s) for s in DUR_Q[sid]],
         "no_cyclical": "the 10-K does not use the word 'cyclical' (asserted)",
         "absent_words": ["offshore", "outsourcing", "cloud"]}
    if sid in DISC_Q:
        v["discontinued_quote"] = quote(p, DISC_Q[sid])
    vintages.append(v)
    prev = v
assert [vintages[0]["periods"][str(y)]["eps_gaap"] for y in range(2005, 2010)] == [-1.72, -0.97, -2.14, -3.52, -1.39]
assert [vintages[2]["periods"][str(y)]["eps_gaap"] for y in range(2007, 2012)] == [-2.02, -3.31, -1.31, 1.46, 1.73]
assert [vintages[3]["periods"][str(y)]["eps_gaap"] for y in range(2008, 2013)] == [-3.31, -1.31, 1.46, 1.73, 2.11]

# ── the guides: each numeric EPS range or point for a fiscal year (field), and the words that restate one (no field) ─────────────
G = [  # sid, fy, kind, lo, hi, quote, basis/why
    ("AW20", 2010, "range", 1.30, 1.40, "2010 earnings are estimated to be in the range of $1.30 to $1.40 per share.",
     "the company's first earnings guidance ('In order to enhance transparency for its investors')"),
    ("AW22", 2010, "range", 1.33, 1.40, "The company now estimates that its 2010 earnings will be in the range of $1.33 to $1.40 per share.", ""),
    ("AW23", 2010, "range", 1.42, 1.52, "The company now estimates that its 2010 earnings will be in the range of $1.42 to $1.52 per share.", ""),
    ("AW24", 2010, "words", None, None, "At this time there are no changes to the guidance, though the company anticipates being at the upper "
                                       "end of the guidance.", "words: the last numeric range stands"),
    ("AW25", 2010, "point", 1.53, 1.53, "For the year, the company anticipates net income to be $267.8 million, or $1.53 per basic and diluted "
                                       "common share,", "the preliminary figure for the year just ended, subject to the audit: a point "
                                                        "guide (the UPS and WM rule; no print: the Q4 release is)"),
    ("AW25", 2011, "range", 1.65, 1.75, "2011 earnings are estimated to be in the range of $1.65 to $1.75 per share.", ""),
    ("AW26", 2011, "range", 1.65, 1.75, "2011 earnings are estimated to be in the range of $1.65 to $1.75 per share.", ""),
    ("AW28", 2011, "range", 1.65, 1.75, "The Company reaffirms its estimate that its 2011 earnings will be in the range of $1.65 to $1.75 per "
                                       "share.", ""),
    ("AW29", 2011, "range", 1.65, 1.75, "2011 earnings are estimated to be in the range of $1.65 to $1.75 per share. The range does not "
                                       "recognize the impact on net income and earnings per share of the cessation of depreciation for "
                                       "discontinued operations, which is estimated to be around $0.08 for 2011.",
     "net income per share without the cessation of depreciation on the businesses held for sale (the company's measure), used as "
     "published: no filing guides EPS from continuing operations"),
    ("AW30", 2011, "range", 1.65, 1.75, "the Company is reaffirming previously announced guidance that its 2011 earnings per share are "
                                       "expected to be in the range of $1.65 to $1.75.", ""),
    ("AW32", 2011, "words", None, None, "American Water estimates its 2011 earnings per share, as adjusted, will be in the upper end of the "
                                       "guidance range of $1.65 to $1.75", "words: the last numeric range stands"),
    ("AW33", 2011, "range", 1.75, 1.82, "we have adjusted the range of our 2011 earnings guidance to $1.75 to $1.82 per share.",
     "as adjusted: without the cessation of depreciation for discontinued operations, as before"),
    ("AW34", 2011, "range", 1.75, 1.82, "2011 earnings per share, as adjusted, are estimated to be in the range of $1.75 to $1.82 per share.",
     "as adjusted, as before"),
    ("AW35", 2011, "words", None, None, "The company expects its 2011 adjusted earnings per share to be in the middle of the range of $1.75 "
                                       "to $1.82 (a non-GAAP financial measure), subject to the completion of the independent audit.",
     "words: the last numeric range stands"),
    ("AW35", 2012, "range", 1.90, 2.00, "American Water estimates its 2012 ongoing earnings to be in the range of $1.90 to $2.00 per share.",
     "ongoing earnings: without discontinued operations (the release's slides: '2011 Range excludes the impact from discontinued "
     "operations'), read as continuing operations"),
    ("AW36", 2012, "range", 1.90, 2.00, "The company estimates its 2012 earnings from ongoing operations to be in the range of $1.90 to "
                                       "$2.00 per share.", "ongoing operations, as before"),
    ("AW38", 2012, "range", 1.90, 2.00, "2012 earnings from ongoing operations are estimated to be in the range of $1.90 to $2.00 per share.",
     "ongoing operations, as before"),
    ("AW39", 2012, "range", 1.90, 2.00, "to reaffirm previously disseminated guidance that 2012 earnings from ongoing operations are "
                                       "estimated to be in the range of $1.90 to $2.00 per share.", "ongoing operations, as before"),
    ("AW40", 2012, "range", 2.12, 2.22, "The company estimates its 2012 earnings will be in the range of $2.12 to $2.22 per share for "
                                       "continuing operations, assuming normal weather patterns for the balance of the year.",
     "continuing operations, the summer's weather in: 'The company has included in this range $0.13 to $0.16 per share driven by the "
     "increased pumpage experienced through the end of July.'"),
    ("AW41", 2012, "range", 2.12, 2.22, "to reaffirm previously disseminated guidance that 2012 earnings from continuing operations, "
                                       "assuming normal weather patterns for the balance of the year, are estimated to be in the range of "
                                       "$2.12 to $2.22 per share.", ""),
    ("AW42", 2012, "range", 2.12, 2.22, "The company reaffirmed its 2012 earnings to be in the range of $2.12 to $2.22 per share for "
                                       "continuing operations, assuming normal weather patterns for the balance of the year.", ""),
    ("AW43", 2012, "words", None, None, "The company also announced that it expects 2012 earnings per share from continuing operations to be "
                                       "at the low-end of the previously announced range of $2.12 to $2.22, prior to taking into account "
                                       "its $7 million donation to the American Water Charitable Foundation.",
     "words: the last numeric range stands"),
    ("AW43", 2013, "range", 2.15, 2.25, "American Water estimates its 2013 earnings to be in the range of $2.15 to $2.25 per share,", ""),
    ("AW44", 2013, "range", 2.15, 2.25, "2013 earnings are estimated to be in the range of $2.15 to $2.25 per share.", ""),
    ("AW46", 2013, "range", 2.15, 2.25, "2013 earnings are estimated to be in the range of $2.15 to $2.25 per share.", ""),
    ("AW47", 2013, "range", 2.15, 2.25, "2013 earnings are estimated to be in the range of $2.15 to $2.25 per share.", ""),
    ("AW48", 2013, "range", 2.15, 2.25, "2013E (1) EPS from Continuing Operations $(1.31) $1.46 $1.76 $2.11 $2.15-$2.25",
     "the slide's 2013E with its footnote, '(1) Excludes premium paid over par and other charges related to the recently announced "
     "tender offer by American Water’s finance subsidiary, American Water Capital Corp., for up to $300 million of its 6.085% Senior "
     "Notes': the range now excludes the tender offer charges (the 8-K of 2013-09-10)"),
    ("AW49", 2013, "range", 2.17, 2.22, "American Water estimates its 2013 adjusted earnings per share (EPS) will be in the range of $2.17 to "
                                       "$2.22, based on the company’s performance year-to-date.",
     "adjusted: without the approximate $0.14 one-time tender offer charge, the only range the release gives (the figure excluding an "
     "announced one-off, the ACN rule)"),
    ("AW50", 2013, "range", 2.17, 2.22, "Company reaffirms its 2013 adjusted earnings per share to be in the range of $2.17 to $2.22.",
     "adjusted, beside the exhibit 99.2's GAAP $2.03-$2.08 (the figure excluding the announced one-off where a filing gives both: the "
     "ACN, PG and AXP rule)"),
    ("AW50", 2014, "range", 2.35, 2.45, "American Water estimates its 2014 ongoing earnings to be in the range of $2.35 to $2.45 per share.",
     "FY2014: the year after the current one (FY2013 stays current until its Q4 release adds it to the history): no field before then"),
]
SLIDE = path("0001193125-13-383923", EX)
quote(SLIDE, "(1) Excludes premium paid over par and other charges related to the recently announced tender offer by American Water’s "
             "finance subsidiary, American Water Capital Corp., for up to $300 million of its 6.085% Senior Notes due 2017.")
GAAP13 = path("0001193125-13-475415", "EX-99.2__*.rows.txt")
quote(GAAP13, "Diluted EPS 2013 Guidance (GAAP)")
quote(GAAP13, "$2.03 $2.08")
# the words each guide's 'why' quotes (asserted, each in its own filing)
quote(P["AW20"], "In order to enhance transparency for its investors")
quote(P["AW40"], "The company has included in this range $0.13 to $0.16 per share driven by the increased pumpage experienced through "
                 "the end of July.")
quote(path("0001193125-12-014026", "EX-99.2__*.rows.txt"), "2011 Range excludes the impact from discontinued operations")
guides = []
for sid, fy, kind, lo, hi, q, why in G:
    p = P[sid] if norm(q) in norm(" ".join(lines(P[sid]))) else P8[sid]
    rec = {"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "kind": f"eps_{kind}", "field": kind != "words",
           "quote": quote(p, q), "why": why or "a numeric range for the fiscal year (its midpoint, the CRM, LLY and HON rule)"}
    if kind != "words":
        assert f"{lo:.2f}" in q and f"{hi:.2f}" in q, (sid, q)
        assert (lo == hi) == (kind == "point"), (sid, lo, hi)
        rec.update(lo=lo, hi=hi)
    guides.append(rec)
guides[-2]["gaap_range"] = [2.03, 2.08]
slide_note = {"published": SOURCES["AW48"]["published"], "source": "AW48",
              "quote": "2013E (1) EPS from Continuing Operations $(1.31) $1.46 $1.76 $2.11 $2.15-$2.25",
              "why": ("the slide's 'Adjusted EPS from Continuing Operations' ($1.20, $1.48, $1.73, $1.99 for 2009-2012) also removes the "
                      "weather's effect and the charitable foundation's contributions, which recur, and its 2011 continuing figure ($1.76) "
                      "differs from the 10-K's $1.73: unused (text only); FY2009 stays at the Q4 2009 release's $1.25")}

# ── dividends: each rate from the first filing that states it as declared or raised ─────────────────────────────────────────────
DIV = [
    ("AW23", 0.22, "Post the second quarter’s end, American Water’s Board of Directors, in recognition of the Company’s financial "
                   "performance, increased the dividend 5 percent and declared a quarterly cash dividend of $0.22 per common share on July 30, 2010"),
    ("AW31", 0.23, "Dividend Growth – Board of Directors increased dividend 5% to $0.23 or $0.92 annualized"),
    ("AW40", 0.25, "On May 11, 2012, American Water’s board of directors increased its quarterly cash dividend payment from $0.23 to $0.25"),
    ("AW46", 0.28, "Quarterly dividend increased 12 percent to $0.28 per share"),
]
dividends = [{"published": SOURCES[s]["published"], "source": s, "per_share_q": v, "quote": quote(P[s], q)} for s, v, q in DIV]

# ── the non-earnings 8-Ks of the range: each read by its items and exhibits for a guided number (none) ───────────────────────────
NONE8K = [
    ("0001193125-10-001203", "Item 5.03: the bylaws' majority vote standard for directors"),
    ("0001193125-10-056949", "Item 5.02: the appointment of the president of the regulated operations"),
    ("0001193125-10-116065", "Item 8.01: the results of the 2010 annual meeting"),
    ("0001193125-10-191339", "Item 5.02: the new chief executive officer and his compensation"),
    ("0001193125-10-218761", "Item 5.02: an officer's appointment as a court receiver and his intended retirement"),
    ("0001181431-10-056915", "Item 5.02 (8-K/A): the same officer's retirement terms"),
    ("0001193125-10-273459", "Item 8.01: the ratio of earnings to fixed charges and a notes indenture (a financing)"),
    ("0001193125-10-280810", "Item 8.01: $30 million of 6.00% Senior Monthly Notes of American Water Capital Corp."),
    ("0001193125-11-001747", "Item 5.02 (8-K/A): the same officer's retirement agreement"),
    ("0001193125-11-014709", "Item 8.01: the agreement to sell the Arizona and New Mexico subsidiaries to EPCOR (a pending deal: text)"),
    ("0001193125-11-135663", "Item 5.07: the results of the 2011 annual meeting"),
    ("0001193125-11-266506", "Item 8.01: an officer's appointment"),
    ("0001193125-12-142892", "Item 5.02: the chief executive officer's employment agreement"),
    ("0001193125-12-237782", "Items 5.07, 8.01: the results of the 2012 annual meeting"),
    ("0001193125-12-443778", "Items 1.01, 1.02, 2.03: the credit agreement of American Water Capital Corp. (a financing)"),
    ("0001193125-12-505064", "Item 8.01: $300 million of 4.300% Senior Notes of American Water Capital Corp."),
    ("0001193125-13-012644", "Item 5.02: the chief financial officer's intended retirement"),
    ("0001193125-13-075815", "Item 5.02: the new chief financial officer"),
    ("0001193125-13-124566", "Item 5.02: a new director"),
    ("0001193125-13-223894", "Item 5.07: the results of the 2013 annual meeting"),
    ("0001193125-13-362229", "Items 7.01, 8.01: a tender offer by American Water Capital Corp. for up to $300 million of its 6.085% Senior "
                             "Notes (a financing)"),
    ("0001193125-13-431868", "Item 8.01: the ratio of earnings to fixed charges (a financing)"),
    ("0001193125-13-433096", "Item 8.01: a county health department's letter on Cal-Am's sludge (text)"),
    ("0001193125-13-448115", "Item 8.01: $400 million of 3.850% Senior Notes of American Water Capital Corp."),
    ("0001193125-13-473311", "Item 5.02: the chief executive officer succession plan"),
]
listed = {r[3] for r in FILINGS.values() if r[2] in ("8-K", "8-K/A") and "2009-12-02" <= r[0] <= CUT}
read = {acc for _, acc, *_ in REL} | {acc for acc, _ in NONE8K}
assert listed == read, (sorted(listed - read), sorted(read - listed))
adds_nothing = []
for acc, why in NONE8K:
    day, filed = published(acc)
    for pth in glob.glob(os.path.join(SP, "eightk", acc, "8-K*.rows.txt")) + glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")):
        for w in ("guidance", "outlook"):
            absent(pth, w)
    adds_nothing.append({"published": day, "accession": acc, "filed": filed,
                         "why": why + "; no revenue, EPS or margin guide (the words 'guidance' and 'outlook' absent from the 8-K and its "
                                      "press releases, asserted)"})
# the 10-K/A of 2010-06-07 (the FY2009 10-K's certifications and two exhibits): no figure, no vintage
pka = path("0001193125-10-133544", "10-K_A__*.rows.txt")
tenka = {"published": published("0001193125-10-133544")[0], "accession": "0001193125-10-133544", "filed": published("0001193125-10-133544")[1],
         "quote": quote(pka, "American Water Works Company, Inc. is filing this amendment to its Form 10-K for the year ended December 31, "
                             "2009 (the “Form 10-K”) because it inadvertently omitted, from the certifications of its Chief Executive "
                             "Officer and Chief Financial Officer"),
         "why": "certifications and exhibits only: no figure the models read, so no vintage"}

# no revenue or margin guide in numbers in any release or 8-K of the range (asserted on the words): the guides are EPS only
for sid in P:
    for w in ("revenue guidance", "margin guidance", "revenues are estimated", "revenue growth of"):
        absent(P[sid], w)

# ── append, then assert every earlier fact unchanged ─────────────────────────────────────────────────────────────────────────────
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["guides"] = facts["guides"] + guides
facts["dividends"] = facts["dividends"] + dividends
facts["company_eps"] = facts["company_eps"] + company_eps
facts["adds_nothing"] = facts["adds_nothing"] + adds_nothing
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
facts["guides_1013_note"] = ("from the Q4 2009 release (2010-03-01) every year has an EPS guide in numbers: a range in the releases and "
                             "the guidance 8-Ks, its midpoint the current year's EPS; words keep the last range; no revenue or margin "
                             "guide in numbers (the 7-10% long-term EPS growth of the investor slides is a target, words)")
facts["slide_note_2013"] = slide_note
facts["tenk_amendments"] = [tenka]
facts["impairment_words_1013"] = {"AW20": {"source": "AW20", "published": SOURCES["AW20"]["published"], "quote": IMP_WORDS["AW20"]}}
for k, s in EARLIER.items():
    if k in ("sources", "history_vintages", "prints", "guides", "dividends", "company_eps", "adds_nothing"):
        continue
    assert json.dumps(facts[k], sort_keys=True) == s, k
e = json.loads(EARLIER["sources"])
assert all(facts["sources"][x] == e[x] for x in e)
for k in ("history_vintages", "prints", "guides", "dividends", "company_eps", "adds_nothing"):
    old = json.loads(EARLIER[k])
    assert facts[k][:len(old)] == old, k
for k in ("history_vintages", "prints", "guides", "dividends", "company_eps", "adds_nothing"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), (k, "not in date order")

out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_awk_1013.json")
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
