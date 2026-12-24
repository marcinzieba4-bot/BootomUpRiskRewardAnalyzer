#!/usr/bin/env python3
"""Generate retro/facts/KKR.json (from the 2010 listing to 2013-12-31) from KKR & Co. L.P.'s own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its
own filing, every growth rate, margin and rule-T value is computed here, and a verbatim checklist is written for
retro/tools/verbatim.py. Only filings accepted on or before 2013-12-31 are read (the last one is the 8-K of 2013-12-17).
Run (the downloads, CIK 1404912):

    edgar.py index 1404912 <dir>
    edgar.py fetch 1404912 <dir> --from 2010-07-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K
    edgar.py fetch 1404912 <dir> --from 2010-07-01 --to 2010-07-08 --acc 0001047469-10-006275       # the listing prospectus
    python3 -I retro/generators/kkr/gen_kkr.py --filings <dir> [--out retro/facts/KKR.json] [--checklist <dir>/checklist_kkr.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_kkr.json

What the sheet holds (retro/README.md, "KKR"): the listing (the common units of KKR & Co. L.P. began trading on the NYSE on 2010-07-15,
the first day of Yahoo's KKR series), four history vintages (the listing prospectus of 2010-07-07 with its selected data 2005-2009, and
the FY2010-FY2012 10-Ks), the fourteen earnings releases from Q2 2010 to Q3 2013 (each a print; a Q4 one with its full year until the
10-K), the distributions declared in them, the non-earnings 8-Ks (each with the reason it adds nothing), the durability and theme
readings of each vintage, and rule T over the annual changes the listing prospectus reports. Extending it (2014 on): a gen_kkr_1417.py
that reads this sheet, asserts every earlier fact unchanged and appends the later vintages and prints (the AWK, FANG, TRGP and MRNA
pattern).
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
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/kkr -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/KKR.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_kkr.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2013-12-31"
CIK = 1404912
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}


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


def count(p, word):
    return " ".join(lines(p)).lower().count(word.lower())


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def row(p, label, start=0, prefix=False, cols=None):
    """The first row from line `start` whose first cell is `label` (or starts with it) and that carries figures, as numbers; the row
    goes on the checklist. Returns (line index, values)."""
    L = lines(p)
    for i in range(start, len(L)):
        cells = [c.strip() for c in L[i].split("|")]
        hit = cells[0].startswith(label) if prefix else cells[0] == label
        if hit and len(cells) > 1 and any(re.search(r"\d", c) for c in cells[1:]):
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, label, vals)
            CHECK.setdefault(p, []).append(L[i])
            return i, vals
    raise AssertionError((p, label))


def line_at(p, starts, nth=0):
    return [i for i, x in enumerate(lines(p)) if x.startswith(starts)][nth]


def sentence(p, pattern):
    """The first sentence of a filing containing a literal phrase (asserted, on the checklist)."""
    prot = lambda t: re.sub(r"(?<=\d)\.(?=\d)", "\u00a7", t.replace("Co. L.P.", "Co\u00a7 L\u00a7P\u00a7"))
    m = re.search(("" if pattern[0].isupper() else r"[A-Z][^.]*?") + re.escape(prot(pattern)) + r"[^.]*\.", prot(" ".join(lines(p))))
    assert m, (p, pattern)
    s = m.group(0).replace("\u00a7", ".")
    return quote(p, s)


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
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


ISSUER = "KKR & Co. L.P."
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)

# ── the listing prospectus (424B3 of 2010-07-07): the listing and the first history vintage ──────────────────────────────────────
PRO = "0001047469-10-006275"
ppro = path(PRO, "424B3__a2199334z424b3.rows.txt")
source("KK0", PRO, ppro, "KKR & Co. L.P. prospectus (Rule 424(b)(3)) of the U.S. listing of its common units on the New York Stock "
       "Exchange", "the listing; selected historical financial data 2005-2009 (fees, net income attributable to Group Holdings); the "
       "historical segment data 2007-2009 (total fees, fee related earnings, AUM, FPAUM); the risk factors")
q_no_ups = quote(ppro, "Historically, KKR's business was conducted through multiple entities for which there was no single holding "
                 "entity")
i6 = line_at(ppro, "SELECTED HISTORICAL FINANCIAL AND OTHER DATA")
_, f05 = row(ppro, "Fees", i6)
_, ni05 = row(ppro, "Net Income (Loss) Attributable to Group Holdings(2)", i6)
assert len(f05) == 9 and len(ni05) == 9
v0_periods = {str(y): {"revenue_k": f05[k], "ni_k": ni05[k], "eps_gaap": None, "diluted_units_m": None}
              for k, y in enumerate(range(2005, 2010))}
# the historical segment totals, 2007-2009 (note 11, segment reporting)
seg = {}
for y in (2009, 2008, 2007):
    i = [k for k, x in enumerate(lines(ppro)) if x == f"Year Ended December 31, {y}"
         and "SEGMENT REPORTING" in " ".join(lines(ppro)[k - 4:k])][0]
    _, tf = row(ppro, "Total fees", i)
    _, fre = row(ppro, "Fee related earnings", i)
    seg[y] = {"fees_k": tf[-1], "fre_k": fre[-1]}
assert (seg[2007]["fees_k"], seg[2008]["fees_k"], seg[2009]["fees_k"]) == (857673.0, 581601.0, 646604.0)
aum = {}
for y0, y1 in ((2007, 2008), (2008, 2009)):
    _, a0 = row(ppro, f"December 31, {y0} AUM")
    _, a1 = row(ppro, f"December 31, {y1} AUM")
    _, fp0 = row(ppro, f"December 31, {y0} FPAUM")
    _, fp1 = row(ppro, f"December 31, {y1} FPAUM")
    aum[y0], aum[y1] = {"aum_k": a0[0], "fpaum_k": fp0[0]}, {"aum_k": a1[0], "fpaum_k": fp1[0]}
quote(ppro, "The assets under management reported prior to the Transactions reflected the NAV of KPE and its commitments to our funds.")
pro_forma_pu = quote(ppro, "Pro forma basic and diluted net income per common unit were computed in the following manner.")
dq_market = "Difficult market conditions can adversely affect our business in many ways, including by reducing the value or performance of " \
            "the investments that we manage or by reducing the ability of our funds to raise or deploy capital, each of which could " \
            "negatively impact our net income and cash flow and adversely affect our financial condition."
dq_guid = "Our earnings and cash flow are highly variable due to the nature of our business and we do not intend to provide earnings " \
          "guidance, each of which may cause the value of interests in our business to be volatile."
dq_cyc = "despite the cyclical and sometimes challenging environments in which we have operated"


def vintage_words(p, var_word):
    """The durability words each vintage carries: the market-conditions and variability risk factors, the one 'cyclical' sentence
    (the environment, not the business), and the absence of the live themes' words."""
    quote(p, dq_market)
    quote(p, dq_guid)
    var = quote(p, "Our earnings are highly variable from quarter to quarter due to the volatility of investment returns of most of our "
                   f"funds and other investment vehicles and our principal assets and the fees earned from our {var_word}.")
    quote(p, dq_cyc)
    assert count(p, "cyclical") == 1, (p, "the reading rests on one 'cyclical', the environment's")
    for w in ("offshore", "outsourc", "cloud"):
        absent(p, w)
    return [dq_market, var, dq_guid]


vintages = [{"source": "KK0", "published": SOURCES["KK0"]["published"], "kind": "listing prospectus", "fy_label": "FY09",
             "periods": v0_periods,
             "eps_basis": ("no earnings per common unit for any year: 'Historically, KKR's business was conducted through multiple "
                           "entities for which there was no single holding entity' (the prospectus's pro forma net "
                           "income per common unit is unused, the CTVA and CHTR rule)"),
             "revenue_note": "fees, the first line of the statement of operations (selected historical data, 2005-2009)",
             "shares_note": "diluted weighted average common units (none before the Transactions; a Q4 release's year adds its own)",
             "durability_quotes": vintage_words(ppro, "funds"),
             "no_cyclical": ("the prospectus uses 'cyclical' once, for the environments of its investment record ('" + dq_cyc + "'), "
                             "not for its business (asserted)")}]

# ── the 10-Ks: FY2010, FY2011, FY2012 ────────────────────────────────────────────────────────────────────────────────────────────
TENK = [("KK1", "0001047469-11-001800", "10-K__a2202142z10-k.rows.txt", 2010),
        ("KK2", "0001047469-12-001497", "10-K__a2207447z10-k.rows.txt", 2011),
        ("KK3", "0001047469-13-001493", "10-K__a2213011z10-k.rows.txt", 2012)]
for sid, acc, fn, fy in TENK:
    p = path(acc, fn)
    source(sid, acc, p, f"KKR & Co. L.P. annual report on Form 10-K for fiscal {fy}",
           f"Item 6 selected financial data {fy - 4}-{fy} (fees, net income attributable to KKR & Co. L.P.); earnings per common unit "
           "and weighted average common units from the statements of operations; the risk factors")
    i6 = line_at(p, "ITEM 6. SELECTED FINANCIAL DATA")
    _, fees = row(p, "Fees", i6, cols=5)
    _, ni = row(p, "Net Income (Loss) Attributable to KKR & Co. L.P.(2)", i6, cols=5)
    years = list(range(fy - 4, fy + 1)) if fy == 2010 else list(range(fy, fy - 5, -1))
    per = {str(y): {"revenue_k": fees[k], "ni_k": ni[k], "eps_gaap": None, "diluted_units_m": None} for k, y in enumerate(years)}
    i = line_at(p, "Net Income (Loss) Attributable to KKR & Co. L.P. Per Common Unit")
    _, eps = row(p, "Diluted", i)
    j = line_at(p, "Weighted Average Common Units Outstanding")
    _, du = row(p, "Diluted", j)
    # the statement of operations' columns run from the latest year; years before the Transactions print no figure
    eps_years = [y for y in range(fy, 2008, -1)]
    for k, y in enumerate(eps_years):
        if y >= 2010:
            per[str(y)].update(eps_gaap=eps[k], diluted_units_m=round(du[k] / 1e6, 6))
    if fy == 2010:
        assert eps[:2] == [1.62, -0.38] and per["2010"]["eps_gaap"] == 1.62
    if fy == 2010:
        quote(p, "There was no single capital structure upon which to calculate historical earnings per common unit information.")
    vintages.append({"source": sid, "published": SOURCES[sid]["published"], "kind": f"FY{fy} 10-K", "fy_label": f"FY{fy % 100:02d}",
                     "periods": per,
                     "eps_basis": ("GAAP diluted net income attributable to KKR & Co. L.P. per common unit; the units date from the "
                                   "Transactions of 2009-10-01, so 2009 is the period from October 1 to December 31 ($(0.38)), not a "
                                   "year, and the years before print none"),
                     "revenue_note": f"fees, the first line of the statement of operations (Item 6, {fy - 4}-{fy})",
                     "shares_note": "diluted weighted average common units (the KKR Holdings units are excluded as anti-dilutive)",
                     "durability_quotes": vintage_words(p, "businesses"),
                     "no_cyclical": (f"the FY{fy} 10-K uses 'cyclical' once, for the environments of its investment record ('{dq_cyc}'), "
                                     "not for its business (asserted)")})

# ── the earnings releases (Exhibit 99.1 of each Item 2.02 8-K) ───────────────────────────────────────────────────────────────────
REL = [("Q2 2010", "0001104659-10-043270"), ("Q3 2010", "0001104659-10-055409"), ("Q4 2010", "0001104659-11-009143"),
       ("Q1 2011", "0001104659-11-025480"), ("Q2 2011", "0001157523-11-004616"), ("Q3 2011", "0001157523-11-006463"),
       ("Q4 2011", "0001157523-12-000622"), ("Q1 2012", "0001157523-12-002198"), ("Q2 2012", "0001157523-12-003961"),
       ("Q3 2012", "0001157523-12-005436"), ("Q4 2012", "0001157523-13-000575"), ("Q1 2013", "0001157523-13-002007"),
       ("Q2 2013", "0001157523-13-003609"), ("Q3 2013", "0001157523-13-004898")]
SEGS = ["PRIVATE MARKETS SEGMENT (UNAUDITED)", "PUBLIC MARKETS SEGMENT (UNAUDITED)",
        "CAPITAL MARKETS AND PRINCIPAL ACTIVITIES SEGMENT (UNAUDITED)"]
SEG_NAMES = ["Private Markets", "Public Markets", "Capital Markets and Principal Activities"]
prints, dividends = [], []
for n, (qtr, acc) in enumerate(REL):
    sid = f"KK{10 + n}"
    p = path(acc, "EX-99.1__*.rows.txt")
    q, fy = int(qtr[1]), int(qtr[-4:])
    day = source(sid, acc, p, f"KKR & Co. L.P. {qtr} earnings release (Form 8-K, Item 2.02, Exhibit 99.1)",
                 "the GAAP statement of operations (fees, net income attributable to KKR & Co. L.P., diluted earnings per common unit "
                 "and weighted average common units); the total reportable segments (total fees, fee related earnings, AUM, FPAUM); "
                 "the distribution declared")
    _, fees = row(p, "Fees")
    _, ni = row(p, "Net Income (Loss) Attributable to KKR & Co. L.P.")
    i = [k for k, x in enumerate(lines(p)) if re.match(r"Net Income( \(Loss\))? Attributable to KKR & Co\. L\.P\. Per Common Unit", x)][0]
    _, eps = row(p, "Diluted", i, prefix=True)
    j = line_at(p, "Weighted Average Common Units")
    _, du = row(p, "Diluted", j, prefix=True)
    s = [k for k, x in enumerate(lines(p)) if x.startswith("TOTAL REPORTABLE SEGMENTS (UNAUDITED)")
         and lines(p)[k + 2].startswith("Quarter Ended")][0]
    _, tf = row(p, "Total fees", s)
    _, fre = row(p, "Fee Related Earnings", s, prefix=True)
    _, au = row(p, "Assets Under Management", s)
    _, fp = row(p, "Fee Paying Assets Under Management", s)
    ya = 2                                                   # segment tables: quarter, previous quarter, year-ago quarter, ...
    two = len(fees) in (2, 4)
    assert two, (qtr, fees)
    eps_prior = eps[1] if len(eps) == len(fees) else None   # the 2010 releases print no per-unit figure for the 2009 quarter
    if qtr == "Q4 2010":
        eps_prior = eps[1]                                   # the period October 1 to December 31, 2009, a quarter
    raw = {"fees_k": fees[0], "fees_prior_k": fees[1], "ni_k": ni[0], "ni_prior_k": ni[1], "eps_q": eps[0], "eps_q_prior": eps_prior,
           "dil_units": du[0], "sfees_k": tf[0], "sfees_prior_k": tf[ya], "fre_k": fre[0], "fre_prior_k": fre[ya],
           "aum_k": au[0], "aum_prior_k": au[ya], "fpaum_k": fp[0], "fpaum_prior_k": fp[ya]}
    frem, frem_prior = raw["fre_k"] / raw["sfees_k"] * 100, raw["fre_prior_k"] / raw["sfees_prior_k"] * 100
    fre_g = (raw["fre_k"] - raw["fre_prior_k"]) / abs(raw["fre_prior_k"]) * 100      # a year-ago loss on its absolute value (the CAT rule)
    pr = {"quarter": qtr, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"].split(" ET ")[0] + " ET " + SOURCES[sid]["filed"].split(" ET ")[1],
          "raw": raw, "fees_b": round(raw["fees_k"] / 1e6, 4), "fees_pct": pct(raw["fees_prior_k"], raw["fees_k"]),
          "aum_b": round(raw["aum_k"] / 1e6, 4), "aum_pct": pct(raw["aum_prior_k"], raw["aum_k"]),
          "fpaum_pct": pct(raw["fpaum_prior_k"], raw["fpaum_k"]), "fre_pct": round(round(fre_g, 2), 1),
          "fre_margin": round(frem, 2), "fre_margin_bp": round((frem - frem_prior) * 100, 1),
          "eps_basis": "GAAP diluted net income attributable to KKR & Co. L.P. per common unit",
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} earnings release"}
    if q == 4:
        segfees = []
        for h, nm in zip(SEGS, SEG_NAMES):
            k = line_at(p, h)
            _, v = row(p, "Total fees", k)
            segfees.append([nm, v[3]])
        assert abs(sum(v for _, v in segfees) - tf[3]) < 1, (qtr, segfees, tf)
        pr["fy_actual"] = {"fy": fy, "eps_gaap": eps[2], "revenue_k": fees[2], "ni_k": ni[2], "diluted_units_m": round(du[2] / 1e6, 6),
                           "segment_fees": segfees,
                           "headline": sentence(p, f"GAAP results for the quarter and year ended December 31, {fy} included")}
        hl = pr["fy_actual"]["headline"]
        pr["fy_actual"]["headline"] = hl[hl.index("GAAP results for"):]
        if fy == 2011:      # the year's $0.01: what the release gives as the reason (no item listed as a one-off)
            pr["fy_actual"]["why"] = sentence(p, "The decrease in both comparative periods was primarily due to a lower level of "
                                                 "investment appreciation")
    prints.append(pr)
    dq = sentence(p, "distribution of $")
    amt = float(re.search(r"distribution of \$([0-9.]+) per common unit", dq).group(1))
    dividends.append({"published": day, "source": sid, "per_unit_q": amt, "quote": dq})

# the release-time words: every release before the open but Q2 2010
for pr in prints:
    assert ("before the open" in pr["release_time"]) == (pr["quarter"] != "Q2 2010"), pr["quarter"]

# ── the listing and the non-earnings 8-Ks ───────────────────────────────────────────────────────────────────────────────────────
LST = "0001104659-10-038689"
plst = path(LST, "EX-99.1__*.rows.txt")
source("KK30", LST, plst, "KKR & Co. L.P. press release 'KKR & Co. L.P. Now Trading on NYSE' (Form 8-K, Exhibit 99.1)",
       "the listing of the common units on the New York Stock Exchange on 2010-07-15")
listing_quote = quote(plst, "KKR & Co. L.P. (NYSE: KKR) today announced that its common units began trading today on the New York Stock "
                            "Exchange under the symbol “KKR”.")
ADDS = [("0001104659-10-049434", "a senior notes offering of KKR Group Finance Co. LLC (Item 7.01): no revenue, EPS or margin figure"),
        ("0001104659-10-049502", "the pricing of the senior notes (Item 7.01): no revenue, EPS or margin figure"),
        ("0001104659-10-050745", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001104659-11-014171", "a director's appointment (Items 5.02, 7.01): no figure"),
        ("0001157523-11-004417", "a director's appointment (Items 5.02, 7.01): no figure"),
        ("0001104659-12-008211", "a correction of the Q4 2011 distribution's record date (Item 8.01): the $0.32 rate unchanged"),
        ("0001157523-12-003353", "the agreement to acquire Prisma Capital Partners (Item 7.01): a pending deal, text only; once closed, "
                                 "Prisma is in the figures as published"),
        ("0001157523-12-003365", "a portfolio company's transaction (Alliance Boots and Walgreens, Item 7.01): no KKR figure"),
        ("0001104659-12-066565", "the completion of the Prisma acquisition (Item 7.01): no guided figure"),
        ("0001104659-13-004165", "a strategic partnership with Nephila Capital (Item 7.01): no figure"),
        ("0001104659-13-004512", "a senior notes offering of KKR Group Finance Co. II LLC (Item 7.01): no revenue, EPS or margin figure"),
        ("0001104659-13-004739", "the pricing of the senior notes (Item 7.01): no revenue, EPS or margin figure"),
        ("0001104659-13-006864", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001104659-13-076233", "the agreement to acquire Avoca Capital for up to 5.0 million common units (Items 3.02, 7.01): a pending "
                                 "deal, text only"),
        ("0001104659-13-090591", "the agreement to acquire KKR Financial Holdings LLC (NYSE: KFN) in an all-equity transaction (Items "
                                 "1.01, 7.01): a pending deal, text only; KFN's prices and history are never substituted")]
adds_nothing = []
for acc, why in ADDS:
    d, filed = published(acc)
    p = path(acc, "8-K__*.rows.txt")
    for w in ("guidance", "outlook"):
        for x in glob.glob(os.path.join(os.path.dirname(p), "*.rows.txt")):
            if not os.path.basename(x).startswith(("EX-4", "EX-10", "EX-2", "EX-3")):
                absent(x, w)
    adds_nothing.append({"accession": acc, "published": d, "filed": filed, "url": url(acc, p), "why": why})
# the other items of the 8-K that carries the Q4 2010 release (a credit agreement, a director, KKR Holdings unit grants)
adds_nothing.append({"accession": "0001104659-11-009143", "published": SOURCES["KK12"]["published"], "filed": SOURCES["KK12"]["filed"],
                     "url": SOURCES["KK12"]["url"], "why": "beside the Q4 2010 release, the amended credit agreement (Items 1.01, 2.03), "
                     "a director's appointment (Item 5.02, Exhibit 99.2) and KKR Holdings unit grants (Item 8.01): no guided figure"})

# ── rule T over the annual changes the listing prospectus reports (the first vintage; the bounds rule: two values at least) ──────
fy_ = {int(y): v for y, v in v0_periods.items()}
vals = {
    "fees": {str(y): round((fy_[y]["revenue_k"] / fy_[y - 1]["revenue_k"] - 1) * 100, 2) for y in range(2006, 2010)},
    "aum": {str(y): round((aum[y]["aum_k"] / aum[y - 1]["aum_k"] - 1) * 100, 2) for y in (2008, 2009)},
    "fre": {str(y): round((seg[y]["fre_k"] - seg[y - 1]["fre_k"]) / abs(seg[y - 1]["fre_k"]) * 100, 2) for y in (2008, 2009)},
    "fpaum": {str(y): round((aum[y]["fpaum_k"] / aum[y - 1]["fpaum_k"] - 1) * 100, 2) for y in (2008, 2009)},
    "frem": {str(y): round((seg[y]["fre_k"] / seg[y]["fees_k"] - seg[y - 1]["fre_k"] / seg[y - 1]["fees_k"]) * 1e4, 1) for y in (2008, 2009)},
}
UNITS = {"fees": (1, False), "aum": (1, False), "fre": (1, False), "fpaum": (1, False), "frem": (10, False)}
rule_t = {}
for k, v in vals.items():
    unit, lower = UNITS[k]
    s = sorted(v.values())
    n = len(s)
    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    worst, best = s[0], s[-1]
    r = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[k] = {"unit": unit, "lower_is_better": lower, "values": v, "source": "KK0",
                 "thresholds": dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))}

facts = {
    "_doc": ("KKR & Co. L.P. (NYSE: KKR, CIK 1404912) retrospective fact sheet, generated by retro/generators/kkr/gen_kkr.py from the "
             "company's own filings (retro/README.md, \"KKR\"). Every value carries its source and publication date; do not edit by hand."),
    "ticker": "KKR", "company": ISSUER, "cik": CIK,
    "series_start": "2010-07-15", "listing_date": "2010-07-15",
    "listing": {"source": "KK30", "published": SOURCES["KK30"]["published"], "quote": listing_quote,
                "other_issuers": ("KKR Private Equity Investors (KKR Guernsey; Euronext Amsterdam), KKR Financial Holdings (NYSE: KFN) "
                                  "and the private KKR funds and partnerships are other issuers: their prices and history are never "
                                  "substituted")},
    "sources": SOURCES,
    "history_vintages": vintages,
    "prints": prints,
    "dividends": dividends,
    "company_eps": [], "guides": [], "splits": [], "distributions": [], "company_names": [],
    "no_guide_note": dq_guid,
    "pro_forma_unused": {"source": "KK0", "published": SOURCES["KK0"]["published"], "quote": pro_forma_pu,
                         "why": "pro forma net income per common unit (2009 and the first quarter of 2010) is not a figure of the "
                                "company's own history (the CTVA, CHTR and FANG rule)"},
    "pre_transaction_quote": {"source": "KK0", "published": SOURCES["KK0"]["published"], "quote": q_no_ups},
    "rule_t": rule_t,
    "rule_t_inputs": {"segment_totals": {str(y): v for y, v in seg.items()}, "aum": {str(y): v for y, v in aum.items()}},
    "adds_nothing": adds_nothing,
}
out = A.out or os.path.join(REPO, "retro", "facts", "KKR.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_kkr.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(vintages)} vintages, {len(prints)} prints, {len(dividends)} dividends, {len(adds_nothing)} adds-nothing 8-Ks; "
      f"checklist {ck}: {sum(len(v) for v in CHECK.values())} strings")
for k, v in rule_t.items():
    print(f"  rule T {k}: {v['values']} -> {v['thresholds']}")
