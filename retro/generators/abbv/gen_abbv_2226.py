#!/usr/bin/env python3
"""Extend retro/facts/ABBV.json (AbbVie Inc., CIK 1551152, NYSE: ABBV) with 2022-2026 from the company's own filings.

The 2008-2021 sheet (gen_abbv.py, gen_abbv_1417.py, then gen_abbv_1821.py) is the base: every earlier source, vintage, print,
guide, dividend, program, deal, theme reading and the rule-T block are asserted unchanged, and this script only appends (retro/README.md,
"ABBV 2022-2026"). As before, every figure is read from its own labelled row under an anchored heading (the row string goes on the
verbatim checklist), every rate, margin and one-off test is computed here, never typed, every identity a statement carries is asserted,
and every quoted sentence is asserted word for word in its own filing. Only filings accepted on or before 2026-12-18 are read. Read: the
twenty earnings releases from Q4 2021 to Q3 2026 (each key product revenue table's total row and header, statement of earnings, first
reconciliation of specified items and full-year outlook paragraph; for the Q4 releases the twelve-month reconciliation), the
FY2021-FY2025 10-Ks (no selected data: the statements of earnings and cash flows, the MD&A's U.S. and international net revenues, the
business, Humira and patent sentences, the risk-factor sentences and the words the live themes name), the 10-Qs and releases for the
dividend and repurchase sentences, and every other 8-K of the range by its item text and exhibits (the quarterly acquired IPR&D and
milestones 8-Ks, the ImmunoGen, Cerevel and Apogee agreements and completions; the rest add nothing).

    python3 retro/tools/edgar.py index 1551152 DIR
    python3 retro/tools/edgar.py fetch 1551152 DIR --from 2012-06-01 --to 2026-12-18 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-1 S-1/A
    python3 -I retro/generators/abbv/gen_abbv_2226.py --filings DIR              # appends to retro/facts/ABBV.json
    python3 -I retro/generators/abbv/gen_abbv_2226.py --filings DIR --check      # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py DIR/checklist_abbv_2226.json

Later ranges append with their own generator, asserting this sheet's facts unchanged.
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
START, CUT = "2022-01-01", "2026-12-18"
ET = ZoneInfo("America/New_York")
CIK = 1551152
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "guides", "dividends", "no_dividend", "buyback_programs",
         "events", "splits", "distributions", "company_names", "theme_reads", "adds_nothing", "deals")


def base_of(f):
    """The 2008-2021 part of a sheet: every fact published before 2022."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        if k in b:
            b[k] = [x for x in b[k] if x["published"] < START]
    b["_doc"] = b["_doc"].split(" Extended to 2026")[0]
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2022-2026: run with --check"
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
_SID = [60]   # ABBV1-ABBV59 are the 2008-2021 sources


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
           "Acquisition and integration costs", "Charitable contributions", "Restructuring", "Reata divestiture", "Other",
           "Pylera divestiture", "Income tax items"}   # these two from ABBV 2022-2026 (the Reata and tax-settlement readings)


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
    ls = lines(p)   # (ABBV 2022-2026) the tag is '12M21' or, from the Q4 2022 release, a heading ('Twelve Months Ended December 31, 2022')
    i0 = next(i for i in range(1, len(ls)) if ls[i] == tag and ls[i - 1].endswith("Specified items impacted results as follows:"))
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

ADJ_WHY_22 = ("the adjusted figure excludes intangible asset amortization and the change in fair value of contingent consideration, which "
              "recur (from 2022 it keeps acquired IPR&D and milestones, the 8-K of 2022-04-21): unused (the AVGO, PFE, V, LLY and AMGN rule, "
              "as decided in 2013; the LLY 2022 reading)")

# ── the releases: (accession, quarter, q, fiscal year) ─────────────────────────────────────────────────────────────────────────
RELEASES = [
    ("0001551152-22-000003", "Q4 2021", 4, 2021), ("0001551152-22-000010", "Q1 2022", 1, 2022),
    ("0001551152-22-000026", "Q2 2022", 2, 2022), ("0001551152-22-000038", "Q3 2022", 3, 2022),
    ("0001551152-23-000006", "Q4 2022", 4, 2022), ("0001551152-23-000019", "Q1 2023", 1, 2023),
    ("0001551152-23-000028", "Q2 2023", 2, 2023), ("0001551152-23-000040", "Q3 2023", 3, 2023),
    ("0001551152-24-000007", "Q4 2023", 4, 2023), ("0001551152-24-000016", "Q1 2024", 1, 2024),
    ("0001551152-24-000026", "Q2 2024", 2, 2024), ("0001551152-24-000036", "Q3 2024", 3, 2024),
    ("0001551152-25-000011", "Q4 2024", 4, 2024), ("0001551152-25-000026", "Q1 2025", 1, 2025),
    ("0001551152-25-000036", "Q2 2025", 2, 2025), ("0001551152-25-000047", "Q3 2025", 3, 2025),
    ("0001551152-26-000004", "Q4 2025", 4, 2025), ("0001551152-26-000013", "Q1 2026", 1, 2026),
    ("0001551152-26-000023", "Q2 2026", 2, 2026), ("0001551152-26-000033", "Q3 2026", 3, 2026)]
# each release's full-year guide: (guided year, GAAP range or None, adjusted range, start of the GAAP sentence or None, start of the
# adjusted sentence)
_UPD = "AbbVie is updating its adjusted diluted EPS guidance range for the full-year 2022"
_RAISE = "AbbVie is raising its adjusted diluted EPS guidance for the full year {}"
_ISSUE = "AbbVie is issuing its adjusted diluted EPS guidance for the full-year {}"
GUIDES = {
    "Q4 2021": (2022, [9.26, 9.46], [14.00, 14.20], "AbbVie is issuing its GAAP diluted EPS guidance for the full-year 2022",
                "AbbVie expects to deliver adjusted diluted EPS for the full-year 2022"),
    "Q1 2022": (2022, None, [13.92, 14.12], None, _UPD),
    "Q2 2022": (2022, None, [13.78, 13.98], None, "AbbVie is confirming its adjusted diluted EPS guidance range for the full-year 2022"),
    "Q3 2022": (2022, None, [13.84, 13.88], None, "AbbVie is confirming the midpoint of its full-year 2022 adjusted diluted EPS guidance"),
    "Q4 2022": (2023, None, [10.70, 11.10], None, _ISSUE.format(2023)),
    "Q1 2023": (2023, None, [10.72, 11.12], None, _RAISE.format(2023)),
    "Q2 2023": (2023, None, [10.90, 11.10], None, _RAISE.format(2023)),
    "Q3 2023": (2023, None, [11.19, 11.23], None, _RAISE.format(2023)),
    "Q4 2023": (2024, None, [11.05, 11.25], None, _ISSUE.format(2024)),
    "Q1 2024": (2024, None, [11.13, 11.33], None, _RAISE.format(2024)),
    "Q2 2024": (2024, None, [10.71, 10.91], None, _RAISE.format(2024)),
    "Q3 2024": (2024, None, [10.90, 10.94], None, _RAISE.format(2024)),
    "Q4 2024": (2025, None, [12.12, 12.32], None, _ISSUE.format(2025)),
    "Q1 2025": (2025, None, [12.09, 12.29], None, _RAISE.format(2025)),
    "Q2 2025": (2025, None, [11.88, 12.08], None, _RAISE.format(2025)),
    "Q3 2025": (2025, None, [10.61, 10.65], None, _RAISE.format(2025)),
    "Q4 2025": (2026, None, [14.37, 14.57], None, _ISSUE.format(2026)),
    "Q1 2026": (2026, None, [14.08, 14.28], None, _RAISE.format(2026)),
    "Q2 2026": (2026, None, [13.87, 14.07], None, "As a result, AbbVie is updating its adjusted diluted EPS guidance range for the full year 2026"),
    "Q3 2026": (2026, None, [13.95, 13.99], None, _RAISE.format(2026)),
}
ADJ_ONLY_2022 = ("the release gives the year's adjusted diluted EPS range only and no GAAP range; no filing withdraws or revises the Q4 "
                 "2021 release's GAAP range, so it stands (the UNH, MMM and PCG reading of an adjusted-only update)")
ADJ_ONLY = ("no filing gives a GAAP diluted EPS range for the year (the releases guide adjusted diluted EPS only): the last full year's "
            "GAAP EPS stands (the rollover rule; the BMY and LLY encoding of a year guided on a non-GAAP basis only)")
QWORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
QEND = {1: ("March 31",), 2: ("June 30",), 3: ("Sept. 30", "September 30"), 4: ("Dec. 31", "December 31")}
prints, fy_tests, sids = [], {}, {}
for acc, quarter, qn, fy in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    sid, day = source(acc, p, f"AbbVie Inc. 8-K (Items 2.02, 9.01), exhibit 99.1: {quarter} results press release")
    sids[quarter] = (sid, p, day)
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert (t.hour, t.minute) < (9, 30), (acc, "every release of the range was filed before the open")
    call = sent_re(p, r"AbbVie will host an investor conference call today at 8:00 a\.m\. Central (t|T)ime")
    assert f"{QWORD[qn]}-quarter" in call, (quarter, call)
    i_k = find(p, lambda x: x.startswith("Quarter Ended") and any(e in x for e in QEND[qn]) and str(fy) in x)
    label, kv, kp, adjusted, kraw, layout = ktable(p, i_k)
    assert layout == "reported-operational" and not adjusted, (quarter, layout, label)
    st = statement(p, 2 if qn == 1 else 4)
    i_st = find(p, lambda x: x.startswith("Consolidated Statements of Earnings"))
    ns, cos, oi, pti, ni, eps, sh = (st[k] for k in ("ns", "cos", "oi", "pti", "ni", "eps", "sh"))
    r = {"ns_m": ns[0], "ns_prior_m": ns[1], "cos_m": cos[0], "cos_prior_m": cos[1], "oi_m": oi[0], "oi_prior_m": oi[1],
         "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": ni[0], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": sh[0],
         "us_m": kv[0], "us_prior_m": None, "intl_m": kv[1], "intl_prior_m": None}
    d = derived(r)
    assert kv[2] == ns[0] and abs(d["sales_pct"] - kp[4]) <= 0.1 + 1e-9, (quarter, kv, ns, d["sales_pct"], kp)
    i_ad = find(p, lambda x: x.startswith("As adjusted (non-GAAP)"))
    adj_eps = cells(lines(p)[i_ad])[-1]
    CHECK.setdefault(p, []).append(lines(p)[i_ad])
    i_rep = find(p, lambda x: x.startswith("As reported (GAAP)"))
    assert cells(lines(p)[i_rep])[-1] == eps[0], (quarter, "the reconciliation's GAAP EPS is the statement's")
    gfy, gaap, adj, gstart, astart = GUIDES[quarter]
    aq = sent(p, astart)
    assert f"${adj[0]:.2f} - ${adj[1]:.2f}" in aq or f"${adj[0]:.2f} to ${adj[1]:.2f}" in aq, (quarter, aq)
    assert "GAAP diluted EPS guidance" not in joined(p) or gaap, (quarter, "a GAAP range this table does not hold")
    if gaap:
        gq = sent(p, gstart)
        assert f"${gaap[0]:.2f} to ${gaap[1]:.2f}" in gq, (quarter, gq)
        ex = sent_re(p, r"The company(’|')s " + str(gfy) + r" adjusted diluted EPS guidance excludes")
        stated = float(re.search(r"excludes \$([\d.]+) per share", ex).group(1))
        mid = sum(gaap) / 2
        assert abs(stated - round(sum(adj) / 2 - mid, 2)) < 0.011 and stated < mid, (quarter, stated, mid)
        guide = {"fy": gfy, "eps": gaap, "basis": "diluted", "eps_adjusted": adj, "quotes": [gq], "adj_quote": aq + " " + ex,
                 "adj_why": ADJ_WHY_CC}
    else:
        guide = {"fy": gfy, "eps": None, "basis": "diluted", "eps_adjusted": adj, "quotes": [], "adj_quote": aq, "adj_why": ADJ_WHY_22,
                 "adjusted_only": ADJ_ONLY_2022 if gfy == 2022 else ADJ_ONLY,
                 "none_given": "adjusted diluted EPS only, no GAAP range"}
    pr = {"quarter": quarter, "fy": fy, "q": qn, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + f"; '{call}'",
          "raw": r, **d, "us_pct": kp[0], "intl_pct": kp[2], "intl_xc_pct": kp[1], "sales_xc_pct": kp[3],
          "xc_note": f"operational (excluding exchange rate fluctuations) as the release states it ({kp[3]:+.1f}%; reported {kp[4]:+.1f}%)",
          "shares_note": "average diluted shares outstanding",
          "eps_adjusted": adj_eps, "eps_adjusted_why": ADJ_WHY_CC if quarter == "Q4 2021" else ADJ_WHY_22,
          "next_print": f"{['Q1', 'Q2', 'Q3', 'Q4'][qn % 4]} {fy + (1 if qn == 4 else 0)} results (the release date was not yet public)",
          "guide": guide}
    if qn == 4:
        tag = "12M21" if fy == 2021 else f"Twelve Months Ended December 31, {fy}"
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
        if not test["kept"]:
            pr["fy_actual"]["excluded_why"] = (
                f"FY{fy % 100:02d} GAAP ${eps[2]:.2f} is distorted by the AAPL FY2002 test: the one-offs its release lists after tax "
                f"(${test['listed_charges_m']:,.0f}M: " + ", ".join(f"{k} ${v:,.0f}M" for k, v in one.items() if v > 0)
                + f") exceed its ${ni[2]:,.0f}M of net earnings, and no filing publishes the year excluding only them (the adjusted "
                "EPS also removes recurring amortization and contingent consideration); excluded as the latest year, then a gap")
    prints.append(pr)

print("xc", [p["sales_xc_pct"] for p in prints])
print("us", [p["us_pct"] for p in prints])
for y, t in fy_tests.items():
    print(y, t["eps_gaap"], t["net_income_m"], t["listed_charges_m"], t["listed_benefits_m"], t["items_m"], "kept" if t["kept"] else "EXCLUDED")
assert {y: t["kept"] for y, t in fy_tests.items()} == {2021: True, 2022: True, 2023: True, 2024: False, 2025: True}

# ── the 10-K vintages (none prints selected data: Item 6 is [Reserved], so each takes its statement's three years) ─────────────
TENK = [("0001551152-22-000007", 2021), ("0001551152-23-000011", 2022), ("0001551152-24-000011", 2023),
        ("0001551152-25-000020", 2024), ("0001551152-26-000008", 2025)]
LIFE = {2021: "The United States composition of matter patent for Humira, which is AbbVie's largest",
        2022: "Humira is facing competition from biosimilar products in the United States beginning in 2023",
        2023: "Humira is facing competition from biosimilar products in the United States following the loss of exclusivity in 2023",
        2024: "Humira has faced competition from biosimilar products in the United States following the loss of exclusivity in 2023",
        2025: "Humira faces direct biosimilar competition globally"}
v_prev = copy.deepcopy(BASE["history_vintages"][-1])
vintages = []
THEMES = {}
TWORDS = ("cloud", "e-commerce", "online", "streaming", "climate", "greenhouse", " oil ", "petroleum", "electric vehicle", "battery",
          "crypto", "blockchain", "bitcoin", "digital currenc", "artificial intelligence", "generative ai", "glp-1", "obesity",
          "weight loss", "weight-loss")
for acc, fy in TENK:
    K = path(acc, "10-K__*.rows.txt")
    i6s = [i for i, x in enumerate(lines(K)) if re.match(r"ITEM 6\. ?SELECTED FINANCIAL DATA", x, re.I)]
    assert not (i6s and any(x.startswith("as of and for the years ended December 31") for x in lines(K)[max(i6s):max(i6s) + 5])), fy
    sid, day = source(acc, K, f"AbbVie Inc. Form 10-K for fiscal {fy} (Item 1, Item 1A, Item 7 MD&A, Item 8 statements)")
    i_st = max(i for i, x in enumerate(lines(K)) if x == "Consolidated Statements of Earnings")
    st = {k: dict(zip([fy, fy - 1, fy - 2], lrow(K, pat, i_st, 3)[:3])) for k, pat in
          (("ns", r"Net revenues"), ("cos", r"Cost of products sold"), ("oi", r"Operating earnings"),
           ("pti", r"Earnings before income tax expense"), ("tax", r"Income tax expense( \(benefit\))?"),
           ("ni", r"Net earnings attributable to AbbVie Inc\."), ("eps", r"Diluted earnings per share attributable to AbbVie Inc\."),
           ("sh", r"Weighted-average diluted shares outstanding"))}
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
    tests_now = {str(y): fy_tests[y] for y in sorted(fy_tests) if y <= fy}
    for y, t in tests_now.items():
        if not t["kept"]:
            excluded[y] = prints[[p["quarter"] for p in prints].index(f"Q4 {y}")]["fy_actual"]["excluded_why"]
    for y in excluded:
        eps_n.pop(y, None)
    # the ten fiscal years to the latest one (as decided in 2018-2021); a year's one-off test leaves with it (2014's, the
    # Shire exclusion, with the FY2024 10-K)
    keep = lambda d: {y: x for y, x in d.items() if int(y) > fy - 10}
    eps_n, rev, carried, excluded = keep(eps_n), keep(rev), keep(carried), keep(excluded)
    tests = keep({**v_prev["one_off_tests"], **tests_now})
    shares = {str(y): sel["sh"][y] for y in sorted(sel["sh"])}
    for y, s in v_prev["diluted_shares_m"].items():
        if str(y) in shares and int(y) < fy:
            assert shares[str(y)] == s, (fy, y, "a share count restated")
        shares.setdefault(y, s)
    shares = keep(shares)
    biz = sent(K, "AbbVie is a global, diversified research-based biopharmaceutical company")
    hum = sent(K, "Humira accounted for approximately" if fy <= 2023 else "Specifically, Skyrizi")
    life = sent(K, LIFE[fy])
    pat = sent(K, "The expiration or loss of patent protection and licenses")
    bio = sent(K, "As competitors obtain marketing approval for biosimilars referencing AbbVie")
    txt = " ".join(lines(K)).lower()
    assert "cyclical" not in txt, fy
    words = {w: txt.count(w) for w in TWORDS}
    excl_txt = ("; FY2024 excluded (the one-offs its Q4 release lists after tax, the emraclidine impairment above all, exceed its net "
                "earnings: a gap)" if "2024" in excluded else "")
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": {str(y): {"issuer": "AbbVie Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12,
                              "revenue_m": sel["ns"][y], "net_income_m": sel["ni"][y], "eps_diluted": sel["eps"][y],
                              "eps_basis": "diluted EPS attributable to AbbVie Inc.", "eps_pro_forma": None}
                     for y in sorted(sel["eps"])},
         "eps_basis": "GAAP diluted EPS attributable to AbbVie Inc. (the statement of earnings; the 10-K prints no selected data)",
         "eps_normalized": dict(sorted(eps_n.items())), "eps_excluded": dict(sorted(excluded.items())),
         "carried_from": dict(sorted(carried.items())),
         "one_off_tests": dict(sorted(tests.items())),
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
         "normalization": ("GAAP diluted EPS, each year from the latest 10-K that reports it (the years the 10-K no longer prints carried "
                           "from the latest earlier vintage; the ten fiscal years to the latest one); every year passes the one-off tests "
                           "on the items the filings list but those excluded (FY2014, the Shire transaction costs, while in the ten "
                           "years" + excl_txt + "); no filing publishes a year excluding only one-offs"),
         "revenue_note": f"net revenues, the FY{fy} 10-K's statement of earnings ({fy - 2}-{fy}; earlier years carried)",
         "shares_note": ("diluted weighted shares (the years before 2013 carry the 1,577 million shares distributed, not a count); the "
                         "acquisitions' shares and the repurchases in as published"),
         "why_quotes": [biz, hum, life], "risk_quotes": [pat, bio], "theme_words": words}
    vintages.append(v)
    THEMES[sid] = (day, fy, K, words)
    v_prev = v
print(vintages[-1]["eps_normalized"], vintages[-1]["eps_excluded"].keys(), vintages[-1]["carried_from"])

# ── the theme readings, on each 10-K's own words (every theme live by 2026-12-18 but OFFSHORE, which names IT services) ─────────
theme_reads = []
for sid, (day, fy, K, w) in THEMES.items():
    cloud = (f"its scope names on-premise hardware, storage, databases and data-center outsourcing; the FY{fy} 10-K names cloud services "
             f"only among the systems AbbVie itself relies on: '{sent(K, 'AbbVie relies on sophisticated software applications')}'"
             if w["cloud"] else f"its scope names on-premise hardware, storage, databases and data-center outsourcing, and the FY{fy} "
             "10-K contains no word 'cloud'")
    ecom = (f"its scope names physical retail, malls, grocery and distribution; the FY{fy} 10-K's one 'e-commerce' is a channel for "
            f"counterfeit medicines: '{sent(K, 'The prevalence of counterfeit/diverted medicines is an industry-wide issue')}'"
            if w["e-commerce"] else f"its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no "
            "word 'e-commerce' or 'online'")
    assert not w["online"] and not w["streaming"] and not w[" oil "] and not w["petroleum"] and not w["greenhouse"], (fy, w)
    assert not w["electric vehicle"] and not w["battery"] and not any(w[k] for k in ("crypto", "blockchain", "bitcoin", "digital currenc"))
    assert not w["generative ai"] and not w["glp-1"] and not w["weight loss"] and not w["weight-loss"], (fy, w)
    clim = (f"its scope names oil, gas and coal reserves and refining, AbbVie holds neither, and the FY{fy} 10-K names climate change "
            f"only as a natural disaster that could interrupt its business ('{quote(K, 'business interruptions stemming from natural disasters, such as climate change')}')"
            if w["climate"] else f"its scope names oil, gas and coal reserves and refining, AbbVie holds neither, and the FY{fy} 10-K "
            "contains no word 'climate', 'greenhouse', 'oil' or 'petroleum'")
    if w["artificial intelligence"]:
        ai = sent_re(K, r"Additionally, AbbVie utilizes (artificial intelligence \(AI\)|AI) and other emerging technologies")
        genai = (f"out of scope: its scope names software seats, IT services and BPO hours, professional information, search, education "
                 f"content and mobility, and the FY{fy} 10-K names artificial intelligence only as a technology AbbVie adopts: '{ai}'")
    else:
        genai = (f"out of scope: its scope names software seats, IT services and BPO hours, professional information, search, education "
                 f"content and mobility, and the FY{fy} 10-K contains no words 'artificial intelligence' or 'generative AI' (its "
                 "'generative' is only in 'regenerative')")
    if w["obesity"]:
        ob = sent_re(K, r"The company’s pipeline is focused on such important therapeutic areas")
        glp1 = (f"out of scope: its scope names snacks, beverages and sleep-apnea, diabetes and cardio devices, and the FY{fy} 10-K names "
                f"obesity only as a market AbbVie's own pipeline enters (the LLY and AMGN reading): '{ob}'")
    else:
        glp1 = (f"out of scope: its scope names snacks, beverages and sleep-apnea, diabetes and cardio devices, and the FY{fy} 10-K "
                "contains no word 'GLP-1', 'obesity' or 'weight loss'")
    theme_reads += [
        {"theme": "CLOUD", "published": day, "source": sid, "reading": "out of scope: " + cloud},
        {"theme": "ECOMMERCE", "published": day, "source": sid, "reading": "out of scope: " + ecom},
        {"theme": "STREAMING", "published": day, "source": sid,
         "reading": f"out of scope: its scope names linear TV networks and pay-TV bundles, and the FY{fy} 10-K contains no word 'streaming'"},
        {"theme": "ENERGY_TRANSITION", "published": day, "source": sid, "reading": "out of scope: " + clim},
        {"theme": "EV", "published": day, "source": sid,
         "reading": (f"out of scope: its scope names ICE powertrains, auto parts suppliers and fuel retail, and the FY{fy} 10-K contains "
                     "no words 'electric vehicle' or 'battery'")},
        {"theme": "CRYPTO", "published": day, "source": sid,
         "reading": (f"out of scope: its scope names payments networks, banks, exchanges and remittance, and the FY{fy} 10-K contains "
                     "no word 'crypto', 'blockchain', 'bitcoin' or 'digital currency'")},
        {"theme": "GENAI", "published": day, "source": sid, "reading": genai},
        {"theme": "GLP1", "published": day, "source": sid, "reading": glp1}]

# ── dividends: each rate from the first filing that states it as declared ────────────────────────────────────────────────────
dividends = []
for q, rate in [("Q3 2022", 1.48), ("Q3 2023", 1.55), ("Q3 2024", 1.64), ("Q3 2025", 1.73), ("Q3 2026", 1.82)]:
    sid, p, day = sids[q]
    s = sent_re(p, r"AbbVie is announcing today that its board of directors declared an increase in the company(’|')s quarterly cash")
    assert f"to ${rate:.2f} per share" in s, (q, s)
    dividends.append({"published": day, "source": sid, "quarterly": rate, "annual": round(rate * 4, 2), "quote": s,
                      "note": "the first filing that states the rate as declared (the latest declared quarterly rate, annualized)"})

# ── repurchase programs (text) ────────────────────────────────────────────────────────────────────────────────────────────────
K22 = path("0001551152-23-000011", "10-K__*.rows.txt")
sid22 = vintages[1]["source"]
buyback_programs = [{"published": vintages[1]["published"], "source": sid22, "text": "a $5.0 billion increase to the existing stock "
                     "repurchase authorization (2023-02-16)", "quote": sent(K22, "On February 16, 2023, AbbVie's board of directors authorized")}]

# ── deals: agreed (text while pending), then closed (in the figures as published) ─────────────────────────────────────────────
deals = []
for acc, item, name, status, start, kind in [
        ("0001104659-23-122241", "7.01", "ImmunoGen", "agreed", "On November 30, 2023, AbbVie Inc. (the “Company”) and ImmunoGen", "8-K"),
        ("0001104659-23-124047", "7.01", "Cerevel Therapeutics", "agreed", "On December 6, 2023, AbbVie Inc. (the “Company”) and Cerevel", "8-K"),
        ("0001104659-24-013692", "7.01", "ImmunoGen", "closed", "On February 12, 2024, AbbVie Inc. (the “Company”) issued a press release", "8-K"),
        ("0001551152-24-000031", None, "Cerevel Therapeutics", "closed", "Subsequent to June 30, 2024, on August 1, 2024, AbbVie completed", "10-Q"),
        ("0001104659-26-076067", "7.01", "Apogee Therapeutics", "agreed", "On June 22, 2026, AbbVie Inc. (the “Company”) and Apogee", "8-K"),
        ("0001104659-26-104940", "7.01", "Apogee Therapeutics", "closed", "On September 3, 2026, AbbVie Inc. (the “Company”) issued a press release", "8-K")]:
    p = path(acc, ("8-K" if kind == "8-K" else "10-Q") + "__*.rows.txt")
    title = (f"AbbVie Inc. 8-K (Item {item}): the {name} transaction, {status}" if kind == "8-K" else
             f"AbbVie Inc. Form 10-Q for the quarter ended June 30, 2024 (the subsequent event note): the {name} transaction, {status}")
    sid, day = source(acc, p, title)
    q = sent(p, start)
    deals.append({"published": day, "source": sid, "deal": name, "status": status, "quote": q[:400] + ("..." if len(q) > 400 else "")})

# ── filings that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────────
# the Q1 2022 release furnished a second time the same morning (09:00 ET), two bracketed sentences of 'Recent Events' edited: every
# figure the generator reads is the same (asserted), so the first filing (07:45 ET) is the print
_p1, _p2 = path("0001551152-22-000010", "EX-99.1__*.rows.txt"), path("0001551152-22-000012", "EX-99.1__*.rows.txt")
_num = lambda p: [x for x in lines(p) if re.search(r"\| *\(?[\d,.]+\)?%? *(\||$)", x)]
assert _num(_p1) == _num(_p2), "the re-furnished Q1 2022 release differs in a table row"
SPECIAL = {
    "0001551152-22-000012": "Items 2.02, 9.01: the Q1 2022 release furnished again at 09:00 ET the same morning, two bracketed sentences "
                            "of its 'Recent Events' edited; every table row is the 07:45 ET filing's (asserted), which is the print",
    "0001104659-22-048450": "Items 2.02, 9.01: from Q1 2022 the non-GAAP measures include acquired IPR&D and milestones expense and the "
                            "statement presents development milestones in 'Acquired IPR&D and milestones' (prior periods revised: a "
                            "non-GAAP recast and a reclassification within operating expenses, no GAAP total changes); Q1 2022's "
                            "expected $145 million, $0.08 a share, is a component of a quarter not yet reported: no print, no field",
    "0001104659-23-002452": "Items 7.01, 9.01: the J.P. Morgan Healthcare Conference presentation of 2023-01-10 (Skyrizi and Rinvoq "
                            "2025 and 2027 sales words, pipeline events): multi-year words, no figure for a guided year",
    "0001551152-25-000006": "Item 2.06: the emraclidine intangible asset impairment (its charge is in the Q4 2024 release's figures)",
    "0001104659-25-089245": "Item 7.01: the settlement of the upadacitinib (Rinvoq) patent litigation with generic manufacturers (no "
                            "generic entry expected before April 2037 in the United States): no print, guide, dividend or theme fact",
}
IPRD = [acc for acc, r in FILINGS.items() if r[2] == "8-K" and "2.02" in (r[5] or "") and START <= r[0] <= CUT
        and acc not in {a for a, *_ in RELEASES} and acc not in SPECIAL]
for acc in IPRD:
    x = path(acc, "EX-99.1__*.rows.txt")
    j = joined(x)
    assert "Acquired IPR&D and Milestones Expense" in j and "Adjusted Diluted EPS Range" in j and "GAAP" not in j, acc
    k8 = joined(path(acc, "8-K__*.rows.txt"))
    assert "Results for the quarter ended" in k8 and "have not been finalized" in k8, acc
used = {acc for acc in FILINGS if any(SOURCES[s]["url"].split("/")[-2] == acc.replace("-", "") for s in SOURCES)}
adds_nothing = []
for acc, r in sorted(FILINGS.items(), key=lambda kv: kv[1][1]):
    if r[2] not in ("8-K", "8-K/A", "10-K", "10-K/A", "10-Q") or not (START <= r[0] <= CUT) or acc in used:
        continue
    if acc in SPECIAL:
        why = SPECIAL[acc]
    elif acc in IPRD:
        why = ("Items 2.02, 9.01: the quarter's acquired IPR&D and milestones expense, before the quarter's results ('have not been "
               "finalized'), with the year's adjusted diluted EPS range including it (exhibit 99.1): an expense component of a quarter "
               "not yet reported and an adjusted-only revision, no GAAP figure: no print, no field")
    elif r[2] == "10-Q":
        why = "a 10-Q: read for the dividend and repurchase sentences (the releases are the prints)"
    elif "2.02" in (r[5] or ""):
        raise AssertionError(acc)
    else:
        why = f"Items {r[5]}: " + {"5.02": "officers and directors", "5.07": "the annual meeting's votes", "5.03": "the by-laws",
                                    "8.01": "notes offerings and a revolving credit agreement", "1.01": "a revolving credit agreement",
                                    "7.01": "officers' appointments (press releases)"}.get(
            (r[5] or "").split(",")[0], "officers, notes or credit agreements: no print, guide, dividend or theme fact")
    day, filed = published(acc)
    adds_nothing.append({"accession": acc, "form": r[2], "published": day, "filed": filed, "why": why})

# ── assemble: append, every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2026 by retro/generators/abbv/gen_abbv_2226.py (retro/README.md, \"ABBV 2022-2026\"): the Q4 "
                            "2021 to Q3 2026 releases, the FY2021-FY2025 10-Ks, the dividends, the repurchase text, the ImmunoGen, Cerevel "
                            "and Apogee transactions and the theme readings, appended; every 2008-2021 fact unchanged.")
F["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
F["history_vintages"] = BASE["history_vintages"] + vintages
F["prints"] = BASE["prints"] + prints
F["dividends"] = BASE["dividends"] + dividends
F["buyback_programs"] = BASE["buyback_programs"] + buyback_programs
F["theme_reads"] = BASE["theme_reads"] + sorted(theme_reads, key=lambda x: x["published"])
F["adds_nothing"] = BASE["adds_nothing"] + adds_nothing
F["deals"] = BASE["deals"] + sorted(deals, key=lambda x: x["published"])
for k in ("history_vintages", "prints", "guides", "dividends", "buyback_programs", "theme_reads", "deals"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert base_of(F) == BASE0, "an earlier fact changed"
out = json.dumps(F, indent=1, ensure_ascii=False) + "\n"
if A.check:
    assert out == json.dumps(COMMITTED, indent=1, ensure_ascii=False) + "\n", "the committed sheet differs from the regenerated one"
    print("--check: the committed sheet is reproduced byte for byte")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
ck = os.path.join(SP, "checklist_abbv_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{len(prints)} prints, {len(vintages)} vintages, {len(dividends)} dividends, {len(deals)} deal facts, {len(adds_nothing)} adds "
      f"nothing, {len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    print(pr["quarter"], pr["published"], {k: pr[k] for k in ("sales_pct", "sales_xc_pct", "us_pct", "intl_xc_pct", "gross_margin_bp",
                                                              "op_margin_bp")}, pr["raw"]["dil_sh_m"], pr["guide"]["fy"], pr["guide"]["eps"],
          pr["guide"]["eps_adjusted"], (pr["fy_actual"]["eps_gaap"], pr["fy_actual"]["excluded"]) if "fy_actual" in pr else "")
for v in vintages:
    print(v["source"], v["published"], v["eps_normalized"], list(v["eps_excluded"]), v["diluted_shares_m"], v["fcf_b"], v["groups"])
