#!/usr/bin/env python3
"""Extend retro/facts/AXP.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_axp.py: each raw figure is read from its own labelled row (the row is kept in the fact and written
to the verbatim checklist), every rate, margin and gap is computed, and every quoted sentence is asserted present in its own filing
word for word. Only filings accepted on or before 2026-11-27 are read. The downloads (keep <dir> in the session scratchpad):

    python3 retro/tools/edgar.py index 4962 <dir>
    python3 retro/tools/edgar.py fetch 4962 <dir> --from 2022-01-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A
    python3 -I retro/generators/axp/gen_axp_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/AXP.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_axp_2226.json

--facts-in is the 2008-2021 sheet gen_axp_1821.py writes (default: retro/facts/AXP.json, which must then hold 2008-2021 only).
What the batch reads and decides is in retro/README.md, "AXP 2022-2026".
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
START, CUT = "2022-01-01", "2026-11-27"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AXP")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "AXP.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path_of(acc, prefix):
    """A document of the filing, read by its rows (every document of 2022-2026 is HTML)."""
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
K = {2021: "0000004962-22-000008", 2022: "0000004962-23-000006", 2023: "0000004962-24-000013", 2024: "0000004962-25-000016",
     2025: "0000004962-26-000080"}
REL = {"Q4 2021": "0000004962-22-000004", "Q1 2022": "0000004962-22-000025", "Q2 2022": "0000004962-22-000039",
       "Q3 2022": "0000004962-22-000053", "Q4 2022": "0000004962-23-000004", "Q1 2023": "0000004962-23-000015",
       "Q2 2023": "0000004962-23-000027", "Q3 2023": "0000004962-23-000037", "Q4 2023": "0000004962-24-000008",
       "Q1 2024": "0000004962-24-000029", "Q2 2024": "0000004962-24-000051", "Q3 2024": "0000004962-24-000067",
       "Q4 2024": "0000004962-25-000007", "Q1 2025": "0000004962-25-000034", "Q2 2025": "0000004962-25-000082",
       "Q3 2025": "0000004962-25-000218", "Q4 2025": "0000004962-26-000037", "Q1 2026": "0000004962-26-000188",
       "Q2 2026": "0000004962-26-000318", "Q3 2026": "0000004962-26-000405"}
DIV = {2022: ("0000004962-22-000016", "EX-99.1__"), 2023: ("0000004962-23-000010", "EX-99.1__"),
       2024: ("0000004962-24-000017", "EX-99.1__"), 2025: ("0000004962-25-000022", "EX-99.2__"),
       2026: ("0000004962-26-000112", "EX-99.1__")}
ACCERTIFY = "0000004962-24-000004"      # the Accertify sale agreement (Item 7.01, 2024-01-16): no figure the models read
GBTG = "0000004962-26-000203"           # the GBTG sale (Item 7.01, 2026-05-04): 'not factored into the FY 2026 earnings guidance'
CONSENT = "0000004962-26-000376"        # the consent orders (Item 7.01, 2026-10-08): 'does not impact the full-year 2026 guidance'
PREF = "0000004962-26-000338"           # the Series E preferred shares (Items 3.03, 5.03, 8.01, 2026-08-12): no common share event
for a in list(K.values()) + list(REL.values()) + [d[0] for d in DIV.values()] + [ACCERTIFY, GBTG, CONSENT, PREF]:
    assert START <= FILINGS[a][1][:10] <= CUT, a

TENK = {y: path_of(a, "10-K__") for y, a in K.items()}

ORDER = [("Q4 2021", 93), (2021, 94), ("div2022", 95), ("Q1 2022", 96), ("Q2 2022", 97), ("Q3 2022", 98), ("Q4 2022", 99),
         (2022, 100), ("div2023", 101), ("Q1 2023", 102), ("Q2 2023", 103), ("Q3 2023", 104), ("Q4 2023", 105), (2023, 106),
         ("div2024", 107), ("Q1 2024", 108), ("Q2 2024", 109), ("Q3 2024", 110), ("Q4 2024", 111), (2024, 112), ("div2025", 113),
         ("Q1 2025", 114), ("Q2 2025", 115), ("Q3 2025", 116), ("Q4 2025", 117), (2025, 118), ("div2026", 119), ("Q1 2026", 120),
         ("Q2 2026", 121), ("Q3 2026", 122)]
S, RS, SD = {}, {}, {}
DIV_SUPPORT = {2022: "$0.43 to $0.52", 2023: "$0.52 to $0.60", 2024: "$0.60 to $0.70", 2025: "$0.70 to $0.82", 2026: "$0.82 to $0.95"}
for k, i in ORDER:
    if isinstance(k, int):
        S[k] = source(i, K[k], f"American Express Company FY{k} 10-K (the financial statements in the 10-K itself)", FILINGS[K[k]][4],
                      f"the FY{k} history vintage ({k - 2}-{k} from the consolidated statements of income; Item 6 is reserved), "
                      f"billed business {k - 2}-{k}, Item 1 and Item 1A")
    elif k.startswith("div"):
        y = int(k[3:])
        acc, pre = DIV[y]
        p1 = path_of(acc, pre)
        SD[y] = source(i, acc, f"American Express Company 8-K of {FILINGS[acc][0]} (Item 8.01, press release)",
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
EPS_LAB = ["Net income attributable to common shareholders"]
EXP_LAB = ["Total expenses"]
PROV_LAB = ["Total provisions for credit losses"]
SH_LAB = ["Average common shares outstanding"]
QCOL = re.compile(r"Q[1-4]'\d\d|Q[1-4]’\d\d")


def statement(q):
    """The release's five-quarter statement of income (exhibit 99.2: five quarters, %, the year or year to date beside them)."""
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
    # billed business: from Q4 2021 the table's first row carries the figures ('Billed business (F) | 316.2 | ...')
    tb = [M[i] for i in range(i_dil, len(M)) if M[i].startswith("Billed business") and "|" in M[i]
          and len(numbers(M[i].split("|", 1)[1])) >= 5][0]
    CHECK.setdefault(p99, []).append(tb)
    bb = numbers(tb.split("|", 1)[1])
    assert bb[0] > 200, (q, tb)          # $ billions, not the growth table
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


# ── EPS excluding one-offs, where a Q4 release prints the year's (the ACN rule, as FY2012-FY2019 in the earlier batches) ──────
# FY2024: the Q4 2024 release prints the year without the Q2 2024 gain on the sale of Accertify ($0.66 a share; GAAP $14.01), from its
# own date in every vintage and Q4 print that holds the year. FY2021-FY2023 and FY2025 are GAAP: no filing prints them without a
# listed one-off (the Amex Ventures gains and losses, the GBTG equity book value gains and the Argentine peso devaluation are
# recurring marks or results as the releases describe them, never adjusted).
ADJ = {}
ADJ[2024] = dict(eps=13.35, gaap=(14.01,), src="Q4 2024",
                 rows=[q_in("Q4 2024", "Adjusted Diluted EPS Excluding the Impact of Accertify Gain on Sale | 13.35 | 11.21 | 19%")],
                 why=q_in("Q4 2024", "Adjusted diluted earnings per common share, a non-GAAP measure, excludes the $0.66 per share impact "
                                     "of the gain from the sale of Accertify, Inc. recognized in the second quarter of 2024."),
                 what="the Q2 2024 gain on the sale of Accertify ($0.66 a share; GAAP $14.01)")
ADJ_NOTE = {y: (f"FY{y % 100:02d} ${a['eps']:.2f}, diluted EPS excluding {a['what']} (the {a['src']} release's figure; the ACN "
                f"rule)") for y, a in ADJ.items()}
V20 = old["history_vintages"][-1]
assert V20["fy_label"] == "FY20"
# the earlier batches' figures excluding one-offs, each with its GAAP figures (a 10-K statement that prints the GAAP figure is
# replaced by the company's figure, as the earlier vintages hold it)
OLD_ADJ = {2012: (3.89,), 2013: (4.88,), 2015: (5.05,), 2016: (5.65, 5.61), 2017: (2.97, 2.99), 2018: (7.91,), 2019: (7.99,)}
assert {y: V20["eps_normalized"][str(y)] for y in OLD_ADJ} == {2012: 4.40, 2013: 4.91, 2015: 5.38, 2016: 5.93, 2017: 5.87, 2018: 7.33,
                                                              2019: 8.20}

# the quarters' one-offs and seams as the releases state them, asserted (text only)
ACC_Q2 = q_in("Q2 2024", "Second-quarter earnings per share included a $0.66 gain from the sale of Accertify, which closed during the "
                         "quarter.")
ACC_EXP = q_in("Q2 2024", "offset by lower operating expenses primarily due to the previously-mentioned gain from the sale of Accertify")
GBTG_Q3 = q_in("Q3 2026", "Adjusted net income was $3.2 billion, or $4.68 per share, which excludes the $982 million pre-tax gain ($751 "
                          "million after-tax) from the previously-announced sale of the company's equity interest in Global Business "
                          "Travel Group, Inc. (GBTG), net of the portion of the gain used to fund restructuring related to efficiency "
                          "initiatives.")
NOTES = {
    "Q2 2024": (f"the quarter carries the gain on the sale of Accertify, booked as a reduction of operating expenses, so the expense "
                f"gap and the pre-tax margin change are as published: '{ACC_Q2}' '{ACC_EXP}'"),
    "Q2 2025": "the year-ago quarter carries the Q2 2024 Accertify gain (as published, the expense gap and pre-tax margin mirror it)",
    "Q4 2024": (f"the release prints the year's EPS without the Q2 2024 Accertify gain ($13.35; GAAP $14.01), used as FY2024's EPS "
                f"(the ACN rule): '{ADJ[2024]['rows'][0]}' '{ADJ[2024]['why']}'"),
    "Q3 2026": f"the quarter carries the GBTG gain net of a restructuring charge, GAAP as published (the quarter's EPS is display only): '{GBTG_Q3}'",
}
OUTLOOK_WORDS = {
    "Q3 2022": q_in("Q3 2022", "now expects to be above its original full-year EPS guidance range of $9.25 to $9.65"),
    "Q3 2023": q_in("Q3 2023", "we remain confident in our ability to achieve revenue growth and EPS for the full year consistent with "
                               "the annual guidance we provided at the start of the year"),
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
    assert when in filed and when == "before the open", (q, filed)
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
    p["billed_note"] = (f"billed business ${raw['billed_b']:.1f}B vs ${raw['billed_prior_b']:.1f}B; provisions for credit losses "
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
        if fy in ADJ and ADJ[fy]["src"] == q:
            assert y["eps"][0] in ADJ[fy]["gaap"], (q, y["eps"])
            eps_n, why = ADJ[fy]["eps"], ADJ_NOTE[fy].split(", ", 1)[1]
        prior_eps = y["eps"][1]
        if fy - 1 in ADJ and SRC[RS[ADJ[fy - 1]["src"]]]["published"] <= pub:
            # the year it republishes keeps the company's figure excluding one-offs
            assert prior_eps in ADJ[fy - 1]["gaap"], (q, prior_eps)
            prior_eps = ADJ[fy - 1]["eps"]
        assert fy - 1 not in OLD_ADJ, q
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


# ── history vintages: Item 6 is reserved in the FY2021-FY2025 10-Ks, so each takes three years from its consolidated statement of
#    income; the earlier years are carried from the latest earlier vintage as the sheet holds them (the ten fiscal years to the latest)
def vstmt(fy):
    """The 10-K's consolidated statement of income (3 years): revenues, discount revenue, net card fees, pretax income, tax, diluted
    EPS and diluted shares; the MD&A's billed business row (3 years)."""
    p = TENK[fy]
    L = lines(p)
    i0 = [i for i, x in enumerate(L) if x == "CONSOLIDATED STATEMENTS OF INCOME"][-1]
    yrs = [int(t) for t in re.findall(r"\b20\d\d\b", L[i0 + 1])]
    assert L[i0 + 1].startswith("Year Ended December 31 (Millions, except per share amounts)") and yrs == [fy, fy - 1, fy - 2], (fy, L[i0 + 1])
    got = {}
    for k, labs in (("disc", ["Discount revenue |"]), ("fees", ["Net card fees |"]),
                    ("total", ["Total revenues net of interest expense |"]),
                    ("pre", ["Pretax income |"]), ("tax", ["Income tax provision |"])):
        row = [L[i] for i in range(i0, i0 + 60) if any(L[i].startswith(lab) for lab in labs)][0]
        CHECK.setdefault(p, []).append(row)
        got[k] = (numbers(row.split("|", 1)[1])[:3], row)
    i_eps = [i for i in range(i0, i0 + 60) if L[i].startswith("Earnings per Common Share")][0]
    i_ed = [i for i in range(i_eps, i_eps + 4) if L[i].startswith("Diluted |")][0]
    i_sh = [i for i in range(i_ed, i_ed + 5) if L[i].startswith("Average common shares outstanding")][0]
    i_sd = [i for i in range(i_sh, i_sh + 4) if L[i].startswith("Diluted |")][0]
    for k, i in (("eps", i_ed), ("shares", i_sd)):
        CHECK.setdefault(p, []).append(L[i])
        got[k] = (numbers(L[i].split("|", 1)[1])[:3], L[i])
    tb = [x for x in L if x.startswith("Billed business |")][0]
    CHECK.setdefault(p, []).append(tb)
    bb = numbers(tb.split("|", 1)[1])[:3]
    return got, bb, tb


VS = {fy: vstmt(fy) for fy in K}


def history(vfy, prev):
    """The ten fiscal years to vfy: the three statement years from the FY{vfy} 10-K, the years before from the previous vintage."""
    st = VS[vfy][0]
    out = {}
    for y in range(vfy - 9, vfy + 1):
        if y > vfy - 3:
            j = vfy - y
            out[y] = dict(eps=st["eps"][0][j], rev=st["total"][0][j], shares=st["shares"][0][j], src=S[vfy], rsrc=S[vfy], ssrc=S[vfy])
        else:
            out[y] = dict(eps=prev["eps_normalized"][str(y)], rev=prev["revenue_usd_b"][str(y)] * 1000,
                          shares=prev["diluted_shares_m"][str(y)], src=prev["eps_sources"][str(y)],
                          rsrc=prev["revenue_sources"][str(y)], ssrc=prev["shares_sources"][str(y)], carried=True)
    return out


TENK_Q, THEME_WORDS, CRYPTO_Q = {}, {}, {}
OPENING = {2021: "American Express is a globally integrated payments company that provides our customers with access to products, "
                 "insights and experiences that enrich lives and build business success.",
           2022: "American Express is a globally integrated payments company, providing customers with access to products, insights and "
                 "experiences that enrich lives and build business success.",
           2023: "American Express is a globally integrated payments company, providing customers with access to products, insights and "
                 "experiences that enrich lives and build business success.",
           2024: "American Express is a globally integrated payments company with card-issuing, merchant-acquiring and card network "
                 "businesses that offer products and services to a broad range of customers, including consumers, small businesses, "
                 "mid-sized companies and large corporations around the world.",
           2025: "American Express is a global payments and premium lifestyle brand powered by technology."}
AI_Q = {2021: "Our use of artificial intelligence and machine learning is subject to risks related to flaws in our algorithms and datasets "
              "that may be insufficient or contain biased information.",
        2022: "Our use of artificial intelligence and machine learning is subject to risks related to flaws in our algorithms and datasets "
              "that may be insufficient or contain biased information.",
        2023: "The use of artificial intelligence and machine learning technologies, including generative artificial intelligence, has "
              "increased rapidly with increasing complexity and changes in the nature of the technology.",
        2024: "The integration of new or evolving technologies, such as generative artificial intelligence, has the potential to create "
              "new or better competitor products, alter the competitive environment and disintermediate our relationship with customers.",
        2025: "The competitive value of our data and demand for our products and services may also be diminished as traditional and "
              "non-traditional competitors use other, new data sources and technologies, including generative AI, to derive similar "
              "insights and by certain regulations."}
CLIMATE_Q = {y: ("Climate change may exacerbate certain of these threats, including the frequency and severity of weather-related events."
                 if y <= 2023 else
                 "Climate-related risks may exacerbate certain of these threats, including the frequency and severity of weather-related "
                 "events.") for y in K}
for fy in K:
    t = TENK[fy]
    absent_word(t, "cyclical")               # the 10-Ks' 'countercyclical' is the capital buffer, another word
    for w in ("greenhouse", "offshore", "offshoring", "electric vehicles?", "crypto\\w*", "obesity", "GLP-1", "oil and gas"):
        absent_word(t, w)
    econ = heading(t, "Macroeconomic conditions are a major driver" if fy == 2025 else "Business and economic conditions are a major driver")
    comp = heading(t, "We face continued intense competitive pressure that may")
    partner = heading(t, "We face intense competition for partner relationships")
    TENK_Q[fy] = [quote(t, OPENING[fy]), econ, comp, partner]
    m = re.search(r"digital currencies[^.;]*?blockchain and similar distributed ledger technologies", full(t))
    assert m, fy
    CRYPTO_Q[fy] = quote(t, m.group(0))
    cl = re.search(r"\(including with respect to mobile technologies, tokenization, big data[^)]*cloud[^)]*\)", full(t))
    assert cl, fy
    ai = quote(t, AI_Q[fy])
    tw = {"OFFSHORE": f"the FY{fy} 10-K names no offshore delivery",
          "CLOUD": (f"the FY{fy} 10-K's cloud is a technology of the third parties that process card transactions "
                    f"('{quote(t, cl.group(0))}')" + (", and its own systems' data storage and providers" if fy == 2025 else "")
                    + ", not a business it displaces"),
          "EV": f"the FY{fy} 10-K names no electric vehicle",
          "GENAI": (f"the FY{fy} 10-K names artificial intelligence as a technology it uses and that competitors may use ('{ai}'), "
                    "not a product that substitutes for card payments"),
          "GLP1": f"the FY{fy} 10-K names no GLP-1 drug or obesity treatment",
          "ENERGY_TRANSITION": (f"the FY{fy} 10-K names no greenhouse gas, oil and gas or reserves; its climate is a physical risk to "
                                f"operations ('{quote(t, CLIMATE_Q[fy])}')")}
    if fy == 2021:
        ec = quote(t, "an increased shift to e-commerce and demand for contactless payments")
        st = quote(t, "such as wireless telephone services, streaming services, business essentials and food delivery")
        assert count_word(t, "e-commerce") == 1 and count_word(t, "streaming") == 1
        tw["ECOMMERCE"] = f"the FY{fy} 10-K's one e-commerce is a shift in how card members pay ('{ec}'), not a retailer's"
        tw["STREAMING"] = f"the FY{fy} 10-K's one streaming is a rewards category ('{st}'), not a network it owns"
    elif fy == 2025:
        ec = quote(t, "the use of stablecoins, which can be used for payments in a number of settings, including in e-commerce and "
                      "cross-border and B2B payments, has grown")
        assert count_word(t, "e-commerce") == 1
        absent_word(t, "streaming")
        tw["ECOMMERCE"] = f"the FY{fy} 10-K's one e-commerce is a setting for payments ('{ec}'), not a retailer's"
        tw["STREAMING"] = f"the FY{fy} 10-K names no streaming"
    else:
        absent_word(t, "e-commerce")
        absent_word(t, "streaming")
        tw["ECOMMERCE"] = f"the FY{fy} 10-K names no e-commerce"
        tw["STREAMING"] = f"the FY{fy} 10-K names no streaming"
    THEME_WORDS[fy] = tw
# the FY2025 10-K's technology investment sentence names digital currencies and blockchain among the areas it invests in (no crypto
# product of its own: no 'crypto' word, asserted above), and its stablecoin sentences describe competitors and regulation (text only)
quote(TENK[2025], "open banking and alternative payment and financing mechanisms (including related to digital currencies and blockchain "
                  "technologies)")
STABLE = quote(TENK[2025], "the use of stablecoins, which can be used for payments in a number of settings, including in e-commerce and "
                           "cross-border and B2B payments, has grown")

BUSINESS = {2021: ("credit and charge cards, a card network and merchant services; a bank holding company (Global Consumer Services "
                   "Group, Global Commercial Services, Global Merchant and Network Services)")}
for y in (2022, 2023, 2024, 2025):
    BUSINESS[y] = ("credit and charge cards, a card network and merchant services; a bank holding company (U.S. Consumer Services, "
                   "Commercial Services, International Card Services, Global Merchant and Network Services)")
    quote(TENK[y], "four reportable operating segments: U.S. Consumer Services (USCS), Commercial Services (CS), International Card "
                   "Services (ICS) and Global Merchant and Network Services (GMNS)")
quote(TENK[2021], "three reportable operating segments: Global Consumer Services Group (GCSG), Global Commercial Services (GCS) and "
                  "Global Merchant and Network Services (GMNS).")

vintages = []
prev = V20
for vfy in K:
    qs = TENK_Q[vfy]
    st, bb, tb = VS[vfy]
    tot, disc, fees, pre, tax = (st[k][0] for k in ("total", "disc", "fees", "pre", "tax"))
    h = history(vfy, prev)
    vpub = SRC[S[vfy]]["published"]
    eps_src = {y: h[y]["src"] for y in h}
    eps = {y: h[y]["eps"] for y in h}
    for y, gaap in OLD_ADJ.items():         # the earlier batches' figures excluding one-offs, where a statement prints the GAAP figure
        if y in eps and not h[y].get("carried"):
            assert eps[y] in gaap, (vfy, y, eps[y])
            eps[y], eps_src[y] = V20["eps_normalized"][str(y)], V20["eps_sources"][str(y)]
    for y, a in ADJ.items():                # this batch's, from the release that first prints each
        if y in eps and not h[y].get("carried") and SRC[RS[a["src"]]]["published"] <= vpub:
            assert eps[y] in a["gaap"], (vfy, y, eps[y])
            eps[y], eps_src[y] = a["eps"], RS[a["src"]]
    # the carried years agree with the statements where both report them (no restatement in the range), asserted
    for y in h:
        if not h[y].get("carried") and str(y) in prev["eps_normalized"]:
            assert abs(prev["revenue_usd_b"][str(y)] * 1000 - h[y]["rev"]) < 0.6, (vfy, y, "revenue restated")
            assert prev["diluted_shares_m"][str(y)] == h[y]["shares"], (vfy, y, "shares restated")
            assert prev["eps_normalized"][str(y)] == eps[y], (vfy, y, "EPS restated", prev["eps_normalized"][str(y)], eps[y])
    groups = [["Discount revenue", round(disc[0] / 1000, 3), r1(pct(disc[1], disc[0]))],
              ["Net card fees", round(fees[0] / 1000, 3), r1(pct(fees[1], fees[0]))],
              ["Other revenues net of interest expense", round((tot[0] - disc[0] - fees[0]) / 1000, 3),
               r1(pct(tot[1] - disc[1] - fees[1], tot[0] - disc[0] - fees[0]))]]
    srcs = sorted({eps_src[y] for y in h} | {h[y]["rsrc"] for y in h} | {S[vfy]}, key=lambda x: int(x[3:]))
    why = (" ".join(f"'{s}'" for s in qs) + f" (FY{vfy} 10-K); DURABLE, risk 2: the 10-K ties results to the economy and names "
           "competition on merchant pricing and for partners, a cycle and a competitive field, but no 10-K of FY2006-FY" + str(vfy) +
           " calls its own business cyclical (its 'countercyclical' is the capital buffer); no theme in taxonomy_eras.json is live for "
           "a card issuer and network on these dates (OFFSHORE is scoped to IT services), so the watch list is empty and these words "
           "stay here (the PEP obesity rule)")
    lo = vfy - 9
    adj_here = [y for y, a in ADJ.items() if y in h and SRC[RS[a["src"]]]["published"] <= vpub]
    adj_txt = "; ".join(ADJ_NOTE[y] for y in sorted(adj_here))
    old_txt = ", ".join(f"FY{y % 100:02d} ${V20['eps_normalized'][str(y)]:.2f}" for y in sorted(OLD_ADJ) if y in h)
    norm_txt = ("diluted EPS from continuing operations before accounting changes, each year from the latest filing that reports it, "
                "GAAP where no filing publishes a figure excluding only one-offs on that basis; no year meets the AAPL FY2002 test or "
                f"its mirror; Item 6 is reserved, so {vfy - 2}-{vfy} come from the FY{vfy} 10-K's statement of income and {lo}-"
                f"{vfy - 3} from the FY{vfy - 1} vintage as the sheet holds it (no restatement)"
                + (f"; {old_txt} are the Q4 releases' figures excluding their listed one-offs (the earlier batches), in every vintage "
                   "that holds the year" if old_txt else "")
                + (f"; {adj_txt}, in every vintage from that release that holds the year" if adj_txt else ""))
    pre_m = pre[0] / tot[0] * 100
    v = dict(
        published=vpub, sources=srcs, fy_label=f"FY{vfy % 100:02d}", kind="DURABLE", why=why,
        eps_normalized={str(y): eps[y] for y in h}, eps_sources={str(y): eps_src[y] for y in h}, eps_excluded={},
        eps_first_excluded={},
        revenue_usd_b={str(y): round(h[y]["rev"] / 1000, 3) for y in h},
        revenue_sources={str(y): h[y]["rsrc"] for y in h},
        diluted_shares_m={str(y): h[y]["shares"] for y in h}, shares_sources={str(y): h[y]["ssrc"] for y in h},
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
        rows=[st[k][1] for k in ("total", "disc", "fees", "pre", "tax", "eps", "shares")] + [tb],
        normalization=norm_txt, theme_words=THEME_WORDS[vfy], crypto_quote=CRYPTO_Q[vfy],
        carried_from=prev["fy_label"], statement_years=[vfy - 2, vfy - 1, vfy])
    vintages.append(v)
    prev = v

# ── guides: the EPS ranges as published (where a release gives a GAAP range beside one excluding a listed one-off, the latter, the
#    basis of the history's year: the 2016 and 2019 'basis' reading); 'above' a range is a bound and 'consistent with' words (no
#    field); the fiscal-year revenue growth ranges and points feed BASE (method r2); no withdrawal in the range ──────────────────
GUIDES = [   # (release, fy, lo, hi, quote, extra)
    ("Q4 2021", 2022, 9.25, 9.65, "we expect to generate elevated levels of revenue growth in 2022 in the range of 18 to 20 percent and "
                                  "earnings per share of $9.25 to $9.65.", None),
    ("Q1 2022", 2022, 9.25, 9.65, "we are reaffirming our full-year guidance of 18 to 20 percent revenue growth and earnings per share "
                                  "between $9.25 and $9.65.", None),
    ("Q2 2022", 2022, 9.25, 9.65, "the company is maintaining its full-year EPS guidance range of $9.25 to $9.65.", None),
    ("Q4 2022", 2023, 11.00, 11.40, "we expect 2023 revenue growth of 15 percent to 17 percent and earnings per share of $11.00 to $11.40.",
     None),
    ("Q1 2023", 2023, 11.00, 11.40, "for revenue growth of 15 percent to 17 percent and earnings per share of $11.00 to $11.40", None),
    ("Q2 2023", 2023, 11.00, 11.40, "we are reaffirming the full-year 2023 guidance we provided in January for revenue growth of 15 percent "
                                    "to 17 percent and EPS of $11.00 to $11.40.", None),
    ("Q4 2023", 2024, 12.65, 13.15, "we are providing full-year 2024 guidance for revenue growth of 9 percent to 11 percent and EPS of "
                                    "$12.65 to $13.15.", None),
    ("Q1 2024", 2024, 12.65, 13.15, "we continue to expect full-year 2024 revenue growth of 9 percent to 11 percent and EPS of $12.65 to "
                                    "$13.15.", None),
    ("Q2 2024", 2024, 13.30, 13.80, "full-year EPS guidance to $13.30 - $13.80 from $12.65 - $13.15 previously.",
     "the only range given, with the Q2 2024 Accertify gain in, used as published: 'we have made the decision to drop the entire gain "
     "to the bottom line'"),
    ("Q3 2024", 2024, 13.75, 14.05, "we are raising our full-year EPS guidance to $13.75 - $14.05, up from $13.30 - $13.80 previously.",
     "the only range given, with the Q2 2024 Accertify gain in, used as published"),
    ("Q4 2024", 2025, 15.00, 15.50, "For the full year 2025, we expect revenue growth of between 8 to 10 percent and EPS in the range of "
                                    "$15.00 to $15.50", None),
    ("Q1 2025", 2025, 15.00, 15.50, "we are maintaining our full-year guidance for revenue growth of 8 to 10 percent and EPS of $15.00 to "
                                    "$15.50", None),
    ("Q2 2025", 2025, 15.00, 15.50, "we are reaffirming our full-year guidance for revenue growth of 8 to 10 percent and EPS of $15.00 to "
                                    "$15.50.", None),
    ("Q3 2025", 2025, 15.20, 15.50, "we are raising our full-year guidance to revenue growth of 9 to 10 percent and EPS of $15.20 to "
                                    "$15.50.", None),
    ("Q4 2025", 2026, 17.30, 17.90, "For the full year 2026, we expect revenue growth of 9 to 10 percent and EPS in the range of $17.30 to "
                                    "$17.90", None),
    ("Q1 2026", 2026, 17.30, 17.90, "we’re reaffirming our full-year 2026 guidance for 9 to 10 percent revenue growth and EPS of $17.30 to "
                                    "$17.90", None),
    ("Q2 2026", 2026, 17.30, 17.90, "We continue to expect full-year EPS of $17.30 to $17.90.", None),
    ("Q3 2026", 2026, 17.60, 17.90, "we are raising our full-year EPS guidance to between $18.30 and $18.60 ($17.60-$17.90 adjusted)",
     "excluding the GBTG gain net of a restructuring charge; the GAAP range ($18.30-18.60) is shown, not used: 'The company’s adjusted "
     "EPS outlook, a non-GAAP measure, excludes the impact of the gain from the sale of the company's equity investment in GBTG, net of a "
     "restructuring charge.'"),
]
guides = []
for q, gfy, lo, hi, s, extra in GUIDES:
    s = q_in(q, s)
    note = f"FY{gfy} EPS ${lo:.2f}-{hi:.2f}: '{s}'"
    if extra:
        for t in re.findall(r"'([^']+)'", extra):
            q_in(q, t)
        note += f" ({extra})"
    g = dict(published=SRC[RS[q]]["published"], source=RS[q], fy=gfy, kind="eps_range", eps_lo=lo, eps_hi=hi, note=note)
    if q == "Q3 2026":
        g["basis"] = "excluding the GBTG gain net of a restructuring charge, as the release gives it beside the GAAP range"
    guides.append(g)
REV_GUIDES = [   # (release, fy, lo, hi, quote): fiscal-year revenue growth as stated (no basis named: as reported)
    ("Q4 2021", 2022, 18, 20, "we expect to generate elevated levels of revenue growth in 2022 in the range of 18 to 20 percent"),
    ("Q1 2022", 2022, 18, 20, "we are reaffirming our full-year guidance of 18 to 20 percent revenue growth"),
    ("Q2 2022", 2022, 23, 25, "the company is raising its full-year revenue growth guidance from a range of 18% to 20% to a range of 23% to "
                              "25%"),
    ("Q3 2022", 2022, 23, 25, "it continues to expect full year revenue growth of 23% to 25%"),
    ("Q4 2022", 2023, 15, 17, "we expect 2023 revenue growth of 15 percent to 17 percent"),
    ("Q1 2023", 2023, 15, 17, "for revenue growth of 15 percent to 17 percent"),
    ("Q2 2023", 2023, 15, 17, "we are reaffirming the full-year 2023 guidance we provided in January for revenue growth of 15 percent to 17 "
                              "percent"),
    ("Q4 2023", 2024, 9, 11, "we are providing full-year 2024 guidance for revenue growth of 9 percent to 11 percent"),
    ("Q1 2024", 2024, 9, 11, "we continue to expect full-year 2024 revenue growth of 9 percent to 11 percent"),
    ("Q2 2024", 2024, 9, 11, "We continue to expect revenue growth in line with the guidance range of 9 percent to 11 percent that we set at "
                             "the beginning of the year."),
    ("Q3 2024", 2024, 9, 9, "We continue to expect full-year revenue growth that is within the annual guidance range we provided in the "
                            "beginning of the year, at around 9 percent."),
    ("Q4 2024", 2025, 8, 10, "we expect revenue growth of between 8 to 10 percent"),
    ("Q1 2025", 2025, 8, 10, "we are maintaining our full-year guidance for revenue growth of 8 to 10 percent"),
    ("Q2 2025", 2025, 8, 10, "we are reaffirming our full-year guidance for revenue growth of 8 to 10 percent"),
    ("Q3 2025", 2025, 9, 10, "we are raising our full-year guidance to revenue growth of 9 to 10 percent"),
    ("Q4 2025", 2026, 9, 10, "For the full year 2026, we expect revenue growth of 9 to 10 percent"),
    ("Q1 2026", 2026, 9, 10, "we’re reaffirming our full-year 2026 guidance for 9 to 10 percent revenue growth"),
    ("Q2 2026", 2026, 10, 10, "we are raising our full-year revenue growth guidance to 10 percent"),
]
for q, per, lo, hi, s in REV_GUIDES:
    s = q_in(q, s)
    rng = f"{lo}%" if lo == hi else f"{lo}-{hi}%"
    guides.append(dict(published=SRC[RS[q]]["published"], source=RS[q], kind="rev_growth", fy=per, rev_lo=lo, rev_hi=hi,
                       basis="as reported" if lo != hi else "as reported, a point",
                       note=f"FY{per} revenue growth {rng} (as stated: no basis named, read as reported" +
                            (", a point (the WM 'approximately' rule)" if lo == hi else "") + f"): '{s}'"))
# the Q3 2026 release's 'on track to deliver another year of 10 percent revenue growth' restates the Q2 2026 point (asserted)
q_in("Q3 2026", "we're on track to deliver another year of 10 percent revenue growth")
# the Item 7.01 8-Ks that name the guidance change no figure (asserted, text only)
quote(path_of(GBTG, "8-K__"), "This gain was not factored into the FY 2026 earnings guidance the company previously provided.")
quote(path_of(CONSENT, "8-K__"), "A portion of the civil money penalty was reserved for in prior periods and it does not impact the "
                                 "full-year 2026 guidance the Company previously provided.")
quote(path_of(ACCERTIFY, "8-K__"), "The transaction is subject to customary closing conditions and is expected to close in the second "
                                   "quarter of 2024.")
quote(path_of(PREF, "8-K__"), "issued 1,600 shares of 6.450% Fixed Rate Reset Noncumulative Preferred Shares, Series E")

# ── dividends: each from the 8-K that states it as declared; the Q4 releases' 'plans to increase' are intentions ─────────────────
DQ = {2022: ("The dividend was raised to $0.52 per common share, from $0.43 cents, payable on May 10, 2022, to shareholders of record on "
             "April 8, 2022.", 0.52),
      2023: ("The dividend was raised to $0.60 per common share, from $0.52, payable on May 10, 2023, to shareholders of record on April "
             "7, 2023.", 0.60),
      2024: ("The dividend was raised to $0.70 per common share, from $0.60, payable on May 10, 2024, to shareholders of record on April "
             "5, 2024.", 0.70),
      2025: ("The dividend was raised to $0.82 per common share, from $0.70, payable on May 9, 2025, to shareholders of record on April "
             "4, 2025.", 0.82),
      2026: ("The dividend was raised to $0.95 per common share, from $0.82, payable on May 8, 2026, to shareholders of record on April "
             "3, 2026.", 0.95)}
INTENT = {2022: ("Q4 2021", "The company also plans to increase the regular quarterly dividend on its common shares outstanding by "
                            "approximately 20 percent, from 43 cents to 52 cents per share beginning with the first quarter 2022, subject "
                            "to approval by the company's board of directors."),
          2024: ("Q4 2023", "The company plans to increase the regular quarterly dividend on its common shares outstanding by 17 percent, "
                            "from $0.60 to $0.70 per share, beginning with the first quarter 2024 dividend declaration."),
          2026: ("Q4 2025", "The company plans to increase the regular quarterly dividend on its common shares outstanding by "
                            "approximately 16 percent, from $0.82 to $0.95 per share, beginning with the first-quarter 2026 dividend "
                            "declaration.")}
for y, (q, s) in INTENT.items():
    q_in(q, s)
dividends = []
for y, (s, qv) in DQ.items():
    acc, pre = DIV[y]
    s = quote(path_of(acc, pre), s)
    tail = f"; the {INTENT[y][0]} release's plan is an intention" if y in INTENT else ""
    dividends.append(dict(published=SRC[SD[y]]["published"], quarterly=qv, source=SD[y],
                          note=f"${qv:.2f} a quarter: '{s}' (8-K of {FILINGS[acc][0]}, the first filing that states it as declared"
                               f"{tail})"))

f["sources"].update(SRC)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][3:])))
f["history_vintages"] += vintages
f["prints"] += prints
f["guides"] += guides
f["dividends"] += dividends
f["_doc"] = old["_doc"].replace("Decisions: retro/README.md, 'AXP', 'AXP 2010-2013', 'AXP 2014-2017' and 'AXP 2018-2021' (the 2010-2013 "
                                "facts from gen_axp_1013.py, the 2014-2017 facts from gen_axp_1417.py, the 2018-2021 facts from "
                                "gen_axp_1821.py).",
                                "Decisions: retro/README.md, 'AXP', 'AXP 2010-2013', 'AXP 2014-2017', 'AXP 2018-2021' and 'AXP 2022-2026' "
                                "(the 2010-2013 facts from gen_axp_1013.py, the 2014-2017 facts from gen_axp_1417.py, the 2018-2021 facts "
                                "from gen_axp_1821.py, the 2022-2026 facts from gen_axp_2226.py).")
assert f["_doc"] != old["_doc"]
# every 2008-2021 fact is unchanged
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
with open(A.checklist or os.path.join(SP, "checklist_axp_2226.json"), "w", encoding="utf-8") as fh:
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
