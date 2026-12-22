#!/usr/bin/env python3
"""Extend retro/facts/ABBV.json (AbbVie Inc., CIK 1551152, NYSE: ABBV) with 2018-2021 from the company's own filings.

The 2008-2017 sheet (gen_abbv.py, then gen_abbv_1417.py) is the base: every earlier source, vintage, print, guide, dividend, program,
deal, theme reading and the rule-T block are asserted unchanged, and this script only appends (retro/README.md, "ABBV 2018-2021"). As
before, every figure is read from its own labelled row under an anchored heading (the row string goes on the verbatim checklist), every
rate, margin and one-off test is computed here, never typed, every identity a statement carries is asserted, and every quoted sentence
is asserted word for word in its own filing. Only filings accepted on or before 2021-12-31 are read. Read: the sixteen earnings releases
from Q4 2017 to Q3 2021 (each key product revenue table's total row, statement of earnings, reconciliation of specified items and
full-year outlook paragraph; for the Q4 releases the twelve-month reconciliation; for the releases with a large exclusion the year-to-date
and quarter reconciliations, for the one-off estimate), the FY2017-FY2020 10-Ks (Item 6 where printed, the statements of earnings and
cash flows, the MD&A's U.S. and international net revenues, the business, HUMIRA share and HUMIRA patent sentences, the risk-factor
headings and the words the live themes name), the 10-Qs and releases for the dividend and repurchase sentences, and every other 8-K of
the range by its item text and exhibits (the Allergan agreement and completion; the rest add nothing).

    python3 retro/tools/edgar.py index 1551152 DIR
    python3 retro/tools/edgar.py fetch 1551152 DIR --from 2012-06-01 --to 2021-12-31 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-1 S-1/A
    python3 -I retro/generators/abbv/gen_abbv_1821.py --filings DIR              # appends to retro/facts/ABBV.json
    python3 -I retro/generators/abbv/gen_abbv_1821.py --filings DIR --check      # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py DIR/checklist_abbv_1821.json

Later ranges (2022-2026 on) append with their own generator, asserting this sheet's facts unchanged.
"""
import argparse
import copy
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
_ap.add_argument("--check", action="store_true", help="compare with the committed sheet instead of writing it")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(REPO, "retro", "facts", "ABBV.json")
START, CUT = "2018-01-01", "2021-12-31"
ET = ZoneInfo("America/New_York")
CIK = 1551152
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "guides", "dividends", "no_dividend", "buyback_programs",
         "events", "splits", "distributions", "company_names", "theme_reads", "adds_nothing", "deals")


def base_of(f):
    """The 2008-2017 part of a sheet: every fact published before 2018."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        if k in b:
            b[k] = [x for x in b[k] if x["published"] < START]
    b["_doc"] = b["_doc"].split(" Extended to 2021")[0]
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2018-2021: run with --check"
BASE0 = copy.deepcopy(BASE)
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u200b", "").replace("\xa0", " ")).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    assert norm(s) in joined(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


_END = r".*?(?<!\bU\.S)(?<!\b[A-Z][a-z]{2})(?<!\ba\.m)(?<!\bp\.m)(?<!\bNo)(?<!\bInc)\.(?=\s+[A-Z“(•·◦]|$)"


def sent(p, start):
    """The sentence of P (its rows joined) that begins with START (a period followed by a space and a capital, or the end, closes
    it; a sentence may run over a row break, as the releases' dividend paragraphs do)."""
    m = re.search(re.escape(norm(start)) + _END, joined(p))
    assert m, (p, start)
    return quote(p, m.group(0))


def sent_re(p, rx):
    m = re.search(rx + _END, joined(p))
    assert m, (p, rx)
    return quote(p, m.group(0))


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    out = []
    parts = x.split("|")[1:]
    for k, c in enumerate(parts):
        c = c.strip()
        nxt = parts[k + 1].strip() if k + 1 < len(parts) else ""
        if not c or c.endswith("%") or c.startswith(")") or nxt.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def find(p, pred, start=0):
    ls = lines(p)
    for i in range(start, len(ls)):
        if pred(ls[i]):
            return i
    raise AssertionError((p, start))


def lrow(p, pattern, start=0, n=1):
    """The first row at or after START whose label matches PATTERN (a regex on the whole label); its numeric cells."""
    ls = lines(p)
    for i in range(start, len(ls)):
        if re.fullmatch(pattern, ls[i].split("|")[0].strip()):
            CHECK.setdefault(p, []).append(ls[i])
            v = cells(ls[i])
            assert len(v) >= n, (p, pattern, v)
            return v
    raise AssertionError((p, pattern, start))


def has_row(p, pattern, start=0, stop=None):
    ls = lines(p)
    return any(re.fullmatch(pattern, x.split("|")[0].strip()) for x in ls[start:stop])


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert START <= r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
SOURCES = {}
_SID = [38]   # ABBV1-ABBV37 are the 2008-2017 sources


def source(acc, doc, title):
    day, filed = published(acc)
    sid = f"ABBV{_SID[0]}"
    _SID[0] += 1
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
                           f"{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return sid, day


# the one-off tests (the AAPL FY2002 test and its mirror), on the items each Q4 release's twelve-month reconciliation lists, after tax as
# the release states them (as decided in 2014-2017); amortization of intangibles, acquired IPR&D, the collaboration upfront and milestone
# payments and the change in fair value of contingent consideration recur (the 2013 reading of the adjusted EPS), so they are not
# one-offs; every other specified item (impairments, litigation, acquisition and integration costs, restructuring, the 2018 charitable
# contribution, tax items, the Reata divestiture, "Other") is
RECURRING = {"Intangible asset amortization", "Acquired IPR&D", "R&D", "Calico collaboration", "Milestones and other R&D expenses",
             "Change in fair value of contingent consideration"}
ONE_OFF = {"Litigation reserves", "Litigation matters", "Intangible asset impairment", "Stemcentrx-related impairment",
           "U.S. tax reform repatriation tax", "Other impacts related to tax law change", "Impacts of U.S. tax reform",
           "Impacts related to tax law changes", "Tax audit settlement", "Tax audit settlements", "Acquisition related costs",
           "Acquisition and integration costs", "Charitable contributions", "Restructuring", "Reata divestiture", "Other"}


def one_off(fy, ni_m, eps, items, src, rec_labels):
    charges = sum(v for v in items.values() if v > 0)
    benefits = -sum(v for v in items.values() if v < 0)
    loss = eps <= 0
    distorted = (not loss) and (charges > ni_m if charges >= benefits else benefits > ni_m - benefits)
    return {"fy": fy, "net_income_m": ni_m, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items,
            "eps_gaap": eps, "loss": loss, "distorted": distorted, "kept": not loss and not distorted, "source": src,
            "basis": "after tax, as the Q4 release's twelve-month reconciliation states them; recurring items left out: "
                     + ", ".join(sorted(rec_labels))}


def recon(p, tag):
    """The specified items of the reconciliation section headed TAG (e.g. '12M18'): {label: (pre-tax, after-tax, EPS)}."""
    i0 = find(p, lambda x: x == tag)
    i1 = find(p, lambda x: x.startswith("As reported (GAAP)"), i0)
    i2 = find(p, lambda x: x.startswith("As adjusted (non-GAAP)"), i1)
    out = {}
    for x in lines(p)[i1 + 1:i2]:
        if x.startswith("Adjusted for specified items"):
            continue
        lab = x.split("|")[0].strip()
        assert lab in RECURRING or lab in ONE_OFF, (p, tag, lab, "a specified item with no reading yet")
        v = [c.strip() for c in x.split("|")[1:]]
        v = [None if c in ("—", "--") else num(c) for c in v]
        out[lab] = v
        CHECK.setdefault(p, []).append(x)
    rep = cells(lines(p)[i1])
    adj = cells(lines(p)[i2])
    CHECK.setdefault(p, []).extend([lines(p)[i1], lines(p)[i2]])
    assert abs(rep[1] + sum(v[1] for v in out.values()) - adj[1]) < 2, (tag, rep, adj, out)
    return out, rep, adj


def pcts(c):
    if c.replace(" ", "") in ("—%", "—"):   # a change the table prints as a dash: none
        return 0.0
    m =re.fullmatch(r"(\()?(-?[\d.]+)%?(\))?%?", c.replace(" ", ""))
    assert m, c
    return -float(m.group(2)) if m.group(1) else float(m.group(2))


def ktable(p, i_head):
    """The key product revenue table's total row after the heading at I_HEAD: U.S., international and total net revenues, and the U.S.,
    international operational, international reported, total operational and total reported growth (adjusted where the row says).
    Three layouts: to Q1 2020 'International | Total' (U.S., Int'l operational, Int'l reported, Total operational, Total reported);
    Q2 2020 to Q1 2021 'Reported | Comparable Operational' (the comparable figures pro forma for Allergan, unused: operational growth is
    not published on its own, so the reported growth stands in, flagged); from Q2 2021 'Reported | Operational' (U.S., Int'l and Total
    reported, then Int'l and Total operational)."""
    ls = lines(p)
    i = find(p, lambda x: re.match(r"(TOTAL SALES|NET REVENUES|TOTAL NET REVENUES|ADJUSTED NET REVENUES) ?(\(?[a-d]\)?)? ?\|", x)
             is not None, i_head)
    raw = ls[i]
    CHECK.setdefault(p, []).append(raw)
    s = re.sub(r"\(\s*([\d.]+)\s*\|\s*\)%", r"(\1%)", raw)
    s = re.sub(r"\(([\d.]+)\)%", r"(\1%)", s)
    s = re.sub(r"(\d)\s+%", r"\1%", s)
    parts = [c.strip() for c in s.split("|")]
    label = re.sub(r"\s*(\(?[a-d]\)?)$", "", parts[0])
    vals = [num(c) for c in parts[1:4]]
    ps = [pcts(c) for c in parts[4:]]
    head2 = ls[i - 2]
    assert abs(vals[0] + vals[1] - vals[2]) < 1.5, (p, raw, vals)
    if head2.startswith("Net Revenues (in millions)") and "Comparable Operational" in head2:
        assert len(ps) == 6, (p, raw)
        layout, kp = "comparable", [ps[0], ps[1], ps[1], ps[2], ps[2]]
    elif head2.startswith("Net Revenues (in millions)") and "Reported | Operational" in head2:
        assert len(ps) == 5, (p, raw)
        layout, kp = "reported-operational", [ps[0], ps[3], ps[1], ps[4], ps[2]]
    else:
        assert head2.startswith("Net Revenues (in millions) | International | Total") and len(ps) == 5, (p, head2, raw)
        layout, kp = "international-total", ps
    CHECK.setdefault(p, []).append(head2)
    adjusted = "ADJUSTED" in label
    return label, vals, kp, adjusted, raw, layout


def statement(p, cols):
    """The consolidated statement of earnings' rows, the first COLS columns (net earnings attributable to AbbVie where the statement
    splits off a noncontrolling interest, from 2020)."""
    i = find(p, lambda x: x.startswith("Consolidated Statements of Earnings"))
    g = lambda pat: lrow(p, pat, i, cols)[:cols]
    ni_pat = (r"Net earnings( \(loss\))? attributable to AbbVie Inc\." if has_row(p, r"Net earnings( \(loss\))? attributable to AbbVie Inc\.", i)
              else r"Net earnings( \(loss\))?")
    return {"ns": g(r"Net (sales|revenues)"), "cos": g(r"Cost of products sold"), "oi": g(r"Operating earnings( \(loss\))?"),
            "pti": g(r"(Earnings|Earnings \(loss\)) before income tax(es| expense)?"), "ni": g(ni_pat),
            "eps": g(r"Diluted earnings( \(loss\))? per share( attributable to AbbVie Inc\.)?"),
            "sh": g(r"(Average|Weighted-average) diluted shares outstanding")}


def derived(r):
    gm = lambda n, c: (n - c) / n * 100
    om = lambda o, n: o / n * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "gross_margin": round(gm(r["ns_m"], r["cos_m"]), 2),
            "gross_margin_bp": round((gm(r["ns_m"], r["cos_m"]) - gm(r["ns_prior_m"], r["cos_prior_m"])) * 100, 1),
            "op_margin": round(om(r["oi_m"], r["ns_m"]), 2),
            "op_margin_bp": round((om(r["oi_m"], r["ns_m"]) - om(r["oi_prior_m"], r["ns_prior_m"])) * 100, 1)}


ADJ_WHY_CC = ("the adjusted figure excludes intangible asset amortization, acquired IPR&D, collaboration payments and the change in "
              "fair value of contingent consideration, which recur: unused (the AVGO, PFE, V, LLY and AMGN rule, as decided in 2013)")

# ── the releases: (accession, quarter, q, fiscal year) ─────────────────────────────────────────────────────────────────────────
RELEASES = [
    ("0001551152-18-000008", "Q4 2017", 4, 2017), ("0001551152-18-000020", "Q1 2018", 1, 2018),
    ("0001551152-18-000029", "Q2 2018", 2, 2018), ("0001551152-18-000038", "Q3 2018", 3, 2018),
    ("0001551152-19-000004", "Q4 2018", 4, 2018), ("0001551152-19-000012", "Q1 2019", 1, 2019),
    ("0001551152-19-000021", "Q2 2019", 2, 2019), ("0001551152-19-000026", "Q3 2019", 3, 2019),
    ("0001551152-20-000004", "Q4 2019", 4, 2019), ("0001551152-20-000010", "Q1 2020", 1, 2020),
    ("0001551152-20-000019", "Q2 2020", 2, 2020), ("0001551152-20-000029", "Q3 2020", 3, 2020),
    ("0001551152-21-000003", "Q4 2020", 4, 2020), ("0001551152-21-000013", "Q1 2021", 1, 2021),
    ("0001551152-21-000021", "Q2 2021", 2, 2021), ("0001551152-21-000028", "Q3 2021", 3, 2021)]
# each release's full-year GAAP EPS guide: (guided year, GAAP range, adjusted range, start of the GAAP sentence, start of the adjusted
# sentence, the revenue guide: ("usd_b", level, quote start) or ("pct", growth, quote start) or None, the start of a sentence that
# supersedes earlier guidance or None, a note or None)
GUIDES = {
    "Q4 2017": (2018, [6.45, 6.55], [7.33, 7.43], "GAAP diluted EPS for the full-year 2018 is expected to be between",
                "AbbVie is raising its previously announced adjusted EPS guidance range for the full-year 2018",
                ("usd_b", 32.0, "Provides 2018 Guidance for Revenue of Approaching $32 Billion, Reflecting Industry-Leading Top-Line Growth of "
                                "Approximately 13 Percent"), None,
                "the GAAP range includes 'a one-time net tax benefit related to the timing of the phase in of provisions of the new "
                "legislation on certain subsidiaries', used as published"),
    "Q1 2018": (2018, [6.82, 6.92], [7.66, 7.76], "AbbVie is updating its GAAP diluted EPS for the full-year 2018", None, None, None, None),
    "Q2 2018": (2018, [6.47, 6.57], [7.76, 7.86], "AbbVie is updating its GAAP diluted EPS guidance for the full-year 2018", None, None,
                None, None),
    "Q3 2018": (2018, [6.43, 6.45], [7.90, 7.92], "AbbVie is updating its GAAP diluted EPS guidance for the full-year 2018", None, None,
                None, None),
    "Q4 2018": (2019, [7.39, 7.49], [8.65, 8.75], "AbbVie is issuing GAAP diluted EPS guidance for the full-year 2019", None, None, None,
                "the GAAP range 'does not reflect non-cash charges for contingent consideration adjustments related to the expected "
                "approval of risankizumab', a recurring item (the 2013 reading), used as published"),
    "Q1 2019": (2019, [7.26, 7.36], [8.73, 8.83], "AbbVie is raising its GAAP diluted EPS guidance for the full-year 2019", None, None,
                None, None),
    "Q2 2019": (2019, [5.69, 5.79], [8.82, 8.92], "AbbVie is updating its GAAP diluted EPS guidance for the full-year 2019", None, None,
                None, None),
    "Q3 2019": (2019, [5.08, 5.10], [8.90, 8.92], "AbbVie is updating its GAAP diluted EPS guidance for the full-year 2019", None, None,
                None, None),
    "Q4 2019": (2020, [7.66, 7.76], [9.61, 9.71], "AbbVie is issuing its standalone GAAP diluted EPS guidance for the full-year 2020",
                None, ("pct", 8.0, "AbbVie expects standalone revenue growth approaching 8.0 percent on an operational basis."), None,
                "standalone: the pending Allergan acquisition out, used as published (the UPS and OKE pending-deal rule)"),
    "Q1 2020": (2020, [7.60, 7.70], [9.61, 9.71], "AbbVie is updating its standalone GAAP diluted EPS guidance for the full-year 2020",
                None, None, None, "standalone: the pending Allergan acquisition out, used as published (the pending-deal rule)"),
    "Q2 2020": (2020, [4.12, 4.22], [10.35, 10.45], "AbbVie is issuing combined company GAAP diluted EPS guidance for the full-year 2020",
                None, None, "Combined company guidance supersedes previously issued standalone guidance.",
                "combined company: Allergan's results from May 8, 2020, as published"),
    "Q3 2020": (2020, [3.89, 3.91], [10.47, 10.49], "AbbVie is updating its GAAP diluted EPS guidance for the full-year 2020", None, None,
                None, None),
    "Q4 2020": (2021, [6.69, 6.89], [12.32, 12.52], "AbbVie is issuing its GAAP diluted EPS guidance for the full-year 2021", None, None,
                None, None),
    "Q1 2021": (2021, [7.27, 7.47], [12.37, 12.57], "AbbVie is raising its GAAP diluted EPS guidance for the full-year 2021", None, None,
                None, None),
    "Q2 2021": (2021, [6.04, 6.14], [12.52, 12.62], "AbbVie is updating its GAAP diluted EPS guidance for the full-year 2021", None, None,
                None, None),
    "Q3 2021": (2021, [6.29, 6.33], [12.63, 12.67], "AbbVie is raising its GAAP diluted EPS guidance for the full-year 2021", None, None,
                None, None),
}
QWORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
QEND = {1: ("March 31",), 2: ("June 30",), 3: ("Sept. 30", "September 30"), 4: ("Dec. 31", "December 31")}
prints, fy_tests, sids = [], {}, {}
for acc, quarter, qn, fy in RELEASES:
    # the release is exhibit 99.1 (exhibit 99 in Q3 2018); from Q2 2020 an exhibit 99.2 holds a quarterly trend table (display, unread)
    p = path(acc, "EX-99.1__*.rows.txt" if glob.glob(os.path.join(SP, "eightk", acc, "EX-99.1__*")) else "EX-99__*.rows.txt")
    sid, day = source(acc, p, f"AbbVie Inc. 8-K (Items 2.02, 9.01), exhibit 99.1: {quarter} results press release")
    sids[quarter] = (sid, p, day)
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert (t.hour, t.minute) < (9, 30), (acc, "every release of the range was filed before the open")
    call = sent(p, "AbbVie will host an investor conference call today at 8:00 a.m. Central time")
    assert f"{QWORD[qn]}-quarter" in call, (quarter, call)
    i_k = find(p, lambda x: x.startswith("Quarter Ended") and any(e in x for e in QEND[qn]) and str(fy) in x)
    label, kv, kp, adjusted, kraw, layout = ktable(p, i_k)
    st = statement(p, 2 if qn == 1 else 4)
    i_st = find(p, lambda x: x.startswith("Consolidated Statements of Earnings"))
    ns, cos, oi, pti, ni, eps, sh = (st[k] for k in ("ns", "cos", "oi", "pti", "ni", "eps", "sh"))
    r = {"ns_m": ns[0], "ns_prior_m": ns[1], "cos_m": cos[0], "cos_prior_m": cos[1], "oi_m": oi[0], "oi_prior_m": oi[1],
         "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": ni[0], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0],
         "us_m": kv[0], "us_prior_m": None, "intl_m": kv[1], "intl_prior_m": None}
    d = derived(r)
    if not adjusted:
        assert kv[2] == ns[0] and abs(d["sales_pct"] - kp[4]) <= 0.1, (quarter, kv, ns, d["sales_pct"], kp)
    i_ad = find(p, lambda x: x.startswith("As adjusted (non-GAAP)"))
    adj_eps = cells(lines(p)[i_ad])[-1]
    CHECK.setdefault(p, []).append(lines(p)[i_ad])
    i_rep = find(p, lambda x: x.startswith("As reported (GAAP)"))
    assert cells(lines(p)[i_rep])[-1] == eps[0], (quarter, "the reconciliation's GAAP EPS is the statement's")
    gfy, gaap, adj, gstart, astart, revg, supersede, gnote = GUIDES[quarter]
    gq = sent(p, gstart)
    assert (f"${gaap[0]:.2f} to ${gaap[1]:.2f}" in gq or f"${gaap[0]:.2f} and ${gaap[1]:.2f}" in gq), (quarter, gq)
    if astart:
        aq = sent(p, astart)
    else:
        aq = sent_re(p, r"The (combined )?company(’|')s (standalone )?" + str(gfy) + r" adjusted diluted EPS guidance excludes")
    if quarter != "Q4 2017":
        aq2 = sent_re(p, r"The (combined )?company(’|')s (standalone )?" + str(gfy) + r" adjusted diluted EPS guidance excludes")
        assert aq2 == aq or astart, quarter
    j = joined(p)
    for v in adj:
        assert f"${v:.2f}" in j, (quarter, v)
    guide = {"fy": gfy, "eps": gaap, "basis": "diluted", "eps_adjusted": adj, "quotes": [gq], "adj_quote": aq, "adj_why": ADJ_WHY_CC}
    if gnote:
        guide["note"] = gnote
    if revg:
        kind, val, rstart = revg
        guide["rev_quote"] = quote(p, rstart)
        if kind == "usd_b":
            guide["rev_guide_usd_b"] = val
            assert f"${val:g} Billion" in guide["rev_quote"], (quarter, guide["rev_quote"])
        else:
            guide["rev_guide_pct"] = val
            assert f"{val:.1f} percent on an operational basis" in guide["rev_quote"], (quarter, guide["rev_quote"])
    if supersede:
        guide["rev_superseded"] = quote(p, supersede)
    mid = sum(gaap) / 2
    gap = round(sum(adj) / 2 - mid, 4)
    if gap >= mid:
        # the whole exclusion is not under the midpoint: estimate its one-offs from the filings public that day, as for Q3 2014 (the
        # stated exclusion per share less the recurring items of the year-to-date reconciliation and the remaining quarters'
        # amortization at the latest quarter's rate; any recurring item of the rest of the year left in, which overstates the one-offs)
        stated = float(re.search(r"excludes \$([\d.]+) per share", aq).group(1))
        assert abs(stated - gap) < 0.011, (quarter, stated, gap)
        ytd, _, _ = recon(p, f"{qn * 3}M{fy % 100}")
        qtr, _, _ = recon(p, f"{qn}Q{fy % 100}")
        rec_ytd = round(sum(v[2] for k, v in ytd.items() if k in RECURRING), 2)
        rest = round((4 - qn) * qtr["Intangible asset amortization"][2], 2)
        oneoffs = round(stated - rec_ytd - rest, 2)
        guide["one_off_estimate"] = {"stated_exclusion": stated, f"recurring_{qn * 3}m": rec_ytd,
                                     f"amortization_q{qn + 1}_q4": rest, "one_offs": oneoffs, "midpoint": round(mid, 4),
                                     "passes": oneoffs <= mid}
        assert oneoffs <= mid, (quarter, oneoffs, mid, "a range that fails the one-off test: decide its encoding first")
    pr = {"quarter": quarter, "fy": fy, "q": qn, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + f"; '{call}'",
          "raw": r, **d, "us_pct": kp[0], "intl_pct": kp[2], "intl_xc_pct": kp[1], "sales_xc_pct": kp[3],
          "xc_note": ({"international-total": f"operational (excluding exchange rate fluctuations) as the release states it ({kp[3]:+.1f}%; "
                                              f"reported {kp[4]:+.1f}%)",
                       "reported-operational": f"operational (excluding exchange rate fluctuations) as the release states it ({kp[3]:+.1f}%; "
                                               f"reported {kp[4]:+.1f}%)",
                       "comparable": f"reported ({kp[4]:+.1f}%, Allergan in from its 2020-05-08 close as published): the release states "
                                     "growth excluding exchange only as 'Comparable Operational', which includes Allergan's results in "
                                     "both years as if acquired on 2019-01-01 (pro forma, unused), so the reported growth stands in for "
                                     "the growth excluding exchange, U.S. and international alike"}[layout]
                      + (f"; the table's '{label}' excludes specified items from net revenues, as its note says, so U.S. and total growth "
                         "are on that basis" if adjusted else "")),
          "shares_note": "average diluted shares outstanding",
          "eps_adjusted": adj_eps, "eps_adjusted_why": ADJ_WHY_CC,
          "next_print": f"{['Q1', 'Q2', 'Q3', 'Q4'][qn % 4]} {fy + (1 if qn == 4 else 0)} results (the release date was not yet public)",
          "guide": guide}
    if qn == 4:
        tag = f"12M{fy % 100}"
        items, rep, _ = recon(p, tag)
        assert rep[2] == eps[2] and rep[1] == ni[2], (quarter, rep, eps, ni)
        one = {k: v[1] for k, v in items.items() if k not in RECURRING}
        test = one_off(fy, ni[2], eps[2], one, sid, [k for k in items if k in RECURRING])
        fy_tests[fy] = test
        pr["fy_actual"] = {"fy": fy, "eps_gaap": eps[2], "revenue_m": ns[2], "revenue_prior_m": ns[3], "net_income_m": ni[2],
                           "diluted_shares_m": sh[2], "op_margin": round(st["oi"][2] / ns[2] * 100, 2),
                           "pretax_margin": round(st["pti"][2] / ns[2] * 100, 2),
                           "tax_rate": round(lrow(p, r"Income tax expense( \(benefit\))?", i_st, 4)[2] / st["pti"][2], 4),
                           "sales_growth": pct(ns[3], ns[2]), "one_off_test": test, "excluded": not test["kept"]}
        assert test["kept"], (quarter, test, "an excluded year needs its reason written first")
    prints.append(pr)

print([p["sales_xc_pct"] for p in prints])
print([p["us_pct"] for p in prints])
assert {y: t["kept"] for y, t in fy_tests.items()} == {2017: True, 2018: True, 2019: True, 2020: True}

# ── the 10-K vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = [("0001551152-18-000014", 2017), ("0001551152-19-000008", 2018), ("0001551152-20-000007", 2019), ("0001551152-21-000008", 2020)]
v_prev = copy.deepcopy(BASE["history_vintages"][-1])
vintages = []
THEMES = {}
TWORDS = ("cloud", "e-commerce", "online", "streaming", "climate", "greenhouse", " oil ", "petroleum", "electric vehicle", "battery",
          "crypto", "blockchain", "bitcoin", "digital currenc")
for acc, fy in TENK:
    K = path(acc, "10-K__*.rows.txt")
    i6s = [i for i, x in enumerate(lines(K)) if re.match(r"ITEM 6\. ?SELECTED FINANCIAL DATA", x, re.I)]
    item6 = bool(i6s) and any(x.startswith("as of and for the years ended December 31") for x in lines(K)[max(i6s):max(i6s) + 5])
    sid, day = source(acc, K, f"AbbVie Inc. Form 10-K for fiscal {fy} (Item 1, Item 1A, "
                               + ("Item 6 Selected Financial Data, " if item6 else "") + "Item 7 MD&A, Item 8 statements)")
    i_st = max(i for i, x in enumerate(lines(K)) if x == "Consolidated Statements of Earnings")
    ni_pat = (r"Net earnings attributable to AbbVie Inc\." if has_row(K, r"Net earnings attributable to AbbVie Inc\.", i_st, i_st + 40)
              else r"Net earnings")
    st = {k: dict(zip([fy, fy - 1, fy - 2], lrow(K, pat, i_st, 3)[:3])) for k, pat in
          (("ns", r"Net (sales|revenues)"), ("cos", r"Cost of products sold"), ("oi", r"Operating earnings"),
           ("pti", r"Earnings before income tax(es| expense)?"), ("tax", r"Income tax expense( \(benefit\))?"), ("ni", ni_pat),
           ("eps", r"Diluted earnings per share( attributable to AbbVie Inc\.)?"),
           ("sh", r"Weighted-average diluted shares outstanding"))}
    if item6:
        hdr = find(K, lambda x: x.startswith("as of and for the years ended December 31"), max(i6s))
        yrs = [int(c) for c in cells(lines(K)[hdr])]
        assert yrs == list(range(fy, fy - 5, -1)), yrs
        sel = {k: dict(zip(yrs, lrow(K, pat, hdr, 5)[:5])) for k, pat in
               (("ns", r"Net (sales|revenues)"), ("ni", r"Net earnings ?(\([a-z]\))*"), ("eps", r"Diluted earnings per share ?(\([a-z]\))*"),
                ("sh", r"Weighted-average diluted shares outstanding ?(\([a-z]\))*"))}
        for y in (fy, fy - 1, fy - 2):
            for k in ("ns", "ni", "eps", "sh"):
                assert st[k][y] == sel[k][y], (fy, y, k)
    else:   # the FY2020 10-K prints no selected data: the statement's three years (the ACN FY21 rule), earlier years carried
        sel = {k: dict(st[k]) for k in ("ns", "ni", "eps", "sh")}
    i_cf = find(K, lambda x: x == "Cash flows from operating activities", i_st)
    ocf = lrow(K, r"Cash flows from operating activities", i_cf + 1, 1)[0]
    capex = lrow(K, r"Acquisitions of property and equipment", i_cf, 1)[0]
    _L = lines(K)
    i_us = next(i for i in range(len(_L) - 2) if _L[i].startswith("United States | ") and _L[i + 1].startswith("International | ")
                and _L[i + 2].startswith("Net revenues | "))
    us = lrow(K, r"United States", i_us, 3)[:3]
    intl = lrow(K, r"International", i_us, 3)[:3]
    assert us[0] + intl[0] == sel["ns"][fy] == lrow(K, r"Net revenues", i_us, 3)[0], (fy, us, intl)
    # the years the filing no longer prints, carried from the latest earlier vintage with their own source (the AWK and PYPL encoding)
    eps_n = {str(y): sel["eps"][y] for y in sorted(sel["eps"])}
    rev = {str(y): round(sel["ns"][y] / 1000, 4) for y in sorted(sel["ns"])}
    carried = {}
    for y, e in v_prev["eps_normalized"].items():
        if y not in eps_n and y not in v_prev.get("eps_excluded", {}):
            eps_n[y] = e
            carried[y] = v_prev.get("carried_from", {}).get(y, v_prev["source"])
    for y, e in v_prev["revenue_usd_b"].items():
        rev.setdefault(y, e)
    for y in sel["eps"]:
        if str(y) in v_prev["eps_normalized"] and y < fy:
            assert abs(v_prev["eps_normalized"][str(y)] - sel["eps"][y]) < 1e-9, (fy, y, "a year restated")
            assert abs(v_prev["revenue_usd_b"][str(y)] - round(sel["ns"][y] / 1000, 4)) < 1e-9, (fy, y, "a year's revenue restated")
    excluded = dict(v_prev.get("eps_excluded", {}))
    for y in excluded:
        eps_n.pop(y, None)
    # the ten fiscal years to the latest one ("Adding dates" step 4; the HON, UPS, WM, TMO and AWK rule): 2008 leaves with the FY2018
    # 10-K (every earlier vintage held ten years or fewer, so no earlier model changes)
    keep = lambda d: {y: x for y, x in d.items() if int(y) > fy - 10}
    eps_n, rev, carried, excluded = keep(eps_n), keep(rev), keep(carried), keep(excluded)
    tests = {str(y): fy_tests[y] for y in sorted(fy_tests) if y <= fy}
    assert all(t["kept"] for t in tests.values())
    shares = {str(y): sel["sh"][y] for y in sorted(sel["sh"]) if y >= 2013}
    for y, s in v_prev["diluted_shares_m"].items():
        shares.setdefault(y, s)
    shares = keep(shares)
    biz = quote(K, "AbbVie is a global, research-based biopharmaceutical company formed in 2013 following separation from Abbott "
                   "Laboratories (Abbott).")
    hum = sent(K, ("Humira" if fy == 2020 else "HUMIRA") + " accounted for approximately")
    life = sent(K, "The United States composition of matter patent for " + ("Humira" if fy == 2020 else "HUMIRA")
                + ", which is AbbVie's largest")
    pat = quote(K, "The expiration or loss of patent protection and licenses may adversely affect AbbVie's future revenues and operating "
                   "earnings.")
    bio = quote(K, "AbbVie's biologic products are subject to competition from biosimilars.")
    txt = " ".join(lines(K)).lower()
    assert "cyclical" not in txt, fy
    words = {w: txt.count(w) for w in TWORDS}
    assert not any(words.values()), (fy, words)
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": {str(y): {"issuer": "AbbVie Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12,
                              "revenue_m": sel["ns"][y], "net_income_m": sel["ni"][y], "eps_diluted": sel["eps"][y],
                              "eps_basis": "diluted EPS" + (" attributable to AbbVie Inc." if y >= 2020 else ""), "eps_pro_forma": None}
                     for y in sorted(sel["eps"])},
         "eps_basis": ("GAAP diluted EPS (Item 6)" if item6 else
                       "GAAP diluted EPS attributable to AbbVie Inc. (the statement of earnings; the 10-K prints no selected data)"),
         "eps_normalized": dict(sorted(eps_n.items())), "eps_excluded": excluded, "carried_from": dict(sorted(carried.items())),
         "one_off_tests": {**{k: t for k, t in v_prev["one_off_tests"].items() if k not in tests}, **tests},
         "revenue_usd_b": dict(sorted(rev.items())),
         "diluted_shares_m": dict(sorted(shares.items())),
         "distributed_shares_m": {k: s for k, s in v_prev["distributed_shares_m"].items()},
         "op_margin": {str(y): round(st["oi"][y] / st["ns"][y] * 100, 2) for y in (fy - 2, fy - 1, fy)},
         "prev_fy_op_margin": round(st["oi"][fy] / st["ns"][fy] * 100, 2),
         "check_pretax_margin": round(st["pti"][fy] / st["ns"][fy] * 100, 2), "check_year": fy,
         "tax_rate": round(st["tax"][fy] / st["pti"][fy], 4), "prev_fy_sales_growth": pct(st["ns"][fy - 1], st["ns"][fy]),
         "fcf_b": round((ocf - abs(capex)) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "groups": [["United States", us[0], pct(us[1], us[0])], ["International", intl[0], pct(intl[1], intl[0])]],
         "groups_basis": f"{fy} net revenues by region (the FY{fy} 10-K's MD&A)",
         "normalization": ("GAAP diluted EPS, each year from the latest 10-K that reports it (2009-2012 on the 1,577 million shares "
                           "distributed; the years the 10-K no longer prints carried from the latest earlier vintage; the ten fiscal "
                           "years to the latest one); every year passes the one-off tests on the items the filings list but FY2014 (the Shire transaction costs, after tax above its "
                           "net earnings: excluded, a gap); no filing publishes a year excluding only one-offs"),
         "revenue_note": (f"net revenues, the FY{fy} 10-K's selected data (earlier years carried)" if item6 else
                          f"net revenues, the FY{fy} 10-K's statement of earnings (2018-2020; earlier years carried)"),
         "shares_note": ("diluted weighted shares from 2013 (the years before carry the 1,577 million shares distributed, not a count); "
                         "the Pharmacyclics and Stemcentrx shares and the 2015, 2016 and 2018 repurchases in as published"
                         + ("; the shares issued for Allergan in as published" if fy >= 2020 else "")),
         "why_quotes": [biz, hum, life], "risk_quotes": [pat, bio], "theme_words": words}
    vintages.append(v)
    THEMES[sid] = (day, fy)
    v_prev = v
assert all("2014" not in v["eps_normalized"] for v in vintages)
print(vintages[-1]["eps_normalized"], vintages[-1]["carried_from"])

# ── the theme readings, on each 10-K's own words (every theme live by 2021-12-31 but OFFSHORE, which names IT services) ─────────
theme_reads = []
for sid, (day, fy) in THEMES.items():
    theme_reads += [
        {"theme": "CLOUD", "published": day, "source": sid,
         "reading": f"out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and the FY{fy} "
                    f"10-K contains no word 'cloud'"},
        {"theme": "ECOMMERCE", "published": day, "source": sid,
         "reading": f"out of scope: its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no word "
                    "'e-commerce' or 'online'"},
        {"theme": "STREAMING", "published": day, "source": sid,
         "reading": f"out of scope: its scope names linear TV networks and pay-TV bundles, and the FY{fy} 10-K contains no word 'streaming'"},
        {"theme": "ENERGY_TRANSITION", "published": day, "source": sid,
         "reading": (f"out of scope: its scope names oil, gas and coal reserves and refining, AbbVie holds neither, and the FY{fy} 10-K "
                     "contains no word 'climate', 'greenhouse', 'oil' or 'petroleum'")},
        {"theme": "EV", "published": day, "source": sid,
         "reading": (f"out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY{fy} 10-K contains "
                     "no words 'electric vehicle' or 'battery'")},
        {"theme": "CRYPTO", "published": day, "source": sid,
         "reading": (f"out of scope: its scope names payments networks, banks, exchanges and remittance, and the FY{fy} 10-K contains "
                     "no word 'crypto', 'blockchain', 'bitcoin' or 'digital currency'")}]

# ── dividends: each rate from the first filing that states it as declared ────────────────────────────────────────────────────
DIVS = [("10-K FY2017", 0.96, "On February 15, 2018, AbbVie announced that its board of directors declared an increase in the company's "
                              "quarterly cash dividend from $0.71 per share to $0.96 per share"),
        ("Q3 2018", 1.07, "AbbVie is announcing today that its board of directors declared an increase in the company’s quarterly cash"),
        ("Q3 2019", 1.18, "AbbVie is announcing today that its board of directors declared an increase in the company’s quarterly cash"),
        ("Q3 2020", 1.30, "AbbVie is announcing today that its board of directors declared an increase in the company’s quarterly cash"),
        ("Q3 2021", 1.41, "AbbVie is announcing today that its board of directors declared an increase in the company’s quarterly cash")]
dividends = []
K17 = path("0001551152-18-000014", "10-K__*.rows.txt")
for q, rate, start in DIVS:
    if q.startswith("10-K"):
        p, sid = K17, [s for s in SOURCES if SOURCES[s]["url"].endswith("abbv-20171231x10k.htm")][0]
        day = SOURCES[sid]["published"]
    else:
        sid, p, day = sids[q]
    s = sent(p, start)
    assert f"to ${rate:.2f} per share" in s, (q, s)
    dividends.append({"published": day, "source": sid, "quarterly": rate, "annual": round(rate * 4, 2), "quote": s,
                      "note": "the first filing that states the rate as declared (the latest declared quarterly rate, annualized)"})

# ── repurchase programs and the 2018 tender offer (text) ─────────────────────────────────────────────────────────────────────
buyback_programs = []
for q, txt, start in [
        ("10-K FY2017", "a new $10.0 billion stock repurchase program authorized on 2018-02-15",
         "On February 15, 2018, AbbVie's board of directors authorized a new $10.0 billion stock repurchase program"),
        ("Q1 2018", "a modified Dutch auction tender offer for up to $7.5 billion of its common stock, part of the $10 billion program",
         "AbbVie is announcing today that it plans to commence a tender offer to purchase for cash up to $7.5 billion"),
        ("Q4 2018", "a $5 billion increase to the existing stock repurchase program",
         "AbbVie announced its board of directors authorized a $5 billion increase to the company’s existing stock repurchase program")]:
    if q.startswith("10-K"):
        p, sid = K17, dividends[0]["source"]
        day = SOURCES[sid]["published"]
    else:
        sid, p, day = sids[q]
    buyback_programs.append({"published": day, "source": sid, "text": txt, "quote": sent(p, start)})

# ── deals: agreed (text while pending), then closed (in the figures as published) ─────────────────────────────────────────────
deals = []
for acc, item, name, status, start in [
        ("0001104659-19-037446", "1.01", "Allergan", "agreed", "On June 25, 2019, AbbVie issued the Rule 2.5 Announcement disclosing"),
        ("0001104659-20-058837", "2.01", "Allergan", "closed", "On May 8, 2020 (the “Closing Date”), AbbVie Inc. (“AbbVie”) completed")]:
    p = path(acc, "8-K__*.rows.txt")
    sid, day = source(acc, p, f"AbbVie Inc. 8-K (Item {item}): the {name} transaction, {status}")
    q = sent(p, start)
    deals.append({"published": day, "source": sid, "deal": name, "status": status, "quote": q[:400] + ("..." if len(q) > 400 else "")})

# ── filings that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────────
SPECIAL = {
    "0001104659-20-087827": "Items 2.02, 9.01: certain unaudited financial information on Allergan (its historical revenues recast to "
                            "AbbVie's conventions, the divested products out): the acquired company's figures, not a print of AbbVie's; "
                            "pro forma in effect, unused",
    "0001104659-20-061687": "Items 2.01, 9.01 (8-K/A): Allergan's financial statements and the unaudited pro forma condensed combined "
                            "information: pro forma, unused",
    "0001410578-19-001244": "Items 7.01, 9.01: the Irish Takeover Rules reports (PricewaterhouseCoopers UK, Morgan Stanley) on a profit "
                            "forecast 'previously publicly disclosed' for the third quarter and the year 2019; the filing states no "
                            "figure, so no guide (the forecast's own words were not in a filing)",
    "0001104659-21-003462": "Items 7.01, 9.01: an investor presentation of 2021-01-12 (long-term words: peak sales, the 2023 loss of "
                            "U.S. HUMIRA exclusivity, a return to growth in 2024): multi-year words, no figure for a guided year",
}
used = {acc for acc in FILINGS if any(SOURCES[s]["url"].split("/")[-2] == acc.replace("-", "") for s in SOURCES)}
adds_nothing = []
for acc, r in sorted(FILINGS.items(), key=lambda kv: kv[1][1]):
    if r[2] not in ("8-K", "8-K/A", "10-K", "10-K/A", "10-Q") or not (START <= r[0] <= CUT) or acc in used:
        continue
    if acc in SPECIAL:
        why = SPECIAL[acc]
    elif r[2] == "10-Q":
        why = "a 10-Q: read for the dividend and repurchase sentences (the releases are the prints)"
    elif "2.02" in (r[5] or ""):
        raise AssertionError(acc)
    else:
        why = f"Items {r[5]}: " + {"5.02": "officers and directors", "5.07": "the annual meeting's votes", "5.03": "the by-laws",
                                    "5.04": "a benefit plan's trading blackout", "2.06": "a material impairment (its charge is in the "
                                                                                         "Q4 2018 release's figures)"}.get(
            (r[5] or "").split(",")[0], "financing, notes, the Allergan scheme's and exchange offers' documents, regulatory "
                                        "clearances or a patent settlement: no print, guide, dividend or theme fact")
    day, filed = published(acc)
    adds_nothing.append({"accession": acc, "form": r[2], "published": day, "filed": filed, "why": why})

# ── assemble: append, every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2021 by retro/generators/abbv/gen_abbv_1821.py (retro/README.md, \"ABBV 2018-2021\"): the Q4 "
                            "2017 to Q3 2021 releases, the FY2017-FY2020 10-Ks, the dividends, the repurchase, tender-offer and Allergan "
                            "texts and the theme readings, appended; every 2008-2017 fact unchanged.")
F["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
F["history_vintages"] = BASE["history_vintages"] + vintages
F["prints"] = BASE["prints"] + prints
F["dividends"] = BASE["dividends"] + dividends
F["buyback_programs"] = BASE["buyback_programs"] + sorted(buyback_programs, key=lambda x: x["published"])
F["theme_reads"] = BASE["theme_reads"] + sorted(theme_reads, key=lambda x: x["published"])
F["adds_nothing"] = BASE["adds_nothing"] + adds_nothing
F["deals"] = BASE["deals"] + deals
for k in ("history_vintages", "prints", "guides", "dividends", "buyback_programs", "theme_reads", "deals"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert base_of(F) == BASE0, "an earlier fact changed"
out = json.dumps(F, indent=1, ensure_ascii=False) + "\n"
if A.check:   # the committed sheet cut back to 2021 (later ranges append after it)
    _c = copy.deepcopy(COMMITTED)
    _c["sources"] = {k: v for k, v in _c["sources"].items() if v["published"] <= CUT}
    for k in LISTS:
        if k in _c:
            _c[k] = [x for x in _c[k] if x["published"] <= CUT]
    _c["_doc"] = _c["_doc"].split(" Extended to 2026")[0]
    assert out == json.dumps(_c, indent=1, ensure_ascii=False) + "\n", "the committed sheet differs from the regenerated one"
    print("--check: the committed sheet is reproduced byte for byte")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
ck = os.path.join(SP, "checklist_abbv_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{len(prints)} prints, {len(vintages)} vintages, {len(dividends)} dividends, {len(deals)} deal facts, "
      f"{len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    print(pr["quarter"], pr["published"], {k: pr[k] for k in ("sales_pct", "sales_xc_pct", "us_pct", "intl_xc_pct", "gross_margin_bp",
                                                              "op_margin_bp")}, pr["raw"]["dil_sh_m"], pr["guide"]["fy"], pr["guide"]["eps"],
          pr["guide"].get("one_off_estimate", ""), (pr["fy_actual"]["eps_gaap"], pr["fy_actual"]["excluded"]) if "fy_actual" in pr else "")
for v in vintages:
    print(v["source"], v["published"], v["eps_normalized"], v["diluted_shares_m"], v["fcf_b"], v["groups"])
