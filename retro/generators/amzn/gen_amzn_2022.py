#!/usr/bin/env python3
"""Extend retro/facts/AMZN.json with 2022-2026 (the facts public from 2022-01-01 to 2026-12-18) from Amazon.com, Inc.'s own filings.

The 2008-2021 sheet (gen_amzn.py, gen_amzn_2010.py, gen_amzn_2014.py, gen_amzn_2018.py) is the base: this script drops its own additions from
the sheet on disk, requires what is left to be the 2008-2021 sheet byte for byte (BASE_SHA), and only appends. As in the earlier generators,
every raw figure is read from its labelled row of a named table in its own filing (the row text is kept in the fact and written to the verbatim
checklist), every column by the year or quarter its header gives, every rate, margin, gap and change computed, and every quoted sentence
asserted word for word in its own filing. Figures are stored as published: the builder puts per-share figures published before the 20-for-1
split of 2022-06-06 on the new basis from that day. Only filings accepted on or before 2026-12-18 are read. The downloads (keep them outside
the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1018724 <dir>
    python3 retro/tools/edgar.py fetch 1018724 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/amzn/gen_amzn_2022.py --filings <dir> [--base <sheet>] [--out retro/facts/AMZN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_amzn_2022.json

--check writes nothing and exits non-zero unless the sheet on disk is byte for byte what the filings give. (gen_amzn_2018.py --check reads a
sheet without these additions: --write-base <copy> writes one.)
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
_ap.add_argument("--write-base")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2022-01-01", "2026-12-18"
CIK = 1018724
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AMZN")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
FACTS_PATH = os.path.join(REPO, "retro", "facts", "AMZN.json")
BASE_SHA = "aa00aba7dc14ef552e814f2bb6345791757c888d5d52a32c14eaf6b8c6de9449"        # the 2008-2021 sheet
SPLIT = "2022-06-06"          # the first trading day after the 20-for-1 split (the price data's split date), asserted below
dump = lambda x: json.dumps(x, ensure_ascii=False, indent=1) + "\n"
with open(A.base or FACTS_PATH, encoding="utf-8") as _fh:
    BASE = json.load(_fh)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if v["published"] < START}
for _k in ("history_vintages", "prints", "guides"):
    BASE[_k] = [x for x in BASE[_k] if x["published"] < START]
BASE["splits"] = [x for x in BASE["splits"] if x["published"] < START]
for _k in ("_doc_2022", "one_off_tests_fy2021_2025", "fy2022_loss_test"):
    BASE.pop(_k, None)
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the facts before 2022 are not the 2008-2021 sheet"
if A.write_base:
    with open(A.write_base, "w", encoding="utf-8") as _fh:
        _fh.write(dump(BASE))
    sys.exit(0)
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
ACC = {"F2021": "0001018724-22-000005", "F2022": "0001018724-23-000004", "F2023": "0001018724-24-000008", "F2024": "0001018724-25-000004",
       "F2025": "0001018724-26-000004"}
SPAN = {k: int(k[1:]) for k in ACC}
SID = {k: src(f"AMZ{94 + i}", a, f"Amazon.com FY{SPAN[k]} 10-K", f"history vintage FY{SPAN[k]}; the 'why'") for i, (k, a) in enumerate(ACC.items())}
D = {k: path(a, "10-K__*.rows.txt") for k, a in ACC.items()}
REL = {"Q4 2021": "0001018724-22-000002", "Q1 2022": "0001018724-22-000011", "Q2 2022": "0001018724-22-000017", "Q3 2022": "0001018724-22-000021",
       "Q4 2022": "0001018724-23-000002", "Q1 2023": "0001018724-23-000006", "Q2 2023": "0001018724-23-000010", "Q3 2023": "0001018724-23-000016",
       "Q4 2023": "0001018724-24-000006", "Q1 2024": "0001018724-24-000081", "Q2 2024": "0001018724-24-000128", "Q3 2024": "0001018724-24-000158",
       "Q4 2024": "0001018724-25-000002", "Q1 2025": "0001018724-25-000034", "Q2 2025": "0001018724-25-000084", "Q3 2025": "0001018724-25-000121",
       "Q4 2025": "0001018724-26-000002", "Q1 2026": "0001018724-26-000012", "Q2 2026": "0001018724-26-000024", "Q3 2026": "0001018724-26-000038"}
REL = {qq: (acc, src(f"AMZ{99 + i}", acc, f"Amazon.com {qq} earnings release (8-K, exhibit 99.1)",
                     f"{qq} print: statements of operations, balance sheet, supplemental business metrics, financial guidance"))
       for i, (qq, acc) in enumerate(REL.items())}
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
TENQ = {"Q1 2022": "0001018724-22-000013", "Q2 2022": "0001018724-22-000019", "Q3 2022": "0001018724-22-000023", "Q1 2023": "0001018724-23-000008",
        "Q2 2023": "0001018724-23-000012", "Q3 2023": "0001018724-23-000018", "Q1 2024": "0001018724-24-000083", "Q2 2024": "0001018724-24-000130",
        "Q3 2024": "0001018724-24-000161", "Q1 2025": "0001018724-25-000036", "Q2 2025": "0001018724-25-000086", "Q3 2025": "0001018724-25-000123",
        "Q1 2026": "0001018724-26-000014", "Q2 2026": "0001018724-26-000026", "Q3 2026": "0001018724-26-000040"}
# the split's own filing: the charter amendment took effect, with the first split-adjusted trading day
SPLIT_ACC = "0001104659-22-065872"
src("AMZ119", SPLIT_ACC, "Amazon.com 8-K on the 20-for-1 stock split", "the split's effective date and ratio")
SPLIT_DOC = path(SPLIT_ACC, "8-K__*.rows.txt")

# ── the prints: each release's three-month columns (current, year-ago) and its supplemental metrics table (five or six quarters) ──────
END = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
MON = {1: "April", 2: "July", 3: "October", 4: "January"}
STMT = r"^Consolidated Statements of Operations$"
BS = r"^Consolidated Balance Sheets$"
LAB = {"rev": r"Total net sales", "cos": "Cost of sales", "oi": r"(?:Income(?: \(loss\))? from operations|Operating income(?: \(loss\))?)",
       "pti": r"Income(?: \(loss\))? before income taxes", "tax": r"(?:Benefit \(provision\)|Provision) for income taxes",
       "ni": r"Net income(?: \(loss\))?", "ful": "Fulfillment", "mkt": "(?:Sales and m|M)arketing", "tec": "Technology and (?:content|infrastructure)",
       "gna": "General and administrative", "eps": "Diluted earnings per share"}
usd_m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
eps_t = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
METRIC_HDR = r"^Q[1-4] 20\d\d( \| Q[1-4] 20\d\d){4,5} \| Y/Y %Change$"


def statement(qq):
    p, q, fy = R[qq], int(qq[1]), int(qq[3:])
    end, ls = END[q], text(p)[1]
    i = next(k for k in range(len(ls)) if re.search(STMT, ls[k], re.I))
    b = ls[i:i + 70]
    ih = next(k for k in range(len(b)) if re.match(r"^20\d\d( \| 20\d\d)+$", b[k]))
    ip = next(k for k in range(len(b)) if b[k].startswith("Three Months Ended"))
    per, hd = b[ip:ih], b[ih]           # the period line and the years under it (an "(unaudited)" line may stand between them)
    years = hd.split(" | ")
    assert end in per[0] and sorted(years[:2]) == [str(fy - 1), str(fy)], (qq, per, hd)
    CHECK.setdefault(p, []).extend([per[0], hd])
    n, c = len(years), years.index(str(fy))          # the current year's column of each pair: 0 (newest first) or 1 (oldest first)
    out = {"hdr": [per[0], hd], "n": n}
    pairs = lambda v: [v[j + k] for j in range(0, n, 2) for k in (c, 1 - c)]          # always current, year-ago, (current, prior year to date)
    for key, lab in LAB.items():
        v, ln = row(p, lab, anchor="(?i)" + STMT, n=n)
        out[key] = (pairs(v), ln)
    v, ln = row(p, "Diluted", anchor="(?i)" + STMT, after=r"^Weighted[- ]average shares", n=n)
    out["shares"] = (pairs(v), ln)
    assert not any(ln.startswith("Gross profit |") for ln in b), qq         # net sales less cost of sales, the earlier prints' definition
    k = next(k for k in range(len(ls)) if re.search(BS, ls[k], re.I))
    bh = next(ln for ln in ls[k:k + 40] if re.match(r"^(March 31|June 30|September 30|December 31), 20\d\d \| ", ln))
    cols = bh.split(" | ")
    assert len(cols) == 2 and f"{end}, {fy}" in cols and f"December 31, {fy - 1}" in cols, (qq, bh)
    CHECK[p].append(bh)
    jb = cols.index(f"{end}, {fy}")
    for key, lab in (("cash", "Cash and cash equivalents"), ("sti", "Marketable securities"), ("inv", "Inventories"), ("ltd", "Long-term debt")):
        v, ln = row(p, lab, anchor="(?i)" + BS, n=2)
        out[key] = ([v[jb]], ln)
    hs = {ln for ln in ls if re.match(METRIC_HDR, ln)}
    assert len(hs) == 1, (qq, hs)
    mh = hs.pop()
    qs = mh.split(" | ")[:-1]
    ns = [int(x[1]) + 4 * int(x[3:]) for x in qs]
    assert qs[-1] == qq and ns == list(range(ns[0], ns[0] + len(ns))), (qq, qs)
    CHECK[p].append(mh)
    for key, lab in (("rev5", r"Worldwide \(WW\) net sales"), ("inv5", "Inventory, net -- ending"),
                     ("lc5", "WW net sales -- Y/Y growth, excluding F/X")):
        ln = next((ln for ln in ls if re.match(rf"^{lab} \|", ln)), None)
        if key == "inv5" and ln is None:        # no inventory line in the metrics table (from the Q4 2016 release)
            continue
        cells = [x for x in [x.strip() for x in ln.split("|")][1:] if not re.fullmatch(r"\)%?|%", x)]
        CHECK[p].append(ln)
        out[key] = ([num(x) for x in cells[len(qs) - 5:len(qs)]], ln)       # the last five quarters: year-ago first, the quarter itself last
    return out


LASTV = BASE["history_vintages"][-1]
NOTES = dict(LASTV["eps_excluded"])           # FY2012 and FY2014, the losses inside the ten years, with the notes of the FY2020 vintage
assert set(NOTES) == {"2012", "2014"}
RIV22 = "a marketable equity securities valuation gain (loss) of $11.8 billion and $(12.7) billion from our equity investment in Rivian"
quote(D["F2022"], "Included in other income (expense), net in 2021 and 2022 is " + RIV22)
NOTES["2022"] = ("excluded, a loss with no published figure without its one-offs (method r2): GAAP diluted EPS of $(0.27), a $2,722M net loss (the FY2022 10-K). It holds pre-tax "
                 f"valuation losses on equity stakes ('{RIV22}', the 2021 and 2022 figures); no filing to date publishes a full-year figure without them, and none is derived. "
                 "Only the year itself leaves the EPS history and the P/E window")
OLD = " (the EPS as first published, before the 20-for-1 split)"          # the notes of the older loss years, in the vintages after the split
FY22_LATEST = NOTES["2022"].replace("Only the year itself leaves", "FY2022 being the latest year, only the year itself leaves") + ", and FY2021 stays the last full year"
SENT = re.compile(r"(?<=\w\.)\s+(?=[A-Z])")


def extras(qq):
    """What the release's own headline bullets for the quarter say beyond the change on the year: the items it names (a sentence each)."""
    out, ls = [], [BULLET.sub("", ln) for ln in text(R[qq])[1] if ln.startswith("•")]
    qw = {1: "first", 2: "second", 3: "third", 4: "fourth"}[int(qq[1])]
    for head, skip in (("Net sales increased", 2), ("Operating income", 1), ("Net (?:income|loss)", 1)):
        b = [ln for ln in ls if re.match(rf"{head}.* in the {qw} quarter", ln)]
        assert len(b) == 1, (qq, head, b)
        out += [x for x in SENT.split(b[0])[skip:] if not x.startswith("All share and per share information")]
    return [quote(R[qq], x) for x in out]


BULLET = re.compile(r"^•(?: \| )?")      # '• | ' to the Q1 2020 release, '•' after it

lab_of = lambda s, k: s[k][1].split(" | ")[0].lower()        # the release's own name of the line
PRINTS, BYQ = [], {p["quarter"]: p for p in BASE["prints"]}
for qq, (acc, sid) in REL.items():
    q, fy = int(qq[1]), int(qq[3:])
    pubd, when = pub(acc)
    s = statement(qq)
    v = lambda k, i=0: s[k][0][i]
    assert s["rev5"][0][4] == v("rev") and s["rev5"][0][0] == v("rev", 1), qq
    inv0, inv_src = BYQ[f"Q{q} {fy - 1}"]["raw"]["inventories_m"], BYQ[f"Q{q} {fy - 1}"]["source"]       # the year-ago release's own balance sheet
    assert "inv5" not in s and s["rev"][0][1] == BYQ[f"Q{q} {fy - 1}"]["raw"]["sales_m"], qq       # no year-ago net sales restated
    ox = lambda i: v("ful", i) + v("mkt", i) + v("tec", i) + v("gna", i)
    raw = {"sales_m": v("rev"), "sales_prior_m": v("rev", 1), "sales_prev_q_m": s["rev5"][0][3], "gross_profit_m": v("rev") - v("cos"),
           "gross_profit_prior_m": v("rev", 1) - v("cos", 1), "op_income_m": v("oi"), "op_income_prior_m": v("oi", 1), "opex_m": ox(0),
           "opex_prior_m": ox(1), "inventories_m": v("inv"), "inventories_prior_m": inv0, "cash_m": v("cash"),
           "securities_m": v("sti"), "debt_m": v("ltd"), "pretax_m": v("pti")}
    if qq in TENQ:      # the 10-Q of the same quarter prints the release's figures, in the release's column order
        pq = path(TENQ[qq], "10-Q__*.rows.txt")
        for key in ("rev", "oi", "eps"):
            got = next([num(c) for c in ln.split("|")[1:3]] for ln in text(pq)[1] if re.match(rf"^{LAB[key]} \| \(?[\d.,]+\)? \| \(?[\d.,]+", ln))
            assert got == [num(c) for c in s[key][1].split("|")[1:3]], (qq, key, got, s[key][1])
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    g = raw["sales_m"] / raw["sales_prior_m"]
    head = next(BULLET.sub("", ln) for ln in text(R[qq])[1] if re.match(rf"^Net sales increased {math.floor((g - 1) * 100 + 0.5)}% to \$[\d.]+ billion in the", BULLET.sub("", ln)))
    quote(R[qq], head)
    fx = re.search(r"Excluding the \$[\d.]+ (?:million|billion) (?:un)?favorable impact from year-over-year changes in foreign exchange "
                   r"rates throughout the quarter, net sales increased (\d+)%", head)
    assert fx and float(fx.group(1)) == s["lc5"][0][4], (qq, head)
    prev_day = max(d for d in TDAYS if d < pubd)
    accepted = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    assert accepted.date().isoformat() == prev_day and accepted.hour >= 16, qq
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{accepted:%b %d}",
          "release_time": (f"after the close on {accepted:%b %d}: 8-K {when.split(',')[0]}; public before the open "
                           f"of the next trading day {pubd}"),
          "period_end": f"{fy}-{PE[q]}", "raw": raw,
          "rows": {k: s[k][1] for k in ("rev", "cos", "ful", "mkt", "tec", "gna", "oi", "pti", "eps", "shares", "cash", "sti", "inv", "ltd",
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
          "opex_note": (f"fulfillment, {lab_of(s, 'mkt')}, {lab_of(s, 'tec')}, and general and administrative expenses {usd_m(ox(0))} vs "
                        f"{usd_m(ox(1))}; inventories {usd_m(raw['inventories_m'])} vs {usd_m(raw['inventories_prior_m'])} a year earlier; "
                        f"operating income {usd_m(raw['op_income_m'])} vs {usd_m(raw['op_income_prior_m'])}"),
          "eps_note": f"GAAP diluted EPS {eps_t(v('eps'))} vs {eps_t(v('eps', 1))}",
          "shares_note": f"diluted shares {v('shares'):,.0f}M", "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} print ({MON[q % 4 + 1]})"}
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        assert s["n"] == 4 and "Twelve Months Ended" in s["hdr"][0] and s["hdr"][1].split(" | ")[2:] == s["hdr"][1].split(" | ")[:2]
        a, a0, fl = (lambda k: s[k][0][2]), (lambda k: s[k][0][3]), f"FY{fy % 100:02d}"
        gpy = a("rev") - a("cos")
        loss = a("pti") < 0         # a loss before tax has no tax rate of its own: the prior year's stands (the FY09 rule)
        assert loss == (fy == 2022) == (a("eps") < 0) and (loss or a("tax") < 0), qq
        tx, pt = (abs(a0("tax")), a0("pti")) if loss else (abs(a("tax")), a("pti"))
        pr["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1000, 6),
            "diluted_shares_m": a("shares"),
            "normalization_note": f"{fl} {eps_t(a('eps'))} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"{fl} operating income {usd_m(a('oi'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"{fl} income before income taxes {usd_m(a('pti'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "gross_margin": round(gpy / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "tax_rate": round(tx / pt, 3),
            "tax_note": f"FY{(fy - loss) % 100:02d} income taxes {usd_m(tx)} / pre-tax {usd_m(pt)}" + (f" ({fl} has a pre-tax loss, so no rate of its own)" if loss else ""),
            "rows": s["hdr"] + [s[k][1] for k in ("rev", "cos", "oi", "pti", "tax", "eps", "shares")]}
        if loss:
            pr["fy_actual"].update(eps_normalized=None, eps_gaap=a("eps"), excluded_note=FY22_LATEST)
    if extras(qq):
        pr["note"] = "the release adds: " + " ".join(f"'{x}'" for x in extras(qq))
    pr["inventories_prior_source"] = inv_src
    PRINTS.append(pr)
    BYQ[qq] = pr
assert [p["quarter"] for p in PRINTS if p.get("note")] == ["Q4 2021", "Q1 2022", "Q2 2022", "Q4 2022", "Q1 2023", "Q3 2025", "Q4 2025", "Q3 2026"]

# ── guides: each release's Financial Guidance for the next quarter (no release of the range gives a full-year range) ──────────────
QW = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
MONEY = r"\$(\(?)([\d.]+)\)?(?: (million|billion))?"


def usd_range(s):
    m = re.search(rf"between {MONEY} and {MONEY}", s)
    k = {"million": 1, "billion": 1000}
    assert (m.group(3) or m.group(2) == "0") and m.group(6), s          # only a zero may stand without its unit
    val = lambda neg, x, u: round((-1 if neg else 1) * float(x) * k.get(u, 0), 3)
    r = [val(*m.groups()[:3]), val(*m.groups()[3:])]
    assert r[0] <= r[1], (s, r)
    return r


FXS = re.compile(r"This guidance (?:also )?anticipates (?:approximately ([\d,]+) basis points of (un)?favorable impact|an? (?:unusually large, )?(un)?favorable impact of approximately "
                 r"(?:\$([\d.]+) (million|billion),? or )?([\d,]+) basis points,?) from foreign exchange rates\.")
GUIDES = []
WITH = {}           # each release's own words on what its range includes, by release
for rel, (acc, sid) in REL.items():
    p, q, y = R[rel], int(rel[1]), int(rel[3:])
    nq, ny = q % 4 + 1, y + (q == 4)
    ls, heading = text(p)[1], f"{QW[nq]} Quarter {ny} Guidance"
    i = next(j for j in range(len(ls)) if ls[j] == heading)
    CHECK.setdefault(p, []).append(heading)
    bl = [BULLET.sub("", ln) for ln in ls[i + 1:i + 7] if ln.startswith("•")]
    first = lambda x: quote(p, re.match(r".*?\w\.(?= |$)", x).group(0))
    full = next(x for x in bl if x.startswith("Net sales are expected to be between"))
    a = first(full)
    opl = next(x for x in bl if re.match(r"Operating income(?: \(loss\))? is expected to be between", x))
    b = first(opl)
    ya = BYQ[f"Q{nq} {ny - 1}"]
    lv, prior = usd_range(a), ya["raw"]["sales_m"]
    yoy = [round((x / prior - 1) * 100 + 0.0, 1) for x in lv]
    said = [int(x) for x in re.search(r"grow between (\d+)% and (\d+)%", a).groups()]
    assert all(abs(x - z) <= 0.5 + 1e-9 for x, z in zip([(x / prior - 1) * 100 for x in lv], said)), (rel, yoy, said)
    gd = {"fy": ny, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{rel} release", "quarter": f"Q{nq} {ny}",
          "level_stated": True, "level_m": lv, "prior_label": f"Q{nq} {ny - 1}", "prior_sales_m": prior, "prior_source": ya["source"],
          "prior_row": ya["rows"]["rev"], "yoy_pct": yoy, "quote": a, "op_income_m": usd_range(b), "op_income_quote": b}
    m = FXS.search(full)
    assert m, (rel, full)           # every release states the guided quarter's own currency effect
    if m:       # the guided quarter's own currency effect, in the same filing: growth without it (the WMT 2021-2023 rule)
        bp = float((m.group(1) or m.group(6)).replace(",", "")) * (-1 if m.group(2) or m.group(3) else 1)
        if m.group(4):          # the dollar effect gives the same points on the year-ago quarter
            usd = float(m.group(4)) * {"million": 1, "billion": 1000}[m.group(5)]
            assert abs(usd / prior * 1e4 - abs(bp)) <= 50 / prior * 1e4 + 5, (rel, usd, bp)          # both are rounded, to $0.1B and to 10bp
        gd.update(fx_bp=bp, fx_quote=quote(p, m.group(0)), yoy_lc_pct=[round((x / prior - 1) * 100 - bp / 100 + 0.0, 1) for x in lv])
    # a guide given with an item keeps the published range; the item goes in the note (the ACN rule)
    rest = full[len(a):].replace(m.group(0), " ").strip()         # the net sales bullet's other sentences, each on its own
    w = SENT.split(rest) if rest else []
    w += SENT.split(opl[len(b):].strip()) if len(opl) > len(b) else []
    w += [x for x in bl if x.startswith(("This guidance assumes that", "We continue to expect 2026 cash capital expenditures"))]
    assert [x for x in bl if x not in (full, opl) and x not in w and "among other things" not in x] == [], (rel, bl)
    if w:
        WITH[rel] = w
        gd["note"] = "the release adds: " + " ".join("'" + quote(p, x) + "'" for x in w)
    GUIDES.append(gd)
    assert not re.search(r"^Full Year \d{4} (Expectations|Guidance)", "\n".join(ls), re.M), rel

assert list(WITH) == ["Q4 2021", "Q1 2022", "Q4 2023", "Q1 2024", "Q4 2024", "Q4 2025", "Q1 2026", "Q2 2026", "Q3 2026"], list(WITH)

# ── history vintages: each 10-K's statements (Item 6 is 'Reserved': no five-year table); ten fiscal years, a year its three-year statement no longer reaches keeping the
#    latest earlier 10-K ──
S14 = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"
one = lambda p, s: "'" + quote(p, s) + "'"
V = [BASE["history_vintages"][-1]]
YKEYS = (("eps_normalized", "eps_sources"), ("revenue_usd_b", "revenue_sources"), ("diluted_shares_m", "shares_sources"))


def norm(span, years):
    """The normalization text, with a clause only for the years in the vintage's own history."""
    t = f"GAAP diluted EPS, each year from the latest 10-K that reports it ({span})"
    if "2017" in years:
        t += ("; FY17 holds a provisional tax benefit of $789M from the 2017 Tax Act against $2,244M of net income without it, so the mirror test is not met "
              "and, with no EPS figure without it published, it stays in")
    if "2020" in years:
        t += ("; FY20 holds pre-tax gains of about $2.3B on equity warrants and equity securities, a tenth of its $24.2B of pre-tax income, and stays in")
    if "2021" in years:
        t += ("; FY21 holds pre-tax gains of $14.7B on equity stakes and warrants ($11.8B of it Rivian) against $33.4B of net income, less than the income without them, so the "
              "mirror test is not met and, with no EPS figure without them published, it stays in")
    if "2025" in years:
        t += ("; FY25 holds pre-tax gains of $15.3B on equity stakes, warrants and convertible notes (primarily Anthropic), beside a $2.5B legal settlement and $2.7B of severance, against "
              "$77.7B of net income, and stays in")
    return t


def segments(p, names, anchor, cols, c, c0):
    """Each segment's net sales row under its own name, in the table that starts at `anchor`; the current (c) and prior (c0) columns."""
    ls, segs, tot = text(p)[1], [], 0
    k = [j for j in range(len(ls)) if ls[j] == names[0] and ls[j + 1].startswith("Net sales |")][-1]
    for name in names:
        j = next(j for j in range(k, len(ls)) if ls[j] == name)
        vals = [num(x) for x in ls[j + 1].split("|")[1:]]
        assert ls[j + 1].startswith("Net sales |") and len(vals) == cols, (p, name, ls[j + 1])
        CHECK.setdefault(p, []).append(ls[j + 1])
        segs.append([name, round(vals[c] / 1000, 4), pct1(vals[c0], vals[c])])
        tot += vals[c]
    return segs, tot


def vintage(f, why, business, cash_return, **extra):
    p, last, sid, doc, prev = D[f], SPAN[f], SID[f], f"FY{SPAN[f]} 10-K", V[-1]
    p, last, sid, doc, prev = D[f], SPAN[f], SID[f], f"FY{SPAN[f]} 10-K", V[-1]
    years3, c, c0 = [last - 2 + i for i in range(3)], -1, -2            # the tables run oldest first
    ls = text(p)[1]
    CHECK.setdefault(p, []).append(next(ln for ln in ls if re.fullmatch(r"Item 6\. \| (Reserved|\[Reserved\])", ln)))       # no five-year table
    eps, er = row(p, LAB["eps"], anchor=S14, n=3)
    sh, shr = row(p, "Diluted", anchor=S14, after=r"^Weighted[- ]average shares", n=3)
    fcf, fr = row(p, "Free cash flow", anchor=r"^Free Cash Flow$", n=2)
    quote(p, "Free cash flow is cash flow from operations reduced by “Purchases of property and equipment, net of proceeds from sales and incentives.”")
    i0 = next(k for k in range(len(ls)) if ls[k] == "CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cf = " ".join(ls[i0:i0 + 60])
    assert "FINANCING ACTIVITIES" in cf.upper() and "END OF PERIOD" in cf.upper() and "dividend" not in cf.lower(), f        # no dividend paid
    get = lambda k: row(p, LAB[k], anchor=S14, n=3)
    (srev, s1), (sco, s2), (soi, s3), (spt, s4), (stx, s5) = (get(k) for k in ("rev", "cos", "oi", "pti", "tax"))
    rev = srev
    h3 = " | ".join(map(str, years3))
    assert h3 in ls, (f, h3)
    CHECK[p].append(h3)
    loss = spt[c] < 0
    assert loss == (last == 2022) and (loss or stx[c] < 0)
    ct = c0 if loss else c          # a pre-tax loss has no tax rate of its own: the prior year's stands
    new = {str(y): (eps[j], round(rev[j] / 1000, 6), sh[j]) for j, y in enumerate(years3)}
    out, kept = {}, {}
    k20 = lambda x: 20 if SOURCES.get(x, {}).get("published", START) < SPLIT <= SOURCES[sid]["published"] else 1         # a figure first published before the split
    for j, (k, ks) in enumerate(YKEYS):        # the ten fiscal years to the latest one; those the table no longer reaches keep the earlier vintage's figure
        old = {y: x for y, x in prev[k].items() if y not in new and int(y) > last - 10}
        for y in set(prev[k]) & set(new):
            z = k20(prev[ks][y])         # restated only for the split, to the rounding of the figures
            want = {"eps_normalized": prev[k][y] / z, "revenue_usd_b": prev[k][y], "diluted_shares_m": prev[k][y] * z}[k]
            assert abs(want - new[y][j]) <= ({"eps_normalized": .0051, "revenue_usd_b": 0, "diluted_shares_m": 10}[k] if z > 1 else 0), (f, k, y, "a restated year: decide its encoding")
        out[k] = dict(sorted({**old, **{y: x[j] for y, x in new.items()}}.items()))
        out[ks] = {y: sid if y in new else prev[ks][y] for y in out[k]}
        kept.update({y: prev[ks][y] for y in old})
    assert len(out["revenue_usd_b"]) == 10, f
    lost = [y for y, x in out["eps_normalized"].items() if x <= 0] + [y for y in prev["eps_excluded"] if int(y) > last - 10]
    excl = {y: FY22_LATEST if y == "2022" == str(last) else NOTES[y] + (OLD if last >= 2022 and int(y) < 2022 else "") for y in sorted(set(lost))}
    assert list(excl) == {2021: ["2012", "2014"], 2022: ["2014", "2022"], 2023: ["2014", "2022"]}.get(last, ["2022"]), (f, excl)
    for y in excl:
        out["eps_normalized"].pop(y, None)
        out["eps_sources"].pop(y, None)
    SRCALL = {**BASE["sources"], **SOURCES}
    by = {}
    for y, x in sorted(kept.items()):
        by.setdefault(x, []).append(y)
    span = f"{doc} for {last - 2}-{last}" + "".join(
        f", {SRCALL[x]['title'].replace('Amazon.com ', '')} for {ys[0]}" + (f"-{ys[-1]}" if len(ys) > 1 else "") for x, ys in reversed(by.items()))
    segs, tot = segments(p, ["North America", "International", "AWS"], None, 3, c, c0)
    assert tot == rev[c], (f, tot)
    fl = f"FY{last % 100:02d}"
    assert "cyclical" not in text(p)[0].lower(), f       # the 10-K does not call the business cyclical: DURABLE (the MU rule)
    st, sr = row(p, r"Physical stores \(2\)", anchor=r"^Online stores \(1\)", n=3)            # the company's own shops, beside the online ones
    v = {"published": SOURCES[sid]["published"], "sources": [sid, *reversed(by)], "fy_label": fl,
         "company": "Amazon.com, Inc.",
         "exchange": "Nasdaq", "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": out["eps_normalized"], "eps_sources": out["eps_sources"], "eps_excluded": excl,
         "eps_first_excluded": {y: x for y, x in prev["eps_first_excluded"].items() if str(int(y) + 1) in out["eps_normalized"]}, "eps_rows": [er],
         "revenue_usd_b": out["revenue_usd_b"], "revenue_sources": out["revenue_sources"],
         "diluted_shares_m": out["diluted_shares_m"], "shares_sources": out["shares_sources"], "pe_window_start": "2004-01-01",
         "normalization": norm(span, out["eps_normalized"]), "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(soi[c] / srev[c] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"{fl} operating income {usd_m(soi[c])} / net sales {usd_m(srev[c])} ({doc})",
         "prev_fy_pretax_margin": round(spt[c] / srev[c] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"{fl} income before income taxes {usd_m(spt[c])} / net sales {usd_m(srev[c])} ({doc})",
         "prev_fy_gross_margin": round((srev[c] - sco[c]) / srev[c] * 100 + 0.0, 2), "prev_fy_sales_growth": pct1(rev[c0], rev[c]),
         "tax_rate": round(abs(stx[ct]) / spt[ct], 3),
         "tax_note": f"FY{(last - loss) % 100:02d} provision for income taxes {usd_m(abs(stx[ct]))} / pre-tax {usd_m(spt[ct])} ({doc})" + (f"; {fl} has a pre-tax loss, so no rate of its own" if loss else ""),
         "fcf_b": round(fcf[c] / 1000, 4), "fcf_label": fl,
         "fcf_note": "operating cash flow less purchases of property and equipment, net of proceeds from " + "sales and incentives, the company's definition",
         "dividend_annual": 0.0, "dividend_note": f"none: the {doc}'s cash flow statements show none paid ('{NEVER}', the FY2017 10-K)",
         "business_line": business, "groups": segs, "groups_basis": f"{fl} net sales by segment ({doc}), growth on the year before",
         "cash_return_text": cash_return + f" ({doc}); no dividend", "published_note": doc, "rows": [h3, er, shr, fr, s1, s2, s3, s4, s5, sr],
         "stores_note": f"its own physical stores brought {usd_m(st[c])} of {fl}'s {usd_m(srev[c])} net sales", **extra}
    V.append(v)


NEVER = "We have never declared or paid cash dividends on our common stock."
EARTH = "We seek to be Earth’s most customer-centric company."
SETS3 = ("In each of our segments, we serve our primary customer sets, consisting of consumers, sellers, developers, enterprises, content creators, advertisers, and employees.")
RIV = "Our businesses are rapidly evolving and intensely competitive, and we have many competitors "
GEO = ("across geographies, including cross-border competition, and in different industries, including physical, e-commerce, and omnichannel retail, e-commerce services, "
       "web and infrastructure computing services, electronic devices, digital content, advertising, grocery, {}and transportation and logistics services.")
AWS = lambda y: ("We serve developers and enterprises of all sizes, including start-ups, government agencies, and academic institutions, through AWS, which offers a broad set of "
                 f"on-demand technology services, including compute, storage, database, analytics, {'artificial intelligence and' if y == 2025 else 'and'} machine learning, and other services.")
MAR22 = "In March 2022, the Board of Directors authorized a program to repurchase up to $10.0 billion of our common stock, with no fixed expiration"
REPL = ", which replaced the previous $5.0 billion stock repurchase authorization, approved by the Board of Directors in February 2016."
LEFT = "As of December 31, {}, we have $6.1 billion remaining under the repurchase program."
CASH = {2021: ["In February 2016, the Board of Directors authorized a program to repurchase up to $5.0 billion of our common stock, with no fixed expiration.",
               "There were no repurchases of common stock in 2019, 2020, or 2021.",
               "During the period from January 1, 2022 through February 2, 2022, we repurchased 0.5 million shares of our common stock for $1.3 billion."],
        2022: [MAR22 + REPL, "We repurchased 46.2 million shares of our common stock for $6.0 billion in 2022 under these programs.", LEFT.format(2022)],
        2023: [MAR22 + REPL, "There were no repurchases of common stock in 2021 or 2023.", LEFT.format(2023)],
        2024: [MAR22 + ".", "There were no repurchases of common stock in 2023 or 2024.", LEFT.format(2024)],
        2025: [MAR22 + ".", "There were no repurchases of our common stock in 2023, 2024, or 2025.", LEFT.format(2025)]}
VIDEO = "Includes annual and monthly fees associated with Amazon Prime memberships, as well as digital video, audiobook, digital music, e-book, and other non-AWS subscription services."
# what each 10-K says of energy, artificial intelligence and electric vehicles, and in what role
ENERGY = {2021: ("names energy only among the rules it must follow", "energy consumption, environmental regulation"),
          2022: ("names energy only as a cost", "increased transportation and utility costs"),
          2023: ("names energy only as an outside cost that moves its customers' demand", "changes in fuel, utility, and food costs, interest rates, and economic outlook may impact customer demand"),
          2024: ("names energy only as something it buys", "long-term agreements to acquire and license digital media content, procure energy, and license software"),
          2025: ("names energy only as something it buys", "We enter into energy contracts to secure electricity supply for our existing and future operations, some of which extend 20 years.")}
AI1 = "the practical applications of artificial intelligence and machine learning, will continue to improve users’ experience on the {}nternet"
AI2 = "practical applications of artificial intelligence and machine learning"
AI3 = "tools and services relating to artificial intelligence"
AI4 = "The internet and other technologies including artificial intelligence facilitate competitive entry and comparison shopping"
EVQ = "our commercial arrangement for the purchase of electric vehicles"
FEES = ("For certain payment methods, including credit and debit cards, we pay interchange and other fees, which may increase over time and raise our operating costs and "
        "lower profitability.")
ENTRY = {y: f"The {'I' if y < 2023 else 'i'}nternet facilitates competitive entry and comparison shopping, which enhances the ability of new, smaller, or lesser known businesses to compete against us."
         for y in range(2021, 2025)}
ENTRY[2025] = AI4 + ", which enhances the ability of new, smaller, or lesser-known businesses to compete against us."


def ai_note(p, y):
    """GENAI on the 10-K's own words: which side the company says it is on, and what it says AI does to competition."""
    t = f"it names no online shop, cloud service or other product of its own that artificial intelligence replaces: it names the technology as one it invests in and sells ('{quote(p, AI1.format('I' if y < 2023 else 'i'))}')"
    assert "generative" not in text(p)[0].lower()
    x = "new and enhanced technologies, including search, web and infrastructure computing services, "
    if y < 2023:
        quote(p, x + "digital content, and electronic devices continue to increase our competition.")
        return t + ", and its list of technologies that increase competition does not name it"
    quote(p, x + AI2)
    t += f", and among the technologies that 'continue to increase our competition' ('{AI2}')"
    if y >= 2024:
        t += f", its competitors including companies that sell '{quote(p, AI3)}'"
    if y == 2025:
        t += f"; it adds that '{quote(p, AI4)}', a matter of who competes, not of what it sells"
    return t


LINE = ("online and physical stores: own sales of consumer goods and other sellers' sales, subscriptions and advertising; web services for developers and enterprises")
for f in ACC:
    doc = f"FY{SPAN[f]} 10-K"
    p, y = D[f], SPAN[f]
    low = text(p)[0].lower()
    why = " ".join(one(p, s) for s in (EARTH, SETS3, RIV + GEO.format("healthcare, communications, " if y >= 2024 else ""), ENTRY[y])) + f" ({doc})"
    for w in ("coal", "crude", "natural gas"):         # the ENERGY_TRANSITION reading: no reserves, no refining
        assert not re.search(rf"\b{w}\b", low), (f, w)
    for w in ("electric van", "electric delivery", "battery-electric", "internal combustion", "gas station", "fuel station", "auto parts"):
        assert w not in low, (f, w)
    for w in ("bitcoin", "cryptocurrenc", "crypto ", "blockchain", "digital currenc", "virtual currenc", "decentralized"):
        assert w not in low, (f, w)
    # the live themes in the 10-K's own words: the company sells the service, runs the shop or buys the good that each theme names
    assert ("electric vehicle" in low) == (y <= 2024) and "rivian" in low, f
    extra = {"ev_note": (f"it names electric vehicles only as a good the company buys and a maker it holds a stake in ('{quote(p, EVQ)}', in its note on its investment in Rivian)" if y <= 2024 else
                         f"it names no electric vehicle, only a stake in a maker of them ('{quote(p, 'our equity investment in Rivian')}')") + ", and no auto parts business and no fuel retail",
             "crypto_quote": quote(p, FEES),
             "energy_note": f"the filing {ENERGY[y][0]} ('{quote(p, ENERGY[y][1])}'), and names no reserves or refining it owns",
             "genai_note": ai_note(p, y)}
    if y >= 2022:         # the 10-Ks in force from 2023-08-08, when GLP1 goes live
        for w in ("glp-1", "glp1", "semaglutide", "obesity", "weight loss", "weight-loss", "snack", "beverage"):
            assert w not in low, (f, w)
        extra["glp1_note"] = "it names no obesity drug, and no snack, beverage or medical device the company makes"
    vintage(f, why, LINE, " ".join(one(p, s) for s in CASH[y]), cloud_quote=quote(p, AWS(y)), cloud_doc=doc,
            ecommerce_quote=quote(p, "We serve consumers through our online and physical stores and focus on selection, price, and convenience."),
            streaming_quote=quote(p, VIDEO), **extra)
assert [v["published"] for v in V[1:]] == ["2022-02-04", "2023-02-03", "2024-02-02", "2025-02-07", "2026-02-06"]

# ── one-off tests, each year on its own 10-K: the listed items, before tax, against the year's net income without them ──
TESTS, LOSS = {}, {}
GAINS = {"mkt": r"Marketable equity securities valuation gains \(losses\)(?:, net)?", "war": r"Equity warrant valuation gains \(losses\)(?:, net)?",
         "adj": "Upward adjustments relating to equity investments in private companies",
         "afs": r"Reclassification adjustments for gains \(losses\) on available-for-sale debt securities, net"}
CHARGES = {"F2025": [(2500.0, "charges of $2.5 billion we recorded in Q3 2025 related to the settlement of a lawsuit with the FTC"),
                     (2700.0, "For the year ended December 31, 2025, we recorded approximately $2.7 billion of estimated severance costs primarily related to planned role eliminations")],
           "F2022": [(720.0, "For the year ended December 31, 2022, we recorded approximately $720 million, of which $640 million was recorded in the fourth quarter, of estimated severance costs")]}
for f in ACC:
    p, y = D[f], SPAN[f]
    ni, ln = row(p, LAB["ni"], anchor=S14, n=3)
    got = {k: row(p, lab, n=3) for k, lab in GAINS.items() if k != "afs" or y == 2025}
    items = round(sum(v[0][-1] for v in got.values()), 1)
    ch = [(x, quote(p, q)) for x, q in CHARGES.get(f, [])]
    if y == 2022:
        assert ni[-1] == -2722 and items == -15926
        LOSS = {"net_income_m": ni[-1], "eps_gaap": -0.27, "pretax_valuation_losses_m": -items, "severance_m": ch[0][0], "rows": [ln, *(v[1] for v in got.values()), ch[0][1]],
                "reading": "a loss; the filings print the valuation losses before tax, for the year and by quarter, and no full-year net income or EPS without them, in the Q4 2022 release, "
                           "this 10-K or the later ones to the FY2025 10-K: excluded as a loss with no published figure without its one-offs, and none derived"}
        continue
    rest = ni[-1] - items
    assert abs(items) < rest, f          # neither the AAPL FY2002 test nor its mirror is met, the items counted before tax
    TESTS[str(y)] = {"net_income_m": ni[-1], "pretax_gains_m": items, "pretax_charges_m": round(sum(x for x, _ in ch), 1), "net_income_without_the_gains_m": rest,
                     "rows": [ln, *(v[1] for v in got.values()), *(q for _, q in ch)],
                     "reading": "the listed gains and losses on equity stakes, warrants and convertible notes are smaller than the year's income without them (taken before tax, so overstated), and "
                                "no filing publishes an EPS figure without them: neither the AAPL FY2002 test nor its mirror is met and the year stays at GAAP"}
for qq in ("Q4 2022", "Q4 2023"):          # the releases that print FY2022: no adjusted full-year figure
    assert not re.search(r"(?i)net (?:income|loss) excluding|non-GAAP net|adjusted (?:net|EPS|diluted)", text(R[qq])[0]), qq
for f in ("F2022", "F2023", "F2024", "F2025"):
    assert not re.search(r"(?i)net (?:income|loss)(?: \(loss\))? excluding|adjusted (?:net income|EPS|diluted)", text(D[f])[0]), f

# ── the split ──
SQ = "Trading is expected to begin on a split-adjusted basis on June 6, 2022."
SPLITS = [{"published": SOURCES["AMZ119"]["published"], "source": "AMZ119", "effective": SPLIT, "ratio": 20, "label": "20-for-1", "quote": quote(SPLIT_DOC, SQ),
           "note": "'" + quote(SPLIT_DOC, "The Amendment became effective upon its filing with the Secretary of State of the State of Delaware on May 27, 2022.") + "' The Board approved the split on March 9, "
                   "2022 (the 8-K of that day, subject to the shareholders' vote of May 25). Effective here on the price data's split date, the first split-adjusted trading day; a per-share figure "
                   "published before it is divided by 20 and a share count multiplied by 20, each by its own filing's date"}]
_ev = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}
assert _ev[SPLIT] == 20 and max(_ev) == SPLIT

FACTS = {}
for k, x in BASE.items():
    FACTS[k] = {**x, **SOURCES} if k == "sources" else x + SPLITS if k == "splits" else x + V[1:] if k == "history_vintages" else \
        x + PRINTS if k == "prints" else x + GUIDES if k == "guides" else x
FACTS["fy2022_loss_test"] = LOSS
FACTS["one_off_tests_fy2021_2025"] = TESTS
FACTS["_doc_2022"] = ("The facts published from 2022-01-01 to 2026-12-18 are appended by retro/generators/amzn/gen_amzn_2022.py; every fact before them is "
                      "asserted unchanged.")
for k in ("sources", "price_check_usd"):
    assert {y: FACTS[k][y] for y in BASE0[k]} == BASE0[k]
for k in ("history_vintages", "prints", "guides", "splits"):
    assert FACTS[k][:len(BASE0[k])] == BASE0[k]
out = A.out or FACTS_PATH
new = dump(FACTS)
if A.check:
    same = open(out, encoding="utf-8").read() == new
    print("the sheet on disk", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(out, "w", encoding="utf-8") as fh:
    fh.write(new)
ck = A.checklist or os.path.join(SP, "checklist_amzn_2022.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V) - 1} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(SOURCES)} sources; "
      f"{sum(len(set(v)) for v in CHECK.values())} checklist strings -> {ck}")
