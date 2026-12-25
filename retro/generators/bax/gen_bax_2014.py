#!/usr/bin/env python3
"""Extend retro/facts/BAX.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_bax.py and gen_bax_2010.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence,
of its own filing; the row or sentence goes to the verbatim checklist; every rate, margin and change is computed. Downloads (outside the repo):

    python3 retro/tools/edgar.py index 10456 <dir>
    python3 retro/tools/edgar.py fetch 10456 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A

    python3 -I retro/generators/bax/gen_bax_2014.py <dir> [--check]    # -> retro/facts/BAX.json, <dir>/checklist_bax_2014.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_bax_2014.json

The script loads the sheet on disk, drops everything published after 2013-12-31 and requires the rest to be the sheet of gen_bax_2010.py, by
its digest. --check compares instead of writing. What the range reads and decides is in retro/README.md, "BAX 2014-2017".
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
_ap.add_argument("filings")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, CIK = "2013-12-31", "2017-12-31", 10456
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("BAX")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
OUT = os.path.join(REPO, "retro", "facts", "BAX.json")
BASE_SHA = "53d618a8702b6c43313854635731ea96b08864c24196f1befcf35e3c1c127cf5"      # the 2008-2013 sheet of gen_bax_2010.py, without its _doc
NEW = ("distributions", "separation")                      # lists this range adds to the sheet


# ── the 2008-2013 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    for k in NEW:
        b.pop(k, None)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events"):
        b[k] = [x for x in b[k] if x["published"] <= START]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, ("the 2008-2013 facts differ from gen_bax_2010.py's sheet", digest(BASE))


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat + "*.rows.txt"))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:200])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[,$%\s)]", "", t)
    return 0.0 if t in ("—", "–", "") else -float(t[1:]) if t.startswith("(") else float(t)


NUMCELL = re.compile(r"\(?\$?\s*\(?[\d,]*\.?\d+\s*\)?|\$?\s*—")
PCTCELL = re.compile(r"\(?\d+%\)?")


def row(p, label, start=0, want=None):
    """The first row at or after line `start` whose first cell matches `label` and whose amounts pass `want`: (amounts, whole percentages,
    the row's text, its line). Footnote marks and N/M cells are dropped."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cs = [c.strip() for c in lines[k].split("|")]
        if len(cs) > 2 and re.fullmatch(label, cs[0]):
            amt = [num(c) for c in cs[1:] if NUMCELL.fullmatch(c)]
            pc = [num(c) for c in cs[1:] if PCTCELL.fullmatch(c)]
            if len(amt) >= 2 and (not want or want(amt)):
                CHECK.setdefault(p, []).append(lines[k].strip())
                return amt, pc, re.sub(r"\s+", " ", lines[k].strip()), k
    raise AssertionError((p, label, start))


def pub(acc):
    """The date a filing counts from: EDGAR's acceptance time in ET; at or after 16:00, the next trading day."""
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert START < day <= CUT, (acc, day)
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Baxter International Inc. {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"
pub_of = lambda sid: (SOURCES.get(sid) or BASE["sources"][sid])["published"]

# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
YEARS = (2013, 2014, 2015, 2016)
TK = {2013: "0001193125-14-061654", 2014: "0001193125-15-065871", 2015: "0001193125-16-479471", 2016: "0001564590-17-002240"}
SID = {y: f"BX{y - 1961}" for y in YEARS}
D = {}
for y in YEARS:
    D[y] = path(TK[y], "10-K__")
    src(SID[y], TK[y], f"FY{y} 10-K", f"history vintage fiscal {y}: net sales, cost, shares, EPS from continuing operations, segments, cash flows, dividend")
REL = {"Q4 FY13": "0001193125-14-017961", "Q1 FY14": "0001193125-14-146663", "Q2 FY14": "0001193125-14-271013", "Q3 FY14": "0001193125-14-373192",
       "Q4 FY14": "0001193125-15-024457", "Q1 FY15": "0001193125-15-142864", "Q2 FY15": "0001193125-15-268288", "Q3 FY15": "0001193125-15-353956",
       "Q4 FY15": "0001193125-16-446759", "Q1 FY16": "0001193125-16-555071", "Q2 FY16": "0001193125-16-657254", "Q3 FY16": "0001193125-16-745714",
       "Q4 FY16": "0001193125-17-026594", "Q1 FY17": "0001193125-17-137953", "Q2 FY17": "0001193125-17-235668", "Q3 FY17": "0001193125-17-318463"}
RS, RP = {}, {}
QS = list(REL)
for i, (q, acc) in enumerate(REL.items(), 56):
    RP[q] = path(acc, "EX-99")
    RS[q] = src(f"BX{i}", acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99",
                f"{q} print: net sales, cost, growth at constant currency, diluted EPS" + (", BioScience sales" if i < 63 else "") +
                "; the guides for the next quarter and, where given, the year")
EIGHT = {"BX72": ("0001193125-14-117497", "8-K (Item 8.01): plan to form two companies, exhibit 99.1", "the planned separation; the business that keeps the name"),
         "BX73": ("0001193125-15-218774", "8-K (Items 5.02 and 8.01): the distribution approved", "ratio, record date and day of the distribution"),
         "BX74": ("0001193125-15-246136", "8-K (Items 2.01 and 9.01): the distribution completed", "completion; fiscal 2013 net sales without the business (pro forma statements)"),
         "BX75": ("0001193125-15-353939", "8-K (Item 7.01): 2014 and 2015 adjusted for discontinued operations, exhibit 99.1", "fiscal 2014 without the biopharmaceuticals business")}
for sid, (acc, title, why) in EIGHT.items():
    src(sid, acc, title, why)
PLAN, APPR, DONE, RECAST = path(EIGHT["BX72"][0], "EX-99"), path(EIGHT["BX73"][0], "8-K__"), path(EIGHT["BX74"][0], "8-K__"), path(EIGHT["BX75"][0], "EX-99")
PROFORMA = path(EIGHT["BX74"][0], "EX-99")
TQ = {"Q1 FY14": ("0001193125-14-172755", None), "Q2 FY14": ("0001193125-14-287112", "BX76"), "Q3 FY14": ("0001193125-14-387400", None),
      "Q1 FY15": ("0001193125-15-174880", None), "Q2 FY15": ("0001193125-15-283204", None), "Q3 FY15": ("0001193125-15-370979", "BX77"),
      "Q1 FY16": ("0001193125-16-582011", None), "Q2 FY16": ("0001193125-16-671951", "BX78"), "Q3 FY16": ("0001193125-16-761818", None),
      "Q1 FY17": ("0001564590-17-008816", None), "Q2 FY17": ("0001564590-17-016031", "BX79"), "Q3 FY17": ("0001564590-17-021241", None)}
QP = {q: path(acc, "10-Q__") for q, (acc, _) in TQ.items()}
for q, (acc, sid) in TQ.items():
    if sid:
        src(sid, acc, f"10-Q of {q}", "the quarterly dividend rate")
GONE = "the biopharmaceuticals business"                   # the business distributed on 2015-07-01, in the company's words


def cont(p, k, want=None):
    """Diluted EPS from continuing operations: the first 'Diluted' row under its heading (the only EPS row before the vaccines were sold)."""
    lines = text(p)[1]
    h = next((j for j in range(k, min(k + 45, len(lines))) if re.match(r"(?i)income from continuing operations per (diluted )?common share", lines[j])), None)
    return row(p, "Diluted", h) if h is not None else row(p, "DILUTED EPS|Diluted", k)


# ── the 10-Ks' five-year tables and statements ───────────────────────────────────────────────────────────────────────────────
five, IS = {}, {}
for y in YEARS:
    k0 = next(k for k, l in enumerate(text(D[y])[1]) if l.startswith("Operating Results |"))
    v, e = row(D[y], "Operating Results", k0)[0], cont(D[y], k0)[0]
    assert len(v) == len(e) == 5, (y, v, e)
    five[y] = {y - k: {"sales": a, "eps": b} for k, (a, b) in enumerate(zip(v, e))}
    c, _, _, kc = row(D[y], "Cost of sales", k0, lambda a: len(a) == 3)
    s, _, _, ks = row(D[y], "Net sales", kc - 1)
    assert ks == kc - 1, y
    pt = row(D[y], "Income (from continuing operations )?before income taxes", kc)[0]
    tx = row(D[y], r"Income tax (\(benefit\) )?expense", kc)[0]
    sh = row(D[y], "Diluted", kc, lambda a: a[0] > 250)[0]
    IS[y] = {y - k: {"sales": s[k], "cost": c[k], "sh": sh[k], "pretax": pt[k], "tax": tx[k]} for k in range(3)}
    assert s == v[:3], (y, s, v)
b12 = BASE["history_vintages"][-1]
assert five[2013][2012] == {"sales": b12["revenue_usd_b"]["2012"] * 1000, "eps": b12["eps_reported"]["2012"]}
assert [five[2015][y] for y in (2015, 2014, 2013, 2012)] == [five[2016][y] for y in (2015, 2014, 2013, 2012)]
incc = {}
for y in (2014, 2015, 2016):                               # income from continuing operations, three years each
    a = row(D[y], "Income from continuing operations", next(k for k, l in enumerate(text(D[y])[1]) if l.startswith("Cost of sales |")))[0]
    incc.update({(y, y - k): a[k] for k in range(3)})
quote(D[2014], "Income from continuing operations was $1.9 billion in 2014, $2.0 billion in 2013, and $2.3 billion in 2012.")

# ── the one-off tests (the AAPL FY2002 test and its mirror), on each year's own filing ───────────────────────────────────────
# The FY2015 10-K lists the special items of 2013-2015 for the business that stayed: after tax, and without the amortization in full
k1 = next(k for k, l in enumerate(text(D[2015])[1]) if l.startswith("years ended December 31 (in millions) | 2015 | 2014 | 2013"))
am = row(D[2015], "Intangible asset amortization expense", k1)[0]
tot, k = [], k1
for _ in range(5):
    a, _, _, k = row(D[2015], "Total Special Items", k + 1)
    tot.append(a)
spec = [sum(abs(t[j]) for t in tot[:4]) - abs(tot[4][j]) for j in range(3)]
spec = [round(x) for x in spec]      # gross margin, M&A, R&D, other expense, less tax
quote(D[2015], "Income from continuing operations in 2015 included special items which resulted in a net reduction to income from continuing operations by $362 million")
quote(D[2015], "Income from continuing operations in 2014 included special items which resulted in a net reduction to income from continuing operations by $245 million")
assert spec == [362, 245, 510] and [abs(x) for x in am] == [158, 168, 113], (spec, am)
low = {2015 - j: round(spec[j] - abs(am[j])) for j in range(3)}   # the least the other items can come to: all the amortization taken off, no tax on it
assert low[2013] == 397 > incc[2015, 2013] == 315 and spec[1] < incc[2015, 2014] and spec[0] < incc[2015, 2015]
quote(D[2015], "$106 million for business optimization, $15 million primarily related to business development, and $170 million primarily related to pension settlement charges")
quote(D[2015], "$156 million for business optimization, $36 million related to litigation and certain historical rebate and discount adjustments and $103 million primarily")
assert (106 + 15 + 170) < five[2015][2012]["eps"] * IS[2014][2012]["sh"] and (156 + 36 + 103) < five[2015][2011]["eps"] * b12["diluted_shares_m"]["2011"]
EX13 = (f"FY13 excluded as distorted: without {GONE} its listed one-off charges, at least ${low[2013]} million after tax, exceed its ${incc[2015, 2013]:.0f} million of "
        f"income from continuing operations ($0.57 a share), and no filing prints the year excluding only them ({SID[2015]})")
quote(RP["Q4 FY16"], "These results included a gain of $4.4 billion (on a pre and post-tax basis), related to the company’s disposition of its retained Baxalta shares.")
assert 4400 > incc[2016, 2016] - 4400
EX16 = "FY16 excluded as distorted: its ${} holds a gain of $4.4 billion on the retained Baxalta shares, more than all its other income, and no filing prints the year excluding only it ({})"

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
AD = r"ADJUSTED DILUTED EPS.*"
GAIN = {"Q1 FY16": ("an after-tax net gain of approximately $3.3 billion from the disposition of shares the company retained following the spin-off of Baxalta in July 2015", "$3.3 billion"),
        "Q2 FY16": ("an after-tax net gain of approximately $1.1 billion from the disposition of the company’s remaining shares", "$1.1 billion")}


def derive(p):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"],
             bio_pct=pct1(r["bio_prior_m"], r["bio_m"]) if r["bio_m"] else None, bio_cc_pct=r["bio_cc_pct"], gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1),
             eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"], eps_pct=pct1(r["eps_q_prior"], r["eps_q"]) if r["eps_q_prior"] > 0 else None, diluted_shares_m=r["dil_sh_m"])


line = lambda p, name, k=0: row(p, rf"{name}( \d(,\d)?)?", k)
PRINTS = []
for q, acc in REL.items():
    p, sid, qn, fy, n = RP[q], RS[q], int(q[1]), 2000 + int(q[5:]), QS.index(q)
    s, _, rs, k = row(p, "NET SALES")
    c, _, rc, _ = row(p, "COST OF SALES", k)
    rep, _, rrep, _ = cont(p, k)
    sh, _, rsh, _ = row(p, "Diluted", k, lambda a: a[0] > 250)
    e, _, reps, ke = row(p, AD, k)
    tb, tpc, rtot, _ = line(p, "Total Baxter")
    assert ke < k + 40 and tb[:2] == s[:2] and abs(tpc[0] - pct1(s[1], s[0])) <= 0.55, (q, tb, s, tpc)
    bio, bpc, rbio = [None, None], [None, None], None      # no BioScience line once the business is a discontinued operation
    if n < QS.index("Q3 FY15"):
        bio, bpc, rbio, _ = line(p, "Total BioScience")
        assert abs(bpc[0] - pct1(bio[1], bio[0])) <= 0.55, (q, bpc, bio)
    else:
        assert "Total BioScience" not in text(p)[0], q
    if n == 0:                                             # the last release whose figure leaves out one-offs alone
        used, rused = e, reps
        note = f"adjusted diluted EPS, without costs of the Gambro acquisition, business optimization and collaboration charges (${rep[0]:.2f} as reported)"
    else:                                                  # from 2014 the company's figure also leaves out amortization, which recurs: EPS as reported
        assert re.search(r"(?i)intangible asset amortization expense", text(p)[0]), q
        used, rused = rep, rrep
        note = (f"diluted EPS {'from continuing operations ' if n >= 3 else ''}as reported"
                f"{'; the year-ago quarter was $0.00, so no growth rate' if rep[1] == 0 else ''}")
        if q in GAIN:
            quote(p, GAIN[q][0])
            note += f", with a net gain of about {GAIN[q][1]} on the retained Baxalta shares"
        if q in ("Q1 FY17", "Q2 FY17"):
            note += "; the year-ago quarter held the gain on the retained Baxalta shares"
        note += f"; the release's adjusted ${e[0]:.2f} also leaves out the amortization of intangible assets"
    day, when = pub(acc)
    before = "before the open" in when
    assert before or (q == "Q2 FY15" and "after the close" in when), (q, when)
    released = re.search(r"DEERFIELD, Ill\., ([A-Z][a-z]+\.? \d{1,2}), \d{4}", text(p)[0]).group(1)
    call = re.search(r"beginning at (\d:\d\d [ap]\.m\.) (C[SD]T)", text(p)[0])
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {released}, {day[:4]} {'before the open' if before else 'after the close'} (webcast {call.group(1)} {call.group(2)})",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "cc_pct": tpc[1], "bio_m": bio[0], "bio_prior_m": bio[1],
                  "bio_cc_pct": bpc[1], "eps_q": used[0], "eps_q_prior": used[1], "eps_reported": rep[0], "eps_reported_prior": rep[1], "dil_sh_m": sh[0],
                  **({"adj_eps": e[0], "adj_eps_prior": e[1]} if n else {})},
          "rows": [x for x in (rs, rc, rtot, rbio, rused, reps, rsh) if x], "next_print": f"{nxt(q)} print", "note": note}
    if qn == 4:
        s2, _, r2, k2 = row(p, "NET SALES", k + 1, lambda a: a[0] > 9000)
        c2, _, r3, _ = row(p, "COST OF SALES", k2)
        pt, _, rpt, _ = row(p, "PRE-TAX INCOME|INCOME FROM CONTINUING OPERATIONS BEFORE INCOME TAXES", k2)
        tx, _, rtx, _ = row(p, r"INCOME TAX (\(BENEFIT\) )?EXPENSE", k2)
        g2, _, rg2, _ = cont(p, k2)
        d2, _, rd2, _ = row(p, "Diluted", k2, lambda a: a[0] > 250)
        e2, _, re2, k3 = row(p, AD, k2)
        assert k3 < k2 + 45, q
        groups = []
        for nm in ["BioScience", "Medical Products"] if fy <= 2014 else ["Renal", "Hospital Products"]:
            v = line(p, f"Total {nm}")[0]
            assert len(v) == 4, (q, nm, v)
            groups.append([nm, round(v[2] / 1000, 4), pct1(v[3], v[2])])
        assert abs(sum(g[1] for g in groups) - s2[0] / 1000) < 0.0015, (q, groups, s2)
        a = pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": e2[0] if n == 0 else g2[0], "revenue_usd_b": round(s2[0] / 1000, 4), "diluted_shares_m": d2[0],
            "gross_margin": margin(c2[0], s2[0]), "pretax_margin": round(pt[0] / s2[0] * 100, 2),
            "pretax_margin_note": f"{F(fy)} pre-tax income {'from continuing operations ' if n else ''}on net sales, as reported (one-off items in)",
            "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{F(fy)} income tax expense on pre-tax income",
            "sales_growth": pct1(s2[1], s2[0]), "cc_growth": tpc[3], "groups": groups, "groups_basis": f"FY{fy} net sales by business",
            "normalization_note": (f"{F(fy)} the {q} release's adjusted diluted EPS ${e2[0]:.2f}, without the special items it lists (${g2[0]:.2f} as reported)" if n == 0 else
                                   f"{F(fy)} ${g2[0]:.2f} from continuing operations as reported in the {q} release, because its adjusted ${e2[0]:.2f} also leaves out amortization"),
            "rows": [r2, r3, rpt, rtx, rd2, re2, rg2]}
        x = IS[fy][fy]
        assert (s2[0], c2[0], d2[0], pt[0]) == (x["sales"], x["cost"], x["sh"], x["pretax"]), (q, "the release and the 10-K differ")
        assert (g2[0], tx[0]) == (five[fy][fy]["eps"], x["tax"]) or (q == "Q4 FY15" and (g2[0], tx[0]) == (0.73, 28) and (five[fy][fy]["eps"], x["tax"]) == (0.72, 35)), q
        if fy == 2013:
            assert e2[1] == b12["eps_normalized"]["2012"] and e2[0] < 2 * g2[0]
        elif fy == 2014:                                   # listed items, amortization in, against income: far under it
            assert (e2[0] - g2[0]) * d2[0] < incc[2014, 2014]
            a["restates"] = {"2013": {"revenue_usd_b": round(s2[1] / 1000, 4), "note": f"FY13 net sales without the vaccines sold, as the {q} release gives them"}}
        elif fy == 2015:
            assert (e2[0] - g2[0]) * d2[0] < 400
            a["without"] = GONE
            a["restates"] = {"2014": {"revenue_usd_b": round(s2[1] / 1000, 4), "eps_normalized": g2[1], "note": f"FY14 ${g2[1]:.2f} as the {q} release gives it without {GONE}"}}
        else:
            a["excluded"] = EX16.format(f"{g2[0]:.2f}", sid)
            a["without"] = GONE
            a["normalization_note"] = a["excluded"]
    derive(pr)
    PRINTS.append(pr)

# every 10-Q agrees with its release on net sales, cost and EPS from continuing operations
for pr in PRINTS:
    if pr["q"] < 4:
        p, r = QP[pr["quarter"]], pr["raw"]
        s, _, _, k = row(p, "Net sales")
        assert (s[:2], row(p, "Cost of sales", k)[0][:2], cont(p, k)[0][:2]) == ([r["rev_m"], r["rev_prior_m"]], [r["cost_m"], r["cost_prior_m"]],
                                                                                [r["eps_reported"], r["eps_reported_prior"]]), pr["quarter"]
# each year-ago column is that quarter's own release, except where a business has since become a discontinued operation: then the 8-K of 2015-10-27
lines = text(RECAST)[1]
RQ = {}
for k, l in enumerate(lines):
    m = re.match(r"Three Months Ended (\w+) \d+, (\d{4})", l)
    if m:
        s, _, _, k2 = row(RECAST, "Net sales", k)
        RQ[f"Q{ {'March': 1, 'June': 2, 'September': 3, 'December': 4}[m.group(1)] } FY{m.group(2)[2:]}"] = (s[2], row(RECAST, "Cost of sales", k2)[0][2])
ALLP = BASE["prints"] + PRINTS
DIFF = []
for i, p in enumerate(ALLP):
    if p in PRINTS:
        r, o = p["raw"], ALLP[i - 4]
        q0 = o["quarter"]
        if QS.index(p["quarter"]) >= QS.index("Q3 FY15") and q0 in RQ:
            assert (r["rev_prior_m"], r["cost_prior_m"]) == RQ[q0], (p["quarter"], r, RQ[q0])
        same = all(r[a] == o["raw"][b] for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("eps_reported_prior", "eps_reported")))
        if not same:
            DIFF.append(p["quarter"])
# vaccines out of the year-ago quarter: Q3 FY14 to Q2 FY15; the biopharmaceuticals business out: Q3 FY15 to Q2 FY16; Q4 FY16: $0.33 for $0.34 (the FY2015 10-K)
assert DIFF == ["Q3 FY14", "Q4 FY14", "Q1 FY15", "Q2 FY15", "Q3 FY15", "Q4 FY15", "Q1 FY16", "Q2 FY16", "Q4 FY16"], DIFF

# ── the guides: every release guides the next quarter's sales; the year where it says so ─────────────────────────────────────
G15 = "Reconciling for the inclusion of intangible asset amortization results in GAAP (Generally Accepted Accounting Principles) earnings of "
G14 = "Reconciling for the inclusion of these items results in GAAP (Generally Accepted Accounting Principles) earnings "
G16 = "Reconciling for the inclusion of these items results in GAAP earnings of "
SPL = "GAAP diluted EPS, the year's special items in"
QTR = "the release gives an EPS range for {} only"
G = [  # release, year guided, GAAP EPS range (or None), its words, its quotation, the adjusted range and its quotation, the year's sales range and quotation, the next quarter's
    ("Q4 FY13", 2014, (4.80, 5.00), "GAAP diluted EPS before special items, amortization in", G15 + "$4.80 to $5.00 per diluted share, before other special items.",
     (5.05, 5.25), "Baxter expects earnings, before special items, of $5.05 to $5.25 per diluted share",
     (9, 10), "Baxter expects sales growth for full-year 2014 of 9 to 10 percent, before the impact of foreign exchange.",
     (13, 14), "For the first quarter of 2014, the company expects sales growth of approximately 13 to 14 percent, excluding the impact of foreign currency."),
    ("Q1 FY14", 2014, (4.67, 4.87), SPL, G14 + "of $1.11 to $1.15 per diluted share for the second quarter and $4.67 to $4.87 per diluted share for the full year 2014.",
     (5.05, 5.25), "before special items, of $5.05 to $5.25 per diluted share",
     (9, 10), "Baxter expects sales growth for full-year 2014 of 9 to 10 percent, before the impact of foreign exchange.",
     (12, 13), "For the second quarter of 2014, the company expects sales growth of approximately 12 to 13 percent, excluding the impact of foreign currency."),
    ("Q2 FY14", 2014, (4.48, 4.58), SPL, G14 + "of $4.48 to $4.58 per diluted share for the full-year 2014.",
     (5.10, 5.20), "Baxter expects earnings, before special items, of $5.10 to $5.20 per diluted share",
     (10, 11), "Baxter now expects sales growth for full-year 2014 of 10 to 11 percent, before the impact of foreign exchange.",
     (12, 13), "For the third quarter of 2014, the company expects sales growth of approximately 12 to 13 percent, excluding the impact of foreign currency."),
    ("Q3 FY14", 2014, (3.83, 3.86), "GAAP diluted EPS from continuing operations, the year's special items in",
     G14 + "from continuing operations of $3.83 to $3.86 per diluted share for the full-year 2014.",
     (4.86, 4.89), "Baxter expects earnings from continuing operations, before special items, of $4.86 to $4.89 per diluted share",
     (11, 12), "Baxter now expects sales growth for full-year 2014 of 11 to 12 percent, before the impact of foreign exchange, and growth of approximately 10 to 11 percent on a reported basis.",
     (3, 3), "For the fourth quarter of 2014, the company expects sales growth of approximately 3 percent, excluding the impact of foreign currency."),
    ("Q4 FY14", 2015, None, QTR.format("the next quarter"), None, None, None, None, None,
     (2, 3), "For the first quarter of 2015, the company expects sales growth of approximately 2 to 3 percent, excluding the impact of foreign currency."),
    ("Q1 FY15", 2015, None, QTR.format("the next quarter"), None, None, None, None, None,
     (1, 1), "The company expects sales growth of approximately 1 percent, excluding the impact of foreign currency."),
    ("Q2 FY15", 2015, None, QTR.format("the third quarter and the second half"), None, None, None, None, None,
     (0, 0), "For both the third quarter and second half of the year, the company expects sales to be comparable to the prior year periods, excluding the impact of foreign currency."),
    ("Q3 FY15", 2015, None, QTR.format("the fourth quarter and the second half"), None, None, None,
     (1, 1), "For the full year 2015, Baxter expects sales to increase approximately 1 percent excluding the impact of foreign exchange",
     (-1, -1), "For the fourth quarter, the company expects sales to decline 1 percent, excluding the impact of foreign exchange."),
    ("Q4 FY15", 2016, None, None, G16 + "$3.64 to $3.67 per share for the first quarter of 2016 and $9.15 to $9.28 per diluted share for full-year 2016.",
     (1.46, 1.54), "The company expects earnings from continuing operations, before special items, of $1.46 to $1.54 per diluted share for the full-year.",
     (2, 3), "For the full-year 2016, Baxter expects sales to increase 2 to 3 percent excluding the impact of foreign exchange",
     (3, 4), "For the first quarter, the company expects sales to grow 3 to 4 percent, on a constant currency basis."),
    ("Q1 FY16", 2016, None, None, G16 + "$2.18 to $2.21 per share for the second quarter of 2016 and $8.94 to $9.06 per diluted share for full-year 2016.",
     (1.59, 1.67), "the company now expects earnings from continuing operations, before special items, of $1.59 to $1.67 per diluted share for the full year",
     (3, 3), "Baxter now expects constant currency growth for full-year 2016 of approximately 3 percent",
     (4, 4), "For the second quarter, the company expects constant currency sales growth of approximately 4 percent"),
    ("Q2 FY16", 2016, None, None, G16 + "$0.25 to $0.29 per diluted share for the third quarter of 2016 and $8.87 to $8.94 per diluted share for full-year 2016.",
     (1.69, 1.74), "the company now expects earnings from continuing operations, before special items, of $1.69 to $1.74 per diluted share for the full year",
     (3, 4), "For full-year 2016, Baxter now expects reported sales growth of 1 percent to 2 percent and on a constant currency basis, sales growth of 3 percent to 4 percent.",
     (3, 4), "For the third quarter, the company expects reported sales growth of 2 percent to 3 percent and on a constant currency basis, sales growth of 3 percent to 4 percent."),
    ("Q3 FY16", 2016, None, None, G16 + "$0.36 to $0.39 per diluted share for the fourth quarter of 2016, and $8.92 to $8.95 per diluted share for full-year 2016.",
     (1.88, 1.91), "earnings from continuing operations, before special items, of $1.88 to $1.91 per diluted share for the full year",
     (4, 4), "sales growth of approximately 2 percent on a reported basis or 4 percent on a constant currency basis",
     (2, 2), "For the fourth quarter, the company expects sales growth of approximately 2 percent on both a reported and constant currency basis."),
    ("Q4 FY16", 2017, (1.52, 1.67), SPL, "Diluted Earnings per Share — GAAP | $0.39 - $0.42 | $1.52 - $1.67",
     (2.10, 2.18), "The company expects earnings from continuing operations, before special items, of $2.10 to $2.18 per diluted share.",
     (2, 2), "For full-year 2017, Baxter expects sales to be comparable to the prior-year period on a reported basis and to increase approximately 2 percent on a constant currency basis.",
     (3, 4), "For the first quarter, the company expects sales growth of approximately 2 to 3 percent on a reported basis, or 3 to 4 percent on a constant currency basis."),
    ("Q1 FY17", 2017, (1.66, 1.80), SPL, "Earnings per Diluted Share — GAAP | $0.31 - $0.36 | $1.66 - $1.80",
     (2.20, 2.28), "earnings from continuing operations, before special items, of $2.20 to $2.28 per diluted share for the full year",
     (2, 3), "The company now expects sales growth of approximately 1 to 2 percent on a reported basis or 2 to 3 percent on a constant currency basis",
     (2, 2), "The company expects flat sales growth on a reported basis, or approximately 2 percent on a constant currency basis."),
    ("Q2 FY17", 2017, (1.85, 1.95), SPL, "Earnings per Diluted Share — GAAP | $0.44 - $0.47 | $1.85 - $1.95",
     (2.34, 2.40), "Earnings from continuing operations, before special items, are expected to be $2.34 to $2.40 per diluted share.",
     (4, 4), "now expects sales growth of approximately 3 percent on a reported basis, approximately 4 percent on a constant currency basis, and approximately 5 percent operationally",
     (5, 5), "The company expects sales growth of approximately 4 percent on a reported basis, approximately 5 percent on a constant currency basis and approximately 6 percent operationally."),
    ("Q3 FY17", 2017, (1.85, 1.93), SPL, "Earnings per Diluted Share — GAAP | $0.44 - $0.48 | $1.85 - $1.93",
     (2.40, 2.43), "Earnings from continuing operations, before special items, are now expected to be $2.40 to $2.43 per diluted share.",
     (4, 4), "Baxter now expects sales growth of approximately 4 percent on a reported basis, approximately 4 percent on a constant currency basis, and approximately 4 to 5 percent operationally.",
     (2, 2), "The company expects sales growth of 4 to 5 percent on a reported basis, approximately 2 percent on a constant currency basis and 1 to 2 percent operationally."),
]
GAINS = {"Q4 FY15": ("excludes approximately $3.47 and $8.19, respectively, per diluted share of realized gains related to the planned use of the Baxalta retained stake", (9.15, 9.28), 8.19),
         "Q1 FY16": ("excludes approximately $1.94 and $8.01, respectively, per diluted share of realized gains related to the planned use of the Baxalta retained stake", (8.94, 9.06), 8.01),
         "Q2 FY16": ("$7.88 per diluted share of asset impairment, debt extinguishment loss, product related reserve adjustments, and Baxalta retained stake gains for full-year 2016", (8.87, 8.94), 7.88),
         "Q3 FY16": ("$7.84 per diluted share of asset impairment, debt extinguishment loss, product related reserve adjustments, and Baxalta retained stake gains for full-year 2016", (8.92, 8.95), 7.84)}
QSIDE = {   # the same guide without the generic competitor of one drug, or the purchase it includes: words only (the published range stands)
    "Q2 FY15": "After adjusting for the impact of foreign currency and increased competition in the U.S. for cyclophosphamide, Baxter expects sales growth of approximately 3 percent in both the third quarter and second half of 2015.",
    "Q3 FY15": "After adjusting for the impact of both foreign exchange and increased competition in the U.S. for cyclophosphamide, Baxter expects sales growth of 1 to 2 percent in the fourth quarter of 2015.",
    "Q2 FY17": "This guidance assumes the closure of the company’s proposed acquisition of Claris Injectables, to be complete by the end of July 2017."}
GUIDES = []
for q, fy, er, words, eq, ar, aq, yr, yq, qr, qq in G:
    p = RP[q]
    g = {"fy": fy, "published": pub_of(RS[q]), "source": RS[q], "doc": f"{q} release"}
    if er:
        g.update(eps_guide=list(er), eps_guide_note=words, eps_quote=quote(p, eq))
        assert all(f"${x:.2f}" in eq for x in er), q
    elif q in GAINS:                                       # the year's GAAP range holds gains above all its other income: no usable P/E (the LLY 2008 and SYK reading)
        gq_, r_, gain = GAINS[q]
        quote(p, gq_)
        assert all(f"${x:.2f}" in eq for x in r_) and f"${gain:.2f}" in gq_ and gain > r_[1] - gain, q
        g["eps_unused"] = (f"the release's GAAP range of ${r_[0]:.2f}-{r_[1]:.2f} holds ${gain:.2f} a share of gains on the retained Baxalta shares{' net of other items' if q in ('Q2 FY16', 'Q3 FY16') else ''}, "
                           "more than all the rest, so it gives no usable P/E")
        g["eps_quote"] = quote(p, eq)
    else:
        g["eps_unused"] = words
    if ar:
        g.update(eps_guide_amort=list(ar), eps_amort_quote=quote(p, aq))
        assert all(f"${x:.2f}" in aq for x in ar), q
    if yr:
        g.update(rev_guide_cc=list(yr), rev_quote=quote(p, yq))
        assert all(re.search(rf"\b{x}\b", yq) for x in yr), q
    g.update(q_guide_cc=list(qr), q_period=nxt(q), q_quote=quote(p, qq))
    assert all(re.search(rf"\b{x}\b", qq) for x in qr) or (qr == (0, 0) and "comparable" in qq) or (qr == (-1, -1) and "decline 1 percent" in qq), q
    if q in QSIDE:
        g["q_side_quote"] = quote(p, QSIDE[q])
    GUIDES.append(g)
assert [g["doc"][:7] for g in GUIDES] == QS

# ── the separation ──────────────────────────────────────────────────────────────────────────────────────────────────────────
MED = ("The medical products business, with 2013 annual sales of more than $9 billion, offers a broad portfolio of intravenous (IV) solutions and nutritional therapies, drug delivery "
       "systems and administration sets, premixed and other injectable drugs, as well as inhalation anesthetics and hospital-based biosurgery products.")
quote(PLAN, MED)
SEPARATION = [
    {"published": pub_of("BX72"), "source": "BX72", "stage": "planned",
     "quote": quote(PLAN, "Baxter International Inc. (NYSE:BAX) today announced plans to create two separate, independent global healthcare companies — one focused on developing and marketing "
                          "innovative biopharmaceuticals and the other on life-saving medical products.")},
    {"published": pub_of("BX73"), "source": "BX73", "stage": "approved",
     "quote": quote(APPR, "On June 5, 2015, the Company’s Board of Directors approved the pro rata distribution of approximately 80.5% of Baxalta’s common stock, which is expected to be made at "
                          "12:01 a.m. on July 1, 2015 to Baxter’s shareholders of record as of the close of business on June 17, 2015")},
    {"published": pub_of("BX74"), "source": "BX74", "stage": "completed",
     "quote": quote(DONE, "On July 1, 2015, Baxter completed the Distribution. Baxalta was formed to hold Baxter’s biopharmaceuticals business and, as a result of the Distribution, is now an "
                          "independent public company trading under the symbol “BXLT” on the New York Stock Exchange.")}]
quote(APPR, "Each Baxter shareholder as of the Record Date will be entitled to receive one (1) share of Baxalta common stock for every share of Baxter common stock held at the close of business on the Record Date.")
DISTS = [{"published": pub_of("BX73"), "source": "BX73", "effective": "2015-07-01", "yahoo_factor": 1.841, "name": GONE, "completed": pub_of("BX74"),
          "business_line": "Intravenous solutions and nutrition, drug delivery systems, injectable drugs, inhalation anesthetics, biosurgery and dialysis products", "business_source": "BX72",
          "stays": "Medical Products", "note": "one Baxalta share for each Baxter share, about 80.5% of the company; not a split: Yahoo's factor is undone for the days before it"}]

# ── the history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────
WHY = {2013: "As a global, diversified healthcare company, Baxter applies a unique combination of expertise in medical devices, pharmaceuticals and biotechnology to create "
             "products that advance patient care worldwide.",
       2015: "Baxter International Inc., through its subsidiaries, provides a broad portfolio of essential renal and hospital products"}
WHY[2014], WHY[2016] = WHY[2013], WHY[2015]
RISK = {2013: "If reimbursement for our current or future products is reduced or modified in the United States or abroad, our business could suffer.",
        2014: "If reimbursement or other payment for our current or future products is reduced or modified in the United States or abroad"}
RISK[2015] = RISK[2016] = RISK[2014]
LINE = {2013: b12["business_line"], 2014: "Plasma-based and recombinant proteins, intravenous solutions, infusion pumps, anesthesia and dialysis products",
        2015: "Dialysis products and therapies, intravenous solutions, infusion pumps, parenteral nutrition, anesthetics and biosurgery products"}
LINE[2016] = LINE[2015]
BUY = {2013: ("During 2013, the company repurchased 13 million shares of common stock for $913 million", "13 million shares repurchased for $913 million in 2013"),
       2014: ("During 2014, the company repurchased eight million shares of common stock for $550 million", "eight million shares repurchased for $550 million in 2014"),
       2015: ("The company did not repurchase any shares during 2015.", "no shares repurchased in 2015"),
       2016: ("During 2016, the company repurchased approximately 6.3 million shares for $287 million in cash pursuant to this authority.",
              "6.3 million shares repurchased for $287 million in cash in 2016, and 11.5 million received for Baxalta shares")}
quote(D[2016], "repurchased 11,526,638 Baxter shares")
FXV = {2013: ("Foreign currency did not have a significant impact on net sales in 2013", 0),
       2014: ("Foreign currency unfavorably impacted net sales by two percentage points during the year ended December 31, 2014 compared to the prior year", -2),
       2015: ("Baxter’s global net sales totaled $10 billion in 2015, a decrease of 7% over 2014, including an unfavorable foreign currency impact of eight percentage points.", -8),
       2016: ("Foreign currency unfavorably impacted net sales by two percentage points during 2016 compared to the prior year", -2)}
DIVV = {2013: (0.49, "In November 2013, the board of directors declared a quarterly dividend of $0.49 per share ($1.96 per share on an annualized basis)"),
        2014: (0.52, "In November 2014, the board of directors declared a quarterly dividend of $0.52 per share ($2.08 per share on an annualized basis)"),
        2015: (0.115, "In November 2015, the board of directors declared a quarterly dividend of $0.115 per share"),
        2016: (0.13, "Baxter’s board of directors declared a quarterly dividend of $0.13 per share in November of 2016")}
CLOUDQ = "The increasing use and evolution of technology, including cloud-based computing, creates additional opportunities for the unintentional dissemination of information"
CLIMQ = "Baxter is also responding to the challenges of climate change through innovative greenhouse gas emissions-reduction programs"
CAPQ = {2015: ("Capital expenditures relating to continuing operations totaled $911 million in 2015", 911), 2016: ("Capital expenditures relating to continuing operations totaled $719 million in 2016", 719)}
E = {int(y): (e, b12["eps_sources"][y]) for y, e in b12["eps_normalized"].items()}
rev, rep, shs = ({int(y): x for y, x in b12[k].items()} for k in ("revenue_usd_b", "eps_reported", "diluted_shares_m"))
shs_pub = {int(y): d for y, d in b12["shares_published"].items()}
own = set(b12["sources"])
VINT = []
for fy in YEARS:
    yrs = range(fy - 9, fy + 1)
    rep.update({y: x["eps"] for y, x in five[fy].items()})
    rev.update({y: round(x["sales"] / 1000, 4) for y, x in five[fy].items()})
    shs.update({y: x["sh"] for y, x in IS[fy].items()})
    shs_pub.update({y: pub_of(SID[fy]) for y in IS[fy]})
    if fy == 2013:
        a = PRINTS[0]["fy_actual"]
        E[2013] = (a["eps_normalized"], RS["Q4 FY13"])
    elif fy == 2014:
        E[2014] = (five[2014][2014]["eps"], SID[2014])
    else:                                                  # the years a 10-K gives without the distributed business take its figures (the COP, HPQ and EBAY rule)
        E.update({y: (x["eps"], SID[fy]) for y, x in five[fy].items()})
    out = {} if fy < 2015 else {2013: EX13} if fy == 2015 else {2013: EX13, 2016: EX16.format(f"{five[2016][2016]['eps']:.2f}", SID[2016])}
    use = [y for y in yrs if y not in out]
    cur, prev = IS[fy][fy], IS[fy][fy - 1]
    groups = []
    for s in ["BioScience", "Medical Products"] if fy < 2015 else ["Renal", "Hospital Products"]:
        v = row(D[fy], s, 390, lambda a: a[0] > 1000)[0]
        groups.append([s, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in groups) - cur["sales"] / 1000) < 0.0015, (fy, groups)
    for s in (WHY[fy], RISK[fy], BUY[fy][0], FXV[fy][0], DIVV[fy][1]):
        quote(D[fy], s)
    low_ = text(D[fy])[0].lower()
    assert "cyclical" not in low_ and not re.search(r"\be-?commerce|electronic commerce|online|streaming|oil and gas|fossil|\bcoal\b", low_), fy
    assert ("cloud" in low_) == (fy >= 2014), fy
    quote(D[fy], CLIMQ)
    if fy >= 2014:
        quote(D[fy], CLOUDQ)
    qd, dq = DIVV[fy]
    kq = next(k for k, l in enumerate(text(D[fy])[1]) if re.match(r"Cash flows from operations( – continuing operations)? \| ", l))
    ocf = row(D[fy], "Cash flows from operations( – continuing operations)?", kq)[0][0]
    if fy >= 2015:
        cap = CAPQ[fy][1]
        quote(D[fy], CAPQ[fy][0])
    else:
        cl = next(l for l in text(D[fy])[1][kq:] if "Capital expenditures (including additions" in l)
        CHECK.setdefault(D[fy], []).append(cl.strip())
        cap = -num([c.strip() for c in cl.split("|") if re.fullmatch(r"\s*\([\d,]+\)?\s*", c)][0])
    adj = [y for y in use if y <= 2013 and E[y][1] != SID[2015] and E[y][1] != SID[2016]]
    gaap = [y for y in use if y not in adj]
    txt = ("diluted EPS from continuing operations. At the company's figure without the one-off items each filing lists: " +
           ", ".join(f"{F(y)} ${E[y][0]:.2f} ({E[y][1]})" for y in adj))
    if gaap:
        txt += (". As reported: " + ", ".join(f"{F(y)} ${E[y][0]:.2f} ({E[y][1]})" for y in gaap) +
                "; from 2014 the company's adjusted figure also leaves out the amortization of intangible assets, so it is not used")
    if fy >= 2015:
        txt += f". The years from FY11 are without {GONE}, as the {'10-K restates' if fy == 2015 else '10-Ks restate'} them; the years before FY11 hold that business"
    txt += "".join(f". {t}" for t in out.values()) + ". As reported in every year: " + ", ".join(f"{F(y)} ${rep[y]:.2f}" for y in yrs)
    ids = (own if fy < 2015 else set()) | {SID[z] for z in YEARS if z <= fy} | {E[y][1] for y in use} | ({f"BX{z - 1981}" for z in range(2009, 2013)} if fy >= 2015 else set())
    own |= {SID[fy]}
    v = {
        "fy_label": F(fy), "published": pub_of(SID[fy]), "source": SID[fy], "sources": sorted(ids, key=lambda s: int(s[2:])),
        "company": "Baxter International Inc.", "exchange": "NYSE", "business_line": LINE[fy],
        "eps_normalized": {str(y): E[y][0] for y in use}, "eps_reported": {str(y): rep[y] for y in yrs},
        "eps_published": {str(y): pub_of(E[y][1]) for y in use}, "eps_sources": {str(y): E[y][1] for y in use},
        "revenue_usd_b": {str(y): rev[y] for y in yrs},
        "diluted_shares_m": {str(y): shs[y] for y in yrs}, "shares_published": {str(y): shs_pub[y] for y in yrs},
        "normalization": txt,
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of sales, on net sales, as reported ({SID[fy]})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported ({'charges in' if fy < 2016 else 'the gain on the retained Baxalta shares in'})",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} income tax expense on income before income taxes ({SID[fy]})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]), "prev_fy_cc_growth": round(pct1(prev["sales"], cur["sales"]) - FXV[fy][1], 1),
        "prev_fy_cc_note": f"{F(fy)} net sales growth less the points of currency the 10-K states: '{FXV[fy][0].rstrip('.')}'",
        "dividend_annual": round(qd * 4, 4), "dividend_note": f"four times the quarterly rate: '{dq}' ({SID[fy]})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": BUY[fy][1], "groups": groups, "groups_basis": f"FY{fy} net sales by segment",
        "why": f"'{WHY[fy].rstrip('.')}' ({SID[fy]}); the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "pe_window_start": None,
        "theme_notes": {
            "CLOUD": f"the FY{fy} 10-K does not name cloud computing" if fy == 2013 else f"the FY{fy} 10-K names cloud-based computing as a risk to the security of its own data, not to its products",
            "ECOMMERCE": "it has no word on electronic commerce", "STREAMING": "none on streaming",
            "ENERGY_TRANSITION": "and names climate change only for the emissions of its own plants and transport"}}
    if out:
        v["eps_excluded"] = {str(y): t for y, t in out.items()}
    if fy >= 2015:
        v["without"] = GONE
    VINT.append(v)

# the 8-K of 2015-10-27: fiscal 2014 without the distributed business, a vintage of its own day (it prints income and shares, no EPS on that basis)
k = next(k for k, l in enumerate(lines) if l.startswith("Year Ended December 31, 2014"))
g = {n: row(RECAST, lab, k)[0] for n, lab in (("sales", "Net sales"), ("cost", "Cost of sales"), ("pretax", "Income from continuing operations before taxes"),
                                             ("tax", "Income tax expense"), ("inc", "Income from continuing operations"))}
sh14 = row(RECAST, "Diluted", k, lambda a: a[0] > 250)[0][0]
s14, c14, p14, t14, i14 = (g[n][2] for n in ("sales", "cost", "pretax", "tax", "inc"))
assert (s14, c14, p14, t14, i14, sh14) == (10719, 6138, 490, 33, 457, 547)
k = next(k for k, l in enumerate(text(PROFORMA)[1]) if l.startswith("Year Ended December 31, 2013"))
s13 = row(PROFORMA, "Net sales", k)[0][2]
assert s13 == five[2015][2013]["sales"]
v = copy.deepcopy(VINT[1])
e14 = round(i14 / sh14, 2)
v.update(published=pub_of("BX75"), source="BX75", without=GONE, sources=v["sources"] + ["BX74", "BX75"],
         prev_fy_gross_margin=margin(c14, s14), prev_fy_gross_margin_note=f"FY14 net sales less cost of sales, on net sales, without {GONE} (BX75)",
         prev_fy_pretax_margin=round(p14 / s14 * 100, 2), prev_fy_pretax_margin_note=f"FY14 income from continuing operations before taxes on net sales, without {GONE} (BX75)",
         tax_rate=round(t14 / p14, 4), tax_note="FY14 income tax expense on income from continuing operations before taxes (BX75)",
         prev_fy_sales_growth=pct1(s13, s14), prev_fy_cc_growth=None, prev_fy_cc_note=f"no filing gives FY14's growth excluding currency without {GONE}",
         fcf_label="FY14 (whole company)", groups=[["Renal and hospital products", round(s14 / 1000, 4), pct1(s13, s14)]], groups_basis=f"FY2014 net sales without {GONE}")
v["eps_normalized"]["2014"] = e14
v["eps_published"]["2014"], v["eps_sources"]["2014"], v["revenue_usd_b"]["2014"] = pub_of("BX75"), "BX75", round(s14 / 1000, 4)
v["normalization"] = v["normalization"].replace("FY14 $3.56 (BX53)", f"FY14 ${e14:.2f} (BX75)", 1).replace(
    ". As reported in every year: ", f". FY14 is without {GONE}: the 8-K prints income of ${i14:.0f} million and {sh14:.0f} million diluted shares, and no EPS on that basis; "
    "the years before FY14 hold that business. As reported in every year, FY14 with it: ", 1)
assert f"FY14 ${e14:.2f}" in v["normalization"] and "no EPS on that basis" in v["normalization"]
VINT.insert(2, v)

# ── dividends declared between 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────
DIVS = [{"published": pub_of(TQ[q][1]), "source": TQ[q][1], "quarterly": v, "quote": quote(QP[q], s), "note": "the quarterly rate, as the 10-Q states it"}
        for q, v, s in (("Q2 FY14", 0.52, "In May 2014, the board of directors declared a quarterly dividend of $0.52 per share, which was paid on July 1, 2014 to shareholders of record as of June 6, 2014."),
                        ("Q3 FY15", 0.115, "In September 2015, the Board of Directors declared a quarterly dividend of $0.115 per share, which was paid on October 1, 2015 to shareholders of record as of September 4, 2015."),
                        ("Q2 FY16", 0.13, "a decrease in the quarterly dividend rate of approximately 75% to $0.13 per share, as announced in May 2016"),
                        ("Q2 FY17", 0.16, "the company increased the quarterly dividend rate from $0.13 to $0.16 per share for quarterly dividends declared beginning in May 2017"))]
for q, v in (("Q2 FY15", "0.115"), ("Q1 FY16", "0.13 per share"), ("Q1 FY17", "0.16 per share")):      # no earlier 10-Q or release states the new rate
    assert v not in text(QP[q])[0] and v not in text(RP[q])[0], (q, v)

facts = {"_doc": "Baxter International Inc. (NYSE: BAX, CIK 10456): dated facts for the 2008-2017 retrospective, generated by retro/generators/bax/gen_bax.py, "
                 "gen_bax_2010.py and gen_bax_2014.py from the company's own filings; every value carries its source and the source's publication date (EDGAR acceptance time). "
                 "Read by retro/build_bax.py.", **copy.deepcopy(BASE)}
facts["sources"].update(dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))))
for k, x in (("history_vintages", VINT), ("prints", PRINTS), ("guides", GUIDES), ("dividends", DIVS)):
    facts[k] = facts[k] + x
facts.update(distributions=DISTS, separation=SEPARATION)
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
with open(os.path.join(SP, "checklist_bax_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints; checklist {sum(map(len, CHECK.values()))} strings")
for v in VINT:
    print({k: v.get(k) for k in ("fy_label", "published", "eps_normalized", "eps_excluded", "revenue_usd_b", "diluted_shares_m", "groups", "prev_fy_gross_margin", "prev_fy_sales_growth", "prev_fy_cc_growth", "tax_rate", "fcf_b", "sources")})
for p in PRINTS:
    print({k: p.get(k) for k in ("quarter", "published", "sales_pct", "cc_pct", "bio_pct", "bio_cc_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release")})
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if k != "rows"})
