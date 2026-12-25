#!/usr/bin/env python3
"""
Extend retro/facts/EBAY.json with the facts of 2018-2021, from eBay Inc.'s own filings (CIK 1065088).

    python3 retro/tools/edgar.py index 1065088 DIR
    python3 retro/tools/edgar.py fetch 1065088 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/ebay/gen_ebay_2018.py DIR            # appends to retro/facts/EBAY.json, writes DIR/checklist_ebay_2018.json
    python3 -I retro/generators/ebay/gen_ebay_2018.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_ebay_2018.json

The 2008-2017 sheet (gen_ebay.py, gen_ebay_2010.py, gen_ebay_2014.py) is taken out of the committed sheet and must have its original bytes
(BASE_SHA); every new fact is appended after it. The readers are gen_ebay.py's own. Growth rates, margins, sums and tests are computed here,
never typed. Run with python3 -I: the filings are untrusted input and are only read as text.

Layouts handled here: every figure is in $ millions (stored in the '_k' fields times 1,000); the Q4 FY17 release guides on the revenue standard of
2018 and gives 2017 on it in its exhibit A, so the guided growth is read against that; the outlook is a table alone from the Q3 FY20 release; three
8-Ks give past quarters again without a business that is leaving (one statement for each quarter, 'eBay' the third column), and the years are their sums.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gen_ebay.py"), encoding="utf-8") as _fh:
    exec(compile(_fh.read().split("# ── sources ──")[0], "gen_ebay.py", "exec"))       # its readers only; sets OUT, DIR, CHECK, CHECKLIST, EDGAR

BASE_CUT = "2017-12-31"
BASE_SHA = "1b671fe0f39a74fd3c29b36e55073f9835d6f7101df9a06cc7519328b6e15a2b"
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
S = json.loads(COMMITTED)
old = lambda x: x["published"] <= BASE_CUT
S["sources"] = {k: v for k, v in S["sources"].items() if old(v)}
for k in ("history_vintages", "prints", "guides", "notices", "notice_ends", "distributions", "print_recasts"):
    S[k] = [x for x in S[k] if old(x)]
S["one_off_tests"] = {y: t for y, t in S["one_off_tests"].items() if int(y[:4]) <= 2016}
S["printed_prices"] = {k: t for k, t in S["printed_prices"].items() if t["filed"] <= BASE_CUT}
assert hashlib.sha256((json.dumps(S, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a fact of 2008-2017 differs from the sheet gen_ebay_2014.py wrote"

# ── sources, in the order they were published ─────────────────────────────────────────────────────────────────────────────────────────
TENK = {2017: ("0001065088-18-000009", "2018-02-05", "2018-02-05 08:57"), 2018: ("0001065088-19-000006", "2019-01-31", "2019-01-30 17:31"),
        2019: ("0001065088-20-000006", "2020-02-03", "2020-01-31 16:53"), 2020: ("0001065088-21-000006", "2021-02-05", "2021-02-04 16:15")}
REL = {"Q4 FY17": ("0001065088-18-000004", "2018-02-01", "2018-01-31 17:21"), "Q1 FY18": ("0001065088-18-000017", "2018-04-26", "2018-04-25 16:20"),
       "Q2 FY18": ("0001065088-18-000030", "2018-07-19", "2018-07-18 16:19"), "Q3 FY18": ("0001065088-18-000042", "2018-10-31", "2018-10-30 17:18"),
       "Q4 FY18": ("0001065088-19-000003", "2019-01-30", "2019-01-29 16:22"), "Q1 FY19": ("0001065088-19-000017", "2019-04-24", "2019-04-23 16:19"),
       "Q2 FY19": ("0001065088-19-000033", "2019-07-18", "2019-07-17 16:16"), "Q3 FY19": ("0001065088-19-000041", "2019-10-24", "2019-10-23 16:17"),
       "Q4 FY19": ("0001065088-20-000003", "2020-01-29", "2020-01-28 16:16"), "Q1 FY20": ("0001065088-20-000015", "2020-04-30", "2020-04-29 16:23"),
       "Q2 FY20": ("0001065088-20-000027", "2020-07-29", "2020-07-28 16:19"), "Q3 FY20": ("0001065088-20-000035", "2020-10-29", "2020-10-28 16:07"),
       "Q4 FY20": ("0001065088-21-000004", "2021-02-04", "2021-02-03 16:08"), "Q1 FY21": ("0001065088-21-000009", "2021-04-29", "2021-04-28 16:08"),
       "Q2 FY21": ("0001065088-21-000027", "2021-08-12", "2021-08-11 16:07"), "Q3 FY21": ("0001065088-21-000037", "2021-10-28", "2021-10-27 16:11")}
OTHER = {
    "review": ("0001065088-19-000012", "EX-99.1*.rows.txt", "2019-03-01", "2019-03-01 08:04", "eBay press release of March 1, 2019: an operating review and a strategic review of the portfolio (8-K exhibit 99.1)"),
    "stub_deal": ("0001193125-19-300004", "8-K__*.rows.txt", "2019-11-26", "2019-11-25 17:04", "eBay 8-K of November 25, 2019: the agreement to sell StubHub (item 1.01)"),
    "guide_feb": ("0001065088-20-000009", "EX-99.2*.rows.txt", "2020-02-14", "2020-02-13 17:26", "eBay guidance update of February 13, 2020: 2020 without StubHub (8-K exhibit 99.2)"),
    "stub_done": ("0001065088-20-000010", "8-K__*.rows.txt", "2020-02-14", "2020-02-13 17:27", "eBay 8-K of February 13, 2020: the sale of StubHub completed (item 2.01)"),
    "recast_apr": ("0001065088-20-000013", "EX-99.1*.rows.txt", "2020-04-09", "2020-04-08 16:32", "eBay statements of the eight quarters of 2018 and 2019 without StubHub (8-K of April 8, 2020, exhibit 99.1)"),
    "guide_jun": ("0001065088-20-000024", "EX-99.1*.rows.txt", "2020-06-04", "2020-06-04 09:02", "eBay press release of June 4, 2020: the second-quarter ranges raised (8-K exhibit 99.1)"),
    "class_deal": ("0001552781-20-000426", "8-K__*.rows.txt", "2020-07-21", "2020-07-21 08:14", "eBay 8-K of July 21, 2020: the agreement to transfer Classifieds to Adevinta (item 7.01)"),
    "recast_oct": ("0001065088-20-000032", "EX-99.1*.rows.txt", "2020-10-02", "2020-10-01 16:33", "eBay statements of the six quarters to June 30, 2020 without StubHub and Classifieds (8-K of October 1, 2020, exhibit 99.1)"),
    "korea_deal": ("0001552781-21-000547", "8-K__*.rows.txt", "2021-06-24", "2021-06-24 06:01", "eBay 8-K of June 24, 2021: the agreement to sell 80.01% of eBay Korea (item 1.01)"),
    "class_done": ("0001552781-21-000551", "8-K__*.rows.txt", "2021-06-25", "2021-06-25 06:00", "eBay 8-K of June 25, 2021: the transfer of Classifieds to Adevinta completed (item 2.01)"),
    "recast_jul": ("0001065088-21-000021", "EX-99.1*.rows.txt", "2021-07-14", "2021-07-13 16:05", "eBay statements of the nine quarters to March 31, 2021 without eBay Korea (8-K of July 13, 2021, exhibit 99.1)"),
    "adev_deal": ("0001552781-21-000586", "8-K__*.rows.txt", "2021-07-14", "2021-07-14 07:55", "eBay 8-K of July 14, 2021: the agreement to sell a part of the Adevinta shares (item 1.01)"),
    "korea_done": ("0001552781-21-000815", "8-K__*.rows.txt", "2021-11-15", "2021-11-15 08:00", "eBay 8-K of November 15, 2021: the sale of 80.01% of eBay Korea completed (items 7.01 and 8.01)"),
    "adev_done": ("0001552781-21-000821", "8-K__*.rows.txt", "2021-11-19", "2021-11-18 16:19", "eBay 8-K of November 18, 2021: the sale of a part of the Adevinta shares completed (item 8.01)"),
    "gmv_dec": ("0001065088-21-000043", "EX-99.1*.rows.txt", "2021-12-16", "2021-12-15 16:59", "eBay press release of December 15, 2021: merchandise volume redefined, with past quarters (8-K exhibit 99.1)"),
}


def filed(at, pub):
    day, hm = at.split(" ")
    if hm >= "16:00":
        assert day < pub
        return f"accepted {at} ET (after the close); public before the open of {pub}"
    assert day == pub
    return f"accepted {at} ET ({'before the open' if hm < '09:30' else 'during the session'})"


with open(os.path.join(DIR, "allrows.json"), encoding="utf-8") as fh:
    IDX = {r[3]: r for r in json.load(fh)}
ALL = [(pub, at, acc, "K", fy) for fy, (acc, pub, at) in TENK.items()] + [(pub, at, acc, "R", q) for q, (acc, pub, at) in REL.items()] \
    + [(pub, at, acc, "N", k) for k, (acc, pat, pub, at, t) in OTHER.items()]
ID, P = {}, {}
for n, (pub, at, acc, kind, key) in enumerate(sorted(ALL), 78):
    u = IDX[acc][1]
    assert u[14:16] == at[14:16] and (int(u[11:13]) - int(at[11:13])) % 24 in (4, 5), (acc, u, at)
    sid = ID[key] = f"EB{n}"
    assert sid not in S["sources"]
    if kind == "K":
        P[key], extra = doc(acc, "tenk", "10-K__*.rows.txt"), dict(title=f"eBay Inc. 10-K for fiscal {key}")
    elif kind == "R":
        P[key] = doc(acc, "eightk", "EX-99.1*.rows.txt")
        extra = dict(title=f"eBay {key} earnings release (8-K exhibit 99.1)", supports=f"the {key} statement of income, balance sheet, operating data and guidance")
    else:
        P[key], extra = doc(acc, "eightk", OTHER[key][1]), dict(title=OTHER[key][4])
    S["sources"][sid] = dict(published=pub, filed=filed(at, pub), **extra, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
U = 1000                                    # every table here is in $ millions


def cells(ln):
    """A row's figures with the columns kept: None for N/A."""
    out = []
    for c in ln.split(" | ")[1:]:
        c = c.strip()
        try:
            out.append(None if c == "N/A" else num(c))
        except ValueError:
            pass
    return out


r1 = lambda x: round(x + 0.0, 1) or 0.0        # no "-0.0"
yoy = lambda v: f" ({pct(v[1], v[0]):+.0f}%)"

# ── the five-year tables of the fiscal 2017 to 2020 10-Ks (continuing operations, from the first of them on) ────────────────────────────────
FIVE = {}
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    h = next(k for k, ln in enumerate(L) if ln.startswith("Consolidated Statement of Income Data"))
    ys = [int(re.sub(r"\D*\(.*", "", c)) for c in L[h - 2].split(" | ")]
    assert ys == list(range(fy, fy - 5, -1)) and "In millions" in L[h - 1], (fy, ys)
    note(p, L[h - 2])
    g = {k: row(p, lab, 5, h, h + 9)[1] for k, lab in (("rev", "Net revenues"), ("gp", "Gross profit"), ("op", "Income from operations"),
         ("pre", "Income from continuing operations before income taxes"), ("net", "Income (loss) from continuing operations"))}
    e = row(p, "Diluted", 5, h, h + 11)
    sh = row(p, "Diluted", 5, L.index(e[0], h) + 1, h + 15)[1]
    FIVE[fy] = {y: dict({k: v[j] * U for k, v in g.items()}, eps=e[1][j], shares_k=sh[j] * U) for j, y in enumerate(ys)}
    for y, d in FIVE[fy].items():
        assert abs(d["net"] / d["shares_k"] - d["eps"]) < 0.0072, (fy, y)
V0 = S["history_vintages"][-1]
for y in range(2013, 2017):                 # the fiscal 2017 10-K repeats the years of the sheet before it
    d = FIVE[2017][y]
    assert abs(d["rev"] / 1e6 - V0["revenue_usd_b"][str(y)]) < 1e-9 and d["shares_k"] / 1000 == V0["diluted_shares_m"][str(y)], y
    assert d["eps"] == V0["eps_normalized"].get(str(y), d["eps"]), y
for y in (2016, 2017, 2018):                # fiscal 2018 and 2019 are on one basis: the revenue standard of 2018 from 2016 on, StubHub and Classifieds in
    assert FIVE[2018][y] == FIVE[2019][y], y
assert FIVE[2018][2015] == FIVE[2017][2015] and FIVE[2018][2016]["rev"] > FIVE[2017][2016]["rev"]

# ── the statements by quarter without a business that is leaving, and their sums by year ──────────────────────────────────────────────────────
QE = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
ST = {"rev": ("Net revenues",), "cost": ("Cost of net revenues",), "gp": ("Gross profit",), "ms": ("Sales and marketing",), "pd": ("Product development",),
      "ga": ("General and administrative",), "loss": ("Provision for transaction losses",), "amort": ("Amortization of acquired intangible assets",),
      "tot": ("Total operating expenses",), "op": ("Income from operations",), "pre": ("Income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes"),
      "tax": ("Income tax benefit (provision)", "Income tax provision", "Income tax (provision) benefit", "Provision for income taxes"),
      "net": ("Income from continuing operations", "Income (loss) from continuing operations", "Net income")}


def check(g, tol=2100.0):
    g["opex"] = g["ms"] + g["pd"] + g["ga"] + g["loss"]
    assert abs(g["rev"] - g["cost"] - g["gp"]) <= tol and abs(g["gp"] - g["tot"] - g["op"]) <= tol and abs(g["opex"] + g["amort"] - g["tot"]) <= tol, g
    assert abs(g["pre"] + g["tax"] - g["net"]) <= tol, g
    return g


def again(key, y, n):
    """The 'eBay' column of one quarter's statement of income, and its diluted EPS from continuing operations."""
    p, L = P[key], lines(P[key])
    head = f"Three Months Ended {QE[n]}, {y}"
    k = next(k for k, ln in enumerate(L) if ln.strip() == head and any(x.startswith("Net revenues") for x in L[k:k + 6]))
    note(p, L[k])
    cap = next(x for x in L[k:k + 5] if x.startswith("Previously Reported"))
    assert cap.split(" | ")[2].strip() == "eBay" and "Discontinued Operations" in cap, (key, head, cap)
    g = {}
    for kk, labs in ST.items():
        v = row(p, labs, 3, k, k + 24)[1]
        g[kk] = v[2] * U
        assert abs(v[0] + v[1] - v[2]) <= 1.01, (key, head, kk, v)
    j = next(i for i in range(k, k + 40) if "per share - diluted" in L[i])
    e = cells(row(p, "Continuing operations", 3, j, j + 3)[0])
    s = row(p, "Diluted", 3, j, j + 8)[1]
    g["eps"], g["shares_k"] = e[1], s[1] * U
    assert abs(g["net"] / g["shares_k"] - g["eps"]) < 0.0075, (key, head, g["eps"])
    return check(g)


RC = {"recast_apr": {(y, n): again("recast_apr", y, n) for y in (2018, 2019) for n in (1, 2, 3, 4)},
      "recast_oct": {q: again("recast_oct", *q) for q in [(2019, 1), (2019, 2), (2019, 3), (2019, 4), (2020, 1), (2020, 2)]},
      "recast_jul": {q: again("recast_jul", *q) for q in [(2019, 1), (2019, 2), (2019, 3), (2019, 4), (2020, 1), (2020, 2), (2020, 3), (2020, 4), (2021, 1)]}}


def year(key, y, shares):
    q = [RC[key][(y, n)] for n in (1, 2, 3, 4)]
    g = {k: sum(x[k] for x in q) for k in ("rev", "gp", "op", "pre", "tax", "net")}
    return dict(g, shares_k=shares, eps=r2(g["net"] / shares))      # the year's diluted shares are those already printed: leaving a business does not change them


SUMS = {"recast_apr": {y: year("recast_apr", y, FIVE[2019][y]["shares_k"]) for y in (2018, 2019)}, "recast_oct": {2019: year("recast_oct", 2019, FIVE[2019][2019]["shares_k"])},
        "recast_jul": {y: year("recast_jul", y, FIVE[2020][y]["shares_k"]) for y in (2019, 2020)}}
for k in ("rev", "gp", "op", "pre", "net", "eps"):       # the fiscal 2020 10-K later prints the year the October 8-K sums to
    assert abs(SUMS["recast_oct"][2019][k] - FIVE[2020][2019][k]) < 1.01 * U * (k != "eps") + 0.001, k

# ── the one-off tests (the test and its mirror) on every one-off line of the releases' reconciliations, charges less benefits ──────────────────────
INV = ("Gains or losses on investments and sale of business", "(Gain) loss on investments and sale of business", "Gains or losses on investments", "(Gain) loss on investments")
LISTED = {"other significant items": ("Other significant gains, losses or charges",), "gains or losses on investments and the sale of a business": INV,
          "the change in value of a warrant": ("Change in fair market value of warrant",), "the effects of the US tax reform": ("Tax effects of US Tax Reform",),
          "the change in value of the Adevinta stake": ("Change in fair value of the equity investment in Adevinta", "Change in fair value of equity investment in Adevinta"),
          "the step-up of intangible assets": ("Tax effect of step-up of intangible assets basis",), "its foreign exchange effect": ("Foreign exchange effect of step-up of intangible assets basis",)}
S1 = S["one_off_tests"]


def listed(q, j):
    """Each listed one-off item of column j (0 the quarter, 2 the year) in a release's two reconciliation tables."""
    p, L = P[q], lines(P[q])
    h = max(k for k, ln in enumerate(L) if ln.startswith("Reconciliation of GAAP Operating Margin"))
    n = 2 if q[1] == "1" else 4
    it = {}
    for nm, labs in LISTED.items():
        ln = next((x for x in L[h:h + 42] if " | " in x and label(x) in labs), None)
        if ln:
            v = row(p, labs, n, h, h + 42)[1]
            it[nm] = v[j] * U
    return it


def tested(net, it):
    c = sum(it.values())                                # above zero: net charges; below: net benefits
    wo = net + c
    bad = (c > 0 and c > net and net < 0.5 * wo) or (c < 0 and -c > wo)
    return dict(items_k=it, net_items_k=c, net_income_k=net, net_income_without_k=wo, kept=not bad)


ONE = {}
for y in (2017, 2018, 2019, 2020):
    q = f"Q4 FY{y % 100}"
    ONE[y] = S1[str(y)] = dict(source=ID[q], published=REL[q][1], **tested(FIVE[y][y]["net"], {k: v for k, v in listed(q, 2).items() if v}))
    ONE[y]["verdict"] = ("left out: a loss after listed charges that exceed it" if y == 2017 else "kept: every listed one-off item, charges less benefits, before tax")
    assert ONE[y]["kept"] == (y != 2017), (y, ONE[y])
for tag, src, y, net in (("2018_without_stubhub", "recast_apr", 2018, SUMS["recast_apr"][2018]["net"]), ("2019_without_stubhub", "recast_apr", 2019, SUMS["recast_apr"][2019]["net"]),
                         ("2019_without_classifieds", "recast_oct", 2019, SUMS["recast_oct"][2019]["net"]), ("2018_fy2020_10k", 2020, 2018, FIVE[2020][2018]["net"]),
                         ("2019_without_korea", "recast_jul", 2019, SUMS["recast_jul"][2019]["net"]), ("2020_without_korea", "recast_jul", 2020, SUMS["recast_jul"][2020]["net"])):
    S1[tag] = dict(source=ID[src], published=S["sources"][ID[src]]["published"], **tested(net, ONE[y]["items_k"]), verdict="kept on the restated basis")
    assert S1[tag]["kept"], (tag, S1[tag])
TAX17 = ONE[2017]["items_k"]["the effects of the US tax reform"]
Q17 = quote(P["Q4 FY17"], "$3.1 billion tax charge attributable to the enactment of the Tax Cuts and Jobs Act")
c17 = ONE[2017]
out17 = lambda e, tail="": (f"FY2017 is left out: GAAP {E(e)} from continuing operations{tail}, a loss after listed one-off charges, less benefits, of {M(c17['net_items_k'])}, "
                           f"the tax charge of the Tax Cuts and Jobs Act ({M(TAX17)}) the largest (the one-off test)")

# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
BITS = V0["normalization"].split("; ")
KEPT09 = next(x for x in BITS if x.startswith("FY09 $1.83 holds"))
OUT11, OUT14, OUT16 = (next(x for x in BITS if x.startswith(f"FY{y} is left out")) for y in (2011, 2014, 2016))
OUT16B = OUT16.replace("$6.37 from continuing operations", "$6.17 from continuing operations without StubHub and Classifieds ($6.37 as first reported)").replace(
    "the $1,297.0M of income", f"the {M(FIVE[2020][2016]['net'] - 5988000)} of income")
assert OUT16B != OUT16 and FIVE[2020][2016]["net"] == 7056000 and FIVE[2020][2016]["eps"] == 6.17 and "$1,068.0M of income" in OUT16B
RIVALS = "We encounter vigorous competition in our business from numerous sources."
CYCLE = {fy: "Our operations and performance depend significantly on global and regional economic conditions." for fy in (2017, 2018, 2019)}
CYCLE[2020] = "macroeconomic conditions, such as the ongoing COVID-19 pandemic, may also contribute to fluctuations in revenues and margins"
THREE = "eBay Inc. is a global commerce leader, which includes our Marketplace, StubHub and Classifieds platforms."
BUSINESS = {2017: THREE, 2018: THREE, 2019: THREE, 2020: "eBay Inc. is a global commerce leader through our Marketplace platforms which connect millions of buyers and sellers in more than 190 markets around the world."}
BUY = {2017: "In January 2018, our board of directors authorized an additional $6.0 billion stock repurchase program, with no expiration from the date of authorization.",
       2018: "In January 2019, our Board authorized an additional $4.0 billion stock repurchase program, with no expiration from the date of authorization.",
       2019: "In January 2020, our Board authorized an additional $5.0 billion stock repurchase program, with no expiration from the date of authorization.",
       2020: "In February 2021, our Board authorized an additional $4.0 billion stock repurchase program, with no expiration from the date of authorization."}
DIVQ = {2017: (0.0, "To date, we have not paid cash dividends on our stock."),
        2018: (0.56, "In January 2019, our Board of Directors initiated a quarterly cash dividend of $0.14 per share of common stock to be paid on or about March 20, 2019 to shareholders of record as of March 1, 2019."),
        2019: (0.64, "In January 2020, we declared a quarterly cash dividend of $0.16 per share of common stock to be paid on March 20, 2020 to stockholders of record as of March 2, 2020."),
        2020: (0.72, "In February 2021, we declared a quarterly cash dividend of $0.18 per share of common stock to be paid on March 19, 2021 to stockholders of record as of March 1, 2021.")}
ONLINE = {2017: "find, buy, sell and pay for similar items through a variety of competing online, mobile and offline channels", 2018: "list, buy, sell and pay for similar items through a variety of competing online, mobile and offline channels",
          2019: "list, sell, buy, and pay for similar items through a variety of competing online, mobile and offline channels"}
ONLINE[2020] = ONLINE[2019]
ACCT = "accounting for implementation, set-up, and other upfront costs incurred in a cloud computing arrangement that is hosted by the vendor"
PAYS = {2019: "Since we began intermediating payments in 2018, we processed over $2.0 billion in payments for nearly 25,000 sellers through December 31, 2019.",
        2020: "eBay’s managed payments has continued to expand and scale globally following the expiration of the PayPal Operating Agreement in July 2020"}
PLACE = {2017: "online marketplaces, tickets (StubHub) and classifieds", 2020: "an online marketplace"}
PLACE[2018] = PLACE[2019] = PLACE[2017]
GM_TRIGGER = "Payment processing costs outgrow fees"
quote(P[2020], "primarily due to an increase in payment processing costs as we continue to transition customers to our payments platform and an increase in cost of goods sold related to our first-party inventory program in Korea")

pub2id = {v["published"]: v["sources"][0] for v in S["history_vintages"]}
pub2id["2005-02-28"], pub2id["2006-02-24"] = "EB7", "EB8"


def vintage(prev, table, sid, pub, fy, fy_note, company_words, norm, outs, excluded, groups, groups_basis, line, ident):
    """One vintage: each year from this filing's table if it gives it, else as in the vintage before it."""
    years = range(fy - 9, fy + 1)
    d, d0 = table[fy], table[fy - 1] if fy - 1 in table else None
    drop = {int(y) for y in excluded}
    assert drop <= set(years)
    val = lambda y, k0, k1, div: table[y][k1] / div if y in table else prev[k0][str(y)]
    when = lambda y, k0: pub if y in table else prev[k0][str(y)]
    pub2id[pub] = sid
    shp = {str(y): when(y, "shares_published") for y in years}
    epp = {str(y): pub if y in table else prev["eps_published"][str(y)] for y in years if y not in drop}
    ids = sorted({pub2id[x] for x in list(shp.values()) + list(epp.values())}, key=lambda s: -int(s[2:]))
    assert ids[0] == sid
    rev0 = d0["rev"] if d0 else prev["revenue_usd_b"][str(fy - 1)] * 1e6
    w = dict(published=pub, published_note=fy_note, fiscal_year="the calendar year", company="eBay Inc.", exchange="Nasdaq", fy_label=f"FY{fy % 100:02d}", business_line=line, sources=ids,
             eps_normalized={str(y): val(y, "eps_normalized", "eps", 1) for y in years if y not in drop}, eps_published=epp,
             revenue_usd_b={str(y): val(y, "revenue_usd_b", "rev", 1e6) for y in years}, diluted_shares_m={str(y): val(y, "diluted_shares_m", "shares_k", 1000) for y in years}, shares_published=shp,
             normalization="; ".join([norm] + outs), pe_window_start="1998-09-24",
             prev_fy_op_margin=r2(d["op"] / d["rev"] * 100), prev_fy_op_margin_note=f"{M(d['op'])} of {M(d['rev'])} ({ident})", prev_fy_op_margin_like=r2(d["op"] / d["rev"] * 100))
    ga = -sum(v for k, v in ONE[fy]["items_k"].items() if k in ("gains or losses on investments and the sale of a business", "the change in value of a warrant"))
    pre = d["pre"] - ga
    taxone = ONE[fy]["items_k"].get("the effects of the US tax reform", 0) + ONE[fy]["items_k"].get("the step-up of intangible assets", 0) * (fy != 2019) + ONE[fy]["items_k"].get("its foreign exchange effect", 0)
    tax = d["pre"] - d["net"] - taxone
    w.update(prev_fy_pretax_margin=r2(pre / d["rev"] * 100), prev_fy_pretax_margin_note=f"income before income taxes {M(d['pre'])} from continuing operations without {M(ga)} of net gains on investments, a warrant and the sale of a business",
             prev_fy_gross_margin=r2(d["gp"] / d["rev"] * 100), prev_fy_sales_growth=r1(pct(rev0, d["rev"])), tax_rate=round(tax / pre, 4),
             tax_note=f"provision {M(d['pre'] - d['net'])}" + (f" without {M(taxone)} of one-off tax charges, less benefits," if taxone > 0 else f" before {M(-taxone)} of one-off tax benefits" if taxone else "") + " over the same pre-tax income",
             groups=groups, groups_basis=groups_basis, **company_words, eps_excluded=excluded)
    return w


def words(fy):
    """The passages, cash flows and theme readings of one 10-K."""
    p, L = P[fy], lines(P[fy])
    t = text(p).lower()
    for x in ("cyclical", "streaming", "electric vehicle", "cryptocurrenc", "bitcoin", "blockchain"):
        assert x not in t, (fy, x)
    assert not re.search(r"\b(oil|coal|gas)\b", t) and ("cloud" in t) == (fy > 2017) and t.count("cloud") == t.count("cloud computing"), fy
    cf, cx, rp = row(p, "Net cash provided by continuing operating activities", 3)[1][0] * U, row(p, "Purchases of property and equipment", 3)[1][0] * U, -row(p, "Repurchases of common stock", 3)[1][0] * U
    dv = -row(p, "Payments for dividends", 3)[1][0] * U if fy >= 2019 else 0
    da, dq = DIVQ[fy]
    for q in (BUSINESS[fy], RIVALS, CYCLE[fy], BUY[fy], dq, ONLINE[fy]):
        quote(p, q)
    if fy in PAYS:
        quote(p, PAYS[fy])
    if fy > 2017:
        quote(p, ACCT)
    reads = dict(CLOUD=f"the FY{fy} 10-K does not use the word cloud" if fy == 2017 else f"the FY{fy} 10-K uses the word cloud in an accounting note alone ('{ACCT}')",
                 ECOMMERCE=f"eBay is itself an online marketplace (the FY{fy} 10-K: its users can '{ONLINE[fy]}')", STREAMING=f"the FY{fy} 10-K does not use the word streaming",
                 ENERGY_TRANSITION=f"the FY{fy} 10-K does not use the words oil, gas or coal")
    if fy >= 2018:
        reads["EV"] = f"the FY{fy} 10-K does not use the words electric vehicle"
    if fy >= 2019:
        reads["CRYPTO"] = f"the FY{fy} 10-K does not use the words cryptocurrency, bitcoin or blockchain; of payments it says '{PAYS[fy]}'"
    out = dict(fcf_label=f"FY{fy % 100:02d}", fcf_b=round((cf + cx) / 1e6, 4), fcf_note=f"cash from continuing operations {M(cf)} less purchases of property and equipment {M(-cx)}, FY{fy} 10-K",
               cash_return_text=f"FY{fy % 100:02d} stock repurchases {M(rp)}" + (f" and dividends {M(dv)}" if dv else "; no dividend paid in the year") + f"; '{dq}' (FY{fy} 10-K); '{BUY[fy]}'",
               dividend_annual=da, dividend_note=(f"none: '{dq}' (FY{fy} 10-K)" if not da else f"four times the quarterly rate: '{dq}' (FY{fy} 10-K)"), kind="DURABLE",
               why=f"the FY{fy} 10-K describes its trade so: '{BUSINESS[fy]}'; rivals: '{RIVALS}'; demand: '{CYCLE[fy]}'; the word cyclical is not in that 10-K", theme_reads=reads)
    if fy == 2020:
        out["gm_trigger"] = GM_TRIGGER
    return out


W = {fy: words(fy) for fy in TENK}
NB = "GAAP diluted EPS to the cent as printed, each year from the latest 10-K that reports it"
PP = "from continuing operations, without PayPal and the enterprise unit, from FY{a} on; as the earlier 10-Ks print them, with PayPal, for the years before"
EX11, EX14 = V0["eps_excluded"]["2011"], V0["eps_excluded"]["2014"]


def ex(t):
    """The excluded years with the figures of the filing in force (t: the table that gives 2016 and 2017 there)."""
    o = {"2011": EX11, "2014": EX14}
    o["2016"] = dict(gaap=t[2016]["eps"], reason="the one-off test", net_benefits_k=5988000.0, net_income_k=t[2016]["net"])
    o["2017"] = dict(gaap=t[2017]["eps"], reason="the one-off test", net_charges_k=c17["net_items_k"], net_income_k=t[2017]["net"])
    return o


def by_platform(p, fy):
    """Net revenues by platform from the notes' table by type (fiscal 2017 and 2018)."""
    L = lines(p)
    st = max(k for k, ln in enumerate(L) if ln.startswith("Net transaction revenues:") and len(cells(L[k + 1])) == 3)
    tot = {}
    for ln in L[st + 1:st + 14]:
        if label(ln) == "Total net revenues":
            note(p, ln)
            assert all(abs(sum(v[k] for v in tot.values()) - cells(ln)[k]) < 1 for k in (0, 1)), (fy, tot)
            break
        if label(ln) in ("Marketplace", "StubHub", "Classifieds", "StubHub, Corporate and other"):
            c, s = cells(ln), "Corporate and other" if "Corporate" in ln else label(ln)
            note(p, ln)
            tot[s] = [tot.get(s, [0, 0])[k] + c[k] for k in (0, 1)]
    return [[s, round(v[0] / 1000, 6), r1(pct(v[1], v[0]))] for s, v in tot.items() if s != "Corporate and other"]


STD = "2016 and 2017 on the revenue standard adopted in 2018, 2015 and earlier not"
VINT = {}
VINT[2017] = vintage(V0, FIVE[2017], ID[2017], TENK[2017][1], 2017, "FY2017 10-K", W[2017], f"{NB}: {PP.format(a=11)}", [KEPT09, OUT11, OUT14, OUT16, out17(-0.95)], ex(FIVE[2017]),
                     by_platform(P[2017], 2017), f"FY17 net revenues by platform ({ID[2017]})", PLACE[2017], "FY2017 10-K")
VINT[2018] = vintage(VINT[2017], FIVE[2018], ID[2018], TENK[2018][1], 2018, "FY2018 10-K", W[2018], f"{NB}: {PP.format(a=11)}; revenue of {STD}",
                     [KEPT09, OUT11, OUT14, OUT16, out17(-0.95)], ex(FIVE[2018]), by_platform(P[2018], 2018), f"FY18 net revenues by platform ({ID[2018]})", PLACE[2018], "FY2018 10-K")
p = P[2019]
g19 = [[s, r[0], r[1]] for s, r in (("Marketplace", row(p, "Total Marketplace", 3)[1]), ("StubHub", row(p, "Total StubHub", 3)[1]),
                                     ("Classifieds", row(p, "Classifieds", 3, next(k for k, ln in enumerate(lines(p)) if ln.startswith("Total StubHub")))[1]))]
el = row(p, "Elimination of inter-segment net revenue", 3, next(k for k, ln in enumerate(lines(p)) if ln.startswith("Total StubHub")))[1]
assert [sum(x[j] for x in g19) + el[j - 1] for j in (1, 2)] == [10800, 10746]
grp = lambda rows: [[s, round(a / 1000, 6), r1(pct(b, a))] for s, a, b in rows]
VINT[2019] = vintage(VINT[2018], FIVE[2019], ID[2019], TENK[2019][1], 2019, "FY2019 10-K", W[2019], f"{NB}: {PP.format(a=11)}; revenue of {STD}",
                     [OUT11, OUT14, OUT16, out17(-0.95)], ex(FIVE[2019]), grp(g19), f"FY19 net revenues by segment ({ID[2019]})", PLACE[2019], "FY2019 10-K")
SUMMED = "the year the sum of the 8-K's four quarters, its EPS that income over the year's printed diluted shares"
VINT["recast_apr"] = vintage(VINT[2019], SUMS["recast_apr"], ID["recast_apr"], OTHER["recast_apr"][2], 2019, "8-K of April 8, 2020 (2018 and 2019 without StubHub)", W[2019],
                             f"{NB}, FY18 and FY19 from the 8-K of April 8, 2020, without StubHub ({SUMMED}): {PP.format(a=11)}; revenue of {STD}", [OUT11, OUT14, OUT16, out17(-0.95)], ex(FIVE[2019]),
                             grp([x for x in g19 if x[0] != "StubHub"]), f"FY19 net revenues by segment without StubHub ({ID[2019]}, before eliminations)", "online marketplaces and classifieds; StubHub in discontinued operations", "sums of the 8-K of April 8, 2020")
t = SUMS["recast_oct"][2019]
VINT["recast_oct"] = vintage(VINT["recast_apr"], SUMS["recast_oct"], ID["recast_oct"], OTHER["recast_oct"][2], 2019, "8-K of October 1, 2020 (2019 without StubHub and Classifieds)", W[2019],
                             f"{NB}, FY19 from the 8-K of October 1, 2020, without StubHub and Classifieds ({SUMMED}), FY18 from the 8-K of April 8, 2020, without StubHub: {PP.format(a=11)}; revenue of {STD}",
                             [OUT11, OUT14, OUT16, out17(-0.95)], ex(FIVE[2019]), [["Marketplace", round(t["rev"] / 1e6, 6), None]], f"FY19 net revenues without StubHub and Classifieds ({ID['recast_oct']}, the sum of the four quarters)",
                             "an online marketplace; StubHub and Classifieds in discontinued operations", "sums of the 8-K of October 1, 2020")
VINT["recast_oct"]["prev_fy_sales_growth"] = VINT["recast_apr"]["prev_fy_sales_growth"]      # no filing yet gives fiscal 2018 without Classifieds: the last like-with-like rate stands (display)
N20 = "from continuing operations: FY16 on without StubHub and Classifieds, FY12, FY13 and FY15 with both, all without PayPal and the enterprise unit; revenue of 2016 on on the revenue standard adopted in 2018"
outs20 = [OUT11, OUT14, OUT16B, out17(-1.88, " without StubHub and Classifieds")]
VINT[2020] = vintage(VINT["recast_oct"], FIVE[2020], ID[2020], TENK[2020][1], 2020, "FY2020 10-K", W[2020], f"{NB}: {N20}", outs20, ex(FIVE[2020]),
                     grp([("Marketplace", FIVE[2020][2020]["rev"] / U, FIVE[2020][2019]["rev"] / U)]), f"FY20 net revenues, one segment ({ID[2020]})", PLACE[2020], "FY2020 10-K")
VINT["recast_jul"] = vintage(VINT[2020], SUMS["recast_jul"], ID["recast_jul"], OTHER["recast_jul"][2], 2020, "8-K of July 13, 2021 (2019 and 2020 without eBay Korea)", W[2020],
                             f"{NB}, FY19 and FY20 from the 8-K of July 13, 2021, without eBay Korea too ({SUMMED}): {N20}", outs20, ex(FIVE[2020]),
                             grp([("Marketplace", SUMS["recast_jul"][2020]["rev"] / U, SUMS["recast_jul"][2019]["rev"] / U)]), f"FY20 net revenues without eBay Korea ({ID['recast_jul']}, the sum of the four quarters)",
                             "an online marketplace; eBay Korea in discontinued operations", "sums of the 8-K of July 13, 2021")
S["history_vintages"] += sorted(VINT.values(), key=lambda v: v["published"])

# ── the quarterly prints and their guides ─────────────────────────────────────────────────────────────────────────────────────────────────
nextq = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[-2:]) + (q[1] == '4'):02d}"
NAME = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
SALES = {p["quarter"]: p["raw"]["sales_k"] for p in S["prints"]}
p = P["Q4 FY17"]
xa = next(k for k, ln in enumerate(lines(p)) if ln.startswith("Condensed Consolidated Statement of Income from Continuing Operations - GAAP"))
quote(p, "Information has been recast to reflect the adoption of ASC Topic 606, which we will adopt on January 1, 2018.")
XA = row(p, "Net revenues", 6, xa, xa + 6)[1]          # exhibit A: Q4, Q3, Q2 and Q1 of 2017, the years 2017 and 2016 on the standard of 2018
note(p, lines(p)[xa + 2])
assert lines(p)[xa + 2].startswith("December 31, 2017 | September 30, 2017 | June 30, 2017 | March 31, 2017 | 2017 | 2016")
ASC = dict(zip(("Q4 FY17", "Q3 FY17", "Q2 FY17", "Q1 FY17"), [x * U for x in XA]))
RESTATED = {"Q1 FY18": ASC, "Q2 FY18": ASC, "Q3 FY18": ASC, "Q4 FY18": ASC,
            **{f"Q{n} FY20": {f"Q{n} FY19": RC["recast_apr" if n < 3 else "recast_oct"][(2019, n)]["rev"]} for n in (1, 2, 3, 4)},
            "Q1 FY21": {"Q1 FY20": RC["recast_oct"][(2020, 1)]["rev"]}, "Q2 FY21": {"Q2 FY20": RC["recast_jul"][(2020, 2)]["rev"]}, "Q3 FY21": {"Q3 FY20": RC["recast_jul"][(2020, 3)]["rev"]}}
SEGS = ("Marketplace", "StubHub", "Classifieds", "StubHub, Corporate and other")
STATIC = {q: "revenue is on the standard adopted in 2018 in both years" for q in ("Q1 FY18", "Q2 FY18", "Q3 FY18", "Q4 FY18")}
STATIC.update({"Q1 FY20": "StubHub, sold on February 13, 2020, is in discontinued operations in both years", "Q2 FY20": "StubHub is in discontinued operations in both years",
               "Q3 FY20": "StubHub and Classifieds are in discontinued operations in both years", "Q4 FY20": "StubHub and Classifieds are in discontinued operations in both years",
               "Q1 FY21": "StubHub and Classifieds are in discontinued operations in both years", "Q2 FY21": "Classifieds and eBay Korea are in discontinued operations in both years",
               "Q3 FY21": "Classifieds and eBay Korea are in discontinued operations in both years"})
DIVS = {"Q4 FY18": (0.14, "Initiation of a quarterly dividend of $0.14 per share")}
for q in list(REL)[5:]:
    DIVS[q] = (0.14 if q.endswith("FY19") and q != "Q4 FY19" else 0.16 if q in ("Q4 FY19", "Q1 FY20", "Q2 FY20", "Q3 FY20") else 0.18,
               "eBay's Board of Directors has declared a cash dividend of ${} per share")
GUIDES = []


def figures(ln):
    v = [float(x) for x in re.findall(r"\$\s?(\d+\.\d+)", ln)]
    assert len(v) == 4 and v[0] <= v[1] and v[2] <= v[3], ln
    return v


def table(p, i, head, end):
    """The outlook table's revenue and EPS rows for one period (the words of its heading and its day)."""
    L = lines(p)
    k = next((k for k in range(i, i + 24) if L[k].startswith(head)), None)
    if k is None:
        return None
    assert end in L[k] + " " + L[k + 1], (p, head, end, L[k:k + 2])
    note(p, L[k + 1])
    rv = next(x for x in L[k:k + 5] if x.startswith("Net Revenue |"))
    ep = next(x for x in L[k:k + 6] if x.startswith("Diluted EPS from continuing operations |"))
    note(p, rv), note(p, ep)
    a, b = figures(rv), figures(ep)
    assert a[:2] == a[2:]
    return [round(x * 1000, 3) for x in a[:2]], b, rv, ep


def sentence(p, period, rng, eps):
    """The company's own words with a period's revenue range, where the outlook is written out."""
    hits = [ln for ln in lines(p) if re.match(rf"•( \| )?{period}\s*[—-]", ln)]
    if not hits:
        return None
    assert len(hits) == 1, (p, period)
    m = re.search(r"The company (?:now )?expects net revenue between \$([\d.]+) billion and \$([\d.]+) billion, representing (?:Organic )?FX-Neutral growth of (?:approximately )?\(?\d+\)?%(?: - \d+%)?", hits[0])
    assert m and [round(float(x) * 1000, 3) for x in m.groups()] == rng and all(f"${x:.2f}" in hits[0] for x in eps), (p, period, rng, eps, hits[0][:300])
    return note(p, m.group(0))


for q, (acc, pub, at) in REL.items():
    p, L, sid = P[q], lines(P[q]), ID[q]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    h = max(k for k, ln in enumerate(L) if ln.strip() == "Unaudited Condensed Consolidated Statement of Income")
    cols = next(x for x in L[h:h + 6] if re.match(rf"{fy} \| {fy - 1}\b", x))
    note(p, cols)
    assert any("In millions" in x for x in L[h:h + 6]), q
    width = 2 if n == 1 else 4
    d = {k: row(p, labs, width, h, h + 32)[1] for k, labs in ST.items()}
    col = lambda j: check({k: v[j] * U for k, v in d.items()})
    b, a = col(0), col(1)
    j = next((k for k in range(h, h + 40) if re.match(r"Income( \(loss\))? per share - diluted:", L[k].strip())), None)
    assert (j is None) == (q == "Q1 FY18"), q       # no discontinued operations in that release, so one EPS row
    if j is not None:
        e, sh = row(p, "Continuing operations", width, j, j + 3), row(p, "Diluted", width, j, j + 8)[1]
    else:
        e = row(p, "Diluted", width, h, h + 34)
        j = L.index(e[0], h)
        sh = row(p, "Diluted", width, j + 1, j + 6)[1]
    eps, eps0, shares = e[1][0], e[1][1], sh[0] * U
    assert abs(b["net"] / shares - eps) < 0.0072, q
    key = f"Q{n} FY{(fy - 1) % 100:02d}"
    want = RESTATED.get(q, SALES)[key]
    assert abs(want - a["rev"]) <= 1001, (q, want, a["rev"])        # the year-ago quarter: as first printed, or as an exhibit published before gave it again
    SALES[q] = b["rev"]
    ty = next(k for k, ln in enumerate(L) if ln.startswith("Net Revenues by Type"))
    five = cells(next(ln for ln in L[ty:ty + 45] if label(ln) == "Total net revenues"))
    note(p, next(ln for ln in L[ty:ty + 45] if label(ln) == "Total net revenues"))
    base = {}
    for ln in L[ty + 1:ty + 45]:
        lab = label(ln)
        if lab == "Total net revenues":
            break
        if lab in SEGS + ("Net transaction revenues", "Marketing services and other revenues") and len(cells(ln)) == 5:
            note(p, ln)
            s = {"StubHub, Corporate and other": "Corporate and other", "Net transaction revenues": "transaction revenues", "Marketing services and other revenues": "marketing services and other"}.get(lab, lab)
            base[s] = [x + y for x, y in zip(base.get(s, [0] * 5), cells(ln))]
    assert five[0] * U == b["rev"] and abs(five[4] * U - a["rev"]) <= 1001, (q, five)
    assert abs(sum(v[0] for v in base.values()) - five[0]) <= 6, (q, base)
    prior = five[3]
    if q == "Q4 FY17":              # the guide is on the standard of 2018, and so is exhibit A's first quarter of 2017
        prior = ASC["Q1 FY17"] / U
        assert five[3] * U == SALES["Q1 FY17"]
    opx = next(k for k, ln in enumerate(L) if "Supplemental Operating Data" in ln)
    t = cells(row(p, "Total GMV", 5, opx)[0])
    gmv, gmv0 = t[0], t[4]
    parts2 = ("Marketplace", "StubHub") if (fy, n) <= (2019, 4) else ("U.S.", "International")
    k1 = next(k for k in range(opx, len(L)) if L[k].startswith("Gross Merchandise Volume"))
    x1, x2 = (cells(row(p, s, 5, k1)[0]) for s in parts2)
    assert abs(x1[0] + x2[0] - gmv) <= 1 and abs(x1[4] + x2[4] - gmv0) <= 1, q
    act = cells(row(p, "Active Buyers", 5, opx)[0])
    bs = next(k for k, ln in enumerate(L) if ln.startswith("Unaudited Condensed Consolidated Balance Sheet"))
    assert re.match(rf"{QE[n]}, ?{fy} \|", L[bs + 1]), (q, L[bs + 1])
    cash = sum(row(p, x, 2, bs, bs + 36)[1][0] for x in ("Cash and cash equivalents", "Short-term investments", "Long-term investments")) * U
    debt = [f"{nm} debt {M(row(p, lab, 2, bs, bs + 40)[1][0] * U)}" for nm, lab in (("short-term", "Short-term debt"), ("long-term", "Long-term debt"))]
    ade = opt(p, "Equity investment in Adevinta", 2, bs, bs + 36)
    raw = dict(sales_k=b["rev"], sales_prior_k=a["rev"], sales_prev_q_k=five[1] * U, gross_profit_k=b["gp"], gross_profit_prior_k=a["gp"],
               op_income_k=b["op"], op_income_prior_k=a["op"], opex_k=b["opex"], opex_prior_k=a["opex"], gmv_m=gmv, gmv_prior_m=gmv0)

    def derived(raw):
        gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
        om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
        return dict(raw=raw, sales_b=round(raw["sales_k"] / 1e6, 4), sales_pct=r1(pct(raw["sales_prior_k"], raw["sales_k"])), seq_pct=r1(pct(raw["sales_prev_q_k"], raw["sales_k"])),
                    gmv_b=round(raw["gmv_m"] / 1000, 3), gmv_pct=r1(pct(raw["gmv_prior_m"], raw["gmv_m"])), gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100),
                    op_margin=r2(om), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(raw["opex_prior_k"], raw["opex_k"])),
                    opex_gap_pp=r1(pct(raw["opex_prior_k"], raw["opex_k"]) - pct(raw["sales_prior_k"], raw["sales_k"])))

    it, bits = listed(q, 0), [STATIC[q]] if q in STATIC else []
    side = lambda v, g, l: f"{M(abs(v))} of {g if v < 0 else l}"
    hold = [side(v, "gains", "losses") + w_ for k, w_ in (("gains or losses on investments and the sale of a business", " on investments and the sale of a business"), ("the change in value of a warrant", " on a warrant"), ("the change in value of the Adevinta stake", " on the stake in Adevinta")) for v in [it.get(k, 0)] if v]
    if hold:
        bits.append("net income holds " + " and ".join(hold) + ", before tax")
    if it.get("the effects of the US tax reform"):
        bits.append("net income holds " + side(it["the effects of the US tax reform"], "tax benefit", "tax charge") + " from the US tax reform" + (f" ('{Q17}')" if q == "Q4 FY17" else ""))
    if it.get("other significant items", 0) > 0:
        bits.append(f"operating income holds {M(it['other significant items'])} of other significant charges")
    if ade[0]:
        bits.append(f"the stake in Adevinta, {M(ade[1][0] * U)}, is not in the cash and investments figure")
    pr = dict(quarter=q, q=n, fy=fy, published=pub, source=sid, release=f"{sid}, released after the close of {at[:10]}", **derived(raw), eps_q=eps, eps_q_prior=eps0, diluted_shares_m=shares / 1000,
              cash_b=round(cash / 1e6, 3), debt_note=" and ".join(debt), sales_note=f"{M(b['rev'])} against {M(a['rev'])}; " + ", ".join(f"{s} {M(v[0] * U)}{yoy((v[0], v[4]))}" for s, v in base.items() if s != "Corporate and other"),
              gmv_note=f"gross merchandise volume ${gmv:,.0f}M against ${gmv0:,.0f}M ({parts2[0]} ${x1[0]:,.0f}M, {parts2[1]} ${x2[0]:,.0f}M); active buyers {act[0]:g}M against {act[4]:g}M",
              eps_note=f"GAAP diluted EPS from continuing operations {E(eps)} against {E(eps0)}", shares_note=f"{shares / 1000:,.1f}M diluted shares" + (" (a loss: the basic count)" if b["net"] < 0 else ""),
              note="; ".join(bits), next_print=f"{nextq(q)} release, for the quarter ending {QE[n % 4 + 1]}, {fy + (n == 4)}")
    if q in DIVS:
        r, s = DIVS[q]
        s = quote(p, s.format(f"{r:.2f}"))
        pr.update(dividend_annual=round(4 * r, 2), dividend_note=f"four times the quarterly rate: '{s}' ({q} release)")
    if n == 4:
        g, g0 = col(2), col(3)
        fe, z = e[1][2], FIVE[fy][fy]
        assert g["rev"] == z["rev"] and fe == z["eps"] and sh[2] * U == z["shares_k"] and g["net"] == z["net"], q
        v = VINT[fy]
        note_ = {2017: f"FY17 is left out: {out17(fe).split(': ', 1)[1]} ({q} release)", 2018: f"FY18 ${fe:.2f} (as reported in the {q} release)", 2019: f"FY19 ${fe:.2f} (as reported in the {q} release)",
                 2020: f"FY20 ${fe:.2f}, without StubHub and Classifieds (as reported in the {q} release)"}[fy]
        pr["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=None if fy == 2017 else fe, revenue_usd_b=g["rev"] / 1e6, diluted_shares_m=sh[2] * U / 1000, normalization_note=note_,
                               op_margin=r2(g["op"] / g["rev"] * 100), op_margin_note=f"{M(g['op'])} of {M(g['rev'])} ({q} release)", op_margin_like=r2(g["op"] / g["rev"] * 100),
                               pretax_margin=v["prev_fy_pretax_margin"], pretax_margin_note=v["prev_fy_pretax_margin_note"], gross_margin=r2(g["gp"] / g["rev"] * 100),
                               sales_growth=r1(pct(g0["rev"], g["rev"])), tax_rate=v["tax_rate"], tax_note=v["tax_note"])
        assert (g["pre"], g["op"], g["gp"]) == (z["pre"], z["op"], z["gp"]), q
        if fy == 2017:
            pr["fy_actual"]["eps_gaap"] = fe
    S["prints"].append(pr)

    nq = nextq(q)
    ny, nn = 2000 + int(nq[-2:]), int(nq[1])
    i = next(k for k, ln in enumerate(L) if ln.startswith("The guidance figures provided below"))
    rng, ep, rv, er = table(p, i, "Three Months Ending", f"{QE[nn]}, {ny}")
    s = sentence(p, f"{NAME[nn]} quarter {ny}", rng, ep) or rv
    assert (s == rv) == ((fy, n) >= (2020, 3)), q
    g = dict(fy=ny, published=pub, source=sid, doc=f"{q} release, {at[:10]}", quarter=nq, level_m=rng, prior_label=f"Q{nn} FY{ny % 100 - 1:02d}", prior_sales_m=prior, yoy_pct=[r1(pct(prior, x)) for x in rng], quote=s,
             eps_q_gaap=ep[:2], eps_q_non_gaap=ep[2:])
    if q == "Q4 FY17":
        g["basis_note"] = "the range and the year-ago figure are both on the revenue standard of 2018 (exhibit A of the release: Q1 FY17 at " + f"{M(ASC['Q1 FY17'])}, {M(SALES['Q1 FY17'])} as first reported)"
    yr = table(p, i, "Twelve Months Ending", f"December 31, {ny}")
    assert (yr is None) == ((fy, n) >= (2020, 4)), q          # the releases of 2021 guide one quarter alone
    if yr:
        yg, ye, yv, yw = yr
        g.update(rev_guide_m=yg, rev_quote=sentence(p, f"Full year {ny}", yg, ye) or yv, eps_guide=ye[:2], eps_row=yw, eps_non_gaap=ye[2:])
    if q == "Q3 FY18":
        g["eps_guide_note"] = "the range holds a tax benefit the company lists apart ('" + quote(p, "a $389 million benefit resulting from an adjustment to the deferred income tax effects of the Tax Cut and Jobs Act") + "')"
    GUIDES.append(g)
    if q == "Q4 FY19":              # February 13, 2020: both periods without StubHub, against the year-ago quarter less the release's own StubHub rows
        x = P["guide_feb"]
        t1, t2 = "Net Revenue $2.31 - $2.36 $2.31 - $2.36 Diluted EPS from continuing operations $0.54 - $0.57 $0.72 - $0.75", "Net Revenue $9.56 - $9.76 $9.56 - $9.76 Diluted EPS from continuing operations $2.20 - $2.30 $3.00 - $3.10"
        quote(x, t1), quote(x, t2)
        f1, f2 = ([float(v) for v in re.findall(r"\$(\d+\.\d+)", t)] for t in (t1, t2))
        pr0 = five[3] - base["StubHub"][3]
        assert pr0 == RC["recast_apr"][(2019, 1)]["rev"] / U == 2413
        rg = [round(v * 1000, 3) for v in f1[:2]]
        GUIDES.append(dict(fy=2020, published=OTHER["guide_feb"][2], source=ID["guide_feb"], doc="8-K of 2020-02-13", updates=sid, quarter="Q1 FY20", level_m=rg, prior_label="Q1 FY19", prior_sales_m=pr0,
                           yoy_pct=[r1(pct(pr0, v)) for v in rg], quote=t1.split(" Diluted")[0], eps_q_gaap=f1[4:6], eps_q_non_gaap=f1[6:8],
                           basis_note=f"both sides are without StubHub: the year-ago figure is {M(five[3] * U)} less StubHub's {M(base['StubHub'][3] * U)}, two rows of the Q4 FY19 release",
                           rev_guide_m=[round(v * 1000, 3) for v in f2[:2]], rev_quote=t2.split(" Diluted")[0], eps_guide=f2[4:6], eps_row="Diluted EPS from continuing operations $2.20 - $2.30", eps_non_gaap=f2[6:8],
                           eps_guide_note="updated for the sale of StubHub and larger share repurchases; the January range was $2.18-2.28"))
        quote(x, "Diluted EPS from continuing operations $2.20 - $2.30")
        assert g["eps_guide"] == [2.18, 2.28]
    if q == "Q1 FY20":              # June 4, 2020: the second quarter alone; the year's range of April stands
        x = P["guide_jun"]
        ix = next(k for k, ln in enumerate(lines(x)) if ln.startswith("Three Months Ending"))
        rng, ep, rv, er = table(x, ix, "Three Months Ending", "June 30, 2020")
        GUIDES.append(dict(fy=2020, published=OTHER["guide_jun"][2], source=ID["guide_jun"], doc="8-K of 2020-06-04", updates=sid, quarter="Q2 FY20", level_m=rng, prior_label="Q2 FY19", prior_sales_m=prior,
                           yoy_pct=[r1(pct(prior, v)) for v in rng], quote=rv, eps_q_gaap=ep[:2], eps_q_non_gaap=ep[2:],
                           quarter_note=quote(x, "its business is performing significantly better than expectations shared in its earnings release on April 29, 2020")))
P_ = {p["quarter"]: p for p in S["prints"]}
for g in GUIDES:                  # each guided quarter's year-ago figure is the year-ago column of its own release, but for a business gone in between
    if g["quarter"] in P_:
        z = P_[g["quarter"]]["raw"]["sales_prior_k"] / 1000
        gone = {"Q1 FY20": 230, "Q3 FY20": 260, "Q4 FY20": 0, "Q2 FY21": 331}
        assert abs(g["prior_sales_m"] - z) < 1.01 or (g["quarter"] in gone and abs(g["prior_sales_m"] - z - gone[g["quarter"]]) < 1.01), (g["quarter"], g["prior_sales_m"], z)
S["guides"] += GUIDES

# ── figures of a reported quarter that a later 8-K gives again ───────────────────────────────────────────────────────────────────────────────


def recast(key, q, gone, vol, vol_note):
    n, y = int(q[1]), 2000 + int(q[-2:])
    o, R = P_[q], RC[key]
    b, a, pq = R[(y, n)], R[(y - 1, n)], R[(y - (n == 1), n - 1 or 4)]
    back = R.get((y - (n == 1) - 1, n - 1 or 4))
    rw = dict(sales_k=b["rev"], sales_prior_k=a["rev"], sales_prev_q_k=pq["rev"], gross_profit_k=b["gp"], gross_profit_prior_k=a["gp"], op_income_k=b["op"], op_income_prior_k=a["op"],
              opex_k=b["opex"], opex_prior_k=a["opex"], gmv_m=vol[0], gmv_prior_m=vol[1])
    day = OTHER[key][3][:10]
    first = o["release"].split(", released ")[1]
    keep = [x for x in o["note"].split("; ") if x and "discontinued operations in both years" not in x]
    S["print_recasts"].append(dict(quarter=q, published=OTHER[key][2], source=ID[key], prev_sales_pct=r1(pct(back["rev"], pq["rev"])), fields=dict(
        release=f"{ID[key]}, the quarter again {gone}, 8-K of {day} (first released {first}, {o['source']})", **derived(rw), eps_q=b["eps"], eps_q_prior=a["eps"],
        sales_note=f"{M(b['rev'])} against {M(a['rev'])} {gone}", eps_note=f"GAAP diluted EPS from continuing operations {E(b['eps'])} against {E(a['eps'])} on the same basis",
        gmv_note=vol_note, note="; ".join([f"the statements of both years are {gone}"] + keep))))


vq = lambda q, i: cells(next(x for x in lines(P[q])[next(k for k, ln in enumerate(lines(P[q])) if ln.startswith("Gross Merchandise Volume")):] if label(x) == i))
m19 = vq("Q4 FY19", "Marketplace")
buyers = lambda q: P_[q]["gmv_note"].split("; ")[-1]
recast("recast_apr", "Q4 FY19", "without StubHub", (m19[0], m19[4]), f"gross merchandise volume of the Marketplace platforms alone ${m19[0]:,.0f}M against ${m19[4]:,.0f}M (a row of the Q4 FY19 release); {buyers('Q4 FY19')}")
o = P_["Q2 FY20"]
recast("recast_oct", "Q2 FY20", "without StubHub and Classifieds", (o["raw"]["gmv_m"], o["raw"]["gmv_prior_m"]), o["gmv_note"])
o = P_["Q1 FY21"]
recast("recast_jul", "Q1 FY21", "without StubHub, Classifieds and eBay Korea", (o["raw"]["gmv_m"], o["raw"]["gmv_prior_m"]), o["gmv_note"] + "; volume still with eBay Korea: the 8-K gives none without it")
x = P["gmv_dec"]
v = cells(row(x, "GMV as reported", 9)[0])
note(x, next(ln for ln in lines(x) if ln.startswith("Sep 30,2021 | Jun 30,2021 | Mar 31,2021 | Dec 31,2020 | Sep 30,2020")))
qd = quote(x, "The Company has updated its definition of GMV to include all paid transactions on its platforms inclusive of shipping fees and taxes.")
o = P_["Q3 FY21"]
S["print_recasts"].append(dict(quarter="Q3 FY21", published=OTHER["gmv_dec"][2], source=ID["gmv_dec"], fields=dict(
    derived(dict(o["raw"], gmv_m=v[0], gmv_prior_m=v[4])),
    gmv_note=f"gross merchandise volume ${v[0]:,.0f}M against ${v[4]:,.0f}M as redefined on December 15, 2021 ('{qd}'); ${o['raw']['gmv_m']:,.0f}M against ${o['raw']['gmv_prior_m']:,.0f}M as first reported; {buyers('Q3 FY21')}")))

# ── notices (words that set no field) and the day each is overtaken ──────────────────────────────────────────────────────────────────────────
for k, until, s, intro in (
        ("review", "stub_deal", "has initiated a strategic review of its asset portfolio, including but not limited to StubHub and eBay Classifieds Group", "on March 1, 2019 the company said that it '{q}'"),
        ("stub_deal", "stub_done", "Purchaser will pay a purchase price of $4.05 billion in cash, subject to certain adjustments specified therein", "StubHub is to be sold (agreement of November 24, 2019: '{q}'); the ranges hold it"),
        ("stub_done", "end", "completed the previously announced sale of its StubHub business", "on February 13, 2020 eBay '{q}' for $4.05 billion in cash; the annual history and the latest quarter here still hold StubHub, the 2020 ranges do not"),
        ("class_deal", "class_done", "pursuant to which eBay will transfer its Classifieds business to Adevinta in exchange for $2.5 billion in cash and 540 million Adevinta shares", "Classifieds is to leave (agreement of July 20, 2020, '{q}')"),
        ("korea_deal", "korea_done", "agreed to enter into a", "eBay Korea is to be sold (press release of June 24, 2021: 80.01% of it, to E-mart Inc. of Korea)"),
        ("class_done", "next print", "in exchange for (a) $2.5 billion in cash, subject to certain adjustments specified therein for indebtedness and cash, and (b) 540 million Adevinta shares", "on June 25, 2021 Classifieds went to Adevinta ASA '{q}'"),
        ("adev_deal", "adev_done", "Purchaser will acquire 124,944,185 Class A shares of Adevinta ASA (“Adevinta”) currently held by Seller for approximately €1.9 billion", "a part of the Adevinta shares is to be sold (agreement of July 14, 2021: '{q}')"),
        ("korea_done", "next print", "completed the previously announced sale of 80.01% of its ownership stake in eBay Korea LLC", "on November 14, 2021 eBay '{q}'"),
        ("adev_done", "next print", "completed the previously announced sale of 134,743,728 Class A shares of Adevinta ASA", "on November 18, 2021 a subsidiary '{q}'")):
    quote(P[k], s)
    S["notices"].append(dict(id=k, published=OTHER[k][2], source=ID[k], until=until, text=intro.format(q=s)))
for k, src, t in (("oct_basis", "recast_oct", "past quarters are without Classifieds from this 8-K on, and the ranges of July 28, 2020 still hold it"),
                  ("jul_basis", "recast_jul", "past quarters are without eBay Korea from this 8-K on, and the range of April 28, 2021 and its year-ago quarter still hold it")):
    S["notices"].append(dict(id=k, published=OTHER[src][2], source=ID[src], until="next print", text=t))
quote(P["stub_done"], "for a purchase price of $4.05 billion in cash")
S["notice_ends"] += [dict(id="stub_done", published=OTHER["recast_apr"][2], source=ID["recast_apr"], reason="the 8-K gives 2018, 2019 and the latest quarter without StubHub")]

# ── the price table of the fiscal 2017 10-K, the last one printed (closing prices) ────────────────────────────────────────────────────────────
p, L = P[2017], lines(P[2017])
q4, y = {}, None
i = next(k for k, ln in enumerate(L) if ln.startswith("First Quarter"))
for ln in L[i - 2:i + 14]:
    m = re.search(r"Year [Ee]nded December 31, (\d{4})", ln)
    y = m.group(1) if m else y
    m = re.match(r"(First|Second|Third|Fourth) Quarter(?: \(1\))? \| ([\d.]+) \| ([\d.]+)", ln)
    if m:
        note(p, ln)
        q4[f"{y}Q{['First', 'Second', 'Third', 'Fourth'].index(m.group(1)) + 1}"] = [float(m.group(2)), float(m.group(3))]
assert set(q4) == {f"{z}Q{k}" for z in (2016, 2017) for k in range(1, 5)}, q4
S["printed_prices"][ID[2017]] = dict(filed=TENK[2017][1], quarters=q4)

new = json.dumps(S, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_ebay_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    same = COMMITTED == new
    print("EBAY.json", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print("wrote", OUT, f"{len(S['prints'])} prints, {len(S['guides'])} guides, {len(S['history_vintages'])} vintages, {sum(map(len, CHECKLIST.values()))} strings to check")
