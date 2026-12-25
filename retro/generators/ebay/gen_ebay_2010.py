#!/usr/bin/env python3
"""
Extend retro/facts/EBAY.json with the facts of 2010-2013, from eBay Inc.'s own filings (CIK 1065088).

    python3 retro/tools/edgar.py index 1065088 DIR
    python3 retro/tools/edgar.py fetch 1065088 DIR --from 2009-01-01 --to 2014-02-05 --forms 8-K 8-K/A 10-K 10-Q
    python3 -I retro/generators/ebay/gen_ebay_2010.py DIR            # appends to retro/facts/EBAY.json, writes DIR/checklist_ebay_2010.json
    python3 -I retro/generators/ebay/gen_ebay_2010.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_ebay_2010.json

The 2008-2009 sheet (written by gen_ebay.py) is taken out of the committed sheet and must have its original bytes (BASE_SHA); every new
fact is appended after it. The readers (rows by label, quotations asserted in their own filing) are gen_ebay.py's own. Growth rates, margins
and tests are computed here, never typed. Run with python3 -I: the filings are untrusted input and are only read as text.

Layout changes handled here: the columns run latest first from the Q2 FY11 release on; figures are in $ millions from the Q1 FY12 release
and the FY2012 10-K on (stored in the same '_k' fields, times 1,000); segment revenue is summed from the two blocks of the table by type; the
fiscal 2009-2012 10-Ks' five-year tables have no cost or expense lines.
"""
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gen_ebay.py"), encoding="utf-8") as _fh:
    exec(compile(_fh.read().split("# ── sources ──")[0], "gen_ebay.py", "exec"))       # its readers only; sets OUT, DIR, CHECK, CHECKLIST, EDGAR

BASE_CUT = "2009-12-31"
BASE_SHA = "2db185902c9dbbf0a48e11f85772c29933ce6adfd4f90b7be4847ebd4b3a9a03"
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
S = json.loads(COMMITTED)
old = lambda x: x["published"] <= BASE_CUT
S["sources"] = {k: v for k, v in S["sources"].items() if old(v)}
for k in ("history_vintages", "prints", "guides", "notices"):
    S[k] = [x for x in S[k] if old(x)]
S.pop("notice_ends", None)
S["one_off_tests"] = {y: t for y, t in S["one_off_tests"].items() if int(y) <= 2008}
S["printed_prices"] = {k: t for k, t in S["printed_prices"].items() if t["filed"] <= BASE_CUT}
assert hashlib.sha256((json.dumps(S, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a fact of 2008-2009 differs from the sheet gen_ebay.py wrote"

# ── sources, in the order they were published ─────────────────────────────────────────────────────────────────────────────────────────
TENK = {2009: ("0001193125-10-033324", "2010-02-18", "2010-02-17 17:20"), 2010: ("0001065088-11-000003", "2011-01-31", "2011-01-28 17:31"),
        2011: ("0001065088-12-000006", "2012-01-31", "2012-01-30 20:50"), 2012: ("0001065088-13-000004", "2013-02-01", "2013-01-31 20:09")}
REL = {"Q4 FY09": ("0001193125-10-008869", "2010-01-21", "2010-01-20 16:31"), "Q1 FY10": ("0001193125-10-088930", "2010-04-22", "2010-04-21 16:30"),
       "Q2 FY10": ("0001193125-10-162870", "2010-07-22", "2010-07-21 16:55"), "Q3 FY10": ("0001193125-10-232699", "2010-10-21", "2010-10-20 16:57"),
       "Q4 FY10": ("0001193125-11-010136", "2011-01-20", "2011-01-19 16:25"), "Q1 FY11": ("0001193125-11-112032", "2011-04-28", "2011-04-27 16:36"),
       "Q2 FY11": ("0001065088-11-000017", "2011-07-21", "2011-07-20 16:26"), "Q3 FY11": ("0001065088-11-000025", "2011-10-20", "2011-10-19 16:35"),
       "Q4 FY11": ("0001065088-12-000003", "2012-01-19", "2012-01-18 16:21"), "Q1 FY12": ("0001065088-12-000035", "2012-04-19", "2012-04-18 16:30"),
       "Q2 FY12": ("0001065088-12-000083", "2012-07-19", "2012-07-18 16:34"), "Q3 FY12": ("0001065088-12-000141", "2012-10-18", "2012-10-17 16:21"),
       "Q4 FY12": ("0001065088-13-000002", "2013-01-17", "2013-01-16 16:18"), "Q1 FY13": ("0001065088-13-000056", "2013-04-18", "2013-04-17 16:21"),
       "Q2 FY13": ("0001065088-13-000114", "2013-07-18", "2013-07-17 16:18"), "Q3 FY13": ("0001065088-13-000156", "2013-10-17", "2013-10-16 16:29")}
OTHER = {
    "q3_2010_words": ("0001181431-10-047482", "8-K__*.rows.txt", "2010-09-22", "2010-09-21 16:48", "eBay 8-K of September 21, 2010: words on the third quarter's results (item 8.01)"),
    "plan_2013": ("0001193125-11-030809", "EX-99.1*.rows.txt", "2011-02-11", "2011-02-10 17:17", "eBay press release of February 10, 2011: a financial outlook for 2011-2013 (8-K exhibit 99.1)"),
    "gsi_deal": ("0001193125-11-079090", "EX-99.1*.rows.txt", "2011-03-28", "2011-03-28 11:04", "eBay press release of March 28, 2011: the agreement to acquire GSI Commerce (8-K exhibit 99.1)"),
    "gsi_close": ("0001193125-11-168404", "8-K__*.rows.txt", "2011-06-20", "2011-06-20 09:14", "eBay 8-K of June 20, 2011: the acquisition of GSI Commerce completed"),
    "eps_july_2012": ("0001065088-12-000087", "EX-99*.rows.txt", "2012-07-23", "2012-07-20 16:28", "eBay press release of July 19, 2012: the EPS ranges updated for a debt offering (8-K exhibit 99.1)"),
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
ALL = [(pub, acc, at, "K", fy) for fy, (acc, pub, at) in TENK.items()] + [(pub, acc, at, "R", q) for q, (acc, pub, at) in REL.items()] \
    + [(pub, acc, at, "N", k) for k, (acc, pat, pub, at, t) in OTHER.items()]
ID, P = {}, {}
for n, (pub, acc, at, kind, key) in enumerate(sorted(ALL), 26):
    u = IDX[acc][1]
    assert u[14:16] == at[14:16] and (int(u[11:13]) - int(at[11:13])) % 24 in (4, 5), (acc, u, at)
    sid = ID[key] = f"EB{n}"
    if kind == "K":
        P[key], extra = doc(acc, "tenk", "10-K__*.rows.txt"), dict(title=f"eBay Inc. 10-K for fiscal {key}")
    elif kind == "R":
        P[key] = doc(acc, "eightk", "EX-99.1*.rows.txt")
        extra = dict(title=f"eBay {key} earnings release (8-K exhibit 99.1)")
    else:
        P[key], extra = doc(acc, "eightk", OTHER[key][1]), dict(title=OTHER[key][4])
    S["sources"][sid] = dict(published=pub, filed=filed(at, pub), **extra, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
    if kind == "R":
        S["sources"][sid]["supports"] = f"the {key} statement of income, balance sheet, operating data and guidance"


def unit(ls):
    """1 where the statement is in thousands, 1,000 where it is in millions, so that every '_k' field stays in $ thousands."""
    u = [x for x in ls if re.match(r"\(In (thousands|millions)", x, re.I)][0]
    return 1000 if "million" in u.lower() else 1


def cells(ln):
    """A row's figures with the columns kept: None for N/A, footnote stars and percent signs dropped."""
    out = []
    for c in ln.split(" | ")[1:]:
        c = c.strip()
        if c == "N/A":
            out.append(None)
        else:
            try:
                out.append(num(c))
            except ValueError:
                pass
    return out


# ── the five-year tables of the fiscal 2009 to 2012 10-Ks ──────────────────────────────────────────────────────────────────────────────
FIVE, DEBRIS = {}, re.compile(r" \| (;|& ?nbsp;|&m dash;|<[^|]*)(?= \|)")
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    h = next(k for k, ln in enumerate(L) if ln.startswith("Consolidated Statement of Income Data"))
    ys = [int(re.sub(r"\D*\(.*", "", c)) for c in L[h - 2].split(" | ")]
    assert sorted(ys) == list(range(fy - 4, fy + 1)), (fy, ys)
    note(p, L[h - 2])
    u = unit(L[h - 1:h])
    g = {k: row(p, lab, 5, h, h + 9)[1] for k, lab in (("rev", "Net revenues"), ("gp", "Gross profit"), ("op", "Income from operations"),
         ("pre", "Income before income taxes"), ("net", "Net income"))}
    e = row(p, "Diluted", 5, h, h + 10)
    sh = row(p, "Diluted", 5, L.index(e[0], h) + 1, h + 14)[1]
    FIVE[fy] = {y: dict({k: v[j] * u for k, v in g.items()}, eps=e[1][j], shares_k=sh[j] * u) for j, y in enumerate(ys)}
    for y, d in FIVE[fy].items():
        assert abs(d["net"] / d["shares_k"] - d["eps"]) < 0.0051 + (0.002 if u > 1 else 0), (fy, y)
V0 = S["history_vintages"][-1]
for y in range(2005, 2009):      # the same figures as in the 2008-2009 sheet
    d = FIVE[2009][y]
    assert (d["rev"] / 1e6, d["shares_k"] / 1000) == (V0["revenue_usd_b"][str(y)], V0["diluted_shares_m"][str(y)]), y
    assert y == 2007 or d["eps"] == V0["eps_normalized"][str(y)], y
for a in (2009, 2010, 2011):
    for y in range(a - 3, a + 1):
        for k in ("rev", "gp", "op", "pre", "net", "eps", "shares_k"):
            assert abs(FIVE[a][y][k] - FIVE[a + 1][y][k]) <= (500 if a == 2011 and k != "eps" else 0), (a, y, k)

# ── the one-off tests (the test and its mirror) on every one-off line of the releases' net income reconciliations, charges less benefits ─────
ITEMS = {  # year: (release, whether the year's column is the last, {name: labels}); the lines of recurring costs are not one-offs
    2009: ("Q4 FY09", 3, {"restructuring": "Restructuring", "the settlement with Joltid": "Joltid settlement",
                          "the gain on the sale of Skype and related items": "Gain on sale of Skype and transaction related items"}),
    2010: ("Q4 FY10", 3, {"restructuring": "Restructuring", "Skype related items": "Sale of Skype and transaction related items"}),
    2011: ("Q4 FY11", 2, {"restructuring": "Restructuring", "acquisition related expense": "Acquisition related transaction expense",
                          "the gain from the acquisition of a business": "Gain from the acquisition of a business",
                          "the gain on the sale of the Skype stake": "Sale of Skype and transaction related items", "the loss on a divested business": "Loss on divested business"}),
    2012: ("Q4 FY12", 2, {"acquisition related items": "Acquisition related items", "Skype related items": "Sale of Skype and transaction related items",
                          "the gain on a divested business": "(Gain) Loss on divested business"}),
}
ONE = {}
for y, (q, col, labs) in ITEMS.items():
    p, L = P[q], lines(P[q])
    h = next(k for k, ln in enumerate(L) if ln.startswith("Reconciliation of GAAP Net Income to Non-GAAP Net Income"))
    u = 1000 if y == 2012 else 1
    it = {}
    for nm, lab in labs.items():
        it[nm] = row(p, lab, 4, h, h + 22)[1][col] * u
    net = row(p, "GAAP net income", 4, h, h + 14)[1][col] * u
    assert abs(net - FIVE[y][y]["net"]) < 1
    c = sum(it.values())                                    # above zero: net charges; below: net benefits
    wo = net + c
    bad = (c > net and net < 0.5 * wo) or (c < 0 and -c > wo)
    assert not bad, y
    big = min(it.values())                                  # the largest single benefit, alone
    ONE[y] = dict(source=ID[q], published=REL[q][1], items_k=it, net_items_k=c, net_income_k=net, net_income_without_k=wo, kept=True,
                  largest_benefit_alone=dict(benefit_k=-big, net_income_without_k=net + big, more_than_double=-big > net + big) if big < 0 else None,
                  verdict="kept: every listed one-off item, charges less benefits, before tax")
    S["one_off_tests"][str(y)] = ONE[y]
assert ONE[2009]["largest_benefit_alone"]["more_than_double"] and ONE[2011]["largest_benefit_alone"]["more_than_double"]


def kept_note(y, eps):
    """The words on a year with a large listed gain that the net test keeps."""
    t = ONE[y]
    return (f"FY{y % 100:02d} ${eps:.2f} holds " + ", ".join(f"{k} ({M(abs(v))} of {'charges' if v > 0 else 'gains'})" for k, v in sorted(t["items_k"].items(), key=lambda x: -abs(x[1])) if abs(v) > 5e4)
            + f": all listed one-off items net to {M(-t['net_items_k'])} of gains before tax against {M(t['net_income_without_k'])} of net income without them, so the one-off test keeps the year")


# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
DIV = "We have never paid cash dividends on our stock and do not anticipate paying cash dividends in the foreseeable future."
RIVALS = "We encounter vigorous competition in our businesses from numerous sources."
PURPOSE = "Our purpose is to pioneer new communities around the world built on commerce, sustained by trust and inspired by opportunity."
WORDS = {
    2009: dict(business=PURPOSE, cycle="The current recession could harm our business.",
               buyback="In January 2008, our Board approved an additional stock repurchase program for $2.0 billion having no expiration date"),
    2010: dict(business=PURPOSE, cycle="The economic downturn has resulted in reduced buyer demand and reduced selling prices and may reduce the volume of purchases on our Marketplaces platforms",
               buyback="As of December 31, 2010, $1.9 billion remained for further repurchases of our common stock under our $2.0 billion stock repurchase program approved in September 2010."),
    2011: dict(business="We are a global commerce platform and payments leader.",
               cycle="The economic downturn resulted in reduced buyer demand and reduced selling prices and the slow recovery may reduce the volume of purchases on our Marketplaces platforms",
               buyback="In September 2010, our Board authorized a stock repurchase program that provides for the repurchase of up to $2.0 billion of our common stock"),
    2012: dict(business="We are a global technology company that enables commerce through three reportable segments: Marketplaces, Payments, and GSI.",
               cycle="The economic downturn resulted in reduced buyer demand and reduced selling prices",
               buyback="In June 2012, our Board of Directors authorized an additional stock repurchase program that provides for the repurchase of up to an additional $2 billion of our common stock"),
}
LINE = {2009: "online marketplaces and payments (PayPal); communications (Skype) to November 2009", 2010: "online marketplaces and payments (PayPal)",
        2011: "online marketplaces, payments (PayPal) and commerce services (GSI)", 2012: "online marketplaces, payments (PayPal) and commerce services (GSI)"}
CLOUD = {2011: "In addition to our reportable segments, in 2011, we launched a business initiative of cloud-based commerce tools called X.commerce."}
SEG = ("Marketplaces", "Payments", "GSI", "Enterprise", "Communications", "Corporate and other")


def by_segment(path, start, n, col, u):
    """Net revenues by segment from the table by type: the two blocks (transaction; marketing services and other) summed, columns col."""
    L, tot = lines(path), {}
    for k in range(start, start + 60):
        lab = label(L[k])
        if lab == "Total net revenues":
            t = cells(L[k])
            note(path, L[k])
            return {s: [x * u for x in v] for s, v in tot.items()}, [t[c] * u for c in col]
        if lab in SEG or lab.startswith("Elimination"):
            c = cells(DEBRIS.sub("", L[k]))
            c = c[:n]
            assert len(c) == n or lab.startswith(("GSI", "Corp", "Elim", "Comm")), (path, L[k])
            c = c + [None] * (n - len(c))
            note(path, L[k])
            s = "Eliminations" if lab.startswith("Elim") else lab
            tot[s] = [a + (c[j] or 0) for a, j in zip(tot.get(s, [0] * len(col)), col)]
    raise AssertionError((path, "no total under the table by type"))


VINT = {}
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    t = text(p)
    assert "cyclical" not in t.lower(), fy
    assert ("cloud" in t.lower()) == (fy in CLOUD) and (fy not in CLOUD or t.lower().count("cloud") == 1), (fy, "cloud")
    d, d0 = FIVE[fy][fy], FIVE[fy][fy - 1]
    u = 1000 if fy == 2012 else 1
    new_first = fy >= 2011
    h = next(k for k, ln in enumerate(L) if label(ln) in ("Total net revenues",) and k > 600)
    st = min(k for k in range(h - 16, h) if label(L[k]) == "Marketplaces" and label(L[k + 1]) == "Payments")
    seg, tot = by_segment(p, st, 3, (0, 1) if new_first else (2, 1), u)
    assert abs(tot[0] - d["rev"]) < 1 and abs(sum(v[0] for v in seg.values()) - tot[0]) <= 1.5 * u, (fy, seg, tot)
    i = 0 if new_first else 2
    cf, cx = row(p, "Net cash provided by operating activities", 3)[1][i] * u, row(p, "Purchases of property and equipment, net", 3)[1][i] * u
    rp = -row(p, ("Repurchases of common stock, net", "Repurchases of common stock"), 3)[1][i] * u
    k0 = next(k for k, ln in enumerate(L) if label(ln) == "Provision for income taxes" and len(nums(ln)) == 3)
    tax = abs(nums(L[k0])[i]) * u                          # printed with or without parentheses; the identity below holds either way
    note(p, L[k0])
    assert abs(d["pre"] - tax - d["net"]) <= 1.5 * u, (fy, tax)
    w = {k: quote(p, v) for k, v in WORDS[fy].items()}
    quote(p, DIV), quote(p, RIVALS)
    c = ONE[fy]["net_items_k"]
    big = ONE[fy]["largest_benefit_alone"]["more_than_double"] if ONE[fy]["largest_benefit_alone"] else False
    pre = d["pre"] + (c if big else 0)                    # the EPS check only (display): the year's pre-tax income without its listed one-off items
    years = range(fy - 9, fy + 1)
    src = {y: max([f for f in FIVE if f <= fy and y in FIVE[f]] or [0]) for y in years}      # 0: a year older than these tables, from the 2008-2009 sheet
    pick = lambda y, k0, k1, div: V0[k0][str(y)] if not src[y] else FIVE[src[y]][y][k1] / div
    ids = [ID[f] for f in sorted({f for f in src.values() if f}, reverse=True)]
    oldids = {"2005-02-28": "EB7", "2006-02-24": "EB8", "2007-02-28": "EB9", "2008-02-29": "EB10", "2009-02-20": "EB11"}
    ids += sorted({oldids[V0["shares_published"][str(y)]] for y in years if not src[y]}, key=lambda s: -int(s[2:]))
    pubs = lambda y, k0: TENK[src[y]][1] if src[y] else V0[k0][str(y)]
    held = [y for y in (2009, 2011) if y <= fy]
    grp = [(s, v) for s, v in seg.items() if v[0] > 0 and s != "Eliminations" and not (fy == 2009 and s == "Communications")]
    basis = f"FY{fy % 100:02d} net revenues by segment ({ID[fy]})"
    if fy == 2009:
        basis = f"FY09 net revenues by segment without Communications, sold on November 19, 2009 ({ID[fy]})"
    v = dict(published=TENK[fy][1], published_note=f"FY{fy} 10-K", fiscal_year="the calendar year", company="eBay Inc.", exchange="Nasdaq", fy_label=f"FY{fy % 100:02d}",
             business_line=LINE[fy], sources=ids,
             eps_normalized={str(y): pick(y, "eps_normalized", "eps", 1) for y in years if y != 2007},
             eps_published={str(y): pubs(y, "eps_published") for y in years if y != 2007},
             revenue_usd_b={str(y): pick(y, "revenue_usd_b", "rev", 1e6) for y in years},
             diluted_shares_m={str(y): pick(y, "diluted_shares_m", "shares_k", 1000) for y in years},
             shares_published={str(y): pubs(y, "shares_published") for y in years},
             normalization=("GAAP diluted EPS before the cumulative effect of accounting changes, to the cent as printed, each year from the latest 10-K that reports it"
                            "; FY2007 is left out: GAAP $0.25 after a $1,390.9M impairment of the goodwill of Skype, more than the year's $348.3M of net income (the one-off test)"
                            + "".join("; " + kept_note(y, FIVE[fy][y]["eps"]) for y in held)),
             pe_window_start="1998-09-24",
             prev_fy_op_margin=r2(d["op"] / d["rev"] * 100), prev_fy_op_margin_note=f"{M(d['op'])} of {M(d['rev'])} (FY{fy} 10-K)",
             prev_fy_op_margin_like=r2(d["op"] / d["rev"] * 100),
             prev_fy_pretax_margin=r2(pre / d["rev"] * 100),
             prev_fy_pretax_margin_note=f"income before income taxes {M(d['pre'])}" + (f" without the {M(-c)} of net gains among the listed one-off items" if big else ""),
             prev_fy_gross_margin=r2(d["gp"] / d["rev"] * 100), prev_fy_sales_growth=r1(pct(d0["rev"], d["rev"])),
             tax_rate=round(tax / pre, 4), tax_note=f"provision {M(tax)} over the same pre-tax income",
             groups=[[s, round(x[0] / 1e6, 6), None if not x[1] else r1(pct(x[1], x[0]))] for s, x in grp], groups_basis=basis,
             fcf_label=f"FY{fy % 100:02d}", fcf_b=round((cf + cx) / 1e6, 4),
             fcf_note=f"cash from operations {M(cf)} less purchases of property and equipment {M(-cx)}",
             cash_return_text=(f"FY{fy % 100:02d} stock repurchases {M(rp)}" if rp else f"no stock repurchases in FY{fy % 100:02d}") + f"; no dividend ('{DIV}', FY{fy} 10-K); '{w['buyback']}'",
             dividend_annual=0.0, dividend_note=f"none: '{DIV}' (FY{fy} 10-K)", kind="DURABLE",
             why=(f"the FY{fy} 10-K describes its trade so: '{w['business']}'; rivals: '{RIVALS}'; demand: '{w['cycle']}'; the word cyclical is not in that 10-K"),
             eps_excluded={"2007": V0["eps_excluded"]["2007"]},
             theme_reads=dict(CLOUD=(f"the FY{fy} 10-K uses the word cloud once, for a tool eBay itself offers ('{quote(p, CLOUD[fy])}')" if fy in CLOUD else
                                     f"the FY{fy} 10-K does not use the word cloud")))
    VINT[fy] = v
S["history_vintages"] += VINT.values()

# ── the quarterly prints and their guides ─────────────────────────────────────────────────────────────────────────────────────────────────
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
nextq = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[-2:]) + (q[1] == '4'):02d}"
SALES = {p["quarter"]: p["raw"]["sales_k"] for p in S["prints"]}
ST = {"rev": ("Net revenues",), "cost": ("Cost of net revenues",), "gp": ("Gross profit",), "ms": ("Sales and marketing",), "pd": ("Product development",),
      "ga": ("General and administrative",), "loss": ("Provision for transaction and loan losses",), "amort": ("Amortization of acquired intangible assets",),
      "restr": ("Restructuring",), "tot": ("Total operating expenses",), "op": ("Income from operations",), "pre": ("Income before income taxes",),
      "tax": ("Provision for income taxes",), "net": ("Net income",)}
NOTES = {
    "Q2 FY11": "net income holds the $256.5M loss on a divested business", "Q2 FY12": "net income holds the $118.0M gain on a divested business",
    "Q4 FY09": "general and administrative expense, and so operating income, holds the $343.2M settlement with Joltid; the quarter's net income also holds the gain on the sale of Skype",
    "Q4 FY10": "the year-ago quarter holds the $343.2M settlement with Joltid in general and administrative expense, and the gain on the sale of Skype in net income",
    "Q4 FY11": "net income holds the $1,664.1M gain on the sale of the remaining Skype stake", "Q4 FY12": "the year-ago net income holds the gain on the sale of the remaining Skype stake"}
XSK = {  # the company's own growth without Skype in the year-ago quarter (text only)
    "Q4 FY09": "This includes revenue of $112.0 million from Skype for the period that we fully owned it.", "Q1 FY10": "up 9% year over year, or up 18% excluding Skype",
    "Q2 FY10": "increased 6% to $2.2 billion, or 15% excluding Skype", "Q3 FY10": "increased 1% to $2.2 billion, or up 10% excluding Skype",
    "Q4 FY10": "increased 5% to $2.5 billion, or 10% excluding Skype"}
QNOTE = {"Q3 FY11": "GAAP earnings per diluted share includes the gain from the sale of our remaining equity interest in Skype.",
         "Q3 FY13": "fourth quarter outlook assumes that the pending acquisition of Braintree will close late in the fourth quarter of 2013."}
GAIN_ROW = {"Q2 FY11": "a gain on the sale of our investment in Skype of approximately $1.7 billion", "Q3 FY11": "a gain on the sale of our remaining equity interest in Skype of approximately $1.7 billion"}
GUIDES = []


def figures(s):
    """The first two dollar figures of a range in $ millions, whatever the unit in words ('$2.1 billion to $2.2 billion', '$2.39 to $2.49 billion', '$3,250 - $3,350 million')."""
    m = re.search(r"in the range of \$([\d.,]+?)(?: billion)?\s*(?:to|-)\s*\$([\d.,]+) (billion|million)", s)
    assert m, s
    k = 1000 if m.group(3) == "billion" else 1
    return [round(float(x.replace(",", "")) * k, 3) for x in m.groups()[:2]]


for q, (acc, pub, at) in REL.items():
    p, L, sid = P[q], lines(P[q]), ID[q]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    h = max(k for k, ln in enumerate(L) if ln.startswith("Unaudited Condensed Consolidated Statement of Income"))
    u = unit(L[h:h + 6])
    latest_first = (fy, n) >= (2011, 2)
    cols = next(x for x in L[h:h + 6] if re.match(rf"{fy if latest_first else fy - 1} \| {fy - 1 if latest_first else fy}\b", x))
    note(p, cols)
    width = 2 if n == 1 else 4
    B, A = (0, 1) if latest_first else (1, 0)
    d = {k: (opt if k == "restr" else row)(p, labs, width, h, h + 30)[1] for k, labs in ST.items()}

    def col(j):
        g = {k: v[j] * u for k, v in d.items()}
        tol = 1.5 if u == 1 else 2100.0
        g["opex"] = g["ms"] + g["pd"] + g["ga"] + g["loss"]
        assert abs(g["rev"] - g["cost"] - g["gp"]) <= tol and abs(g["gp"] - g["tot"] - g["op"]) <= tol and abs(g["opex"] + g["amort"] + g["restr"] - g["tot"]) <= tol, (q, j, g)
        assert abs(g["pre"] + g["tax"] - g["net"]) <= tol, (q, j)
        return g

    b, a = col(B), col(A)
    e = row(p, "Diluted", width, h, h + 34)
    j = L.index(e[0], h)
    sh = row(p, "Diluted", width, j + 1, j + 6)[1]
    eps, eps0, shares = e[1][B], e[1][A], sh[B] * u
    assert abs(b["net"] / shares - eps) < 0.0061, q
    ty = next(k for k, ln in enumerate(L) if re.match(r"Net Revenues by Type", ln))
    five_i = (0, 4) if latest_first else (4, 0)
    pk = 1 if latest_first else 3
    seg, tot = by_segment(p, ty, 5, five_i + (pk,), u)
    five = cells(next(ln for ln in L[ty:ty + 60] if label(ln) == "Total net revenues"))
    assert (tot[0], tot[1]) == (b["rev"], a["rev"]), (q, tot)
    assert all(abs(sum(v[k] for v in seg.values()) - tot[k]) <= 2.6 * u for k in (0, 1)), (q, seg, tot)
    key = f"Q{n} FY{(fy - 1) % 100:02d}"
    assert abs(SALES[key] - a["rev"]) <= (0 if key[-2:] in ("08", "09", "10") else 501), (q, SALES[key], a["rev"])
    SALES[q] = b["rev"]
    x1 = cells(row(p, "Gross Merchandise Volume (excluding vehicles)", 5)[0])
    x2 = cells(row(p, "Vehicles Gross Merchandise Volume", 5)[0])
    tpv, act = cells(row(p, "Net total payment volume", 5, ty)[0]), cells(row(p, "Active Users", 5, ty)[0])
    assert all(len(x) == 5 for x in (x1, x2, tpv, act)), q
    gmv, gmv0 = x1[five_i[0]] + x2[five_i[0]], x1[five_i[1]] + x2[five_i[1]]
    bs = next(k for k, ln in enumerate(L) if ln.startswith("Unaudited Condensed Consolidated Balance Sheet"))
    c0 = 0 if latest_first else 1
    assert (QEND[n].split()[0] in L[bs + 1].split(" | ")[c0]) and str(fy) in L[bs + 1].split(" | ")[c0], (q, L[bs + 1])
    ub = unit(L[bs:bs + 5])
    cash = sum(row(p, x, 2, bs, bs + 32)[1][c0] for x in ("Cash and cash equivalents", "Short-term investments", "Long-term investments")) * ub
    sd, ld = (opt(p, x, 2, bs, bs + 36) for x in ("Short-term debt", "Long-term debt"))
    debt = [f"{nm} debt {M(v[1][c0] * ub)}" for nm, v in (("short-term", sd), ("long-term", ld)) if v[0]]
    fx = re.search(r"For the three-month period ended [A-Z][a-z]+ \d+, \d{4}, foreign currency movements [^|]*?net revenues[^|]*?by approximately \$[\d.]+ million(?: and \$[\d.]+ million, respectively)?", text(p))
    assert (fx is not None) == (fy <= 2011), q
    raw = dict(sales_k=b["rev"], sales_prior_k=a["rev"], sales_prev_q_k=five[pk] * u, gross_profit_k=b["gp"], gross_profit_prior_k=a["gp"],
               op_income_k=b["op"], op_income_prior_k=a["op"], opex_k=b["opex"], opex_prior_k=a["opex"], gmv_m=gmv, gmv_prior_m=gmv0)
    gm, gm0, om, om0 = b["gp"] / b["rev"] * 100, a["gp"] / a["rev"] * 100, b["op"] / b["rev"] * 100, a["op"] / a["rev"] * 100
    notes = [NOTES[q]] if q in NOTES else []
    if q in ("Q2 FY11", "Q2 FY12"):
        dv = row(p, ("Loss on divested business", "Gain (loss) on divested business", "Gain on divested business"), 2)[1][0] * u
        assert f"{M(abs(dv))}" in NOTES[q], (q, dv)
    if q in XSK:
        notes.append(f"Skype, sold on November 19, 2009, is in the year-ago revenues; '{quote(p, XSK[q])}'")
    if q in ("Q2 FY11", "Q3 FY11"):
        notes.append("GSI Commerce is in the figures from June 17, 2011")
    if b["restr"] > 0:
        notes.append(f"restructuring {M(b['restr'])} in operating income, not in the expense signal")
    show = [(s, v) for s, v in seg.items() if s != "Eliminations" and (v[0] or v[1])]
    yoy = lambda v: f" ({pct(v[1], v[0]):+.0f}%)" if v[1] else " (none a year before)"
    parts = ", ".join(f"{s} {M(v[0])}{yoy(v)}" if v[0] else f"{s} none (against {M(v[1])})" for s, v in show)
    pr = dict(quarter=q, q=n, fy=fy, published=pub, source=sid, release=f"{sid}, released after the close of {at[:10]}", raw=raw,
              sales_b=round(b["rev"] / 1e6, 4), sales_pct=r1(pct(a["rev"], b["rev"])), seq_pct=r1(pct(five[pk] * u, b["rev"])),
              gmv_b=round(gmv / 1000, 3), gmv_pct=r1(pct(gmv0, gmv)), gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100),
              op_margin=r2(om), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(a["opex"], b["opex"])),
              opex_gap_pp=r1(pct(a["opex"], b["opex"]) - pct(a["rev"], b["rev"])), eps_q=eps, eps_q_prior=eps0, diluted_shares_m=shares / 1000,
              cash_b=round(cash / 1e6, 3), debt_note=" and ".join(debt) if debt else "no line for borrowings on the release's balance sheet",
              sales_note=f"{M(b['rev'])} against {M(a['rev'])}; {parts}" + (f"; '{quote(p, fx.group(0))}'" if fx else ""),
              gmv_note=(f"gross merchandise volume ${gmv:,.0f}M against ${gmv0:,.0f}M (${x1[five_i[0]]:,.0f}M without vehicles and ${x2[five_i[0]]:,.0f}M of vehicles); net total "
                        f"payment volume ${tpv[five_i[0]]:,.0f}M against ${tpv[five_i[1]]:,.0f}M ({pct(tpv[five_i[1]], tpv[five_i[0]]):+.0f}%); active users "
                        f"{act[five_i[0]]:g}M against {act[five_i[1]]:g}M"),
              eps_note=f"GAAP diluted EPS {E(eps)} against {E(eps0)}", shares_note=f"{shares / 1000:,.1f}M diluted shares", note="; ".join(notes),
              next_print=f"{nextq(q)} release, for the quarter ending {QEND[n % 4 + 1]}, {fy + (n == 4)}")
    if n == 4:
        Y, Y0 = (2, 3) if latest_first else (3, 2)
        g, g0 = col(Y), col(Y0)
        c, big = ONE[fy]["net_items_k"], ONE[fy]["largest_benefit_alone"] and ONE[fy]["largest_benefit_alone"]["more_than_double"]
        pre = g["pre"] + (c if big else 0)
        fe = e[1][Y]
        pr["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=fe, revenue_usd_b=g["rev"] / 1e6, diluted_shares_m=sh[Y] * u / 1000,
                               normalization_note=(kept_note(fy, fe) if big else f"FY{fy % 100:02d} ${fe:.2f}") + f" (as reported in the {q} release)",
                               op_margin=r2(g["op"] / g["rev"] * 100), op_margin_note=f"{M(g['op'])} of {M(g['rev'])} ({q} release)", op_margin_like=r2(g["op"] / g["rev"] * 100),
                               pretax_margin=r2(pre / g["rev"] * 100),
                               pretax_margin_note=f"income before income taxes {M(g['pre'])}" + (f" without the {M(-c)} of net gains among the listed one-off items" if big else ""),
                               gross_margin=r2(g["gp"] / g["rev"] * 100), sales_growth=r1(pct(g0["rev"], g["rev"])),
                               tax_rate=round(-g["tax"] / pre, 4), tax_note=f"provision {M(-g['tax'])} over the same pre-tax income")
        z = FIVE[fy][fy]
        assert abs(g["rev"] - z["rev"]) < 1 and fe == z["eps"] and abs(sh[Y] * u - z["shares_k"]) < 1, q
    S["prints"].append(pr)

    # the guidance table and its two sentences
    i = next(k for k, ln in enumerate(L) if ln.startswith("The guidance figures provided below"))
    kq = next(k for k in range(i, i + 8) if L[k].startswith("Three Months End"))
    nq = nextq(q)
    head = L[kq] + " " + L[kq + 1]
    assert f"{QEND[int(nq[1])]}, 20{nq[-2:]}" in head, (q, head)
    ky = next((k for k in range(kq + 1, kq + 12) if L[k].startswith("Twelve Months End")), None)
    assert (ky is None) == (q == "Q3 FY13"), q

    def grow(k, labs):
        ln = next(x for x in L[k:k + 6] if x.split(" | ")[0] in labs)
        note(p, ln)
        v = [float(x.replace(",", "")) for x in re.findall(r"[\d,]*\.?\d+", " | ".join(ln.split(" | ")[1:]))]
        assert len(v) == 4, ln
        return ln, v

    lv, eq = grow(kq, ("Revenues", "Net Revenue")), grow(kq, ("Diluted EPS",))
    assert lv[1][:2] == lv[1][2:], q
    sent = [m.group(0) for ln in L[:i] for m in [re.search(r"(?:eBay|[Tt]he company) (?:now )?(?:estimates|expects) (?:full year 2010 )?net revenues in the range of .*?(?:billion|million)(?=,? (?:with|representing)|\.)"
                                                          r"(?:,? representing growth of \d+% to \d+% (?:excluding the 2009 impact of Skype|compared to [a-z ]*2009, excluding Skype))?", ln)] if m]
    sent = [s for s in sent if "to $" in s or " - $" in s or "- $" in s]
    assert len(sent) == (1 if ky is None else 2), (q, sent)
    if "full year" in sent[0]:             # the Q2 FY10 release gives the year first
        sent.reverse()
    assert all(abs(x - y) <= 1.01 for x, y in zip(figures(sent[0]), lv[1])), (q, sent[0], lv[1])
    prior = five[pk + (2 if latest_first else -2)] * u / 1000        # the release's own five-quarter row: the quarter a year before the guided one
    assert abs(prior * 1000 - SALES[f"Q{nq[1]} FY{int(nq[-2:]) - 1:02d}"]) <= (0 if u == 1 else 501), (q, prior)
    g = dict(fy=2000 + int(nq[-2:]), published=pub, source=sid, doc=f"{q} release, {at[:10]}", quarter=nq, level_m=lv[1][:2], prior_label=f"Q{nq[1]} FY{int(nq[-2:]) - 1:02d}",
             prior_sales_m=prior, yoy_pct=[r1(pct(prior, x)) for x in lv[1][:2]], quote=quote(p, sent[0]), eps_q_gaap=eq[1][:2], eps_q_non_gaap=eq[1][2:])
    if q in QNOTE:
        g["quarter_note"] = quote(p, QNOTE[q])
    if ky is not None:
        assert f"December 31, {g['fy']}" in L[ky] + " " + L[ky + 1], q
        rv, ep = grow(ky, ("Revenues", "Net Revenue")), grow(ky, ("Diluted EPS",))
        assert all(abs(x - y) <= 1.01 for x, y in zip(figures(sent[1]), rv[1])), (q, sent[1], rv[1])
        g.update(rev_guide_m=rv[1][:2], rev_quote=quote(p, sent[1]), eps_guide=ep[1][:2], eps_row=ep[0], eps_non_gaap=ep[1][2:])
        if q in GAIN_ROW:
            base = next(x for x in GUIDES if x["doc"].startswith("Q1 FY11"))
            g["eps_guide_note"] = (f"the range holds '{quote(p, GAIN_ROW[q])}'; the April range, before it, was ${base['eps_guide'][0]:.2f}-{base['eps_guide'][1]:.2f}")
    GUIDES.append(g)
    if q == "Q2 FY12":        # the 8-K of July 20, 2012: the same revenue ranges, new EPS ranges
        x = P["eps_july_2012"]
        s1 = quote(x, "eBay expects net revenues in the range of $3,300 - $3,400 million, which is unchanged from the amounts in the company’s July 18, 2012 earnings release.")
        s2 = quote(x, "eBay expects net revenues in the range of $13,800 - $14,100 million, which is unchanged from the amounts in the company’s July 18, 2012 earnings release.")
        e1 = quote(x, "eBay now expects GAAP earnings per diluted share in the range of $0.41 - $0.43 and non-GAAP earnings per diluted share in the range of $0.52 - $0.54.")
        e2 = quote(x, "eBay now expects GAAP earnings per diluted share in the range of $1.89 - $1.94 and non-GAAP earnings per diluted share in the range of $2.28 - $2.33.")
        two = lambda s: [float(v) for v in re.findall(r"\$(\d\.\d\d)", s)]
        assert figures(s1) == g["level_m"] and figures(s2) == g["rev_guide_m"]
        GUIDES.append(dict(g, published="2012-07-23", source=ID["eps_july_2012"], doc="8-K of 2012-07-20", updates=sid, quote=s1, rev_quote=s2,
                           eps_q_gaap=two(e1)[:2], eps_q_non_gaap=two(e1)[2:], eps_guide=two(e2)[:2], eps_non_gaap=two(e2)[2:], eps_row=e2,
                           eps_guide_note="updated for the interest on a $3 billion debt offering; the range of July 18 was $1.91-1.96"))
P_ = {p["quarter"]: p for p in S["prints"]}
for g in GUIDES:
    if g["quarter"] in P_:
        assert abs(g["prior_sales_m"] - P_[g["quarter"]]["raw"]["sales_prior_k"] / 1000) < 0.51, g["quarter"]
S["guides"] += GUIDES

# ── notices (words, or an effect, that set no field) and the day each open notice of 2008-2009 is overtaken ──────────────────────────────────
for k, until, s, intro in (
        ("q3_2010_words", "next print", "it expects its third quarter 2010 results to be near the high end of the net revenues and earnings per share guidance ranges previously announced on July 21, 2010",
         "on September 21, 2010 the company said {q}: words, so the numeric ranges stand"),
        ("plan_2013", "end", "Total company revenues are expected to reach $13 billion to $15 billion in 2013, up from $9.2 billion in 2010, led by continued innovation in both of the company’s core businesses.",
         "the outlook of February 10, 2011 is for 2013 ({q}), so it sets no field of the current year"),
        ("gsi_deal", "gsi_close", "have a negative impact of $0.30 - $0.34 to its 2011 GAAP EPS guidance, including a GAAP charge primarily related to the divested GSIC businesses",
         "on March 28, 2011 the company agreed to buy GSI Commerce, which it expects to {q}: an effect that assumes the closing, not a range, so it sets no field"),
        ("gsi_close", "next print", "On June 17, 2011, eBay Inc., a Delaware corporation (the “Company”), completed its acquisition of GSI Commerce, Inc.",
         "the purchase of GSI Commerce closed ('{q}'); the latest release does not include it")):
    p = P[k]
    quote(p, s)
    S["notices"].append(dict(id=k, published=OTHER[k][2], source=ID[k], until=until, text=intro.format(q=s if k == "gsi_close" else f"'{s}'")))
S["notice_ends"] = [
    dict(id="skype_close", published=REL["Q4 FY09"][1], source=ID["Q4 FY09"], reason="the release reports the quarter of the closing"),
    dict(id="plan_2011", published=REL["Q4 FY10"][1], source=ID["Q4 FY10"], reason="the release guides 2011 itself"),
    dict(id="plan_2013", published=REL["Q4 FY12"][1], source=ID["Q4 FY12"], reason="the release guides 2013 itself")]

# ── the price tables of the four 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────────────────
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    q4, y = {}, None
    i = next(k for k, ln in enumerate(L) if ln.startswith("First Quarter | "))
    for ln in L[i - 3:i + 14]:
        m = re.search(r"Year [Ee]nded December 31, (\d{4})", ln)
        y = m.group(1) if m else y
        m = re.match(r"(First|Second|Third|Fourth) Quarter \| ([\d.]+) \| ([\d.]+)", ln)
        if m:
            note(p, ln)
            q4[f"{y}Q{['First', 'Second', 'Third', 'Fourth'].index(m.group(1)) + 1}"] = [float(m.group(2)), float(m.group(3))]
    assert set(q4) == {f"{z}Q{k}" for z in (fy - 1, fy) for k in range(1, 5)}, (fy, q4)
    S["printed_prices"][ID[fy]] = dict(filed=TENK[fy][1], quarters=q4)

new = json.dumps(S, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_ebay_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    same = COMMITTED == new
    print("EBAY.json", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print("wrote", OUT, f"{len(S['prints'])} prints, {len(S['guides'])} guides, {len(S['history_vintages'])} vintages, {sum(map(len, CHECKLIST.values()))} strings to check")
