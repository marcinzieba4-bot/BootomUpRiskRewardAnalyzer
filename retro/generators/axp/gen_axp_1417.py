#!/usr/bin/env python3
"""Extend retro/facts/AXP.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_axp.py: each raw figure is read from its own labelled row (the row is kept in the fact and written
to the verbatim checklist), every rate, margin and gap is computed, and every quoted sentence is asserted present in its own filing
word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep <dir> in the session scratchpad):

    python3 retro/tools/edgar.py index 4962 <dir>
    python3 retro/tools/edgar.py fetch 4962 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/axp/gen_axp_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/AXP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_axp_1417.json

--facts-in is the 2008-2013 sheet gen_axp_1013.py writes (default: retro/facts/AXP.json, which must then hold 2008-2013 only).
What the batch reads and decides is in retro/README.md, "AXP 2014-2017".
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
START, CUT = "2014-01-01", "2017-12-31"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AXP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AXP.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path_of(acc, prefix):
    """A document of the filing: a plain-text exhibit is read as filed (its .rows.txt joins whole pages), an HTML one by its rows."""
    hits = sorted(p for sub in ("tenk", "tenq", "eightk") for p in glob.glob(os.path.join(SP, sub, acc, prefix + "*")))
    txt = [p for p in hits if p.endswith(".txt") and not p.endswith(".rows.txt")]
    rows = [p for p in hits if p.endswith(".rows.txt")]
    want = txt or rows
    assert len(want) == 1, (acc, prefix, hits)
    return want[0]


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8" if path.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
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


def tonum(t):
    t = t.strip().rstrip("*").replace("$", "").replace(",", "").strip()
    if t in ("—", "-", "–", "--", "", "-%", "—%"):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    v = float(t.strip("()%"))
    return -v if neg else v


def numbers(rest):
    toks = [t for t in rest.replace("$", " ").replace("|", " ").split()
            if re.fullmatch(r"\(?[\d,]*\.?\d+\)?\*?%?|--|—|-|–|#|#%|-%|—%|N/A", t)]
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
K = {2013: "0001193125-14-066777", 2014: "0001193125-15-059931", 2015: "0001193125-16-469798", 2016: "0001193125-17-047588"}
REL = {"Q4 2013": "0000004962-14-000007", "Q1 2014": "0000004962-14-000031", "Q2 2014": "0000004962-14-000059",
       "Q3 2014": "0001193125-14-372680", "Q4 2014": "0000004962-15-000005", "Q1 2015": "0000004962-15-000034",
       "Q2 2015": "0000004962-15-000066", "Q3 2015": "0000004962-15-000094", "Q4 2015": "0000004962-16-000116",
       "Q1 2016": "0000004962-16-000143", "Q2 2016": "0000004962-16-000176", "Q3 2016": "0000004962-16-000200",
       "Q4 2016": "0000004962-17-000005", "Q1 2017": "0000004962-17-000034", "Q2 2017": "0000004962-17-000063",
       "Q3 2017": "0000004962-17-000100"}
DIV = {2014: "0000004962-14-000041", 2015: "0000004962-15-000048", 2016: "0000004962-16-000195", 2017: "0000004962-17-000090"}
CCAR = {2014: "0000004962-14-000027", 2015: "0000004962-15-000017", 2016: "0000004962-16-000168", 2017: "0000004962-17-000057"}
COSTCO15, COSTCO16, COSTCO16C = "0000004962-15-000007", "0000004962-16-000126", "0000004962-16-000163"
for a in list(K.values()) + list(REL.values()) + list(DIV.values()) + list(CCAR.values()) + [COSTCO15, COSTCO16, COSTCO16C]:
    assert START <= FILINGS[a][1][:10] <= CUT, a


def tenk_doc(fy):
    """The annual report: exhibit 13 to the FY2014 10-K, the 10-K itself from FY2015 (the financial statements moved into it)."""
    hits = sorted(glob.glob(os.path.join(SP, "tenk", K[fy], "EX-13__*.rows.txt")))
    return hits[0] if hits else path_of(K[fy], "10-K__")


EX13 = {y: tenk_doc(y) for y in K}
TENK = {y: path_of(a, "10-K__") for y, a in K.items()}

ORDER = [("Q4 2013", 46), (2013, 47), ("Q1 2014", 48), ("div2014", 49), ("Q2 2014", 50), ("Q3 2014", 51), ("Q4 2014", 52),
         (2014, 53), ("Q1 2015", 54), ("div2015", 55), ("Q2 2015", 56), ("Q3 2015", 57), ("Q4 2015", 58), (2015, 59),
         ("Q1 2016", 60), ("Q2 2016", 61), ("div2016", 62), ("Q3 2016", 63), ("Q4 2016", 64), (2016, 65), ("Q1 2017", 66),
         ("Q2 2017", 67), ("div2017", 68), ("Q3 2017", 69)]
S, RS, SD = {}, {}, {}
DIV_SUPPORT = {2014: "$0.23 to $0.26", 2015: "$0.26 to $0.29", 2016: "$0.29 to $0.32", 2017: "$0.32 to $0.35"}
for k, i in ORDER:
    if isinstance(k, int):
        where = "with the annual report, exhibit 13" if k <= 2014 else "the financial statements in the 10-K itself"
        S[k] = source(i, K[k], f"American Express Company FY{k} 10-K ({where})", FILINGS[K[k]][4],
                      f"the FY{k} history vintage ({k - 4}-{k} from the five-year summary), the statement of income {k - 2}-{k}, card "
                      f"billed business {k - 2}-{k}, Item 1 and Item 1A")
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
                       f"{k} statement of income (five quarters), card billed business, diluted EPS and shares"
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
PRE_LAB = ["Pretax income from continuing operations", "Pretax income"]
EPS_LAB = ["Net income attributable to common shareholders"]
EXP_LAB = ["Total expenses", "Total"]
SH_LAB = ["Average common shares outstanding (millions)", "Average common shares outstanding"]
QCOL = re.compile(r"Q[1-4]'\d\d|(?:Mar|Jun|Sep|Dec)[a-z]* \d{1,2},")


def statement(q):
    """The release's five-quarter statement of income: (document, merged lines, heading index, two-statement layout?). To Q2 2014
    exhibit 99.2 holds a two-column statement and then the five-quarter one (the 2010-2013 layout); from Q3 2014 one five-quarter
    statement, in exhibit 99.1 (Q3 2014 to Q1 2016) or 99.2 (from Q2 2016)."""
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
                found.append((d, M, h, len(heads) == 2))
    assert len(found) == 1, (q, [x[0] for x in found])
    return found[0]


def release(q):
    p99, M, s, two = statement(q)
    i_rev, row_rev, rev = first(M, REV_LAB, s, path=p99)
    i_prov0 = [i for i in range(s, len(M)) if M[i].startswith("Provisions for losses")][0]
    _, row_prov, prov = first(M, ["Total provisions for losses", "Total"], i_prov0, path=p99)
    i_exp0 = [i for i in range(i_prov0, len(M)) if M[i] == "Expenses"][0]
    _, row_exp, exp = first(M, EXP_LAB, i_exp0, path=p99)
    _, row_pre, pre = first(M, PRE_LAB, s, path=p99)
    _, row_tax, tax = first(M, ["Income tax provision"], s, path=p99)
    i_dil = [i for i in range(s, len(M)) if M[i].upper() == "DILUTED"][0]
    _, row_eps, eps = first(M, EPS_LAB, i_dil, path=p99)
    _, row_sh, sh = first(M, SH_LAB, i_dil, path=p99)
    ib = [i for i in range(s, len(M)) if M[i].startswith("Card billed business")][0]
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
    if two:     # the year-ago quarter in the first statement must be the five-quarter statement's
        heads = [i for i, x in enumerate(M) if x.lower() == "consolidated statements of income"]
        _, _, rev_a = first(M, REV_LAB, heads[0], n=3)
        assert (rev_a[0], rev_a[1]) == (rev[0], rev[4]), (q, "the two statements differ")
    if q.startswith("Q4"):
        if two:      # the 2010-2013 layout: the first statement's columns are Q4, Q4 a year ago, %, the year, the year before, %
            M0 = M[:s]
            g = lambda labs, after: first(M0, labs, after, n=6, path=p99)
            _, ry, revy = g(REV_LAB, 0)
            i_p = [i for i in range(len(M0)) if M0[i].startswith("Provisions for losses")][0]
            _, py, provy = g(["Total provisions for losses", "Total"], i_p)
            i_e = [i for i in range(i_p, len(M0)) if M0[i] == "Expenses"][0]
            _, ey, expy = g(EXP_LAB, i_e)
            _, pry, prey = g(PRE_LAB, 0)
            _, txy, taxy = g(["Income tax provision"], 0)
            i_d = [i for i in range(len(M0)) if M0[i].upper() == "DILUTED"][0]
            _, epy, epsy = g(EPS_LAB, i_d)
            _, shy, shy_v = g(SH_LAB, i_d)
            ib0 = [i for i in range(len(M0)) if M0[i].startswith("Card billed business")][0]
            bby = numbers([M0[i] for i in range(ib0, ib0 + 8) if M0[i].startswith("Total ")][0][5:])
            yr = lambda v: (v[3], v[4])
            out["year"] = dict(fy=int(q[3:]), rev=yr(revy), exp=yr(expy), prov=yr(provy), pre=yr(prey), tax=yr(taxy), eps=yr(epsy),
                               shares=yr(shy_v), billed=(bby[3], bby[4]), rows=[ry, ey, py, pry, txy, epy, shy])
        else:        # one statement: five quarters, %, the year, the year before, %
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


# ── EPS excluding one-offs, where a Q4 release prints the year's (the ACN rule, as FY2012 in the 2010-2013 batch) ─────────────
ADJ = {}
ADJ[2013] = dict(eps=4.91, gaap=4.88, src="Q4 2013", rows=[q_in("Q4 2013", "Adjusted Net income attributable to common shareholders (A) | 1.25 | 4.91")],
                 why=q_in("Q4 2013", "Adjusted net income and adjusted net income attributable to common shareholders, which are non-GAAP "
                                     "measures, represent net income excluding the impact of the merchant litigation settlement recognized "
                                     "in Q4’13."),
                 what="the merchant litigation settlement")
ADJ[2015] = dict(eps=5.38, gaap=5.05, src="Q4 2015", rows=[q_in("Q4 2015", "Adjusted Diluted EPS Excluding Enterprise Growth Charge | 1.23 | 1.39 | 5.38 | 5.56")],
                 why=q_in("Q4 2015", "Diluted earnings per share was $5.05, or $5.38 on an adjusted basis excluding the EG charge, compared "
                                     "to $5.56 a year ago."),
                 why2=q_in("Q4 2015", "exclude a $335MM after-tax charge ($419MM pretax) in Enterprise Growth, which was driven primarily "
                                      "by the impairment of goodwill and technology assets in addition to restructuring costs."),
                 what="the Enterprise Growth charge (goodwill and technology asset impairments and restructuring)")
ADJ[2016] = dict(eps=5.93, gaap=5.65, src="Q4 2016", rows=[q_in("Q4 2016", "Adjusted EPS - normalized for restructuring charges | 0.91 | 5.93")],
                 why=q_in("Q4 2016", "Diluted earnings per share was $5.65, compared to $5.05 a year ago. Excluding restructuring charges "
                                     "related to cost reduction efforts, adjusted diluted earnings per share was $5.93."),
                 what="the restructuring charges of the cost reduction program")
ADJ_NOTE = {y: (f"FY{y % 100:02d} ${a['eps']:.2f}, diluted EPS excluding {a['what']} (the {a['src']} release's figure; GAAP "
                f"${a['gaap']:.2f}; the ACN rule)") for y, a in ADJ.items()}
OLD_ADJ = {2012: 4.40}           # FY2012 at the Q4 2012 release's figure (the 2010-2013 batch), GAAP $3.89

# the year's one-offs as each Q4 release lists them, asserted (no year meets the AAPL FY2002 test or its mirror; text only)
q_in("Q2 2014", "Net income from the quarter included a gain of $626 million ($409 million after-tax) from the closing of the previously "
                "announced joint venture transaction for the company’s business travel operations.")
q_in("Q4 2014", "The revenue increase primarily reflected the previously reported gain of $719 million ($453 million after-tax) on the sale "
                "of the company’s investment in Concur Technologies.")
q_in("Q4 2014", "Companywide initiatives to improve operating efficiencies, which entailed a restructuring charge of $313 million ($206 "
                "million after-tax);")
COSTCO_GAIN = q_in("Q2 2016", "Net income from the quarter included a gain of $1.1 billion ($677 million after-tax) from the previously "
                              "announced sale of the company’s Costco U.S. cobrand card portfolio and a $232 million ($151 million "
                              "after-tax) restructuring charge related to the company’s efforts to reduce its cost base.")

NOTES = {
    "Q4 2013": (f"the quarter carries the merchant litigation settlement; the release prints the year's EPS without it ($4.91; GAAP "
                f"$4.88), used as FY2013's EPS (the ACN rule): '{ADJ[2013]['rows'][0]}' '{ADJ[2013]['why']}'"),
    "Q2 2014": ("the business travel joint venture gain is reported as an expense reduction and the quarter carries a restructuring "
                "charge, GAAP as published (no figure for the year excludes them): '" +
                q_in("Q2 2014", "Operating expenses2 were lower due to a gain on the business travel joint venture transaction (which was "
                                "reported as an expense reduction)") + "'"),
    "Q3 2014": ("the business travel operations are deconsolidated from 2014-06-30 (the joint venture), so travel commissions and fees "
                "fall against the year-ago quarter, as published"),
    "Q4 2014": ("the quarter's revenues carry the Concur gain and its expenses the restructuring charge and the Delta renewal costs, GAAP "
                "as published (no figure for the year excludes them; FY2014 GAAP)"),
    "Q1 2015": ("certain payments to co-brand partners move from marketing and promotion to a reduction of discount revenue, prior "
                "periods conformed (the year-ago quarter as this release prints it): '" +
                q_in("Q1 2015", "In Q1’15, the Company changed the classification related to certain payments to co-brand partners reducing "
                                "both marketing and promotion and discount revenue.") + "'"),
    "Q4 2015": ("the Costco and JetBlue co-brand loans are held for sale from December 2015, so their credit costs leave the provisions "
                "for other expenses (a seam as published); the quarter carries the Enterprise Growth charge, and the release prints the "
                f"year's EPS without it ($5.38; GAAP $5.05), used as FY2015's EPS (the ACN rule): '" +
                q_in("Q4 2015", "The decrease primarily reflected the impact of the reclassification of certain co-brand loan portfolios to "
                                "\"held for sale,\" as credit costs associated with those portfolios are now reported in other operating "
                                "expenses beginning in December 2015.") + f"' '{ADJ[2015]['why']}'"),
    "Q2 2016": ("the gain on the Costco portfolio sale is reported as an expense reduction, GAAP as published (FY2016's figure excluding "
                f"only the restructuring charges keeps it): '{COSTCO_GAIN}'"),
    "Q4 2016": (f"the release prints the year's EPS excluding the restructuring charges ($5.93; GAAP $5.65), used as FY2016's EPS (the "
                f"ACN rule): '{ADJ[2016]['rows'][0]}' '{ADJ[2016]['why']}'"),
}
OUTLOOK_WORDS = {
    "Q1 2015": q_in("Q1 2015", "As previously reported, we expect full year 2015 earnings will be flat to modestly down year-over-year"),
}
NEXT_PRINT = {q: (lambda n, y: f"Q{n} {y} print (the quarter ends in {['March', 'June', 'September', 'December'][n - 1]})")(
    int(q[1]) % 4 + 1, int(q[3:]) + (1 if q[1] == "4" else 0)) for q in REL}

prints = []
for q in REL:
    r = R[q]
    raw = r["raw"]
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = published(REL[q])
    assert "after the close" in filed, (q, filed)
    pm, pm0 = raw["pretax_m"] / raw["revenue_m"] * 100, raw["pretax_prior_m"] / raw["revenue_prior_m"] * 100
    cc, cc0 = raw["provision_m"] / raw["revenue_m"] * 100, raw["provision_prior_m"] / raw["revenue_prior_m"] * 100
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=RS[q], release=dt.date.fromisoformat(pub).strftime("%b %d").replace(" 0", " "),
             release_time=f"8-K {filed}; the release came after the close", period_end=f"{fy}-{[3, 6, 9, 12][qn - 1]:02d}-"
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
    p["billed_note"] = (f"card billed business ${raw['billed_b']:.1f}B vs ${raw['billed_prior_b']:.1f}B; provisions for losses "
                        f"${raw['provision_m']:,.0f}M vs ${raw['provision_prior_m']:,.0f}M ({p['credit_cost']:.2f}% of revenues)")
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
        if fy in ADJ:
            assert y["eps"][0] == ADJ[fy]["gaap"], (q, y["eps"])
            eps_n, why = ADJ[fy]["eps"], ADJ_NOTE[fy].split(", ", 1)[1]
        prior_eps = y["eps"][1]
        prior_adj = {**OLD_ADJ, **ADJ}.get(fy - 1)
        if prior_adj is not None:      # the year it republishes keeps the company's figure excluding one-offs (GAAP as first printed)
            g0 = prior_adj if isinstance(prior_adj, float) else prior_adj["eps"]
            gaap0 = 3.89 if fy - 1 == 2012 else ADJ[fy - 1]["gaap"]
            assert prior_eps == gaap0, (q, prior_eps)
            prior_eps = g0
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


# ── history vintages: the FY2013-FY2016 10-Ks' five-year summaries; earlier years from the FY2012 vintage ─────────────────────
def five_year(fy):
    p = EX13[fy]
    L = lines(p)
    h = [i for i, x in enumerate(L) if x.endswith("SELECTED FINANCIAL DATA")][-1]
    hdr = [x for x in L[h:h + 6] if len(re.findall(r"\b(?:19|20)\d\d\b", x)) == 5][0]
    yrs = [int(t) for t in re.findall(r"\b(?:19|20)\d\d\b", hdr)]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs)
    i_rev = [i for i in range(h, h + 40) if L[i].startswith("Total revenues net of interest expense")][0]
    i_c = [i for i in range(h, min(h + 60, len(L))) if L[i] in ("Income from continuing operations:",
                                                                  "Net income attributable to common shareholders:(d)")][0]
    i_cd = [i for i in range(i_c, i_c + 4) if L[i].startswith("Diluted |")][0]
    i_s = [i for i in range(h, min(h + 80, len(L))) if L[i] in ("Average common shares outstanding for earnings per share:",
                                                                  "Average common shares outstanding (millions):")][0]
    i_sd = [i for i in range(i_s, i_s + 4) if L[i].startswith("Diluted |")][0]
    rows = [L[i_rev], L[i_cd], L[i_sd]]
    for x in rows:
        CHECK.setdefault(p, []).append(x)
    rv, ev, sv = (numbers(x.split("|", 1)[1]) for x in rows)
    assert len(rv) == len(ev) == len(sv) == 5, (fy, rows)
    return {fy - i: dict(eps=ev[i], rev=rv[i], shares=sv[i], src=S[fy]) for i in range(5)}, rows


FV = {fy: five_year(fy) for fy in K}
V12 = old["history_vintages"][-1]
assert V12["fy_label"] == "FY12"


def history(vfy):
    """The ten fiscal years to vfy, each from the latest 10-K (by vfy) that reports it; years before the new five-year summaries
    from the FY2012 vintage, as the 2008-2013 sheet holds them."""
    out = {}
    for y in range(vfy - 9, vfy + 1):
        ks = [k for k in FV if k <= vfy and y in FV[k][0]]
        if ks:
            out[y] = FV[max(ks)][0][y]
        else:
            v = V12
            out[y] = dict(eps=v["eps_normalized"][str(y)], rev=v["revenue_usd_b"][str(y)] * 1000, shares=v["diluted_shares_m"][str(y)],
                          src=v["eps_sources"][str(y)], rsrc=v["revenue_sources"][str(y)], ssrc=v["shares_sources"][str(y)])
    return out


def vstmt(fy):
    """The 10-K's consolidated statement of income: revenues, discount revenue, net card fees, pretax income and tax (3 years);
    the card billed business table."""
    p = EX13[fy]
    L = lines(p)
    i0 = [i for i, x in enumerate(L) if x == "CONSOLIDATED STATEMENTS OF INCOME"][-1]
    got = {}
    for k, labs in (("disc", ["Discount revenue |"]), ("fees", ["Net card fees |"]),
                    ("total", ["Total revenues net of interest expense |"]),
                    ("pre", ["Pretax income from continuing operations |", "Pretax income |"]), ("tax", ["Income tax provision |"])):
        row = [L[i] for i in range(i0, i0 + 60) if any(L[i].startswith(lab) for lab in labs)][0]
        CHECK.setdefault(p, []).append(row)
        got[k] = (numbers(row.split("|", 1)[1])[:3], row)
    assert got["total"][0][0] == FV[fy][0][fy]["rev"], (fy, "the statement and the five-year summary differ")
    ib = [i for i, x in enumerate(L) if x.startswith("Card billed business: (billions)")][0]
    tb = [L[i] for i in range(ib, ib + 5) if L[i].startswith("Total |") or L[i].startswith("Worldwide |")][0]
    CHECK.setdefault(p, []).append(tb)
    return got, numbers(tb.split("|", 1)[1])[:3], tb


TENK_Q, THEME_WORDS = {}, {}
for fy in K:
    t, x = TENK[fy], EX13[fy]
    for d in {t, x}:
        absent_word(d, "cyclical")
        for w in ("streaming", "greenhouse", "climate change", "offshore", "offshoring"):
            absent_word(d, w)
    opening = ("American Express Company, together with its consolidated subsidiaries" + (
        " (“American Express,” the “Company,” “we,” “us” or “our”)" if fy <= 2015 else "") + ", is a global services company that "
        "provides customers with access to products, insights and experiences that enrich lives and build business success.")
    econ = ("Difficult economic conditions may materially adversely affect our business and results of operations." if fy == 2015 else
            "Difficult conditions in the business and economic environment, as well as political conditions in the United States and "
            "elsewhere, may materially adversely affect our business and results of operations.")
    comp = ("We face " + ("increasingly" if fy == 2013 else "continued") + " intense competitive pressure that may impact the prices we "
            "charge merchants that accept our " + ("Cards" if fy <= 2014 else "cards") + " for payment for goods and services.")
    partner = ["We face substantial and increasingly intense competition for partner relationships, which could result in a loss or "
               "renegotiation of these arrangements that could have a material adverse impact on our business and results of "
               "operations."] if fy >= 2015 else []
    TENK_Q[fy] = [quote(t, x0) for x0 in [opening, econ, comp] + partner]
    tw = {"OFFSHORE": f"the FY{fy} 10-K names no offshore delivery",
          "STREAMING": f"the FY{fy} 10-K names no streaming",
          "ENERGY_TRANSITION": f"the FY{fy} 10-K names no greenhouse gas or climate change (its one 'climate' is the business climate of "
                               "the goodwill test)"}
    if fy <= 2014:
        cl = quote(t, "remote payment technologies (such as cloud" + (" based" if fy == 2013 else "-based") + " accounts)")
        ec = quote(t, "a variety of different competitors that offer or are developing payment systems in e-commerce and across mobile "
                      "devices")
        tw["CLOUD"] = f"the FY{fy} 10-K's one cloud is a payment technology ('{cl}')"
        tw["ECOMMERCE"] = f"the FY{fy} 10-K's one e-commerce is a payments competitors' field ('{ec}'), not a retailer's"
    else:
        absent_word(t, "cloud")
        absent_word(t, "e-commerce")
        tw["CLOUD"] = f"the FY{fy} 10-K names no cloud"
        tw["ECOMMERCE"] = f"the FY{fy} 10-K names no e-commerce"
    THEME_WORDS[fy] = tw
    # 'climate' appears once, as the goodwill test's business climate
    assert len(re.findall(r"(?<![a-z])climate(?![a-z])", full(t) + " " + (full(x) if x != t else ""), re.I)) == 1, fy
    quote(x, "adverse changes in the business climate")

BUSINESS = {2013: ("charge and credit cards, a card network, merchant services and travel services; a bank holding company (U.S. Card "
                   "Services, International Card Services, Global Commercial Services, Global Network & Merchant Services)"),
            2014: ("charge and credit cards, a card network and merchant services (business travel in a joint venture from 2014); a bank "
                   "holding company (U.S. Card Services, International Card Services, Global Commercial Services, Global Network & "
                   "Merchant Services)"),
            2015: ("charge and credit cards, a card network and merchant services; a bank holding company (U.S. Card Services, "
                   "International Card Services, Global Commercial Services, Global Network & Merchant Services)"),
            2016: ("charge and credit cards, a card network and merchant services; a bank holding company (U.S. Consumer Services, "
                   "International Consumer and Network Services, Global Commercial Services, Global Merchant Services)")}
vintages = []
ADJ_ALL = {2012: (4.40, "AXP40"), **{y: (a["eps"], RS[a["src"]]) for y, a in ADJ.items()}}
for vfy in K:
    qs = TENK_Q[vfy]
    st, bb, tb = vstmt(vfy)
    tot, disc, fees, pre, tax = (st[k][0] for k in ("total", "disc", "fees", "pre", "tax"))
    h = history(vfy)
    eps_src = {y: h[y]["src"] for y in h}
    eps = {y: h[y]["eps"] for y in h}
    for y, (e, s) in ADJ_ALL.items():     # the Q4 releases' figures excluding one-offs, in every vintage that holds the year
        if y in eps:
            gaap = 3.89 if y == 2012 else ADJ[y]["gaap"]
            assert eps[y] in (gaap, e), (vfy, y, eps[y])
            eps[y], eps_src[y] = e, s
    groups = [["Discount revenue", round(disc[0] / 1000, 3), r1(pct(disc[1], disc[0]))],
              ["Net card fees", round(fees[0] / 1000, 3), r1(pct(fees[1], fees[0]))],
              ["Other revenues net of interest expense", round((tot[0] - disc[0] - fees[0]) / 1000, 3),
               r1(pct(tot[1] - disc[1] - fees[1], tot[0] - disc[0] - fees[0]))]]
    srcs = sorted({eps_src[y] for y in h} | {h[y].get("rsrc", h[y]["src"]) for y in h} | {S[vfy]}, key=lambda x: int(x[3:]))
    why = (" ".join(f"'{s}'" for s in qs) + f" (FY{vfy} 10-K); DURABLE, risk 2: the 10-K ties results to the economy and names "
           "competition on merchant pricing, a cycle and a competitive field, but no 10-K of FY2006-FY" + str(vfy) + " calls its own "
           "business cyclical; no theme in taxonomy_eras.json is live for a card issuer and network on these dates (OFFSHORE is "
           "scoped to IT services), so the watch list is empty and these words stay here (the PEP obesity rule)")
    lo = vfy - 9
    adj_txt = "; ".join(ADJ_NOTE[y] for y in sorted(ADJ) if y in h)
    norm_txt = ("diluted EPS from continuing operations before accounting changes, each year from the latest filing that reports it, "
                "GAAP where no filing publishes a figure excluding only one-offs on that basis; no year meets the AAPL FY2002 test or "
                f"its mirror; {lo}-2008 as the FY2012 vintage holds them (from the FY2008 to FY2012 10-Ks), 2009 on from the "
                f"five-year summaries of the FY2013 to FY{vfy} 10-Ks, each year from the latest that reports it"
                + (" (the FY2015 10-K revises revenues from 2011 for the co-brand partner payments, as published)" if vfy >= 2015 else "")
                + "; FY2012 at the Q4 2012 release's $4.40 excluding the restructuring charges, the Membership Rewards estimation "
                "expense and the cardmember reimbursements (GAAP $3.89; the ACN rule), in every vintage that holds the year"
                + (f"; {adj_txt}, in every vintage that holds the year" if adj_txt else ""))
    pre_m = pre[0] / tot[0] * 100
    v = dict(
        published=SRC[S[vfy]]["published"], sources=srcs, fy_label=f"FY{vfy % 100:02d}", kind="DURABLE", why=why,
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
        normalization=norm_txt, theme_words=THEME_WORDS[vfy])
    vintages.append(v)

# ── guides: the EPS ranges as published; where a release gives a GAAP range and one excluding the restructuring charges, the latter
#    (the basis of the history's FY2016, the ACN rule); bounds ('at least') and words give no field ──────────────────────────────
GUIDES = [
    ("Q3 2015", 2015, 5.20, 5.35, "Barring any contingencies, we now expect our full year 2015 EPS to be between $5.20 and $5.35.", None),
    ("Q4 2015", 2016, 5.40, 5.70, "We now expect 2016 EPS between $5.40 and $5.70.",
     "the outlook excludes restructuring charges and other contingencies; the release's 'at least $5.60 for 2017' is a bound (no field)"),
    ("Q1 2016", 2016, 5.40, 5.70, "I believe our outlook for 2016 of EPS between $5.40 to $5.70 and EPS of at least $5.60 in 2017 remains "
                                  "appropriate.", "the range restated"),
    ("Q2 2016", 2016, 5.40, 5.70, "The adjusted EPS outlook, a non-GAAP measure, is between $5.40-$5.70 for 2016 (which excludes the "
                                  "restructuring charges recognized in the first half of 2016) and at least $5.60 for 2017.",
     "excluding the restructuring charges; the GAAP range is shown, not used: 'On a GAAP basis, which includes the restructuring charges "
     "recognized in the first half of 2016, the EPS outlook for 2016 is between $5.19 and $5.49.'"),
    ("Q3 2016", 2016, 5.90, 6.00, "The adjusted earnings per share outlook, which excludes restructuring charges, is now $5.90 to $6.00.",
     "excluding the restructuring charges; the GAAP range is shown, not used: 'The company now expects GAAP earnings per share for 2016 "
     "to be between $5.65 and $5.75, which includes the restructuring charges taken in the first three quarters of 2016.'"),
    ("Q4 2016", 2017, 5.60, 5.80, "There is still more work to do, but given our progress to date, we expect EPS for 2017 to be between "
                                  "$5.60 and $5.80.", None),
    ("Q1 2017", 2017, 5.60, 5.80, "our 2017 EPS outlook of $5.60 -$5.80", "the range restated"),
    ("Q2 2017", 2017, 5.60, 5.80, "we are confident that we will deliver earnings per share between $5.60 and $5.80 in 2017.",
     "the range restated"),
    ("Q3 2017", 2017, 5.80, 5.90, "Based on the momentum in the business, we now expect full year 2017 EPS of $5.80 to $5.90.", None),
]
guides = []
for q, gfy, lo, hi, s, extra in GUIDES:
    s = q_in(q, s)
    note = f"FY{gfy} EPS ${lo:.2f}-{hi:.2f}: '{s}'"
    if extra:
        if "'" in extra:
            inner = re.findall(r"'([^']+)'", extra)
            for t in inner:
                q_in(q, t)
        note += f" ({extra})"
    g = dict(published=SRC[RS[q]]["published"], source=RS[q], fy=gfy, kind="eps_range", eps_lo=lo, eps_hi=hi, note=note)
    if q in ("Q2 2016", "Q3 2016"):
        g["basis"] = "excluding the restructuring charges, as the release gives it beside the GAAP range"
    guides.append(g)
# FY2014 has no EPS guide in any filing, and FY2015's 'flat to modestly down' (from the Q1 2015 release) is words: the last full
# year stands (the rollover rule); the multi-year outlook the releases cite was given at unfiled meetings (unused)
q_in("Q3 2015", "deliver on the multi-year financial outlook that we first shared in February of this year")
q_in("Q4 2015", "For 2017, we are now targeting EPS of at least $5.60.")

# ── dividends: each from the 8-K that states it as declared; the capital-plan 8-Ks are intentions ──────────────────────────────
DQ = {2014: ("The dividend was raised to $0.26 per common share, from $0.23, payable on August 8, 2014 to shareholders of record on "
             "July 11, 2014.", 0.26),
      2015: ("The dividend was raised to $0.29 per common share, from $0.26, payable on August 10, 2015 to shareholders of record on "
             "July 2, 2015.", 0.29),
      2016: ("The dividend was raised to $0.32 per common share, from $0.29, payable on November 10, 2016 to shareholders of record on "
             "October 7, 2016.", 0.32),
      2017: ("The dividend was raised to $0.35 per common share, from $0.32, payable on November 10, 2017 to shareholders of record on "
             "October 6, 2017.", 0.35)}
dividends = []
for y, (s, qv) in DQ.items():
    s = quote(path_of(DIV[y], "EX-99.1__"), s)
    ccar = FILINGS[CCAR[y]][0]
    dividends.append(dict(published=SRC[SD[y]]["published"], quarterly=qv, source=SD[y],
                          note=f"${qv:.2f} a quarter: '{s}' (8-K of {FILINGS[DIV[y]][0]}, the first filing that states it as declared; "
                               f"the capital plan 8-K of {ccar} is an intention)"))
# the Costco 8-Ks: no figure the models read (the 2015 end of the agreements, the 2016 sale and its estimated gain), asserted only
quote(path_of(COSTCO15, "EX-99.1__"), "today announced that its U.S. co-brand and merchant acceptance agreements with Costco Wholesale "
                                      "Corporation are set to end on March 31, 2016.")
quote(path_of(COSTCO16C, "8-K__"), "As previously disclosed, the Company expects to recognize a gain of approximately $1 billion in the "
                                   "second quarter of 2016 in connection with the sale.")

f["sources"].update(SRC)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][3:])))
f["history_vintages"] += vintages
f["prints"] += prints
f["guides"] += guides
f["dividends"] += dividends
f["_doc"] = old["_doc"].replace("Decisions: retro/README.md, 'AXP' and 'AXP 2010-2013' (the 2010-2013 facts from gen_axp_1013.py).",
                                "Decisions: retro/README.md, 'AXP', 'AXP 2010-2013' and 'AXP 2014-2017' (the 2010-2013 facts from "
                                "gen_axp_1013.py, the 2014-2017 facts from gen_axp_1417.py).")
assert f["_doc"] != old["_doc"]
# every 2008-2013 fact is unchanged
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
with open(A.checklist or os.path.join(SP, "checklist_axp_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(dst, len(prints), "prints,", len(vintages), "vintages,", len(guides), "guides;", sum(len(v) for v in CHECK.values()), "checklist strings")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["billed_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized", ""), p.get("fy_actual", {}).get("restates", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["prev_fy_op_margin"], v["tax_rate"])
for g in guides:
    print(g["published"], g["fy"], g["eps_lo"], g["eps_hi"])
for d in dividends:
    print(d["published"], d["quarterly"])
