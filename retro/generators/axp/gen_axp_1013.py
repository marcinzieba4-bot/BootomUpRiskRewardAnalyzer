#!/usr/bin/env python3
"""Extend retro/facts/AXP.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_axp.py: each raw figure is read from its own labelled row (the row is kept in the fact and written
to the verbatim checklist), every rate, margin and gap is computed, and every quoted sentence is asserted present in its own filing
word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep <dir> in the session scratchpad):

    python3 retro/tools/edgar.py index 4962 <dir>
    python3 retro/tools/edgar.py fetch 4962 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 -I retro/generators/axp/gen_axp_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/AXP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_axp_1013.json

--facts-in is the 2008-2009 sheet gen_axp.py writes (default: retro/facts/AXP.json, which must then hold 2008-2009 only).
What the batch reads and decides is in retro/README.md, "AXP 2010-2013".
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
START, CUT = "2010-01-01", "2013-12-31"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AXP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AXP.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
K = {2009: "0001193125-10-041232", 2010: "0000950123-11-019072", 2011: "0001193125-12-077400", 2012: "0001193125-13-070554"}
REL = {"Q4 2009": "0000004962-10-000009", "Q1 2010": "0000004962-10-000018", "Q2 2010": "0000004962-10-000047",
       "Q3 2010": "0001140361-10-041858", "Q4 2010": "0000004962-11-000009", "Q1 2011": "0000004962-11-000024",
       "Q2 2011": "0000004962-11-000040", "Q3 2011": "0001140361-11-049859", "Q4 2011": "0001140361-12-003072",
       "Q1 2012": "0000004962-12-000016", "Q2 2012": "0000004962-12-000038", "Q3 2012": "0001140361-12-044011",
       "Q4 2012": "0000004962-13-000007", "Q1 2013": "0000004962-13-000030", "Q2 2013": "0000004962-13-000051",
       "Q3 2013": "0000004962-13-000076"}
DIV12, DIV13 = "0000004962-12-000011", "0000004962-13-000035"
PRE11, PRE13 = "0000004962-11-000006", "0000004962-13-000003"     # the Q4 2010 and Q4 2012 pre-announcements (quarter only)
CCAR13 = "0000004962-13-000022"
KA11 = "0001140361-12-011832"                                    # the FY2011 10-K/A: the cover page's share count only
EX13 = {y: path_of(a, "EX-13__") for y, a in K.items()}
TENK = {y: path_of(a, "10-K__") for y, a in K.items()}
for a in list(K.values()) + list(REL.values()) + [DIV12, DIV13, PRE11, PRE13, CCAR13, KA11]:
    assert START <= FILINGS[a][1][:10] <= CUT, a

ORDER = [("Q4 2009", 24), (2009, 25), ("Q1 2010", 26), ("Q2 2010", 27), ("Q3 2010", 28), ("Q4 2010", 29), (2010, 30),
         ("Q1 2011", 31), ("Q2 2011", 32), ("Q3 2011", 33), ("Q4 2011", 34), (2011, 35), ("div12", 36), ("Q1 2012", 37),
         ("Q2 2012", 38), ("Q3 2012", 39), ("Q4 2012", 40), (2012, 41), ("Q1 2013", 42), ("div13", 43), ("Q2 2013", 44),
         ("Q3 2013", 45)]
S, RS = {}, {}
for k, i in ORDER:
    if isinstance(k, int):
        S[k] = source(i, K[k], f"American Express Company FY{k} 10-K (with the annual report, exhibit 13)", FILINGS[K[k]][4],
                      f"the FY{k} history vintage ({k - 4}-{k} from the five-year summary), the statement of income {k - 2}-{k}, card "
                      f"billed business {k - 2}-{k}, Item 1 and Item 1A")
    elif k == "div12":
        SD12 = source(i, DIV12, "American Express Company 8-K of 2012-03-26 (Item 8.01, press release)",
                      os.path.basename(path_of(DIV12, "EX-99.1__")).split("__", 1)[1].replace(".rows.txt", ".htm"),
                      "the quarterly dividend raised from $0.18 to $0.20 a share")
    elif k == "div13":
        SD13 = source(i, DIV13, "American Express Company 8-K of 2013-04-30 (Item 8.01, press release)",
                      os.path.basename(path_of(DIV13, "EX-99.1__")).split("__", 1)[1].replace(".rows.txt", ".htm"),
                      "the quarterly dividend raised from $0.20 to $0.23 a share")
    else:
        p2 = path_of(REL[k], "EX-99.2__")
        fn = os.path.basename(p2).split("__", 1)[1].replace(".rows.txt", ".htm")
        RS[k] = source(i, REL[k], f"American Express Company {k} earnings release (8-K Items 2.02 and 7.01: exhibits 99.1, 99.2 "
                                  f"and 99.3)", fn, f"{k} statements of income (five quarters), card billed business, diluted EPS "
                                  f"and shares" + ("; the full-year actuals" if k.startswith("Q4") else ""))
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


REV_LAB = ["Total revenues net of interest expense", "Revenues net of interest expense"]
PRE_LAB = ["Pretax income from continuing operations", "Pretax income"]
EPS_LAB = ["Income from continuing operations attributable to common shareholders",
           "Net income attributable to common shareholders"]


def release(q):
    a = REL[q]
    p99 = path_of(a, "EX-99.2__")
    M = merged(p99)
    heads = [i for i, x in enumerate(M) if x.lower() == "consolidated statements of income"]
    s = heads[1]                                           # the five-quarter statement
    i_rev, row_rev, rev = first(M, REV_LAB, s, path=p99)
    i_prov0 = [i for i in range(s, len(M)) if M[i].startswith("Provisions for losses")][0]
    _, row_prov, prov = first(M, ["Total provisions for losses", "Total"], i_prov0, path=p99)
    i_exp0 = [i for i in range(i_prov0, len(M)) if M[i] == "Expenses"][0]
    _, row_exp, exp = first(M, "Total", i_exp0, path=p99)
    _, row_pre, pre = first(M, PRE_LAB, s, path=p99)
    i_dil = [i for i in range(s, len(M)) if M[i] == "DILUTED"][0]
    _, row_eps, eps = first(M, EPS_LAB, i_dil, path=p99)
    _, row_sh, sh = first(M, "Average common shares outstanding (millions)", i_dil, path=p99)
    for v in (rev, exp, prov, pre, eps, sh):
        assert len(v) == 5, (q, v)
    ib = [i for i in range(s, len(M)) if M[i].startswith("Card billed business")][0]
    tb = [M[i] for i in range(ib, ib + 8) if M[i].startswith("Total ")][0]
    CHECK.setdefault(p99, []).append(tb)
    bb = numbers(tb[5:])
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], expense_m=exp[0], expense_prior_m=exp[4],
               provision_m=prov[0], provision_prior_m=prov[4], pretax_m=pre[0], pretax_prior_m=pre[4], billed_b=bb[0],
               billed_prior_b=bb[4])
    rows = dict(rev=row_rev, exp=row_exp, prov=row_prov, pre=row_pre, eps=row_eps, shares=row_sh, billed=tb)
    out = dict(raw=raw, rows=rows, eps_q=eps[0], eps_q_prior=eps[4], diluted_shares_m=sh[0], eps_label=row_eps.split(" |")[0])
    # the year-ago quarter in the first statement must be the five-quarter statement's
    _, _, rev_a = first(M, REV_LAB, heads[0], n=3)
    assert (rev_a[0], rev_a[1]) == (rev[0], rev[4]), (q, "the two statements differ")
    if q.startswith("Q4"):
        M0 = M[:s]
        _, ry, revy = first(M0, REV_LAB, 0, n=6, path=p99)
        i_p = [i for i in range(len(M0)) if M0[i].startswith("Provisions for losses")][0]
        _, py, provy = first(M0, ["Total provisions for losses", "Total"], i_p, n=6, path=p99)
        i_e = [i for i in range(i_p, len(M0)) if M0[i] == "Expenses"][0]
        _, ey, expy = first(M0, "Total", i_e, n=6, path=p99)
        _, pry, prey = first(M0, PRE_LAB, 0, n=6, path=p99)
        _, txy, taxy = first(M0, ["Income tax provision", "Income tax (benefit) provision"], 0, n=6, path=p99)
        i_d = [i for i in range(len(M0)) if M0[i] == "DILUTED"][0]
        _, epy, epsy = first(M0, EPS_LAB, i_d, n=6, path=p99)
        _, shy, shy_v = first(M0, "Average common shares outstanding (millions)", i_d, n=6, path=p99)
        ib0 = [i for i in range(len(M0)) if M0[i].startswith("Card billed business")][0]
        bby = numbers([M0[i] for i in range(ib0, ib0 + 8) if M0[i].startswith("Total ")][0][5:])
        yr = lambda v: (v[3], v[4])
        out["year"] = dict(fy=int(q[3:]), rev=yr(revy), exp=yr(expy), prov=yr(provy), pre=yr(prey), tax=yr(taxy), eps=yr(epsy),
                           shares=yr(shy_v), billed=(bby[3], bby[4]), rows=[ry, ey, py, pry, txy, epy, shy])
    return out


R = {q: release(q) for q in REL}
# the 2010 releases' consolidation of the securitized loans is prospective: the year-ago quarters are as first reported
P99_1 = lambda q: path_of(REL[q], "EX-99.1__")
P99_2 = lambda q: path_of(REL[q], "EX-99.2__")
P99_3 = lambda q: path_of(REL[q], "EX-99.3__")
ADJ12 = "Adjusted Net income attributable to common shareholders (A) | 1.09 | 4.40"
quote(P99_2("Q4 2012"), ADJ12)
ADJ12_WHY = quote(P99_2("Q4 2012"), "Adjusted net income and adjusted net income attributable to common shareholders, which are non-GAAP "
                                     "measures, represent net income excluding the impact of the restructuring charges, membership "
                                     "rewards estimation process enhancement expense and cardmember reimbursements recognized in Q4’12.")
NOTES = {
    "Q4 2009": ("full-year diluted EPS from continuing operations is after the Q2 2009 accelerated preferred dividend accretion, GAAP "
                "as published (no filing prints the year without it): '" +
                quote(P99_2("Q4 2009"), "accelerated preferred dividend accretion of $212 million for the twelve months ended "
                                        "December 31, 2009") + "'"),
    "Q1 2010": ("the securitized cardmember loans are consolidated from 2010-01-01 and the year-ago quarter is not restated, so "
                "revenues, provisions and expenses are against the first-reported Q1 2009 (a seam as published): '" +
                quote(P99_2("Q1 2010"), "The changes described above were made on a prospective basis; results for periods prior to "
                                        "1Q'10 have not been restated.") + "'"),
    "Q4 2010": ("the quarter carries restructuring and other reengineering costs, GAAP (the release's adjusted figure is the quarter's "
                "only): '" + quote(P99_3("Q4 2010"), "Q4’10 income from continuing operations included $113MM ($74MM after-tax) of net "
                                                     "costs related to the Company’s reengineering initiatives") + "'"),
    "Q4 2012": ("the quarter carries the restructuring charge, the Membership Rewards estimation expense and the cardmember "
                "reimbursements; the release's financial summary prints the year's EPS without them ($4.40; GAAP $3.89), used as "
                f"FY2012's EPS (the ACN rule): '{ADJ12}' '{ADJ12_WHY}'"),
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
    basis = "from continuing operations" if r["eps_label"].startswith("Income from continuing") else "(no discontinued operations)"
    p["eps_note"] = f"diluted EPS {basis} ${r['eps_q']:.2f} vs ${r['eps_q_prior']:.2f}, GAAP"
    p["shares_note"] = (f"diluted shares {r['diluted_shares_m']:,.0f}M; expenses ${raw['expense_m']:,.0f}M vs "
                        f"${raw['expense_prior_m']:,.0f}M")
    p["next_print"] = NEXT_PRINT[q]
    if q in NOTES:
        p["note"] = NOTES[q]
    if q.startswith("Q4"):
        y = r["year"]
        pre_m = y["pre"][0] / y["rev"][0] * 100
        eps_n, why = y["eps"][0], f"diluted EPS from continuing operations, GAAP ({q} release)"
        if q == "Q4 2012":
            assert y["eps"][0] == 3.89
            eps_n, why = 4.40, ("diluted EPS excluding the restructuring charges, the Membership Rewards estimation expense and the "
                                "cardmember reimbursements (the release's adjusted figure; GAAP $3.89; the ACN rule)")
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
            restates={str(fy - 1): dict(eps=y["eps"][1], revenue_usd_b=round(y["rev"][1] / 1000, 3), diluted_shares_m=y["shares"][1])},
            rows=y["rows"])
    prints.append(p)

# ── history vintages: the FY2009-FY2012 10-Ks' five-year summaries; earlier years from the latest earlier vintage ──────────────
def five_year(fy):
    p = EX13[fy]
    L = lines(p)
    h = [i for i, x in enumerate(L) if x == "CONSOLIDATED FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA"][-1]
    hdr = [x for x in L[h:h + 6] if x.startswith("(Millions")][0]
    yrs = [int(re.search(r"\d{4}", t).group()) for t in hdr.split("|")[1:] if re.search(r"\d{4}", t)]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs)
    i_rev = [i for i in range(h, h + 40) if L[i].startswith("Total revenues net of interest expense")][0]
    i_c = [i for i in range(h, min(h + 60, len(L))) if L[i] == "Income from continuing operations:"][0]
    i_cd = [i for i in range(i_c, i_c + 4) if L[i].startswith("Diluted |")][0]
    i_s = [i for i in range(h, min(h + 80, len(L))) if L[i] == "Average common shares outstanding for earnings per share:"][0]
    i_sd = [i for i in range(i_s, i_s + 4) if L[i].startswith("Diluted |")][0]
    rows = [L[i_rev], L[i_cd], L[i_sd]]
    for x in rows:
        CHECK.setdefault(p, []).append(x)
    rv, ev, sv = (numbers(x.split("|", 1)[1]) for x in rows)
    return {fy - i: dict(eps=ev[i], rev=rv[i], shares=sv[i], src=S[fy]) for i in range(5)}, rows


FV = {fy: five_year(fy) for fy in K}
OLDV = {int(v["fy_label"][2:]) + 2000: v for v in old["history_vintages"]}
assert set(OLDV) == {2006, 2007, 2008}


def history(vfy):
    """The ten fiscal years to vfy, each from the latest 10-K (by vfy) that reports it; years before the new five-year summaries
    from the FY2008 vintage, as the 2008-2009 sheet holds them."""
    out = {}
    for y in range(vfy - 9, vfy + 1):
        ks = [k for k in FV if k <= vfy and y in FV[k][0]]
        if ks:
            out[y] = FV[max(ks)][0][y]
        else:
            v = OLDV[2008]
            out[y] = dict(eps=v["eps_normalized"][str(y)], rev=v["revenue_usd_b"][str(y)] * 1000, shares=v["diluted_shares_m"][str(y)],
                          src=v["eps_sources"][str(y)], rsrc=v["revenue_sources"][str(y)], ssrc=v["shares_sources"][str(y)])
    return out


def vstmt(fy):
    """The 10-K's consolidated statement of income: revenues, discount revenue, net card fees, pretax income and tax (3 years)."""
    p = EX13[fy]
    L = lines(p)
    i0 = [i for i in range(len(L) - 1) if L[i].startswith("Discount revenue |") and L[i + 1].startswith("Net card fees |")][0]
    got = {}
    for k, lab in (("disc", "Discount revenue |"), ("fees", "Net card fees |"), ("total", "Total revenues net of interest expense |"),
                   ("pre", "Pretax income from continuing operations |"), ("tax", "Income tax provision |")):
        row = [L[i] for i in range(i0, i0 + 45) if L[i].startswith(lab)][0]
        CHECK.setdefault(p, []).append(row)
        got[k] = (numbers(row.split("|", 1)[1])[:3], row)
    assert got["total"][0][0] == FV[fy][0][fy]["rev"], (fy, "the statement and the five-year summary differ")
    ib = [i for i, x in enumerate(L) if x.startswith("Card billed business")][0]
    tb = [L[i] for i in range(ib, ib + 5) if L[i].startswith("Total |")][0]
    CHECK.setdefault(p, []).append(tb)
    return got, numbers(tb.split("|", 1)[1])[:3], tb


TENK_Q = {}
for fy in K:
    t = TENK[fy]
    absent_word(t, "cyclical")
    absent_word(EX13[fy], "cyclical")
    for w in ("cloud",):
        absent_word(t, w)
        absent_word(EX13[fy], w)
    opening = ("American Express Company, together with its consolidated subsidiaries (“American Express,” the “Company,” “we,” “us” or "
               "“our”), is a global " + ("services" if fy == 2012 else "service") + " company that provides customers with access to "
               "products, insights and experiences that enrich lives and build business success.")
    econ = ("Difficult conditions in the " + ("business and economic environment" if fy == 2012 else
                                                "global capital markets and economy generally") +
            ", as well as political conditions in the United States and elsewhere, may materially adversely affect our business and "
            "results of operations.")
    comp = ("We face increasingly intense competitive pressure that may impact the prices we charge merchants " +
            ("who" if fy <= 2010 else "that") + " accept our Cards for payment for goods and services.")
    TENK_Q[fy] = [quote(t, opening), quote(t, econ), quote(t, comp)]

BUSINESS = ("charge and credit cards, a card network, merchant services and travel services; a bank holding company (U.S. Card "
            "Services, International Card Services, Global Commercial Services, Global Network & Merchant Services)")
OLD_NORM = old["history_vintages"][-1]["normalization"]
vintages = []
for vfy in K:
    qs = TENK_Q[vfy]
    st, bb, tb = vstmt(vfy)
    tot, disc, fees, pre, tax = (st[k][0] for k in ("total", "disc", "fees", "pre", "tax"))
    h = history(vfy)
    eps_src = {y: h[y]["src"] for y in h}
    eps = {y: h[y]["eps"] for y in h}
    if 2012 in eps:          # the Q4 2012 release's adjusted FY2012, in every vintage that holds the year (the JPM FY2017 encoding)
        assert eps[2012] == 3.89
        eps[2012], eps_src[2012] = 4.40, RS["Q4 2012"]
    groups = [["Discount revenue", round(disc[0] / 1000, 3), r1(pct(disc[1], disc[0]))],
              ["Net card fees", round(fees[0] / 1000, 3), r1(pct(fees[1], fees[0]))],
              ["Other revenues net of interest expense", round((tot[0] - disc[0] - fees[0]) / 1000, 3),
               r1(pct(tot[1] - disc[1] - fees[1], tot[0] - disc[0] - fees[0]))]]
    srcs = sorted({h[y]["src"] for y in h} | {S[vfy]} | ({RS["Q4 2012"]} if 2012 in h else set()), key=lambda x: int(x[3:]))
    why = (" ".join(f"'{s}'" for s in qs) + f" (FY{vfy} 10-K); DURABLE, risk 2: the 10-K ties results to the economy and names "
           "competition on merchant pricing, a cycle and a competitive field, but no 10-K of FY2006-FY" + str(vfy) + " calls its own "
           "business cyclical (" + ("the FY2009 10-K's" if vfy == 2009 else f"the FY2009-FY{vfy} 10-Ks'") + " 'countercyclical' is a capital buffer; the JPM, SCHW and MMM reading); no theme "
           "in taxonomy_eras.json is live for a card issuer and network on these dates (OFFSHORE is scoped to IT services), so the "
           "watch list is empty and these words stay here (the PEP obesity rule)")
    lo_old = vfy - 9
    norm_txt = ("diluted EPS from continuing operations before accounting changes, each year from the latest filing that reports it, "
                "GAAP where no filing publishes a figure excluding only one-offs on that basis; no year meets the AAPL FY2002 test or "
                f"its mirror; {lo_old}-2004 as the FY2008 vintage holds them (2001 on from continuing operations, Ameriprise spun off "
                f"on 2005-09-30), 2005 on from the five-year summaries of the FY2009 to FY{vfy} annual reports, each year from the latest that reports "
                "it (on the two-class method, restricted stock awards in, from the FY2009 10-K; 2009 after the Q2 2009 accelerated preferred "
                "dividend accretion, as published)")
    if vfy >= 2011:
        norm_txt += f"; the FY{vfy} 10-K restates revenues from 2007 (as published)"
    if 2012 in h:
        norm_txt += ("; FY2012 at the Q4 2012 release's $4.40 excluding the restructuring charges, the Membership Rewards estimation "
                     "expense and the cardmember reimbursements (GAAP $3.89; the ACN rule), in every vintage that holds the year")
    pre_m = pre[0] / tot[0] * 100
    v = dict(
        published=SRC[S[vfy]]["published"], sources=srcs, fy_label=f"FY{vfy % 100:02d}", kind="DURABLE", why=why,
        eps_normalized={str(y): eps[y] for y in h}, eps_sources={str(y): eps_src[y] for y in h}, eps_excluded={},
        eps_first_excluded={},
        revenue_usd_b={str(y): round(h[y]["rev"] / 1000, 3) for y in h},
        revenue_sources={str(y): h[y].get("rsrc", h[y]["src"]) for y in h},
        diluted_shares_m={str(y): h[y]["shares"] for y in h}, shares_sources={str(y): h[y].get("ssrc", h[y]["src"]) for y in h},
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=r2(pre_m), prev_fy_op_margin_note=f"FY{vfy % 100:02d} pretax income from continuing operations ${pre[0]:,.0f}M / "
                                                            f"total revenues net of interest expense ${tot[0]:,.0f}M",
        prev_fy_pretax_margin=r2(pre_m), prev_fy_pretax_margin_note=f"FY{vfy % 100:02d} pretax income from continuing operations "
                                                                    f"${pre[0]:,.0f}M / total revenues net of interest expense ${tot[0]:,.0f}M",
        prev_fy_sales_growth=r1(pct(tot[1], tot[0])), prev_fy_billed_b=bb[0], prev_fy_billed_growth=r1(pct(bb[1], bb[0])),
        tax_rate=round(tax[0] / pre[0], 4), tax_note=f"FY{vfy % 100:02d} income tax provision ${tax[0]:,.0f}M on pre-tax ${pre[0]:,.0f}M",
        business_line=BUSINESS, groups=groups,
        groups_basis=f"FY{vfy % 100:02d} revenues by component (discount revenue, net card fees, the rest of total revenues net of "
                     f"interest expense; FY{vfy % 100:02d} growth)",
        company="American Express Company", exchange="NYSE", pe_window_start="", fiscal_year="year ended December 31,",
        rows=FV[vfy][1] + [st[k][1] for k in ("total", "disc", "fees", "pre", "tax")] + [tb],
        normalization=norm_txt)
    vintages.append(v)

# ── dividends; no guide; the quarter pre-announcements and the 10-K/A are text only ────────────────────────────────────────────
d20 = quote(path_of(DIV12, "EX-99.1__"), "The dividend was raised to $0.20 a share, from $0.18, payable May 10, 2012 to shareholders of "
                                         "record on April 5, 2012.")
d23 = quote(path_of(DIV13, "EX-99.1__"), "The dividend was raised to $0.23 per common share, from $0.20, payable on August 9, 2013 to "
                                         "shareholders of record on July 5, 2013.")
dividends = [dict(published=SRC[SD12]["published"], quarterly=0.20, source=SD12,
                  note=f"$0.20 a quarter: '{d20}' (8-K of 2012-03-26, the first filing that states it as declared; the 8-K of "
                       "2012-03-13's capital plan is an intention)"),
             dict(published=SRC[SD13]["published"], quarterly=0.23, source=SD13,
                  note=f"$0.23 a quarter: '{d23}' (8-K of 2013-04-30, the first filing that states it as declared; the capital plan "
                       "8-Ks of 2013-03-14 and 2013-03-25 are intentions)")]
# asserted, never encoded: the pre-announcements give a quarter's EPS, not a year's (no field: the UPS quarter-range reading)
quote(path_of(PRE11, "EX-99.1__"), "Excluding the charges, fourth quarter adjusted earnings per share is expected to be $.94 per share.")
quote(path_of(PRE13, "EX-99.1__"), "After reflecting the impact of these items, net income for the quarter was $637 million, or $0.56 per "
                                   "share.")
quote(path_of(PRE13, "EX-99.1__"), "For the next two years, our aim is to hold annual operating expense increases to less than 3 percent.")
quote(path_of(KA11, "10-K_A__"), "is being filed solely to correct an error in the number of common shares outstanding as of February "
                                 "22, 2012 shown on the cover page.")

f["sources"].update(SRC)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][3:])))
f["history_vintages"] += vintages
f["prints"] += prints
f["dividends"] += dividends
f["_doc"] = old["_doc"].replace("Decisions: retro/README.md, 'AXP'.",
                                "Decisions: retro/README.md, 'AXP' and 'AXP 2010-2013' (the 2010-2013 facts from gen_axp_1013.py).")
# every 2008-2009 fact is unchanged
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
with open(A.checklist or os.path.join(SP, "checklist_axp_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(dst, len(prints), "prints,", len(vintages), "vintages;", sum(len(v) for v in CHECK.values()), "checklist strings")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["billed_pct"], p["credit_cost_bp"], p["expense_gap_pp"], p["pretax_margin_bp"],
          p["eps_q"], p["diluted_shares_m"], p.get("fy_actual", {}).get("eps_normalized", ""), p.get("fy_actual", {}).get("restates", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["prev_fy_op_margin"], v["tax_rate"])
