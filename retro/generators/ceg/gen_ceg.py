#!/usr/bin/env python3
"""Generate retro/facts/CEG.json (the 2008-2023 setup) from Constellation Energy Corporation's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its
own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before 2023-12-31 are read
(the last one is the Q3 2023 release of 2023-11-06). The fact sheet holds what decides whether a date can be built under method r2:
the annual history of each information statement and 10-K vintage (the summary historical and pro forma data, or the statement of
operations, with the per-share figures each prints and whether they are pro forma), the Q4 2022 release's year until its 10-K, the
interim periods of the 2022-2023 releases, the listing record, the name, the corporate history and the price basis. No print, guide or
signal is transcribed: no date of 2008-2023 can be built (retro/README.md, "CEG"). Run (the downloads, CIK 1868275):

    edgar.py index 1868275 <dir>
    edgar.py fetch 1868275 <dir> --from 2021-12-01 --to 2023-12-31 --forms 10-12B 10-12B/A 10-K 10-Q 8-K 8-K/A
    python3 -I retro/generators/ceg/gen_ceg.py --filings <dir> [--out retro/facts/CEG.json] [--checklist <dir>/checklist_ceg.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ceg.json

Extending it (2024 on): append the later 10-K vintages, Q4 releases and interims (and, once a date passes the gate, the prints,
guides and signals) in a gen_ceg_2426.py that reads this sheet and asserts every earlier fact unchanged (the FANG, TRGP, PYPL and MRNA
pattern), and extend build_ceg.py's GATE_RANGES.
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/ceg -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/CEG.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_ceg.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2023-12-31"
CIK = 1868275
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar (Yahoo serves no CEG close before 2022-01-19)
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}
ZW = "​"


def norm(s):
    return re.sub(r"\s+", " ", s.replace(ZW, " ")).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def raw_lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = fh.read().split("\n")
    return TEXT[p]


def cells(x):
    """A row's cells without the empty and zero-width ones the information statements' tables carry."""
    return [c.strip() for c in x.split("|") if c.replace(ZW, "").strip()]


def clean(x):
    return " | ".join(cells(x))


def lines(p):
    return [norm(clean(x)) for x in raw_lines(p)]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(raw_lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


FOOT = re.compile(r"^\(?[a-z]\)?(,\s*\(?[a-z]\)?)*(\s*\([a-z]\))*$")       # footnote markers such as (b),(c) or (o)


def num(c):
    c = c.strip().replace(",", "").replace("$", "")
    if c in ("--", "—", "-"):     # a dash: no figure (the statements print one for a period without per-share data)
        return None
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def start_at(p, exact, nth=0, after=0):
    """The index of the nth line (from `after`) equal to `exact`."""
    return [i for i, x in enumerate(lines(p)) if x == exact and i >= after][nth]


def row(p, label, start=0, cols=None):
    """The first row from line `start` whose first cell is `label`, as numbers (footnote markers dropped); the row goes on the
    checklist as the file holds it."""
    for x in raw_lines(p)[start:]:
        cs = cells(x)
        if cs and norm(cs[0]) == label:
            vals = [num(c) for c in cs[1:] if not FOOT.match(c.strip())]
            assert cols is None or len(vals) == cols, (p, label, vals)
            CHECK.setdefault(p, []).append(x)     # the row as the file holds it (zero-width cells included)
            return vals
    raise AssertionError((p, label))


def header(p, text, start, span=8):
    window = lines(p)[start:start + span]
    assert text in window, (p, text, window)
    CHECK.setdefault(p, []).append(raw_lines(p)[start + window.index(text)])      # the line as the file holds it


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


SOURCES = {}


def source(sid, acc, p, title, supports):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


ISSUER = "Constellation Energy Corporation"
PRED = "Exelon Generation Company, LLC (Generation), as the information statement and the FY2021 10-K present it"

# ── the information statements: Summary Historical and Unaudited Pro Forma Condensed Consolidated Financial Data ─────────────────
# columns: the nine months to September 30 of 2021 and 2020 (historical) and of 2021 (pro forma); the years 2020, 2019, 2018
# (historical) and 2020 (pro forma). The historical columns are Generation's, with net income attributable to its membership
# interest and no per-share figure; the pro forma columns give per-share figures on the estimated distributed shares (never used).
INFO = [("CE1", "0001104659-21-147516", "EX-99.1__tm2122880d9_ex99-1.rows.txt",
         "Constellation Energy Corporation Form 10 registration statement (10-12B), exhibit 99.1 (preliminary information statement)",
         "Form 10 (preliminary information statement)"),
        ("CE2", "0001104659-21-150076", "EX-99.1__tm2135528d1_ex99-1.rows.txt",
         "Constellation Energy Corporation Form 10, Amendment No. 1 (10-12B/A), exhibit 99.1 (information statement)",
         "Form 10/A No. 1 (information statement)"),
        ("CE4", "0001104659-22-009016", "EX-99.1__tm224748d1_ex99-1.rows.txt",
         "Constellation Energy Corporation 8-K of 2022-01-28, exhibit 99.1 (the final information statement)",
         "final information statement (8-K)")]
NI9 = "Net (loss) income attributable to membership interest or common shareholders"
NI12 = "Net income attributable to membership interest or common shareholders"
vintages = []
pro_forma_seen = []
for sid, acc, fname, title, label in INFO:
    p = path(acc, fname)
    s0 = start_at(p, "Summary Historical and Unaudited Pro Forma Condensed Consolidated Financial Data")
    h9 = start_at(p, "(In millions, except per share data) | 2021 | 2020 | 2021", after=s0)
    header(p, "Historical | Pro Forma", h9 - 3, 4)
    rev9 = row(p, "Total operating revenues", h9, 3)
    ni9 = row(p, NI9, h9, 3)
    e9 = start_at(p, "Earnings per average common share(a)", after=h9)
    pf9 = row(p, "Diluted", e9, 1)[0]
    h12 = start_at(p, "(In millions, except per share data) | 2020 | 2019 | 2018 | 2020", after=e9)
    rev12 = row(p, "Total operating revenues", h12, 4)
    ni12 = row(p, NI12, h12, 4)
    e12 = start_at(p, "Earnings per average common share(a)", after=h12)
    pf12 = row(p, "Diluted", e12, 1)[0]
    pro_forma_seen.append((pf12, pf9))
    assert (rev12[0], rev12[3], ni12[:3]) == (17603, 17603, [589, 1125, 370]), (sid, rev12, ni12)
    pf_note = quote(p, "The pro forma weighted-average basic and diluted shares outstanding and pro forma basic and diluted earnings per "
                       "share for the nine months ended September 30, 2021 and year ended December 30, 2020 reflect the estimated number "
                       "of outstanding shares of our common stock upon the consummation of the separation.")
    periods = {}
    for i, y in enumerate(("2020", "2019", "2018")):
        periods[y] = {"issuer": PRED, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev12[i],
                      "net_income_m": ni12[i], "net_income_basis": "attributable to membership interest", "eps_diluted": None,
                      "eps_pro_forma": None}
    periods["2020"]["eps_pro_forma"] = pf12
    periods["2020"]["net_income_pro_forma_m"] = ni12[3]
    for i, (k, s, e) in enumerate((("2021-01-01..2021-09-30", "2021-01-01", "2021-09-30"),
                                   ("2020-01-01..2020-09-30", "2020-01-01", "2020-09-30"))):
        periods[k] = {"issuer": PRED, "start": s, "end": e, "months": 9, "revenue_m": rev9[i], "net_income_m": ni9[i],
                      "net_income_basis": "attributable to membership interest", "eps_diluted": None, "eps_pro_forma": None}
    periods["2021-01-01..2021-09-30"]["eps_pro_forma"] = pf9
    periods["2021-01-01..2021-09-30"]["net_income_pro_forma_m"] = ni9[2]
    day = source(sid, acc, p, title, "Summary Historical and Unaudited Pro Forma Condensed Consolidated Financial Data: total operating "
                 "revenues, net income attributable to membership interest (historical, no per-share figure) and the pro forma net "
                 "income and diluted earnings per share (2018-2020 and the nine months of 2020 and 2021)")
    vintages.append({"published": day, "source": sid, "kind": "information statement", "fy_label": label,
                     "periods": dict(sorted(periods.items())), "pro_forma_note": pf_note,
                     "eps_basis": ("the historical columns are Generation's (a limited liability company: net income attributable to "
                                   "its membership interest, no per-share figure); the pro forma earnings per share, on the estimated "
                                   "distributed shares as if the separation had occurred on 2020-01-01, are shown and never used")})
assert pro_forma_seen == [(1.68, -1.20)] * 3, pro_forma_seen

# the third Form 10 filing (Amendment No. 2): no information statement (an exhibit only), so not a vintage
pa2 = path("0001104659-21-151777", "10-12B_A__tm2135944d1_10-12ba.rows.txt")
source("CE3", "0001104659-21-151777", pa2, "Constellation Energy Corporation Form 10, Amendment No. 2 (10-12B/A)",
       "the Form 10 cover and an exhibit only; no information statement, so no figure changes")
assert not glob.glob(os.path.join(SP, "other", "0001104659-21-151777", "EX-99*")), "Amendment No. 2 files an information statement"
amend_quote = quote(pa2, "Common Stock, without par value | The Nasdaq Stock Market LLC")

# ── the 10-Ks: the statement of operations (FY2021: Generation's, no per-share line; FY2022: the first per-share year) ─────────
K21, K22 = "0001868275-22-000020", "0001868275-23-000014"
pk21 = path(K21, "10-K__ceg-20211231.rows.txt")
s0 = start_at(pk21, "Consolidated Statements of Operations and Comprehensive Income")
header(pk21, "(In millions) | 2021 | 2020 | 2019", s0, 4)
rev = row(pk21, "Total operating revenues", s0, 3)
ni = row(pk21, "Net (loss) income attributable to membership interest", s0, 3)
assert not any("Earnings per average common share" in x for x in lines(pk21)), "the FY2021 10-K prints a per-share figure"
quote(pk21, "ITEM 6. | SELECTED FINANCIAL DATA")
item6 = quote(pk21, "Not Applicable")
day = source("CE6", K21, pk21, "Constellation Energy Corporation FY2021 10-K",
             "the consolidated statements of operations (Constellation, formerly Generation: total operating revenues and net income "
             "attributable to membership interest, 2019-2021, no per-share figure; Item 6 'Not Applicable'); Item 5 (the listing)")
vintages.append({"published": day, "source": "CE6", "kind": "10-K", "fy_label": "FY21",
                 "periods": {str(y): {"issuer": PRED, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev[i],
                                      "net_income_m": ni[i], "net_income_basis": "attributable to membership interest",
                                      "eps_diluted": None, "eps_pro_forma": None} for i, y in enumerate((2021, 2020, 2019))},
                 "eps_basis": ("the statements are Constellation's (Exelon Generation Company, LLC renamed), whose net income is "
                               "attributable to its membership interest; no year carries a per-share figure (Item 6: 'Not Applicable')")})
vintages[-1]["periods"] = dict(sorted(vintages[-1]["periods"].items()))

pk22 = path(K22, "10-K__ceg-20221231.rows.txt")
s0 = start_at(pk22, "(In millions, except per share data) | 2022 | 2021 | 2020")
header(pk22, "Consolidated Statements of Operations and Comprehensive Income", s0 - 2, 3)
rev = row(pk22, "Total operating revenues", s0, 3)
ni = row(pk22, "Net (loss) income attributable to common shareholders", s0, 3)
e0 = start_at(pk22, "Earnings per average common share", after=s0)
eps = row(pk22, "Diluted", e0, 3)
sh0 = start_at(pk22, "Average shares of common stock outstanding:", after=s0)
sh = row(pk22, "Diluted", sh0, 3)
assert eps == [-0.49, None, None] and sh == [329, None, None], (eps, sh)
day = source("CE11", K22, pk22, "Constellation Energy Corporation FY2022 10-K",
             "the consolidated statements of operations: total operating revenues, net (loss) income attributable to common shareholders "
             "and diluted earnings per average common share with its average shares (2022; 2020-2021 without a per-share figure)")
vintages.append({"published": day, "source": "CE11", "kind": "10-K", "fy_label": "FY22",
                 "periods": {str(y): {"issuer": ISSUER if y == 2022 else PRED, "start": f"{y}-01-01", "end": f"{y}-12-31",
                                      "months": 12, "revenue_m": rev[i], "net_income_m": ni[i],
                                      "net_income_basis": "attributable to common shareholders", "eps_diluted": eps[i],
                                      "diluted_shares_m": sh[i], "eps_pro_forma": None}
                             for i, y in enumerate((2022, 2021, 2020))},
                 "eps_basis": ("diluted earnings per average common share (GAAP); the statement prints none for 2020 and 2021, before "
                               "the separation")})
vintages[-1]["periods"] = dict(sorted(vintages[-1]["periods"].items()))

# ── the Q4 2022 release: the year from the release until its 10-K (the CHTR q4_actuals encoding) ──────────────────────────────
Q4 = "0001868275-23-000012"
pq4 = path(Q4, "EX-99.1__ceg-20230216991.rows.txt")
t0 = start_at(pq4, "Twelve Months Ended December 31, 2022 | Twelve Months Ended December 31, 2021")
header(pq4, "(in millions, except per share data)", t0 - 1, 2)
rv = row(pq4, "Operating revenues", t0)
ni = row(pq4, "Net loss attributable to common shareholders", t0, 2)
e0 = start_at(pq4, "Earnings per average common share", after=t0)
eps = row(pq4, "Diluted", e0, 2)
assert (rv[0], rv[2], eps) == (24440, 19649, [-0.49, None]), (rv, eps)
day = source("CE10", Q4, pq4, "Constellation Energy Corporation Q4 2022 release (8-K of 2023-02-16, exhibit 99.1)",
             "the GAAP consolidated statement of operations for the twelve months of 2022 and 2021: operating revenues, net loss "
             "attributable to common shareholders and diluted earnings per average common share")
q4_actuals = [{"published": day, "source": "CE10", "fy": 2022,
               "period": {"issuer": ISSUER, "start": "2022-01-01", "end": "2022-12-31", "months": 12, "revenue_m": rv[0],
                          "net_income_m": ni[0], "net_income_basis": "attributable to common shareholders", "eps_diluted": eps[0],
                          "eps_pro_forma": None}}]

# ── the interim periods: each Q1-Q3 release's quarter and year to date (2022-2023); never a year ───────────────────────────────
REL = [("CE7", "0001868275-22-000042", "EX-99.1__ceg-20220512991.rows.txt", 2022, 1, "March 31", [0.32, None], None),
       ("CE8", "0001868275-22-000064", "EX-99.1__ceg-20220804991.rows.txt", 2022, 2, "June 30", [-0.34, None], [-0.02, None]),
       ("CE9", "0001868275-22-000091", "EX-99.1__ceg-20221108991.rows.txt", 2022, 3, "September 30", [-0.57, None], [-0.59, None]),
       ("CE12", "0001868275-23-000030", "EX-99.1__ceg-20230504991.rows.txt", 2023, 1, "March 31", [0.29, 0.32], None),
       ("CE13", "0001868275-23-000060", "EX-99.1__ceg-20230803991.rows.txt", 2023, 2, "June 30", [2.56, -0.34], [2.84, -0.02]),
       ("CE14", "0001868275-23-000078", "EX-99.1__ceg-20231106991.rows.txt", 2023, 3, "September 30", [2.26, -0.57], [5.11, -0.59])]
interims = []
for sid, acc, fname, fy, q, end, want_q, want_ytd in REL:
    p = path(acc, fname)
    hq = start_at(p, f"Three Months Ended {end}, {fy} | Three Months Ended {end}, {fy - 1}")
    header(p, "(in millions, except per share data)", hq - 1, 2)
    eq = row(p, "Diluted", start_at(p, "Earnings per average common share", after=hq), 2)
    assert eq == want_q, (sid, eq)
    if q == 1:
        ytd = eq
    else:
        span = {2: "Six", 3: "Nine"}[q]
        hy = start_at(p, f"{span} Months Ended {end}, {fy} | {span} Months Ended {end}, {fy - 1}", after=hq)
        ytd = row(p, "Diluted", start_at(p, "Earnings per average common share", after=hy), 2)
        assert ytd == want_ytd, (sid, ytd)
    day = source(sid, acc, p, f"Constellation Energy Corporation Q{q} {fy} release (8-K, exhibit 99.1)",
                 "the GAAP consolidated statements of operations: diluted earnings per average common share for the quarter"
                 + ("" if q == 1 else " and the year to date") + " and their year-ago columns (a dash before the separation)")
    interims.append({"published": day, "source": sid, "fy": fy, "q": q, "months": 3 * q, "quarter_eps_diluted": eq[0],
                     "prior_quarter_eps_diluted": eq[1], "ytd_eps_diluted": ytd[0], "prior_ytd_eps_diluted": ytd[1]})
interims.sort(key=lambda x: x["published"])

# ── the listing record, the name, the corporate history ───────────────────────────────────────────────────────────────────
p4 = path("0001104659-22-009016", "EX-99.1__tm224748d1_ex99-1.rows.txt")
p1 = path("0001104659-21-147516", "EX-99.1__tm2122880d9_ex99-1.rows.txt")
p5 = path("0001104659-22-010603", "EX-99.1__tm224960d4_ex99-1.rows.txt")
p5k = path("0001104659-22-010603", "8-K__tm224960d4_8k.rows.txt")
day5 = source("CE5", "0001104659-22-010603", p5, "Constellation Energy Corporation 8-K of 2022-02-02 (Items 1.01, 3.03, 5.01, 5.02, "
              "5.03, 7.01; exhibit 99.1, the press release)", "the completion of the separation and the start of regular-way trading")
listings = [
    {"published": SOURCES["CE4"]["published"], "source": "CE4", "kind": "information statement", "issuer": ISSUER,
     "quote": quote(p4, "Currently, there is no public market for our common stock.")},
    {"published": SOURCES["CE4"]["published"], "source": "CE4", "kind": "when-issued", "issuer": ISSUER,
     "quote": quote(p4, "We anticipate that trading in shares of our common stock will begin on a when-issued basis on or shortly before "
                        "the record date and will continue up to and including the distribution date.")},
    {"published": day5, "source": "CE5", "kind": "regular way", "issuer": ISSUER, "exchange": "Nasdaq Global Select Market",
     "symbol": "CEG", "effective": "2022-02-02",
     "quote": quote(p5, "Constellation will begin “regular way” trading on the Nasdaq Global Select Market today under the symbol “CEG.”")},
    {"published": day5, "source": "CE5", "kind": "distribution", "issuer": ISSUER,
     "quote": quote(p5k, "we became an independent, publicly traded company, and Exelon retained no ownership interest in the Company.")},
    {"published": SOURCES["CE6"]["published"], "source": "CE6", "kind": "listing", "issuer": ISSUER, "exchange": "Nasdaq",
     "symbol": "CEG", "effective": "2022-02-02",
     "quote": quote(pk21, "Our common stock is listed on the Nasdaq (trading symbol: CEG). It was listed on February 2, 2022 and as of "
                          "that date there were 326,663,937 shares of common stock outstanding and approximately 82,688 record holders of "
                          "common stock.")},
]
company_names = [{"published": SOURCES["CE1"]["published"], "source": "CE1", "company": ISSUER,
                  "quote": quote(p1, "Constellation Energy Corporation")}]
corporate_history = [
    {"published": SOURCES["CE4"]["published"], "source": "CE4",
     "quote": quote(p4, "As a result of the separation, Exelon’s competitive power generation and customer-facing energy businesses "
                        "conducted through Exelon Generation Company, LLC (“Generation”) and its subsidiaries will be owned by the "
                        "Company, which will be an independent, publicly-traded company.")},
    {"published": SOURCES["CE6"]["published"], "source": "CE6",
     "quote": quote(pk21, "Constellation Energy Corporation (“CEG Parent” or the “Company”), a Pennsylvania corporation and a direct, "
                          "wholly owned subsidiary of Exelon, was newly formed for the purpose of separation and had not engaged in any "
                          "activities except in preparation for the distribution.")},
    {"published": SOURCES["CE6"]["published"], "source": "CE6",
     "quote": quote(pk21, "On February 1, 2022, Exelon completed the separation through a pro-rata distribution of all of the "
                          "outstanding shares of our common stock, no par value, for every three shares of Exelon common stock held on "
                          "January 20, 2022, the record date of the distribution. We are now an independent, publicly traded company "
                          "listed on the NASDAQ exchange under the symbol “CEG”, and regular-way trading began on February 2, 2022.")},
]

facts = {
    "_doc": ("Point-in-time fact sheet for CEG (Constellation Energy Corporation, CIK 1868275), generated by "
             "retro/generators/ceg/gen_ceg.py from the filings; every value is tied to a source and becomes visible only on or after its "
             "'published' date (EDGAR's acceptance time in ET: accepted at or after 16:00, the next trading day). It holds what decides "
             "whether a date can be built under method r2, and nothing else: each information statement's and 10-K's annual history, the "
             "Q4 2022 release's year until its 10-K, the interim periods, the listing record, the name, the corporate history and the "
             "price basis. No share of Constellation Energy Corporation traded regular way before 2022-02-02, and no filing to "
             "2023-12-31 publishes a full year of positive EPS of its own shares (the historical years are Exelon Generation Company, "
             "LLC's, with no per-share figure; the pro forma figures are never used; FY2022 is a loss), so no date of 2008-2023 is "
             "built (retro/README.md, \"CEG\"). The symbol CEG was used before by Constellation Energy Group, Inc. (CIK 1004440), another "
             "issuer, which is not part of this series. No print, guide, signal or theme event is transcribed, and the builder refuses "
             "any date that passes the gate until they are."),
    "ticker": "CEG",
    "company": ISSUER,
    "price_basis": ("Yahoo's CEG series is Constellation Energy Corporation's common stock (Nasdaq: CEG) from its first point, "
                    "2022-01-19 (firstTradeDate), when-issued trading before the 2022-02-01 distribution; regular-way trading began on "
                    "2022-02-02 (the 8-K of that day). Yahoo's series records dividends only (no split): its close is the price as "
                    "traded. No row of Constellation Energy Group, Inc.'s stock (NYSE: CEG, CIK 1004440, another issuer) is in it or used."),
    "series_start": "2022-01-19",
    "listing_date": "2022-02-02",
    "sources": SOURCES,
    "history_vintages": sorted(vintages, key=lambda v: v["published"]),
    "q4_actuals": q4_actuals,
    "interims": interims,
    "listings": sorted(listings, key=lambda x: x["published"]),
    "company_names": company_names,
    "corporate_history": corporate_history,
    "amendments": [{"published": SOURCES["CE3"]["published"], "source": "CE3", "quote": amend_quote,
                    "note": "the Form 10's Amendment No. 2 files the cover and an exhibit only: not a vintage (no figure the gate reads)"},
                   {"published": SOURCES["CE6"]["published"], "source": "CE6", "quote": item6,
                    "note": "the FY2021 10-K's Item 6 ('SELECTED FINANCIAL DATA')"}],
    "prints": [], "guides": [], "dividends": [], "events": [], "splits": [],
}
out = A.out or os.path.join(REPO, "retro", "facts", "CEG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_ceg.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(q4_actuals)} Q4 release, {len(interims)} interims, "
      f"{len(listings)} listing facts; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
