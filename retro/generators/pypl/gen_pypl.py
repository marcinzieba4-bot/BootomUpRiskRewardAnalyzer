#!/usr/bin/env python3
"""Generate retro/facts/PYPL.json (PayPal Holdings, Inc., CIK 1633917, NASDAQ: PYPL) for 2008-2017 from the filings.

The discipline of gen_fang.py and gen_trgp.py (retro/README.md, "PYPL"): each figure from its own row by label under an anchored
heading, each quoted sentence asserted present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T
value) computed here, never typed, and a verbatim checklist written. PayPal Holdings listed on 2015-07-20 at its separation from
eBay, so the sheet holds no fact before its Form 10: the Form 10/A No. 5 (the gate's first vintage: combined statements, no historical
EPS, pro forma EPS only), the FY2015 and FY2016 10-Ks (the first two vintages with PayPal's own EPS), the nine earnings releases from
Q3 2015 (only the previous print of the first date) to Q3 2017 with their guides, each Q4 release's full year (and the prior year it
prints), the 10-Ks' own words for the durability call, and the rule-T values of the filings public on the first buildable date
(2016-01-29: the Form 10 and the Q4 2015 release). Run:

    python3 retro/tools/edgar.py index 1633917 <dir>
    python3 retro/tools/edgar.py fetch 1633917 <dir> --from 2015-06-01 --to 2018-02-28 --forms 10-K 10-Q 8-K 10-12B/A
    python3 -I retro/generators/pypl/gen_pypl.py --filings <dir> [--out retro/facts/PYPL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pypl.json

Later ranges (2018-2021, 2022-2026) append with their own gen_pypl_<range>.py, asserting this sheet's facts unchanged (the FANG and
TRGP pattern): the sheet's lists are ordered by date and every key a later batch needs is already present (empty where unused).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, eightk/, other/); outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PYPL.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pypl.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2017-12-29"
CIK = 1633917
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    out = []
    for c in x.split("|")[1:]:
        c = c.strip()
        if not c or c.endswith("%") or c in ("N/A", "**") or c.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def anchor(ls, after):
    """The first line containing `after` (case-insensitive); an all-capitals `after` is a heading, matched as the whole line."""
    if not after:
        return 0
    if after.isupper():
        return next(i for i, x in enumerate(ls) if x == after)
    return next(i for i, x in enumerate(ls) if after.lower() in x.lower())


def row(p, labels, after=None, n=None):
    """The first row whose first cell is one of `labels`, from the first line containing `after` (case-insensitive), as numbers;
    the row goes on the checklist."""
    labels = (labels,) if isinstance(labels, str) else labels
    ls = lines(p)
    i0 = anchor(ls, after)
    for i in range(i0, len(ls)):
        x = ls[i]
        if x.split("|")[0].strip() in labels:
            v = cells(x)
            assert n is None or len(v) >= n, (p, labels, v)
            CHECK.setdefault(p, []).append(x)
            return v
    raise AssertionError((p, labels, after))


def line_with(p, start, after=None):
    """The whole line that starts with `start` (after the first line containing `after`), quoted."""
    ls = lines(p)
    for x in ls[anchor(ls, after):]:
        if x.startswith(start):
            return quote(p, x)
    raise AssertionError((p, start, after))


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SOURCES = {}


def source(sid, acc, doc, title):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return day


# ── the Form 10 (Amendment No. 5): the gate's first vintage ────────────────────────────────────────────────────────────────────
F10_ACC = "0001193125-15-237232"
F10 = path(F10_ACC, "EX-99.1__*.rows.txt")
f10_day = source("PY1", F10_ACC, F10, "PayPal Holdings, Inc. Form 10, Amendment No. 5, exhibit 99.1 (information statement)")
sel = row(F10, "Net revenue", "PayPal derived the selected combined statement of income data", 9)
opi = row(F10, "Operating income", "PayPal derived the selected combined statement of income data", 9)
ni = row(F10, "Net income", "PayPal derived the selected combined statement of income data", 9)
pf_eps = row(F10, "Diluted", "PayPal derived the selected combined statement of income data", 2)
# columns: pro forma Q1 2015, Q1 2015, Q1 2014, pro forma 2014, 2014, 2013, 2012, 2011, 2010
f10_years = {2014: 4, 2013: 5, 2012: 6, 2011: 7, 2010: 8}
no_hist_eps = quote(F10, "Historical basic and diluted earnings per share are not presented because PayPal’s financial information has been "
                         "prepared on a combined basis.")
f10_periods = {str(y): {"issuer": "PayPal (combined, as part of eBay Inc.)", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12,
                        "revenue_m": sel[i], "net_income_m": ni[i], "eps_diluted": None,
                        "eps_pro_forma": pf_eps[1] if y == 2014 else None} for y, i in f10_years.items()}
assert pf_eps[1] == 0.31 and sel[4] == 8025 and ni[4] == 419
# the MD&A's three-year transaction expense and transaction and loan losses rows (2014, 2013, 2012)
_ls = lines(F10)
_i = next(i for i, x in enumerate(_ls) if x.startswith("Transaction expense | 2,170 | 1,835 | 1,518"))
f10_te = cells(quote(F10, _ls[_i]))
f10_tl = cells(quote(F10, _ls[_i + 1]))
assert _ls[_i + 1].startswith("Transaction and loan losses | 646 | 502 | 365")
acc_f10 = row(F10, "Active customer accounts", "summary of our active customer accounts, number of payment transactions and TPV", 3)
tpv_f10 = row(F10, "Total TPV", "summary of our active customer accounts, number of payment transactions and TPV", 3)
f10_rev_type = (row(F10, "Transaction revenues", "Net Revenues | 8,025 | 6,727 | 5,662", 3),
                row(F10, "Other value added services", "Net Revenues | 8,025 | 6,727 | 5,662", 3))
f10_fcf = row(F10, "Free cash flow", "Less: Purchases of property and equipment | (492)", 3)
v0 = {"published": f10_day, "source": "PY1", "kind": "Form 10", "fy_label": "Form 10 (information statement)",
      "periods": f10_periods,
      "eps_basis": no_hist_eps,
      "pro_forma_quote": quote(F10, "The calculations of pro forma basic earnings per share and average shares outstanding for the period "
                                    "presented are based on the number of shares used to calculate eBay common stock outstanding"),
      # model fields (used only on the dates a Q4 release extends this vintage before the first 10-K): no EPS of its own
      "eps_normalized": {}, "eps_excluded": {},
      "revenue_usd_b": {str(y): round(sel[i] / 1000, 4) for y, i in f10_years.items()},
      "diluted_shares_m": {},
      "op_margin": {str(y): round(opi[i] / sel[i] * 100, 2) for y, i in f10_years.items()},
      "normalization": "the Form 10 prints no historical EPS (combined statements); its 2014 per-share figure is pro forma, unused",
      "revenue_note": "net revenues, the Form 10's selected combined data (PayPal as part of eBay Inc., as published)",
      "shares_note": "no share count: the Form 10's statements are combined (PayPal as part of eBay Inc.), with no shares of its own",
      "business_quote": quote(F10, "PayPal is a leading technology platform company that enables digital and mobile payments on behalf of "
                                   "consumers and merchants worldwide."),
      "competition_quote": quote(F10, "Substantial and increasingly intense competition worldwide in the global payments industry may harm "
                                      "our business."),
      "no_dividend_quote": quote(F10, "PayPal does not expect to pay a regular cash dividend following the distribution."),
      "fcf_b": round(f10_fcf[0] / 1000, 3), "fcf_label": "FY14",
      "groups": [["Transaction revenues", f10_rev_type[0][0], round(pct(f10_rev_type[0][1], f10_rev_type[0][0]), 1)],
                 ["Other value added services", f10_rev_type[1][0], round(pct(f10_rev_type[1][1], f10_rev_type[1][0]), 1)]],
      "groups_basis": "2014 net revenues by type (Form 10)"}

# ── the 10-K vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def tenk(sid, acc, fy, n_sel):
    p = path(acc, "10-K__*.rows.txt")
    day = source(sid, acc, p, f"PayPal Holdings, Inc. Form 10-K for fiscal {fy}")
    anchor = "PayPal derived the selected"
    rev = row(p, "Net revenue", anchor, n_sel)
    years = [fy - k for k in range(n_sel)]
    st = "COMBINED AND CONSOLIDATED STATEMENT OF INCOME" if fy == 2015 else "CONSOLIDATED STATEMENTS OF INCOME"
    srev = row(p, "Net revenues", st, 3)
    ste = row(p, "Transaction expense", st, 3)
    stl = row(p, "Transaction and loan losses", st, 3)
    soi = row(p, "Operating income", st, 3)
    spti = row(p, "Income before income taxes", st, 3)
    stax = row(p, "Income tax expense", st, 3)
    seps = row(p, "Diluted", st, 3)
    ssh = row(p, "Diluted", "Weighted average shares", 3)
    if fy == 2016:   # the FY2016 10-K's selected data prints diluted EPS and shares for five years
        seps5, ssh5 = row(p, "Diluted", anchor, 5), row(p, "Diluted", "Weighted average shares(1)(2)", 5)
        eps_y = dict(zip(years, seps5))
    else:
        eps_y = dict(zip(years[:3], seps))
    assert srev[:3] == rev[:3] and seps[:3] == [eps_y[y] for y in years[:3]]
    fcf = row(p, "Free cash flow", "Less: Purchases of property and equipment", 3)
    rt_t = row(p, "Transaction revenues", None, 3)
    rt_o = row(p, "Other value added services", None, 3)
    acc_ = row(p, ("Active customer accounts", "Active customer accounts(1)"), "summary of our active customer accounts", 3)
    tpv_ = row(p, ("Total TPV", "Total TPV(4)"), "summary of our active customer accounts", 3)
    regular = quote(p, 'trading under the ticker symbol "PYPL" on The NASDAQ Stock Market on July 20, 2015' if fy == 2015 else
                    "trading under the ticker symbol “PYPL” on The NASDAQ Stock Market on July 20, 2015")
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": {str(y): {"issuer": "PayPal Holdings, Inc." if y >= 2015 else "PayPal (combined, as part of eBay Inc.)",
                              "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev[k],
                              "net_income_m": None, "eps_diluted": eps_y.get(y), "eps_pro_forma": None}
                     for k, y in enumerate(years)},
         "eps_reported": {str(y): e for y, e in sorted(eps_y.items())},
         "revenue_usd_b": {str(y): round(rev[k] / 1000, 4) for k, y in enumerate(years)},
         "diluted_shares_m": {str(y): s for y, s in zip(years[:3], ssh) if y >= 2015},
         "op_margin": {str(y): round(soi[k] / srev[k] * 100, 2) for k, y in enumerate(years[:3])},
         "prev_fy_op_margin": round(soi[0] / srev[0] * 100, 2),
         "prev_fy_txn_margin": round((srev[0] - ste[0] - stl[0]) / srev[0] * 100, 2),
         "check_pretax_margin": round(spti[0] / srev[0] * 100, 2), "check_year": fy,
         "tax_rate": round(stax[0] / spti[0], 4),
         "prev_fy_sales_growth": pct(srev[1], srev[0]),
         "fcf_b": round(fcf[0] / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "groups": [["Transaction revenues", rt_t[0], pct(rt_t[1], rt_t[0])], ["Other value added services", rt_o[0], pct(rt_o[1], rt_o[0])]],
         "groups_basis": f"{fy} net revenues by type ({'FY2015' if fy == 2015 else 'FY2016'} 10-K)",
         "accounts_m": {str(y): a for y, a in zip(years[:3], acc_)}, "tpv_m": {str(y): t for y, t in zip(years[:3], tpv_)},
         "listing_quote": regular,
         "business_quote": quote(p, ("is a leading technology platform company" if fy == 2015 else
                                     "is a leading technology platform and digital payments company")
                                    + " that enables digital and mobile payments on behalf of consumers and merchants worldwide."),
         "competition_quote": quote(p, "Substantial and increasingly intense competition worldwide in the global payments industry may harm "
                                       "our business."),
         "no_dividend_quote": quote(p, "We have never paid any cash dividends and we currently do not anticipate paying any cash dividends in "
                                       "the foreseeable future."),
         "cloud_quote": quote(p, "including data center facilities and cloud computing") if fy == 2016 else None,
         "revenue_note": f"net revenues, the {fy} 10-K's selected data (before 2015 PayPal as part of eBay Inc., as published)",
         "shares_note": "diluted weighted shares from 2015 (earlier years carry the shares distributed on 2015-07-17, not a count)"}
    return v, p, (srev, ste, stl, soi, spti, stax, seps, ssh)


v1, K15, st15 = tenk("PY2", "0001633917-16-000113", 2015, 5)
v2, K16, st16 = tenk("PY3", "0001633917-17-000027", 2016, 5)
# the FY2016 10-K's selected data has no Net income per share label row for 2012 in the FY2015 10-K: the FY2015 vintage holds 2013-2015
assert v1["eps_reported"] == {"2013": 0.78, "2014": 0.34, "2015": 1.0}, v1["eps_reported"]
assert v2["eps_reported"] == {"2012": 0.64, "2013": 0.78, "2014": 0.34, "2015": 1.0, "2016": 1.15}, v2["eps_reported"]

# ── the one-off tests (the AAPL FY2002 test and its mirror), each year on the items the filings list ─────────────────────────
def year_table(p, title, labels):
    """The full-year columns of a reconciliation (the release's 'Year Ended December 31,' table under `title`): {label: (current,
    prior)} for each row whose first cell starts with one of `labels`; a label the table does not print is 0 (no such item)."""
    ls = lines(p)
    i0 = next(i for i, x in enumerate(ls) if x.startswith(title))
    i1 = next(i for i in range(i0 + 1, len(ls)) if ls[i] == "PayPal Holdings, Inc.")
    k = next(i for i in range(i0, i1) if "Year Ended December 31," in ls[i])
    off = 2 if ls[k].startswith("Three Months Ended") else 0
    out = {lab: (0.0, 0.0) for lab in labels}
    for x in ls[k + 1:i1]:
        if "Months Ended" in x:
            break
        first = x.split("|")[0].strip()
        for lab in labels:
            if first.startswith(lab):
                v = cells(x)
                out[lab] = (v[off], v[off + 1])
                CHECK.setdefault(p, []).append(x)
    return out


def one_off(p, fy, col, ni_m, eps, src):
    """Listed one-off items of the release's full-year non-GAAP reconciliation (separation, restructuring, acquisition transaction
    expense, other certain significant gains, losses or charges); stock-based compensation, its payroll taxes and acquired-intangible
    amortization recur and are not one-offs. A year is distorted when the listed charges exceed its net income (reported EPS under
    half the EPS without them) or the listed benefits exceed the income without them."""
    op = year_table(p, "Reconciliation of GAAP Operating Margin to Non-GAAP Operating Margin",
                    ("Separation", "Restructuring", "Acquisition related transaction expense"))
    nt = year_table(p, "Reconciliation of GAAP Net Income to Non-GAAP Net Income",
                    ("Other certain significant gains, losses, or charges", "Separation (", "GAAP net income"))
    assert nt["GAAP net income"][col] == ni_m, (fy, nt["GAAP net income"], ni_m)
    sig, sep_oie = nt["Other certain significant gains, losses, or charges"][col], nt["Separation ("][col]
    sep_oi, rst, acq = op["Separation"][col], op["Restructuring"][col], op["Acquisition related transaction expense"][col]
    charges = sum(x for x in (sig, sep_oi, rst, acq, sep_oie) if x > 0)
    benefits = -sum(x for x in (sig, sep_oi, rst, acq, sep_oie) if x < 0)
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    return {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits,
            "items_m": {"other_significant": sig, "separation_operating": sep_oi, "restructuring": rst, "acquisition_transaction": acq,
                        "separation_other_income": sep_oie},
            "eps_gaap": eps, "loss": loss, "distorted": distorted, "kept": not loss and not distorted, "source": src}


# ── the earnings releases (the prints) and their guides ─────────────────────────────────────────────────────────────────────
RELEASES = [("PY10", "0001633917-15-000049", "Q3 2015"), ("PY11", "0001633917-16-000095", "Q4 2015"),
            ("PY12", "0001633917-16-000158", "Q1 2016"), ("PY13", "0001633917-16-000200", "Q2 2016"),
            ("PY14", "0001633917-16-000240", "Q3 2016"), ("PY15", "0001633917-17-000022", "Q4 2016"),
            ("PY16", "0001633917-17-000073", "Q1 2017"), ("PY17", "0001633917-17-000133", "Q2 2017"),
            ("PY18", "0001633917-17-000167", "Q3 2017")]
rng = lambda m: [float(m.group(1)), float(m.group(2) or m.group(1))]


def guide(p, quarter, fy, q):
    """The release's guide for the fiscal year (the next one after a Q4 release) and the next quarter, in numbers."""
    g = {"fy": fy + (1 if q == 4 else 0), "quotes": []}
    if quarter == "Q3 2015":
        x = line_with(p, "Full year 2015 - PayPal expects net revenues to grow")
        g["quotes"].append(x)
        g["fy_rev_fxn"] = rng(re.search(r"grow (\d+)% - (\d+)% on an FX neutral GAAP basis", x))
        g["eps_gaap"] = rng(re.search(r"PayPal expects GAAP earnings per diluted share in the range of \$([\d.]+) - \$([\d.]+)", x))
        return g
    ls = lines(p)
    i0 = next(i for i, x in enumerate(ls) if "Financial Guidance" in x)
    block, part = {"fy": [], "q": []}, None
    for x in ls[i0 + 1:]:
        if x.startswith("Full Year"):
            part = "fy"; continue
        if re.match(r"(First|Second|Third|Fourth) Quarter 20\d\d", x):
            part = "q"; block["q_head"] = x; continue
        if x.startswith("Please see") or x.startswith("Guidance net revenue") or x.startswith("Quarterly Conference Call"):
            break
        if part and x.startswith("• |"):
            block[part].append(quote(p, x))
    out = {}
    for part in ("fy", "q"):
        t = " ".join(block[part])
        d = {}
        m = re.search(r"(\d+)%?(?: - (\d+))?% on an FX-neutral basis", t)
        d["rev_fxn"] = rng(m)
        m = re.search(r"(\d+)%?(?: - (\d+))?% at current spot rates", t)
        d["rev_spot"] = rng(m)
        m = re.search(r"\$([\d.]+) (?:to|-) \$([\d.]+) billion", t)
        d["rev_usd_b"] = rng(m)
        m = re.search(r"PayPal expects GAAP earnings per diluted share in the range of \$([\d.]+) - \$([\d.]+)", t)
        d["eps_gaap"] = rng(m)
        out[part] = d
    g.update(eps_gaap=out["fy"]["eps_gaap"], fy_rev_fxn=out["fy"]["rev_fxn"], fy_rev_spot=out["fy"]["rev_spot"],
             fy_rev_usd_b=out["fy"]["rev_usd_b"], quotes=block["fy"] + block["q"])
    qh = block["q_head"].split(" Revenue")[0].rstrip(":")
    nq = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}[qh.split()[0]]
    assert nq == q % 4 + 1 and int(qh.split()[-1]) == g["fy"], (quarter, qh)
    g["q_guide"] = {"quarter": f"Q{nq} {qh.split()[-1]}", "rev_fxn": out["q"]["rev_fxn"], "rev_spot": out["q"]["rev_spot"],
                    "rev_usd_b": out["q"]["rev_usd_b"], "eps_gaap": out["q"]["eps_gaap"]}
    if quarter == "Q4 2015":   # the stated basis of the growth rates (display only)
        g["basis_quote"] = quote(p, "Guidance net revenue growth rates represent year-over-year comparisons versus non-GAAP pro forma measures.")
    return g


prints = []
for sid, acc, quarter in RELEASES:
    p = path(acc, "EX-99*.rows.txt")
    day = source(sid, acc, p, f"PayPal Holdings, Inc. {quarter} earnings release (8-K, exhibit 99.1)")
    fy, q = int(quarter[-4:]), int(quarter[1])
    st = "Statement of Income"
    rev = row(p, "Net revenues", st, 2)
    te, tl = row(p, "Transaction expense", st, 2), row(p, "Transaction and loan losses", st, 2)
    oi, pti = row(p, "Operating income", st, 2), row(p, "Income before income taxes", st, 2)
    nin = row(p, "Net income", st, 2)
    eps = row(p, "Diluted", st, 2)
    sh = row(p, "Diluted", "Weighted average shares", 2)
    accs = row(p, ("Active customer accounts(1)",), "Supplemental Operating Data", 5)
    tpv = row(p, ("Total Payment Volume(4)",), "Supplemental Operating Data", 5)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "te_m": te[0], "te_prior_m": te[1], "tl_m": tl[0], "tl_prior_m": tl[1],
           "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": nin[0], "eps_q": eps[0],
           "eps_q_prior": eps[1], "dil_sh_m": sh[0], "accounts_m": accs[0], "accounts_prior_m": accs[4], "tpv_m": tpv[0],
           "tpv_prior_m": tpv[4]}
    tm = lambda r, t, l: (r - t - l) / r * 100
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + "; the conference call at 2:00 p.m. Pacific Time, after the close", "raw": raw,
          "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "tpv_pct": pct(tpv[4], tpv[0]),
          "accounts_pct": pct(accs[4], accs[0]),
          "txn_margin": round(tm(rev[0], te[0], tl[0]), 2),
          "txn_margin_bp": round((tm(rev[0], te[0], tl[0]) - tm(rev[1], te[1], tl[1])) * 100, 1),
          "op_margin": round(oi[0] / rev[0] * 100, 2),
          "op_margin_bp": round((oi[0] / rev[0] - oi[1] / rev[1]) * 10000, 1),
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": guide(p, quarter, fy, q)}
    quote(p, "will host a conference call to discuss")
    if q == 4:   # the full year and the prior year the release prints (columns 3 and 4 of the statement)
        rv, tex, tlx, oix, ptix, nix, epsx, shx = [row(p, lab, st, 4) for lab in ("Net revenues", "Transaction expense",
                                                   "Transaction and loan losses", "Operating income", "Income before income taxes",
                                                   "Net income")] + [eps, row(p, "Diluted", "Weighted average shares", 4)]
        epsx = row(p, "Diluted", st, 4)
        fcfx = row(p, "Free cash flow", "Reconciliation of Operating Cash Flow to Free Cash Flow", 4)
        pr["fy_actual"] = {"fy": fy, "eps_gaap": epsx[2], "revenue_m": rv[2], "revenue_prior_m": rv[3], "diluted_shares_m": shx[2],
                           "pretax_m": ptix[2], "net_income_m": nix[2], "op_m": oix[2], "te_m": tex[2], "tl_m": tlx[2],
                           "revenue_usd_b": round(rv[2] / 1000, 4), "pretax_margin": round(ptix[2] / rv[2] * 100, 2),
                           "op_margin": round(oix[2] / rv[2] * 100, 2), "sales_growth": pct(rv[3], rv[2]),
                           "tax_rate": round((ptix[2] - nix[2]) / ptix[2], 4), "fcf_m": fcfx[2],
                           "one_off_test": one_off(p, fy, 0, nix[2], epsx[2], sid),
                           "prior_year": {"fy": fy - 1, "eps_gaap": epsx[3], "revenue_m": rv[3], "net_income_m": nix[3],
                                          "diluted_shares_m": shx[3], "one_off_test": one_off(p, fy - 1, 1, nix[3], epsx[3], sid)}}
    prints.append(pr)

q4_15 = next(p for p in prints if p["quarter"] == "Q4 2015")["fy_actual"]
q4_16 = next(p for p in prints if p["quarter"] == "Q4 2016")["fy_actual"]
assert q4_15["one_off_test"]["kept"] and q4_15["prior_year"]["one_off_test"]["distorted"]          # FY15 kept, FY14 distorted
assert q4_16["one_off_test"]["kept"] and q4_16["prior_year"]["one_off_test"]["kept"]
assert q4_15["prior_year"]["one_off_test"]["items_m"]["other_significant"] == 646
tax_646 = quote(K15, "we provided taxes and recorded a deferred tax liability of approximately $650 million on $1.9 billion of undistributed "
                     "foreign earnings of certain of our foreign subsidiaries for 2013 and prior years.")
pre_sep_eps = quote(K15, "Diluted net income per share for the year ended December 31, 2015, was calculated using the number of common shares "
                         "distributed on July 17, 2015 for periods prior to distribution.")

# the 10-K vintages' EPS: kept, excluded (FY2014: distorted, the years before it leave with it: the MU FY2003 and NEM FY2001 rule)
EXCL14 = (f"distorted: the 'Other certain significant gains, losses, or charges' of $646M (the tax on foreign earnings no longer "
          f"indefinitely reinvested, recorded in 2014) exceed its $419M net income, so reported EPS ($0.34) is under half the EPS without "
          "them; no published figure excludes only them (the non-GAAP $1.10 also removes stock-based compensation and amortization, which "
          "recur); the years before it leave with it")
for v in (v1, v2):
    v["eps_normalized"] = {k: e for k, e in v["eps_reported"].items() if int(k) >= 2015}
    v["eps_excluded"] = {"2014": EXCL14}
    v["eps_before_excluded"] = {k: e for k, e in v["eps_reported"].items() if int(k) < 2014}
    v["one_off_test_quote"] = tax_646 if v is v1 else None
    v["pre_separation_quote"] = pre_sep_eps
    v["normalization"] = ("GAAP diluted EPS from the 10-K (pre-separation years on the shares distributed on 2015-07-17, as published); "
                          "FY2014 excluded (the $646M tax charge exceeds its $419M net income), with the years before it")
v2["one_off_test_quote"] = quote(K16, "Other certain significant gains, losses, or charges | — | — | 646")

# ── rule T: the annual values of the filings public on the first buildable date (the Form 10 and the Q4 2015 release) ──────
q4p = next(p for p in prints if p["quarter"] == "Q4 2015")
rev_y = {y: sel[i] for y, i in f10_years.items()}
rev_y[2015] = q4_15["revenue_m"]
assert q4_15["revenue_prior_m"] == rev_y[2014]
op_y = {y: opi[i] / sel[i] * 100 for y, i in f10_years.items()}
op_y[2015] = q4_15["op_m"] / q4_15["revenue_m"] * 100
tm_y = {2014 - k: (f10_rev := [8025, 6727, 5662][k], (f10_rev - f10_te[k] - f10_tl[k]) / f10_rev * 100)[1] for k in range(3)}
assert [rev_y[y] for y in (2014, 2013, 2012)] == [8025, 6727, 5662]
tm_y[2015] = (q4_15["revenue_m"] - q4_15["te_m"] - q4_15["tl_m"]) / q4_15["revenue_m"] * 100
acc_y = dict(zip((2014, 2013, 2012), acc_f10))
acc_y[2015] = q4p["raw"]["accounts_m"]
assert q4p["raw"]["accounts_prior_m"] == acc_y[2014]
tpv_y = dict(zip((2014, 2013, 2012), tpv_f10))
chg = lambda d, f: {str(y): f(d[y - 1], d[y]) for y in sorted(d) if y - 1 in d}
gr = lambda a, b: round((b / a - 1) * 100, 2)
bp = lambda a, b: round((b - a) * 100, 1)
RT = {"tpv": (chg(tpv_y, gr), 1, False, "Total TPV, as reported (Form 10: 2012-2014)"),
      "accounts": (chg(acc_y, gr), 1, False, "active customer accounts at year end (Form 10: 2012-2014; the Q4 2015 release: 2015)"),
      "revenue": (chg(rev_y, gr), 1, False, "net revenues (Form 10 selected data: 2010-2014; the Q4 2015 release: 2015)"),
      "txn_margin": (chg(tm_y, bp), 10, False, "transaction margin: net revenues less transaction expense and transaction and loan losses, "
                                                "on net revenues (Form 10 MD&A: 2012-2014; the Q4 2015 release: 2015)"),
      "op_margin": (chg(op_y, bp), 10, False, "GAAP operating margin (Form 10 selected data: 2010-2014; the Q4 2015 release: 2015)")}
rule_t = {}
for k, (vals, unit, lower, basis) in RT.items():
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = v[0], v[-1]
    r = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[k] = {"values": vals, "unit": unit, "lower_is_better": lower, "basis": basis,
                 "thresholds": dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))}

# ── non-earnings 8-Ks that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────
adds_nothing = []
for acc, why in [("0001193125-15-243104", "Item 7.01: quarterly reconciliations of GAAP to non-GAAP pro forma statements of income for "
                  "Q1 2014 to Q1 2015 (pro forma, unused; before the listing)"),
                 ("0001193125-15-257108", "the distribution's completion: the information statement of 2015-06-29 re-filed as exhibit "
                  "99.1 (the Form 10's figures, no new one), the separation agreements and the listing press release"),
                 ("0001633917-16-000153", "Item 2.02: the reclassification of operating expenses from Q1 2016 among customer support and "
                  "operations, sales and marketing, product development and general and administrative; transaction expense, transaction "
                  "and loan losses, operating income and net revenues unchanged, so no signal moves"),
                 ("0001633917-16-000088", "a director's appointment and the annual meeting date (Items 5.02 and 7.01)")]:
    day, filed = published(acc)
    adds_nothing.append({"accession": acc, "published": day, "filed": filed, "why": why})
p_re = path("0001633917-16-000153", "8-K__*.rows.txt")
quote(p_re, "Beginning with the first quarter of 2016, PayPal Holdings, Inc. (the “Company”) will reclassify certain operating expenses")

facts = {
    "_doc": ("PayPal Holdings, Inc. (NASDAQ: PYPL, CIK 1633917): the dated fact sheet for 2008-2017, generated by "
             "retro/generators/pypl/gen_pypl.py from the filings (retro/README.md, \"PYPL\"). Every value cites a source with its "
             "'published' date (EDGAR acceptance, after 16:00 ET the next trading day). Nothing before the Form 10 exists: PayPal was "
             "eBay Inc.'s payments business, and eBay's history is never substituted."),
    "ticker": "PYPL", "company": "PayPal Holdings, Inc.",
    "price_basis": "Yahoo's PYPL close as traded (no split or distribution recorded to the last date); the when-issued days from "
                   "2015-07-06 to 2015-07-17 are not read",
    "series_start": "2015-07-06",
    "listing": {"first_trading_day": "2015-07-20", "exchange": "NASDAQ", "symbol": "PYPL", "source": "PY2",
                "published": SOURCES["PY2"]["published"], "quote": v1["listing_quote"],
                "when_issued_from": "2015-07-06"},
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: (kv[1]["published"], kv[0]))),
    "history_vintages": [v0, v1, v2],
    "prints": prints,
    "dividends": [], "events": [], "splits": [], "distributions": [], "company_names": [],
    "no_dividend": [{"published": v["published"], "source": v["source"], "quote": v["no_dividend_quote"]} for v in (v0, v1, v2)],
    "adds_nothing": adds_nothing,
    "rule_t": rule_t,
}
out = A.out or os.path.join(REPO, "retro", "facts", "PYPL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pypl.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(prints)} prints, {len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"])
