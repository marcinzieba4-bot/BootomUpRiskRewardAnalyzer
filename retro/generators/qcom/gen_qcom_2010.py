#!/usr/bin/env python3
"""
Extend retro/facts/QCOM.json (Qualcomm Incorporated, CIK 804328) with 2010-2013, every 2008-2009 fact unchanged (retro/README.md, "QCOM 2010-2013").

    python3 retro/tools/edgar.py index 804328 DIR               # and gen_qcom.py's downloads (its docstring), which this file reads too
    python3 retro/tools/edgar.py fetch 804328 DIR --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/qcom/gen_qcom_2010.py DIR       # writes retro/facts/QCOM.json and DIR/checklist_qcom_2010.json (--check compares)
    python3 -I retro/tools/verbatim.py DIR/checklist_qcom_2010.json

gen_qcom.py is run first, up to the point where it would write, so the 2008-2009 facts are read from the filings again; their text must have
BASE_SHA, the hash of the sheet that range was built on. Its readers (row, nums, quote, statement, grow, segment_text) are used here as they are.
Every raw figure is read from its own row by label, every rate and margin is computed, every quotation is asserted in its own filing. Asserted
too: operating income from its lines; the five-year data against the statements; each Q4 release's full year against the 10-K of the same evening;
each year-ago column against the filing that first printed it (the columns that differ are listed in RECAST); the four quarters of each year
against the year; each stated growth range against the computed one; acceptance times against EDGAR's index. Only filings to 2013-12-31 are read.

To extend: write the next generator the same way, with this one's sheet as its base.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gen_qcom.py"), encoding="utf-8") as _fh:
    _src = _fh.read()
exec(compile(_src[:_src.index("\nout = json.dumps(facts")], "gen_qcom.py", "exec"))
BASE_SHA = "2cb00766fe2b71b203c9b5dee2ed12fde9da10eed94c90c2333a1d3a52106eb8"
assert hashlib.sha256((json.dumps(facts, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs"
CHECKLIST.clear()
N0 = {k: len(facts[k]) for k in ("history_vintages", "prints", "guides", "dividends")}
KEYS["tot"] += ("Total costs and expenses",)

# ── sources ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
NEW = [  # (key, accession, published, acceptance in ET)
    ("Q1 FY10", "0000950123-10-005681", "2010-01-28", "2010-01-27 16:13"), ("Q2 FY10", "0000950123-10-036686", "2010-04-22", "2010-04-21 16:11"),
    ("Q3 FY10", "0000950123-10-066825", "2010-07-22", "2010-07-21 16:05"), ("Q4 FY10", "0000950123-10-100102", "2010-11-04", "2010-11-03 16:10"),
    (2010, "0000950123-10-100207", "2010-11-04", "2010-11-03 17:18"), ("ATHR", "0000950123-11-000786", "2011-01-06", "2011-01-05 17:20"),
    ("Q1 FY11", "0000950123-11-005563", "2011-01-27", "2011-01-26 16:07"), ("Q2 FY11", "0000950123-11-037275", "2011-04-21", "2011-04-20 16:12"),
    ("ATHC", "0000950123-11-053544", "2011-05-25", "2011-05-24 16:40"), ("Q3 FY11", "0001193125-11-192491", "2011-07-21", "2011-07-20 16:27"),
    ("Q4 FY11", "0001193125-11-292735", "2011-11-03", "2011-11-02 16:05"), (2011, "0001234452-11-000360", "2011-11-03", "2011-11-02 16:08"),
    ("Q1 FY12", "0001193125-12-034313", "2012-02-02", "2012-02-01 16:04"), ("Q2 FY12", "0001193125-12-168316", "2012-04-19", "2012-04-18 16:03"),
    ("Q3 FY12", "0001193125-12-306120", "2012-07-19", "2012-07-18 16:07"), ("Q4 FY12", "0001193125-12-457398", "2012-11-08", "2012-11-07 16:06"),
    (2012, "0001234452-12-000371", "2012-11-08", "2012-11-07 16:15"), ("Q1 FY13", "0001193125-13-029954", "2013-01-31", "2013-01-30 16:07"),
    ("Q2 FY13", "0001193125-13-170370", "2013-04-25", "2013-04-24 16:10"), ("Q3 FY13", "0001234452-13-000291", "2013-07-25", "2013-07-24 16:03"),
    ("Q3A", "0001234452-13-000297", "2013-07-25", "2013-07-24 19:59"), ("Q4 FY13", "0001234452-13-000482", "2013-11-07", "2013-11-06 16:08"),
    (2013, "0001234452-13-000483", "2013-11-07", "2013-11-06 16:22")]
NQ, SID = [k for k, *_ in NEW if re.match(r"Q\d FY", str(k))], {}
TITLE = {"ATHR": ("Qualcomm 8-K of January 5, 2011: the agreement to acquire Atheros (exhibit 99.1)", "the agreement, no guided number"),
         "ATHC": ("Qualcomm 8-K of May 24, 2011: the acquisition of Atheros completed (exhibit 99.1)", "the completion, no guided number"),
         "Q3A": ("Qualcomm 8-K/A of July 24, 2013: the corrected Q3 FY13 release (exhibit 99.1)", "retained earnings and the totals that hold them corrected; no figure used here changes")}
YRS = lambda fy: f"the fiscal {fy} history vintage (five-year data {fy - 4}-{fy}, statements {fy - 2}-{fy}), segments"
MONTH = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
for n, (k, acc, pub, acc_t) in enumerate(NEW, 29):
    SID[k] = f"QC{n}"
    u = next(x for x in IDX[acc] if isinstance(x, str) and re.match(r"\d{4}-\d\d-\d\dT", x))
    assert u[14:16] == acc_t[14:16] and (int(u[11:13]) - int(acc_t[11:13])) % 24 in (4, 5) and acc_t[:10] < pub <= "2013-12-31", (acc, u, acc_t)
    if isinstance(k, int):
        KID[k], TENK[k] = SID[k], (SID[k], acc, "10-K__*.rows.txt", pub, f"accepted {acc_t} ET {AFTER} {pub}")
        K[k] = doc(acc, "tenk", "10-K__*.rows.txt")
        title, sup = f"Qualcomm Incorporated 10-K for fiscal {k}", YRS(k)
    elif k in TITLE:
        title, sup = TITLE[k]
    else:
        day = f"{MONTH[int(acc_t[5:7]) - 1]} {int(acc_t[8:10])}"
        REL[k] = (SID[k], acc, pub, day, acc_t)
        R[k] = doc(acc, "eightk", "EX-99.1*.rows.txt")
        title, sup = f"Qualcomm {k} earnings release (8-K exhibit 99.1)", f"the {k} statement of operations and balance sheet, the business outlook"
    SRC[SID[k]] = dict(published=pub, filed=f"accepted {acc_t} ET {AFTER} {pub}", title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
P_ATHR, P_ATHC = (doc(next(x[1] for x in NEW if x[0] == k), "eightk", "EX-99.1*.rows.txt") for k in ("ATHR", "ATHC"))
P_3A = doc("0001234452-13-000297", "eightk", "EX-99.1*.rows.txt")
QUARTERS += NQ
YEARS = (2010, 2011, 2012, 2013)

# ── the 10-Ks: statements, five-year data, shares ───────────────────────────────────────────────────────────────────────────────────────
UNREST = {}
for fy in YEARS:
    path, L = K[fy], lines(K[fy])
    i = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED STATEMENTS OF OPERATIONS" and any(x.strip() in ("Operating expenses:", "Costs and expenses:") for x in L[k:k + 12]))
    j = next(k for k in range(i, i + 60) if L[k].startswith("See accompanying notes"))
    out_, rows_ = statement(path, 3, i, j)
    assert re.search(rf"{fy}\*? \| .*{fy - 1}\*? \| .*{fy - 2}\*?", " ".join(L[i:i + 6])), fy
    IS[fy] = {fy - k: out_[k] for k in range(3)}
    IS[fy]["rows"], ISPOS[fy] = rows_, (i, j)
    i5 = next(k for k, ln in enumerate(L) if ln.startswith("Statement of Operations Data:"))
    rv, op = row(path, "Revenues", 5, i5, i5 + 4), row(path, "Operating income", 5, i5, i5 + 4)
    if fy == 2010:
        ec = row(path, "Net income — diluted", 5, i5, i5 + 12)
        assert "discontinued operations, net" not in " ".join(L[i5:i5 + 14]).lower()
    else:
        d5 = next(k for k in range(i5, i5 + 16) if L[k].strip() == "Diluted earnings (loss) per share attributable to Qualcomm:")
        ec = row(path, "Continuing operations", 5, d5, d5 + 2)
        UNREST[fy] = row(path, "Net income", 5, d5, d5 + 4)
    FIVE[fy] = {fy - k: dict(eps=ec[1][k], sales_m=rv[1][k], op_income_m=op[1][k]) for k in range(5)}
    FIVE[fy]["rows"] = [rv[0], op[0], ec[0]]
    for y in (fy, fy - 1, fy - 2):
        assert (IS[fy][y]["sales_m"], IS[fy][y]["op_income_m"]) == (FIVE[fy][y]["sales_m"], FIVE[fy][y]["op_income_m"]), (fy, y)
    s = row(path, "Diluted", 3, i, j)
    SHARES[fy] = {fy - k: (s[1][k], s[0]) for k in range(3)}
    assert all(SHARES[fy - 1][y][0] == s[1][fy - y] for y in (fy - 1, fy - 2)), fy
    assert "cyclic" not in text(path).lower(), fy
same = lambda a, b, y: (FIVE[a][y]["eps"], FIVE[a][y]["sales_m"]) == (FIVE[b][y]["eps"], FIVE[b][y]["sales_m"])
assert all(same(2009, 2010, y) for y in range(2006, 2010)) and not any(same(2010, 2011, y) for y in range(2007, 2011))        # the FY2011 10-K recasts four years
assert all(same(2011, 2012, y) for y in range(2008, 2012)) and all(same(2012, 2013, y) for y in range(2009, 2013))
assert all(UNREST[2011][1][2011 - y] == FIVE[2010][y]["eps"] for y in range(2007, 2011))          # and net income a share stays as it was: only the split of it moves

# ── the one-off tests on fiscal 2010-2013, and on fiscal 2009 as recast ─────────────────────────────────────────────────────────────────
io = {fy: row(K[fy], ("Net income", "Income from continuing operations"), 3, *ISPOS[fy]) for fy in YEARS}
oth = {fy: row(K[fy], "Other", 3, *ISPOS[fy]) for fy in (2011, 2012, 2013)}
GAIN = quote(R["Q4 FY12"], "Fiscal 2012 results for QSI and GAAP included $0.44 EPS related to a $1.2 billion gain associated with the sale of substantially all of our 700 MHz spectrum, which was "
                           "recognized in discontinued operations and was excluded from Non-GAAP results.")
LIC11 = quote(R["Q4 FY11"], "fiscal 2011 results included $401 million in revenues related to prior quarters as a result of agreements entered into with two licensees to settle disputes in the second "
                            "quarter of fiscal 2011 and $120 million in impairment charges related to our Firethorn division, including $114 million in goodwill impairment")
QMT13 = quote(R["Q3 FY13"], "Third quarter fiscal 2013 GAAP and Non-GAAP results included a $158 million loss, or $0.06 per share, that resulted from an impairment charge on certain long-lived assets "
                            "related to our QMT division.")
TAX10 = quote(R["Q4 FY10"], "The fiscal 2010 GAAP effective tax rate included tax expense of $137 million because deferred revenue related to the 2008 license and settlement agreements with Nokia was "
                            "taxable in fiscal 2010")
e9 = FIVE[2011][2009]["eps"]
BELOW = "kept: the listed one-off items are far below the year's income"
ONE_OFF.update({
    "2009 recast": dict(source=KID[2011], kept=True, verdict="kept: EPS from continuing operations is more than half the year's EPS without the listed items", eps=e9, eps_items=r2(items09),
                        eps_without=r2(e9 + items09), share_pct=r1(e9 / (e9 + items09) * 100), rows=[FIVE[2011]["rows"][2]]),
    "2010": dict(source=REL["Q4 FY10"][0], kept=True, verdict=BELOW, charges_m={"tax on the Nokia deferred revenue": 137.0}, income_m=io[2010][1][0], quotes=[TAX10], rows=[io[2010][0]]),
    "2011": dict(source=REL["Q4 FY11"][0], kept=True, verdict=BELOW, gains_m={"licence revenue of prior quarters": 401.0}, charges_m={"Firethorn impairment": 120.0}, income_m=io[2011][1][0],
                 quotes=[LIC11], rows=[io[2011][0], oth[2011][0]]),
    "2012": dict(source=REL["Q4 FY12"][0], kept=True, verdict="kept: the gain on the 700 MHz spectrum is in discontinued operations, outside the EPS used", charges_m={"other expenses": oth[2012][1][0]},
                 income_m=io[2012][1][0], quotes=[GAIN], rows=[io[2012][0], oth[2012][0]]),
    "2013": dict(source=KID[2013], kept=True, verdict=BELOW, charges_m={"other expenses, with the QMT impairment of $158M": oth[2013][1][0]}, income_m=io[2013][1][0], quotes=[QMT13],
                 rows=[io[2013][0], oth[2013][0]])})
assert ONE_OFF["2009 recast"]["share_pct"] > 50 and all(sum(x.get("charges_m", {}).values()) + sum(x.get("gains_m", {}).values()) < 0.15 * x["income_m"]
                                                        for k, x in ONE_OFF.items() if k in ("2010", "2011", "2012", "2013"))

# ── vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN.update({2010: OPEN[2009], 2011: "We design, manufacture, have manufactured on our behalf and market digital communications products and services based on CDMA, OFDMA and other technologies."})
OPEN[2012] = OPEN[2013] = OPEN[2011]
COMP.update({y: COMP[2009] for y in (2010, 2011, 2012)})
COMP[2013] = "The market in which QCT operates is intensely competitive."
QCTC = {2010: "Our QCT segment derives a significant portion of revenues from a small number of customers.", 2012: "Our QCT segment derives a significant portion of revenues from a small number of "
        "customers, and we may be unable to further diversify our customer base."}
QCTC.update({2011: QCTC[2010], 2013: QCTC[2012]})
LICQ = {2010: "our QTL segment derives a significant portion of royalty revenues from a limited number of licensees", 2011: "our QTL segment derives a significant portion of licensing revenues from a "
        "limited number of licensees"}
LICQ[2012] = LICQ[2013] = LICQ[2011]
IPR2 = "The enforcement and protection of our intellectual property rights may be expensive, could fail to prevent misappropriation or unauthorized use of our proprietary intellectual property rights"
MSM.update({2010: "We shipped approximately 399 million Mobile Station Modem (MSM) integrated circuits for CDMA-based wireless devices, an increase of 26%",
            2011: "We shipped approximately 483 million Mobile Station Modem (MSM) integrated circuits for CDMA- and OFDMA-based wireless devices, an increase of 21%",
            2012: "We shipped approximately 590 million Mobile Station Modem (MSM) integrated circuits for CDMA- and OFDMA-based wireless devices, an increase of 22%",
            2013: "We shipped approximately 716 million Mobile Station Modem (MSM) integrated circuits for CDMA- and OFDMA-based wireless devices, an increase of 21%"})
REORG = {2012: "Effective October 1, 2012, QUALCOMM Incorporated completed a corporate reorganization in which the assets of certain of its businesses and functions, as well as the stock of certain of its "
               "direct and indirect subsidiaries, were contributed to Qualcomm Technologies, Inc. (QTI), a wholly-owned subsidiary of QUALCOMM Incorporated",
         2013: "At the beginning of fiscal 2013, we completed a corporate reorganization in which certain assets of QUALCOMM Incorporated, as well as the stock of certain of its direct and indirect "
               "subsidiaries, were contributed to its wholly-owned subsidiary Qualcomm Technologies, Inc. (QTI)."}
DIVS.update({2010: (0.19, "On March 1, 2010, we announced an increase in our quarterly dividend from $0.17 to $0.19 per share of common stock."),
             2011: (0.215, "On March 8, 2011, we announced an increase in our quarterly dividend from $0.190 to $0.215 per share of common stock."),
             2012: (0.25, "On March 6, 2012, we announced an increase in our quarterly dividend from $0.215 to $0.25 per share of common stock."),
             2013: (0.35, "On March 5, 2013, we announced an increase in our quarterly dividend from $0.25 to $0.35 per share of common stock.")})
BUY = {2010: "On March 1, 2010, we announced that we had been authorized to repurchase up to $3.0 billion of our common stock", 2012: "On March 6, 2012, we announced that we had been authorized to "
       "repurchase up to $4.0 billion of our common stock.", 2013: "On September 11, 2013, we announced a new repurchase program authorizing us to repurchase up to $5.0 billion of our common stock."}
BUY[2011] = BUY[2010]
CLOUD = {2011: None, 2012: "By combining location data from satellite systems (GPS and GLONASS), cellular and Wi-Fi networks, sensors and cloud-based assistance servers, our location products deliver accurate, "
                           "always-on location awareness that enhances the mobile experience.", 2013: None}
WEEKS.update({2010: 52, 2011: 52, 2012: 53, 2013: 52})
W53 = quote(K[2012], "The fiscal year ended September 30, 2012 included 53 weeks.")
LINE = {2010: "CDMA chipsets for wireless devices (QCT), patent licences and royalties (QTL), wireless and internet services (QWI), strategic investments (QSI)",
        2011: "CDMA and OFDMA chipsets for wireless devices (QCT), patent licences and royalties (QTL), wireless and internet services (QWI), strategic investments (QSI)"}
D3 = lambda r: f"${r:.3f}" if round(r * 1000) % 10 else f"${r:.2f}"


def segments2(fy):
    """Segment revenues of the year and the year before from the 10-K's segment note; a segment without revenue in the year is left out."""
    path, L = K[fy], lines(K[fy])
    i = max(k for k, ln in enumerate(L) if re.match(r"QCT \| QTL \| QWI \| QSI\*? \| Reconciling ?Items\*? \| Total", ln) and L[k + 1].strip() == str(fy))
    v = []
    for y in (fy, fy - 1):
        k = next(x for x in range(i, i + 12) if L[x].strip().rstrip("*") == str(y))
        assert L[k + 1].startswith("Revenues | ")
        n = nums(note(path, L[k + 1]))
        assert abs(sum(n[:5]) - n[5]) < 1.01 and n[5] == IS[fy][y]["sales_m"], (fy, y, n)
        v.append((L[k + 1], n))
    c, p = v[0][1], v[1][1]
    g = [[SEGN[n], round(c[k] / 1000, 4), r1(pct(p[k], c[k])) if p[k] else None] for k, n in enumerate(SEGN) if c[k]]
    return g, c[4], c[3], [f"{y}: {x[0]}" for y, x in zip((fy, fy - 1), v)]


for fy in YEARS:
    path, L = K[fy], lines(K[fy])
    for s in (OPEN[fy], COMP[fy], QCTC[fy], LICQ[fy], IPR2, LISTING[2008], MSM[fy], DIVS[fy][1], BUY[fy]) + ((REORG[fy],) if fy in REORG else ()) + ((CLOUD[fy],) if CLOUD.get(fy) else ()):
        quote(path, s)
    if fy in CLOUD and CLOUD[fy] is None:
        assert "cloud" not in text(path).lower(), fy
    if CLOUD.get(fy):
        assert text(path).lower().count("cloud") == 1, fy
    eps, es, ep, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}
    first = max(2002, fy - 9)
    for y in range(first, fy + 1):
        f5 = min(y + 4, fy)                    # the latest five-year summary public that reports the year
        eps[str(y)], es[str(y)], ep[str(y)] = FIVE[f5][y]["eps"], KID[f5], TENK[f5][3]
        rev[str(y)], rs[str(y)] = round(FIVE[f5][y]["sales_m"] / 1000, 6), KID[f5]
        fs = 2006 if y <= 2004 else min(y + 2, fy)
        sh[str(y)], ss[str(y)] = SHARES[fs][y][0], KID[fs]
    st = IS[fy][fy]
    pre = row(path, ("Income before income taxes", "Income from continuing operations before income taxes"), 3, *ISPOS[fy])
    tax = row(path, "Income tax expense", 3, *ISPOS[fy])
    groups, rec, qsi, seg_rows = segments2(fy)
    cfo, capx = row(path, "Net cash provided by operating activities", 3, ISPOS[fy][1]), row(path, "Capital expenditures", 3, ISPOS[fy][1])
    rep = row(path, ("Repurchase and retirement of common stock", "Repurchases and retirements of common stock"), 3, ISPOS[fy][1])
    i5 = next(k for k, ln in enumerate(L) if ln.startswith("Statement of Operations Data:"))
    loan = row(path, ("Loan payable to banks", "Loans payable", "Loans and debentures"), 5, i5, i5 + 30)
    lease = row(path, "Capital lease obligations", 5, i5, i5 + 30)
    gp, yy, d = st["sales_m"] - st["cost_m"], Y2(fy), DIVS[fy]
    loans = {2010: f"a loan payable to banks of {M(loan[1][0])}", 2011: f"loans payable of {M(loan[1][0])}", 2012: f"loans and debentures of {M(loan[1][0])} (in liabilities held for sale)", 2013: "no borrowings"}[fy]
    assert (loan[1][0] == 0) == (fy == 2013)
    disc = fy >= 2011
    V.append(dict(
        published=TENK[fy][3], published_note=f"FY{fy} 10-K",
        sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values(), *([KID[2003]] if first == 2002 else [])} - {KID[fy]}, key=SNO),
        fy_label=yy, company="QUALCOMM Incorporated", exchange="Nasdaq", fiscal_year="ends on the last Sunday in September", weeks=WEEKS[fy], kind="DURABLE",
        why=(f"'{OPEN[fy]}' Chips: '{COMP[fy]}' '{QCTC[fy]}' Licensing: '{LICQ[fy]}'; '{IPR2}' '{MSM[fy]}'" + (f" '{REORG[fy]}'" if fy in REORG else "")
             + f" (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical (the word does not appear in it)"),
        business_line=LINE[min(fy, 2011)],
        eps_normalized=eps, eps_sources=es, eps_published=ep, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
        pe_window_start="2001-10-01" if first == 2002 else f"{first - 1}-10-01", eps_first_excluded=EXCLUDED if first == 2002 else {},
        normalization=(f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (the five-year data of the FY{fy} 10-K for {fy - 4}-{fy}, earlier years from the "
                       "10-Ks before it)" + ("; FY2001, a loss, is excluded and takes the years before it, so the history and the P/E window start with FY2002" if first == 2002 else "; the ten fiscal years to the latest one")
                       + ("; the FLO TV business is in discontinued operations: the FY2011 10-K takes it out of FY2007-FY2011, and the years before FY2007 keep it" if disc else "")
                       + f"; the company's {'pro forma' if fy < 2010 else 'non-GAAP'} figures also leave out share-based compensation, which recurs, and its strategic investments segment, so GAAP stands (the AVGO, "
                       "NVDA and MU rule); share-based compensation is in the GAAP figures from FY2006"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_m"] / st["sales_m"] * 100), prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_m'])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pre[1][0] / st["sales_m"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income before income taxes {M(pre[1][0])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["sales_m"] * 100), prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["sales_m"], st["sales_m"])),
        tax_rate=round(-tax[1][0] / pre[1][0], 3), tax_note=f"{yy} income tax expense {M(-tax[1][0])} / pre-tax {M(pre[1][0])} (FY{fy} 10-K)",
        fcf_b=round((cfo[1][0] + capx[1][0]) / 1000, 3), fcf_label=yy, fcf_note=f"operating cash flow {M(cfo[1][0])} less capital expenditures {M(-capx[1][0])}",
        debt_note=f"{loans}{' but' if fy == 2013 else ' and'} capital leases of {M(lease[1][0])} (FY{fy} 10-K)",
        dividend_annual=round(d[0] * 4, 4), dividend_note=f"{D3(d[0])} a quarter: '{d[1]}' (FY{fy} 10-K)",
        groups=groups, groups_basis=f"{yy} segment revenues (FY{fy} 10-K), reconciling items of {M(rec)} left out" + ("" if qsi else "; QSI has no revenue"),
        cash_return_text=f"repurchases ${-rep[1][0] / 1000:.2f}B in {yy}; dividend {D3(d[0])} a quarter as of the {yy} 10-K; '{BUY[fy]}'",
        rows=dict(five_year=FIVE[fy]["rows"], statement=IS[fy]["rows"], shares=SHARES[fy][fy][1], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0],
                  repurchases=rep[0], leases=lease[0], loans=loan[0]),
        listing_quote=LISTING[2008]))
    if fy >= 2011:
        V[-1]["cloud_quote"] = CLOUD[fy]          # the 10-K's one sentence with the word cloud; None: the word does not appear in it

# ── quarters ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
HEADS = ("CONSOLIDATED STATEMENTS OF OPERATIONS", "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
MON = {m: i for i, m in enumerate(MONTH, 1)}
for q in NQ:
    path, L, n = R[q], lines(R[q]), int(q[1])
    cols = 2 if n == 1 else 4
    i = max(k for k, ln in enumerate(L) if ln.strip() in HEADS and any(x.startswith("Three Months Ended") for x in L[k:k + 7])
            and any(x.startswith(("Total operating expenses | ", "Total costs and expenses | ")) for x in L[k:k + 24]))
    j = next(k for k in range(i, i + 60) if L[k].startswith(("Dividends per share", "Qualcomm Announces")))
    st, rows = statement(path, cols, i, j)
    ds = next((k for k in range(i, j) if L[k].strip().startswith("Diluted earnings") and L[k].strip().endswith("attributable to Qualcomm:")), None)
    if ds is not None:
        try:
            e = row(path, "Continuing operations", cols, ds, ds + 2)
        except AssertionError:
            e = row(path, "Net income", cols, ds, ds + 2)
    elif any(L[k].strip() == "Earnings per common share attributable to Qualcomm:" for k in range(i, j)):       # the Q2 FY11 release
        k = next(k for k in range(i, j) if L[k].strip() == "Earnings per common share attributable to Qualcomm:")
        e = row(path, "Diluted", cols, k, k + 4)
    else:
        e = row(path, ("Diluted earnings per common share", "Diluted earnings (loss) per common share"), cols, i, j)
    s = row(path, "Diluted", cols, next(k for k in range(i, j) if L[k].startswith("Shares used in per share calculations")), j)
    b = max(k for k, ln in enumerate(L) if ln.strip() in ("CONSOLIDATED BALANCE SHEETS", "CONDENSED CONSOLIDATED BALANCE SHEETS"))
    inv, ca = row(path, "Inventories", 2, b, b + 20), row(path, "Cash and cash equivalents", 2, b, b + 14)
    ms = [ln for ln in L[b:b + 24] if ln.startswith("Marketable securities | ")]
    assert len(ms) == 2, q
    head = " ".join(L[i:i + 9])
    m = re.search(r"(December|March|June|September) (\d+), ?(\d{4})?", head)
    yr = m.group(3) or re.search(r"(\d{4})\*? \| (\d{4})", head).group(1)
    D[q] = dict(st=st, rows=rows, eps=e, sh=s, inv=inv, cash=ca, ms=[note(path, x) for x in ms], cash_m=ca[1][0] + sum(nums(x)[0] for x in ms), i=i, j=j, end=f"{yr}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}")
    YEAR_AGO[q] = f"{q[:2]} FY{int(q[-2:]) - 1:02d}"
LINESET = ("sales_m", "op_income_m", "cost_m", "rd_m", "sga_m")
RECAST = {q: [k for k in LINESET if abs(D[q]["st"][1][k] - D[YEAR_AGO[q]]["st"][0][k]) >= 0.5] for q in NQ}
assert {q for q, k in RECAST.items() if k} == {"Q3 FY11", "Q4 FY11", "Q1 FY12", "Q2 FY12", "Q4 FY13"}, RECAST       # FLO TV out; then
assert RECAST["Q4 FY13"] == ["sga_m"]                                                 # only SG&A of Q4 FY12, part of which moves to other expenses
# the FY2011 10-K's quarters without FLO TV (its quarterly data): the year-ago quarters of the guides given from that day
QROW = next(ln for ln in lines(K[2011]) if ln.startswith("Revenues (1) | ") and nums(ln)[2:] == [3623.0, 4117.0])
note(K[2011], QROW)
RQ = dict(zip(("Q1 FY11", "Q2 FY11", "Q3 FY11", "Q4 FY11"), nums(QROW)))
assert abs(sum(RQ.values()) - 14957) < 2 and RQ["Q3 FY11"] == D["Q3 FY11"]["st"][0]["sales_m"]
for q in ("Q1 FY12", "Q2 FY12"):
    assert D[q]["st"][1]["sales_m"] == RQ[YEAR_AGO[q]], q
for fy in YEARS:         # the four quarters add to the year (the FY2011 ones as the 10-K recasts them)
    tot = sum(RQ[f"Q{n} FY11"] if fy == 2011 else D[f"Q{n} FY{fy % 100}"]["st"][0]["sales_m"] for n in range(1, 5))
    assert abs(tot - IS[fy][fy]["sales_m"]) < 2, (fy, tot)
# the quarter before, without FLO TV, from the Q3 FY11 release's own table
Q2R = next(ln for k, ln in enumerate(lines(R["Q3 FY11"])) if ln.startswith("Revenues | ") and nums(ln)[-1:] == [3870.0])
note(R["Q3 FY11"], Q2R)
WORDS.update({
    "Q1 FY10": ["the Company recorded a $32 million state tax expense, or $0.02 diluted loss per share, that arises because deferred revenue related to the license and settlement agreements with Nokia is "
                "taxable in fiscal 2010"],
    "Q2 FY10": ["The second quarter of fiscal 2009 results reflected a $748 million litigation settlement charge related to a settlement and patent agreement with Broadcom Corporation."],
    "Q3 FY10": ["Third quarter fiscal 2010 QSI SG&A expenses included a $62 million gain on the sale of our Australia spectrum license."],
    "Q4 FY10": ["We have commenced a restructuring plan under which we expect to exit the current FLO TV service business."],
    "Q1 FY11": ["On January 5, 2011, we announced an agreement to acquire Atheros Communications, Inc. for $45 per share in cash, representing an enterprise value of $3.1 billion on that date.",
                "On December 20, 2010, we announced that we agreed to sell substantially all of our 700 MHz spectrum for $1.925 billion to AT&T, subject to the satisfaction of customary closing conditions",
                "Under the restructuring plan, we now expect that the FLO TV business and network will be shut down in March 2011"],
    "Q2 FY11": ["GAAP and Non-GAAP results included $401 million in revenues related to prior quarters as a result of agreements entered into with two licensees to settle ongoing disputes, including an "
                "arbitration proceeding with Panasonic Mobile Communications Co. Ltd.", "the FLO TV business and network were shut down on March 27, 2011"],
    "Q3 FY11": ["prior period amounts have been adjusted accordingly.", "Upon the close of the Atheros acquisition on May 24, 2011, we paid $3.1 billion in cash, net of the cash acquired."],
    "Q4 FY11": [LIC11],
    "Q1 FY12": ["on December 27, 2011, after the close of our first fiscal quarter, we completed the sale of substantially all of our 700 MHz spectrum for $1.9 billion.", "As a result, we will recognize a gain in "
                "discontinued operations of $1.2 billion in the second quarter of fiscal 2012 related to the close of this transaction."],
    "Q2 FY12": ["the second quarter of fiscal 2012 GAAP results included $761 million, net of income taxes, for discontinued operations (as a result of a $1.2 billion gain associated with the sale of "
                "substantially all of our 700 MHz spectrum)"],
    "Q3 FY12": ["the third quarter of fiscal 2012 GAAP and Non-GAAP results included Qualcomm Atheros, Inc., which was acquired on May 24, 2011"],
    "Q4 FY12": ["Fiscal 2012 GAAP results included $776 million in earnings, net of income taxes, for discontinued operations (primarily a result of a $1.2 billion gain associated with the sale of substantially "
                "all of our 700 MHz spectrum)"],
    "Q1 FY13": ["Our outlook does not include provisions for future asset impairments or for pending legal matters, other than future legal amounts that are probable and estimable."],
    "Q2 FY13": ["On April 9, 2013, we announced a cash dividend of $0.35 per share payable on June 26, 2013 to stockholders of record as of June 5, 2013, which represents a 40 percent increase over our prior "
                "quarterly dividend."],
    "Q3 FY13": [QMT13],
    "Q4 FY13": ["On August 21, 2013, we entered into a definitive agreement under which we agreed to sell the North and Latin American operations of our Omnitracs division for $800 million, subject to closing "
                "conditions, including receipt of regulatory approvals."]})


def segment_text2(q):
    """The first segment table of the release (the quarter's own): segment revenues and earnings before taxes."""
    L = lines(R[q])
    i = next(k for k, ln in enumerate(L) if re.match(r"segments \| QCT \| QTL \| QWI \| ", ln, re.I))
    rv = next(x for x in L[i:i + 5] if x.startswith("Revenues | "))
    eb = next(x for x in L[i:i + 14] if x.startswith("EBT | "))
    note(R[q], rv), note(R[q], eb)
    a, b = nums(rv), nums(eb)
    assert a[-1] == D[q]["st"][0]["sales_m"] and len(b) >= 5, (q, rv)
    return (f"segments: chips (QCT) revenue {M(a[0])}, earnings before taxes {M(b[0])}; licensing (QTL) {M(a[1])}, {M(b[1])}; wireless and internet (QWI) {M(a[2])}, {M(b[2])}", [rv, eb])


for q in NQ:
    d, ya, prev_q = D[q], D[YEAR_AGO[q]], QUARTERS[QUARTERS.index(q) - 1]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    c, p0 = d["st"][0], d["st"][1]
    if n == 4:       # the Q4 release's balance sheet prints the prior fiscal year end beside it
        ip, ips, ipr = d["inv"][1][1], sid, d["inv"][0]
        assert ip == ya["inv"][1][0], q
    else:            # the year-ago quarter end from the year-ago release's own balance sheet
        ip, ips, ipr = ya["inv"][1][0], REL[YEAR_AGO[q]][0], note(R[YEAR_AGO[q]], ya["inv"][0])
    prev_m, prev_src = D[prev_q]["st"][0]["sales_m"], {"source": REL[prev_q][0], "row": note(R[prev_q], D[prev_q]["rows"][0])}
    if q == "Q3 FY11":
        prev_m, prev_src = 3870.0, {"source": sid, "row": Q2R}
    raw = dict(sales_m=c["sales_m"], sales_prior_m=p0["sales_m"], sales_prev_q_m=prev_m,
               gross_profit_m=c["sales_m"] - c["cost_m"], gross_profit_prior_m=p0["sales_m"] - p0["cost_m"], opex_m=c["rd_m"] + c["sga_m"],
               opex_prior_m=p0["rd_m"] + p0["sga_m"], op_income_m=c["op_income_m"], op_income_prior_m=p0["op_income_m"],
               inventory_m=d["inv"][1][0], inventory_prior_m=ip)
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    sg, ox, ig = pct(raw["sales_prior_m"], raw["sales_m"]), pct(raw["opex_prior_m"], raw["opex_m"]), pct(raw["inventory_prior_m"], raw["inventory_m"])
    segt, segr = segment_text2(q)
    w = " ".join(f"'{quote(R[q], x)}'" for x in WORDS[q])
    cont = "The results of FLO TV" if q in ("Q3 FY11", "Q4 FY11", "Q1 FY12", "Q2 FY12") else ""
    if cont:
        assert any("results of FLO TV" in x and "presented as discontinued operations" in x for x in lines(R[q])), q
        cont = "; from continuing operations: the FLO TV business is in discontinued operations, in the year-ago quarter too"
    if q == "Q3 FY11":
        w = w.replace("'prior period amounts have been adjusted accordingly.'", "FLO TV is presented as discontinued operations, and 'prior period amounts have been adjusted accordingly.'")
    if q == "Q4 FY12":
        cont = "; the fiscal year has 53 weeks, this quarter 14 (used as published)"
    PRINTS.append(dict(
        quarter=q, fy=fy, q=n, published=pub, source=sid, release=day,
        release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
        period_end=d["end"], raw=raw,
        rows=dict(statement=d["rows"], eps=d["eps"][0], shares=d["sh"][0], inventories=d["inv"][0], cash=d["cash"][0], marketable=d["ms"], segments=segr),
        inventory_prior_row={"source": ips, "row": ipr}, sales_prev_q_row=prev_src,
        extra_sources=sorted({prev_src["source"], ips} - {sid}, key=SNO),
        sales_b=round(raw["sales_m"] / 1000, 4), sales_pct=r1(sg), seq_pct=r1(pct(prev_m, raw["sales_m"])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), inventory_b=round(raw["inventory_m"] / 1000, 4), inventory_pct=r1(ig), inventory_gap_pp=r1(ig - sg),
        eps_q=d["eps"][1][0], eps_q_prior=d["eps"][1][1], diluted_shares_m=d["sh"][1][0], cash_b=round(d["cash_m"] / 1000, 4),
        sales_note=f"revenues {M(raw['sales_m'])} vs {M(raw['sales_prior_m'])} a year earlier, {M(prev_m)} the quarter before; {segt}",
        inventory_note=f"inventories {M(raw['inventory_m'])} ({d['end']}) vs {M(ip)} a year earlier",
        eps_note=f"GAAP diluted EPS {E(d['eps'][1][0])} vs {E(d['eps'][1][1])}{cont}"
                 + (f"; operating income is after {M(c['other_m'])} of other operating expenses, as published" if c["other_m"] > 1 else ""),
        shares_note=f"diluted shares {d['sh'][1][0]:,.0f}M", note=f"{w} ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
    if RECAST[q]:
        PRINTS[-1]["prior_recast"] = {k: [ya["st"][0][k], p0[k]] for k in RECAST[q]}       # [first printed, this release's year-ago column]
assert [p["period_end"] for p in PRINTS[N0["prints"]:]] == ["2009-12-27", "2010-03-28", "2010-06-27", "2010-09-26", "2010-12-26", "2011-03-27", "2011-06-26", "2011-09-25", "2011-12-25", "2012-03-25", "2012-06-24",
                                                            "2012-09-30", "2012-12-30", "2013-03-31", "2013-06-30", "2013-09-29"]
for fy in YEARS:         # the Q4 prints' full years: the 10-K of the same evening carries them too
    q = f"Q4 FY{fy % 100}"
    path, d, yy = R[q], D[q], Y2(fy)
    c, c0 = d["st"][2], d["st"][3]
    pre = row(path, ("Income before income taxes", "Income from continuing operations before income taxes"), 4, d["i"], d["j"])
    tax = row(path, ("Income tax (expense) benefit", "Income tax expense"), 4, d["i"], d["j"])
    eps, shy, v = d["eps"][1][2], d["sh"][1][2], next(v for v in V if v["fy_label"] == yy)
    assert eps == v["eps_normalized"][str(fy)] and shy == v["diluted_shares_m"][str(fy)] and c["sales_m"] == IS[fy][fy]["sales_m"] and TENK[fy][3] == REL[q][2], q
    fa = dict(fy=fy, fy_label=yy, eps_normalized=eps, revenue_usd_b=round(c["sales_m"] / 1000, 6), diluted_shares_m=shy, normalization_note=f"{yy} GAAP diluted EPS {E(eps)} from the {q} release",
              op_margin=r2(c["op_income_m"] / c["sales_m"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_m'])} / revenues {M(c['sales_m'])} ({q} release)",
              pretax_margin=r2(pre[1][2] / c["sales_m"] * 100), pretax_margin_note=f"{yy} income before income taxes {M(pre[1][2])} / revenues {M(c['sales_m'])} ({q} release)",
              gross_margin=r2((c["sales_m"] - c["cost_m"]) / c["sales_m"] * 100), sales_growth=r1(pct(c0["sales_m"], c["sales_m"])),
              tax_rate=round(-tax[1][2] / pre[1][2], 3), tax_note=f"{yy} income tax expense {M(-tax[1][2])} / pre-tax {M(pre[1][2])}", rows=[pre[0], tax[0]])
    assert (fa["op_margin"], fa["pretax_margin"], fa["tax_rate"]) == (v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["tax_rate"]), q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = fa

# ── guides ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GT = {  # release: next quarter's revenue ($B) and GAAP EPS; the year's revenue, GAAP EPS and GAAP operating income
    "Q1 FY10": ((2.40, 2.60), (0.35, 0.39), (10.40, 11.00), (1.56, 1.76), None), "Q2 FY10": ((2.50, 2.70), (0.40, 0.44), (10.40, 11.00), (1.71, 1.82), None),
    "Q3 FY10": ((2.67, 2.93), (0.39, 0.43), (10.7, 11.0), (1.82, 1.86), None), "Q4 FY10": ((3.05, 3.35), (0.58, 0.62), (12.4, 13.0), (2.08, 2.22), (3.6, 4.1)),
    "Q1 FY11": ((3.45, 3.75), (0.50, 0.54), (13.6, 14.2), (2.32, 2.46), None), "Q2 FY11": ((3.35, 3.65), (0.60, 0.64), (14.1, 14.7), (2.51, 2.59), None),
    "Q3 FY11": ((3.86, 4.16), (0.60, 0.65), (14.7, 15.0), (2.50, 2.55), None), "Q4 FY11": ((4.35, 4.75), (0.70, 0.76), (18.0, 19.0), (2.80, 3.00), None),
    "Q1 FY12": ((4.6, 5.0), (1.20, 1.26), (18.7, 19.7), (3.36, 3.56), None), "Q2 FY12": ((4.45, 4.85), (0.67, 0.73), (18.7, 19.7), (3.41, 3.56), None),
    "Q3 FY12": ((4.45, 4.85), (0.62, 0.68), (18.7, 19.1), (3.41, 3.47), None), "Q4 FY12": ((5.6, 6.1), (0.90, 0.98), (23.0, 24.0), (3.40, 3.60), (6.6, 7.1)),
    "Q1 FY13": ((5.8, 6.3), (0.98, 1.06), (23.4, 24.4), (3.61, 3.81), None), "Q2 FY13": ((5.8, 6.3), (0.80, 0.88), (24.0, 25.0), (3.78, 3.93), None),
    "Q3 FY13": ((5.9, 6.6), (0.86, 0.94), (24.3, 25.0), (3.90, 3.98), None), "Q4 FY13": ((6.3, 6.9), (0.92, 1.02), (26.0, 27.5), (4.25, 4.45), None)}
EPSG = ("GAAP Diluted EPS", "GAAP diluted EPS")                                                               # one table from July 2011: GAAP and non-GAAP rows
EPSN = ("Non-GAAP Diluted earnings per share (EPS)", "Non-GAAP Diluted EPS", "Non-GAAP diluted earnings per share (EPS)", "Non-GAAP diluted EPS")
G44 = {"Q1 FY12": "Current guidance for Q2 FY12 and FY 2012 for QSI and GAAP includes $0.44 EPS related to a $1.2 billion gain associated with completing the sale of substantially all of our 700 MHz spectrum, which "
                  "will be recognized in discontinued operations.",
       "Q2 FY12": "FY 2012 guidance for QSI and GAAP includes $0.44 EPS related to a $1.2 billion gain associated with the sale of substantially all of our 700 MHz spectrum, which was recognized in discontinued "
                  "operations in Q2 FY12",
       "Q3 FY12": "Fiscal 2012 guidance for QSI and GAAP includes $0.44 diluted earnings per share related to a $1.2 billion gain associated with the sale of substantially all of our 700 MHz spectrum, which was "
                  "recognized in discontinued operations in the second quarter of fiscal 2012"}
DISC = "GAAP diluted EPS as published, discontinued operations included"
GNOTE = {"Q4 FY10": "we expect to incur restructuring charges related to this plan in the range of $125 million to $175 million in fiscal 2011, which are primarily related to certain contractual obligations and are "
                    "included in our fiscal 2011 outlook included herein.",
         "Q1 FY11": "We have not included any estimates related to the Atheros business in our fiscal 2011 outlook.",
         "Q2 FY11": "We have not included any estimates related to the Atheros business in our third fiscal quarter or fiscal 2011 outlook.",
         "Q4 FY13": "Q1 and FY 2014 guidance excludes the expected gain on sale of the North and Latin American operations of our Omnitracs division.", **G44}
for q in NQ:
    path, L = R[q], lines(R[q])
    n, fy0 = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    nn, fy = n % 4 + 1, fy0 + (1 if n == 4 else 0)
    nq = f"Q{nn} FY{fy % 100:02d}"
    rq, nx, ry, ey, oy = GT[q]
    a = next(k for k, ln in enumerate(L) if ln.strip() == f"{ORD[nn]} FISCAL QUARTER")
    b = next(k for k in range(a, a + 60) if L[k].strip() == "FISCAL YEAR")
    z = next(k for k in range(b, b + 60) if L[k].startswith(("Metrics", "CALENDAR YEAR")))
    split = any(ln.strip() == "GAAP" for ln in L[a:b])         # to April 2011: a non-GAAP block, then a GAAP block
    ga = next(k for k in range(a, b) if L[k].strip() == "GAAP") if split else a
    gb = next(k for k in range(b, z) if L[k].strip() == "GAAP") if split else b
    lab, nlab = (EPSL, EPSL) if split else (EPSG, EPSN)
    hq, hy = note(path, L[a].strip()), note(path, L[b].strip())
    rr, sub = grow(path, ("Revenues",), ga, b, rq), grow(path, lab, ga, b, nx)
    lv, ya = [round(x * 1000, 3) for x in rq], f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}"
    prior, psrc, prow = D[ya]["st"][0]["sales_m"], REL[ya][0], note(R[ya], D[ya]["rows"][0])
    if ya in ("Q1 FY11", "Q2 FY11"):         # as the FY2011 10-K of 2011-11-03 recasts them
        prior, psrc, prow = RQ[ya], KID[2011], QROW
    msm = note(path, next(x for x in L[a:b] if x.startswith(("MSM shipments | ", "MSM chip shipments | "))))
    g = dict(fy=fy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=lv, prior_label=ya, prior_sales_m=prior, prior_source=psrc, prior_row=prow,
             yoy_pct=[r1((x / prior - 1) * 100) for x in lv], quote=f"{hq}, GAAP: {rr}", display=f"{hq}, GAAP: {sub}; {msm}",
             rev_guide_m=[round(x * 1000, 3) for x in ry], rev_quote=f"{hy}, GAAP: {grow(path, ('Revenues',), gb, z, ry)}")
    gyoy = next(x for x in L[ga:b] if x.startswith("Year-over-year change | "))
    g["growth_quote"] = note(path, gyoy)
    st_ = [int(x) for x in re.findall(r"\d+", gyoy)]
    assert st_ and all(min(abs(abs(x) - y) for x in g["yoy_pct"]) <= 0.65 for y in st_), (q, g["yoy_pct"], gyoy)
    pf = note(path, next(x for x in L[b:(gb if split else z)] if x.split(" | ")[0].strip() in nlab))
    word = "pro forma" if fy0 == 2010 and n < 4 else "non-GAAP"
    g.update(eps_guide=list(ey), eps_quote=f"{hy}, GAAP: {grow(path, lab, gb, z, ey)}", eps_guide_note="GAAP diluted EPS, as published" if q in NQ[:6] or fy >= 2013 else DISC, eps_non_gaap=f"{word}: '{pf}'")
    adj = [m.group(0) for ln in L for m in re.finditer(r"(?:Pro forma|Non-GAAP) results exclude (?:the )?(?:Qualcomm Strategic Initiatives|QSI) [^.]*\.", ln)]
    g["eps_adjustments"] = quote(path, adj[0])
    if oy:
        g.update(op_income_guide_m=[round(x * 1000, 3) for x in oy], op_income_quote=f"{hy}, GAAP: {grow(path, ('Operating Income', 'Operating income', 'GAAP Operating Income'), gb, z, oy)}")
    if q in GNOTE:
        g["note"] = f"'{quote(path, GNOTE[q])}'"
    GUIDES.append(g)
GUIDES.sort(key=lambda g: g["published"])

# ── dividends ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for q, r, s in (("Q2 FY10", 0.19, "On April 8, 2010, we announced a cash dividend of $0.19 per share payable on June 25, 2010 to stockholders of record as of May 28, 2010."),
                ("Q2 FY11", 0.215, "On April 7, 2011, we announced a cash dividend of $0.215 per share payable on June 24, 2011 to stockholders of record as of May 27, 2011."),
                ("Q2 FY12", 0.25, "On April 3, 2012, we announced a cash dividend of $0.25 per share payable on June 20, 2012 to stockholders of record as of June 1, 2012."),
                ("Q2 FY13", 0.35, WORDS["Q2 FY13"][0])):
    DIVIDENDS.append(dict(published=REL[q][2], source=REL[q][0], quarterly=r, note=f"{D3(r)} a quarter: '{quote(R[q], s)}' ({q} release)"))

# ── prices printed in the 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────────────────────
for fy, d, c in ((2010, "2010-11-01", 45.33), (2011, "2011-10-31", 51.60), (2012, "2012-11-05", 60.43), (2013, "2013-11-04", 69.57)):
    path, v = K[fy], []
    for ln in lines(path):
        if re.match(r"(First|Second|Third|Fourth) quarter \| ", ln, re.I) and len(nums(ln)) == 2 and len(v) < 8:
            note(path, ln), v.append(nums(ln))
    assert len(v) == 8, (fy, v)
    if fy in (2011, 2013):
        PRICES[KID[fy]] = dict(basis="from 2004-08-16", quarters={f"Q{k % 4 + 1} FY{fy - 1 + k // 4}": v[k] for k in range(8)})
    m = re.search(r"On (\w+ \d+, \d{4}), the last sale price reported on the [^.]*? common stock was \$([\d.]+) per share\.", text(path))
    assert m and float(m.group(2)) == c, (fy, m and m.group(0))
    CLOSES.append(dict(source=KID[fy], date=d, close=c, basis="from 2004-08-16", quote=note(path, m.group(0))))

# ── filings that change no fact ─────────────────────────────────────────────────────────────────────────────────────────────────────────
quote(P_ATHR, "Atheros"), quote(P_ATHC, "Atheros")
A3, B3 = set(lines(R["Q3 FY13"])), set(lines(P_3A))
CH = sorted(x.split(" | ")[0] for x in A3 - B3 if " | " in x)
assert CH == sorted(["Retained earnings", "Total Qualcomm stockholders’ equity", "Total stockholders’ equity", "Total liabilities and stockholders’ equity"]), CH
facts["adds_nothing"] += [
    dict(source=SID["ATHR"], published=SRC[SID["ATHR"]]["published"], note="the agreement to acquire Atheros gives no guided number; the models quote it from the Q1 FY11 release on"),
    dict(source=SID["ATHC"], published=SRC[SID["ATHC"]]["published"], note="the completed acquisition of Atheros gives no guided number; the next outlook is the Q3 FY11 release's"),
    dict(source=SID["Q3A"], published=SRC[SID["Q3A"]]["published"], note="the corrected Q3 FY13 release moves retained earnings and three totals only (compared line by line)")]
facts["sources"] = dict(sorted(SRC.items(), key=lambda kv: SNO(kv[0])))
facts["fiscal_calendar"]["later"] = f"'{W53}' (FY2012 10-K)"

out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_qcom_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        ok = fh.read() == out
    print("fact sheet matches" if ok else "fact sheet DIFFERS")
    sys.exit(0 if ok else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(DIVIDENDS)} dividends; new checklist {sum(map(len, CHECKLIST.values()))} strings")
print("year-ago columns recast:", {q: k for q, k in RECAST.items() if k})
