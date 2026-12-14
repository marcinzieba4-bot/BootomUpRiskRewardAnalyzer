#!/usr/bin/env python3
"""Extend retro/facts/KKR.json with 2018-2021 (retro/README.md, "KKR 2018-2021"), from KKR's own filings.

Reads the sheet gen_kkr.py and gen_kkr_1417.py wrote (the listing to 2017-12-31) and asserts every earlier fact unchanged (the AWK, FANG,
TRGP, PYPL and MRNA pattern), then appends, from the filings accepted from 2018-01-01 to 2021-12-31:
  - the FY2017-FY2020 10-K vintages: Item 6's five years (FY2017: 'Fees and Other' as before; from the FY2018 10-K Item 6's first line is
    'Total Revenues', 'Fees and Other' plus 'Capital Allocation-Based Income' after the 2018 ASC 606 presentation; net income attributable
    to the common unitholders, then to the Class A common stockholders, then to the common stockholders; diluted earnings per common unit or
    per share and the diluted weighted average units or shares); the FY2020 10-K has no Item 6, so its three statement years (the statement
    of operations) and the rest carried (`carried_from`); each 10-K's own words for durability and every theme (`theme_reads`, now all
    seven themes the registry has live by 2021);
  - the 16 earnings releases (Q4 2017 to Q3 2021) as prints, each figure read by label from its own GAAP statement and its segment table
    (three layouts: 'TOTAL REPORTABLE SEGMENTS' to Q1 2018, the segment results tables from Q2 2018, the slide presentations of 2021, whose
    text layer has one line per slide); the Q1 2021 presentation's figures are in slide images with no text layer, so they are read from
    the images and each checked against the Q1 2021 10-Q (`figures_check`);
  - the dividends declared in them (a distribution per common unit to Q1 2018, a dividend per share of Class A common stock, then of
    common stock);
  - the successor registrant of the 2018-07-01 conversion (`successor_issuers`, text only) and the company's name from that 8-K
    (`company_names`);
  - the repurchase program's available amount, raised to $500 million four times (`buyback_programs`, `available_m`);
  - the non-earnings 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/kkr/gen_kkr_1821.py --filings <dir> [--checklist <dir>/checklist_kkr_1821.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_kkr_1821.json

<dir> is an edgar.py folder with the filings (the same folder gen_kkr.py and gen_kkr_1417.py read, fetched to 2021-12-31):
    edgar.py index 1404912 <dir>
    edgar.py fetch 1404912 <dir> --from 2010-07-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K
The Q1 2021 release's slide images are uuencoded in the submission; this script decodes the ones it reads into <dir>/kkr_q121_slides/.
Extending it (2022 on): a gen_kkr_2226.py that reads this sheet, asserts every earlier fact unchanged and appends the later filings; the
Q4 2021 release (2022-02-08) and the FY2021 10-K come first.
"""
import argparse
import binascii
import datetime as dt
import glob
import hashlib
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
START, CUT = "2018-01-01", "2021-12-31"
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
assert max(p["published"] for p in facts["prints"]) <= "2017-12-31", "the sheet already holds later prints"
assert "successor_issuers" not in facts, "the sheet already holds the 2018-2021 batch"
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
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


def squash(s):
    return re.sub(r"\(\d\)$|\([a-z]\)$", "", s.replace(" ", "")).strip()


def row(p, labels, start=0, stop=None, prefix=False, cols=None, fix=None):
    """The first row in [start, stop) whose first cell is one of `labels` (spaces and a footnote mark ignored; or starts with one, with
    prefix) and that carries figures, as numbers; the row goes on the checklist. Returns (line index, label, values). `fix` maps a printed
    cell to the cell it is read as (a typo the generator states)."""
    labels = [labels] if isinstance(labels, str) else labels
    L = lines(p)
    for i in range(start, stop if stop is not None else len(L)):
        cells = [c.strip() for c in L[i].split("|")]
        c0 = cells[0]
        hit = next((lab for lab in labels if (squash(c0).startswith(squash(lab)) if prefix else squash(c0) == squash(lab))), None)
        if hit and len(cells) > 1 and any(re.search(r"\d", c) for c in cells[1:]):
            vals = [num((fix or {}).get(c, c)) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(L[i])
            return i, hit, vals
    raise AssertionError((p, labels, start, stop))


def has_row(p, label, start=0, stop=None):
    return any(squash(x.split("|")[0].strip()) == squash(label) and "|" in x for x in lines(p)[start:stop])


def line_at(p, starts, start=0):
    return next(i for i, x in enumerate(lines(p)) if i >= start and x.startswith(starts))


def line_re(p, pattern, start=0, stop=None):
    return next(i for i, x in enumerate(lines(p)[:stop]) if i >= start and re.match(pattern, x))


def sentence(p, pattern):
    """The first sentence of a filing containing a literal phrase (asserted, on the checklist)."""
    prot = lambda t: re.sub(r"(?<=\d)\.(?=\d)", "§", t.replace("Co. L.P.", "Co§ L§P§").replace("Co. Inc.", "Co§ Inc§")
                            .replace("U.S.", "U§S§"))
    m = re.search(("" if pattern[0].isupper() else r"[A-Z][^.]*?") + re.escape(prot(pattern)) + r"[^.]*\.", prot(full(p)))
    assert m, (p, pattern)
    return quote(p, m.group(0).replace("§", "."))


NUMTOK = re.compile(r"\(\s*[\d,]+(?:\.\d+)?\s*\)|[\d,]*\d(?:\.\d+)?|—")


def seq(text, label, n, after=0, skip_dash=False):
    """The n figures that follow `label` in a slide's one-line text layer (from offset `after`): '$' signs dropped, '(x)' negative,
    '—' zero (dropped with skip_dash: the text layer of the 2021 GAAP results slide runs a stray '$ —' into its net income row)."""
    i = text.index(label, after) + len(label)
    out = []
    for m in NUMTOK.finditer(text, i):
        tok = m.group(0)
        if tok == "—" and skip_dash:
            continue
        out.append(num(tok))
        if len(out) == n:
            return out
    raise AssertionError((label, n))


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= day <= "2022-01-31", (acc, day)
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    name = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"


def source(sid, acc, p, title, supports):
    assert sid not in SOURCES, sid
    day, filed = published(acc)
    assert day <= CUT, (acc, day)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
dq_cyc = "despite the cyclical and sometimes challenging environments in which we have operated"
ALL_THEMES = ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO")


def vintage_words(p, kind):
    """The durability words each vintage carries (its own market-conditions, variability and no-guidance risk factor sentences; its one
    'cyclical' names the environment of its investment record) and the reading of every theme on the 10-K's own words."""
    L = lines(p)
    mk = next(x for x in L if re.match(r"Difficult market (and economic )?conditions can adversely affect our business in many ways", x))
    mk = quote(p, re.match(r"[^.]*\.", mk).group(0))
    var = quote(p, re.search(r"(Many parts of our|Our) earnings are highly variable from quarter to quarter[^.]*\.", full(p)).group(0))
    guid = quote(p, re.search(r"(Many parts of our|Our) earnings and cash flow are highly variable due to the nature of our business and we "
                              r"(generally )?do not intend to provide earnings guidance[^.]*\.", full(p)).group(0))
    quote(p, dq_cyc)
    assert count(p, "cyclical") == 1, (p, count(p, "cyclical"))
    cyc = (f"the {kind} uses 'cyclical' once, for the environments of its investment record ('{dq_cyc}'), not for its business "
           "(asserted)")
    for w in ("offshore", "e-commerce", "ecommerce", "online retail", "streaming", "cord-cutting", "greenhouse", "carbon", "decarboni",
              "electric vehicle", "crypto", "bitcoin", "blockchain", "digital asset"):
        absent(p, w)
    # OFFSHORE: the FY2020 10-K's 'outsourc' words are Global Atlantic buying services, never KKR selling them
    if count(p, "outsourc"):
        osq = sentence(p, "A number of elements of Global Atlantic's operations are managed on an outsourced basis")
        offshore = (f"its scope names IT services, consulting and outsourcing providers, not an asset manager; the {kind} does not use the "
                    f"word 'offshore' and uses 'outsourc' only for services Global Atlantic buys ('{osq}'), asserted")
    else:
        offshore = (f"its scope names IT services, consulting and outsourcing providers, not an asset manager, and the {kind} does not use "
                    "the words 'offshore' or 'outsourcing' (asserted)")
    # CLOUD: from the FY2018 10-K 'cloud' only in an accounting standard's name (ASU 2018-15)
    if count(p, "cloud"):
        cq = quote(p, "the FASB issued ASU No. 2018-15, which addresses a customer’s accounting for implementation costs incurred in a "
                      "cloud computing arrangement (\"CCA\") that is a service contract.")
        assert count(p, "cloud") == 2, (p, count(p, "cloud"))
        cloud = (f"its scope names on-premise hardware, storage and data-center outsourcing, not an asset manager; the {kind} uses 'cloud' "
                 f"only for an accounting standard ('{cq}'), asserted")
    else:
        cloud = (f"its scope names on-premise hardware, storage and data-center outsourcing, not an asset manager, and the {kind} does "
                 "not use the word 'cloud' (asserted)")
    energy = quote(p, re.search(r"[^.]*sensitive to oil and gas prices\.", full(p)).group(0).strip())
    props = quote(p, next(c for c in (
        "Failure of such operators to comply with applicable laws, rules and regulations could result in liabilities to us, reduce the "
        "value of our interest in the oil and natural gas properties, adversely affect our cash flows and results of operations.",
        "We have acquired and operated oil and natural gas properties in mature basins located primarily in the United States.",
        "Certain energy investments are made through consolidated investment funds, including investments in working and royalty "
        "interests in oil and natural gas properties as well as investments in operating companies that operate in the energy industry.")
        if c in full(p)))
    if count(p, "climate change"):
        clq = quote(p, "Natural disasters, such as extreme weather events, climate change, earthquakes, tsunamis or floods, can also have "
                       "an adverse impact on certain of our portfolio companies and investments, especially our real asset investments and "
                       "portfolio companies that rely on physical factories, plants or stores located in the affected areas.")
        et = (f"in scope, as KKR's energy funds and balance sheet hold oil and natural gas properties ('{props}' '{energy}'); the {kind} "
              f"names climate change only as a physical risk to portfolio companies and real assets ('{clq}'), and no greenhouse gas, "
              "carbon or decarbonisation (asserted): no dated evidence of a transition that strands the reserves, so it stays off the "
              "watch list (the MMM reading of climate change as a disaster affecting operations; text only)")
    else:
        et = (f"in scope, as KKR's energy funds and balance sheet hold oil and natural gas properties ('{props}' '{energy}'), but the "
              f"{kind} names no climate change, greenhouse gas, carbon or decarbonisation (asserted), so no dated evidence puts it on the "
              "watch list (the PEP and MNST GLP1 rule, text only)")
    reads = {
        "OFFSHORE": offshore,
        "CLOUD": cloud,
        "ECOMMERCE": f"its scope names physical retail and distribution, not an asset manager, and the {kind} does not use the words "
                     "'e-commerce' or 'online retail' (asserted)",
        "STREAMING": f"its scope names linear TV networks and pay-TV bundles, not an asset manager, and the {kind} does not use the words "
                     "'streaming' or 'cord-cutting' (asserted)",
        "ENERGY_TRANSITION": et,
        "EV": f"its scope names ICE powertrains, auto parts suppliers and fuel retail, not an asset manager, and the {kind} does not use "
              "the words 'electric vehicle' (asserted)",
        "CRYPTO": f"its scope names payments networks, banks, exchanges and remittance, not an asset manager, and the {kind} does not use "
                  "the words 'crypto', 'bitcoin', 'blockchain' or 'digital asset' (asserted)",
    }
    assert set(reads) == set(ALL_THEMES)
    return [mk, var, guid], cyc, reads, guid


# ── the 10-Ks: FY2017, FY2018, FY2019 (Item 6) and FY2020 (no Item 6: the statement of operations) ──────────────────────────────
TENK = [("KK8", "0001404912-18-000005", "10-K__kkr-2017123110xk.rows.txt", 2017),
        ("KK9", "0001404912-19-000006", "10-K__kkr-2018123110xk.rows.txt", 2018),
        ("KK24", "0001404912-20-000006", "10-K__kkr-2019123110xk.rows.txt", 2019),
        ("KK25", "0001404912-21-000008", "10-K__kkr-20201231.rows.txt", 2020)]
NAME = {2017: "KKR & Co. L.P.", 2018: "KKR & Co. Inc.", 2019: "KKR & Co. Inc.", 2020: "KKR & Co. Inc."}
vintages = []
for sid, acc, fn, fy in TENK:
    p = path(acc, fn)
    kind = f"FY{fy} 10-K"
    L = lines(p)
    if fy <= 2019:
        i6 = [i for i, x in enumerate(L) if x.startswith("ITEM 6. SELECTED FINANCIAL DATA")][-1]
        stop = i6 + 40
        hdr = next(x for x in L[i6:stop] if re.match(r"^\d{4}(\(\d\))? \| \d{4}", x))
        years = [int(y[:4]) for y in hdr.split(" | ")]
        assert years == list(range(fy, fy - 5, -1)), (fy, years)
        where = f"Item 6, {fy - 4}-{fy}"
    else:      # the FY2020 10-K has no Item 6 table: the statement of operations' three years
        assert not any(x.startswith("ITEM 6. SELECTED FINANCIAL DATA |") or re.match(r"^\d{4} \| \d{4} \| \d{4} \| \d{4} \| \d{4}$", x)
                       for x in L[:2690]), "the FY2020 10-K prints a five-year table"
        i6 = line_at(p, "CONSOLIDATED STATEMENTS OF OPERATIONS", 2600)
        stop = i6 + 45
        assert L[i6 + 2] == "For the Years Ended December 31," and L[i6 + 3] == "2020 | 2019 | 2018", L[i6:i6 + 5]
        years = [2020, 2019, 2018]
        where = "the statement of operations, 2018-2020 (no Item 6 table)"
    n = len(years)
    rlab = "Fees and Other" if fy == 2017 else "Total Revenues"
    _, _, rev = row(p, rlab, i6, stop, cols=n)
    nlab = {2017: "Net Income (Loss) Attributable to KKR & Co. L.P. Common Unitholders",
            2018: "Net Income (Loss) Attributable to KKR & Co. Inc. Class A Common Stockholders",
            2019: "Net Income (Loss) Attributable to KKR & Co. Inc. Class A Common Stockholders",
            2020: "Net Income (Loss) Attributable to KKR & Co. Inc. Common Stockholders"}[fy]
    _, _, ni = row(p, nlab, i6, stop, cols=n)
    j = next(k for k in range(i6, stop) if re.search(r"Per (Common Unit|Share of (Class A )?Common Stock)$", L[k].replace("toKKR", "to KKR")))
    _, _, eps = row(p, "Diluted", j, j + 4, cols=n)
    k = next(m for m in range(j, stop) if re.match(r"Weighted Average (Common Units|Shares of (Class A )?Common Stock) Outstanding", L[m]))
    fix = {"506,288.971": "506,288,971"} if fy == 2019 else None     # FY2019 10-K Item 6 prints 2017's units with a decimal point
    _, _, du = row(p, "Diluted", k, k + 4, cols=n, fix=fix)
    if fy == 2019:
        assert "506,288.971" in L[k + 2], L[k + 2]
    per = {}
    for m, y in enumerate(years):
        per[str(y)] = {"revenue_k": rev[m], "ni_k": ni[m], "eps_gaap": eps[m], "diluted_units_m": round(du[m] / 1e6, 6)}
    prev = (facts["history_vintages"] + vintages)[-1]
    for y, q in prev["periods"].items():
        if int(y) >= 2010 and y not in per:
            per[y] = dict(q, carried_from=q.get("carried_from", prev["source"]))
    per = {y: per[y] for y in sorted(per, key=int, reverse=True)}
    source(sid, acc, p, f"{NAME[fy]} annual report on Form 10-K for fiscal {fy}",
           f"{where} ({rlab.lower()}, net income attributable to the common {'unitholders' if fy == 2017 else 'stockholders'}, diluted "
           f"earnings per common {'unit' if fy == 2017 else 'share'} and the diluted weighted average); the risk factors; the theme readings")
    dq, cyc, reads, guid = vintage_words(p, kind)
    unit = "common unit" if fy == 2017 else ("share of Class A common stock" if fy <= 2019 else "share of common stock")
    v = {"source": sid, "published": SOURCES[sid]["published"], "kind": kind, "fy_label": f"FY{fy % 100:02d}", "periods": per,
         "eps_basis": (f"GAAP diluted net income attributable to {NAME[fy]} " + ("common unitholders" if fy == 2017 else
                       "Class A common stockholders" if fy <= 2019 else "common stockholders") + f" per {unit}"
                       + ("" if fy == 2017 else "; the common units converted one for one into Class A common stock on 2018-07-01, so the "
                          "earlier years' figures per common unit continue the series")
                       + (" (after the Series A, B and, from 2020, Series C preferred dividends)" if fy == 2020 else
                          " (after the Series A and Series B preferred distributions or dividends)")),
         "revenue_note": (("fees and other, the first line of the statement of operations (Item 6, 2013-2017, the earlier years from the "
                           "vintage that last printed them; from 2016 after the deconsolidation of most investment funds)") if fy == 2017 else
                          (f"total revenues, the first line of {where} (fees and other plus capital allocation-based income, the "
                           "presentation of 2018, the 2016-2017 years as this 10-K recasts them; the earlier years as first published"
                           + (" and from the vintage that last printed them" if any("carried_from" in q for q in per.values()) else "")
                           + ")")),
         "shares_note": ("diluted weighted average common units (the KKR Holdings units are excluded)" if fy == 2017 else
                         "diluted weighted average shares of Class A common stock, earlier years' common units (the KKR Holdings units "
                         "are excluded)" if fy <= 2019 else
                         "diluted weighted average shares of common stock, earlier years' Class A shares and common units (the KKR "
                         "Holdings units are excluded)"),
         "durability_quotes": dq, "no_cyclical": cyc, "theme_reads": reads, "no_guide_quote": guid}
    if fy == 2019:
        v["typo"] = "Item 6 prints 2017's diluted units as '506,288.971', read as 506,288,971 (the FY2018 10-K's figure)"
    vintages.append(v)
assert vintages[1]["periods"]["2017"]["diluted_units_m"] == vintages[2]["periods"]["2017"]["diluted_units_m"] == 506.288971
assert [v["periods"][str(2017 + i)]["eps_gaap"] for i, v in enumerate(vintages)] == [1.95, 2.06, 3.54, 3.37]


# ── the earnings releases ─────────────────────────────────────────────────────────────────────────────────────────────────────
REL = [("Q4 2017", "0001404912-18-000003"), ("Q1 2018", "0001404912-18-000007"), ("Q2 2018", "0001404912-18-000013"),
       ("Q3 2018", "0001404912-18-000019"), ("Q4 2018", "0001404912-19-000004"), ("Q1 2019", "0001404912-19-000008"),
       ("Q2 2019", "0001404912-19-000019"), ("Q3 2019", "0001404912-19-000026"), ("Q4 2019", "0001404912-20-000003"),
       ("Q1 2020", "0001404912-20-000009"), ("Q2 2020", "0001404912-20-000014"), ("Q3 2020", "0001404912-20-000021"),
       ("Q4 2020", "0001404912-21-000005"), ("Q1 2021", "0001140361-21-015625"), ("Q2 2021", "0001404912-21-000025"),
       ("Q3 2021", "0001404912-21-000033")]
SEG_TABLE = ("TOTAL REPORTABLE SEGMENTS (UNAUDITED)", "SEGMENT RESULTS AND OTHER SELECTED FINANCIAL INFORMATION (UNAUDITED)",
             "OPERATING REVENUES, OPERATING EXPENSES AND AFTER-TAX DISTRIBUTABLE EARNINGS (UNAUDITED)",
             "DISTRIBUTABLE REVENUES, DISTRIBUTABLE EXPENSES AND AFTER-TAX DISTRIBUTABLE EARNINGS (UNAUDITED)")
SFEES = ["Total Management, Monitoring and Transaction Fees, Net", "Total Fees and Other, Net"]
SEG_HEADS = [("PRIVATE MARKETS", "Private Markets"), ("PUBLIC MARKETS", "Public Markets"), ("CAPITAL MARKETS", "Capital Markets"),
             ("PRINCIPAL ACTIVITIES", "Principal Activities")]
MON = {3: "March 31", 6: "June 30", 9: "September 30", 12: "December 31"}
WORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
NLABS = ["Net Income (Loss) Attributable to KKR & Co. L.P. Common Unitholders",
         "Net Income (Loss) Attributable to KKR & Co. Inc. Class A Common Stockholders",
         "Net Income (Loss) Attributable to KKR & Co. Inc. Common Stockholders"]
prints, dividends, IMAGE_CHECKS = [], [], []
old_prints = {(p["q"], p["fy"]): p for p in facts["prints"]}


def table_release(qtr, p):
    """A release with tables (Q4 2017 to Q4 2020): the GAAP statement of operations and the first segment table, by label."""
    q, fy = int(qtr[1]), int(qtr[-4:])
    L = lines(p)
    i0 = next(i for i, x in enumerate(L) if "CONSOLIDATED STATEMENTS OF OPERATIONS" in x and "SELECTED" not in x)
    gh = next(x for x in L[i0:i0 + 6] if re.match(r"^[A-Z][a-z]+ \d\d?, \d{4} \|", x))
    gcols = [c.strip() for c in gh.split("|")]
    end = f"{MON[3 * q]}, {fy}"
    assert gcols[0] == end and gcols[1] == f"{MON[3 * q]}, {fy - 1}", (qtr, gcols)
    stop0 = next(i for i in range(i0, len(L)) if re.match(r"Weighted Average (Common Units|Shares of)", L[i])) + 4
    _, flab, fees = row(p, "Fees and Other", i0, stop0)
    nlab = next(lab for lab in NLABS if has_row(p, lab, i0, stop0))
    _, _, ni = row(p, nlab, i0, stop0)
    i = next(k for k in range(i0, stop0) if re.match(r"Net Income \(Loss\) Attributable to KKR & Co\. (L\.P\.|Inc\.) Per (Common Unit|Share of "
                                                     r"(Class A )?Common Stock)", L[k]))
    _, _, eps = row(p, "Diluted", i, i + 4, prefix=True)
    j = next(k for k in range(i, stop0) if L[k].startswith("Weighted Average"))
    _, _, du = row(p, "Diluted", j, j + 4, prefix=True)
    assert len(fees) == len(ni) == len(eps) == len(du) == (2 if q == 1 else 4), (qtr, fees, eps)
    s = next(k for k, x in enumerate(L) if any(x.startswith(t) for t in SEG_TABLE) and k > stop0)
    hk = next(k for k in range(s, s + 6) if L[k].startswith("Quarter Ended"))
    sh = [c.strip() for c in L[hk + 1].split("|")]
    assert sh[0] == end and sh[2] == f"{MON[3 * q]}, {fy - 1}", (qtr, sh)
    s_end = next(k for k in range(hk + 2, len(L)) if L[k].startswith(("SCHEDULE OF", "SEGMENT BALANCE SHEET")))
    _, slab, tf = row(p, SFEES, s, s_end)
    _, _, fre = row(p, "Fee Related Earnings", s, s_end, prefix=True)
    _, _, au = row(p, "Assets Under Management", s, s_end)
    _, _, fp = row(p, "Fee Paying Assets Under Management", s, s_end)
    ya = 2                                                     # segment tables: quarter, previous quarter, year-ago quarter, ...
    raw = {"fees_k": fees[0], "fees_prior_k": fees[1], "ni_k": ni[0], "ni_prior_k": ni[1], "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_units": du[0], "sfees_k": tf[0], "sfees_prior_k": tf[ya], "fre_k": fre[0], "fre_prior_k": fre[ya],
           "aum_k": au[0], "aum_prior_k": au[ya], "fpaum_k": fp[0], "fpaum_prior_k": fp[ya]}
    extra = {}
    if q == 4:
        segfees, k = [], s_end
        for head, nm in SEG_HEADS:
            k = next(m for m in range(k, len(L)) if L[m].startswith(head + " BUSINESS LINE") or re.match(re.escape(head) + r"( SEGMENTS?)?( \(UNAUDITED\))?$", L[m]))
            k2 = next(m for m in range(k + 1, len(L)) if L[m].startswith("Quarter Ended") and m > k + 1 or L[m].startswith(("Page ", "KKR")))
            lab = "Transaction Fees" if nm == "Capital Markets" and fy >= 2018 else SFEES
            if nm == "Principal Activities" and fy >= 2018:
                continue
            try:
                _, _, v = row(p, lab, k, k + 30)
            except AssertionError:      # a segment with no fees ('—' in every column: Principal Activities)
                assert nm == "Principal Activities", (qtr, nm)
                continue
            if v[3]:
                segfees.append([nm, v[3]])
        assert abs(sum(v for _, v in segfees) - tf[3]) < 1, (qtr, segfees, tf)
        hl = re.search(r"GAAP [Nn]et [Ii]ncome \([Ll]oss\) [Aa]ttributable to KKR[^|]*?full year ended December 31, \d{4}(, respectively)?\.", full(p)).group(0)
        extra = {"fy_eps": eps[2], "fy_rev_line": "Fees and Other" if fy == 2017 else "Total Revenues",
                 "fy_rev": fees[2] if fy == 2017 else row(p, "Total Revenues", i0, stop0)[2][2], "fy_ni": ni[2], "fy_du": du[2],
                 "segfees": segfees, "headline": quote(p, hl)}
    labels = {"fees": flab, "sfees": slab, "ni": nlab}
    return raw, labels, extra


def slide_release(qtr, p, acc):
    """A 2021 presentation (Q2, Q3 2021: a text layer, one line per slide; Q1 2021: images only, read below)."""
    q, fy = int(qtr[1]), int(qtr[-4:])
    L = lines(p)
    tag = f"{q}Q'{fy % 100}"
    ya = f"{q}Q'{(fy - 1) % 100}"
    gl = next(x for x in L if f"KKR’s {WORD[q]} Quarter {fy} GAAP Results (Unaudited)" in x and "Net Income - KKR Common Stockholders" in x)
    assert f"($ in thousands, except per share data) {ya} {tag} {ya} YTD {tag} YTD" in gl, qtr
    ni = seq(gl, "Net Income - KKR Common Stockholders", 4, skip_dash=True)
    eps = seq(gl, "Diluted $", 4)
    du = seq(gl, "Diluted", 4, after=gl.index("Weighted Average Shares of Common Stock Outstanding"))
    il = next(x for x in L if "GAAP Condensed Consolidated Income Statement (Unaudited)" in x and "Fees and Other" in x)
    assert f"($ in thousands) {ya} {tag} {ya} YTD {tag} YTD" in il, qtr
    fees = seq(il, "Fees and Other", 4)
    # the segment earnings slide (page 3): management fees, transaction and monitoring fees net, fee related earnings and, under
    # 'Additional Metrics', AUM and FPAUM, the year-ago column first
    sv = next(x for x in L if x.endswith(f"KKR’s {WORD[q]} Quarter {fy} Segment Earnings") and "Additional Metrics:" in x)
    assert f"($ in thousands, except per share data) {ya} {tag} {ya} YTD {tag} YTD" in sv, qtr
    mg = seq(sv, "Management Fees", 4)
    tm = seq(sv, "Transaction and Monitoring Fees, Net", 4)
    fre = seq(sv, "Fee Related Earnings", 4)
    sf = [mg[m] + tm[m] for m in range(4)]
    am = sv.index("Additional Metrics:")
    assert sv.index("Assets Under Management", am) < sv.index("Fee Paying Assets Under Management", am), qtr
    aum = seq(sv, "Assets Under Management", 4, after=am)
    fpaum = seq(sv, "Fee Paying Assets Under Management", 4, after=am)
    assert aum[1] == aum[3] and fpaum[1] == fpaum[3], (qtr, aum, fpaum)     # period-end balances: the quarter's equals the YTD's
    for x in (gl, il, sv):
        CHECK.setdefault(p, []).append(x)
    raw = {"fees_k": fees[1], "fees_prior_k": fees[0], "ni_k": ni[1], "ni_prior_k": ni[0], "eps_q": eps[1], "eps_q_prior": eps[0],
           "dil_units": du[1], "sfees_k": sf[1], "sfees_prior_k": sf[0], "fre_k": fre[1], "fre_prior_k": fre[0],
           "aum_k": aum[1], "aum_prior_k": aum[0], "fpaum_k": fpaum[1], "fpaum_prior_k": fpaum[0]}
    labels = {"fees": "Fees and Other", "sfees": "Management Fees plus Transaction and Monitoring Fees, Net (the Asset Management segment)",
              "ni": "Net Income Attributable to KKR & Co. Inc. Common Stockholders"}
    return raw, labels, {}


def decode_slide(acc, n):
    """Decode one uuencoded slide image of a submission into <dir>/kkr_q121_slides/ (returns its path and sha256)."""
    src = path(acc, f"GRAPHIC__*slide{n}.jpg")
    out = bytearray()
    for ln in open(src, "rb").read().split(b"\n"):
        if ln.startswith(b"begin") or ln.strip() in (b"end", b"`", b""):
            continue
        try:
            out += binascii.a2b_uu(ln)
        except binascii.Error:
            out += binascii.a2b_uu(ln[:(((ln[0] - 32) & 63) * 4 + 5) // 3])
    assert out[:3] == b"\xff\xd8\xff", (src, out[:4])
    d = os.path.join(SP, "kkr_q121_slides")
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, f"slide{n}.jpg")
    open(dst, "wb").write(bytes(out))
    return os.path.basename(src).split("__", 1)[1], hashlib.sha256(bytes(out)).hexdigest()


def q1_2021(p, acc):
    """The Q1 2021 presentation: its figures are in slide images with no text layer (the text layer holds slide titles only; asserted),
    read from the images by the session's model and each checked against the Q1 2021 10-Q (accepted 2021-05-10), which prints the same
    figures; the AUM and FPAUM rollforwards' twelve-month beginning balances (the year-ago figures) against the Q1 2020 release's."""
    for w in ("493,311", "1,644,245", "363,767", "367,453"):
        assert w not in full(p), w                     # no figure in the text layer
    titles = ["GAAP Condensed Consolidated Income Statement (Unaudited)", "KKR’s First Quarter 2021 Segment Earnings – Detailed View",
              "Assets Under Management Rollforward", "Fee Paying Assets Under Management Rollforward"]
    for t in titles:
        quote(p, t)
    img = {
        "slide5": ("GAAP results, page 1", {"Net Income - KKR Common Stockholders": (-1288865, 1644245),
                                             "Diluted EPS": (-2.31, 2.68), "Diluted weighted average shares": (559149821, 620888491)}),
        "slide30": ("GAAP Condensed Consolidated Income Statement, page 26", {"Fees and Other": (380572, 493311)}),
        "slide36": ("Segment Earnings – Detailed View, page 32", {"Management Fees": (336074, 439740), "Transaction Fees": (98420, 165797),
                                                                "Monitoring Fees": (31149, 35388), "Fee Credits": (-50141, -65508),
                                                                "Fee Related Earnings": (257782, 363767)}),
        "slide21": ("Assets Under Management Rollforward, page 17", {"Ending Balance (Total, $ in millions)": (None, 367453),
                                                                    "Twelve months: Beginning Balance (Total)": (207077, None)}),
        "slide22": ("Fee Paying Assets Under Management Rollforward, page 18",
                    {"Ending Balance (Total, $ in millions)": (None, 288441), "Twelve months: Beginning Balance (Total)": (159056, None)}),
        "slide28": ("Dividends, page 24", {"common stock dividend per share": (None, 0.145)}),
    }
    files = {}
    for k in img:
        name, sha = decode_slide(acc, k[5:])
        files[k] = {"file": name, "sha256": sha, "page": img[k][0]}
    # the check against the 10-Q (dated 2021-05-11; a check only: the print is dated by the release)
    tq = path("0001404912-21-000019", "10-Q__*.rows.txt")
    chk = [("Fees and Other | 493,311 | 380,572", None),
           ("Net Income (Loss) Attributable to KKR & Co. Inc. Common Stockholders | 1,644,245 | (1,288,865)", None),
           ("Fee Related Earnings | 363,767 | 257,782", None), ("Management Fees | 439,740 | 336,074", None),
           ("Transaction and Monitoring Fees, Net | 135,677 | 79,428", None),
           ("Assets Under Management | 367,453,400 | 251,679,200", None),
           ("Fee Paying Assets Under Management | 288,440,500 | 186,217,000", None)]
    for s, _ in chk:
        hit = next(x for x in lines(tq) if x == s or x.startswith(s + " | "))     # the 10-Q's tables may add a change column
        CHECK.setdefault(tq, []).append(hit)
    m = re.search(r"Diluted \| 2\.68 \| \(2\.31\)", full(tq))
    assert m, "the 10-Q's diluted EPS"
    CHECK.setdefault(tq, []).append(m.group(0))
    assert re.search(r"Diluted \| 620,888,491 \| 559,149,821", full(tq))
    CHECK.setdefault(tq, []).append("Diluted | 620,888,491 | 559,149,821")
    assert 165797 + 35388 - 65508 == 135677 and 98420 + 31149 - 50141 == 79428
    # the year-ago balances against the Q1 2020 release (thousands, rounded to millions in the slides)
    q120 = next(x for x in prints if x["quarter"] == "Q1 2020")
    assert round(q120["raw"]["aum_k"] / 1000) == 207077 and round(q120["raw"]["fpaum_k"] / 1000) == 159056
    raw = {"fees_k": 493311.0, "fees_prior_k": 380572.0, "ni_k": 1644245.0, "ni_prior_k": -1288865.0, "eps_q": 2.68, "eps_q_prior": -2.31,
           "dil_units": 620888491.0, "sfees_k": 439740.0 + 165797 + 35388 - 65508, "sfees_prior_k": 336074.0 + 98420 + 31149 - 50141,
           "fre_k": 363767.0, "fre_prior_k": 257782.0, "aum_k": 367453000.0, "aum_prior_k": 207077000.0, "fpaum_k": 288441000.0,
           "fpaum_prior_k": 159056000.0}
    SOURCES["KK76"] = {"published": "2021-05-11", "filed": "2021-05-10 16:44 ET (after the close)", "accession": "0001404912-21-000019",
                       "title": "KKR & Co. Inc. quarterly report on Form 10-Q for the quarter ended March 31, 2021",
                       "url": url("0001404912-21-000019", tq),
                       "supports": "a check of the Q1 2021 release's figures, read from its slide images (not a source of any model)"}
    assert published("0001404912-21-000019")[0] == "2021-05-11"
    labels = {"fees": "Fees and Other", "sfees": "Management Fees plus Transaction and Monitoring Fees, Net (the Asset Management segment)",
              "ni": "Net Income - KKR Common Stockholders"}
    note = ("the release's figures are in slide images with no text layer, read from the images ("
            + "; ".join(v["page"] for v in files.values())
            + "; the year-ago AUM and FPAUM are the twelve-month rollforwards' beginning balances)")
    IMAGE_CHECKS.append({"published": "2021-05-11", "source": "KK76", "print": "Q1 2021",
                         "why": ("each figure the Q1 2021 print reads from the release's slide images checked against this 10-Q, which "
                                 "prints the same figures, and the year-ago AUM and FPAUM against the Q1 2020 release's; a check by the "
                                 "generator only, dated by the 10-Q and never read by a model")})
    return raw, labels, {"figures_check": {"note": note, "slides": files, "figures": {k: v[1] for k, v in img.items()}}}


for n, (qtr, acc) in enumerate(REL):
    sid = f"KK{60 + n}"
    p = path(acc, "EX-99.1__*.rows.txt")
    q, fy = int(qtr[1]), int(qtr[-4:])
    name = "KKR & Co. L.P." if (fy, q) <= (2018, 1) else "KKR & Co. Inc."
    day = source(sid, acc, p, f"{name} {qtr} earnings release (Form 8-K, Item 2.02, Exhibit 99.1)",
                 "the GAAP statement of operations (fees and other, net income attributable to the common unitholders or stockholders, "
                 "diluted earnings per common unit or share and the diluted weighted average); the segment fees, fee related earnings, AUM "
                 "and FPAUM; the dividend or distribution declared")
    if fy == 2021 and q == 1:
        raw, labels, extra = q1_2021(p, acc)
    elif fy == 2021:
        raw, labels, extra = slide_release(qtr, p, acc)
    else:
        raw, labels, extra = table_release(qtr, p)
    frem, frem_prior = raw["fre_k"] / raw["sfees_k"] * 100, raw["fre_prior_k"] / raw["sfees_prior_k"] * 100
    fre_g = (raw["fre_k"] - raw["fre_prior_k"]) / abs(raw["fre_prior_k"]) * 100
    unit = "common unit" if "L.P." in labels["ni"] else ("share of Class A common stock" if "Class A" in labels["ni"] else
                                                         "share of common stock")
    pr = {"quarter": qtr, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": SOURCES[sid]["filed"],
          "raw": raw, "fees_b": round(raw["fees_k"] / 1e6, 4), "fees_pct": pct(raw["fees_prior_k"], raw["fees_k"]),
          "aum_b": round(raw["aum_k"] / 1e6, 4), "aum_pct": pct(raw["aum_prior_k"], raw["aum_k"]),
          "fpaum_pct": pct(raw["fpaum_prior_k"], raw["fpaum_k"]), "fre_pct": round(round(fre_g, 2), 1),
          "fre_margin": round(frem, 2), "fre_margin_bp": round((frem - frem_prior) * 100, 1),
          "eps_basis": (f"GAAP diluted net income attributable to {name} "
                        + ("common unitholders" if unit == "common unit" else "Class A common stockholders" if "Class A" in unit else
                           "common stockholders") + f" per {unit} (after the preferred " + ("distributions)" if unit == "common unit"
                                                                                            else "dividends)")),
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} earnings release",
          "labels": labels}
    for k in ("figures_check",):
        if k in extra:
            pr[k] = extra[k]
    if fy >= 2021:     # Global Atlantic (completed 2021-02-01) in the figures as published: the release's own note
        gm = re.search(r"(KKR’s \dQ’21 results|Results for the [a-z]+ months ended [A-Z][a-z]+ \d\d?, 2021) only include the results of Global "
                       r"Atlantic for the [a-z]+ months beginning on February 1, 2021",
                       full(p))
        pr["basis_note"] = quote(p, gm.group(0))
    yo = old_prints.get((q, fy - 1)) or next((x for x in prints if (x["q"], x["fy"]) == (q, fy - 1)), None)
    if yo:
        names = [("fees", "GAAP fees"), ("ni", "net income"), ("sfees", "segment fees"), ("fre", "fee related earnings"),
                 ("aum", "AUM"), ("fpaum", "FPAUM")]
        rc = [nm for k, nm in names if abs(raw[f"{k}_prior_k"] - yo["raw"][f"{k}_k"]) > (500 if k not in ("aum", "fpaum") or
                                                                                          "figures_check" not in extra else 1000)]
        if rc:
            pr["recast"] = rc
    if q == 4:
        pr["fy_actual"] = {"fy": fy, "eps_gaap": extra["fy_eps"], "revenue_k": extra["fy_rev"], "ni_k": extra["fy_ni"],
                           "diluted_units_m": round(extra["fy_du"] / 1e6, 6), "revenue_line": extra["fy_rev_line"],
                           "segment_fees": extra["segfees"], "headline": extra["headline"]}
    prints.append(pr)
    # the dividend or distribution declared in the release
    if fy == 2021 and q == 1:
        dq = "A dividend of $0.145 per share of common stock has been declared for the first quarter of 2021, which will be paid on June 1, " \
             "2021 to holders of record of common stock as of the close of business on May 17, 2021."
        amt, kind_ = 0.145, "dividend"
        d = {"published": day, "source": sid, "per_unit_q": amt, "quote": dq, "kind": kind_,
             "read_from": "the Dividends slide image (page 24; no text layer), as the Q1 2021 10-Q states the same declaration"}
        tq = path("0001404912-21-000019", "10-Q__*.rows.txt")
        assert "$0.145 per share of common stock" in full(tq)
    else:
        m = re.search(r"A (dividend|distribution) of \$([0-9.]+) per (common unit|share of Class A [Cc]ommon [Ss]tock|share of common "
                      r"stock)[^.]*\.", full(p))
        dq = quote(p, m.group(0))
        amt, kind_ = float(m.group(2)), m.group(1)
        d = {"published": day, "source": sid, "per_unit_q": amt, "quote": dq, "kind": kind_}
        pol = re.search(r"Under KKR's current (distribution|dividend) policy, KKR (intends|expects)[^.]*\.( Following conversion[^.]*\.)?",
                        full(p).replace("$0.50", "$0§50").replace("$0.125", "$0§125").replace("$0.17", "$0§17"))
        if pol:
            d["policy"] = quote(p, pol.group(0).replace("§", "."))
    dividends.append(d)

# the one-off items the Q4 releases list: each far under half of the year's net income (the AAPL FY2002 test and its mirror)
OOT = {
    2017: ("For the quarter and year ended December 31, 2017, the provision for income tax includes approximately $98 million of income "
           "tax expense related to the TCJA.", 98.0, "the TCJA's approximately $98 million of income tax expense (consolidated, before the "
           "noncontrolling interests)"),
    2018: ("On the date of the Conversion, we recorded an estimated net tax benefit and estimated net deferred tax asset of $257.1 million "
           "relating to this partial step-up in tax basis.", 257.1, "the Conversion's $257.1 million estimated net tax benefit (and its "
           "non-recurring costs, a charge)"),
    2019: ("For the year ended December 31, 2019, represents a non-recurring $22.8 million make-whole premium associated with KKR’s "
           "refinancing of its 2020 Senior Notes.", 22.8, "the $22.8 million make-whole premium"),
    2020: ("Represents a $88.3 million non-recurring impairment charge taken on one of our equity method investments during the year ended "
           "December 31, 2020", 88.3, "the $88.3 million impairment charge on an equity method investment"),
}
for pr in prints:
    a = pr.get("fy_actual")
    if not a:
        continue
    qs, item, what = OOT[a["fy"]]
    p = path(pr["source"] and REL[int(pr["source"][2:]) - 60][1], "EX-99.1__*.rows.txt")
    quote(p, qs)
    ni_m = round(a["ni_k"] / 1000, 1)
    assert item < 0.5 * abs(ni_m - item) and item < 0.5 * ni_m
    a["one_off_test"] = {"quote": qs, "item_m": item, "ni_m": ni_m,
                         "why": (f"{what} is {round(item / ni_m * 100)}% of the year's ${ni_m:,.1f} million net income attributable to the "
                                 "common " + ("unitholders" if a["fy"] == 2017 else "stockholders") + ": under the AAPL FY2002 test "
                                 f"and its mirror, so FY{a['fy']} is kept at GAAP")}

EPS_Q4 = [p["fy_actual"]["eps_gaap"] for p in prints if p.get("fy_actual")]
assert EPS_Q4 == [1.95, 2.06, 3.54, 3.37], EPS_Q4
# each Q4 release's year equals the 10-K that follows
for pr, v in zip([p for p in prints if p.get("fy_actual")], vintages):
    a, y = pr["fy_actual"], v["periods"][str(pr["fy_actual"]["fy"])]
    assert (a["eps_gaap"], a["revenue_k"], a["ni_k"], a["diluted_units_m"]) == (y["eps_gaap"], y["revenue_k"], y["ni_k"],
                                                                                y["diluted_units_m"]), (pr["quarter"], a, y)
assert [d["per_unit_q"] for d in dividends] == [0.17, 0.17, 0.17, 0.125, 0.125, 0.125, 0.125, 0.125, 0.125, 0.135, 0.135, 0.135, 0.135,
                                                0.145, 0.145, 0.145], [d["per_unit_q"] for d in dividends]

# ── the conversion: a successor registrant (Rule 12g-3(a)), one share of Class A common stock for each common unit ───────────────────
CV = "0001140361-18-030821"
pcv = path(CV, "8-K__*.rows.txt")
source("KK77", CV, pcv, "KKR & Co. Inc. current report on Form 8-K of 2018-07-02 (Items 3.01, 3.03, 5.02, 5.03, 8.01: the Conversion)",
       "the conversion of KKR & Co. L.P. into KKR & Co. Inc. effective 2018-07-01; each common unit converted into one share of Class A "
       "common stock; the successor registrant")
assert SOURCES["KK77"]["published"] == "2018-07-02"
successor_issuers = [{
    "published": SOURCES["KK77"]["published"], "source": "KK77", "effective": "2018-07-01", "company": "KKR & Co. Inc.",
    "exchange": "NYSE", "symbol": "KKR",
    "quote": sentence(pcv, "In accordance with Rule 12g-3(a) under the Securities Exchange Act of 1934"),
    "conversion_quote": quote(pcv, "each Partnership common unit (“Common Unit”) outstanding immediately prior to the Effective Time will be "
                                   "converted into one issued and outstanding, fully paid and nonassessable share of Class A common stock, "
                                   "$0.01 par value per share, of the Corporation (“Class A Common Stock”)"),
    "name_quote": quote(pcv, "the completion of its conversion (the “Conversion”) from a Delaware limited partnership named KKR & Co. L.P. "
                             "(the “Partnership”) to a Delaware corporation named KKR & Co. Inc. (the “Corporation”) effective at 12:01 a.m. "
                             "(Eastern Time) on July 1, 2018"),
    "note": ("a statutory conversion of the same registrant (CIK 1404912, file number 001-34820, NYSE: KKR), one share for each unit, so "
             "the price series, the per-share history and the filings carry on unchanged (the MNST 2015 successor issuer encoding, text "
             "only); Yahoo records no factor")}]
company_names = [{"published": SOURCES["KK77"]["published"], "source": "KK77", "effective": "2018-07-01", "company": "KKR & Co. Inc.",
                  "quote": successor_issuers[0]["name_quote"],
                  "note": "the name from the 8-K's publication (the SPGI, NEE, META and MNST encoding); later vintages carry it"}]

# ── the repurchase program's available amount ─────────────────────────────────────────────────────────────────────────────────
BB = "0001404912-21-000042"
pbb = path(BB, "8-K__*.rows.txt")
source("KK78", BB, pbb, "KKR & Co. Inc. current report on Form 8-K of 2021-12-27 (Item 8.01)",
       "the increase of the available amount under the repurchase program to $500 million")
rel_p = lambda qtr: path(dict(REL)[qtr], "EX-99.1__*.rows.txt")
src_of = lambda qtr: f"KK{60 + [r[0] for r in REL].index(qtr)}"
buyback_programs = [
    {"published": SOURCES[src_of("Q1 2018")]["published"], "source": src_of("Q1 2018"), "available_m": 500,
     "quote": sentence(rel_p("Q1 2018"), "On May 3, 2018, KKR increased the available amount under its repurchase program to $500 million")},
    {"published": SOURCES[src_of("Q1 2019")]["published"], "source": src_of("Q1 2019"), "available_m": 500,
     "quote": sentence(rel_p("Q1 2019"), "KKR's board of directors approved an increase to the available amount under our repurchase program to $500 million")},
    {"published": SOURCES[src_of("Q1 2020")]["published"], "source": src_of("Q1 2020"), "available_m": 500,
     "quote": sentence(rel_p("Q1 2020"), "Effective May 6, 2020, KKR increased the total available amount under its repurchase program to $500 million")},
    {"published": SOURCES["KK78"]["published"], "source": "KK78", "available_m": 500,
     "quote": sentence(pbb, "today increased the available amount under its repurchase program to $500 million")}]

# ── the non-earnings 8-Ks ──────────────────────────────────────────────────────────────────────────────────────────────────────
ADDS = [("0001140361-18-011725", "leadership appointments (Items 5.02, 7.01): no figure"),
        ("0001140361-18-013493", "a senior notes offering (Item 7.01): debt, no revenue, EPS or margin figure"),
        ("0001140361-18-014801", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-18-030502", "a credit agreement amendment (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-18-030821", "the completion of the Conversion (Items 3.01, 3.03, 5.02, 5.03, 8.01): the successor registrant and the "
                                 "company's name (`successor_issuers`, `company_names`), no figure"),
        ("0001140361-18-030895", "the Conversion's capital stock, risk factors, pro forma information (unused, the pro forma rule) and tax "
                                 "considerations, and a reclassification between revenues and investment income of the FY2017 10-K "
                                 "for the general partner capital interest policy adopted 2018-01-01 (Item 8.01): no recast statements "
                                 "and no net income or EPS changed, so no vintage; each release's recast year-ago columns are read"),
        ("0001140361-18-031786", "the Conversion's effect on the KKR Holdings units (Item 7.01): no figure"),
        ("0001140361-18-031837", "an Investor Day presentation posted on the website (Item 7.01; not filed, unused) and the quarter's "
                                 "estimated realized carried interest, realized investment income and capital markets transaction fees: "
                                 "segment components of a quarter in progress, no revenue, EPS or margin guide"),
        ("0001140361-18-037973", "directors and the annual meeting (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-18-042883", "pro forma financial information of the Conversion (Item 8.01): unused (the pro forma rule)"),
        ("0001140361-18-044730", "a credit agreement and the special meeting (Items 1.01, 2.03, 5.07): no guided figure"),
        ("0001140361-19-002294", "leadership and the stockholder vote (Items 5.02, 5.07): no figure"),
        ("0001140361-19-006520", "a monetization activity update for the first quarter of 2019 (Items 2.02, 9.01): an estimate of gross "
                                 "realized carried interest and realized investment income on a segment basis, which the release says is "
                                 "not the quarter's total segment revenues: no print and no guide"),
        ("0001140361-19-006632", "a legal opinion for an offering (Item 9.01): no figure"),
        ("0001140361-19-009221", "a senior notes offering (Item 7.01): debt, no revenue, EPS or margin figure"),
        ("0001140361-19-009648", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-19-011117", "a monetization activity update for the second quarter of 2019 (Item 7.01): segment components, no print "
                                 "and no guide"),
        ("0001140361-19-011166", "a senior notes offering (Item 7.01): debt, no revenue, EPS or margin figure"),
        ("0001140361-19-011364", "directors and the annual meeting (Items 5.02, 5.07): no figure"),
        ("0001140361-19-011831", "a credit agreement amendment (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-19-012157", "the senior notes indenture and the redemption of the 6.375% senior notes (Items 1.01, 2.03, 8.01): debt"),
        ("0001140361-19-021253", "an unregistered issue of common stock (Item 3.02): reaches BASE through the diluted count"),
        ("0001140361-19-022292", "leadership appointments (Items 5.02, 7.01): no figure"),
        ("0001140361-20-000051", "compensation agreements (Item 1.01): no figure"),
        ("0001140361-20-003571", "a senior notes offering (Item 7.01): debt, no revenue, EPS or margin figure"),
        ("0001140361-20-004013", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-20-006575", "a credit agreement (Items 1.01, 1.02, 2.03): debt, no guided figure"),
        ("0001140361-20-008805", "a COVID-19 update before a debt offering (Items 2.02, 8.01): words on expected valuation declines and the "
                                 "quarter's cash, no quarter's results and no numeric guide"),
        ("0001140361-20-008844", "a senior notes offering (Item 7.01): debt, no revenue, EPS or margin figure"),
        ("0001140361-20-009099", "a virtual annual meeting and a credit agreement (Items 1.01, 1.02, 2.03, 8.01): no guided figure"),
        ("0001140361-20-009376", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-20-015828", "the agreement to acquire Global Atlantic Financial Group (Items 1.01, 7.01): a pending deal, text only "
                                 "until its completion"),
        ("0001140361-20-018003", "Global Atlantic's financial statements for an offering (Item 8.01): another company's, unused"),
        ("0001140361-20-018400", "the Series C mandatory convertible preferred stock issue (Items 1.01, 3.03, 5.03, 8.01): financing; its "
                                 "dividends come out of net income attributable to the common stockholders as published, its shares reach "
                                 "BASE through the diluted count"),
        ("0001140361-20-018689", "the pricing of the common and preferred stock offerings (Item 7.01): financing, no guided figure"),
        ("0001140361-20-019041", "the senior notes indenture (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-20-028162", "a director's appointment (Item 5.02): no figure"),
        ("0001140361-21-003114", "the completion of the Global Atlantic acquisition on 2021-02-01 (Items 2.01, 7.01, 8.01): Global Atlantic "
                                 "in the figures as published from its completion (an Insurance segment; its revenues are outside 'Fees "
                                 "and Other'); the AUM it adds is in the AUM as published"),
        ("0001140361-21-007320", "leadership and the annual meeting (Items 5.02, 5.07, 7.01): no figure"),
        ("0001404912-21-000014", "Global Atlantic's financial statements and the pro forma combined information (Items 2.01, 9.01): unused "
                                 "(the pro forma rule)"),
        ("0001140361-21-010279", "a subordinated notes offering (Item 8.01): debt, no guided figure"),
        ("0001140361-21-011062", "the subordinated notes indenture (Items 1.01, 2.03, 8.01): debt, no guided figure"),
        ("0001140361-21-012169", "a redemption notice for the Series A preferred stock (Item 7.01): financing, no figure"),
        ("0001140361-21-012513", "a redemption notice for the Series B preferred stock (Item 7.01): financing, no figure"),
        ("0001140361-21-012688", "a credit agreement (Items 1.01, 1.02, 2.03): debt, no guided figure"),
        ("0001140361-21-021225", "leadership and the annual meeting (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-21-022222", "directors and the annual meeting (Items 5.02, 5.07): no figure"),
        ("0001140361-21-033893", "leadership succession (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-21-034251", "the Reorganization Agreement with KKR Holdings and the founders (Items 1.01, 1.02, 3.02, 5.02, 5.07, 7.01): "
                                 "a pending reorganization, text only"),
        ("0001140361-21-040855", "Global Atlantic's notes offering (Items 1.01, 2.03, 7.01): debt, no guided figure"),
        ("0001404912-21-000040", "market-price-vested equity awards (Item 5.02): their stock price conditions are vesting terms, no guide"),
        ("0001404912-21-000042", "the repurchase program's available amount raised to $500 million (Item 8.01): `buyback_programs`")]
adds_nothing = []
for acc, why in ADDS:
    d, filed = published(acc)
    p = path(acc, "8-K*__*.rows.txt")
    for x in glob.glob(os.path.join(os.path.dirname(p), "*.rows.txt")):
        b = os.path.basename(x)
        if not b.startswith(("EX-4", "EX-10", "EX-2", "EX-3", "EX-1.", "EX-5", "EX-8", "EX-23", "XML", "EX-99.2", "EX-99.3", "EX-99.4")):
            assert "outlook" not in full(x).lower() or b.startswith("8-K"), (acc, b)
            assert not re.search(r"(earnings|revenue|EPS) guidance", full(x)), (acc, b)
    adds_nothing.append({"accession": acc, "published": d, "filed": filed, "url": url(acc, p), "why": why})
listed = {r[3] for r in FILINGS.values() if r[2] in ("8-K", "8-K/A") and START <= r[0] <= CUT}
assert listed == {a for _, a in REL} | {a for a, _ in ADDS}, sorted(listed ^ ({a for _, a in REL} | {a for a, _ in ADDS}))

# ── write: every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────────────────
facts["sources"] = SOURCES
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["dividends"] = facts["dividends"] + dividends
facts["adds_nothing"] = facts["adds_nothing"] + adds_nothing
facts["buyback_programs"] = facts["buyback_programs"] + buyback_programs
facts["company_names"] = facts["company_names"] + company_names
facts["successor_issuers"] = successor_issuers
facts["image_checks"] = IMAGE_CHECKS
for k, v in EARLIER.items():
    if k in ("sources", "history_vintages", "prints", "dividends", "adds_nothing", "buyback_programs", "company_names"):
        old = json.loads(v)
        new = facts[k]
        if isinstance(old, dict):
            assert all(json.dumps(new[x], sort_keys=True) == json.dumps(old[x], sort_keys=True) for x in old), k
        else:
            assert [json.dumps(x, sort_keys=True) for x in new[:len(old)]] == [json.dumps(x, sort_keys=True) for x in old], k
    else:
        assert json.dumps(facts[k], sort_keys=True) == v, k
for k in ("prints", "dividends", "history_vintages", "buyback_programs"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
ds = [x["published"] for x in adds_nothing]
assert ds == sorted(ds), "adds_nothing"
out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_kkr_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: +{len(vintages)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(adds_nothing)} adds-nothing 8-Ks, "
      f"+{len(buyback_programs)} repurchase programs; checklist {ck}: {sum(len(v) for v in CHECK.values())} strings")
for p in prints:
    print(f"  {p['quarter']} {p['published']} {p['release_time'][-18:]}: fees {p['fees_pct']:+.1f}% AUM {p['aum_pct']:+.1f}% FPAUM "
          f"{p['fpaum_pct']:+.1f}% FRE {p['fre_pct']:+.1f}% FREm {p['fre_margin_bp']:+.0f}bp EPSq {p['raw']['eps_q']}"
          + (f" FY{p['fy_actual']['fy']} ${p['fy_actual']['eps_gaap']}" if p.get('fy_actual') else "") + f" recast={p.get('recast')}")
