#!/usr/bin/env python3
"""
Extend retro/facts/BA.json with 2010-2013 (retro/README.md, "BA 2010-2013"), asserting that every earlier fact is unchanged. The downloads are those of
gen_ba.py, to a later date:

    python3 retro/tools/edgar.py index 12927 DIR
    python3 retro/tools/edgar.py fetch 12927 DIR --from 2008-01-01 --to 2013-12-31 --forms 10-K 10-K/A 8-K 8-K/A
    python3 -I retro/generators/ba/gen_ba_2010.py DIR          # -> retro/facts/BA.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

It reads the sheet of gen_ba.py out of retro/facts/BA.json (sources BO1-BO30 and what cites them), so it can run again on its own output, and puts the facts of later
ranges back unchanged. Every figure is read
from its own labelled row, every quotation asserted word for word, and only filings of 2010-2013 are read (the FY2008 10-K for the years they no longer report).
"""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "BA.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── the 2008-2009 sheet, taken out of the current one and compared with its hash ──
LAST = "2009-12-31"
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda xs: [x for x in xs if x["published"] <= LAST]
old = {k: (early(v) if isinstance(v, list) else {s: x for s, x in v.items() if x["published"] <= LAST} if k == "sources" else v) for k, v in sheet.items() if not k.startswith("price_check_")}
LATE = "2013-12-31"                                        # facts of the ranges after this one, put back at the end
late = {k: ([x for x in v if x["published"] > LATE] if isinstance(v, list) else {s: x for s, x in v.items() if x["published"] > LATE}) for k, v in sheet.items() if isinstance(v, list) or k == "sources"}
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "46c92d91f235a3e4f5037a787d66ea4f6cebf6c35703e87d97b6f75ebf8696cd", ("the 2008-2009 facts changed", digest)

SRC = {
    "BO31": ("0001193125-10-013708", "eightk", "Q4 and full-year 2009 results (8-K)", "the Q4 2009 print and guide, the 2009 figures and the effect of the 787 and 747 charges"),
    "BO32": ("0001193125-10-024406", "tenk", "FY2009 Form 10-K", "the FY2009 history vintage; the business and demand sentences"),
    "BO33": ("0001193125-10-072743", "eightk", "Charge for the health care law (8-K)", "words only: a charge of $0.20 per share, the 2010 guide to be updated with the first quarter"),
    "BO34": ("0001193125-10-088355", "eightk", "Q1 2010 results (8-K)", "the Q1 2010 print and guide"),
    "BO35": ("0001193125-10-168093", "eightk", "Q2 2010 results (8-K)", "the Q2 2010 print and guide"),
    "BO36": ("0001193125-10-198766", "eightk", "787 first delivery date (8-K)", "words only: the schedule does not affect the guide"),
    "BO37": ("0001193125-10-232203", "eightk", "Q3 2010 results (8-K)", "the Q3 2010 print and guide"),
    "BO38": ("0001193125-11-014362", "eightk", "Q4 and full-year 2010 results (8-K)", "the Q4 2010 print and guide, and the 2010 figures"),
    "BO39": ("0001193125-11-028490", "tenk", "FY2010 Form 10-K", "the FY2010 history vintage; the business and demand sentences"),
    "BO40": ("0001193125-11-110686", "eightk", "Q1 2011 results (8-K)", "the Q1 2011 print and guide"),
    "BO41": ("0001193125-11-198004", "eightk", "Q2 2011 results (8-K)", "the Q2 2011 print and guide"),
    "BO42": ("0001193125-11-281198", "eightk", "Q3 2011 results (8-K)", "the Q3 2011 print and guide"),
    "BO43": ("0001193125-12-022591", "eightk", "Q4 and full-year 2011 results (8-K)", "the Q4 2011 print and guide, the 2011 figures and 2011 adjusted EPS, before a tax settlement"),
    "BO44": ("0001193125-12-048565", "tenk", "FY2011 Form 10-K", "the FY2011 history vintage; the business and demand sentences; the $0.44 quarterly dividend"),
    "BO45": ("0001193125-12-180335", "eightk", "Q1 2012 results (8-K)", "the Q1 2012 print and guide"),
    "BO46": ("0001193125-12-313392", "eightk", "Q2 2012 results (8-K)", "the Q2 2012 print and guide"),
    "BO47": ("0001193125-12-432346", "eightk", "Q3 2012 results (8-K)", "the Q3 2012 print and guide"),
    "BO48": ("0000012927-12-000026", "eightk", "Dividend and share repurchase (8-K)", "the $0.485 quarterly dividend"),
    "BO49": ("0001193125-13-029057", "eightk", "Q4 and full-year 2012 results (8-K)", "the Q4 2012 print and guide, and the 2012 figures"),
    "BO50": ("0000012927-13-000014", "tenk", "FY2012 Form 10-K", "the FY2012 history vintage; the business and demand sentences"),
    "BO51": ("0000950123-13-002570", "eightk", "Q1 2013 results (8-K)", "the Q1 2013 print and guide"),
    "BO52": ("0000950123-13-004896", "eightk", "Q2 2013 results (8-K)", "the Q2 2013 print and guide"),
    "BO53": ("0000950123-13-008052", "eightk", "Q3 2013 results (8-K)", "the Q3 2013 print and guide"),
    "BO54": ("0000012927-13-000047", "eightk", "Share repurchase and dividend (8-K)", "the $0.73 quarterly dividend"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    fs = glob.glob(os.path.join(DIR, folder, acc, {"tenk": "10-K__*.rows.txt", "eightk": "EX-99*.rows.txt"}[folder]))
    assert len(fs) == 1, (sid, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


NUM = r"\(\s*[\d,]*\.?\d+\s*\)?|[\d,]*\.?\d+"


def num(c):
    m = re.fullmatch(r"\(\s*([\d,]*\.?\d+)\s*\)?", c.strip())
    return -float(m[1].replace(",", "")) if m else float(c.replace(",", ""))


def row(sid, label, n, after=None, nth=0):
    """The first n numbers of the first line whose label matches, from the nth line matching 'after' on ('nth' -1: the last)."""
    load(sid)
    a = 0
    if after:
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l))]
        assert hits, (sid, "no line matches", after)
        a = hits[nth] + 1
    for line in ROWS[sid][a:]:
        m = re.match(rf"\s*(?:{label})\s*(?=[\s|$(]|$)", line)
        if m:
            rest = re.sub(r"\([a-z0-9]\)|\*|\$", " ", line[m.end():])
            rest = re.sub(r"(\d)\. (\d)", r"\1.\2", rest)                      # '753. 1', as the Q4 2011 release prints it
            if not re.match(r"\s*(?:,\s*)?(?:[|\d.(]|$)", rest):              # the label goes on: another line
                continue
            v = re.findall(NUM, rest)
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v][:n]
    raise SystemExit(f"{sid}: no line {label!r} with {n} numbers after {after!r}")


def prices():
    c = retro_tool.chart("BA")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    return {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (q["high"][i], q["low"][i], q["close"][i])
            for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)


def published(sid):
    r = ACC[SRC[sid][0]]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    if t.hour >= 16:
        return next(x for x in DAYS if x > d), f"accepted {d} {t:%H:%M} ET, after the close: dated the next trading day", t
    return d, f"accepted {d} {t:%H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session"), t


PUB = {k: published(k) for k in SRC}
assert all("2010-01-01" <= p[0] <= "2013-12-31" for p in PUB.values()) and [p[0] for p in PUB.values()] == sorted(p[0] for p in PUB.values())
g = lambda a, b: round((b / a - 1) * 100, 1) + 0.0

# ── prices: the 10-Ks' quarterly high and low against Yahoo's ──
nprice, off = 0, []
for sid, y1 in (("BO32", 2009), ("BO39", 2010), ("BO50", 2012)):
    hi, lo = row(sid, "High", 8), row(sid, "Low", 8)
    for i in range(8):
        y, q = y1 - i // 4, 4 - i % 4
        ds = [PX[d] for d in DAYS if d[:4] == str(y) and (int(d[5:7]) + 2) // 3 == q]
        for printed, yahoo in ((hi[i], max(x[0] for x in ds)), (lo[i], min(x[1] for x in ds))):
            if abs(printed / yahoo - 1) > 0.005:
                off.append((y, q, printed, round(yahoo, 2)))
            nprice += 1
assert nprice == 48 and not off, off

# ── annual history: each year from the latest filing public on the vintage's date that reports it ──
FIVE = r"^Five-Year Summary \(Unaudited\)$"
CONT = "Diluted earnings per share from continuing operations"
STM = r"^Consolidated Statements of Operations$"
POS = r"^Consolidated Statements of Financial Position$"
TENK = {"BO32": 2009, "BO39": 2010, "BO44": 2011, "BO50": 2012}
for s, y in TENK.items():
    assert re.search(rf"Dollars in millions, except per share data\) \| {y} \| {y - 1} \|", TXT[load(s)])
five = lambda sid, label: dict(zip(range(TENK[sid], TENK[sid] - 5, -1), row(sid, label, 5, FIVE, -1)))
eps5 = {s: five(s, CONT) for s in TENK}
rev5 = {s: five(s, "Total revenues") for s in TENK}
dil3 = {s: dict(zip(range(TENK[s], TENK[s] - 3, -1), row(s, "Diluted weighted average shares outstanding", 3))) for s in TENK}
back = {s: row(s, "Total(?: contractual backlog)?", 2, r"^Contractual Backlog:?$", -1) for s in TENK}
assert [eps5[s][2009] for s in TENK] == [1.87] * 4 and [eps5["BO50"][y] for y in (2012, 2011, 2010, 2009, 2008)] == [5.11, 5.33, 4.46, 1.87, 3.65]

CHARGES = "Earnings for the year declined to $1.84 per share due to a combined $3.58 per share impact from previously announced 787 and 747 events in Commercial Airplanes."
need("BO31", CHARGES)
X09 = ("the 787 and 747 events, which the company puts at a combined $3.58 a share (Q4 2009 release), are larger than the year's $1.87 from continuing operations, and it publishes no EPS "
       "without them")
assert 3.58 > 1.87
# 2011: the release's own adjusted EPS takes out one item, a tax settlement (the 2012 column beside it also takes out higher pension cost, tax rate and shares, so it is not used)
need("BO43", "GAAP Diluted Earnings Per Share | $5.34 | $4.05 - 4.25")
need("BO43", "Favorable Tax Settlement | ($0.53 | ) a")
need("BO43", "Adjusted Earnings Per Share | $4.81 | $5.06 - 5.26")
need("BO43", "Adjusted earnings per share is defined as GAAP diluted earnings per share adjusted for certain significant charges or credits.")
ADJ11 = 4.81
assert round(5.34 - 0.53, 2) == ADJ11
# core EPS: what it leaves out
CORE = need("BO49", "Core earnings per share is defined as GAAP earnings per share excluding the net earnings per share impact of unallocated pension and post-retirement expense.")

prev = old["history_vintages"][-1]                         # the FY2008 vintage
gaap = lambda v, s: {"figure": v, "source": s, "basis": "GAAP"}
comp = lambda v, s, r, rs: {"figure": v, "source": s, "basis": "the company's, before the items it lists", "reported": r, "reported_source": rs}
EPS, REV, REVS, SHR, SHRS = ({int(k): v for k, v in prev[n].items()} for n in ("eps_detail", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"))
WHY = {
    "BO32": ("In 2009, 43% of our revenues were derived from U.S. government contracts.",
             "The worldwide market for commercial jet aircraft is predominantly driven by long-term trends in airline passenger and cargo traffic."),
    "BO39": ("In 2010, 43% of our revenues were derived from U.S. government contracts.",
             "The worldwide market for commercial jet aircraft is predominantly driven by long-term trends in airline passenger and cargo traffic."),
    "BO44": ("In 2011, 38% of our revenues were derived from U.S. government contracts.",
             "The commercial aircraft market is predominantly driven by long-term trends in airline passenger and cargo traffic."),
    "BO50": ("In 2012, 33% of our revenues were earned pursuant to U.S. government contracts, which include foreign military sales through the U.S. government.",
             "The commercial aircraft market is predominantly driven by long-term trends in airline passenger and cargo traffic."),
}
CYCLE = "Our strategy also benefits as the cyclicality of commercial and defense markets often offset."
CANCEL = {"BO32": "Our commercial aircraft customers may request to cancel, modify or reschedule orders.", "BO39": "Our commercial aircraft customers may request to cancel, modify or reschedule orders.",
          "BO44": "could cause customers to seek to postpone or cancel contractual orders and/or payments to us", "BO50": "could cause customers to seek to postpone or cancel contractual orders and/or payments to us"}
BASE_NOTE = "diluted EPS from continuing operations (before the cumulative effect of accounting changes), each year from the latest filing that reports it, up to the {year} 10-K; a year for which the company publishes an EPS before the one-off items it lists uses that figure: "
N = {2003: "2003 $1.90 before goodwill impairment charges of $1.01 a share ($0.85 as reported from continuing operations; Q4 2004 release)",
     2005: "2005 $2.39 before tax settlements and business sales ($3.19 as reported; Q4 2006 release)",
     2006: "2006 $3.83 before the settlement with the Department of Justice and the Connexion exit ($2.84; Q4 2007 release, whose definition keeps tax items in)",
     2007: "2007 $5.26 (as reported from continuing operations)",
     2008: "2008 as reported, $3.65, with the strike and the 747 charge in it: no EPS without them is published, only estimates of each effect",
     2009: f"2009 is excluded: {X09}",
     2010: "2010 as reported, $4.46, with a tax settlement of $0.50 and a health care tax charge of $0.20 in it: no EPS without them is published",
     2011: "2011 $4.81 before a tax settlement of $0.53 a share ($5.33 as reported from continuing operations; Q4 2011 release)",
     2012: "2012 as reported, $5.11: core EPS leaves out pension cost, which recurs"}
need("BO38", "a favorable tax settlement (+$0.50 per share)")
need("BO38", "First-quarter 2010 included a $0.20 per share tax charge on health care legislation.")


def vintage(sid):
    y = TENK[sid]
    lab, year = f"FY{y % 100:02d}", f"FY{y}"
    for k, v in eps5[sid].items():                        # the years this 10-K reports: its GAAP figure, or the company's with this 10-K's reported one beside it
        if k == 2009:
            continue
        if k == 2011:
            EPS[k] = comp(ADJ11, "BO43", v, sid)
        elif EPS.get(k, {}).get("basis", "GAAP") != "GAAP":
            assert EPS[k]["reported"] == v, (sid, k)
            EPS[k] = {**EPS[k], "reported_source": sid}
        else:
            EPS[k] = gaap(v, sid)
    REV.update({k: round(v / 1000, 3) for k, v in rev5[sid].items()})
    REVS.update(dict.fromkeys(rev5[sid], sid))
    SHR.update(dil3[sid])
    SHRS.update(dict.fromkeys(dil3[sid], sid))
    ten = lambda d: {str(k): d[k] for k in sorted(d) if k > y - 10}
    E, R, RS, S, SS = (ten(d) for d in (EPS, REV, REVS, SHR, SHRS))
    assert list(R) == list(S) == [str(k) for k in range(y - 9, y + 1)] and [k for k in R if k not in E] == ["2009"]
    rv, op, pt, tx = (row(sid, l, 3, STM, 0) for l in ("Total revenues", "Earnings from operations", "Earnings before income taxes", "Income tax expense"))
    assert rv[0] == rev5[sid][y] and rv[1] == rev5[sid][y - 1]
    inv = "Short-term investments" if y == 2009 else "Short-term and other investments"
    cash, sti = row(sid, "Cash and cash equivalents", 2, POS), row(sid, inv, 2, POS)
    ocf = row(sid, r"Net cash provided(?:/\(used\))? by operating activities", 3, r"^Consolidated Statements of Cash Flows$")
    if y == 2009:
        assert row(sid, "Common shares repurchased", 3) == [-50, -2937, -2775]
        bought = f"common shares repurchased $50M in {y} ({year} 10-K)"
    else:                                                  # a row that no longer has the year, or no row
        line = next((l for l in ROWS[sid] if l.startswith("Common shares repurchased |")), "")
        assert {2010: "(50) | (2,937)", 2011: "(50)", 2012: ""}[y] == line.replace("Common shares repurchased | ", ""), line
        bought = f"no common shares repurchased in {y} ({year} 10-K, cash flow statement)"
    dl = [num(re.findall(NUM, re.sub(r"\(\d\)", "", need(sid, l)))[-1]) for l in ROWS[sid] if l.startswith("Deliveries |")][:2]
    seg = [(n_, row(sid, label, 2, FIVE, -1)) for n_, label in (("Commercial Airplanes", "Commercial Airplanes"), ("Defense, Space & Security", r"Total (?:Boeing )?Defense, Space & Security"),
                                                                 ("Boeing Capital" if y == 2012 else "Boeing Capital Corporation", "Boeing Capital(?: Corporation)?"))]
    q1, q2 = need(sid, WHY[sid][0]), need(sid, WHY[sid][1])
    need(sid, CANCEL[sid])
    v = {"published": PUB[sid][0], "sources": list(dict.fromkeys([sid] + [d["source"] for d in E.values()] + [d["reported_source"] for d in E.values() if "reported_source" in d]
                                                                 + list(RS.values()) + list(SS.values()) + ["BO31"])),
         "company": "The Boeing Company", "exchange": "NYSE", "fy_label": lab,
         "why": f"'{need(sid, CYCLE).rstrip('.')}' ({year} 10-K, Item 7): the 10-K calls both of its markets cyclical, so CYCLICAL, although it says that they often offset each other "
                f"(the CB, NEM and HON precedent); '{q1}' (Item 1A); '{q2}' (Item 1A)",
         "fiscal_year_ends": {k: f"{k}-12-31" for k in E},
         "eps_normalized": {k: d["figure"] for k, d in E.items()}, "eps_detail": E, "eps_excluded": {"2009": X09},
         "normalization": BASE_NOTE.replace("{year}", year) + "; ".join(N[k] for k in sorted(N) if y - 10 < k <= y),
         "revenue_usd_b": R, "revenue_sources": RS, "diluted_shares_m": S, "shares_sources": SS, "pe_window_start": None,
         "prev_fy_op_margin": round(op[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"earnings from operations ${op[0]:,.0f}M / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_pretax_margin": round(pt[0] / rv[0] * 100, 2), "prev_fy_pretax_margin_note": f"earnings before income taxes ${pt[0]:,.0f}M / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_sales_growth": g(rv[1], rv[0]), "prev_fy_backlog_pct": g(back[sid][1], back[sid][0]), "prev_fy_deliv_pct": g(dl[1], dl[0]),
         "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": f"income tax expense ${-tx[0]:,.0f}M / earnings before income taxes ${pt[0]:,.0f}M ({year} 10-K)",
         "cash_b": round((cash[0] + sti[0]) / 1000, 3), "cash_label": lab, "cash_words": "cash, cash equivalents and " + inv[0].lower() + inv[1:],
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M and {inv[0].lower() + inv[1:]} ${sti[0]:,.0f}M at December 31, {y} ({year} 10-K)",
         "ocf_b": round(ocf[0] / 1000, 3), "ocf_note": f"net cash from operating activities ${ocf[0]:,.0f}M in {y} ({year} 10-K)",
         "cash_return_text": bought, "business_line": prev["business_line"],
         "groups": [[n_, round(x[0] / 1000, 3), g(x[1], x[0])] for n_, x in seg],
         "groups_basis": f"{lab} revenues by segment ({year} 10-K, five-year summary; other revenues and eliminations left out)"}
    if y >= 2011:                                          # the 10-Ks that stand when CLOUD goes live; the sentence on orders changes too
        assert "cloud" not in TXT[sid].lower(), (sid, "the 10-K uses the word: read it")
        v["theme_reads"] = {"CLOUD": f"the {year} 10-K does not use the word cloud"}
        v["key_tail"] = "The 10-K says airline customers\n  may seek to postpone or cancel orders, and ties demand to traffic growth."
    return v, dl


vint, dlv = [], {}
for s in TENK:
    v, dlv[s] = vintage(s)
    vint.append(json.loads(json.dumps(v)))
assert [dlv[s] for s in TENK] == [[481, 375], [462, 481], [477, 462], [601, 477]]

# ── the quarterly releases ──
#   source, quarter, fy, q, period end, next print, capital-return quote, note (text, quote)
PRINTS = [
    ("BO31", "Q4 2009", 2009, 4, "2009-12-31", "Q1 2010 print (late April)", None, ("the release on one-offs", CHARGES)),
    ("BO34", "Q1 2010", 2010, 1, "2010-03-31", "Q2 2010 print (late July)", None,
     ("the release on a one-off", "Current period results reflect solid performance across core businesses and a previously disclosed $0.20 charge on health care legislation")),
    ("BO35", "Q2 2010", 2010, 2, "2010-06-30", "Q3 2010 print (late October)", "Debt was unchanged in the quarter, and the company did not acquire any of its shares.",
     ("the release on the 787", "First delivery continues to be planned for the end of this year, although there is added pressure to the schedule and risk that initial delivery may move a few weeks as "
                                "the company completes flight test and certification requirements.")),
    ("BO37", "Q3 2010", 2010, 3, "2010-09-30", "Q4 2010 print (late January)", None, ("the release on the 787", "First delivery is expected in mid-first quarter 2011.")),
    ("BO38", "Q4 2010", 2010, 4, "2010-12-31", "Q1 2011 print (late April)", "Debt was essentially unchanged in the quarter, and the company did not acquire any of its shares.",
     ("the release on one-offs", "a favorable tax settlement (+$0.50 per share), and a special one-time contribution to Boeing’s charitable trust (-$0.05 per share)")),
    ("BO40", "Q1 2011", 2011, 1, "2011-03-31", "Q2 2011 print (late July)", None,
     ("the release on a one-off a year earlier", "The year-ago quarter included a $0.20 per share tax charge on health care legislation")),
    ("BO41", "Q2 2011", 2011, 2, "2011-06-30", "Q3 2011 print (late October)", None,
     ("the release on its guide", "The company increased its 2011 earnings per share guidance to between $3.90 and $4.10 per share reflecting the strong core performance.")),
    ("BO42", "Q3 2011", 2011, 3, "2011-09-30", "Q4 2011 print (late January)", None,
     ("the release on its guide", "The company increased its 2011 earnings per share guidance to between $4.30 and $4.40 per share reflecting the strong core performance.")),
    ("BO43", "Q4 2011", 2011, 4, "2011-12-31", "Q1 2012 print (late April)", None,
     ("the release on a one-off and pensions", "a $0.52 per share impact related to a favorable tax settlement, and higher pension expense")),
    ("BO45", "Q1 2012", 2012, 1, "2012-03-31", "Q2 2012 print (late July)", None,
     ("the release on a one-off", "The results also include an increase in earnings of $0.11 per share related to a reduction in a litigation-related reserve.")),
    ("BO46", "Q2 2012", 2012, 2, "2012-06-30", "Q3 2012 print (late October)", None,
     ("the release on its guide", "Earnings per share guidance for 2012 increased to between $4.40 and $4.60 reflecting the strong core operating performance.")),
    ("BO47", "Q3 2012", 2012, 3, "2012-09-30", "Q4 2012 print (late January)", None,
     ("the release on pensions", "Increased earnings at Commercial Airplanes and Defense, Space & Security were more than offset by higher pension expense of $194 million ($0.18 per share).")),
    ("BO49", "Q4 2012", 2012, 4, "2012-12-31", "Q1 2013 print (late April)", None,
     ("the release on the grounded 787", "The company’s current 2013 financial guidance (Table 7) assumes no significant financial impact from the FAA directive.")),
    ("BO51", "Q1 2013", 2013, 1, "2013-03-31", "Q2 2013 print (late July)", None,
     ("the release on a one-off", "First-quarter 2013 results included the expected benefit of $0.19 per share for the 2012 research and development tax credit")),
    ("BO52", "Q2 2013", 2013, 2, "2013-06-30", "Q3 2013 print (late October)",
     "During the quarter, the company repurchased 10.2 million shares for $1 billion and paid $0.4 billion in dividends, reflecting a 12 percent increase in dividends paid compared to the prior period.",
     ("the release on its guide", "earnings per share guidance increased to between $5.10 and $5.30")),
    ("BO53", "Q3 2013", 2013, 3, "2013-09-30", "Q4 2013 print (late January)",
     "During the quarter, the company repurchased 7.6 million shares for $0.8 billion and paid $0.4 billion in dividends, reflecting an 11 percent increase in dividends paid compared to the same period of the prior year.",
     ("the release on its guide", "earnings per share guidance increased to between $5.40 and $5.55")),
]
DELIV = r"^Deliveries \| "                                     # the last such line: the operating data, after the outlook table
quarter_cols = lambda sid, q, label: (lambda v: (v[:2], v[:2]) if q == 1 else (v[2:4], v[:2]))(row(sid, label, 2 if q == 1 else 4, STM, 0))
month = lambda sid: f"{PUB[sid][2]:%b} {PUB[sid][2].day}"
by_q = {p["quarter"]: p for p in old["prints"]}
actual = {n: dict(rev=p["raw"]["rev_m"], op=p["raw"]["op_m"], deliv=p["raw"]["deliveries"], ce=p["eps_q"]) for n, p in by_q.items()}
backlog = {n: (p["raw"]["backlog_b"], p["source"]) for n, p in by_q.items()}
# a year-ago figure that differs from that quarter's own release: (own, as this release shows it). Q4 2008: the two events after its release (8-K of 2009-02-09)
RECAST = {"Q4 2009": {"rev": (12680, 12664), "op": (-205, -243), "ce": (-0.08, -0.12)}, "Q1 2013": {"op": (1570, 1565)}, "Q2 2013": {"op": (1548, 1542)}, "Q3 2013": {"op": (1564, 1559)}}

prints, guides = [], []
ENDS = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
for sid, name, fy, q, end, nxt, bb, note in PRINTS:
    load(sid)
    C = lambda label: quarter_cols(sid, q, label)
    (rv, yrv), (op, yop) = C("Total revenues"), C(r"Earnings(?:/\(loss\))? from operations")
    (ce, yce), (pt, ypt) = C(r"Diluted earnings(?:/\(loss\))? per share from continuing operations"), C(r"Earnings(?:/\(loss\))? before income taxes")
    ds, yds = C(r"Weighted average diluted shares \(millions\)")
    dq = row(sid, "Total", 2 if q == 1 else 4, DELIV, -1)
    dy, dq = dq[:2], dq[-2:]
    ago = f"Q{q} {fy - 1}"
    bk, (bk0, bsid) = row(sid, "Total contractual backlog", 1)[0], backlog[ago]
    backlog[name] = (bk, sid)
    actual[name] = dict(rev=rv[0], op=op[0], ce=ce[0], deliv=dq[0])
    shown = dict(rev=rv[1], op=op[1], ce=ce[1], deliv=dq[1])
    diff = {k: (actual[ago][k], shown[k]) for k in shown if actual[ago][k] != shown[k]}
    assert diff == RECAST.get(name, {}), (name, "the year-ago quarter differs from its own release", diff)
    m, m0 = op[0] / rv[0] * 100, op[1] / rv[1] * 100
    t = PUB[sid]
    assert t[0] == t[2].date().isoformat() and (t[2].hour, t[2].minute) < (9, 30) and t[2].weekday() == 2, (sid, t)
    p = {"quarter": name, "fy": fy, "q": q, "published": t[0], "source": sid, "release": month(sid),
         "release_time": f"before the open on {month(sid)}: 8-K accepted {t[2]:%H:%M} ET", "period_end": end,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "op_m": op[0], "op_prior_m": op[1], "backlog_b": bk, "backlog_prior_b": bk0,
                 "deliveries": int(dq[0]), "deliveries_prior": int(dq[1]), "diluted_shares_m": ds[0]},
         "backlog_prior_source": bsid, "backlog_prior_label": f"{ENDS[q]}, {fy - 1} ({ago} release)",
         "sales_b": round(rv[0] / 1000, 3), "sales_pct": g(rv[1], rv[0]), "backlog_pct": g(bk0, bk), "deliv_pct": g(dq[1], dq[0]),
         "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": ce[0], "eps_q_prior": ce[1], "eps_basis": "diluted EPS from continuing operations", "eps_pct": g(ce[1], ce[0]) if ce[1] > 0 else round((ce[0] - ce[1]) / abs(ce[1]) * 100, 1),
         "diluted_shares_m": ds[0], "next_print": nxt,
         "cash_return_text": f"'{need(sid, bb).rstrip('.')}'" if bb else "the release names no share repurchase in the quarter",
         "note": f"{note[0]}: '{need(sid, note[1]).rstrip('.')}'"}
    if not bb:
        assert not re.search(r"repurchased \d|did not (?:acquire|repurchase)", TXT[sid]), (sid, "the release has a sentence on repurchases")
    if q == 4:
        tx = C(r"Income tax (?:expense|\(expense\)/benefit)")[1]
        y = f"FY{fy % 100:02d}"
        grp = []
        for n_, label in (("Commercial Airplanes", "Commercial Airplanes"), ("Defense, Space & Security", r"Total (?:Boeing )?Defense, Space & Security"),
                          ("Boeing Capital" if fy == 2012 else "Boeing Capital Corporation", "Boeing Capital(?: Corporation)?")):
            a, b = row(sid, label, 4, r"^Summary of Business Segment Data$", 0)[:2]
            grp.append([n_, round(a / 1000, 3), g(b, a)])
        eps_ = {2009: None, 2010: yce[0], 2011: ADJ11, 2012: yce[0]}[fy]
        nt = {2009: f"2009 is excluded: {X09}", 2010: N[2010] + " (Q4 2010 release)", 2011: N[2011], 2012: N[2012] + " (Q4 2012 release)"}[fy]
        p["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_normalized": eps_, "eps_reported": yce[0], "revenue_usd_b": round(yrv[0] / 1000, 3), "diluted_shares_m": yds[0], "normalization_note": nt,
            "op_margin": round(yop[0] / yrv[0] * 100, 2), "pretax_margin": round(ypt[0] / yrv[0] * 100, 2),
            "pretax_margin_note": f"earnings before income taxes ${ypt[0]:,.0f}M / revenues ${yrv[0]:,.0f}M ({name} release)",
            "sales_growth": g(yrv[1], yrv[0]), "backlog_pct": p["backlog_pct"], "deliv_pct": g(dy[1], dy[0]),
            "tax_rate": round(-tx[0] / ypt[0], 4), "tax_note": f"income tax expense ${-tx[0]:,.0f}M / earnings before income taxes ${ypt[0]:,.0f}M",
            "groups": grp, "groups_basis": f"{y} revenues by segment ({name} release; other revenues and eliminations left out)"}
        if eps_ is None:
            p["fy_actual"]["excluded_note"] = X09
        k = next(s for s, yy in TENK.items() if yy == fy)       # the 10-K that follows has the same figures
        w = next(v for v in vint if v["fy_label"] == y)
        assert (yrv[0], yce[0], yds[0], yop[0], ypt[0], tx[0], dy) == (rev5[k][fy], eps5[k][fy], dil3[k][fy], *(row(k, l, 3, STM, 0)[0] for l in (
            "Earnings from operations", "Earnings before income taxes", "Income tax expense")), dlv[k]), (name, "differs from the 10-K")
        assert w["groups"] == grp and w["eps_normalized"].get(str(fy)) == eps_, (name, grp, w["groups"])
        assert sum(actual[f"Q{i} {fy}"]["rev"] for i in (1, 2, 3, 4)) == yrv[0] and sum(actual[f"Q{i} {fy}"]["deliv"] for i in (1, 2, 3, 4)) == dy[0], name
    prints.append(p)

    # the outlook table (Table 7): one column, one year
    i = [i for i, l in enumerate(ROWS[sid]) if re.match(r"Table 7\. Financial Outlook", l)][-1]
    hdr = next(l for l in ROWS[sid][i:i + 2] if re.search(r"\| 20\d\d$", l))
    need(sid, ROWS[sid][i])
    need(sid, hdr)
    gy = fy + (q == 4)
    assert hdr.endswith(f"| {gy}"), (sid, hdr)
    cell = {}
    for key, lab in (("rev", r"Revenue"), ("eps", r"Earnings Per Share(?: \(GAAP\))?"), ("cfo", r"Operating Cash Flow ?1?"), ("deliv", r"Deliveries ?2?")):
        line = next(l for l in ROWS[sid][i + 1:] if re.match(lab + r" \| ", l))
        cell[key] = need(sid, line).split(" | ", 1)[1].replace("|", " ")
    rng = lambda s: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    r_, e_, c_, d_ = (rng(cell[k]) for k in ("rev", "eps", "cfo", "deliv"))
    assert len(r_) == len(e_) == 2 and len(c_) == 1 and (">" in cell["cfo"] or ("~" in cell["cfo"] and c_ == [0]))
    x = {"fy": gy, "published": t[0], "source": sid, "doc": f"{name} release", "rev_guide_usd_b": r_, "eps_guide": e_,
         "eps_words": re.sub(r"\s+", " ", cell["eps"]), "rev_words": re.sub(r"\s+", " ", cell["rev"]),
         "cfo_words": f"more than ${c_[0]:g} billion" if ">" in cell["cfo"] else "about zero",
         "deliv_words": f"{d_[0]:g}-{d_[1]:g}" if len(d_) == 2 else f"about {d_[0]:g}"}
    if gy == 2013:
        line = next(l for l in ROWS[sid][i + 1:] if l.startswith("Core Earnings Per Share* | "))
        a, b = rng(need(sid, line))
        need(sid, "unallocated pension and post-retirement expense")
        x["note"] = f"core EPS ${a:.2f}-{b:.2f} beside it leaves out unallocated pension and post-retirement expense, which recurs, so it is display only"
    guides.append(x)

for sid, text, quote, claim in (
    ("BO33", "8-K of March 31, 2010", "The charge is expected to reduce net earnings by approximately $150 million, or $0.20 per share, in the first quarter of 2010", "Guidance will be updated when results for the first quarter are released."),
    ("BO36", "8-K of August 27, 2010", "it now expects delivery of the first 787 in the middle of the first quarter 2011", "The schedule revision will not affect the company’s financial guidance."),
):
    guides.append({"fy": 2010, "published": PUB[sid][0], "source": sid, "doc": text, "note": f"{text}, no figure of the guide changed: '{need(sid, quote)}'; '{need(sid, claim).rstrip('.')}'"})
guides.sort(key=lambda x: (x["published"], x["fy"]))

need("BO44", "We increased our dividend from $0.42 to $0.44 in December 2011; this amount will be paid in first quarter 2012.")
need("BO48", "a 10 percent increase in the company's regular quarterly dividend to 48.5 cents per share")
need("BO54", "the company’s regular quarterly dividend will increase by approximately 50 percent to 73 cents per share")
assert "0.44" not in TXT["BO43"], "the Q4 2011 release prints the rate first"
dividends = [{"published": PUB[s][0], "source": s, "quarterly": v, "note": n} for s, v, n in (
    ("BO44", 0.44, "$0.44 quarterly ('We increased our dividend from $0.42 to $0.44 in December 2011', FY2011 10-K)"),
    ("BO48", 0.485, "$0.485 quarterly ('a 10 percent increase in the company's regular quarterly dividend to 48.5 cents per share', 8-K of December 17, 2012)"),
    ("BO54", 0.73, "$0.73 quarterly ('will increase by approximately 50 percent to 73 cents per share', 8-K of December 16, 2013)"))]

sources = {sid: {"published": PUB[sid][0], "filed": PUB[sid][1], "title": f"The Boeing Company, {title}",
                 "url": f"https://www.sec.gov/Archives/edgar/data/12927/{acc.replace('-', '')}/{acc}.txt", "supports": sup} for sid, (acc, _, title, sup) in SRC.items()}
facts = {}
for k, v in old.items():
    facts[k] = {**v, **sources, **late["sources"]} if k == "sources" else v + {"history_vintages": vint, "prints": prints, "guides": guides, "dividends": dividends}.get(k, []) + late[k] if isinstance(v, list) else v
    if k == "price_basis":
        facts["price_check_2010"] = f"the quarterly high and low prices of the 10-Ks for 2009-2012 ({nprice} figures) agree with Yahoo's within 0.5%"
if "price_check_2010" not in facts:
    raise SystemExit("no price_basis in the sheet")
facts.update({k: v for k, v in sheet.items() if k not in facts})             # the later ranges' own keys
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2010.json"), "w"), ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("the fact sheet is reproduced byte for byte" if same else "the fact sheet differs")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
print(OUT, f"{len(prints)} prints, {len(guides)} guides, {len(vint)} vintages; {sum(map(len, CHECK.values()))} strings on the checklist; {nprice} prices")
for v in vint:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["tax_rate"], v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["prev_fy_backlog_pct"],
          v["prev_fy_deliv_pct"], v["cash_b"], v["ocf_b"], v["cash_return_text"])
for p in prints:
    print(p["quarter"], p["published"], p["raw"], p["sales_pct"], p["backlog_pct"], p["deliv_pct"], p["op_margin"], p["op_margin_bp"], p["eps_q"], p["eps_q_prior"], p["eps_pct"])
for x in guides:
    print(x["published"], x["fy"], x.get("eps_guide"), x.get("rev_guide_usd_b"), x.get("cfo_words"), x.get("deliv_words"), (x.get("note") or "")[:130])
