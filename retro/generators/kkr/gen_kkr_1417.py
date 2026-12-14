#!/usr/bin/env python3
"""Extend retro/facts/KKR.json with 2014-2017 (retro/README.md, "KKR 2014-2017"), from KKR & Co. L.P.'s own filings.

Reads the sheet gen_kkr.py wrote (the listing to 2013-12-31) and asserts every earlier fact unchanged (the AWK, FANG, TRGP, PYPL and MRNA
pattern), then appends, from the filings accepted from 2014-01-01 to 2017-12-31:
  - the FY2013-FY2016 10-K vintages: Item 6's five years (fees, from the FY2014 10-K 'Fees and Other'; net income attributable to KKR &
    Co. L.P., from the FY2016 10-K to its common unitholders; diluted earnings per common unit and diluted weighted average common units,
    which Item 6 prints from the FY2013 10-K); a year from 2010 on that Item 6 no longer prints is carried from the latest earlier vintage
    that prints it (`carried_from`), so the EPS history keeps every year since the listing; each 10-K's own words for durability and for
    every theme live in the range (`theme_reads`);
  - the 16 earnings releases (Q4 2013 to Q3 2017) as prints, each figure read from its own statement of operations and its total reportable
    segments table by label, the year-ago quarter as the release shows it (the Q4 ones with their full year until the 10-K: `fy_actual`);
    the labels each release uses (`labels`) and the year-ago figures it recasts against the year-ago release's own (`recast`) are recorded;
  - the distributions declared in them (from the Q4 2015 release a fixed quarterly amount under the stated policy: `policy`);
  - the unit repurchase authorizations (`buyback_programs`: $500 million from the 8-K of 2015-10-27, Item 8.01; $250 million more from the
    Q4 2016 release);
  - the non-earnings 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/kkr/gen_kkr_1417.py --filings <dir> [--checklist <dir>/checklist_kkr_1417.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_kkr_1417.json

<dir> is an edgar.py folder with the filings (the same folder gen_kkr.py reads, fetched to 2017-12-31):
    edgar.py index 1404912 <dir>
    edgar.py fetch 1404912 <dir> --from 2010-07-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K
Extending it (2018 on): a gen_kkr_1821.py that reads this sheet, asserts every earlier fact unchanged and appends the later filings; the
Q4 2017 release (2018-02-08) and the FY2017 10-K come first; the 2018 conversion to KKR & Co. Inc. is a company name and a security that
need their encodings first.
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
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "KKR.json"))
_ap.add_argument("--out", help="fact sheet to write (default: --sheet)")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1404912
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
assert "buyback_programs" not in facts, "the sheet already holds the 2014-2017 batch"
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


def full(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in full(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def absent(p, word):
    """Assert a word is nowhere in a filing (a reading that rests on its absence)."""
    assert word.lower() not in full(p).lower(), (p, word)
    return word


def count(p, word):
    return full(p).lower().count(word.lower())


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def squash(s):
    return re.sub(r"\(\d\)$|\([a-z]\)$", "", s.replace(" ", "")).strip()


def row(p, labels, start=0, stop=None, prefix=False, cols=None):
    """The first row in [start, stop) whose first cell is one of `labels` (spaces and a footnote mark ignored; or starts with one, with
    prefix) and that carries figures, as numbers; the row goes on the checklist. Returns (line index, label, values)."""
    labels = [labels] if isinstance(labels, str) else labels
    L = lines(p)
    for i in range(start, stop if stop is not None else len(L)):
        cells = [c.strip() for c in L[i].split("|")]
        c0 = cells[0]
        hit = next((lab for lab in labels if (c0.startswith(lab) if prefix else squash(c0) == squash(lab))), None)
        if hit and len(cells) > 1 and any(re.search(r"\d", c) for c in cells[1:]):
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(L[i])
            return i, hit, vals
    raise AssertionError((p, labels, start, stop))


def has_row(p, label, start=0, stop=None):
    return any(squash(x.split("|")[0].strip()) == squash(label) and "|" in x for x in lines(p)[start:stop])


def line_at(p, starts, start=0):
    return next(i for i, x in enumerate(lines(p)) if i >= start and x.startswith(starts))


def sentence(p, pattern, start_cap=True):
    """The first sentence of a filing containing a literal phrase (asserted, on the checklist)."""
    prot = lambda t: re.sub(r"(?<=\d)\.(?=\d)", "§", t.replace("Co. L.P.", "Co§ L§P§").replace("U.S.", "U§S§"))
    m = re.search(("" if pattern[0].isupper() else r"[A-Z][^.]*?") + re.escape(prot(pattern)) + r"[^.]*\.", prot(full(p)))
    assert m, (p, pattern)
    return quote(p, m.group(0).replace("§", "."))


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
    name = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"


def source(sid, acc, p, title, supports):
    assert sid not in SOURCES, sid
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
dq_market = facts["history_vintages"][1]["durability_quotes"][0]
dq_guid = facts["no_guide_note"]
dq_cyc = "despite the cyclical and sometimes challenging environments in which we have operated"
THEME_WORDS = {"ECOMMERCE": ("e-commerce", "ecommerce", "online retail"), "STREAMING": ("streaming", "cord-cutting"),
               "ENERGY_TRANSITION": ("climate change", "greenhouse", "carbon", "decarboni")}


def vintage_words(p, kind):
    """The durability words each vintage carries (the market-conditions, variability and no-guidance risk factors; each 'cyclical'
    names the environment or the credit markets, not the business) and the theme readings (each asserted on the 10-K's own words)."""
    quote(p, dq_market)
    quote(p, dq_guid)
    m = re.search(r"Our earnings are highly variable from quarter to quarter[^.]*\.", full(p))
    var = quote(p, m.group(0))
    quote(p, dq_cyc)
    n = count(p, "cyclical")
    if n == 1:
        cyc = (f"the {kind} uses 'cyclical' once, for the environments of its investment record ('{dq_cyc}'), not for its business "
               "(asserted)")
    else:
        assert n == 2, (p, n)
        lows = sentence(p, "credit spreads in the lowest rated high yield bonds have increased from cyclical lows")
        cyc = (f"the {kind} uses 'cyclical' twice, for the environments of its investment record ('{dq_cyc}') and for the credit "
               f"markets ('{lows}'), not for its business (asserted)")
    for w in ("offshore", "outsourc", "cloud"):
        absent(p, w)
    for k, ws in THEME_WORDS.items():
        for w in ws:
            absent(p, w)
    energy = quote(p, re.search(r"[^.]*sensitive to oil and gas prices\.", full(p)).group(0).strip())
    props = quote(p, "Failure of such operators to comply with applicable laws, rules and regulations could result in liabilities to "
                     "us, reduce the value of our interest in the oil and natural gas properties, adversely affect our cash flows and "
                     "results of operations.")
    reads = {
        "ECOMMERCE": f"its scope names physical retail and distribution, not an asset manager, and the {kind} does not use the words "
                     "'e-commerce' or 'online retail' (asserted)",
        "STREAMING": f"its scope names linear TV networks and pay-TV bundles, not an asset manager, and the {kind} does not use the words "
                     "'streaming' or 'cord-cutting' (asserted)",
        "ENERGY_TRANSITION": (f"in scope, as KKR's energy funds and balance sheet hold oil and natural gas properties ('{props}' "
                              f"'{energy}'), but the {kind} names no climate change, greenhouse gas, carbon or decarbonisation "
                              "(asserted), so no dated evidence puts it on the watch list (the PEP and MNST GLP1 rule, text only)"),
    }
    return [dq_market, var, dq_guid], cyc, reads


# ── the 10-Ks: FY2013, FY2014, FY2015, FY2016 ────────────────────────────────────────────────────────────────────────────────────
TENK = [("KK4", "0001047469-14-001189", "10-K__a2218358z10-k.rows.txt", 2013),
        ("KK5", "0001047469-15-001418", "10-K__a2223180z10-k.rows.txt", 2014),
        ("KK6", "0001404912-16-000009", "10-K__kkr-2015123110xk.rows.txt", 2015),
        ("KK7", "0001404912-17-000005", "10-K__kkr-2016123110xk.rows.txt", 2016)]
vintages = []
for sid, acc, fn, fy in TENK:
    p = path(acc, fn)
    kind = f"FY{fy} 10-K"
    source(sid, acc, p, f"KKR & Co. L.P. annual report on Form 10-K for fiscal {fy}",
           f"Item 6 selected financial data {fy - 4}-{fy} (fees, net income attributable to KKR & Co. L.P.{' common unitholders' if fy >= 2016 else ''}, "
           "diluted earnings per common unit and weighted average common units); the risk factors; the theme readings")
    i6 = [i for i, x in enumerate(lines(p)) if x.startswith("ITEM 6. SELECTED FINANCIAL DATA")][-1]
    stop = i6 + 40
    hdr = next(x for x in lines(p)[i6:stop] if re.match(r"^\d{4}(\(\d\))? \| \d{4}", x))
    years = [int(y[:4]) for y in hdr.split(" | ")]
    assert years == list(range(fy, fy - 5, -1)), (fy, years)
    _, flab, fees = row(p, ["Fees", "Fees and Other"], i6, stop, cols=5)
    assert flab == ("Fees" if fy == 2013 else "Fees and Other"), (fy, flab)
    nlab = ("Net Income (Loss) Attributable to KKR & Co. L.P. Common Unitholders" if fy >= 2016
            else "Net Income (Loss) Attributable to KKR & Co. L.P.")
    _, _, ni = row(p, nlab, i6, stop, cols=5)
    j = line_at(p, "Net Income (Loss) Attributable to KKR & Co. L.P. Per Common Unit", i6)
    _, _, eps = row(p, "Diluted", j, j + 4, cols=5)
    k = line_at(p, "Weighted Average Common Units Outstanding", j)
    _, _, du = row(p, "Diluted", k, k + 4, cols=5)
    per = {}
    for n, y in enumerate(years):
        yr = y >= 2010                                     # 2009 is the period from October 1 (the Transactions), not a year
        per[str(y)] = {"revenue_k": fees[n], "ni_k": ni[n], "eps_gaap": eps[n] if yr else None,
                       "diluted_units_m": round(du[n] / 1e6, 6) if yr else None}
    if fy == 2013:
        assert eps[4] == -0.38 and per["2013"]["eps_gaap"] == 2.30
    # a year from 2010 on that Item 6 no longer prints: carried from the latest earlier vintage that prints it
    prev = (facts["history_vintages"] + vintages)[-1]
    for y, q in prev["periods"].items():
        if int(y) >= 2010 and y not in per:
            per[y] = dict(q, carried_from=q.get("carried_from", prev["source"]))
    per = {y: per[y] for y in sorted(per, key=int, reverse=True)}
    dq, cyc, reads = vintage_words(p, kind)
    v = {"source": sid, "published": SOURCES[sid]["published"], "kind": kind, "fy_label": f"FY{fy % 100:02d}", "periods": per,
         "eps_basis": ("GAAP diluted net income attributable to KKR & Co. L.P. " + ("common unitholders " if fy >= 2016 else "")
                       + "per common unit" + ("; the units date from the Transactions of 2009-10-01, so 2009 is the period from "
                                              "October 1 to December 31 ($(0.38)), not a year" if fy == 2013 else "")),
         "revenue_note": (f"{flab.lower()}, the first line of the statement of operations (Item 6, {fy - 4}-{fy}"
                          + (", the earlier years from the vintage that last printed them" if any("carried_from" in q for q in per.values()) else "")
                          + (", from 2016 after the deconsolidation of most investment funds (ASU 2015-02), earlier years not restated"
                             if fy == 2016 else "") + ")"),
         "shares_note": "diluted weighted average common units (the KKR Holdings units are excluded)",
         "durability_quotes": dq, "no_cyclical": cyc, "theme_reads": reads}
    if fy == 2016:
        v["eps_basis"] += " (after the Series A and Series B preferred unit distributions, from 2016)"
    vintages.append(v)

# ── the earnings releases (Exhibit 99.1 of each Item 2.02 8-K) ───────────────────────────────────────────────────────────────────
REL = [("Q4 2013", "0001157523-14-000459"), ("Q1 2014", "0001157523-14-001544"), ("Q2 2014", "0001157523-14-002963"),
       ("Q3 2014", "0001157523-14-004033"), ("Q4 2014", "0001157523-15-000486"), ("Q1 2015", "0001157523-15-001270"),
       ("Q2 2015", "0001157523-15-002466"), ("Q3 2015", "0001157523-15-003454"), ("Q4 2015", "0001157523-16-004551"),
       ("Q1 2016", "0001157523-16-005194"), ("Q2 2016", "0001404912-16-000015"), ("Q3 2016", "0001404912-16-000019"),
       ("Q4 2016", "0001404912-17-000002"), ("Q1 2017", "0001404912-17-000008"), ("Q2 2017", "0001404912-17-000012"),
       ("Q3 2017", "0001404912-17-000018")]
SEG_HEADS = [("PRIVATE MARKETS", "Private Markets"), ("PUBLIC MARKETS", "Public Markets"),
             ("CAPITAL MARKETS AND PRINCIPAL ACTIVITIES", "Capital Markets and Principal Activities"),
             ("CAPITAL MARKETS AND OTHER", "Capital Markets and Other"), ("CAPITAL MARKETS", "Capital Markets"),
             ("PRINCIPAL ACTIVITIES", "Principal Activities")]
SFEES = ["Total fees", "Total Management, Monitoring and Transaction Fees, Net"]
MON = {3: "March 31", 6: "June 30", 9: "September 30", 12: "December 31"}
prints, dividends = [], []
old_prints = {(p["q"], p["fy"]): p for p in facts["prints"]}
for n, (qtr, acc) in enumerate(REL):
    sid = f"KK{40 + n}"
    p = path(acc, "EX-99.1__*.rows.txt")
    q, fy = int(qtr[1]), int(qtr[-4:])
    day = source(sid, acc, p, f"KKR & Co. L.P. {qtr} earnings release (Form 8-K, Item 2.02, Exhibit 99.1)",
                 "the GAAP statement of operations (fees, net income attributable to KKR & Co. L.P. or its common unitholders, diluted "
                 "earnings per common unit and weighted average common units); the total reportable segments (fees, fee related "
                 "earnings, AUM, FPAUM); the distribution declared")
    L = lines(p)
    i0 = line_at(p, "CONSOLIDATED STATEMENTS OF OPERATIONS") if any(x.startswith("CONSOLIDATED STATEMENTS OF OPERATIONS") for x in L) \
        else line_at(p, "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
    gh = next(x for x in L[i0:i0 + 6] if re.match(r"^[A-Z][a-z]+ \d\d?, \d{4} \|", x))
    gcols = [c.strip() for c in gh.split("|")]
    end = f"{MON[3 * q]}, {fy}"
    assert gcols[0] == end and gcols[1] == f"{MON[3 * q]}, {fy - 1}", (qtr, gcols)
    stop0 = line_at(p, "Weighted Average Common Units", i0) + 4
    _, flab, fees = row(p, ["Fees", "Fees and Other"], i0, stop0)
    nlab = ("Net Income (Loss) Attributable to KKR & Co. L.P. Common Unitholders"
            if has_row(p, "Net Income (Loss) Attributable to KKR & Co. L.P. Common Unitholders", i0, stop0)
            else "Net Income (Loss) Attributable to KKR & Co. L.P.")
    _, _, ni = row(p, nlab, i0, stop0)
    i = next(k for k in range(i0, stop0) if re.match(r"Net Income( \(Loss\))? Attributable to KKR & Co\. L\.P\. Per Common Unit", L[k]))
    _, _, eps = row(p, "Diluted", i, i + 4, prefix=True)
    j = line_at(p, "Weighted Average Common Units", i)
    _, _, du = row(p, "Diluted", j, j + 4, prefix=True)
    assert len(fees) == len(ni) == len(eps) == len(du) == (2 if q == 1 else 4), (qtr, fees, eps)
    s = next(k for k, x in enumerate(L) if x.startswith("TOTAL REPORTABLE SEGMENTS (UNAUDITED)") and L[k + 2].startswith("Quarter Ended"))
    sh = [c.strip() for c in L[s + 3].split("|")]
    assert sh[0] == end and sh[2] == f"{MON[3 * q]}, {fy - 1}", (qtr, sh)
    s_end = next(k for k in range(s + 4, len(L)) if L[k].startswith("Quarter Ended"))
    _, slab, tf = row(p, SFEES, s, s_end)
    _, _, fre = row(p, "Fee Related Earnings", s, s_end, prefix=True)
    _, _, au = row(p, "Assets Under Management", s, s_end)
    _, _, fp = row(p, "Fee Paying Assets Under Management", s, s_end)
    ya = 2                                                   # segment tables: quarter, previous quarter, year-ago quarter, ...
    raw = {"fees_k": fees[0], "fees_prior_k": fees[1], "ni_k": ni[0], "ni_prior_k": ni[1], "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_units": du[0], "sfees_k": tf[0], "sfees_prior_k": tf[ya], "fre_k": fre[0], "fre_prior_k": fre[ya],
           "aum_k": au[0], "aum_prior_k": au[ya], "fpaum_k": fp[0], "fpaum_prior_k": fp[ya]}
    frem, frem_prior = raw["fre_k"] / raw["sfees_k"] * 100, raw["fre_prior_k"] / raw["sfees_prior_k"] * 100
    fre_g = (raw["fre_k"] - raw["fre_prior_k"]) / abs(raw["fre_prior_k"]) * 100
    pr = {"quarter": qtr, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"],
          "raw": raw, "fees_b": round(raw["fees_k"] / 1e6, 4), "fees_pct": pct(raw["fees_prior_k"], raw["fees_k"]),
          "aum_b": round(raw["aum_k"] / 1e6, 4), "aum_pct": pct(raw["aum_prior_k"], raw["aum_k"]),
          "fpaum_pct": pct(raw["fpaum_prior_k"], raw["fpaum_k"]), "fre_pct": round(round(fre_g, 2), 1),
          "fre_margin": round(frem, 2), "fre_margin_bp": round((frem - frem_prior) * 100, 1),
          "eps_basis": ("GAAP diluted net income attributable to KKR & Co. L.P. " + ("common unitholders " if "Common" in nlab else "")
                        + "per common unit" + (" (after the preferred unit distributions)" if "Common" in nlab else "")),
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} earnings release",
          "labels": {"fees": flab, "sfees": slab, "ni": nlab}}
    # the year-ago figures this release recasts against the year-ago release's own (each print reads its own columns, as published)
    yo = old_prints.get((q, fy - 1)) or next((x for x in prints if (x["q"], x["fy"]) == (q, fy - 1)), None)
    if yo:
        names = [("fees", "GAAP fees"), ("ni", "net income"), ("sfees", "segment fees"), ("fre", "fee related earnings"),
                 ("aum", "AUM"), ("fpaum", "FPAUM")]
        rc = [nm for k, nm in names if abs(raw[f"{k}_prior_k"] - yo["raw"][f"{k}_k"]) > 0.5]
        if rc:
            pr["recast"] = rc
    if q == 4:
        segfees, k = [], s_end
        while abs(sum(v for _, v in segfees) - tf[3]) >= 1:
            k, _, v = row(p, SFEES, k + 1)
            head = next(L[m] for m in range(k, s, -1) if any(re.match(re.escape(h) + r"( SEGMENTS?)?( \(UNAUDITED\))?$", L[m])
                                                                 for h, _ in SEG_HEADS))
            nm = next(nm for h, nm in SEG_HEADS if re.match(re.escape(h) + r"( SEGMENTS?)?( \(UNAUDITED\))?$", head))
            if v[3]:
                segfees.append([nm, v[3]])
        assert abs(sum(v for _, v in segfees) - tf[3]) < 1, (qtr, segfees, tf)
        hl = next(s_ for s_ in (f"GAAP results for the quarter and year ended December 31, {fy} included",
                                f"GAAP net income (loss) for the quarter and year ended December 31, {fy}, included",
                                "GAAP net income (loss) attributable to KKR & Co. L.P. common unitholders was")
                  if s_ in full(p))
        pr["fy_actual"] = {"fy": fy, "eps_gaap": eps[2], "revenue_k": fees[2], "ni_k": ni[2], "diluted_units_m": round(du[2] / 1e6, 6),
                           "segment_fees": segfees, "headline": sentence(p, hl)}
        if fy == 2015:      # the one item a release calls non-recurring: segment monitoring fees, far under half of the year
            pr["fy_actual"]["one_off_test"] = {
                "quote": sentence(p, "a non-recurring increase in monitoring fees in our Private Markets segment"),
                "item_m": 55.5, "ni_m": round(ni[2] / 1000, 1),
                "why": ("the $55.5 million of segment monitoring fees (net of fee credits, before compensation, taxes and the KKR "
                        "Holdings interests) is 11% of the year's $488.5 million net income attributable to KKR & Co. L.P.: under the "
                        "mirror of the AAPL FY2002 test, so FY2015 is kept at GAAP")}
    prints.append(pr)
    dq = sentence(p, "distribution of $")
    if "A distribution of $" in dq:            # a section heading (or a page number) run into the sentence by the conversion
        dq = dq[dq.index("A distribution of $"):]
    amt = float(re.search(r"distribution of \$([0-9.]+) per common unit", dq).group(1))
    d = {"published": day, "source": sid, "per_unit_q": amt, "quote": dq}
    if "equal quarterly distributions" in full(p):
        d["policy"] = sentence(p, "equal quarterly distributions")
    dividends.append(d)

assert [p["fy_actual"]["eps_gaap"] for p in prints if p["q"] == 4] == [2.30, 1.16, 1.01, 0.59]
assert [d["per_unit_q"] for d in dividends] == [0.48, 0.43, 0.67, 0.45, 0.35, 0.46, 0.42, 0.35, 0.16, 0.16, 0.16, 0.16, 0.16, 0.17,
                                                0.17, 0.17]

# ── the unit repurchase programs ────────────────────────────────────────────────────────────────────────────────────────────────
BB = "0001157523-15-003454"
pbb = path(BB, "8-K__*.rows.txt")
source("KK56", BB, pbb, "KKR & Co. L.P. current report on Form 8-K of 2015-10-27 (Item 8.01, beside the Q3 2015 release)",
       "the authorization of a program to repurchase up to $500 million of common units")
buyback_programs = [
    {"published": SOURCES["KK56"]["published"], "source": "KK56", "authorized_m": 500, "total_m": 500,
     "quote": sentence(pbb, "Separately, on October 27, 2015, KKR announced the authorization of a program")},
    {"published": SOURCES["KK52"]["published"], "source": "KK52", "authorized_m": 250, "total_m": 750,
     "quote": sentence(path("0001404912-17-000002", "EX-99.1__*.rows.txt"), "In addition, KKR has announced an incremental $250 million")}]

# ── the non-earnings 8-Ks ──────────────────────────────────────────────────────────────────────────────────────────────────────
ADDS = [("0001104659-14-011259", "the completion of the Avoca Capital acquisition (Item 7.01): Avoca in the figures as published"),
        ("0001104659-14-019962", "a director's appointment (Items 5.02, 7.01): no figure"),
        ("0001104659-14-034655", "the completion of the acquisition of KKR Financial Holdings LLC (Items 2.01, 7.01): KFN in the figures "
                                 "as published from its 2014-04-30 completion; the common units issued reach BASE through the diluted count"),
        ("0001104659-14-040584", "a senior notes offering of KKR Group Finance Co. III LLC (Item 7.01): no revenue, EPS or margin figure"),
        ("0001104659-14-040754", "the pricing of the senior notes (Item 7.01): debt, no guided figure"),
        ("0001104659-14-042490", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001104659-14-046001", "an amendment stating that no KFN financial statements or pro forma information are required (Item "
                                 "9.01): no figure"),
        ("0001104659-14-050890", "a presentation of a new segment format posted on the company's website (Item 7.01): not filed, unused"),
        ("0001104659-14-052590", "recast prior-period segment information posted on the company's website (Item 7.01): not filed, "
                                 "unused; each release's own year-ago columns are read"),
        ("0001104659-14-073704", "a new credit agreement replacing the 2011 one (Items 1.01, 1.02, 2.03): debt, no guided figure"),
        ("0001104659-15-018716", "an offering of additional senior notes (Item 7.01): no revenue, EPS or margin figure"),
        ("0001104659-15-018892", "the pricing of the additional senior notes (Item 7.01): debt, no guided figure"),
        ("0001104659-15-020800", "the senior notes supplemental indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001157523-15-003095", "the strategic partnership with Marshall Wace (Items 3.02, 7.01): a minority interest, text only"),
        ("0001104659-16-089416", "segment presentation changes posted on the company's website (Item 7.01): not filed, unused"),
        ("0001104659-16-092912", "recast historical segment information posted on the company's website (Item 7.01): not filed, "
                                 "unused; each release's own year-ago columns are read"),
        ("0001104659-16-105422", "the underwriting agreement for the 6.75% Series A preferred units (Item 8.01): financing; the "
                                 "preferred distributions come out of net income attributable to common unitholders as published"),
        ("0001104659-16-105872", "the Series A preferred units' issue and the amended partnership agreement (Items 1.01, 3.03, 5.03): "
                                 "financing, no guided figure"),
        ("0001567619-16-002518", "the underwriting agreement for the 6.50% Series B preferred units (Item 8.01): financing"),
        ("0001567619-16-002527", "the Series B preferred units' issue and the amended partnership agreement (Items 1.01, 3.03, 5.03): "
                                 "financing, no guided figure"),
        ("0001157523-17-000361", "the agreement to combine KKR Prisma with PAAMCO (Item 7.01): a pending deal, text only; once closed, "
                                 "in the figures as published"),
        ("0001140361-17-012782", "segment expense allocations posted on the company's website (Item 7.01): not filed, unused"),
        ("0001140361-17-027361", "a credit agreement amendment (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-17-028193", "leadership appointments (Items 5.02, 7.01): no figure"),
        ("0001140361-17-040989", "an amendment to the leadership 8-K (Item 5.02): no figure"),
        ("0001140361-17-045552", "the strategic partnership with FS Investments (Item 7.01): a pending deal, text only")]
adds_nothing = []
for acc, why in ADDS:
    d, filed = published(acc)
    p = path(acc, "8-K*__*.rows.txt")
    for x in glob.glob(os.path.join(os.path.dirname(p), "*.rows.txt")):
        if not os.path.basename(x).startswith(("EX-4", "EX-10", "EX-2", "EX-3", "EX-1.", "EX-5", "EX-8")):
            for w in ("guidance", "outlook"):
                absent(x, w)
    adds_nothing.append({"accession": acc, "published": d, "filed": filed, "url": url(acc, p), "why": why})
# every non-earnings 8-K of the range is read
listed = {r[3] for r in FILINGS.values() if r[2] in ("8-K", "8-K/A") and START <= r[0] <= CUT}
assert listed == {a for _, a in REL} | {a for a, _ in ADDS}, sorted(listed ^ ({a for _, a in REL} | {a for a, _ in ADDS}))

# ── write: every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────────────────
facts["sources"] = SOURCES
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["dividends"] = facts["dividends"] + dividends
facts["adds_nothing"] = facts["adds_nothing"] + adds_nothing
facts["buyback_programs"] = buyback_programs
for k, v in EARLIER.items():
    if k in ("sources", "history_vintages", "prints", "dividends", "adds_nothing"):
        old = json.loads(v)
        new = facts[k]
        if isinstance(old, dict):
            assert all(json.dumps(new[x], sort_keys=True) == json.dumps(old[x], sort_keys=True) for x in old), k
        else:
            assert [json.dumps(x, sort_keys=True) for x in new[:len(old)]] == [json.dumps(x, sort_keys=True) for x in old], k
    else:
        assert json.dumps(facts[k], sort_keys=True) == v, k
for k in ("prints", "dividends", "history_vintages", "adds_nothing"):
    ds = [x["published"] for x in facts[k][len(json.loads(EARLIER[k])) if k == "adds_nothing" else 0:]]   # the earlier list ends with an out-of-order entry
    assert ds == sorted(ds), k
out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_kkr_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: +{len(vintages)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(adds_nothing)} adds-nothing 8-Ks, "
      f"{len(buyback_programs)} repurchase programs; checklist {ck}: {sum(len(v) for v in CHECK.values())} strings")
for p in prints:
    print(f"  {p['quarter']} {p['published']} {p['release_time'][-18:]}: fees {p['fees_pct']:+.1f}% AUM {p['aum_pct']:+.1f}% FPAUM "
          f"{p['fpaum_pct']:+.1f}% FRE {p['fre_pct']:+.1f}% FREm {p['fre_margin_bp']:+.0f}bp EPSq {p['raw']['eps_q']}"
          + (f" FY{p['fy_actual']['fy']} ${p['fy_actual']['eps_gaap']}" if p.get('fy_actual') else "") + f" recast={p.get('recast')}")
