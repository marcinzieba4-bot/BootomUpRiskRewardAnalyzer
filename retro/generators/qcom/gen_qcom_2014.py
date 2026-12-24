#!/usr/bin/env python3
"""
Extend retro/facts/QCOM.json (Qualcomm Incorporated, CIK 804328) with 2014-2017, every 2008-2013 fact unchanged (retro/README.md, "QCOM 2014-2017").

    python3 retro/tools/edgar.py index 804328 DIR               # and the downloads of gen_qcom.py and gen_qcom_2010.py, which this file reads too
    python3 retro/tools/edgar.py fetch 804328 DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/qcom/gen_qcom_2014.py DIR       # writes retro/facts/QCOM.json and DIR/checklist_qcom_2014.json (--check compares)
    python3 -I retro/tools/verbatim.py DIR/checklist_qcom_2014.json

gen_qcom_2010.py is run first (and gen_qcom.py inside it), up to the point where it would write, so every earlier fact is read from the filings
again; their text must have BASE_SHA, the hash of the sheet the 2010-2013 range was built on. Every raw figure is read from its own row by label,
every rate and margin is computed, every quotation is asserted in its own filing. Asserted too: operating income from its lines; the five-year
data against the statements and against the 10-K before; each Q4 release's full year against the 10-K of the same evening; each year-ago column
against the filing that first printed it (the columns that differ are listed in RECAST14); the four quarters of each year against the year; each
stated growth range against the computed one; acceptance times against EDGAR's index. Only filings to 2017-12-31 are read.

To extend: write the next generator the same way, with this one's sheet as its base.
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gen_qcom_2010.py"), encoding="utf-8") as _fh:
    _src2 = _fh.read()
exec(compile(_src2[:_src2.index("\nout = json.dumps(facts")], "gen_qcom_2010.py", "exec"))
BASE_SHA = "636c9b7122bf7ebf127ca59cc0e5741636f75e27c7fa492ebf0beb2dc169ee44"
BASE = json.loads(json.dumps(facts))
assert hashlib.sha256((json.dumps(facts, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2013 fact differs"
CHECKLIST.clear()

# ── sources ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
A = "0001234452-"
NEW14 = [  # (key, accession, published, acceptance in ET)
    ("Q1 FY14", A + "14-000047", "2014-01-30", "2014-01-29 16:06"), ("Q2 FY14", A + "14-000152", "2014-04-24", "2014-04-23 16:06"),
    ("Q3 FY14", A + "14-000236", "2014-07-24", "2014-07-23 16:06"), ("CSR", A + "14-000304", "2014-10-15", "2014-10-15 06:03"),
    ("Q4 FY14", A + "14-000318", "2014-11-06", "2014-11-05 16:07"), (2014, A + "14-000320", "2014-11-06", "2014-11-05 16:18"),
    ("Q1 FY15", A + "15-000022", "2015-01-29", "2015-01-28 16:08"), ("NDRC", A + "15-000031", "2015-02-10", "2015-02-09 16:12"),
    ("Q2 FY15", A + "15-000132", "2015-04-23", "2015-04-22 16:15"), ("Q3 FY15", A + "15-000206", "2015-07-23", "2015-07-22 16:08"),
    ("SRP", A + "15-000210", "2015-07-23", "2015-07-22 16:25"), ("Q4 FY15", A + "15-000269", "2015-11-05", "2015-11-04 16:07"),
    (2015, A + "15-000271", "2015-11-05", "2015-11-04 16:26"), ("REVIEW", A + "15-000317", "2015-12-15", "2015-12-15 07:33"),
    ("TDK", "0001193125-16-428370", "2016-01-13", "2016-01-13 06:02"), ("Q1 FY16", A + "16-000350", "2016-01-28", "2016-01-27 16:04"),
    ("Q2 FY16", A + "16-000427", "2016-04-21", "2016-04-20 16:05"), ("Q3 FY16", A + "16-000482", "2016-07-21", "2016-07-20 16:08"),
    ("NXP", "0001193125-16-749835", "2016-10-28", "2016-10-27 17:04"), ("Q4 FY16", A + "16-000551", "2016-11-03", "2016-11-02 16:06"),
    (2016, A + "16-000552", "2016-11-03", "2016-11-02 16:11"), ("Q1 FY17", A + "17-000026", "2017-01-26", "2017-01-25 16:04"),
    ("Q2 FY17", A + "17-000075", "2017-04-20", "2017-04-19 16:18"), ("Q3 FY17", A + "17-000153", "2017-07-20", "2017-07-19 16:05"),
    ("Q4 FY17", A + "17-000189", "2017-11-02", "2017-11-01 16:05"), (2017, A + "17-000190", "2017-11-02", "2017-11-01 16:10"),
    ("AVGO", "0001193125-17-340001", "2017-11-13", "2017-11-13 09:00")]
NQ14 = [k for k, *_ in NEW14 if re.match(r"Q\d FY", str(k))]
TITLE14 = {
    "CSR": ("Qualcomm 8-K of October 15, 2014: the agreed offer for CSR plc (exhibit 99.1)", "the offer, no guided number"),
    "NDRC": ("Qualcomm 8-K of February 9, 2015: the resolution with China's NDRC (exhibit 99.1)", "the fine and the fiscal 2015 ranges of revenue and EPS after it"),
    "SRP": ("Qualcomm 8-K of July 22, 2015: the Strategic Realignment Plan (exhibits 99.1 and 99.2)", "the plan's cost reductions, no guided revenue, EPS or margin range"),
    "REVIEW": ("Qualcomm 8-K of December 15, 2015: the review of the corporate structure (exhibit 99.1)", "words on the EPS of the first fiscal quarter against its range, no number"),
    "TDK": ("Qualcomm 8-K of January 13, 2016: the joint venture with TDK (exhibit 99.1)", "the agreement, no guided number"),
    "NXP": ("Qualcomm 8-K of October 27, 2016: the agreement to acquire NXP (exhibit 99.1)", "the agreement, no guided number"),
    "AVGO": ("Qualcomm 8-K of November 13, 2017: Broadcom's proposal rejected (exhibit 99.1)", "the rejection, no guided number")}
P14 = {}
for n, (k, acc, pub, acc_t) in enumerate(NEW14, 52):
    SID[k] = f"QC{n}"
    u = next(x for x in IDX[acc] if isinstance(x, str) and re.match(r"\d{4}-\d\d-\d\dT", x))
    pre = acc_t[11:] < "09:30"
    assert u[14:16] == acc_t[14:16] and (int(u[11:13]) - int(acc_t[11:13])) % 24 in (4, 5) and pub <= "2017-12-31", (acc, u, acc_t)
    assert acc_t[:10] == pub if pre else acc_t[11:] >= "16:00" and acc_t[:10] < pub, acc
    filed = f"accepted {acc_t} ET " + ("(before the open); public that day" if pre else f"{AFTER} {pub}")
    if isinstance(k, int):
        KID[k], TENK[k] = SID[k], (SID[k], acc, "10-K__*.rows.txt", pub, filed)
        K[k] = doc(acc, "tenk", "10-K__*.rows.txt")
        title, sup = f"Qualcomm Incorporated 10-K for fiscal {k}", YRS(k)
    elif k in TITLE14:
        title, sup = TITLE14[k]
        P14[k] = doc(acc, "eightk", "EX-99.1*.rows.txt")
    else:
        day = f"{MONTH[int(acc_t[5:7]) - 1]} {int(acc_t[8:10])}"
        REL[k] = (SID[k], acc, pub, day, acc_t)
        R[k] = doc(acc, "eightk", "EX-99.1*.rows.txt")
        title, sup = f"Qualcomm {k} earnings release (8-K exhibit 99.1)", f"the {k} statement of operations and balance sheet, the business outlook"
    SRC[SID[k]] = dict(published=pub, filed=filed, title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
QUARTERS += NQ14
YEARS14 = (2014, 2015, 2016, 2017)

# ── the 10-Ks: statements, five-year data, shares ───────────────────────────────────────────────────────────────────────────────────────
NET = {}
for fy in YEARS14:
    path, L = K[fy], lines(K[fy])
    i = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED STATEMENTS OF OPERATIONS" and any(x.strip() == "Costs and expenses:" for x in L[k:k + 12]))
    j = next(k for k in range(i, i + 60) if L[k].startswith("See accompanying notes"))
    out_, rows_ = statement(path, 3, i, j)
    assert re.search(rf"{fy} \| .*{fy - 1} \| .*{fy - 2}", " ".join(L[i:i + 6])), fy
    IS[fy] = {fy - k: out_[k] for k in range(3)}
    IS[fy]["rows"], ISPOS[fy] = rows_, (i, j)
    i5 = next(k for k, ln in enumerate(L) if ln.startswith("Statement of Operations Data:"))
    rv, op = row(path, "Revenues", 5, i5, i5 + 4), row(path, "Operating income", 5, i5, i5 + 4)
    d5 = next(k for k in range(i5, i5 + 16) if L[k].strip() in ("Diluted earnings (loss) per share attributable to Qualcomm:", "Diluted earnings per share attributable to Qualcomm:"))
    ec, NET[fy] = row(path, "Continuing operations", 5, d5, d5 + 2), row(path, "Net income", 5, d5, d5 + 4)
    FIVE[fy] = {fy - k: dict(eps=ec[1][k], sales_m=rv[1][k], op_income_m=op[1][k]) for k in range(5)}
    FIVE[fy]["rows"] = [rv[0], op[0], ec[0]]
    for y in (fy, fy - 1, fy - 2):
        assert (IS[fy][y]["sales_m"], IS[fy][y]["op_income_m"]) == (FIVE[fy][y]["sales_m"], FIVE[fy][y]["op_income_m"]), (fy, y)
    s = row(path, "Diluted", 3, i, j)
    SHARES[fy] = {fy - k: (s[1][k], s[0]) for k in range(3)}
    assert all(SHARES[fy - 1][y][0] == s[1][fy - y] for y in (fy - 1, fy - 2)), fy
    assert all(FIVE[fy][y] == FIVE[fy - 1][y] for y in range(fy - 4, fy)), fy        # no 10-K of the range recasts a year
    assert "cyclic" not in text(path).lower(), fy
assert [NET[2014][1][0], FIVE[2014][2014]["eps"]] == [4.65, 4.40] and all(NET[fy][1][0] == FIVE[fy][fy]["eps"] for fy in (2015, 2016, 2017))

# ── the one-off tests on fiscal 2014-2017 (per share, after tax, on the items the Q4 release lists for the year with their own figures) ──
ITEMS = {  # year: [(label, $M, EPS effect: a charge is negative, words of the Q4 release)]
    2014: [("QMT impairment, first quarter", 444, -0.20, "$444 million charge, or $0.20 per share, that resulted from an impairment on long-lived assets related to our QMT (Qualcomm MEMS Technologies) division in the "
            "first quarter of fiscal 2014;"),
           ("QMT impairment, third quarter", 164, -0.08, "$164 million of charges, or $0.08 per share, that resulted from an impairment on goodwill and long-lived assets related to our QMT division in the third quarter of fiscal 2014.")],
    2015: [("NDRC resolution", 975, -0.58, "$975 million charge, or $0.58 per share, related to the resolution reached with the China National Development and Reform Commission (NDRC) regarding its investigation of us under "
            "China’s Anti-Monopoly Law in the second quarter of fiscal 2015;"),
           ("display business impairment", 142, -0.08, "$142 million of charges, or $0.08 per share, that resulted from an impairment of goodwill and long-lived assets related to one of our display businesses in the third quarter of fiscal 2015;"),
           ("restructuring", 190, -0.09, "$190 million of charges, or $0.09 per share, that resulted from restructuring and restructuring-related charges related to our Strategic Realignment Plan in the fourth quarter of fiscal 2015; and")],
    2016: [("restructuring", 154, -0.07, "$154 million of charges, or $0.07 per share, that resulted from net restructuring and restructuring-related charges related to our Strategic Realignment Plan in fiscal 2016; and"),
           ("gain on UK spectrum", 380, 0.20, "$380 million gain, or $0.20 per share, related to the sale of our wireless spectrum in the United Kingdom in the first quarter of fiscal 2016."),
           ("licence termination revenue", 266, 0.13, "$266 million of revenues, or $0.13 per share, due to the termination of an infrastructure license agreement resulting from the merger of two licensees in the second quarter of fiscal 2016; and"),
           ("deferred LG royalties", 235, 0.11, "$235 million of revenues, or $0.11 per share, due to the recognition of previously deferred royalty revenues related to the dismissal of the arbitration with LG Electronics, Inc. in the "
            "third quarter of fiscal 2016.")],
    2017: [("Korean fine (KFTC)", 868, -0.49, "$868 million charge, or ($0.49) per share, for the fine imposed by the Korea Fair Trade Commission (KFTC) in the first quarter of fiscal 2017 (additional impact of $59 million of related "
            "foreign exchange losses, resulting in a total charge of $927 million in fiscal 2017);"),
           ("BlackBerry arbitration", 974, -0.48, "$974 million reduction to revenues, or ($0.48) per share, related to the BlackBerry arbitration decision in the second quarter of fiscal 2017 (subsequent downward adjustment of "
            "$34 million to reflect the final award amount, resulting in a total reduction to revenues of $940 million in fiscal 2017); and"),
           ("Taiwanese fine (TFTC)", 778, -0.52, "$778 million charge, or ($0.52) per share, for the fine imposed by the Taiwan Fair Trade Commission (TFTC), which was accrued in the fourth quarter of fiscal 2017.")]}
for fy, it in ITEMS.items():
    q, e = f"Q4 FY{fy % 100}", FIVE[fy][fy]["eps"]
    without = r2(e - sum(x[2] for x in it))
    share = r1(e / without * 100)
    inc = row(K[fy], ("Income from continuing operations", "Net income"), 3, *ISPOS[fy])
    ONE_OFF[str(fy)] = dict(source=REL[q][0], kept=True, verdict="kept: EPS from continuing operations is more than half, and less than double, the year's EPS without the listed items",
                            items=[dict(item=a, amount_m=float(b), eps=c) for a, b, c, _ in it], eps=e, eps_without=without, share_pct=share, income_m=inc[1][0],
                            quotes=[quote(R[q], x[3]) for x in it], rows=[inc[0], FIVE[fy]["rows"][2]])
    assert 50 < share < 200, (fy, share)
# fiscal 2017 is the close call: other readings of its items, for the README (the fines are not deductible, so their full amounts are after tax)
c17, sh17 = ONE_OFF["2017"], SHARES[2017][2017][0]
fines = 927 + 778
OTHER17 = quote(R["Q4 FY17"], "$74 million of asset impairment charges and $38 million of restructuring and restructuring-related charges primarily related to our Strategic Realignment Plan.")
w1 = 1.65 + fines / sh17 + 0.48
w2 = w1 + (74 + 38) / sh17
c17["other_readings"] = [
    dict(note="the two fines at their full amounts ($927M and $778M, not deductible) over the year's diluted shares, BlackBerry at the release's $0.48", eps_without=r2(w1), share_pct=r1(1.65 / w1 * 100)),
    dict(note="the same with the year's $74M of asset impairments and $38M of restructuring charges, before tax, which recur in every year of the range", eps_without=r2(w2), share_pct=r1(1.65 / w2 * 100), quote=OTHER17)]
c17["verdict"] = ("kept, by a small margin: the three items the release lists with their own per-share figures come to $1.49, so $1.65 is 52.5% of the EPS without them; the method of fiscal 2009 "
                  "(the release's own list and figures), which a smaller item could turn")

# ── vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN14 = "we design, manufacture, have manufactured on our behalf and market products and services based on CDMA, OFDMA and other digital communications technologies."
QCTDEV = ("QCT develops and supplies integrated circuits and system software for use in mobile devices, wireless networks, broadband gateway equipment and consumer electronic devices.")
QCTDEV17 = ("QCT develops and supplies integrated circuits and system software based on CDMA, OFDMA and other technologies for use in mobile devices, wireless networks, devices used in IoT, broadband "
            "gateway equipment, consumer electronic devices and automotive telematics and infotainment systems.")
OPEN.update({2014: OPEN14, 2015: OPEN14, 2016: QCTDEV, 2017: QCTDEV17})
COMP.update({2014: COMP[2013], **{y: "The industry in which QCT operates is intensely competitive." for y in (2015, 2016, 2017)}})
QCTC.update({**{y: "Our QCT segment derives a significant portion of revenues from a small number of customers, and we expect this trend to continue in the foreseeable future." for y in (2014, 2015)},
             **{y: "Our QCT segment derives a significant portion of its revenues from a small number of customers, and we expect this trend to continue in the foreseeable future." for y in (2016, 2017)}})
LICQ.update({**{y: LICQ[2013] for y in (2014, 2015, 2016)}, 2017: "our QTL segment derives a significant portion of its licensing revenues from a limited number of licensees"})
IPR3 = {**{y: IPR2 for y in (2014, 2015)}, **{y: "The enforcement and protection of our intellectual property rights may be expensive, could fail to prevent misappropriation or unauthorized use of our intellectual "
                                                 "property rights" for y in (2016, 2017)}}
MSM.update({2014: "In fiscal 2014, QCT shipped approximately 861 million MSM integrated circuits for wireless devices worldwide, compared to approximately 716 million and 590 million in fiscal 2013 and 2012, respectively.",
            2015: "In fiscal 2015, QCT shipped approximately 932 million MSM integrated circuits for wireless devices worldwide, compared to approximately 861 million and 716 million in fiscal 2014 and 2013, respectively.",
            2016: "In fiscal 2016, QCT shipped approximately 842 million MSM integrated circuits for wireless devices worldwide, compared to approximately 932 million and 861 million in fiscal 2015 and 2014, respectively.",
            2017: "In fiscal 2017, QCT shipped approximately 804 million MSM™ integrated circuits for wireless devices worldwide, compared to approximately 842 million and 932 million in fiscal 2016 and 2015, respectively."})
EXTRA = {2017: "Revenues in fiscal 2017 were negatively impacted by actions taken by Apple and its contract manufacturers as well as the previously disclosed dispute with another licensee, who did not fully report or "
               "fully pay royalties due in the last three quarters of fiscal 2017"}
LIST14 = {**{y: LISTING[2008] for y in (2014, 2015, 2016)}, 2017: "Our common stock is traded on the NASDAQ Global Select Market (NASDAQ) under the symbol “QCOM.”"}
DIVS.update({2014: (0.42, "On March 4, 2014, we announced an increase in our quarterly dividend from $0.35 to $0.42 per share of common stock."),
             2015: (0.48, "On October 9, 2015, we announced a cash dividend of $0.48 per share on our common stock, payable on December 18, 2015 to stockholders of record as of the close of business on December 1, 2015."),
             2016: (0.53, "On October 6, 2016, we announced a cash dividend of $0.53 per share on our common stock, payable on December 16, 2016 to stockholders of record as of the close of business on November 30, 2016."),
             2017: (0.57, "On October 10, 2017, we announced a cash dividend of $0.57 per share on our common stock, payable on December 15, 2017 to stockholders of record as of the close of business on November 29, 2017.")})
BUY.update({2014: "On March 4, 2014, we announced that we had been authorized to repurchase up to $7.8 billion of our common stock.",
            **{y: "On March 9, 2015, we announced that we had been authorized to repurchase up to $15 billion of our common stock." for y in (2015, 2016, 2017)}})
LINE14 = "CDMA and OFDMA chipsets for wireless devices (QCT), patent licences and royalties (QTL), strategic investments (QSI)"
# the 10-Ks' own words on each theme of taxonomy_eras.json that goes live by the end of 2017: {theme: (words counted, how many times, the reading, quotations)}
CL = "networking and connectivity trends (including cloud services)"
EC = "Many of these strategic investments are in early-stage companies in a variety of industries, including, but not limited to, digital media, e-commerce, energy, healthcare and wearable devices."
EC2 = "Many of these strategic investments are in early-stage companies in a variety of industries, including, but not limited to, digital media, e-commerce, healthcare and wearable devices."
ST = "integrated circuits for use in wired devices, particularly broadband gateway equipment, desktop computers and streaming media players"
ST2 = "5G is also expected to enhance mobile broadband services, including ultra-high definition (4K) video streaming and"
CLOUD17 = "cloud providers and other industry participants"
C1 = lambda q: f"its one sentence with the word lists it among the trends that shape competition in communications ('{q}')"
THEMES14 = {
    2014: dict(CLOUD=("cloud", 1, C1(CL), [CL]), ECOMMERCE=("e-commerce", 2, f"the word stands for an industry the company holds small investments in ('{EC}')", [EC]),
               STREAMING=("streaming", 3, f"its chips go into the devices that play it ('{ST}')", [ST])),
    2015: dict(CLOUD=("cloud", 1, C1(CL), [CL]), ECOMMERCE=("e-commerce", 2, f"the word stands for an industry the company holds small investments in ('{EC2}')", [EC2]),
               STREAMING=("streaming", 3, f"its chips go into the devices that play it ('{ST}')", [ST])),
    2016: dict(CLOUD=("cloud", 1, C1(CL), [CL]), ECOMMERCE=("e-commerce", 2, "the word stands for an industry the company holds small investments in ('digital media, e-commerce, healthcare and wearable devices')",
                                                         ["digital media, e-commerce, healthcare and wearable devices"]),
               STREAMING=("streaming", 3, f"it is named as a use of faster mobile networks ('{ST2} virtual reality') and as a kind of protocol", [ST2 + " virtual reality"])),
    2017: dict(CLOUD=("cloud", 2, f"its two sentences with the word list it among the trends that shape competition in communications ('{CL}') and name cloud providers among those it wants to serve ('{CLOUD17}')", [CL, CLOUD17]),
               ECOMMERCE=("e-commerce", 0, "the word does not appear in it", []),
               STREAMING=("streaming", 3, f"it is named as a use of faster mobile networks ('{ST2} augmented and virtual reality') and as a kind of protocol", [ST2 + " augmented and virtual reality"]))}
for fy in YEARS14:
    t = text(K[fy]).lower()
    for th, (w, cnt, said, qs) in THEMES14[fy].items():
        assert t.count(w) == cnt, (fy, th, t.count(w))
        for s in qs:
            quote(K[fy], s)
    assert not any(w in t for w in ("climate", "fossil", "decarboni", "greenhouse", "renewable energy", "energy transition")), fy
    THEMES14[fy]["ENERGY_TRANSITION"] = ("", 0, "it does not speak of climate, fossil fuels or decarbonisation", [])
WEEKS.update({y: 52 for y in YEARS14})


def segments14(fy):
    """Segment revenues of the year and the year before from the 10-K's segment note (one column a segment to the FY2016 10-K, one row a segment after it)."""
    path, L = K[fy], lines(K[fy])
    names = ("QCT", "QTL", "QSI")
    if fy < 2017:
        i = next(k for k, ln in enumerate(L) if re.match(r"QCT \| QTL \| QSI \| Reconciling ?Items \| Total", ln) and L[k + 1].strip() == str(fy))
        v = []
        for y in (fy, fy - 1):
            k = next(x for x in range(i, i + 12) if L[x].strip() == str(y))
            assert L[k + 1].startswith("Revenues | ")
            v.append((L[k + 1], nums(note(path, L[k + 1]))))
        rows_ = [f"{y}: {x[0]}" for y, x in zip((fy, fy - 1), v)]
        c, p = v[0][1], v[1][1]
    else:
        i = next(k for k, ln in enumerate(L) if ln.strip() == f"{fy} | {fy - 1} | {fy - 2}" and L[k + 1].strip() == "Revenues" and L[k + 2].startswith("QCT | "))
        rr = [row(path, x, 3, i, i + 8) for x in (*names, "Reconciling Items", "Total")]
        rows_ = [x[0] for x in rr]
        c, p = [x[1][0] for x in rr], [x[1][1] for x in rr]
    for y, n in ((fy, c), (fy - 1, p)):
        assert abs(sum(n[:4]) - n[4]) < 1.01 and n[4] == IS[fy][y]["sales_m"], (fy, y, n)
    g = [[SEGN[s], round(c[k] / 1000, 4), r1(pct(p[k], c[k])) if p[k] else None] for k, s in enumerate(names) if c[k]]
    return g, c[3], c[2], rows_


for fy in YEARS14:
    path, L = K[fy], lines(K[fy])
    for s in (OPEN[fy], COMP[fy], QCTC[fy], LICQ[fy], IPR3[fy], LIST14[fy], MSM[fy], DIVS[fy][1], BUY[fy]) + ((EXTRA[fy],) if fy in EXTRA else ()):
        quote(path, s)
    eps, es, ep, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}
    first = fy - 9
    for y in range(first, fy + 1):
        f5 = min(y + 4, fy)                    # the latest five-year summary public that reports the year
        eps[str(y)], es[str(y)], ep[str(y)] = FIVE[f5][y]["eps"], KID[f5], TENK[f5][3]
        rev[str(y)], rs[str(y)] = round(FIVE[f5][y]["sales_m"] / 1000, 6), KID[f5]
        fs = min(y + 2, fy)
        sh[str(y)], ss[str(y)] = SHARES[fs][y][0], KID[fs]
    st = IS[fy][fy]
    pre = row(path, ("Income before income taxes", "Income from continuing operations before income taxes"), 3, *ISPOS[fy])
    tax = row(path, "Income tax expense", 3, *ISPOS[fy])
    groups, rec, qsi, seg_rows = segments14(fy)
    cfo, capx = row(path, "Net cash provided by operating activities", 3, ISPOS[fy][1]), row(path, "Capital expenditures", 3, ISPOS[fy][1])
    rep = row(path, "Repurchases and retirements of common stock", 3, ISPOS[fy][1])
    i5 = next(k for k, ln in enumerate(L) if ln.startswith("Statement of Operations Data:"))
    gp, yy, d = st["sales_m"] - st["cost_m"], Y2(fy), DIVS[fy]
    if fy == 2014:
        loan = [row(path, "Loans and debentures", 5, i5, i5 + 30)]
        assert loan[0][1][0] == 0
        debt = "no loans or debentures"
    else:
        loan = [row(path, x, 5, i5, i5 + 30) for x in ("Short-term debt", "Long-term debt")]
        debt = f"short-term debt of {M(loan[0][1][0])} and long-term debt of {M(loan[1][1][0])}"
    V.append(dict(
        published=TENK[fy][3], published_note=f"FY{fy} 10-K", sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values()} - {KID[fy]}, key=SNO),
        fy_label=yy, company="QUALCOMM Incorporated", exchange="Nasdaq", fiscal_year="ends on the last Sunday in September", weeks=WEEKS[fy], kind="DURABLE",
        why=(f"'{OPEN[fy]}' Chips: '{COMP[fy]}' '{QCTC[fy]}' Licensing: '{LICQ[fy]}'; '{IPR3[fy]}' '{MSM[fy]}'" + (f" '{EXTRA[fy]}'" if fy in EXTRA else "")
             + f" (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical (the word does not appear in it)"),
        business_line=LINE14,
        eps_normalized=eps, eps_sources=es, eps_published=ep, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
        pe_window_start=f"{first - 1}-10-01", eps_first_excluded={},
        normalization=(f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (the five-year data of the FY{fy} 10-K for {fy - 4}-{fy}, earlier years from the "
                       "10-Ks before it); the ten fiscal years to the latest one"
                       + ("; the FLO TV business is in discontinued operations: the FY2011 10-K takes it out of FY2007-FY2011" + (", and the years before FY2007 keep it" if first < 2007 else ""))
                       + "; the gain of FY2014 on the sale of Omnitracs operations ($0.25 a share) is in discontinued operations too"
                       + ("; FY2017 holds the KFTC and TFTC fines and the BlackBerry award ($1.49 a share together, the Q4 FY17 release), less than the year's EPS, so it stays (the one-off test)" if fy == 2017 else "")
                       + "; the company's non-GAAP figures also leave out share-based compensation, which recurs, and its strategic investments segment, so GAAP stands (the AVGO, "
                       "NVDA and MU rule)" + ("; share-based compensation is in the GAAP figures from FY2006" if first < 2006 else "")),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_m"] / st["sales_m"] * 100), prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_m'])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pre[1][0] / st["sales_m"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income before income taxes {M(pre[1][0])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["sales_m"] * 100), prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["sales_m"], st["sales_m"])),
        tax_rate=round(-tax[1][0] / pre[1][0], 3), tax_note=f"{yy} income tax expense {M(-tax[1][0])} / pre-tax {M(pre[1][0])} (FY{fy} 10-K)",
        fcf_b=round((cfo[1][0] + capx[1][0]) / 1000, 3), fcf_label=yy, fcf_note=f"operating cash flow {M(cfo[1][0])} less capital expenditures {M(-capx[1][0])}",
        debt_note=f"{debt} (FY{fy} 10-K)", dividend_annual=round(d[0] * 4, 4), dividend_note=f"{D3(d[0])} a quarter: '{d[1]}' (FY{fy} 10-K)",
        groups=groups, groups_basis=f"{yy} segment revenues (FY{fy} 10-K), reconciling items of {M(rec)} left out" + ("" if qsi else "; QSI has no revenue"),
        cash_return_text=f"repurchases ${-rep[1][0] / 1000:.2f}B in {yy}; dividend {D3(d[0])} a quarter as of the {yy} 10-K; '{BUY[fy]}'",
        rows=dict(five_year=FIVE[fy]["rows"], statement=IS[fy]["rows"], shares=SHARES[fy][fy][1], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0],
                  repurchases=rep[0], debt=[x[0] for x in loan]),
        listing_quote=LIST14[fy], theme_readings={th: x[2] for th, x in THEMES14[fy].items()}))

# ── quarters ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for q in NQ14:
    path, L, n = R[q], lines(R[q]), int(q[1])
    cols = 2 if n == 1 else 4
    i = max(k for k, ln in enumerate(L) if ln.strip() in HEADS and any(x.startswith("Three Months Ended") for x in L[k:k + 7]) and any(x.startswith("Total costs and expenses | ") for x in L[k:k + 24]))
    j = next(k for k in range(i, i + 60) if L[k].startswith("Dividends per share"))
    st, rows = statement(path, cols, i, j)
    ds = next((k for k in range(i, j) if L[k].strip() == "Diluted earnings per share attributable to Qualcomm:"), None)
    e = row(path, "Continuing operations", cols, ds, ds + 2) if ds is not None else row(path, "Diluted earnings per share attributable to Qualcomm", cols, i, j)
    s = row(path, "Diluted", cols, next(k for k in range(i, j) if L[k].startswith("Shares used in per share calculations")), j)
    b = max(k for k, ln in enumerate(L) if ln.strip() in ("CONSOLIDATED BALANCE SHEETS", "CONDENSED CONSOLIDATED BALANCE SHEETS"))
    inv, ca = row(path, "Inventories", 2, b, b + 20), row(path, "Cash and cash equivalents", 2, b, b + 14)
    ms = [ln for ln in L[b:b + 24] if ln.startswith("Marketable securities | ")]
    assert len(ms) == 2, q
    m = re.search(r"(December|March|June|September) (\d+), ?(\d{4})", " ".join(L[i:i + 9]))
    D[q] = dict(st=st, rows=rows, eps=e, sh=s, inv=inv, cash=ca, ms=[note(path, x) for x in ms], cash_m=ca[1][0] + sum(nums(x)[0] for x in ms), i=i, j=j,
                end=f"{m.group(3)}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}")
    YEAR_AGO[q] = f"{q[:2]} FY{int(q[-2:]) - 1:02d}"
RECAST14 = {q: [k for k in LINESET if abs(D[q]["st"][1][k] - D[YEAR_AGO[q]]["st"][0][k]) >= 0.5] for q in NQ14}
assert {q: k for q, k in RECAST14.items() if k} == {"Q1 FY16": ["sga_m"], "Q3 FY16": ["sga_m"]}, RECAST14        # only SG&A, part of which moves from other expenses
for fy in YEARS14:
    assert abs(sum(D[f"Q{n} FY{fy % 100}"]["st"][0]["sales_m"] for n in range(1, 5)) - IS[fy][fy]["sales_m"]) < 2, fy
NDRCQ = ("In the second quarter of fiscal 2015, we reached a resolution with the NDRC regarding its investigation and agreed to implement a rectification plan that modifies certain of our business practices in "
         "China.")
NXPQ = "On October 27, 2016, we announced a definitive agreement to acquire NXP Semiconductors N.V. for estimated total cash to be paid to shareholders of $38 billion."
WORDS.update({
    "Q1 FY14": ["$665 million gain ($430 million after tax), or $0.25 per share, in discontinued operations associated with the sale of substantially all of the operations of our Omnitracs division",
                "$444 million charge ($346 million after tax), or $0.20 per share, that resulted from an impairment charge on certain property, plant and equipment related to our QMT division."],
    "Q2 FY14": ["On April 8, 2014, we announced a cash dividend of $0.42 per share payable on June 25, 2014 to stockholders of record as of the close of business on June 4, 2014, which represents a 20 percent "
                "increase over our prior quarterly dividend."],
    "Q3 FY14": ["$164 million of charges, or $0.08 per share, that resulted from an impairment on goodwill and long-lived assets related to our QMT (Qualcomm MEMS Technologies) division.",
                "our business practices continue to be the subject of an investigation by the China National Development and Reform Commission (NDRC)."],
    "Q4 FY14": ["In October 2014, we announced an agreement with CSR plc on the terms of a recommended cash offer to acquire the entire issued and to be issued ordinary share capital of CSR for £9.00 per ordinary share",
                "our business practices continue to be the subject of an investigation by the China National Development and Reform Commission (NDRC)."],
    "Q1 FY15": ["We have lowered our outlook for the second half of fiscal 2015 in our semiconductor business, QCT",
                "Heightened competition in China."],
    "Q2 FY15": ["The second quarter of fiscal 2015 GAAP results included a $975 million charge, or $0.58 per share, related to the resolution reached with the China National Development and Reform Commission (NDRC) "
                "regarding its investigation of us under China’s Anti-Monopoly Law.", NDRCQ],
    "Q3 FY15": ["$142 million of charges, or $0.08 per share, that resulted from an impairment of goodwill and long-lived assets related to one of our display businesses.",
                "Today, we announced a Strategic Realignment Plan designed to improve execution, enhance financial performance and drive profitable growth as we work to create sustainable long-term value for "
                "stockholders."],
    "Q4 FY15": [ITEMS[2015][2][3][:-5], "In August 2015, we acquired CSR plc for $2.3 billion in cash, net of cash acquired."],
    "Q1 FY16": ["$380 million gain, or $0.20 per share, related to the sale of our wireless spectrum in the United Kingdom.",
                "In January 2016, we announced an agreement with TDK Corporation to form a joint venture to enable delivery of radio frequency front-end (RFFE) modules and RF filters into fully integrated products"],
    "Q2 FY16": ["$266 million of revenues, or $0.13 per share, due to the termination of an infrastructure license agreement resulting from the merger of two licensees."],
    "Q3 FY16": ["$235 million of revenues, or $0.11 per share, due to the recognition of previously deferred royalty revenues related to the dismissal of the arbitration with LG Electronics, Inc."],
    "Q4 FY16": ["On October 27, 2016, we announced a definitive agreement to acquire NXP Semiconductors N.V. for estimated total cash consideration of $38 billion."],
    "Q1 FY17": ["$868 million charge, or $0.49 per share, which was accrued, related to the Korea Free Trade Commission (KFTC) investigation.", NXPQ],
    "Q2 FY17": ["$974 million reduction to revenues, or $0.48 per share, which was accrued, related to the BlackBerry arbitration decision.",
                "Apple’s contract manufacturers reported, but underpaid, royalties in the second quarter of fiscal 2017."],
    "Q3 FY17": ["The third quarter of fiscal 2017 GAAP and Non-GAAP results were negatively impacted as a result of actions taken by Apple’s contract manufacturers, who did not fully report and did not pay royalties "
                "due on sales of Apple products, as well as the previously disclosed dispute with another licensee, who did not report or pay royalties due in the third quarter of fiscal 2017."],
    "Q4 FY17": [ITEMS[2017][2][3], "The third and fourth quarters and fiscal 2017 GAAP and Non-GAAP results were negatively impacted as a result of actions taken by Apple and its contract manufacturers as well as the "
                "previously disclosed dispute with another licensee, who underpaid royalties due in the second quarter of fiscal 2017 and did not report or pay royalties due in the third and fourth quarter of fiscal 2017."]})


def segment_text14(q):
    """The quarter's own segment revenues and earnings before taxes: the first segment table to Q3 FY16, the 'Segment Results' table after it."""
    path, L = R[q], lines(R[q])
    if QUARTERS.index(q) < QUARTERS.index("Q4 FY16"):
        i = next(k for k, ln in enumerate(L) if ln.startswith("SEGMENTS | QCT | QTL | "))
        rv = next(x for x in L[i:i + 5] if x.startswith("Revenues | "))
        eb = next(x for x in L[i:i + 22] if x.startswith("EBT | "))
        note(path, rv), note(path, eb)
        a, b = nums(rv), nums(eb)
        assert a[-1] == D[q]["st"][0]["sales_m"] and len(b) >= 5, (q, rv)
        got, rows_ = (a[0], b[0], a[1], b[1]), [rv, eb]
    else:
        i = next(k for k, ln in enumerate(L) if ln.strip() == "QCT")
        z = next(k for k in range(i, i + 12) if L[k].strip() == "QTL")
        cell = lambda ln: num(ln.split(" | ")[1].rstrip("M"))
        rows_ = [next(x for x in L[a:b] if x.startswith(lab)) for a, b, lab in ((i, z, "Revenues | "), (i, z, ("Earnings before taxes (EBT) | ", "EBT | ")), (z, z + 8, "Revenues | "), (z, z + 8, "EBT | "))]
        for x in rows_:
            note(path, x)
        got = tuple(cell(x) for x in rows_)
        assert got[0] + got[2] < D[q]["st"][0]["sales_m"] * 1.25 and got[0] > 3000 and got[2] > 1000, (q, got)
    return f"segments: chips (QCT) revenue {M(got[0])}, earnings before taxes {M(got[1])}; licensing (QTL) {M(got[2])}, {M(got[3])}", rows_


for q in NQ14:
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
    raw = dict(sales_m=c["sales_m"], sales_prior_m=p0["sales_m"], sales_prev_q_m=prev_m,
               gross_profit_m=c["sales_m"] - c["cost_m"], gross_profit_prior_m=p0["sales_m"] - p0["cost_m"], opex_m=c["rd_m"] + c["sga_m"],
               opex_prior_m=p0["rd_m"] + p0["sga_m"], op_income_m=c["op_income_m"], op_income_prior_m=p0["op_income_m"],
               inventory_m=d["inv"][1][0], inventory_prior_m=ip)
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    sg, ox, ig = pct(raw["sales_prior_m"], raw["sales_m"]), pct(raw["opex_prior_m"], raw["opex_m"]), pct(raw["inventory_prior_m"], raw["inventory_m"])
    segt, segr = segment_text14(q)
    w = " ".join(f"'{quote(R[q], x)}'" for x in WORDS[q])
    cont = {"Q1 FY14": "; from continuing operations: the gain on the sale of Omnitracs operations is in discontinued operations",
            "Q1 FY15": "; from continuing operations: the year-ago quarter's gain on the sale of Omnitracs operations is in discontinued operations"}.get(q, "")
    oth = c["other_m"]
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
                 + (f"; operating income is after {M(oth)} of other operating expenses, as published" if oth > 1 else f"; operating income includes {M(-oth)} of other operating income, as published" if oth < -1 else ""),
        shares_note=f"diluted shares {d['sh'][1][0]:,.0f}M", note=f"{w} ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
    if RECAST14[q]:
        PRINTS[-1]["prior_recast"] = {k: [ya["st"][0][k], p0[k]] for k in RECAST14[q]}       # [first printed, this release's year-ago column]
assert [p["period_end"] for p in PRINTS[-16:]] == ["2013-12-29", "2014-03-30", "2014-06-29", "2014-09-28", "2014-12-28", "2015-03-29", "2015-06-28", "2015-09-27", "2015-12-27", "2016-03-27", "2016-06-26",
                                                   "2016-09-25", "2016-12-25", "2017-03-26", "2017-06-25", "2017-09-24"]
for fy in YEARS14:         # the Q4 prints' full years: the 10-K of the same evening carries them too
    q = f"Q4 FY{fy % 100}"
    path, d, yy = R[q], D[q], Y2(fy)
    c, c0 = d["st"][2], d["st"][3]
    pre = row(path, ("Income before income taxes", "Income from continuing operations before income taxes"), 4, d["i"], d["j"])
    tax = row(path, "Income tax expense", 4, d["i"], d["j"])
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
GT14 = {  # release: next quarter's revenue ($B) and GAAP EPS; the year's revenue, GAAP EPS and GAAP operating income (none from the Q4 FY15 release on)
    "Q1 FY14": ((6.1, 6.7), (0.99, 1.09), (26.0, 27.5), (4.33, 4.53), None), "Q2 FY14": ((6.2, 6.8), (0.98, 1.08), (26.0, 27.5), (4.37, 4.57), None),
    "Q3 FY14": ((6.5, 7.4), (1.03, 1.18), (26.3, 27.2), (4.57, 4.72), None), "Q4 FY14": ((6.6, 7.2), (1.00, 1.12), (26.8, 28.8), (4.33, 4.63), (7.8, 8.6)),
    "Q1 FY15": ((6.5, 7.1), (1.08, 1.20), (26.0, 28.0), (4.04, 4.34), None), "Q2 FY15": ((5.4, 6.2), (0.67, 0.82), (25.0, 27.0), (3.28, 3.68), None),
    "Q3 FY15": ((4.7, 5.7), (0.51, 0.76), (24.5, 25.5), (3.05, 3.30), None), "Q4 FY15": ((5.2, 6.0), (0.80, 0.90), None, None, None),
    "Q1 FY16": ((4.9, 5.7), (0.69, 0.79), None, None, None), "Q2 FY16": ((5.2, 6.0), (0.68, 0.78), None, None, None),
    "Q3 FY16": ((5.4, 6.2), (0.84, 0.94), None, None, None), "Q4 FY16": ((5.7, 6.5), (0.91, 1.01), None, None, None),
    "Q1 FY17": ((5.5, 6.3), (0.89, 0.99), None, None, None), "Q2 FY17": ((5.3, 6.1), (0.67, 0.92), None, None, None),
    "Q3 FY17": ((5.4, 6.2), (0.55, 0.65), None, None, None), "Q4 FY17": ((5.5, 6.3), (0.63, 0.73), None, None, None)}
EPSG14 = EPSG + ("GAAP diluted earnings per share (EPS)",)
NOYEAR = "Beginning with today’s release, we are no longer providing annual revenue and EPS guidance."
CSRQ = "We have not included any estimates related to the proposed acquisition of CSR plc in our fiscal 2015 outlook."
GNOTE14 = {
    "Q1 FY14": "Throughout this news release, net income and diluted earnings per share are attributable to Qualcomm (i.e., after adjustments for noncontrolling interests and discontinued operations), unless otherwise stated.",
    "Q2 FY14": "Our current outlook for the third quarter of fiscal 2014 and fiscal 2014 GAAP diluted EPS excludes a tax benefit of approximately $65 million that we expect to record in the third quarter of fiscal 2014 as a "
               "result of an agreement reached with the Internal Revenue Service, which will be excluded from our Non-GAAP results.",
    "Q3 FY14": "Our prior guidance for fiscal 2014 GAAP diluted EPS excluded a $66 million tax benefit that we recorded in the third quarter of fiscal 2014 as a result of an agreement reached with the Internal Revenue Service, "
               "which was excluded from our Non-GAAP results.",
    "Q4 FY14": CSRQ, "Q1 FY15": CSRQ, "Q2 FY15": CSRQ,
    "Q3 FY15": "Our guidance range for GAAP for the fourth quarter of fiscal 2015 includes an estimate of restructuring and restructuring-related charges of $100 million to $200 million; these charges are excluded from our "
               "Non-GAAP guidance.",
    "Q4 FY15": "Our guidance for diluted EPS attributable to QSI for the first quarter of fiscal 2016 includes earnings per share of $0.25 related to an estimated gain of approximately $380 million associated with "
               "completing the sale of our L-Band spectrum in the United Kingdom.",
    "Q4 FY16": "We have not included any estimates related to any proposed joint ventures or acquisitions in our first quarter of fiscal 2017 outlook.",
    "Q1 FY17": "We have not included any estimates related to any proposed joint ventures or acquisitions in our second quarter of fiscal 2017 outlook.",
    "Q2 FY17": "We have considered a variety of scenarios within this range, but have not included a scenario where no payment is made by the contract manufacturers.",
    "Q3 FY17": "Our financial guidance for the fourth quarter of fiscal 2017 excludes QTL revenues related to the sale of Apple products by Apple’s contract manufacturers as well as the other licensee in dispute as we expect "
               "the recent actions taken by these licensees will continue until the respective disputes are resolved.",
    "Q4 FY17": "Our financial guidance for the first quarter of fiscal 2018 excludes QTL revenues related to the sale of Apple products by Apple’s contract manufacturers, as well as the sale of products by the other licensee "
               "in dispute as we expect the recent actions taken by these licensees will continue until the respective disputes are resolved."}
for q in NQ14:
    path, L = R[q], lines(R[q])
    n, fy0 = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    nn, fy = n % 4 + 1, fy0 + (1 if n == 4 else 0)
    nq = f"Q{nn} FY{fy % 100:02d}"
    rq, nx, ry, ey, oy = GT14[q]
    h = next(k for k, ln in enumerate(L) if f"Current Guidance {nq} Estimates" in ln.replace("GuidanceQ", "Guidance Q"))
    titled = L[h - 1].strip() == f"{ORD[nn]} FISCAL QUARTER"
    assert titled or QUARTERS.index(q) >= QUARTERS.index("Q2 FY16"), q
    a = h - 1 if titled else h
    b = next((k for k in range(a, a + 40) if L[k].strip() == "FISCAL YEAR"), None)
    assert (b is None) == (ry is None), q
    e_ = b if b is not None else next(k for k in range(a, a + 40) if L[k].startswith("Sums may not equal"))
    hq = note(path, L[a].strip())
    rr, sub = grow(path, ("Revenues",), a, e_, rq), grow(path, EPSG14, a, e_, nx)
    lv, ya = [round(x * 1000, 3) for x in rq], f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}"
    prior, psrc, prow = D[ya]["st"][0]["sales_m"], REL[ya][0], note(R[ya], D[ya]["rows"][0])
    msm = note(path, next(x for x in L[a:e_] if x.startswith("MSM chip shipments | ")))
    g = dict(fy=fy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=lv, prior_label=ya, prior_sales_m=prior, prior_source=psrc, prior_row=prow,
             yoy_pct=[r1((x / prior - 1) * 100) for x in lv], quote=f"{hq}, GAAP: {rr}", display=f"{hq}, GAAP: {sub}; {msm}")
    gyoy = next(x for x in L[a:e_] if x.startswith("Year-over-year change | "))
    g["growth_quote"] = note(path, gyoy)
    st_ = [int(x) for x in re.findall(r"\d+", gyoy)]
    assert st_ and all(min(abs(abs(x) - y) for x in g["yoy_pct"]) <= 0.65 for y in st_), (q, g["yoy_pct"], gyoy)
    if ry:
        z = next(k for k in range(b, b + 40) if L[k].startswith(("Metrics", "CALENDAR YEAR")))
        hy = note(path, L[b].strip())
        g.update(rev_guide_m=[round(x * 1000, 3) for x in ry], rev_quote=f"{hy}, GAAP: {grow(path, ('Revenues',), b, z, ry)}", eps_guide=list(ey), eps_quote=f"{hy}, GAAP: {grow(path, EPSG14, b, z, ey)}",
                 eps_guide_note={2014: DISC}.get(fy, "GAAP diluted EPS as published, the NDRC charge included" if q in ("Q2 FY15", "Q3 FY15") else "GAAP diluted EPS, as published"),
                 eps_non_gaap=f"non-GAAP: '{note(path, next(x for x in L[b:z] if x.split(' | ')[0].strip() in EPSN))}'")
        adj = [m.group(0) for ln in L for m in re.finditer(r"Non-GAAP results exclude (?:the )?QSI [^.]*\.", ln)]
        g["eps_adjustments"] = quote(path, adj[0])
        if oy:
            g.update(op_income_guide_m=[round(x * 1000, 3) for x in oy], op_income_quote=f"{hy}, GAAP: {grow(path, ('GAAP operating income',), b, z, oy)}")
    if q == "Q4 FY15":
        g["no_year_guide"] = quote(path, NOYEAR)
    if q in GNOTE14:
        g["note"] = f"'{quote(path, GNOTE14[q])}'"
    GUIDES.append(g)
# the fiscal 2015 ranges after the resolution with the NDRC (2015-02-10): the year only, the next quarter's range stands
p = P14["NDRC"]
RV = "Revenues: estimated to be $26.3 billion to $28.0 billion compared to our prior guidance range of $26.0 billion to $28.0 billion."
EV_ = ("GAAP diluted earnings per share: estimated to be $3.56 to $3.76 (which includes an approximately $975 million charge, or $0.58 per share, related to the fine imposed by the NDRC), compared to our prior guidance "
       "range of $4.04 to $4.34.")
NV = "Non-GAAP diluted earnings per share: estimated to be $4.85 to $5.05 (which excludes the charge from the fine imposed by the NDRC), compared to our prior guidance range of $4.75 to $5.05."
AV = "Non-GAAP results exclude the QSI (Qualcomm Strategic Initiatives) segment and certain share-based compensation, acquisition-related items, tax items and other items."
GUIDES.append(dict(fy=2015, published="2015-02-10", source=SID["NDRC"], doc="8-K of February 9, 2015", rev_guide_m=[26300.0, 28000.0], rev_quote=quote(p, RV), eps_guide=[3.56, 3.76], eps_quote=quote(p, EV_),
                   eps_guide_note="GAAP diluted EPS as published, the NDRC charge included", eps_non_gaap=f"non-GAAP: '{quote(p, NV)}'", eps_adjustments=quote(p, AV)))
REV15 = ("the Company now expects to be at or modestly above the high end of the prior GAAP and Non-GAAP earnings per share guidance ranges for the fiscal first quarter")
GUIDES.append(dict(fy=2016, published="2015-12-15", source=SID["REVIEW"], doc="8-K of December 15, 2015", fy_words=quote(P14["REVIEW"], REV15)))
GUIDES.sort(key=lambda g: g["published"])

# ── dividends ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for q, r, s in (("Q2 FY14", 0.42, WORDS["Q2 FY14"][0]),
                ("Q2 FY15", 0.48, "On April 8, 2015, we announced a cash dividend of $0.48 per share payable on June 24, 2015 to stockholders of record as of the close of business on June 3, 2015, which represents a 14 percent "
                                  "increase over our prior quarterly dividend."),
                ("Q2 FY16", 0.53, "On April 8, 2016, we announced a cash dividend of $0.53 per share payable on June 22, 2016 to stockholders of record as of the close of business on June 1, 2016, which represents a 10 percent "
                                  "increase over our prior quarterly dividend."),
                ("Q2 FY17", 0.57, "On April 12, 2017, we announced a cash dividend of $0.57 per share payable on June 21, 2017 to stockholders of record as of the close of business on May 31, 2017, which represents a 7.5 percent "
                                  "increase over our prior quarterly dividend.")):
    DIVIDENDS.append(dict(published=REL[q][2], source=REL[q][0], quarterly=r, note=f"{D3(r)} a quarter: '{quote(R[q], s)}' ({q} release)"))

# ── prices printed in the 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────────────────────
for fy, d, c in ((2014, "2014-11-03", 78.24), (2015, "2015-11-02", 60.64), (2016, "2016-10-31", 68.72), (2017, "2017-10-30", 54.66)):
    path, v = K[fy], []
    for ln in lines(path):
        if re.match(r"(First|Second|Third|Fourth) quarter \| ", ln, re.I) and len(nums(ln)) == 3 and nums(ln)[0] > 20 and len(v) < 8:
            note(path, ln), v.append(nums(ln)[:2])
    assert len(v) == 8, (fy, v)
    if fy >= 2016:                     # from the FY2016 10-K the later year is printed first
        v = v[4:] + v[:4]
    if fy in (2015, 2017):
        PRICES[KID[fy]] = dict(basis="from 2004-08-16", quarters={f"Q{k % 4 + 1} FY{fy - 1 + k // 4}": v[k] for k in range(8)})
    m = re.search(r"On (\w+ \d+, \d{4}), the last sale price reported on the [^.]*? common stock was \$([\d.]+) per share\.", text(path))
    assert m and float(m.group(2)) == c, (fy, m and m.group(0))
    CLOSES.append(dict(source=KID[fy], date=d, close=c, basis="from 2004-08-16", quote=note(path, m.group(0))))

# ── filings that change no fact ─────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, s in (("CSR", "CSR"), ("SRP", "Strategic Realignment Plan"), ("TDK", "TDK"), ("NXP", "NXP"), ("AVGO", "Broadcom")):
    quote(P14[k], s)
ADD = {"CSR": "the agreed offer for CSR gives no guided number; the models quote it from the Q4 FY14 release on",
       "SRP": "the Strategic Realignment Plan gives cost targets, no revenue, EPS or margin range; the Q3 FY15 release of the same evening names it",
       "TDK": "the joint venture with TDK gives no guided number; the models quote it from the Q1 FY16 release on",
       "NXP": "the agreement to acquire NXP gives no guided number; the models quote it from the Q4 FY16 release on",
       "AVGO": "the rejection of Broadcom's proposal gives no guided number and changes no name, symbol or share count"}
facts["adds_nothing"] += [dict(source=SID[k], published=SRC[SID[k]]["published"], note=v) for k, v in ADD.items()]
facts["sources"] = dict(sorted(SRC.items(), key=lambda kv: SNO(kv[0])))

# every earlier fact is unchanged: the lists start with the old entries, the dictionaries hold them
for k in ("history_vintages", "prints", "guides", "dividends", "adds_nothing"):
    assert json.loads(json.dumps(facts[k]))[:len(BASE[k])] == BASE[k], k
for k in ("sources", "one_off_tests"):
    assert all(json.loads(json.dumps(facts[k][x])) == y for x, y in BASE[k].items()), k
assert all(facts[k] == BASE[k] for k in ("splits", "company_names", "distributions", "events", "fiscal_calendar", "price_basis")) and json.loads(json.dumps(facts["rule_t"])) == BASE["rule_t"]

out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_qcom_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        ok = fh.read() == out
    print("fact sheet matches" if ok else "fact sheet DIFFERS")
    sys.exit(0 if ok else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(DIVIDENDS)} dividends; new checklist {sum(map(len, CHECKLIST.values()))} strings")
print("year-ago columns recast:", {q: k for q, k in RECAST14.items() if k})
for y in ("2014", "2015", "2016", "2017"):
    print(y, {k: ONE_OFF[y][k] for k in ("eps", "eps_without", "share_pct")}, [(x["eps_without"], x["share_pct"]) for x in ONE_OFF[y].get("other_readings", [])])
for g in GUIDES[len(BASE["guides"]):]:
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"), g.get("growth_quote"), g.get("eps_guide"))
