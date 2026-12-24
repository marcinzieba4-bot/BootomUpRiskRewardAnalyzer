#!/usr/bin/env python3
"""
Extend retro/facts/BA.json with 2018-2021 (retro/README.md, "BA 2018-2021"), asserting that every earlier fact is unchanged. The downloads are those of
gen_ba_2014.py, to a later date:

    python3 retro/tools/edgar.py index 12927 DIR
    python3 retro/tools/edgar.py fetch 12927 DIR --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 8-K 8-K/A
    python3 -I retro/generators/ba/gen_ba_2018.py DIR          # -> retro/facts/BA.json, DIR/checklist_2018.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

It reads the sheet of gen_ba.py, gen_ba_2010.py and gen_ba_2014.py out of retro/facts/BA.json (sources BO1-BO83 and what cites them), so it can run again on its own
output, and keeps any fact of a later range. Every figure is read from its own labelled row, every quotation asserted word for word, and only filings of 2018-2021 are read.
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

# ── the 2008-2017 sheet, taken out of the current one and compared with its hash; facts of a later range are put back at the end ──
FIRST, LAST = "2018-01-01", "2021-12-31"
sheet = json.load(open(OUT, encoding="utf-8"))


def part(keep):
    return {k: ([x for x in v if keep(x["published"])] if isinstance(v, list) else {s: x for s, x in v.items() if keep(x["published"])}) for k, v in sheet.items()
            if isinstance(v, list) or k == "sources"}


early, late = part(lambda d: d < FIRST), part(lambda d: d > LAST)
old = {k: early.get(k, v) for k, v in sheet.items() if not k.startswith("price_check_") or k in ("price_check_2010", "price_check_2014")}
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "ba67dc4bf39d1ee71058a874e30095afe4a0735990450331bcc878366a5d5f5c", ("the 2008-2017 facts changed", digest)

SRC = {
    "BO84": ("0000950123-18-000555", "eightk", "Q4 and full-year 2017 results (8-K)", "the Q4 2017 print and guide, the 2017 figures, and 2017 as restated for the new revenue standard, the base of the 2018 guide"),
    "BO85": ("0000012927-18-000007", "tenk", "FY2017 Form 10-K", "the FY2017 history vintage; the business and demand sentences"),
    "BO86": ("0000950123-18-003776", "eightk", "Q1 2018 results (8-K)", "the Q1 2018 print and guide"),
    "BO87": ("0001193125-18-145009", "eightk", "Agreement to acquire KLX (8-K)", "words only: no change to the 2018 guide"),
    "BO88": ("0000012927-18-000041", "eightk", "Partnership with Embraer (8-K)", "words only: no impact on the 2018 guide"),
    "BO89": ("0000012927-18-000044", "eightk", "Write-off of the Spirit receivable (8-K)", "words only: a charge of $0.21 per share in the second quarter of 2018"),
    "BO90": ("0000950123-18-006979", "eightk", "Q2 2018 results (8-K)", "the Q2 2018 print and guide"),
    "BO91": ("0000950123-18-010091", "eightk", "Q3 2018 results (8-K)", "the Q3 2018 print and guide"),
    "BO92": ("0000012927-18-000073", "eightk", "Dividend and share repurchase (8-K)", "the $2.055 quarterly dividend"),
    "BO93": ("0000950123-19-000440", "eightk", "Q4 and full-year 2018 results (8-K)", "the Q4 2018 print and guide, the 2018 figures, and 2017 on the new revenue standard"),
    "BO94": ("0000012927-19-000010", "tenk", "FY2018 Form 10-K", "the FY2018 history vintage, with 2016 and 2017 on the new revenue standard; the business and demand sentences"),
    "BO95": ("0000012927-19-000023", "eightk", "737 production rate (8-K)", "words only: 42 airplanes per month from mid-April 2019"),
    "BO96": ("0000950123-19-003561", "eightk", "Q1 2019 results (8-K)", "the Q1 2019 print; the 2019 guide no longer stands"),
    "BO97": ("0000012927-19-000053", "eightk", "Charge on the 737 MAX grounding (8-K)", "words only: a charge of $8.74 per share in the second quarter of 2019"),
    "BO98": ("0000950123-19-006601", "eightk", "Q2 2019 results (8-K)", "the Q2 2019 print"),
    "BO99": ("0001193125-19-272082", "eightk", "Q3 2019 results (8-K)", "the Q3 2019 print"),
    "BO100": ("0000012927-19-000083", "eightk", "737 production suspended (8-K)", "words only: 737 production suspended from January 2020"),
    "BO101": ("0000012927-20-000006", "eightk", "737 MAX return to service (8-K)", "words only: the ungrounding estimated for mid-2020"),
    "BO102": ("0001193125-20-017662", "eightk", "Q4 and full-year 2019 results (8-K)", "the Q4 2019 print and the 2019 figures"),
    "BO103": ("0000012927-20-000014", "tenk", "FY2019 Form 10-K", "the FY2019 history vintage; the business and demand sentences"),
    "BO104": ("0000012927-20-000030", "eightk", "Actions on COVID-19 (8-K)", "the dividend suspended and the repurchase authorization ended"),
    "BO105": ("0001193125-20-124475", "eightk", "Q1 2020 results (8-K)", "the Q1 2020 print"),
    "BO106": ("0001193125-20-201808", "eightk", "Q2 2020 results (8-K)", "the Q2 2020 print"),
    "BO107": ("0001193125-20-279185", "eightk", "Q3 2020 results (8-K)", "the Q3 2020 print"),
    "BO108": ("0000012927-21-000003", "eightk", "Agreement with the Department of Justice (8-K)", "words only: a charge of $743.6 million in the fourth quarter of 2020"),
    "BO109": ("0001193125-21-018429", "eightk", "Q4 and full-year 2020 results (8-K)", "the Q4 2020 print and the 2020 figures"),
    "BO110": ("0000012927-21-000011", "tenk", "FY2020 Form 10-K", "the FY2020 history vintage; the business and demand sentences"),
    "BO111": ("0000012927-21-000035", "eightk", "Q1 2021 results (8-K)", "the Q1 2021 print"),
    "BO112": ("0000012927-21-000059", "eightk", "787 program update (8-K)", "words only: the 787 production rate below five per month"),
    "BO113": ("0000012927-21-000068", "eightk", "Q2 2021 results (8-K)", "the Q2 2021 print"),
    "BO114": ("0000012927-21-000087", "eightk", "Q3 2021 results (8-K)", "the Q3 2021 print"),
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

usd = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
eps_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"

# ── prices: the 10-Ks print the aggregate market value at June 30's close; divided by the shares it is within its rounding of Yahoo's close ──
nprice = 0
for sid, day in (("BO94", "2018-06-29"), ("BO103", "2019-06-28"), ("BO110", "2020-06-30")):
    q = re.search(r"As of June 30, \d{4}, there were ([\d,]+) common shares outstanding held by nonaffiliates of the registrant, and the aggregate market value of the common shares \(based upon the closing price "
                  r"of these shares on the New York Stock Exchange\) was approximately \$([\d.]+) billion\.", TXT[load(sid)])
    need(sid, q[0])
    n_, v_ = float(q[1].replace(",", "")), float(q[2])
    assert abs(PX[day][2] * n_ / 1e9 - v_) <= 0.0501, (sid, PX[day][2], n_, v_)
    nprice += 1

# ── annual history: each year from the latest filing public on the vintage's date that reports it ──
FIVE = r"^Five-Year Summary \(Unaudited\)$"
STM = r"^Consolidated Statements of Operations$"
POS = r"^Consolidated Statements of Financial Position$"
CONT = r"Diluted (?:\(loss\)/)?earnings per share(?: from continuing operations)?"
OPER = r"(?:\(Loss\)/earnings|Earnings/\(loss\)|Earnings|Loss) from operations"
PRE = r"(?:\(Loss\)/earnings|Earnings/\(loss\)|Earnings|Loss) before income taxes"
TAX = r"Income tax (?:expense|benefit|\(expense\)/benefit|benefit/\(expense\))"
TENK = {"BO85": 2017, "BO94": 2018, "BO103": 2019, "BO110": 2020}
for s, y in TENK.items():
    assert re.search(rf"Dollars in millions, except per share data\) \| {y} \| {y - 1} \|", TXT[load(s)])
five = lambda sid, label: dict(zip(range(TENK[sid], TENK[sid] - 5, -1), row(sid, label, 5, FIVE, -1)))
eps5 = {s: five(s, CONT) for s in TENK}
rev5 = {s: five(s, "Revenues") for s in TENK}
dil3 = {s: dict(zip(range(TENK[s], TENK[s] - 3, -1), row(s, "Diluted weighted average shares outstanding", 3))) for s in TENK}
back = {s: row(s, "Contractual backlog", 2) for s in TENK}
assert [eps5["BO110"][y] for y in (2020, 2019, 2018, 2017, 2016)] == [-20.88, -1.12, 17.85, 13.85, 7.83] and (eps5["BO85"][2017], eps5["BO85"][2016]) == (13.43, 7.61)

X09 = old["history_vintages"][-1]["eps_excluded"]["2009"]
ADJ11 = old["history_vintages"][-1]["eps_normalized"]["2011"]
# one-offs of 2017 and 2018, as the releases state them a share; none is near half the year's EPS, and no filing gives an EPS without them alone
need("BO84", "which reduced income tax expense by $1,051 million and increased fourth-quarter earnings per share by $1.74")
need("BO90", "Results also reflect a charge related to the previously announced Spirit litigation outcome ($0.21 per share).")
need("BO91", "a tax benefit related to a tax settlement ($0.71 per share)")
need("BO91", "charges related to planned investments in the newly awarded T-X Trainer and MQ-25 programs ($0.93 per share)")
assert 1.74 < 13.43 - 1.74 and max(0.21 + 0.93, 0.71) / 17.85 < 0.5
# 2019 and 2020 are losses, on the company's core figure too, and no release prints an EPS without the charges alone
need("BO102", "GAAP loss per share of ($1.12) and core (non-GAAP)* loss per share of ($3.47)")
need("BO109", "GAAP loss per share of ($20.88) and core (non-GAAP)* loss per share of ($23.25)")
X19 = "a loss of $(1.12) a share; core EPS, which leaves out pension cost, is a loss too, $(3.47), and the company publishes no EPS without the 737 MAX charges alone"
X20 = "a loss of $(20.88) a share; core EPS, which leaves out pension cost, is a loss too, $(23.25), and the company publishes no EPS without its charges alone"
LOSS = {2019: X19, 2020: X20}
# core EPS: what it leaves out, in each release
OUT_ = {s: next(m for m in ("unallocated pension and other postretirement benefit expense", "the FAS/CAS service cost adjustment and Non-operating pension and postretirement expenses") if m in TXT[load(s)])
        for s, (_, f, t, _) in SRC.items() if f == "eightk" and re.match(r"Q\d .*results", t)}
for s, m in OUT_.items():
    need(s, m)
assert len(OUT_) == 16

prev = old["history_vintages"][-1]                         # the FY2016 figures on the segment lines of July 1, 2017
gaap = lambda v, s: {"figure": v, "source": s, "basis": "GAAP"}
comp = lambda v, s, r, rs: {"figure": v, "source": s, "basis": "the company's, before the items it lists", "reported": r, "reported_source": rs}
EPS, REV, REVS, SHR, SHRS = ({int(k): v for k, v in prev[n].items()} for n in ("eps_detail", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"))
DEMAND = "The commercial aircraft market is predominantly driven by long-term trends in airline passenger and cargo traffic."
WHY = {k: f"In {y}, {p}% of our revenues were earned pursuant to U.S. government contracts, which include {'FMS' if y == 2020 else 'foreign military sales (FMS)'} through the U.S. government."
       for (k, y), p in zip(TENK.items(), (31, 31, 39, 51))}
OFFSET = "Our strategy also benefits us as the cyclicality of commercial and defense markets sometimes offset."
CYCL = "Traditionally, the airline industry has been cyclical and very competitive and has experienced significant profit swings and constant challenges to be more cost competitive."
CANCEL = "could cause customers to seek to postpone or cancel contractual orders and/or payments to us"
ENV = "Demand for our commercial aircraft is further influenced by airline profitability, availability of aircraft financing, world trade policies, government-to-government relations, technological advances, price and other competitive factors, fuel prices, terrorism, epidemics and environmental regulations."
STRAT = "Our strategy is centered on successful execution in healthy core businesses – Commercial Airplanes (BCA), Defense, Space & Security (BDS), and Global Services (BGS) – supplemented and supported by Boeing Capital (BCC)."
BASE_NOTE = "diluted EPS from continuing operations (before the cumulative effect of accounting changes), each year from the latest filing that reports it, up to the {year} 10-K; a year for which the company publishes an EPS before the one-off items it lists uses that figure: "
N = {2008: "2008 as reported, $3.65, with the strike and the 747 charge in it: no EPS without them is published, only estimates of each effect",
     2009: f"2009 is excluded: {X09}",
     2010: "2010 as reported, $4.46, with a tax settlement of $0.50 and a health care tax charge of $0.20 in it: no EPS without them is published",
     2011: "2011 $4.81 before a tax settlement of $0.53 a share ($5.33 as reported from continuing operations; Q4 2011 release)",
     2012: "2012 as reported, $5.11: core EPS leaves out pension cost, which recurs",
     2013: "2013 as reported, $5.96, with a litigation charge of $0.34 and a tax benefit of $0.28 in it: no EPS without them is published",
     2014: "2014 as reported, $7.38, with a tanker charge of $0.37, retirement plan charges of $0.29 and tax benefits in it: no EPS without them alone is published",
     2015: "2015 as reported, $7.44, with charges of $1.61 a share on the tanker and the 747 in it: no EPS without them alone is published",
     2016: "2016 as reported, $7.61, with second-quarter items of $3.23 a share (787 reclassification, 747 and tanker charges) and tax benefits in it: no EPS without them alone is published",
     2017: "2017 as reported, $13.43, with a benefit of $1.74 a share from the tax law of December 2017 in it: no EPS without it is published",
     2018: "2018 as reported, $17.85, with charges of $0.93 (T-X and MQ-25) and $0.21 (a litigation outcome) and a tax settlement of $0.71 a share in it: no EPS without them alone is published",
     2019: f"2019 is excluded: {X19}", 2020: f"2020 is excluded: {X20}"}
RESTATED = {2016: "2016 $7.83 on the new revenue standard ($7.61 as first reported; 2015 and earlier are not restated), with items of $3.23 a share in the second quarter (787 reclassification, 747 and tanker charges) and tax benefits in it: no EPS without them alone is published",
            2017: "2017 $13.85 on the new revenue standard ($13.43 as first reported), with the tax law of December 2017 in it: no EPS without it is published"}
GROUPS = (("Commercial Airplanes", "Commercial Airplanes"), ("Defense, Space & Security", "Defense, Space & Security"), ("Global Services", "Global Services"), ("Boeing Capital", "Boeing Capital"))


def vintage(sid):
    y = TENK[sid]
    lab, year = f"FY{y % 100:02d}", f"FY{y}"
    for k, v in eps5[sid].items():                        # the years this 10-K reports; 2013-2020 are GAAP, a loss year is excluded
        if k in LOSS:
            assert v < 0, (sid, k)
        else:
            EPS[k] = gaap(v, sid)
    REV.update({k: round(v / 1000, 3) for k, v in rev5[sid].items()})
    REVS.update(dict.fromkeys(rev5[sid], sid))
    SHR.update(dil3[sid])
    SHRS.update(dict.fromkeys(dil3[sid], sid))
    ten = lambda d: {str(k): d[k] for k in sorted(d) if k > y - 10}
    E, R, RS, S, SS = (ten(d) for d in (EPS, REV, REVS, SHR, SHRS))
    out = {str(k): x for k, x in {2009: X09, **LOSS}.items() if y - 10 < k <= y}
    assert list(R) == list(S) == [str(k) for k in range(y - 9, y + 1)] and [k for k in R if k not in E] == list(out), (sid, list(E), list(out))
    rv, op, pt, tx = (row(sid, l, 3, STM, 0) for l in ("Total revenues", OPER, PRE, TAX))
    assert rv[0] == rev5[sid][y] and rv[1] == rev5[sid][y - 1]
    inv = "Short-term and other investments"
    cash, sti = row(sid, "Cash and cash equivalents", 2, POS), row(sid, inv, 2, POS)
    ocf = row(sid, r"Net cash (?:provided|\(used\)/provided) by operating activities", 3, r"^Consolidated Statements of Cash Flows$")
    line = next(l for l in ROWS[sid] if re.match(r"Common shares repurchased \| \([\d,]+\)", l))
    b = [-num(x) for x in re.findall(NUM, need(sid, line))]
    assert b == {2017: [9236, 7001, 6751], 2018: [9000, 9236, 7001], 2019: [2651, 9000, 9236], 2020: [2651, 9000]}[y], (sid, b)      # 2020's own column is empty
    bought = f"common shares repurchased ${b[0]:,.0f}M in {y} ({year} 10-K)" if len(b) == 3 else f"no common shares repurchased in {y} ({year} 10-K)"
    dl = [num(re.findall(NUM, re.sub(r"\(\d\)", "", need(sid, l)))[-1]) for l in ROWS[sid] if l.startswith("Deliveries |")][:2]
    seg = [(n_, row(sid, label, 3, r"^The following table summarizes Revenues:$", 0)[:2]) for n_, label in GROUPS]
    q1, q2 = need(sid, WHY[sid]), need(sid, DEMAND)
    for s_ in (CANCEL, STRAT, CYCL):
        need(sid, s_)
    first = (f"'{need(sid, OFFSET).rstrip('.')}' ({year} 10-K, Item 7): the 10-K calls both of its markets cyclical, so CYCLICAL, although it says that they sometimes offset each other "
             "(the CB, NEM and HON precedent)") if y == 2017 else f"'{CYCL.rstrip('.')}' ({year} 10-K, Item 1A), so CYCLICAL (the CB, NEM and HON precedent)"
    assert (OFFSET in TXT[sid]) == (y == 2017), sid
    notes = {**N, **(RESTATED if y >= 2018 else {})}
    v = {"published": PUB[sid][0], "sources": list(dict.fromkeys([sid] + [d["source"] for d in E.values()] + [d["reported_source"] for d in E.values() if "reported_source" in d]
                                                                 + list(RS.values()) + list(SS.values()) + (["BO31"] if "2009" in out else []) + [s_ for k, s_ in ((2019, "BO102"), (2020, "BO109")) if str(k) in out])),
         "company": "The Boeing Company", "exchange": "NYSE", "fy_label": lab,
         "why": f"{first}; '{q1}' (Item 1A); '{q2}' (Item 1A)",
         "fiscal_year_ends": {k: f"{k}-12-31" for k in E},
         "eps_normalized": {k: d["figure"] for k, d in E.items()}, "eps_detail": E, "eps_excluded": out,
         "normalization": BASE_NOTE.replace("{year}", year) + "; ".join(notes[k] for k in sorted(notes) if y - 10 < k <= y),
         "revenue_usd_b": R, "revenue_sources": RS, "diluted_shares_m": S, "shares_sources": SS, "pe_window_start": None,
         "prev_fy_op_margin": round(op[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"{'earnings' if op[0] >= 0 else 'loss'} from operations {usd(op[0])} / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_pretax_margin": round(pt[0] / rv[0] * 100, 2), "prev_fy_pretax_margin_note": f"{'earnings' if pt[0] >= 0 else 'loss'} before income taxes {usd(pt[0])} / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_sales_growth": g(rv[1], rv[0]), "prev_fy_backlog_pct": g(back[sid][1], back[sid][0]), "prev_fy_deliv_pct": g(dl[1], dl[0]),
         "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": taxnote(tx[0], pt[0]) + f" ({year} 10-K)",
         "cash_b": round((cash[0] + sti[0]) / 1000, 3), "cash_label": lab, "cash_words": "cash, cash equivalents and " + inv[0].lower() + inv[1:],
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M and {inv[0].lower() + inv[1:]} ${sti[0]:,.0f}M at December 31, {y} ({year} 10-K)",
         "ocf_b": round(ocf[0] / 1000, 3), "ocf_note": f"net cash from operating activities {usd(ocf[0])} in {y} ({year} 10-K)",
         "cash_return_text": bought, "business_line": "commercial airplanes, defense, space and security systems, services, and customer financing",
         "groups": [[n_, round(x[0] / 1000, 3), g(x[1], x[0])] for n_, x in seg],
         "groups_basis": f"{lab} revenues by segment ({year} 10-K; unallocated items and eliminations left out)"}
    # the themes live while this 10-K is the latest one: CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION throughout, EV from January 2020, CRYPTO from October 2020
    low = TXT[sid].lower()
    for w in ("cloud", "e-commerce", "ecommerce", "internet", "online", "streaming", "television", "climate", "emission", "greenhouse", "decarbon", "renewable", "electric vehicle", "electrification", "battery",
              "crypto", "blockchain", "bitcoin", "digital currenc"):
        if (w, y) == ("online", 2020):                   # employees' courses "online and across the globe": not a market
            assert low.count(w) == 1 and need(sid, "colleges and universities, online and across the globe through our tuition assistance program")
        else:
            assert w not in low, (sid, w, "the 10-K uses the word: read it")
    assert ENV in re.sub(r" \d+ Table of Contents", "", TXT[sid])
    if y != 2019:                                         # the FY2019 10-K breaks the sentence over a page
        need(sid, ENV)
    v["theme_reads"] = {"CLOUD": f"the {year} 10-K does not use the word cloud", "ECOMMERCE": "nor e-commerce or internet", "STREAMING": "nor streaming or television",
                        "ENERGY_TRANSITION": "nor climate or emissions, and names 'environmental regulations' as one of many influences on aircraft demand"}
    if y >= 2018:
        v["theme_reads"]["EV"] = "nor electric vehicles"
    if y >= 2019:
        v["theme_reads"]["CRYPTO"] = "nor cryptocurrency or blockchain"
    v["key_tail"] = "The 10-K says airline customers\n  may seek to postpone or cancel orders, and ties demand to traffic growth."
    return v, dl


def taxnote(tx, pt):
    return f"income tax {'expense' if tx < 0 else 'benefit'} ${abs(tx):,.0f}M / {'earnings' if pt >= 0 else 'loss'} before income taxes {usd(pt)}"


vint, dlv = [], {}
for s in TENK:
    v, dlv[s] = vintage(s)
    vint.append(json.loads(json.dumps(v)))
assert [dlv[s] for s in TENK] == [[763, 748], [806, 763], [380, 806], [157, 380]]

# ── the quarterly releases ──
#   source, quarter, fy, q, period end, next print, note (text, quote), capital return (the release's words)
NONE_ = "no dividend and no repurchase program since March 2020; the release on its funds"
PRINTS = [
    ("BO84", "Q4 2017", 2017, 4, "2017-12-31", "Q1 2018 print (late April)",
     ("the release on a one-off", "The effective tax rate for the fourth quarter reflects the Tax Cuts and Jobs Act enacted into law in December 2017, which reduced income tax expense by $1,051 million and increased fourth-quarter earnings per share by $1.74"),
     "During the quarter, the company repurchased 6.7 million shares for $1.7 billion and paid $0.8 billion in dividends."),
    ("BO86", "Q1 2018", 2018, 1, "2018-03-31", "Q2 2018 print (late July)",
     ("the release on its guide", "Operating cash flow, EPS and Commercial Airplanes margin guidance increased on performance"),
     "During the quarter, the company repurchased 8.9 million shares for $3.0 billion, leaving $15.0 billion remaining under the current repurchase authorization"),
    ("BO90", "Q2 2018", 2018, 2, "2018-06-30", "Q3 2018 print (late October)",
     ("the release on a one-off", "Results also reflect a charge related to the previously announced Spirit litigation outcome ($0.21 per share)."),
     "During the quarter, the company repurchased 8.6 million shares for $3.0 billion, leaving $12.0 billion remaining under the current repurchase authorization"),
    ("BO91", "Q3 2018", 2018, 3, "2018-09-30", "Q4 2018 print (late January)",
     ("the release on one-offs", "Results also reflect charges related to planned investments in the newly awarded T-X Trainer and MQ-25 programs ($0.93 per share)."),
     "During the quarter, the company repurchased 7.0 million shares for $2.5 billion, leaving $9.6 billion remaining under the current repurchase authorization"),
    ("BO93", "Q4 2018", 2018, 4, "2018-12-31", "Q1 2019 print (late April)",
     ("the release on the quarter", "These results reflect record commercial deliveries, higher defense and services volume and strong performance which outweighed favorable tax impacts recorded in the fourth quarter of 2017"),
     "During the quarter, the company repurchased 1.6 million shares for $0.6 billion, paid $1.0 billion in dividends, and completed the acquisition of KLX."),
    ("BO96", "Q1 2019", 2019, 1, "2019-03-31", "Q2 2019 print (late July)",
     ("the release on the quarter", "reflecting lower 737 deliveries partially offset by higher defense and services volume"),
     "The company repurchased 6.1 million shares for $2.3 billion in the quarter, all of which occurred prior to mid-March."),
    ("BO98", "Q2 2019", 2019, 2, "2019-06-30", "Q3 2019 print (late October)",
     ("the release on a one-off", "reflecting the previously announced 737 MAX charge (which reduced revenue by $5.6 billion and earnings by $8.74 per share) as well as lower 737 deliveries"),
     "During the quarter, the company paid $1.2 billion of dividends, reflecting a 20 percent increase in dividends per share compared to the same period of the prior year."),
    ("BO99", "Q3 2019", 2019, 3, "2019-09-30", "Q4 2019 print (late January)",
     ("the release on the 737", "During the quarter estimated costs to produce 737 aircraft included in the accounting quantity increased by $0.9 billion"),
     "During the quarter, the company paid $1.2 billion of dividends, reflecting a 20 percent increase in dividends per share compared to the same period of the prior year."),
    ("BO102", "Q4 2019", 2019, 4, "2019-12-31", "Q1 2020 print (late April)",
     ("the release on a one-off", "an additional pre-tax charge of $2.6 billion related to estimated potential concessions and other considerations to customers related to the 737 MAX grounding"),
     "During the quarter, the company paid $1.2 billion of dividends."),
    ("BO105", "Q1 2020", 2020, 1, "2020-03-31", "Q2 2020 print (late July)",
     ("the release on the quarter", "primarily reflecting the impacts of COVID-19 and the 737 MAX grounding"),
     "extended the existing pause on share repurchases and suspended dividends until further notice"),
    ("BO106", "Q2 2020", 2020, 2, "2020-06-30", "Q3 2020 print (late October)",
     ("the release on a one-off", "a lower 737 MAX customer consideration charge of $551 million in the quarter compared to a $5.6 billion charge in the same period last year"),
     (NONE_, "Debt was $61.4 billion, up from $38.9 billion at the beginning of the quarter due to the issuance of new debt, partially offset by repayment of maturing debt.")),
    ("BO107", "Q3 2020", 2020, 3, "2020-09-30", "Q4 2020 print (late January)",
     ("the release on the 737", "$590 million of abnormal production costs related to the 737 program"),
     (NONE_, "Debt was $61.0 billion, down from $61.4 billion at the beginning of the quarter due to the repayment of maturing debt.")),
    ("BO109", "Q4 2020", 2020, 4, "2020-12-31", "Q1 2021 print (late April)",
     ("the release on one-offs", "reflected a $6.5 billion pre-tax charge on the 777X program and a tax valuation allowance, partially offset by a lower 737 MAX customer considerations charge."),
     (NONE_, "Cash and investments in marketable securities decreased to $25.6 billion, compared to $27.1 billion at the beginning of the quarter")),
    ("BO111", "Q1 2021", 2021, 1, "2021-03-31", "Q2 2021 print (late July)",
     ("the release on the quarter", "primarily driven by lower 787 deliveries and commercial services volume, partially offset by higher 737 deliveries and higher KC-46A Tanker revenue"),
     (NONE_, "The company refinanced $9.8 billion of debt in the quarter.")),
    ("BO113", "Q2 2021", 2021, 2, "2021-06-30", "Q3 2021 print (late October)",
     ("the release on the quarter", "primarily reflects higher commercial volume and lower period costs"),
     (NONE_, "The company has access to credit facilities of $14.8 billion which remain undrawn.")),
    ("BO114", "Q3 2021", 2021, 3, "2021-09-30", "Q4 2021 print (late January)",
     ("the release on the 787", "The low production rates and rework are expected to result in approximately $1 billion of abnormal costs, of which $183 million was recorded in the quarter."),
     (NONE_, "Debt was $62.4 billion, down from $63.6 billion at the beginning of the quarter due to the repayment of maturing debt.")),
]
DELIV = r"^Deliveries \| "                                     # the last such line: the operating data, after the outlook table
quarter_cols = lambda sid, q, label: (lambda v: (v[:2], v[:2]) if q == 1 else (v[2:4], v[:2]))(row(sid, label, 2 if q == 1 else 4, STM, 0))
month = lambda sid: f"{PUB[sid][2]:%b} {PUB[sid][2].day}"
by_q = {p["quarter"]: p for p in old["prints"]}
actual = {n: dict(rev=p["raw"]["rev_m"], op=p["raw"]["op_m"], deliv=p["raw"]["deliveries"], ce=p["eps_q"]) for n, p in by_q.items()}
backlog = {n: (p["raw"]["backlog_b"], p["source"]) for n, p in by_q.items()}
# a year-ago figure that differs from that quarter's own release: (own, as this release shows it); 2017 on the new revenue standard and pension cost presentation
RECAST = {"Q1 2018": {"rev": (20976, 21961), "op": (2024, 2206), "ce": (2.34, 2.54)}, "Q2 2018": {"rev": (22739, 23051), "op": (2535, 2530), "ce": (2.89, 2.87)},
          "Q3 2018": {"rev": (24309, 24223), "op": (2689, 2630), "ce": (3.06, 2.99)}, "Q4 2018": {"rev": (25368, 24770), "op": (3030, 2978), "ce": (5.18, 5.49)}}

prints, guides = [], []
ENDS = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
for sid, name, fy, q, end, nxt, note, bb in PRINTS:
    load(sid)
    C = lambda label: quarter_cols(sid, q, label)
    (rv, yrv), (op, yop) = C("Total revenues"), C(OPER)
    (ce, yce), (pt, ypt) = C(r"Diluted (?:\(loss\)/earnings|earnings/\(loss\)|earnings|loss) per share"), C(PRE)
    ds, yds = C(r"Weighted average diluted shares \(millions\)")
    dq = row(sid, "Total", 2 if q == 1 else 4, DELIV, -1)
    dy, dq = dq[:2], dq[-2:]
    ago = f"Q{q} {fy - 1}"
    bk, (bk0, bsid) = round(row(sid, r"Contractual backlog(?= \| \$)", 2)[0] / 1000, 3), backlog[ago]
    lead, words = bb if isinstance(bb, tuple) else ("", bb)
    need(sid, words)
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
         "eps_q": ce[0], "eps_q_prior": ce[1], "eps_basis": "diluted EPS (GAAP)", "eps_pct": g(ce[1], ce[0]) if ce[1] > 0 else round((ce[0] - ce[1]) / abs(ce[1]) * 100, 1),
         "diluted_shares_m": ds[0], "next_print": nxt,
         "cash_return_text": (lead + ": " if lead else "") + f"'{words.rstrip('.')}'",
         "note": f"{note[0]}: '{need(sid, note[1]).rstrip('.')}'"}
    if q == 4:
        tx = C(TAX)[1]
        y = f"FY{fy % 100:02d}"
        grp = []
        for n_, label in GROUPS:
            a, b = row(sid, label, 4, r"^Summary of Business Segment Data$", 0)[:2]
            grp.append([n_, round(a / 1000, 3), g(b, a)])
        e0 = None if fy in LOSS else yce[0]
        p["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_normalized": e0, "eps_reported": yce[0], "revenue_usd_b": round(yrv[0] / 1000, 3), "diluted_shares_m": yds[0], "normalization_note": N[fy] + f" (Q4 {fy} release)",
            "op_margin": round(yop[0] / yrv[0] * 100, 2), "pretax_margin": round(ypt[0] / yrv[0] * 100, 2),
            "pretax_margin_note": f"{'earnings' if ypt[0] >= 0 else 'loss'} before income taxes {usd(ypt[0])} / revenues ${yrv[0]:,.0f}M ({name} release)",
            "sales_growth": g(yrv[1], yrv[0]), "backlog_pct": p["backlog_pct"], "deliv_pct": g(dy[1], dy[0]),
            "tax_rate": round(-tx[0] / ypt[0], 4), "tax_note": taxnote(tx[0], ypt[0]),
            "groups": grp, "groups_basis": f"{y} revenues by segment ({name} release; unallocated items and eliminations left out)"}
        if fy in LOSS:
            p["fy_actual"]["excluded_note"] = LOSS[fy]
        k = next(s for s, yy in TENK.items() if yy == fy)       # the 10-K that follows has the same figures
        w = next(v for v in vint if v["fy_label"] == y)
        assert bk == back[k][0] / 1000, (name, "backlog differs from the 10-K", bk, back[k])
        assert (yrv[0], yce[0], yds[0], yop[0], ypt[0], tx[0], dy) == (rev5[k][fy], eps5[k][fy], dil3[k][fy], *(row(k, l, 3, STM, 0)[0] for l in (OPER, PRE, TAX)), dlv[k]), (name, "differs from the 10-K")
        assert w["groups"] == grp and w["eps_normalized"].get(str(fy)) == e0, (name, grp, w["groups"])
        assert sum(actual[f"Q{i} {fy}"]["rev"] for i in (1, 2, 3, 4)) == yrv[0] and sum(actual[f"Q{i} {fy}"]["deliv"] for i in (1, 2, 3, 4)) == dy[0], name
        if fy == 2018:                                    # the first report on the new standard that prints 2017 as a year
            assert (yce[1], yrv[1]) == (eps5[k][2017], rev5[k][2017]) == (13.85, 94005)
            p["restates"] = {"2017": {"eps": yce[1], "revenue_usd_b": yrv[1] / 1000, "note": "2017 $13.85 and revenues $94.005B on the new revenue standard (Q4 2018 release)"}}
    prints.append(p)

    # the outlook table: the current guide is the first column
    tab = [i for i, l in enumerate(ROWS[sid]) if re.match(r"Table \d+\. 20\d\d Financial Outlook", l)]
    gy = fy + (q == 4)
    if gy >= 2020 or sid in ("BO96", "BO98", "BO99"):
        assert not tab and not re.search(r"guidance (?:is|for)", TXT[sid]), (sid, "an outlook after all")
        continue
    i, = tab
    title = need(sid, ROWS[sid][i])
    hdr = need(sid, ROWS[sid][i + 1])
    assert re.match(rf"Table 8\. {gy} Financial Outlook", title) and ("Current | Prior" in title or hdr.startswith(f"(Dollars in Billions, except per share data) | {gy} |")), (sid, title, hdr)
    cell = {}
    for key, lab in (("rev", r"Revenue"), ("eps", r"GAAP Earnings Per Share"), ("core", r"Core Earnings Per Share\*"), ("cfo", r"Operating Cash Flow"), ("deliv", r"Deliveries ?1?")):
        line = next(l for l in ROWS[sid][i + 1:] if re.match(lab + r" \| ", l))
        cell[key] = need(sid, line).split(" | ")[1]
    rng = lambda s: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    r_, e_, k_, c_, d_ = (rng(cell[k]) for k in ("rev", "eps", "core", "cfo", "deliv"))
    assert len(r_) == len(e_) == len(k_) == len(d_) == 2 and (len(c_) == 2 or cell["cfo"][0] == "~"), (sid, cell)
    gd = {"fy": gy, "published": t[0], "source": sid, "doc": f"{name} release", "rev_guide_usd_b": r_, "eps_guide": e_,
          "eps_words": re.sub(r"\s+", " ", cell["eps"]), "rev_words": re.sub(r"\s+", " ", cell["rev"]),
          "cfo_words": f"about ${c_[0]:g} billion" if len(c_) == 1 else f"${c_[0]:.1f}-{c_[1]:.1f} billion", "deliv_words": f"{d_[0]:g}-{d_[1]:g}",
          "note": f"core EPS ${k_[0]:.2f}-{k_[1]:.2f} beside it leaves out {OUT_[sid]}, which recurs, so it is display only"}
    if gy == 2018:                                        # on the new revenue standard: read on 2017 as the Q4 2017 release restates it (the ACN FY19 and LMT 2018 rule)
        rs = row("BO84", "Total revenues", 6, r"^Total revenues \| \$93,392")
        assert rs[0] == 94005 and "2017 Results" in ROWS["BO84"][next(i for i, l in enumerate(ROWS["BO84"]) if l.startswith("Table 8. 2018 Financial Outlook")) + 1]
        gd["rev_base_usd_b"], gd["rev_base_note"] = 94.005, "as the Q4 2017 release restates it for the new revenue standard, on which it guides"
    guides.append(gd)

# the Q1 2019 release: the range no longer describes the year, and a new one is to come (the AAPL and LOW 2020 rule)
W1 = "The previously issued 2019 financial guidance does not reflect 737 MAX impacts."
W2 = "Due to the uncertainty of the timing and conditions surrounding return to service of the 737 MAX fleet, new guidance will be issued at a future date."
for s in ("BO96", "BO98"):
    need(s, W1), need(s, W2)
guides.append({"fy": 2019, "published": PUB["BO96"][0], "source": "BO96", "doc": "Q1 2019 release", "withdrawn": True, "note": f"the Q1 2019 release: '{W1.rstrip('.')}'; '{W2.rstrip('.')}'"})

for sid, year, text, quote, claim in (
    ("BO87", 2018, "8-K of May 1, 2018", "it has entered a definitive agreement to acquire KLX Inc.", "No change to Boeing’s 2018 guidance or capital deployment strategy"),
    ("BO88", 2018, "8-K of July 5, 2018", "Boeing will hold an 80 percent ownership stake in the joint venture and Embraer will own the remaining 20 percent stake.",
     "The transaction will have no impact on Boeing and Embraer financial guidance for 2018"),
    ("BO89", 2018, "8-K of July 13, 2018", "Boeing will recognize after-tax charge of $124 million ($0.21 per share) following Delaware Supreme Court ruling", None),
    ("BO95", 2019, "8-K of April 5, 2019", "We have decided to temporarily move from a production rate of 52 airplanes per month to 42 airplanes per month starting in mid-April.", None),
    ("BO97", 2019, "8-K of July 18, 2019", "Boeing will record an after-tax charge of $4.9 billion1 ($8.74 per share) in connection with an estimate of potential concessions and other considerations to customers for disruptions related to the 737 MAX grounding and associated delivery delays.", None),
    ("BO100", 2019, "8-K of December 16, 2019", "Boeing suspends 737 MAX production starting in January due to certification moving into 2020", None),
    ("BO101", 2019, "8-K of January 21, 2020", "we are currently estimating that the ungrounding of the 737 MAX will begin during mid-2020", None),
    ("BO104", 2020, "8-K of March 23, 2020", "The company will suspend its dividend until further notice.", None),
    ("BO108", 2020, "8-K of January 7, 2021, on the agreement with the Department of Justice", "the Company had taken a $743.6 million charge to earnings in connection with its commitments under the agreement", None),
    ("BO112", 2021, "8-K of July 13, 2021", "As that work is performed, the 787 production rate will temporarily be lower than five per month and will gradually return to that rate.", None),
):
    quoted = need(sid, quote).rstrip(".").replace("billion1", "billion")                       # a footnote mark
    guides.append({"fy": year, "published": PUB[sid][0], "source": sid, "doc": text, "note": f"{text}, {'no figure of the guide changed' if PUB[sid][0] < PUB['BO96'][0] else 'no guide in numbers'}: '{quoted}'"
                   + (f"; '{need(sid, claim).rstrip('.')}'" if claim else "")})
guides.sort(key=lambda x: (x["published"], x["fy"]))

need("BO92", "declared the company's quarterly dividend will increase 20 percent to $2.055 per share")
dividends = [{"published": PUB["BO92"][0], "source": "BO92", "quarterly": 2.055, "note": "$2.055 quarterly ('will increase 20 percent to $2.055 per share', 8-K of December 17, 2018)"},
             {"published": PUB["BO104"][0], "source": "BO104", "quarterly": 0.0, "note": "no dividend ('The company will suspend its dividend until further notice', 8-K of March 23, 2020)"}]

sources = {sid: {"published": PUB[sid][0], "filed": PUB[sid][1], "title": f"The Boeing Company, {title}",
                 "url": f"https://www.sec.gov/Archives/edgar/data/12927/{acc.replace('-', '')}/{acc}.txt", "supports": sup} for sid, (acc, _, title, sup) in SRC.items()}
facts = {}
for k, v in old.items():
    facts[k] = {**v, **sources, **late["sources"]} if k == "sources" else v + {"history_vintages": vint, "prints": prints, "guides": guides, "dividends": dividends}.get(k, []) + late[k] if isinstance(v, list) else v
facts["price_check_2018"] = (f"the aggregate market values the FY2018-FY2020 10-Ks print at the June 30 close, over the shares they state ({nprice} figures), agree with Yahoo's close within their rounding; "
                             "these 10-Ks print no quarterly high and low prices")
facts.update({k: v for k, v in sheet.items() if k not in facts})             # a later range's own keys
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2018.json"), "w"), ensure_ascii=False, indent=1)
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
