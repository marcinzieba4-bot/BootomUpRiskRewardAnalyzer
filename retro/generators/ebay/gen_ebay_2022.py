#!/usr/bin/env python3
"""
Extend retro/facts/EBAY.json with the facts of 2022-2026, from eBay Inc.'s own filings (CIK 1065088).

    python3 retro/tools/edgar.py index 1065088 DIR
    python3 retro/tools/edgar.py fetch 1065088 DIR --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
    python3 -I retro/generators/ebay/gen_ebay_2022.py DIR            # appends to retro/facts/EBAY.json, writes DIR/checklist_ebay_2022.json
    python3 -I retro/generators/ebay/gen_ebay_2022.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_ebay_2022.json

The 2008-2021 sheet (gen_ebay.py, gen_ebay_2010.py, gen_ebay_2014.py, gen_ebay_2018.py) is taken out of the committed sheet and must have its original
bytes (BASE_SHA); every new fact is appended after it. The readers are gen_ebay.py's own. Growth rates, margins, sums and tests are computed here,
never typed. Run with python3 -I: the filings are untrusted input and are only read as text.

Layouts handled here: every figure is in $ millions (stored in the '_k' fields times 1,000); the 10-Ks print no five-year table, so a vintage takes three years
from its statement of income and the years before them from the vintage before it; the one-off items are every line between the GAAP and the non-GAAP
figures of a release's reconciliations but stock-based compensation, amortization and the tax line, whatever the release calls them.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gen_ebay.py"), encoding="utf-8") as _fh:
    exec(compile(_fh.read().split("# ── sources ──")[0], "gen_ebay.py", "exec"))       # its readers only; sets OUT, DIR, CHECK, CHECKLIST, EDGAR

BASE_CUT = "2021-12-31"
BASE_SHA = "354ce98f77a5618697d3c39e2f993c5f27b0c69b3a74a4da21d8cbcae90ad946"
with open(OUT, encoding="utf-8") as fh:
    COMMITTED = fh.read()
S = json.loads(COMMITTED)
old = lambda x: x["published"] <= BASE_CUT
S["sources"] = {k: v for k, v in S["sources"].items() if old(v)}
for k in ("history_vintages", "prints", "guides", "notices", "notice_ends", "distributions", "print_recasts"):
    S[k] = [x for x in S[k] if old(x)]
S["one_off_tests"] = {y: t for y, t in S["one_off_tests"].items() if t.get("published", "") <= BASE_CUT}
assert hashlib.sha256((json.dumps(S, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a fact of 2008-2021 differs from the sheet gen_ebay_2018.py wrote"

# ── sources, in the order they were published ─────────────────────────────────────────────────────────────────────────────────────────
TENK = {2021: ("0001065088-22-000006", "2022-02-25", "2022-02-24 16:21"), 2022: ("0001065088-23-000006", "2023-02-24", "2023-02-23 16:13"),
        2023: ("0001065088-24-000036", "2024-02-29", "2024-02-28 16:05"), 2024: ("0001065088-25-000037", "2025-02-28", "2025-02-27 16:06"),
        2025: ("0001065088-26-000027", "2026-02-20", "2026-02-19 16:04")}
REL = {"Q4 FY21": ("0001065088-22-000003", "2022-02-24", "2022-02-23 16:00"), "Q1 FY22": ("0001065088-22-000010", "2022-05-05", "2022-05-04 16:11"),
       "Q2 FY22": ("0001065088-22-000019", "2022-08-04", "2022-08-03 16:07"), "Q3 FY22": ("0001065088-22-000027", "2022-11-03", "2022-11-02 16:07"),
       "Q4 FY22": ("0001065088-23-000004", "2023-02-23", "2023-02-22 16:14"), "Q1 FY23": ("0001628280-23-013226", "2023-04-27", "2023-04-26 16:07"),
       "Q2 FY23": ("0001065088-23-000018", "2023-07-27", "2023-07-26 16:07"), "Q3 FY23": ("0001065088-23-000036", "2023-11-08", "2023-11-07 16:07"),
       "Q4 FY23": ("0001065088-24-000033", "2024-02-28", "2024-02-27 16:07"), "Q1 FY24": ("0001065088-24-000073", "2024-05-02", "2024-05-01 16:06"),
       "Q2 FY24": ("0001065088-24-000143", "2024-08-01", "2024-07-31 16:07"), "Q3 FY24": ("0001065088-24-000196", "2024-10-31", "2024-10-30 16:07"),
       "Q4 FY24": ("0001065088-25-000034", "2025-02-27", "2025-02-26 16:06"), "Q1 FY25": ("0001065088-25-000058", "2025-05-01", "2025-04-30 16:08"),
       "Q2 FY25": ("0001065088-25-000075", "2025-07-31", "2025-07-30 16:07"), "Q3 FY25": ("0001065088-25-000124", "2025-10-30", "2025-10-29 16:07"),
       "Q4 FY25": ("0001065088-26-000017", "2026-02-19", "2026-02-18 16:07"), "Q1 FY26": ("0001065088-26-000092", "2026-04-30", "2026-04-29 16:07"),
       "Q2 FY26": ("0001065088-26-000174", "2026-08-06", "2026-08-05 16:07"), "Q3 FY26": ("0001065088-26-000209", "2026-10-29", "2026-10-28 16:07")}
OTHER = {
    "cut_2023": ("0001552781-23-000042", "8-K__*.rows.txt", "2023-02-08", "2023-02-07 17:05", "eBay 8-K of February 7, 2023: about 500 jobs to go (item 7.01)"),
    "adev_offer": ("0001552781-23-000462", "EX-99.1*.rows.txt", "2023-11-21", "2023-11-21 11:50", "eBay press release of November 21, 2023: support for the offer to acquire Adevinta (8-K exhibit 99.1)"),
    "cut_2024": ("0001552781-24-000014", "8-K__*.rows.txt", "2024-01-24", "2024-01-23 19:04", "eBay 8-K of January 23, 2024: about 1,000 jobs to go, and words on the fourth quarter (items 2.02 and 2.05)"),
    "adev_amend": ("0001552781-24-000306", "8-K__*.rows.txt", "2024-05-13", "2024-05-10 16:04", "eBay 8-K of May 10, 2024: the Adevinta agreements amended (item 1.01)"),
    "adev_sold": ("0001552781-24-000370", "8-K__*.rows.txt", "2024-05-29", "2024-05-29 06:03", "eBay 8-K of May 29, 2024: the sale and exchange of the Adevinta shares completed (item 2.01)"),
    "aurelia_sold": ("0001552781-24-000614", "8-K__*.rows.txt", "2024-11-26", "2024-11-25 16:40", "eBay 8-K of November 25, 2024: a part of the shares in Aurelia sold (item 8.01)"),
    "buyback_dec": ("0001552781-24-000636", "8-K__*.rows.txt", "2024-12-17", "2024-12-16 16:35", "eBay 8-K of December 16, 2024: $3.0 billion more for share repurchases (item 7.01)"),
    "gamestop": ("0001552781-26-000302", "EX-99.1*.rows.txt", "2026-05-06", "2026-05-05 17:30", "eBay press release of May 4, 2026: receipt of an unsolicited proposal from GameStop (8-K of May 5, 2026, exhibit 99.1)"),
    "gamestop_no": ("0001552781-26-000322", "EX-99.2*.rows.txt", "2026-05-12", "2026-05-12 06:02", "eBay press release of May 12, 2026: the GameStop proposal rejected (8-K exhibit 99.2)"),
    "cut_2026": ("0001065088-26-000205", "8-K__*.rows.txt", "2026-10-22", "2026-10-22 09:07", "eBay 8-K of October 22, 2026: about 9% of the workforce to go, and words on the third quarter (items 2.02 and 2.05)"),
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
for n, (pub, at, acc, kind, key) in enumerate(sorted(ALL), 113):
    u = IDX[acc][1]
    assert u[14:16] == at[14:16] and (int(u[11:13]) - int(at[11:13])) % 24 in (4, 5), (acc, u, at)
    sid = ID[key] = f"EB{n}"
    assert sid not in S["sources"]
    if kind == "K":
        P[key], extra = doc(acc, "tenk", "10-K__*.rows.txt"), dict(title=f"eBay Inc. 10-K for fiscal {key}")
    elif kind == "R":
        P[key] = doc(acc, "eightk", "EX-99.*1__*.rows.txt")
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
QE = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
ST = {"rev": ("Net revenues",), "cost": ("Cost of net revenues",), "gp": ("Gross profit",), "ms": ("Sales and marketing",), "pd": ("Product development",),
      "ga": ("General and administrative",), "loss": ("Provision for transaction losses", "Transaction losses"), "amort": ("Amortization of acquired intangible assets",),
      "tot": ("Total operating expenses",), "op": ("Income from operations",), "pre": ("Income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes"),
      "tax": ("Income tax benefit (provision)", "Income tax provision", "Income tax (provision) benefit"),
      "net": ("Income from continuing operations", "Income (loss) from continuing operations")}
DIL = r"(Income|Income \(loss\)|\(Loss\) income|Income \(Loss\)) per share [-–] diluted:"


def check(g, tol=2100.0):
    g["opex"] = g["ms"] + g["pd"] + g["ga"] + g["loss"]
    assert abs(g["rev"] - g["cost"] - g["gp"]) <= tol and abs(g["gp"] - g["tot"] - g["op"]) <= tol and abs(g["opex"] + g["amort"] - g["tot"]) <= tol, g
    assert abs(g["pre"] + g["tax"] - g["net"]) <= tol, g
    return g


def statement(p, h, width):
    """The columns of a statement of income that starts at line h, each with its diluted EPS from continuing operations and diluted shares."""
    L = lines(p)
    d = {k: row(p, labs, width, h, h + 34)[1] for k, labs in ST.items()}
    j = next(k for k in range(h, h + 42) if re.match(DIL, L[k].strip()))
    e, sh = row(p, "Continuing operations", width, j, j + 3)[1], row(p, "Diluted", width, j, j + 8)[1]
    out = []
    for i in range(width):
        g = check({k: v[i] * U for k, v in d.items()})
        g.update(eps=e[i], shares_k=sh[i] * U)
        assert abs(g["net"] / g["shares_k"] - g["eps"]) < 0.0072, (p, i, g)
        out.append(g)
    return out


# ── the three years of each 10-K's statement of income ───────────────────────────────────────────────────────────────────────────────
THREE = {}
for fy in TENK:
    p, L = P[fy], lines(P[fy])
    h = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED STATEMENT OF INCOME" and L[k + 1].startswith("Year Ended December 31"))
    ys = [int(x) for x in L[h + 2].split(" | ")]
    assert ys == [fy, fy - 1, fy - 2] and "In millions" in L[h + 3], (fy, ys)
    note(p, L[h + 2])
    THREE[fy] = dict(zip(ys, statement(p, h, 3)))
V0 = S["history_vintages"][-1]
assert V0["fy_label"] == "FY20" and THREE[2021][2020]["rev"] / 1e6 == V0["revenue_usd_b"]["2020"] and THREE[2021][2020]["eps"] == V0["eps_normalized"]["2020"] == 3.46
assert THREE[2021][2019]["rev"] / 1e6 == V0["revenue_usd_b"]["2019"] and THREE[2021][2019]["eps"] == 1.68 and V0["eps_normalized"]["2019"] == 1.67        # the 10-K prints what the 8-K's quarters summed to $1.67
for fy in range(2022, 2026):                # no year of 2020-2024 is restated by a later 10-K of the range
    for y in (fy - 1, fy - 2):
        assert THREE[fy][y] == THREE[fy - 1][y], (fy, y)

# ── the one-off tests (the test and its mirror) on every one-off line of the releases' reconciliations, charges less benefits ──────────────────────
RECUR = ("Stock-based compensation expense and related employer payroll taxes", "Amortization of acquired intangible assets within cost of net revenues", "Amortization of acquired intangible assets within operating expenses",
         "Amortization of acquired intangible assets within cost of net revenues and operating expenses")
TAXROW = ("Tax effect of non-GAAP adjustments", "Income tax effects and adjustments")


def listed(q, j):
    """Each one-off item of column j (0 the quarter, 1 the year-ago quarter, 2 the year) in a release's two reconciliation tables: ('o' within operating income, 'n' below it, label)."""
    p, L = P[q], lines(P[q])
    h = max(k for k, ln in enumerate(L) if ln.startswith("Reconciliation of GAAP Operating"))
    n = 2 if q[1] == "1" else 4
    find = lambda pat, a: next(k for k in range(a, a + 45) if " | " in L[k] and re.match(pat, L[k]))
    a, b = find(r"GAAP operating income \|", h), find(r"Total non-GAAP operating income adjustments \|", h)
    it = {}
    for ln in L[a + 1:b]:
        note(p, ln)
        if label(ln) not in RECUR:
            it[("o", label(ln))] = nums(ln)[:n][j] * U
    assert abs(sum(nums(ln)[j] for ln in L[a + 1:b]) - row(p, "Total non-GAAP operating income adjustments", n, b)[1][j]) <= 2, (q, j)
    c, e = find(r"GAAP net income( \(loss\))? from continuing operations \|", b), find(r"Non-GAAP net income from continuing operations \|", b)
    tot = 0
    for ln in L[c:e]:
        if " | " not in ln:
            continue
        note(p, ln)
        v = nums(ln)[:n][j]
        tot += v
        if ln is not L[c] and not label(ln).startswith("Non-GAAP operating income from continuing") and label(ln) not in TAXROW:
            it[("n", label(ln))] = v * U
    assert abs(tot - row(p, "Non-GAAP net income from continuing operations", n, e)[1][j]) <= 2, (q, j, tot)
    return {k: v for k, v in it.items() if v}


def group(it):
    """The items in the sheet's own words: the stakes and warrants by name, the charges within operating income by the release's own label."""
    g = {}
    for (side, lab), v in it.items():
        l = lab.lower()
        if side == "o":
            k = "restructuring" if l == "restructuring" else "restructuring and executive bonuses" if "bonuses" in l else "legal matters" if "legal" in l else "costs of transactions" if "transaction related" in l else "other operating items"
        else:
            k = "the stake in Adevinta" if "adevinta" in l else "equity investments and warrants" if "investments and warrants" in l else "warrants" if "warrant" in l else "other items" if l.startswith("other significant") else "other investments"
            assert k != "other investments" or "invest" in l or "option" in l or "adyen" in l, lab
        g[k] = g.get(k, 0) + v
    return {k: v for k, v in g.items() if v}


def tested(net, it):
    c = sum(it.values())                                # above zero: net charges; below: net benefits
    wo = net + c
    bad = (c > 0 and c > net and net < 0.5 * wo) or (c < 0 and -c > wo)
    return dict(items_k=it, net_items_k=c, net_income_k=net, net_income_without_k=wo, kept=not bad)


S1, ONE = S["one_off_tests"], {}
for y in TENK:
    q = f"Q4 FY{y % 100}"
    ONE[y] = S1[str(y)] = dict(source=ID[q], published=REL[q][1], **tested(THREE[y][y]["net"], group(listed(q, 2))))
    ONE[y]["verdict"] = {2021: "left out: listed charges, less benefits, exceed the year's income, and it is under half of the year without them", 2022: "left out: a loss after listed charges that exceed it",
                         2023: "left out: listed benefits, less charges, exceed the income without them (the mirror test)"}.get(y, "kept: every listed one-off item, charges less benefits, before tax")
    assert ONE[y]["kept"] == (y > 2023), (y, ONE[y])
for y in (2019, 2020):                      # the years kept before, tested again on the fiscal 2021 10-K's figures
    S1[f"{y}_fy2021_10k"] = dict(source=ID[2021], published=TENK[2021][1], **tested(THREE[2021][y]["net"], S1[str(y)]["items_k"]), verdict="kept on the figures of the fiscal 2021 10-K")
    assert S1[f"{y}_fy2021_10k"]["kept"], y
NONGAAP = {}
for y in TENK:                              # the company's own non-GAAP figures (display and sensitivities), and its non-GAAP tax rate
    q = f"Q4 FY{y % 100}"
    L = lines(P[q])
    h = max(k for k, ln in enumerate(L) if ln.startswith("Reconciliation of GAAP Net Income"))
    NONGAAP[y] = (row(P[q], "Non-GAAP", 4, h)[1][2], float(re.findall(r"\(?([\d.]+)\)?%", note(P[q], next(ln for ln in L[h:] if re.match(r"Non-GAAP effective tax rate [-–] Continuing operations \|", ln))))[2]))
assert NONGAAP[2022][0] > 0
STAKE = lambda y: ONE[y]["items_k"]["the stake in Adevinta"]
OUT21 = (f"FY2021 is left out: GAAP {E(THREE[2021][2021]['eps'])} from continuing operations is under half of the year without its listed one-off charges, less benefits, of {M(ONE[2021]['net_items_k'])}, "
         f"the loss on the stake in Adevinta ({M(STAKE(2021))}) the largest (the one-off test)")
OUT22 = (f"FY2022 is left out: GAAP {E(THREE[2022][2022]['eps'])} from continuing operations, a loss after listed one-off charges, less benefits, of {M(ONE[2022]['net_items_k'])}, "
         f"the loss on the stake in Adevinta ({M(STAKE(2022))}) the largest (the one-off test)")
OUT23 = (f"FY2023 is left out: GAAP {E(THREE[2023][2023]['eps'])} from continuing operations holds listed one-off benefits, less charges, of {M(-ONE[2023]['net_items_k'])}, the gain on the stake in Adevinta "
         f"({M(-STAKE(2023))}) the largest, more than the {M(ONE[2023]['net_income_without_k'])} of income without them (the one-off test)")
OUTS = {2021: OUT21, 2022: OUT22, 2023: OUT23}

# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OLD = {y: next(x for x in V0["normalization"].split("; ") if x.startswith(f"FY{y} is left out")) for y in (2014, 2016, 2017)}
RIVALS = "We encounter vigorous competition in our business from numerous sources."
CYCLE = {2021: "macroeconomic conditions, such as the ongoing COVID-19 pandemic, may also contribute to fluctuations in revenues and margins",
         2022: "macroeconomic conditions, including the impact of COVID-19, disrupted seasonal patterns in net revenues",
         2023: "macroeconomic conditions, including the impact of COVID-19, have in the past disrupted seasonal patterns in net revenues",
         2024: "We expect volume on our Marketplace platforms to trend with general consumer buying patterns.",
         2025: "Our business model is dependent upon consumer engagement and spending, which is difficult to predict and which can vary materially due to many factors, including macroeconomic conditions"}
B1 = "eBay is a global commerce leader through our Marketplace platforms which connect millions of buyers and sellers in more than 190 markets around the world."
B2 = "eBay Inc. is a global commerce leader that connects people and builds communities to create economic opportunity for all."
BUSINESS = {2021: B1, 2022: B1, 2023: B2, 2024: B2, 2025: B2}
BUY = {2021: "In February 2022, our Board authorized an additional $4.0 billion stock repurchase program, with no expiration from the date of authorization.",
       2022: "As of December 31, 2022, a total of approximately $2.8 billion remained available for future repurchases of our common stock under our stock repurchase programs.",
       2023: "In February 2024, our Board authorized an additional $2.0 billion stock repurchase program, with no expiration from the date of authorization.",
       2024: "In February and December 2024, our Board authorized an incremental $2.0 billion and $3.0 billion, respectively, under our stock repurchase program in addition to the $4.0 billion previously authorized in 2022.",
       2025: "In February 2026, our Audit Committee, pursuant to delegated authority from our Board, authorized an incremental $2.0 billion under our stock repurchase program in addition to the $5.0 billion previously authorized in 2024."}
DIVQ = {2021: (0.88, "In February 2022, we declared a quarterly cash dividend of $0.22 per share of common stock to be paid on March 18, 2022 to stockholders of record as of March 10, 2022."),
        2022: (1.00, "In February 2023, we declared a quarterly cash dividend of $0.25 per share of common stock to be paid on March 24, 2023 to stockholders of record as of March 10, 2023."),
        2023: (1.08, "In February 2024, we declared a cash dividend for the first quarter of 2024 of $0.27 per share of common stock to be paid on March 25, 2024 to stockholders of record as of March 11, 2024."),
        2024: (1.16, "In February 2025, our Board declared a cash dividend of $0.29 per share of common stock to be paid on March 28, 2025 to stockholders of record as of March 14, 2025."),
        2025: (1.24, "In February 2026, our Audit Committee, pursuant to delegated authority from our Board, declared a cash dividend of $0.31 per share of common stock to be paid on March 20, 2026 to stockholders of record as of March 6, 2026.")}
ONLINE = {y: "list, sell, buy, and pay for similar items through a variety of competing online, mobile and offline channels" for y in (2021, 2022, 2023, 2024)}
ONLINE[2025] = "list, sell, buy and pay for similar items through a variety of competing online, mobile and offline channels"
AI1 = "Through technologies like artificial intelligence, we are anticipating the needs of buyers, sellers and developers"
AIQ = {2021: ("names artificial intelligence as a tool alone", [AI1]), 2022: ("names artificial intelligence as a tool alone", [AI1]),
       2023: ("names generative AI as a tool and as a risk of use, not as a rival", ["Through technologies like AI, including generative AI (“GAI”), we are anticipating the needs of buyers, sellers and developers"]),
       2024: ("names generative AI as a tool, and as a new way for shoppers to search that may send it less traffic", ["If current and future AI technologies do not send referrals to eBay at the rate of traditional search engines for any reason, the amount of buyer and seller traffic using our platforms could decrease"]),
       2025: ("counts AI tools among the businesses it competes with, and says that they may send it less traffic", ["e-commerce, live commerce, advertising, search engines, social media, and AI-powered tools (such as agents and chatbots)",
              "If AI technologies do not send referrals to eBay at the rate of traditional search engines for any reason, consumer traffic on our platforms could decrease"])}
CRY = "disclosure requirements for certain crypto assets"
CLD = "established a private cloud environment"
GM = {2021: ("Payment processing costs outgrow fees", "primarily due to an increase in payment processing costs as we transitioned customers to our payments platform throughout 2021"),
      2022: ("Payment processing costs outgrow fees", "primarily due to higher payment processing costs incurred for managed payments"),
      2023: ("International shipping costs outgrow fees", "primarily driven by a $96 million increase related to the launch of eBay International Shipping"),
      2024: ("Promoted listings costs and indirect taxes outgrow fees", "primarily due to a $53 million increase related to the expansion of promoted listings products, a $50 million increase related to indirect tax expenses"),
      2025: ("Shipping costs outgrow fees", "primarily due to increases of $108 million in shipping costs")}
pub2id = {v["published"]: v["sources"][0] for v in S["history_vintages"]}


def words(fy):
    """The passages, cash flows and theme readings of one 10-K."""
    p = P[fy]
    t = text(p).lower()
    for x in ("cyclical", "streaming", "electric vehicle", "cryptocurrenc", "bitcoin", "blockchain", "glp-1", "obesity", "weight loss"):
        assert x not in t, (fy, x)
    assert not re.search(r"\b(oil|coal)\b", t) and len(re.findall(r"\bgas\b", t)) == t.count("greenhouse gas"), fy
    assert ("cloud" in t) == (fy == 2025) and ("crypto" in t) == (fy >= 2023) and ("generative" in t) == (fy >= 2023), fy
    cf, cx, rp, dv = (row(p, x, 3)[1][0] * U for x in ("Net cash provided by continuing operating activities", "Purchases of property and equipment", "Repurchases of common stock", "Payments for dividends"))
    da, dq = DIVQ[fy]
    for q in [BUSINESS[fy], RIVALS, CYCLE[fy], BUY[fy], dq, ONLINE[fy], GM[fy][1]] + AIQ[fy][1] + ([CRY] if fy >= 2023 else []) + ([CLD] if fy == 2025 else []):
        quote(p, q)
    k = f"the FY{fy} 10-K"
    reads = dict(CLOUD=f"{k} does not use the word cloud" if fy < 2025 else f"{k} uses the word cloud for eBay's own computing ('{CLD}') and in an accounting note",
                 ECOMMERCE=f"eBay is itself an online marketplace ({k}: its users can '{ONLINE[fy]}')", STREAMING=f"{k} does not use the word streaming",
                 ENERGY_TRANSITION=f"{k} does not use the words oil or coal", EV=f"{k} does not use the words electric vehicle",
                 CRYPTO=f"{k} does not use the words cryptocurrency, bitcoin or blockchain" + (f", and names crypto assets in an accounting note alone ('{CRY}')" if fy >= 2023 else ""),
                 GENAI=f"{k} {AIQ[fy][0]} (" + "; ".join(f"'{x}'" for x in AIQ[fy][1]) + ")")
    if fy > 2021:                   # the theme goes live after the fiscal 2022 10-K has replaced this one
        reads["GLP1"] = f"{k} does not use the words GLP-1 or obesity"
    return dict(fcf_label=f"FY{fy % 100:02d}", fcf_b=round((cf + cx) / 1e6, 4), fcf_note=f"cash from continuing operations {M(cf)} less purchases of property and equipment {M(-cx)}, FY{fy} 10-K",
                cash_return_text=f"FY{fy % 100:02d} stock repurchases {M(-rp)} and dividends {M(-dv)}; '{dq}' (FY{fy} 10-K); '{BUY[fy]}'",
                dividend_annual=da, dividend_note=f"four times the quarterly rate: '{dq}' (FY{fy} 10-K)", kind="DURABLE",
                why=f"the FY{fy} 10-K describes its trade so: '{BUSINESS[fy]}'; rivals: '{RIVALS}'; demand: '{CYCLE[fy]}'; the word cyclical is not in that 10-K", theme_reads=reads, gm_trigger=GM[fy][0])


def vintage(prev, fy):
    """One vintage: each year from this 10-K's statement of income if it gives it, else as in the vintage before it."""
    table, sid, pub = THREE[fy], ID[fy], TENK[fy][1]
    years = range(fy - 9, fy + 1)
    d, d0 = table[fy], table[fy - 1]
    exc = {y: x for y, x in prev["eps_excluded"].items() if int(y) in years}
    for y in OUTS:
        if y in years and y <= fy:
            src = table if y in table else None
            c = ONE[y]["net_items_k"]
            exc[str(y)] = dict(gaap=src[y]["eps"], reason="the one-off test", **{"net_charges_k" if c > 0 else "net_benefits_k": abs(c)}, net_income_k=src[y]["net"]) if src else exc[str(y)]
    drop = {int(y) for y in exc}
    val = lambda y, k0, k1, div: table[y][k1] / div if y in table else prev[k0][str(y)]
    when = lambda y, k0: pub if y in table else prev[k0][str(y)]
    pub2id[pub] = sid
    shp = {str(y): when(y, "shares_published") for y in years}
    epp = {str(y): when(y, "eps_published") for y in years if y not in drop}
    ids = sorted({pub2id[x] for x in list(shp.values()) + list(epp.values())}, key=lambda s: -int(s[2:]))
    assert ids[0] == sid
    old3 = [y for y in years if y not in table]
    first18 = [f"FY{y % 100:02d}" for y in years if 2016 <= y <= 2018]
    pp = [f"FY{y % 100:02d}" for y in years if y in (2012, 2013, 2015)]
    pp = pp[0] if len(pp) == 1 else ", ".join(pp[:-1]) + " and " + pp[-1] if pp else ""
    basis = ("GAAP diluted EPS to the cent as printed, each year from the latest 10-K that reports it: from continuing operations: FY19 on without StubHub, Classifieds and eBay Korea"
             + (", " + (first18[0] + " to " + first18[-1] if len(first18) > 1 else first18[0]) + " with eBay Korea" if first18 else "") + (f", {pp} with all three" if pp else "")
             + ("; revenue of 2016 on on the revenue standard adopted in 2018" if min(years) < 2016 else "; revenue on the revenue standard adopted in 2018"))
    outs = [{**OLD, **OUTS}[y] for y in sorted(drop)]
    q = f"Q4 FY{fy % 100}"
    below = sum(v for (s, l), v in listed(q, 2).items() if s == "n")        # one-off items below operating income: charges above zero
    pre = d["pre"] + below
    if fy in OUTS:
        rate, tnote = round(NONGAAP[fy][1] / 100, 4), f"the company's non-GAAP effective tax rate for the year (the {q} release), because the year's own provision follows its one-off items; display only"
    else:
        rate, tnote = round(-d["tax"] / pre, 4), f"provision {M(-d['tax'])} over the same pre-tax income"
    w = dict(published=pub, published_note=f"FY{fy} 10-K", fiscal_year="the calendar year", company="eBay Inc.", exchange="Nasdaq", fy_label=f"FY{fy % 100:02d}", business_line="an online marketplace", sources=ids,
             eps_normalized={str(y): val(y, "eps_normalized", "eps", 1) for y in years if y not in drop}, eps_published=epp,
             revenue_usd_b={str(y): val(y, "revenue_usd_b", "rev", 1e6) for y in years}, diluted_shares_m={str(y): val(y, "diluted_shares_m", "shares_k", 1000) for y in years}, shares_published=shp,
             normalization="; ".join([basis] + outs), pe_window_start="1998-09-24", prev_fy_op_margin=r2(d["op"] / d["rev"] * 100), prev_fy_op_margin_note=f"{M(d['op'])} of {M(d['rev'])} (FY{fy} 10-K)",
             prev_fy_op_margin_like=r2(d["op"] / d["rev"] * 100), prev_fy_pretax_margin=r2(pre / d["rev"] * 100),
             prev_fy_pretax_margin_note=f"income before income taxes {M(d['pre'])} from continuing operations without {M(abs(below))} of net {'losses' if below > 0 else 'gains'} on investments and warrants",
             prev_fy_gross_margin=r2(d["gp"] / d["rev"] * 100), prev_fy_sales_growth=r1(pct(d0["rev"], d["rev"])), tax_rate=rate, tax_note=tnote,
             groups=[["Marketplace", round(d["rev"] / 1e6, 6), r1(pct(d0["rev"], d["rev"]))]], groups_basis=f"FY{fy % 100:02d} net revenues, one segment ({sid})", **words(fy), eps_excluded=dict(sorted(exc.items())))
    assert old3 and set(w["eps_normalized"]) | set(exc) == {str(y) for y in years}
    return w


VINT, prev = {}, V0
for fy in TENK:
    prev = VINT[fy] = vintage(prev, fy)
S["history_vintages"] += list(VINT.values())

# ── the quarterly prints and their guides ─────────────────────────────────────────────────────────────────────────────────────────────────
nextq = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[-2:]) + (q[1] == '4'):02d}"
SALES = {p["quarter"]: p["raw"]["sales_k"] for p in S["prints"]}
SALES["Q1 FY21"] = next(r for r in S["print_recasts"] if r["quarter"] == "Q1 FY21")["fields"]["raw"]["sales_k"]       # without eBay Korea
SALES["Q4 FY20"] = next(g for g in reversed(S["guides"]) if g["quarter"] == "Q4 FY21")["prior_sales_m"] * U              # the same, as the Q3 FY21 release prints it
ASU = "eBay adopted the standard effective January 1, 2026 using the full retrospective method, which required the restatement of each prior reporting period presented."
DEPOP_IN = "This outlook includes the expected impact from Depop."
GUIDES = []


def figures(ln):
    """The two ranges of an outlook row, GAAP then non-GAAP; a figure in parentheses is a loss."""
    v = [-float(a) if a else float(b) for a, b in re.findall(r"\$\s?(?:\((\d+\.\d+)\)|(\d+\.\d+))", ln)]
    assert len(v) == 4 and v[0] <= v[1] and v[2] <= v[3], ln
    return v


def table(p, i, head, end):
    """The outlook table's revenue and EPS rows for one period (the words of its heading and its day)."""
    L = lines(p)
    k = next((k for k in range(i, min(i + 24, len(L))) if L[k].startswith(head)), None)
    if k is None:
        return None
    assert end in L[k] + " " + L[k + 1], (p, head, end, L[k:k + 2])
    note(p, L[k + 1])
    rv = next(x for x in L[k:k + 5] if re.match(r"Net [Rr]evenues? \|", x))
    ep = next(x for x in L[k:k + 6] if re.match(r"Diluted EPS( from continuing operations)? \|", x))
    note(p, rv), note(p, ep)
    a, b = figures(rv), figures(ep)
    assert a[:2] == a[2:]
    return [round(x * 1000, 3) for x in a[:2]], b, rv, ep


for q, (acc, pub, at) in REL.items():
    p, L, sid = P[q], lines(P[q]), ID[q]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    h = max(k for k, ln in enumerate(L) if ln.strip() == "Unaudited Condensed Consolidated Statement of Income")
    note(p, next(x for x in L[h:h + 6] if re.match(rf"{fy} \| {fy - 1}\b", x)))
    assert any("In millions" in x for x in L[h:h + 6]), q
    width = 2 if n == 1 else 4
    cols = statement(p, h, width)
    b, a = cols[0], cols[1]
    key = f"Q{n} FY{(fy - 1) % 100:02d}"
    assert abs(SALES[key] - a["rev"]) <= 1001, (q, SALES[key], a["rev"])
    SALES[q] = b["rev"]
    ty = max(k for k, ln in enumerate(L) if ln.startswith("Unaudited Summary of Consolidated Net Revenues"))
    tl = next(ln for ln in L[ty:ty + 20] if label(ln) == "Total net revenues")
    five = cells(note(p, tl))
    assert five[0] * U == b["rev"] and abs(five[4] * U - a["rev"]) <= 1001, (q, five)
    base = {}
    for ln in L[ty:L.index(tl, ty)]:            # transaction and marketing revenues, printed apart to the third quarter of 2022
        if label(ln) in ("Net transaction revenues", "Marketing services and other revenues"):
            note(p, ln)
            base[{"Net transaction revenues": "transaction revenues"}.get(label(ln), "marketing services and other")] = cells(ln)
    assert (len(base) == 2) == ((fy, n) <= (2022, 3)) and (not base or abs(sum(v[0] for v in base.values()) - five[0]) <= 1), q
    prior = five[3]
    opx = max(k for k, ln in enumerate(L) if "Supplemental Operating Data" in ln)
    t = cells(row(p, ("Total GMV", "Total Gross Merchandise Volume"), 5, opx)[0])
    gmv, gmv0 = t[0], t[4]
    k1 = next(k for k in range(opx, len(L)) if L[k].startswith("Gross Merchandise Volume"))
    x1, x2 = (cells(row(p, s, 5, k1)[0]) for s in ("U.S.", "International"))
    assert abs(x1[0] + x2[0] - gmv) <= 1 and abs(x1[4] + x2[4] - gmv0) <= 1, q
    act = cells(row(p, "Active Buyers", 5, opx)[0])
    bs = max(k for k, ln in enumerate(L) if ln.startswith("Unaudited Condensed Consolidated Balance Sheet"))
    assert re.match(rf"{QE[n]}, ?{fy} \|", L[bs + 1]), (q, L[bs + 1])
    cash = sum(row(p, x, 2, bs, bs + 36)[1][0] for x in ("Cash and cash equivalents", "Short-term investments", "Long-term investments")) * U
    debt = [f"{nm} debt {M(row(p, lab, 2, bs, bs + 42)[1][0] * U)}" for nm, lab in (("short-term", "Short-term debt"), ("long-term", "Long-term debt"))]
    ade = [nums(note(p, ln))[0] for ln in L[bs:bs + 36] if ln.startswith("Equity investment in Adevinta |")]
    assert sum(1 for x in ade if x) <= 1
    raw = dict(sales_k=b["rev"], sales_prior_k=a["rev"], sales_prev_q_k=five[1] * U, gross_profit_k=b["gp"], gross_profit_prior_k=a["gp"],
               op_income_k=b["op"], op_income_prior_k=a["op"], opex_k=b["opex"], opex_prior_k=a["opex"], gmv_m=gmv, gmv_prior_m=gmv0)
    gm, gm0 = b["gp"] / b["rev"] * 100, a["gp"] / a["rev"] * 100
    om, om0 = b["op"] / b["rev"] * 100, a["op"] / a["rev"] * 100
    der = dict(raw=raw, sales_b=round(b["rev"] / 1e6, 4), sales_pct=r1(pct(a["rev"], b["rev"])), seq_pct=r1(pct(five[1] * U, b["rev"])), gmv_b=round(gmv / 1000, 3), gmv_pct=r1(pct(gmv0, gmv)),
               gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(a["opex"], b["opex"])),
               opex_gap_pp=r1(pct(a["opex"], b["opex"]) - pct(a["rev"], b["rev"])))
    it, bits = group(listed(q, 0)), []
    side = lambda v, g, l: f"{M(abs(v))} of {g if v < 0 else l}"
    hold = [side(it[k], "gains", "losses") + " on " + k for k in ("the stake in Adevinta", "warrants", "other investments", "equity investments and warrants", "other items") if it.get(k)]
    if hold:
        bits.append("net income holds " + " and ".join(hold) + ", before tax")
    opn = [side(it[k], "benefits from", "charges for") + " " + k for k in ("restructuring", "restructuring and executive bonuses", "legal matters", "costs of transactions", "other operating items") if it.get(k)]
    if opn:
        bits.append("operating income holds " + " and ".join(opn))
    if n < 4 and fy == 2026:
        quote(p, ASU)
        bits.append("the figures of the year before are restated for the software cost standard adopted on January 1, 2026")
    if (fy, n) in ((2021, 4), (2022, 1), (2022, 2)):
        bits.append("Classifieds and eBay Korea are in discontinued operations in both years")
    if any(ade):
        bits.append(f"the stake in Adevinta, {M(sum(ade) * U)}, is not in the cash and investments figure")
    m = re.search(r"eBay's (?:Board of Directors|Audit Committee)[^.]*? declared a (?:\w+ quarter 20\d\d )?cash dividend of \$(0\.\d\d) per share", text(p))
    rate = float(m.group(1))
    pr = dict(quarter=q, q=n, fy=fy, published=pub, source=sid, release=f"{sid}, released after the close of {at[:10]}", **der, eps_q=b["eps"], eps_q_prior=a["eps"], diluted_shares_m=b["shares_k"] / 1000,
              cash_b=round(cash / 1e6, 3), debt_note=" and ".join(debt), sales_note=f"{M(b['rev'])} against {M(a['rev'])}" + ("; " + ", ".join(f"{s} {M(v[0] * U)}{yoy((v[0], v[4]))}" for s, v in base.items()) if base else ""),
              gmv_note=f"gross merchandise volume ${gmv:,.0f}M against ${gmv0:,.0f}M (U.S. ${x1[0]:,.0f}M, International ${x2[0]:,.0f}M); active buyers {act[0]:g}M against {act[4]:g}M",
              eps_note=f"GAAP diluted EPS from continuing operations {E(b['eps'])} against {E(a['eps'])}", shares_note=f"{b['shares_k'] / 1000:,.1f}M diluted shares" + (" (a loss: the basic count)" if b["net"] < 0 else ""),
              note="; ".join(bits), next_print=f"{nextq(q)} release, for the quarter ending {QE[n % 4 + 1]}, {fy + (n == 4)}",
              dividend_annual=round(4 * rate, 2), dividend_note=f"four times the quarterly rate: '{note(p, m.group(0))}' ({q} release)")
    if n == 4:
        g, g0, z, v = cols[2], cols[3], THREE[fy][fy], VINT[fy]
        assert g == z, (q, {k: (g[k], z[k]) for k in g if g[k] != z[k]})
        note_ = f"FY{fy % 100} is left out: {OUTS[fy].split(': ', 1)[1]} ({q} release)" if fy in OUTS else f"FY{fy % 100} ${g['eps']:.2f} (as reported in the {q} release)"
        pr["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=None if fy in OUTS else g["eps"], revenue_usd_b=g["rev"] / 1e6, diluted_shares_m=g["shares_k"] / 1000, normalization_note=note_,
                               op_margin=r2(g["op"] / g["rev"] * 100), op_margin_note=f"{M(g['op'])} of {M(g['rev'])} ({q} release)", op_margin_like=r2(g["op"] / g["rev"] * 100),
                               pretax_margin=v["prev_fy_pretax_margin"], pretax_margin_note=v["prev_fy_pretax_margin_note"], gross_margin=r2(g["gp"] / g["rev"] * 100),
                               sales_growth=r1(pct(g0["rev"], g["rev"])), tax_rate=v["tax_rate"], tax_note=v["tax_note"])
        if fy in OUTS:
            pr["fy_actual"]["eps_gaap"] = g["eps"]
    S["prints"].append(pr)

    nq = nextq(q)
    ny, nn = 2000 + int(nq[-2:]), int(nq[1])
    i = max(k for k, ln in enumerate(L) if ln.startswith("The guidance figures provided below"))
    rng, ep, rv, er = table(p, i, "Three Months Ending", f"{QE[nn]}, {ny}")
    g = dict(fy=ny, published=pub, source=sid, doc=f"{q} release, {at[:10]}", quarter=nq, level_m=rng, prior_label=f"Q{nn} FY{ny % 100 - 1:02d}", prior_sales_m=prior, yoy_pct=[r1(pct(prior, x)) for x in rng], quote=rv,
             eps_q_gaap=ep[:2], eps_q_non_gaap=ep[2:])
    yr = table(p, i, "Twelve Months Ending", f"December 31, {ny}")
    assert (yr is not None) == ((fy, n) in ((2021, 4), (2022, 1), (2022, 2), (2022, 3), (2023, 3), (2024, 3), (2025, 3), (2026, 3))), q      # from 2023 a year's range comes with the third quarter alone
    if yr:
        yg, ye, yv, yw = yr
        g.update(rev_guide_m=yg, rev_quote=yv, eps_guide=ye[:2], eps_row=yw, eps_non_gaap=ye[2:])
        if (fy, n) == (2023, 3):
            g["eps_guide_note"] = f"the range holds the gains of the first nine months on the stake in Adevinta ({M(-sum(v for (s, l), v in listed(q, 2).items() if 'Adevinta' in l))} before tax)"
    if q == "Q4 FY25":
        quote(p, "The Business Outlook includes the impact of adopting the standard.")
        g["quarter_note"] = "The Business Outlook includes the impact of adopting the standard."
        g["basis_note"] = "the range is on the software cost standard of 2026, which leaves revenue as it is; the EPS of fiscal 2025 is not"
    if q == "Q2 FY26":
        g["quarter_note"] = quote(p, DEPOP_IN)
        g["basis_note"] = "the range holds Depop, bought on July 30, 2026, and the year-ago quarter does not"
    if q == "Q3 FY26":
        g["basis_note"] = "the range holds Depop, bought on July 30, 2026, and the year-ago quarter does not"
    GUIDES.append(g)
P_ = {p["quarter"]: p for p in S["prints"]}
last = next(g for g in reversed(S["guides"]) if g["quarter"] == "Q4 FY21")
for g in GUIDES + [last]:         # each guided quarter's year-ago figure is the year-ago column of its own release
    if g["quarter"] in P_:
        assert abs(g["prior_sales_m"] - P_[g["quarter"]]["raw"]["sales_prior_k"] / 1000) < 1.01, g["quarter"]
S["guides"] += GUIDES
assert [g["eps_guide"] for g in GUIDES if g.get("eps_guide") and g["eps_guide"][1] < 0] == [[-0.25, -0.05], [-1.98, -1.83], [-2.74, -2.68]]

# ── notices (words that set no field) and the day each is overtaken ──────────────────────────────────────────────────────────────────────────
DEPOP = "it has entered into a definitive agreement to acquire Depop, Inc., a leading C2C fashion marketplace, from Etsy, Inc. in an all-cash transaction valued at approximately $1.2 billion"
for k, key, until, s, intro in (
        ("cut_2023", "cut_2023", "next print", "approximately 500 employees globally know that their jobs will be eliminated. This number represents about 4% of our total employee base.", "a message to employees of February 7, 2023: '{q}'"),
        ("adev_offer", "adev_offer", "adev_amend", "eBay would sell 50% of its shares for an estimated USD $2.2 billion and would exchange the remaining shares for an equity stake of approximately 20% in the newly privatized company.",
         "the stake in Adevinta is to be sold in part, if an offer for all its shares completes (press release of November 21, 2023: '{q}')"),
        ("cut_2024", "cut_2024", "next print", "a reduction of the Company’s current workforce by approximately 1,000 employee roles, or 9%", "on January 23, 2024 the company announced '{q}', and said that '{r}'"),
        ("adev_amend", "adev_amend", "adev_sold", "increases the cash expected to be received by eBay at the closing of the Transactions by approximately $270 million and reduces eBay's expected ownership in Adevinta from approximately 20% to approximately 18%",
         "the stake in Adevinta is to be sold in part, for about $2.4 billion (amendments of May 10, 2024, whose effect '{q}')"),
        ("adev_sold", "adev_sold", "next print", "completed the previously announced sale of (1) 227,115,592 shares of Adevinta ASA (“Adevinta”) to Aurelia BidCo 1 Norway AS (“BidCo 1”) in exchange for approximately $2.4 billion in cash",
         "on May 29, 2024 eBay '{q}', and exchanged the rest for shares in its new owner"),
        ("aurelia_sold", "aurelia_sold", "next print", "completed the sale of 96,745,804 ordinary shares of Aurelia Netherlands Topco B.V. to Aurelia UK Feederco Limited, a private limited company incorporated under the laws of England and Wales, for approximately $1.04 billion in cash",
         "on November 25, 2024 a subsidiary '{q}' (a part of what the Adevinta shares were exchanged for)"),
        ("buyback_dec", "buyback_dec", "next print", "authorized an incremental $3.0 billion under our stock repurchase program", "on December 12, 2024 the board '{q}'"),
        ("depop_deal", "Q4 FY25", "depop_done", DEPOP, "Depop is to join (Q4 FY25 release: '{q}'); no range says that it holds it"),
        ("gamestop", "gamestop", "gamestop_no", "it has received an unsolicited, non-binding acquisition proposal from GameStop", "the company confirmed on May 4, 2026 that '{q}'"),
        ("gamestop_no", "gamestop_no", "next print", "the company’s Board of Directors has determined to reject GameStop’s unsolicited, non-binding acquisition proposal", "on May 12, 2026 the company announced that '{q}'"),
        ("depop_done", "Q2 FY26", "next print", "The transaction closed on July 30, 2026. We paid $1.4 billion in cash, inclusive of preliminary purchase price adjustments, subject to finalization.", "Depop has joined (Q2 FY26 release: '{q}')"),
        ("cut_2026", "cut_2026", "next print", "a reduction of the Company’s current global workforce by approximately 9%", "on October 20, 2026 the company announced '{q}', and said that '{r}'")):
    quote(P[key], s)
    r = {"cut_2024": "at least consistent with or, in the case of some measures, slightly above, the higher end of the guidance for the quarter and year ended December 31, 2023",
         "cut_2026": "it expects to report financial results for the quarter ended September 30, 2026 above the guidance ranges for the quarter"}.get(k, "")
    if r:
        quote(P[key], r)
    t = intro.format(q=s, r=("results would be " if k == "cut_2024" else "") + r)
    if k == "cut_2024":
        t = t.replace(f"said that 'results would be {r}'", f"said that its results would be '{r}'; no range changed")
    S["notices"].append(dict(id=k, published=S["sources"][ID[key]]["published"], source=ID[key], until=until, text=t))
assert "no range changed" in next(x for x in S["notices"] if x["id"] == "cut_2024")["text"]

new = json.dumps(S, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_ebay_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    same = COMMITTED == new
    print("EBAY.json", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(new)
print("wrote", OUT, f"{len(S['prints'])} prints, {len(S['guides'])} guides, {len(S['history_vintages'])} vintages, {sum(map(len, CHECKLIST.values()))} strings to check")
