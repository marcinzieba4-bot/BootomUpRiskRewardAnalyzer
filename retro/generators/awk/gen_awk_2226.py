#!/usr/bin/env python3
"""Extend retro/facts/AWK.json with 2022-2026 (retro/README.md, "AWK 2022-2026"), from American Water Works Company, Inc.'s own filings.

Reads the sheet gen_awk.py, gen_awk_1013.py, gen_awk_1417.py and gen_awk_1821.py wrote (2008-2021) and asserts every earlier fact
unchanged (the pattern of the earlier AWK batches), then appends, from the filings accepted from 2022-01-01 to 2026-11-27:
  - the FY2021-FY2025 10-K vintages: no 10-K of the range prints selected financial data (Item 6 is "[Reserved]"), so each vintage takes
    the statements of operations' three years (operating revenues, operation and maintenance, operating income, interest expense less
    interest income, pre-tax income, the provision, net income, diluted EPS and shares) and carries the years before them from the latest
    earlier vintage (`carried_from`), the ten fiscal years to the latest one; the MD&A's segment tables (display); each 10-K's own words
    for durability and for every live theme (`theme_reads`: OFFSHORE, CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, CRYPTO, GENAI,
    GLP1);
  - the 20 earnings releases (Q4 2021 to Q3 2026) as prints, each figure read from its own statement of operations by label, the year-ago
    quarter as the release shows it (the Q4 ones with their full year: `fy_actual`); from Q4 2021 the statements print "Interest expense"
    and "Interest income" where they printed "Interest, net", so the frozen interest line is their sum, the same netted figure;
  - the company's EPS excluding only listed one-offs where a filing prints it per share (the ACN rule, as decided in 2008): FY2021 $4.25
    before the gain on the sale of the Homeowner Services Group (net of the contribution to the American Water Charitable Foundation from
    its proceeds), FY2025 $5.74 without the transaction costs of the pending merger with Essential Utilities; FY2022-FY2024 GAAP (the
    weather-normalized figures and those excluding the incremental interest on the amended HOS seller note remove recurring items);
  - the EPS guides: every numeric range for a fiscal year in a release or an investor presentation 8-K (field), the ranges that also
    remove a recurring item (no field: `eps_adjusted_only`), and the ranges shown beside them;
  - the dividends, each rate from the first filing that states it as declared (the Q1 releases);
  - the non-earnings 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/awk/gen_awk_2226.py --filings <dir> [--checklist <dir>/checklist_awk_2226.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_awk_2226.json

<dir> is an edgar.py folder with the 2022-2026 filings:
    edgar.py index 1410636 <dir>
    edgar.py fetch 1410636 <dir> --from 2022-01-01 --to 2026-11-27 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
This is AWK's last range: the merger with Essential Utilities (agreed 2025-10-27) is pending on 2026-11-27, text only.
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
START, CUT = "2022-01-01", "2026-11-27"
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
assert max(p["published"] for p in facts["prints"]) <= "2021-12-31", "the sheet already holds later prints"
assert "guides_2226_note" not in facts, "the sheet already holds the 2022-2026 batch"
assert "guides_1821_note" in facts, "the 2018-2021 batch first"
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


def absent(p, word, case=False):
    """Assert a word is nowhere in a filing (a reading that rests on its absence)."""
    t = " ".join(lines(p))
    assert (word not in t) if case else (word.lower() not in t.lower()), (p, word)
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

# ── the earnings releases (8-K, Item 2.02, exhibit 99.1), the investor presentation 8-K and the 10-Ks, in date order ─────────────────
REL = [  # sid, accession, fy, q (None: not a print), title, the exhibit that holds the guide (None: exhibit 99.1)
    ("AW103", "0001410636-22-000049", 2021, 4, None, None),
    ("AW104", "0001410636-22-000092", 2022, 1, None, None),
    ("AW105", "0001193125-22-159693", None, None, "American Water May 2022 investor presentation (8-K of 2022-05-25, Items 5.02 and "
                                                  "7.01, exhibit 99.1)", None),
    ("AW106", "0001410636-22-000145", 2022, 2, None, None),
    ("AW107", "0001193125-22-274009", 2022, 3, None, None),
    ("AW109", "0001410636-23-000021", 2022, 4, None, None),
    ("AW110", "0001410636-23-000065", 2023, 1, None, None),
    ("AW111", "0001410636-23-000117", 2023, 2, None, None),
    ("AW112", "0001193125-23-268266", 2023, 3, None, None),
    ("AW114", "0001410636-24-000051", 2023, 4, None, None),
    ("AW115", "0001410636-24-000093", 2024, 1, None, None),
    ("AW116", "0001410636-24-000135", 2024, 2, None, None),
    ("AW117", "0001193125-24-247634", 2024, 3, None, None),
    ("AW119", "0001410636-25-000023", 2024, 4, None, None),
    ("AW120", "0001410636-25-000084", 2025, 1, None, None),
    ("AW121", "0001410636-25-000151", 2025, 2, None, None),
    ("AW122", "0001193125-25-256430", 2025, 3, None, None),
    ("AW124", "0001410636-26-000035", 2025, 4, None, None),
    ("AW125", "0001410636-26-000064", 2026, 1, None, None),
    ("AW126", "0001410636-26-000121", 2026, 2, None, None),
    ("AW127", "0001410636-26-000150", 2026, 3, None, None),
]
QN = ["first", "second", "third", "fourth"]
P = {}
for sid, acc, fy, q, title, exh in REL:
    p = path(acc, exh) if exh else path(acc, EX)
    P[sid] = p
    if q:
        source(sid, acc, p, f"American Water {QN[q - 1]} quarter {fy} results (8-K, Item 2.02, exhibit 99.1)",
               f"Q{q} {fy} operating revenues, operation and maintenance, operating income, interest expense and interest income, income "
               "before income taxes, EPS and shares (the consolidated statement of operations, the year-ago quarter as the release shows "
               "it), the EPS guide, the dividend")
    else:
        source(sid, acc, p, title, "the EPS guide (a numeric range; no revenue or margin guide in numbers)")

# ── the prints ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
Q_ROWS = {
    "rev": ["Operating revenues"], "om": ["Operation and maintenance"], "oi": ["Operating income"],
    "pti": ["Income before income taxes"], "tax": ["Provision for income taxes"],
}
IMP = ["Impairment charge"]
# the reconciling lines of the company's adjusted diluted EPS (the 2026 releases): listed one-offs, and the lines that recur (the
# weather estimate and the incremental interest on the amended HOS seller note, read as recurring since 2024); any recurring line leaves
# GAAP standing for the print's EPS (display only)
ONE_OFF_LABELS = ("transaction costs associated with the pending merger with essential",)
RECURRING_LABELS = ("estimated impact of favorable weather", "estimated impact of weather", "incremental interest income from amended hos")
NEUTRAL_LABELS = ("non-gaap adjustments:", "income tax impact", "net non-gaap adjustment", "total net adjustments")


def interest(p, st, ncol):
    """Interest, net: the statement's 'Interest, net', or from Q4 2021 its 'Interest expense' plus 'Interest income' (the same netted
    figure the earlier statements printed)."""
    end = first(p, lambda x: x.startswith("Income before income taxes |"), st)
    if has_row(p, "Interest, net", st, end):
        return row(p, "Interest, net", st, ncol, end)
    e, i = row(p, "Interest expense", st, ncol, end), row(p, "Interest income", st, ncol, end)
    return [a + b for a, b in zip(e, i)]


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
        return None
    k = ks[0]
    j = first(p, lambda x: x.startswith("Diluted earnings per share (GAAP)"))
    assert j < k
    assert abs(row(p, L[j + 1].split("|")[0].strip(), j + 1)[0] - gaap[0]) < 1e-9, (sid, "the reconciliation starts from the statement's EPS")
    labs = [x.split("|")[0].strip().lower() for x in L[j + 2:k] if x.strip()]
    kinds = []
    for lab in labs:
        if any(lab.startswith(w) for w in ONE_OFF_LABELS):
            kinds.append("one-off")
        elif any(lab.startswith(w) for w in RECURRING_LABELS):
            kinds.append("recurring")
        else:
            assert any(lab.startswith(w) for w in NEUTRAL_LABELS), (sid, lab)
    assert "recurring" in kinds, (sid, "a reconciliation of one-offs only: decide its reading first")
    return None


prints = []
for sid, acc, fy, q, title, exh in REL:
    if not q:
        continue
    p = P[sid]
    quarter = f"Q{q} {fy}"
    day, filed = published(acc)
    st = first(p, lambda x: x.startswith("Consolidated Statements of Operations"))
    head = " ".join(lines(p)[st:st + 3]).lower()
    assert "in millions" in head, (sid, head)
    g = {kk: row(p, labs, st) for kk, labs in Q_ROWS.items()}
    n = len(g["rev"])
    g["int"] = interest(p, st, n)
    end = first(p, lambda x: x.startswith("Operating income |"), st)
    g["imp"] = row(p, IMP, st, stop=end) if has_row(p, IMP, st, end) else [0.0] * n
    gaap = eps_print(p, st)
    ex = adjusted(sid, p, gaap)
    sh_at = first(p, lambda x: re.match(r"^Weighted[- ]average common shares outstanding", x) is not None, st)
    g["sh"] = row(p, "Diluted", sh_at)
    cash = row(p, "Cash and cash equivalents", st)
    rv, om, im, oi, it, pt = g["rev"], g["om"], g["imp"], g["oi"], g["int"], g["pti"]
    assert n >= 2 and len(pt) == len(g["tax"]) == n == len(im) == len(it)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "om_m": om[0], "om_prior_m": om[1],
           "imp_m": im[0], "imp_prior_m": im[1], "oi_m": oi[0], "oi_prior_m": oi[1],
           "int_m": -it[0], "int_prior_m": -it[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": gaap[0], "eps_q_prior": gaap[1], "eps_x": gaap[0], "eps_x_prior": gaap[1],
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
          "eps_basis": ("GAAP diluted EPS (the release's statement; its adjusted figure, where it prints one, also removes a recurring "
                        "item: the weather estimate or the incremental interest on the amended HOS seller note)" if ex is None and
                        has_row(p, "Adjusted diluted earnings per share (non-GAAP)") else
                        "GAAP diluted EPS (the release's statement; no adjusted figure for the quarter)"),
          "next_print": ""}
    if q == 4:      # the Q4 release's full year (the twelve-month columns) until the 10-K
        assert n == 4 and len(gaap) == 4, (sid, rv, gaap)
        yr = {kk: v[2:4] for kk, v in g.items()}
        assert yr["imp"] == [0.0, 0.0], sid
        pr["fy_actual"] = {
            "fy": fy, "eps_gaap": gaap[2], "eps_company": gaap[2], "revenue_m": yr["rev"][0],
            "revenue_usd_b": round(yr["rev"][0] / 1000, 3), "pretax_m": yr["pti"][0], "impairment_m": 0.0,
            "pretax_x_m": yr["pti"][0], "tax_x_m": yr["tax"][0], "net_income_x_m": yr["pti"][0] - yr["tax"][0],
            "diluted_shares_m": yr["sh"][0], "pretax_margin_x": r2(yr["pti"][0] / yr["rev"][0] * 100),
            "company_basis": "", "headline": "", "gaap_line": "",
            "restates": {"fy": fy - 1, "eps_company": None, "eps_gaap": gaap[3], "quote": ""}}
    prints.append(pr)
for a, b in zip(prints, prints[1:] + [None]):
    a["next_print"] = f"the {b['quarter']} release" if b else "the Q4 2026 release"

# the Q4 releases' year figures (the ACN rule): each from its headline
HEAD = {
    "AW103": ("2021 results reflect earnings of $4.25 per share, up 8.7% compared to earnings of $3.91 per share in 2020, before the gain on "
              "the sale of Homeowner Services Group (HOS) in Dec. 2021",
              "the company's EPS before the gain on the sale of the Homeowner Services Group, net of the contribution to the American "
              "Water Charitable Foundation from its proceeds (a listed one-off)", 4.25),
    "AW109": ("2022 full-year earnings of $4.51 per share, compared to 2021 earnings of $6.95 per share, which reflected a gain of $2.70 per "
              "share on sale of Homeowner Services Group (HOS) in Dec. 2021",
              "diluted EPS (GAAP; the release's weather-normalized figure removes a recurring item)", 4.51),
    "AW114": ("2023 earnings of $4.90 per share, compared to $4.51 per share in 2022",
              "diluted EPS (GAAP; the release's weather-normalized figure removes a recurring item)", 4.90),
    "AW119": ("Reported 2024 earnings of $5.39 per share, compared to $4.90 per share in 2023",
              "diluted EPS (GAAP; the release's figure weather-normalized and excluding the incremental interest on the amended HOS "
              "seller note removes recurring items)", 5.39),
    "AW124": ("2025 results of $5.74 per share exclude $0.05 of transaction costs associated with pending merger with Essential Utilities",
              "the company's EPS excluding the transaction costs of the pending merger with Essential Utilities (a listed one-off; its "
              "adjusted $5.64 also removes the incremental interest on the amended HOS seller note, which recurs)", 5.74),
}
GAAP_LINE = {
    "AW103": "Full year and fourth quarter 2021 results include a gain of $2.70 per share, which reflects the completion of the sale of HOS "
             "in December, reduced by the $0.19 per share contribution to the American Water Charitable Foundation from the proceeds on "
             "the sale.",
    "AW124": "2025 GAAP earnings of $5.69 per share, compared to $5.39 per share in 2024 and fourth quarter 2025 GAAP earnings of $1.22 per "
             "share, compared to $1.22 in the fourth quarter 2024",
}
for pr in prints:
    if pr["q"] == 4:
        h, basis, v = HEAD[pr["source"]]
        a = pr["fy_actual"]
        a["headline"] = quote(P[pr["source"]], h)
        a["company_basis"] = basis
        a["eps_company"] = v
        a["gaap_line"] = quote(P[pr["source"]], GAAP_LINE[pr["source"]]) if pr["source"] in GAAP_LINE else a["headline"]
Q4 = {pr["fy"]: pr for pr in prints if pr["q"] == 4}
assert [(Q4[y]["fy_actual"]["eps_gaap"], Q4[y]["fy_actual"]["restates"]["eps_gaap"]) for y in range(2021, 2026)] == \
    [(6.95, 3.91), (4.51, 6.95), (4.90, 4.51), (5.39, 4.90), (5.69, 5.39)]

# ── the company's figures excluding only listed one-offs (the ACN rule, as decided in 2008) ───────────────────────────────────────────
CE = [  # fy, eps, eps_gaap, sid, quote, excluding, the items' net effect after tax per share
    (2021, 4.25, 6.95, "AW103", HEAD["AW103"][0],
     "the gain on the sale of the Homeowner Services Group, net of the $0.19 contribution to the American Water Charitable Foundation from "
     "its proceeds", -2.70),
    (2025, 5.74, 5.69, "AW124", HEAD["AW124"][0], "the transaction costs of the pending merger with Essential Utilities", 0.05),
]
company_eps = []
for fy, v, gv, sid, q, what, item in CE:
    assert abs(gv + item - v) < 0.015, (fy, v, gv, item)
    test = (f"the items, a net ${abs(item):.2f} a share after tax, are under half of the year's ${v:.2f} without them (the AAPL FY2002 "
            "test and its mirror not met), so the year is kept at the company's figure" if abs(item) < v / 2 else
            f"the gain, a net ${abs(item):.2f} a share after tax, exceeds half of the year's ${v:.2f} without it, so the GAAP year would "
            "fail the mirror of the AAPL FY2002 test; the company prints the year without it, so the year is kept at the company's "
            "figure (the ACN rule)")
    company_eps.append({"fy": fy, "eps": v, "eps_gaap": gv, "published": SOURCES[sid]["published"], "source": sid, "quote": q,
                        "excluding": what, "one_off_test": test})

# ── the 10-K vintages: three statement years each (Item 6 reserved), the rest carried ────────────────────────────────────────────────
TK = [  # sid, accession, fy
    ("AW102", "0001410636-22-000048", 2021),
    ("AW108", "0001410636-23-000020", 2022),
    ("AW113", "0001410636-24-000050", 2023),
    ("AW118", "0001410636-25-000022", 2024),
    ("AW123", "0001410636-26-000034", 2025),
]
ST = {"om": ["Operation and maintenance"], "oi": ["Operating income"], "pti": ["Income before income taxes"],
      "tax": ["Provision for income taxes"], "inc": ["Net income attributable to common shareholders"]}
USAGE = ("The vast majority of the Company’s regulated water customers are metered, which allows the Company to measure and bill for its "
         "customers’ water usage, typically on a monthly basis.")
WEATHER = {
    "AW102": "Weather that is hotter and/or drier than average generally increases operating revenues, whereas, weather that is cooler "
             "and/or wetter than average generally serves to suppress customer water demand and can reduce water operating revenues.",
    "AW108": "Weather that is hotter and/or drier than average generally increases operating revenues, whereas, weather that is cooler "
             "and/or wetter than average generally suppresses customer water demand and can reduce water operating revenues.",
    "AW113": "Weather that is warmer and/or drier than average generally increases operating revenues, whereas, weather that is cooler "
             "and/or wetter than average generally suppresses customer water demand and can reduce water operating revenues.",
}
WEATHER["AW118"] = WEATHER["AW123"] = WEATHER["AW113"]
REGQ = {s: "Our Regulated Businesses provide water and wastewater services to our customers through subsidiaries that are subject to "
           "regulation by state PUCs." for s in ("AW102", "AW108", "AW113")}
REGQ["AW118"] = REGQ["AW123"] = ("Our Regulated Businesses provide water and wastewater services to our customers through subsidiaries that "
                                 "are subject to regulation by PUCs.")
OUTSOURCE = {"AW102": "In many cases, we outsource administration of certain functions to vendors that could be targets of cyber attacks."}
for s in ("AW108", "AW113", "AW118", "AW123"):
    OUTSOURCE[s] = ("In many cases, we outsource administration of certain functions to vendors that have been and will continue to be "
                    "targets of cyber attacks.")
GHG = {"AW102": "the ability to meet or exceed the Company’s stated environmental and sustainability goals, including its greenhouse gas "
                "emission reduction, water delivery efficiency and water system resiliency goals"}
for s in ("AW108", "AW113", "AW118", "AW123"):
    GHG[s] = ("the ability to meet or exceed the Company’s stated environmental and sustainability goals, including its greenhouse gas "
              "(“GHG”) emission reduction, water delivery efficiency and water system resiliency goals")
CLOUD_OWN = {s: ("In addition, we have invested resources to develop and adopt new technologies, including cloud-based systems, which "
                 "rely on the security of our infrastructure, including hardware and other components provided by third parties, to "
                 "support the reliability of our services and protect our data.") for s in ("AW118", "AW123")}
AI_OWN = {"AW102": "water source sensor and evaluation technologies, data analytics and hyperautomation technologies and artificial "
                   "intelligence technologies"}
EPS_NOTE = {  # each vintage's own years only (no later year's figure: the self-text scan)
    2021: ("; from the FY2021 10-K no 10-K prints selected financial data (Item 6 is reserved), so each vintage takes its statements of "
           "operations' three years and carries the earlier years from the latest earlier vintage; FY2021 at the company's figure before "
           "the gain on the sale of the Homeowner Services Group (the Q4 2021 release's $4.25)"),
    2022: "; FY2022 GAAP (the Q4 2022 release prints no figure excluding only one-offs)",
    2023: "; FY2023 GAAP (the Q4 2023 release prints no figure excluding only one-offs)",
    2024: "; FY2024 GAAP (the Q4 2024 release prints no figure excluding only one-offs)",
    2025: ("; FY2025 at the company's figure without the transaction costs of the pending merger with Essential Utilities (the Q4 2025 "
           "release's $5.74)"),
}
SEG_NAMES = {2021: "Market-Based Businesses"}
prev = facts["history_vintages"][-1]
assert prev["source"] == "AW96", prev["source"]
vintages = []
for sid, acc, fy in TK:
    p = path(acc, "10-K__*.rows.txt")
    source(sid, acc, p, f"American Water Works Company, Inc. Form 10-K for the year ended December 31, {fy}",
           f"the statements of operations {fy - 2}-{fy} (no selected financial data: Item 6 reserved), the MD&A's segment revenues, the "
           "business and risk-factor words")
    L = lines(p)
    if fy >= 2022:
        quote(p, "ITEM 6. [RESERVED]")
    # the MD&A's five-year 'Selected Financial Data' (FY2021-FY2024 10-Ks: revenue, net income and EPS only): each year it prints
    # outside the statements is asserted equal to the carried figure, so the vintage reads the statements and carries the rest
    sel = [i for i, x in enumerate(L) if x == "Selected Financial Data"]
    sel5 = {}
    if sel:
        s5 = sel[0]
        hdr5 = "(In millions, except per share data) | " + " | ".join(str(y) for y in range(fy, fy - 5, -1))
        assert L[s5 + 3] == hdr5, L[s5:s5 + 4]
        CHECK.setdefault(p, []).append(hdr5)
        y5 = list(range(fy, fy - 5, -1))
        sel5 = {"rev": dict(zip(y5, row(p, "Operating revenues", s5, 5, s5 + 10))),
                "inc": dict(zip(y5, row(p, "Net income attributable to common shareholders", s5, 5, s5 + 10))),
                "eps": dict(zip(y5, row(p, "Net income attributable to common shareholders per diluted common share", s5, 5, s5 + 10)))}
    else:
        assert fy == 2025, sid
    hdr3 = f"{fy} | {fy - 1} | {fy - 2}"
    t8 = first(p, lambda x: x == "Consolidated Statements of Operations", first(p, lambda x: x.upper().startswith("ITEM 8.")))
    sst = next(i for i in range(t8, len(L) - 2) if L[i] == hdr3 and L[i + 1].startswith("Operating revenues |"))
    CHECK.setdefault(p, []).append(hdr3)
    assert "in millions" in " ".join(L[t8:sst]).lower(), L[t8:sst]
    yrs3 = [fy, fy - 1, fy - 2]
    st = {kk: dict(zip(yrs3, row(p, labs, sst, 3))) for kk, labs in ST.items()}
    st["rev"] = dict(zip(yrs3, row(p, "Operating revenues", sst, 3)))
    st["int"] = dict(zip(yrs3, interest(p, sst, 3)))
    oend = first(p, lambda x: x.startswith("Operating income |"), sst)
    assert not has_row(p, IMP, sst, oend), sid
    de = first(p, lambda x: x.startswith("Diluted earnings per share"), sst)
    st["eps"] = dict(zip(yrs3, row(p, "Net income attributable to common shareholders", de, 3)))
    sh_at = first(p, lambda x: re.match(r"^Weighted[- ]average common shares outstanding", x) is not None, sst)
    st["sh"] = dict(zip(yrs3, row(p, "Diluted", sh_at, 3)))
    periods = {}
    for y in range(fy - 9, fy + 1):
        if y in yrs3:
            old = prev["periods"].get(str(y))
            if old is not None:     # where an earlier vintage reports the year too: revenue and EPS as published (asserted equal)
                assert abs(old["revenue_m"] - st["rev"][y]) < 1e-6 and abs(old["eps_gaap"] - st["eps"][y]) < 1e-6, (sid, y)
            q_ = {"revenue_m": st["rev"][y], "om_m": st["om"][y], "impairment_m": 0.0, "operating_income_m": st["oi"][y],
                  "interest_m": -st["int"][y], "pretax_m": st["pti"][y], "tax_m": st["tax"][y], "income_cont_m": st["inc"][y],
                  "eps_gaap": st["eps"][y], "diluted_shares_m": st["sh"][y]}
            assert q_["eps_gaap"] > 0, (sid, y)
            q_["one_off_test"] = {"impairment_m": 0.0, "pretax_m": r2(q_["pretax_m"]), "pretax_without_m": r2(q_["pretax_m"]),
                                  "loss": False, "distorted": False, "kept": True}
        else:
            q_ = dict(prev["periods"][str(y)])
            q_["carried_from"] = q_.get("carried_from", prev["source"])
        if y in sel5.get("rev", {}):
            assert (sel5["rev"][y], sel5["eps"][y]) == (q_["revenue_m"], q_["eps_gaap"]), (sid, y, sel5["rev"][y], q_["revenue_m"])
            assert abs(sel5["inc"][y] - q_["income_cont_m"]) < 1e-6, (sid, y, sel5["inc"][y], q_["income_cont_m"])
        periods[str(y)] = q_
    assert len(periods) == 10, (sid, sorted(periods))
    # the segment revenues (display): the MD&A's tables for the Regulated Businesses and the Market-Based Businesses or Other
    segname = SEG_NAMES.get(fy, "Other")
    reg_h = first(p, lambda x: x == "Presented in the table below is financial information for the Regulated Businesses:")
    oth_h = first(p, lambda x: x == ("Presented in the table below is information for the Market-Based Businesses:" if fy == 2021 else
                                     "Presented in the table below is information for Other:"))
    CHECK.setdefault(p, []).extend([L[reg_h], L[oth_h]])
    a1 = row(p, "Operating revenues", reg_h, 3, reg_h + 6)
    a2 = row(p, "Operating revenues", oth_h, 3, oth_h + 6)
    for w in ("cyclical", "offshore", "e-commerce", "ecommerce", "streaming", "electric vehicle", "cryptocurrenc", "blockchain", "bitcoin",
              "digital currenc", "climate change", "generative", "machine learning", "glp-1", "obesity", "weight-loss", "weight loss"):
        absent(p, w)
    absent(p, " AI ", case=True)
    crypto_n = " ".join(L).lower().count("crypto")
    assert crypto_n == " ".join(L).lower().count("cryptosporidium") >= 1, (sid, "a 'crypto' that is not Cryptosporidium")
    if sid not in CLOUD_OWN:
        absent(p, "cloud")
    if sid not in AI_OWN:
        absent(p, "artificial intelligence")
    reads = {
        "OFFSHORE": (f"the 10-K's one 'outsource' is American Water's own use of vendors: '{quote(p, OUTSOURCE[sid])}' (no 'offshore', "
                     "asserted): out of scope"),
        "CLOUD": ("the 10-K does not use the word 'cloud' (asserted): out of scope" if sid not in CLOUD_OWN else
                  f"the 10-K's cloud words are American Water's own information technology, '{quote(p, CLOUD_OWN[sid])}': out of scope"),
        "ECOMMERCE": "the 10-K does not use the words 'e-commerce' or 'ecommerce' (asserted): out of scope",
        "STREAMING": "the 10-K does not use the word 'streaming' (asserted): out of scope",
        "ENERGY_TRANSITION": ("American Water holds no oil, gas or coal reserves and no refinery (Keystone's water services for gas "
                              "producers were sold in 2019), and its greenhouse gas words are its own emissions goals: "
                              f"'{quote(p, GHG[sid])}': out of scope"),
        "EV": "the 10-K does not use the words 'electric vehicle' (asserted): out of scope (no fuel, car or parts business)",
        "CRYPTO": ("the 10-K's only 'crypto' is cryptosporidium, a pathogen its water systems treat for; no 'cryptocurrency', "
                   "'blockchain', 'bitcoin' or 'digital currency' (asserted): out of scope (no payments or banking business)"),
        "GENAI": ("the 10-K does not use the words 'artificial intelligence', 'generative' or 'machine learning', nor 'AI' (asserted): out "
                  "of scope (no software, IT services, information or content business)" if sid not in AI_OWN else
                  "the 10-K's one 'artificial intelligence' is among the new technologies American Water itself seeks to adopt, "
                  f"'{quote(p, AI_OWN[sid])}', and it does not use 'generative' or 'AI' (asserted): out of scope (no software, IT "
                  "services, information or content business)"),
        "GLP1": ("the 10-K does not use the words 'GLP-1', 'obesity' or 'weight loss' (asserted): out of scope (a regulated water "
                 "utility sells no snacks, beverages or medical devices)"),
    }
    v = {"published": SOURCES[sid]["published"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": dict(sorted(periods.items())),
         "eps_basis": prev["eps_basis"] + EPS_NOTE[fy],
         "groups": [["Regulated Businesses", r2(a1[0] / 1000), round((a1[0] / a1[1] - 1) * 100, 1)],
                    [segname, r2(a2[0] / 1000), round((a2[0] / a2[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy} operating revenues by segment ({sid}'s MD&A tables; before inter-segment eliminations)",
         "revenue_note": f"operating revenues ({sid}'s statements of operations, in millions; {fy - 9}-{fy - 3} carried from the latest "
                         "earlier vintage that reports them" + (f", {fy - 4}-{fy - 3} equal to the MD&A's selected financial data"
                                                               if sel5 else "") + ")",
         "carried_note": f"{fy - 9}-{fy - 3}, which the 10-K's statements do not print, carried from the latest earlier vintage that "
                         "reports them (`carried_from`; the ten fiscal years to the latest one)",
         "shares_note": f"diluted weighted average common shares ({sid}'s statements of operations for {fy - 2}-{fy}, in millions; earlier "
                        "years carried from the latest earlier vintage that prints them)",
         "durability_quotes": [quote(p, USAGE), quote(p, WEATHER[sid]), quote(p, REGQ[sid])],
         "no_cyclical": "the 10-K does not use the word 'cyclical' (asserted)",
         "absent_words": ["offshore"] + (["cloud"] if sid not in CLOUD_OWN else []),
         "theme_reads": reads,
         "statement_years": yrs3,
         "interest_note": ("interest, net is the statement's 'Interest expense' plus 'Interest income' (the netted figure the earlier "
                           "statements printed as 'Interest, net')")}
    if fy == 2021:
        v["keystone_note"] = quote(p, "The Company reclassified $44 million relating to loss on the sale of Keystone Clearwater Solutions, "
                                      "LLC in 2019 from operating expenses to other income (expenses) included in Gain or (loss) on sale "
                                      "of businesses on the Consolidated Statements of Operations.")
    vintages.append(v)
    prev = v
assert [vintages[0]["periods"][str(y)]["eps_gaap"] for y in range(2012, 2022)] == [2.10, 2.07, 2.39, 2.64, 2.62, 2.38, 3.15, 3.43,
                                                                                    3.91, 6.95]
assert [vintages[4]["periods"][str(y)]["eps_gaap"] for y in range(2016, 2026)] == [2.62, 2.38, 3.15, 3.43, 3.91, 6.95, 4.51, 4.90,
                                                                                    5.39, 5.69]
old96 = facts["history_vintages"][-1]["periods"]                           # the netted interest equals the FY2020 10-K's 'Interest, net'
assert all(vintages[0]["periods"][y]["interest_m"] == old96[y]["interest_m"] for y in ("2019", "2020"))
assert vintages[0]["periods"]["2019"]["operating_income_m"] == 1214.0       # the Keystone reclassification, as published
for v, pr in zip(vintages, [Q4[y] for y in range(2021, 2026)]):          # the Q4 release's year equals its 10-K's (same published day)
    a, y = pr["fy_actual"], str(pr["fy"])
    assert v["published"] == pr["published"] and a["revenue_m"] == v["periods"][y]["revenue_m"] and \
        a["eps_gaap"] == v["periods"][y]["eps_gaap"] and a["pretax_m"] == v["periods"][y]["pretax_m"], (v["source"], y)

# ── the guides: each numeric EPS range for a fiscal year (field), the ranges that also remove a recurring item (no field) ───────────
NEXT = lambda y: (f"FY{y}: the year after the current one (FY{y - 1} stays current until its Q4 release adds it to the history): no field "
                  "before then")
WN = ("'on a weather-normalized basis': a forecast assuming normal weather, as every AWK range since 2010 has ('assumes normal weather'), "
      "not an item removed from it")
HOS_IN = ("it includes the incremental interest income on the amended HOS seller note (GAAP basis); the range excluding it, shown beside "
          "it, removes a recurring item")
ADJ26 = ("no field: the company's adjusted range leaves out, besides the merger's transaction costs (a listed one-off) and weather (the "
         "normal-weather assumption), the incremental interest on the amended HOS seller note up to its repayment on 2026-02-13, an item "
         "read as recurring in 2024-2025, and no GAAP range is given; the FY2026 range of the Q3 2025 release, which assumed the note "
         "repaid around the year-end and excludes only the merger's transaction costs, stands (the 2020 reading; the TMO, MMM and LLY "
         "adjusted-only rule)")
G = [  # sid, fy, kind, lo, hi, quote, why, adjusted range shown only (or None)
    ("AW103", 2022, "range", 4.39, 4.49, "The Company affirms its 2022 earnings guidance range of $4.39 to $4.49 per share.", "", None),
    ("AW104", 2022, "range", 4.39, 4.49, "The Company affirms its 2022 earnings per share guidance range of $4.39 to $4.49.", "", None),
    ("AW105", 2022, "range", 4.39, 4.49, "2022 EPS Guidance $4.39 - $4.49", "the investor presentation's affirmation (a numeric range)",
     None),
    ("AW106", 2022, "range", 4.39, 4.49, "The Company affirms its 2022 earnings per share guidance range of $4.39 to $4.49.", "", None),
    ("AW107", 2022, "range", 4.39, 4.49, "The Company affirms its 2022 earnings per share guidance range of $4.39 to $4.49 on a weather "
                                         "normalized basis.", "as published, " + WN, None),
    ("AW107", 2023, "range", 4.72, 4.82, "Initiating 2023 earnings guidance range of $4.72 to $4.82 per share", NEXT(2023), None),
    ("AW109", 2023, "range", 4.72, 4.82, "The Company affirms its 2023 earnings per share guidance range of $4.72 to $4.82.", "", None),
    ("AW110", 2023, "range", 4.72, 4.82, "The Company affirms its 2023 earnings per share guidance range of $4.72 to $4.82.", "", None),
    ("AW111", 2023, "range", 4.72, 4.82, "The company affirms its 2023 earnings per share guidance range of $4.72 to $4.82, on a "
                                         "weather-normalized basis.", "as published, " + WN, None),
    ("AW112", 2023, "range", 4.72, 4.82, "The company affirms its 2023 earnings per share guidance range of $4.72 to $4.82, on a "
                                         "weather-normalized basis.", "as published, " + WN, None),
    ("AW112", 2024, "range", 5.10, 5.20, "Initiating 2024 earnings per share guidance range of $5.10 to $5.20", NEXT(2024), None),
    ("AW114", 2024, "range", 5.20, 5.30, "2024 earnings per share guidance range increased to $5.20 to $5.30 from $5.10 to $5.20 as a "
                                         "result of interest income on a legacy note restructuring",
     "as published: the increase is the interest income of the amended HOS seller note, which recurs in each year of its term", None),
    ("AW115", 2024, "range", 5.20, 5.30, "2024 earnings per share guidance range of $5.20 to $5.30 affirmed", "", None),
    ("AW116", 2024, "range", 5.25, 5.30, "2024 earnings per share guidance range is narrowed to $5.25 to $5.30 from $5.20 to $5.30, on a "
                                         "weather-normalized basis", "as published, " + WN, None),
    ("AW117", 2024, "range", 5.25, 5.30, "2024 weather-normalized earnings per share guidance range of $5.25 to $5.30 affirmed",
     "as published, " + WN + "; " + HOS_IN, [5.15, 5.20]),
    ("AW117", 2025, "range", 5.65, 5.75, "Initiating 2025 earnings per share guidance range of $5.65 to $5.75", NEXT(2025), [5.55, 5.65]),
    ("AW119", 2025, "range", 5.65, 5.75, "The company affirms its 2025 EPS guidance range of $5.65 to $5.75", HOS_IN, None),
    ("AW120", 2025, "range", 5.65, 5.75, "2025 earnings per share guidance range of $5.65 to $5.75 affirmed", "", None),
    ("AW121", 2025, "range", 5.70, 5.75, "2025 earnings per share guidance range is narrowed to $5.70 to $5.75 from $5.65 to $5.75, on a "
                                         "weather-normalized basis", "as published, " + WN, None),
    ("AW122", 2025, "range", 5.70, 5.75, "2025 weather-normalized earnings per share guidance range of $5.70 to $5.75 affirmed",
     "as published, " + WN + "; it includes the incremental interest on the amended HOS seller note and excludes the transaction expenses "
     "of the then proposed merger with Essential Utilities (a listed one-off: the ACN rule)", [5.60, 5.65]),
    ("AW122", 2026, "range", 6.02, 6.12, "Initiating 2026 earnings per share guidance range of $6.02 to $6.12",
     NEXT(2026) + "; it assumes the HOS note repaid around the year-end and excludes only the transaction expenses of the proposed "
                  "merger (a listed one-off: the ACN rule)", None),
    ("AW124", 2026, "adjusted_only", 6.02, 6.12, "The company affirms its 2026 adjusted EPS guidance range of $6.02 to $6.12 (non-GAAP)",
     ADJ26, None),
    ("AW125", 2026, "adjusted_only", 6.02, 6.12, "2026 earnings per share guidance range of $6.02 to $6.12 affirmed", ADJ26, None),
    ("AW126", 2026, "adjusted_only", 6.02, 6.12, "2026 earnings per share guidance range of $6.02 to $6.12 affirmed; long-term targets "
                                                 "affirmed", ADJ26, None),
    ("AW127", 2026, "adjusted_only", 6.07, 6.12, "2026 adjusted earnings per share (EPS) guidance range is narrowed to $6.07 to $6.12 from "
                                                 "$6.02 to $6.12", ADJ26, None),
    ("AW127", 2027, "adjusted_only", 6.53, 6.63, "Initiating standalone 2027 earnings per share guidance range of $6.53 to $6.63",
     NEXT(2027) + "; an adjusted, standalone range (without the pending merger)", None),
]
ADJ_DEF = {  # the sentences that state what the 2026 adjusted ranges leave out (quoted where each is first given)
    "AW124": "The 2026 adjusted EPS guidance range does not include (i) transaction costs to be incurred by the company during 2026 related "
             "to the proposed merger with Essential Utilities, Inc. (“Essential Utilities”), (ii) impacts of weather, if any, during 2026, "
             "and (iii) incremental interest income through February 13, 2026 related to the 2024 amendment of the former Homeowner "
             "Services Group (“HOS”) secured seller note.",
    "AW122": "Range assumes HOS note is repaid around year-end 2025",
}
for s, q in ADJ_DEF.items():
    quote(P[s], q)
quote(P["AW122"], "Excludes transaction expenses associated with the proposed merger with Essential Utilities")
quote(P["AW117"], "2024 earnings per share guidance range of $5.15 to $5.20, excluding the $0.10 per share of incremental interest income "
                  "from the amended HOS note")
quote(P["AW117"], "2025 earnings per share guidance range of $5.55 to $5.65, excluding the $0.10 per share of incremental interest income "
                  "from the amended HOS note")
guides = []
for sid, fy, kind, lo, hi, q, why, adj in G:
    acc = SOURCES[sid]["accession"]
    k = {"range": "eps_range", "adjusted_only": "eps_adjusted_only"}[kind]
    rec = {"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "kind": k, "field": kind == "range",
           "quote": quote_acc(acc, q), "why": why or "a numeric range for the fiscal year (its midpoint, the CRM, LLY and HON rule)",
           "lo": lo, "hi": hi}
    assert f"{lo:.2f}" in q and f"{hi:.2f}" in q, (sid, q)
    if adj:
        rec["adjusted_range"] = adj
    guides.append(rec)
assert [g["published"] for g in guides] == sorted(g["published"] for g in guides)

# ── dividends: each rate from the first filing that states it as declared (the Q1 releases; each Q1 10-Q shares their published day) ─
DIV = [
    ("AW104", 0.655, "On April 27, 2022, the Company’s Board of Directors declared a quarterly cash dividend payment of $0.6550 per share, an "
                     "8.7% increase over the prior quarterly dividend, payable on June 1, 2022 to shareholders of record as of May 10, 2022."),
    ("AW110", 0.7075, "On April 26, 2023, the Company’s Board of Directors declared a quarterly cash dividend payment of $0.7075 per share of "
                      "common stock, an 8.0% increase over the prior quarterly dividend, payable on June 1, 2023, to shareholders of record "
                      "as of May 9, 2023."),
    ("AW115", 0.765, "On May 1, 2024, the company’s Board of Directors declared a quarterly cash dividend payment of $0.7650 per share of "
                     "common stock, payable on June 3, 2024, to shareholders of record as of May 14, 2024, an increase of 8.1%."),
    ("AW120", 0.8275, "On April 30, 2025, the company’s Board of Directors declared a quarterly cash dividend payment of $0.8275 per share, "
                      "payable on June 3, 2025, to shareholders of record as of May 13, 2025."),
    ("AW125", 0.895, "On April 29, 2026, the company’s Board of Directors declared a quarterly cash dividend payment of $0.8950 per share, "
                     "payable on June 2, 2026, to shareholders of record as of May 12, 2026, representing an 8.2% increase over last "
                     "quarter’s common stock dividend."),
]
TENQ_Q1 = {"AW104": "0001410636-22-000091", "AW110": "0001410636-23-000064", "AW115": "0001410636-24-000092",
           "AW120": "0001410636-25-000083", "AW125": "0001410636-26-000063"}
for s, acc in TENQ_Q1.items():
    assert FILINGS[acc][2] == "10-Q" and published(acc)[0] == SOURCES[s]["published"], (s, acc)
dividends = [{"published": SOURCES[s]["published"], "source": s, "per_share_q": v, "quote": quote(P[s], q)} for s, v, q in DIV]

# ── the non-earnings 8-Ks of the range: each read by its items and exhibits for a guided number (none) ───────────────────────────
RATE = "a subsidiary's rate case (no figure for a fiscal year's EPS)"
FIN = "a financing of American Water Capital Corp. (senior notes)"
DIR = "director or officer matters"
NONE8K = [  # accession, why, words allowed: g 'earnings guidance', e 'earnings per share'
    ("0001410636-22-000002", "Items 8.01, 9.01: the sale of the New York subsidiary to Liberty Utilities closed (2022-01-01: out of the "
                             "figures from then, as published)", ""),
    ("0001410636-22-000005", "Item 5.02: the long-term performance plan's EPS-based awards (compensation terms, no guided number)", "e"),
    ("0001410636-22-000011", "Item 5.02: " + DIR, ""),
    ("0001410636-22-000034", "Items 5.02, 9.01: " + DIR + " (the chief executive's retirement)", ""),
    ("0001410636-22-000041", "Items 8.01, 9.01: " + DIR, ""),
    ("0001410636-22-000069", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-22-000082", "Item 8.01: the approval of a municipal system acquisition (no figure for a fiscal year's EPS)", ""),
    ("0001410636-22-000093", "Items 5.02, 9.01: " + DIR, ""),
    ("0001193125-22-141570", "Items 8.01, 9.01: " + FIN, ""),
    ("0001410636-22-000095", "Items 5.07, 8.01: the 2022 annual meeting", ""),
    ("0001410636-22-000121", "Items 7.01, 8.01, 9.01: a subsidiary's completed system acquisition (no figure for a fiscal year's EPS)", ""),
    ("0001410636-22-000126", "Items 8.01, 9.01: a subsidiary's settlement approval (no figure for a fiscal year's EPS)", ""),
    ("0001410636-22-000132", "Items 8.01, 9.01: a military services contract (no figure for a fiscal year's EPS)", ""),
    ("0001410636-22-000138", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-22-000148", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-22-000152", "Items 7.01, 8.01, 9.01: the agreement to acquire the Butler Area Sewer Authority's system (a pending deal: "
                             "text until it closes) and a rate petition", ""),
    ("0001410636-22-000159", "Items 8.01, 9.01: a California permit approval (no figure for a fiscal year's EPS)", ""),
    ("0001410636-22-000165", "Items 5.02, 5.03, 7.01, 9.01: director elections and bylaw amendments", ""),
    ("0001410636-22-000169", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-22-000181", "Items 8.01, 9.01: " + RATE, ""),
    ("0001193125-23-059481", "Items 8.01, 9.01: the sale of 12,650,000 common shares (the shares reach the diluted counts as published)", ""),
    ("0001410636-23-000041", "Items 8.01, 9.01: the assignment of a system purchase agreement (a pending deal: text)", ""),
    ("0001410636-23-000048", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-23-000068", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-23-000075", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-23-000079", "Items 7.01, 9.01: remarks to the EPA on its proposed PFAS rule (no figure for a fiscal year's EPS)", ""),
    ("0001410636-23-000081", "Item 5.07: the 2023 annual meeting", ""),
    ("0001193125-23-175683", "Items 8.01, 9.01: the exchangeable senior notes offering (a financing)", ""),
    ("0001193125-23-178616", "Items 1.01, 2.03, 3.02, 9.01: the exchangeable senior notes of American Water Capital Corp. (a financing)", ""),
    ("0001410636-23-000111", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-23-000128", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-23-000135", "Items 8.01, 9.01: the Pennsylvania commission's approval of the Butler Area Sewer Authority acquisition (a "
                             "pending deal: text until it closes)", ""),
    ("0001410636-23-000140", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000005", "Items 8.01, 9.01: comments to the EPA on its lead and copper rule (no figure for a fiscal year's EPS)", ""),
    ("0001410636-24-000010", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000014", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000043", "Items 1.01, 9.01: the amendment of the HOS secured seller note (its interest in the figures as published; the "
                             "Q4 2023 release's guide states its effect)", ""),
    ("0001410636-24-000059", "Items 8.01, 9.01: " + RATE, ""),
    ("0001193125-24-044023", "Items 8.01, 9.01: " + FIN, ""),
    ("0001410636-24-000080", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000085", "Items 8.01, 9.01: a subsidiary's wastewater plant acquisition (in the figures from its closing, as "
                             "published)", ""),
    ("0001410636-24-000116", "Items 5.07, 8.01: the 2024 annual meeting and a rehearing petition", ""),
    ("0001410636-24-000120", "Items 5.02, 7.01, 9.01: " + DIR, ""),
    ("0001410636-24-000124", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000126", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000136", "Item 5.02: " + DIR, ""),
    ("0001410636-24-000148", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000151", "Item 8.01: " + RATE, ""),
    ("0001410636-24-000156", "Items 8.01, 9.01: the termination process of a system purchase agreement (a pending deal: text)", ""),
    ("0001410636-24-000162", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000167", "Item 8.01: " + RATE, ""),
    ("0001410636-24-000174", "Item 8.01: the dismissal of appeals against the Butler Area Sewer Authority acquisition (text)", ""),
    ("0001193125-24-233300", "Item 8.01: the discovery of and response to a cybersecurity incident (text; no estimate of its effect on a "
                             "fiscal year's EPS)", ""),
    ("0001410636-24-000179", "Items 7.01, 9.01: the reactivation of systems after the cybersecurity incident (text)", ""),
    ("0001410636-24-000188", "Items 5.02, 7.01, 9.01: " + DIR, ""),
    ("0001410636-24-000197", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000204", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-24-000207", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-25-000044", "Item 5.02: " + DIR, ""),
    ("0001193125-25-038641", "Items 8.01, 9.01: " + FIN, ""),
    ("0001410636-25-000054", "Item 5.02: " + DIR, ""),
    ("0001410636-25-000062", "Item 8.01: " + RATE, ""),
    ("0001410636-25-000069", "Item 5.02: " + DIR, ""),
    ("0001410636-25-000090", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-25-000093", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-25-000117", "Items 5.07, 8.01, 9.01: the 2025 annual meeting and a rate case filing", ""),
    ("0001193125-25-122469", "Items 1.01, 7.01, 9.01: the agreement to acquire the Nexus Water Group systems (a pending deal: text until it "
                             "closes)", "e"),
    ("0001410636-25-000119", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-25-000133", "Items 5.02, 7.01, 9.01: " + DIR, ""),
    ("0001410636-25-000145", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-25-000154", "Items 8.01, 9.01: " + RATE, ""),
    ("0001193125-25-174298", "Items 1.01, 8.01, 9.01: the equity forward sale agreements (the shares reach the diluted counts when issued, "
                             "as published)", "e"),
    ("0001193125-25-176567", "Items 1.01, 8.01, 9.01: the additional forward sale agreements (the shares reach the diluted counts when "
                             "issued, as published)", "e"),
    ("0001410636-25-000164", "Items 5.02, 7.01, 9.01: " + DIR, ""),
    ("0001193125-25-250643", "Items 1.01, 7.01, 9.01: the merger agreement with Essential Utilities (a pending deal: text until it closes; "
                             "its accretion words give no fiscal-year figure)", "ge"),
    ("0001410636-25-000177", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-25-000181", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-25-000185", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-26-000003", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-26-000007", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-26-000024", "Item 7.01: the special meeting's preliminary vote on the merger (a pending deal: text)", ""),
    ("0001410636-26-000029", "Items 5.07, 7.01, 9.01: the special meeting's final vote on the merger (a pending deal: text)", ""),
    ("0001410636-26-000053", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-26-000056", "Items 8.01, 9.01: " + RATE, ""),
    ("0001193125-26-137853", "Items 8.01, 9.01: " + FIN, ""),
    ("0001410636-26-000094", "Items 5.02, 5.03, 5.07, 8.01, 9.01: the 2026 annual meeting, compensation and bylaw matters and a rate "
                             "case filing", "e"),
    ("0001193125-26-232113", "Items 8.01, 9.01: " + FIN, ""),
    ("0001410636-26-000098", "Items 8.01, 9.01: the Nexus Water systems acquisition closed (2026-06-01: in the figures from then, as "
                             "published)", ""),
    ("0001410636-26-000105", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-26-000109", "Items 8.01, 9.01: " + RATE, ""),
    ("0001410636-26-000113", "Items 8.01, 9.01: the amendment of that rate case 8-K (no figure for a fiscal year's EPS)", ""),
    ("0001410636-26-000115", "Items 7.01, 9.01: " + RATE, ""),
    ("0001410636-26-000128", "Item 7.01: an order in the Pennsylvania merger proceeding (a pending deal: text)", ""),
    ("0001410636-26-000131", "Items 8.01, 9.01: " + RATE, ""),
    ("0001193125-26-392966", "Items 8.01, 9.01: " + FIN, ""),
    ("0001410636-26-000143", "Item 8.01: the joint petition for settlement in the Pennsylvania merger proceeding (a pending deal: text)", ""),
    ("0001410636-26-000160", "Item 8.01: the stipulation of settlement in the New Jersey merger proceeding (a pending deal: text)", ""),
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
                                       "releases, asserted" + ("; its 'earnings guidance' names the next year's guidance the "
                                                               "earnings release would post" if "g" in ok else "; 'earnings guidance' absent too")
                                       + ("; its 'earnings per share' is a compensation metric, an accretion statement or in the "
                                          "forward-looking statements' list" if "e" in ok else "; 'earnings per share' absent too") + ")")})
adds_nothing.sort(key=lambda x: (x["published"], x["accession"]))
quote_acc("0001193125-25-250643", "The transaction is expected to be accretive to American Water’s earnings per share in the first year "
                                  "following close")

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
facts["guides_2226_note"] = ("every year of 2022-2026 has an EPS range in numbers (in the releases and the May 2022 investor "
                             "presentation; its midpoint the current year's EPS, later affirmations replacing it): the ranges 'on a "
                             "weather-normalized basis' are forecasts assuming normal weather, used as published; 2024-2025's include the "
                             "incremental interest on the amended HOS seller note (the ranges excluding it shown only); FY2026's range of "
                             "the Q3 2025 release excludes only the merger's transaction costs, and the later adjusted 2026 ranges, which "
                             "also leave out the note's interest to its repayment, give no field (`eps_adjusted_only`); no revenue or "
                             "margin guide in numbers")
facts["print_notes_2226"] = {
    "interest": ("from Q4 2021 the releases' statements print 'Interest expense' and 'Interest income' where they printed 'Interest, net': "
                 "the frozen interest line is their sum, the same netted figure (the year-ago quarters as each release shows them); the "
                 "interest income on the HOS seller note (2022 to its repayment on 2026-02-13) is in it as published"),
    "margins": ("the operating and pre-tax margins and the O&M gap stay as each release prints them (no impairment charge in the range): "
                "the gain on the sale of the Homeowner Services Group (Q4 2021), the 2022 gains on the sales of the New York and Michigan "
                "operations and the merger's transaction costs (2025-2026) are in them as published"),
    "eps_x": ("a print's EPS shown is GAAP: the 2026 releases' adjusted figures also remove the weather estimate and the incremental "
              "interest on the amended HOS seller note, which recur")}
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
cl = A.checklist or os.path.join(SP, "checklist_awk_2226.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(facts['sources'])} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints; checklist "
      f"{cl}: {sum(len(v) for v in CHECK.values())} strings")
for v in vintages:
    print(v["source"], v["published"], {y: (p["eps_gaap"], p["diluted_shares_m"]) for y, p in v["periods"].items()}, v["groups"])
for pr in prints:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["om_gap_pp"], pr["int_gap_pp"], pr["op_margin_x_bp"],
          pr["pretax_margin_x_bp"], pr["raw"]["eps_q"], pr["raw"]["int_m"], pr["raw"]["int_prior_m"], pr["raw"]["dil_sh_m"],
          pr.get("fy_actual", {}).get("eps_company", ""))
for g in guides:
    print(g["published"], g["source"], g["fy"], g["kind"], g.get("lo"), g.get("hi"))
