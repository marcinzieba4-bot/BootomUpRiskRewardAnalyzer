#!/usr/bin/env python3
"""Extend retro/facts/PYPL.json with 2018-2021 (filings accepted 2017-12-30 to 2021-12-31), asserting every earlier fact unchanged.

The discipline of gen_pypl.py (retro/README.md, "PYPL" and "PYPL 2018-2021"): each figure from its own row by label under an anchored
heading, each quoted sentence asserted present in its own filing, every derived figure (growth rate, margin, one-off test, a guide stated
as growth converted to a level) computed here, never typed, and a verbatim checklist written. This batch appends the FY2017-FY2020 10-K
vintages (each with Item 6's five years), the sixteen prints Q4 2017 to Q3 2021 with their guides (each Q4 release's full year and the
prior year it prints, with the one-off test), the 10-Ks' own words for the durability and theme calls (CRYPTO is live from 2020-10-21),
and the non-earnings 8-Ks read for guided numbers. Rule T is not re-derived: it stays on the filings public on the first built date
(2016-01-29; "PYPL").

From the Q1 2020 release the earnings releases are slide images with a white text layer (exhibit 99.1), read by label and number
(`srow`, each match on the checklist word for word); the Q1 2020 release's text layer is out of reading order, so that print's figures
come from the Q1 2020 10-Q, accepted the same evening and dated the same trading day (2020-05-07), and only its guide sentences, each
quoted whole, from the release. Run:

    python3 retro/tools/edgar.py index 1633917 <dir>
    python3 retro/tools/edgar.py fetch 1633917 <dir> --from 2017-12-01 --to 2022-02-04 --forms 10-K 8-K
    python3 retro/tools/edgar.py fetch 1633917 <dir> --from 2020-05-06 --to 2020-05-07 --forms 10-Q
    python3 -I retro/generators/pypl/gen_pypl_1821.py --filings <dir> [--facts-in <the 2008-2017 sheet>] [--out retro/facts/PYPL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pypl_1821.json

--facts-in is the 2008-2017 sheet (default retro/facts/PYPL.json; facts published after 2017-12-29 are dropped first, so a re-run on the
extended sheet regenerates it byte for byte). It only appends.
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import html
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2017 fact sheet to extend (default retro/facts/PYPL.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PYPL.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pypl_1821.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
PREV_CUT, CUT = "2017-12-29", "2021-12-31"
CIK = 1633917
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
IN = A.facts_in or os.path.join(REPO, "retro", "facts", "PYPL.json")
f = copy.deepcopy(json.load(open(IN, encoding="utf-8")))
# a re-run on the extended sheet: keep only the facts published by 2017-12-29 (this batch's own facts are all later)
later = {k for k, s in f["sources"].items() if s["published"] > PREV_CUT}
f["sources"] = {k: v for k, v in f["sources"].items() if k not in later}
f["history_vintages"] = [v for v in f["history_vintages"] if v["source"] not in later]
f["prints"] = [p for p in f["prints"] if p["source"] not in later]
f["no_dividend"] = [x for x in f["no_dividend"] if x["source"] not in later]
f["adds_nothing"] = [x for x in f["adds_nothing"] if x["published"] <= PREV_CUT]
f["themes"] = [x for x in f.get("themes", []) if x["published"] <= PREV_CUT]
if not f["themes"]:
    f.pop("themes")
f["_doc"] = f["_doc"].split(" | 2018-2021:")[0]
BASE_HASH = "13cdf311bbeea890"   # the 2008-2017 sheet as gen_pypl.py writes it (sha256, first 16 hex digits), asserted below
base_hash = hashlib.sha256((json.dumps(f, indent=1, ensure_ascii=False) + "\n").encode("utf-8")).hexdigest()[:16]
assert base_hash == BASE_HASH, (base_hash, "the 2008-2017 facts changed: regenerate them with gen_pypl.py first")
OLD_IDS = set(f["sources"])
assert all(s["published"] <= PREV_CUT for s in f["sources"].values())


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
    if not after:
        return 0
    if after.isupper():
        return next(i for i, x in enumerate(ls) if x == after)
    return next(i for i, x in enumerate(ls) if after.lower() in x.lower())


def row(p, labels, after=None, n=None, skip_short=False):
    """The first row whose first cell is one of `labels`, from the first line containing `after`, as numbers (on the checklist);
    skip_short passes over a label line with fewer than `n` numbers (a caption)."""
    labels = (labels,) if isinstance(labels, str) else labels
    ls = lines(p)
    for x in ls[anchor(ls, after):]:
        if x.split("|")[0].strip() in labels:
            v = cells(x)
            if skip_short and len(v) < n:
                continue
            assert n is None or len(v) >= n, (p, labels, v)
            CHECK.setdefault(p, []).append(x)
            return v
    raise AssertionError((p, labels, after))


# the slide releases (Q2 2020 on): one line per slide in the converted rows, the text layer in reading order
NUM = r"(?:\$\s*)?(?:\(\s*[\d,]+(?:\.\d+)?\s*\)|[\d,]+(?:\.\d+)?|—)"


def stext(p):
    return norm(" ".join(lines(p)))


def srow(p, label, n, after=None, nth=1):
    """The `n` numbers that follow `label` in the slide text (after the `nth` occurrence of `after`); the matched text goes on the
    checklist word for word."""
    t = stext(p)
    i = 0
    if after:
        for _ in range(nth):
            i = t.index(after, i) + len(after)
    m = re.compile(re.escape(label) + r"((?:\s+" + NUM + r"){" + str(n) + r"})(?![\d,.])").search(t, i)
    assert m, (p, label, after)
    CHECK.setdefault(p, []).append(m.group(0))
    toks = re.findall(NUM, m.group(1))
    return [num(x.replace("$", "")) for x in toks]


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert PREV_CUT < r[0] <= "2022-02-04", acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SOURCES = {}


def source(sid, acc, doc, title):
    day, filed = published(acc)
    assert sid not in OLD_IDS
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return day


# ── the 10-K vintages FY2017-FY2020 (each with Item 6's five years) ──────────────────────────────────────────────────────────────
TENKS = [("PY4", "0001633917-18-000029", 2017), ("PY5", "0001633917-19-000043", 2018), ("PY6", "0001633917-20-000028", 2019),
         ("PY7", "0001633917-21-000018", 2020)]
BUSINESS = {2017: "is a leading technology platform and digital payments company that enables digital and mobile payments on behalf of "
                  "consumers and merchants worldwide.",
            2020: "is a leading technology platform and digital payments company that enables digital and mobile payments on behalf of "
                  "merchants and consumers worldwide."}
COMPETITION = {2017: "Substantial and increasingly intense competition worldwide in the global payments industry may harm our business.",
               2018: "We face substantial and increasingly intense competition worldwide in the global payments industry."}
CRYPTO = {2017: "providers of virtual currencies and distributed ledger technologies.",
          2020: "and virtual currencies, such as cryptocurrencies and stablecoins."}
CRYPTO_OWN = {2020: "PayPal’s service enabling customers to buy, hold, and sell cryptocurrency directly from their PayPal account, which is "
                    "currently available only in the U.S."}
CLOUD = {2017: "including data center facilities and cloud computing.", 2020: "(including data center and cloud computing providers)"}
pick = lambda d, fy: d[max(k for k in d if k <= fy)]


def tenk(sid, acc, fy):
    p = path(acc, "10-K__*.rows.txt")
    day = source(sid, acc, p, f"PayPal Holdings, Inc. Form 10-K for fiscal {fy}")
    sel = "ITEM 6. SELECTED FINANCIAL DATA"
    rev = row(p, "Net revenues", sel, 5)
    opi = row(p, "Operating income", sel, 5)
    eps5 = row(p, "Diluted", sel, 5)
    sh5 = row(p, "Diluted", "Weighted average shares", 5) if fy == 2017 else row(p, "Diluted", sel, 5)
    if fy != 2017:   # the second 'Diluted' row of Item 6 is the share count
        ls = lines(p)
        i6 = anchor(ls, sel)
        dil = [x for x in ls[i6:i6 + 40] if x.startswith("Diluted |")]
        sh5 = cells(dil[1])
        CHECK.setdefault(p, []).append(dil[1])
    years = [fy - k for k in range(5)]
    st = "CONSOLIDATED STATEMENTS OF INCOME"
    srev = row(p, "Net revenues", st, 3)
    ste = row(p, "Transaction expense", st, 3)
    stl = row(p, ("Transaction and loan losses", "Transaction and credit losses"), st, 3)
    soi = row(p, "Operating income", st, 3)
    spti = row(p, "Income before income taxes", st, 3)
    stax = row(p, "Income tax expense", st, 3)
    seps = row(p, "Diluted", st, 3)
    assert srev == rev[:3] and soi == opi[:3] and seps == eps5[:3], (fy, srev, rev, seps, eps5)
    cf = "CONSOLIDATED STATEMENTS OF CASH FLOWS"
    ocf = row(p, "Net cash provided by operating activities", cf, 3)
    capex = row(p, "Purchases of property and equipment", cf, 3)
    fcf = ocf[0] + capex[0]
    rt_t = row(p, "Transaction revenues", None, 3, skip_short=True)
    rt_o = row(p, ("Other value added services", "Revenues from other value added services"), None, 3, skip_short=True)
    assert abs(rt_t[0] + rt_o[0] - srev[0]) < 1, (fy, rt_t, rt_o, srev)
    eps_y = dict(zip(years, eps5))
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": {str(y): {"issuer": "PayPal Holdings, Inc." if y >= 2015 else "PayPal (combined, as part of eBay Inc.)",
                              "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev[k],
                              "net_income_m": None, "eps_diluted": eps_y[y], "eps_pro_forma": None}
                     for k, y in enumerate(years)},
         "eps_reported": {str(y): e for y, e in sorted(eps_y.items())},
         "revenue_usd_b": {str(y): round(rev[k] / 1000, 4) for k, y in enumerate(years)},
         "diluted_shares_m": {str(y): s for y, s in zip(years, sh5) if y >= 2015},
         "op_margin": {str(y): round(soi[k] / srev[k] * 100, 2) for k, y in enumerate(years[:3])},
         "prev_fy_op_margin": round(soi[0] / srev[0] * 100, 2),
         "prev_fy_txn_margin": round((srev[0] - ste[0] - stl[0]) / srev[0] * 100, 2),
         "check_pretax_margin": round(spti[0] / srev[0] * 100, 2), "check_year": fy,
         "tax_rate": round(stax[0] / spti[0], 4),
         "prev_fy_sales_growth": pct(srev[1], srev[0]),
         "fcf_b": round(fcf / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "fcf_note": "net cash provided by operating activities less purchases of property and equipment (statement of cash flows)",
         "groups": [["Transaction revenues", rt_t[0], pct(rt_t[1], rt_t[0])],
                    ["Other value added services", rt_o[0], pct(rt_o[1], rt_o[0])]],
         "groups_basis": f"{fy} net revenues by type (FY{fy} 10-K)",
         "accounts_m": {}, "tpv_m": {},
         "business_quote": quote(p, pick(BUSINESS, fy)),
         "competition_quote": quote(p, pick(COMPETITION, fy)),
         "no_dividend_quote": quote(p, "We have never paid any cash dividends and we currently do not anticipate paying any cash dividends "
                                       "in the foreseeable future."),
         "cloud_quote": quote(p, pick(CLOUD, fy)),
         "crypto_quote": quote(p, pick(CRYPTO, fy)),
         "crypto_own_quote": quote(p, CRYPTO_OWN[fy]) if fy in CRYPTO_OWN else None,
         "ev_absent": "electric vehicle" not in " ".join(lines(p)).lower(),
         "revenue_note": f"net revenues, the FY{fy} 10-K's selected data (before 2015 PayPal as part of eBay Inc., as published)",
         "shares_note": "diluted weighted shares from 2015 (earlier years carry the shares distributed on 2015-07-17, not a count)"}
    assert v["ev_absent"], (fy, "a 10-K names electric vehicles: read it for EV first")
    assert fy == 2020 or "crypto" not in v["crypto_quote"]
    return v, p


vints = [tenk(*t) for t in TENKS]
v17, v18, v19, v20 = [v for v, _ in vints]
K17, K18, K19, K20 = [p for _, p in vints]
assert v17["eps_reported"] == {"2013": 0.78, "2014": 0.34, "2015": 1.0, "2016": 1.15, "2017": 1.47}, v17["eps_reported"]
assert v20["eps_reported"] == {"2016": 1.15, "2017": 1.47, "2018": 1.71, "2019": 2.07, "2020": 3.54}, v20["eps_reported"]
# the FY2018 10-K's Item 1 names its cryptocurrency words in the technology risk factor too (display, the CRYPTO reading uses Item 1)
crypto_rf18 = quote(K18, "developments in payment card tokenization, cryptocurrencies, mobile, social commerce")

# ── the 8-K of 2019-09-16 re-files the FY2018 10-K's Items 7 and 8 for the operating expense reclassification: every figure a
# model reads is unchanged (net revenues, transaction expense, transaction and loan losses, operating income, pre-tax income, EPS),
# so it is no vintage of its own (the NEM 2022 reading); asserted here
R8K = path("0001633917-19-000200", "EX-99.1__*.rows.txt")
_st = "CONSOLIDATED STATEMENTS OF INCOME"
for lab, want in (("Net revenues", [15451, 13094, 10842]), ("Transaction expense", [5581, 4419, 3346]),
                  ("Transaction and loan losses", [1274, 1011, 1088]), ("Operating income", [2194, 2127, 1586]),
                  ("Income before income taxes", [2376, 2200, 1631]), ("Diluted", [1.71, 1.47, 1.15])):
    assert row(R8K, lab, _st, 3)[:3] == want, lab


# ── the one-off tests (the AAPL FY2002 test and its mirror), each year on the items the Q4 release lists ─────────────────────────
# listed one-offs: restructuring, acquisition related transaction expense and the 'Other' rows (held for sale accounting, legal
# awards, impairments, the Tax Act and the intra-group transfers of intellectual property); stock-based compensation and its payroll
# taxes and the amortization of acquired intangibles recur, and so do the gains and losses on strategic investments, marked every
# quarter (PayPal's own non-GAAP measures included them until 2020; the V and FANG reading of recurring marks)
def one_off(fy, ni_m, eps, items, src, strategic_m=0.0):
    charges = sum(x for x in items.values() if x > 0)
    benefits = -sum(x for x in items.values() if x < 0)
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    return {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items,
            "strategic_investments_m": strategic_m, "eps_gaap": eps, "loss": loss, "distorted": distorted,
            "kept": not loss and not distorted, "source": src}


def year_cols(p, start, labels, stop):
    """Rows-format reconciliation from its first row (`start`) to `stop`: {label: (year, prior year)} from the 'Year Ended'
    columns (2 and 3); a label the table does not print is 0 (no such item)."""
    ls = lines(p)
    i0 = next(i for i, x in enumerate(ls) if x.startswith(start)) - 1
    out = {lab: (0.0, 0.0) for lab in labels}
    for x in ls[i0 + 1:]:
        if x.startswith(stop):
            break
        first = re.sub(r"\(\d\)", "", x.split("|")[0]).strip()
        if first in labels:
            v = cells(x)
            assert len(v) == 4, (p, x)
            out[first] = (v[2], v[3])
            CHECK.setdefault(p, []).append(x)
    return out


# ── the earnings releases (the prints) and their guides ───────────────────────────────────────────────────────────────────────
RELEASES = [("PY19", "0001633917-18-000018", "Q4 2017"), ("PY20", "0001633917-18-000094", "Q1 2018"),
            ("PY21", "0001633917-18-000169", "Q2 2018"), ("PY22", "0001633917-18-000200", "Q3 2018"),
            ("PY23", "0001633917-19-000032", "Q4 2018"), ("PY24", "0001633917-19-000115", "Q1 2019"),
            ("PY25", "0001633917-19-000178", "Q2 2019"), ("PY26", "0001633917-19-000208", "Q3 2019"),
            ("PY27", "0001633917-20-000025", "Q4 2019"), ("PY28", "0001633917-20-000091", "Q1 2020"),
            ("PY29", "0001633917-20-000133", "Q2 2020"), ("PY30", "0001633917-20-000167", "Q3 2020"),
            ("PY31", "0001633917-21-000016", "Q4 2020"), ("PY32", "0001633917-21-000098", "Q1 2021"),
            ("PY33", "0001633917-21-000146", "Q2 2021"), ("PY34", "0001633917-21-000167", "Q3 2021")]
Q1_20_10Q = ("PY28Q", "0001633917-20-000093")
rng = lambda a, b=None: [float(a), float(b if b is not None else a)]
QN = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}


def guide_rows(p, quarter, fy, q):
    """Q4 2017 to Q4 2019: the fiscal-year and next-quarter bullets, each a range in numbers."""
    g = {"fy": fy + (1 if q == 4 else 0), "quotes": []}
    ls = lines(p)
    i0 = anchor(ls, "Financial Guidance")
    block, part = {"fy": [], "q": []}, None
    for x in ls[i0 + 1:]:
        if re.match(r"Full year 20\d\d revenue and earnings guidance", x):
            part = "fy"; continue
        m = re.match(r"(First|Second|Third|Fourth) quarter (20\d\d) revenue and earnings guidance", x)
        if m:
            part = "q"; block["q_head"] = (QN[m.group(1)], int(m.group(2))); continue
        if x.startswith("Please see") or x.startswith("Quarterly conference call"):
            break
        if part and x.startswith("• |") and ("PayPal expects" in x):
            block[part].append(quote(p, x))
    out = {}
    for part in ("fy", "q"):
        t = " ".join(block[part])
        m = re.search(r"grow (?:approximately )?(\d+)%?(?: - (\d+))?% at current spot rates and (?:approximately )?(\d+)%?(?: - (\d+))?% "
                      r"on an FX-neutral basis, to a range of \$([\d.]+) - \$([\d.]+) billion", t)
        assert m, (quarter, part, t[:200])
        e = re.search(r"PayPal expects GAAP earnings per diluted share in the range of \$([\d.]+) - \$([\d.]+)", t)
        out[part] = {"rev_spot": rng(m.group(1), m.group(2)), "rev_fxn": rng(m.group(3), m.group(4)),
                     "rev_usd_b": rng(m.group(5), m.group(6)), "eps_gaap": rng(e.group(1), e.group(2))}
    nq, ny = block["q_head"]
    assert nq == q % 4 + 1 and ny == g["fy"], (quarter, block["q_head"])
    g.update(eps_gaap=out["fy"]["eps_gaap"], fy_rev_fxn=out["fy"]["rev_fxn"], fy_rev_spot=out["fy"]["rev_spot"],
             fy_rev_usd_b=out["fy"]["rev_usd_b"], quotes=block["fy"] + block["q"])
    g["q_guide"] = {"quarter": f"Q{nq} {ny}", **out["q"]}
    return g


# the slide releases' guides: every sentence quoted whole from the release's text layer; '~' and 'approximately' are points
SLIDE_GUIDES = {
    "Q1 2020": {"fy": 2020, "withdrawn": "PayPal is withdrawing its full year 2020 revenue and earnings guidance.",
                "q": "Q2 2020", "q_rev": ("expect ~15% FX-neutral revenue growth for Q2’20", None, [15, 15]),
                "q_spot_quote": "PayPal expects revenue to grow ~13% at current spot and ~15% FXN.", "q_spot": [13, 13],
                "q_eps": ("Expect GAAP EPS to decline by 28%–34%", [-34, -28], "Q2 2019", 0.69)},
    "Q2 2020": {"fy": 2020, "q": "Q3 2020",
                "q_rev": ("PayPal expects revenue to grow ~23% at current spot rates and ~25% on an FXN basis.", [23, 23], [25, 25]),
                "q_eps": ("PayPal expects GAAP earnings per diluted share to grow ~45% and non-GAAP earnings per diluted share to grow ~25%.",
                          [45, 45], "Q3 2019", 0.39),
                "fy_rev": ("PayPal expects revenue to grow ~20% at current spot rates and ~22% on an FXN basis.", [20, 20], [22, 22], None),
                "fy_eps": ("PayPal expects GAAP earnings per diluted share to grow ~25%, and non-GAAP earnings per diluted share to grow ~25%.",
                           "growth", [25, 25])},
    "Q3 2020": {"fy": 2020, "q": "Q4 2020",
                "q_rev": ("PayPal expects revenue to grow in the range of 20%–25% at current spot rates and 20%–25% on an FXN basis.",
                          [20, 25], [20, 25]),
                "q_eps": ("PayPal expects GAAP earnings per diluted share to grow in the range of 45%–47% and non-GAAP earnings per diluted "
                          "share to grow in the range of 17%–18%.", [45, 47], "Q4 2019", 0.43),
                "fy_rev": ("PayPal expects revenue to grow in the range of 20%–21% at current spot rates and 21%–22% on an FXN basis.",
                           [20, 21], [21, 22], None),
                "fy_eps": ("PayPal expects GAAP earnings per diluted share to grow in the range of 37%–38%, and non-GAAP earnings per diluted "
                           "share to grow in the range of 27%–28%.", "growth", [37, 38])},
    "Q4 2020": {"fy": 2021, "q": "Q1 2021",
                "q_rev": ("PayPal expects revenue to grow ~28% at current spot rates and ~26% on an FXN basis.", [28, 28], [26, 26]),
                "q_eps": ("PayPal expects GAAP earnings per diluted share of ~$0.70, compared to $0.07 in the prior year period", [0.70, 0.70]),
                "fy_rev": ("PayPal expects revenue to grow ~19% at current spot rates and ~17% on an FXN basis, to approximately ~$25.5 "
                           "billion.", [19, 19], [17, 17], [25.5, 25.5]),
                "fy_eps": ("PayPal expects GAAP earnings per diluted share to be ~$3.20, compared to $3.54 in FY’20", "level", [3.20, 3.20])},
    "Q1 2021": {"fy": 2021, "q": "Q2 2021",
                "q_rev": ("PayPal expects revenue to grow ~19% at current spot rates and ~17% on an FXN basis, to ~$6.25 billion",
                          [19, 19], [17, 17], [6.25, 6.25]),
                "q_eps": ("PayPal expects GAAP earnings per diluted share to be ~$0.76, compared to $1.29 in the prior year period",
                          [0.76, 0.76]),
                "fy_rev": ("PayPal expects revenue to grow ~20% at current spot rates and ~18.5% on an FXN basis, to ~$25.75 billion",
                           [20, 20], [18.5, 18.5], [25.75, 25.75]),
                "fy_eps": ("PayPal expects GAAP EPS to be ~$3.33, and non-GAAP EPS to grow ~21%, to ~$4.70", "level", [3.33, 3.33])},
    "Q2 2021": {"fy": 2021, "q": "Q3 2021",
                "q_rev": ("PayPal expects net revenue to be in the range of ~$6.15 billion to ~$6.25 billion, representing growth of "
                          "~13%-14% at current spot rates", [13, 14], None, [6.15, 6.25]),
                "q_eps": ("PayPal expects GAAP earnings per diluted share to be ~$0.68, compared to $0.86 in the prior year period",
                          [0.68, 0.68]),
                "fy_rev": ("PayPal expects net revenue to grow ~20% at current spot rates and ~18.5% on an FXN basis, to ~$25.75 billion",
                           [20, 20], [18.5, 18.5], [25.75, 25.75]),
                "fy_eps": ("PayPal expects GAAP EPS to be ~$3.49, and non-GAAP EPS to grow ~21% to ~$4.70", "level", [3.49, 3.49])},
    "Q3 2021": {"fy": 2021, "q": "Q4 2021",
                "q_rev": ("PayPal expects net revenue to be in the range of ~$6.85 billion to ~$6.95 billion, representing growth of "
                          "~12%-14% at current spot rates", [12, 14], None, [6.85, 6.95]),
                "q_eps": ("PayPal expects GAAP diluted earnings per share to be ~$0.79, compared to $1.32 in the prior year period",
                          [0.79, 0.79]),
                "fy_rev": ("PayPal expects net revenue to be in the range of ~$25.3 billion to ~$25.4 billion, representing growth of ~18% "
                           "at current spot rates and ~17% on an FXN basis", [18, 18], [17, 17], [25.3, 25.4]),
                "fy_eps": ("PayPal expects GAAP EPS to be ~$3.62, and non-GAAP EPS to grow ~19% to ~$4.60", "level", [3.62, 3.62])},
}
# the fiscal-year GAAP EPS a growth guide is stated on: the last full year's GAAP diluted EPS (FY2019 $2.07, the Q4 2019 release and the
# FY2019 10-K), converted here (the UPS 'eps_growth' rule); the quarter growth guides convert on the year-ago quarter the release names
FY_BASE = {2020: (2019, 2.07)}


def _floats(x):
    if isinstance(x, (list, tuple)):
        return [_floats(y) for y in x] if x and not isinstance(x[0], str) else [_floats(y) for y in x]
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else x


def guide_slides(p, quarter, fy, q):
    s = {k: (tuple(_floats(list(v))) if isinstance(v, tuple) else _floats(v)) for k, v in SLIDE_GUIDES[quarter].items()}
    s["fy"] = int(s["fy"])
    g = {"fy": s["fy"], "quotes": []}
    if "withdrawn" in s:
        g["withdrawn"] = quote(p, s["withdrawn"])
        g["quotes"].append(g["withdrawn"])
    qr = s["q_rev"]
    g["quotes"].append(quote(p, qr[0]))
    qg = {"quarter": s["q"], "rev_spot": qr[1], "rev_fxn": qr[2], "rev_usd_b": qr[3] if len(qr) > 3 else None}
    if "q_spot_quote" in s:
        g["quotes"].append(quote(p, s["q_spot_quote"]))
        qg["rev_spot"] = s["q_spot"]
    qe = s["q_eps"]
    g["quotes"].append(quote(p, qe[0]))
    if len(qe) == 4:   # a growth rate on the year-ago quarter's GAAP EPS the release names
        qg["eps_gaap_growth"] = qe[1]
        qg["eps_gaap_base"] = [qe[2], qe[3]]
        qg["eps_gaap"] = [round(qe[3] * (1 + qe[1][0] / 100), 4), round(qe[3] * (1 + qe[1][1] / 100), 4)]
    else:
        qg["eps_gaap"] = qe[1]
    g["q_guide"] = qg
    if "fy_rev" in s:
        fr = s["fy_rev"]
        g["quotes"].append(quote(p, fr[0]))
        g["fy_rev_spot"], g["fy_rev_fxn"], g["fy_rev_usd_b"] = fr[1], fr[2], fr[3]
        fe = s["fy_eps"]
        g["quotes"].append(quote(p, fe[0]))
        if fe[1] == "growth":
            by, be = FY_BASE[s["fy"]]
            g["eps_gaap_growth"] = fe[2]
            g["eps_gaap_base"] = [f"FY{by}", be]
            g["eps_gaap"] = [round(be * (1 + fe[2][0] / 100), 4), round(be * (1 + fe[2][1] / 100), 4)]
        else:
            g["eps_gaap"] = fe[2]
    else:
        g["eps_gaap"] = None
    return g


prints = []
for sid, acc, quarter in RELEASES:
    p = path(acc, "EX-99*.rows.txt")
    day = source(sid, acc, p, f"PayPal Holdings, Inc. {quarter} earnings release (8-K, exhibit 99.1)")
    fy, q = int(quarter[-4:]), int(quarter[1])
    slides = fy >= 2020
    if not slides:
        st = "Condensed Consolidated Statement"
        rev = row(p, "Net revenues", st, 2)
        te = row(p, "Transaction expense", st, 2)
        tl = row(p, ("Transaction and loan losses", "Transaction and credit losses"), st, 2)
        oi, pti = row(p, "Operating income", st, 2), row(p, "Income before income taxes", st, 2)
        nin = row(p, "Net income", st, 2)
        eps = row(p, "Diluted", st, 2)
        sh = row(p, "Diluted", "Weighted average shares", 2)
        accs = row(p, ("Active customer accounts(1)", "Active accounts(1),(2)", "Active accounts(1)"), "Supplemental Operating Data", 5)
        tpv = row(p, ("Total Payment Volume(4)", "Total Payment Volume(1),(5)"), "Supplemental Operating Data", 5)
        accs, tpv = [accs[0], accs[4]], [tpv[0], tpv[4]]
        quote(p, "will host a conference call to discuss")
        g = guide_rows(p, quarter, fy, q)
        fig_src = None
    elif quarter == "Q1 2020":   # the release's text layer is out of reading order: the figures from the same-day 10-Q
        qp = path(Q1_20_10Q[1], "10-Q__*.rows.txt")
        source(Q1_20_10Q[0], Q1_20_10Q[1], qp, "PayPal Holdings, Inc. Form 10-Q for the quarter ended March 31, 2020 (the Q1 2020 print's figures)")
        assert published(Q1_20_10Q[1])[0] == day
        st = "CONDENSED CONSOLIDATED STATEMENTS OF INCOME"
        rev = row(qp, "Net revenues", st, 2)
        te = row(qp, "Transaction expense", st, 2)
        tl = row(qp, "Transaction and credit losses", st, 2)
        oi, pti = row(qp, "Operating income", st, 2), row(qp, "Income before income taxes", st, 2)
        nin = row(qp, "Net income", st, 2)
        eps = row(qp, "Diluted", st, 2)
        sh = row(qp, "Diluted", "Weighted average shares", 2)
        accs = row(qp, "Active accounts(1)", "Active accounts, number of payment transactions, payment transactions per active", 2)
        tpv = row(qp, "TPV", "Active accounts, number of payment transactions, payment transactions per active", 2)
        quote(p, "GAAP EPS of $0.07 and non-GAAP EPS of $0.66")
        quote(p, "PayPal Holdings, Inc. will host a conference")
        g = guide_slides(p, quarter, fy, q)
        fig_src = Q1_20_10Q[0]
    else:
        st = "Statements of Income Three Months Ended"
        rev = srow(p, "Net revenues", 2, st)
        te = srow(p, "Transaction expense", 2, st)
        tl = srow(p, "Transaction and credit losses", 2, st)
        oi, pti = srow(p, "Operating income", 2, st), srow(p, "Income before income taxes", 2, st)
        nin = srow(p, "Net income", 2, st)
        eps = srow(p, "Diluted", 2, st + "")
        sh = srow(p, "Diluted", 2, "Weighted average shares:")
        sod = "Supplemental Operating Data Three Months Ended"
        accs = srow(p, "Active accounts(1)", 5, sod)
        tpv = srow(p, "TPV(4)" if quarter in ("Q2 2021", "Q3 2021") else "Total Payment Volume(4)", 5, sod)
        accs, tpv = [accs[0], accs[4]], [tpv[0], tpv[4]]
        quote(p, "will host a conference call to discuss")
        g = guide_slides(p, quarter, fy, q)
        fig_src = None
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "te_m": te[0], "te_prior_m": te[1], "tl_m": tl[0], "tl_prior_m": tl[1],
           "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": nin[0], "eps_q": eps[0],
           "eps_q_prior": eps[1], "dil_sh_m": sh[0], "accounts_m": accs[0], "accounts_prior_m": accs[1], "tpv_m": tpv[0],
           "tpv_prior_m": tpv[1]}
    tm = lambda r, t, l: (r - t - l) / r * 100
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + "; the conference call after the close (Pacific Time)", "raw": raw,
          "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "tpv_pct": pct(tpv[1], tpv[0]),
          "accounts_pct": pct(accs[1], accs[0]),
          "txn_margin": round(tm(rev[0], te[0], tl[0]), 2),
          "txn_margin_bp": round((tm(rev[0], te[0], tl[0]) - tm(rev[1], te[1], tl[1])) * 100, 1),
          "op_margin": round(oi[0] / rev[0] * 100, 2),
          "op_margin_bp": round((oi[0] / rev[0] - oi[1] / rev[1]) * 10000, 1),
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": g}
    if fig_src:
        pr["figures_source"] = fig_src
    prints.append(pr)

# ── each Q4 release's full year (and the prior year it prints), with the one-off test ───────────────────────────────────────────
def q4_rows(pr, p):
    st = "Condensed Consolidated Statement"
    rv, tex, tlx, oix, ptix, nix = [row(p, lab, st, 4) for lab in ("Net revenues", "Transaction expense",
                                                                    ("Transaction and loan losses", "Transaction and credit losses"),
                                                                    "Operating income", "Income before income taxes", "Net income")]
    epsx = row(p, "Diluted", st, 4)
    shx = row(p, "Diluted", "Weighted average shares", 4)
    fcfx = row(p, "Free cash flow", "Reconciliation of Operating Cash Flow to Free Cash Flow", 4)
    op = year_cols(p, "GAAP operating income |", ("Restructuring", "Other", "Acquisition related transaction expense"),
                   "Non-GAAP operating income |")
    nt = year_cols(p, "GAAP net income |", ("Other",), "Non-GAAP net income |")
    gni = row(p, "GAAP net income", "Reconciliation of GAAP Net Income to Non-GAAP Net Income", 4)
    assert gni[2:4] == nix[2:4]
    items = lambda c: {"restructuring": op["Restructuring"][c], "acquisition_transaction": op["Acquisition related transaction expense"][c],
                       "other_operating": op["Other"][c], "other_net_income": nt["Other"][c]}
    return rv, tex, tlx, oix, ptix, nix, epsx, shx, fcfx[2], items(0), items(1), (0.0, 0.0)


def q4_slides(pr, p):
    st = "Statements of Income Three Months Ended"
    rv, tex, tlx, oix, ptix, nix = [srow(p, lab, 4, st) for lab in ("Net revenues", "Transaction expense", "Transaction and credit losses",
                                                                    "Operating income", "Income before income taxes", "Net income")]
    epsx = srow(p, "Diluted", 4, st)
    shx = srow(p, "Diluted", 4, "Weighted average shares:")
    t = stext(p)
    # the year's free cash flow: the reconciliation's 2020 block (four quarters, then the year)
    fcfx = srow(p, "Free cash flow", 5, "Reconciliation of Operating Cash Flow to Free Cash Flow and Adjusted Free Cash Flow(1) Three Months Ended")
    opt = ("Reconciliation of GAAP Operating Income to Non-GAAP Operating Income and GAAP Operating Margin to Non-GAAP Operating Margin "
           "Three Months Ended December 31, Year Ended December 31,")
    assert opt in t
    op = {lab: srow(p, lab, 4, opt) for lab in ("Restructuring", "Other(1), (2)", "Acquisition related transaction expense")}
    nit = "Reconciliation of GAAP Net Income to Non-GAAP Net Income, GAAP Diluted EPS to Non-GAAP Diluted EPS, and GAAP Effective Tax Rate"
    sg = srow(p, "Net (gains) losses on strategic investments(1)", 4, nit)
    ot = srow(p, "Other(2)", 4, nit)
    gni = srow(p, "GAAP net income", 4, nit)
    assert gni[2:4] == nix[2:4]
    items = lambda c: {"restructuring": op["Restructuring"][c], "acquisition_transaction": op["Acquisition related transaction expense"][c],
                       "other_operating": op["Other(1), (2)"][c], "other_net_income": ot[c]}
    return rv, tex, tlx, oix, ptix, nix, epsx, shx, fcfx[4], items(2), items(3), (sg[2], sg[3])


for pr in prints:
    if pr["q"] != 4:
        continue
    p = path(next(a for s, a, _ in RELEASES if s == pr["source"]), "EX-99*.rows.txt")
    rv, tex, tlx, oix, ptix, nix, epsx, shx, fcf_y, it, it_prior, sg = (q4_slides if pr["fy"] >= 2020 else q4_rows)(pr, p)
    fy = pr["fy"]
    pr["fy_actual"] = {"fy": fy, "eps_gaap": epsx[2], "revenue_m": rv[2], "revenue_prior_m": rv[3], "diluted_shares_m": shx[2],
                       "pretax_m": ptix[2], "net_income_m": nix[2], "op_m": oix[2], "te_m": tex[2], "tl_m": tlx[2],
                       "revenue_usd_b": round(rv[2] / 1000, 4), "pretax_margin": round(ptix[2] / rv[2] * 100, 2),
                       "op_margin": round(oix[2] / rv[2] * 100, 2), "sales_growth": pct(rv[3], rv[2]),
                       "tax_rate": round((ptix[2] - nix[2]) / ptix[2], 4), "fcf_m": fcf_y,
                       "one_off_test": one_off(fy, nix[2], epsx[2], it, pr["source"], sg[0]),
                       "prior_year": {"fy": fy - 1, "eps_gaap": epsx[3], "revenue_m": rv[3], "net_income_m": nix[3],
                                      "diluted_shares_m": shx[3], "one_off_test": one_off(fy - 1, nix[3], epsx[3], it_prior, pr["source"], sg[1])}}

# a growth guide's base is never typed alone: each is the figure its own earlier filing published (the year-ago quarter's print, the
# last full year's 10-K, public before the guide)
for pr in prints:
    g = pr["guide"]
    qg = g["q_guide"]
    if qg.get("eps_gaap_base"):
        base = next(x for x in prints if x["quarter"] == qg["eps_gaap_base"][0])
        assert base["raw"]["eps_q"] == qg["eps_gaap_base"][1] and base["published"] < pr["published"], pr["quarter"]
    if g.get("eps_gaap_base"):
        y = g["eps_gaap_base"][0][2:]
        assert v19["eps_reported"][y] == g["eps_gaap_base"][1] and v19["published"] < pr["published"], pr["quarter"]
# the strategic investment gains in FY2020's GAAP EPS, as the Q4 2020 release states them (display; the sensitivity's figure)
q4_20 = next(x for x in prints if x["quarter"] == "Q4 2020")
q4_20["fy_actual"]["strategic_quote"] = quote(path(next(a for s_, a, _ in RELEASES if s_ == q4_20["source"]), "EX-99*.rows.txt"),
                                              "In 2020, GAAP earnings per diluted share included approximately $1.24 of net gains on "
                                              "strategic investments.")
fa = {p["fy_actual"]["fy"]: p["fy_actual"] for p in prints if "fy_actual" in p}
assert {y: (a["eps_gaap"], a["one_off_test"]["kept"]) for y, a in fa.items()} == {2017: (1.47, True), 2018: (1.71, True),
                                                                                   2019: (2.07, True), 2020: (3.54, True)}, fa
assert fa[2020]["one_off_test"]["strategic_investments_m"] == -1914.0
# a 10-K's year equals its Q4 release's
for v in (v17, v18, v19, v20):
    y = int(v["fy_label"][2:]) + 2000
    assert v["eps_reported"][str(y)] == fa[y]["eps_gaap"] and v["periods"][str(y)]["revenue_m"] == fa[y]["revenue_m"], y
# the slide prints' diluted EPS against the release's own headline ('GAAP EPS of $...')
for pr in prints:
    if pr["fy"] >= 2020 and pr["quarter"] != "Q1 2020":
        t = stext(path(next(a for s_, a, _ in RELEASES if s_ == pr["source"]), "EX-99*.rows.txt"))
        m = re.search(r"GAAP EPS of \$([\d.]+)", t)
        assert m and float(m.group(1)) == pr["raw"]["eps_q"], (pr["quarter"], m and m.group(1))

# ── the non-earnings 8-Ks of the range (read by item text and exhibits): none guides a number ──────────────────────────────────
adds = []
for acc, why, q in [
        ("0001633917-18-000090", "Item 7.01: active accounts and TPV redefined (platform access partners, the co-branded credit card, "
         "partner payment solutions, the merchant debit card); prior periods revised from the Q1 2018 10-Q, so each release from Q1 2018 "
         "states its year-ago quarter on the new definitions, as the signals read them (rule T stays on the old definitions: a seam)",
         "we have updated our definitions of \"active accounts\" and \"total payment volume (TPV)\""),
        ("0001633917-18-000160", "Item 2.01: the sale of the U.S. consumer credit receivables to Synchrony closed on 2018-07-02 (no guide; "
         "its effect is in the releases' own revenue guides, as published)", "the Company announced the closing of the sale of the Portfolio to Synchrony"),
        ("0001633917-19-000111", "Items 2.02 and 7.01: operating expenses reclassified from Q1 2019 (technology and development); net "
         "revenues, transaction expense, transaction and loan losses and operating income unchanged, so no signal moves",
         "These changes have no impact on the Company’s previously reported consolidated net income for prior periods"),
        ("0001633917-19-000168", "Item 2.02: the estimated Q2 2019 pre-tax gain on strategic investments ($0.14 a share); a quarter's "
         "item, no guide of the year", "expects to report a pre-tax gain of $218 million"),
        ("0001633917-19-000200", "Item 8.01: the FY2018 10-K's Items 7 and 8 re-filed for the reclassification; every figure the models "
         "read is unchanged (asserted), so no vintage of its own", "Prior period amounts for the years ended December 31, 2018, 2017 and 2016 have been reclassified"),
        ("0001633917-19-000204", "Item 2.02: the estimated Q3 2019 pre-tax loss on strategic investments ($0.15 a share); no guide",
         "expects to report a pre-tax loss of $228 million"),
        ("0001633917-20-000021", "Item 2.02: the estimated Q4 2019 and FY2019 gains on strategic investments; no guide",
         "expects to report a pre-tax gain of $38 million"),
        ("0001633917-20-000083", "Items 2.02 and 7.01: from Q1 2020 the non-GAAP measures exclude gains and losses on strategic "
         "investments (non-GAAP, display only)", "will modify the presentation of its non-GAAP results to exclude the impact of all gains and losses on our strategic investments")]:
    day, filed = published(acc)
    pp = path(acc, "8-K__*.rows.txt")
    quote(pp, q)
    adds.append({"accession": acc, "published": day, "filed": filed, "why": why})
others = sorted(a for a, r in FILINGS.items() if r[2] == "8-K" and PREV_CUT < r[0] <= CUT
                and a not in {x["accession"] for x in adds} and a not in {a for _, a, _ in RELEASES})
assert all(set(FILINGS[a][5].split(",")) <= {"1.01", "1.02", "2.03", "5.02", "5.03", "5.07", "8.01", "9.01"} for a in others), \
    [(a, FILINGS[a][5]) for a in others]
for a in others:
    day, filed = published(a)
    adds.append({"accession": a, "published": day, "filed": filed,
                 "why": f"the 8-K's items {FILINGS[a][5]}: officers, directors, by-laws, debt, credit facilities or vote results; no guided number"})
adds.sort(key=lambda x: (x["published"], x["accession"]))

# ── theme readings (text only; the builder applies them from each live date) ──────────────────────────────────────────────────
themes = [{"theme": "CRYPTO", "published": v["published"], "source": v["source"], "quote": v["crypto_quote"],
           "own_quote": v["crypto_own_quote"]} for v in (v17, v18, v19, v20)]

# ── append ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for v in (v17, v18, v19, v20):
    v["eps_normalized"] = {k: e for k, e in v["eps_reported"].items() if int(k) >= 2015}
    v["eps_excluded"] = {"2014": f["history_vintages"][-1]["eps_excluded"]["2014"]} if "2014" in v["eps_reported"] else {}
    v["eps_before_excluded"] = {k: e for k, e in v["eps_reported"].items() if int(k) < 2014}
    v["normalization"] = ("GAAP diluted EPS from the 10-K's selected data" + ("; FY2014 excluded (the $646M tax charge exceeds its $419M "
                          "net income), with the years before it" if "2014" in v["eps_reported"] else
                          "; FY2014 has left the five years, and with it the years before it"))
    v["pre_separation_quote"] = None
    v["one_off_test_quote"] = None
assert not v19["eps_excluded"] and not v20["eps_excluded"] and v18["eps_excluded"]
# PayPal Holdings' own years (from 2015) are carried from the latest earlier vintage once a 10-K's five years no longer report them, each
# year from the latest filing that reports it (the CHTR 'carried_from' encoding): the P/E window runs from the 2015 listing, so FY2015
# stays in the history after the FY2020 10-K; the years as part of eBay leave with the five-year window, as in 2016-2017
for prev, v in ((v18, v19), (v19, v20)):
    for y in sorted(set(prev["eps_reported"]) - set(v["eps_reported"])):
        if int(y) < 2015:
            continue
        v["periods"][y] = {**prev["periods"][y], "carried_from": prev["source"]}
        v["eps_reported"] = dict(sorted({**v["eps_reported"], y: prev["eps_reported"][y]}.items()))
        v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: prev["eps_normalized"][y]}.items()))
        v["revenue_usd_b"] = dict(sorted({**v["revenue_usd_b"], y: prev["revenue_usd_b"][y]}.items()))
        v["diluted_shares_m"] = dict(sorted({**v["diluted_shares_m"], y: prev["diluted_shares_m"][y]}.items()))
        v["carried"] = {**v.get("carried", {}), y: prev["source"]}
        v["normalization"] += f"; FY{y} carried from the FY{int(prev['fy_label'][2:]) + 2000} 10-K ({prev['source']}), the latest filing that reports it"
        v["revenue_note"] += f"; FY{y} carried from the FY{int(prev['fy_label'][2:]) + 2000} 10-K"
assert v20["carried"] == {"2015": "PY6"} and "carried" not in v19
f["sources"] = dict(sorted({**f["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
f["history_vintages"] += [v17, v18, v19, v20]
f["prints"] += prints
f["no_dividend"] += [{"published": v["published"], "source": v["source"], "quote": v["no_dividend_quote"]} for v in (v17, v18, v19, v20)]
f["adds_nothing"] += adds
f["themes"] = themes
f["_doc"] += (" | 2018-2021: generated by retro/generators/pypl/gen_pypl_1821.py (the FY2017-FY2020 10-Ks, the releases Q4 2017 to Q3 "
              "2021, the Q1 2020 10-Q for that print's figures; retro/README.md, \"PYPL 2018-2021\")")
for k in ("history_vintages", "prints", "no_dividend"):   # adds_nothing: the 2015-2017 list is in its own order; the new part sorted
    ds = [x["published"] for x in f[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "PYPL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pypl_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"base sheet sha256[:16] {base_hash} (expected {BASE_HASH})")
print(f"{out}: +{len(prints)} prints, +{len(SOURCES)} sources, +4 vintages; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    g = pr["guide"]
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["tpv_pct"], pr["accounts_pct"], pr["txn_margin_bp"], pr["op_margin_bp"],
          "| FY", g["fy"], g.get("eps_gaap"), "Q", g["q_guide"]["rev_fxn"], g["q_guide"]["rev_spot"], "W" if "withdrawn" in g else "")
for y, a in fa.items():
    print(y, a["one_off_test"]["listed_charges_m"], a["one_off_test"]["listed_benefits_m"], a["net_income_m"],
          a["prior_year"]["one_off_test"]["kept"])
