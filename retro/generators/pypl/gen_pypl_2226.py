#!/usr/bin/env python3
"""Extend retro/facts/PYPL.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting every earlier fact unchanged.

The discipline of gen_pypl.py and gen_pypl_1821.py (retro/README.md, "PYPL", "PYPL 2018-2021", "PYPL 2022-2026"): each figure from its
own row by label under an anchored heading, each quoted sentence asserted present in its own filing, every derived figure (growth rate,
margin, one-off test, the stated FX-neutral rate) computed or read here, never typed, and a verbatim checklist written. This batch
appends the FY2021-FY2025 10-K vintages (Item 6 is reserved in each, so three years from each statement of income, earlier years carried
from the latest earlier vintage, ten fiscal years to the latest), the twenty prints Q4 2021 to Q3 2026 with their guides (each Q4
release's full year and the prior year it prints, with the one-off test), the dividend the Q3 2025 release initiates, the 10-Ks' own words
for the durability and theme calls (CRYPTO live from 2020-10-21, GENAI from 2022-11-30, GLP1 from 2023-08-08), and the non-earnings 8-Ks
read for guided numbers. Rule T is not re-derived: it stays on the filings public on the first built date (2016-01-29; "PYPL").

The releases Q4 2021 to Q4 2023 are slide images with a text layer (exhibit 99.1), read by label and number (`srow`, each match on the
checklist word for word); from Q1 2024 exhibit 99.1 is an HTML document with tables, read by row (`row`). Run:

    python3 retro/tools/edgar.py index 1633917 <dir>
    python3 retro/tools/edgar.py fetch 1633917 <dir> --from 2021-12-01 --to 2026-11-30 --forms 10-K 8-K
    python3 -I retro/generators/pypl/gen_pypl_2226.py --filings <dir> [--facts-in <the 2008-2021 sheet>] [--out retro/facts/PYPL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pypl_2226.json

--facts-in is the 2008-2021 sheet (default retro/facts/PYPL.json; facts published after 2021-12-31 are dropped first, so a re-run on the
extended sheet regenerates it byte for byte). It only appends.
"""
import argparse
import copy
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, eightk/); outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2021 fact sheet to extend (default retro/facts/PYPL.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PYPL.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pypl_2226.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
PREV_CUT, CUT = "2021-12-31", "2026-11-27"
CIK = 1633917
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}
IN = A.facts_in or os.path.join(REPO, "retro", "facts", "PYPL.json")
f = copy.deepcopy(json.load(open(IN, encoding="utf-8")))
# a re-run on the extended sheet: keep only the facts published by 2021-12-31 (this batch's own facts are all later)
later = {k for k, s in f["sources"].items() if s["published"] > PREV_CUT}
f["sources"] = {k: v for k, v in f["sources"].items() if k not in later}
f["history_vintages"] = [v for v in f["history_vintages"] if v["source"] not in later]
f["prints"] = [p for p in f["prints"] if p["source"] not in later]
f["no_dividend"] = [x for x in f["no_dividend"] if x["source"] not in later]
f["dividends"] = [x for x in f["dividends"] if x["published"] <= PREV_CUT]
f["adds_nothing"] = [x for x in f["adds_nothing"] if x["published"] <= PREV_CUT]
f["themes"] = [x for x in f["themes"] if x["published"] <= PREV_CUT]
f["_doc"] = f["_doc"].split(" | 2022-2026:")[0]
BASE_HASH = "5aa47bd1fcc10e41"   # the 2008-2021 sheet as gen_pypl_1821.py writes it (sha256, first 16 hex digits), asserted below
base_hash = hashlib.sha256((json.dumps(f, indent=1, ensure_ascii=False) + "\n").encode("utf-8")).hexdigest()[:16]
assert base_hash == BASE_HASH, (base_hash, "the 2008-2021 facts changed: regenerate them with gen_pypl_1821.py first")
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


def stext(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    assert norm(s) in stext(p), (p, s[:120])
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
    if after.isupper():   # a statement heading: the line that starts with it (not the table of contents)
        return next(i for i, x in enumerate(ls) if x.startswith(after) and "|" not in x)
    return next(i for i, x in enumerate(ls) if after.lower() in x.lower())


def row(p, labels, after=None, n=None, skip_short=False):
    """The first row whose first cell is one of `labels`, from the first line containing `after`, as numbers (on the checklist);
    skip_short passes over a label line with fewer than `n` numbers (a caption or a percentage row)."""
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


def pct_row(p, label, after, nth=1):
    """The first cell of the `nth` row labelled `label` after `after`, a percentage as printed ('5 %', '(4)%', '—%')."""
    ls = lines(p)
    k = 0
    for x in ls[anchor(ls, after):]:
        if x.split("|")[0].strip() == label:
            k += 1
            if k == nth:
                c = x.split("|")[1].strip().replace(" ", "").rstrip("%")
                CHECK.setdefault(p, []).append(x)
                return num(c)
    raise AssertionError((p, label, after))


# the slide releases (Q4 2021 to Q4 2023): one line per slide in the converted rows, the text layer in reading order
NUM = r"(?:\$\s*)?(?:\(\s*[\d,]+(?:\.\d+)?\s*\)|[\d,]+(?:\.\d+)?|—)"


def srow(p, label, n, after=None):
    """The `n` numbers that follow `label` in the slide text (after the first match of the regex `after`); the matched text goes
    on the checklist word for word."""
    t = stext(p)
    i = 0
    if after:
        m0 = re.search(after, t)
        assert m0, (p, after)
        i = m0.end()
    m = re.compile(re.escape(label) + r"((?:\s+" + NUM + r"){" + str(n) + r"})(?![\d,.])").search(t, i)
    assert m, (p, label, after)
    CHECK.setdefault(p, []).append(m.group(0))
    return [num(x.replace("$", "")) for x in re.findall(NUM, m.group(1))]


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert PREV_CUT < r[0] <= CUT, acc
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


# ── the 10-K vintages FY2021-FY2025: Item 6 is reserved in each, so three years from the statement of income ──────────────────────
TENKS = [("PY55", "0001633917-22-000027", 2021), ("PY56", "0001633917-23-000033", 2022), ("PY57", "0001633917-24-000024", 2023),
         ("PY58", "0001633917-25-000019", 2024), ("PY59", "0001633917-26-000024", 2025)]   # PY8-PY18 are taken (the 2015-2017 releases)
BUSINESS = {2021: "is a leading technology platform that enables digital payments and simplifies commerce experiences on behalf of "
                  "merchants and consumers worldwide.",
            2024: "Our products are designed to enable digital payments and simplify commerce experiences for consumers and merchants to "
                  "make selling, shopping, and sending and receiving money simple, personalized, and secure, online or offline, including "
                  "mobile.",
            2025: "Our products are designed to enable digital payments and simplify commerce experiences for consumers and merchants to "
                  "make selling, shopping, and sending and receiving money simple, personalized, and secure, whether online or in-person."}
COMPETITION = {2021: "We face substantial and increasingly intense competition worldwide in the global payments industry"}
CRYPTO = {2021: "and virtual currencies, such as cryptocurrencies and stablecoins.",
          2023: "virtual currencies (such as cryptocurrencies and stablecoins) and distributed ledger technologies,"}
CRYPTO_OWN = {2021: "PayPal’s service enabling customers to buy, hold, and sell cryptocurrency directly from their PayPal or Venmo account.",
              2022: "We allow our customers in certain markets to buy, hold, sell, receive, and send certain cryptocurrencies",
              2023: "We allow our customers in certain markets to buy, hold, sell, convert, receive, and send certain cryptocurrencies",
              2025: "including crypto and digital currencies (such as the PayPal USD stablecoin)"}
CLOUD = {2021: "(including data center and cloud computing providers)"}
# GENAI (live 2022-11-30) is scoped to software seats, IT services and BPO hours, professional information, search, education content and
# mobility: no digital payments platform. The 10-Ks' own AI words are quoted (text only, the JPM, V and SCHW 'ai_words' reading)
AI_WORDS = {2021: "artificial intelligence and machine learning;",
            2024: "including the development, adoption, and use of generative AI technologies, will continue to emerge and may be superior to, "
                  "or render obsolete, the technologies we currently use in our products and services.",
            2025: "and through artificial intelligence (“AI”) agents;"}
pick = lambda d, fy: d[max(k for k in d if k <= fy)]


def tenk(sid, acc, fy):
    p = path(acc, "10-K__*.rows.txt")
    day = source(sid, acc, p, f"PayPal Holdings, Inc. Form 10-K for fiscal {fy}")
    quote(p, "REMOVED AND RESERVED" if fy <= 2022 else "ITEM 6. [RESERVED]")
    st = "CONSOLIDATED STATEMENTS OF INCOME"
    srev = row(p, "Net revenues", st, 3)
    ste = row(p, "Transaction expense", st, 3)
    stl = row(p, "Transaction and credit losses", st, 3)
    soi = row(p, "Operating income", st, 3)
    spti = row(p, "Income before income taxes", st, 3)
    sni = row(p, ("Net income", "Net income (loss)"), st, 3)
    seps = row(p, "Diluted", st, 3)
    ls = lines(p)
    i0 = anchor(ls, st)
    dil = [x for x in ls[i0:i0 + 40] if x.startswith("Diluted |")]
    ssh = cells(dil[1])   # the second 'Diluted' row of the statement is the share count
    CHECK.setdefault(p, []).append(dil[1])
    cf = "CONSOLIDATED STATEMENTS OF CASH FLOWS"
    ocf = row(p, "Net cash provided by operating activities", cf, 3)
    capex = row(p, "Purchases of property and equipment", cf, 3)
    rt_t = row(p, "Transaction revenues", None, 3, skip_short=True)
    rt_o = row(p, "Revenues from other value added services", None, 3, skip_short=True)
    assert abs(rt_t[0] + rt_o[0] - srev[0]) < 1, (fy, rt_t, rt_o, srev)
    years = [fy - k for k in range(3)]
    t = stext(p).lower()
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": {str(y): {"issuer": "PayPal Holdings, Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12,
                              "revenue_m": srev[k], "net_income_m": sni[k], "eps_diluted": seps[k], "eps_pro_forma": None}
                     for k, y in enumerate(years)},
         "statement_years": [str(y) for y in sorted(years)],
         "eps_reported": {str(y): seps[k] for k, y in sorted(enumerate(years), key=lambda kv: kv[1])},
         "revenue_usd_b": {str(y): round(srev[k] / 1000, 4) for k, y in sorted(enumerate(years), key=lambda kv: kv[1])},
         "diluted_shares_m": {str(y): ssh[k] for k, y in sorted(enumerate(years), key=lambda kv: kv[1])},
         "op_margin": {str(y): round(soi[k] / srev[k] * 100, 2) for k, y in enumerate(years)},
         "prev_fy_op_margin": round(soi[0] / srev[0] * 100, 2),
         "prev_fy_txn_margin": round((srev[0] - ste[0] - stl[0]) / srev[0] * 100, 2),
         "check_pretax_margin": round(spti[0] / srev[0] * 100, 2), "check_year": fy,
         "tax_rate": round((spti[0] - sni[0]) / spti[0], 4),
         "prev_fy_sales_growth": pct(srev[1], srev[0]),
         "fcf_b": round((ocf[0] + capex[0]) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "fcf_note": "net cash provided by operating activities less purchases of property and equipment (statement of cash flows)",
         "groups": [["Transaction revenues", rt_t[0], pct(rt_t[1], rt_t[0])],
                    ["Other value added services", rt_o[0], pct(rt_o[1], rt_o[0])]],
         "groups_basis": f"{fy} net revenues by type (FY{fy} 10-K)",
         "accounts_m": {}, "tpv_m": {},
         "business_quote": quote(p, pick(BUSINESS, fy)),
         "competition_quote": quote(p, pick(COMPETITION, fy)),
         "no_dividend_quote": (quote(p, "We have never paid any cash dividends and we currently do not anticipate paying any cash "
                                        "dividends in the foreseeable future.") if fy <= 2024 else None),
         "dividend_quote": quote(p, "In October 2025, we announced the initiation of a cash dividend program.") if fy >= 2025 else None,
         "cloud_quote": quote(p, pick(CLOUD, fy)),
         "crypto_quote": quote(p, pick(CRYPTO, fy)),
         "crypto_own_quote": quote(p, pick(CRYPTO_OWN, fy)),
         "ai_quote": quote(p, pick(AI_WORDS, fy)),
         "ev_absent": "electric vehicle" not in t,
         "glp1_absent": "glp-1" not in t and "obesity" not in t,
         "cyclical_absent": "cyclical" not in t,
         "revenue_note": f"net revenues, the FY{fy} 10-K's statement of income (Item 6 reserved)",
         "shares_note": "diluted weighted shares from 2015 (earlier years carry the shares distributed on 2015-07-17, not a count)"}
    assert v["ev_absent"] and v["glp1_absent"] and v["cyclical_absent"], (fy, "a 10-K names EV, GLP-1 or cyclicality: read it first")
    assert (fy >= 2025) == ("no_dividend_quote" in v and v["no_dividend_quote"] is None)
    return v, p


vints = [tenk(*t) for t in TENKS]
V = {2021 + k: v for k, (v, _) in enumerate(vints)}
K = {2021 + k: p for k, (_, p) in enumerate(vints)}
assert {y: V[y]["eps_reported"] for y in V} == {
    2021: {"2019": 2.07, "2020": 3.54, "2021": 3.52}, 2022: {"2020": 3.54, "2021": 3.52, "2022": 2.09},
    2023: {"2021": 3.52, "2022": 2.09, "2023": 3.84}, 2024: {"2022": 2.09, "2023": 3.84, "2024": 3.99},
    2025: {"2023": 3.84, "2024": 3.99, "2025": 5.41}}, {y: V[y]["eps_reported"] for y in V}
# the FY2024 10-K names generative AI among the technologies that may render PayPal's own obsolete (quoted above); its earlier AI words
# too (display): the FY2021-FY2024 10-Ks' 'artificial intelligence and machine learning' among the payments industry's technologies
for y in (2024, 2025):
    quote(K[y], "artificial intelligence (“AI”) and machine learning;" if y == 2024 else "Artificial Intelligence regulation.")


# ── the one-off tests (the AAPL FY2002 test and its mirror), each year on the items the Q4 release lists ─────────────────────────
# listed one-offs: restructuring, acquisition related transaction expense and the 'Other' rows (lease impairments, the 2023 gain on the
# sale of Happy Returns, the tax on intra-group transfers of intellectual property and assets, the 2025 legal entity restructuring's tax
# benefit); stock-based compensation (out of the non-GAAP figures to 2023) and the amortization of acquired intangibles recur, and so do the
# gains and losses on strategic investments (and from 2025 crypto assets held for investment), marked every quarter (the 2018-2021 reading)
def one_off(fy, ni_m, eps, items, src, strategic_m=0.0):
    charges = sum(x for x in items.values() if x > 0)
    benefits = -sum(x for x in items.values() if x < 0)
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    return {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items,
            "strategic_investments_m": strategic_m, "eps_gaap": eps, "loss": loss, "distorted": distorted,
            "kept": not loss and not distorted, "source": src}


# ── the earnings releases (the prints) and their guides ───────────────────────────────────────────────────────────────────────
RELEASES = [("PY35", "0001633917-22-000021", "Q4 2021"), ("PY36", "0001633917-22-000086", "Q1 2022"),
            ("PY37", "0001633917-22-000135", "Q2 2022"), ("PY38", "0001633917-22-000165", "Q3 2022"),
            ("PY39", "0001633917-23-000031", "Q4 2022"), ("PY40", "0001633917-23-000070", "Q1 2023"),
            ("PY41", "0001633917-23-000115", "Q2 2023"), ("PY42", "0001633917-23-000154", "Q3 2023"),
            ("PY43", "0001633917-24-000022", "Q4 2023"), ("PY44", "0001193125-24-123690", "Q1 2024"),
            ("PY45", "0001633917-24-000096", "Q2 2024"), ("PY46", "0001633917-24-000108", "Q3 2024"),
            ("PY47", "0001633917-25-000017", "Q4 2024"), ("PY48", "0001633917-25-000062", "Q1 2025"),
            ("PY49", "0001633917-25-000158", "Q2 2025"), ("PY50", "0001633917-25-000194", "Q3 2025"),
            ("PY51", "0001633917-26-000021", "Q4 2025"), ("PY52", "0001633917-26-000065", "Q1 2026"),
            ("PY53", "0001633917-26-000080", "Q2 2026"), ("PY54", "0001633917-26-000086", "Q3 2026")]
r_ = lambda a, b=None: [float(a), float(a if b is None else b)]
# every guide sentence or table row quoted whole from its release; '~' and 'approximately' are points (one-value ranges); a guide in
# words ('mid-single-digit', 'low single-digit growth', 'mid-single digit decline') gives no field and is kept as text
# (q_rev: (quote, spot, FXN, dollars) | q_rev_words: quote; q_eps: (quote, value) | q_eps_words: quote;
#  fy_rev: (quote, spot, FXN, dollars) or None; fy_eps: (quote, value) | fy_eps_words: quote)
GUIDES = {
    "Q4 2021": {"fy": 2022, "q": "Q1 2022",
                "q_rev": ("Revenue expected to grow ~6% on a spot and FXN basis", r_(6), r_(6), None),
                "q_eps": ("GAAP earnings per diluted share of ~$0.50, compared to $0.92 in the prior year period", r_(0.50)),
                "fy_rev": ("Revenue expected to grow ~15%-17% on a spot and FXN basis", r_(15, 17), r_(15, 17), None),
                "fy_eps": ("GAAP earnings per diluted share expected to be in the range of ~$2.97-$3.15 compared to $3.52 in FY’21",
                           r_(2.97, 3.15))},
    "Q1 2022": {"fy": 2022, "q": "Q2 2022",
                "q_rev": ("Net revenues expected to grow ~9% on a spot and FXN basis", r_(9), r_(9), None),
                "q_eps": ("GAAP earnings per diluted share expected to be in the range of ~$0.44-$0.46 compared to $1.00 in the prior year "
                          "period", r_(0.44, 0.46)),
                "fy_rev": ("Net revenues expected to grow ~11%-13% on a spot and FXN basis", r_(11, 13), r_(11, 13), None),
                "fy_eps": ("GAAP earnings per diluted share expected to be in the range of ~$2.19-$2.34, compared to $3.52 in FY’21",
                           r_(2.19, 2.34))},
    "Q2 2022": {"fy": 2022, "q": "Q3 2022",
                "q_rev": ("Net revenues expected to reach $6.80 billion, growing ~10% on a spot basis and ~12% FXN", r_(10), r_(12),
                          r_(6.80)),
                "q_eps": ("GAAP earnings per diluted share expected to be in the range of ~$0.61-$0.63 compared to $0.92 in the prior year "
                          "period", r_(0.61, 0.63)),
                "fy_rev": ("Net revenues expected to reach $27.85 billion, growing ~10% on a spot basis and ~11% FXN", r_(10), r_(11),
                           r_(27.85)),
                "fy_eps": ("GAAP earnings per diluted share expected to be in the range of ~$1.52-$1.62, compared to $3.52 in FY’21",
                           r_(1.52, 1.62))},
    "Q3 2022": {"fy": 2022, "q": "Q4 2022",
                "q_rev": ("Net revenues expected to reach ~$7.375 billion, growing ~7% on a spot basis and ~9% FXN", r_(7), r_(9),
                          r_(7.375)),
                "q_eps": ("GAAP earnings per diluted share expected to be in the range of ~$0.83-$0.85, compared to $0.68 in the prior year "
                          "period", r_(0.83, 0.85)),
                "fy_rev": ("Net revenues expected to reach ~$27.5 billion, growing ~8.5% on a spot basis and ~10% FXN", r_(8.5), r_(10),
                           r_(27.5)),
                "fy_eps": ("Raising expected GAAP earnings per diluted share to the range of ~$2.11-$2.13, compared to $3.52 in FY’21",
                           r_(2.11, 2.13))},
    "Q4 2022": {"fy": 2023, "q": "Q1 2023",
                "q_rev": ("Net revenues expected to grow ~7.5% on a spot basis and ~9% FXN", r_(7.5), r_(9), None),
                "q_eps": ("GAAP earnings per diluted share expected to be $0.62-$0.64, compared to $0.43 in the prior year period",
                          r_(0.62, 0.64)),
                "fy_rev": None,
                "fy_eps": ("GAAP earnings per diluted share expected to be ~$3.27, compared to $2.09 in FY’22", r_(3.27))},
    "Q1 2023": {"fy": 2023, "q": "Q2 2023",
                "q_rev": ("Net revenues expected to grow ~6.5%-7% on a spot basis and ~7.5%-8% FXN", r_(6.5, 7), r_(7.5, 8), None),
                "q_eps": ("GAAP earnings per diluted share expected to be $0.81-$0.83, compared to ($0.29) in the prior year period",
                          r_(0.81, 0.83)),
                "fy_rev": None,
                "fy_eps": ("GAAP earnings per diluted share expected to be ~$3.42, compared to $2.09 in FY’22", r_(3.42))},
    "Q2 2023": {"fy": 2023, "q": "Q3 2023",
                "q_rev": ("Net revenues expected to reach ~$7.4 billion based on current exchange rates, growing ~8% on a spot and FXN basis",
                          r_(8), r_(8), r_(7.4)),
                "q_eps": ("GAAP earnings per diluted share expected to be $0.85-$0.87, compared to $1.15 in the prior year period",
                          r_(0.85, 0.87)),
                "fy_rev": None,
                "fy_eps": ("GAAP earnings per diluted share expected to be ~$3.49, compared to $2.09 in FY’22", r_(3.49))},
    "Q3 2023": {"fy": 2023, "q": "Q4 2023",
                "q_rev": ("Net revenues expected to grow ~6%-7% on a spot basis and ~7%-8% FXN", r_(6, 7), r_(7, 8), None),
                "q_eps": ("GAAP earnings per diluted share expected to be ~$1.20, compared to $0.81 in the prior year period", r_(1.20)),
                "fy_rev": None,
                "fy_eps": ("GAAP earnings per diluted share now expected to be ~$3.75, compared to $2.09 in FY’22", r_(3.75))},
    "Q4 2023": {"fy": 2024, "q": "Q1 2024",
                "q_rev": ("Net revenues expected to increase approximately 6.5% and 7% FXN.", r_(6.5), r_(7), None),
                "q_eps_words": "GAAP earnings per diluted share expected to increase mid-single digits compared to $0.70 in the prior year period.",
                "fy_rev": None,
                "fy_eps": ("GAAP earnings per diluted share expected to be approximately $3.60, compared to $3.84 in the prior year.",
                           r_(3.60))},
    "Q1 2024": {"fy": 2024, "q": "Q2 2024",
                "q_rev": ("Net revenues expected to increase approximately 6.5% and 7% FXN.", r_(6.5), r_(7), None),
                "q_eps": ("GAAP earnings per diluted share expected to be $0.83 compared to $0.92 in the prior year period.", r_(0.83)),
                "fy_rev": None,
                "fy_eps": ("GAAP earnings per diluted share expected to be approximately $3.65, compared to $3.84 in the prior year.",
                           r_(3.65))},
    "Q2 2024": {"fy": 2024, "q": "Q3 2024",
                "q_rev_words": "Revenue growth | Mid-single-digit | N/A | $7,418",
                "q_eps": ("GAAP EPS | $0.96 - $0.98 | N/A | $0.93", r_(0.96, 0.98)),
                "fy_rev": None,
                "fy_eps": ("GAAP EPS2 | $3.88 - $3.98 | Approximately $3.65 | $3.84", r_(3.88, 3.98))},
    "Q3 2024": {"fy": 2024, "q": "Q4 2024",
                "q_rev_words": "Revenue | Low single-digit growthReflects impact of price-to-value strategy and prioritization of profitable growth",
                "q_eps": ("GAAP EPS | $1.03 - $1.07 | Implied: ~$1.052 | $1.29", r_(1.03, 1.07)),
                "fy_rev": None,
                "fy_eps": ("GAAP EPS3 | $3.92 - $3.96 | $3.88 - $3.98 | $3.84", r_(3.92, 3.96))},
    "Q4 2024": {"fy": 2025, "q": "Q1 2025",
                "q_eps": ("GAAP EPS | $1.11 - $1.13 | $0.83", r_(1.11, 1.13)),
                "fy_rev": None,
                "fy_eps": ("GAAP EPS2 | $4.80 - $4.95 | $3.99", r_(4.80, 4.95))},
    "Q1 2025": {"fy": 2025, "q": "Q2 2025",
                "q_eps": ("GAAP EPS | $1.24 - $1.26 | N/A | $1.08", r_(1.24, 1.26)),
                "fy_rev": None,
                "fy_eps": ("GAAP EPS2 | $4.80 - $4.95 | $4.80 - $4.95 | $3.99", r_(4.80, 4.95))},
    "Q2 2025": {"fy": 2025, "q": "Q3 2025",
                "q_eps": ("GAAP EPS | $1.14 - $1.18 | N/A | $0.99", r_(1.14, 1.18)),
                "fy_rev": None,
                "fy_eps": ("GAAP EPS2 | $4.90 - $5.05 | $4.80 - $4.95 | $3.99", r_(4.90, 5.05))},
    "Q3 2025": {"fy": 2025, "q": "Q4 2025",
                "q_eps": ("GAAP EPS | $1.23 - $1.27 | N/A | $1.11", r_(1.23, 1.27)),
                "fy_rev": None,
                "fy_eps": ("GAAP EPS2 | $5.11 - $5.15 | $4.90 - $5.05 | $3.99", r_(5.11, 5.15))},
    "Q4 2025": {"fy": 2026, "q": "Q1 2026",
                "q_eps_words": "GAAP EPS | Mid-single digit decline | $1.29",
                "fy_rev": None,
                "fy_eps_words": "GAAP EPS2 | Mid-single digit decline | $5.41"},
    "Q1 2026": {"fy": 2026, "q": "Q2 2026",
                "q_eps_words": "GAAP EPS | Mid-single digit decline | N/A | $1.29",
                "fy_rev": None,
                "fy_eps_words": "GAAP EPS2 | Mid-single digit decline | Mid-single digit decline | $5.41"},
    "Q2 2026": {"fy": 2026, "q": "Q3 2026",
                "q_eps_words": "GAAP EPS | Low-single digit decline | N/A | $1.30",
                "fy_rev": None,
                "fy_eps_words": "GAAP EPS2 | Mid-single digit decline | Mid-single digit decline | $5.41"},
    "Q3 2026": {"fy": 2026, "q": "Q4 2026",
                "q_eps": ("GAAP EPS | ~$1.37 | N/A | $1.53", r_(1.37)),
                "fy_rev": None,
                "fy_eps": ("GAAP EPS2 | ~$5.07 | Mid-single digit decline | $5.41", r_(5.07))},
}
# the releases from Q4 2024 give no revenue guide of any kind (the guide tables list EPS only; the Q4 2024 release's own headline items
# are transaction margin dollars and non-GAAP EPS); asserted: no 'Revenue' row in their guide tables
NO_REV = {"Q4 2024", "Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025", "Q1 2026", "Q2 2026", "Q3 2026"}


def guide(p, quarter):
    s = GUIDES[quarter]
    g = {"fy": s["fy"], "quotes": []}
    qg = {"quarter": s["q"], "rev_spot": None, "rev_fxn": None, "rev_usd_b": None, "eps_gaap": None}
    if "q_rev" in s:
        g["quotes"].append(quote(p, s["q_rev"][0]))
        qg["rev_spot"], qg["rev_fxn"], qg["rev_usd_b"] = s["q_rev"][1], s["q_rev"][2], s["q_rev"][3]
    elif "q_rev_words" in s:
        g["quotes"].append(quote(p, s["q_rev_words"]))
        qg["rev_words"] = s["q_rev_words"].split(" | N/A")[0]
    else:
        assert quarter in NO_REV
        ls = lines(p)
        i0 = anchor(ls, "Financial Guidance")
        assert not [x for x in ls[i0:i0 + 14] if x.startswith("Revenue")], quarter
        qg["rev_none"] = "no revenue guide (the release's guide table gives EPS only)"
    if "q_eps" in s:
        g["quotes"].append(quote(p, s["q_eps"][0]))
        qg["eps_gaap"] = s["q_eps"][1]
    else:
        g["quotes"].append(quote(p, s["q_eps_words"]))
        qg["eps_words"] = s["q_eps_words"].split(" | ")[1] if " | " in s["q_eps_words"] else s["q_eps_words"]
    g["q_guide"] = qg
    fr = s["fy_rev"]
    if fr:
        g["quotes"].append(quote(p, fr[0]))
        g["fy_rev_spot"], g["fy_rev_fxn"], g["fy_rev_usd_b"] = fr[1], fr[2], fr[3]
    else:
        g["fy_rev_spot"] = g["fy_rev_fxn"] = g["fy_rev_usd_b"] = None
    if "fy_eps" in s:
        g["quotes"].append(quote(p, s["fy_eps"][0]))
        g["eps_gaap"] = s["fy_eps"][1]
    else:
        g["quotes"].append(quote(p, s["fy_eps_words"]))
        g["eps_gaap"] = None
        g["eps_words"] = s["fy_eps_words"].replace("GAAP EPS2 | ", "").split(" | ")[0]
    return g


# the slide prints' statement and supplemental table headings (the text layer); the table prints' (the HTML exhibits)
ST_RE = r"Statements of Income(?: \(Loss\))? Three Months Ended"
SOD_RE = r"Supplemental Operating Data Three Months Ended"
prints = []
for sid, acc, quarter in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    day = source(sid, acc, p, f"PayPal Holdings, Inc. {quarter} earnings release (8-K, exhibit 99.1)")
    fy, q = int(quarter[-4:]), int(quarter[1])
    slides = (fy, q) <= (2023, 4)
    if slides:
        rev = srow(p, "Net revenues", 2, ST_RE)
        te = srow(p, "Transaction expense", 2, ST_RE)
        tl = srow(p, "Transaction and credit losses", 2, ST_RE)
        oi, pti = srow(p, "Operating income", 2, ST_RE), srow(p, "Income before income taxes", 2, ST_RE)
        nin = srow(p, "Net income (loss)" if re.search(r"Statements of Income \(Loss\) Three", stext(p)) else "Net income", 2, ST_RE)
        eps = srow(p, "Diluted", 2, ST_RE)
        sh = srow(p, "Diluted", 2, ST_RE + r".*?Weighted average shares:")
        accs = srow(p, "Active accounts(1)", 5, SOD_RE)
        tpv = srow(p, "TPV(4)", 5, SOD_RE)
        fxn = None
    else:
        st = "Statements of Income (Loss)"
        rev = row(p, "Net revenues", st, 2)
        te = row(p, "Transaction expense", st, 2)
        tl = row(p, "Transaction and credit losses", st, 2)
        oi, pti = row(p, "Operating income", st, 2), row(p, "Income before income taxes", st, 2)
        nin = row(p, "Net income (loss)", st, 2)
        eps = row(p, "Diluted", st, 2)
        sh = row(p, "Diluted", "Weighted average shares:", 2)
        accs = row(p, "Active accounts(1)", "Unaudited Supplemental Operating Data", 5)
        tpv = row(p, "TPV(4)", "Unaudited Supplemental Operating Data", 5)
        # the quarter's net revenue growth on an FX-neutral basis as the release states it: the 'Net Revenues by Geography' table's
        # total row (whole percent); read for BASE only where the release gives no numeric revenue guide
        fxn = pct_row(p, "(FXN) Current quarter vs prior year quarter", "Net Revenues by Geography", 2)
    accs, tpv = [accs[0], accs[4]], [tpv[0], tpv[4]]
    quote(p, "will host a conference call to discuss")
    g = guide(p, quarter)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "te_m": te[0], "te_prior_m": te[1], "tl_m": tl[0], "tl_prior_m": tl[1],
           "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": nin[0], "eps_q": eps[0],
           "eps_q_prior": eps[1], "dil_sh_m": sh[0], "accounts_m": accs[0], "accounts_prior_m": accs[1], "tpv_m": tpv[0],
           "tpv_prior_m": tpv[1]}
    tm = lambda r, t, l: (r - t - l) / r * 100
    t_ = SOURCES[sid]["filed"]
    mc = re.search(r"results at (\d+:\d\d [ap]\.m\. (?:Pacific|Eastern) Time) today", stext(p))
    quote(p, mc.group(0))
    call = f"the conference call at {mc.group(1)}"
    assert ("p.m. Pacific" in call) == ("after the close" in t_), (quarter, call, t_)
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day,
          "release_time": t_ + "; " + call, "raw": raw,
          "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "tpv_pct": pct(tpv[1], tpv[0]),
          "accounts_pct": pct(accs[1], accs[0]),
          "txn_margin": round(tm(rev[0], te[0], tl[0]), 2),
          "txn_margin_bp": round((tm(rev[0], te[0], tl[0]) - tm(rev[1], te[1], tl[1])) * 100, 1),
          "op_margin": round(oi[0] / rev[0] * 100, 2),
          "op_margin_bp": round((oi[0] / rev[0] - oi[1] / rev[1]) * 10000, 1),
          "next_print": f"Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} results (the release date was not yet public)",
          "guide": g}
    if fxn is not None:
        pr["sales_fxn_pct"] = fxn
    prints.append(pr)


# ── each Q4 release's full year (and the prior year it prints), with the one-off test ───────────────────────────────────────────
def q4_slides(p):
    rv, tex, tlx, oix, ptix = [srow(p, lab, 4, ST_RE) for lab in ("Net revenues", "Transaction expense", "Transaction and credit losses",
                                                                   "Operating income", "Income before income taxes")]
    nix = srow(p, "Net income (loss)" if re.search(r"Statements of Income \(Loss\) Three", stext(p)) else "Net income", 4, ST_RE)
    epsx = srow(p, "Diluted", 4, ST_RE)
    shx = srow(p, "Diluted", 4, ST_RE + r".*?Weighted average shares:")
    t = stext(p)
    fh = re.search(r"Reconciliation of Operating Cash Flow to Free Cash Flow(?: and Adjusted Free Cash Flow)?(?:\(1\).*?)? Three Months "
                   r"Ended (December 31, Year|Year Ended December 31, \d{4} September)", t)
    five = fh.group(1).startswith("Year")
    fcfx = srow(p, "Free cash flow", 5 if five else 4, re.escape(fh.group(0)))
    opa = r"GAAP net revenues \$ [\d,]+ \$ [\d,]+ \$ [\d,]+ \$ [\d,]+ GAAP operating income"
    labs = re.findall(r"(Restructuring|Other\(1\), ?\(2\)|Acquisition related transaction expense) ", t[re.search(opa, t).end():
                                                                                                   t.index("Total non-GAAP operating income adjustments", re.search(opa, t).end())])
    op = {lab: srow(p, lab, 4, opa) for lab in dict.fromkeys(labs)}
    nia = r"GAAP income before income taxes \$"
    seg = t[re.search(nia, t).end():t.index("Tax effect of non-GAAP adjustments", re.search(nia, t).end())]
    sgl = re.search(r"Net (?:\(gains\) losses|losses \(gains\)) on strategic investments", seg).group(0)
    sg = srow(p, sgl, 4, nia)
    otl = re.search(r"Other\(1\)(?:, ?\(2\))?", seg).group(0)
    ot = srow(p, otl, 4, nia)
    gni = srow(p, "GAAP net income (loss)" if "GAAP net income (loss)" in seg else "GAAP net income", 4, nia)
    assert gni[2:4] == nix[2:4]
    oth = next((v for k, v in op.items() if k.startswith("Other")), [0.0] * 4)
    items = lambda c: {"restructuring": op.get("Restructuring", [0.0] * 4)[c],
                       "acquisition_transaction": op.get("Acquisition related transaction expense", [0.0] * 4)[c],
                       "other_operating": oth[c], "other_net_income": ot[c]}
    return rv, tex, tlx, oix, ptix, nix, epsx, shx, fcfx[4 if five else 2], items(2), items(3), (sg[2], sg[3])


def q4_rows(p):
    st = "Statements of Income (Loss)"
    rv, tex, tlx, oix, ptix, nix = [row(p, lab, st, 4) for lab in ("Net revenues", "Transaction expense", "Transaction and credit losses",
                                                                    "Operating income", "Income before income taxes", "Net income (loss)")]
    epsx = row(p, "Diluted", st, 4)
    shx = row(p, "Diluted", "Weighted average shares:", 4)
    fcfx = row(p, "Free cash flow", "Reconciliation of Operating Cash Flow to Free Cash Flow", 4)
    ls = lines(p)
    i0 = next(i for i, x in enumerate(ls) if x.startswith("GAAP operating income |"))
    i1 = next(i for i in range(i0, len(ls)) if ls[i].startswith("Total non-GAAP operating income adjustments"))
    op = {}
    for x in ls[i0 + 1:i1]:
        lab = re.sub(r"\(\d\)", "", x.split("|")[0]).strip()
        assert lab in ("Amortization of acquired intangible assets", "Restructuring", "Other"), (p, x)
        if lab != "Amortization of acquired intangible assets":
            op[lab] = cells(x)
            CHECK.setdefault(p, []).append(x)
    j0 = next(i for i, x in enumerate(ls) if x.startswith("GAAP income before income taxes |"))
    j1 = next(i for i in range(j0, len(ls)) if ls[i].startswith("Tax effect of non-GAAP adjustments"))
    sg = ot = None
    for x in ls[j0:j1]:
        lab = re.sub(r"\(\d\)", "", x.split("|")[0]).strip()
        if lab.startswith("Net (gains) losses on strategic investments"):
            sg = cells(x)
            CHECK.setdefault(p, []).append(x)
        elif lab == "Other":
            ot = cells(x)
            CHECK.setdefault(p, []).append(x)
    gni = row(p, "GAAP net income (loss)", "GAAP income before income taxes |", 4)
    assert gni[2:4] == nix[2:4] and sg and ot
    z = [0.0] * 4
    items = lambda c: {"restructuring": op.get("Restructuring", z)[c], "acquisition_transaction": 0.0,
                       "other_operating": op.get("Other", z)[c], "other_net_income": ot[c]}
    return rv, tex, tlx, oix, ptix, nix, epsx, shx, fcfx[2], items(2), items(3), (sg[2], sg[3])


for pr in prints:
    if pr["q"] != 4:
        continue
    p = path(next(a for s, a, _ in RELEASES if s == pr["source"]), "EX-99.1__*.rows.txt")
    rv, tex, tlx, oix, ptix, nix, epsx, shx, fcf_y, it, it_prior, sg = (q4_slides if pr["fy"] <= 2023 else q4_rows)(p)
    fy = pr["fy"]
    pr["fy_actual"] = {"fy": fy, "eps_gaap": epsx[2], "revenue_m": rv[2], "revenue_prior_m": rv[3], "diluted_shares_m": shx[2],
                       "pretax_m": ptix[2], "net_income_m": nix[2], "op_m": oix[2], "te_m": tex[2], "tl_m": tlx[2],
                       "revenue_usd_b": round(rv[2] / 1000, 4), "pretax_margin": round(ptix[2] / rv[2] * 100, 2),
                       "op_margin": round(oix[2] / rv[2] * 100, 2), "sales_growth": pct(rv[3], rv[2]),
                       "tax_rate": round((ptix[2] - nix[2]) / ptix[2], 4), "fcf_m": fcf_y,
                       "one_off_test": one_off(fy, nix[2], epsx[2], it, pr["source"], sg[0]),
                       "prior_year": {"fy": fy - 1, "eps_gaap": epsx[3], "revenue_m": rv[3], "net_income_m": nix[3],
                                      "diluted_shares_m": shx[3], "one_off_test": one_off(fy - 1, nix[3], epsx[3], it_prior, pr["source"], sg[1])}}

fa = {p["fy_actual"]["fy"]: p["fy_actual"] for p in prints if "fy_actual" in p}
assert {y: (a["eps_gaap"], a["one_off_test"]["kept"], a["prior_year"]["one_off_test"]["kept"]) for y, a in fa.items()} == {
    2021: (3.52, True, True), 2022: (2.09, True, True), 2023: (3.84, True, True), 2024: (3.99, True, True), 2025: (5.41, True, True)}, fa
# a 10-K's years equal its Q4 release's
for y, v in V.items():
    assert v["eps_reported"][str(y)] == fa[y]["eps_gaap"] and v["periods"][str(y)]["revenue_m"] == fa[y]["revenue_m"], y
# the Q4 2023 release's FY2023 'Other' benefit is the Happy Returns gain the release names (display)
q4_23 = next(x for x in prints if x["quarter"] == "Q4 2023")
q4_23["fy_actual"]["one_off_quote"] = quote(path(next(a for s_, a, _ in RELEASES if s_ == q4_23["source"]), "EX-99.1__*.rows.txt"),
                                            "$339 million in pre-tax gain, net of transaction costs, related to the sale of Happy Returns")
# the Q4 2025 release's 'Other' benefit: the tax benefit of a non-recurring internal legal entity restructuring (display)
q4_25 = next(x for x in prints if x["quarter"] == "Q4 2025")
q4_25["fy_actual"]["one_off_quote"] = quote(path(next(a for s_, a, _ in RELEASES if s_ == q4_25["source"]), "EX-99.1__*.rows.txt"),
                                            "consist primarily of tax benefit related to a non-recurring internal legal entity restructuring")
# the new non-GAAP methodology from 2024 includes stock-based compensation but still removes the amortization of acquired intangibles,
# which recurs: GAAP stands (display)
q1_24 = next(x for x in prints if x["quarter"] == "Q1 2024")
q1_24["guide"]["basis_quote"] = quote(path(next(a for s_, a, _ in RELEASES if s_ == q1_24["source"]), "EX-99.1__*.rows.txt"),
                                      "the Company’s non-GAAP results are based on a new methodology that includes the impact of "
                                      "stock-based compensation (SBC) expense and related employer payroll taxes.")

# ── the dividend: initiated with the Q3 2025 release, then declared in each release ────────────────────────────────────────────
dividends = []
for pr in prints:
    if (pr["fy"], pr["q"]) < (2025, 3):
        continue
    p = path(next(a for s_, a, _ in RELEASES if s_ == pr["source"]), "EX-99.1__*.rows.txt")
    m = re.search(r"declared a cash dividend of \$([\d.]+) per share on the Company’s common stock", stext(p))
    assert m, pr["quarter"]
    quote(p, m.group(0))
    rate = float(m.group(1))
    dividends.append({"published": pr["published"], "source": pr["source"], "quarterly": rate, "annual": round(rate * 4, 4),
                      "quote": m.group(0),
                      "note": "quarterly cash dividend declared in the release" + (" (the program's initiation)" if pr["q"] == 3 and pr["fy"] == 2025 else "")})
assert [d["quarterly"] for d in dividends] == [0.14] * 5, dividends
quote(path(RELEASES[15][1], "EX-99.1__*.rows.txt"), "approved the initiation of a quarterly cash dividend program")

# ── the non-earnings 8-Ks of the range (read by item text and exhibits): none guides a GAAP number ──────────────────────────────
adds = []
for acc, why, q in [
        ("0001633917-22-000075", "Item 7.01: PayPal services in Russia suspended; Russia and Ukraine were about 50 basis points of 2021 net "
         "revenues; no estimate of the effect, no guide", "We are unable to reasonably estimate the total potential financial impact"),
        ("0001193125-25-034283", "Items 5.02 and 7.01: the Investor Day medium-term outlook in transaction margin dollars and non-GAAP "
         "EPS growth only (non-GAAP, display only; the 2025 guidance reaffirmed)", "Company expects high single-digit transaction margin dollar (TM $) growth1 and low teens+ non-GAAP EPS growth by 2027"),
        ("0001193125-26-197533", "Items 5.02 and 7.01: a reorganization into three businesses and officer changes; no guided number",
         "PayPal will transition to a simplified three-business operating model")]:
    day, filed = published(acc)
    pp = path(acc, "EX-99.1__*.rows.txt") if acc != "0001633917-22-000075" else path(acc, "8-K__*.rows.txt")
    quote(pp, q)
    adds.append({"accession": acc, "published": day, "filed": filed, "why": why})
# the Q1 2024 release's second exhibit recasts 2021-2023 to the new non-GAAP methodology (non-GAAP, display only)
others = sorted(a for a, r in FILINGS.items() if r[2] == "8-K" and PREV_CUT < r[0] <= CUT
                and a not in {x["accession"] for x in adds} and a not in {a for _, a, _ in RELEASES})
assert all(set(FILINGS[a][5].split(",")) <= {"1.01", "1.02", "2.03", "5.02", "5.03", "5.07", "7.01", "8.01", "9.01"} for a in others), \
    [(a, FILINGS[a][5]) for a in others]
for a in others:
    day, filed = published(a)
    items = FILINGS[a][5]
    if "7.01" in items:   # each read: officer and director announcements only
        ex = glob.glob(os.path.join(SP, "eightk", a, "EX-99*.rows.txt")) + glob.glob(os.path.join(SP, "eightk", a, "8-K__*.rows.txt"))
        txt = " ".join(stext(x) for x in ex)
        assert not re.search(r"(?:EPS|earnings per (?:diluted )?share|revenue)[^.]{0,80}(?:expected|guidance)", txt, re.I), a
    adds.append({"accession": a, "published": day, "filed": filed,
                 "why": f"the 8-K's items {items}: officers, directors, by-laws, debt, credit facilities or vote results"
                        + (" (the 7.01 exhibits are officer and director announcements)" if "7.01" in items else "") + "; no guided number"})
adds.sort(key=lambda x: (x["published"], x["accession"]))

# ── theme readings (text only; the builder applies them from each live date) ──────────────────────────────────────────────────
themes = [{"theme": "CRYPTO", "published": v["published"], "source": v["source"], "quote": v["crypto_quote"],
           "own_quote": v["crypto_own_quote"]} for v in V.values()]
themes += [{"theme": "GENAI", "published": v["published"], "source": v["source"], "quote": v["ai_quote"], "in_scope": False}
           for v in V.values()]

# ── the vintages: three statement years, the earlier years carried, ten fiscal years to the latest ──────────────────────────────
prev = f["history_vintages"][-1]
assert prev["source"] == "PY7"
for y, v in V.items():
    for k in sorted(set(prev["eps_reported"]) - set(v["eps_reported"])):
        src = prev.get("carried", {}).get(k, prev["source"])
        v["periods"][k] = {**prev["periods"][k], "carried_from": src}
        v["eps_reported"][k] = prev["eps_reported"][k]
        v["revenue_usd_b"][k] = prev["revenue_usd_b"][k]
        v["diluted_shares_m"][k] = prev["diluted_shares_m"][k]
        v.setdefault("carried", {})[k] = src
    keep = lambda d: {k: d[k] for k in sorted(d) if int(k) > y - 10}
    v["periods"] = {k: v["periods"][k] for k in sorted(v["periods"]) if int(k) > y - 10}
    for key in ("eps_reported", "revenue_usd_b", "diluted_shares_m"):
        v[key] = keep(v[key])
    v["carried"] = {k: s for k, s in sorted(v["carried"].items()) if int(k) > y - 10}
    v["eps_normalized"] = dict(v["eps_reported"])
    v["eps_excluded"] = {}
    v["eps_before_excluded"] = {}
    v["normalization"] = (f"GAAP diluted EPS: {v['statement_years'][0]}-{v['statement_years'][-1]} from the FY{y} 10-K's statement of income "
                          "(Item 6 reserved), " + ", ".join(f"FY{k}" for k in v["carried"]) + " carried from the latest earlier vintage that "
                          "reports each; the ten fiscal years to the latest one")
    v["revenue_note"] += "; " + ", ".join(f"FY{k}" for k in v["carried"]) + " carried"
    v["pre_separation_quote"] = None
    v["one_off_test_quote"] = None
    prev = v
assert list(V[2025]["eps_reported"]) == [str(y) for y in range(2016, 2026)] and V[2025]["carried"]["2016"] == "PY7", V[2025]["carried"]
assert list(V[2021]["eps_reported"]) == [str(y) for y in range(2015, 2022)] and V[2021]["carried"] == {
    "2015": "PY6", "2016": "PY7", "2017": "PY7", "2018": "PY7"}, V[2021]["carried"]

f["sources"] = dict(sorted({**f["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
f["history_vintages"] += list(V.values())
f["prints"] += prints
f["no_dividend"] += [{"published": v["published"], "source": v["source"], "quote": v["no_dividend_quote"]}
                     for v in V.values() if v["no_dividend_quote"]]
f["dividends"] += dividends
f["adds_nothing"] += adds
f["themes"] += themes
f["_doc"] += (" | 2022-2026: generated by retro/generators/pypl/gen_pypl_2226.py (the FY2021-FY2025 10-Ks, the releases Q4 2021 to Q3 "
              "2026; retro/README.md, \"PYPL 2022-2026\")")
for k in ("history_vintages", "prints", "no_dividend", "dividends"):
    ds = [x["published"] for x in f[k]]
    assert ds == sorted(ds), k
out = A.out or os.path.join(REPO, "retro", "facts", "PYPL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pypl_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"base sheet sha256[:16] {base_hash} (expected {BASE_HASH})")
print(f"{out}: +{len(prints)} prints, +{len(SOURCES)} sources, +5 vintages, +{len(dividends)} dividends, +{len(adds)} other 8-Ks; "
      f"{ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    g = pr["guide"]
    qg = g["q_guide"]
    print(pr["quarter"], pr["published"], pr["release_time"][:30], pr["sales_pct"], pr.get("sales_fxn_pct"), pr["tpv_pct"],
          pr["accounts_pct"], pr["txn_margin_bp"], pr["op_margin_bp"], pr["raw"]["eps_q"],
          "| FY", g["fy"], g.get("eps_gaap") or g.get("eps_words"), "Q", qg["rev_fxn"], qg["rev_spot"], qg.get("rev_words", ""))
for y, a in fa.items():
    t = a["one_off_test"]
    print(y, a["eps_gaap"], t["listed_charges_m"], t["listed_benefits_m"], t["net_income_m"], t["strategic_investments_m"], t["items_m"])
