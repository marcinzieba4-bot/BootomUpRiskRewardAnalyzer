#!/usr/bin/env python3
"""Extend retro/facts/AXP.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_axp.py: each raw figure is read from its own labelled row (the row is kept in the fact and written
to the verbatim checklist), every rate, margin and gap is computed, and every quoted sentence is asserted present in its own filing
word for word. Only filings accepted on or before 2021-12-31 are read. The downloads (keep <dir> in the session scratchpad):

    python3 retro/tools/edgar.py index 4962 <dir>
    python3 retro/tools/edgar.py fetch 4962 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/axp/gen_axp_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/AXP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_axp_1821.json

--facts-in is the 2008-2017 sheet gen_axp_1417.py writes (default: retro/facts/AXP.json, which must then hold 2008-2017 only).
What the batch reads and decides is in retro/README.md, "AXP 2018-2021".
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
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AXP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AXP.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path_of(acc, prefix):
    """A document of the filing, read by its rows (every document of 2018-2021 is HTML)."""
    hits = sorted(p for sub in ("tenk", "tenq", "eightk") for p in glob.glob(os.path.join(SP, sub, acc, prefix + "*.rows.txt")))
    assert len(hits) == 1, (acc, prefix, hits)
    return hits[0]


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def full(path):
    return norm(" ".join(lines(path)))


def quote(path, s):
    """A sentence or fragment, asserted word for word in its own filing and added to the checklist."""
    assert norm(s) in full(path), (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


def absent_word(path, word):
    """The word is not in the filing as a word of its own ('countercyclical', the capital buffer, is another word)."""
    assert not re.search(r"(?<![a-z])" + word + r"(?![a-z])", full(path), re.I), (path, word)


def count_word(path, word):
    return len(re.findall(r"(?<![a-z])" + word + r"(?![a-z])", full(path), re.I))


def heading(path, prefix):
    """A risk-factor heading or other whole line that starts with the prefix (exactly one), quoted whole."""
    hits = sorted({x for x in lines(path) if x.startswith(prefix)})
    assert len(hits) == 1, (path, prefix, hits)
    return quote(path, hits[0])


def tonum(t):
    t = t.strip().rstrip("*").replace("$", "").replace(",", "").strip()
    if t in ("—", "-", "–", "--", "", "-%", "—%", "―"):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    v = float(t.strip("()%"))
    return -v if neg else v


def numbers(rest):
    toks = [t for t in rest.replace("$", " ").replace("|", " ").split()
            if re.fullmatch(r"\(?[\d,]*\.?\d+\)?\*?%?|--|—|-|–|―|#|#%|-%|—%|N/A", t)]
    out = []
    for t in toks:
        if t in ("#", "#%", "N/A"):
            out.append(None)
            continue
        out.append(tonum(t))
    return out


def next_tday(d):
    return min(x for x in TDAYS if x > d)


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert START <= d <= CUT, acc
    hm = t.strftime("%H:%M")
    if hm >= "16:00" or d not in TDAYS:
        return next_tday(d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return d, f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


URL = lambda acc, fn: f"https://www.sec.gov/Archives/edgar/data/4962/{acc.replace('-', '')}/{fn}"
SRC = {}


def source(i, acc, title, fn, supports):
    p, filed = published(acc)
    SRC[f"AXP{i}"] = dict(published=p, filed=filed, title=title, url=URL(acc, fn), supports=supports)
    return f"AXP{i}"


pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)

# ── filings ─────────────────────────────────────────────────────────────────────
K = {2017: "0000004962-18-000032", 2018: "0000004962-19-000018", 2019: "0000004962-20-000030", 2020: "0000004962-21-000013"}
REL = {"Q4 2017": "0000004962-18-000012", "Q1 2018": "0000004962-18-000056", "Q2 2018": "0000004962-18-000090",
       "Q3 2018": "0000004962-18-000116", "Q4 2018": "0000004962-19-000004", "Q1 2019": "0000004969-19-000018",
       "Q2 2019": "0000004962-19-000045", "Q3 2019": "0000004962-19-000081", "Q4 2019": "0000004962-20-000013",
       "Q1 2020": "0000004962-20-000051", "Q2 2020": "0000004962-20-000076", "Q3 2020": "0000004962-20-000094",
       "Q4 2020": "0000004962-21-000006", "Q1 2021": "0000004962-21-000026", "Q2 2021": "0000004962-21-000040",
       "Q3 2021": "0000004962-21-000058"}
DIV = {2018: "0000004962-18-000111", 2019: "0000004962-19-000071"}
CCAR18, CCAR20 = "0000004962-18-000085", "0000004962-20-000071"
COVID = "0000004962-20-000039"          # the Investor Update of 2020-03-17 (Item 7.01): a Q1 2020 guide and no forecast beyond it
ASC606 = "0000004962-18-000042"         # the revenue recognition 8-K of 2018-03-09 (Item 7.01): preliminary quarterly trend, no vintage
TP20 = "0000004962-20-000044"           # the transfer pricing 8-K of 2020-03-20 (Item 7.01): segments only
TAX18 = "0000004962-18-000002"          # the Tax Act estimate of 2018-01-03 (Item 7.01): no figure the models read
for a in list(K.values()) + list(REL.values()) + list(DIV.values()) + [CCAR18, CCAR20, COVID, ASC606, TP20, TAX18]:
    assert START <= FILINGS[a][1][:10] <= CUT, a

TENK = {y: path_of(a, "10-K__") for y, a in K.items()}

ORDER = [("Q4 2017", 70), (2017, 71), ("Q1 2018", 72), ("Q2 2018", 73), ("div2018", 74), ("Q3 2018", 75), ("Q4 2018", 76),
         (2018, 77), ("Q1 2019", 78), ("Q2 2019", 79), ("div2019", 80), ("Q3 2019", 81), ("Q4 2019", 82), (2019, 83),
         ("covid", 84), ("Q1 2020", 85), ("Q2 2020", 86), ("Q3 2020", 87), ("Q4 2020", 88), (2020, 89), ("Q1 2021", 90),
         ("Q2 2021", 91), ("Q3 2021", 92)]
S, RS, SD = {}, {}, {}
DIV_SUPPORT = {2018: "$0.35 to $0.39", 2019: "$0.39 to $0.43"}
for k, i in ORDER:
    if isinstance(k, int):
        S[k] = source(i, K[k], f"American Express Company FY{k} 10-K (the financial statements in the 10-K itself)", FILINGS[K[k]][4],
                      f"the FY{k} history vintage ({k - 4}-{k} from Item 6, Selected Financial Data), the statement of income {k - 2}-{k}, "
                      f"billed business {k - 2}-{k}, Item 1 and Item 1A")
    elif k == "covid":
        p1 = path_of(COVID, "EX-99.1__")
        SC = source(i, COVID, f"American Express Company 8-K of {FILINGS[COVID][0]} (Item 7.01, press release on the Investor Update "
                              "Call)", os.path.basename(p1).split("__", 1)[1].replace(".rows.txt", ".htm"),
                    "the first-quarter 2020 revenue growth guide (FX-adjusted) and no forecast beyond the first quarter (the FY2020 "
                    "outlook withdrawn)")
    elif k.startswith("div"):
        y = int(k[3:])
        p1 = path_of(DIV[y], "EX-99.1__")
        SD[y] = source(i, DIV[y], f"American Express Company 8-K of {FILINGS[DIV[y]][0]} (Item 8.01, press release)",
                       os.path.basename(p1).split("__", 1)[1].replace(".rows.txt", ".htm"),
                       f"the quarterly dividend raised from {DIV_SUPPORT[y]} a share")
    else:
        docs = sorted(glob.glob(os.path.join(SP, "eightk", REL[k], "EX-99.*.rows.txt")))
        fn = os.path.basename(docs[0]).split("__", 1)[1].replace(".rows.txt", ".htm")
        exs = ", ".join(os.path.basename(d).split("__")[0].replace("EX-", "") for d in docs)
        RS[k] = source(i, REL[k], f"American Express Company {k} earnings release (8-K Items 2.02 and 7.01: exhibit"
                                  f"{'s' if len(docs) > 1 else ''} {exs})", fn,
                       f"{k} statement of income (five quarters), billed business, diluted EPS and shares"
                       + ("; the full-year actuals" if k.startswith("Q4") else ""))
assert not set(SRC) & set(f["sources"]), "a source id is taken"


# ── releases ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def merged(path):
    """The release's lines with a wrapped label joined to the line that carries its numbers."""
    M = []
    for x in lines(path):
        if M and M[-1] and not re.search(r"\d", M[-1]) and re.match(r"[a-z(]", x or "A") and re.search(r"\d", x):
            M[-1] = M[-1] + " " + x
        else:
            M.append(x)
    return M


def first(M, labels, after, n=5, path=None, stop=None):
    labels = [labels] if isinstance(labels, str) else labels
    for i in range(after, stop or len(M)):
        x = M[i]
        for lab in labels:
            if x.startswith(lab):
                rest = x[len(lab):]
                v = numbers(rest)
                if len(v) >= n and re.match(r"[\s$|]*[\d(—-]", rest):
                    if path:
                        CHECK.setdefault(path, []).append(x if norm(x) in full(path) else rest.strip())
                    return i, x, v
    raise KeyError((labels, after))


REV_LAB = ["Total revenues net of interest expense"]
PRE_LAB = ["Pretax income"]
EPS_LAB = ["Net income attributable to common shareholders", "Net income (loss) attributable to common shareholders"]
EXP_LAB = ["Total expenses"]
PROV_LAB = ["Total provisions for losses", "Total provisions for credit losses"]
SH_LAB = ["Average common shares outstanding (millions)", "Average common shares outstanding"]
QCOL = re.compile(r"Q[1-4]'\d\d|Q[1-4]’\d\d|(?:Mar|Jun|Sep|Dec)[a-z]* \d{1,2},")


def statement(q):
    """The release's five-quarter statement of income (one statement, five quarters, %, and from Q2 the year to date)."""
    found = []
    for d in sorted(glob.glob(os.path.join(SP, "eightk", REL[q], "EX-99.*.rows.txt"))):
        M = merged(d)
        heads = [i for i, x in enumerate(M) if x.lower() == "consolidated statements of income"]
        for h in heads:
            try:
                i_rev = first(M, REV_LAB, h, n=3)[0]
            except KeyError:
                continue
            if len(QCOL.findall(" ".join(M[h:i_rev]))) >= 5 and len(numbers(M[i_rev].split("|", 1)[1])) >= 5:
                found.append((d, M, h))
    assert len(found) == 1, (q, [x[0] for x in found])
    return found[0]


def release(q):
    p99, M, s = statement(q)
    i_rev, row_rev, rev = first(M, REV_LAB, s, path=p99)
    i_prov0 = [i for i in range(s, len(M)) if M[i].startswith("Provisions for")][0]
    _, row_prov, prov = first(M, PROV_LAB, i_prov0, path=p99)
    _, row_exp, exp = first(M, EXP_LAB, i_prov0, path=p99)
    _, row_pre, pre = first(M, PRE_LAB, s, path=p99)
    _, row_tax, tax = first(M, ["Income tax provision"], s, path=p99)
    i_dil = [i for i in range(s, len(M)) if M[i].upper() == "DILUTED"][0]
    i_e, row_eps, eps = first(M, EPS_LAB, i_dil, path=p99)
    i_s, row_sh, sh = first(M, SH_LAB, i_dil, path=p99)
    assert i_e == i_dil + 1 and i_s == i_dil + 2, (q, "the diluted EPS and shares rows follow the heading")
    ib = [i for i in range(s, len(M)) if M[i].startswith("Card billed business") or M[i].startswith("Billed business")][0]
    tb = [M[i] for i in range(ib, ib + 8) if M[i].startswith("Total |") or M[i].startswith("Worldwide |")][0]
    CHECK.setdefault(p99, []).append(tb)
    bb = numbers(tb.split("|", 1)[1])
    for v in (rev, exp, prov, pre, eps, sh, bb):
        assert len(v) >= 5 and None not in v[:5], (q, v)
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], expense_m=exp[0], expense_prior_m=exp[4],
               provision_m=prov[0], provision_prior_m=prov[4], pretax_m=pre[0], pretax_prior_m=pre[4], billed_b=bb[0],
               billed_prior_b=bb[4])
    rows = dict(rev=row_rev, exp=row_exp, prov=row_prov, pre=row_pre, eps=row_eps, shares=row_sh, billed=tb)
    out = dict(raw=raw, rows=rows, eps_q=eps[0], eps_q_prior=eps[4], diluted_shares_m=sh[0], eps_label=row_eps.split(" |")[0])
    if q.startswith("Q4"):         # one statement: five quarters, %, the year, the year before, %
        for v in (rev, exp, prov, pre, tax, eps, sh, bb):
            assert len(v) == 9, (q, v)
        yr = lambda v: (v[6], v[7])
        out["year"] = dict(fy=int(q[3:]), rev=yr(rev), exp=yr(exp), prov=yr(prov), pre=yr(pre), tax=yr(tax), eps=yr(eps),
                           shares=yr(sh), billed=yr(bb), rows=[row_rev, row_exp, row_prov, row_pre, row_tax, row_eps, row_sh, tb])
    return out


R = {q: release(q) for q in REL}
DOCS = {q: sorted(glob.glob(os.path.join(SP, "eightk", REL[q], "EX-99.*.rows.txt"))) for q in REL}


def q_in(q, s):
    """A sentence asserted in one of the release's exhibits (the first that holds it)."""
    for d in DOCS[q]:
        if norm(s) in full(d):
            return quote(d, s)
    raise AssertionError((q, s[:100]))


# ── EPS excluding one-offs, where a Q4 release prints the year's (the ACN rule, as FY2012-FY2016 in the earlier batches) ──────
# 'gaap' is every GAAP figure a filing prints for the year (the FY2018 10-K restates 2016 and 2017 for the revenue recognition
# standard, applied from 2016: $5.61 and $2.99); 'src' is the release that first prints the figure excluding one-offs, which holds
# from its own date in every later vintage and Q4 print that holds the year
ADJ = {}
ADJ[2017] = dict(eps=5.87, gaap=(2.97, 2.99), src="Q4 2017",
                 rows=[q_in("Q4 2017", "Diluted earnings per share excluding the tax charge | 1.58 | 5.87")],
                 why=q_in("Q4 2017", "Excluding the impacts of the Tax Act, earnings per share were $5.87."),
                 what="the Tax Act charge ($2.6 billion; GAAP $2.97, then $2.99 as the FY2018 10-K restates the year for the revenue "
                      "recognition standard)")
ADJ[2018] = dict(eps=7.33, gaap=(7.91,), src="Q4 2019",
                 rows=[q_in("Q4 2019", "Adjusted Diluted Earnings Per Common Share1 | 2.03 | 1.74 | 17 | 8.20 | 7.33 | 12")],
                 why=q_in("Q4 2019", "Adjusted earnings per share was $8.20 (excluding the impact of a litigation-related charge in the "
                                     "first quarter of 2019), compared with $7.33 a year ago (excluding certain discrete tax benefits in "
                                     "the fourth quarter of 2018)."),
                 what="the discrete tax benefits of Q4 2018 ($496 million, $0.58 a share; GAAP $7.91)")
ADJ[2019] = dict(eps=8.20, gaap=(7.99,), src="Q4 2019", rows=ADJ[2018]["rows"], why=ADJ[2018]["why"],
                 what="the Q1 2019 litigation-related charge ($0.21 a share; GAAP $7.99)")
ADJ_NOTE = {y: (f"FY{y % 100:02d} ${a['eps']:.2f}, diluted EPS excluding {a['what']} (the {a['src']} release's figure; the ACN "
                f"rule)") for y, a in ADJ.items()}
# before the FY2018 10-K is public, FY2017's note leaves out the figure that 10-K restates
ADJ_2017_FIRST = ADJ_NOTE[2017].replace(", then $2.99 as the FY2018 10-K restates the year for the revenue recognition standard", "")
assert ADJ_2017_FIRST != ADJ_NOTE[2017]
V16 = old["history_vintages"][-1]
assert V16["fy_label"] == "FY16"
# the earlier batches' figures excluding one-offs (FY2012 $4.40, FY2013 $4.91, FY2015 $5.38, FY2016 $5.93), each with its GAAP figures
OLD_ADJ = {2012: (3.89,), 2013: (4.88,), 2015: (5.05,), 2016: (5.65, 5.61)}
assert {y: V16["eps_normalized"][str(y)] for y in OLD_ADJ} == {2012: 4.40, 2013: 4.91, 2015: 5.38, 2016: 5.93}

# the quarter's one-offs as the releases list them, asserted (text only)
q_in("Q4 2018", "The current period included $496 million, or $0.58 per share, of certain discrete tax benefits.")
q_in("Q1 2019", "First-quarter earnings per share of $1.80 included an addition to legal reserves of $0.21 per share related to a "
                "merchant litigation that has now been resolved.")
RESERVE_Q1_20 = q_in("Q1 2020", "The increase was driven primarily by significant reserve builds of $1.7 billion which reflect "
                                "deterioration of the global estimated macroeconomic outlook as a result of COVID-19 impacts.")
RELEASE_Q4_20 = q_in("Q4 2020", "Consolidated provisions for credit losses drove a $111 million benefit this quarter, primarily reflecting "
                                "a reserve release2 of $674 million due to an improving macroeconomic outlook during the quarter and "
                                "strong credit performance, as well as lower net write-offs.")

NOTES = {
    "Q4 2017": (f"the quarter carries the Tax Act charge ($2.6 billion); the release prints the year's EPS without it ($5.87; GAAP "
                f"$2.97), used as FY2017's EPS (the ACN rule): '{ADJ[2017]['rows'][0]}' '{ADJ[2017]['why']}'"),
    "Q1 2018": ("from 2018 the revenue recognition standard is applied (full retrospective to 2016: certain card costs no longer net "
                "against discount revenue), the year-ago quarter as this release prints it: '" +
                q_in("Q1 2018", "This earnings release reflects the company's adoption of new revenue recognition guidance issued by the "
                                "Financial Accounting Standards Board related to contracts with customers effective January 1, 2018") +
                "'"),
    "Q4 2018": ("the quarter carries $496 million of discrete tax benefits; no filing to this date prints the year without them, so "
                "FY2018 is GAAP $7.91 here"),
    "Q1 2019": "the quarter carries a $0.21-a-share litigation-related charge, GAAP as published",
    "Q4 2019": (f"the release prints the year's EPS without the Q1 2019 litigation-related charge ($8.20; GAAP $7.99), and FY2018's "
                f"without the Q4 2018 discrete tax benefits ($7.33; GAAP $7.91), used as their EPS (the ACN rule): "
                f"'{ADJ[2019]['rows'][0]}' '{ADJ[2019]['why']}'"),
    "Q1 2020": ("the current expected credit loss standard (CECL) is adopted from 2020-01-01 and the quarter's provisions carry the "
                f"COVID-19 reserve builds, GAAP as published (a lender's credit cost, the JPM and WFC reading): '{RESERVE_Q1_20}'"),
    "Q4 2020": f"the quarter's provisions are a benefit on a reserve release, as published: '{RELEASE_Q4_20}'",
}
OUTLOOK_WORDS = {
    "Q1 2018": q_in("Q1 2018", "we expect revenues to be up at least 8 percent this year"),
    "Q2 2018": q_in("Q2 2018", "We expect 2018 revenues to be up at least 9 percent"),
    "Q4 2020": q_in("Q4 2020", "provides us with a solid foundation as we move into 2021, which we see as a transition year"),
}
NEXT_PRINT = {q: (lambda n, y: f"Q{n} {y} print (the quarter ends in {['March', 'June', 'September', 'December'][n - 1]})")(
    int(q[1]) % 4 + 1, int(q[3:]) + (1 if q[1] == "4" else 0)) for q in REL}

prints = []
for q in REL:
    r = R[q]
    raw = r["raw"]
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = published(REL[q])
    when = "after the close" if "after the close" in filed else "before the open"
    assert when in filed, (q, filed)
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=RS[q], release=dt.date.fromisoformat(pub).strftime("%b %d").replace(" 0", " "),
             release_time=f"8-K {filed}; the release came {when}", period_end=f"{fy}-{[3, 6, 9, 12][qn - 1]:02d}-"
             f"{[31, 30, 30, 31][qn - 1]}", raw=raw, rows=r["rows"],
             sales_b=round(raw["revenue_m"] / 1000, 3), billed_b=raw["billed_b"],
             sales_pct=r1(pct(raw["revenue_prior_m"], raw["revenue_m"])), seq_pct=r1(pct(raw["revenue_prev_q_m"], raw["revenue_m"])),
             pretax_margin=r2(pm), pretax_margin_bp=r1((pm - pm0) * 100),
             expense_pct=r1(pct(raw["expense_prior_m"], raw["expense_m"])),
             expense_gap_pp=r1(pct(raw["expense_prior_m"], raw["expense_m"]) - pct(raw["revenue_prior_m"], raw["revenue_m"])),
             credit_cost=r2(cc), credit_cost_bp=r1((cc - cc0) * 100),
             billed_pct=r1(pct(raw["billed_prior_b"], raw["billed_b"])),
             eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"], diluted_shares_m=r["diluted_shares_m"])
    p["sales_note"] = (f"revenues net of interest expense ${raw['revenue_m']:,.0f}M vs ${raw['revenue_prior_m']:,.0f}M a year earlier, "
                       f"${raw['revenue_prev_q_m']:,.0f}M the quarter before (the release's five-quarter statement of income)")
    p["billed_note"] = (f"billed business ${raw['billed_b']:.1f}B vs ${raw['billed_prior_b']:.1f}B; provisions for "
                        f"{'credit ' if fy >= 2020 else ''}losses ${raw['provision_m']:,.0f}M vs ${raw['provision_prior_m']:,.0f}M "
                        f"({p['credit_cost']:.2f}% of revenues)")
    p["eps_note"] = f"diluted EPS (no discontinued operations) ${r['eps_q']:.2f} vs ${r['eps_q_prior']:.2f}, GAAP"
    p["shares_note"] = (f"diluted shares {r['diluted_shares_m']:,.0f}M; expenses ${raw['expense_m']:,.0f}M vs "
                        f"${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = NEXT_PRINT[q]
    if q in NOTES:
        p["note"] = NOTES[q]
    if q in OUTLOOK_WORDS:
        p["outlook_words"] = OUTLOOK_WORDS[q]
    if q.startswith("Q4"):
        y = r["year"]
        pre_m = y["pre"][0] / y["rev"][0] * 100
        eps_n, why = y["eps"][0], f"diluted EPS, GAAP ({q} release)"
        if fy in ADJ and ADJ[fy]["src"] == q:
            assert y["eps"][0] in ADJ[fy]["gaap"], (q, y["eps"])
            eps_n, why = ADJ[fy]["eps"], (ADJ_2017_FIRST if fy == 2017 else ADJ_NOTE[fy]).split(", ", 1)[1]
        prior_eps = y["eps"][1]
        allg = {**OLD_ADJ, **{k: a["gaap"] for k, a in ADJ.items()}}
        adj_v = {**{k: V16["eps_normalized"][str(k)] for k in OLD_ADJ}, **{k: a["eps"] for k, a in ADJ.items()}}
        if fy - 1 in adj_v and (fy - 1 not in ADJ or SRC[RS[ADJ[fy - 1]["src"]]]["published"] <= pub):
            # the year it republishes keeps (or, from the release that first prints it, takes) the company's figure excluding one-offs
            assert prior_eps in allg[fy - 1], (q, prior_eps)
            prior_eps = adj_v[fy - 1]
        p["fy_actual"] = dict(
            fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps_n, revenue_usd_b=round(y["rev"][0] / 1000, 3),
            diluted_shares_m=y["shares"][0],
            normalization_note=f"FY{fy % 100:02d} ${eps_n:.2f}, {why}",
            op_margin=r2(pre_m), op_margin_note=(f"FY{fy % 100:02d} pretax income ${y['pre'][0]:,.0f}M / revenues net of interest "
                                                 f"expense ${y['rev'][0]:,.0f}M ({q} release)"),
            pretax_margin=r2(pre_m), pretax_margin_note=(f"FY{fy % 100:02d} pretax income ${y['pre'][0]:,.0f}M / revenues net of "
                                                         f"interest expense ${y['rev'][0]:,.0f}M ({q} release)"),
            sales_growth=r1(pct(y["rev"][1], y["rev"][0])), billed_b=y["billed"][0], billed_growth=r1(pct(y["billed"][1], y["billed"][0])),
            tax_rate=round(y["tax"][0] / y["pre"][0], 4), tax_note=f"FY{fy % 100:02d} income tax provision ${y['tax'][0]:,.0f}M on pre-tax ${y['pre'][0]:,.0f}M",
            restates={str(fy - 1): dict(eps=prior_eps, revenue_usd_b=round(y["rev"][1] / 1000, 3), diluted_shares_m=y["shares"][1])},
            rows=y["rows"])
    prints.append(p)


# ── history vintages: the FY2017-FY2020 10-Ks' five-year summaries (Item 6); earlier years from the FY2016 vintage ─────────────
def five_year(fy):
    p = TENK[fy]
    L = lines(p)
    h = [i for i, x in enumerate(L) if x == "ITEM 6. SELECTED FINANCIAL DATA"][-1]
    hdr = L[h + 1]
    yrs = [int(t) for t in re.findall(r"\b(?:19|20)\d\d\b", hdr)]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs)
    i_rev = [i for i in range(h, h + 10) if L[i].startswith("Total revenues net of interest expense |")][0]
    i_c = [i for i in range(h, h + 60) if L[i].startswith("Net income attributable to common shareholders:")][0]
    i_cd = [i for i in range(i_c, i_c + 4) if L[i].startswith("Diluted |")][0]
    i_s = [i for i in range(h, h + 80) if L[i] == "Average common shares outstanding (millions):"][0]
    i_sd = [i for i in range(i_s, i_s + 4) if L[i].startswith("Diluted |")][0]
    rows = [L[i_rev], L[i_cd], L[i_sd]]
    for x in rows:
        CHECK.setdefault(p, []).append(x)
    rv, ev, sv = (numbers(x.split("|", 1)[1]) for x in rows)
    assert len(rv) == len(ev) == len(sv) == 5, (fy, rows)
    return {fy - i: dict(eps=ev[i], rev=rv[i], shares=sv[i], src=S[fy]) for i in range(5)}, rows


FV = {fy: five_year(fy) for fy in K}


def history(vfy):
    """The ten fiscal years to vfy, each from the latest 10-K (by vfy) that reports it; years before the new five-year summaries
    from the FY2016 vintage, as the 2008-2017 sheet holds them."""
    out = {}
    for y in range(vfy - 9, vfy + 1):
        ks = [k for k in FV if k <= vfy and y in FV[k][0]]
        if ks:
            out[y] = FV[max(ks)][0][y]
        else:
            v = V16
            out[y] = dict(eps=v["eps_normalized"][str(y)], rev=v["revenue_usd_b"][str(y)] * 1000, shares=v["diluted_shares_m"][str(y)],
                          src=v["eps_sources"][str(y)], rsrc=v["revenue_sources"][str(y)], ssrc=v["shares_sources"][str(y)])
    return out


def vstmt(fy):
    """The 10-K's consolidated statement of income: revenues, discount revenue, net card fees, pretax income and tax (3 years);
    the billed business table."""
    p = TENK[fy]
    L = lines(p)
    i0 = [i for i, x in enumerate(L) if x == "CONSOLIDATED STATEMENTS OF INCOME"][-1]
    got = {}
    for k, labs in (("disc", ["Discount revenue |"]), ("fees", ["Net card fees |"]),
                    ("total", ["Total revenues net of interest expense |"]),
                    ("pre", ["Pretax income |"]), ("tax", ["Income tax provision |"])):
        row = [L[i] for i in range(i0, i0 + 60) if any(L[i].startswith(lab) for lab in labs)][0]
        CHECK.setdefault(p, []).append(row)
        got[k] = (numbers(row.split("|", 1)[1])[:3], row)
    assert got["total"][0][0] == FV[fy][0][fy]["rev"], (fy, "the statement and the five-year summary differ")
    ib = [i for i, x in enumerate(L) if x in ("Card billed business: (billions)", "Billed business: (billions)")][0]
    tb = [L[i] for i in range(ib, ib + 5) if L[i].startswith("Total |") or L[i].startswith("Worldwide |")][0]
    CHECK.setdefault(p, []).append(tb)
    return got, numbers(tb.split("|", 1)[1])[:3], tb


TENK_Q, THEME_WORDS, CRYPTO_Q = {}, {}, {}
OPENING = {2017: "American Express Company, together with its consolidated subsidiaries, is a global services company that provides "
                 "customers with access to products, insights and experiences that enrich lives and build business success.",
           2018: "American Express Company is a globally integrated payments company that provides customers with access to products, "
                 "insights and experiences that enrich lives and build business success.",
           2019: "We are a globally integrated payments company that provides our customers with access to products, insights and "
                 "experiences that enrich lives and build business success.",
           2020: "We are a globally integrated payments company that provides our customers with access to products, insights and "
                 "experiences that enrich lives and build business success."}
for fy in K:
    t = TENK[fy]
    absent_word(t, "cyclical")               # the 10-Ks' 'countercyclical' is the capital buffer, another word
    assert count_word(t, "countercyclical") >= (0 if fy == 2020 else 1), fy
    for w in ("greenhouse", "offshore", "offshoring", "electric vehicles?", "crypto\\w*", "cryptocurrenc\\w*"):
        absent_word(t, w)
    econ = heading(t, "Difficult conditions in the business and economic environment")
    comp = heading(t, "We face continued intense competitive pressure that may")
    partner = heading(t, "We face substantial and increasingly intense competition for partner relationships" if fy == 2017 else
                      "We face intense competition for partner relationships")
    TENK_Q[fy] = [quote(t, OPENING[fy]), econ, comp, partner]
    # crypto: the competition risk factor lists digital currencies and distributed ledgers among alternative payment competitors
    m = re.search(r"digital currencies[^.;]*?blockchain and similar distributed ledger technologies", full(t))
    assert m, fy
    CRYPTO_Q[fy] = quote(t, m.group(0))
    cl = re.search(r"\(including with respect to mobile technologies, tokenization, big data[^)]*cloud storage solutions\)", full(t))
    assert cl and count_word(t, "cloud") == 1, fy
    tw = {"OFFSHORE": f"the FY{fy} 10-K names no offshore delivery",
          "CLOUD": f"the FY{fy} 10-K's one cloud is a technology of the third parties that process card transactions "
                   f"('{quote(t, cl.group(0))}'), not a business it displaces",
          "EV": f"the FY{fy} 10-K names no electric vehicle"}
    if fy == 2020:
        ec = quote(t, "an increased shift to e-commerce and demand for contactless payments")
        st = quote(t, "in categories that are relevant in the current environment, such as wireless, streaming services, business "
                      "essentials and food delivery")
        assert count_word(t, "e-commerce") == 1 and count_word(t, "streaming") == 1
        tw["ECOMMERCE"] = f"the FY{fy} 10-K's one e-commerce is a shift in how card members pay ('{ec}'), not a retailer's"
        tw["STREAMING"] = f"the FY{fy} 10-K's one streaming is a rewards category ('{st}'), not a network it owns"
    else:
        absent_word(t, "e-commerce")
        absent_word(t, "streaming")
        tw["ECOMMERCE"] = f"the FY{fy} 10-K names no e-commerce"
        tw["STREAMING"] = f"the FY{fy} 10-K names no streaming"
    quote(t, "adverse changes in the business climate")
    quote(t, "a favorable climate for continued business investment and new business formation")
    if fy >= 2019:
        cc = quote(t, "Climate change may exacerbate certain of these threats, including the frequency and severity of weather-related "
                      "events.")
        assert count_word(t, "climate") == 3 and count_word(t, "climate change") == 1, fy
        tw["ENERGY_TRANSITION"] = (f"the FY{fy} 10-K names no greenhouse gas, oil or reserves; its climate change is a physical risk "
                                   f"to operations ('{cc}'), its other climates the business climate")
    else:
        assert count_word(t, "climate") == 2, fy
        tw["ENERGY_TRANSITION"] = (f"the FY{fy} 10-K names no greenhouse gas or climate change (its two 'climate's are the business "
                                   "climate of the goodwill test and of business investment)")
    THEME_WORDS[fy] = tw
# the competitor sentence of the FY2017 and FY2018 10-Ks (the same list, before the CRYPTO theme is live) and the anti-money
# laundering sentence from the FY2019 10-K, asserted
for fy in (2019, 2020):
    quote(TENK[fy], "Emerging technologies, such as digital currencies, could limit our ability to track the movement of funds.")
quote(TENK[2017], "four reportable operating segments: USCS, ICNS, GCS and GMS.")
quote(TENK[2018], "three reportable operating segments: Global Consumer Services Group (GCSG), Global Commercial Services (GCS) and "
                  "Global Merchant & Network Services (GMNS).")

BUSINESS = {2017: ("charge and credit cards, a card network and merchant services; a bank holding company (U.S. Consumer Services, "
                   "International Consumer and Network Services, Global Commercial Services, Global Merchant Services)"),
            2018: ("charge and credit cards, a card network and merchant services; a bank holding company (Global Consumer Services "
                   "Group, Global Commercial Services, Global Merchant and Network Services)"),
            2019: ("credit and charge cards, a card network and merchant services; a bank holding company (Global Consumer Services "
                   "Group, Global Commercial Services, Global Merchant and Network Services)"),
            2020: ("credit and charge cards, a card network and merchant services; a bank holding company (Global Consumer Services "
                   "Group, Global Commercial Services, Global Merchant and Network Services)")}
vintages = []
for vfy in K:
    qs = TENK_Q[vfy]
    st, bb, tb = vstmt(vfy)
    tot, disc, fees, pre, tax = (st[k][0] for k in ("total", "disc", "fees", "pre", "tax"))
    h = history(vfy)
    vpub = SRC[S[vfy]]["published"]
    eps_src = {y: h[y]["src"] for y in h}
    eps = {y: h[y]["eps"] for y in h}
    for y, gaap in OLD_ADJ.items():         # the earlier batches' figures excluding one-offs, in every vintage that holds the year
        if y in eps and h[y]["src"] in (S[k] for k in K):
            assert eps[y] in gaap, (vfy, y, eps[y])
            eps[y], eps_src[y] = V16["eps_normalized"][str(y)], V16["eps_sources"][str(y)]
    for y, a in ADJ.items():                # this batch's, from the release that first prints each
        if y in eps and SRC[RS[a["src"]]]["published"] <= vpub:
            assert eps[y] in a["gaap"], (vfy, y, eps[y])
            eps[y], eps_src[y] = a["eps"], RS[a["src"]]
    groups = [["Discount revenue", round(disc[0] / 1000, 3), r1(pct(disc[1], disc[0]))],
              ["Net card fees", round(fees[0] / 1000, 3), r1(pct(fees[1], fees[0]))],
              ["Other revenues net of interest expense", round((tot[0] - disc[0] - fees[0]) / 1000, 3),
               r1(pct(tot[1] - disc[1] - fees[1], tot[0] - disc[0] - fees[0]))]]
    srcs = sorted({eps_src[y] for y in h} | {h[y].get("rsrc", h[y]["src"]) for y in h} | {S[vfy]}, key=lambda x: int(x[3:]))
    why = (" ".join(f"'{s}'" for s in qs) + f" (FY{vfy} 10-K); DURABLE, risk 2: the 10-K ties results to the economy and names "
           "competition on merchant pricing and for partners, a cycle and a competitive field, but no 10-K of FY2006-FY" + str(vfy) +
           " calls its own business cyclical (its 'countercyclical' is the capital buffer); no theme in taxonomy_eras.json is live for "
           "a card issuer and network on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words "
           "stay here (the PEP obesity rule)")
    lo = vfy - 9
    adj_here = [y for y, a in ADJ.items() if y in h and SRC[RS[a["src"]]]["published"] <= vpub]
    adj_txt = "; ".join(ADJ_2017_FIRST if y == fy == 2017 else ADJ_NOTE[y] for y in sorted(adj_here))
    old_txt = ", ".join(f"FY{y % 100:02d} ${V16['eps_normalized'][str(y)]:.2f}" for y in sorted(OLD_ADJ) if y in h)
    norm_txt = ("diluted EPS from continuing operations before accounting changes, each year from the latest filing that reports it, "
                "GAAP where no filing publishes a figure excluding only one-offs on that basis; no year meets the AAPL FY2002 test or "
                f"its mirror; {lo}-{vfy - 5} as the FY2016 vintage holds them, {vfy - 4} on from Item 6 of the FY{vfy} 10-K"
                + (" and earlier years from the FY2017 to FY" + str(vfy - 1) + " 10-Ks" if vfy > 2017 else "")
                + (" (the revenue recognition standard applied from 2016 as the FY2018 to FY" + str(vfy) + " 10-Ks restate it; 2015 "
                   "and earlier as first published, a seam)" if vfy >= 2018 else "")
                + f"; {old_txt} are the Q4 releases' figures excluding their listed one-offs (the earlier batches), in every vintage "
                  "that holds the year"
                + (f"; {adj_txt}, in every vintage from that release that holds the year" if adj_txt else ""))
    pre_m = pre[0] / tot[0] * 100
    v = dict(
        published=vpub, sources=srcs, fy_label=f"FY{vfy % 100:02d}", kind="DURABLE", why=why,
        eps_normalized={str(y): eps[y] for y in h}, eps_sources={str(y): eps_src[y] for y in h}, eps_excluded={},
        eps_first_excluded={},
        revenue_usd_b={str(y): round(h[y]["rev"] / 1000, 3) for y in h},
        revenue_sources={str(y): h[y].get("rsrc", h[y]["src"]) for y in h},
        diluted_shares_m={str(y): h[y]["shares"] for y in h}, shares_sources={str(y): h[y].get("ssrc", h[y]["src"]) for y in h},
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=r2(pre_m), prev_fy_op_margin_note=f"FY{vfy % 100:02d} pretax income ${pre[0]:,.0f}M / "
                                                            f"total revenues net of interest expense ${tot[0]:,.0f}M",
        prev_fy_pretax_margin=r2(pre_m), prev_fy_pretax_margin_note=f"FY{vfy % 100:02d} pretax income "
                                                                    f"${pre[0]:,.0f}M / total revenues net of interest expense ${tot[0]:,.0f}M",
        prev_fy_sales_growth=r1(pct(tot[1], tot[0])), prev_fy_billed_b=bb[0], prev_fy_billed_growth=r1(pct(bb[1], bb[0])),
        tax_rate=round(tax[0] / pre[0], 4), tax_note=f"FY{vfy % 100:02d} income tax provision ${tax[0]:,.0f}M on pre-tax ${pre[0]:,.0f}M",
        business_line=BUSINESS[vfy], groups=groups,
        groups_basis=f"FY{vfy % 100:02d} revenues by component (discount revenue, net card fees, the rest of total revenues net of "
                     f"interest expense; FY{vfy % 100:02d} growth)",
        company="American Express Company", exchange="NYSE", pe_window_start="", fiscal_year="year ended December 31,",
        rows=FV[vfy][1] + [st[k][1] for k in ("total", "disc", "fees", "pre", "tax")] + [tb],
        normalization=norm_txt, theme_words=THEME_WORDS[vfy], crypto_quote=CRYPTO_Q[vfy])
    vintages.append(v)

# ── guides: the EPS ranges as published (where a release gives a GAAP range beside one excluding a listed one-off, the latter, the
#    basis of the history's year); 'at the high end' and 'at least' are words or bounds (no field); revenue growth ranges for the
#    year or the next quarter feed BASE (method r2: the next-quarter guide first, then the fiscal-year one); the Investor Update of
#    2020-03-17 withdraws the FY2020 outlook ──────────────────────────────────────────────────────────────────────────────────
GUIDES = [
    ("Q4 2017", 2018, 6.90, 7.30, "We expect 2018 earnings per share to be between $6.90 and $7.30.", None),
    ("Q1 2018", 2018, 6.90, 7.30, "we expect revenues to be up at least 8 percent this year and EPS to be at the high end of the $6.90 to "
                                  "$7.30 range we set back in January.",
     "the range restated; 'at the high end' is words (no field), so the range stands"),
    ("Q2 2018", 2018, 6.90, 7.30, "we are reaffirming our full-year EPS guidance at the high end of the $6.90 – $7.30 range we set "
                                  "earlier this year.", "the range restated; 'at the high end' is words (no field), so the range stands"),
    ("Q3 2018", 2018, 7.30, 7.40, "we now expect full-year 2018 revenues to be up 9 to 10 percent and adjusted EPS to be $7.30 to $7.40, "
                                  "up from the $6.90 to $7.30 range we set at the start of the year.",
     "the adjusted outlook, the only range given: 'The company's adjusted EPS outlook, a non-GAAP measure, excludes discrete tax benefits "
     "that may be recognized in the fourth quarter of 2018.'"),
    ("Q4 2018", 2019, 7.85, 8.35, "We expect full year 2019 revenue growth to be between 8 and 10 percent and EPS to be between $7.85 "
                                  "and $8.35, subject to contingencies.", None),
    ("Q1 2019", 2019, 7.85, 8.35, "The 2019 adjusted EPS guidance, a non-GAAP measure, remains between $7.85 and $8.35.",
     "excluding the Q1 2019 litigation-related charge; the GAAP range is shown, not used: 'The company's 2019 EPS guidance on a GAAP "
     "basis, which includes the impact of a litigation-related charge in Q1'19, is between $7.64 and $8.14.'"),
    ("Q2 2019", 2019, 7.85, 8.35, "The 2019 adjusted EPS guidance, a non-GAAP measure, is between $7.85 and $8.35.",
     "excluding the Q1 2019 litigation-related charge; the GAAP range is shown, not used: 'The company's 2019 EPS guidance on a GAAP "
     "basis, which includes the impact of a litigation-related charge in Q1'19, is between $7.64 and $8.14.'"),
    ("Q3 2019", 2019, 7.85, 8.35, "The 2019 adjusted EPS guidance, a non-GAAP measure, is between $7.85 and $8.35 and excludes the "
                                  "litigation-related charge and any contingencies that may occur in the fourth quarter.",
     "excluding the Q1 2019 litigation-related charge; the GAAP range is shown, not used: 'The company's 2019 EPS guidance on a GAAP "
     "basis, which includes the impact of a litigation-related charge in Q1'19, is between $7.64 and $8.14.'"),
    ("Q4 2019", 2020, 8.85, 9.25, "For 2020, we expect revenue growth in the range of 8 to 10 percent on an FX-adjusted basis and "
                                  "earnings of $8.85 - $9.25 per share.", None),
]
guides = []
for q, gfy, lo, hi, s, extra in GUIDES:
    s = q_in(q, s)
    note = f"FY{gfy} EPS ${lo:.2f}-{hi:.2f}: '{s}'"
    if extra:
        for t in re.findall(r"'([^']+)'", extra):
            if t not in ("at the high end",):
                q_in(q, t)
        note += f" ({extra})"
    g = dict(published=SRC[RS[q]]["published"], source=RS[q], fy=gfy, kind="eps_range", eps_lo=lo, eps_hi=hi, note=note)
    if q in ("Q1 2019", "Q2 2019", "Q3 2019"):
        g["basis"] = "excluding the Q1 2019 litigation-related charge, as the release gives it beside the GAAP range"
    guides.append(g)
REV_GUIDES = [   # (release, kind, fy or quarter, lo, hi, quote, basis)
    ("Q3 2018", "rev_growth", 2018, 9, 10, "we now expect full-year 2018 revenues to be up 9 to 10 percent", "as reported"),
    ("Q4 2018", "rev_growth", 2019, 8, 10, "We expect full year 2019 revenue growth to be between 8 and 10 percent", "as reported"),
    ("Q1 2019", "rev_growth", 2019, 8, 10, "The company's 2019 revenue growth guidance remains 8-10 percent.", "as reported"),
    ("Q2 2019", "rev_growth", 2019, 8, 10, "we are reaffirming our 2019 financial guidance of 8 to 10 percent revenue growth",
     "as reported"),
    ("Q3 2019", "q_rev_growth", "Q4 2019", 8, 10, "expect revenue growth of 8 to 10 percent for the fourth quarter", "as reported"),
    ("Q4 2019", "rev_growth", 2020, 8, 10, "For 2020, we expect revenue growth in the range of 8 to 10 percent on an FX-adjusted basis",
     "FX-adjusted"),
]
for q, kind, per, lo, hi, s, basis in REV_GUIDES:
    s = q_in(q, s)
    g = dict(published=SRC[RS[q]]["published"], source=RS[q], kind=kind, rev_lo=lo, rev_hi=hi, basis=basis,
             note=f"{'FY' + str(per) if kind == 'rev_growth' else 'the quarter in progress:'} revenue growth {lo}-{hi}% ({basis}" +
                  (", as stated, no currency effect given" if basis == "FX-adjusted" else "") + f"): '{s}'")
    if kind == "rev_growth":
        g["fy"] = per
    else:
        g["fy"], g["quarter"] = int(per[3:]), per
    guides.append(g)
# the Investor Update of 2020-03-17: a first-quarter revenue growth range (FX-adjusted) is the next-quarter BASE input until the Q1
# 2020 print; 'not able to forecast its future financial results beyond the first quarter' withdraws the FY2020 outlook (the
# withdrawal voids the year's EPS and revenue guides); the quarter's adjusted EPS range excluding reserve builds is a quarter's (no field)
pc = path_of(COVID, "EX-99.1__")
c_rev = quote(pc, "American Express now expects its first-quarter revenue growth to be in the range of 2 to 4 percent on an FX-adjusted "
                  "basis,1 and adjusted earnings per share to be in the range of $1.90 to $2.10, excluding reserve builds in the quarter.2")
c_wd = quote(pc, "Given the ongoing uncertainty surrounding the duration, magnitude and geographic reach of COVID-19, American Express is "
                 "not able to forecast its future financial results beyond the first quarter at this time.")
cpub = SRC[SC]["published"]
guides.append(dict(published=cpub, source=SC, kind="withdrawn", fy=2020,
                   note=f"FY2020 outlook withdrawn: '{c_wd}' (the Q4 2019 release's EPS and revenue ranges for 2020 no longer stand)"))
guides.append(dict(published=cpub, source=SC, kind="q_rev_growth", fy=2020, quarter="Q1 2020", rev_lo=2, rev_hi=4,
                   basis="FX-adjusted",
                   note=f"the quarter in progress: revenue growth 2-4% (FX-adjusted, as stated, no currency effect given): '{c_rev}' (the quarter's adjusted EPS range excluding reserve "
                        "builds is a quarter's, no field)"))
# FY2021: no guide in numbers in any filing (the Q4 2020 release's 'transition year' is words; the 2021 releases give none)

# ── dividends: each from the 8-K that states it as declared; the capital-plan 8-Ks are intentions ──────────────────────────────
DQ = {2018: ("The dividend was raised to $0.39 per common share, from $0.35, payable on November 9, 2018 to shareholders of record on "
             "October 5, 2018.", 0.39),
      2019: ("The dividend was raised to $0.43 per common share, from $0.39, payable on November 8, 2019 to shareholders of record on "
             "October 4, 2019.", 0.43)}
CCAR_Q = {2018: quote(path_of(CCAR18, "8-K__"), "did not object to the Company's plan to return capital to shareholders through "
                                                "increasing the Company's quarterly dividend to $0.39 per share beginning with the "
                                                "third quarter 2018 dividend declaration")}
dividends = []
for y, (s, qv) in DQ.items():
    s = quote(path_of(DIV[y], "EX-99.1__"), s)
    tail = (f"; the capital plan 8-K of {FILINGS[CCAR18][0]} is an intention" if y == 2018 else "")
    dividends.append(dict(published=SRC[SD[y]]["published"], quarterly=qv, source=SD[y],
                          note=f"${qv:.2f} a quarter: '{s}' (8-K of {FILINGS[DIV[y]][0]}, the first filing that states it as declared"
                               f"{tail})"))
# 2020-2021: the rate stays $0.43 (the capital plan 8-K of 2020-06-30 states an intention to maintain it), asserted only
quote(path_of(CCAR20, "EX-99.1__"), "For the third quarter of 2020, the company intends to maintain its current quarterly dividend of 43 "
                                    "cents per common share, subject to approval by the company’s Board of Directors.")
# the 8-Ks that change no figure the models read, asserted only: the revenue recognition trend of 2018-03-09 (preliminary, furnished,
# quarterly; the first annual figures on the new basis are the Q4 2018 release's 2017 and the FY2018 10-K's 2016-2017), the segment
# transfer pricing of 2020-03-20, and the Tax Act estimate of 2018-01-03
p606 = path_of(ASC606, "8-K__")
quote(p606, "We elected to adopt the standard using the full retrospective method, which we believe is most useful to our investors.")
quote(p606, "The adoption of the new standard did not have a material impact on retained earnings on January 1, 2016, net income in any "
            "period, or the Company’s consolidated balance sheets or statements of cash flows.")
quote(p606, "Certain preliminary financial and other information reflecting these changes is attached to this report as Exhibit 99.1")
quote(path_of(TP20, "8-K__"), "These changes have no impact on our Consolidated Results of Operations.")

f["sources"].update(SRC)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][3:])))
f["history_vintages"] += vintages
f["prints"] += prints
f["guides"] += guides
f["dividends"] += dividends
f["_doc"] = old["_doc"].replace("Decisions: retro/README.md, 'AXP', 'AXP 2010-2013' and 'AXP 2014-2017' (the 2010-2013 facts from "
                                "gen_axp_1013.py, the 2014-2017 facts from gen_axp_1417.py).",
                                "Decisions: retro/README.md, 'AXP', 'AXP 2010-2013', 'AXP 2014-2017' and 'AXP 2018-2021' (the 2010-2013 "
                                "facts from gen_axp_1013.py, the 2014-2017 facts from gen_axp_1417.py, the 2018-2021 facts from "
                                "gen_axp_1821.py).")
assert f["_doc"] != old["_doc"]
# every 2008-2017 fact is unchanged
for k in old:
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif k == "sources":
        assert all(f[k][x] == old[k][x] for x in old[k])
    elif k != "_doc":
        assert f[k] == old[k], k

dst = A.out or os.path.join(REPO, "retro", "facts", "AXP.json")
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(A.checklist or os.path.join(SP, "checklist_axp_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(dst, len(prints), "prints,", len(vintages), "vintages,", len(guides), "guides;", sum(len(v) for v in CHECK.values()), "checklist strings")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["billed_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized", ""), p.get("fy_actual", {}).get("restates", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["prev_fy_op_margin"], v["tax_rate"])
for g in guides:
    print(g["published"], g["fy"], g["kind"], g.get("eps_lo"), g.get("eps_hi"), g.get("rev_lo"), g.get("rev_hi"), g.get("quarter", ""))
for d in dividends:
    print(d["published"], d["quarterly"])
