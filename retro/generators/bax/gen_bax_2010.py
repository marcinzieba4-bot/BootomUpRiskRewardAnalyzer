#!/usr/bin/env python3
"""Extend retro/facts/BAX.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_bax.py: each raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own filing;
the row or sentence goes to the verbatim checklist; every rate, margin and change is computed. Downloads (outside the repo):

    python3 retro/tools/edgar.py index 10456 <dir>
    python3 retro/tools/edgar.py fetch 10456 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A

    python3 -I retro/generators/bax/gen_bax_2010.py <dir> [--check]    # -> retro/facts/BAX.json, <dir>/checklist_bax_2010.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_bax_2010.json

The script loads the sheet on disk, drops what a later generator or an earlier run of this one added (everything published after
2009-12-31) and requires the rest to be the sheet of gen_bax.py, by its digest. --check compares instead of writing. What the range reads
and decides is in retro/README.md, "BAX 2010-2013".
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
START, CUT, CIK = "2009-12-31", "2013-12-31", 10456
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("BAX")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
OUT = os.path.join(REPO, "retro", "facts", "BAX.json")
BASE_SHA = "59b3c4602d8fbb6d4d067faee73fc74f3bb479785bdb025b945c8b192ce5fb0b"      # the 2008-2009 sheet of gen_bax.py, without its _doc


# ── the 2008-2009 sheet, every fact unchanged ────────────────────────────────────────────────────────────────────────────────
def base_of(sheet):
    b = copy.deepcopy(sheet)
    b.pop("_doc")
    b["sources"] = {k: v for k, v in b["sources"].items() if v["published"] <= START}
    for k in ("listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events"):
        b[k] = [x for x in b[k] if x["published"] <= START]
    return b


digest = lambda b: hashlib.sha256(json.dumps(b, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
with open(OUT, encoding="utf-8") as fh:
    BASE = base_of(json.load(fh))
assert digest(BASE) == BASE_SHA, ("the 2008-2009 facts differ from gen_bax.py's sheet", digest(BASE))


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
YEARS = (2009, 2010, 2011, 2012)
TK = {2009: "0000950123-10-015380", 2010: "0000950123-11-017190", 2011: "0001193125-12-075661", 2012: "0001193125-13-069609"}
SID = {**{y: f"BX{y - 1996}" for y in range(1997, 2009)}, **{y: f"BX{y - 1981}" for y in YEARS}}
D = {}
for y in YEARS:
    D[y] = path(TK[y], "10-K__")
    src(SID[y], TK[y], f"FY{y} 10-K", f"history vintage fiscal {y}: net sales, cost, shares, segments, cash flows, dividend")
REL = {"Q4 FY09": "0000950123-10-005908", "Q1 FY10": "0000950123-10-036940", "Q2 FY10": "0000950123-10-067067", "Q3 FY10": "0000950123-10-094737",
       "Q4 FY10": "0000950123-11-005791", "Q1 FY11": "0000950123-11-037515", "Q2 FY11": "0000950123-11-066998", "Q3 FY11": "0001193125-11-275447",
       "Q4 FY11": "0001193125-12-024218", "Q1 FY12": "0001193125-12-169508", "Q2 FY12": "0001193125-12-306832", "Q3 FY12": "0001193125-12-426617",
       "Q4 FY12": "0001193125-13-021434", "Q1 FY13": "0001193125-13-159859", "Q2 FY13": "0001193125-13-293678", "Q3 FY13": "0001193125-13-401674"}
RS, RP = {}, {}
for i, (q, acc) in enumerate(REL.items(), 32):
    RP[q] = path(acc, "EX-99")
    RS[q] = src(f"BX{i}", acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99",
                f"{q} print: net sales, cost, growth at constant currency, BioScience sales, diluted EPS as reported and without special items; "
                "the guides for the next quarter and the year")
TQ = {"Q1 FY10": ("0000950123-10-047224", "BX48"), "Q2 FY10": ("0000950123-10-072736", None), "Q3 FY10": ("0000950123-10-100201", "BX49"),
      "Q1 FY11": ("0000950123-11-043980", None), "Q2 FY11": ("0000950123-11-071686", None), "Q3 FY11": ("0001193125-11-292928", None),
      "Q1 FY12": ("0001193125-12-208951", None), "Q2 FY12": ("0001193125-12-332239", "BX50"), "Q3 FY12": ("0001193125-12-446929", None),
      "Q1 FY13": ("0001193125-13-192685", None), "Q2 FY13": ("0001193125-13-312869", "BX51"), "Q3 FY13": ("0001193125-13-418807", None)}
QP = {q: path(acc, "10-Q__") for q, (acc, _) in TQ.items()}
QWHY = {"BX48": "the quarter with the charge for the recall of infusion pumps in net sales and cost of sales",
        "BX49": "the quarter's diluted EPS with the impairment of the generic injectables business", "BX50": "the quarterly dividend declared in July 2012",
        "BX51": "the quarterly dividend declared in May 2013"}
for q, (acc, sid) in TQ.items():
    if sid:
        src(sid, acc, f"10-Q of {q}", QWHY[sid])

# ── the 10-Ks' five-year tables and statements ───────────────────────────────────────────────────────────────────────────────
five, IS = {}, {}
for y in YEARS:
    k0 = next(k for k, l in enumerate(text(D[y])[1]) if l.startswith("Operating Results |"))
    v = row(D[y], "Operating Results", k0)[0]
    e = row(D[y], "Diluted", k0)[0]
    assert len(v) == len(e) == 5, (y, v, e)
    five[y] = {y - k: {"sales": a, "eps": b} for k, (a, b) in enumerate(zip(v, e))}
    c, _, _, kc = row(D[y], "Cost of sales", k0, lambda a: len(a) == 3)
    s, _, _, ks = row(D[y], "Net sales", kc - 1)
    assert ks == kc - 1, y
    pt, tx = row(D[y], "Income before income taxes", kc)[0], row(D[y], "Income tax expense", kc)[0]
    sh = row(D[y], "Diluted", kc, lambda a: a[0] > 250)[0]
    IS[y] = {y - k: {"sales": s[k], "cost": c[k], "sh": sh[k], "pretax": pt[k], "tax": tx[k]} for k in range(3)}
    assert s == v[:3], (y, s, v)
for y in YEARS[1:]:                                     # no 10-K of the range restates an earlier year's net sales, cost, shares or reported EPS
    for z in five[y]:
        if z in five[y - 1]:
            assert five[y][z] == five[y - 1][z], (y, z)
    for z in IS[y]:
        if z in IS[y - 1]:
            assert IS[y][z] == IS[y - 1][z], (y, z)
assert five[2009][2008] == {"sales": BASE["history_vintages"][-1]["revenue_usd_b"]["2008"] * 1000, "eps": BASE["history_vintages"][-1]["eps_reported"]["2008"]}

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
REP = "diluted EPS as reported ({})"
ADJ = "adjusted diluted EPS, without {} ({} as reported)"
NOTE = {
    "Q4 FY09": ADJ.format("a cost optimization charge", "$0.94"),
    "Q1 FY10": ADJ.format("a deferred tax charge after the U.S. health-care reform law", "$0.86"),
    "Q2 FY10": ADJ.format("a write-down of receivables in Greece", "$0.90"),
    "Q3 FY10": REP.format("no special item in the quarter; the year-ago quarter without its impairment and infusion pump charges"),
    "Q4 FY10": ADJ.format("business optimization, litigation and in-process research and development charges", "$0.72"),
    "Q1 FY11": REP.format("no special item in the quarter; the year-ago quarter without its infusion pump recall and deferred tax charges"),
    "Q2 FY11": REP.format("no special item in the quarter; the year-ago quarter without its write-down of receivables in Greece"),
    "Q3 FY11": ADJ.format("a litigation and rebate charge", "$1.01"),
    "Q4 FY11": ADJ.format("business optimization, impairment and other charges", "$0.82"),
    "Q1 FY12": ADJ.format("business development charges and a larger gain on milestone payments", "$1.04"),
    "Q2 FY12": ADJ.format("a business development charge and larger gains on reserve adjustments", "$1.19"),
    "Q3 FY12": ADJ.format("a business development charge", "$1.06"),
    "Q4 FY12": ADJ.format("pension settlement and business optimization charges", "$0.89"),
    "Q1 FY13": ADJ.format("costs of the planned Gambro acquisition and currency items", "$1.00"),
    "Q2 FY13": ADJ.format("costs of the planned Gambro acquisition, currency items and a business optimization gain", "$1.07"),
    "Q3 FY13": ADJ.format("costs of the Gambro acquisition, tax and legal reserves, a business development charge and currency items", "$0.99"),
}
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
AD = r"ADJUSTED DILUTED EPS.*"


def line(p, name, k=0):
    """A business line of the sales tables: the row as reported (`- GAAP`) where the release prints an adjusted one beside it."""
    try:
        return row(p, rf"{name} [-–] GAAP( \d(,\d)?)?", k)
    except AssertionError:
        return row(p, rf"{name}( \d(,\d)?)?", k)


def derive(p):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"], bio_pct=pct1(r["bio_prior_m"], r["bio_m"]),
             bio_cc_pct=r["bio_cc_pct"], gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"],
             eps_pct=pct1(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])


PRINTS = []
for q, acc in REL.items():
    p, sid, qn, fy = RP[q], RS[q], int(q[1]), 2000 + int(q[5:])
    s, _, rs, k = row(p, "NET SALES")
    c, _, rc, _ = row(p, "COST OF SALES", k)
    rep, _, rrep, _ = row(p, "DILUTED EPS", k)
    sh, _, rsh, _ = row(p, "Diluted", k, lambda a: a[0] > 250)
    e, _, reps, ke = row(p, AD, k)
    tot, tpc, rtot, _ = line(p, "Total Baxter")
    bio, bpc, rbio, _ = line(p, "Total BioScience")
    assert ke < k + 40 and tot[:2] == s[:2], (q, tot, s)
    assert abs(tpc[0] - pct1(s[1], s[0])) <= 0.55 and abs(bpc[0] - pct1(bio[1], bio[0])) <= 0.55, (q, tpc, bpc)
    assert f"${rep[0]:.2f} as reported" in NOTE[q] or (e[0] == rep[0] and NOTE[q].startswith("diluted EPS as reported")), (q, rep, e, NOTE[q])
    day, when = pub(acc)
    assert "before the open" in when, (q, when)
    released = re.search(r"DEERFIELD, Ill\., ([A-Z][a-z]+\.? \d{1,2}), \d{4}", text(p)[0]).group(1)
    call = re.search(r"beginning at (\d:\d\d [ap]\.m\.) (C[SD]T)", text(p)[0])
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {released}, {day[:4]} before the open (webcast {call.group(1)} {call.group(2)})",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "cc_pct": tpc[1], "bio_m": bio[0], "bio_prior_m": bio[1],
                  "bio_cc_pct": bpc[1], "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": rep[0], "eps_reported_prior": rep[1], "dil_sh_m": sh[0]},
          "rows": [rs, rc, rtot, rbio, reps, rsh], "next_print": f"{nxt(q)} print", "note": NOTE[q]}
    if qn == 4:
        s2, _, r2, k2 = row(p, "NET SALES", k + 1, lambda a: a[0] > 10000)
        c2, _, r3, _ = row(p, "COST OF SALES", k2)
        pt, _, rpt, _ = row(p, "PRE-TAX INCOME", k2)
        tx, _, rtx, _ = row(p, "INCOME TAX EXPENSE", k2)
        g2, _, rg2, _ = row(p, "DILUTED EPS", k2)
        d2, _, rd2, _ = row(p, "Diluted", k2, lambda a: a[0] > 250)
        e2, _, re2, k3 = row(p, AD, k2)
        assert k3 < k2 + 40, q
        groups = []
        for nm in ["BioScience"] + (["Medication Delivery", "Renal"] if fy <= 2010 else ["Medical Products"]) + (["Transfusion Therapies"] if fy <= 2011 else []):
            v = line(p, nm if nm == "Transfusion Therapies" else f"Total {nm}")[0]
            assert len(v) == 4, (q, nm, v)
            groups.append([nm, round(v[2] / 1000, 4), pct1(v[3], v[2])])
        assert abs(sum(g[1] for g in groups) - s2[0] / 1000) < 0.0015, (q, groups, s2)
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": e2[0], "revenue_usd_b": round(s2[0] / 1000, 4), "diluted_shares_m": d2[0],
            "gross_margin": margin(c2[0], s2[0]), "pretax_margin": round(pt[0] / s2[0] * 100, 2),
            "pretax_margin_note": f"{F(fy)} pre-tax income on net sales, as reported (charges in)",
            "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{F(fy)} income tax expense on pre-tax income",
            "sales_growth": pct1(s2[1], s2[0]), "cc_growth": tpc[3], "groups": groups, "groups_basis": f"FY{fy} net sales by business",
            "normalization_note": f"{F(fy)} the {q} release's adjusted diluted EPS ${e2[0]:.2f}, without the special items it lists (${g2[0]:.2f} as reported)",
            "rows": [r2, r3, rpt, rtx, rd2, re2, rg2]}
        x = IS[fy][fy]
        assert (s2[0], c2[0], d2[0], g2[0], pt[0], tx[0]) == (x["sales"], x["cost"], x["sh"], five[fy][fy]["eps"], x["pretax"], x["tax"]), (q, "the release and the 10-K differ")
        assert e2[0] < 2 * g2[0] and g2[0] < 2 * e2[0], (q, "the one-off test or its mirror")
        assert e2[1] == (PRINTS[-4]["fy_actual"]["eps_normalized"] if fy > 2009 else 3.38), (q, "the year-ago figure without special items changed")
    derive(pr)
    PRINTS.append(pr)

# ── two quarters their own 10-Qs report differently from the release (the GOOG encoding); every other 10-Q agrees with its release ───────
quote(QP["Q1 FY10"], "Included as a reduction to net sales in the first quarter of 2010 was $213 million of the company's $588 million charge related to the recall of COLLEAGUE infusion pumps from the U.S. market.")
quote(QP["Q1 FY10"], "Foreign currency favorably impacted net sales growth by 6 percentage points in the first quarter of 2010")
quote(QP["Q3 FY10"], "resulting in a $112 million impairment charge in the third quarter of 2010")
quote(QP["Q3 FY10"], "On October 29, 2010, the company entered into a definitive agreement to divest its U.S. generic injectables business to Hikma Pharmaceuticals PLC (Hikma).")
for pr in PRINTS:
    q = pr["quarter"]
    if pr["q"] == 4:
        continue
    p, r = QP[q], pr["raw"]
    s, _, rs, k = row(p, "Net sales")
    c, _, rc, _ = row(p, "Cost of sales", k)
    e, _, re_, _ = row(p, "Diluted", k)
    now = (s[0], s[1], c[0], c[1], e[0], e[1])
    was = tuple(r[x] for x in ("rev_m", "rev_prior_m", "cost_m", "cost_prior_m", "eps_reported", "eps_reported_prior"))
    if q not in ("Q1 FY10", "Q3 FY10"):
        assert now == was, (q, "a 10-Q that differs from its release", now, was)
        continue
    raw = dict(r, rev_m=s[0], cost_m=c[0], eps_reported=e[0])
    assert now[1] == was[1] and now[3] == was[3] and now[5] == was[5] and now != was
    x = {"published": pub_of(TQ[q][1]), "source": TQ[q][1], "raw": raw, "rows": [rs, rc, re_]}
    if q == "Q1 FY10":
        assert (r["rev_m"] - s[0], c[0] - r["cost_m"]) == (213, 375)
        t, tp, rt, _ = row(p, "Total net sales", k)
        assert tp == [4.0] and t[0] == s[0]
        raw["cc_pct"] = tp[0] - 6                       # the 10-Q's growth less the points of currency it states
        x["rows"].append(rt)
        x["note"] = ADJ.format("the infusion pump recall charge and a deferred tax charge", "$(0.11)") + "; the 10-Q takes the recall into net sales and cost of sales"
    else:
        assert s[0] == r["rev_m"] and c[0] == r["cost_m"]
        x["note"] = ADJ.format("an impairment of the U.S. generic injectables business, booked with the 10-Q", f"${e[0]:.2f}")
    derive(x)
    pr["restated"] = [x]
last_raw = lambda p: (p.get("restated") or [p])[-1]["raw"]
ALLP = BASE["prints"] + PRINTS
for i, p in enumerate(ALLP):
    if i >= 4 and p in PRINTS:                             # each year-ago column is that quarter's own release, or its 10-Q where that differs
        r, o = p["raw"], last_raw(ALLP[i - 4])
        for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("bio_prior_m", "bio_m"), ("eps_q_prior", "eps_q"), ("eps_reported_prior", "eps_reported")):
            assert r[a] == o[b], (p["quarter"], a, r[a], o[b])

# ── the guides: every release guides the next quarter and the fiscal year ────────────────────────────────────────────────────
G = [  # release, fiscal year guided, EPS range, its sentence, year's sales range, its sentence, next quarter's sales range, its sentence
    ("Q4 FY09", 2010, (4.20, 4.28), "The company also expects earnings per diluted share of $4.20 to $4.28, before any special items",
     (5, 7), "For full-year 2010, Baxter expects sales, excluding the impact of foreign exchange, to grow 5 to 7 percent.",
     (5, 7), "For the first quarter of 2010, Baxter expects sales growth, excluding the impact of foreign exchange, of approximately 5 to 7 percent."),
    ("Q1 FY10", 2010, (3.92, 4.00), "earnings, before any special items, of $3.92 to $4.00 per diluted share",
     (1, 3), "For full-year 2010, Baxter’s revised outlook includes sales growth, excluding the impact of foreign exchange, of 1 to 3 percent",
     (0, 2), "For the second quarter of 2010, the company expects sales growth, excluding the impact of foreign exchange, of 0 to 2 percent"),
    ("Q2 FY10", 2010, (3.93, 3.98), "earnings of $3.93 to $3.98 per diluted share, before any special items",
     (1, 3), "For full-year 2010, Baxter’s outlook includes sales growth of 1 to 3 percent, excluding the impact of foreign exchange and the first quarter COLLEAGUE",
     (1, 3), "For the third quarter of 2010, the company expects sales growth of 1 to 3 percent, excluding the impact of foreign currency"),
    ("Q3 FY10", 2010, (3.96, 3.98), "earnings of $3.96 to $3.98 per diluted share, before any special items",
     (2, 3), "For full-year 2010, Baxter’s outlook now includes sales growth of 2 to 3 percent, excluding the impact of foreign exchange and the first quarter COLLEAGUE adjustment",
     (1, 2), "For the fourth quarter of 2010, the company expects sales growth of 1 to 2 percent, excluding the impact of foreign currency"),
    ("Q4 FY10", 2011, (4.15, 4.25), "Baxter expects earnings of $4.15 to $4.25 per diluted share, before any special items",
     (2, 3), "For full-year 2011, Baxter expects sales growth of 2 to 3 percent, excluding",
     (2, 3), "For the first quarter of 2011, the company expects sales growth of 2 to 3 percent, excluding the impact of foreign currency"),
    ("Q1 FY11", 2011, (4.20, 4.28), "earnings per diluted share, before special items, of $4.20 to $4.28 per diluted share",
     (3, 4), "For full-year 2011, Baxter now expects to achieve sales growth, excluding the impact of foreign currency, of 3 to 4 percent",
     (4, 5), "For the second quarter of 2011, the company expects sales growth, excluding the impact of foreign currency, of 4 to 5 percent"),
    ("Q2 FY11", 2011, (4.27, 4.32), "Baxter now expects earnings, before special items, of $4.27 to $4.32 per diluted share",
     (3, 4), "Baxter continues to expect to achieve sales growth of 3 to 4 percent, excluding special items and the impact of foreign currency",
     (3, 4), "For the third quarter of 2011, the company expects sales growth, excluding the impact of foreign currency, of 3 to 4 percent"),
    ("Q3 FY11", 2011, (4.29, 4.32), "expects earnings, before special items, of $4.29 to $4.32 per diluted share for full-year 2011",
     (3, 4), "Baxter continues to expect sales growth of 3 to 4 percent excluding the impact of foreign currency and the COLLEAGUE revenue adjustment in 2010",
     (2, 3), "For the fourth quarter of 2011, the company expects earnings per diluted share of $1.15 to $1.18, before any special items, and sales growth of 2 to 3 percent excluding the impact of foreign currency"),
    ("Q4 FY11", 2012, (4.47, 4.57), "Baxter expects earnings of $4.47 to $4.57 per diluted share, before any special items",
     (4, 5), "For full-year 2012, Baxter expects sales growth of 4 to 5 percent, excluding the impact of foreign exchange.",
     (2, 2), "For the first quarter of 2012, the company expects sales growth of approximately 2 percent, excluding the impact of foreign currency."),
    ("Q1 FY12", 2012, (4.49, 4.57), "the company now expects earnings of $4.49 to $4.57 per diluted share, before any special items",
     (4, 5), "For full-year 2012, Baxter continues to expect sales growth, excluding the impact of foreign exchange, of 4 to 5 percent",
     (3, 4), "For the second quarter of 2012, Baxter expects sales growth, excluding the impact of foreign currency, of 3 to 4 percent"),
    ("Q2 FY12", 2012, (4.50, 4.56), "the company expects earnings of $4.50 to $4.56 per diluted share, before any special items",
     (4, 5), "For full-year 2012, Baxter continues to expect sales growth, excluding the impact of foreign exchange, of 4 to 5 percent",
     (5, 6), "For the third quarter of 2012, Baxter expects sales growth, excluding the impact of foreign currency, of 5 to 6 percent"),
    ("Q3 FY12", 2012, (4.51, 4.54), "now expects earnings, before special items, of $4.51 to $4.54 per diluted share for full-year 2012",
     (4, 5), "For full-year 2012, Baxter continues to expect sales growth, excluding the impact of foreign currency, of 4 to 5 percent",
     (5, 6), "For the fourth quarter of 2012, the company expects earnings of $1.24 to $1.27 per diluted share, before any special items, and sales growth of 5 to 6 percent excluding the impact of foreign currency"),
    ("Q4 FY12", 2013, (4.60, 4.70), "Baxter expects earnings of $4.60 to $4.70 per diluted share, before any special items",
     (10, 10), "Including Gambro, Baxter’s guidance reflects sales growth for the full-year 2013 of approximately 10 percent, before the impact of foreign exchange.",
     (2, 3), "For the first quarter of 2013, the company expects sales growth of approximately 2 to 3 percent, excluding the impact of foreign currency."),
    ("Q1 FY13", 2013, (4.60, 4.70), "the company expects earnings of $4.60 to $4.70 per diluted share, before any special items",
     (10, 10), "For full-year 2013, Baxter continues to expect sales growth, excluding the impact of foreign exchange, of approximately 10 percent.",
     (4, 4), "For the second quarter of 2013, Baxter expects sales growth, excluding the impact of foreign currency, of approximately 4 percent"),
    ("Q2 FY13", 2013, (4.62, 4.70), "the company expects earnings, including the impact of the Gambro AB acquisition, of $4.62 to $4.70 per diluted share, before any special items",
     (8, 9), "Including revenues associated with the Gambro AB acquisition, Baxter now expects sales growth, excluding the impact of foreign currency, of 8 to 9 percent",
     (10, 13), "Including revenues associated with the Gambro AB acquisition, Baxter expects sales growth, excluding the impact of foreign currency, of 10 to 13 percent"),
    ("Q3 FY13", 2013, (4.65, 4.67), "the company expects earnings of $4.65 to $4.67 per diluted share, before any special items",
     (7, 7), "For the full-year 2013, Baxter expects sales growth, excluding the impact of currency, of approximately 7 percent",
     (14, 15), "For the fourth quarter of 2013, Baxter expects sales growth, excluding the impact of foreign currency, of approximately 14 to 15 percent"),
]
QSIDE = {   # the same guide without the acquired business, words only (the ACN rule: the published consolidated range stands)
    "Q2 FY13": "For the third quarter of 2013, Baxter expects sales growth, excluding the impact of foreign currency, of approximately 6 percent (or approximately 5 percent including the impact of foreign exchange).",
    "Q3 FY13": "This includes Gambro revenues of approximately $400 million."}
YSIDE = {
    "Q4 FY10": "Excluding the proposed divestiture and the impact of foreign exchange, sales growth is expected to be in the 4 to 5 percent range.",
    "Q4 FY12": "The company’s full-year guidance includes the impact of the Gambro AB acquisition, which is projected to close at the end of the second quarter and dilute full-year 2013 earnings by $0.10 to $0.15 per diluted share.",
    "Q1 FY13": "The company’s full-year guidance includes the impact of the Gambro AB acquisition, which is projected to be dilutive to full-year 2013 earnings by $0.10 to $0.15 per diluted share.",
    "Q2 FY13": "For full-year 2013, Baxter expects sales growth, excluding the impact of foreign exchange and the Gambro AB acquisition, of approximately 4 percent (or approximately 3 percent including the impact of foreign currency).",
    "Q3 FY13": "Excluding the impact of foreign currency and the Gambro acquisition, Baxter continues to expect sales growth of approximately 4 percent (or approximately 3 percent including the impact of foreign currency)."}
GUIDES = []
for q, fy, er, eq, yr, yq, qr, qq in G:
    p = RP[q]
    g = {"fy": fy, "published": pub_of(RS[q]), "source": RS[q], "doc": f"{q} release", "eps_guide": list(er), "eps_guide_note": "diluted EPS without special items",
         "eps_quote": quote(p, eq), "rev_guide_cc": list(yr), "rev_quote": quote(p, yq), "q_guide_cc": list(qr), "q_period": nxt(q), "q_quote": quote(p, qq)}
    assert all(f"${x:.2f}" in eq for x in er) and all(re.search(rf"\b{x}\b", yq) for x in yr) and all(re.search(rf"\b{x}\b", qq) for x in qr), q
    if q in QSIDE:
        g["q_side_quote"] = quote(p, QSIDE[q])
    if q in YSIDE:
        g["rev_side_quote"] = quote(p, YSIDE[q])
    GUIDES.append(g)
assert [g["doc"][:7] for g in GUIDES] == [p["quarter"] for p in PRINTS]

# ── the history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────
WHY = ("As a global, diversified healthcare company, Baxter applies a unique combination of expertise in medical devices, pharmaceuticals and biotechnology to create "
       "products that advance patient care worldwide.")
RISK = {y: "If reimbursement for our current or future products is reduced or modified" + (" in the United States or abroad" if y >= 2011 else "") +
        ", our business could suffer." for y in YEARS}
SEGS = {2009: ["BioScience", "Medication Delivery", "Renal", "Transition services to Fenwal Inc."],
        2011: ["BioScience", "Medical Products", "Transition services to Fenwal Inc."], 2012: ["BioScience", "Medical Products"]}
SEGS[2010] = SEGS[2009]
BUY = {2009: ("The company purchased 23 million shares for $1.2 billion in 2009", "23 million shares repurchased for $1.2 billion in 2009"),
       2010: ("The company purchased 30 million shares for $1.5 billion in 2010", "30 million shares repurchased for $1.5 billion in 2010"),
       2011: ("The company purchased 30 million shares for $1.6 billion in 2011", "30 million shares repurchased for $1.6 billion in 2011"),
       2012: ("The company repurchased 25 million shares for $1.5 billion in 2012", "25 million shares repurchased for $1.5 billion in 2012")}
FXV = {2009: ("Foreign currency unfavorably impacted net sales by 5 percentage points in 2009", -5),
       2010: ("Foreign currency favorably impacted net sales by 1 percentage point in 2010", 1),
       2011: ("Foreign currency favorably impacted net sales by 2 percentage points in 2011", 2),
       2012: ("Foreign currency unfavorably impacted net sales by 3 percentage points in 2012", -3)}
DIVV = {2009: (0.29, "In November 2009, the board of directors declared a quarterly dividend of $0.29 per share ($1.16 per share on an annualized basis)"),
        2010: (0.31, "In November 2010, the board of directors declared a quarterly dividend of $0.31 per share ($1.24 per share on an annualized basis)"),
        2011: (0.335, "In November 2011, the board of directors declared a quarterly dividend of $0.335 per share ($1.34 per share on an annualized basis)"),
        2012: (0.45, "In November 2012, the board of directors declared a quarterly dividend of $0.45 per share ($1.80 per share on an annualized basis)")}
NOTES = {2003: "FY03 $1.83 the Q4 FY04 release's figure without the 2003 restructuring charge", 2004: "FY04 $1.69 the Q4 FY05 release's adjusted diluted EPS",
         2005: "FY05 $1.92 the Q4 FY06 release's adjusted diluted EPS", 2006: "FY06 $2.23 the Q4 FY07 release's", 2007: "FY07 $2.79 the Q4 FY08 release's"}
E = {int(y): (e, BASE["history_vintages"][-1]["eps_sources"][y]) for y, e in BASE["history_vintages"][-1]["eps_normalized"].items()}
fa = {p["fy"]: p for p in PRINTS if p["q"] == 4}
F5OLD = {2000: 2004, 2001: 2005, 2002: 2006, 2003: 2007, 2004: 2008}                      # gen_bax.py: the latest 10-K whose five-year table holds the year
SHOLD = {2000: 2002, 2001: 2003, 2002: 2004, 2003: 2005, 2004: 2006, 2005: 2007, 2006: 2008}   # ... and whose statement of income holds its shares
b8 = BASE["history_vintages"][-1]
VINT = []
for fy in YEARS:
    yrs = range(fy - 9, fy + 1)
    adj = row(RP[f"Q4 {F(fy)}"], AD, row(RP[f"Q4 {F(fy)}"], "NET SALES", 0, lambda a: a[0] > 10000)[3])[0]
    E[fy - 1], E[fy] = (adj[1], RS[f"Q4 {F(fy)}"]), (adj[0], RS[f"Q4 {F(fy)}"])
    f5 = {y: max((k for k in YEARS if k <= fy and y in five[k]), default=F5OLD.get(y)) for y in yrs}
    fs = {y: max((k for k in YEARS if k <= fy and y in IS[k]), default=SHOLD.get(y)) for y in yrs}
    rev = {y: round(five[f5[y]][y]["sales"] / 1000, 4) if f5[y] in five else b8["revenue_usd_b"][str(y)] for y in yrs}
    rep = {y: five[f5[y]][y]["eps"] if f5[y] in five else b8["eps_reported"][str(y)] for y in yrs}
    shs = {y: IS[fs[y]][y]["sh"] if fs[y] in IS else b8["diluted_shares_m"][str(y)] for y in yrs}
    cur, prev = IS[fy][fy], IS[fy][fy - 1]
    groups = []
    for s in SEGS[fy]:
        v = row(D[fy], re.escape(s), 300)[0]
        groups.append([s.replace("Transition services to Fenwal Inc.", "Transition services"), round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in groups) - cur["sales"] / 1000) < 0.0015, (fy, groups)
    quote(D[fy], WHY), quote(D[fy], RISK[fy]), quote(D[fy], BUY[fy][0]), quote(D[fy], FXV[fy][0])
    assert "cyclical" not in text(D[fy])[0].lower() and not re.search(r"(?i)\bcloud", text(D[fy])[0]), fy
    qd, dq = DIVV[fy]
    quote(D[fy], dq)
    kq = next(k for k, l in enumerate(text(D[fy])[1]) if l.startswith("Cash flows from operations | "))
    ocf = row(D[fy], "Cash flows from operations", kq)[0][0]
    cl = next(l for l in text(D[fy])[1][kq:] if "Capital expenditures (including additions" in l)
    CHECK.setdefault(D[fy], []).append(cl.strip())
    cap = -num([c.strip() for c in cl.split("|") if re.fullmatch(r"\s*\([\d,]+\)?\s*", c)][0])
    late = {y: NOTES[y] for y in NOTES if y in yrs and y < fy - 1}
    first = [y for y in (2000, 2001, 2002) if y in yrs]
    txt = [{3: "FY00 $1.56, FY01 $1.77 and FY02 $2.00 the FY2002 10-K's figures without special charges",
            2: "FY01 $1.77 and FY02 $2.00 the FY2002 10-K's figures without special charges",
            1: "FY02 $2.00 the FY2002 10-K's figure without special charges"}[len(first)]] if first else []
    for y in range(2003, fy - 1):
        txt.append(NOTES.get(y) or f"{F(y)} ${E[y][0]:.2f} the Q4 {F(y + 1)} release's")
    txt.append(f"{F(fy - 1)} ${E[fy - 1][0]:.2f} and {F(fy)} ${E[fy][0]:.2f} the Q4 {F(fy)} release's adjusted diluted EPS")
    own = {SID[fy]} | {E[y][1] for y in yrs} | {SID[k] for k in f5.values()} | {SID[k] for k in fs.values()}
    v = {
        "fy_label": F(fy), "published": pub_of(SID[fy]), "source": SID[fy], "sources": sorted(own, key=lambda s: int(s[2:])),
        "company": "Baxter International Inc.", "exchange": "NYSE", "business_line": b8["business_line"],
        "eps_normalized": {str(y): E[y][0] for y in yrs}, "eps_reported": {str(y): rep[y] for y in yrs},
        "eps_published": {str(y): pub_of(E[y][1]) for y in yrs}, "eps_sources": {str(y): E[y][1] for y in yrs},
        "revenue_usd_b": {str(y): rev[y] for y in yrs},
        "diluted_shares_m": {str(y): shs[y] for y in yrs}, "shares_published": {str(y): pub_of(SID[fs[y]]) for y in yrs},
        "normalization": "diluted EPS from continuing operations at the company's figure without the one-off items each filing lists: " + "; ".join(txt) +
                         "; as reported " + ", ".join(f"{F(y)} ${rep[y]:.2f}" for y in yrs) + " (the latest 10-K's five-year tables" +
                         (", on the share basis after the split)" if fy == 2009 else ")"),
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of sales, on net sales, as reported ({SID[fy]})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} income tax expense on income before income taxes ({SID[fy]})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]), "prev_fy_cc_growth": round(pct1(prev["sales"], cur["sales"]) - FXV[fy][1], 1),
        "prev_fy_cc_note": f"{F(fy)} net sales growth less the points of currency the 10-K states: '{FXV[fy][0]}'",
        "dividend_annual": round(qd * 4, 4), "dividend_note": f"four times the quarterly rate: '{dq}' ({SID[fy]})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": BUY[fy][1], "groups": groups, "groups_basis": f"FY{fy} net sales by segment",
        "why": f"'{WHY.rstrip('.')}' ({SID[fy]}); the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "pe_window_start": None}
    if fy >= 2011:                                         # CLOUD goes live on 2012-10-30, under the FY2011 vintage
        v["cloud_note"] = f"the FY{fy} 10-K does not name cloud computing"
    VINT.append(v)

# ── dividends declared between 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────
DIVS = [{"published": pub_of(TQ[q][1]), "source": TQ[q][1], "quarterly": v, "quote": quote(QP[q], s), "note": "the quarter's dividend, as declared"}
        for q, v, s in (("Q2 FY12", 0.45, "In July 2012, the board of directors declared a quarterly dividend of $0.45 per share, payable on October 1, 2012 to shareholders of record on September 7, 2012."),
                        ("Q2 FY13", 0.49, "In May 2013, the board of directors declared a quarterly dividend of $0.49 per share, which was paid on July 1, 2013 to shareholders of record as of June 7, 2013."))]

facts = {"_doc": "Baxter International Inc. (NYSE: BAX, CIK 10456): dated facts for the 2008-2013 retrospective, generated by retro/generators/bax/gen_bax.py and then "
                 "gen_bax_2010.py from the company's own filings; every value carries its source and the source's publication date (EDGAR acceptance time). Read by "
                 "retro/build_bax.py.", **copy.deepcopy(BASE)}
facts["sources"].update(dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))))
for k, x in (("history_vintages", VINT), ("prints", PRINTS), ("guides", GUIDES), ("dividends", DIVS)):
    facts[k] = facts[k] + x
assert digest(base_of(facts)) == BASE_SHA
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
with open(os.path.join(SP, "checklist_bax_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
if A.check:
    same = open(OUT, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print(f"{OUT}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints; checklist {sum(map(len, CHECK.values()))} strings")
for v in VINT:
    print({k: v[k] for k in ("fy_label", "published", "eps_normalized", "eps_reported", "revenue_usd_b", "diluted_shares_m", "groups", "prev_fy_gross_margin", "prev_fy_sales_growth", "prev_fy_cc_growth", "tax_rate", "fcf_b", "sources")})
for p in PRINTS:
    for x in [p] + p.get("restated", []):
        print({k: x.get(k) for k in ("quarter", "published", "sales_pct", "cc_pct", "bio_pct", "bio_cc_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release")})
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if k != "rows"})
