#!/usr/bin/env python3
"""
Extend retro/facts/BA.json with 2022-2026 (retro/README.md, "BA 2022-2026"), asserting that every earlier fact is unchanged. The downloads are those of
gen_ba_2018.py, to a later date:

    python3 retro/tools/edgar.py index 12927 DIR
    python3 retro/tools/edgar.py fetch 12927 DIR --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-K/A 8-K 8-K/A 10-Q 424B5
    python3 -I retro/generators/ba/gen_ba_2022.py DIR          # -> retro/facts/BA.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

It reads the sheet of the earlier generators out of retro/facts/BA.json (sources BO1-BO114 and what cites them), so it can run again on its own output, and keeps any
fact of a later range. Every figure is read from its own labelled row, every quotation asserted word for word, and only filings of 2022-2026 are read.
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

# ── the 2008-2021 sheet, taken out of the current one and compared with its hash; facts of a later range are put back at the end ──
FIRST, LAST = "2022-01-01", "2026-12-31"
sheet = json.load(open(OUT, encoding="utf-8"))


def part(keep):
    return {k: ([x for x in v if keep(x["published"])] if isinstance(v, list) else {s: x for s, x in v.items() if keep(x["published"])}) for k, v in sheet.items()
            if isinstance(v, list) or k == "sources"}


early, late = part(lambda d: d < FIRST), part(lambda d: d > LAST)
old = {k: early.get(k, v) for k, v in sheet.items() if not k.startswith("price_check_") or k in ("price_check_2010", "price_check_2014", "price_check_2018")}
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "e76d0bac1cb7f3d4dda2df309edc00a928537a928ca1998ad1a8f40f379ad552", ("the 2008-2021 facts changed", digest)

SRC = {
    "BO115": ("0000012927-22-000005", "eightk", "Q4 and full-year 2021 results (8-K)", "the Q4 2021 print and the 2021 figures"),
    "BO116": ("0000012927-22-000010", "tenk", "FY2021 Form 10-K", "the FY2021 history vintage; the business and demand sentences"),
    "BO117": ("0000012927-22-000019", "eightk", "Q1 2022 results (8-K)", "the Q1 2022 print"),
    "BO118": ("0000012927-22-000052", "eightk", "Q2 2022 results (8-K)", "the Q2 2022 print"),
    "BO119": ("0000012927-22-000070", "eightk", "Q3 2022 results (8-K)", "the Q3 2022 print"),
    "BO120": ("0000012927-23-000003", "eightk", "Q4 and full-year 2022 results (8-K)", "the Q4 2022 print, the 2022 figures and the cash flow guide for 2023 (words only)"),
    "BO121": ("0000012927-23-000007", "tenk", "FY2022 Form 10-K", "the FY2022 history vintage; the business and demand sentences"),
    "BO122": ("0000012927-23-000026", "eightk", "Q1 2023 results (8-K)", "the Q1 2023 print, and 2022 by quarter with Boeing Capital inside Commercial Airplanes"),
    "BO123": ("0000012927-23-000045", "eightk", "Q2 2023 results (8-K)", "the Q2 2023 print"),
    "BO124": ("0000012927-23-000059", "eightk", "Q3 2023 results (8-K)", "the Q3 2023 print"),
    "BO125": ("0000012927-24-000007", "eightk", "Q4 and full-year 2023 results (8-K)", "the Q4 2023 print and the 2023 figures"),
    "BO126": ("0000012927-24-000010", "tenk", "FY2023 Form 10-K", "the FY2023 history vintage; the business and demand sentences"),
    "BO127": ("0000012927-24-000022", "eightk", "Q1 2024 results (8-K)", "the Q1 2024 print"),
    "BO128": ("0001193125-24-172676", "eightk", "Agreement to acquire Spirit AeroSystems (8-K)", "words only: an all-stock merger agreement"),
    "BO129": ("0000012927-24-000051", "eightk", "Q2 2024 results (8-K)", "the Q2 2024 print"),
    "BO130": ("0001193125-24-218951", "eightk", "Strike vote of the machinists' union (8-K)", "words only: a strike of more than 30,000 employees"),
    "BO131": ("0000012927-24-000067", "eightk", "Preliminary Q3 2024 results (8-K)", "words only: a preliminary quarter is no print"),
    "BO132": ("0000012927-24-000079", "eightk", "Q3 2024 results (8-K)", "the Q3 2024 print"),
    "BO133": ("0001193125-24-247611", "eightk", "Common stock offering (8-K)", "words only: 112,500,000 shares sold, and an option on 16,875,000 more exercised in full"),
    "BO134": ("0001193125-24-248743", "eightk", "Depositary shares offering (8-K)", "words only: depositary shares on 6.00% mandatory convertible preferred stock"),
    "BO135": ("0000012927-25-000004", "eightk", "Preliminary Q4 2024 results (8-K)", "words only: a preliminary quarter is no print"),
    "BO136": ("0000012927-25-000010", "eightk", "Q4 and full-year 2024 results (8-K)", "the Q4 2024 print and the 2024 figures"),
    "BO137": ("0000012927-25-000015", "tenk", "FY2024 Form 10-K", "the FY2024 history vintage; the business and demand sentences"),
    "BO138": ("0000012927-25-000027", "eightk", "Q1 2025 results (8-K)", "the Q1 2025 print"),
    "BO139": ("0001193125-25-093515", "eightk", "Agreement to sell portions of Digital Aviation Solutions (8-K)", "words only: a sale for $10.55 billion in cash"),
    "BO140": ("0000012927-25-000041", "eightk", "Non-prosecution agreement with the Department of Justice (8-K)", "words only: $444.5 million of additional compensation"),
    "BO141": ("0000012927-25-000058", "eightk", "Q2 2025 results (8-K)", "the Q2 2025 print"),
    "BO142": ("0001628280-25-046915", "eightk", "Q3 2025 results (8-K)", "the Q3 2025 print"),
    "BO143": ("0001628280-25-055825", "eightk", "Acquisition of Spirit AeroSystems completed (8-K)", "words only: the closing"),
    "BO144": ("0001628280-26-003518", "eightk", "Q4 and full-year 2025 results (8-K)", "the Q4 2025 print, the 2025 figures and the gain on the Digital Aviation Solutions sale"),
    "BO145": ("0001628280-26-004357", "tenk", "FY2025 Form 10-K", "the FY2025 history vintage; the business and demand sentences"),
    "BO146": ("0001628280-26-026391", "eightk", "Q1 2026 results (8-K)", "the Q1 2026 print"),
    "BO147": ("0001628280-26-049929", "eightk", "Q2 2026 results (8-K)", "the Q2 2026 print"),
    "BO148": ("0001628280-26-067411", "eightk", "Q3 2026 results (8-K)", "the Q3 2026 print"),
}
ITEM = {"BO130", "BO133", "BO134", "BO140"}                    # read in the 8-K's own item text, not in an exhibit
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    fs = glob.glob(os.path.join(DIR, folder, acc, "10-K__*.rows.txt" if folder == "tenk" else "8-K__*.rows.txt" if sid in ITEM else "EX-99.1__*.rows.txt"))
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
            rest = re.sub(r"^\s*\([a-z0-9]\)|\([a-z]\)|\*|\$", " ", line[m.end():])      # a footnote mark follows the label; "(9)" in a cell is a loss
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
for sid, day in (("BO116", "2021-06-30"), ("BO121", "2022-06-30"), ("BO126", "2023-06-30"), ("BO137", "2024-06-28"), ("BO145", "2025-06-30")):
    q = re.search(r"As of June 30, \d{4}, there were ([\d,]+) (?:common shares|shares of common stock) outstanding held by non-?affiliates of the registrant, and the aggregate market value of the (?:common shares|shares of common stock) "
                  r"\(based upon the closing price of these shares on the New York Stock Exchange\) was approximately \$([\d.]+) billion\.", TXT[load(sid)])
    need(sid, q[0])
    n_, v_ = float(q[1].replace(",", "")), float(q[2])
    assert abs(PX[day][2] * n_ / 1e9 - v_) <= 0.0501, (sid, PX[day][2], n_, v_)
    nprice += 1

# ── annual history: each year from the latest filing public on the vintage's date that reports it. These 10-Ks have no five-year summary, so each reports three years ──
STM = r"^Consolidated Statements of Operations$"
POS = r"^Consolidated Statements of Financial Position$"
OPER = r"(?:\(Loss\)/earnings|Loss/\(earnings\)|Earnings/\(loss\)|Earnings|Loss) from operations"
PRE = OPER.replace(" from operations", " before income taxes")
CONT = r"Diluted (?:\(loss\)/earnings|earnings/\(loss\)|earnings|loss) per share"
TAX = r"Income tax (?:expense|benefit|\(expense\)/benefit|benefit/\(expense\))"
TENK = {"BO116": 2021, "BO121": 2022, "BO126": 2023, "BO137": 2024, "BO145": 2025}
for s, y in TENK.items():
    assert re.search(rf"Consolidated Statements of Operations \(Dollars in millions, except per share data\) Years ended December 31, \| {y} \| {y - 1} \| {y - 2}", TXT[load(s)]) and "Five-Year Summary" not in TXT[s] and "[Reserved]" in TXT[s], s
three = lambda sid, label, after=STM: dict(zip(range(TENK[sid], TENK[sid] - 3, -1), row(sid, label, 3, after, 0)))
eps3, rev3, dil3 = {s: three(s, CONT) for s in TENK}, {s: three(s, "Total revenues") for s in TENK}, {s: three(s, "Diluted weighted average shares outstanding") for s in TENK}
back = {s: row(s, "Contractual backlog", 2) for s in TENK}
assert [eps3["BO145"][y] for y in (2025, 2024, 2023)] == [2.48, -18.36, -3.67] and [eps3["BO126"][y] for y in (2022, 2021)] == [-8.30, -7.15]
for s, y in TENK.items():                                # no later 10-K restates the EPS or the revenue of an earlier year
    for s2 in TENK:
        assert all(eps3[s][k] == eps3[s2][k] and rev3[s][k] == rev3[s2][k] for k in set(eps3[s]) & set(eps3[s2])), (s, s2)

# ── the loss years: a loss on the company's core figure too, and no release prints an EPS without the charges alone ──
LOSS = {}
for sid, y, a, c in (("BO115", 2021, "7.15", "9.44"), ("BO120", 2022, "8.30", "11.06"), ("BO125", 2023, "3.67", "5.81"), ("BO136", 2024, "18.36", "20.38")):
    need(sid, next(l for l in ROWS[load(sid)] if re.match(r"(?:Diluted |Basic )?loss per share \|", l, re.I) and f"(${a})" in l))
    need(sid, next(l for l in ROWS[sid] if re.match(r"Core loss per share \|", l, re.I) and f"(${c})" in l))
    LOSS[y] = f"a loss of $({a}) a share; core EPS, which leaves out pension cost, is a loss too, $({c}), and the company publishes no EPS without its charges alone"
# ── 2025: a one-off benefit larger than the year without it (the AVGO FY2018 rule, the mirror of the AAPL FY2002 test) ──
GAIN = need("BO144", "a $9.6 billion gain on sale associated with closing the Digital Aviation Solutions transaction, which increased earnings per share by $11.83")
need("BO144", "GAAP earnings per share of $10.23 and core earnings per share (non-GAAP)* of $9.92")
need("BO144", next(l for l in ROWS["BO144"] if l.startswith("Core earnings/(loss) per share | $9.92") and "$1.19" in l))
need("BO142", "a pre-tax earnings charge of $4.9 billion on the 777X program, which increased the loss per share by $6.45")
assert 2.48 - 11.83 < 0 and 2.48 - 11.83 + 6.45 < 0           # a loss without the gain, and also with the year's largest charge added back
LOSS[2025] = ("$2.48 a share as reported, with the gain on the sale of portions of Digital Aviation Solutions in it, $11.83 a share in the Q4 2025 release: a loss without the gain, and still one with the 777X charge of $6.45 a share "
              "added back; core EPS, $1.19, has the gain in it too, and the company publishes no EPS without it")
EXCL_SRC = {2019: "BO102", 2020: "BO109", 2021: "BO115", 2022: "BO120", 2023: "BO125", 2024: "BO136", 2025: "BO144"}
RELEASES = [s for s, (_, f, t, _) in SRC.items() if f == "eightk" and re.match(r"Q\d .*results", t)]
assert len(RELEASES) == 20
for s in RELEASES:                                          # core EPS leaves out pension cost in every release; none guides revenue or EPS in numbers
    need(s, "Core operating")
    assert "FAS/CAS service cost adjustment" in TXT[load(s)] and not re.search(r"Financial Outlook|(?:revenue|earnings per share|EPS) guidance|guidance (?:for|of) (?:revenue|earnings)", TXT[s]), s

prev = old["history_vintages"][-1]                         # the FY2020 vintage
gaap = lambda v, s: {"figure": v, "source": s, "basis": "GAAP"}
EPS, REV, REVS, SHR, SHRS = ({int(k): v for k, v in prev[n].items()} for n in ("eps_detail", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources"))
OUTS = {**{int(k): v for k, v in prev["eps_excluded"].items()}, **LOSS}
BASE_NOTE, tail = re.fullmatch(r"(.*? uses that figure: )(.*)", prev["normalization"]).groups()
N = {int(x[:4]): x for x in re.split(r"; (?=20\d\d (?!and earlier))", tail)}      # each year's note, as the FY2020 vintage has it
N.update({y: f"{y} is excluded: {x}" for y, x in LOSS.items()})
assert sorted(N) == list(range(2011, 2026))
DEMAND = "The commercial aircraft market is predominantly driven by long-term trends in airline passenger and cargo traffic."
CYCL = "ly, the airline industry has been cyclical and very competitive and has experienced significant profit swings and constant challenges to be more cost competitive."
CANCEL = "could cause customers to seek to postpone or cancel contractual orders and/or payments to us"
STRAT = "Our strategy is centered on successful execution in healthy core businesses – Commercial Airplanes (BCA), Defense, Space & Security (BDS) and Global Services (BGS)"
GROUPS = ("Commercial Airplanes", "Defense, Space & Security", "Global Services", "Boeing Capital")
groups_of = lambda y: GROUPS[:4 if y <= 2022 else 3]        # Boeing Capital is part of Commercial Airplanes from the first quarter of 2023
LINE4, LINE3 = "commercial airplanes, defense, space and security systems, services, and customer financing", "commercial airplanes, defense, space and security systems, and services"

# the words that would bring a live theme into scope: (count in the 10-Ks of 2021 to 2025, read below)
WORDS = {"cloud": 0, "e-commerce": 0, "ecommerce": 0, "streaming": 0, "television": 0, "decarbon": 0, "renewable": 0, "electric vehicle": 0, "electrification": 0, "battery": 0, "batteries": 0, "crypto": 0,
         "blockchain": 0, "bitcoin": 0, "digital currenc": 0, "generative": 0, "machine learning": 0, "chatgpt": 0, "obesity": 0, "glp-1": 0,
         "online": (1, 1, 1, 0, 0), "internet": (0, 0, 0, 2, 2), "artificial intelligence": (0, 0, 1, 1, 1)}
CLIM = "could limit our ability to manufacture and/or market certain of our products at acceptable costs, or at all"
AI = "the techniques used in cyberattacks evolve rapidly, including from emerging technologies, such as advanced forms of automation and artificial intelligence"


def taxnote(tx, pt):
    return f"income tax {'expense' if tx < 0 else 'benefit'} ${abs(tx):,.0f}M / {'earnings' if pt >= 0 else 'loss'} before income taxes {usd(pt)}"


def vintage(sid):
    y = TENK[sid]
    lab, year = f"FY{y % 100:02d}", f"FY{y}"
    assert all(k in OUTS for k in eps3[sid]) and (y == 2025 or eps3[sid][y] < 0)      # every year these 10-Ks report is excluded
    REV.update({k: round(v / 1000, 3) for k, v in rev3[sid].items()})
    REVS.update(dict.fromkeys(rev3[sid], sid))
    SHR.update(dil3[sid])
    SHRS.update(dict.fromkeys(dil3[sid], sid))
    ten = lambda d: {str(k): d[k] for k in sorted(d) if k > y - 10}
    E, R, RS, S, SS = (ten(d) for d in (EPS, REV, REVS, SHR, SHRS))
    out = {str(k): x for k, x in OUTS.items() if y - 10 < k <= y}
    assert list(R) == list(S) == [str(k) for k in range(y - 9, y + 1)] and [k for k in R if k not in E] == list(out) and list(E)[-1] == "2018", (sid, list(E), list(out))
    rv, op, pt, tx = (row(sid, l, 3, STM, 0) for l in ("Total revenues", OPER, PRE, TAX))
    inv = "Short-term and other investments"
    cash, sti = row(sid, "Cash and cash equivalents", 2, POS), row(sid, inv, 2, POS)
    ocf = row(sid, r"Net cash (?:used|\(used\)/provided|provided/\(used\)) by operating activities", 3, r"^Consolidated Statements of Cash Flows$")
    bl = [l for l in ROWS[sid] if l.startswith("Common shares repurchased |")]
    if y == 2021:                                         # the line holds 2019's figure alone
        need(sid, "During the years ended December 31, 2021 and 2020, we did not repurchase any shares through our open market share repurchase program")
        assert bl and all(re.fullmatch(r"Common shares repurchased \| \(2,651\)( \| \(2,651\))?", l) for l in bl), bl
        bought = "no common shares repurchased in 2021 (FY2021 10-K)"
    elif y == 2022:
        need(sid, "During the years ended December 31, 2022, 2021 and 2020, we did not repurchase any shares through our open market share repurchase program")
        assert not bl
        bought = "no common shares repurchased in 2022 (FY2022 10-K)"
    else:
        assert not bl
        bought = f"no repurchase of common shares in the {year} 10-K's cash flow statement"
    dl = [num(re.findall(NUM, re.sub(r"\(\d+\)", "", need(sid, l)))[-1]) for l in ROWS[sid] if l.startswith("Deliveries |")][:2]
    seg = [(n_, row(sid, n_, 3, r"^The following table summarizes Revenues:$", 0)[:2]) for n_ in groups_of(y)]
    assert ("Boeing Capital" in [n_ for n_, _ in seg]) == ("supplemented and supported by Boeing Capital (BCC)" in TXT[sid]), sid
    why = re.search(rf"In {y}, (\d+)% of our revenues were earned pursuant to U\.S\. government contracts, which include (?:FMS|Foreign Military Sales \(FMS\))(?: through the U\.S\. government)?\.", TXT[sid])
    q1, q2 = need(sid, why[0]), need(sid, DEMAND)
    cyc = need(sid, ("Traditional" if y == 2021 else "Historical") + CYCL)
    need(sid, CANCEL), need(sid, STRAT), need(sid, "[Reserved]")
    v = {"published": PUB[sid][0], "sources": list(dict.fromkeys([sid] + [d["source"] for d in E.values()] + [d["reported_source"] for d in E.values() if "reported_source" in d]
                                                                 + list(RS.values()) + list(SS.values()) + [EXCL_SRC[int(k)] for k in out] + (["BO142"] if y == 2025 else []))),
         "company": "The Boeing Company", "exchange": "NYSE", "fy_label": lab,
         "why": f"'{cyc.rstrip('.')}' ({year} 10-K, Item 1A), so CYCLICAL (the CB, NEM and HON precedent); '{q1}' (Item 1A); '{q2}' (Item 1A)",
         "fiscal_year_ends": {k: f"{k}-12-31" for k in E},
         "eps_normalized": {k: d["figure"] for k, d in E.items()}, "eps_detail": E, "eps_excluded": out,
         "normalization": BASE_NOTE.replace("FY2020", year) + "; ".join(N[k] for k in sorted(N) if y - 10 < k <= y),
         "revenue_usd_b": R, "revenue_sources": RS, "diluted_shares_m": S, "shares_sources": SS, "pe_window_start": None,
         "prev_fy_op_margin": round(op[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"{'earnings' if op[0] >= 0 else 'loss'} from operations {usd(op[0])} / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_pretax_margin": round(pt[0] / rv[0] * 100, 2), "prev_fy_pretax_margin_note": f"{'earnings' if pt[0] >= 0 else 'loss'} before income taxes {usd(pt[0])} / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_sales_growth": g(rv[1], rv[0]), "prev_fy_backlog_pct": g(back[sid][1], back[sid][0]), "prev_fy_deliv_pct": g(dl[1], dl[0]),
         "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": taxnote(tx[0], pt[0]) + f" ({year} 10-K)",
         "cash_b": round((cash[0] + sti[0]) / 1000, 3), "cash_label": lab, "cash_words": "cash, cash equivalents and " + inv[0].lower() + inv[1:],
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M and {inv[0].lower() + inv[1:]} ${sti[0]:,.0f}M at December 31, {y} ({year} 10-K)",
         "ocf_b": round(ocf[0] / 1000, 3), "ocf_note": f"net cash from operating activities {usd(ocf[0])} in {y} ({year} 10-K)",
         "cash_return_text": bought, "business_line": LINE4 if y <= 2022 else LINE3,
         "groups": [[n_, round(x[0] / 1000, 3), g(x[1], x[0])] for n_, x in seg],
         "groups_basis": f"{lab} revenues by segment ({year} 10-K; unallocated items and eliminations left out)"}
    if y == 2025:
        v["check_words"] = "the gain on the sale and the charges included"
    # the themes live while this 10-K is the latest one, each on the 10-K's own words
    low = TXT[sid].lower()
    for w, n_ in WORDS.items():
        n_ = n_[y - 2021] if n_ else 0
        assert low.count(w) == n_, (sid, w, low.count(w), n_, "the 10-K's use of the word changed: read it")
    if y <= 2023:                                         # employees' courses "online and across the globe": not a market
        need(sid, "colleges and universities, online and across the globe through our tuition assistance program")
    need(sid, "We may be adversely affected by global climate change or by legal, regulatory or market responses to such change."), need(sid, CLIM)
    v["theme_reads"] = {"CLOUD": f"the {year} 10-K does not use the word cloud", "ECOMMERCE": "nor e-commerce", "STREAMING": "nor streaming or television",
                        "ENERGY_TRANSITION": f"and names climate change and emissions rules as a cost and as standards for its own aircraft, which '{CLIM}'",
                        "EV": "and does not name electric vehicles", "CRYPTO": "nor cryptocurrency or blockchain"}
    if y <= 2022:
        v["theme_reads"]["GENAI"] = "nor artificial intelligence"
    else:
        v["theme_reads"]["GENAI"] = f"and names artificial intelligence once, among the tools of cyberattacks: '{need(sid, AI)}'"
    if y >= 2022:
        v["theme_reads"]["GLP1"] = "nor obesity drugs" if y == 2022 else "and does not name obesity drugs"
    v["key_tail"] = "The 10-K says airline customers\n  may seek to postpone or cancel orders, and ties demand to traffic growth."
    return v, dl


vint, dlv = [], {}
for s in TENK:
    v, dlv[s] = vintage(s)
    vint.append(json.loads(json.dumps(v)))
assert [dlv[s] for s in TENK] == [[340, 157], [480, 340], [528, 480], [348, 528], [600, 348]]

# the Q1 2023 release moves Boeing Capital into Commercial Airplanes and prints the four quarters of 2022 that way: a vintage from its own day, everything else as in the FY2022 10-K
need("BO122", "Segment results reflect the realignment of Boeing Capital into the Commercial Airplanes segment during the first quarter of 2023.")
QH = r"^\(Dollars in millions\) \| 12/31/2022 \| 9/30/2022 \| 6/30/2022 \| 3/31/2022$"
seg22 = {n_: row("BO122", n_, 4, QH) for n_ in GROUPS[:3] + ("Total revenues",)}
op22 = row("BO122", OPER, 4, QH)
assert sum(seg22["Total revenues"]) == rev3["BO121"][2022] and sum(op22) == -3519
r22 = json.loads(json.dumps(vint[1]))
r22.update(published=PUB["BO122"][0], sources=r22["sources"] + ["BO122"], groups=[[n_, round(sum(seg22[n_]) / 1000, 3), None] for n_ in GROUPS[:3]], business_line=LINE3,
           groups_basis="FY22-recast revenues by segment (Boeing Capital inside Commercial Airplanes; four quarters in the Q1 2023 release; unallocated items and eliminations left out)",
           prev_fy_op_margin=round(sum(op22) / rev3["BO121"][2022] * 100, 2),
           prev_fy_op_margin_note=f"loss from operations {usd(sum(op22))} / revenues ${rev3['BO121'][2022]:,.0f}M (four quarters in the Q1 2023 release, which moves Boeing Capital's interest expense below the line)")
vint.append(r22)
vint.sort(key=lambda v: v["published"])

# ── the quarterly releases ──
#   source, quarter, fy, q, period end, next print, note (text, quote), capital return (the release's words)
NONE_ = "no dividend and no repurchase program since March 2020; the release on its funds"
NONE2 = "no common dividend and no repurchase program since March 2020; the release on its funds"
ONE, QTR = "the release on one-offs", "the release on the quarter"
FUND = lambda n_: f"The company has access to credit facilities of ${n_} billion, which remain undrawn."
KEEP = "The company maintains access to credit facilities of $10.0 billion, which remain undrawn."
PRINTS = [
    ("BO115", 2021, 4, (ONE, "Commercial Airplanes recorded a $3.5 billion pre-tax non-cash charge on the 787 program"),
     "Debt was $58.1 billion, down from $62.4 billion at the beginning of the quarter due to the prepayment of a term loan and repayment of maturing debt."),
    ("BO117", 2022, 1, (ONE, "The VC-25B program recorded a $660 million charge, primarily driven by higher supplier costs, higher costs to finalize technical requirements and schedule delays."), FUND("14.7").replace(",", "")),
    ("BO118", 2022, 2, (QTR, "driven by lower defense volume and unfavorable performance, partially offset by higher commercial volume"), FUND("14.7").replace(",", "")),
    ("BO119", 2022, 3, (ONE, "$2.8 billion of losses on certain fixed-price development programs, driven by higher estimated manufacturing and supply chain costs, as well as technical challenges"), FUND("12.0")),
    ("BO120", 2022, 4, ("the release on commercial airplanes", "Operating margin of (6.8) percent also reflects abnormal costs and period expenses, including research and development."), FUND("12.0")),
    ("BO122", 2023, 1, (ONE, "a $245 million pre-tax charge on the KC-46A Tanker program largely driven by the previously shared supplier quality issue resulting in factory disruption and rework"),
     "Debt was $55.4 billion, down from $57.0 billion at the beginning of the quarter due to the pay down of debt maturities."),
    ("BO123", 2023, 2, (ONE, "The Commercial Crew program recorded a $257 million loss primarily due to the impacts of the previously announced launch delay."),
     "Debt was $52.3 billion, down from $55.4 billion at the beginning of the quarter due to the pay down of maturing debt."),
    ("BO124", 2023, 3, (ONE, "a $482 million loss on the VC-25B program driven by higher estimated manufacturing cost related to engineering changes and labor instability, as well as resolution of supplier negotiations"), FUND("10.0")),
    ("BO125", 2023, 4, ("the release on the 737", "The company continues to cooperate transparently with the FAA following the Alaska Airlines Flight 1282 accident involving a 737-9."), FUND("10.0")),
    ("BO127", 2024, 1, ("the release on the 737", "the 737 program slowed production below 38 per month to incorporate improvements to its quality management system and reduce traveled work within its factory and supply chain"),
     "Debt was $47.9 billion, down from $52.3 billion at the beginning of the quarter due to the pay down of maturing debt."),
    ("BO129", 2024, 2, (ONE, "$1.0 billion of losses on certain fixed-price development programs"),
     "Debt was $57.9 billion, up from $47.9 billion at the beginning of the quarter due to the issuance of new debt."),
    ("BO132", 2024, 3, (ONE, "primarily reflecting impacts of the IAM work stoppage and previously announced charges on commercial and defense programs"),
     "now has access to total credit facilities of $20.0 billion, which remain undrawn"),
    ("BO136", 2024, 4, (ONE, "primarily reflecting previously announced impacts of the IAM work stoppage and agreement, charges for certain defense programs, and costs associated with workforce reductions announced last year"),
     "primarily driven by a $24 billion capital raise partially offset by free cash flow usage and debt repayment in the quarter"),
    ("BO138", 2025, 1, (QTR, "Results primarily reflect improved operational performance and commercial delivery volume."),
     "Debt was $53.6 billion, down from $53.9 billion at the beginning of the quarter due to the pay down of maturing debt."),
    ("BO141", 2025, 2, (ONE, "an earnings charge of $445 million resulting from the May 2025 non-prosecution agreement with the U.S. Department of Justice"),
     "Debt was $53.3 billion, down from $53.6 billion at the beginning of the quarter due to the pay down of maturing debt."),
    ("BO142", 2025, 3, (ONE, "a pre-tax earnings charge of $4.9 billion on the 777X program, which increased the loss per share by $6.45"), KEEP),
    ("BO144", 2025, 4, (ONE, GAIN), "Debt was $54.1 billion, up from $53.4 billion at the beginning of the quarter, primarily reflecting the acquisition of Spirit AeroSystems."),
    ("BO146", 2026, 1, (QTR, "Results primarily reflect higher commercial delivery volume, improved operational performance, and favorable order timing."), KEEP),
    ("BO147", 2026, 2, (ONE, "$280 million of losses on the VC-25B program primarily driven by an investment in additional production and certification resources"), KEEP),
    ("BO148", 2026, 3, (QTR, "primarily reflecting higher defense and services volume and less favorable commercial delivery mix"), KEEP),
]
DELIV = r"^Deliveries \| "                                     # the last such line: the operating data
quarter_cols = lambda sid, q, label: (lambda v: (v[:2], v[:2]) if q == 1 else (v[2:4], v[:2]))(row(sid, label, 2 if q == 1 else 4, STM, 0))
month = lambda sid: f"{PUB[sid][2]:%b} {PUB[sid][2].day}"
by_q = {p["quarter"]: p for p in old["prints"]}
actual = {n: dict(rev=p["raw"]["rev_m"], op=p["raw"]["op_m"], deliv=p["raw"]["deliveries"], ce=p["eps_q"]) for n, p in by_q.items()}
backlog = {n: (p["raw"]["backlog_b"], p["source"]) for n, p in by_q.items()}
# a year-ago figure that differs from that quarter's own release: (own, as this release shows it); Boeing Capital's interest expense moved below the line in 2023
RECAST = {"Q1 2023": {"op": (-1169, -1162)}, "Q2 2023": {"op": (774, 780)}, "Q3 2023": {"op": (-2799, -2792)}, "Q4 2023": {"op": (-353, -345)}}
NEXT = {1: "Q2 {} print (late July)", 2: "Q3 {} print (late October)", 3: "Q4 {} print (late January)", 4: "Q1 {} print (late April)"}

prints = []
ENDS = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
for sid, fy, q, note, words in PRINTS:
    load(sid)
    name = f"Q{q} {fy}"
    end = f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[q]
    C = lambda label: quarter_cols(sid, q, label)
    (rv, yrv), (op, yop) = C("Total revenues"), C(OPER)
    (ce, yce), (pt, ypt) = C(CONT), C(PRE)
    if fy < 2025:
        ds, yds = C(r"Weighted average diluted shares \(millions\)")
    else:                                                # printed beside the reconciliations only, the quarter first
        dl_ = [need(sid, l) for l in ROWS[sid] if l.startswith("Diluted weighted average common shares outstanding (in millions) |")]
        assert len(dl_) == (1 if q == 1 else 2), (sid, dl_)
        ds, yds = ([num(x) for x in re.findall(NUM, l.split(" | ", 1)[1])] for l in (dl_[0], dl_[-1]))
    dq = row(sid, "Total", 2 if q == 1 else 4, DELIV, -1)
    dy, dq = dq[:2], dq[-2:]
    ago = f"Q{q} {fy - 1}"
    bk, (bk0, bsid) = round(row(sid, r"Contractual backlog(?= \| \$)", 2)[0] / 1000, 3), backlog[ago]
    need(sid, words)
    backlog[name] = (bk, sid)
    actual[name] = dict(rev=rv[0], op=op[0], ce=ce[0], deliv=dq[0])
    shown = dict(rev=rv[1], op=op[1], ce=ce[1], deliv=dq[1])
    diff = {k: (actual[ago][k], shown[k]) for k in shown if actual[ago][k] != shown[k]}
    assert diff == RECAST.get(name, {}), (name, "the year-ago quarter differs from its own release", diff)
    m, m0 = op[0] / rv[0] * 100, op[1] / rv[1] * 100
    t = PUB[sid]
    assert t[0] == t[2].date().isoformat() and (t[2].hour, t[2].minute) < (9, 30) and t[2].weekday() in (1, 2), (sid, t)
    p = {"quarter": name, "fy": fy, "q": q, "published": t[0], "source": sid, "release": month(sid),
         "release_time": f"before the open on {month(sid)}: 8-K accepted {t[2]:%H:%M} ET", "period_end": end,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "op_m": op[0], "op_prior_m": op[1], "backlog_b": bk, "backlog_prior_b": bk0,
                 "deliveries": int(dq[0]), "deliveries_prior": int(dq[1]), "diluted_shares_m": ds[0]},
         "backlog_prior_source": bsid, "backlog_prior_label": f"{ENDS[q]}, {fy - 1} ({ago} release)",
         "sales_b": round(rv[0] / 1000, 3), "sales_pct": g(rv[1], rv[0]), "backlog_pct": g(bk0, bk), "deliv_pct": g(dq[1], dq[0]),
         "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": ce[0], "eps_q_prior": ce[1], "eps_basis": "diluted EPS (GAAP)", "eps_pct": g(ce[1], ce[0]) if ce[1] > 0 else round((ce[0] - ce[1]) / abs(ce[1]) * 100, 1),
         "diluted_shares_m": ds[0], "next_print": NEXT[q].format(fy + (q == 4)),
         "cash_return_text": (NONE_ if t[0] < PUB["BO134"][0] else NONE2) + f": '{words.rstrip('.')}'",
         "note": f"{note[0]}: '{need(sid, note[1]).rstrip('.')}'"}
    if q == 4:
        tx = C(TAX)[1]
        y = f"FY{fy % 100:02d}"
        grp = []
        for n_ in groups_of(fy):
            a, b = row(sid, n_, 4, r"^Summary of Business Segment Data$", 0)[:2]
            grp.append([n_, round(a / 1000, 3), g(b, a)])
        k = next(s for s, yy in TENK.items() if yy == fy)       # the 10-K that follows has the same figures
        w = next(v for v in vint if v["sources"][0] == k)
        p["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_normalized": None, "eps_reported": yce[0], "revenue_usd_b": round(yrv[0] / 1000, 3), "diluted_shares_m": yds[0], "normalization_note": N[fy] + f" (Q4 {fy} release)",
            "op_margin": round(yop[0] / yrv[0] * 100, 2), "pretax_margin": round(ypt[0] / yrv[0] * 100, 2),
            "pretax_margin_note": f"{'earnings' if ypt[0] >= 0 else 'loss'} before income taxes {usd(ypt[0])} / revenues ${yrv[0]:,.0f}M ({name} release)",
            "sales_growth": g(yrv[1], yrv[0]), "backlog_pct": p["backlog_pct"], "deliv_pct": g(dy[1], dy[0]),
            "tax_rate": round(-tx[0] / ypt[0], 4), "tax_note": taxnote(tx[0], ypt[0]),
            "groups": grp, "groups_basis": f"{y} revenues by segment ({name} release; unallocated items and eliminations left out)", "excluded_note": LOSS[fy]}
        if "check_words" in w:
            p["fy_actual"]["check_words"] = w["check_words"]
        assert bk == back[k][0] / 1000, (name, "backlog differs from the 10-K", bk, back[k])
        assert (yrv[0], yce[0], yop[0], ypt[0], tx[0], dy) == (rev3[k][fy], eps3[k][fy], *(row(k, l, 3, STM, 0)[0] for l in (OPER, PRE, TAX)), dlv[k]), (name, "differs from the 10-K")
        assert abs(yds[0] - dil3[k][fy]) <= (0.2001 if fy == 2025 else 0), (name, yds, dil3[k])      # 2025's release prints common shares, the 10-K participating ones too
        assert w["groups"] == grp, (name, grp, w["groups"])
        assert sum(actual[f"Q{i} {fy}"]["rev"] for i in (1, 2, 3, 4)) == yrv[0] and sum(actual[f"Q{i} {fy}"]["deliv"] for i in (1, 2, 3, 4)) == dy[0], name
    prints.append(p)

# ── words: no guide of revenue or EPS in numbers stands in the range; cash flow ranges for 2023 and the 8-Ks on deals, charges, the strike and the offerings change no input ──
guides = []
for sid, year, text, quotes in (
    ("BO120", 2023, "Q4 2022 release, cash flow only", ["Reaffirming guidance: $4.5-$6.5 billion of operating cash flow and $3.0-$5.0 billion free cash flow (non-GAAP)"]),
    ("BO122", 2023, "Q1 2023 release, cash flow only", ["Reaffirm guidance: $4.5-$6.5 billion of operating cash flow and $3.0-$5.0 billion of free cash flow (non-GAAP)"]),
    ("BO123", 2023, "Q2 2023 release, cash flow only", ["Reaffirm guidance: $4.5-$6.5 billion of operating cash flow and $3.0-$5.0 billion of free cash flow (non-GAAP)"]),
    ("BO124", 2023, "Q3 2023 release, cash flow only", ["Reaffirm guidance: $4.5-$6.5 billion of operating cash flow and $3.0-$5.0 billion of free cash flow (non-GAAP)"]),
    ("BO128", 2024, "8-K of July 1, 2024", ["The merger is an all-stock transaction at an equity value of approximately $4.7 billion, or $37.25 per share."]),
    ("BO130", 2024, "8-K of September 13, 2024", ["voted to initiate a labor strike affecting more than 30,000 Boeing manufacturing employees primarily located in Washington state."]),
    ("BO131", 2024, "8-K of October 11, 2024, preliminary", ["The company expects to report third quarter revenue of $17.8 billion, GAAP loss per share of ($9.97), and operating cash flow of ($1.3) billion."]),
    ("BO133", 2024, "8-K of October 30, 2024", ["the Company agreed to issue and sell 112,500,000 shares of common stock", "a 30-day option to purchase up to an additional 16,875,000 shares of Common Stock. On October 29, 2024, the Underwriters exercised this option in full."]),
    ("BO134", 2024, "8-K of October 31, 2024", ["the Company agreed to issue and sell 100,000,000 depositary shares (the “Depositary Shares”), each representing a 1/20th interest in a share of 6.00% Series A Mandatory Convertible Preferred Stock"]),
    ("BO135", 2024, "8-K of January 23, 2025, preliminary", ["The company expects to report fourth quarter revenue of $15.2 billion, GAAP loss per share of ($5.46), and operating cash flow of ($3.5) billion."]),
    ("BO139", 2025, "8-K of April 24, 2025", ["has entered into a definitive agreement to sell portions of its Digital Aviation Solutions business", "This all-cash transaction is valued at $10.55 billion."]),
    ("BO140", 2025, "8-K of June 4, 2025", ["pay $444.5 million in additional compensation to the heirs and/or beneficiaries of those who died in the Lion Air Flight 610 and Ethiopian Airlines Flight 302 accidents"]),
    ("BO143", 2025, "8-K of December 8, 2025", ["today announced it has completed its acquisition of Spirit AeroSystems [NYSE: SPR]."]),
):
    q_ = "; ".join("'" + need(sid, x).rstrip(".") + "'" for x in quotes)
    if sid == "BO134":                                    # the common shares sold beside them, from the 8-K of the day before
        q_ += f"; 8-K of October 30, 2024: '{need('BO133', 'the Company agreed to issue and sell 112,500,000 shares of common stock')}'"
    guides.append({"fy": year, "published": PUB[sid][0], "source": sid, "doc": text, "note": f"{text}, no guide of revenue or EPS in numbers: {q_}"})
assert [x["published"] for x in guides] == sorted(x["published"] for x in guides)
dividends = []                                               # none declared on the common stock: the zero of March 2020 stands

sources = {sid: {"published": PUB[sid][0], "filed": PUB[sid][1], "title": f"The Boeing Company, {title}",
                 "url": f"https://www.sec.gov/Archives/edgar/data/12927/{acc.replace('-', '')}/{acc}.txt", "supports": sup} for sid, (acc, _, title, sup) in SRC.items()}
facts = {}
for k, v in old.items():
    facts[k] = {**v, **sources, **late["sources"]} if k == "sources" else v + {"history_vintages": vint, "prints": prints, "guides": guides, "dividends": dividends}.get(k, []) + late[k] if isinstance(v, list) else v
facts["price_check_2022"] = (f"the aggregate market values the FY2021-FY2025 10-Ks print at the June 30 close, over the shares they state ({nprice} figures), agree with Yahoo's close within their rounding; "
                             "these 10-Ks print no quarterly high and low prices")
facts.update({k: v for k, v in sheet.items() if k not in facts})             # a later range's own keys
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2022.json"), "w"), ensure_ascii=False, indent=1)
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
    print(x["published"], x["fy"], x["note"][:170])
