#!/usr/bin/env python3
"""
Extend retro/facts/EBAY.json with the facts of 2014-2017, from eBay Inc.'s own filings (CIK 1065088).

    python3 retro/tools/edgar.py index 1065088 DIR
    python3 retro/tools/edgar.py fetch 1065088 DIR --from 2013-10-01 --to 2018-02-06 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/ebay/gen_ebay_2014.py DIR            # appends to retro/facts/EBAY.json, writes DIR/checklist_ebay_2014.json
    python3 -I retro/generators/ebay/gen_ebay_2014.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_ebay_2014.json

The 2008-2013 sheet (gen_ebay.py, then gen_ebay_2010.py) is taken out of the committed sheet and must have its original bytes (BASE_SHA);
every new fact is appended after it. The readers are gen_ebay.py's own. Growth rates, margins and tests are computed here, never typed. Run
with python3 -I: the filings are untrusted input and are only read as text.

Layout changes handled here: every figure is in $ millions (stored in the '_k' fields times 1,000); merchandise volume is printed without
vehicles alone from the Q1 FY14 release; income is split into continuing and discontinued operations from the Q2 FY15 release (the
enterprise unit, then PayPal); the guidance table drops its revenue row from Q2 FY15 to Q2 FY16, so revenue ranges are read from the sentences.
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

BASE_CUT = "2013-12-31"
BASE_SHA = "f0b99323fc03da6169e6da0cf9ccceff184948330ac20c2a4862aa5c6af17a0a"
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
S = json.loads(COMMITTED)
old = lambda x: x["published"] <= BASE_CUT
S["sources"] = {k: v for k, v in S["sources"].items() if old(v)}
for k in ("history_vintages", "prints", "guides", "notices", "notice_ends", "distributions"):
    S[k] = [x for x in S[k] if old(x)]
S.pop("print_recasts", None)
S["one_off_tests"] = {y: t for y, t in S["one_off_tests"].items() if y.isdigit() and int(y) <= 2012}
S["printed_prices"] = {k: t for k, t in S["printed_prices"].items() if t["filed"] <= BASE_CUT}
assert hashlib.sha256((json.dumps(S, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a fact of 2008-2013 differs from the sheet gen_ebay_2010.py wrote"

# ── sources, in the order they were published ─────────────────────────────────────────────────────────────────────────────────────────
TENK = {2013: ("0001065088-14-000010", "2014-02-03", "2014-01-31 16:06"), 2014: ("0001065088-15-000054", "2015-02-06", "2015-02-05 19:54"),
        2015: ("0001065088-16-000265", "2016-02-02", "2016-02-01 17:30"), 2016: ("0001065088-17-000007", "2017-02-07", "2017-02-06 17:09")}
REL = {"Q4 FY13": ("0001065088-14-000004", "2014-01-23", "2014-01-22 16:22"), "Q1 FY14": ("0001065088-14-000058", "2014-04-30", "2014-04-29 16:20"),
       "Q2 FY14": ("0001065088-14-000117", "2014-07-17", "2014-07-16 16:29"), "Q3 FY14": ("0001065088-14-000154", "2014-10-16", "2014-10-15 16:16"),
       "Q4 FY14": ("0001065088-15-000017", "2015-01-22", "2015-01-21 16:26"), "Q1 FY15": ("0001065088-15-000113", "2015-04-23", "2015-04-22 16:17"),
       "Q2 FY15": ("0001065088-15-000182", "2015-07-16", "2015-07-16 07:41"), "Q3 FY15": ("0001065088-15-000247", "2015-10-22", "2015-10-21 16:17"),
       "Q4 FY15": ("0001065088-16-000262", "2016-01-28", "2016-01-27 16:02"), "Q1 FY16": ("0001065088-16-000294", "2016-04-27", "2016-04-26 16:19"),
       "Q2 FY16": ("0001065088-16-000314", "2016-07-21", "2016-07-20 16:16"), "Q3 FY16": ("0001065088-16-000328", "2016-10-20", "2016-10-19 16:20"),
       "Q4 FY16": ("0001065088-17-000003", "2017-01-26", "2017-01-25 16:38"), "Q1 FY17": ("0001065088-17-000010", "2017-04-20", "2017-04-19 16:23"),
       "Q2 FY17": ("0001065088-17-000026", "2017-07-21", "2017-07-20 16:21"), "Q3 FY17": ("0001065088-17-000048", "2017-10-19", "2017-10-18 16:22")}
OTHER = {
    "segments_2014": ("0001065088-14-000122", "EX-99.2*.rows.txt", "2014-07-21", "2014-07-18 16:44", "eBay financial statements of fiscal 2011-2013 on the segments of 2014 (8-K of July 18, 2014, exhibit 99.2)"),
    "sep_plan": ("0000898822-14-000400", "8-K__*.rows.txt", "2014-10-06", "2014-10-03 17:12", "eBay 8-K of October 3, 2014: the board approves a plan to separate PayPal (item 8.01)"),
    "q4_2014_fix": ("0001065088-15-000052", "8-K__*.rows.txt", "2015-02-06", "2015-02-05 19:42", "eBay 8-K of February 5, 2015: the fourth quarter and full year 2014 adjusted (item 2.02)"),
    "sep_set": ("0001193125-15-240245", "EX-99.2*.rows.txt", "2015-06-30", "2015-06-30 08:36", "eBay press release of June 26, 2015: the terms of the PayPal distribution (8-K exhibit 99.2)"),
    "sep_done": ("0001193125-15-257121", "8-K__*.rows.txt", "2015-07-21", "2015-07-20 17:24", "eBay 8-K of July 20, 2015: the distribution of PayPal completed (item 2.01)"),
    "recast_2015": ("0001065088-15-000227", "EX-99.1*.rows.txt", "2015-08-17", "2015-08-14 16:31", "eBay statements of the six quarters to June 30, 2015 without PayPal (8-K exhibit 99.1)"),
    "eps_nov_2016": ("0001065088-16-000338", "8-K__*.rows.txt", "2016-11-04", "2016-11-03 17:09", "eBay 8-K of November 3, 2016: the GAAP EPS ranges updated for a share sale (item 7.01)"),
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
for n, (pub, at, acc, kind, key) in enumerate(sorted(ALL), 51):
    u = IDX[acc][1]
    assert u[14:16] == at[14:16] and (int(u[11:13]) - int(at[11:13])) % 24 in (4, 5), (acc, u, at)
    sid = ID[key] = f"EB{n}"
    assert sid not in S["sources"]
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


# ── the five-year tables of the fiscal 2013 to 2016 10-Ks ──────────────────────────────────────────────────────────────────────────────
FIVE = {}
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    h = next(k for k, ln in enumerate(L) if ln.startswith("Consolidated Statement of Income Data"))
    ys = [int(re.sub(r"\D*\(.*", "", c)) for c in L[h - 2].split(" | ")]
    assert ys == list(range(fy, fy - 5, -1)) and "In millions" in L[h - 1], (fy, ys)
    note(p, L[h - 2])
    g = {k: row(p, lab, 5, h, h + 9)[1] for k, lab in (("rev", "Net revenues"), ("gp", "Gross profit"), ("op", "Income from operations"),
         ("pre", ("Income before income taxes", "Income from continuing operations before income taxes")), ("net", ("Net income", "Income (loss) from continuing operations")))}
    e = row(p, "Diluted", 5, h, h + 11)
    sh = row(p, "Diluted", 5, L.index(e[0], h) + 1, h + 15)[1]
    FIVE[fy] = {y: dict({k: v[j] * U for k, v in g.items()}, eps=e[1][j], shares_k=sh[j] * U) for j, y in enumerate(ys)}
    for y, d in FIVE[fy].items():
        assert abs(d["net"] / d["shares_k"] - d["eps"]) < 0.0072, (fy, y)
V0 = S["history_vintages"][-1]
for y in range(2009, 2013):                 # the fiscal 2013 10-K repeats the years of the sheet before it (whole millions)
    d = FIVE[2013][y]
    assert abs(d["rev"] / 1e6 - V0["revenue_usd_b"][str(y)]) < 0.00051 and d["eps"] == V0["eps_normalized"][str(y)] and abs(d["shares_k"] / 1000 - V0["diluted_shares_m"][str(y)]) < 0.51, y
for a, b in ((2013, 2014), (2015, 2016)):   # and two pairs of 10-Ks on the same basis repeat each other (2013's $1.58 is $1.57 in the fiscal 2016 10-K)
    for y in set(FIVE[a]) & set(FIVE[b]):
        for k in ("rev", "gp", "op", "pre", "net", "eps", "shares_k"):
            assert abs(FIVE[a][y][k] - FIVE[b][y][k]) <= (0.0101 if (k, y) == ("eps", 2013) else 0), (a, y, k)
CONT = {2015, 2016}                         # the 10-Ks whose five years are continuing operations, without PayPal and the enterprise unit
assert all(FIVE[2015][y]["rev"] < 0.6 * FIVE[2014][y]["rev"] for y in range(2011, 2015))

# ── the one-off tests (the test and its mirror) on every one-off line of the releases' net income reconciliations, charges less benefits ─────
ITEMS = {2013: ("Q4 FY13", {"acquisition related expense": "Acquisition related transaction expenses", "restructuring": "Restructuring", "the gain on an investment": "Gain on investment",
                            "the gain on a divested business": "(Gain) Loss on divested business"}),
         2014: ("Q4 FY14", {"the separation": "Separation", "other significant items, the tax charge on foreign earnings the largest": "Other significant gains, losses or charges"}),
         2015: ("Q4 FY15", {"the separation": "Separation", "restructuring and acquisition related expense": "Restructuring and acquisition related", "gains on investments": "Gains or losses on investments"}),
         2016: ("Q4 FY16", {"the separation": "Separation", "other significant items": "Other significant gains, losses or charges", "gains on investments": "Gains or losses on investments",
                            "the tax benefit on the stepped-up basis of intangible assets": "Tax effect of step-up of intangible assets basis"})}
ONE, S1 = {}, S["one_off_tests"]


def tested(net, it):
    c = sum(it.values())                                # above zero: net charges; below: net benefits
    wo = net + c
    bad = (c > 0 and c > net and net < 0.5 * wo) or (c < 0 and -c > wo)
    return dict(items_k=it, net_items_k=c, net_income_k=net, net_income_without_k=wo, kept=not bad)


for y, (q, labs) in ITEMS.items():
    p, L = P[q], lines(P[q])
    h = next(k for k, ln in enumerate(L) if ln.startswith("Reconciliation of GAAP Operating Margin"))
    it = {}
    for nm, lab in labs.items():
        ln = next(x for x in L[h:h + 34] if label(x) == lab and cells(x))
        note(p, ln)
        v = cells(ln)
        it[nm] = v[2 if len(v) == 4 else 1] * U       # 2014's row of other items has two figures only: the quarter's and the year's
        assert len(v) == 4 or (y == 2014 and len(v) == 2), (y, ln)
    net = row(p, ("GAAP net income", "GAAP net income from continuing operations"), 4, h, h + 30)[1][2] * U
    assert net == (-41000 if y == 2014 else FIVE[y][y]["net"]), (y, net)
    ONE[y] = S1[str(y)] = dict(source=ID[q], published=REL[q][1], **tested(net, it))
    ONE[y]["verdict"] = {2014: "left out: the listed charges exceed the year's income, a net loss of $41M", 2016: "left out: the listed benefits exceed the income without them"}.get(
        y, "kept: every listed one-off item, charges less benefits, before tax")
    assert ONE[y]["kept"] == (y in (2013, 2015)), (y, ONE[y])
FIX = P["q4_2014_fix"]
fx1 = row(FIX, "Net income (loss)", 6)[1]
assert fx1 == [936.0, 87.0, 1023.0, -41.0, 87.0, 46.0] and FIVE[2014][2014]["net"] == 46000
S1["2014_as_adjusted"] = dict(source=ID["q4_2014_fix"], published=OTHER["q4_2014_fix"][2], **tested(46000, ONE[2014]["items_k"]), verdict="left out: the listed charges are many times the year's $46M")
assert not S1["2014_as_adjusted"]["kept"]
S1["2014_continuing"] = dict(source=ID[2015], published=TENK[2015][1], net_income_k=FIVE[2015][2014]["net"], kept=False, verdict="left out: a loss from continuing operations after the same tax charge")
# fiscal 2011 and 2012 again on the continuing basis of the fiscal 2015 10-K, whose own note says which items its 2011 column still holds (the ABT 2012 rule)
Q2011 = quote(P[2015], "The consolidated statement of income data for the year ended December 31, 2011 includes a loss on a divested business of $0.3 billion and a gain on the sale of a 30% equity "
                       "interest in Skype of approximately $1.7 billion.")
for y in (2011, 2012):
    t = tested(FIVE[2015][y]["net"], S1[str(y)]["items_k"])
    S1[f"{y}_continuing"] = dict(source=ID[2015], published=TENK[2015][1], **t, verdict="left out: the listed benefits exceed the income without them on the restated basis" if y == 2011 else "kept")
    assert t["kept"] == (y == 2012), (y, t)
two = {k: v for k, v in S1["2011"]["items_k"].items() if k in ("the gain on the sale of the Skype stake", "the loss on a divested business")}
assert len(two) == 2 and not tested(FIVE[2015][2011]["net"], two)["kept"]      # the two items the 10-K's note names give the same verdict alone
S1["2013_continuing"] = dict(source=ID[2015], published=TENK[2015][1], **tested(FIVE[2015][2013]["net"], ONE[2013]["items_k"]), verdict="kept")
assert S1["2013_continuing"]["kept"]

TAX14 = 3039000                             # the discrete charge, by the footnote of the Q1 FY14 release
quote(P["Q1 FY14"], "Includes the effect of other significant gains, losses or charges adjustment of $3,039 million as this is a tax related adjustment to GAAP net income (loss).")
Q_TAX14 = quote(P["Q1 FY14"], "The company recorded a discrete tax charge of approximately $3.0 billion taken on $9.0 billion of foreign earnings from the prior years that were previously not subject to U.S. tax.")
STEP16 = -ONE[2016]["items_k"]["the tax benefit on the stepped-up basis of intangible assets"]
GAIN16 = -ONE[2016]["items_k"]["gains on investments"]
Q_STEP16 = quote(P["Q4 FY16"], "a $4.6 billion income tax benefit related to a legal structure realignment")
KEPT09 = next(x for x in V0["normalization"].split("; ") if x.startswith("FY09 $1.83 holds"))
KEPT11 = next(x for x in V0["normalization"].split("; ") if x.startswith("FY11 $2.46 holds"))
OUT07 = next(x for x in V0["normalization"].split("; ") if x.startswith("FY2007 is left out"))
OUT14 = {"R": f"FY14 is left out: GAAP $(0.03), a net loss of $41.0M after listed one-off charges of {M(ONE[2014]['net_items_k'])}, nearly all of it a tax charge on foreign earnings of prior years (the one-off test)",
         2014: f"FY2014 is left out: GAAP $0.04, net income of $46.0M after listed one-off charges of {M(ONE[2014]['net_items_k'])}, nearly all of it a tax charge on foreign earnings of prior years (the one-off test)",
         2015: "FY2014 is left out: GAAP $(0.69) from continuing operations, a loss after a tax charge of about $3.0B on foreign earnings of prior years (the one-off test)"}
OUT14[2016] = OUT14[2015]
t = S1["2011_continuing"]
OUT11 = (f"FY2011 is left out on the continuing basis (GAAP $2.11): its listed one-off items net to {M(-t['net_items_k'])} of gains before tax, the sale of the Skype stake the largest, more than the "
         f"{M(t['net_income_without_k'])} of income without them (the one-off test)")
t = ONE[2016]
OUT16 = (f"GAAP $6.37 from continuing operations holds listed one-off benefits of {M(-t['net_items_k'])}, a tax benefit of {M(STEP16)} and gains on investments of {M(GAIN16)} the largest, more than the "
         f"{M(t['net_income_without_k'])} of income without them (the one-off test)")


# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
DIV = "We have never paid cash dividends on our stock and do not anticipate paying cash dividends in the foreseeable future."
RIVALS = {2013: "We encounter vigorous competition in our businesses from numerous sources.", 2015: "We encounter vigorous competition in our business from numerous sources."}
RIVALS[2014], RIVALS[2016] = RIVALS[2013], RIVALS[2015]
WORDS = {
    2013: dict(business="We enable commerce through three reportable segments: Marketplaces, Payments and Enterprise.",
               buyback="In addition, in January 2014, our board of directors authorized an additional $5 billion stock repurchase program."),
    2014: dict(business="We enable commerce through three reportable segments: Marketplaces, Payments and Enterprise.",
               buyback="In addition, in January 2015, our board of directors authorized an additional $2 billion stock repurchase program, with no expiration from the date of authorization."),
    2015: dict(business="eBay Inc. is a global commerce leader including our Marketplace, StubHub and Classifieds platforms.",
               buyback="In June 2015, our Board authorized an additional $1 billion stock repurchase program, with no expiration from the date of authorization."),
    2016: dict(business="eBay Inc. is a global commerce leader, which includes our Marketplace, StubHub and Classifieds platforms.",
               buyback="In June 2015, our Board authorized an additional $1 billion stock repurchase program and in July 2016, our Board authorized an additional $2.5 billion stock repurchase program.")}
CYCLE = {fy: "Our operations and performance depend significantly on global and regional economic conditions." for fy in (2014, 2015, 2016)}
CYCLE[2013] = "The economic downturn resulted in reduced buyer demand and reduced selling prices"
ONLINE = "find, buy, sell and pay for similar items through a variety of competing online, mobile and offline channels"
LINE = {2013: "online marketplaces, payments (PayPal) and commerce services (Enterprise)", 2015: "online marketplaces, tickets (StubHub) and classifieds"}
LINE[2014], LINE[2016] = LINE[2013], LINE[2015]
CLOUD = {2014: ("the FY2014 10-K uses the word cloud for tools eBay itself offers ('{q}')",
                "In 2015, eBay Enterprise will launch its Commerce Marketing Platform, a suite of cloud-based marketing solutions"),
         2015: ("the FY2015 10-K uses the word cloud in an accounting note alone ('{q}')", "In 2015, the FASB issued new guidance related to accounting for fees paid in a cloud computing arrangement.")}
SEG = ("Marketplaces", "Payments", "GSI", "Enterprise", "Corporate and other", "Marketplace", "StubHub", "Classifieds", "StubHub, Corporate and other")


def by_segment(path, start, n, col):
    """Net revenues by segment from the table by type: the blocks (transaction; marketing services and other) summed, columns col."""
    L, tot = lines(path), {}
    for k in range(start, start + 60):
        lab = label(L[k])
        if lab == "Total net revenues":
            t = cells(L[k])
            note(path, L[k])
            return {s: [x * U for x in v] for s, v in tot.items()}, [t[c] * U for c in col]
        if (lab in SEG or lab.startswith("Elimination")) and cells(L[k]):
            c = cells(L[k])
            assert len(c) == n, (path, L[k])
            note(path, L[k])
            s = "Eliminations" if lab.startswith("Elim") else "Corporate and other" if "Corporate" in lab else lab
            tot[s] = [a + (c[j] or 0) for a, j in zip(tot.get(s, [0] * len(col)), col)]
    raise AssertionError((path, "no total under the table by type"))


VINT, SEGS = {}, {}
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    t = text(p).lower()
    assert "cyclical" not in t and "streaming" not in t and not re.search(r"\b(oil|coal|gas)\b", t), fy
    assert ("cloud" in t) == (fy in CLOUD), (fy, "cloud")
    d, d0, cont = FIVE[fy][fy], FIVE[fy][fy - 1], fy in CONT
    if cont:                                # the note's table: the last 'Net transaction revenues:' block with the years alone
        st = max(k for k, ln in enumerate(L) if ln.startswith("Net transaction revenues:") and len(cells(L[k + 1])) == 3)
    else:
        st = next(k for k, ln in enumerate(L) if ln.startswith("Net Revenues by Type:"))
    seg, tot = by_segment(p, st, 3, (0, 1))
    assert tot == [d["rev"], d0["rev"]] and all(abs(sum(v[k] for v in seg.values()) - tot[k]) < 1 for k in (0, 1)), (fy, seg, tot)
    SEGS[fy] = seg
    cf = row(p, "Net cash provided by continuing operating activities" if cont else "Net cash provided by operating activities", 3)[1][0] * U
    cx, rp = row(p, "Purchases of property and equipment", 3)[1][0] * U, -row(p, "Repurchases of common stock", 3)[1][0] * U
    k0 = next(k for k, ln in enumerate(L) if label(ln) in ("Provision for income taxes", "Income tax benefit (provision)") and len(nums(ln)) == 3 and k > 800 and abs(d["pre"] + nums(ln)[0] * U - d["net"]) < 1)
    tax = -nums(L[k0])[0] * U
    note(p, L[k0])
    w = {k: quote(p, v) for k, v in WORDS[fy].items()}
    quote(p, DIV), quote(p, RIVALS[fy]), quote(p, CYCLE[fy])
    years = range(fy - 9, fy + 1)
    src = {y: max([f for f in FIVE if f <= fy and y in FIVE[f]] or [0]) for y in years}      # 0: a year older than these tables, from the 2008-2013 sheet
    out = [y for y in years if y in ({2007, 2014} if not cont else {2007, 2011, 2014, 2016})]
    pick = lambda y, k0, k1, div: V0[k0][str(y)] if not src[y] else FIVE[src[y]][y][k1] / div
    ids = [ID[f] for f in sorted({f for f in src.values() if f}, reverse=True)]
    older = {v["published"]: v["sources"][0] for v in S["history_vintages"]}
    older.update({"2005-02-28": "EB7", "2006-02-24": "EB8", "2007-02-28": "EB9"})
    ids += sorted({older[V0["shares_published"][str(y)]] for y in years if not src[y]}, key=lambda s: -int(s[2:]))
    pubs = lambda y, k0: TENK[src[y]][1] if src[y] else V0[k0][str(y)]
    basis = ("GAAP diluted EPS before the cumulative effect of accounting changes, to the cent as printed, each year from the latest 10-K that reports it" if not cont else
             f"GAAP diluted EPS to the cent as printed, each year from the latest 10-K that reports it: from continuing operations, without PayPal and the enterprise unit, from FY{min(y for y in years if src[y] in CONT)} on; "
             "as the earlier 10-Ks print them, with PayPal, for the years before")
    outs = "; ".join([OUT07] + ([KEPT09] if 2009 in years else []) + ([KEPT11] if not cont else [OUT11]) + ([OUT14[fy]] if fy >= 2014 else []) + ([f"FY2016 is left out: {OUT16}"] if fy == 2016 else []))
    pre_like, tax_like = d["pre"] - (GAIN16 if fy == 2016 else 0), tax - (TAX14 if fy == 2014 else 0) + (STEP16 if fy == 2016 else 0)
    ex = {"2007": V0["eps_excluded"]["2007"]}
    if fy >= 2014:
        ex["2014"] = dict(gaap=FIVE[src[2014]][2014]["eps"], reason="the one-off test", tax_charge_k=TAX14, net_income_k=FIVE[src[2014]][2014]["net"])
    if cont:
        ex["2011"] = dict(gaap=2.11, reason="the one-off test on the restated basis", net_benefits_k=-S1["2011_continuing"]["net_items_k"], net_income_k=FIVE[src[2011]][2011]["net"])
    if fy == 2016:
        ex["2016"] = dict(gaap=6.37, reason="the one-off test", net_benefits_k=-ONE[2016]["net_items_k"], net_income_k=d["net"])
    groups = [[s, round(x[0] / 1e6, 6), None if not x[1] else r1(pct(x[1], x[0]))] for s, x in seg.items() if x[0] > 0 and s not in ("Eliminations", "Corporate and other")]
    v = dict(published=TENK[fy][1], published_note=f"FY{fy} 10-K", fiscal_year="the calendar year", company="eBay Inc.", exchange="Nasdaq", fy_label=f"FY{fy % 100:02d}",
             business_line=LINE[fy], sources=ids,
             eps_normalized={str(y): pick(y, "eps_normalized", "eps", 1) for y in years if y not in out},
             eps_published={str(y): pubs(y, "eps_published") for y in years if y not in out},
             revenue_usd_b={str(y): pick(y, "revenue_usd_b", "rev", 1e6) for y in years},
             diluted_shares_m={str(y): pick(y, "diluted_shares_m", "shares_k", 1000) for y in years},
             shares_published={str(y): pubs(y, "shares_published") for y in years},
             normalization=f"{basis}; {outs}", pe_window_start="1998-09-24",
             prev_fy_op_margin=r2(d["op"] / d["rev"] * 100), prev_fy_op_margin_note=f"{M(d['op'])} of {M(d['rev'])} (FY{fy} 10-K)", prev_fy_op_margin_like=r2(d["op"] / d["rev"] * 100),
             prev_fy_pretax_margin=r2(pre_like / d["rev"] * 100),
             prev_fy_pretax_margin_note=f"income before income taxes {M(d['pre'])}" + (" from continuing operations" if cont else "") + (f" without the {M(GAIN16)} of gains on investments" if fy == 2016 else ""),
             prev_fy_gross_margin=r2(d["gp"] / d["rev"] * 100), prev_fy_sales_growth=r1(pct(d0["rev"], d["rev"])),
             tax_rate=round(tax_like / pre_like, 4),
             tax_note=(f"provision {M(tax)}" if tax > 0 else f"tax benefit {M(-tax)}") + (f" without the {M(TAX14)} charge on foreign earnings of prior years" if fy == 2014 else f" before the {M(STEP16)} benefit of the "
                      "realignment" if fy == 2016 else "") + " over the same pre-tax income",
             groups=groups, groups_basis=f"FY{fy % 100:02d} net revenues by {'platform' if cont else 'segment'} ({ID[fy]})",
             fcf_label=f"FY{fy % 100:02d}", fcf_b=round((cf + cx) / 1e6, 4),
             fcf_note=f"cash from {'continuing ' if cont else ''}operations {M(cf)} less purchases of property and equipment {M(-cx)}",
             cash_return_text=f"FY{fy % 100:02d} stock repurchases {M(rp)}; no dividend ('{DIV}', FY{fy} 10-K); '{w['buyback']}'",
             dividend_annual=0.0, dividend_note=f"none: '{DIV}' (FY{fy} 10-K)", kind="DURABLE",
             why=f"the FY{fy} 10-K describes its trade so: '{w['business']}'; rivals: '{RIVALS[fy]}'; demand: '{CYCLE[fy]}'; the word cyclical is not in that 10-K",
             eps_excluded=ex,
             theme_reads=dict(CLOUD=CLOUD[fy][0].format(q=quote(p, CLOUD[fy][1])) if fy in CLOUD else f"the FY{fy} 10-K does not use the word cloud",
                              ECOMMERCE=f"eBay is itself an online marketplace (the FY{fy} 10-K: its users can '{quote(p, ONLINE)}')", STREAMING=f"the FY{fy} 10-K does not use the word streaming",
                              ENERGY_TRANSITION=f"the FY{fy} 10-K does not use the words oil, gas or coal"))
    VINT[fy] = v
# the 8-K of July 18, 2014: the segments of fiscal 2013 as managed from 2014; "Consolidated financial results remain the same as previously reported."
p, L = P["segments_2014"], lines(P["segments_2014"])
k8 = doc(OTHER["segments_2014"][0], "eightk", "8-K__*.rows.txt")
Q_SEG = quote(k8, "Consolidated financial results remain the same as previously reported.")
seg14, k = {}, next(k for k, ln in enumerate(L) if ln.startswith("Net Revenue") and " | " not in ln and L[k + 1].startswith("Marketplaces"))
for s in ("Marketplaces", "Payments", "Enterprise"):
    k = next(i for i in range(k, k + 8) if L[i].strip() == s)
    a, b = row(p, "Net transaction revenues", 3, k, k + 3)[1], row(p, "Marketing services and other revenues", 3, k, k + 4)[1]
    seg14[s] = [(a[j] + b[j]) * U for j in (0, 1)]
el = row(p, "Elimination of inter-segment net revenue", 3, k, k + 8)[1]
assert abs(sum(v[0] for v in seg14.values()) + el[0] * U - FIVE[2013][2013]["rev"]) < 1
R14 = dict(VINT[2013], published=OTHER["segments_2014"][2], published_note="8-K of July 18, 2014 (fiscal 2013 on the segments of 2014)", sources=[ID["segments_2014"]] + VINT[2013]["sources"],
           groups=[[s, round(x[0] / 1e6, 6), r1(pct(x[1], x[0]))] for s, x in seg14.items()], groups_basis=f"FY13 net revenues by segment as managed from 2014 ({ID['segments_2014']}: '{Q_SEG}')")
S["history_vintages"] += [VINT[2013], R14, VINT[2014], VINT[2015], VINT[2016]]

# ── the quarterly prints and their guides ─────────────────────────────────────────────────────────────────────────────────────────────────
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
nextq = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[-2:]) + (q[1] == '4'):02d}"
SALES = {p["quarter"]: p["raw"]["sales_k"] for p in S["prints"]}
ST = {"rev": ("Net revenues",), "cost": ("Cost of net revenues",), "gp": ("Gross profit",), "ms": ("Sales and marketing",), "pd": ("Product development",),
      "ga": ("General and administrative",), "loss": ("Provision for transaction and loan losses", "Provision for transaction losses"), "amort": ("Amortization of acquired intangible assets",),
      "tot": ("Total operating expenses",), "op": ("Income from operations",), "pre": ("Income before income taxes", "Income from continuing operations before income taxes"),
      "tax": ("Provision for income taxes", "Income tax benefit (provision)"),
      "net": ("Net income", "Net income (loss)", "Income from continuing operations", "Income (loss) from continuing operations")}
NOTES = {
    "Q1 FY14": f"net income is a loss after a tax charge ('{Q_TAX14}')",
    "Q4 FY14": f"operating income holds {M(35000)} of separation costs", "Q1 FY15": f"operating income holds {M(87000)} of separation costs and {M(119000)} of restructuring; the year-ago net income holds the tax charge on foreign earnings",
    "Q2 FY15": "the enterprise unit, which the board has authorized management to sell, is in discontinued operations in both years; "
               f"operating income holds {M(208000)} of separation costs",
    "Q3 FY15": "PayPal, distributed on July 17, 2015, and the enterprise unit are in discontinued operations in both years",
    "Q4 FY15": f"PayPal and the enterprise unit are in discontinued operations in both years; operating income holds {M(43000)} of separation costs",
    "Q4 FY16": f"net income holds {Q_STEP16} and {M(1334000)} of gains on investments, before tax",
    "Q1 FY17": f"net income holds a tax benefit of {M(695000)} from the same realignment", "Q3 FY17": f"net income holds {M(167000)} of gains on investments and the sale of a business"}
CHECKS = {"Q4 FY14": [("Separation", 35)], "Q1 FY15": [("Separation", 87), ("Restructuring", 119)], "Q2 FY15": [("Separation", 208)], "Q4 FY15": [("Separation", 43)],
          "Q4 FY16": [("Gains or losses on investments", -1334)], "Q1 FY17": [("Tax effect of step-up of intangible assets basis", -695)], "Q3 FY17": [("Gains or losses on investments and sale of business", -167)]}
RNG = (r"net revenues? (?:in the range of|between) \$[\d.,]+(?: million| billion)?\s*(?:-|to|and)\s*\$[\d.,]+ (?:million|billion)")
GUIDES, FULL15 = [], {}


def figures(s):
    m = re.search(r"\$([\d.,]+)(?: million| billion)?\s*(?:-|to|and)\s*\$([\d.,]+) (million|billion)", s)
    k = 1000 if m.group(3) == "billion" else 1
    return [round(float(x.replace(",", "")) * k, 3) for x in m.groups()[:2]]


def outlook(p, period):
    """The company's own sentence on a period ('First quarter 2014', 'Full year 2016'): the words with the revenue range, and the whole line."""
    hits = [ln for ln in lines(p) if re.match(rf"• \| {period}\s*[—-]", ln) and "PayPal Holdings" not in ln]
    assert len(hits) <= 1, (p, period, len(hits))
    if not hits:
        return None, None
    m = re.search(rf"(?:eBay|The company) (?:now )?expects {RNG}(?:, representing (?:Organic )?FX-Neutral growth of (?:approximately )?\d+%(?: - \d+%)?)?", hits[0])
    return (note(p, m.group(0)) if m else None), hits[0]


for q, (acc, pub, at) in REL.items():
    p, L, sid = P[q], lines(P[q]), ID[q]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    cont = (fy, n) >= (2015, 2)
    h = max(k for k, ln in enumerate(L) if ln.startswith("Unaudited Condensed Consolidated Statement of Income"))
    cols = next(x for x in L[h:h + 6] if re.match(rf"{fy} \| {fy - 1}\b", x))
    note(p, cols)
    assert any("In millions" in x for x in L[h:h + 6]), q
    width = 2 if n == 1 else 4
    d = {k: row(p, labs, width, h, h + 32)[1] for k, labs in ST.items()}

    def col(j):
        g = {k: v[j] * U for k, v in d.items()}
        tol = 2100.0
        g["opex"] = g["ms"] + g["pd"] + g["ga"] + g["loss"]
        assert abs(g["rev"] - g["cost"] - g["gp"]) <= tol and abs(g["gp"] - g["tot"] - g["op"]) <= tol and abs(g["opex"] + g["amort"] - g["tot"]) <= tol, (q, j, g)
        assert abs(g["pre"] + g["tax"] - g["net"]) <= tol, (q, j)
        return g

    b, a = col(0), col(1)
    j = next((k for k in range(h, h + 36) if re.match(r"Income( \(loss\))? per share - diluted:", L[k].strip())), None)
    assert (j is not None) == (cont and q != "Q1 FY17"), q      # the Q1 FY17 release has no discontinued operations, so one EPS row
    if j is not None:
        e = row(p, "Continuing operations", width, j, j + 3)
        sh = row(p, "Diluted", width, j, j + 8)[1]
    else:
        e = row(p, "Diluted", width, h, h + 34)
        j = L.index(e[0], h)
        sh = row(p, "Diluted", width, j + 1, j + 6)[1]
    eps, eps0, shares = e[1][0], e[1][1], sh[0] * U
    assert abs(b["net"] / shares - eps) < 0.0072, q          # the third quarter of 2016 prints $0.36 for $418M over 1,139M shares
    key = f"Q{n} FY{(fy - 1) % 100:02d}"
    if (fy, n) in ((2015, 2), (2015, 3), (2015, 4), (2016, 1), (2016, 2)):          # the year-ago quarter restated without a business
        assert a["rev"] < SALES[key], (q, SALES[key], a["rev"])
    else:
        assert abs(SALES[key] - a["rev"]) <= 501, (q, SALES[key], a["rev"])
    SALES[q] = b["rev"]
    opx = next(k for k, ln in enumerate(L) if "Supplemental Operating Data" in ln)
    one = lambda lab: cells(row(p, lab, 5, opx)[0])
    prior = None
    if q == "Q2 FY15":            # no table of revenues by type: the segments are in the highlights, the quarter before is the half year less the quarter
        k1 = next(k for k, ln in enumerate(L) if ln.strip() == "Business Units")
        seg = {}
        for s in ("Payments", "Marketplaces"):
            k1 = next(k for k in range(k1, k1 + 8) if L[k].strip() == s)
            x = row(p, "Net revenue", 2, k1, k1 + 3)[1]
            seg[s] = [v * U for v in x[:2]]
        five1 = (d["rev"][2] - d["rev"][0]) * U
    else:
        ty = next(k for k, ln in enumerate(L) if ln.startswith("Net Revenues by Type"))
        five = cells(next(ln for ln in L[ty:ty + 60] if label(ln) == "Total net revenues"))
        assert (five[0] * U, five[4] * U) == (b["rev"], a["rev"]), (q, five)
        five1, prior = five[1] * U, five[3]
        if q == "Q3 FY15":        # revenues by type only
            seg = {nm: [row(p, lab, 5, ty, ty + 20)[1][k] * U for k in (0, 4)] for nm, lab in (("transaction revenues", "Net transaction revenues"), ("marketing services and other", "Marketing services and other revenues"))}
            note(p, next(ln for ln in L[ty:ty + 60] if label(ln) == "Total net revenues"))
        else:
            seg, tot = by_segment(p, ty, 5, (0, 4))
            assert all(abs(sum(v[k] for v in seg.values()) - tot[k]) <= 2.6 * U for k in (0, 1)), (q, seg, tot)
    # merchandise volume: with vehicles beside it to the Q4 FY13 release, without them (and without real estate) after it
    split = ""
    if q == "Q4 FY13":
        x1, x2 = one("Gross Merchandise Volume (excluding vehicles)"), one("Vehicles Gross Merchandise Volume")
        gmv, gmv0 = x1[0] + x2[0], x1[4] + x2[4]
        split = f" (${x1[0]:,.0f}M without vehicles and ${x2[0]:,.0f}M of vehicles)"
    elif (fy, n) >= (2015, 4):
        t = one("Total GMV")
        gmv, gmv0 = t[0], t[4]
        k1 = next(k for k in range(opx, len(L)) if L[k].startswith("Gross Merchandise Volume"))
        x1, x2 = cells(row(p, "Marketplace", 5, k1)[0]), cells(row(p, "StubHub", 5, k1)[0])
        assert abs(x1[0] + x2[0] - gmv) <= 1 and abs(x1[4] + x2[4] - gmv0) <= 1, q
        split = f" (Marketplace ${x1[0]:,.0f}M, StubHub ${x2[0]:,.0f}M)"
    else:
        x1 = one("Gross Merchandise Volume")
        gmv, gmv0 = x1[0], x1[4]
        split = " (without vehicles in both years)"
    lab = "Active Users" if q == "Q4 FY13" else "Active Buyers"
    act = one(lab)
    tpv = one("Net total payment volume") if (fy, n) <= (2015, 2) else None
    bs = next(k for k, ln in enumerate(L) if ln.startswith("Unaudited Condensed Consolidated Balance Sheet"))
    assert L[bs + 1].split(" | ")[0] == f"{QEND[n]}, {fy}" or L[bs + 2].split(" | ")[0] == str(fy), (q, L[bs + 1])
    cash = sum(row(p, x, 2, bs, bs + 32)[1][0] for x in ("Cash and cash equivalents", "Short-term investments", "Long-term investments")) * U
    sd, ld = (opt(p, x, 2, bs, bs + 36) for x in ("Short-term debt", "Long-term debt"))
    debt = [f"{nm} debt {M(v[1][0] * U)}" for nm, v in (("short-term", sd), ("long-term", ld)) if v[0] and v[1][0]]
    assert debt, q
    for lab1, x in CHECKS.get(q, []):
        assert row(p, lab1, 2, max(k for k, ln in enumerate(L) if ln.startswith("Reconciliation of GAAP Operating Margin")))[1][0] == x, (q, lab1)
    raw = dict(sales_k=b["rev"], sales_prior_k=a["rev"], sales_prev_q_k=five1, gross_profit_k=b["gp"], gross_profit_prior_k=a["gp"],
               op_income_k=b["op"], op_income_prior_k=a["op"], opex_k=b["opex"], opex_prior_k=a["opex"], gmv_m=gmv, gmv_prior_m=gmv0)

    def derived(raw):
        gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
        om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
        return dict(raw=raw, sales_b=round(raw["sales_k"] / 1e6, 4), sales_pct=r1(pct(raw["sales_prior_k"], raw["sales_k"])), seq_pct=r1(pct(raw["sales_prev_q_k"], raw["sales_k"])),
                    gmv_b=round(raw["gmv_m"] / 1000, 3), gmv_pct=r1(pct(raw["gmv_prior_m"], raw["gmv_m"])), gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100),
                    op_margin=r2(om), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(raw["opex_prior_k"], raw["opex_k"])),
                    opex_gap_pp=r1(pct(raw["opex_prior_k"], raw["opex_k"]) - pct(raw["sales_prior_k"], raw["sales_k"])))

    yoy = lambda v: f" ({pct(v[1], v[0]):+.0f}%)"
    parts = ", ".join(f"{s} {M(v[0])}{yoy(v)}" for s, v in seg.items() if s not in ("Eliminations", "Corporate and other"))
    of = " from continuing operations" if cont else ""
    when = f"released before the open of {at[:10]}" if q == "Q2 FY15" else f"released after the close of {at[:10]}"
    pr = dict(quarter=q, q=n, fy=fy, published=pub, source=sid, release=f"{sid}, {when}", **derived(raw), eps_q=eps, eps_q_prior=eps0, diluted_shares_m=shares / 1000,
              cash_b=round(cash / 1e6, 3), debt_note=" and ".join(debt), sales_note=f"{M(b['rev'])} against {M(a['rev'])}; {parts}",
              gmv_note=(f"gross merchandise volume ${gmv:,.0f}M against ${gmv0:,.0f}M{split}; "
                        + (f"net total payment volume ${tpv[0]:,.0f}M against ${tpv[4]:,.0f}M ({pct(tpv[4], tpv[0]):+.0f}%); " if tpv else "") + f"{lab.lower()} {act[0]:g}M against {act[4]:g}M"),
              eps_note=f"GAAP diluted EPS{of} {E(eps)} against {E(eps0)}", shares_note=f"{shares / 1000:,.1f}M diluted shares" + (" (a loss: the basic count)" if b["net"] < 0 else ""),
              note=NOTES.get(q, ""), next_print=f"{nextq(q)} release, for the quarter ending {QEND[n % 4 + 1]}, {fy + (n == 4)}")
    if n == 4:
        g, g0 = col(2), col(3)
        fe = e[1][2]
        out = fy in (2014, 2016)
        pre = g["pre"] - (GAIN16 if fy == 2016 else 0)
        tx = -g["tax"] - (TAX14 if fy == 2014 else 0) + (STEP16 if fy == 2016 else 0)
        words = {2013: f"FY13 ${fe:.2f} (as reported in the {q} release)", 2014: f"{OUT14['R']} ({q} release)",
                 2015: f"FY15 ${fe:.2f} from continuing operations, without PayPal and the enterprise unit, where the earlier years are as the FY2014 10-K reported them (as reported in the {q} release)",
                 2016: f"FY16 is left out: {OUT16} ({q} release)"}[fy]
        pr["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=None if out else fe, revenue_usd_b=g["rev"] / 1e6, diluted_shares_m=sh[2] * U / 1000, normalization_note=words,
                               op_margin=r2(g["op"] / g["rev"] * 100), op_margin_note=f"{M(g['op'])} of {M(g['rev'])} ({q} release)", op_margin_like=r2(g["op"] / g["rev"] * 100),
                               pretax_margin=r2(pre / g["rev"] * 100),
                               pretax_margin_note=f"income before income taxes {M(g['pre'])}{of}" + (f" without the {M(GAIN16)} of gains on investments" if fy == 2016 else ""),
                               gross_margin=r2(g["gp"] / g["rev"] * 100), sales_growth=r1(pct(g0["rev"], g["rev"])), tax_rate=round(tx / pre, 4),
                               tax_note=(f"provision {M(-g['tax'])}" if g["tax"] < 0 else f"tax benefit {M(g['tax'])}")
                                        + (f" without the {M(TAX14)} charge on foreign earnings of prior years" if fy == 2014 else f" before the {M(STEP16)} benefit of the realignment" if fy == 2016 else "")
                                        + " over the same pre-tax income")
        if out:
            pr["fy_actual"]["eps_gaap"] = fe
        z = FIVE[fy][fy]
        assert g["rev"] == z["rev"] and (fy == 2014 or (fe == z["eps"] and sh[2] * U == z["shares_k"])), q
    S["prints"].append(pr)

    # the outlook: the sentences, and the table's EPS (and revenue) rows
    nq = nextq(q)
    ny = 2000 + int(nq[-2:])
    i = next(k for k, ln in enumerate(L) if ln.startswith("The guidance figures provided below"))

    def grow(k, labs):
        ln = next((x for x in L[k:k + 6] if x.split(" | ")[0] in labs), None)
        if ln is None:
            return None, None
        note(p, ln)
        v = [float(x.replace(",", "")) for x in re.findall(r"[\d,]*\.?\d+", " | ".join(ln.split(" | ")[1:]))]
        assert len(v) == 4 and v[0] <= v[1] and v[2] <= v[3], ln
        return ln, v

    EPSROW, REVROW = ("Diluted EPS", "Diluted EPS from continuing operations"), ("Net Revenue",)
    ky = next((k for k in range(i, i + 30) if L[k].startswith("Twelve Months End")), None)
    if q == "Q2 FY15":            # the year only, for eBay and PayPal apart
        assert L[ky - 1].strip() == "eBay Inc." and not any(ln.startswith("Three Months End") for ln in L[i:i + 30])
        note(p, L[ky + 1])
        assert L[ky + 1] == "December 31, 2015"
        ep = grow(ky, EPSROW)
        s = quote(p, "eBay expects net revenues to grow 3% - 5% on an FX-neutral basis with GAAP earnings per diluted share in the range of $1.40 - $1.45")
        assert ep[1][:2] == [1.40, 1.45]
        GUIDES.append(dict(fy=2015, published=pub, source=sid, doc=f"{q} release, {at[:10]}", quarter=nq, level_m=None, yoy_pct=[pr["sales_pct"]] * 2, fwd_label=f"{q} reported revenue growth, no combined guide",
                           fwd_short=f"{q} reported growth", quote=f"no range for the whole company: the release guides 2015 for eBay and PayPal apart ('{s}'); until the distribution the share holds both, so "
                           f"{q}'s reported growth and the April range for the year stand"))
        GUIDES.append(dict(fy=2015, published=pub, source=sid, doc=f"{q} release, {at[:10]}", quarter=nq, level_m=None, yoy_pct=[3.0, 5.0], fwd_label=f"FY15 revenue guide, currency-neutral ({q} release, {at[:10]})",
                           fwd_short="FY15 guide YoY", fwd_period="FY15", quote=f"no range for the next quarter: '{s}'", eps_guide=ep[1][:2], eps_row=ep[0], eps_non_gaap=ep[1][2:],
                           eps_guide_note="for eBay without PayPal and the enterprise unit", rev_growth_pct=[3.0, 5.0], rev_quote=s, **{"from": "2015-07-20"}))
        continue
    kq = next(k for k in range(i, i + 10) if L[k].startswith("Three Months End"))
    assert f"{QEND[int(nq[1])]}, {ny}" in L[kq] + " " + L[kq + 1], (q, L[kq:kq + 2])
    note(p, L[kq + 1])
    eq, lv = grow(kq, EPSROW), grow(kq, REVROW)
    nm = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}[int(nq[1])]
    s, whole = outlook(p, f"{nm} quarter (?:year )?{ny}")
    rng = figures(s)
    if lv[0]:                     # the table's row, in millions or billions, repeats the sentence
        assert lv[1][:2] == lv[1][2:] and all(abs(x * (1000 if x < 100 else 1) - y) < 0.01 for x, y in zip(lv[1], rng)), (q, s, lv)
    g = dict(fy=ny, published=pub, source=sid, doc=f"{q} release, {at[:10]}", quarter=nq, level_m=rng, prior_label=f"Q{nq[1]} FY{ny % 100 - 1:02d}",
             prior_sales_m=prior, yoy_pct=[r1(pct(prior, x)) for x in rng], quote=s, eps_q_gaap=eq[1][:2], eps_q_non_gaap=eq[1][2:])
    sy, wy = outlook(p, f"Full year {ny}")
    ep = (None, None)
    if ky is not None:
        assert f"December 31, {ny}" in L[ky] + " " + L[ky + 1], q
        ep = grow(ky, EPSROW)
    assert (ep[0] is None) == (q in ("Q3 FY14", "Q1 FY16")) and wy, (q, ep, wy)
    if q == "Q3 FY15":
        s1 = quote(p, "The company is maintaining net revenue guidance of 3% - 5% growth on an FX-Neutral basis")
        g.update(rev_growth_pct=[3.0, 5.0], rev_quote=s1)
    elif q == "Q3 FY14":          # the year's revenue alone, in one sentence; no EPS range, so July's stands
        s1 = quote(p, "The company is reducing full year revenue guidance to $17.85 - $17.95 billion.")
        g.update(rev_guide_m=figures(s1), rev_quote=s1)
    else:
        g.update(rev_guide_m=figures(sy), rev_quote=sy)
    if ep[0]:
        g.update(eps_guide=ep[1][:2], eps_row=ep[0], eps_non_gaap=ep[1][2:])
        assert all(f"${x:.2f}" in wy for x in ep[1]), (q, wy, ep)
    if q in ("Q1 FY14", "Q2 FY14"):
        base = next(x for x in GUIDES if x["doc"].startswith("Q4 FY13"))
        g["eps_guide_note"] = (f"the range holds the first quarter's tax charge of about $3.0 billion on foreign earnings of prior years; the January range, before it, was "
                               f"${base['eps_guide'][0]:.2f}-{base['eps_guide'][1]:.2f}")
    if q in ("Q4 FY14", "Q1 FY15"):
        g["eps_guide_note"] = "'" + quote(p, "GAAP earnings include an estimate of separation and restructuring costs of $350 - $400 million.") + "'"
    if q == "Q3 FY16":
        g["eps_guide_note"] = "the range holds the estimated gain on the sale of most of the stake in MercadoLibre, Inc., '" + quote(p, "estimated gain from the previously announced sale of most of our stake in MercadoLibre, Inc.") + "'"
    GUIDES.append(g)
    if q == "Q3 FY16":
        x = P["eps_nov_2016"]
        e1 = quote(x, "The company expects GAAP earnings per diluted share from continuing operations in the range of $1.15 - $1.25.")
        e2 = quote(x, "The company expects GAAP earnings per diluted share from continuing operations in the range of $2.32 - $2.42.")
        quote(x, "the underwriters of such public offering purchased the remaining 1,026,062 shares of MercadoLibre, Inc. common stock owned by the company")
        tw = lambda s: [float(v) for v in re.findall(r"\$(\d\.\d\d)", s)]
        GUIDES.append(dict(g, published=OTHER["eps_nov_2016"][2], source=ID["eps_nov_2016"], doc="8-K of 2016-11-03", updates=sid, eps_q_gaap=tw(e1), eps_guide=tw(e2), eps_row=e2,
                           eps_guide_note=f"updated for the sale of the remaining shares of MercadoLibre, Inc.; the October range was ${g['eps_guide'][0]:.2f}-{g['eps_guide'][1]:.2f}; the revenue and non-GAAP ranges are October's"))
P_ = {p["quarter"]: p for p in S["prints"]}
for g in GUIDES:                  # each guided quarter's year-ago figure is the year-ago column of its own release, within rounding, but for a business gone in between
    if g["level_m"] and g["quarter"] in P_:
        z = P_[g["quarter"]]["raw"]["sales_prior_k"] / 1000
        assert abs(g["prior_sales_m"] - z) < 1.01 or g["quarter"] == "Q2 FY15", (g["quarter"], g["prior_sales_m"], z)
S["guides"] += GUIDES

# ── figures of a reported quarter that a later 8-K gives again ───────────────────────────────────────────────────────────────────────────────
e6 = next(cells(ln) for ln in lines(FIX) if ln.startswith("Diluted | 0.75"))
note(FIX, next(ln for ln in lines(FIX) if ln.startswith("Diluted | 0.75")))
assert e6[:3] == [0.75, 0.07, 0.82]
q_fix = quote(FIX, "eBay Inc. is adjusting its fourth quarter and full year 2014 financial results from those previously reported on January 21, 2015 reflecting a reduction in income tax expense of $87 million.")
RX, RL = P["recast_2015"], lines(P["recast_2015"])


def quarter_alone(head):
    """The 'eBay' column (the third) of the statement of income for one quarter."""
    k = next(k for k, ln in enumerate(RL) if ln.strip() == head and any(x.startswith("Net revenues") for x in RL[k:k + 5]))
    note(RX, RL[k])
    g = {}
    for kk, labs in ST.items():
        g[kk] = row(RX, labs, 3, k, k + 20)[1][2] * U
    g["opex"] = g["ms"] + g["pd"] + g["ga"] + g["loss"]
    assert abs(g["rev"] - g["cost"] - g["gp"]) <= 2100 and abs(g["gp"] - g["tot"] - g["op"]) <= 2100 and abs(g["opex"] + g["amort"] - g["tot"]) <= 2100, (head, g)
    ln = next(RL[i + 1] for i in range(k, k + 40) if "per share - diluted" in RL[i]) if head.endswith("June 30, 2015") else row(RX, "Diluted", 3, k, k + 25)[0]
    return g, cells(note(RX, ln))


q2, e2 = quarter_alone("Three Months Ended June 30, 2015")
q2p, e2p = quarter_alone("Three Months Ended June 30, 2014")
q1, _ = quarter_alone("Three Months Ended March 31, 2015")
q1p, _ = quarter_alone("Three Months Ended March 31, 2014")
o = P_["Q2 FY15"]
assert (P_["Q3 FY15"]["raw"]["sales_prev_q_k"], P_["Q1 FY16"]["raw"]["sales_prior_k"], P_["Q2 FY16"]["raw"]["sales_prior_k"]) == (q2["rev"], q1["rev"], q2["rev"])
rw = dict(sales_k=q2["rev"], sales_prior_k=q2p["rev"], sales_prev_q_k=q1["rev"], gross_profit_k=q2["gp"], gross_profit_prior_k=q2p["gp"], op_income_k=q2["op"], op_income_prior_k=q2p["op"],
          opex_k=q2["opex"], opex_prior_k=q2p["opex"], gmv_m=o["raw"]["gmv_m"], gmv_prior_m=o["raw"]["gmv_prior_m"])
bsr = lambda lab: row(RX, lab, 3, next(k for k, ln in enumerate(RL) if ln.startswith("As of June 30, 2015")))[1][2] * U
cash = sum(bsr(x) for x in ("Cash and cash equivalents", "Short-term investments", "Long-term investments"))
assert o["debt_note"] == f"short-term debt {M(bsr('Short-term debt'))} and long-term debt {M(bsr('Long-term debt'))}"
epsc = r2(q2["net"] / o["diluted_shares_m"] / 1000)
assert abs(e2[1] - epsc) < 0.0051, (e2, epsc)
S["print_recasts"] = [
    dict(quarter="Q4 FY14", published=OTHER["q4_2014_fix"][2], source=ID["q4_2014_fix"],
         fields=dict(eps_q=0.82, eps_note=f"GAAP diluted EPS $0.82, adjusted from $0.75 ('{q_fix}'), against {E(P_['Q4 FY14']['eps_q_prior'])}")),
    dict(quarter="Q2 FY15", published=OTHER["recast_2015"][2], source=ID["recast_2015"], prev_sales_pct=r1(pct(q1p["rev"], q1["rev"])),
         fields=dict(release=f"{ID['recast_2015']}, the quarter again without PayPal, 8-K of 2015-08-14 (first released before the open of 2015-07-16, {ID['Q2 FY15']})", **derived(rw), eps_q=e2[1], eps_q_prior=e2p[1],
                     cash_b=round(cash / 1e6, 3), sales_note=f"{M(q2['rev'])} against {M(q2p['rev'])} without PayPal and the enterprise unit",
                     eps_note=f"GAAP diluted EPS from continuing operations {E(e2[1])} against {E(e2p[1])} on the same basis",
                     gmv_note=o["gmv_note"].split("; net total payment volume")[0] + "; " + o["gmv_note"].split("; ")[-1],
                     note=f"PayPal, distributed on July 17, 2015, and the enterprise unit are in discontinued operations in both years; operating income holds separation costs"))]

# ── the distribution of PayPal ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
D1 = quote(P["sep_set"], "eBay Inc. stockholders will receive one share of PayPal common stock for each share of eBay Inc. common stock held as of the close of business on July 8, 2015, the record date for the distribution")
D2 = quote(P["sep_done"], "At 11:59 p.m., New York City time, on July 17, 2015, eBay effected the Distribution and completed the separation of PayPal from eBay.")
quote(P["sep_done"], "who received one share of PayPal common stock for each share of eBay common stock held as of the Record Date")
mk = SEGS[2014]["Marketplaces"]
assert abs(mk[0] / FIVE[2015][2014]["rev"] - 1) < 0.005      # the segment's 2014 revenue against the continuing figure a later 10-K gives: the base of a display line only
S["distributions"].append(dict(
    published=OTHER["sep_set"][2], effective="2015-07-20", source=ID["sep_set"], completed=dict(published=OTHER["sep_done"][2], source=ID["sep_done"]), name="PayPal", words=D1,
    business_line="online marketplaces, tickets (StubHub) and classifieds; the enterprise unit in discontinued operations",
    groups=[["Marketplaces", round(mk[0] / 1e6, 6), r1(pct(mk[1], mk[0]))]], groups_basis=f"FY14 net revenues of the Marketplaces segment, the one that stays ({ID[2014]})"))

# ── notices (words, or an effect, that set no field) and the day each is overtaken ──────────────────────────────────────────────────────────
for k, sid, pub, path, until, s, intro in (
        ("plan_2015", ID["Q4 FY13"], REL["Q4 FY13"][1], P["Q4 FY13"], "end",
         "eBay now expects net revenues in the range of $20,500 - $21,500 million with non-GAAP earnings per diluted share growth of greater than 10%.",
         "the release of January 22, 2014 looks to 2015 ('{q}'), so it sets no field of the current year"),
        ("sep_plan", ID["sep_plan"], OTHER["sep_plan"][2], P["sep_plan"], "sep_set",
         "its board of directors has approved a plan to separate eBay’s eBay and PayPal businesses into two independent, publicly traded companies",
         "on September 30, 2014 the company announced that '{q}': a plan, so it sets no field"),
        ("sep_set", ID["sep_set"], OTHER["sep_set"][2], P["sep_set"], "sep_done", D1, "the terms of the PayPal distribution are set for July 17, 2015: '{q}'"),
        ("unit_sold", ID[2015], TENK[2015][1], P[2015], "next print", "On July 16, 2015, we signed a definitive agreement to sell Enterprise, and on November 2, 2015, the sale closed.",
         "the enterprise unit is sold ('{q}')"),
        ("sep_done", ID["sep_done"], OTHER["sep_done"][2], P["sep_done"], "end", D2, "PayPal has left the share ('{q}'); the annual history here is as the FY2014 10-K printed it, with PayPal and the enterprise unit")):
    quote(path, s)
    S["notices"].append(dict(id=k, published=pub, source=sid, until=until, text=intro.format(q=s)))
S["notice_ends"] += [dict(id="plan_2015", published=REL["Q4 FY14"][1], source=ID["Q4 FY14"], reason="the release guides 2015 itself"),
                     dict(id="sep_done", published=TENK[2015][1], source=ID[2015], reason="the 10-K restates 2011 to 2015 without PayPal")]

# ── the price tables of the four 10-Ks (closing prices) ──────────────────────────────────────────────────────────────────────────────────────
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    q4, y = {}, None
    i = next(k for k, ln in enumerate(L) if ln.startswith("First Quarter"))
    for ln in L[i - 2:i + 14]:
        m = re.search(r"Year [Ee]nded December 31, (\d{4})", ln)
        y = m.group(1) if m else y
        m = re.match(r"(First|Second|Third|Fourth) Quarter(?: (to July 17|from July 20), 2015)?(?: \(1\))? \| ([\d.]+) \| ([\d.]+)", ln)
        if m:
            note(p, ln)
            part = {None: "", "to July 17": "a", "from July 20": "b"}[m.group(2)]
            q4[f"{y}Q{['First', 'Second', 'Third', 'Fourth'].index(m.group(1)) + 1}{part}"] = [float(m.group(3)), float(m.group(4))]
    assert {k[:6] for k in q4} == {f"{z}Q{k}" for z in (fy - 1, fy) for k in range(1, 5)} and len(q4) == (9 if fy in CONT else 8), (fy, q4)
    S["printed_prices"][ID[fy]] = dict(filed=TENK[fy][1], quarters=q4)

new = json.dumps(S, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_ebay_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    same = COMMITTED == new
    print("EBAY.json", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print("wrote", OUT, f"{len(S['prints'])} prints, {len(S['guides'])} guides, {len(S['history_vintages'])} vintages, {sum(map(len, CHECKLIST.values()))} strings to check")
