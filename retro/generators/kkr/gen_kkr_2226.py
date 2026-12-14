#!/usr/bin/env python3
"""Extend retro/facts/KKR.json with 2022-2026 (retro/README.md, "KKR 2022-2026"), from KKR's own filings. KKR's last range.

Reads the sheet gen_kkr.py, gen_kkr_1417.py and gen_kkr_1821.py wrote (the listing to 2021-12-31) and asserts every earlier fact unchanged
(the AWK, FANG, TRGP, PYPL and MRNA pattern), then appends, from the filings accepted from 2022-01-01 to 2026-12-11:
  - the FY2021-FY2025 10-K vintages: Item 6 is '[Reserved]', so each takes its statement of operations' three years (total revenues, net
    income attributable to KKR & Co. Inc. common stockholders, diluted earnings per share of common stock and the diluted weighted
    average shares) and carries the earlier years (`carried_from`), the ten fiscal years to the latest one (the "Adding dates" rule; the
    builder applies the same cut from 2022); each 10-K's own words for durability and every live theme (`theme_reads`, now nine themes);
  - the 20 earnings releases (Q4 2021 to Q3 2026) as prints, each a slide presentation whose text layer has one line per slide, read by
    label: the GAAP results slide (net income attributable to the common stockholders, diluted EPS and shares), the GAAP income statement
    slide ('Asset Management Fees and Other', from Q1 2024 'Asset Management and Strategic Holdings Fees and Other': the frozen BASE line),
    and the segment slide with the fee lines, fee related earnings, AUM and FPAUM (the page-3 segment earnings slide to Q4 2023, the
    'Asset Management Segment' slide from Q1 2024, when KKR reports three segments);
  - the dividends declared in them;
  - the successor issuer of the 2022-05-31 Reorganization (the 8-K12B: `successor_issuers`, text only), the repurchase program's changes
    (`buyback_programs`) and the non-earnings 8-Ks, each with the reason it adds nothing.

    python3 -I retro/generators/kkr/gen_kkr_2226.py --filings <dir> [--checklist <dir>/checklist_kkr_2226.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_kkr_2226.json

<dir> is an edgar.py folder with the filings (the same folder the earlier generators read, fetched to 2026-12-11):
    edgar.py index 1404912 <dir>
    edgar.py fetch 1404912 <dir> --from 2010-07-01 --to 2026-12-14 --forms 8-K 8-K/A 8-K12B 10-K
    edgar.py fetch 1404912 <dir> --from 2010-07-01 --to 2026-12-14 --forms 10-Q 424B3 --acc 0001047469-10-006275 0001404912-21-000019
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
START, CUT = "2022-01-01", "2026-12-11"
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
assert max(p["published"] for p in facts["prints"]) <= "2021-12-31", "the sheet already holds later prints"
assert len(facts["successor_issuers"]) == 1, "the sheet already holds the 2022-2026 batch"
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


FULL = {}


def full(p):
    if p not in FULL:
        FULL[p] = norm(" ".join(lines(p)))
    return FULL[p]


def quote(p, s):
    """Assert a string is in its own filing and add it to the checklist."""
    assert norm(s) in full(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def count(p, word):
    return full(p).lower().count(word.lower())


PROTECT = [("Co. Inc.", "Co§ Inc§"), ("Co. L.P.", "Co§ L§P§"), ("U.S.", "U§S§"), ("No.", "No§"), ("Inc.)", "Inc§)"), ("Inc.,", "Inc§,"),
           ("e.g.", "e§g§"), ("i.e.", "i§e§")]


def sent(p, phrase, n=0, start=None):
    """The n-th sentence of a filing containing a literal phrase (case-insensitive; found without a regex, so a large filing is
    cheap); 'Co. Inc.', 'U.S.' and decimals do not end a sentence; a page break ('Table of Contents') ends the quotation before it.
    `start` begins the quotation at that literal text inside the sentence. Asserted and put on the checklist."""
    t = full(p)
    pr = t
    for a, b in PROTECT:
        pr = pr.replace(a, b)
    pr = re.sub(r"(?<=\d)\.(?=\d)", "§", pr)
    lo = pr.lower()
    k, i = -1, -1
    for _ in range(n + 1):
        i = lo.find(phrase.lower().replace(".", "§") if False else phrase.lower(), i + 1)
        assert i >= 0, (p, phrase, n)
    s0 = max(pr.rfind(". ", 0, i), pr.rfind("• ", 0, i), pr.rfind("•", 0, i))
    s0 = 0 if s0 < 0 else s0 + (2 if pr[s0:s0 + 2] in (". ", "• ") else 1)
    e = pr.find(". ", i)
    e = len(pr) - 1 if e < 0 else e
    s = pr[s0:e + 1]
    m = re.search(r" \d+ Table of Contents ", s)
    if m:
        s = s[:m.start()].rstrip(",;")
    if start:
        s = s[s.lower().index(start.lower()):]
    s = s.replace("§", ".").lstrip("◦• ")
    return quote(p, s)


def span(p, start, end):
    """The filing's text from `start` through the first `end` after it (a quotation cut inside a long bullet list), asserted."""
    t = full(p)
    i = t.index(start)
    j = t.index(end, i) + len(end)
    return quote(p, t[i:j])


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


def squash(s):
    return re.sub(r"\(\d\)$|\([a-z]\)$", "", s.replace(" ", "").replace("$", "")).strip()


def row(p, labels, start=0, stop=None, cols=None):
    """The first row in [start, stop) whose first cell is one of `labels` and that carries figures, as numbers (on the checklist)."""
    labels = [labels] if isinstance(labels, str) else labels
    L = lines(p)
    for i in range(start, stop if stop is not None else len(L)):
        cells = [c.strip() for c in L[i].split("|")]
        hit = next((lab for lab in labels if squash(cells[0]) == squash(lab)), None)
        if hit and len(cells) > 1 and any(re.search(r"\d", c) for c in cells[1:]):
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(L[i])
            return i, hit, vals
    raise AssertionError((p, labels, start, stop))


NUMTOK = re.compile(r"\(\s*[\d,]+(?:\.\d+)?\s*\)|[\d,]*\d(?:\.\d+)?|—")


def seq(text, label, n, after=0, skip_dash=False):
    """The n figures that follow `label` in a slide's one-line text layer (from offset `after`): '$' signs dropped, '(x)' negative,
    '—' zero (dropped with skip_dash: the GAAP results slide runs a stray '$ —' into its net income row)."""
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
    assert START <= day <= "2026-12-14", (acc, day)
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
ALL_THEMES = ("OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")


def vintage_words(p, kind):
    """The durability words each vintage carries (its own market-conditions and variability risk factor sentences, and the
    no-guidance sentence where it has one; each 'cyclical' names something other than KKR's business) and the reading of every live
    theme on the 10-K's own words."""
    mk = sent(p, "Risks Related to Our Business Difficult market and economic conditions can", start="Difficult market")
    var = sent(p, "earnings are highly variable from quarter to quarter")
    guid = None
    if count(p, "do not intend to provide"):
        guid = sent(p, "do not intend to provide")
    # 'cyclical': the investment record's environments; the airline industry (aircraft leasing); core private equity companies
    cyc_uses = []
    if count(p, "despite the cyclical and sometimes challenging environments"):
        cyc_uses.append(("the environments of its investment record", quote(p, "despite the cyclical and sometimes challenging environments "
                                                                               "in which we have operated")))
    if count(p, "cyclical and competitive attributes of the airline industry"):
        cyc_uses.append(("the airline industry its aircraft leasing serves", quote(p, "contractual arrangements related to air craft leasing "
                                                                                     "are impacted by the cyclical and competitive "
                                                                                     "attributes of the airline industry")))
    if count(p, "less cyclical"):
        cyc_uses.append(("the companies its core private equity strategy buys", sent(p, "less cyclical")))
    assert count(p, "cyclical") == len(cyc_uses), (p, count(p, "cyclical"), cyc_uses)
    cyc = (f"the {kind} uses 'cyclical' {len(cyc_uses)} time{'s' if len(cyc_uses) > 1 else ''}, "
           + "; ".join(f"for {what} ('{q}')" for what, q in cyc_uses) + ", never for its own business (asserted)")
    reads = {}
    # OFFSHORE: 'offshore' only for offshore reinsurance (insurance regulation); 'outsourc' for services KKR or Global Atlantic buys
    off_q = []
    if count(p, "offshore"):
        off_q.append(sent(p, "offshore"))
    if count(p, "outsourc"):
        off_q.append(sent(p, "outsourc"))
    reads["OFFSHORE"] = ("its scope names IT services, consulting and outsourcing providers, not an asset manager; "
                         + (f"the {kind} uses 'offshore' or 'outsourc' only for reinsurance regulation or services KKR and Global Atlantic "
                            "buy (" + " ".join(f"'{q}'" for q in off_q) + ")" if off_q else
                            f"the {kind} does not use the words 'offshore' or 'outsourcing'") + " (asserted)")
    # CLOUD: from the FY2023 10-K 'cloud' only in a portfolio company's name (Cloudera, Inc.)
    if count(p, "cloud"):
        assert count(p, "cloud") == count(p, "Cloudera"), (p, "cloud")
        reads["CLOUD"] = (f"its scope names on-premise hardware, storage and data-center outsourcing, not an asset manager; the {kind} uses "
                          f"'cloud' only in a portfolio company's name ('{quote(p, 'Cloudera, Inc.')}'), asserted")
    else:
        reads["CLOUD"] = (f"its scope names on-premise hardware, storage and data-center outsourcing, not an asset manager, and the {kind} "
                          "does not use the word 'cloud' (asserted)")
    for w in ("e-commerce", "ecommerce", "online retail", "streaming", "cord-cutting", "electric vehicle", "GLP-1", "obesity",
              "weight loss", "bitcoin", "blockchain"):
        assert not count(p, w), (p, w)
    reads["ECOMMERCE"] = (f"its scope names physical retail and distribution, not an asset manager, and the {kind} does not use the words "
                          "'e-commerce' or 'online retail' (asserted)")
    reads["STREAMING"] = (f"its scope names linear TV networks and pay-TV bundles, not an asset manager, and the {kind} does not use the "
                          "words 'streaming' or 'cord-cutting' (asserted)")
    reads["EV"] = (f"its scope names ICE powertrains, auto parts suppliers and fuel retail, not an asset manager, and the {kind} does not "
                   "use the words 'electric vehicle' (asserted)")
    if count(p, "crypto"):
        cq = sent(p, "our business has only minimal crypto exposure")
        reads["CRYPTO"] = (f"its scope names payments networks, banks, exchanges and remittance, not an asset manager; the {kind} names "
                           f"crypto assets only as a market in which it has little exposure ('{cq}'), asserted")
    else:
        reads["CRYPTO"] = (f"its scope names payments networks, banks, exchanges and remittance, not an asset manager, and the {kind} does "
                           "not use the words 'crypto', 'bitcoin', 'blockchain' or 'digital asset' (asserted)")
    reads["GLP1"] = (f"its scope names snacks, beverages and sleep-apnea, diabetes and cardio devices, not an asset manager, and the {kind} "
                     "does not use the words 'GLP-1', 'obesity' or 'weight loss' (asserted)")
    # GENAI: the scope names software seats, IT services and BPO hours, professional information, search, education content and
    # mobility; an asset manager is none of them (the JPM, V, SCHW and AXP reading of a financial company), each 10-K's AI words quoted
    ai = []
    if count(p, "generative artificial intelligence tools by our competitors"):
        ai.append(span(p, "the use of generative artificial intelligence tools by our competitors", "including ours"))
    if count(p, "Artificial intelligence could increase") or count(p, "Artificial intelligence may increase"):
        ai.append(sent(p, "Artificial intelligence " + ("could" if count(p, "Artificial intelligence could increase") else "may")
                       + " increase competitive"))
    elif count(p, "regulation of the use of artificial intelligence"):
        ai.append(sent(p, "regulation of the use of artificial intelligence"))
    else:
        assert not count(p, "artificial intelligence"), p
    reads["GENAI"] = ("its scope names software seats, IT services and BPO hours, professional information, search, education content "
                      "and mobility, not an asset manager (the JPM, V, SCHW and AXP reading of a financial company); "
                      + (f"the {kind}'s AI words are a competitive, operational and regulatory risk it names for its own industry ("
                         + " ".join(f"'{q}'" for q in ai) + "), quoted, text only" if ai else
                         f"the {kind} does not use the words 'artificial intelligence' or 'generative AI' (asserted)"))
    # ENERGY_TRANSITION: in scope through the energy funds' and balance sheet's oil and natural gas properties
    props = sent(p, "oil and natural gas properties as well as investments in operating companies") if count(
        p, "oil and natural gas properties as well as investments in operating companies") else sent(
        p, "Energy focuses primarily on the acquisition, development and operation of oil and natural gas properties")
    et_watch = None
    if count(p, "climate transition risks"):
        tq = sent(p, "We and our investments also face climate transition risks", start="We and our investments")
        et_watch = tq
    elif count(p, "climate-related transition risks"):
        tq = span(p, "climate-related transition risks", "related to climate change and technology")
        et_watch = tq
    if et_watch:
        reads["ENERGY_TRANSITION"] = (f"in scope, as KKR's energy funds and balance sheet hold oil and natural gas properties ('{props}'); the "
                                      f"{kind} names the climate transition as a risk to its own investments ('{et_watch}'): on the watch "
                                      "list, company-acknowledged, no market read (the XOM, SO, KMI and LYB rule; text only, no factor)")
    else:
        ew = []
        if count(p, "energy transition"):
            ew.append(sent(p, "energy and energy transition", start=None))
        reads["ENERGY_TRANSITION"] = (f"in scope, as KKR's energy funds and balance sheet hold oil and natural gas properties ('{props}'), but "
                                      f"the {kind} names climate change only as a physical risk or a disclosure rule"
                                      + (f" and the energy transition only as a sector KKR invests in ('{ew[0]}')" if ew else "")
                                      + ", with no transition that strands the reserves (asserted: no 'transition risk' words), so it stays "
                                      "off the watch list (the MMM reading; text only)")
    assert set(reads) == set(ALL_THEMES)
    dq = [mk, var] + ([guid] if guid and guid != var else [])
    return dq, cyc, reads, guid, et_watch


# ── the 10-Ks: FY2021-FY2025 (Item 6 '[Reserved]': the statement of operations' three years) ─────────────────────────────────────
TENK = [("KK80", "0001404912-22-000004", 2021), ("KK81", "0001404912-23-000005", 2022), ("KK82", "0001404912-24-000005", 2023),
        ("KK83", "0001404912-25-000015", 2024), ("KK84", "0001404912-26-000007", 2025)]
vintages = []
for sid, acc, fy in TENK:
    p = path(acc, "10-K__*.rows.txt")
    kind = f"FY{fy} 10-K"
    L = lines(p)
    assert count(p, "[Reserved]") >= 1 and not any(x.startswith("ITEM 6. SELECTED FINANCIAL DATA") for x in L), (fy, "Item 6")
    i0 = next(i for i, x in enumerate(L) if x.endswith("CONSOLIDATED STATEMENTS OF OPERATIONS") and i > 2000)
    hdr = next(k for k in range(i0, i0 + 6) if re.match(r"^\d{4} \| \d{4} \| \d{4}$", L[k]))
    years = [int(y) for y in L[hdr].split(" | ")]
    assert years == [fy, fy - 1, fy - 2], (fy, years)
    stop = i0 + 90
    _, _, rev = row(p, "Total Revenues", i0, stop, cols=3)
    _, _, ni = row(p, "Net Income (Loss) Attributable to KKR & Co. Inc. Common Stockholders", i0, stop, cols=3)
    j = next(k for k in range(i0, stop) if L[k] == "Net Income (Loss) Attributable to KKR & Co. Inc. Per Share of Common Stock")
    _, _, eps = row(p, "Diluted", j, j + 4, cols=3)
    k = next(m for m in range(j, stop) if L[m] == "Weighted Average Shares of Common Stock Outstanding")
    _, _, du = row(p, "Diluted", k, k + 4, cols=3)
    per = {}
    for m, y in enumerate(years):
        per[str(y)] = {"revenue_k": rev[m], "ni_k": ni[m], "eps_gaap": eps[m], "diluted_units_m": round(du[m] / 1e6, 6)}
    prev = (facts["history_vintages"] + vintages)[-1]
    for y, q in prev["periods"].items():
        if int(y) > fy - 10 and y not in per:     # the ten fiscal years to the latest one
            per[y] = dict(q, carried_from=q.get("carried_from", prev["source"]))
    per = {y: per[y] for y in sorted(per, key=int, reverse=True)}
    assert sorted(map(int, per)) == list(range(fy - 9, fy + 1)), (fy, sorted(per))
    source(sid, acc, p, f"KKR & Co. Inc. annual report on Form 10-K for fiscal {fy}",
           f"the statement of operations, {fy - 2}-{fy} (Item 6 reserved: total revenues, net income attributable to the common "
           "stockholders, diluted earnings per share of common stock and the diluted weighted average shares); the risk factors; the "
           "theme readings")
    dq, cyc, reads, guid, et_watch = vintage_words(p, kind)
    v = {"source": sid, "published": SOURCES[sid]["published"], "kind": kind, "fy_label": f"FY{fy % 100:02d}", "periods": per,
         "eps_basis": ("GAAP diluted net income attributable to KKR & Co. Inc. common stockholders per share of common stock; the common "
                       "units converted one for one into Class A common stock on 2018-07-01, so the earlier years' figures per common unit "
                       "continue the series (after the preferred dividends" + ("; from 2022-05-31 on all the shares of the Reorganization, "
                       "the KKR Holdings units included, as published)" if fy >= 2022 else ")")),
         "revenue_note": (f"total revenues, the first line of the statement of operations, {fy - 2}-{fy} (Item 6 reserved; asset management "
                          "fees and other, capital allocation-based income and, from 2021, Global Atlantic's insurance revenues"
                          + (", 2021-2022 restated for the long-duration insurance accounting (LDTI) adopted 2023-01-01 with a transition "
                             "date of 2021-02-01" if fy == 2023 else "")
                          + "); the earlier years from the vintage that last printed them, the ten fiscal years to the latest one"),
         "shares_note": ("diluted weighted average shares of common stock, earlier years' Class A shares and common units (" + (
                         "to 2022-05-31 the KKR Holdings units are excluded; the Reorganization exchanged them for common stock)" if fy >= 2022
                         else "the KKR Holdings units are excluded)")),
         "durability_quotes": dq, "no_cyclical": cyc, "theme_reads": reads}
    if guid:
        v["no_guide_quote"] = guid
    else:
        v["no_guide_words"] = (f"the {kind} no longer carries the no-guidance sentence and no filing of the range guides revenue, EPS or a "
                               "margin in numbers (asserted: no 'do not intend to provide' words)")
    if et_watch:
        v["et_watch_quote"] = et_watch
    vintages.append(v)
assert [v["periods"][str(2021 + i)]["eps_gaap"] for i, v in enumerate(vintages)] == [7.31, -1.21, 4.09, 3.28, 2.34]
assert vintages[2]["periods"]["2021"]["eps_gaap"] == 7.42 and vintages[2]["periods"]["2022"]["eps_gaap"] == -0.79     # LDTI, as published


# ── the earnings releases ─────────────────────────────────────────────────────────────────────────────────────────────────────
REL = [("Q4 2021", "0001404912-22-000002"), ("Q1 2022", "0001404912-22-000007"), ("Q2 2022", "0001404912-22-000012"),
       ("Q3 2022", "0001404912-22-000017"), ("Q4 2022", "0001404912-23-000002"), ("Q1 2023", "0001404912-23-000011"),
       ("Q2 2023", "0001404912-23-000017"), ("Q3 2023", "0001404912-23-000022"), ("Q4 2023", "0001404912-24-000002"),
       ("Q1 2024", "0001404912-24-000008"), ("Q2 2024", "0001404912-24-000014"), ("Q3 2024", "0001404912-24-000022"),
       ("Q4 2024", "0001404912-25-000003"), ("Q1 2025", "0001404912-25-000019"), ("Q2 2025", "0001404912-25-000025"),
       ("Q3 2025", "0001404912-25-000040"), ("Q4 2025", "0001404912-26-000002"), ("Q1 2026", "0001404912-26-000011"),
       ("Q2 2026", "0001404912-26-000022"), ("Q3 2026", "0001404912-26-000030")]
prints, dividends = [], []
old_prints = {(p["q"], p["fy"]): p for p in facts["prints"]}
NLAB = re.compile(r"Net Income(?: \(Loss\))? - KKR Common Stockholders")
FLAB = re.compile(r"(?:Asset Management (?:and Strategic Holdings )?)?Fees and Other")


def slide_release(qtr, p):
    """A slide presentation (one line per slide): the GAAP results slide, the GAAP income statement slide and the segment slide with
    the fee lines, fee related earnings, AUM and FPAUM; the year-ago column comes first on each."""
    q, fy = int(qtr[1]), int(qtr[-4:])
    L = lines(p)
    tag, ya = f"{q}Q'{fy % 100}", f"{q}Q'{(fy - 1) % 100}"
    c34 = (f"FY'{(fy - 1) % 100} FY'{fy % 100}" if q == 4 else f"{ya} LTM {tag} LTM" if q == 1 else f"{ya} YTD {tag} YTD")
    gl = [x for x in L if "GAAP Results (Unaudited)" in x and NLAB.search(x)]
    assert len(gl) == 1, qtr
    gl = gl[0]
    assert re.search(rf"\(\$ in thousands, except (?:per )?share data\) {re.escape(ya)} {re.escape(tag)} {re.escape(c34)}", gl), qtr
    nlab = NLAB.search(gl).group(0)
    ni = seq(gl, nlab, 4, skip_dash=True)
    eps = seq(gl, "Diluted $", 4)
    du = seq(gl, "Diluted", 4, after=gl.index("Weighted Average Shares of Common Stock Outstanding"))
    trev = seq(gl, "Total Revenues", 4)
    il = [x for x in L if "GAAP Condensed Consolidated Income Statement (Unaudited)" in x and FLAB.search(x)]
    assert len(il) == 1, qtr
    il = il[0]
    assert f"($ in thousands) {ya} {tag} {c34}" in il, qtr
    flab = FLAB.search(il.split("Revenues", 1)[1]).group(0)
    fees = seq(il, flab, 4)
    sv = [x for x in L if "Management Fees" in x and "Fee Paying Assets Under Management" in x and "Fee Related Earnings" in x
          and "Transaction and Monitoring Fees, Net" in x]
    sv = sv[0]                     # the first: the page-3 segment earnings slide (to Q4 2023) or the Asset Management Segment slide
    seg_slide = ("the Asset Management Segment slide" if "Asset Management Segment ($ in thousands" in sv[:60] else
                 "the segment earnings slide")
    assert (seg_slide == "the Asset Management Segment slide") == ((fy, q) >= (2024, 1)), (qtr, sv[:80])
    assert f"{ya} {tag} {c34}" in sv, qtr
    mg = seq(sv, "Management Fees", 4)
    tm = seq(sv, "Transaction and Monitoring Fees, Net", 4)
    fre = seq(sv, "Fee Related Earnings", 4)
    sf = [mg[m] + tm[m] for m in range(4)]
    am = max(sv.find("Additional Financial Measures"), 0)
    aum = seq(sv, "Assets Under Management", 4, after=am)
    fpaum = seq(sv, "Fee Paying Assets Under Management", 4, after=am)
    assert aum[1] == aum[3] and fpaum[1] == fpaum[3] and aum[0] == aum[2], (qtr, aum, fpaum)    # period-end balances
    for x in (gl, il, sv):
        CHECK.setdefault(p, []).append(x)
    raw = {"fees_k": fees[1], "fees_prior_k": fees[0], "ni_k": ni[1], "ni_prior_k": ni[0], "eps_q": eps[1], "eps_q_prior": eps[0],
           "dil_units": du[1], "sfees_k": sf[1], "sfees_prior_k": sf[0], "fre_k": fre[1], "fre_prior_k": fre[0],
           "aum_k": aum[1], "aum_prior_k": aum[0], "fpaum_k": fpaum[1], "fpaum_prior_k": fpaum[0]}
    labels = {"fees": flab, "sfees": "Management Fees plus Transaction and Monitoring Fees, Net (" + (
        "the Asset Management segment slide" if seg_slide.endswith("Segment slide") else "the segment earnings slide") + ")",
        "ni": "Net Income (Loss) Attributable to KKR & Co. Inc. Common Stockholders"}
    extra = {}
    if q == 4:
        extra = {"fy_eps": eps[3], "fy_rev": trev[3], "fy_ni": ni[3], "fy_du": du[3],
                 "segfees": [["Management Fees", mg[3]], ["Transaction and Monitoring Fees, Net", tm[3]]],
                 "headline": span(p, "Net Income" + (" (Loss)" if count(p, "Net Income (Loss) Attributable to KKR & Co. Inc. Common Stockholders was") else "")
                                  + " Attributable to KKR & Co. Inc. Common Stockholders was", f"for the full year {fy}")}
    return raw, labels, extra


for n, (qtr, acc) in enumerate(REL):
    sid = f"KK{85 + n}"
    p = path(acc, "EX-99.1__*.rows.txt")
    q, fy = int(qtr[1]), int(qtr[-4:])
    day = source(sid, acc, p, f"KKR & Co. Inc. {qtr} earnings release (Form 8-K, Item 2.02, Exhibit 99.1)",
                 "the GAAP results (net income attributable to the common stockholders, diluted earnings per share of common stock and the "
                 "diluted weighted average shares; total revenues); the GAAP income statement's fees and other; the segment fees, fee "
                 "related earnings, AUM and FPAUM; the dividend declared")
    assert "(before the open)" in SOURCES[sid]["filed"], (qtr, SOURCES[sid]["filed"])
    raw, labels, extra = slide_release(qtr, p)
    frem, frem_prior = raw["fre_k"] / raw["sfees_k"] * 100, raw["fre_prior_k"] / raw["sfees_prior_k"] * 100
    fre_g = (raw["fre_k"] - raw["fre_prior_k"]) / abs(raw["fre_prior_k"]) * 100
    pr = {"quarter": qtr, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": SOURCES[sid]["filed"],
          "raw": raw, "fees_b": round(raw["fees_k"] / 1e6, 4), "fees_pct": pct(raw["fees_prior_k"], raw["fees_k"]),
          "aum_b": round(raw["aum_k"] / 1e6, 4), "aum_pct": pct(raw["aum_prior_k"], raw["aum_k"]),
          "fpaum_pct": pct(raw["fpaum_prior_k"], raw["fpaum_k"]), "fre_pct": round(round(fre_g, 2), 1),
          "fre_margin": round(frem, 2), "fre_margin_bp": round((frem - frem_prior) * 100, 1),
          "eps_basis": "GAAP diluted net income attributable to KKR & Co. Inc. common stockholders per share of common stock (after the "
                       "preferred dividends)",
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} earnings release",
          "labels": labels}
    # the basis notes the releases print: Global Atlantic from 2021-02-01 in the year-ago 2021 columns; LDTI from Q1 2023; three segments
    # from Q1 2024
    gm = re.search(r"(Results for the twelve months ended December 31, 2021|1Q'21 results|FY'21 results) only include the results of Global "
                   r"Atlantic for the [a-z]+ months beginning on February 1, 2021", full(p))
    if gm:
        pr["basis_note"] = quote(p, gm.group(0))
    if (fy, q) == (2023, 1):
        pr["basis_note"] = quote(p, "KKR's financial statements reflect the implementation of long duration targeted improvements (LDTI) "
                                    "accounting changes at Global Atlantic")
    if (fy, q) == (2024, 1):
        pr["basis_note"] = quote(p, "Reporting three segments beginning this quarter, including the new Strategic Holdings segment")
    yo = old_prints.get((q, fy - 1)) or next((x for x in prints if (x["q"], x["fy"]) == (q, fy - 1)), None)
    if yo:
        names = [("fees", "GAAP fees"), ("ni", "net income"), ("sfees", "segment fees"), ("fre", "fee related earnings"),
                 ("aum", "AUM"), ("fpaum", "FPAUM")]
        tol = lambda k: 1000 if (k in ("aum", "fpaum") and "figures_check" in yo) else 500
        rc = [nm for k, nm in names if abs(raw[f"{k}_prior_k"] - yo["raw"][f"{k}_k"]) > tol(k)]
        if rc:
            pr["recast"] = rc
    if q == 4:
        pr["fy_actual"] = {"fy": fy, "eps_gaap": extra["fy_eps"], "revenue_k": extra["fy_rev"], "ni_k": extra["fy_ni"],
                           "diluted_units_m": round(extra["fy_du"] / 1e6, 6), "revenue_line": "Total Revenues",
                           "segment_fees": extra["segfees"], "headline": extra["headline"]}
    prints.append(pr)
    # the dividend declared in the release
    s = sent(p, "A dividend of $", n=0)
    m = re.search(r"A dividend of \$([0-9.]+) per share of common stock", s)
    assert m and "has been declared" in s, (qtr, s)
    s = quote(p, s[s.index("A dividend"):])
    amt = float(m.group(1))
    hl = sent(p, "Regular dividend of $")
    assert f"Regular dividend of ${amt:.3f}".rstrip("0") in hl or f"${m.group(1)}" in hl, (qtr, hl)
    dividends.append({"published": day, "source": sid, "per_unit_q": amt, "quote": s, "kind": "dividend"})

# the one-off items each Q4 release's reconciliation lists: the transaction-related lines (impairments, transaction costs, owned real
# estate depreciation, contingent liabilities), summed for the asset management and insurance (and strategic holdings) rows, far under
# half of each positive year's net income attributable to the common stockholders (the AAPL FY2002 test and its mirror)
OOT_LABELS = ["Strategic Corporate Transaction-Related Charges", "Strategic Corporate Related Charges",
              "Transaction-related and Non-operating Items"]
for pr in prints:
    a = pr.get("fy_actual")
    if not a or a["eps_gaap"] <= 0:
        continue
    p = path(dict(REL)[pr["quarter"]], "EX-99.1__*.rows.txt")
    rl = [x for x in lines(p) if "Reconciliation of GAAP to Non-GAAP Measures (Unaudited)" in x and "Income (Loss) Before Tax (GAAP)" in x]
    assert len(rl) == 1, pr["quarter"]
    rl = rl[0]
    CHECK.setdefault(p, []).append(rl)
    items, k = [], 0
    for lab in OOT_LABELS:
        for mm in re.finditer(re.escape(lab) + r"(?:\(\d\))?(?= \(?[\d,]+\)? \(?[\d,—])", rl):     # a row: figures follow
            items.append((mm.group(0), seq(rl, mm.group(0), 4, after=mm.start())[3]))
    assert items, pr["quarter"]
    item = round(sum(v for _, v in items) / 1000, 1)
    ni_m = round(a["ni_k"] / 1000, 1)
    assert abs(item) < 0.5 * ni_m, (pr["quarter"], item, ni_m)
    a["one_off_test"] = {
        "quote": "; ".join(f"{lab} {v / 1000:,.1f}" for lab, v in items) + f" (FY'{a['fy'] % 100}, $ millions, the reconciliation)",
        "item_m": item, "ni_m": ni_m,
        "why": (f"the reconciliation's transaction-related lines (impairments, transaction costs and the like, which recur), summed as if "
                f"one-offs, ${item:,.1f} million, are {round(abs(item) / ni_m * 100)}% of the year's ${ni_m:,.1f} million net income "
                "attributable to the common stockholders: under the AAPL FY2002 test and its mirror, so "
                f"FY{a['fy']} is kept at GAAP")}

EPS_Q4 = [p["fy_actual"]["eps_gaap"] for p in prints if p.get("fy_actual")]
assert EPS_Q4 == [7.31, -1.21, 4.09, 3.28, 2.34], EPS_Q4
for pr, v in zip([p for p in prints if p.get("fy_actual")], vintages):     # each Q4 release's year equals the 10-K that follows
    a, y = pr["fy_actual"], v["periods"][str(pr["fy_actual"]["fy"])]
    assert (a["eps_gaap"], a["revenue_k"], a["ni_k"], a["diluted_units_m"]) == (y["eps_gaap"], y["revenue_k"], y["ni_k"],
                                                                                y["diluted_units_m"]), (pr["quarter"], a, y)
assert [d["per_unit_q"] for d in dividends] == [0.145] + [0.155] * 4 + [0.165] * 4 + [0.175] * 4 + [0.185] * 4 + [0.195] * 3, \
    [d["per_unit_q"] for d in dividends]

# ── the Reorganization (2022-05-31): a successor issuer (Rule 12g-3(a)), one share of the new holding company for each share ──────
RG = "0001140361-22-021298"
prg = path(RG, "8-K12B__*.rows.txt")
source("KK105", RG, prg, "KKR & Co. Inc. current report on Form 8-K12B of 2022-05-31 (the Reorganization)",
       "the Mergers of 2022-05-31: KKR Aubergine Inc. (New Pubco) the successor issuer to KKR & Co. Inc. (Old Pubco), renamed KKR & Co. "
       "Inc., each share of common stock converted into one share, NYSE: KKR and the same CUSIP; the KKR Holdings units exchanged for "
       "common stock")
successor_issuers = [{
    "published": SOURCES["KK105"]["published"], "source": "KK105", "effective": "2022-05-31", "company": "KKR & Co. Inc.",
    "exchange": "NYSE", "symbol": "KKR",
    "quote": quote(prg, "In connection with the Mergers and by operation of Rule 12g-3(a) promulgated under the Exchange Act, New Pubco is "
                        "the successor issuer to Old Pubco and has succeeded to the attributes of Old Pubco as the registrant."),
    "conversion_quote": quote(prg, "Following the consummation of the Mergers, shares of New Pubco Common Stock and New Pubco Series C "
                                   "Preferred Stock continue to trade on the NYSE on an uninterrupted basis under the ticker symbols “KKR” "
                                   "and “KKR PR C” with the same CUSIP numbers (48251W104) and (48251W401), respectively."),
    "name_quote": quote(prg, "Upon the closing of the Mergers, New Pubco changed its name to “KKR & Co. Inc.” and began trading on the New "
                             "York Stock Exchange (the “NYSE”) under Old Pubco’s ticker symbol, “KKR.”"),
    "holdings_quote": quote(prg, "each unit representing Class A limited partner interests in KKR Holdings was converted into the right to "
                                 "receive, subject to certain lock-up conditions, (A) one validly issued, fully paid and non-assessable share "
                                 "of New Pubco Common Stock"),
    "note": ("a holding-company reorganization under Section 251(g) of the DGCL: the new KKR & Co. Inc. succeeds the old one (renamed KKR Group "
             "Co. Inc.) as registrant under the same CIK 1404912 and file number 001-34820, one share for each share, the same name, "
             "NYSE symbol and CUSIP, so the price series, the per-share history and the filings carry on unchanged (the MNST 2015 and "
             "KKR 2018 successor encoding, text only); Yahoo records no factor; the KKR Holdings units' exchange into common stock "
             "reaches BASE through the diluted count")}]

# ── the repurchase program ──────────────────────────────────────────────────────────────────────────────────────────────────────
BB = "0001140361-26-047536"
pbb = path(BB, "8-K__*.rows.txt")
source("KK106", BB, pbb, "KKR & Co. Inc. current report on Form 8-K of 2026-12-09 (Item 8.01)",
       "the amendment of the repurchase program: an automatic increase of $500 million when $50 million or less remains")
rel_p = lambda qtr: path(dict(REL)[qtr], "EX-99.1__*.rows.txt")
src_of = lambda qtr: f"KK{85 + [r[0] for r in REL].index(qtr)}"
buyback_programs = [
    {"published": SOURCES[src_of("Q4 2022")]["published"], "source": src_of("Q4 2022"), "available_m": 500,
     "quote": quote(rel_p("Q4 2022"), "increased the repurchase program to $500 million")},
    {"published": SOURCES[src_of("Q1 2026")]["published"], "source": src_of("Q1 2026"), "increase_m": 500,
     "quote": quote(rel_p("Q1 2026"), "In addition, KKR has approved an increase to its share repurchase program by $500 million")},
    {"published": SOURCES[src_of("Q3 2026")]["published"], "source": src_of("Q3 2026"), "increase_m": 500,
     "quote": quote(rel_p("Q3 2026"), "In addition, on November 6th, KKR approved an increase to its share repurchase program by $500 "
                                      "million")},
    {"published": SOURCES["KK106"]["published"], "source": "KK106", "auto_increase_m": 500,
     "quote": sent(pbb, "amended its repurchase program such that", start="KKR & Co")}]

# ── the non-earnings 8-Ks ──────────────────────────────────────────────────────────────────────────────────────────────────────
PRES = "a presentation posted on the website (Item 7.01; not filed, unused): no filed figure"
ADDS = [("0001140361-22-000221", "a director's appointment (Items 5.02, 7.01): no figure"),
        ("0001140361-22-001147", "a chief operating officer's appointment (Items 5.02, 7.01): no figure"),
        ("0001140361-22-009835", "the agreement to acquire Mitsubishi Corp.-UBS Realty Inc. (Item 7.01): a pending deal, text only"),
        ("0001140361-22-013845", "a credit agreement (Items 1.01, 1.02, 2.03): debt, no guided figure"),
        ("0001140361-22-015974", "a yen senior notes offering (Items 1.01, 2.03, 7.01): debt, no guided figure"),
        ("0001140361-22-016307", "the completion of the KJR Management acquisition (Item 7.01): in the figures as published from its "
                                 "completion, no figure in the 8-K"),
        ("0001140361-22-018374", PRES),
        ("0001140361-22-019608", "a senior notes offering (Items 1.01, 2.03, 7.01): debt, no guided figure"),
        ("0001140361-22-021298", "the Reorganization's completion (Form 8-K12B: Items 1.01, 1.02, 2.03, 3.01, 3.02, 3.03, 5.01, 5.02, "
                                 "5.03, 5.07, 8.01): the successor issuer (`successor_issuers`), no figure"),
        ("0001140361-22-023085", "a director's appointment (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-22-023474", "the annual meeting's format (Item 8.01): no figure"),
        ("0001140361-22-025402", "a general counsel's appointment (Item 5.02): no figure"),
        ("0001140361-22-025931", "the annual meeting's votes (Items 5.02, 5.07): no figure"),
        ("0001140361-22-027268", PRES),
        ("0001140361-22-032484", PRES),
        ("0001140361-22-034325", PRES),
        ("0001140361-22-041992", PRES),
        ("0001140361-22-045132", "the vesting of an officer's equity awards (Item 5.02): no figure"),
        ("0001140361-23-001300", PRES),
        ("0001140361-23-018077", "a credit agreement (Items 1.01, 1.02, 2.03): debt, no guided figure"),
        ("0001140361-23-022759", "a presentation on the long-duration insurance accounting (LDTI) and non-GAAP changes posted on the "
                                 "website (Item 7.01; not filed, unused): the restated years enter from the FY2023 10-K"),
        ("0001140361-23-026651", "a senior notes offering (Items 1.01, 2.03, 7.01): debt, no guided figure"),
        ("0001140361-23-030095", "the annual meeting's votes (Items 5.02, 5.07): no figure"),
        ("0001140361-23-031697", PRES),
        ("0001140361-23-038344", "equity incentive awards to officers (Item 5.02): their stock price conditions are vesting terms, no "
                                 "guide"),
        ("0001140361-23-043440", "a conference presentation posted on the website (Item 7.01; not filed, unused): no filed figure"),
        ("0001140361-23-045104", "a director's appointment (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-23-055118", "the agreement to acquire the remaining equity interests in Global Atlantic (Items 1.01, 7.01): a "
                                 "pending deal, text only"),
        ("0001140361-23-057574", "a director's resignation and appointment (Items 5.02, 7.01): no figure"),
        ("0001140361-24-000173", "the completion of the Global Atlantic minority interest acquisition on 2024-01-02 (Items 2.01, 7.01): "
                                 "Global Atlantic already consolidated, the noncontrolling interest's share in KKR's net income as "
                                 "published from its completion"),
        ("0001140361-24-002993", PRES),
        ("0001140361-24-012381", "the 8-K/A stating no financial statements or pro forma information are required for Global Atlantic "
                                 "(Item 9.01): no figure"),
        ("0001140361-24-015675", "a presentation of the new segment and non-GAAP framework posted on the website (Item 7.01; not filed, "
                                 "unused): each 2024 release's own recast year-ago columns are read"),
        ("0001140361-24-018959", "the Investor Day presentation posted on the website (Item 7.01; not filed, unused): its targets are not "
                                 "in a filing"),
        ("0001140361-24-019141", "a credit agreement (Items 1.01, 1.02, 2.03): debt, no guided figure"),
        ("0001140361-24-028138", "a senior notes offering (Items 1.01, 2.03, 7.01): debt, no guided figure"),
        ("0001140361-24-030203", "the annual meeting's format (Item 8.01): no figure"),
        ("0001140361-24-032855", "a credit agreement (Items 1.01, 1.02, 2.03): debt, no guided figure"),
        ("0001140361-24-033752", "the annual meeting's votes (Items 5.02, 5.07): no figure"),
        ("0001140361-24-036664", "charter and bylaw amendments (Item 5.03): no figure"),
        ("0001140361-25-001073", "a complaint against the Antitrust Division (Items 7.01, 8.01): litigation, text only"),
        ("0001140361-25-005703", PRES),
        ("0001140361-25-007608", "the Series D mandatory convertible preferred stock issue (Items 3.03, 5.03, 8.01): financing; its "
                                 "dividends come out of net income attributable to the common stockholders as published, its shares "
                                 "reach BASE through the diluted count"),
        ("0001140361-25-008636", "a director's appointment (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-25-017749", PRES),
        ("0001140361-25-020362", "a notes underwriting agreement (Item 8.01): debt, no guided figure"),
        ("0001140361-25-020643", "a senior notes offering (Items 1.01, 2.03, 8.01): debt, no guided figure"),
        ("0001140361-25-023381", "the annual meeting's votes (Items 5.02, 5.07): no figure"),
        ("0001140361-25-029619", "a senior notes offering (Items 1.01, 2.03, 8.01): debt, no guided figure"),
        ("0001140361-25-035589", "a Global Atlantic investor presentation for bondholders posted on its website (Item 7.01; not filed, "
                                 "unused): no filed figure"),
        ("0001140361-25-036015", "a director's appointment (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-25-037759", PRES),
        ("0001140361-26-000841", "a chief operating officer's departure (Item 5.02): no figure"),
        ("0001140361-26-001496", "a Global Atlantic credit agreement (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-26-003765", "the agreement to acquire Arctos Partners with shares as part of the consideration (Items 3.02, 7.01): a "
                                 "pending deal, text only until its completion; in the figures as published from it, its shares through the "
                                 "diluted count"),
        ("0001140361-26-016769", "a special meeting's votes on charter amendments (Item 5.07): no figure"),
        ("0001140361-26-023137", "the reconvened special meeting's votes (Item 5.07): no figure"),
        ("0001140361-26-023322", "the annual meeting's votes (Items 5.02, 5.07): no figure"),
        ("0001140361-26-030498", "a credit agreement (Items 1.01, 2.03): debt, no guided figure"),
        ("0001140361-26-034520", "a stipulation with the Antitrust Division resolving its complaint (Items 7.01, 8.01): litigation, text "
                                 "only, no revenue, EPS or margin figure"),
        ("0001140361-26-034930", "a presentation on the agreed sale of USI Insurance Services posted on the website (Item 7.01; not filed, "
                                 "unused): a pending portfolio sale, text only"),
        ("0001140361-26-040706", "a director's appointment (Items 5.02, 5.07, 7.01): no figure"),
        ("0001140361-26-041894", PRES),
        ("0001140361-26-047536", "the repurchase program's automatic increase (Item 8.01): `buyback_programs`")]
adds_nothing = []
for acc, why in ADDS:
    d, filed = published(acc)
    assert d <= CUT, (acc, d)
    p = path(acc, "8-K*__*.rows.txt")
    for x in glob.glob(os.path.join(os.path.dirname(p), "*.rows.txt")):
        b = os.path.basename(x)
        if not b.startswith(("EX-4", "EX-10", "EX-2", "EX-3", "EX-1.", "EX-5", "EX-8", "EX-23", "XML")):
            assert not re.search(r"(earnings|revenue|EPS) guidance", full(x)), (acc, b)
    if why == PRES:
        assert not [x for x in glob.glob(os.path.join(os.path.dirname(p), "EX-99*"))], (acc, "a presentation 8-K files no exhibit")
    adds_nothing.append({"accession": acc, "published": d, "filed": filed, "url": url(acc, p), "why": why})
listed = {r[3] for r in FILINGS.values() if r[2] in ("8-K", "8-K/A", "8-K12B") and START <= r[0] <= CUT}
assert listed == {a for _, a in REL} | {a for a, _ in ADDS}, sorted(listed ^ ({a for _, a in REL} | {a for a, _ in ADDS}))

# ── write: every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────────────────
facts["sources"] = SOURCES
facts["history_vintages"] = facts["history_vintages"] + vintages
facts["prints"] = facts["prints"] + prints
facts["dividends"] = facts["dividends"] + dividends
facts["adds_nothing"] = facts["adds_nothing"] + adds_nothing
facts["buyback_programs"] = facts["buyback_programs"] + buyback_programs
facts["successor_issuers"] = facts["successor_issuers"] + successor_issuers
for k, v in EARLIER.items():
    if k in ("sources", "history_vintages", "prints", "dividends", "adds_nothing", "buyback_programs", "successor_issuers"):
        old = json.loads(v)
        new = facts[k]
        if isinstance(old, dict):
            assert all(json.dumps(new[x], sort_keys=True) == json.dumps(old[x], sort_keys=True) for x in old), k
        else:
            assert [json.dumps(x, sort_keys=True) for x in new[:len(old)]] == [json.dumps(x, sort_keys=True) for x in old], k
    else:
        assert json.dumps(facts[k], sort_keys=True) == v, k
for k in ("prints", "dividends", "history_vintages", "buyback_programs", "successor_issuers"):
    ds = [x["published"] for x in facts[k]]
    assert ds == sorted(ds), k
ds = [x["published"] for x in adds_nothing]
assert ds == sorted(ds), "adds_nothing"
out = A.out or A.sheet
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_kkr_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: +{len(vintages)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(adds_nothing)} adds-nothing 8-Ks, "
      f"+{len(buyback_programs)} repurchase program changes; checklist {ck}: {sum(len(v) for v in CHECK.values())} strings")
for p in prints:
    print(f"  {p['quarter']} {p['published']} {p['release_time'][-18:]}: fees {p['fees_pct']:+.1f}% AUM {p['aum_pct']:+.1f}% FPAUM "
          f"{p['fpaum_pct']:+.1f}% FRE {p['fre_pct']:+.1f}% FREm {p['fre_margin_bp']:+.0f}bp EPSq {p['raw']['eps_q']}"
          + (f" FY{p['fy_actual']['fy']} ${p['fy_actual']['eps_gaap']}" if p.get('fy_actual') else "") + f" recast={p.get('recast')}")
for v in vintages:
    print(f"  {v['kind']} {v['published']}: et_watch={'et_watch_quote' in v} guide={'no_guide_quote' in v}")
