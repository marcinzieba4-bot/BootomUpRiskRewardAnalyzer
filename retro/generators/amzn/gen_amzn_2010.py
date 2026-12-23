#!/usr/bin/env python3
"""Extend retro/facts/AMZN.json with 2010-2013 (the facts public from 2010-01-01 to 2013-12-31) from Amazon.com, Inc.'s own filings.

The 2008-2009 sheet (gen_amzn.py) is the base: this script drops its own additions from the sheet on disk, requires what is left to be the
2008-2009 sheet byte for byte (BASE_SHA), and only appends. As in gen_amzn.py, every raw figure is read from its labelled row of a named
table in its own filing (the row text is kept in the fact and written to the verbatim checklist), every column by the position its header
gives (the header asserted), every rate, margin, gap and change computed, and every quoted sentence asserted word for word in its own
filing. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1018724 <dir>
    python3 retro/tools/edgar.py fetch 1018724 <dir> --from 1997-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K405 10-K/A 10-Q

    python3 -I retro/generators/amzn/gen_amzn_2010.py --filings <dir> [--base <sheet>] [--out retro/facts/AMZN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_amzn_2010.json

--check writes nothing and exits non-zero unless the sheet on disk is byte for byte what the filings give. (gen_amzn.py --check --out <copy>
checks the base alone.)
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--base")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 1018724
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AMZN")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
FACTS_PATH = os.path.join(REPO, "retro", "facts", "AMZN.json")
BASE_SHA = "2337a6938126398926fb12bed110b74f64b0f78b74808bbcedf8708656f7db0f"        # the 2008-2009 sheet
dump = lambda x: json.dumps(x, ensure_ascii=False, indent=1) + "\n"
with open(A.base or FACTS_PATH, encoding="utf-8") as _fh:
    BASE = json.load(_fh)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < START}
for _k in ("history_vintages", "prints", "guides"):
    BASE[_k] = [x for x in BASE[_k] if x["published"] < START]
BASE["price_check_usd"] = {k: v for k, v in BASE["price_check_usd"].items() if int(k[:4]) <= 2008}
for _k in ("_doc_2010", "fy2012_loss_test"):
    BASE.pop(_k, None)
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the facts before 2010 are not the 2008-2009 sheet"
BASE0 = copy.deepcopy(BASE)
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]*\.?\d+%?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (n of them, if given); returns (numbers, the row's text). The row goes
    to the checklist."""
    lines = text(p)[1]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mbp = lambda x0, s0, x1, s1: round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)

r1 = lambda x: round(x + 0.0, 1)


# ── sources ────────────────────────────────────────────────────────────────────────────────────────────────────
ACC = {"F2009": "0001193125-10-016098", "F2010": "0001193125-11-016253", "F2011": "0001193125-12-032846", "F2012": "0001193125-13-028520"}
SPAN = {k: int(k[1:]) for k in ACC}
SID = {k: src(f"AMZ{34 + i}", a, f"Amazon.com FY{SPAN[k]} 10-K", f"history vintage FY{SPAN[k]}; the 'why'") for i, (k, a) in enumerate(ACC.items())}
D = {k: path(a, "10-K__*.rows.txt") for k, a in ACC.items()}
REL = {"Q4 2009": "0001193125-10-015621", "Q1 2010": "0001193125-10-090093", "Q2 2010": "0001193125-10-163861", "Q3 2010": "0001193125-10-233639",
       "Q4 2010": "0001193125-11-015972", "Q1 2011": "0001193125-11-109578", "Q2 2011": "0001193125-11-197473", "Q3 2011": "0001193125-11-280254",
       "Q4 2011": "0001193125-12-032057", "Q1 2012": "0001193125-12-186222", "Q2 2012": "0001193125-12-316828", "Q3 2012": "0001193125-12-435477",
       "Q4 2012": "0001193125-13-028189", "Q1 2013": "0001193125-13-173923", "Q2 2013": "0001193125-13-302763", "Q3 2013": "0001193125-13-409933"}
REL = {qq: (acc, src(f"AMZ{38 + i}", acc, f"Amazon.com {qq} earnings release (8-K, exhibit 99.1)",
                     f"{qq} print: statements of operations, balance sheet, supplemental business metrics, financial guidance"))
       for i, (qq, acc) in enumerate(REL.items())}
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
TENQ = {"Q1 2010": "0001193125-10-090367", "Q2 2010": "0001193125-10-164083", "Q3 2010": "0001193125-10-233883", "Q1 2011": "0001193125-11-110197",
        "Q2 2011": "0001193125-11-197823", "Q3 2011": "0001193125-11-280739", "Q1 2012": "0001193125-12-187203", "Q2 2012": "0001193125-12-317409",
        "Q3 2012": "0001193125-12-436012", "Q1 2013": "0001193125-13-174667", "Q2 2013": "0001193125-13-303204", "Q3 2013": "0001445305-13-002495"}

# ── the prints: each release's three-month columns (current, year-ago) and its supplemental metrics table (five quarters) ─────────
END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
MON = {1: "April", 2: "July", 3: "October", 4: "January"}
STMT = r"^Consolidated Statements of Operations$"
BS = r"^Consolidated Balance Sheets$"
LAB = {"rev": r"(?:Total net|Net) sales", "cos": "Cost of sales", "oi": r"Income(?: \(loss\))? from operations",
       "pti": r"Income(?: \(loss\))? before income taxes", "tax": r"(?:Benefit \(provision\)|Provision) for income taxes",
       "ni": r"Net income(?: \(loss\))?", "ful": "Fulfillment", "mkt": "Marketing", "tec": "Technology and content",
       "gna": "General and administrative", "eps": "Diluted earnings per share"}
usd_m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
eps_t = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


def five_quarters(q, fy):
    ns = [(fy * 4 + q - 1) - i for i in range(4, -1, -1)]
    return [f"Q{n % 4 + 1} {n // 4}" for n in ns]


def statement(qq):
    p, q, fy = R[qq], int(qq[1]), int(qq[3:])
    end, ls = END[q], text(p)[1]
    i = next(k for k in range(len(ls)) if re.search(STMT, ls[k]))
    b = ls[i:i + 70]
    ih = next(k for k in range(len(b)) if re.match(r"^20\d\d( \| 20\d\d)+$", b[k]))
    ip = next(k for k in range(len(b)) if b[k].startswith("Three Months Ended"))
    per, hd = b[ip:ih], b[ih]           # the period line (two lines in one release) and the years under it
    assert end in " ".join(per).replace("Ended", "Ended ") and hd.split(" | ")[:2] == [str(fy), str(fy - 1)], (qq, per, hd)
    CHECK.setdefault(p, []).extend([*per, hd])
    n = len(hd.split(" | "))
    out = {"hdr": [" ".join(per), hd], "n": n}
    for key, lab in LAB.items():
        out[key] = row(p, lab, anchor=STMT, n=n)
    out["shares"] = row(p, "Diluted", anchor=STMT, after=r"^Weighted average shares", n=n)
    try:                # the release's own gross profit row where it prints one; else net sales less cost of sales, the same definition
        out["gp"] = row(p, "Gross profit", anchor=STMT, n=n)
        assert [a - c for a, c in zip(out["rev"][0], out["cos"][0])] == out["gp"][0], qq
    except AssertionError:
        assert not any(ln.startswith("Gross profit |") for ln in b), qq
    k = next(k for k in range(len(ls)) if re.search(BS, ls[k]))
    bh = next(ln for ln in ls[k:k + 40] if re.match(rf"^{end}, ?20\d\d \|", ln))
    assert bh.replace(" ", "").startswith(f"{end},{fy}|".replace(" ", "")), (qq, bh)
    CHECK[p].append(bh)
    out["cash"] = row(p, "Cash and cash equivalents", anchor=BS)
    out["sti"] = row(p, "Marketable securities", anchor=BS)
    out["inv"] = row(p, "Inventories", anchor=BS)
    out["ltd"] = row(p, "Long-term (?:debt|liabilities)", anchor=BS)
    h5 = " | ".join(five_quarters(q, fy))
    assert any(ln.startswith(h5) for ln in ls), (qq, h5)
    CHECK[p].append(h5)
    for key, lab in (("rev5", r"Worldwide \(WW\) net sales"), ("inv5", "Inventory, net — ending"),
                     ("lc5", "WW net sales — Y/Y growth, excluding F/X")):
        ln = next(ln for ln in ls if re.match(rf"^{lab} \|", ln))
        cells = [c for c in [c.strip() for c in ln.split("|")][1:] if not re.fullmatch(r"\)%?|%", c)]
        CHECK[p].append(ln)
        out[key] = ([num(c) for c in cells[:5]], ln)
    return out


FY12_NOTE = (
    "excluded, a loss with no published figure without its one-offs (method r2): 'Net loss was $39 million, or $0.09 per diluted share' (the Q4 2012 "
    "release). It holds Amazon.com's share of LivingSocial's impairment charges, for which the Q3 2012 release gives a quarter's '$169 million, or $0.37 per "
    "diluted share'; no filing to date publishes a full-year figure without it, and none is derived from a quarter's per-share effect. FY2012 being the "
    "latest year, only the year itself leaves the EPS history and the P/E window, and FY2011 stays the last full year")
quote(R["Q4 2012"], "Net loss was $39 million, or $0.09 per diluted share")
quote(R["Q3 2012"], "$169 million, or $0.37 per diluted share")

PRINTS = []
for qq, (acc, sid) in REL.items():
    q, fy = int(qq[1]), int(qq[3:])
    pubd, when = pub(acc)
    s = statement(qq)
    v = lambda k, i=0: s[k][0][i]
    assert s["rev5"][0][4] == v("rev") and s["rev5"][0][0] == v("rev", 1), qq
    assert s["inv5"][0][4] == v("inv"), qq
    ox = lambda i: v("ful", i) + v("mkt", i) + v("tec", i) + v("gna", i)
    raw = {"sales_m": v("rev"), "sales_prior_m": v("rev", 1), "sales_prev_q_m": s["rev5"][0][3], "gross_profit_m": v("rev") - v("cos"),
           "gross_profit_prior_m": v("rev", 1) - v("cos", 1), "op_income_m": v("oi"), "op_income_prior_m": v("oi", 1), "opex_m": ox(0),
           "opex_prior_m": ox(1), "inventories_m": v("inv"), "inventories_prior_m": s["inv5"][0][0], "cash_m": v("cash"),
           "securities_m": v("sti"), "debt_m": v("ltd"), "pretax_m": v("pti")}
    if qq in TENQ:      # the 10-Q of the same quarter prints the release's figures
        pq = path(TENQ[qq], "10-Q__*.rows.txt")
        for key in ("rev", "oi", "eps"):
            got = next([num(c) for c in ln.split("|")[1:3]] for ln in text(pq)[1] if re.match(rf"^{LAB[key]} \| \(?[\d.,]+\)? \| \(?[\d.,]+", ln))
            assert got == s[key][0][:2], (qq, key, got, s[key][0])
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    g = raw["sales_m"] / raw["sales_prior_m"]
    head = next(ln for ln in text(R[qq])[1] if re.match(rf"^Net sales increased {math.floor((g - 1) * 100 + 0.5)}% to \$", ln))
    quote(R[qq], head)
    fx = re.search(r"Excluding the \$[\d.]+ (?:million|billion) (?:un)?favorable impact from year-over-year changes in foreign exchange "
                   r"rates throughout the quarter, net sales (?:grew|would have grown) (\d+)%", head)
    assert fx and float(fx.group(1)) == s["lc5"][0][4], (qq, head)
    prev_day = max(d for d in TDAYS if d < pubd)
    accepted = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert accepted.date().isoformat() == prev_day and accepted.hour >= 16, qq
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{accepted:%b %d}",
          "release_time": (f"after the close on {accepted:%b %d}: 8-K {when.split(',')[0]}; public before the open "
                           f"of the next trading day {pubd}"),
          "period_end": f"{fy}-{PE[q]}", "raw": raw,
          "rows": {k: s[k][1] for k in ("rev", "gp", "cos", "ful", "mkt", "tec", "gna", "oi", "pti", "eps", "shares", "cash", "sti", "inv", "ltd",
                                        "rev5", "inv5", "lc5") if k in s}, "header": s["hdr"],
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1((g - 1) * 100), "sales_lc_pct": s["lc5"][0][4],
          "seq_pct": r1((raw["sales_m"] / raw["sales_prev_q_m"] - 1) * 100),
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100),
          "opex_pct": r1((ox(0) / ox(1) - 1) * 100), "opex_gap_pp": r1((ox(0) / ox(1) - g) * 100),
          "inventory_pct": r1((raw["inventories_m"] / raw["inventories_prior_m"] - 1) * 100),
          "inventory_gap_pp": r1((raw["inventories_m"] / raw["inventories_prior_m"] - g) * 100),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": v("shares"), "cash_b": round((raw["cash_m"] + raw["securities_m"]) / 1000, 4),
          "debt_b": round(raw["debt_m"] / 1000, 4),
          "sales_note": (f"net sales {usd_m(raw['sales_m'])} vs {usd_m(raw['sales_prior_m'])} a year earlier ({s['lc5'][0][4]:+.0f}% excluding "
                         f"changes in foreign exchange rates, the release), {usd_m(raw['sales_prev_q_m'])} the quarter before"),
          "opex_note": (f"fulfillment, marketing, technology and content, and general and administrative expenses {usd_m(ox(0))} vs "
                        f"{usd_m(ox(1))}; inventories {usd_m(raw['inventories_m'])} vs {usd_m(raw['inventories_prior_m'])} a year earlier; "
                        f"operating income {usd_m(raw['op_income_m'])} vs {usd_m(raw['op_income_prior_m'])}"),
          "eps_note": f"GAAP diluted EPS {eps_t(v('eps'))} vs {eps_t(v('eps', 1))}",
          "shares_note": f"diluted shares {v('shares'):,.0f}M", "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} print ({MON[q % 4 + 1]})"}
    if s["ltd"][1].startswith("Long-term liabilities"):
        pr["debt_label"] = "long-term liabilities (the balance sheet's one long-term line, debt and leases included)"
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        assert s["n"] == 4 and s["hdr"][1] == f"{fy} | {fy - 1} | {fy} | {fy - 1}" and "Twelve Months Ended" in s["hdr"][0]
        a, a0, fl = (lambda k: s[k][0][2]), (lambda k: s[k][0][3]), f"FY{fy % 100:02d}"
        gpy = a("rev") - a("cos")
        pr["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1000, 6),
            "diluted_shares_m": a("shares"),
            "normalization_note": f"{fl} {eps_t(a('eps'))} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"{fl} operating income {usd_m(a('oi'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"{fl} income before income taxes {usd_m(a('pti'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "gross_margin": round(gpy / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "tax_rate": round(abs(a("tax")) / a("pti"), 3),
            "tax_note": f"{fl} income taxes {usd_m(abs(a('tax')))} / pre-tax {usd_m(a('pti'))}",
            "rows": s["hdr"] + [s[k][1] for k in ("rev", "cos", "oi", "pti", "tax", "eps", "shares")]}
        assert (a("eps") < 0) == (fy == 2012), (qq, a("eps"))
        if a("eps") < 0:
            pr["fy_actual"].update(eps_normalized=None, eps_gaap=a("eps"), excluded_note=FY12_NOTE)
    PRINTS.append(pr)
BYQ = {p["quarter"]: p for p in BASE["prints"] + PRINTS}
for qq, s in (("Q4 2009", "Included in 2009 operating income is the impact of our settlement with Toysrus.com LLC for $51 million."),
              ("Q2 2010", "Second quarter 2009 operating income was negatively impacted by a $51 million legal settlement."),
              ("Q2 2011", "Second quarter 2011 net income was positively impacted by equity-method investment activity of $15 million, including a $49 million gain on "
                          "the sale of an equity position partially offset by $34 million in losses from equity-method investments."),
              ("Q2 2012", "The second quarter 2012 includes $65 million of estimated net loss related to the acquisition and integration of Kiva Systems, Inc."),
              ("Q3 2012", "The third quarter 2012 includes a loss of $169 million, or $0.37 per diluted share, related to our equity-method share of the losses "
                          "reported by LivingSocial, primarily attributable to its impairment charge of certain assets, including goodwill."),
              ("Q3 2013", "The third quarter 2012 includes a loss of $169 million, or $0.37 per diluted share, related to our equity-method share of the losses "
                          "reported by LivingSocial, primarily attributable to its impairment charge of certain assets, including goodwill.")):
    BYQ[qq]["note"] = "'" + quote(R[qq], s) + "'"

# ── guides: each release's Financial Guidance for the next quarter (no release of the range gives a full-year range) ──────────────
QW = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
MONEY = r"\$(\(?)([\d.]+)\)? (million|billion)"


def usd_range(s):
    m = re.search(rf"between {MONEY} and {MONEY}", s)
    k = {"million": 1, "billion": 1000}
    val = lambda neg, x, u: round((-1 if neg else 1) * float(x) * k[u], 3)
    r = [val(*m.groups()[:3]), val(*m.groups()[3:])]
    if s.startswith("Operating loss is expected"):       # a range of losses, both ends given as positive amounts
        assert min(r) > 0
        r = [-x for x in r]
    assert r[0] <= r[1], (s, r)
    return r


GUIDES = []
for rel, (acc, sid) in REL.items():
    p, q, y = R[rel], int(rel[1]), int(rel[3:])
    nq, ny = q % 4 + 1, y + (q == 4)
    ls, heading = text(p)[1], f"{QW[nq]} Quarter {ny} Guidance"
    i = next(j for j in range(len(ls)) if ls[j] == heading)
    CHECK.setdefault(p, []).append(heading)
    bl = [ln[4:] for ln in ls[i + 1:i + 7] if ln.startswith("• | ")]
    first = lambda x: quote(p, re.match(r".*?\w\.(?= |$)", x).group(0))
    a = first(next(x for x in bl if x.startswith("Net sales are expected to be between")))
    b = first(next(x for x in bl if re.match(r"Operating (income|income \(loss\)|loss) is expected to be between", x)))
    ya = BYQ[f"Q{nq} {ny - 1}"]
    lv, prior = usd_range(a), ya["raw"]["sales_m"]
    yoy = [round((x / prior - 1) * 100 + 0.0, 1) for x in lv]
    said = [int(x) for x in re.search(r"grow between (\d+)% and (\d+)%", a).groups()]
    assert all(abs(x - z) <= 0.5 + 1e-9 for x, z in zip([(x / prior - 1) * 100 for x in lv], said)), (rel, yoy, said)
    GUIDES.append({"fy": ny, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{rel} release", "quarter": f"Q{nq} {ny}",
                   "level_stated": True, "level_m": lv, "prior_label": f"Q{nq} {ny - 1}", "prior_sales_m": prior, "prior_source": ya["source"],
                   "prior_row": ya["rows"]["rev"], "yoy_pct": yoy, "quote": a, "op_income_m": usd_range(b), "op_income_quote": b})
    assert not re.search(r"^Full Year \d{4} (Expectations|Guidance)", "\n".join(ls), re.M), rel

# ── history vintages: each 10-K's selected data and statements; a year its five-year table no longer reaches keeps the latest earlier 10-K ──
F12 = D["F2012"]
LS_ROWS = [row(F12, lab, anchor=r"^Equity-Method Investment Activity, Net of Tax$", n=3)[1] for lab in (
    "Impairment charges recorded by LivingSocial", "Gain on existing equity interests, LivingSocial acquisitions",
    "Amazon dilution gains on LivingSocial investment", "Equity-method investment activity, net of tax")]
FY12 = {"net_income_m": -39.0, "eps_gaap": -0.09, "rows": LS_ROWS,
        "reading": ("a loss, with the impairment charges LivingSocial recorded ($170M of Amazon.com's equity-method losses, the FY2012 10-K) beside gains of $75M and $37M in the "
                    "same line; the Q3 2012 release gives $0.37 a share for the quarter, but no filing publishes a full-year figure without the listed items, so the year "
                    "is excluded (as the latest year, in the way of NKE's FY2018) and nothing is derived")}
assert row(F12, r"Net income \(loss\)", anchor=r"^CONSOLIDATED STATEMENTS OF OPERATIONS$", n=3)[0][0] == FY12["net_income_m"]
NORM = ("GAAP diluted EPS before the cumulative effect of a change in accounting principle, each year from the latest 10-K that reports it ({}); FY04's "
        "$1.39 holds a net income tax benefit of $233M, mostly a change in the valuation of deferred tax assets, where the FY2004 10-K gives an expense of $12M "
        "without it: $245M of benefit against $343M of income without it, so the mirror test is not met and, with no GAAP figure without it published, it stays "
        "in; FY05 is $0.78 before a $0.06 cumulative effect; FY08 holds a $53M gain on the sale of the European DVD rental assets and FY09 a $51M legal settlement, "
        "each a fraction of the year's pre-tax income, and both stay in")
one = lambda p, s: "'" + quote(p, s) + "'"
V = [BASE["history_vintages"][-1]]
YKEYS = (("eps_normalized", "eps_sources"), ("revenue_usd_b", "revenue_sources"), ("diluted_shares_m", "shares_sources"))


def vintage(f, why, business, cash_return, **extra):
    p, last, sid, doc, prev = D[f], SPAN[f], SID[f], f"FY{SPAN[f]} 10-K", V[-1]
    years5 = [last - i for i in range(5)]
    hdr, an = " | ".join(map(str, years5)), r"^Item 6\.( \|)? Selected Consolidated Financial Data$"
    ls = text(p)[1]
    i = next(k for k in range(len(ls)) if re.search(an, ls[k]))
    assert hdr in ls[i:i + 40], (f, hdr)
    CHECK.setdefault(p, []).append(hdr)
    rev, rr = row(p, "Net sales", anchor=an, n=5)
    if last == 2009:
        eps, er = row(p, "Prior to cumulative effect of change in accounting principle", anchor=an, after=r"^Diluted earnings per share", n=5)
    else:
        eps, er = row(p, r"Diluted earnings per share \(1\)", anchor=an, n=5)
    sh, shr = row(p, "Diluted", anchor=an, after=r"^Weighted average shares", n=5)
    fcf, fr = row(p, r"Free cash flow \(2\)", anchor=an, n=5)
    get = lambda k: row(p, LAB[k], anchor=r"^CONSOLIDATED STATEMENTS OF OPERATIONS$", n=3)
    (srev, s1), (sco, s2), (soi, s3), (spt, s4), (stx, s5) = (get(k) for k in ("rev", "cos", "oi", "pti", "tax"))
    assert srev[0] == rev[0] and stx[0] < 0
    new = {str(y): (eps[j], round(rev[j] / 1000, 6), sh[j]) for j, y in enumerate(years5)}
    out, kept = {}, {}
    for j, (k, ks) in enumerate(YKEYS):        # the years the table no longer reaches keep the earlier vintage's figure and source
        old = {y: x for y, x in prev[k].items() if y not in new}
        for y in set(prev[k]) & set(new):
            assert prev[k][y] == new[y][j], (f, k, y, "a restated year: decide its encoding")
        out[k] = dict(sorted({**old, **{y: x[j] for y, x in new.items()}}.items()))
        out[ks] = {y: sid if y in new else prev[ks][y] for y in out[k]}
        kept.update({y: prev[ks][y] for y in old})
    excl = {y: FY12_NOTE for y in [y for y, x in out["eps_normalized"].items() if x <= 0]}
    assert set(excl) == ({"2012"} if last == 2012 else set())
    for y in excl:
        out["eps_normalized"].pop(y)
        out["eps_sources"].pop(y)
    SRCALL = {**BASE["sources"], **SOURCES}
    by = {}
    for y, x in sorted(kept.items()):
        by.setdefault(x, []).append(y)
    span = f"{doc} for {years5[-1]}-{last}" + "".join(
        f", {SRCALL[x]['title'].replace('Amazon.com ', '')} for {ys[0]}" + (f"-{ys[-1]}" if len(ys) > 1 else "") for x, ys in reversed(by.items()))
    segs = []
    na = [j for j in range(len(ls)) if ls[j] == "North America" and ls[j + 1].startswith("Net sales |")][-1]
    it = next(j for j in range(na, len(ls)) if ls[j] == "International")
    for name, j in (("North America", na), ("International", it)):
        vals = [num(c) for c in ls[j + 1].split("|")[1:]]
        assert ls[j + 1].startswith("Net sales |") and len(vals) == 3
        CHECK[p].append(ls[j + 1])
        segs.append([name, round(vals[0] / 1000, 4), pct1(vals[1], vals[0])])
    assert abs(sum(x[1] for x in segs) - rev[0] / 1000) < 1e-9
    fl = f"FY{last % 100:02d}"
    assert "cyclical" not in text(p)[0].lower(), f       # the 10-K does not call the business cyclical: DURABLE (the MU rule)
    v = {"published": SOURCES[sid]["published"], "sources": [sid, *reversed(by), "AMZ7", "AMZ8"], "fy_label": fl, "company": "Amazon.com, Inc.",
         "exchange": "Nasdaq", "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": out["eps_normalized"], "eps_sources": out["eps_sources"], "eps_excluded": excl,
         "eps_first_excluded": prev["eps_first_excluded"], "eps_rows": [er],
         "revenue_usd_b": out["revenue_usd_b"], "revenue_sources": out["revenue_sources"],
         "diluted_shares_m": out["diluted_shares_m"], "shares_sources": out["shares_sources"], "pe_window_start": "2004-01-01",
         "normalization": NORM.format(span), "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"{fl} operating income {usd_m(soi[0])} / net sales {usd_m(srev[0])} ({doc})",
         "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"{fl} income before income taxes {usd_m(spt[0])} / net sales {usd_m(srev[0])} ({doc})",
         "prev_fy_gross_margin": round((srev[0] - sco[0]) / srev[0] * 100 + 0.0, 2), "prev_fy_sales_growth": pct1(rev[1], rev[0]),
         "tax_rate": round(abs(stx[0]) / spt[0], 3),
         "tax_note": f"{fl} provision for income taxes {usd_m(abs(stx[0]))} / pre-tax {usd_m(spt[0])} ({doc})",
         "fcf_b": round(fcf[0] / 1000, 4), "fcf_label": fl,
         "fcf_note": f"operating cash flow less purchases of {'property and equipment' if last == 2012 else 'fixed assets'}, the company's definition",
         "dividend_annual": 0.0, "dividend_note": "none: " + one(p, "We have never declared or paid cash dividends on our common stock.") + f" ({doc})",
         "business_line": business, "groups": segs, "groups_basis": f"{fl} net sales by segment ({doc}), growth on the year before",
         "cash_return_text": cash_return + f" ({doc}); no dividend", "published_note": doc, "rows": [hdr, rr, er, shr, fr, s1, s2, s3, s4, s5], **extra}
    V.append(v)


OPEN = "Amazon.com opened its virtual doors on the World Wide Web in July 1995 and offers Earth’s Biggest Selection."
SETS = {"F2009": "We seek to be Earth’s most customer-centric company for three primary customer sets: consumers, sellers, and developers.",
        "F2010": "We seek to be Earth’s most customer-centric company for three primary customer sets: consumers, sellers, and enterprises.",
        "F2011": "We seek to be Earth’s most customer-centric company for four primary customer sets: consumers, sellers, enterprises, and content creators.",
        "F2012": "We seek to be Earth’s most customer-centric company for four primary customer sets: consumers, sellers, enterprises, and content creators."}
AWS = "We serve developers and enterprises of all sizes through AWS, which provides access to technology infrastructure that enables virtually any type of business."
AUTH = {"F2009": "In January 2010, our Board of Directors authorized a program to repurchase up to $2 billion of our common stock which replaces the Board’s prior authorization.",
        "F2010": "In January 2010, our Board of Directors authorized a program to repurchase up to $2 billion of our common stock, which replaces the Board’s prior authorization."}
CASH = {"F2009": ["We did not repurchase any of our common stock in 2009.", AUTH["F2009"]],
        "F2010": [AUTH["F2010"], "We did not repurchase any of our common stock in 2010 or 2009."],
        "F2011": ["We repurchased 1.5 million shares of common stock for $277 million in 2011 under the $2 billion repurchase program authorized by our Board of "
                  "Directors in January 2010."],
        "F2012": ["We repurchased 5.3 million shares of common stock for $960 million in 2012 and 1.5 million shares of common stock for $277 million in 2011 under the "
                  "$2.0 billion repurchase program authorized by our Board of Directors in January 2010."]}
LINE = "online retail: media, electronics and other general merchandise, own sales and other sellers'; web services for developers"
for f in ACC:
    why = " ".join(one(D[f], s) for s in (OPEN, SETS[f], "Our businesses are rapidly evolving and intensely competitive.",
                                         "The Internet facilitates competitive entry and comparison shopping, and increased competition may reduce our "
                                         "sales and profits.")) + f" (FY{SPAN[f]} 10-K)"
    # CLOUD goes live between the FY2011 and FY2012 10-Ks: each gives its own words on the service Amazon.com sells
    cloud = {"cloud_quote": quote(D[f], AWS), "cloud_doc": f"FY{SPAN[f]} 10-K"} if f in ("F2011", "F2012") else {}
    vintage(f, why, LINE if f == "F2009" else LINE + " and enterprises", " ".join(one(D[f], s) for s in CASH[f]), **cloud)

# ── price check: from the FY2009 10-K the tables give quarterly high and low sale prices: against the price data's daily highs and lows ──
PRICE = {}
qd = chart["indicators"]["quote"][0]
hl = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l)
      for t, h, l in zip(chart["timestamp"], qd["high"], qd["low"]) if h is not None}
for f in ("F2010", "F2012"):
    ls = text(D[f])[1]
    i, yr = ls.index("High | Low"), None
    assert "high and low per share sale prices" in text(D[f])[0]
    for ln in ls[i + 1:i + 11]:
        m = re.match(r"Year ended December 31, (\d{4})", ln)
        if m:
            yr = int(m.group(1))
            continue
        w, hi, lo = [c.strip() for c in ln.split("|")]
        q = ["First Quarter", "Second Quarter", "Third Quarter", "Fourth Quarter"].index(w)
        CHECK[D[f]].append(ln)
        days = [d for d in hl if d[:4] == str(yr) and (int(d[5:7]) - 1) // 3 == q]
        fx = retro_tool.split_factor(chart, max(days))
        got = [max(hl[d][0] for d in days) * fx, min(hl[d][1] for d in days) * fx]
        assert max(abs(got[0] - float(hi)), abs(got[1] - float(lo))) < 0.0051, (f, yr, w, got, hi, lo)
        PRICE[f"{yr} Q{q + 1}"] = {"high": float(hi), "low": float(lo), "source": SID[f], "basis": "sale prices, not closes"}
assert len(PRICE) == 16

FACTS = {}
for k, x in BASE.items():
    FACTS[k] = {**x, **SOURCES} if k == "sources" else {**x, **PRICE} if k == "price_check_usd" else x + V[1:] if k == "history_vintages" else \
        x + PRINTS if k == "prints" else x + GUIDES if k == "guides" else x
FACTS["fy2012_loss_test"] = FY12
FACTS["_doc_2010"] = ("The facts published from 2010-01-01 to 2013-12-31 are appended by retro/generators/amzn/gen_amzn_2010.py; every fact before them is "
                      "asserted unchanged.")
for k in ("sources", "price_check_usd"):
    assert {y: FACTS[k][y] for y in BASE0[k]} == BASE0[k]
for k in ("history_vintages", "prints", "guides"):
    assert FACTS[k][:len(BASE0[k])] == BASE0[k]
out = A.out or FACTS_PATH
new = dump(FACTS)
if A.check:
    same = open(out, encoding="utf-8").read() == new
    print("the sheet on disk", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(out, "w", encoding="utf-8") as fh:
    fh.write(new)
ck = A.checklist or os.path.join(SP, "checklist_amzn_2010.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V) - 1} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SOURCES)} sources; "
      f"{sum(len(set(v)) for v in CHECK.values())} checklist strings -> {ck}")
