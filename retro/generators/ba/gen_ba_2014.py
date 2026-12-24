#!/usr/bin/env python3
"""
Extend retro/facts/BA.json with 2014-2017 (retro/README.md, "BA 2014-2017"), asserting that every earlier fact is unchanged. The downloads are those of
gen_ba_2010.py, to a later date:

    python3 retro/tools/edgar.py index 12927 DIR
    python3 retro/tools/edgar.py fetch 12927 DIR --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 8-K 8-K/A
    python3 -I retro/generators/ba/gen_ba_2014.py DIR          # -> retro/facts/BA.json, DIR/checklist_2014.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

It reads the sheet of gen_ba.py and gen_ba_2010.py out of retro/facts/BA.json (sources BO1-BO54 and what cites them), so it can run again on its own output, and keeps
any fact of a later range. Every figure is read from its own labelled row, every quotation asserted word for word, and only filings of 2014-2017 are read.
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

# ── the 2008-2013 sheet, taken out of the current one and compared with its hash; facts of a later range are put back at the end ──
FIRST, LAST = "2014-01-01", "2017-12-31"
sheet = json.load(open(OUT, encoding="utf-8"))


def part(keep):
    return {k: ([x for x in v if keep(x["published"])] if isinstance(v, list) else {s: x for s, x in v.items() if keep(x["published"])}) for k, v in sheet.items()
            if isinstance(v, list) or k == "sources"}


early, late = part(lambda d: d < FIRST), part(lambda d: d > LAST)
old = {k: early.get(k, v) for k, v in sheet.items() if not k.startswith("price_check_") or k == "price_check_2010"}
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "5ed2041c1e9418c3a75d3c8e0d510aa3dd21077d712aa20c6da27ff7696533ca", ("the 2008-2013 facts changed", digest)

SRC = {
    "BO55": ("0000950123-14-000750", "eightk", "Q4 and full-year 2013 results (8-K)", "the Q4 2013 print and guide, and the 2013 figures"),
    "BO56": ("0000012927-14-000004", "tenk", "FY2013 Form 10-K", "the FY2013 history vintage; the business and demand sentences"),
    "BO57": ("0000012927-14-000015", "eightk", "Changes to retirement plans (8-K)", "words only: a curtailment charge in GAAP earnings of 2014, no figure of the guide changed"),
    "BO58": ("0000950123-14-004017", "eightk", "Q1 2014 results (8-K)", "the Q1 2014 print and guide"),
    "BO59": ("0000950123-14-007318", "eightk", "Q2 2014 results (8-K)", "the Q2 2014 print and guide"),
    "BO60": ("0000950123-14-010390", "eightk", "Q3 2014 results (8-K)", "the Q3 2014 print and guide"),
    "BO61": ("0000012927-14-000065", "eightk", "Share repurchase and dividend (8-K)", "the $0.91 quarterly dividend"),
    "BO62": ("0000950123-15-000561", "eightk", "Q4 and full-year 2014 results (8-K)", "the Q4 2014 print and guide, and the 2014 figures"),
    "BO63": ("0000012927-15-000011", "tenk", "FY2014 Form 10-K", "the FY2014 history vintage; the business and demand sentences"),
    "BO64": ("0000950123-15-004560", "eightk", "Q1 2015 results (8-K)", "the Q1 2015 print and guide"),
    "BO65": ("0000012927-15-000050", "eightk", "Charge on the KC-46 tanker (8-K)", "words only: a charge of $0.77 per share, the 2015 EPS guide to be updated on July 22"),
    "BO66": ("0000950123-15-007564", "eightk", "Q2 2015 results (8-K)", "the Q2 2015 print and guide"),
    "BO67": ("0000950123-15-010348", "eightk", "Q3 2015 results (8-K)", "the Q3 2015 print and guide"),
    "BO68": ("0000012927-15-000083", "eightk", "Share repurchase and dividend (8-K)", "the $1.09 quarterly dividend"),
    "BO69": ("0000012927-16-000086", "eightk", "747 production rate and charge (8-K)", "words only: a charge of $0.84 per share in the fourth quarter of 2015"),
    "BO70": ("0000950123-16-013052", "eightk", "Q4 and full-year 2015 results (8-K)", "the Q4 2015 print and guide, and the 2015 figures"),
    "BO71": ("0000012927-16-000094", "eightk", "Slides of the fourth-quarter 2015 call (8-K)", "what the company's adjusted 2014 and 2015 core EPS leave out: display only"),
    "BO72": ("0000012927-16-000099", "tenk", "FY2015 Form 10-K", "the FY2015 history vintage; the business and demand sentences"),
    "BO73": ("0000950123-16-016033", "eightk", "Q1 2016 results (8-K)", "the Q1 2016 print and guide"),
    "BO74": ("0000012927-16-000137", "eightk", "787 reclassification, 747 and KC-46 charges (8-K)", "words only: an after-tax impact of $2.1 billion, the 2016 EPS guide to be updated on July 27"),
    "BO75": ("0000950123-16-018547", "eightk", "Q2 2016 results (8-K)", "the Q2 2016 print and guide"),
    "BO76": ("0000950123-16-020852", "eightk", "Q3 2016 results (8-K)", "the Q3 2016 print and guide"),
    "BO77": ("0000012927-16-000170", "eightk", "Dividend and share repurchase (8-K)", "the $1.42 quarterly dividend"),
    "BO78": ("0000950123-17-000426", "eightk", "Q4 and full-year 2016 results (8-K)", "the Q4 2016 print and guide, and the 2016 figures"),
    "BO79": ("0000012927-17-000006", "tenk", "FY2016 Form 10-K", "the FY2016 history vintage; the business and demand sentences"),
    "BO80": ("0000950123-17-003588", "eightk", "Q1 2017 results (8-K)", "the Q1 2017 print and guide"),
    "BO81": ("0000950123-17-006317", "eightk", "Q2 2017 results (8-K)", "the Q2 2017 print and guide"),
    "BO82": ("0000950123-17-009196", "eightk", "Q3 2017 results (8-K)", "the Q3 2017 print and guide, and the 2016 segment revenues on the lines in use from July 1, 2017"),
    "BO83": ("0000012927-17-000082", "eightk", "Dividend and share repurchase (8-K)", "the $1.71 quarterly dividend"),
}
EXH = {"BO68": "EX-99.2__*.rows.txt", "BO71": "EX-99.2__*.rows.txt"}      # 8-Ks with two exhibits: the one read
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    fs = glob.glob(os.path.join(DIR, folder, acc, EXH.get(sid) or {"tenk": "10-K__*.rows.txt", "eightk": "EX-99*.rows.txt"}[folder]))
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
            rest = re.sub(r"(\d)\. (\d)", r"\1.\2", rest)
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
assert all(FIRST <= p[0] <= LAST for p in PUB.values()) and [p[0] for p in PUB.values()] == sorted(p[0] for p in PUB.values())
g = lambda a, b: round((b / a - 1) * 100, 1) + 0.0

# ── prices: the 10-Ks' quarterly high and low against Yahoo's ──
nprice, off = 0, []
for sid, y1 in (("BO63", 2014), ("BO79", 2016)):
    hi, lo = row(sid, "High", 8), row(sid, "Low", 8)
    for i in range(8):
        y, q = y1 - i // 4, 4 - i % 4
        ds = [PX[d] for d in DAYS if d[:4] == str(y) and (int(d[5:7]) + 2) // 3 == q]
        for printed, yahoo in ((hi[i], max(x[0] for x in ds)), (lo[i], min(x[1] for x in ds))):
            if abs(printed / yahoo - 1) > 0.005:
                off.append((y, q, printed, round(yahoo, 2)))
            nprice += 1
assert nprice == 32 and not off, off

# ── annual history: each year from the latest filing public on the vintage's date that reports it ──
FIVE = r"^Five-Year Summary \(Unaudited\)$"
CONT = "Diluted earnings per share from continuing operations"
STM = r"^Consolidated Statements of Operations$"
POS = r"^Consolidated Statements of Financial Position$"
TENK = {"BO56": 2013, "BO63": 2014, "BO72": 2015, "BO79": 2016}
for s, y in TENK.items():
    assert re.search(rf"Dollars in millions, except per share data\) \| {y} \| {y - 1} \|", TXT[load(s)])
five = lambda sid, label: dict(zip(range(TENK[sid], TENK[sid] - 5, -1), row(sid, label, 5, FIVE, -1)))
eps5 = {s: five(s, CONT) for s in TENK}
rev5 = {s: five(s, "Total revenues") for s in TENK}
dil3 = {s: dict(zip(range(TENK[s], TENK[s] - 3, -1), row(s, "Diluted weighted average shares outstanding", 3))) for s in TENK}
back = {s: row(s, "Total(?: contractual backlog)?", 2, r"^Contractual Backlog:?$", -1) for s in TENK}
assert [eps5["BO79"][y] for y in (2016, 2015, 2014, 2013, 2012)] == [7.61, 7.44, 7.38, 5.96, 5.11] and (eps5["BO56"][2009], eps5["BO72"][2011]) == (1.87, 5.33)

X09 = old["history_vintages"][-1]["eps_excluded"]["2009"]
ADJ11 = old["history_vintages"][-1]["eps_normalized"]["2011"]
# one-offs of each year, as the releases state them a share; none is near half the year's EPS, and no filing gives an EPS without them alone
need("BO55", "Core and GAAP earnings per share includes a charge of $0.34 per share related to A-12 partially offset by a benefit of $0.28 per share for a tax regulation change.")
need("BO58", "previously announced non-cash charges totaling $334 million ($0.29 per share) for retirement plan changes")
need("BO59", "Second-quarter 2014 results included a $272 million after-tax charge ($0.37 per share) on the KC-46A Tanker program")
need("BO70", "reflecting the KC-46 Tanker (2Q) and 747 program (4Q) charges ($1.61 per share)")
need("BO75", "$3.23 per share impact related to previously announced 787 R&D reclassification and 747 & Tanker charges")
need("BO76", "favorable tax items ($0.98 per share)")
assert max(0.34 / 5.96, (0.29 + 0.37) / 7.38, 1.61 / 7.44, (0.24 + 3.23) / 7.61) < 0.5
# the adjusted figures of the slides start from core EPS, which leaves out pension cost too
need("BO71", "2014 Core EPS of $8.60 adjusted for 2007-2010 tax settlement & basis restoration ($0.71) and KC-46A Tanker charge $0.37")
need("BO71", "2015 Core EPS of $7.72 adjusted for KC-46A Tanker charge $0.77 and 747 charge $0.84")
# core EPS: what it leaves out, in each release
CORE = {s: need(s, next(d for d in ("the net earnings per share impact of unallocated pension and post-retirement expense", "the net earnings per share impact of unallocated pension and other postretirement benefit expense")
                        if d in TXT[load(s)])) for s, (_, f, t, _) in SRC.items() if f == "eightk" and re.match(r"Q\d .*results", t)}
assert len(CORE) == 16

prev = old["history_vintages"][-1]                         # the FY2012 vintage
gaap = lambda v, s: {"figure": v, "source": s, "basis": "GAAP"}
comp = lambda v, s, r, rs: {"figure": v, "source": s, "basis": "the company's, before the items it lists", "reported": r, "reported_source": rs}
EPS, REV, REVS, SHR, SHRS = ({int(k): v for k, v in prev[n].items()} for n in ("eps_detail", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"))
DEMAND = "The commercial aircraft market is predominantly driven by long-term trends in airline passenger and cargo traffic."
WHY = {k: (f"In {y}, {p}% of our revenues were earned pursuant to U.S. government contracts, which include foreign military sales through the U.S. government.", DEMAND)
       for (k, y), p in zip(TENK.items(), (34, 30, 27, 23))}
CYCLE = {k: "Our strategy also benefits as the cyclicality of commercial and defense markets often offset." if y == 2013 else
         "Our strategy also benefits us as the cyclicality of commercial and defense markets sometimes offset." for k, y in TENK.items()}
CANCEL = "could cause customers to seek to postpone or cancel contractual orders and/or payments to us"
ENV = "Demand for our commercial aircraft is further influenced by airline profitability, availability of aircraft financing, world trade policies, government-to-government relations, technological changes, price and other competitive factors, fuel prices, terrorism, epidemics and environmental regulations."
BASE_NOTE = "diluted EPS from continuing operations (before the cumulative effect of accounting changes), each year from the latest filing that reports it, up to the {year} 10-K; a year for which the company publishes an EPS before the one-off items it lists uses that figure: "
N = {2005: "2005 $2.39 before tax settlements and business sales ($3.19 as reported; Q4 2006 release)",
     2006: "2006 $3.83 before the settlement with the Department of Justice and the Connexion exit ($2.84; Q4 2007 release, whose definition keeps tax items in)",
     2007: "2007 $5.26 (as reported from continuing operations)",
     2008: "2008 as reported, $3.65, with the strike and the 747 charge in it: no EPS without them is published, only estimates of each effect",
     2009: f"2009 is excluded: {X09}",
     2010: "2010 as reported, $4.46, with a tax settlement of $0.50 and a health care tax charge of $0.20 in it: no EPS without them is published",
     2011: "2011 $4.81 before a tax settlement of $0.53 a share ($5.33 as reported from continuing operations; Q4 2011 release)",
     2012: "2012 as reported, $5.11: core EPS leaves out pension cost, which recurs",
     2013: "2013 as reported, $5.96, with a litigation charge of $0.34 and a tax benefit of $0.28 in it: no EPS without them is published",
     2014: "2014 as reported, $7.38, with a tanker charge of $0.37, retirement plan charges of $0.29 and tax benefits in it: no EPS without them alone is published",
     2015: "2015 as reported, $7.44, with charges of $1.61 a share on the tanker and the 747 in it: no EPS without them alone is published",
     2016: "2016 as reported, $7.61, with second-quarter items of $3.23 a share (787 reclassification, 747 and tanker charges) and tax benefits in it: no EPS without them alone is published"}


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
    inv = "Short-term and other investments"
    cash, sti = row(sid, "Cash and cash equivalents", 2, POS), row(sid, inv, 2, POS)
    ocf = row(sid, r"Net cash provided(?:/\(used\))? by operating activities", 3, r"^Consolidated Statements of Cash Flows$")
    line = next(l for l in ROWS[sid] if re.match(r"Common shares repurchased \| \([\d,]+\)", l))
    b0 = -num(re.findall(NUM, need(sid, line))[0])
    assert b0 == {2013: 2801, 2014: 6001, 2015: 6751, 2016: 7001}[y]
    bought = f"common shares repurchased ${b0:,.0f}M in {y} ({year} 10-K)"
    dl = [num(re.findall(NUM, re.sub(r"\(\d\)", "", need(sid, l)))[-1]) for l in ROWS[sid] if l.startswith("Deliveries |")][:2]
    seg = [(n_, row(sid, label, 2, FIVE, -1)) for n_, label in (("Commercial Airplanes", "Commercial Airplanes"), ("Defense, Space & Security", r"Total (?:Boeing )?Defense, Space & Security"),
                                                                 ("Boeing Capital", "Boeing Capital"))]
    q1, q2 = need(sid, WHY[sid][0]), need(sid, WHY[sid][1])
    need(sid, CANCEL)
    v = {"published": PUB[sid][0], "sources": list(dict.fromkeys([sid] + [d["source"] for d in E.values()] + [d["reported_source"] for d in E.values() if "reported_source" in d]
                                                                 + list(RS.values()) + list(SS.values()) + ["BO31"])),
         "company": "The Boeing Company", "exchange": "NYSE", "fy_label": lab,
         "why": f"'{need(sid, CYCLE[sid]).rstrip('.')}' ({year} 10-K, Item 7): the 10-K calls both of its markets cyclical, so CYCLICAL, although it says that they {'often' if y == 2013 else 'sometimes'} offset each other "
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
    # the themes live while this 10-K is the latest one: CLOUD throughout, ECOMMERCE from January 2015, STREAMING from August 2015, ENERGY_TRANSITION from December 2015
    low = TXT[sid].lower()
    for w in ("cloud", "e-commerce", "ecommerce", "internet", "online", "streaming", "television", "climate", "emission", "greenhouse", "decarbon", "renewable"):
        assert w not in low, (sid, w, "the 10-K uses the word: read it")
    v["theme_reads"] = {"CLOUD": f"the {year} 10-K does not use the word cloud", "ECOMMERCE": "nor e-commerce or internet"}
    if y >= 2014:
        need(sid, ENV)
        v["theme_reads"].update(STREAMING="nor streaming or television", ENERGY_TRANSITION="nor climate or emissions, and names 'environmental regulations' as one of many influences on aircraft demand")
    v["key_tail"] = "The 10-K says airline customers\n  may seek to postpone or cancel orders, and ties demand to traffic growth."
    return v, dl


vint, dlv = [], {}
for s in TENK:
    v, dlv[s] = vintage(s)
    vint.append(json.loads(json.dumps(v)))
assert [dlv[s] for s in TENK] == [[648, 601], [723, 648], [762, 723], [748, 762]]

# ── the quarterly releases ──
#   source, quarter, fy, q, period end, next print, note (text, quote)
PRINTS = [
    ("BO55", "Q4 2013", 2013, 4, "2013-12-31", "Q1 2014 print (late April)",
     ("the release on one-offs", "Core and GAAP earnings per share includes a charge of $0.34 per share related to A-12 partially offset by a benefit of $0.28 per share for a tax regulation change.")),
    ("BO58", "Q1 2014", 2014, 1, "2014-03-31", "Q2 2014 print (late July)",
     ("the release on one-offs", "GAAP earnings from operations included previously announced non-cash charges totaling $334 million ($0.29 per share) for retirement plan changes.")),
    ("BO59", "Q2 2014", 2014, 2, "2014-06-30", "Q3 2014 print (late October)",
     ("the release on one-offs", "Second-quarter 2014 results included a $272 million after-tax charge ($0.37 per share) on the KC-46A Tanker program reflecting the cost of additional engineering and systems installation work required to complete the Engineering and Manufacturing Development contract. Favorable tax items include the previously announced tax benefit of $116 million for the 2007-2008 tax settlement, as well as an additional tax benefit of $408 million in the second quarter.")),
    ("BO60", "Q3 2014", 2014, 3, "2014-09-30", "Q4 2014 print (late January)",
     ("the release on its guide", "GAAP earnings per share guidance for 2014 increased to between $6.90 and $7.10, from $6.85 to $7.05.")),
    ("BO62", "Q4 2014", 2014, 4, "2014-12-31", "Q1 2015 print (late April)",
     ("the release on a one-off a year earlier", "Fourth-quarter 2013 results included a $406 million non-cash charge ($0.34 per share) related to the A-12 settlement.")),
    ("BO64", "Q1 2015", 2015, 1, "2015-03-31", "Q2 2015 print (late July)",
     ("the release on its guide", "The Company reaffirmed its 2015 financial and deliveries guidance.")),
    ("BO66", "Q2 2015", 2015, 2, "2015-06-30", "Q3 2015 print (late October)",
     ("the release on a one-off", "Second quarter 2015 results included the previously announced $536 million after-tax charge ($0.77 per share) on the KC-46 Tanker program reflecting higher estimated costs.")),
    ("BO67", "Q3 2015", 2015, 3, "2015-09-30", "Q4 2015 print (late January)",
     ("the release on its guide", "GAAP earnings per share guidance for 2015 increased to between $7.65 and $7.85, from $7.60 and $7.80.")),
    ("BO70", "Q4 2015", 2015, 4, "2015-12-31", "Q1 2016 print (late April)",
     ("the release on a one-off", "Fourth quarter 2015 results reflect the previously announced $569 million after-tax charge ($0.84 per share) on the 747 program as a result of a slow recovery in the air cargo market")),
    ("BO73", "Q1 2016", 2016, 1, "2016-03-31", "Q2 2016 print (late July)",
     ("the release on a one-off", "a $156 million after-tax charge ($0.24 per share) on the KC-46 Tanker program to maintain schedule")),
    ("BO75", "Q2 2016", 2016, 2, "2016-06-30", "Q3 2016 print (late October)",
     ("the release on one-offs", "GAAP loss per share of $0.37 and core loss per share (non-GAAP)* of $0.44 reflect the previously announced 787 cost reclassification ($1.33 per share) and charges on the 747 program ($1.28 per share) and the KC-46 Tanker program ($0.62 per share)")),
    ("BO76", "Q3 2016", 2016, 3, "2016-09-30", "Q4 2016 print (late January)",
     ("the release on tax items", "reflecting overall solid execution on production programs and services, favorable tax items ($0.98 per share), and timing of aircraft deliveries")),
    ("BO78", "Q4 2016", 2016, 4, "2016-12-31", "Q1 2017 print (late April)",
     ("the release on a one-off", "a $243 million pre-tax charge on the KC-46 Tanker program primarily related to additional effort to incorporate previously identified changes into initial production aircraft")),
    ("BO80", "Q1 2017", 2017, 1, "2017-03-31", "Q2 2017 print (late July)",
     ("the release on its guide", "GAAP earnings per share guidance increased to between $10.35 and $10.55 from $10.25 and $10.45")),
    ("BO81", "Q2 2017", 2017, 2, "2017-06-30", "Q3 2017 print (late October)",
     ("the release on its guide", "GAAP earnings per share guidance increased to between $11.10 and $11.30 from $10.35 and $10.55")),
    ("BO82", "Q3 2017", 2017, 3, "2017-09-30", "Q4 2017 print (late January)",
     ("the release on its guide", "Full year EPS guidance is increased to between $11.20 and $11.40 from $11.10 and $11.30")),
]
DELIV = r"^Deliveries \| "                                     # the last such line: the operating data, after the outlook table
quarter_cols = lambda sid, q, label: (lambda v: (v[:2], v[:2]) if q == 1 else (v[2:4], v[:2]))(row(sid, label, 2 if q == 1 else 4, STM, 0))
month = lambda sid: f"{PUB[sid][2]:%b} {PUB[sid][2].day}"
by_q = {p["quarter"]: p for p in old["prints"]}
actual = {n: dict(rev=p["raw"]["rev_m"], op=p["raw"]["op_m"], deliv=p["raw"]["deliveries"], ce=p["eps_q"]) for n, p in by_q.items()}
backlog = {n: (p["raw"]["backlog_b"], p["source"]) for n, p in by_q.items()}
# a year-ago figure that differs from that quarter's own release: (own, as this release shows it)
RECAST = {"Q4 2013": {"op": (1629, 1624)}}         # as the other 2013 releases show the operating earnings of 2012

prints, guides = [], []
ENDS = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
for sid, name, fy, q, end, nxt, note in PRINTS:
    load(sid)
    C = lambda label: quarter_cols(sid, q, label)
    (rv, yrv), (op, yop) = C("Total revenues"), C(r"Earnings(?:/\(loss\))? from operations")
    (ce, yce), (pt, ypt) = C(r"Diluted earnings(?:/\(loss\))? per share(?: from continuing operations)?"), C(r"Earnings(?:/\(loss\))? before income taxes")
    ds, yds = C(r"Weighted average diluted shares \(millions\)")
    dq = row(sid, "Total", 2 if q == 1 else 4, DELIV, -1)
    dy, dq = dq[:2], dq[-2:]
    ago = f"Q{q} {fy - 1}"
    bk, (bk0, bsid) = row(sid, r"Total contractual backlog|Contractual backlog(?= \| \$)", 1)[0], backlog[ago]
    if bk > 10000:                                         # printed in millions from the Q3 2017 release on
        bk = round(bk / 1000, 3)
    bb = need(sid, re.search(r"[Dd]uring the quarter, the company repurchased .*?\.(?= [A-Z])", TXT[sid])[0])
    basis = "diluted EPS from continuing operations" if re.search(r"Diluted earnings per share from continuing operations \|", TXT[sid]) else "diluted EPS (GAAP)"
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
         "eps_q": ce[0], "eps_q_prior": ce[1], "eps_basis": basis, "eps_pct": g(ce[1], ce[0]) if ce[1] > 0 else round((ce[0] - ce[1]) / abs(ce[1]) * 100, 1),
         "diluted_shares_m": ds[0], "next_print": nxt,
         "cash_return_text": f"'{bb.rstrip('.')}'",
         "note": f"{note[0]}: '{need(sid, note[1]).rstrip('.')}'"}
    if q == 4:
        tx = C(r"Income tax (?:expense|\(expense\)/benefit)")[1]
        y = f"FY{fy % 100:02d}"
        grp = []
        for n_, label in (("Commercial Airplanes", "Commercial Airplanes"), ("Defense, Space & Security", r"Total (?:Boeing )?Defense, Space & Security"),
                          ("Boeing Capital", "Boeing Capital")):
            a, b = row(sid, label, 4, r"^Summary of Business Segment Data$", 0)[:2]
            grp.append([n_, round(a / 1000, 3), g(b, a)])
        eps_, nt = yce[0], N[fy] + f" (Q4 {fy} release)"
        p["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_normalized": eps_, "eps_reported": yce[0], "revenue_usd_b": round(yrv[0] / 1000, 3), "diluted_shares_m": yds[0], "normalization_note": nt,
            "op_margin": round(yop[0] / yrv[0] * 100, 2), "pretax_margin": round(ypt[0] / yrv[0] * 100, 2),
            "pretax_margin_note": f"earnings before income taxes ${ypt[0]:,.0f}M / revenues ${yrv[0]:,.0f}M ({name} release)",
            "sales_growth": g(yrv[1], yrv[0]), "backlog_pct": p["backlog_pct"], "deliv_pct": g(dy[1], dy[0]),
            "tax_rate": round(-tx[0] / ypt[0], 4), "tax_note": f"income tax expense ${-tx[0]:,.0f}M / earnings before income taxes ${ypt[0]:,.0f}M",
            "groups": grp, "groups_basis": f"{y} revenues by segment ({name} release; other revenues and eliminations left out)"}
        k = next(s for s, yy in TENK.items() if yy == fy)       # the 10-K that follows has the same figures
        w = next(v for v in vint if v["fy_label"] == y)
        assert abs(bk - back[k][0] / 1000) < 0.11, (name, "backlog differs from the 10-K", bk, back[k])
        assert (yrv[0], yce[0], yds[0], yop[0], ypt[0], tx[0], dy) == (rev5[k][fy], eps5[k][fy], dil3[k][fy], *(row(k, l, 3, STM, 0)[0] for l in (
            "Earnings from operations", "Earnings before income taxes", "Income tax expense")), dlv[k]), (name, "differs from the 10-K")
        assert w["groups"] == grp and w["eps_normalized"].get(str(fy)) == eps_, (name, grp, w["groups"])
        assert sum(actual[f"Q{i} {fy}"]["rev"] for i in (1, 2, 3, 4)) == yrv[0] and sum(actual[f"Q{i} {fy}"]["deliv"] for i in (1, 2, 3, 4)) == dy[0], name
    prints.append(p)

    # the outlook table: the current guide is the first column; the year is in the title or ends the header
    i = [i for i, l in enumerate(ROWS[sid]) if re.match(r"Table [78]\. (?:20\d\d )?Financial Outlook", l)][-1]
    title = need(sid, ROWS[sid][i])
    hdr = need(sid, ROWS[sid][i + 1])
    gy = fy + (q == 4)
    assert re.match(rf"Table [78]\. {gy} Financial Outlook", title) or hdr.endswith(f"| {gy}"), (sid, title, hdr)
    assert "| Prior" not in title or title.index("Current") < title.index("Prior"), (sid, title)
    cell = {}
    for key, lab in (("rev", r"Revenue"), ("eps", r"(?:GAAP )?Earnings Per Share"), ("core", r"Core Earnings Per Share\*"), ("cfo", r"Operating Cash Flow ?1?"), ("deliv", r"Deliveries ?2?")):
        line = next(l for l in ROWS[sid][i + 1:] if re.match(lab + r" \| ", l))
        cell[key] = need(sid, line).split(" | ")[1]
    rng = lambda s: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    r_, e_, k_, c_, d_ = (rng(cell[k]) for k in ("rev", "eps", "core", "cfo", "deliv"))
    assert len(r_) == len(e_) == len(k_) == len(d_) == 2 and len(c_) == 1 and cell["cfo"][0] in "~>", (sid, cell)
    out = CORE[sid].split("impact of ")[1]
    guides.append({"fy": gy, "published": t[0], "source": sid, "doc": f"{name} release", "rev_guide_usd_b": r_, "eps_guide": e_,
                   "eps_words": re.sub(r"\s+", " ", cell["eps"]), "rev_words": re.sub(r"\s+", " ", cell["rev"]),
                   "cfo_words": ("more than" if cell["cfo"][0] == ">" else "about") + f" ${c_[0]:g} billion", "deliv_words": f"{d_[0]:g}-{d_[1]:g}",
                   "note": f"core EPS ${k_[0]:.2f}-{k_[1]:.2f} beside it leaves out {out}, which recurs, so it is display only"})

# the Q3 2017 release moves the 2016 segment revenues to the lines in use from July 1, 2017: a vintage from its own day, everything else as in the FY2016 10-K
SEGQ = need("BO82", "Effective July 1, 2017, we now operate in four principal segments: Commercial Airplanes; Defense, Space & Security, Global Services and Boeing Capital.")
QH = r"^\(Dollars in millions\) \| 06/30/17 \| 03/31/17 \| 12/31/16 \| 09/30/16 \| 06/30/16 \| 03/31/16$"
need("BO82", "(Dollars in millions) | 06/30/17 | 03/31/17 | 12/31/16 | 09/30/16 | 06/30/16 | 03/31/16")
seg16 = {n: row("BO82", n, 6, QH)[2:] for n in ("Commercial Airplanes", "Defense, Space & Security", "Global Services", "Boeing Capital", "Unallocated items, eliminations and other", "Total revenues")}
assert seg16["Total revenues"] == [actual[f"Q{i} 2016"]["rev"] for i in (4, 3, 2, 1)] and all(sum(v[i] for n, v in seg16.items() if n != "Total revenues") == seg16["Total revenues"][i] for i in range(4))
r16 = json.loads(json.dumps(vint[-1]))
r16.update(published=PUB["BO82"][0], sources=r16["sources"] + ["BO82"], groups=[[n, round(sum(v) / 1000, 3), None] for n, v in list(seg16.items())[:4]],
           groups_basis="FY16-recast revenues by segment (the lines in use from July 1, 2017; four quarters in the Q3 2017 release; other revenues and eliminations left out)")
vint.append(r16)

for sid, year, text, quote, claim in (
    ("BO57", 2014, "8-K of March 11, 2014", "GAAP earnings for 2014 will also include a non-cash pension curtailment charge of approximately $110 million that will be recorded in the first quarter.", None),
    ("BO65", 2015, "8-K of July 17, 2015", "The after-tax charge of $536 million ($0.77 per share) reflects higher estimated engineering and manufacturing costs",
     "The company will update guidance on Wednesday, July 22 and expects an adjustment to 2015 EPS guidance that will reflect the impact of the Tanker charge."),
    ("BO69", 2015, "8-K of January 21, 2016", "the company will recognize a $569 million after-tax charge ($0.84 per share) when it announces financial results for the fourth quarter of 2015", None),
    ("BO74", 2016, "8-K of July 21, 2016", "In total, the company will record an after-tax earnings impact of $2.1 billion.",
     "Guidance for 2016 revenue and cash is reaffirmed and the company will update earnings per share guidance on July 27."),
):
    guides.append({"fy": year, "published": PUB[sid][0], "source": sid, "doc": text, "note": f"{text}, no figure of the guide changed: '{need(sid, quote).rstrip('.')}'"
                   + (f"; '{need(sid, claim).rstrip('.')}'" if claim else "")})
guides.sort(key=lambda x: (x["published"], x["fy"]))

need("BO61", "declared that the company’s regular quarterly dividend will increase by 25 percent to 91 cents per share")
need("BO68", "declared that the company's quarterly dividend will increase 20 percent to $1.09 per share")
need("BO77", "declared the company's quarterly dividend will increase 30 percent to $1.42 per share")
need("BO83", "declared the company's quarterly dividend will increase 20 percent to $1.71 per share")
dividends = [{"published": PUB[s][0], "source": s, "quarterly": v, "note": n} for s, v, n in (
    ("BO61", 0.91, "$0.91 quarterly ('will increase by 25 percent to 91 cents per share', 8-K of December 15, 2014)"),
    ("BO68", 1.09, "$1.09 quarterly ('will increase 20 percent to $1.09 per share', 8-K of December 14, 2015)"),
    ("BO77", 1.42, "$1.42 quarterly ('will increase 30 percent to $1.42 per share', 8-K of December 12, 2016)"),
    ("BO83", 1.71, "$1.71 quarterly ('will increase 20 percent to $1.71 per share', 8-K of December 11, 2017)"))]

sources = {sid: {"published": PUB[sid][0], "filed": PUB[sid][1], "title": f"The Boeing Company, {title}",
                 "url": f"https://www.sec.gov/Archives/edgar/data/12927/{acc.replace('-', '')}/{acc}.txt", "supports": sup} for sid, (acc, _, title, sup) in SRC.items()}
facts = {}
for k, v in old.items():
    facts[k] = {**v, **sources, **late["sources"]} if k == "sources" else v + {"history_vintages": vint, "prints": prints, "guides": guides, "dividends": dividends}.get(k, []) + late[k] if isinstance(v, list) else v
facts["price_check_2014"] = f"the quarterly high and low prices of the 10-Ks for 2013-2016 ({nprice} figures) agree with Yahoo's within 0.5%"
facts.update({k: v for k, v in sheet.items() if k not in facts})             # a later range's own keys
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2014.json"), "w"), ensure_ascii=False, indent=1)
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
