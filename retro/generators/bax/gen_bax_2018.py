#!/usr/bin/env python3
"""Extend retro/facts/BAX.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_bax_2014.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own filing;
the row or sentence goes to the verbatim checklist; every rate, margin and change is computed. Downloads (outside the repo):

    python3 retro/tools/edgar.py index 10456 <dir>
    python3 retro/tools/edgar.py fetch 10456 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A "NT 10-K" "NT 10-Q"

    python3 -I retro/generators/bax/gen_bax_2018.py <dir> [--check]    # -> retro/facts/BAX.json, <dir>/checklist_bax_2018.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_bax_2018.json

The script loads the sheet on disk, drops everything published after 2017-12-31 and requires the rest to be the sheet of gen_bax_2014.py, by
its digest. --check compares instead of writing. What the range reads and decides is in retro/README.md, "BAX 2018-2021".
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
START, CUT, CIK = "2017-12-31", "2021-12-31", 10456
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("BAX")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
OUT = os.path.join(REPO, "retro", "facts", "BAX.json")
BASE_SHA = "9af3190a1ded01bb7b4006921b7297cc0605eb70383421327a3e45fd7d6d2fd9"      # the 2008-2017 sheet of gen_bax_2014.py, without its _doc
NEW = ("notices",)                                         # the list this range adds to the sheet


# ── the 2008-2017 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    for k in NEW:
        b.pop(k, None)
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events", "distributions", "separation"):
        b[k] = [x for x in b[k] if x["published"] <= START]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, ("the 2008-2017 facts differ from gen_bax_2014.py's sheet", digest(BASE))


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
    return 0.0 if t in ("—", "–", "") else (-float(t[1:]) if t.startswith("(") else float(t)) + 0.0


NUMCELL = re.compile(r"\(?\$?\s*\(?[\d,]*\.?\d+\s*\)?|\$?\s*—")
PCTCELL = re.compile(r"\(?\d+\)?%\)?|—%")


def row(p, label, start=0, want=None, least=2):
    """The first row at or after line `start` whose first cell matches `label` and whose amounts pass `want`: (amounts, whole percentages,
    the row's text, its line). Footnote marks and N/M cells are dropped."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cs = [c.strip() for c in lines[k].split("|")]
        if len(cs) > 1 and re.fullmatch(label, cs[0]):
            amt = [num(c) for c in cs[1:] if NUMCELL.fullmatch(c)]
            pc = [num(c) for c in cs[1:] if PCTCELL.fullmatch(c)]
            if len(amt) >= least and (not want or want(amt)):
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
GONE = BASE["distributions"][0]["name"]

# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
YEARS = (2017, 2018, 2019, 2020)
TK = {2017: "0001564590-18-002954", 2018: "0001564590-19-003727", 2019: "0001628280-20-003693", 2020: "0001628280-21-001867"}
SID = {y: f"BX{y - 1937}" for y in YEARS}                  # BX80-BX83
D = {}
for y in YEARS:
    D[y] = path(TK[y], "10-K__")
    src(SID[y], TK[y], f"FY{y} 10-K", f"history vintage fiscal {y}: net sales, cost, shares, EPS from continuing operations, sales by business, cash flows, dividend" +
        ("; fiscal 2015 to 2018 restated" if y == 2019 else ""))
REL = {"Q4 FY17": "0001193125-18-028283", "Q1 FY18": "0001193125-18-132805", "Q2 FY18": "0001193125-18-226752", "Q3 FY18": "0001193125-18-312933",
       "Q4 FY18": "0001193125-19-023181", "Q1 FY19": "0001193125-19-117975", "Q2 FY19": "0001193125-19-201842", "Q3 FY19": "0001193125-19-273068",
       "Q4 FY19": "0001193125-20-075467", "Q1 FY20": "0001628280-20-005901", "Q2 FY20": "0001628280-20-010907", "Q3 FY20": "0001628280-20-015041",
       "Q4 FY20": "0001628280-21-001450", "Q1 FY21": "0001628280-21-008032", "Q2 FY21": "0001628280-21-014820", "Q3 FY21": "0001628280-21-020690"}
QS, RS, RP = list(REL), {}, {}
PRE = "Q3 FY19"                                            # preliminary operating results: no EPS, no year-ago column
for i, (q, acc) in enumerate(REL.items(), 84):             # BX84-BX99
    RP[q] = path(acc, "EX-99")
    RS[q] = src(f"BX{i}", acc, f"8-K (Item 2.02): {q} {'preliminary operating results' if q == PRE else 'earnings release'}, exhibit 99.1",
                f"{q} print: net sales, cost, growth at constant currency" + ("" if q == PRE else ", diluted EPS") + "; the guides it gives")
TQ = {"Q1 FY18": ("0001564590-18-012452", None), "Q2 FY18": ("0001564590-18-019429", "BX100"), "Q3 FY18": ("0001564590-18-026904", None),
      "Q1 FY19": ("0001564590-19-016660", None), "Q2 FY19": ("0001564590-19-027020", "BX101"), "Q3 FY19": ("0001628280-20-003692", None),
      "Q1 FY20": ("0001628280-20-005903", None), "Q2 FY20": ("0001628280-20-010911", "BX102"), "Q3 FY20": ("0001628280-20-015042", None),
      "Q1 FY21": ("0001628280-21-008033", None), "Q2 FY21": ("0001628280-21-014825", "BX103"), "Q3 FY21": ("0001628280-21-020692", None)}
QP = {q: path(acc, "10-Q__") for q, (acc, _) in TQ.items()}
for q, (acc, sid) in TQ.items():
    if sid:
        src(sid, acc, f"10-Q of {q}", "the quarterly dividend rate")
EIGHT = {"BX104": ("0001564590-18-022264", "8-K (Item 8.01): fiscal 2017 recast for a pension accounting standard, exhibit 99.1", "fiscal 2017 cost of sales as recast"),
         "BX105": ("0001628280-21-008034", "8-K (Item 8.01): fiscal 2020 recast for new product categories, exhibit 99.1", "fiscal 2020 net sales by product category"),
         "BX106": ("0001193125-19-265217", "8-K (Items 1.01 and 8.01): pension annuities bought", "the expected settlement charge"),
         "BX107": ("0001193125-20-005772", "8-K (Items 2.02 and 7.01): preliminary net sales for the fourth quarter and fiscal 2019, exhibit 99.1", "preliminary net sales; a preliminary sales range for fiscal 2020"),
         "BX108": ("0001193125-20-035710", "8-K (Items 2.02, 4.02 and 7.01): earlier statements no longer to be relied upon", "the statements concerned; preliminary corrections of pre-tax income"),
         "BX109": ("0001628280-20-015975", "8-K (Items 1.01, 2.03 and 7.01): notes redeemed", "the fiscal 2020 GAAP EPS range after a debt extinguishment loss"),
         "BX110": ("0001193125-21-263688", "8-K (Items 1.01, 7.01, 8.01): agreement to buy Hillrom", "the agreement and its price"),
         "BX111": ("0001628280-21-024946", "8-K (Items 2.01, 5.02, 7.01, 9.01): Hillrom bought", "completion and price")}
for sid, (acc, title, why) in EIGHT.items():
    src(sid, acc, title, why)
E8 = lambda sid, pat="8-K__": path(EIGHT[sid][0], pat)

# ── the 10-Ks' five-year tables and statements ───────────────────────────────────────────────────────────────────────────────
five, IS = {}, {}


def statement(p, years):
    """The three-year statement of income: net sales, cost, pre-tax income, tax, income from continuing operations, diluted EPS and shares."""
    c, _, _, kc = row(p, "Cost of sales", 0, lambda a: len(a) == 3)
    s, _, _, ks = row(p, "Net sales", kc - 1)
    assert ks == kc - 1, p
    pt = row(p, "Income from continuing operations before income taxes", kc)[0]
    tx = row(p, r"Income tax (\(benefit\) expense|expense \(benefit\)|expense)", kc)[0]
    inc = row(p, "Income from continuing operations", kc)[0]
    e = row(p, "Diluted", kc)[0]
    sh = row(p, "Diluted", kc, lambda a: a[0] > 250)[0]
    return {y: {"sales": s[k], "cost": c[k], "sh": sh[k], "pretax": pt[k], "tax": tx[k], "inc": inc[k], "eps": e[k]} for k, y in enumerate(years)}


for y in YEARS:
    k0 = next(k for k, l in enumerate(text(D[y])[1]) if l.startswith("Operating Results |"))
    v = [num(c) for c in text(D[y])[1][k0].split("|")[2:] if NUMCELL.fullmatch(c.strip())]
    CHECK.setdefault(D[y], []).append(text(D[y])[1][k0].strip())
    inc = row(D[y], r"\(in millions\)", k0)[0]
    e, _, _, ke = row(D[y], "Diluted", k0, lambda a: a[0] < 20)
    if y >= 2019:                                          # the later tables print the shares after the EPS, the earlier ones before it
        assert re.match(r"Earnings per share from continuing operations", text(D[y])[1][ke - 2]), y
    assert len(v) == len(e) == len(inc) == 5, (y, v, e, inc)
    five[y] = {y - k: {"sales": v[k], "eps": e[k], "inc": inc[k]} for k in range(5)}
    IS[y] = statement(D[y], [y - k for k in range(3)])
    assert all(IS[y][z]["sales"] == five[y][z]["sales"] and IS[y][z]["eps"] == five[y][z]["eps"] and IS[y][z]["inc"] == five[y][z]["inc"] for z in IS[y]), y
b16 = BASE["history_vintages"][-1]
for y in range(2013, 2017):                                # the FY2017 10-K repeats the FY2016 one
    assert five[2017][y]["sales"] == round(b16["revenue_usd_b"][str(y)] * 1000) and five[2017][y]["eps"] == b16["eps_reported"][str(y)], y
assert all(five[2018][y] == five[2017][y] for y in range(2014, 2018))
assert all(five[2020][y] == five[2019][y] for y in range(2016, 2020))
RES = {y: (five[2018][y]["eps"], five[2019][y]["eps"]) for y in range(2015, 2019)}      # what the FY2019 10-K restates
assert RES == {2015: (0.72, 0.46), 2016: (9.01, 8.96), 2017: (1.30, 1.10), 2018: (2.99, 2.84)}, RES
quote(D[2019], "diluted earnings per share from continuing operations has changed from $0.72 as originally reported to $0.46 as restated")
quote(D[2019], "diluted earnings per share from continuing operations has changed from $9.01 as originally reported to $8.96 as restated")
RECAST = E8("BX104", "EX-99")
R17 = statement(RECAST, (2017, 2016, 2015))
assert {k: x for k, x in R17[2017].items() if k != "cost"} == {k: x for k, x in IS[2017][2017].items() if k != "cost"} and R17[2017]["cost"] == 6091 == IS[2018][2017]["cost"]

# ── the one-off tests (the AAPL FY2002 test and its mirror), on each year's own Q4 release, amortization kept in ─────────────
p = RP["Q4 FY17"]
k = row(p, "Income from Continuing Operations", 0, lambda a: a[0] == 724)[3]
spec17 = row(p, "Impact of special items", k)[0][0]
quote(p, "intangible asset amortization expense of $154 million ($108 million, or $0.19 per diluted share, on an after-tax basis)")
quote(p, "a net tax expense of $322 million, or $0.58 per diluted share, related to the estimated impact of tax reform on the company’s tax related assets and liabilities")
one17 = spec17 - 108
assert (spec17, one17) == (652, 544) and one17 < five[2017][2017]["inc"] == 724 and one17 < five[2019][2017]["inc"] == 609      # FY2017 stays, before and after the restatement
# FY2015 once restated: the FY2015 10-K's special items, $362M after tax with the amortization in; its Q4 release puts the amortization at $0.23 a share
one15 = 362 - 0.23 * 549
assert 230 < one15 < five[2019][2015]["inc"] == 254        # stays, by less than $20M
for q, y in (("Q4 FY18", 2018), ("Q4 FY19", 2019), ("Q4 FY20", 2020)):
    adj = row(RP[q], r"ADJUSTED DILUTED EPS.*", 0, lambda a: a[0] > 2.5)[0][0]
    g = five[y][y]["eps"]
    assert g > (adj - g) and g < 2 * adj, (q, adj, g)      # neither depressed nor lifted by half, whatever is counted among the items
EX13 = b16["eps_excluded"]["2013"]
EX16 = "FY16 excluded as distorted: its ${} holds a gain of $4.4 billion on the retained Baxalta shares, more than all its other income, and no filing prints the year excluding only it ({})"
for y in YEARS:
    assert 4400 > five[2018 if y < 2019 else 2019][2016]["inc"] - 4400

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
AD = r"ADJUSTED DILUTED EPS.*"
MON = {m[:3].lower(): m for m in ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")}
UNITS = ["Renal Care", "Medication Delivery", "Pharmaceuticals", "Clinical Nutrition", "Advanced Surgery", "Acute Therapies", "Other"]
line = lambda p, name, k=0, want=None: row(p, rf"{re.escape(name)} ?[\d¹²³⁴⁵⁶⁷⁸]?", k, want)
WORDS = {"Q4 FY17": "a net tax expense of $0.58 a share for the estimated impact of the 2017 tax reform in it", "Q4 FY19": "a charge of $1.10 a share for the settlement of a part of the U.S. pension plan in it"}


def derive(p):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    a, b = r["eps_q_prior"], r["eps_q"]
    g = None if a is None or b is None or a == 0 else pct1(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)      # against a loss: over its absolute value (the CAT rule)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"], bio_pct=None, bio_cc_pct=None,
             gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=b, eps_q_prior=a, eps_pct=g, diluted_shares_m=r["dil_sh_m"])


PRINTS = []
for q, acc in REL.items():
    p, sid, qn, fy = RP[q], RS[q], int(q[1]), 2000 + int(q[5:])
    day, when = pub(acc)
    assert "before the open" in when, (q, when)
    m = re.search(r"DEERFIELD, Ill\., ([A-Za-z]+)\.? (\d{1,2}), (\d{4})", text(p)[0])
    call = re.search(r"beginning at (\d:\d\d [ap]\.m\.) (C[SD]T)", text(p)[0])
    released = f"{MON[m.group(1)[:3].lower()]} {m.group(2)}, {m.group(3)}"
    assert dt.datetime.strptime(released, "%B %d, %Y").date().isoformat() == day, (q, released, day)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {released} before the open (webcast {call.group(1)} {call.group(2)})"}
    if q == PRE:
        s, _, rs, k = row(p, "NET SALES", 0, None, 1)
        g, _, rg, _ = row(p, "GROSS MARGIN", k, None, 1)
        lines = text(p)[1]
        kc = next(j for j, l in enumerate(lines) if re.match(r"SALES GROWTH — CONSTANT CURRENCY", l))
        kr = next(j for j, l in enumerate(lines) if re.match(r"SALES GROWTH — AS REPORTED", l))
        for j in (kc, kr):
            CHECK.setdefault(p, []).append(lines[j].strip())
        cc, rp_ = (num([c.strip() for c in lines[j].split("|")][1]) for j in (kc, kr))
        o = next(x for x in PRINTS if x["quarter"] == "Q3 FY18")["raw"]
        h = next(x for x in PRINTS if x["quarter"] == "Q2 FY19")["raw"]
        assert (s[0], g[0], cc, rp_) == (2851, 1230, 5, 3) and abs(pct1(o["rev_m"], s[0]) - rp_) <= 0.55
        quote(p, "“The Company is taking steps to strengthen and enhance its internal controls, and we look forward to sharing our full financial results as soon as possible.”")
        pr.update(raw={"rev_m": s[0], "rev_prior_m": o["rev_m"], "cost_m": s[0] - g[0], "cost_prior_m": o["cost_m"], "cc_pct": cc, "bio_m": None, "bio_prior_m": None, "bio_cc_pct": None,
                       "eps_q": None, "eps_q_prior": None, "eps_reported": None, "eps_reported_prior": None, "dil_sh_m": h["dil_sh_m"], "adj_eps": None, "adj_eps_prior": None},
                  rows=[rs, rg, lines[kr].strip(), lines[kc].strip()], next_print=f"{nxt(q)} print",
                  note="the release gives preliminary operating results and no EPS, while non-operating income is under investigation; year-ago figures from the Q3 FY18 release, shares from the Q2 FY19 release")
        derive(pr)
        PRINTS.append(pr)
        continue
    s, _, rs, k = row(p, "NET SALES")
    c, _, rc, _ = row(p, "COST OF SALES", k)
    rep, _, rrep, _ = row(p, "Diluted", k, lambda a: a[0] < 20)
    sh, _, rsh, _ = row(p, "Diluted", k, lambda a: a[0] > 250)
    e, _, reps, ke = row(p, AD, k)
    tb, tpc, rtot, _ = line(p, "Total Baxter")
    assert ke < k + 50 and tb[:2] == s[:2] and abs(tpc[0] - pct1(s[1], s[0])) <= 0.55, (q, tb, s, tpc)
    assert re.search(r"(?i)intangible asset amortization", text(p)[0]) and "Total BioScience" not in text(p)[0], q      # the company's figure still leaves amortization out
    note = "diluted EPS from continuing operations as reported" + (f", with {WORDS[q]}" if q in WORDS else "") + ("; the year-ago quarter was a loss" if rep[1] < 0 else "")
    if q == "Q4 FY17":
        quote(p, "a net tax expense of $322 million, or $0.58 per diluted share")
    if q == "Q4 FY19":
        quote(p, "a charge of $755 million ($568 million, or $1.10 per diluted share, on an after-tax basis) related to the annuitization of a portion of the company’s U.S. pension plan")
    note += f"; the release's adjusted ${e[0]:.2f} also leaves out the amortization of intangible assets"
    pr.update(raw={"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "cc_pct": tpc[1], "bio_m": None, "bio_prior_m": None, "bio_cc_pct": None,
                   "eps_q": rep[0], "eps_q_prior": rep[1], "eps_reported": rep[0], "eps_reported_prior": rep[1], "dil_sh_m": sh[0], "adj_eps": e[0], "adj_eps_prior": e[1]},
              rows=[rs, rc, rtot, rrep, reps, rsh], next_print=f"{nxt(q)} print", note=note)
    if qn == 4:
        s2, _, r2, k2 = row(p, "NET SALES", k + 1, lambda a: a[0] > 9000)
        c2, _, r3, _ = row(p, "COST OF SALES", k2)
        pt, _, rpt, _ = row(p, r"INCOME (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES", k2)
        tx, _, rtx, _ = row(p, r"INCOME TAX (\(BENEFIT\) )?EXPENSE( \(BENEFIT\))?", k2)
        g2, _, rg2, _ = row(p, "Diluted", k2, lambda a: a[0] < 20)
        d2, _, rd2, _ = row(p, "Diluted", k2, lambda a: a[0] > 250)
        e2, _, re2, k3 = row(p, AD, k2)
        assert k3 < k2 + 50, q
        groups = []
        for nm in ["Total Renal", "Total Hospital Products"] if fy == 2017 else UNITS:
            v = line(p, nm, 0, lambda a: len(a) >= 4)[0]
            groups.append([nm.replace("Total ", ""), round(v[2] / 1000, 4), pct1(v[3], v[2])])
        assert abs(sum(g[1] for g in groups) - s2[0] / 1000) < 0.0015, (q, groups, s2)
        x = IS[fy][fy]
        assert (s2[0], c2[0], d2[0], pt[0], tx[0], g2[0]) == (x["sales"], x["cost"], x["sh"], x["pretax"], x["tax"], x["eps"]), (q, "the release and the 10-K differ")
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": g2[0], "revenue_usd_b": round(s2[0] / 1000, 4), "diluted_shares_m": d2[0],
            "gross_margin": margin(c2[0], s2[0]), "pretax_margin": round(pt[0] / s2[0] * 100, 2),
            "pretax_margin_note": f"{F(fy)} pre-tax income from continuing operations on net sales, as reported (one-off items in)",
            "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{F(fy)} income tax expense on pre-tax income",
            "sales_growth": pct1(s2[1], s2[0]), "cc_growth": tpc[3], "groups": groups, "groups_basis": f"FY{fy} net sales by business",
            "normalization_note": f"{F(fy)} ${g2[0]:.2f} from continuing operations as reported in the {q} release, because its adjusted ${e2[0]:.2f} also leaves out amortization",
            "without": GONE, "rows": [r2, r3, rpt, rtx, rd2, re2, rg2]}
        assert abs(tpc[2] - pct1(s2[1], s2[0])) <= 0.55, q
    derive(pr)
    PRINTS.append(pr)
# every 10-Q agrees with its release on net sales, cost and EPS, the preliminary quarter included (its EPS is first in the 10-Q)
for pr in PRINTS:
    if pr["q"] < 4:
        p, r = QP[pr["quarter"]], pr["raw"]
        s, _, _, k = row(p, "Net sales")
        c, e = row(p, "Cost of sales", k)[0], row(p, "Diluted", k, lambda a: a[0] < 20)[0]
        if pr["quarter"] == PRE:
            assert (s[0], c[0], e[0]) == (r["rev_m"], r["cost_m"], 0.71) and s[1] == 2761, (s, c, e)
        else:
            assert (s[:2], c[:2], e[:2]) == ([r["rev_m"], r["rev_prior_m"]], [r["cost_m"], r["cost_prior_m"]], [r["eps_reported"], r["eps_reported_prior"]]), pr["quarter"]
# each year-ago column is that quarter's own release, except where recast (cost, the pension standard: 2018) or restated (from Q4 FY19)
ALLP, DIFF = BASE["prints"] + PRINTS, {}
for i, p in enumerate(ALLP):
    if p in PRINTS and p["quarter"] != PRE:
        r, o = p["raw"], ALLP[i - 4]["raw"]
        d = [k for k, a, b in (("sales", "rev_prior_m", "rev_m"), ("cost", "cost_prior_m", "cost_m"), ("eps", "eps_reported_prior", "eps_reported")) if o[b] is not None and r[a] != o[b]]
        if d:
            DIFF[p["quarter"]] = d
assert DIFF == {**{f"Q{n} FY18": ["cost"] for n in (1, 2, 3, 4)}, "Q4 FY19": ["sales", "cost", "eps"], "Q1 FY20": ["sales", "cost"], "Q2 FY20": ["sales", "eps"]}, DIFF

# ── the guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
SPL = "GAAP diluted EPS, the year's special items in"
NOQ = "the release gives no sales range for the next quarter"
G = {   # release: (year, GAAP EPS range, its row or sentence, the adjusted range and its sentence, the year's sales range excluding currency and its sentence, the next quarter's)
    "Q4 FY17": (2018, (2.25, 2.38), "Diluted Earnings per Share — GAAP | $0.45 - $0.49 | $2.25 - $2.38",
                (2.72, 2.80), "The company expects earnings from continuing operations, before special items, of $2.72 to $2.80 per diluted share.",
                (4, 4), "For full-year 2018, Baxter expects sales growth of 6 to 7 percent on a reported basis and approximately 4 percent on both a constant currency and operational basis.",
                (1, 2), "For the first quarter, the company expects sales growth of approximately 5 to 6 percent on a reported basis, or 1 to 2 percent on a constant currency basis."),
    "Q1 FY18": (2018, (2.49, 2.62), "Earnings per Diluted Share - GAAP | $0.59 - $0.61 | $2.49 - $2.62",
                (2.85, 2.93), "Baxter expects adjusted earnings from continuing operations, before special items, of $2.85 to $2.93 per diluted",
                (5, 5), "The company now expects sales growth of approximately 7 to 8 percent on a reported basis, approximately 5 percent on a constant currency basis and 4 to 5 percent on an operational basis",
                (5, 5), "The company expects sales growth of approximately 9 percent on a reported basis, approximately 5 percent on a constant currency basis and 3 to 4 percent on an operational basis"),
    "Q2 FY18": (2018, (2.48, 2.59), "Earnings per Diluted Share - GAAP | $0.56 - $0.60 | $2.48 - $2.59",
                (2.94, 3.00), "The company now expects adjusted earnings from continuing operations, before special items, of $2.94 to $3.00 per diluted share for the full year.",
                (5, 5), "The company continues to expect sales growth of approximately 5 percent on a constant currency basis and 4 to 5 percent on an operational basis",
                (3, 4), "The company expects sales growth of approximately 3 percent on a reported basis, approximately 3 to 4 percent on a constant currency basis and 3 to 4 percent on an operational basis"),
    "Q3 FY18": (2018, (2.90, 2.94), "Earnings per Diluted Share — GAAP | $0.57 - $0.61 | $2.90 - $2.94",
                (2.98, 3.00), "Baxter expects adjusted earnings from continuing operations, before special items, of $2.98 to $3.00 per diluted share.",
                (4, 4), "The company expects sales growth of approximately 5 percent on a reported basis, approximately 4 percent on a constant currency basis, and approximately 3 percent on an operational basis",
                (3, 4), "The company expects sales growth of approximately 1 percent on a reported basis, approximately 3 to 4 percent on a constant currency basis, and 3 to 4 percent on an operational basis."),
    "Q4 FY18": (2019, (2.69, 2.80), "Earnings per Diluted Share - GAAP | $0.52 - $0.55 | $2.69 - $2.80",
                (3.22, 3.30), "The company expects adjusted earnings from continuing operations, before special items, of $3.22 to $3.30 per diluted share.",
                (2, 3), "Baxter expects sales growth of 0 to 1 percent on a reported basis, 2 to 3 percent on a constant currency basis and 3 to 4 percent on an operational basis.",
                (1, 1), "The company expects sales to decline approximately 3 percent on a reported basis, to increase approximately 1 percent on a constant currency basis and to grow approximately 1 to 2 percent on an operational basis."),
    "Q1 FY19": (2019, (2.77, 2.88), "Earnings per Diluted Share — GAAP | $0.66 - $0.69 | $2.77 - $2.88",
                (3.27, 3.35), "The company now expects adjusted earnings from continuing operations, before special items, of $3.27 to $3.35 per diluted share.",
                (2, 3), "The company continues to expect sales growth of 0 to 1 percent on a reported basis, 2 to 3 percent on a constant currency basis and 3 to 4 percent on an operational basis.",
                (2, 2), "The company expects sales to decline approximately 2 percent on a reported basis, and to grow approximately 2 percent on a constant currency basis and 2 to 3 percent on an operational basis."),
    "Q2 FY19": (2019, (2.81, 2.89), "Earnings per Diluted Share – GAAP | $0.75 - $0.78 | $2.81 - $2.89",
                (3.34, 3.40), "adjusted earnings from continuing operations, before special items, of $3.34 to $3.40 per diluted share",
                (4, 4), "The company now expects sales growth of 1% to 2% on a reported basis, and approximately 4% on both a constant currency and operational basis.",
                (5, 5), "The company expects sales growth of 3% to 4% on a reported basis, and to grow approximately 5% on both a constant currency and operational basis."),
    "Q3 FY19": (2019, None, None, None, None, None, None,
                (5, 5), "For the fourth quarter of 2019, the Company expects sales growth of 3-4% on a reported basis and approximately 5% on a constant currency and operational basis."),
    "Q4 FY19": (2020, None, None, None, None, None, None,
                (5, 6), "The company expects sales growth of 4% to 5% on a reported basis and 5% to 6% on both a constant currency and operational basis."),
    "Q1 FY20": (2020, None, None, None, None, None, None, None, None),
    "Q2 FY20": (2020, (2.40, 2.50), "Earnings per Diluted Share - U.S. GAAP | $2.40 - $2.50",
                (3.00, 3.10), "adjusted earnings, before special items, of $3.00 to $3.10 per share", None, None, None, None),
    "Q3 FY20": (2020, (2.41, 2.44), "Earnings per Diluted Share - U.S. GAAP | $2.41 - $2.44",
                (3.02, 3.05), "adjusted earnings, before special items, of $3.02 to $3.05 per share", None, None, None, None),
    "Q4 FY20": (2021, (2.91, 2.99), "Earnings per Diluted Share - U.S. GAAP | $0.53 - $0.55 | $2.91 - $2.99",
                (3.35, 3.43), "adjusted earnings, before special items, of $3.35 to $3.43 per diluted share",
                (4, 5), "Baxter expects sales growth of 7% to 8% on a reported basis and 4% to 5% on a constant currency basis.", None, None),
    "Q1 FY21": (2021, (2.85, 2.93), "Earnings per Diluted Share - U.S. GAAP | $0.54 - $0.57 | $2.85 - $2.93",
                (3.47, 3.55), "Earnings per Diluted Share - Adjusted | $0.72 - $0.75 | $3.47 - $3.55",
                (5, 6), "The company expects sales growth of 8% to 9% on a reported basis, 5% to 6% on a constant currency basis and 4% to 5% on an operational basis.",
                (8, 9), "The company expects sales growth of 14% to 15% on a reported basis, 8% to 9% on a constant currency basis and 7% to 8% on an operational basis."),
    "Q2 FY21": (2021, (2.82, 2.88), "Earnings per Diluted Share - U.S. GAAP | $0.79 - $0.81 | $2.82 - $2.88",
                (3.49, 3.55), "adjusted earnings, before special items, of $3.49 to $3.55 per diluted share",
                (5, 6), "The company expects sales growth of approximately 8% on a reported basis, 5% to 6% on a constant currency basis and 4% to 5% on an operational basis.",
                (7, 7), "The company expects sales growth of approximately 9% on a reported basis, approximately 7% on a constant currency basis and approximately 6% on an operational basis."),
    "Q3 FY21": (2021, (2.82, 2.86), "Earnings per Diluted Share - U.S. GAAP | $0.75 - $0.79 | $2.82 - $2.86",
                (3.58, 3.62), "adjusted earnings, before special items, of $3.58 to $3.62 per diluted share",
                (5, 6), "The company expects sales growth of 7% to 8% on a reported basis, 5% to 6% on a constant currency basis and 4% to 5% on an operational basis.",
                (4, 5), "The company expects sales growth of 3% to 4% on a reported basis, 4% to 5% on a constant currency basis and 3% to 4% on an operational basis.")}
UNUSED = {   # no EPS range for the year: the company's words
    "Q4 FY19": ("the release gives no guidance for fiscal 2020, 'given the high-degree of uncertainty around any potential negative financial impacts from COVID-19'",
                "At this time, given the high-degree of uncertainty around any potential negative financial impacts from COVID-19, Baxter is not providing guidance for full-year 2020."),
    "Q1 FY20": ("the release gives no guidance for the second quarter or fiscal 2020, 'Given the high-degree of uncertainty around the potential financial impacts from the COVID-19 pandemic'",
                "Given the high-degree of uncertainty around the potential financial impacts from the COVID-19 pandemic on Baxter’s operations, the company is not in a position to provide guidance for the second quarter or full-year 2020 at this time.")}
QUNUSED = {   # no sales range excluding currency for the next quarter in numbers: the company's words
    "Q1 FY20": (NOQ + " or the year", UNUSED["Q1 FY20"][1]),
    "Q2 FY20": (NOQ + ", and the year's growth excluding currency in words only ('flat to up low single digits')",
                "Baxter expects sales growth compared to the prior-year period to be between -1% to 1% on a reported basis and to be flat to up low single digits on both a constant currency and operational basis."),
    "Q3 FY20": (NOQ + ", and the year's growth in words only ('up low single digits')",
                "Baxter expects sales growth compared to the prior-year period to be up low single digits on a reported, constant currency and operational basis."),
    "Q4 FY20": ("the release gives the next quarter's growth excluding currency in words only ('decline low single digits')",
                "The company expects sales growth of approximately 3% on a reported basis and sales to decline low single digits on a constant currency basis.")}
GUIDES = []
for q in QS:
    fy, er, eq, ar, aq, yr, yq, qr, qq = G[q]
    p = RP[q]
    g = {"fy": fy, "published": pub_of(RS[q]), "source": RS[q], "doc": f"{q} release"}
    if er:
        g.update(eps_guide=list(er), eps_guide_note=SPL, eps_quote=quote(p, eq))
        assert all(f"${x:.2f}" in eq for x in er), q
    elif q in UNUSED:
        g["eps_unused"], g["eps_quote"] = UNUSED[q][0], quote(p, UNUSED[q][1])
    if ar:
        g.update(eps_guide_amort=list(ar), eps_amort_quote=quote(p, aq))
        assert all(f"${x:.2f}" in aq for x in ar), q
    if yr:
        g.update(rev_guide_cc=list(yr), rev_quote=quote(p, yq))
        assert all(re.search(rf"\b{x}\b", yq) for x in yr), q
    if qr:
        g.update(q_guide_cc=list(qr), q_period=nxt(q), q_quote=quote(p, qq))
        assert all(re.search(rf"\b{x}\b", qq) for x in qr), q
    else:
        g["q_unused"], g["q_quote"] = QUNUSED[q][0], quote(p, QUNUSED[q][1])
    GUIDES.append(g)
assert "guidance" not in " ".join(re.findall(r"[^.]*2019 (?:GAAP )?earnings per share[^.]*", text(RP[PRE])[0])) and "withdraw" not in text(RP[PRE])[0].lower()      # the EPS range of July 2019 is not withdrawn
DEBT = "After giving effect to that debt extinguishment loss, Baxter’s full year 2020 U.S. GAAP diluted earnings per share guidance is now $2.25 to $2.28 per share."
GUIDES.append({"fy": 2020, "published": pub_of("BX109"), "source": "BX109", "doc": "8-K of 2020-11-06", "eps_guide": [2.25, 2.28],
               "eps_guide_note": SPL + ", a loss of about $0.16 on redeemed notes among them", "eps_quote": quote(E8("BX109"), DEBT)})
quote(E8("BX109"), "approximately $85 million, or $0.16 per diluted share, on an after-tax basis")
GUIDES.sort(key=lambda g: g["published"])

# ── notices: company statements that change no field; 'deal' stays in its latest stage, the others until the next 10-K ───────
NOTICES = [
    {"published": pub_of("BX106"), "source": "BX106", "topic": "pension", "text": "The 8-K of 2019-10-09 on a pension settlement charge due in the fourth quarter, which it takes up in no EPS range",
     "quote": quote(E8("BX106"), "The Company expects to recognize a non-cash pension settlement charge of approximately $750 million (approximately $565 million, or $1.09 per diluted share, on an after-tax basis) as a special item in the fourth quarter of 2019.")},
    {"published": pub_of(RS[PRE]), "source": RS[PRE], "topic": "investigation", "text": "The release of 2019-10-24 on past non-operating income",
     "quote": quote(RP[PRE], "The investigation is not limited to these periods and any subsequent adjustments to previously reported foreign exchange gains and losses may alter those non-operating income results.")},
    {"published": pub_of("BX107"), "source": "BX107", "topic": "preliminary", "text": "The 8-K of 2020-01-13 on fiscal 2019 and 2020, preliminary, no EPS",
     "quote": quote(E8("BX107", "EX-99"), "Fourth-quarter net sales of $3.0 billion increased 7% on a reported basis and 9% on an operational basis") + "'; '" +
              quote(E8("BX107", "EX-99"), "For full-year 2020, the company expects net sales growth of 4% to 5% on both a reported and constant currency basis.")},
    {"published": pub_of("BX108"), "source": "BX108", "topic": "reliance",
     "text": "The 8-K of 2020-02-13 says that the statements for 2016 to 2018 and for the first half of 2019 'should no longer be relied upon', and gives no corrected EPS, so the last published figures stand here",
     "quote": quote(E8("BX108"), "should no longer be relied upon because of misstatements to the Company’s previously reported foreign exchange gains and losses")},
    {"published": pub_of("BX110"), "source": "BX110", "topic": "deal", "text": "An agreement of 2021-09-01 to buy Hillrom, not in any figure or guide here",
     "quote": quote(E8("BX110", "EX-99.1"), "The transaction is expected to close by early 2022.")},
    {"published": pub_of("BX111"), "source": "BX111", "topic": "deal", "text": "Hillrom, bought on 2021-12-13, is in no figure or guide here",
     "quote": quote(E8("BX111", "EX-99.1"), "Baxter paid $156.00 in cash for each outstanding share of Hillrom common stock for a purchase price of $10.5 billion (based on Hillrom share counts at closing).")}]
rows_ = [re.sub(r"\s+", " ", l.strip()) for l in text(E8("BX108"))[1]]
PRETAX = {y: next(l for l in rows_ if l.startswith(f"{y} | ")) for y in (2016, 2017, 2018)}      # the corrections the 8-K estimates, before tax (no EPS)
assert [PRETAX[y].split(" | ")[-1] for y in PRETAX] == ["4,914", "1,100", "1,616"]

# ── the history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────
WHY = {2017: "Baxter International Inc., through its subsidiaries, provides a broad portfolio of essential healthcare products across its portfolio, including acute and chronic dialysis "
             "therapies; sterile intravenous (IV) solutions; infusion systems and devices; parenteral nutrition therapies; inhaled anesthetics; generic injectable pharmaceuticals; and surgical "
             "hemostat and sealant products."}
WHY[2018] = WHY[2019] = WHY[2020] = WHY[2017].replace(" across its portfolio", "")
RISK = {2017: "If reimbursement or other payment for our current or future products is reduced or modified in the United States or abroad"}
RISK[2018] = RISK[2019] = RISK[2020] = "If reimbursement or other payment for our current or future products is reduced or modified in the United States or in foreign countries"
BUY = {2017: ("in 2017 the company repurchased 9.2 million shares through cash repurchases", "9.2 million shares repurchased in 2017"),
       2018: ("in 2018 the company repurchased 35.8 million shares through cash repurchases", "35.8 million shares repurchased in 2018"),
       2019: ("in 2019 we repurchased 16.5 million shares through cash repurchases", "16.5 million shares repurchased in 2019"),
       2020: ("in 2020 we repurchased 6.3 million shares through cash repurchases", "6.3 million shares repurchased in 2020")}
DIVV = {2017: (0.16, "Baxter’s board of directors declared a quarterly dividend of $0.16 per share in November of 2017"),
        2018: (0.19, "Baxter’s Board of Directors declared a quarterly dividend of $0.19 per share in November of 2018"),
        2019: (0.22, "Our Board of Directors declared a quarterly dividend of $0.22 per share in November of 2019"),
        2020: (0.245, "Our Board of Directors declared a quarterly dividend of $0.245 per share in November of 2020")}
CLOUDQ = {y: "The increasing use and evolution of technology, including cloud-based computing, and reliance on third parties creates additional opportunities" for y in (2017, 2018, 2019)}
CLOUDQ[2020] = "The continuing evolution of technology we use, including cloud-based computing, and reliance on third parties creates additional opportunities"
CLIMQ = "responding to the challenges of climate change through innovative greenhouse gas emissions-reduction programs"
CAPQ = {2017: "Capital expenditures relating to continuing operations totaled $634 million in 2017", 2018: "Capital expenditures relating to continuing operations totaled $681 million",
        2019: "capital expenditures of $696 million", 2020: "capital expenditures of $709 million"}
LINE = "Dialysis products and therapies, intravenous solutions, infusion systems, parenteral nutrition, inhaled anesthetics, generic injectable drugs and surgical products"
THEMES = lambda y: {
    "CLOUD": f"the FY{y} 10-K names cloud-based computing as a risk to the security of its data, not as a rival to its products",
    "ECOMMERCE": "it has no word on electronic commerce", "STREAMING": "none on streaming",
    "ENERGY_TRANSITION": "it names climate change only for the emissions of its own plants and transport", "EV": "it does not name electric vehicles", "CRYPTO": "nor cryptocurrency"}
E = {int(y): (e, b16["eps_sources"][y]) for y, e in b16["eps_normalized"].items()}
rev, rep, shs = ({int(y): x for y, x in b16[k].items()} for k in ("revenue_usd_b", "eps_reported", "diluted_shares_m"))
shs_pub = {int(y): d for y, d in b16["shares_published"].items()}
VINT = []


def units(p, names, total):
    out = []
    for s in names:
        v = line(p, s, 0, lambda a: len(a) >= 3 and a[0] > 90 and a[1] > 90)[0]
        out.append([s, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in out) - total / 1000) < 0.0015, (p, out, total)
    return out


for fy in YEARS:
    yrs = range(fy - 9, fy + 1)
    rep.update({y: x["eps"] for y, x in five[fy].items()})
    rev.update({y: round(x["sales"] / 1000, 4) for y, x in five[fy].items()})
    shs.update({y: x["sh"] for y, x in IS[fy].items()})
    shs_pub.update({y: pub_of(SID[fy]) for y in IS[fy]})
    E.update({y: (x["eps"], SID[fy]) for y, x in five[fy].items()})
    out = {2013: EX13, 2016: EX16.format(f"{five[fy][2016]['eps']:.2f}", SID[fy])}
    use = [y for y in yrs if y not in out]
    cur, prev = IS[fy][fy], IS[fy][fy - 1]
    groups = units(D[fy], ["Nutrition" if s == "Clinical Nutrition" and fy == 2017 else s for s in UNITS], cur["sales"])
    tb, tpc, _, _ = line(D[fy], "Total Baxter")
    assert tb[:2] == [cur["sales"], prev["sales"]] and len(tpc) == 4 and abs(tpc[0] - pct1(prev["sales"], cur["sales"])) <= 0.55, (fy, tb, tpc)
    cc = tpc[2]                                            # at constant currency rates, this year
    for s in (WHY[fy], RISK[fy], BUY[fy][0], DIVV[fy][1], CLOUDQ[fy], CLIMQ, CAPQ[fy]):
        quote(D[fy], s)
    low_ = text(D[fy])[0].lower()
    assert "cyclical" not in low_ and not re.search(r"\be-?commerce|electronic commerce|online (sales|retail|channel)|streaming|oil and gas|fossil|\bcoal\b|electric vehicle|crypto|bitcoin|blockchain", low_), fy
    ocf = row(D[fy], "Cash flows from operations – continuing operations", 0, lambda a: len(a) == 3)[0][0]
    cap = float(re.search(r"\$(\d+) million", CAPQ[fy]).group(1))
    adj = [y for y in use if y <= 2010]
    gaap = [y for y in use if y > 2010]
    txt = "diluted EPS from continuing operations. "
    if adj:
        txt += "At the company's figure without the one-off items each filing lists: " + ", ".join(f"{F(y)} ${E[y][0]:.2f} ({E[y][1]})" for y in adj) + ". "
    txt += ("As reported: " + ", ".join(f"{F(y)} ${E[y][0]:.2f} ({E[y][1]})" for y in gaap) +
            f"; from 2014 the company's adjusted figure also leaves out the amortization of intangible assets, so it is not used. The years from FY11 are without {GONE}, as the 10-Ks give them")
    if adj:
        txt += f"; the {'years' if len(adj) > 1 else 'year'} before FY11 {'hold' if len(adj) > 1 else 'holds'} that business"
    if fy >= 2019:
        txt += (". The FY2019 10-K restates FY15 to FY18 for misstated foreign exchange gains and other items: " +
                ", ".join(f"{F(y)} ${b:.2f} for ${a:.2f}" for y, (a, b) in RES.items()) + ("; FY14 and earlier are as last reported" if fy == 2019 else "; FY11 to FY14 are as last reported"))
    txt += "".join(f". {t}" for t in out.values()) + ". As reported in every year: " + ", ".join(f"{F(y)} ${rep[y]:.2f}" for y in yrs)
    ids = {SID[z] for z in YEARS if z <= fy} | {E[y][1] for y in use} | set(re.findall(r"BX\d+", EX13)) | {
        next(v["source"] for v in BASE["history_vintages"] if v["fy_label"] == F(y)) for y in adj}
    v = {
        "fy_label": F(fy), "published": pub_of(SID[fy]), "source": SID[fy], "sources": sorted(ids, key=lambda s: int(s[2:])),
        "company": "Baxter International Inc.", "exchange": "NYSE", "business_line": LINE,
        "eps_normalized": {str(y): E[y][0] for y in use}, "eps_reported": {str(y): rep[y] for y in yrs},
        "eps_published": {str(y): pub_of(E[y][1]) for y in use}, "eps_sources": {str(y): E[y][1] for y in use},
        "revenue_usd_b": {str(y): rev[y] for y in yrs},
        "diluted_shares_m": {str(y): shs[y] for y in yrs}, "shares_published": {str(y): shs_pub[y] for y in yrs},
        "normalization": txt,
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of sales, on net sales, as reported ({SID[fy]})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} income tax expense on income before income taxes ({SID[fy]})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]), "prev_fy_cc_growth": cc,
        "prev_fy_cc_note": f"{F(fy)} net sales growth at constant currency rates, as the 10-K prints it ({SID[fy]})",
        "dividend_annual": round(DIVV[fy][0] * 4, 4), "dividend_note": f"four times the quarterly rate: '{DIVV[fy][1]}' ({SID[fy]})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": BUY[fy][1], "groups": groups, "groups_basis": f"FY{fy} net sales by business",
        "why": f"'{WHY[fy].rstrip('.')}' ({SID[fy]}); the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "pe_window_start": None, "theme_notes": THEMES(fy), "eps_excluded": {str(y): t for y, t in out.items()}, "without": GONE}
    VINT.append(v)

# ── dividends declared between 10-Ks: the first filing that states each rate ─────────────────────────────────────────────────
DIVS = [{"published": pub_of(TQ[q][1]), "source": TQ[q][1], "quarterly": v, "quote": quote(QP[q], s), "note": "the quarterly rate, as the 10-Q states it"}
        for q, v, s in (("Q2 FY18", 0.19, "the company increased the quarterly dividend rate from $0.16 to $0.19 per share for quarterly dividends declared beginning May 2018"),
                        ("Q2 FY19", 0.22, "Cash dividends declared per common share for the three and six months ended June 30, 2019 were $0.22 and $0.41, respectively."),
                        ("Q2 FY20", 0.245, "Cash dividends declared per share for the three and six months ended June 30, 2020 were $0.245 and $0.465, respectively."),
                        ("Q2 FY21", 0.28, "Cash dividends declared per share for the three and six months ended June 30, 2021 were $0.28 and $0.525, respectively."))]
for q, prev_q, v in (("Q2 FY18", "Q1 FY18", "0.19"), ("Q2 FY19", "Q1 FY19", "0.22"), ("Q2 FY20", "Q1 FY20", "0.245"), ("Q2 FY21", "Q1 FY21", "0.28")):
    for p in (QP[prev_q], RP[prev_q], RP[q]):              # no earlier release or 10-Q states the new rate as a dividend
        assert not re.search(rf"(?i)dividend[^.|]{{0,120}}\$?{re.escape(v)} per share|dividends? declared[^|]{{0,120}}\${re.escape(v)}\b", text(p)[0]), (q, p)

# ── two recast 8-Ks, each a vintage of its own day ───────────────────────────────────────────────────────────────────────────
v = copy.deepcopy(VINT[0])
c = R17[2017]
d = DIVS[0]
v.update(published=pub_of("BX104"), source="BX104", sources=v["sources"] + ["BX104", d["source"]], prev_fy_gross_margin=margin(c["cost"], c["sales"]),
         prev_fy_gross_margin_note="FY17 net sales less cost of sales, on net sales, as recast for a pension accounting standard (BX104)",
         dividend_annual=round(d["quarterly"] * 4, 4), dividend_note=f"four times the quarterly rate: '{d['quote']}' ({d['source']})")
assert d["published"] < v["published"]
VINT.insert(1, v)
v = copy.deepcopy(VINT[-1])
v.update(published=pub_of("BX105"), source="BX105", sources=v["sources"] + ["BX105"],
         groups=units(E8("BX105", "EX-99"), UNITS[:-1] + ["BioPharma Solutions", "Other"], IS[2020][2020]["sales"]), groups_basis="FY2020 net sales by product category, as recast (BX105)")
assert statement(E8("BX105", "EX-99"), (2020, 2019, 2018)) == IS[2020]
VINT.append(v)
assert [v["published"] for v in VINT] == sorted(v["published"] for v in VINT)

facts = {"_doc": "Baxter International Inc. (NYSE: BAX, CIK 10456): dated facts for the 2008-2021 retrospective, generated by retro/generators/bax/gen_bax.py, "
                 "gen_bax_2010.py, gen_bax_2014.py and gen_bax_2018.py from the company's own filings; every value carries its source and the source's publication date (EDGAR acceptance time). "
                 "Read by retro/build_bax.py.", **copy.deepcopy(BASE)}
facts["sources"].update(dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))))
for k, x in (("history_vintages", VINT), ("prints", PRINTS), ("guides", GUIDES), ("dividends", DIVS)):
    facts[k] = facts[k] + x
facts.update(notices=NOTICES)
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
with open(os.path.join(SP, "checklist_bax_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints; checklist {sum(map(len, CHECK.values()))} strings")
for v in VINT:
    print({k: v.get(k) for k in ("fy_label", "published", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "groups", "prev_fy_gross_margin", "prev_fy_sales_growth", "prev_fy_cc_growth", "tax_rate", "fcf_b", "dividend_annual", "sources")})
for p in PRINTS:
    print({k: p.get(k) for k in ("quarter", "published", "sales_pct", "cc_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release")})
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if k != "rows"})
