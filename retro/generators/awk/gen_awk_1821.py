#!/usr/bin/env python3
"""Extend retro/facts/AWK.json with 2018-2021 (retro/README.md, "AWK 2018-2021"), from American Water Works Company, Inc.'s own filings.

Reads the sheet gen_awk.py, gen_awk_1013.py and gen_awk_1417.py wrote (2008-2017) and asserts every earlier fact unchanged (the AWK
2010-2013 and 2014-2017 pattern), then appends, from the filings accepted from 2018-01-01 to 2021-12-31:
  - the FY2017-FY2020 10-K vintages: Item 6's five years (operating revenues, net income and its diluted EPS) with the statements of
    operations' three years (operation and maintenance, the impairment charge, operating income, interest, pre-tax income, the
    provision, diluted shares); a year Item 6 prints but the statements do not carries its diluted shares, impairment and operating
    income from the latest earlier vintage that prints them; the ten fiscal years to the latest one (the years Item 6 no longer prints
    carried from the latest earlier vintage that reports them, back to the latest year less nine); each 10-K's own words for durability
    and for every live theme (`theme_reads`: OFFSHORE, CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, CRYPTO);
  - the 16 earnings releases (Q4 2017 to Q3 2021) as prints, each figure read from its own statement of operations by label (the
    impairment line where the statement prints one), the year-ago quarter as the release shows it (the Q4 ones with their full year
    until the 10-K: `fy_actual`);
  - the company's EPS excluding only listed one-offs, where a filing prints it per share (the ACN rule, as decided in 2008): FY2017 $3.03
    (the Tax Cuts and Jobs Act re-measurement, the Freedom Industries insurance settlement and the parent's early debt extinguishment),
    FY2018 $3.30 (the Keystone impairment charge, the Contract Services Group gain, the Freedom Industries recoveries and the TCJA
    re-measurement true-up), FY2019 $3.61 (the loss on the sale of Keystone and the Freedom Industries liability reduction); FY2020 is
    GAAP (the Q4 2020 release prints no adjusted figure);
  - the EPS guides: every numeric range for a fiscal year in a release or an 8-K (field), and the words that restate one (no field);
    where a filing gives an adjusted range beside the GAAP one, the adjusted range where every item it excludes is a listed one-off (the
    ACN, PG and AXP rule), the GAAP range where an excluded item recurs (2020's depreciation not recorded on the assets held for sale);
  - the dividends, each rate from the first filing that states it as declared (the Q1 releases);
  - the non-earnings 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/awk/gen_awk_1821.py --filings <dir> [--checklist <dir>/checklist_awk_1821.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_awk_1821.json

<dir> is an edgar.py folder with the 2018-2021 filings:
    edgar.py index 1410636 <dir>
    edgar.py fetch 1410636 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
Extending it (2022 on): a gen_awk_2226.py that reads this sheet, asserts every earlier fact unchanged and appends the later filings; the
Q4 2021 release and the FY2021 10-K (both 2022-02-16, after the close) come first: FY2021 carries the gain on the sale of the Homeowner
Services Group (closed 2021-12-09) and the New York sale (closed after the range); the FY2022 range of the Q3 2021 release ($4.39-4.49) is
already on the sheet, and the FY2021 10-K may drop Item 6 (then three statement years, the rest carried).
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
START, CUT = "2018-01-01", "2021-12-31"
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
assert max(p["published"] for p in facts["prints"]) <= "2017-12-31", "the sheet already holds later prints"
assert "guides_1821_note" not in facts, "the sheet already holds the 2018-2021 batch"
assert "theme_reads_note" in facts, "the 2014-2017 batch first"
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
REL = [  # sid, accession, fy, q (None: not a print), title, the exhibit that holds the guide (None: exhibit 99.1, else the 8-K)
    ("AW75", "0001410636-18-000003", None, None, "American Water statement on the impact of the Tax Cuts and Jobs Act on prior guidance (8-K "
                                                 "of 2018-01-02, Items 2.02 and 7.01, and its exhibit 99.1)", "8-K__*.rows.txt"),
    ("AW76", "0001193125-18-010518", None, None, "American Water updates its earnings guidance for the Tax Cuts and Jobs Act (8-K of "
                                                 "2018-01-16, Items 2.02 and 7.01, exhibits 99.1 and 99.2)", "8-K__*.rows.txt"),
    ("AW78", "0001410636-18-000077", 2017, 4, None, None),
    ("AW79", "0001193125-18-114793", None, None, "American Water investor presentation on the Pivotal Home Solutions acquisition and a "
                                                 "strategic update (8-K of 2018-04-12, Item 7.01, exhibit 99.1)", None),
    ("AW80", "0001410636-18-000112", 2018, 1, None, None),
    ("AW81", "0001410636-18-000144", 2018, 2, None, None),
    ("AW82", "0001410636-18-000170", 2018, 3, None, None),
    ("AW83", "0001193125-18-346545", None, None, "American Water announces next year's earnings guidance, affirms the current year's (8-K of "
                                                 "2018-12-11, Item 7.01, exhibits 99.1, the slides, and 99.2, the press release)",
     "EX-99.2__*.rows.txt"),
    ("AW85", "0001410636-19-000047", 2018, 4, None, None),
    ("AW86", "0001193125-19-046139", None, None, "American Water fourth quarter earnings call, corrected transcript and slides (8-K of "
                                                 "2019-02-21, Item 7.01, exhibits 99.1 and 99.2)", None),
    ("AW87", "0001410636-19-000081", 2019, 1, None, None),
    ("AW88", "0001410636-19-000148", 2019, 2, None, None),
    ("AW89", "0001410636-19-000160", 2019, 3, None, None),
    ("AW90", "0001193125-19-310224", None, None, "American Water announces next year's earnings guidance and its investor day, affirms the "
                                                 "current year's (8-K of 2019-12-10 after the close, Items 7.01 and 8.01, exhibit 99.3, "
                                                 "the press release, and 99.2, the slides)", "EX-99.3__*.rows.txt"),
    ("AW92", "0001410636-20-000042", 2019, 4, None, None),
    ("AW93", "0001410636-20-000081", 2020, 1, None, None),
    ("AW94", "0001410636-20-000120", 2020, 2, None, None),
    ("AW95", "0001410636-20-000146", 2020, 3, None, None),
    ("AW97", "0001193125-21-054733", 2020, 4, None, None),
    ("AW98", "0001410636-21-000114", None, None, "American Water affirms the current year's earnings guidance (8-K of 2021-03-03 after the "
                                                 "close, Item 7.01, on the New Jersey acquisition adjustments)", "8-K__*.rows.txt"),
    ("AW99", "0001410636-21-000148", 2021, 1, None, None),
    ("AW100", "0001410636-21-000190", 2021, 2, None, None),
    ("AW101", "0001193125-21-317012", 2021, 3, None, None),
]
QN = ["first", "second", "third", "fourth"]
P = {}
for sid, acc, fy, q, title, exh in REL:
    p = path(acc, exh) if exh else path(acc, EX)
    P[sid] = p
    if q:
        source(sid, acc, p, f"American Water {QN[q - 1]} quarter {fy} results (8-K, Item 2.02, exhibit 99.1)",
               f"Q{q} {fy} operating revenues, operation and maintenance, the impairment charge, operating income, interest, income "
               "before income taxes, EPS and shares (the consolidated statement of operations, the year-ago quarter as the release shows "
               "it), the EPS guide, the dividend")
    else:
        source(sid, acc, p, title, "the EPS guide (a numeric range or words; no revenue or margin guide in numbers)")

# ── the prints ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
Q_ROWS = {
    "rev": ["Operating revenues"], "om": ["Operation and maintenance"], "oi": ["Operating income"], "int": ["Interest, net"],
    "pti": ["Income before income taxes"], "tax": ["Provision for income taxes"],
}
IMP = ["Impairment charge"]
# the reconciling lines of the company's adjusted diluted EPS that are listed one-offs (asserted line by line); any other line (2020's
# depreciation related to the assets held for sale, which recurs while they are held) leaves GAAP standing for the print's EPS
ONE_OFF_WORDS = ("adjustment:", "adjustments:", "non-gaap adjustment:", "non-gaap adjustments:", "income tax impact", "net adjustment", "net adjustments", "net non-gaap adjustment",
                 "total net non-gaap adjustment", "total non-gaap adjustments", "total net non-gaap adjustments", "total net adjustments",
                 "freedom industries", "extinguishment of debt", "debt extinguishment", "tax cuts and jobs act", "tcja",
                 "contract services group", "impairment charge", "noncontrolling interest", "loss on sale of keystone")
RECURRING_ADJ = {"AW93": "Depreciation related to assets held for sale"}


def eps_print(p, st):
    """GAAP diluted EPS: the first row after the statement's 'Diluted earnings per share' heading."""
    L = lines(p)
    i = first(p, lambda x: x.startswith("Diluted earnings per"), st)
    nxt = L[i + 1].split("|")[0].strip()
    assert nxt in ("Net income attributable to common stockholders", "Net income attributable to common shareholders"), (p, nxt)
    return row(p, nxt, i + 1)


def adjusted(sid, p, gaap):
    """The company's adjusted diluted EPS where the release reconciles it and every reconciling line is a listed one-off (else None)."""
    L = lines(p)
    ks = [i for i, x in enumerate(L) if x.startswith("Adjusted diluted earnings per share") and "|" in x]
    if not ks:
        assert sid not in RECURRING_ADJ, sid
        return None
    k = ks[0]
    vals = row(p, L[k].split("|")[0].strip(), k)
    j = max(i for i in range(k) if re.match(r"^Net income attributable to common (stockholders|shareholders) \|", L[i]))
    assert abs(row(p, L[j].split("|")[0].strip(), j)[0] - gaap[0]) < 1e-9, (sid, "the reconciliation starts from the statement's EPS")
    labs = [x.split("|")[0].strip() for x in L[j + 1:k] if x.strip()]
    if sid in RECURRING_ADJ:
        assert RECURRING_ADJ[sid] in labs, (sid, labs)
        return None
    for lab in labs:
        assert any(w in lab.lower() for w in ONE_OFF_WORDS), (sid, lab)
    return vals


prints = []
for sid, acc, fy, q, title, exh in REL:
    if not q:
        continue
    p = P[sid]
    quarter = f"Q{q} {fy}"
    day, filed = published(acc)
    st = first(p, lambda x: x.startswith("Consolidated Statements of Operations"))
    k = unit(p, st)
    assert k == 1.0, sid
    g = {kk: row(p, labs, st) for kk, labs in Q_ROWS.items()}
    end = first(p, lambda x: x.startswith("Operating income |"), st)
    g["imp"] = row(p, IMP, st, stop=end) if has_row(p, IMP, st, end) else [0.0] * len(g["rev"])
    gaap = eps_print(p, st)
    ex = adjusted(sid, p, gaap)
    sh_at = first(p, lambda x: re.match(r"^Weighted[- ]average common shares outstanding", x) is not None, st)
    g["sh"] = row(p, "Diluted", sh_at)
    cash = row(p, "Cash and cash equivalents", st)
    rv, om, im, oi, it, pt = g["rev"], g["om"], g["imp"], g["oi"], g["int"], g["pti"]
    assert len(rv) >= 2 and len(pt) == len(g["tax"]) == len(rv) == len(im)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "om_m": om[0], "om_prior_m": om[1],
           "imp_m": im[0], "imp_prior_m": im[1], "oi_m": oi[0], "oi_prior_m": oi[1],
           "int_m": -it[0], "int_prior_m": -it[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": gaap[0], "eps_q_prior": gaap[1], "eps_x": ex[0] if ex else gaap[0], "eps_x_prior": ex[1] if ex else gaap[1],
           "dil_sh_m": g["sh"][0], "cash_m": cash[0]}
    opm = lambda o, i_, r: (o + i_) / r * 100
    om_g, rev_g, int_g = (om[0] / om[1] - 1) * 100, (rv[0] / rv[1] - 1) * 100, (it[0] / it[1] - 1) * 100
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": filed, "raw": raw,
          "sales_b": round(rv[0] / 1000, 4), "sales_pct": pct(rv[1], rv[0]),
          "om_gap_pp": round(om_g - rev_g, 1), "int_gap_pp": round(int_g - rev_g, 1),
          "op_margin_x": r2(opm(oi[0], im[0], rv[0])),
          "op_margin_x_bp": round((opm(oi[0], im[0], rv[0]) - opm(oi[1], im[1], rv[1])) * 100, 1),
          "pretax_margin_x": r2(opm(pt[0], im[0], rv[0])),
          "pretax_margin_x_bp": round((opm(pt[0], im[0], rv[0]) - opm(pt[1], im[1], rv[1])) * 100, 1),
          "eps_basis": ("the company's adjusted diluted EPS, excluding only listed one-offs (its reconciliation)" if ex and ex[:2] != gaap[:2]
                        else "GAAP diluted EPS (the release's statement; no listed one-off in either quarter, or an adjusted figure that "
                             "also removes a recurring item)"),
          "next_print": ""}
    if q == 4:      # the Q4 release's full year (the twelve-month columns) until the 10-K
        assert len(rv) == 4 and len(gaap) == 4, (sid, rv, gaap)
        yr = {kk: v[2:4] for kk, v in g.items()}
        benefit = 0.0
        if yr["imp"][0]:   # the impairment charge's tax benefit, from the Market-Based Businesses' reconciliation (millions)
            mb = first(p, lambda x: x.startswith("Market-Based Businesses Adjusted Net Income Reconciliation"))
            kr = first(p, lambda x: x.startswith("Keystone Impairment charge |"), mb)
            assert row(p, "Keystone Impairment charge", kr, 4)[2] == yr["imp"][0], sid
            benefit = -row(p, "Income tax impact", kr + 1, 4)[2]
            assert benefit == 15.0, (sid, benefit)
        pr["fy_actual"] = {
            "fy": fy, "eps_gaap": gaap[2], "eps_company": ex[2] if ex else gaap[2], "revenue_m": yr["rev"][0],
            "revenue_usd_b": round(yr["rev"][0] / 1000, 3), "pretax_m": yr["pti"][0], "impairment_m": yr["imp"][0],
            "pretax_x_m": yr["pti"][0] + yr["imp"][0], "tax_x_m": yr["tax"][0] + benefit,
            "net_income_x_m": yr["pti"][0] + yr["imp"][0] - yr["tax"][0] - benefit,
            "diluted_shares_m": yr["sh"][0], "pretax_margin_x": r2((yr["pti"][0] + yr["imp"][0]) / yr["rev"][0] * 100),
            "company_basis": "", "headline": "", "gaap_line": "",
            "restates": {"fy": fy - 1, "eps_company": ex[3] if ex else gaap[3], "eps_gaap": gaap[3], "quote": ""}}
    prints.append(pr)
for a, b in zip(prints, prints[1:] + [None]):
    a["next_print"] = f"the {b['quarter']} release" if b else "the Q4 2021 release"

# the Q4 releases' company figures (the ACN rule): each from its headline or reconciliation
HEAD = {
    "AW78": ("2017 diluted GAAP earnings per share at $2.38; adjusted diluted earnings per share (EPS) at $3.03 (a non-GAAP measure)",
             "the company's adjusted diluted EPS excluding the Tax Cuts and Jobs Act re-measurement charge, the Freedom Industries "
             "insurance settlement benefit and the parent's early debt extinguishment charge (listed one-offs)", 3.03),
    "AW85": ("Excluding the net adjustments identified in the table above, adjusted diluted earnings per share (a non-GAAP measure) were "
             "$3.30 in 2018, an increase of $0.27 per diluted share, or 8.9%, compared to adjusted 2017.",
             "the company's adjusted diluted EPS excluding the Keystone impairment charge, the gain on the sale of Contract Services Group "
             "contracts, the Freedom Industries settlement and insurance recoveries and the TCJA re-measurement true-up (listed "
             "one-offs)", 3.30),
    "AW92": ("For the year, excluding the Keystone loss and the favorable impact of $0.01 per diluted share related to an insurance "
             "settlement reflected in the first quarter, results were $653 million, or $3.61 per diluted share.",
             "the company's adjusted diluted EPS excluding the loss on the sale of Keystone and the Freedom Industries liability "
             "reduction (listed one-offs)", 3.61),
    "AW97": ("Strong 2020 results of $3.91 per share, an increase of 14% over 2019 results of $3.43 per share",
             "diluted EPS (GAAP; the release prints no adjusted figure for the year)", 3.91),
}
for pr in prints:
    if pr["q"] == 4:
        h, basis, v = HEAD[pr["source"]]
        a = pr["fy_actual"]
        a["headline"] = quote(P[pr["source"]], h)
        a["company_basis"] = basis
        assert a["eps_company"] == v, (pr["source"], a["eps_company"], v)
Q4 = {pr["fy"]: pr for pr in prints if pr["q"] == 4}
assert [(Q4[y]["fy_actual"]["eps_gaap"], Q4[y]["fy_actual"]["restates"]["eps_gaap"]) for y in (2017, 2018, 2019, 2020)] == \
    [(2.38, 2.62), (3.15, 2.38), (3.43, 3.15), (3.91, 3.43)]
Q4[2020]["fy_actual"]["restates"]["eps_company"] = None     # the Q4 2020 release prints no adjusted 2019: the company's $3.61 stands
Q4[2017]["fy_actual"]["gaap_line"] = quote(P["AW78"], "2017 GAAP earnings included a $0.07 per diluted share benefit from an insurance "
                                                      "settlement related to the Freedom Industries chemical spill, a $0.02 per diluted share "
                                                      "charge from early extinguishment of debt at the parent company and a $0.70 per diluted "
                                                      "share charge, resulting from the non-cash, after-tax re-measurement charge associated "
                                                      "with the enactment of the TCJA.")
Q4[2018]["fy_actual"]["gaap_line"] = quote(P["AW85"], "For the full year 2018, diluted earnings per share (GAAP) were $3.15, compared to "
                                                      "$2.38 in the same period of 2017, which includes the items identified in the table "
                                                      "above and discussed in greater detail in “Adjustments to GAAP ” below.")
Q4[2019]["fy_actual"]["gaap_line"] = quote(P["AW92"], "For the year ended Dec. 31, 2019, GAAP results were $621 million, or $3.43 per diluted "
                                                      "share, compared to $567 million, or $3.15 per diluted share, in 2018.")
Q4[2020]["fy_actual"]["gaap_line"] = Q4[2020]["fy_actual"]["headline"]

# ── the company's figures excluding only listed one-offs (the ACN rule, as decided in 2008), each with the AAPL FY2002 test ──────────
CE = [  # fy, eps, eps_gaap, sid, quote, excluding, the items' net effect after tax per share (the test: under half the year's EPS without
        # them; each item is also under half on its own)
    (2017, 3.03, 2.38, "AW78", HEAD["AW78"][0],
     "the Tax Cuts and Jobs Act re-measurement charge, the Freedom Industries insurance settlement benefit and the parent's early debt "
     "extinguishment charge", 0.65),
    (2018, 3.30, 3.15, "AW85", HEAD["AW85"][0],
     "the Keystone impairment charge, the gain on the sale of Contract Services Group contracts, the Freedom Industries settlement and "
     "insurance recoveries and the TCJA re-measurement true-up", 0.15),
    (2019, 3.61, 3.43, "AW92", HEAD["AW92"][0], "the loss on the sale of Keystone and the Freedom Industries liability reduction", 0.18),
]
company_eps = []
for fy, v, gv, sid, q, what, item in CE:
    assert abs(gv + item - v) < 0.015 and abs(item) < v / 2, (fy, v, gv, item)
    company_eps.append({"fy": fy, "eps": v, "eps_gaap": gv, "published": SOURCES[sid]["published"], "source": sid, "quote": q,
                        "excluding": what,
                        "one_off_test": f"the items, a net ${item:.2f} a share after tax, are under half of the year's ${v:.2f} without them "
                                        "(the AAPL FY2002 test and its mirror not met), so the year is kept at the company's figure"})

# ── the 10-K vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
TK = [  # sid, accession, fy
    ("AW77", "0001410636-18-000076", 2017),
    ("AW84", "0001410636-19-000041", 2018),
    ("AW91", "0001410636-20-000040", 2019),
    ("AW96", "0001410636-21-000101", 2020),
]
I6 = {"rev": ["Operating revenues"],
      "inc": ["Income from continuing operations (a)", "Net income attributable to common shareholders (a)",
              "Net income attributable to common shareholders"],
      "eps": ["Income from continuing operations per diluted common share (a)",
              "Net income attributable to common shareholders per diluted common share (a)",
              "Net income attributable to common shareholders per diluted common share"]}
ST = {"om": ["Operation and maintenance"], "oi": ["Operating income"], "int": ["Interest, net"],
      "pti": ["Income before income taxes"], "tax": ["Provision for income taxes"],
      "inc": ["Net income attributable to common stockholders", "Net income attributable to common shareholders"]}
DUR_Q = {   # (usage, weather, regulation): the builder's 'why' reads them in this order
    "AW77": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Weather that is hotter and drier than average generally increases operating revenues whereas, weather that is cooler and/or "
             "wetter than average generally serves to suppress customer water demand and can reduce water operating revenues.",
             "The operations of our Regulated Businesses are generally subject to economic regulation by PUCs in the state in which they "
             "operate, with the primary responsibility of the PUCs to promote the overall public interest by balancing the interest of "
             "customers and utility investors."],
    "AW84": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Weather that is hotter and drier than average generally increases operating revenues, whereas, weather that is cooler and/or "
             "wetter than average generally serves to suppress customer water demand and can reduce water operating revenues.",
             "The operations of our Regulated Businesses are generally subject to economic regulation by PUCs in the state in which they "
             "operate, with the primary responsibility of the PUCs to promote the overall public interest by balancing the interest of "
             "customers and utility investors."],
    "AW91": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Weather that is hotter and/or drier than average generally increases operating revenues, whereas, weather that is cooler "
             "and/or wetter than average generally serves to suppress customer water demand and can reduce water operating revenues.",
             "Our Regulated Businesses provide water and wastewater services to our customers through subsidiaries that are subject to "
             "regulation by state PUCs."],
    "AW96": ["In addition, billings permitted by state PUCs typically are, to a considerable extent, based on the volume of water usage in "
             "addition to a minimum base rate.",
             "Weather that is hotter and/or drier than average generally increases operating revenues, whereas, weather that is cooler "
             "and/or wetter than average generally serves to suppress customer water demand and can reduce water operating revenues.",
             "Our Regulated Businesses provide water and wastewater services to our customers through subsidiaries that are subject to "
             "regulation by state PUCs."],
}
# each live theme read on the vintage's own words (`theme_reads`): absences asserted, presences quoted
SHALE = {"AW77": "Keystone Clearwater Solutions, LLC (“Keystone”), which provides customized water service and management solutions for "
                 "natural gas exploration and production companies and customers in the municipal water services market.",
         "AW84": "Keystone Clearwater Solutions, LLC (“Keystone”), which provides customized water transfer services for shale natural gas "
                 "exploration and production companies.",
         "AW91": "Previously, the Company provided customized water transfer services for shale natural gas exploration and production "
                 "companies through its Keystone Clearwater Solutions, LLC (“Keystone”) operations.",
         "AW96": "Keystone provided water transportation services to shale natural gas exploration and production customers in the "
                 "Appalachian Basin."}
GHG = {"AW77": "Lowered our greenhouse gas emissions by approximately 26% since our base year of 2007.",
       "AW84": "Lowered our greenhouse gas emissions through December 31, 2017 by approximately 31% since our base year of 2007 with a goal "
               "of reducing 40% by 2025.",
       "AW91": "The Company lowered its greenhouse gas emissions through December 31, 2018 by approximately 31% since its base year of 2007 "
               "with a goal of achieving a 40% reduction by 2025.",
       "AW96": "The Company clarified its existing goal to reduce by more than 40% its greenhouse gas (“GHG”) emissions by 2025, from a "
               "2007 baseline as an absolute measurement of its scope 1 (direct) emissions, and scope 2 (indirect, derived from the "
               "Company’s purchases of energy) emissions."}
EPS_NOTE = {  # each vintage's own years only (no later year's figure: the self-text scan)
    2017: ("; from the FY2017 10-K the history holds the ten fiscal years to the latest one, and FY2017 is at the company's figure "
           "without the Tax Cuts and Jobs Act re-measurement charge, the Freedom Industries insurance settlement benefit and the parent's "
           "early debt extinguishment charge (the Q4 2017 release's $3.03)"),
    2018: ("; FY2018 at the company's figure without the Keystone impairment charge, the gain on the sale of Contract Services Group "
           "contracts, the Freedom Industries recoveries and the TCJA re-measurement true-up (the Q4 2018 release's $3.30)"),
    2019: ("; FY2019 at the company's figure without the loss on the sale of Keystone and the Freedom Industries liability reduction "
           "(the Q4 2019 release's $3.61)"),
    2020: "; FY2020 GAAP (the Q4 2020 release prints no adjusted figure for the year)",
}
CLOUD_STD = {"AW84": "Implementation Costs Incurred in a Cloud Computing Arrangement that is a Service Contract"}
OUTSOURCE = "In many cases, we outsource administration of certain functions to vendors that could be targets of cyber attacks."
LISTING_FY = int(facts["listing_date"][:4])
assert LISTING_FY == 2008
prev = facts["history_vintages"][-1]
assert prev["source"] == "AW69", prev["source"]
vintages = []
for sid, acc, fy in TK:
    p = path(acc, "10-K__*.rows.txt")
    source(sid, acc, p, f"American Water Works Company, Inc. Form 10-K for the year ended December 31, {fy}",
           f"Item 6's selected financial data {fy - 4}-{fy}, the statements of operations {fy - 2}-{fy}, the segment revenues, the "
           "business and risk-factor words")
    s6 = first(p, lambda x: x in ("ITEM 6. | SELECTED FINANCIAL DATA", "ITEM 6. SELECTED FINANCIAL DATA"))
    hdr6 = "(In millions, except per share data) | " + " | ".join(str(y) for y in range(fy, fy - 5, -1))
    assert lines(p)[s6 + 2] == hdr6, lines(p)[s6:s6 + 4]
    CHECK.setdefault(p, []).append(hdr6)
    years6 = list(range(fy, fy - 5, -1))
    stop6 = first(p, lambda x: x.startswith("ITEM 7."), s6)
    i6 = {kk: dict(zip(years6, row(p, labs, s6, 5, stop6))) for kk, labs in I6.items()}
    hdr3 = f"{fy} | {fy - 1} | {fy - 2}"
    L = lines(p)
    t8 = first(p, lambda x: x == "Consolidated Statements of Operations", first(p, lambda x: x.upper().startswith("ITEM 8.")))
    sst = next(i for i in range(t8, len(L) - 2) if L[i] == hdr3 and L[i + 1].startswith("Operating revenues |")
               and any(z.startswith("Operation and maintenance |") for z in L[i + 2:i + 4]))
    CHECK.setdefault(p, []).append(hdr3)
    assert "in millions" in " ".join(L[t8:sst]).lower(), L[t8:sst]
    yrs3 = [fy, fy - 1, fy - 2]
    st = {kk: dict(zip(yrs3, row(p, labs, sst, 3))) for kk, labs in ST.items()}
    st["rev"] = dict(zip(yrs3, row(p, "Operating revenues", sst, 3)))
    oend = first(p, lambda x: x.startswith("Operating income |"), sst)
    st["imp"] = dict(zip(yrs3, row(p, IMP, sst, 3, oend))) if has_row(p, IMP, sst, oend) else {y: 0.0 for y in yrs3}
    sh_at = first(p, lambda x: re.match(r"^Weighted[- ]average common shares outstanding", x) is not None, sst)
    st["sh"] = dict(zip(yrs3, row(p, "Diluted", sh_at, 3)))
    periods = {}
    for y in years6:
        for kk in ("rev", "inc"):        # Item 6 and the statements agree on every year both print (asserted)
            if y in st[kk]:
                assert abs(i6[kk][y] - st[kk][y]) < 1e-6, (sid, kk, y, i6[kk][y], st[kk][y])
        in_st = y in yrs3
        old = prev["periods"].get(str(y))
        assert in_st or old is not None, (sid, y)
        sh, sh_src = (st["sh"][y], sid) if in_st else (old["diluted_shares_m"], old.get("shares_from", prev["source"]))
        imp = st["imp"][y] if in_st else old["impairment_m"]
        oi_v = st["oi"][y] if in_st else old["operating_income_m"]
        q_ = {"revenue_m": i6["rev"][y], "om_m": st["om"][y] if in_st else None, "impairment_m": imp, "operating_income_m": oi_v,
              "interest_m": -st["int"][y] if in_st else None, "pretax_m": st["pti"][y] if in_st else None,
              "tax_m": st["tax"][y] if in_st else None, "income_cont_m": i6["inc"][y], "eps_gaap": i6["eps"][y],
              "diluted_shares_m": sh}
        loss = q_["eps_gaap"] <= 0
        assert not loss, (sid, y)
        if not in_st:     # a year outside the statements: an earlier vintage's statements tested it (kept)
            assert old["one_off_test"]["kept"], (sid, y)
        distorted = in_st and q_["impairment_m"] > q_["pretax_m"]
        q_["one_off_test"] = {"impairment_m": r2(q_["impairment_m"]), "pretax_m": r2(q_["pretax_m"]) if in_st else None,
                              "pretax_without_m": r2(q_["pretax_m"] + q_["impairment_m"]) if in_st else None,
                              "loss": loss, "distorted": distorted, "kept": not loss and not distorted}
        if sh_src != sid:
            q_["shares_from"] = sh_src
        periods[str(y)] = q_
    # the ten fiscal years to the latest one (new for AWK, the house rule): the years Item 6 no longer prints, from the latest year less
    # nine (2008, the listing's fiscal year, at the earliest), carried from the latest earlier vintage that reports them
    for y in range(max(LISTING_FY, fy - 9), min(years6)):
        q_ = dict(prev["periods"][str(y)])
        q_["carried_from"] = q_.get("carried_from", prev["source"])
        periods[str(y)] = q_
    assert len(periods) == 10 and min(int(y) for y in periods) == fy - 9, (sid, sorted(periods))
    # the segment revenues (display): the segment note's two latest years
    segs = []
    for i, x in enumerate(L):
        c = [z.strip() for z in x.split("|")]
        if c[0] == "Operating revenues" and len(c) == 5 and i > sst:
            v = [num(z) for z in c[1:]]
            if abs(v[3] - st["rev"][fy]) < 1e-6 or abs(v[3] - st["rev"][fy - 1]) < 1e-6:
                segs.append((i, v))
    (i1, a1), (i2, a2) = segs[0], segs[1]
    assert abs(a1[3] - st["rev"][fy]) < 1e-6 and abs(a2[3] - st["rev"][fy - 1]) < 1e-6, (sid, a1, a2)
    assert L[i1 - 1] == "RegulatedBusinesses | Market-BasedBusinesses | Other | Consolidated" and L[i1 - 2] == str(fy), (sid, L[i1 - 2:i1])
    CHECK.setdefault(p, []).extend([L[i1], L[i2]])
    for w in ("cyclical", "offshore", "e-commerce", "ecommerce", "streaming", "electric vehicle", "cryptocurrenc", "blockchain", "bitcoin",
              "digital currenc", "climate change"):
        absent(p, w)
    crypto_n = " ".join(L).lower().count("crypto")
    assert crypto_n == " ".join(L).lower().count("cryptosporidium") >= 1, (sid, "a 'crypto' that is not Cryptosporidium")
    if sid not in CLOUD_STD:
        absent(p, "cloud")
    reads = {
        "OFFSHORE": (f"the 10-K's one 'outsource' is American Water's own use of vendors: '{quote(p, OUTSOURCE)}' (no 'offshore', "
                     "asserted): out of scope"),
        "CLOUD": ("the 10-K does not use the word 'cloud' (asserted)" if sid not in CLOUD_STD else
                  f"the 10-K's cloud words are an accounting standard it lists, '{quote(p, CLOUD_STD[sid])}': out of scope"),
        "ECOMMERCE": "the 10-K does not use the words 'e-commerce' or 'ecommerce' (asserted): out of scope",
        "STREAMING": "the 10-K does not use the word 'streaming' (asserted): out of scope",
        "ENERGY_TRANSITION": ("American Water holds no oil, gas or coal reserves and no refinery; its exposure is water services for gas "
                              f"producers, '{quote(p, SHALE[sid])}', a service provider's (the BKR, TRGP and OKE reading), and its "
                              f"greenhouse gas words are its own emissions: '{quote(p, GHG[sid])}': out of scope"),
        "EV": "the 10-K does not use the words 'electric vehicle' (asserted): out of scope (no fuel, car or parts business)",
        "CRYPTO": ("the 10-K's only 'crypto' is cryptosporidium, a pathogen its water systems treat for; no 'cryptocurrency', "
                   "'blockchain', 'bitcoin' or 'digital currency' (asserted): out of scope (no payments or banking business)"),
    }
    v = {"published": SOURCES[sid]["published"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": dict(sorted(periods.items())),
         "eps_basis": prev["eps_basis"] + EPS_NOTE[fy],
         "groups": [["Regulated Businesses", r2(a1[0] / 1000), round((a1[0] / a2[0] - 1) * 100, 1)],
                    ["Market-Based Businesses", r2(a1[1] / 1000), round((a1[1] / a2[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy} operating revenues by segment ({sid}; before inter-segment eliminations)",
         "revenue_note": f"operating revenues ({sid}, Item 6, in millions; {fy - 9}-{min(years6) - 1} carried from the latest earlier "
                         "vintage that reports them)",
         "carried_note": f"{fy - 9}-{min(years6) - 1}, which Item 6 no longer prints, carried from the latest earlier vintage that reports "
                         "them (`carried_from`; the ten fiscal years to the latest one)",
         "shares_note": f"diluted weighted average common shares ({sid}'s statements of operations for {fy - 2}-{fy}, in millions; earlier "
                        "years carried from the latest earlier vintage that prints them)",
         "durability_quotes": [quote(p, s) for s in DUR_Q[sid]],
         "no_cyclical": "the 10-K does not use the word 'cyclical' (asserted)",
         "absent_words": ["offshore"] + (["cloud"] if sid not in CLOUD_STD else []),
         "theme_reads": reads}
    if fy >= 2018:
        v["asu_note"] = ("the 10-K's statements for 2017 on are on ASU 2017-07 (non-operating benefit costs outside operating income), "
                         "so 2017's operation and maintenance and operating income differ from the FY2017 10-K's, as published")
    vintages.append(v)
    prev = v
assert [vintages[0]["periods"][str(y)]["eps_gaap"] for y in range(2008, 2018)] == [-3.31, -1.31, 1.46, 1.72, 2.10, 2.07, 2.39, 2.64,
                                                                                    2.62, 2.38]
assert [vintages[3]["periods"][str(y)]["eps_gaap"] for y in range(2011, 2021)] == [1.72, 2.10, 2.07, 2.39, 2.64, 2.62, 2.38, 3.15,
                                                                                    3.43, 3.91]
assert vintages[1]["periods"]["2018"]["impairment_m"] == 57.0 and vintages[3]["periods"]["2018"]["impairment_m"] == 57.0
assert (vintages[0]["periods"]["2017"]["om_m"], vintages[1]["periods"]["2017"]["om_m"]) == (1378.0, 1369.0)

# ── the guides: each numeric EPS range for a fiscal year (field), and the words that restate one (no field) ──────────────────────────
NEXT = lambda y: (f"FY{y}: the year after the current one (FY{y - 1} stays current until its Q4 release adds it to the history): no field "
                  "before then")
ADJ_WHY = ("adjusted: without {what}, beside the GAAP ${g0:.2f}-${g1:.2f} with them (the figure excluding the announced one-offs where a "
           "filing gives both: the ACN, PG and AXP rule)")
HOS_Q = ("This guidance range assumes normal weather for the remainder of the year and does not reflect any estimated impact from the "
         "sale of HOS, which is expected to close in the fourth quarter of 2021.")
TCJA17 = "the Tax Cuts and Jobs Act re-measurement charge, the Freedom Industries insurance benefit and the parent's debt extinguishment charge"
G = [  # sid, fy, kind, lo, hi, quote, why, gaap range (or None), adjusted range shown only (or None)
    ("AW75", 2017, "words", None, None, "The Company cannot currently estimate or quantify the impact of the enactment of the TCJA or any "
                                       "Related Interpretations, if and when issued, on the Company Guidance.",
     "words: the last numeric range stands (the TCJA's effect not yet estimated)", None, None),
    ("AW76", 2017, "range", 3.00, 3.06, "Affirmed 2017 Adjusted EPS guidance range (1) | $3.00 to $3.06",
     ADJ_WHY.format(what=TCJA17, g0=1.93, g1=2.55), [1.93, 2.55], None),
    ("AW76", 2018, "range", 3.22, 3.32, "American Water’s 2018 GAAP EPS guidance range, including the estimated impacts of the TCJA, is "
                                       "$3.22 to $3.32 per diluted share, which is affirmed from its Initial Guidance.", NEXT(2018), None, None),
    ("AW78", 2018, "range", 3.22, 3.32, "American Water has affirmed its 2018 earnings guidance to be in the range of $3.22 - $3.32 per "
                                       "diluted share.", "", None, None),
    ("AW79", 2018, "range", 3.22, 3.32, "Affirming 2018 EPS guidance range of $3.22 - $3.32", "", None, None),
    ("AW80", 2018, "range", 3.22, 3.32, "American Water has affirmed its 2018 earnings guidance to a GAAP range of $3.22 - $3.32 per "
                                       "diluted share.", "", None, None),
    ("AW81", 2018, "range", 3.22, 3.32, "Excluding this benefit, the company affirms its 2018 earnings guidance to a non-GAAP range of "
                                       "$3.22 - $3.32 per diluted share.",
     ADJ_WHY.format(what="the Freedom Industries insurance settlement benefit", g0=3.30, g1=3.40), [3.30, 3.40], None),
    ("AW82", 2018, "range", 3.27, 3.32, "Excluding these items, the company's 2018 adjusted (non-GAAP) earnings guidance range is $3.27 - "
                                       "$3.32 per diluted share.",
     ADJ_WHY.format(what="the Contract Services Group gain, the Keystone impairment charge and the Freedom Industries insurance benefit",
                    g0=3.19, g1=3.24), [3.19, 3.24], None),
    ("AW83", 2018, "range", 3.27, 3.32, "Excluding these items, the company’s 2018 adjusted (non-GAAP) earnings guidance range is $3.27 - "
                                       "$3.32 per diluted share.", "adjusted, as before (GAAP $3.19-$3.24 beside it)", [3.19, 3.24], None),
    ("AW83", 2019, "range", 3.54, 3.64, "American Water estimates its 2019 earnings to be in the range of $3.54 to $3.64 per diluted share.",
     NEXT(2019), None, None),
    ("AW85", 2019, "range", 3.54, 3.64, "American Water has affirmed its 2019 earnings guidance to be in the range of $3.54 - $3.64 per "
                                       "diluted share.", "", None, None),
    ("AW86", 2019, "range", 3.54, 3.64, "Turning to slide 19, we are today affirming our 2019 EPS guidance range of $3.54 to $3.64 per "
                                       "share.", "the filed call transcript's affirmation (a numeric range)", None, None),
    ("AW87", 2019, "range", 3.54, 3.64, "Excluding the benefit noted the EPS table above, the company's 2019 adjusted (non-GAAP) earnings "
                                       "guidance range is $3.54 - $3.64 per diluted share.",
     ADJ_WHY.format(what="the Freedom Industries liability reduction", g0=3.55, g1=3.65), [3.55, 3.65], None),
    ("AW88", 2019, "range", 3.54, 3.64, "Excluding the benefit in the first quarter of 2019 noted above, the Company's 2019 adjusted "
                                       "(non-GAAP) earnings guidance range is $3.54 - $3.64 per diluted share.",
     "adjusted, as before (GAAP $3.55-$3.65 beside it)", [3.55, 3.65], None),
    ("AW89", 2019, "range", 3.56, 3.64, "Excluding the benefit in the first quarter of 2019 noted above, the Company's 2019 updated "
                                       "adjusted (non-GAAP) earnings guidance range is $3.56 - $3.64 per share.",
     ADJ_WHY.format(what="the Freedom Industries liability reduction", g0=3.57, g1=3.65), [3.57, 3.65], None),
    ("AW90", 2019, "range", 3.56, 3.64, "Excluding the item set forth in the table, the company’s 2019 adjusted (non-GAAP) earnings "
                                       "guidance range is $3.56 - $3.64 per diluted share.",
     "adjusted, as before (GAAP $3.57-$3.65 beside it, which does not reflect the New York sale agreed on 2019-11-20)", [3.57, 3.65], None),
    ("AW90", 2020, "range", 3.79, 3.89, "American Water estimates its 2020 earnings to be in the range of $3.79 to $3.89 per diluted share.",
     NEXT(2020), None, None),
    ("AW92", 2020, "range", 3.79, 3.89, "The Company has affirmed its 2020 earnings guidance range of $3.79 - $3.89 per diluted share.", "",
     None, None),
    ("AW93", 2020, "range", 3.85, 3.95, "The Company expects its 2020 earnings to be in the range of $3.85 - $3.95 per share on a GAAP basis.",
     "GAAP: the adjusted $3.79-$3.89 beside it adds back the depreciation not recorded on the New York assets held for sale, which recurs "
     "every quarter they are held, so it does not exclude only one-offs (the NEM, LYB and DOW reading of a measure removing a recurring "
     "item; the GAAP range stands)", None, [3.79, 3.89]),
    ("AW94", 2020, "range", 3.79, 3.89, "The Company expects its 2020 earnings to be in the range of $3.79 per share to $3.89 per share on a "
                                       "GAAP basis.", "GAAP, with the depreciation not recorded on the assets held for sale and the estimated "
                                                      "effect of the COVID-19 pandemic in, as published", None, None),
    ("AW95", 2020, "range", 3.87, 3.93, "The Company now expects its 2020 earnings to be in the range of $3.87 per share to $3.93 per share, "
                                       "up from the previous guidance range of $3.79 per share to $3.89 per share.", "GAAP, as published",
     None, None),
    ("AW97", 2021, "range", 4.18, 4.28, "2021 earnings guidance range of $4.18 to $4.28 per share", "", None, None),
    ("AW98", 2021, "range", 4.18, 4.28, "Effective March 3, 2021, the Company is affirming its 2021 earnings per share (“EPS”) guidance "
                                       "range of $4.18 to $4.28 per share", "", None, None),
    ("AW99", 2021, "range", 4.18, 4.28, "2021 earnings guidance range of $4.18 to $4.28 per share affirmed", "", None, None),
    ("AW100", 2021, "range", 4.18, 4.28, "The Company affirms its 2021 earnings per share guidance range of $4.18 to $4.28.", "", None, None),
    ("AW101", 2021, "range", 4.18, 4.28, "The Company affirms its 2021 earnings per share guidance range of $4.18 to $4.28.",
     "as published ('" + HOS_Q + "'), without the then pending sale of the Homeowner Services Group (the pending-deal rule: a deal "
     "is text until it closes)", None, None),
    ("AW101", 2022, "range", 4.39, 4.49, "2022 diluted EPS guidance range of $4.39 to $4.49 established, reflective of continued growth of "
                                        "the Regulated Businesses and announced sale of HOS", NEXT(2022), None, None),
]
quote(P["AW81"], "American Water is providing its 2018 earnings guidance GAAP range of $3.30 - $3.40 per diluted share, which includes an "
                 "$0.08 per diluted share benefit of the company's settlement with its general liability insurance carrier relating the "
                 "Freedom Industries chemical spill class action litigation in West Virginia.")
quote(P["AW82"], "American Water has narrowed its 2018 earnings guidance GAAP range of $3.19 - $3.24 per diluted share, which includes the "
                 "non-GAAP adjustments discussed above.")
quote(P["AW93"], "Excluding the adjustment presented in the table above under “Consolidated Results” and discussed in greater detail in "
                 "“Non-GAAP Financial Measures” below, the Company’s 2020 adjusted (non-GAAP) earnings guidance range is $3.79 - $3.89 per "
                 "share")
quote(P["AW101"], HOS_Q)
guides = []
for sid, fy, kind, lo, hi, q, why, gr, adj in G:
    acc = SOURCES[sid]["accession"]
    rec = {"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "kind": f"eps_{kind}", "field": kind != "words",
           "quote": quote_acc(acc, q), "why": why or "a numeric range for the fiscal year (its midpoint, the CRM, LLY and HON rule)"}
    if kind != "words":
        assert f"{lo:.2f}" in q and f"{hi:.2f}" in q, (sid, q)
        rec.update(lo=lo, hi=hi)
        if gr:
            rec["gaap_range"] = gr
        if adj:
            rec["adjusted_range"] = adj
    guides.append(rec)
assert [g["published"] for g in guides] == sorted(g["published"] for g in guides)

# ── dividends: each rate from the first filing that states it as declared (the Q1 releases) ─────────────────────────────────────────
DIV = [
    ("AW80", 0.455, "On Apr 20, 2018, American Water’s board of directors declared a quarterly cash dividend payment of $0.455 per share of "
                    "common stock, payable on Jun 1, 2018, to all stockholders of record as of May 11, 2018."),
    ("AW87", 0.50, "On April 17, 2019, American Water’s board of directors declared a quarterly cash dividend payment of $0.50 per share of "
                   "common stock, payable on June 4, 2019, to all shareholders of record as of May 13, 2019."),
    ("AW93", 0.55, "On April 29, 2020, the Company’s board of directors declared a quarterly cash dividend payment of $0.55 per share of "
                   "common stock, payable on June 2, 2020, to all shareholders of record as of May 12, 2020."),
    ("AW99", 0.6025, "On April 28, 2021, the Company’s board of directors declared a quarterly cash dividend payment of $0.6025 per share of "
                     "common stock, payable on June 1, 2021, to all shareholders of record as of May 11, 2021."),
]
dividends = [{"published": SOURCES[s]["published"], "source": s, "per_share_q": v, "quote": quote(P[s], q)} for s, v, q in DIV]

# ── the non-earnings 8-Ks of the range: each read by its items and exhibits for a guided number (none) ───────────────────────────
NONE8K = [  # accession, why, words allowed: g 'earnings guidance' (an agenda, no figure), e 'earnings per share' (forward-looking words)
    ("0001410636-18-000025", "Item 5.02: director matters", ""),
    ("0001410636-18-000041", "Item 5.02: director matters", ""),
    ("0001410636-18-000088", "Items 1.01, 2.03, 8.01: the credit agreement and commercial paper program of American Water Capital Corp. (a "
                             "financing)", ""),
    ("0001193125-18-114246", "Items 1.01, 7.01: the agreement to acquire Nicor Energy Services Company (Pivotal Home Solutions) from "
                             "Southern Company Gas (a pending deal: text until it closes)", ""),
    ("0001193125-18-118553", "Items 1.01, 8.01: the forward sale agreements for 2,320,000 shares that finance the Pivotal acquisition (the "
                             "shares reach the diluted counts when issued, as published)", ""),
    ("0001410636-18-000116", "Items 5.07, 8.01: the 2018 annual meeting", ""),
    ("0001410636-18-000137", "Items 7.01, 8.01: the Pivotal Home Solutions acquisition closed (in the figures from then, as published)", ""),
    ("0001193125-18-243833", "Item 8.01: Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001410636-18-000163", "Item 8.01: the New Jersey commission's approval of a rate case settlement (no figure for a fiscal year's EPS)", ""),
    ("0001410636-19-000082", "Item 5.02: officer and director matters", ""),
    ("0001410636-19-000087", "Items 5.07, 8.01: the 2019 annual meeting", ""),
    ("0001193125-19-144941", "Item 8.01: Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001410636-19-000127", "Items 5.02, 7.01, 8.01: director elections", ""),
    ("0001193125-19-296612", "Items 1.01, 7.01, 8.01: the agreement to sell the New York subsidiary to Liberty Utilities (a pending deal: "
                             "text until it closes; the assets are held for sale in the figures from then, as published)", ""),
    ("0001410636-20-000061", "Items 1.01, 2.03: a term loan credit agreement (a financing)", ""),
    ("0001410636-20-000071", "Item 8.01: an update of the risk factors for the COVID-19 pandemic (no figure, no withdrawal of the guidance, "
                             "which the Q1 2020 release states again)", ""),
    ("0001193125-20-106105", "Item 8.01: Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001410636-20-000106", "Items 5.02, 5.07, 7.01, 8.01: the 2020 annual meeting and officer matters", ""),
    ("0001410636-20-000134", "Item 8.01: Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001410636-20-000140", "Item 8.01: a proposed settlement of Pennsylvania-American Water's rate case (no figure for a fiscal year's EPS)",
     ""),
    ("0001410636-20-000153", "Items 5.03, 5.05: the amended bylaws and code of ethics", ""),
    ("0001410636-21-000093", "Item 5.02: an officer appointment", ""),
    ("0001410636-21-000106", "Item 8.01: the Pennsylvania commission's approval of that rate case (no figure for a fiscal year's EPS)", ""),
    ("0001410636-21-000117", "Item 8.01: an officer's resignation", ""),
    ("0001410636-21-000127", "Items 7.01, 8.01: a Pennsylvania-American Water press release on a rate request (no figure for a fiscal "
                             "year's EPS)", ""),
    ("0001410636-21-000134", "Item 8.01: the Missouri commission's rate case order (no figure for a fiscal year's EPS)", ""),
    ("0001410636-21-000136", "Item 8.01: a subsidiary president's appointment", ""),
    ("0001410636-21-000151", "Items 5.07, 8.01: the 2021 annual meeting", ""),
    ("0001193125-21-161616", "Item 8.01: Senior Notes of American Water Capital Corp. (a financing)", ""),
    ("0001410636-21-000175", "Item 8.01: an officer's retirement", ""),
    ("0001410636-21-000179", "Item 8.01: the extension of the New York sale's termination date (a pending deal: text)", ""),
    ("0001410636-21-000182", "Item 8.01: the Iowa commission's rate case order (no figure for a fiscal year's EPS)", ""),
    ("0001410636-21-000195", "Item 8.01: organizational changes", ""),
    ("0001193125-21-312453", "Items 1.01, 7.01, 8.01: the agreement to sell the Homeowner Services Group (a pending deal: text until it "
                             "closes) and the agenda of an investor day it announces (no figure)",
     "ge"),
    ("0001410636-21-000207", "Item 8.01: an update on the New York sale (a pending deal: text)", ""),
    ("0001410636-21-000210", "Item 5.02: the general counsel's transition", ""),
    ("0001410636-21-000214", "Item 8.01: the California commission's rate case decision (no figure for a fiscal year's EPS)", ""),
    ("0001193125-21-350816", "Item 5.02: officer matters", ""),
    ("0001193125-21-352747", "Items 1.01, 7.01, 8.01: the sale of the Homeowner Services Group closed (2021-12-09: in the figures from "
                             "then, as published) and the seller note's loan agreement", "e"),
    ("0001410636-21-000225", "Item 8.01: an officer matter", ""),
]
listed = {r[3] for r in FILINGS.values() if r[2] in ("8-K", "8-K/A") and START <= r[0] <= CUT}
read = {acc for _, acc, *_ in REL} | {acc for acc, *_ in NONE8K}
assert listed == read, (sorted(listed - read), sorted(read - listed))
adds_nothing = []
for acc, why, ok in NONE8K:
    day, filed = published(acc)
    docs = glob.glob(os.path.join(SP, "eightk", acc, "8-K*.rows.txt")) + glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt"))
    assert docs, acc
    for pth in docs:
        absent(pth, "per diluted")
        if "g" not in ok:
            absent(pth, "earnings guidance")
        if "e" not in ok:
            absent(pth, "earnings per share")
    adds_nothing.append({"published": day, "accession": acc, "filed": filed,
                         "why": why + ("; no revenue, EPS or margin guide (the words 'per diluted' absent from the 8-K and its press "
                                       "releases, asserted" + ("; its 'earnings guidance' is an investor day agenda" if "g" in ok else
                                                               "; 'earnings guidance' absent too")
                                       + ("; its 'earnings per share' is in the forward-looking statements' list" if "e" in ok else
                                          "; 'earnings per share' absent too") + ")")})
adds_nothing.sort(key=lambda x: (x["published"], x["accession"]))

# no revenue or margin guide in numbers in any release or guidance 8-K of the range (asserted on the words): the guides are EPS only
for sid in P:
    for pth in sorted(glob.glob(os.path.join(SP, "eightk", SOURCES[sid]["accession"], "*.rows.txt"))):
        for w in ("revenue guidance", "margin guidance", "revenues are estimated", "revenue growth is expected", "revenues to be in the range",
                  "operating margin of"):
            absent(pth, w)

# ── append, then assert every earlier fact unchanged ─────────────────────────────────────────────────────────────────────────────
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["guides"] = facts["guides"] + guides
facts["dividends"] = facts["dividends"] + dividends
facts["company_eps"] = facts["company_eps"] + company_eps
facts["adds_nothing"] = facts["adds_nothing"] + adds_nothing
facts["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
facts["guides_1821_note"] = ("every year of 2018-2021 has an EPS guide in numbers (a range in the releases and the guidance 8-Ks, its "
                             "midpoint the current year's EPS; words keep the last range), on the basis of the history's company figures "
                             "where a filing gives an adjusted range excluding only listed one-offs (2017 without the TCJA re-measurement, "
                             "2018 without the insurance benefit, then the Contract Services Group gain and the Keystone impairment, 2019 "
                             "without the Freedom Industries liability reduction), GAAP otherwise (2020's adjusted range adds back the "
                             "depreciation not recorded on the assets held for sale, which recurs); no revenue or margin guide in numbers")
facts["print_notes_1821"] = {
    "eps_x": ("a print's EPS shown is the company's adjusted diluted EPS where the release reconciles it and every reconciling line is a "
              "listed one-off (Q4 2017, Q2 2018, Q3 2018, Q4 2018, Q1 2019, Q2 2019, Q3 2019, Q4 2019); the Q1 2020 adjusted figure also "
              "adds back the depreciation not recorded on the assets held for sale (recurring), so GAAP stands there (display only)"),
    "margins": ("the operating and pre-tax margins and the O&M gap stay as each release prints them, the impairment charge being the only "
                "item the frozen definition excludes (the Keystone impairment charge of Q3 2018, $57 million, added back): the TCJA "
                "re-measurement (in the provision), the Freedom Industries insurance benefits, the Contract Services Group gain and the loss "
                "on the sale of Keystone (in operating income) are in them as published"),
    "asu": ("from Q1 2018 the releases' statements are on ASU 2017-07 (non-operating benefit costs below operating income), the year-ago "
            "quarter as each release shows it")}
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
cl = A.checklist or os.path.join(SP, "checklist_awk_1821.json")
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
          pr["raw"]["imp_m"], pr.get("fy_actual", {}).get("eps_gaap", ""))
for g in guides:
    print(g["published"], g["source"], g["fy"], g["kind"], g.get("lo"), g.get("hi"))
