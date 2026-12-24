#!/usr/bin/env python3
"""Generate retro/facts/AXP.json (2008-2009) from American Express Company's own filings (CIK 4962).

Every raw figure is read from its own row by label (the row is kept) or, in the plain-text 10-Ks of 1999-2005, typed once with the
row that holds it (asserted present in the filing, whitespace collapsed); every rate, margin, gap and rule-T value is computed; every
quoted sentence is asserted present in its own filing; a verbatim checklist is written for retro/tools/verbatim.py. Only filings
accepted on or before 2009-12-31 are read. The downloads (keep <dir> in the session scratchpad, never in the repository):

    python3 retro/tools/edgar.py index 4962 <dir>
    python3 retro/tools/edgar.py fetch 4962 <dir> --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 4962 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/axp/gen_axp.py --filings <dir> [--out retro/facts/AXP.json] [--checklist <dir>/checklist_axp.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_axp.json

Decisions: retro/README.md, "AXP" (decided before any AXP model was built or any AXP outcome computed).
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AXP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()
TEXT = {}


def path_of(acc, prefix):
    hits = [p for sub in ("tenk", "tenq", "eightk") for p in glob.glob(os.path.join(SP, sub, acc, prefix + "*"))]
    hits = sorted(hits, key=lambda p: (not p.endswith(".rows.txt"), p))
    want = [p for p in hits if p.endswith(".rows.txt")] or [p for p in hits if not p.endswith(".htm")]
    assert want, (acc, prefix)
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


def absent(path, word):
    assert word.lower() not in full(path).lower(), (path, word)


def tonum(t):
    t = t.strip().rstrip("*").replace("$", "").replace(",", "").strip()
    if t in ("—", "-", "–", "--", "", "-%", "—%"):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    v = float(t.strip("()%"))
    return -v if neg else v


def numbers(rest, rows=False):
    if rows:
        toks = [t.strip() for t in rest.split("|")]
        toks = [t for t in toks if t]
    else:
        toks = [t for t in rest.replace("$", " ").split() if re.fullmatch(r"\(?[\d,]*\.?\d+\)?\*?%?|--|—|-|#|-%|—%", t)]
    out = []
    for t in toks:
        if t == "#":             # a percentage over 100% ('#' in the releases): a column with no value
            out.append(None)
            continue
        try:
            out.append(tonum(t))
        except ValueError:
            pass
    return out


def snip(path, s):
    """A row typed once from a plain-text (or rows) filing: asserted present, its numbers parsed from the typed text."""
    quote(path, s)
    m = re.match(r"([^\d$(|—-]*?)\s*[|$(\d—-]", s)
    label = m.group(1) if m else ""
    return numbers(s[len(label):], rows="|" in s)


def next_tday(d):
    return min(x for x in TDAYS if x > d)


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    assert d <= CUT, acc
    if r[1].endswith("T05:00:00.000Z") or r[1].endswith("T04:00:00.000Z"):
        return d, f"accepted {d} (EDGAR gives the date only; treated as before the open)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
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
K = {1998: "0000004962-99-000012", 1999: "0000004962-00-000024", 2000: "0000004962-01-500025", 2001: "0000950117-02-000727",
     2002: "0000004962-03-000042", 2003: "0000950117-04-000966", 2004: "0000950123-05-002932", 2005: "0001193125-06-046095",
     2006: "0000950123-07-003020", 2007: "0001193125-08-042043", 2008: "0001193125-09-041008"}
EX13 = {y: path_of(a, "EX-13__") for y, a in K.items()}
TENK = {y: path_of(a, "10-K") for y, a in K.items() if y >= 2006}
Q306_10Q = "0001047469-06-013844"
JAN08 = "0000004962-08-000001"
REL = {"Q2 2007": "0000004962-07-000037", "Q3 2007": "0000004962-07-000049", "Q4 2007": "0000004962-08-000003",
       "Q1 2008": "0000004962-08-000010", "Q2 2008": "0000004962-08-000020", "Q3 2008": "0000004962-08-000025",
       "Q4 2008": "0000004962-09-000003", "Q1 2009": "0000004962-09-000012", "Q2 2009": "0000004962-09-000029",
       "Q3 2009": "0000004962-09-000039"}
for a in list(K.values()) + list(REL.values()) + [Q306_10Q, JAN08]:
    assert FILINGS[a][1][:10] <= CUT, a

S = {}
S[1998] = source(1, K[1998], "American Express Company FY1998 10-K (annual report, exhibit 13)", FILINGS[K[1998]][4],
                 "consolidated statements of income 1996-1998 and card billed business 1996-1998: the 1997 rule-T changes")
S[1999] = source(2, K[1999], "American Express Company FY1999 10-K (annual report, exhibit 13)", FILINGS[K[1999]][4],
                 "consolidated statements of income 1997-1999 and card billed business 1997-1999: the 1998 rule-T changes")
S[2000] = source(3, K[2000], "American Express Company FY2000 10-K (annual report, exhibit 13)", FILINGS[K[2000]][4],
                 "consolidated statements of income 1998-2000 and card billed business 1998-2000: the 1999 rule-T changes; the 2000 "
                 "three-for-one stock split")
S[2001] = source(4, K[2001], "American Express Company FY2001 10-K (annual report, exhibit 13)", FILINGS[K[2001]][4],
                 "five-year summary 1997-2001 (1997 EPS, revenues and diluted shares), statements of income 1999-2001 and card billed "
                 "business 1999-2001: the 2000 rule-T changes")
S[2002] = source(5, K[2002], "American Express Company FY2002 10-K (annual report, exhibit 13)", FILINGS[K[2002]][4],
                 "five-year summary 1998-2002 (1998), statements of income 2000-2002 and card billed business 2000-2002: the 2001 "
                 "rule-T changes")
S[2003] = source(6, K[2003], "American Express Company FY2003 10-K (annual report, exhibit 13)", FILINGS[K[2003]][4],
                 "five-year summary 1999-2003 (1999), statements of income 2001-2003 and card billed business 2001-2003: the 2002 "
                 "rule-T changes")
S[2004] = source(7, K[2004], "American Express Company FY2004 10-K (annual report, exhibit 13)", FILINGS[K[2004]][4],
                 "five-year summary 2000-2004 (2000), statements of income 2002-2004 and card billed business 2002-2004: the 2003 "
                 "rule-T changes")
S[2005] = source(8, K[2005], "American Express Company FY2005 10-K (annual report, exhibit 13)", FILINGS[K[2005]][4],
                 "five-year summary 2001-2005 (2001, continuing operations: Ameriprise spun off on 2005-09-30), statements of income "
                 "2003-2005 and card billed business 2003-2005: the 2004 rule-T changes; the Ameriprise spin-off")
S[2006] = source(9, K[2006], "American Express Company FY2006 10-K (with the annual report, exhibit 13)", FILINGS[K[2006]][4],
                 "the FY2006 history vintage (2002-2006), the statements of income 2004-2006 and card billed business 2004-2006 (the "
                 "2005 and 2006 rule-T changes), Items 1 and 1A")
SQ306 = source(10, Q306_10Q, "American Express Company Q3 2006 10-Q", FILINGS[Q306_10Q][4],
               "the quarterly dividend raised from $0.12 to $0.15 a share")
SJ08 = source(13, JAN08, "American Express Company 8-K of 2008-01-10 (Items 2.02 and 7.01, press release)", "pressrelex991.txt",
              "the FY2007 EPS from continuing operations range ($3.38 to $3.40) and the 2008 outlook (reported EPS growth of 4 to 6 "
              "percent; billed business growth of 8 to 10 percent and managed U.S. lending write-offs of 5.1 to 5.3 percent, components)")
S[2007] = source(15, K[2007], "American Express Company FY2007 10-K (with the annual report, exhibit 13)", FILINGS[K[2007]][4],
                 "the FY2007 history vintage (2003-2007), the statement of income 2005-2007, card billed business 2005-2007, Items 1 "
                 "and 1A")
S[2008] = source(20, K[2008], "American Express Company FY2008 10-K (with the annual report, exhibit 13)", FILINGS[K[2008]][4],
                 "the FY2008 history vintage (2004-2008), the statement of income 2006-2008, card billed business 2006-2008, Items 1 "
                 "and 1A")
RID = {"Q2 2007": 11, "Q3 2007": 12, "Q4 2007": 14, "Q1 2008": 16, "Q2 2008": 17, "Q3 2008": 18, "Q4 2008": 19, "Q1 2009": 21,
       "Q2 2009": 22, "Q3 2009": 23}
RS = {}
for q, a in REL.items():
    fn = os.path.basename(path_of(a, "EX-99.2__")).split("__", 1)[1]
    RS[q] = source(RID[q], a, f"American Express Company {q} earnings release (8-K Items 2.02 and 7.01: exhibits 99.1, 99.2 and 99.3)",
                   fn, f"{q} statements of income (five quarters), card billed business, diluted EPS and shares" +
                   ("; the full-year actuals" if q.startswith("Q4") else ""))
SRC = dict(sorted(SRC.items(), key=lambda kv: int(kv[0][3:])))

# ── the plain-text 10-Ks' rows, typed once each with the row that holds it (asserted present) ──────────────────────────────
# statements of income: (revenues total, provisions items, expenses total, pretax income), columns newest first
STMT = {
    1998: dict(rev="Total 19,132 17,760 16,380", prov=["Annuities and investment certificates 1,425 1,414 1,405",
               "Life insurance, international banking and other 822 567 544", "Charge card 701 858 743",
               "Cardmember lending 922 817 635"], exp="Total 16,207 15,010 13,716", pre="Pretax income 2,925 2,750 2,664"),
    1999: dict(rev="Total 21,278 19,132 17,760", prov=["Annuities and investment certificates 1,377 1,425 1,414",
               "Life insurance, international banking and other 639 822 567", "Charge card 865 701 858",
               "Cardmember lending 799 922 817"], exp="Total 17,840 16,207 15,010", pre="Pretax income 3,438 2,925 2,750"),
    2000: dict(rev="Total 23,675 21,278 19,132", prov=["Annuities and investment certificates 1,355 1,377 1,425",
               "Life insurance, international banking and other 694 639 822", "Charge card 1,006 865 701",
               "Cardmember lending 891 799 922"], exp="Total 19,767 17,840 16,207", pre="Pretax income 3,908 3,438 2,925"),
    2001: dict(rev="Total 22,582 23,675 21,278", prov=["Annuities and investment certificates 1,318 1,355 1,377",
               "Life insurance, international banking and other 909 694 639", "Charge card 1,195 1,006 865",
               "Cardmember lending 1,318 891 799"], exp="Total 20,986 19,767 17,840", pre="Pretax income 1,596 3,908 3,438"),
    2002: dict(rev="Total revenues 23,807 22,582 23,675", prov=["Annuities and investment certificates 1,217 1,318 1,355",
               "Life insurance, international banking and other 1,040 909 694", "Charge card 960 1,195 1,006",
               "Cardmember lending 1,369 1,318 891"], exp="Total expenses 20,080 20,986 19,767", pre="Pretax income 3,727 1,596 3,908"),
    2003: dict(rev="Total 25,866 23,807 22,582", prov=["Annuities and investment certificates 1,306 1,217 1,318",
               "Life insurance, international banking and other 1,052 1,040 909", "Charge card 853 960 1,195",
               "Cardmember lending 1,218 1,369 1,318"], exp="Total 21,619 20,080 20,986",
               pre="Pretax income before accounting change 4,247 3,727 1,596"),
    2004: dict(rev="Total 29,115 25,836 23,807", prov=["investment certificates 1,261 1,306 1,217",
               "banking and other 1,094 1,052 1,040", "Charge card 833 853 960", "Cardmember lending 1,130 1,218 1,369"],
               exp="Total 24,164 21,589 20,080", pre="accounting change 4,951 4,247 3,727"),
    2005: dict(rev="Total | 24,267 | 21,964 | 19,549", prov=["Total | 2,773 | 2,264 | 2,354"], exp="Total | 20,019 | 18,133 | 16,134",
               pre="Pretax income from continuing operations | 4,248 | 3,831 | 3,415"),
    2006: dict(rev="Total | 27,136 | 24,068 | 21,897", prov=["Total | 3,087 | 2,773 | 2,264"], exp="Total | 21,808 | 19,820 | 18,066",
               pre="Pretax income from continuing operations | 5,328 | 4,248 | 3,831"),
}
# the statement each pair of years comes from: the latest 10-K published by 2008-01-04 whose statement reports both
PAIR = {1997: 1998, 1998: 1999, 1999: 2000, 2000: 2001, 2001: 2002, 2002: 2003, 2003: 2004, 2004: 2005, 2005: 2006, 2006: 2006}
# card billed business, worldwide total ($ billions), columns newest first
BILLED = {1998: "Total $ 227.5 $ 209.2 $ 184.3", 1999: "Total $ 254.1 $ 227.5 $ 209.2", 2000: "Total $ 296.7 $ 254.1 $ 227.5",
          2001: "Total $ 298.0 $ 296.7 $ 254.1", 2002: "Total $ 311.4 $ 298.0 $ 296.7", 2003: "Total $352.2 $311.4 $298.0",
          2004: "Total $ 416.1 $ 352.2 $ 311.4", 2005: "Total | 484.4 | 416.1 | 352.2", 2006: "Total | 561.5 | 484.4 | 416.1",
          2007: "Total | 647.3 | 561.5 | 484.4", 2008: "Total | 683.3 | 647.3 | 561.5"}
BILLED_HEAD = {1998: "Card Billed Business: United States $ 165.6", 1999: "Card Billed Business: United States $ 186.4",
               2000: "Card Billed Business: United States $ 221.7", 2001: "Card billed business: United States $ 224.5",
               2002: "Card billed business: United States $ 234.1", 2003: "Card billed business: United States $262.1",
               2004: "United States $ 304.8", 2005: "Card billed business(a):", 2006: "Card billed business(a):",
               2007: "Card billed business(a):", 2008: "Card billed business(b):"}


def stmt(fy):
    s = STMT[fy]
    p = EX13[fy]
    rev, exp, pre = snip(p, s["rev"]), snip(p, s["exp"]), snip(p, s["pre"])
    provs = [snip(p, x) for x in s["prov"]]
    prov = [round(sum(v[i] for v in provs), 1) for i in range(3)]
    years = [fy, fy - 1, fy - 2]
    rows = [s["rev"]] + s["prov"] + [s["exp"], s["pre"]]
    return {y: dict(rev=rev[i], prov=prov[i], exp=exp[i], pre=pre[i]) for i, y in enumerate(years)}, rows


def billed(fy):
    p = EX13[fy]
    quote(p, BILLED_HEAD[fy])
    v = snip(p, BILLED[fy])
    # the total must follow the heading within the same table: its position after the heading's first occurrence
    t = full(p)
    i = t.index(norm(BILLED_HEAD[fy]))
    assert t.index(norm(BILLED[fy]), i) - i < 400, (fy, "the billed business total is not the heading's table")
    return {fy: v[0], fy - 1: v[1], fy - 2: v[2]}, BILLED[fy]


ST = {fy: stmt(fy) for fy in STMT}
BB = {fy: billed(fy) for fy in BILLED}
# the FY2006 statement's provisions items add to its printed total; the FY1998-FY2004 statements print the items only
for fy in (2005, 2006):
    assert ST[fy][0][fy]["prov"] in (2773.0, 3087.0)

# ── rule T over the decade of the FY2006 10-K (1997-2006) ────────────────────────────────────────────────────────────────
RT_KEYS = {"revenue": (1, False), "billed": (1, False), "credit_cost": (10, True), "expense_gap": (1, True), "pretax_margin": (10, False)}


def rt_value(k, r):
    if k == "revenue":
        return r2(pct(*r["revenue_m"]))
    if k == "billed":
        return r2(pct(*r["billed_b"]))
    if k == "expense_gap":
        return r2(pct(*r["expense_ex_prov_m"]) - pct(*r["revenue_m"]))
    if k == "credit_cost":
        (p0, p1), (v0, v1) = r["provision_m"], r["revenue_m"]
        return r1((p1 / v1 - p0 / v0) * 10000)
    (q0, q1), (v0, v1) = r["pretax_m"], r["revenue_m"]
    return r1((q1 / v1 - q0 / v0) * 10000)


def thresholds(vals, unit, lower):
    import math
    v = sorted(vals)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rd = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(BEAR=rd(worst + (worst - med)), BASE=rd(worst), BULL=rd(med), XBULL=rd(best))


MEASURE = {
    "revenue": "revenue growth, % (each statement of income's total revenues as printed: gross of interest expense, which the statements "
               "carry among expenses; American Express Financial Advisors (Ameriprise) in to the FY2004 10-K, discontinued in the FY2005 "
               "and FY2006 10-Ks)",
    "billed": "card billed business growth, % (each 10-K's worldwide card billed business, $ billions)",
    "credit_cost": "change in the provisions for losses and benefits as a share of revenues, bp (lower is better; the statements' "
                   "provisions items summed, annuity, insurance and investment-certificate benefits in where the statement lists them)",
    "expense_gap": "growth of expenses other than the provisions less revenue growth, pp (lower is better; the statements' total "
                   "expenses less their provisions)",
    "pretax_margin": "change in the pre-tax margin, bp (each statement's pretax income over its total revenues)",
}
rule_t = {}
for k, (unit, lower) in RT_KEYS.items():
    vals, raw = {}, {}
    for y in range(1997, 2007):
        if k == "billed":
            src_fy = y + 1 if y < 2005 else 2006
            bb, row = BB[src_fy]
            r = dict(source=S[src_fy], billed_b=[bb[y - 1], bb[y]], rows=[row])
        else:
            src_fy = PAIR[y]
            st, rows = ST[src_fy]
            a, b = st[y - 1], st[y]
            r = dict(source=S[src_fy], revenue_m=[a["rev"], b["rev"]], provision_m=[a["prov"], b["prov"]],
                     expense_ex_prov_m=[r1(a["exp"] - a["prov"]), r1(b["exp"] - b["prov"])], pretax_m=[a["pre"], b["pre"]], rows=rows)
        raw[str(y)] = r
        vals[str(y)] = rt_value(k, r)
    rule_t[k] = dict(measure=MEASURE[k] + " (each pair of years from the latest 10-K published by 2008-01-04 that reports both)",
                     unit=unit, lower_is_better=lower, values=vals,
                     thresholds=thresholds(list(vals.values()), unit, lower), raw=raw)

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


def first(M, labels, after, n=5, path=None):
    labels = [labels] if isinstance(labels, str) else labels
    for i in range(after, len(M)):
        x = M[i]
        for lab in labels:
            if x.startswith(lab):
                rest = x[len(lab):]
                v = numbers(rest)
                if len(v) >= n and re.match(r"[\s$]*[\d(—-]", rest):
                    if path:
                        # the row as the file prints it (whitespace collapsed): a wrapped label is checked by its numbers' line
                        CHECK.setdefault(path, []).append(x if norm(x) in full(path) else rest.strip())
                    return i, x, v
    raise KeyError((labels, after))


def release(q):
    a = REL[q]
    p99 = path_of(a, "EX-99.2__")
    M = merged(p99)
    s = [i for i, x in enumerate(M) if x == "CONSOLIDATED STATEMENTS OF INCOME"][1]     # the five-quarter statement
    rev_lab = ["Total revenues net of interest expense", "Revenues net of interest expense"]
    i_rev, row_rev, rev = first(M, rev_lab, s, path=p99)
    i_exp0 = [i for i in range(s, len(M)) if M[i] == "Expenses"][0]
    _, row_exp, exp = first(M, "Total", i_exp0, path=p99)
    i_prov0 = [i for i in range(s, len(M)) if M[i].startswith("Provisions for losses")][0]
    _, row_prov, prov = first(M, ["Total provisions for losses", "Total"], i_prov0, path=p99)
    _, row_pre, pre = first(M, "Pretax income from continuing operations", s, path=p99)
    i_dil = [i for i in range(s, len(M)) if M[i] == "DILUTED"][0]
    _, row_eps, eps = first(M, ["Income from continuing operations attributable to common shareholders",
                                "Income from continuing operations"], i_dil, path=p99)
    _, row_sh, sh = first(M, "Average common shares outstanding (millions)", i_dil, path=p99)
    for v in (rev, exp, prov, pre, eps, sh):
        assert len(v) == 5, (q, v)
    ib = [i for i in range(len(M)) if M[i].startswith("Card billed business")][0]
    tb = [(i, M[i]) for i in range(ib, ib + 8) if M[i].startswith("Total ")][0][1]
    CHECK.setdefault(p99, []).append(tb)
    bb = numbers(tb[5:])
    raw = dict(revenue_m=rev[0], revenue_prior_m=rev[4], revenue_prev_q_m=rev[1], expense_m=exp[0], expense_prior_m=exp[4],
               provision_m=prov[0], provision_prior_m=prov[4], pretax_m=pre[0], pretax_prior_m=pre[4], billed_b=bb[0],
               billed_prior_b=bb[1])
    rows = dict(rev=row_rev, exp=row_exp, prov=row_prov, pre=row_pre, eps=row_eps, shares=row_sh, billed=tb)
    out = dict(raw=raw, rows=rows, eps_q=eps[0], eps_q_prior=eps[4], diluted_shares_m=sh[0])
    if q.startswith("Q4"):
        # the full-year columns of the first statement of income (quarter, year-ago quarter, %, year, prior year, %)
        M0 = M[:s]
        _, ry, revy = first(M0, rev_lab, 0, n=6, path=p99)
        i_e = [i for i in range(len(M0)) if M0[i] == "Expenses"][0]
        _, ey, expy = first(M0, "Total", i_e, n=6, path=p99)
        i_p = [i for i in range(len(M0)) if M0[i].startswith("Provisions for losses")][0]
        _, py, provy = first(M0, ["Total provisions for losses", "Total"], i_p, n=6, path=p99)
        _, pry, prey = first(M0, "Pretax income from continuing operations", 0, n=6, path=p99)
        _, txy, taxy = first(M0, ["Income tax provision", "Income tax (benefit) provision"], 0, n=6, path=p99)
        i_d = [i for i in range(len(M0)) if M0[i] == "DILUTED"][0]
        _, epy, epsy = first(M0, ["Income from continuing operations attributable to common shareholders",
                                  "Income from continuing operations"], i_d, n=6, path=p99)
        _, shy, shy_v = first(M0, "Average common shares outstanding (millions)", i_d, n=6, path=p99)
        ib0 = [i for i in range(len(M0)) if M0[i].startswith("Card billed business")][0]
        bby = numbers([M0[i] for i in range(ib0, ib0 + 8) if M0[i].startswith("Total ")][0][5:])
        fy = int(q[3:])
        yr = lambda v: (v[3], v[4])
        out["year"] = dict(fy=fy, rev=yr(revy), exp=yr(expy), prov=yr(provy), pre=yr(prey), tax=yr(taxy), eps=yr(epsy),
                           shares=yr(shy_v), billed=(bby[3], bby[4]), rows=[ry, ey, py, pry, txy, epy, shy])
    return out


R = {q: release(q) for q in REL}

QUARTER_END = {1: "March", 2: "June", 3: "September", 4: "December"}
NEXT_PRINT = {"Q2 2007": "Q3 2007 print (the quarter ends in September)", "Q3 2007": "Q4 2007 print (the quarter ends in December)",
              "Q4 2007": "Q1 2008 print (the quarter ends in March)", "Q1 2008": "Q2 2008 print (the quarter ends in June)",
              "Q2 2008": "Q3 2008 print (the quarter ends in September)", "Q3 2008": "Q4 2008 print (the quarter ends in December)",
              "Q4 2008": "Q1 2009 print (the quarter ends in March)", "Q1 2009": "Q2 2009 print (the quarter ends in June)",
              "Q2 2009": "Q3 2009 print (the quarter ends in September)", "Q3 2009": "Q4 2009 print (the quarter ends in December)"}

# quotations kept in the print notes (each asserted in its own release)
P99_1 = lambda q: path_of(REL[q], "EX-99.1__")
P99_3 = lambda q: path_of(REL[q], "EX-99.3__")
NOTES = {
    "Q3 2007": "American Express Bank Ltd. (the agreement to sell it to Standard Chartered PLC) is in discontinued operations from this "
               "release, which recasts the year-ago quarter",
    "Q4 2007": ("the quarter carries the Visa settlement's initial payment (in other, net expenses), the Membership Rewards "
                "liability change and a credit-related reserve charge, GAAP: " +
                quote(P99_3("Q4 2007"), "In 4Q '07, the Company recorded a $438MM ($274MM after-tax) credit-related charge") + "'"),
    "Q2 2008": ("the release withdraws the FY2008 EPS outlook (the 'withdrawn' encoding): '" +
                quote(P99_1("Q2 2008"), "In light of the weakening economy, we are no longer tracking to our prior forecast of 4-6 "
                                        "percent earnings per share growth.") + "'"),
    "Q4 2008": ("the quarter carries a restructuring charge, GAAP: '" +
                quote(P99_3("Q4 2008"), "recorded a restructuring charge of $404MM ($262MM after-tax)") + "'"),
    "Q2 2009": ("diluted EPS is after the accelerated accretion on the repurchased Capital Purchase Program preferred shares, GAAP "
                "as published: '" + quote(P99_1("Q2 2009"), "accelerated preferred dividend accretion of $212 million for the three and "
                                                             "six months ended June 30, 2009") + "'"),
}
OUTLOOK_WORDS = {
    "Q4 2008": quote(P99_1("Q4 2008"), "We remain cautious about the economic outlook through 2009, and expect cardmember spending to "
                                       "remain soft with past-due loans and write-offs rising from current levels."),
}

prints = []
for q in REL:
    r = R[q]
    raw = r["raw"]
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = published(REL[q])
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
    p["eps_note"] = f"diluted EPS from continuing operations {'$' if r['eps_q'] >= 0 else '-$'}{abs(r['eps_q']):.2f} vs ${r['eps_q_prior']:.2f}, GAAP"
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
        p["fy_actual"] = dict(
            fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=y["eps"][0], revenue_usd_b=round(y["rev"][0] / 1000, 3),
            diluted_shares_m=y["shares"][0],
            normalization_note=f"FY{fy % 100:02d} ${y['eps'][0]:.2f}, diluted EPS from continuing operations, GAAP ({q} release)",
            op_margin=r2(pre_m), op_margin_note=(f"FY{fy % 100:02d} pretax income from continuing operations ${y['pre'][0]:,.0f}M / "
                                                 f"revenues net of interest expense ${y['rev'][0]:,.0f}M ({q} release)"),
            pretax_margin=r2(pre_m), pretax_margin_note=(f"FY{fy % 100:02d} pretax income from continuing operations "
                                                         f"${y['pre'][0]:,.0f}M / revenues net of interest expense ${y['rev'][0]:,.0f}M ({q} release)"),
            sales_growth=r1(pct(y["rev"][1], y["rev"][0])), billed_b=y["billed"][0], billed_growth=r1(pct(y["billed"][1], y["billed"][0])),
            tax_rate=round(y["tax"][0] / y["pre"][0], 4), tax_note=f"FY{fy % 100:02d} income tax provision ${y['tax'][0]:,.0f}M on pre-tax ${y['pre'][0]:,.0f}M",
            # the release republishes the prior year on its own basis (discontinued operations, reclassifications): that year is
            # restated from the release until the next 10-K (the LMT and CB 'restates' encoding)
            restates={str(fy - 1): dict(eps=y["eps"][1], revenue_usd_b=round(y["rev"][1] / 1000, 3), diluted_shares_m=y["shares"][1])},
            rows=y["rows"])
    prints.append(p)

# ── history vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────
# the plain-text five-year summaries: each year from the latest filing that reports it (typed with its row; asserted present)
FIVE = {  # fy of the 10-K: (EPS row, revenue row, diluted shares row), columns newest first
    2001: ("Diluted $ 0.98 $ 2.07 $ 1.81 $ 1.54 $ 1.38", "Revenues (GAAP basis) 22,582 23,675 21,278 19,132 17,760",
           "Diluted 1,336 1,360 1,369 1,388 1,438"),
    2002: ("Diluted $ 2.01 $ 0.98 $ 2.07 $ 1.81 $ 1.54", "Revenues $ 23,807 $ 22,582 $ 23,675 $ 21,278 $ 19,132",
           "Diluted 1,330 1,336 1,360 1,369 1,388"),
    2003: ("Diluted $ 2.31 $ 2.01 $ 0.98 $ 2.07 $ 1.81", "Revenues $ 25,866 $ 23,807 $ 22,582 $ 23,675 $ 21,278",
           "Diluted 1,298 1,330 1,336 1,360 1,369"),
    2004: ("Diluted $ 2.74 $ 2.31 $ 2.01 $ 0.98 $ 2.07", "Revenues $ 29,115 $ 25,836 $ 23,807 $22,582 $ 23,675",
           "Diluted 1,285 1,298 1,330 1,336 1,360"),
    2005: ("Diluted | 2.56 | 2.09 | 1.80 | 1.61 | 1.00", "Revenues | 24,267 | 21,964 | 19,549 | 18,079 | 17,710",
           "Diluted | 1,258 | 1,285 | 1,298 | 1,330 | 1,336"),
    2006: ("Diluted | 3.01 | 2.56 | 2.09 | 1.80 | 1.61", "Net revenues | 27,136 | 24,068 | 21,897 | 19,549 | 18,079",
           "Diluted | 1,238 | 1,258 | 1,285 | 1,298 | 1,330"),
    2007: ("Diluted | 3.39 | 2.92 | 2.43 | 2.05 | 1.75", "Revenues net of interest expense | 27,731 | 25,154 | 22,425 | 20,412 | 18,061",
           "Diluted | 1,196 | 1,238 | 1,258 | 1,285 | 1,298"),
    2008: ("Diluted | 2.48 | 3.45 | 2.93 | 2.40 | 1.98", "Total revenues net of interest expense | 28,365 | 27,559 | 24,826 | 22,145 | 20,168",
           "Diluted | 1,157 | 1,196 | 1,238 | 1,258 | 1,285"),
}
# the plain-text EPS rows are the first 'Diluted' rows of their five-year summary (the 2003 and 2004 10-Ks: income before
# accounting change, then net income; the same figures in every year with no accounting change); the share rows are the
# summary's average diluted shares (the 2001-2004 10-Ks print a three-year row in the statement of income first)
FIVE_HEAD = {2001: "CONSOLIDATED FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA", 2002: "Consolidated Five-year Summary of Selected Financial Data",
             2003: "Consolidated Five-Year Summary of Selected Financial Data", 2004: "Consolidated Five-Year Summary of Selected Financial Data",
             2005: "CONSOLIDATED FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA", 2006: "CONSOLIDATED FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA",
             2007: "CONSOLIDATED FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA", 2008: "CONSOLIDATED FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA"}
FV = {}
for fy, (e, r_, s_) in FIVE.items():
    p = EX13[fy]
    t = full(p)
    h = t.rindex(norm(FIVE_HEAD[fy])) if fy != 2004 else t.index(norm(FIVE_HEAD[fy]), t.index(norm(FIVE_HEAD[fy])) + 1)
    for row in (e, r_, s_):
        quote(p, row)
        assert t.find(norm(row), h) - h < 6000, (fy, row, "not in the five-year summary")
    ev, rv, sv = snip(p, e), snip(p, r_), snip(p, s_)
    FV[fy] = {fy - i: dict(eps=ev[i], rev=rv[i], shares=sv[i], src=S[fy]) for i in range(5)}
    FV[fy]["rows"] = [e, r_, s_]


def history(vfy):
    """The ten fiscal years to vfy, each from the latest 10-K (by vfy) that reports it."""
    out = {}
    for y in range(vfy - 9, vfy + 1):
        k = max(f for f in FV if f <= vfy and y in FV[f])
        out[y] = FV[k][y]
    return out


# the vintage's own statement of income: the last year's pre-tax margin, tax rate and revenue components (display)
VSTMT = {
    2006: dict(total="Total | 27,136 | 24,068 | 21,897", disc="Discount revenue | 12,978 | 11,489 | 10,126",
               fees="Net card fees | 1,994 | 2,033 | 1,909", pre="Pretax income from continuing operations | 5,328 | 4,248 | 3,831",
               tax="Income tax provision | 1,599 | 1,027 | 1,145",
               label="FY06 net revenues"),
    2007: dict(total="Revenues net of interest expense | 27,731 | 25,154 | 22,425", disc="Discount revenue | 14,596 | 12,978 | 11,489",
               fees="Net card fees | 2,050 | 1,994 | 2,033", pre="Pretax income from continuing operations | 5,566 | 5,139 | 4,053",
               tax="Income tax provision | 1,518 | 1,528 | 991", label="FY07 revenues net of interest expense"),
    2008: dict(total="Total revenues net of interest expense | 28,365 | 27,559 | 24,826",
               disc="Discount revenue | 15,025 | 14,596 | 12,978", fees="Net card fees | 2,150 | 1,919 | 1,824",
               pre="Pretax income from continuing operations | 3,581 | 5,694 | 5,152",
               tax="Income tax provision | 710 | 1,568 | 1,527", label="FY08 total revenues net of interest expense"),
}
TENK_Q = {
    2006: ["American Express Company, together with its consolidated subsidiaries (“American Express,” the “Company,” “we,” “us” or "
           "“our”), is a leading global payments, network and travel company that offers its products and services throughout the world.",
           "We face increasingly intense competitive pressure which may impact the prices we charge merchants who accept our cards for "
           "payment for goods and services.",
           "We must effectively manage credit risk related to consumer debt, business loans, merchant bankruptcies and other credit trends "
           "and the rate of bankruptcies, which can affect spending on card products, debt payments by individual and corporate customers "
           "and businesses that accept our card products."],
    2007: ["American Express Company, together with its consolidated subsidiaries (“American Express,” the “Company,” “we,” “us” or "
           "“our”), is a leading global payments and travel company.",
           "Our business depends heavily upon the overall level of spending using our credit and charge Cards, and we are not insulated "
           "from the effects of economic cycles.",
           "We face increasingly intense competitive pressure that may impact the prices we charge merchants who accept our cards for "
           "payment for goods and services."],
    2008: ["American Express Company, together with its consolidated subsidiaries (“American Express,” the “Company,” “we,” “us” or "
           "“our”), is a leading global payments and travel company.",
           "Factors such as consumer spending, business investment, government spending, interest rates, the volatility and strength of "
           "the capital markets and inflation all affect the business and economic environment and, ultimately, our profitability.",
           "We face increasingly intense competitive pressure that may impact the prices we charge merchants who accept our cards for "
           "payment for goods and services."],
}
BUSINESS = {
    2006: "charge and credit cards, a card network, merchant services and travel services (U.S. Card Services, International Card & Global "
          "Commercial Services, Global Network & Merchant Services)",
    2007: "charge and credit cards, a card network, merchant services and travel services (U.S. Card Services, International Card "
          "Services, Global Commercial Services, Global Network & Merchant Services)",
    2008: "charge and credit cards, a card network, merchant services and travel services; a bank holding company from November 2008 "
          "(U.S. Card Services, International Card Services, Global Commercial Services, Global Network & Merchant Services)",
}
vintages = []
for vfy in (2006, 2007, 2008):
    p13, p10 = EX13[vfy], TENK[vfy]
    absent(p10, "cyclical")
    absent(p13, "cyclical")
    qs = [quote(p10, s) for s in TENK_Q[vfy]]
    vs = VSTMT[vfy]
    tot, disc, fees, pre, tax = (snip(p13, vs[k]) for k in ("total", "disc", "fees", "pre", "tax"))
    h = history(vfy)
    bb = BB[vfy][0]
    groups = [["Discount revenue", round(disc[0] / 1000, 3), r1(pct(disc[1], disc[0]))],
              ["Net card fees", round(fees[0] / 1000, 3), r1(pct(fees[1], fees[0]))],
              ["Other revenues net of interest expense", round((tot[0] - disc[0] - fees[0]) / 1000, 3),
               r1(pct(tot[1] - disc[1] - fees[1], tot[0] - disc[0] - fees[0]))]]
    srcs = sorted({h[y]["src"] for y in h}, key=lambda x: int(x[3:]))
    why = (" ".join(f"'{s}'" for s in qs) + f" (FY{vfy} 10-K); DURABLE, risk 2: the 10-K ties results to card spending, credit and the "
           "economy and names competition on merchant pricing, a cycle and a competitive field, but no 10-K of "
           f"FY2006{'' if vfy == 2006 else f'-FY{vfy}'} calls its "
           "own business cyclical (the JPM, SCHW and MMM reading); no theme in taxonomy_eras.json is live for a card issuer and "
           "network on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words stay here (the "
           "PEP obesity rule)")
    norm_txt = ("diluted EPS from continuing operations before accounting changes, each year from the latest filing that reports it, "
                "GAAP: no filing publishes a figure excluding only one-offs on that basis, and no year meets the AAPL FY2002 test or its "
                "mirror (2001's restructuring charges and September 11th costs, $406M after tax in the FY2005 10-K, against $1,337M of "
                "income from continuing operations, the largest); "
                + ("1997-2000 are the consolidated company as first reported (American Express Financial Advisors, later Ameriprise "
                   "Financial, in; the 2000 three-for-one split in every figure), 2001 on from continuing operations (Ameriprise spun "
                   "off on 2005-09-30), a seam as published" if vfy < 2008 else
                   "1999-2000 are the consolidated company as first reported (American Express Financial Advisors, later Ameriprise "
                   "Financial, in), 2001 on from continuing operations (Ameriprise spun off on 2005-09-30), a seam as published"))
    if vfy >= 2007:
        norm_txt += ("; American Express Bank Ltd. is discontinued (sold to Standard Chartered PLC on 2008-02-29) from 2003 in the "
                     "FY2007 10-K" if vfy == 2007 else
                     "; American Express Bank Ltd. and the businesses held for sale are discontinued from 2004 in the FY2008 10-K")
    pre_m = pre[0] / tot[0] * 100
    v = dict(
        published=SRC[S[vfy]]["published"], sources=srcs, fy_label=f"FY{vfy % 100:02d}", kind="DURABLE", why=why,
        eps_normalized={str(y): h[y]["eps"] for y in h}, eps_sources={str(y): h[y]["src"] for y in h}, eps_excluded={},
        eps_first_excluded={},
        revenue_usd_b={str(y): round(h[y]["rev"] / 1000, 3) for y in h}, revenue_sources={str(y): h[y]["src"] for y in h},
        diluted_shares_m={str(y): h[y]["shares"] for y in h}, shares_sources={str(y): h[y]["src"] for y in h},
        margin_signal_name="Pre-tax margin change",
        prev_fy_op_margin=r2(pre_m), prev_fy_op_margin_note=f"FY{vfy % 100:02d} pretax income from continuing operations ${pre[0]:,.0f}M / "
                                                            f"{vs['label'].split(' ', 1)[1]} ${tot[0]:,.0f}M",
        prev_fy_pretax_margin=r2(pre_m), prev_fy_pretax_margin_note=f"FY{vfy % 100:02d} pretax income from continuing operations "
                                                                    f"${pre[0]:,.0f}M / {vs['label'].split(' ', 1)[1]} ${tot[0]:,.0f}M",
        prev_fy_sales_growth=r1(pct(tot[1], tot[0])), prev_fy_billed_b=bb[vfy], prev_fy_billed_growth=r1(pct(bb[vfy - 1], bb[vfy])),
        tax_rate=round(tax[0] / pre[0], 4), tax_note=f"FY{vfy % 100:02d} income tax provision ${tax[0]:,.0f}M on pre-tax ${pre[0]:,.0f}M",
        business_line=BUSINESS[vfy], groups=groups,
        groups_basis=f"FY{vfy % 100:02d} revenues by component (discount revenue, net card fees, the rest of {vs['label'].split(' ', 1)[1]}; "
                     f"FY{vfy % 100:02d} growth)",
        company="American Express Company", exchange="NYSE", pe_window_start="", fiscal_year="year ended December 31,",
        rows=[x for y in sorted({FIVE_SRC for FIVE_SRC in [max(f for f in FV if f <= vfy and yy in FV[f]) for yy in h]})
              for x in FV[y]["rows"]] + [vs[k] for k in ("total", "disc", "fees", "pre", "tax")] + [BILLED[vfy]],
        normalization=norm_txt)
    vintages.append(v)

# ── guides, dividends, the split and the distribution ─────────────────────────────────────────────────────────────────────
pj = path_of(JAN08, "EX-99.1__")
g07 = quote(pj, "For the full year 2007, fully-diluted EPS from continuing operations is expected to be in the range of $3.38 to $3.40, "
                "an increase of approximately 16 percent from 2006.")
g08 = quote(pj, "As a result, the Company expects reported earnings per share for 2008 to increase in the 4 to 6 percent range from 2007 "
                "levels.")
bb08 = quote(pj, "The Company's 2008 business plan currently assumes worldwide billed business growth of approximately 8 to 10 percent "
                 "for the full year.")
lt = quote(pj, "American Express reaffirmed its long-term financial targets of 12 to 15 percent EPS growth, at least 8 percent revenue "
               "growth and return on equity of 33 to 36 percent, on average and over time.")
g08b = quote(P99_3("Q4 2007"), "As a result, the Company expects reported earnings per share (from continuing operations) for 2008 to "
                               "increase in the 4-6% range from 2007 levels")
guides = [
    dict(published=SRC[SJ08]["published"], source=SJ08, fy=2007, kind="eps_range", eps_lo=3.38, eps_hi=3.40,
         note=f"FY2007 EPS from continuing operations $3.38-3.40, a range for the year just ended, published before its Q4 print "
              f"(the UPS pre-announcement rule): '{g07}'"),
    dict(published=SRC[SJ08]["published"], source=SJ08, fy=2008, kind="eps_growth", growth_lo=4.0, growth_hi=6.0,
         note=f"FY2008 reported EPS growth of 4-6% on 2007's, converted on the history's FY2007 EPS (the UPS 'eps_growth' rule); "
              f"billed business growth and the managed U.S. lending write-off rate are components, display only (the XOM production "
              f"and MSFT segment rules), and the long-term targets are words: '{g08}' '{bb08}' '{lt}'"),
    dict(published=prints[2]["published"], source=RS["Q4 2007"], fy=2008, kind="eps_growth", growth_lo=4.0, growth_hi=6.0,
         note=f"FY2008 reported EPS growth of 4-6% restated in the Q4 2007 supplement: '{g08b}'"),
    dict(published=prints[4]["published"], source=RS["Q2 2008"], fy=2008, kind="withdrawn",
         note=prints[4]["note"]),
]
dq = quote(path_of(Q306_10Q, "10-Q__"), "approved a 25 percent increase in the quarterly dividend on the Company's common stock from "
                                         "$0.12 to $0.15 per share")
d18 = quote(P99_3("Q4 2007"), "On 11/19/07 the Company's Board of Directors increased the quarterly dividend by 20%, to $0.18 from $0.15 "
                              "per share.")
dividends = [dict(published=SRC[SQ306]["published"], quarterly=0.15, source=SQ306, note=f"$0.15 a quarter: '{dq}' (Q3 2006 10-Q)"),
             dict(published=prints[2]["published"], quarterly=0.18, source=RS["Q4 2007"],
                  note=f"$0.18 a quarter: '{d18}' (Q4 2007 supplement, the first filing that states it)")]
sp = quote(EX13[2000], "During 2000, the company's shareholders approved an increase in authorized shares to effectuate a three-for-one "
                       "stock split for shareholders of record as of April 25, 2000.")
splits = [dict(effective="2000-05-11", ratio=3, published=SRC[S[2000]]["published"], source=S[2000],
               note=f"'{sp}' (FY2000 10-K); Yahoo's 3:1 split of 2000-05-11; every per-share fact the models use comes from a filing "
                    f"published after it, on the post-split basis, and Yahoo's earlier closes are on that basis too (asserted by the "
                    f"builder), so no fact is restated")]
spin = quote(EX13[2005], "On September 30, 2005, the Company completed the spin-off of Ameriprise Financial, Inc. (Ameriprise), formerly "
                         "known as American Express Financial Corporation, the Company’s financial planning and financial services "
                         "business, with the distribution of Ameriprise common stock to the Company’s shareholders in a tax-free "
                         "transaction for U.S. federal income tax purposes.")
open_px = quote(EX13[2005], "The opening share price on the first trading day subsequent to the spin-off was $50.75.")
distributions = [dict(effective="2005-10-03", yahoo_factor=1.1425, yahoo_ratio=[10000, 8753], published=SRC[S[2005]]["published"],
                      source=S[2005], kind="spin-off", name="Ameriprise",
                      note=f"the spin-off of Ameriprise Financial, Inc.: '{spin}' '{open_px}' (FY2005 10-K); Yahoo books it as a "
                           f"10000:8753 split on 2005-10-03, the first day the stock traded without Ameriprise; it is not a split, so its "
                           f"factor is undone for the days before it and prices stay as traded (the SO, CMCSA, SPGI, OKE and HON "
                           f"'distributions' rule; the window's earlier days with Ameriprise, the SO Mirant reading); per-share facts are "
                           f"not restated: 1997-2000 keep the consolidated company as first reported, 2001 on are from continuing "
                           f"operations, as the latest filing that reports each year prints it")]

out = dict(
    _doc=("Point-in-time fact sheet for AXP retrospectives (retro/build_axp.py), generated by retro/generators/axp/gen_axp.py from "
          "American Express Company's own filings: every raw figure is read from the row it appears in (kept in 'rows'), checked "
          "against its filing, and every growth rate, margin, gap and rule-T value is computed from those figures. Every value carries "
          "a source with its publication date (EDGAR acceptance time, ET; a filing accepted after the 16:00 ET close is dated the next "
          "trading day). Decisions: retro/README.md, 'AXP'."),
    ticker="AXP", sources=SRC, history_vintages=vintages, prints=prints, guides=guides, dividends=dividends, events=[],
    company_names=[], splits=splits, distributions=distributions, listings=[], rule_t=rule_t,
    fiscal_calendar=dict(rule="the calendar year", quote=quote(EX13[2006], "Years Ended December 31, (Millions, except per share amounts) | "
                                                                          "2006 | 2005 | 2004"), source=S[2006]),
    price_basis=("Yahoo's AXP series is the common stock of the registrant (CIK 4962), NYSE: AXP on every date. Yahoo books the 3:1 split "
                 "of 2000-05-11 and the Ameriprise spin-off of 2005-10-03 (as a 10000:8753 split); the builder undoes the spin-off's factor "
                 "for the days before it (prices as traded, the 'distributions' rule) and leaves the split (every per-share fact is on the "
                 "post-split basis), so every price a model prints is the close as traded."))
dst = A.out or os.path.join(REPO, "retro", "facts", "AXP.json")
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(A.checklist or os.path.join(SP, "checklist_axp.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(dst, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings")
for k, v in rule_t.items():
    print(k, v["values"], v["thresholds"])
