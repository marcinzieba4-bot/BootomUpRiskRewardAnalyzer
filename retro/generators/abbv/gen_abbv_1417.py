#!/usr/bin/env python3
"""Extend retro/facts/ABBV.json (AbbVie Inc., CIK 1551152, NYSE: ABBV) with 2014-2017 from the company's own filings.

The 2008-2013 sheet (gen_abbv.py) is the base: every earlier source, vintage, print, dividend, program, theme reading and the rule-T
block are asserted unchanged, and this script only appends (retro/README.md, "ABBV 2014-2017"). As in gen_abbv.py, every figure is read
from its own labelled row under an anchored heading (the row string goes on the verbatim checklist), every rate, margin and one-off test
is computed here, never typed, every identity a statement carries is asserted, and every quoted sentence is asserted word for word in
its own filing. Only filings accepted on or before 2017-12-31 are read. Read: the sixteen earnings releases from Q4 2013 to Q3 2017
(each key product sales table's total row, statement of earnings, reconciliation of specified items and full-year outlook paragraph;
for the Q4 releases the twelve-month reconciliation), the FY2013-FY2016 10-Ks (Item 6, the statements of earnings and cash flows, the
MD&A's U.S. and international net revenues, the business words, the HUMIRA patent sentence and risk-factor headings, the words the live
themes name), the 10-Qs and releases for the dividend and repurchase sentences, and every other 8-K of the range by its item text and
exhibits (two numeric guide revisions, the Shire, Pharmacyclics and Stemcentrx agreements and closings, the rest add nothing).

    python3 retro/tools/edgar.py index 1551152 DIR
    python3 retro/tools/edgar.py fetch 1551152 DIR --from 2012-06-01 --to 2017-12-31 \
            --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-1 S-1/A
    python3 -I retro/generators/abbv/gen_abbv_1417.py --filings DIR              # appends to retro/facts/ABBV.json
    python3 -I retro/generators/abbv/gen_abbv_1417.py --filings DIR --check      # compares with the committed sheet instead
    python3 -I retro/tools/verbatim.py DIR/checklist_abbv_1417.json

Later ranges (2018-2021 on) append with their own generator, asserting this sheet's facts unchanged.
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
START, CUT = "2014-01-01", "2017-12-31"
ET = ZoneInfo("America/New_York")
CIK = 1551152
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = json.load(fh)
LISTS = ("history_vintages", "restatements", "prints", "guide_words", "guides", "dividends", "no_dividend", "buyback_programs",
         "events", "splits", "distributions", "company_names", "theme_reads", "adds_nothing", "deals")


def base_of(f):
    """The 2008-2013 part of a sheet: every fact published before 2014."""
    b = copy.deepcopy(f)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] < START}
    for k in LISTS:
        if k in b:
            b[k] = [x for x in b[k] if x["published"] < START]
    b.pop("deals", None)
    b["_doc"] = b["_doc"].split(" Extended to 2017")[0]
    return b


BASE = base_of(COMMITTED)
if not A.check:
    assert BASE == COMMITTED, "the committed sheet already holds 2014-2017: run with --check"
BASE0 = copy.deepcopy(BASE)
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u200b", "")).strip()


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


def sent(p, start):
    """The sentence of P that begins with START (a period followed by a space or the line's end closes it)."""
    for x in lines(p):
        m = re.search(re.escape(start) + r".*?(?<!\bU\.S)(?<!\b[A-Z][a-z]{2})\.(?=\s+[A-Z“(•·]|$)", x)
        if m:
            return quote(p, m.group(0))
    raise AssertionError((p, start))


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
_SID = [7]   # ABBV1-ABBV6 are the 2008-2013 sources


def source(acc, doc, title):
    day, filed = published(acc)
    sid = f"ABBV{_SID[0]}"
    _SID[0] += 1
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/"
                           f"{os.path.basename(doc).split('__', 1)[1].replace('.rows.txt', '.htm')}"}
    return sid, day


# the one-off tests (the AAPL FY2002 test and its mirror), on the items each Q4 release's twelve-month reconciliation lists, after tax as
# the release states them (the 2008-2012 tests had only the 10-K's pre-tax amounts); amortization of intangibles, acquired IPR&D, the
# collaboration upfront and milestone payments and the change in fair value of contingent consideration recur (the 2013 reading of the
# adjusted EPS), so they are not one-offs
RECURRING = {"Intangible asset amortization", "Acquired IPR&D", "R&D", "Calico collaboration", "Milestones and other R&D expenses",
             "Change in fair value of contingent consideration"}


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
    """The specified items of the reconciliation section headed TAG (e.g. '12M14'): {label: (pre-tax, after-tax, EPS)}."""
    i0 = find(p, lambda x: x == tag)
    i1 = find(p, lambda x: x.startswith("As reported (GAAP)"), i0)
    i2 = find(p, lambda x: x.startswith("As adjusted (non-GAAP)"), i1)
    out = {}
    for x in lines(p)[i1 + 1:i2]:
        if x.startswith("Adjusted for specified items"):
            continue
        lab = x.split("|")[0].strip()
        v = [c.strip() for c in x.split("|")[1:]]
        v = [None if c in ("—", "--") else num(c) for c in v]
        out[lab] = v
        CHECK.setdefault(p, []).append(x)
    rep = cells(lines(p)[i1])
    adj = cells(lines(p)[i2])
    CHECK.setdefault(p, []).extend([lines(p)[i1], lines(p)[i2]])
    assert abs(rep[1] + sum(v[1] for v in out.values()) - adj[1]) < 2, (tag, rep, adj, out)
    return out, rep, adj


def ktable(p, i_head):
    """The key product sales table's total row after the heading at I_HEAD: U.S., international and total net revenues, and the U.S.,
    international operational, international reported, total operational and total reported growth (adjusted where the row says)."""
    ls = lines(p)
    i = find(p, lambda x: re.match(r"(TOTAL SALES|NET REVENUES|TOTAL NET REVENUES|ADJUSTED NET REVENUES|Sales) ?(a|\(a\))? ?\|", x)
             is not None, i_head)
    raw = ls[i]
    CHECK.setdefault(p, []).append(raw)
    s = re.sub(r"\(\s*([\d.]+)\s*\|\s*\)%", r"(\1%)", raw)
    s = re.sub(r"\(([\d.]+)\)%", r"(\1%)", s)
    s = re.sub(r"(\d)\s+%", r"\1%", s)
    s = re.sub(r"(?<=[\d%)])\s*(\(a\)|a)(?=\s*(\||$))", "", s)
    parts = [c.strip() for c in s.split("|")]
    label = re.sub(r"\s*(\(a\)|a)$", "", parts[0])
    vals = [num(c) for c in parts[1:4]]
    ps = []
    for c in parts[4:]:
        m = re.fullmatch(r"(\()?(-?[\d.]+)%(\))?", c)
        assert m, (p, raw, c)
        ps.append(-float(m.group(2)) if m.group(1) else float(m.group(2)))
    assert len(vals) == 3 and len(ps) == 5 and abs(vals[0] + vals[1] - vals[2]) < 1.5, (p, raw, vals, ps)
    header = " ".join(ls[max(0, i - 3):i])
    adjusted = "ADJUSTED" in label or "Total Adjusted" in header
    return label, vals, ps, adjusted, raw


def statement(p, cols):
    """The consolidated statement of earnings' rows, the first COLS columns."""
    i = find(p, lambda x: x.startswith("Consolidated Statements of Earnings"))
    g = lambda pat: lrow(p, pat, i, cols)[:cols]
    return {"ns": g(r"Net (sales|revenues)"), "cos": g(r"Cost of products sold"), "oi": g(r"Operating earnings( \(loss\))?"),
            "pti": g(r"(Earnings|Earnings \(loss\)) before income tax( expense)?"), "ni": g(r"Net earnings( \(loss\))?"),
            "eps": g(r"Diluted earnings( \(loss\))? per share"),
            "sh": g(r"(Average|Weighted-average) diluted shares outstanding")}


def derived(r):
    gm = lambda n, c: (n - c) / n * 100
    om = lambda o, n: o / n * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "gross_margin": round(gm(r["ns_m"], r["cos_m"]), 2),
            "gross_margin_bp": round((gm(r["ns_m"], r["cos_m"]) - gm(r["ns_prior_m"], r["cos_prior_m"])) * 100, 1),
            "op_margin": round(om(r["oi_m"], r["ns_m"]), 2),
            "op_margin_bp": round((om(r["oi_m"], r["ns_m"]) - om(r["oi_prior_m"], r["ns_prior_m"])) * 100, 1)}


ADJ_WHY = ("the adjusted figure excludes intangible asset amortization and acquired IPR&D and collaboration payments, which recur: "
           "unused (the AVGO, PFE, V, LLY and AMGN rule, as decided in 2013)")
ADJ_WHY_CC = ("the adjusted figure excludes intangible asset amortization, acquired IPR&D, collaboration payments and the change in "
              "fair value of contingent consideration, which recur: unused (the AVGO, PFE, V, LLY and AMGN rule, as decided in 2013)")

# ── the releases: (accession, quarter, q, fiscal year, heading of the quarter's key product table) ───────────────────────────────
RELEASES = [
    ("0001104659-14-005470", "Q4 2013", 4, 2013), ("0001104659-14-030209", "Q1 2014", 1, 2014),
    ("0001104659-14-053429", "Q2 2014", 2, 2014), ("0001104659-14-075412", "Q3 2014", 3, 2014),
    ("0001104659-15-005518", "Q4 2014", 4, 2014), ("0001104659-15-029533", "Q1 2015", 1, 2015),
    ("0001104659-15-052969", "Q2 2015", 2, 2015), ("0001104659-15-074329", "Q3 2015", 3, 2015),
    ("0001104659-16-092322", "Q4 2015", 4, 2015), ("0001104659-16-114898", "Q1 2016", 1, 2016),
    ("0001104659-16-135186", "Q2 2016", 2, 2016), ("0001104659-16-152752", "Q3 2016", 3, 2016),
    ("0001104659-17-004435", "Q4 2016", 4, 2016), ("0001551152-17-000008", "Q1 2017", 1, 2017),
    ("0001551152-17-000021", "Q2 2017", 2, 2017), ("0001551152-17-000032", "Q3 2017", 3, 2017)]
# each release's full-year GAAP EPS guide: (guided year, GAAP range, adjusted range, start of the GAAP sentence, start of the adjusted
# sentence, revenue guide in $bn or None, start of the revenue sentence)
GUIDES = {
    "Q4 2013": (2014, [2.63, 2.73], [3.00, 3.10], "AbbVie is issuing diluted earnings-per-share guidance for the full-year 2014",
                "The company’s 2014 adjusted diluted", 19.0, "AbbVie expects 2014 revenue of approximately $19 billion"),
    "Q1 2014": (2014, [2.63, 2.73], [3.00, 3.10], "AbbVie is confirming its diluted earnings-per-share guidance for the full-year 2014",
                "The company’s 2014 adjusted diluted", 19.0, "AbbVie continues to expect 2014 revenue of approximately $19 billion"),
    "Q2 2014": (2014, [2.69, 2.79], [3.06, 3.16], "Excluding the potential impact of the transaction with Shire, AbbVie is confirming",
                "The company’s 2014 adjusted diluted", None, "AbbVie’s 2014 outlook excludes any potential revenue"),
    "Q3 2014": (2014, [1.15, 1.17], [3.25, 3.27], "Including these items, AbbVie’s diluted earnings-per-share guidance is $1.15",
                "The company’s 2014 adjusted diluted", None, "AbbVie’s 2014 outlook continues to exclude any potential revenue"),
    "Q4 2014": (2015, [3.91, 4.11], [4.25, 4.45], "Including these items, AbbVie’s diluted earnings-per-share guidance is $3.91",
                "The company’s 2015 adjusted diluted", None, None),
    "Q1 2015": (2015, [3.57, 3.77], [4.10, 4.30], "AbbVie’s diluted earnings-per-share guidance is $3.57",
                "The company’s 2015 adjusted diluted", None, None),
    "Q2 2015": (2015, [3.26, 3.46], [4.10, 4.30], "AbbVie’s diluted earnings-per-share guidance is $3.26",
                "The company’s 2015 adjusted diluted", None, None),
    "Q3 2015": (2015, [3.16, 3.18], [4.26, 4.28], "AbbVie’s diluted earnings-per-share guidance is $3.16",
                "The company’s 2015 adjusted diluted", None, None),
    "Q4 2015": (2016, [4.45, 4.65], [4.90, 5.10], "Including these items, AbbVie’s diluted earnings-per-share guidance is $4.45",
                "The company’s 2016 adjusted diluted", None, None),
    "Q1 2016": (2016, [3.87, 4.07], [4.62, 4.82], "Including these items, AbbVie’s diluted earnings-per-share guidance is $3.87",
                "The company’s 2016 adjusted diluted", None, None),
    "Q2 2016": (2016, [3.82, 3.92], [4.73, 4.83], "AbbVie is issuing GAAP diluted EPS guidance for the full-year 2016",
                "The company’s 2016 adjusted diluted", None, None),
    "Q3 2016": (2016, [3.74, 3.76], [4.80, 4.82], "AbbVie is raising GAAP diluted EPS guidance for the full-year 2016",
                "The company’s 2016 adjusted diluted", None, None),
    "Q4 2016": (2017, [4.55, 4.65], [5.44, 5.54], "AbbVie is issuing GAAP diluted EPS guidance for the full-year 2017",
                "The company’s 2017 adjusted diluted", None, None),
    "Q1 2017": (2017, [4.55, 4.65], [5.44, 5.54], "AbbVie is confirming its GAAP diluted EPS guidance for the full-year 2017",
                "The company’s 2017 adjusted diluted", None, None),
    "Q2 2017": (2017, [4.55, 4.65], [5.44, 5.54], "AbbVie is confirming its GAAP diluted EPS guidance for the full-year 2017",
                "The company’s 2017 adjusted diluted", None, None),
    "Q3 2017": (2017, [4.27, 4.29], [5.53, 5.55], "AbbVie is updating its GAAP diluted EPS guidance for the full-year 2017",
                "The company’s 2017 adjusted diluted", None, None),
}
QWORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
QEND = {1: ("March 31",), 2: ("June 30",), 3: ("Sept. 30", "September 30"), 4: ("Dec. 31", "December 31")}
prints, fy_tests, sids = [], {}, {}
for acc, quarter, qn, fy in RELEASES:
    p = path(acc, "EX-99.1__*.rows.txt")
    sid, day = source(acc, p, f"AbbVie Inc. 8-K (Items 2.02, 9.01), exhibit 99.1: {quarter} results press release")
    sids[quarter] = (sid, p, day)
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert (t.hour, t.minute) < (9, 30), (acc, "every release of the range was filed before the open")
    call = sent(p, "AbbVie will host an investor conference call today at 8:00 a.m. Central time")
    assert f"{QWORD[qn]}-quarter" in call, (quarter, call)
    i_k = find(p, lambda x: x.startswith("Quarter Ended") and any(e in x for e in QEND[qn]) and str(fy) in x)
    label, kv, kp, adjusted, kraw = ktable(p, i_k)
    st = statement(p, 2 if qn == 1 else 4)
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
    _am = "Intangible asset amortization reflects costs recognized as a result of licensing and acquisition activities."
    amort = quote(p, _am) if _am in " ".join(lines(p)) else None
    gfy, gaap, adj, gstart, astart, rev_b, rstart = GUIDES[quarter]
    gq, aq = sent(p, gstart), sent(p, astart)
    assert f"${gaap[0]:.2f} to ${gaap[1]:.2f}" in gq, (quarter, gq)
    for v in adj:
        assert f"${v:.2f}" in " ".join(lines(p)), (quarter, v)
    guide = {"fy": gfy, "eps": gaap, "basis": "diluted", "eps_adjusted": adj, "quotes": [gq], "adj_quote": aq,
             "adj_why": ADJ_WHY_CC if "contingent consideration" in aq else ADJ_WHY}
    if rstart:
        guide["rev_quote"] = sent(p, rstart)
        if rev_b is not None:
            guide["rev_guide_usd_b"] = rev_b
            assert f"${rev_b:g} billion" in guide["rev_quote"], (quarter, guide["rev_quote"])
    mid = sum(gaap) / 2
    gap = round(sum(adj) / 2 - mid, 4)
    if quarter == "Q3 2014":
        # the guide's stated exclusion ($2.10) less the recurring items the filings public that day state: the nine months'
        # amortization, acquired IPR&D, R&D collaboration and Calico payments (the release's 9M14 reconciliation), the rest of the $0.47
        # Calico investment the 8-K of 2014-09-03 states, and the fourth quarter's amortization at the third quarter's rate
        r9, _, _ = recon(p, "9M14")
        r3, _, _ = recon(p, "3Q14")
        rec9 = sum(r9[k][2] for k in r9 if k in RECURRING)
        oneoffs = round(2.10 - rec9 - (0.47 - r9["Calico collaboration"][2]) - r3["Intangible asset amortization"][2], 2)
        assert "$2.10 per share" in aq and oneoffs > mid, (oneoffs, mid)
        guide["no_field"] = (f"the range fails the AAPL FY2002 test: of the $2.10 a share it excludes, about ${oneoffs:.2f} are one-offs (the "
                             f"Shire transaction costs, the separation costs and the additional year of the Branded Prescription Drug Fee: "
                             f"the $2.10 less the recurring amortization, acquired IPR&D, R&D collaboration and Calico payments the 9M14 "
                             f"reconciliation and the 8-K of 2014-09-03 state), above the ${mid:.2f} midpoint, so the guided GAAP year is "
                             "distorted and gives no field (the SYK 2014 reading)")
        guide["one_off_estimate"] = {"stated_exclusion": 2.10, "recurring_9m": round(rec9, 2),
                                     "calico_rest": round(0.47 - r9["Calico collaboration"][2], 2),
                                     "q4_amortization": r3["Intangible asset amortization"][2], "one_offs": oneoffs, "midpoint": mid}
    else:
        assert gap < mid, (quarter, "the whole exclusion is under the midpoint: the range passes the one-off test whatever it holds")
    pr = {"quarter": quarter, "fy": fy, "q": qn, "published": day, "source": sid, "release": day,
          "release_time": SOURCES[sid]["filed"] + f"; '{call}'",
          "raw": r, **d, "us_pct": kp[0], "intl_pct": kp[2], "intl_xc_pct": kp[1], "sales_xc_pct": kp[3],
          "xc_note": (f"operational (excluding exchange rate fluctuations) as the release states it ({kp[3]:+.1f}%; reported {kp[4]:+.1f}%)"
                      + (f"; the table's '{label}' excludes specified items (milestone and prior-period royalty revenue) from U.S. and total "
                         "net revenues, as its note says, so U.S. and total growth are on that basis" if adjusted else "")),
          "shares_note": "average diluted shares outstanding",
          "eps_adjusted": adj_eps, "eps_adjusted_why": guide["adj_why"] + (f": '{amort}'" if amort else ""),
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
                           "tax_rate": round((st["pti"][2] - ni[2]) / st["pti"][2], 4), "sales_growth": pct(ns[3], ns[2]),
                           "one_off_test": test, "excluded": not test["kept"]}
        if not test["kept"]:
            pr["fy_actual"]["excluded_why"] = (
                f"FY{fy % 100:02d} GAAP ${eps[2]:.2f} is distorted by the AAPL FY2002 test: the one-offs its release lists after tax "
                f"(${test['listed_charges_m']:,.0f}M: " + ", ".join(f"{k} ${v:,.0f}M" for k, v in one.items() if v > 0)
                + f") exceed its ${ni[2]:,.0f}M of net earnings, and no filing publishes the year excluding only them (the adjusted "
                "EPS also removes recurring amortization and IPR&D); excluded as the latest year, then a gap")
    prints.append(pr)

assert [p["us_pct"] for p in prints] == [-8.2, 4.9, 0.9, 7.4, 9.4, 19.1, 27.3, 31.4, 23.6, 31.9, 21.7, 9.7, 12.5, 15.9, 13.3, 13.3]
assert [p["sales_xc_pct"] for p in prints] == [-1.1, 6.7, 4.8, 8.3, 8.9, 17.8, 19.4, 26.2, 24.4, 22.4, 18.0, 8.0, 6.9, 10.1, 8.9, 8.8]
assert {y: t["kept"] for y, t in fy_tests.items()} == {2013: True, 2014: False, 2015: True, 2016: True}

# ── the two numeric 8-K guide revisions (Item 7.01): the year's GAAP range between two releases ─────────────────────────────────
guides = []
for acc, gaap, adj, start, astart in [
        ("0001104659-14-047576", [2.69, 2.79], [3.06, 3.16], "AbbVie (NYSE: ABBV) today raised the midpoint",
         "The company’s 2014 adjusted diluted"),
        ("0001104659-14-064550", [2.11, 2.21], [3.06, 3.16], "Excluding the potential impact of the transaction with Shire, AbbVie is "
                                                              "reducing its full year 2014", "In addition, excluding the potential")]:
    p = path(acc, "EX-99.1__*.rows.txt")
    sid, day = source(acc, p, f"AbbVie Inc. 8-K (Items 7.01, 8.01, 9.01), exhibit 99.1: the 2014 guidance press release of {FILINGS[acc][0]}")
    gq = sent(p, start)
    aq = sent(p, astart)
    mid = sum(gaap) / 2
    assert sum(adj) / 2 - mid < mid and f"${gaap[0]:.2f} to ${gaap[1]:.2f}" in gq, (acc, gq)
    guides.append({"published": day, "source": sid, "fy": 2014, "eps": gaap, "basis": "diluted", "eps_adjusted": adj, "quotes": [gq],
                   "adj_quote": aq, "adj_why": ADJ_WHY, "kind": "guide revision (Item 7.01)"})

# ── the 10-K vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = [("0001047469-14-001154", 2013), ("0001047469-15-000995", 2014), ("0001047469-16-010239", 2015), ("0001551152-17-000004", 2016)]
v_prev = copy.deepcopy(BASE["history_vintages"][-1])
vintages = []
THEMES = {}
for acc, fy in TENK:
    K = path(acc, "10-K__*.rows.txt")
    sid, day = source(acc, K, f"AbbVie Inc. Form 10-K for fiscal {fy} (Item 1, Item 1A, Item 6 Selected Financial Data, Item 7 MD&A, "
                               "Item 8 statements)")
    i6 = max(i for i, x in enumerate(lines(K)) if re.match(r"ITEM 6\. ?SELECTED FINANCIAL DATA", x, re.I))
    hdr = find(K, lambda x: x.startswith("as of and for the years ended December 31"), i6)
    yrs = [int(c) for c in cells(lines(K)[hdr])]
    assert yrs == list(range(fy, fy - 5, -1)), yrs
    sel = {k: dict(zip(yrs, lrow(K, pat, hdr, 5)[:5])) for k, pat in
           (("ns", r"Net (sales|revenues)"), ("ni", r"Net earnings ?(\([a-z]\))*"), ("eps", r"Diluted earnings per share ?(\([a-z]\))*"),
            ("sh", r"Weighted-average diluted shares outstanding ?(\([a-z]\))*"))}
    i_st = max(i for i, x in enumerate(lines(K)) if x == "Consolidated Statements of Earnings")
    st = {k: dict(zip([fy, fy - 1, fy - 2], lrow(K, pat, i_st, 3)[:3])) for k, pat in
          (("ns", r"Net (sales|revenues)"), ("cos", r"Cost of products sold"), ("oi", r"Operating earnings"),
           ("pti", r"Earnings before income tax expense"), ("tax", r"Income tax expense"), ("ni", r"Net earnings"))}
    for y in (fy, fy - 1, fy - 2):
        assert st["ns"][y] == sel["ns"][y] and st["ni"][y] == sel["ni"][y], (fy, y)
    i_cf = find(K, lambda x: x == "Cash flows from operating activities", i_st)
    ocf = lrow(K, r"Cash flows from operating activities", i_cf + 1, 1)[0]
    capex = lrow(K, r"Acquisitions of property and equipment", i_cf, 1)[0]
    _L = lines(K)
    i_us = next(i for i in range(len(_L) - 1) if _L[i].startswith("United States | ") and _L[i + 1].startswith("International | "))
    us = lrow(K, r"United States", i_us, 3)[:3]
    intl = lrow(K, r"International", i_us, 3)[:3]
    assert us[0] + intl[0] == sel["ns"][fy], (fy, us, intl)
    # the years Item 6 no longer prints, carried from the latest earlier vintage with its own source (the AWK and PYPL encoding)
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
    tests = {str(y): fy_tests[y] for y in sorted(fy_tests) if y <= fy}
    excluded = {}
    for y, t in tests.items():
        if not t["kept"]:
            excluded[y] = prints[[p["quarter"] for p in prints].index(f"Q4 {y}")]["fy_actual"]["excluded_why"]
            eps_n.pop(y)
    shares = {str(y): sel["sh"][y] for y in sorted(sel["sh"]) if y >= 2013}
    for y, s in v_prev["diluted_shares_m"].items():
        shares.setdefault(y, s)
    biz = quote(K, ("AbbVie is a global, research-based biopharmaceutical company formed in 2013 following separation from Abbott "
                    "Laboratories (Abbott).") if fy == 2016 else "AbbVie is a global, research-based biopharmaceutical company.")
    hum = sent(K, "HUMIRA accounted for approximately")
    life = sent(K, "The United States composition of matter patent for HUMIRA, which is AbbVie's largest")
    pat = quote(K, "The expiration or loss of patent protection and licenses may adversely affect AbbVie's future revenues and operating "
                   + ("income." if fy == 2013 else "earnings."))
    bio = quote(K, "AbbVie's biologic products " + ("are subject" if fy == 2016 else "may become subject") + " to competition from biosimilars.")
    txt = " ".join(lines(K)).lower()
    assert "cyclical" not in txt, fy
    words = {w: txt.count(w) for w in ("cloud", "e-commerce", "online", "streaming", "climate", "greenhouse", " oil ", "petroleum")}
    oilq = sent(K, "Due to oil market conditions in recent years") if words[" oil "] else None
    v = {"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy % 100:02d}",
         "periods": {str(y): {"issuer": "AbbVie Inc. (before 2013 the combined statements of Abbott's research-based pharmaceuticals business)",
                              "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": sel["ns"][y],
                              "net_income_m": sel["ni"][y], "eps_diluted": sel["eps"][y],
                              "eps_basis": ("diluted EPS" if y >= 2013 else "basic and diluted EPS on the 1,577 million shares distributed"),
                              "eps_pro_forma": None} for y in sorted(sel["eps"])},
         "eps_basis": "GAAP diluted EPS (Item 6); 2009-2012 on the 1,577 million shares distributed on 2013-01-01",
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
                           "distributed, 2008 carried from the FY2012 10-K); every year passes the one-off tests on the items the filings "
                           "list" + (" but FY2014 (the Shire transaction costs, after tax above its net earnings: excluded, a gap)"
                                     if excluded else "") + "; no filing publishes a year excluding only one-offs"),
         "revenue_note": f"net revenues, the FY{fy} 10-K's selected data (earlier years carried)",
         "shares_note": ("diluted weighted shares from 2013 (the years before carry the 1,577 million shares distributed, not a count)"
                         + {2013: "", 2014: "", 2015: "; the Pharmacyclics shares and the 2015 accelerated repurchase in as published",
                            2016: "; the Pharmacyclics and Stemcentrx shares and the 2015 and 2016 accelerated repurchases in as "
                                  "published"}[fy]),
         "why_quotes": [biz, hum, life], "risk_quotes": [pat, bio], "theme_words": words}
    vintages.append(v)
    THEMES[sid] = (day, words, oilq)
    v_prev = v
assert [v["eps_normalized"].get("2014") for v in vintages] == [None] * 4
assert vintages[-1]["eps_normalized"] == {"2008": 2.57, "2009": 2.94, "2010": 2.65, "2011": 2.18, "2012": 3.35, "2013": 2.56,
                                          "2015": 3.13, "2016": 3.63}

# ── the theme readings, on each 10-K's own words (every theme live by 2017-12-31 but OFFSHORE, which names IT services) ─────────
theme_reads = []
for sid, (day, w, oilq) in THEMES.items():
    fy = int(SOURCES[sid]["title"].split("fiscal ")[1][:4])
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
                     "contains no word 'climate' or 'greenhouse'"
                     + (f"; its one 'oil' is a sentence on the liquidity of certain countries: '{oilq}'" if oilq else ""))}]
    assert not any(w[k] for k in ("cloud", "e-commerce", "online", "streaming", "climate", "greenhouse", "petroleum")), (fy, w)

# ── dividends: each rate from the first filing that states it as declared ────────────────────────────────────────────────────
DIVS = [("Q1 2014", 0.42, "On February 20, the AbbVie board of directors increased the company’s quarterly cash dividend by 5 percent"),
        ("Q3 2014", 0.49, "On Oct. 20, the AbbVie board of directors authorized a new $5 billion stock repurchase program"),
        ("Q1 2015", 0.51, "On February 19, the AbbVie board of directors increased the company’s quarterly cash dividend by 4 percent"),
        ("10-Q Q3 2015", 0.57, "On October 30, 2015, the company announced that its board of directors declared an increase"),
        ("Q3 2016", 0.64, "AbbVie is also announcing today that its board of directors declared an increase"),
        ("Q3 2017", 0.71, "AbbVie is also announcing today that its board of directors declared an increase")]
dividends, extra = [], {}
for q, rate, start in DIVS:
    if q.startswith("10-Q"):
        acc = "0001104659-15-076607"
        p = path(acc, "10-Q__*.rows.txt")
        sid, day = source(acc, p, "AbbVie Inc. Form 10-Q for the third quarter of 2015 (the dividend sentence)")
    else:
        sid, p, day = sids[q]
    s = sent(p, start.lstrip("· "))
    assert f"${rate:.2f}" in s, (q, s)
    dividends.append({"published": day, "source": sid, "quarterly": rate, "annual": round(rate * 4, 2), "quote": s,
                      "note": "the first filing that states the rate as declared (the latest declared quarterly rate, annualized)"})

# ── repurchase programs and the accelerated share repurchases (text) ─────────────────────────────────────────────────────────
buyback_programs = [
    {"published": sids["Q3 2014"][2], "source": sids["Q3 2014"][0], "text": "a new $5 billion stock repurchase program authorized on 2014-10-20",
     "quote": dividends[1]["quote"]}]
for acc, txt, start in [("0001104659-15-040828", "a $5.0 billion accelerated share repurchase agreement of 2015-05-26",
                         "On May 26, 2015, AbbVie Inc. (“AbbVie”) entered into an accelerated share repurchase agreement"),
                        ("0001104659-16-125017", "a $3.8 billion accelerated share repurchase agreement of 2016-06-01",
                         "On June 1, 2016, AbbVie Inc. (“AbbVie”) entered into an accelerated share repurchase agreement")]:
    p = path(acc, "8-K__*.rows.txt")
    sid, day = source(acc, p, "AbbVie Inc. 8-K (Item 8.01): an accelerated share repurchase agreement")
    buyback_programs.append({"published": day, "source": sid, "text": txt, "quote": sent(p, start)})

# ── deals: agreed (text while pending), then closed (in the figures as published) or terminated ─────────────────────────────────
deals = []
for acc, item, name, status, start, doc in [
        ("0001104659-14-052136", "1.01", "Shire", "agreed", "On July 18, 2014, AbbVie issued the Rule 2.7 Announcement", "8-K__*"),
        ("0001104659-14-072560", "1.02", "Shire", "terminated", "On October 20, 2014, AbbVie and Shire entered into a Termination Agreement",
         "8-K__*"),
        ("0001104659-15-017787", "1.01", "Pharmacyclics", "agreed", "On March 4, 2015, AbbVie Inc., a Delaware corporation", "8-K__*"),
        ("0001104659-15-040562", "2.01", "Pharmacyclics", "closed", "On May 26, 2015, following acceptance by Offeror", "8-K__*"),
        ("0001104659-16-116276", "1.01", "Stemcentrx", "agreed", "AbbVie will acquire all of the outstanding equity interests in Stemcentrx",
         "8-K__*"),
        ("0001104659-16-124683", "2.01", "Stemcentrx", "closed", "On June 1, 2016, AbbVie Inc., a Delaware corporation", "8-K__*")]:
    p = path(acc, doc + ".rows.txt")
    sid, day = source(acc, p, f"AbbVie Inc. 8-K (Item {item}): the {name} transaction, {status}")
    q = sent(p, start)
    deals.append({"published": day, "source": sid, "deal": name, "status": status, "quote": q[:400] + ("..." if len(q) > 400 else "")})

# ── filings that add nothing (read by item text and exhibits) ─────────────────────────────────────────────────────────────
used = {acc for acc in FILINGS if any(SOURCES[s]["url"].split("/")[-2] == acc.replace("-", "") for s in SOURCES)}
adds_nothing = []
for acc, r in sorted(FILINGS.items(), key=lambda kv: kv[1][1]):
    if r[2] not in ("8-K", "8-K/A", "10-K", "10-K/A", "10-Q") or not (START <= r[0] <= CUT) or acc in used:
        continue
    if r[2] == "10-Q":
        why = "a 10-Q: read for the dividend and repurchase sentences (the releases are the prints)"
    elif "2.02" in (r[5] or ""):
        raise AssertionError(acc)
    else:
        why = f"Items {r[5]}: " + {"5.02": "officers and directors", "5.07": "the annual meeting's votes", "5.03": "the by-laws",
                                    "5.04": "a benefit plan's trading blackout"}.get((r[5] or "").split(",")[0],
                                                                                      "financing, notes, the Shire offer's documents "
                                                                                      "or a deal's exhibits: no print, guide, dividend "
                                                                                      "or theme fact")
    day, filed = published(acc)
    adds_nothing.append({"accession": acc, "form": r[2], "published": day, "filed": filed, "why": why})

# ── assemble: append, every earlier fact unchanged ────────────────────────────────────────────────────────────────────────────
F = copy.deepcopy(BASE)
F["_doc"] = BASE["_doc"] + (" Extended to 2017 by retro/generators/abbv/gen_abbv_1417.py (retro/README.md, \"ABBV 2014-2017\"): the Q4 "
                            "2013 to Q3 2017 releases, the FY2013-FY2016 10-Ks, two 8-K guide revisions, the dividends, the repurchase "
                            "and deal texts and the theme readings, appended; every 2008-2013 fact unchanged.")
F["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: (kv[1]["published"], kv[0])))
F["history_vintages"] = BASE["history_vintages"] + vintages
F["prints"] = BASE["prints"] + prints
F["guides"] = BASE["guides"] + guides
F["dividends"] = BASE["dividends"] + dividends
F["buyback_programs"] = BASE["buyback_programs"] + buyback_programs
F["theme_reads"] = BASE["theme_reads"] + sorted(theme_reads, key=lambda x: x["published"])
F["adds_nothing"] = BASE["adds_nothing"] + adds_nothing
F["deals"] = deals
for k in ("history_vintages", "prints", "guides", "dividends", "buyback_programs", "theme_reads", "deals"):
    assert [x["published"] for x in F[k]] == sorted(x["published"] for x in F[k]), k
assert base_of(F) == BASE0, "an earlier fact changed"
out = json.dumps(F, indent=1, ensure_ascii=False) + "\n"
if A.check:   # the committed sheet cut back to 2017 (later ranges append after it)
    _c = copy.deepcopy(COMMITTED)
    _c["sources"] = {k: v for k, v in _c["sources"].items() if v["published"] <= CUT}
    for k in LISTS:
        if k in _c:
            _c[k] = [x for x in _c[k] if x["published"] <= CUT]
    _c["_doc"] = _c["_doc"].split(" Extended to 2021")[0]
    assert out == json.dumps(_c, indent=1, ensure_ascii=False) + "\n", "the committed sheet differs from the regenerated one"
    print("--check: the committed sheet is reproduced byte for byte")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
ck = os.path.join(SP, "checklist_abbv_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{len(prints)} prints, {len(vintages)} vintages, {len(guides)} guides, {len(dividends)} dividends, {len(deals)} deal facts, "
      f"{len(SOURCES)} sources; {ck}: {sum(len(v) for v in CHECK.values())} strings")
for pr in prints:
    print(pr["quarter"], pr["published"], {k: pr[k] for k in ("sales_pct", "sales_xc_pct", "us_pct", "intl_xc_pct", "gross_margin_bp",
                                                              "op_margin_bp")}, pr["raw"]["dil_sh_m"], pr["guide"]["fy"], pr["guide"]["eps"],
          "NO FIELD" if pr["guide"].get("no_field") else "", (pr["fy_actual"]["eps_gaap"], pr["fy_actual"]["excluded"]) if "fy_actual" in pr else "")
for v in vintages:
    print(v["source"], v["published"], v["eps_normalized"], v["eps_excluded"].keys(), v["diluted_shares_m"], v["fcf_b"], v["groups"])
