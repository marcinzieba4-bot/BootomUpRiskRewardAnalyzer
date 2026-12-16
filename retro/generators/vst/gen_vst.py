#!/usr/bin/env python3
"""Generate retro/facts/VST.json (the 2008-2019 setup) from Vistra Energy Corp.'s own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its
own filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before 2019-12-31 are read
(the last one is the Q3 2019 10-Q of 2019-11-05). The fact sheet holds what decides whether a date can be built under method r2: the
annual history of each offering document and 10-K vintage (selected financial data: the Successor's per-share figures, and the
Predecessor's periods, another issuer's, apart), each Q4 release's year until its 10-K, the interim periods of the 10-Qs (2017-2019),
the pro forma figures (shown, never used), the listing record, the name, the dividend record and the price basis. No print, guide or
signal is transcribed: no date of 2008-2019 can be built (retro/README.md, "VST"). Run (the downloads, CIK 1692819):

    edgar.py index 1692819 <dir>
    edgar.py fetch 1692819 <dir> --from 2016-12-01 --to 2019-12-31 --forms S-1 S-1/A 8-A12B 424B3 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/vst/gen_vst.py --filings <dir> [--out retro/facts/VST.json] [--checklist <dir>/checklist_vst.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vst.json

Extending it (2020 on): append the later 10-K vintages, Q4 releases and interims (or, once a date passes the gate, the prints, guides
and signals) in a gen_vst_2023.py that reads this sheet and asserts every earlier fact unchanged (the FANG, TRGP, PYPL and MRNA pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/vst -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/VST.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_vst.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2019-12-31"
CIK = 1692819
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar (Yahoo serves no VST close before 2016-10-05)
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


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


def num(c):
    """A table cell as a number; a dash (the tables print one for a period without the item, e.g. the Predecessor's per-share
    figure: it had no shares) is None."""
    c = c.strip().replace(",", "").replace("$", "")
    if c in ("--", "—", "-", "–"):
        return None
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def start_at(p, exact, nth=0):
    """The index of the nth line equal to `exact` (a section heading, not its table-of-contents entry)."""
    return [i for i, x in enumerate(lines(p)) if x == exact][nth]


def row(p, label, start=0, cols=None):
    """The first row from line `start` whose first cell is `label`, as numbers; the row goes on the checklist."""
    for x in lines(p)[start:]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] == label:
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, label, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, label))


def header(p, text, start, span=8):
    assert text in lines(p)[start:start + span], (p, text)
    CHECK.setdefault(p, []).append(text)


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


ISSUER = "Vistra Energy Corp."
PRED = "TCEH (the Predecessor)"


def period(issuer, start, end, months, rev, ni, eps=None, sh=None, label=None):
    p = {"issuer": issuer, "start": start, "end": end, "months": months, "revenue_m": rev, "net_income_m": ni,
         "eps_diluted": eps, "diluted_shares_m": sh, "eps_pro_forma": None}
    if label:
        p["label"] = label
    return p


PRED_NOTE = ("the Predecessor (TCEH, the debtor subsidiaries of Energy Future Holdings that emerged as Vistra Energy's subsidiaries on "
             "2016-10-03) had no common shares: its periods print no per-share figure and are another issuer's, never substituted "
             "(the KMI, CTVA, LYB and CHTR rule)")
vintages = []

# ── the S-1 and S-1/A No. 1: the Predecessor's selected data only (the nine months of 2016 and 2015, the years 2011-2015) ──────────
S1_COLS = [("P 2016-01-01..2016-09-30", "2016-01-01", "2016-09-30", 9), ("P 2015-01-01..2015-09-30", "2015-01-01", "2015-09-30", 9),
           ("P 2015", "2015-01-01", "2015-12-31", 12), ("P 2014", "2014-01-01", "2014-12-31", 12), ("P 2013", "2013-01-01", "2013-12-31", 12),
           ("P 2012", "2012-01-01", "2012-12-31", 12), ("P 2011", "2011-01-01", "2011-12-31", 12)]
for sid, acc, fname, title, label in (
        ("VS1", "0001193125-16-802608", "S-1__d312912ds1.rows.txt", "Vistra Energy S-1 registration statement (resale by the "
         "selling stockholders)", "S-1"),
        ("VS2", "0001193125-17-043273", "S-1_A__d312912ds1a.rows.txt", "Vistra Energy S-1/A, Amendment No. 1", "S-1/A No. 1")):
    p = path(acc, fname)
    s0 = start_at(p, "Selected Historical Consolidated Financial Information", -1)
    header(p, "2016 | 2015 | 2015 | 2014 | 2013 | 2012 | 2011", s0)
    rev = row(p, "Operating revenues", s0, 7)
    ni = row(p, "Net loss attributable to our Predecessor", s0, 7)
    assert not any("per weighted average share" in x for x in lines(p)[s0:s0 + 14]), "the Predecessor's data prints no per-share row"
    periods = {k: period(PRED, a, b, m, rev[i], ni[i], label=k) for i, (k, a, b, m) in enumerate(S1_COLS)}
    day = source(sid, acc, p, title, "Selected Historical Consolidated Financial Information (the Predecessor's operating revenues and "
                 "net loss: the nine months of 2016 and 2015, the years 2011-2015; no per-share figure); the OTCQX trading record")
    vintages.append({"published": day, "source": sid, "kind": "offering", "fy_label": label, "periods": periods,
                     "eps_basis": "no per-share figure of Vistra Energy's own shares: " + PRED_NOTE})

# ── the S-1/A No. 2 and No. 3 and the 424B3 prospectus: the Successor's period from 2016-10-03 and the Predecessor's ───────────────
S2_COLS = [("S 2016-10-03..2016-12-31", ISSUER, "2016-10-03", "2016-12-31", 3),
           ("P 2016-01-01..2016-10-02", PRED, "2016-01-01", "2016-10-02", 9),
           ("P 2015", PRED, "2015-01-01", "2015-12-31", 12), ("P 2014", PRED, "2014-01-01", "2014-12-31", 12),
           ("P 2013", PRED, "2013-01-01", "2013-12-31", 12), ("P 2012", PRED, "2012-01-01", "2012-12-31", 12),
           ("P 2011", PRED, "2011-01-01", "2011-12-31", 12)]
EPS_S2 = "Net loss per weighted average share of common stock outstanding — basic and diluted"
for sid, acc, fname, title, label in (
        ("VS3", "0001193125-17-110857", "S-1_A__d312912ds1a.rows.txt", "Vistra Energy S-1/A, Amendment No. 2", "S-1/A No. 2"),
        ("VS4", "0001193125-17-152235", "S-1_A__d312912ds1a.rows.txt", "Vistra Energy S-1/A, Amendment No. 3", "S-1/A No. 3"),
        ("VS5", "0001193125-17-164412", "424B3__d312912d424b3.rows.txt", "Vistra Energy prospectus (424B3 of 2017-05-09)",
         "424B3 prospectus")):
    p = path(acc, fname)
    s0 = start_at(p, "Selected Historical Consolidated Financial Information", -1)
    header(p, "2015 | 2014 | 2013 | 2012 | 2011", s0)
    rev = row(p, "Operating revenues", s0, 7)
    ni = row(p, "Net income (loss) (a)", s0, 7)
    sh = row(p, "Weighted average shares of common stock outstanding — basic and diluted", s0, 7)
    eps = row(p, EPS_S2, s0, 7)
    assert eps == [-0.38] + [None] * 6 and sh == [428] + [None] * 6, (sid, eps, sh)
    periods = {k: period(who, a, b, m, rev[i], ni[i], eps[i], sh[i], k) for i, (k, who, a, b, m) in enumerate(S2_COLS)}
    day = source(sid, acc, p, title, "Selected Historical Consolidated Financial Information (the Successor's period from October 3, 2016 "
                 "through December 31, 2016: operating revenues, net loss, weighted average shares and net loss per share; the "
                 "Predecessor's periods: operating revenues and net income (loss), no per-share figure); the pro forma statement of "
                 "income for 2016 (shown, never used); the OTCQX trading record")
    vintages.append({"published": day, "source": sid, "kind": "offering", "fy_label": label, "periods": periods,
                     "eps_basis": ("net loss per weighted average share of common stock outstanding, basic and diluted, of Vistra Energy "
                                   "(the Successor) for its period from the 2016-10-03 emergence (fresh-start reporting): a period, not "
                                   "a year; ") + PRED_NOTE})

# ── the 10-Ks: Item 6 (FY2017, FY2018) and the EPS note's diluted shares ───────────────────────────────────────────────────────
K17, K18 = "0001692819-18-000018", "0001692819-19-000005"
for sid, acc, fname, fy, title, ni_label, eps_label, cols, want in (
        ("VS10", K17, "10-K__vistra-12312017x10k.rows.txt", "FY17", "Vistra Energy FY2017 10-K", "Net income (loss) (a)",
         "Net loss per weighted average share of common stock outstanding — diluted",
         [("2017", ISSUER, "2017-01-01", "2017-12-31", 12), ("S 2016-10-03..2016-12-31", ISSUER, "2016-10-03", "2016-12-31", 3),
          ("P 2016-01-01..2016-10-02", PRED, "2016-01-01", "2016-10-02", 9), ("P 2015", PRED, "2015-01-01", "2015-12-31", 12),
          ("P 2014", PRED, "2014-01-01", "2014-12-31", 12), ("P 2013", PRED, "2013-01-01", "2013-12-31", 12)], [-0.59, -0.38]),
        ("VS16", K18, "10-K__vistra-20181231x10k.rows.txt", "FY18", "Vistra Energy FY2018 10-K",
         "Net income (loss) attributable to Vistra Energy/the Predecessor (b)",
         "Net loss per weighted average share of common stock outstanding — diluted",
         [("2018", ISSUER, "2018-01-01", "2018-12-31", 12), ("2017", ISSUER, "2017-01-01", "2017-12-31", 12),
          ("S 2016-10-03..2016-12-31", ISSUER, "2016-10-03", "2016-12-31", 3),
          ("P 2016-01-01..2016-10-02", PRED, "2016-01-01", "2016-10-02", 9), ("P 2015", PRED, "2015-01-01", "2015-12-31", 12),
          ("P 2014", PRED, "2014-01-01", "2014-12-31", 12)], [-0.11, -0.59, -0.38])):
    p = path(acc, fname)
    s0 = next(i for i, x in enumerate(lines(p)) if x.startswith("VISTRA ENERGY CORP.SELECTED CONSOLIDATED FINANCIAL INFORMATION"))
    CHECK.setdefault(p, []).append(lines(p)[s0])
    n = len(cols)
    rev = row(p, "Operating revenues", s0, n)
    ni = row(p, ni_label, s0, n)
    eps = row(p, eps_label, s0, len(want))
    assert eps == want, (sid, eps)
    # the diluted shares from the EPS note (the Successor's periods)
    e0 = next(i for i, x in enumerate(lines(p)) if x.endswith("| EARNINGS PER SHARE") and i > s0)
    if sid == "VS10":
        r = row(p, "Net loss available for common stock — diluted", e0, 6)
        sh = [r[1], r[4]]
        assert [r[2], r[5]] == want
    else:
        sh = row(p, "Weighted average shares of common stock outstanding — diluted", e0, 3)
        assert row(p, "Net loss per weighted average share of common stock outstanding — diluted", e0, 3) == want
    periods = {}
    for i, (k, who, a, b, m) in enumerate(cols):
        own = i < len(want)
        periods[k] = period(who, a, b, m, rev[i], ni[i], eps[i] if own else None,
                            round(sh[i] / 1e6, 6) if own else None, None if k.isdigit() else k)
    day = source(sid, acc, p, title, "Item 6, Selected Financial Data (operating revenues, net income (loss), net loss per share of the "
                 "Successor's periods, the Predecessor's periods without a per-share figure); the earnings per share note (diluted "
                 "shares); Item 5 (the listing and the dividend record)")
    vintages.append({"published": day, "source": sid, "kind": "10-K", "fy_label": fy, "periods": periods,
                     "eps_basis": ("net loss per weighted average share of common stock outstanding, diluted (GAAP; Vistra Energy "
                                   "publishes no per-share figure excluding one-offs: its non-GAAP measures are Adjusted EBITDA and "
                                   "adjusted free cash flow); ") + PRED_NOTE})

# the FY2018 10-K/A: replaced certifications only (no figure changes, so not a vintage)
pka = path("0001193125-19-198162", "10-K_A__d740310d10ka.rows.txt")
source("VS17", "0001193125-19-198162", pka, "Vistra Energy FY2018 10-K/A (Amendment No. 1)", "the certifications only; no figure")
amend_quote = quote(pka, "is being filed for the purpose of updating Exhibits 31.1, 31.2, 32.1 and 32.2 (the “Original Exhibits”), which, "
                         "due to an administrative error, were inadvertently filed as the respective exhibits from the Company’s previous "
                         "Annual Report on Form 10-K for the fiscal year ended December 31, 2017")
assert not any("per weighted average share" in x for x in lines(pka)), "the 10-K/A prints no figure"

# ── the Q4 releases: each year from the release until its 10-K (the CHTR and MRNA q4_actuals encoding) ──────────────────────────
q4_actuals = []
p = path("0001193125-18-057237", "EX-99.(A)__d536429dex99a.rows.txt")
s0 = start_at(p, "CONDENSED STATEMENT OF CONSOLIDATED INCOME")
header(p, "YEAR ENDED DECEMBER 31, 2017", s0)
rev, ni = row(p, "Operating revenues", s0, 1), row(p, "Net income", s0, 1)
s1 = start_at(p, "Net income per weighted average share of common stock outstanding:")
CHECK.setdefault(p, []).append(lines(p)[s1])
sh, eps = row(p, "Diluted", s0, 1), row(p, "Diluted", s1, 1)
assert eps == [-0.59], eps
day = source("VS11", "0001193125-18-057237", p, "Vistra Energy Q4 2017 release (8-K of 2018-02-26, exhibit 99(a))",
             "the condensed statement of consolidated income for the year 2017 (operating revenues, net loss, diluted shares and net "
             "loss per share); the net loss's two named items")
q4_actuals.append({"published": day, "source": "VS11", "fy": 2017,
                   "period": period(ISSUER, "2017-01-01", "2017-12-31", 12, rev[0], ni[0], eps[0], round(sh[0] / 1e6, 6)),
                   "items_quote": quote(p, "Vistra reported a full year 2017 net loss of $254 million, primarily due to the $451 million "
                                           "write-down of its deferred tax asset balance as a result of tax reform’s reduction in the "
                                           "federal corporate tax rate from 35% to 21%, as well as the $206 million charge related to "
                                           "Vistra’s decision in 2017 to retire three coal plants."),
                   "note": ("the items are stated in dollars only, with no per-share figure and no net income without them; nothing is "
                            "derived (the year is a loss with no company figure excluding its one-offs, excluded like any loss)")})
p = path("0001193125-19-055469", "EX-99.1__*.rows.txt")
s0 = next(i for i, x in enumerate(lines(p)) if x.startswith("VISTRA ENERGY CORP. STATEMENTS OF CONSOLIDATED INCOME (LOSS)"))
CHECK.setdefault(p, []).append(lines(p)[s0])
rev, ni = row(p, "Operating revenues", s0, 4), row(p, "Net loss attributable to Vistra Energy", s0, 3)
sh = row(p, "Diluted", s0, 3)
s1 = next(i for i, x in enumerate(lines(p)) if x == "Net loss per weighted average share of common stock outstanding:" and i > s0)
CHECK.setdefault(p, []).append(lines(p)[s1])
eps = row(p, "Diluted", s1, 3)
assert eps == [-0.11, -0.59, -0.38], eps
ongo = row(p, "Ongoing Operations Net Income (Loss)1", 0, 2)
assert ongo == [-161, -7], ongo
day = source("VS15", "0001193125-19-055469", p, "Vistra Energy Q4 2018 release (8-K of 2019-02-28, exhibit 99.1)",
             "the statements of consolidated income (loss) for 2018 (operating revenues, net loss attributable to Vistra Energy, "
             "diluted shares and net loss per share); the Ongoing Operations net loss (the Asset Closure segment excluded)")
q4_actuals.append({"published": day, "source": "VS15", "fy": 2018,
                   "period": period(ISSUER, "2018-01-01", "2018-12-31", 12, rev[0], ni[0], eps[0], round(sh[0] / 1e6, 6)),
                   "ongoing_quote": quote(p, "For the full year, Vistra reported a Net Loss from Ongoing Operations of $7 million"),
                   "note": ("the release's only other earnings figure, the Ongoing Operations net loss ($7 million, the Asset Closure "
                            "segment's results excluded: a segment's own results, which recur, the ETR reading of a business's own results), is a loss too and "
                            "has no per-share figure; nothing is derived")})

# ── the interim periods: each 10-Q's year to date (2017-2019); never a year ─────────────────────────────────────────────────────
interims = []
TENQ = [("VS7", "0001692819-17-000004", "10-Q__vistra-2017331x10q.rows.txt", 2017, 1, [0.18]),
        ("VS8", "0001692819-17-000010", "10-Q__vistra-2017630x10q.rows.txt", 2017, 2, [-0.06, 0.12]),
        ("VS9", "0001692819-17-000022", "10-Q__vistra-2017930x10q.rows.txt", 2017, 3, [0.64, 0.76]),
        ("VS12", "0001692819-18-000022", "10-Q__vistra-2018331x10q.rows.txt", 2018, 1, [-0.71, 0.18]),
        ("VS13", "0001692819-18-000045", "10-Q__vistra-2018630x10q.rows.txt", 2018, 2, [0.20, -0.06, -0.41, 0.12]),
        ("VS14", "0001692819-18-000048", "10-Q__vistra-2018930x10q.rows.txt", 2018, 3, [0.61, 0.64, 0.26, 0.76]),
        ("VS18", "0001692819-19-000008", "10-Q__vistra-2019331x10q.rows.txt", 2019, 1, [0.44, -0.71]),
        ("VS19", "0001692819-19-000015", "10-Q__vistra2019063010q.rows.txt", 2019, 2, [0.70, 0.20, 1.15, -0.41]),
        ("VS20", "0001692819-19-000018", "10-Q__vistra-20190930x10q.rows.txt", 2019, 3, [0.23, 0.61, 1.42, 0.26])]
for sid, acc, fname, fy, q, want in TENQ:
    p = path(acc, fname)
    s0 = next(i for i, x in enumerate(lines(p)) if x.startswith("CONDENSED STATEMENTS OF CONSOLIDATED INCOME"))
    s1 = next(i for i, x in enumerate(lines(p)) if i > s0 and x.startswith("Net income") and
              x.endswith("per weighted average share of common stock outstanding:"))
    CHECK.setdefault(p, []).append(lines(p)[s1])
    eps = row(p, "Diluted", s1, len(want))
    assert eps == want, (sid, eps)
    if fy == 2017:      # the year-ago columns are the Predecessor's, with no per-share figure
        ytd, prior = (eps[0], None) if q == 1 else (eps[1], None)
    else:
        ytd, prior = (eps[0], eps[1]) if q == 1 else (eps[2], eps[3])
    day = source(sid, acc, p, f"Vistra Energy Q{q} {fy} 10-Q", "the condensed statements of consolidated income (loss): net income "
                 "(loss) per weighted average share of common stock outstanding, diluted, for the quarter and the year to date (and, "
                 "from 2018, their year-ago columns)")
    interims.append({"published": day, "source": sid, "fy": fy, "q": q, "months": 3 * q, "quarter_eps_diluted": eps[0],
                     "ytd_eps_diluted": ytd, "prior_ytd_eps_diluted": prior})
interims.sort(key=lambda x: x["published"])

# ── the pro forma figures (shown, never used: the CTVA, CHTR, FANG and MRNA rule) ───────────────────────────────────────────────
p5 = path("0001193125-17-164412", "424B3__d312912d424b3.rows.txt")
s0 = start_at(p5, "Unaudited Pro Forma Condensed Consolidated Statement of Income (Loss) of Vistra Energy")
pf5 = row(p5, "Basic income per share available to common shareholders", s0, 2)
assert pf5 == [-0.38, -0.02], pf5
pmerge = path("0001193125-18-019113", "424B3__d467112d424b3.rows.txt")
source("VS21", "0001193125-18-019113", pmerge, "Vistra Energy and Dynegy joint proxy statement and prospectus (424B3 of the S-4)",
       "the unaudited pro forma condensed combined per-share figures (shown, never used) and Vistra Energy's summary selected data "
       "(no new full year)")
s0 = start_at(pmerge, "Pro Forma Condensed Combined Consolidated Statement of Income Information:")
pfm = row(pmerge, "Net income (loss) per weighted average share of common stock outstanding—diluted", s0, 2)
assert pfm == [0.56, -1.50], pfm
pro_forma = [
    {"published": SOURCES["VS5"]["published"], "source": "VS5", "period": "2016 (the Predecessor's January 1 to October 2 and the "
     "Successor's October 3 to December 31, as if emerged on 2016-01-01)", "eps_pro_forma": pf5[1],
     "row": "Basic income per share available to common shareholders"},
    {"published": SOURCES["VS21"]["published"], "source": "VS21", "period": "the year 2016 and the nine months of 2017, combined with "
     "Dynegy as if merged", "eps_pro_forma": {"2016": pfm[1], "2017-01-01..2017-09-30": pfm[0]},
     "row": "Net income (loss) per weighted average share of common stock outstanding—diluted"}]

# ── the listing record, the name, the corporate history, the dividend record ────────────────────────────────────────────────────
p1 = path("0001193125-16-802608", "S-1__d312912ds1.rows.txt")
pk17 = path(K17, "10-K__vistra-12312017x10k.rows.txt")
p8 = path("0001193125-17-158656", "8-A12B__d378690d8a12b.rows.txt")
day = source("VS6", "0001193125-17-158656", p8, "Vistra Energy Form 8-A12B of 2017-05-04", "the registration of the common stock on the NYSE")
listings = [
    {"published": SOURCES["VS1"]["published"], "source": "VS1", "kind": "otc", "issuer": ISSUER, "exchange": "OTCQX U.S.",
     "symbol": "VSTE", "effective": "2016-10-04",
     "quote": quote(p1, "Our common stock is quoted on the OTCQX U.S. market under the symbol “VSTE” and has been trading since October "
                        "4, 2016. No established trading market existed for our common stock prior to this date.")},
    {"published": day, "source": "VS6", "kind": "registration", "issuer": ISSUER,
     "quote": quote(p8, "Common stock, par value $0.01 per share | New York Stock Exchange")},
    {"published": SOURCES["VS5"]["published"], "source": "VS5", "kind": "offering", "issuer": ISSUER,
     "quote": quote(p5, "We have applied to list our common stock for trading on the New York Stock Exchange, which we refer to as the "
                        "NYSE, under the symbol “VST .”")},
    {"published": SOURCES["VS10"]["published"], "source": "VS10", "kind": "listing", "issuer": ISSUER, "exchange": "NYSE",
     "symbol": "VST", "effective": "2017-05-10",
     "quote": quote(pk17, 'Since May 10, 2017, Vistra Energy\'s common stock has been listed on the NYSE under the symbol "VST". Upon '
                          'Emergence and through May 9, 2017, Vistra Energy\'s common stock was listed on the OTCQX U.S. under the symbol '
                          '"VSTE".')},
]
company_names = [{"published": SOURCES["VS1"]["published"], "source": "VS1", "company": ISSUER,
                  "quote": quote(p1, "Vistra Energy Corp., formerly known as TCEH Corp., and/or its subsidiaries, depending on context.")}]
history_quote = quote(pk17, "On the Effective Date, subsidiaries of TCEH that were Debtors in the Chapter 11 Cases (the TCEH Debtors) and "
                            "certain EFH Corp. subsidiaries (the Contributed EFH Debtors) completed their reorganization under the "
                            "Bankruptcy Code and emerged from the Chapter 11 Cases as subsidiaries of a newly formed company, Vistra Energy "
                            "(our Successor).")
effective_quote = quote(pk17, "October 3, 2016, the date the TCEH Debtors and the Contributed EFH Debtors completed their reorganization "
                              "under the Bankruptcy Code and emerged from the Chapter 11 Cases")
pq3 = path("0001193125-18-316341", "EX-99.1__*.rows.txt")
day3 = source("VS22", "0001193125-18-316341", pq3, "Vistra Energy Q3 2018 release (8-K of 2018-11-02, exhibit 99.1)",
              "the adoption of the annual dividend program")
p15 = path("0001193125-19-055469", "EX-99.1__*.rows.txt")
dividend_record = [
    {"published": SOURCES["VS10"]["published"], "source": "VS10", "kind": "special",
     "quote": quote(pk17, "Other than a one-time dividend in the aggregate amount of approximately $1 billion ($2.32 per share of common "
                          "stock) to holders of record of our common stock on December 19, 2016, Vistra Energy has never paid a dividend on "
                          "our common stock, and the Board has no present intention to declare or pay dividends in the future."),
     "note": "the special dividend is not a rate (a one-time payment); Yahoo's series books it as a dividend (2016-12-15), no price factor"},
    {"published": day3, "source": "VS22", "kind": "intention",
     "quote": quote(pq3, "Adoption by board of directors of annual dividend program expected to begin in the first quarter of 2019 at "
                         "approximately $0.50 per share"),
     "note": "an intention, not a declaration"},
    {"published": SOURCES["VS15"]["published"], "source": "VS15", "kind": "declared",
     "quote": quote(p15, "announced initial quarterly dividend of $0.125 per share to be paid on March 29, 2019 to shareholders of record "
                         "as of March 15, 2019"),
     "quarterly": 0.125},
]

facts = {
    "_doc": ("Point-in-time fact sheet for VST (Vistra Energy Corp., CIK 1692819; EDGAR's current name Vistra Corp., its former name "
             "TCEH Corp.), generated by retro/generators/vst/gen_vst.py from the filings; every value is tied to a source and becomes "
             "visible only on or after its 'published' date (EDGAR's acceptance time in ET: accepted at or after 16:00, the next trading "
             "day). It holds what decides whether a date can be built under method r2, and nothing else: each offering document's and "
             "10-K's selected data (the Successor's periods from the 2016-10-03 emergence and the Predecessor's periods, another "
             "issuer's), each Q4 release's year until its 10-K, the interim periods, the pro forma figures (never used), the listing "
             "record, the name, the dividend record and the price basis. No share of Vistra Energy traded before October 2016, and every "
             "full year of its own shares that any filing to 2019-12-31 reports (2017, 2018) is a loss per share, so no date of "
             "2008-2019 has a full year of positive EPS to anchor a P/E and none is built (retro/README.md, \"VST\"). No print, guide, "
             "signal or theme event is transcribed, and the builder refuses any date that passes the gate until they are."),
    "ticker": "VST",
    "company": ISSUER,
    "price_basis": ("Yahoo's VST series is Vistra Energy's common stock from its first point, 2016-10-05 (firstTradeDate): quoted on the "
                    "OTCQX U.S. market as VSTE to 2017-05-09 and listed on the NYSE as VST from 2017-05-10 (the FY2017 10-K); the filings "
                    "date the first OTCQX trading October 4, 2016, a day before Yahoo's first close. Yahoo's series records no split, and "
                    "the 2016 special dividend ($2.32, ex 2016-12-15) and the 2019 quarterly dividends as dividends only, so its close is "
                    "the price as traded. No share of the issuer traded before; the Predecessor (TCEH) had no common shares."),
    "series_start": "2016-10-05",
    "sources": SOURCES,
    "history_vintages": sorted(vintages, key=lambda v: v["published"]),
    "q4_actuals": q4_actuals,
    "interims": interims,
    "pro_forma": pro_forma,
    "listings": sorted(listings, key=lambda x: x["published"]),
    "company_names": company_names,
    "corporate_history": [{"published": SOURCES["VS10"]["published"], "source": "VS10", "quote": history_quote,
                           "effective_date_quote": effective_quote}],
    "dividend_record": dividend_record,
    "amendments": [{"published": SOURCES["VS17"]["published"], "source": "VS17", "quote": amend_quote,
                    "note": "certifications only: not a vintage (no figure the gate reads changes)"}],
    "prints": [], "guides": [], "dividends": [], "events": [], "splits": [], "distributions": [],
}
out = A.out or os.path.join(REPO, "retro", "facts", "VST.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_vst.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(q4_actuals)} Q4 releases, {len(interims)} interims, "
      f"{len(listings)} listing facts; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
