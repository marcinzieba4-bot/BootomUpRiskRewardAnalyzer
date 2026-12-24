#!/usr/bin/env python3
"""
Extend retro/facts/QCOM.json (Qualcomm Incorporated, CIK 804328) with 2018-2021, every 2008-2017 fact unchanged (retro/README.md, "QCOM 2018-2021").

    python3 retro/tools/edgar.py index 804328 DIR               # and the downloads of the three earlier generators, which this file reads too
    python3 retro/tools/edgar.py fetch 804328 DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/qcom/gen_qcom_2018.py DIR       # writes retro/facts/QCOM.json and DIR/checklist_qcom_2018.json (--check compares)
    python3 -I retro/tools/verbatim.py DIR/checklist_qcom_2018.json

gen_qcom_2014.py is run first (and the two before it inside it), up to the point where it would write, so every earlier fact is read from the
filings again; their text must have BASE_SHA, the hash of the sheet the 2014-2017 range was built on. Every raw figure is read from its own row by
label, every rate and margin is computed, every quotation is asserted in its own filing. Asserted too: operating income from its lines; the
five-year data against the statements and the 10-K before; the revised years against the 10-Q that first prints them; each Q4 release's full year
against the 10-K of the same evening; each year-ago column against the filing that first printed it (RECAST18 lists those that differ); the four
quarters of each year against the year; each stated growth range against the computed one; acceptance times against EDGAR's index. Only filings to
2021-12-31 are read.

To extend: write the next generator the same way, with this one's sheet as its base.
"""
import copy
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gen_qcom_2014.py"), encoding="utf-8") as _fh:
    _src3 = _fh.read()
exec(compile(_src3[:_src3.index("\nout = json.dumps(facts")], "gen_qcom_2014.py", "exec"))
BASE_SHA = "3c83835a6d9ba9af2162df814ad138d5533d65722d3e52abdf0152e40e48a736"
BASE = json.loads(json.dumps(facts))
assert hashlib.sha256((json.dumps(facts, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2017 fact differs"
CHECKLIST.clear()

# ── sources ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
B_ = "0001728949-"
NEW18 = [  # (key, accession, published, acceptance in ET)
    ("Q1 FY18", B_ + "18-000010", "2018-02-01", "2018-01-31 16:06"), ("NXP2", "0001104659-18-010546", "2018-02-20", "2018-02-20 08:00"),
    ("ORDER", "0001104659-18-016916", "2018-03-13", "2018-03-12 21:47"), ("Q2 FY18", B_ + "18-000038", "2018-04-26", "2018-04-25 16:04"),
    ("Q3 FY18", B_ + "18-000074", "2018-07-26", "2018-07-25 16:05"), ("NXPEND", "0001104659-18-047166", "2018-07-26", "2018-07-26 06:06"),
    ("Q4 FY18", B_ + "18-000093", "2018-11-08", "2018-11-07 16:06"), (2018, B_ + "18-000095", "2018-11-08", "2018-11-07 16:15"),
    ("Q1 FY19", B_ + "19-000011", "2019-01-31", "2019-01-30 16:03"), ("REV", B_ + "19-000012", "2019-01-31", "2019-01-30 16:08"),
    ("APPLE", B_ + "19-000026", "2019-04-16", "2019-04-16 15:14"), ("Q2 FY19", B_ + "19-000034", "2019-05-02", "2019-05-01 16:04"),
    ("Q3 FY19", B_ + "19-000053", "2019-08-01", "2019-07-31 16:06"), ("Q4 FY19", B_ + "19-000071", "2019-11-07", "2019-11-06 16:03"),
    (2019, B_ + "19-000072", "2019-11-07", "2019-11-06 16:08"), ("Q1 FY20", B_ + "20-000010", "2020-02-06", "2020-02-05 16:04"),
    ("Q2 FY20", B_ + "20-000030", "2020-04-30", "2020-04-29 16:12"), ("DIV20", B_ + "20-000031", "2020-04-30", "2020-04-29 16:15"),
    ("Q3 FY20", B_ + "20-000056", "2020-07-30", "2020-07-29 16:05"), ("Q4 FY20", B_ + "20-000066", "2020-11-05", "2020-11-04 16:06"),
    (2020, B_ + "20-000067", "2020-11-05", "2020-11-04 17:19"), ("NUVIA", B_ + "21-000009", "2021-01-13", "2021-01-13 09:09"),
    ("Q1 FY21", B_ + "21-000021", "2021-02-04", "2021-02-03 16:02"), ("Q2 FY21", B_ + "21-000042", "2021-04-29", "2021-04-28 16:01"),
    ("DIV21", B_ + "21-000043", "2021-04-29", "2021-04-28 16:03"), ("Q3 FY21", B_ + "21-000065", "2021-07-29", "2021-07-28 16:01"),
    ("VNE", "0001104659-21-122578", "2021-10-05", "2021-10-04 17:21"), ("Q4 FY21", B_ + "21-000075", "2021-11-04", "2021-11-03 16:05"),
    (2021, B_ + "21-000076", "2021-11-04", "2021-11-03 16:06")]
NQ18 = [k for k, *_ in NEW18 if re.match(r"Q\d FY", str(k))]
TITLE18 = {  # key: (title, supports, folder, file pattern)
    "NXP2": ("Qualcomm 8-K of February 20, 2018: the raised offer for NXP (exhibit 99.1)", "the amended agreement and an estimate for fiscal 2019 that assumes the acquisition closes", "eightk", "EX-99.1*.rows.txt"),
    "ORDER": ("Qualcomm 8-K of March 12, 2018: the President's order on Broadcom's proposed takeover (exhibit 99.1)", "the order, no guided number", "eightk", "EX-99.1*.rows.txt"),
    "NXPEND": ("Qualcomm 8-K of July 26, 2018: the NXP acquisition terminated and a $30 billion repurchase program (exhibit 99.1)", "the termination, no guided number", "eightk", "EX-99.1*.rows.txt"),
    "REV": ("Qualcomm Incorporated 10-Q for the quarter ended December 30, 2018", "Note 11: fiscal 2017 and 2018, and their quarters, revised for an immaterial error", "tenq", "10-Q__*.rows.txt"),
    "APPLE": ("Qualcomm 8-K of April 16, 2019: the agreements with Apple (exhibit 99.1)", "the agreements, no guided range", "eightk", "EX-99.1*.rows.txt"),
    "DIV20": ("Qualcomm Incorporated 10-Q for the quarter ended March 29, 2020", "the dividend raised to $0.65 a quarter", "tenq", "10-Q__*.rows.txt"),
    "NUVIA": ("Qualcomm 8-K of January 13, 2021: the agreement to acquire NuVia", "the agreement, no guided number", "eightk", "8-K__*.rows.txt"),
    "DIV21": ("Qualcomm Incorporated 10-Q for the quarter ended March 28, 2021", "the dividend raised to $0.68 a quarter", "tenq", "10-Q__*.rows.txt"),
    "VNE": ("Qualcomm 8-K of October 4, 2021: the agreement on Veoneer (exhibit 99.1)", "the agreement, no guided number", "eightk", "EX-99.1*.rows.txt")}
P18 = {}
for n, (k, acc, pub, acc_t) in enumerate(NEW18, 79):
    SID[k] = f"QC{n}"
    u = next(x for x in IDX[acc] if isinstance(x, str) and re.match(r"\d{4}-\d\d-\d\dT", x))
    hm = acc_t[11:]
    when = "pre" if hm < "09:30" else "day" if hm < "16:00" else "post"
    assert u[14:16] == acc_t[14:16] and (int(u[11:13]) - int(acc_t[11:13])) % 24 in (4, 5) and pub <= "2021-12-31", (acc, u, acc_t)
    assert acc_t[:10] == pub if when != "post" else acc_t[:10] < pub, acc
    filed = f"accepted {acc_t} ET " + {"pre": "(before the open); public that day", "day": "(during market hours); public before that day's close", "post": f"{AFTER} {pub}"}[when]
    if isinstance(k, int):
        KID[k], TENK[k] = SID[k], (SID[k], acc, "10-K__*.rows.txt", pub, filed)
        K[k] = doc(acc, "tenk", "10-K__*.rows.txt")
        title, sup = f"Qualcomm Incorporated 10-K for fiscal {k}", YRS(k) if k < 2021 else "the fiscal 2021 history vintage (statements 2019-2021; no five-year data), segments"
    elif k in TITLE18:
        title, sup, kind, pat = TITLE18[k]
        P18[k] = doc(acc, kind, pat)
    else:
        day = f"{MONTH[int(acc_t[5:7]) - 1]} {int(acc_t[8:10])}"
        REL[k] = (SID[k], acc, pub, day, acc_t)
        R[k] = doc(acc, "eightk", "EX-99.1*.rows.txt")
        title, sup = f"Qualcomm {k} earnings release (8-K exhibit 99.1)", f"the {k} statement of operations and balance sheet, the business outlook"
    SRC[SID[k]] = dict(published=pub, filed=filed, title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
QUARTERS += NQ18
YEARS18 = (2018, 2019, 2020, 2021)

# ── the revision of fiscal 2017 and 2018 (Note 11 of the 10-Q for Q1 FY19): {period: (as reported, as revised)}, $M and $ a share ──────────────
RP = P18["REV"]
RL = lines(RP)
ri = next(k for k, ln in enumerate(RL) if ln.strip() == "Revised Consolidated Statements of Operations.")
rj = next(k for k in range(ri, ri + 80) if RL[k].strip() == "Revised Consolidated Statements of Comprehensive Income (Loss).")
PERIODS = {"September 30, 2018 | September 24, 2017": ("2018", "2017"), "Three Months Ended September 30, 2018 | Three Months Ended June 24, 2018": ("Q4 FY18", "Q3 FY18"),
           "Three Months Ended March 25, 2018 | Three Months Ended December 24, 2017": ("Q2 FY18", "Q1 FY18"), "Three Months Ended September 24, 2017 | Three Months Ended June 25, 2017": ("Q4 FY17", "Q3 FY17")}
REV, REVROW, _cur = {}, {}, None
WANT = {"Total revenues": "sales_m", "Operating income": "op_income_m", "Operating (loss) income": "op_income_m", "Operating income (loss)": "op_income_m", "Income before income taxes": "pre_m",
        "(Loss) income before income taxes": "pre_m", "Income (loss) before income taxes": "pre_m", "Income tax expense": "tax_m", "Income tax benefit": "tax_m", "Income tax benefit (expense)": "tax_m",
        "Income tax (expense) benefit": "tax_m", "Diluted (loss) earnings per share": "eps", "Diluted earnings (loss) per share": "eps", "Diluted earnings per share": "eps"}
for ln in RL[ri:rj]:
    if ln.strip() in PERIODS:
        _cur = PERIODS[ln.strip()]
    elif _cur and " | " in ln and label(ln) in WANT:
        v = nums(ln)
        assert len(v) == 6 and all(abs(v[a] + v[a + 1] - v[a + 2]) < 0.011 for a in (0, 3)), ln
        for a, p_ in zip((0, 3), _cur):
            REV.setdefault(p_, {})[WANT[label(ln)]] = (v[a], v[a + 2])
            REVROW.setdefault(p_, {})[WANT[label(ln)]] = note(RP, ln)
assert len(REV) == 8 and all(len(x) == 5 for x in REV.values()), REV
REVQ = quote(RP, "we identified an immaterial error related to the recognition of certain royalty revenues of our QTL (Qualcomm Technology Licensing) segment in the quarterly and annual periods in fiscal 2018 and third and "
                 "fourth quarters and annual period in fiscal 2017.")

# ── the 10-Ks: statements, five-year data, shares ───────────────────────────────────────────────────────────────────────────────────────
KEYS["op"] += ("Operating (loss) income",)
KEYS["cost"] = tuple(dict.fromkeys(KEYS["cost"]))
DILK = ("Diluted (loss) earnings per share attributable to Qualcomm", "Diluted earnings (loss) per share attributable to Qualcomm", "Diluted earnings (loss) per share attributable to Qualcomm:",
        "Diluted earnings (loss) per share", "Diluted earnings per share", "Diluted earnings per share attributable to Qualcomm")
for fy in YEARS18:
    path, L = K[fy], lines(K[fy])
    i = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED STATEMENTS OF OPERATIONS" and any(x.strip() == "Costs and expenses:" for x in L[k:k + 12]))
    j = next(k for k in range(i, i + 60) if L[k].startswith("See accompanying notes"))
    out_, rows_ = statement(path, 3, i, j)
    assert re.search(rf"{fy} \| .*{fy - 1} \| .*{fy - 2}", " ".join(L[i:i + 6])), fy
    IS[fy] = {fy - k: out_[k] for k in range(3)}
    IS[fy]["rows"], ISPOS[fy] = rows_, (i, j)
    ed = row(path, DILK, 3, i, j)
    if fy < 2021:
        i5 = next(k for k, ln in enumerate(L) if ln.startswith("Statement of Operations Data:"))
        rv, op = row(path, "Revenues", 5, i5, i5 + 4), row(path, "Operating income", 5, i5, i5 + 4)
        if fy == 2018:
            d5 = next(k for k in range(i5, i5 + 16) if L[k].strip() == "Diluted (loss) earnings per share attributable to Qualcomm:")
            ec = row(path, "Continuing operations", 5, d5, d5 + 2)
        else:
            ec = row(path, DILK, 5, i5, i5 + 8)
        FIVE[fy] = {fy - k: dict(eps=ec[1][k], sales_m=rv[1][k], op_income_m=op[1][k]) for k in range(5)}
        FIVE[fy]["rows"] = [rv[0], op[0], ec[0]]
    else:       # Item 6 is reserved: the three years of the income statement (the ACN FY21 rule)
        assert "Item 6. (Reserved)" in text(path) and "Statement of Operations Data:" not in text(path)
        FIVE[fy] = {fy - k: dict(eps=ed[1][k], sales_m=out_[k]["sales_m"], op_income_m=out_[k]["op_income_m"]) for k in range(3)}
        FIVE[fy]["rows"] = [rows_[0], rows_[-1], ed[0]]
    for k, y in enumerate((fy, fy - 1, fy - 2)):
        assert (IS[fy][y]["sales_m"], IS[fy][y]["op_income_m"], ed[1][k]) == tuple(FIVE[fy][y][x] for x in ("sales_m", "op_income_m", "eps")), (fy, y)
    s = row(path, "Diluted", 3, i, j)
    SHARES[fy] = {fy - k: (s[1][k], s[0]) for k in range(3)}
    assert all(SHARES[fy - 1][y][0] == s[1][fy - y] for y in (fy - 1, fy - 2)), fy
    ch = [y for y in range(max(fy - 4, min(y for y in FIVE[fy] if y != "rows")), fy) if FIVE[fy][y] != FIVE[fy - 1][y]]
    assert ch == ([2017, 2018] if fy == 2019 else []), (fy, ch)       # only the revision, first in the 10-Q of January 30, 2019
for y in (2017, 2018):       # the FY2019 10-K repeats the 10-Q's revised figures
    a, b = REV[str(y)], FIVE[2018][y]
    assert (a["sales_m"][0], a["op_income_m"][0], a["eps"][0]) == (b["sales_m"], b["op_income_m"], b["eps"]) and FIVE[2019][y] == dict(eps=a["eps"][1], sales_m=a["sales_m"][1], op_income_m=a["op_income_m"][1]), y

# ── the one-off tests (per share, after tax, on the items the Q4 release lists for the year with their own figures) ─────────────────────────────
ITEMS18 = {
    2018: [("Tax Act", 6000, -4.03, "$6.0 billion charge, or ($4.03) per share, related to the enactment of the Tax Cuts and Jobs Act (the Tax Legislation) in the United States in the first quarter of fiscal 2018."),
           ("NXP termination fee", 2000, -1.41, "$2.0 billion charge, or ($1.41) per share, related to a termination fee paid to NXP Semiconductors N.V. (NXP) in the fourth quarter of fiscal 2018 resulting from the termination of the "
            "purchase agreement."),
           ("European Commission fine", 1200, -0.76, "$1.2 billion charge, or ($0.76) per share, for the fine imposed by the European Commission (EC) in the first quarter of fiscal 2018."),
           ("restructuring (Cost Plan)", 687, -0.37, "$687 million of restructuring and restructuring-related charges, or ($0.37) per share, related to our Cost Plan that was announced in the second quarter of fiscal 2018."),
           ("Taiwanese settlement (TFTC)", 676, 0.48, "$676 million gain, or $0.48 per share, related to the settlement of the Taiwan Fair Trade Commission (TFTC) investigation in the fourth quarter of fiscal 2018."),
           ("interim licence payments", 600, 0.31, "$600 million of revenues, or $0.31 per share for GAAP and $0.30 per share for Non-GAAP (based on diluted shares of 1,463 million and 1,475 million, respectively), resulting from an "
            "interim agreement with the other licensee in dispute for royalties due after the second quarter of fiscal 2017, while negotiations continue.")],
    2019: [("Apple settlement", 4700, 3.23, "$4.7 billion of revenues, or $3.23 per share, resulting from settlement agreements with Apple and its contract manufacturers in the third quarter of fiscal 2019, which were not allocated to "
            "our segment results."),
           ("deferred tax asset derecognized", 2500, -2.01, "$2.5 billion tax expense, or ($2.01) per share, due to the derecognition of a deferred tax asset in the third quarter of fiscal 2019 as a result of an agreement with the "
            "Internal Revenue Service (IRS) under which we relinquished the federal tax basis step-up in certain distributed intellectual property."),
           ("European Commission fine", 275, -0.22, "$275 million charge, or ($0.22) per share, for the fine imposed by the European Commission (EC) recognized in the third quarter of fiscal 2019 (2019 EC fine)"),
           ("restructuring (Cost Plan)", 213, -0.16, "$213 million of restructuring and restructuring-related charges, or ($0.16) per share, related to our Cost Plan that was announced in the second quarter of fiscal 2018."),
           ("tax elections", 570, 0.47, "$570 million tax benefit, or $0.47 per share, for GAAP and $552 million tax benefit, or"),
           ("interim licence payments (Huawei)", 450, 0.32, "$450 million of revenues, or $0.32 per share, resulting from our second interim agreement with Huawei.")],
    2020: [("Huawei settlement and royalties of two earlier quarters", 1800, 1.37, "Fourth quarter and fiscal 2020 GAAP results included $1.8 billion, or $1.37 per share, resulting from the settlement agreement with Huawei and "
            "royalties for sales made in the March 2020 and June 2020 quarters under the new global patent license agreement with Huawei.")],
    2021: []}
NG = {2018: (3.69, "Diluted earnings per share | $3.69 | $4.28 | (14%)"), 2019: (3.54, "Diluted earnings per share | $3.54 | $3.62 | (2%)"),
      2020: (4.19, "EPS | $4.52 | $3.59 | +26% | $4.19 | $3.54 | +18%"), 2021: (8.54, "EPS | $7.87 | $4.52 | +74% | $8.54 | $4.19 | +104%")}
for fy, it in ITEMS18.items():
    q, e = f"Q4 FY{fy % 100}", FIVE[fy][fy]["eps"]
    without = r2(e - sum(x[2] for x in it))
    d = dict(source=REL[q][0], kept=fy != 2018, items=[dict(item=a, amount_m=float(b), eps=c) for a, b, c, _ in it], eps=e, eps_without=without, eps_non_gaap=NG[fy][0],
             income_m=row(K[fy], ("Net (loss) income", "Net income (loss)", "Net income"), 3, *ISPOS[fy])[1][0], quotes=[quote(R[q], x[3]) for x in it],
             rows=[FIVE[fy]["rows"][2], note(R[q], NG[fy][1])])
    if fy == 2018:
        d["verdict"] = ("excluded: a loss that the listed items more than explain ($5.78 a share net of the two gains), and the company's only figure without them, non-GAAP $3.69, also leaves out share-based compensation, "
                        "amortization of acquired intangibles and the strategic investments (the NKE FY2018 rule: the latest year leaves alone)")
        assert e < 0 < without < NG[fy][0]
    else:
        d["share_pct"] = r1(e / without * 100)
        d["verdict"] = {2019: "kept: reported EPS is less than double the year's EPS without the listed items, taken net as for fiscal 2009 and 2016",
                        2020: "kept: reported EPS is less than double the year's EPS without the listed item",
                        2021: "kept: the Q4 release lists no item of the year with a per-share figure"}[fy]
        assert 50 < d["share_pct"] < 200, (fy, d["share_pct"])
    ONE_OFF[str(fy)] = d
ONE_OFF["2019"]["other_readings"] = [dict(note="without the interim payments of Huawei, which are royalties for the year's own sales", eps_without=r2(3.59 - 3.23 + 2.01 + 0.22 + 0.16 - 0.47), share_pct=r1(3.59 / 2.28 * 100)),
                                     dict(note="the three benefits alone taken out and the charges left in: a loss, which would exclude the year (the net measure governs)", eps_without=r2(3.59 - 3.23 - 0.47 - 0.32)),
                                     dict(note="the three charges alone taken out", eps_without=r2(3.59 + 2.01 + 0.22 + 0.16), share_pct=r1(3.59 / 5.98 * 100))]
ONE_OFF["2017 revised"] = dict(source=SID["REV"], kept=True, eps=REV["2017"]["eps"][1], eps_without=r2(REV["2017"]["eps"][1] + 1.49), share_pct=r1(REV["2017"]["eps"][1] / (REV["2017"]["eps"][1] + 1.49) * 100),
                               verdict="kept: the revision takes $0.01 off the year; the three items of the Q4 FY17 release are unchanged ($1.49 a share)", rows=[REVROW["2017"]["eps"]])
assert ONE_OFF["2017 revised"]["share_pct"] > 50
X18 = lambda e: (f"GAAP diluted EPS {E(e)}, a loss after the charge on the US tax law ($4.03 a share), the NXP termination fee ($1.41), a European fine ($0.76) and restructuring ($0.37), net of a gain on the Taiwanese settlement ($0.48); "
                 "the company's one figure without them, non-GAAP $3.69, also leaves out share-based compensation, amortization of acquired intangibles and its strategic investments (Q4 FY18 release)")

# ── vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN.update({2018: "QCT develops and supplies integrated circuits (also known as chips or chipsets) and system software based on CDMA, OFDMA and other technologies for use in mobile devices, wireless networks, devices used in IoT, "
                   "broadband gateway equipment, consumer electronic devices and automotive telematics and infotainment systems.",
             2019: "QCT develops and supplies integrated circuits and system software based on CDMA, OFDMA and other technologies for use in mobile devices, wireless networks, broadband gateway equipment, consumer electronic "
                   "devices, devices used in IoT and automotive telematics and infotainment systems.",
             2020: "QCT develops and supplies integrated circuits and system software based on 3G/4G/5G and other technologies for use in mobile devices, wireless networks, broadband gateway equipment, consumer electronic devices, "
                   "other devices used in IoT and automotive systems for telematics and infotainment.",
             2021: "QCT develops and supplies integrated circuits and system software based on 3G/4G/5G and other technologies, including RFFE, for use in mobile devices, automotive systems for telematics, connectivity and digital "
                   "cockpit (also known as infotainment) and IoT including wireless networks, broadband gateway equipment, consumer electronic devices and industrial devices."})
COMP.update({y: COMP[2017] for y in YEARS18})
CUST = "Our QCT segment derives a significant portion of its revenues from a small number of customers, and we expect this trend to continue in the foreseeable future."
QCTC.update({2018: CUST, 2019: CUST, 2020: "We derive a significant portion of our revenues from a small number of customers, and particularly from their sale of premium tier devices, and we expect this trend to continue in the foreseeable future.",
             2021: "We derive a significant portion of our revenues from a small number of customers and licensees, and particularly from their sale of premium tier devices, and we expect this trend to continue in the foreseeable future."})
LICQ.update({y: "our QTL segment derives a significant portion of its revenues from a limited number of licensees, which increasingly includes a small number of Chinese OEMs" for y in (2018, 2019)})
IPR4 = {**{y: IPR3[2017] for y in (2018, 2019)}, **{y: "The enforcement and protection of our intellectual property may be expensive, could fail to prevent misappropriation or unauthorized use of our intellectual property" for y in (2020, 2021)}}
MSM.update({2018: "In fiscal 2018, QCT shipped approximately 855 million MSM™ integrated circuits for wireless devices worldwide, compared to approximately 804 million and 842 million in fiscal 2017 and 2016, respectively."})
EXTRA.update({2018: "Revenues in fiscal 2018 were negatively impacted by our continued dispute with Apple and its contract manufacturers, partially offset by $600 million paid under an interim agreement with the other licensee in dispute",
              2019: "In April 2019, we entered into settlement agreements with Apple and its contract manufacturers to dismiss all outstanding litigation between the parties. We also entered into a six-year global patent license agreement "
                    "with Apple, effective as of April 1, 2019, which includes an option for Apple to extend for two additional years, and a multi-year chipset supply agreement with Apple.",
              2020: "In July 2020, we entered into a settlement agreement with Huawei to resolve our prior dispute related to our license agreement that expired on December 31, 2019."})
CYCL = {2019: ("We operate in the highly cyclical semiconductor industry, which is subject to significant downturns that may adversely impact our business.",
               "We expect our business to continue to be subject to cyclical downturns, even when overall economic conditions are relatively stable.", 3),
        2020: ("We operate in the highly cyclical semiconductor industry, which is subject to significant downturns.", "We expect our business to continue to be subject to such cyclical downturns.", 3),
        2021: ("We operate in the highly cyclical semiconductor industry, which is subject to significant downturns.", "We expect our business to continue to be subject to such cyclical downturns.", 4)}
LIST18 = "Our common stock is traded on the NASDAQ Global Select Market (NASDAQ) under the symbol “QCOM.”"
DIVS.update({2018: (0.62, "On October 23, 2018, we announced a cash dividend of $0.62 per share on our common stock, payable on December 20, 2018 to stockholders of record as of the close of business on December 6, 2018."),
             2019: (0.62, "On October 15, 2019, we announced a cash dividend of $0.62 per share on our common stock, payable on December 19, 2019 to stockholders of record as of the close of business on December 5, 2019."),
             2020: (0.65, "On October 14, 2020, we announced a cash dividend of $0.65 per share on our common stock, payable on December 17, 2020 to stockholders of record as of the close of business on December 3, 2020."),
             2021: (0.68, "On October 13, 2021, we announced a cash dividend of $0.68 per share on our common stock, payable on December 16, 2021 to stockholders of record as of the close of business on December 2, 2021.")})
BUY.update({2018: "On July 26, 2018, we announced a stock repurchase program authorizing us to repurchase up to $30 billion of our common stock.",
            2019: "On July 26, 2018, we announced a stock repurchase program authorizing us to repurchase up to $30 billion of our common stock.",
            2020: "On July 26, 2018, we announced a stock repurchase program authorizing us to repurchase up to $30 billion of our common stock.",
            2021: "On October 12, 2021, we announced a new $10.0 billion stock repurchase authorization, which is in addition to the remaining repurchase authority of $0.9 billion under the aforementioned program."})
LINE18 = {2018: LINE14, 2019: LINE14, 2020: "3G, 4G and 5G chipsets for mobile and other connected devices (QCT), patent licences and royalties (QTL), strategic investments (QSI)"}
LINE18[2021] = LINE18[2020]
# the 10-Ks' own words on each theme of taxonomy_eras.json live by the end of 2021: {theme: (word counted, how many times, the reading, quotations)}
ST3 = "enhance mobile broadband services, including ultra-high definition (4K) video streaming"
S4 = "it is named as a use of mobile networks and phones ('{}') and as a kind of protocol"
CLD = "near-instantaneous access to cloud services"
AIC = "our cloud AI inference processing initiative"
CLOUD18 = "cloud providers and other industry participants"
EVQ = "the sale of certain assets related to wireless electric vehicle charging applications"
CRY = "it does not speak of crypto currencies or blockchains"
THEMES18 = {
    2018: dict(CLOUD=("cloud", 2, f"its two sentences with the word list it among the trends that shape competition in communications ('{CL}') and name cloud providers among those it wants to serve ('{CLOUD18}')", [CL, CLOUD18]),
               ECOMMERCE=("e-commerce", 0, "the word does not appear in it", []),
               STREAMING=("streaming", 3, f"it is named as a use of faster mobile networks ('{ST3}') and as a kind of protocol", [ST3])),
    2019: dict(CLOUD=("cloud", 3, f"its three sentences with the word name it as a use of faster mobile networks ('near-instant access to cloud services'), as a trend that shapes competition ('{CL}') and cloud providers among those it "
                                  f"wants to serve ('{CLOUD18}')", ["near-instant access to cloud services", CL, CLOUD18]),
               ECOMMERCE=("e-commerce", 0, "the word does not appear in it", []),
               STREAMING=("streaming", 4, S4.format(ST3), [ST3]),
               EV=("electric vehicle", 1, f"its one sentence with the words is about a gain on '{EVQ}'", [EVQ])),
    2020: dict(CLOUD=("cloud", 9, f"it names the cloud as a use of faster mobile networks ('{CLD}'), cloud providers among its partners, and a small business of its own in a nonreportable segment ('{AIC}')", [CLD, AIC]),
               ECOMMERCE=("e-commerce", 1, "its one sentence with the word names it among the uses of mobile networks ('applications and services used today, including e-commerce, video streaming')",
                          ["applications and services used today, including e-commerce, video streaming"]),
               STREAMING=("streaming", 5, S4.format("ultra-high definition (4K) video streaming and sharing"), ["ultra-high definition (4K) video streaming and sharing"]),
               EV=("electric vehicle", 1, f"its one sentence with the words is about a gain on '{EVQ}'", [EVQ])),
    2021: dict(CLOUD=("cloud", 11, f"it names the cloud as a use of faster mobile networks ('{CLD}'), cloud providers among its partners, and a small business of its own in a nonreportable segment ('{AIC}')", [CLD, AIC]),
               ECOMMERCE=("e-commerce", 2, "its two sentences with the word name it among the uses of mobile networks and phones ('applications and services used today, including e-commerce, video streaming')",
                          ["applications and services used today, including e-commerce, video streaming"]),
               STREAMING=("streaming", 4, S4.format("ultra-high definition (4K) video streaming and sharing"), ["ultra-high definition (4K) video streaming and sharing"]),
               EV=("electric vehicle", 1, f"its one sentence with the words is about a gain on '{EVQ}'", [EVQ]))}
CLIM = {2020: (6, 0, "Climate change concerns and the potential resulting environmental impact may result in new environmental, health and safety laws and regulations", "it speaks of climate change as a source of rules and physical risk to its plants"),
        2021: (13, 1, "We believe that 5G can also help manage and improve the sustainability trajectory of our planet", "it speaks of climate change in its disclosures and as a use of its networks")}
for fy in YEARS18:
    t = text(K[fy]).lower()
    for th, (w, cnt, said, qs) in THEMES18[fy].items():
        assert t.count(w) == cnt, (fy, th, t.count(w))
        for s in qs:
            quote(K[fy], s)
    assert not any(w in t for w in ("fossil", "decarboni", "renewable energy", "energy transition", "crypto", "blockchain", "bitcoin", "combustion", "electric car")), fy
    n_c, n_g = CLIM[fy][:2] if fy in CLIM else (0, 0)
    assert (t.count("climate"), t.count("greenhouse")) == (n_c, n_g), fy
    THEMES18[fy]["ENERGY_TRANSITION"] = ("climate", n_c, f"{CLIM[fy][3]} ('{quote(K[fy], CLIM[fy][2])}'), not of fossil fuels" if fy in CLIM else "it does not speak of climate, fossil fuels or decarbonisation", [])
    if fy >= 2019:
        THEMES18[fy]["CRYPTO"] = ("crypto", 0, CRY, [])
    assert t.count("cyclic") == (CYCL[fy][2] if fy in CYCL else 0), fy
W53B = quote(K[2018], "The fiscal year ended September 30, 2018 included 53 weeks.")
WEEKS.update({2018: 53, 2019: 52, 2020: 52, 2021: 52})
for y in (2019, 2020, 2021):
    quote(K[2021], "The fiscal years ended September 26, 2021, September 27, 2020 and September 29, 2019 included 52 weeks.")


def segments18(fy):
    """Segment revenues of the year and the year before from the 10-K's segment note (one row a segment)."""
    path, L = K[fy], lines(K[fy])
    i = next(k for k, ln in enumerate(L) if ln.startswith("QCT | ") and L[k + 3].startswith("Reconciling items | "))
    rr = [row(path, x, 3, i, i + 6) for x in ("QCT", "QTL", "QSI", "Reconciling items", "Total")]
    c, p = [x[1][0] for x in rr], [x[1][1] for x in rr]
    for y, n in ((fy, c), (fy - 1, p)):
        assert abs(sum(n[:4]) - n[4]) < 1.01 and n[4] == IS[fy][y]["sales_m"], (fy, y, n)
    return [[SEGN[s], round(c[k] / 1000, 4), r1(pct(p[k], c[k]))] for k, s in enumerate(("QCT", "QTL", "QSI"))], c[3], [x[0] for x in rr]


F5 = lambda y, fy: fy if fy == 2021 and y >= 2019 else min(y + 4, fy, 2020 if fy == 2021 else fy)      # the latest filing public that reports the year's EPS and revenue
for fy in YEARS18:
    path, L = K[fy], lines(K[fy])
    qs = [s for s in (OPEN[fy], COMP[fy], QCTC[fy], LICQ.get(fy), IPR4[fy], LIST18, MSM.get(fy), DIVS[fy][1], BUY[fy], EXTRA.get(fy)) if s] + list(CYCL[fy][:2] if fy in CYCL else ())
    for s in qs:
        quote(path, s)
    eps, es, ep, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}
    first = fy - 9
    for y in range(first, fy + 1):
        f5 = F5(y, fy)
        assert f5 == max(f for f in FIVE if f <= fy and y in FIVE[f]), (fy, y, f5)
        if y != 2018:
            eps[str(y)], es[str(y)], ep[str(y)] = FIVE[f5][y]["eps"], KID[f5], TENK[f5][3]
        rev[str(y)], rs[str(y)] = round(FIVE[f5][y]["sales_m"] / 1000, 6), KID[f5]
        fs = min(y + 2, fy)
        sh[str(y)], ss[str(y)] = SHARES[fs][y][0], KID[fs]
    st = IS[fy][fy]
    pre = row(path, ("Income before income taxes",), 3, *ISPOS[fy])
    tax = row(path, "Income tax expense", 3, *ISPOS[fy])
    groups, rec, seg_rows = segments18(fy)
    cfo, capx = row(path, "Net cash provided by operating activities", 3, ISPOS[fy][1]), row(path, "Capital expenditures", 3, ISPOS[fy][1])
    rep = row(path, "Repurchases and retirements of common stock", 3, ISPOS[fy][1])
    bs = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED BALANCE SHEETS" and any(x.startswith("Cash and cash equivalents | ") for x in L[k:k + 10]))
    loan = [row(path, x, 2, bs, bs + 45) for x in ("Short-term debt", "Long-term debt")]
    gp, yy, d = st["sales_m"] - st["cost_m"], Y2(fy), DIVS[fy]
    lic = f"Licensing: '{LICQ[fy]}'; '{IPR4[fy]}'" if fy in LICQ else f"Licensing: '{IPR4[fy]}'"
    cyc = (f"; DURABLE: the 10-K calls the semiconductor industry cyclical, not the company's own business (the AVGO and AMD reading: '{CYCL[fy][0]}' '{CYCL[fy][1]}')" if fy in CYCL else
           "; DURABLE: the 10-K does not call the business cyclical (the word does not appear in it)")
    V.append(dict(
        published=TENK[fy][3], published_note=f"FY{fy} 10-K", sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values()} - {KID[fy]}, key=SNO),
        fy_label=yy, company="QUALCOMM Incorporated", exchange="Nasdaq", fiscal_year="ends on the last Sunday in September", weeks=WEEKS[fy], kind="DURABLE",
        why=(f"'{OPEN[fy]}' Chips: '{COMP[fy]}' '{QCTC[fy]}' {lic}" + (f" '{MSM[fy]}'" if fy in MSM else "") + (f" '{EXTRA[fy]}'" if fy in EXTRA else "") + f" (FY{fy} 10-K)" + cyc),
        business_line=LINE18[fy],
        eps_normalized=eps, eps_sources=es, eps_published=ep, eps_excluded={"2018": X18(FIVE[fy][2018]["eps"] if fy < 2021 else -3.39)}, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
        pe_window_start=f"{first - 1}-10-01", eps_first_excluded={},
        normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ("
                       + (f"the five-year data of the FY{fy} 10-K for {fy - 4}-{fy}" if fy < 2021 else "the statements of the FY2021 10-K for 2019-2021, which has no five-year data, the FY2020 10-K's for 2016-2018")
                       + ", earlier years from the 10-Ks before it); the ten fiscal years to the latest one, FY2018 left out as a year distorted by one-off charges (a loss)"
                       + ("; the FLO TV business is in discontinued operations: the FY2011 10-K takes it out of FY2007-FY2011" if first <= 2011 else "")
                       + "; the gain of FY2014 on the sale of Omnitracs operations ($0.25 a share) is in discontinued operations too"
                       + "; FY2017 holds the KFTC and TFTC fines and the BlackBerry award ($1.49 a share together, the Q4 FY17 release), less than the year's EPS, so it stays (the one-off test)"
                       + (("; FY2017 is as revised for an immaterial error ($1.65 before)"
                           "; FY2019 holds the Apple settlement ($3.23 a share), a tax charge ($2.01) and four smaller items, $1.63 net, less than its EPS without them, so it stays") if fy >= 2019 else "")
                       + ("; FY2020 holds $1.37 a share on the agreements with Huawei, less than half its EPS, so it stays" if fy >= 2020 else "")
                       + "; the company's non-GAAP figures also leave out share-based compensation, which recurs, and its strategic investments segment, so GAAP stands (the AVGO, NVDA and MU rule)"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_m"] / st["sales_m"] * 100), prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_m'])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pre[1][0] / st["sales_m"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income before income taxes {M(pre[1][0])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["sales_m"] * 100), prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["sales_m"], st["sales_m"])),
        tax_rate=round(-tax[1][0] / pre[1][0], 3), tax_note=f"{yy} income tax expense {M(-tax[1][0])} / pre-tax {M(pre[1][0])} (FY{fy} 10-K)" + ("; the charge on the US tax law is in it" if fy == 2018 else ""),
        fcf_b=round((cfo[1][0] + capx[1][0]) / 1000, 3), fcf_label=yy, fcf_note=f"operating cash flow {M(cfo[1][0])} less capital expenditures {M(-capx[1][0])}",
        debt_note=f"short-term debt of {M(loan[0][1][0])} and long-term debt of {M(loan[1][1][0])} (FY{fy} 10-K)", dividend_annual=round(d[0] * 4, 4), dividend_note=f"{D3(d[0])} a quarter: '{d[1]}' (FY{fy} 10-K)",
        groups=groups, groups_basis=f"{yy} segment revenues (FY{fy} 10-K), reconciling items of {M(rec)} left out"
        + {2019: ", most of them the Apple settlement", 2020: ", most of them the Huawei settlement and royalties of two earlier quarters"}.get(fy, ""),
        cash_return_text=f"repurchases ${-rep[1][0] / 1000:.2f}B in {yy}; dividend {D3(d[0])} a quarter as of the {yy} 10-K; '{BUY[fy]}'",
        rows=dict(five_year=FIVE[fy]["rows"], statement=IS[fy]["rows"], shares=SHARES[fy][fy][1], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0], repurchases=rep[0], debt=[x[0] for x in loan]),
        listing_quote=LIST18, theme_readings={th: x[2] for th, x in THEMES18[fy].items()}))
    if fy == 2018:       # the 10-Q of January 30, 2019 revises fiscal 2017 and 2018: a vintage of its own day (a recast 8-K's rule), everything else as in the 10-K
        v, a, b = copy.deepcopy(V[-1]), REV["2018"], REV["2017"]
        s18, gp18 = a["sales_m"][1], a["sales_m"][1] - st["cost_m"]
        v["published"], v["published_note"] = SRC[SID["REV"]]["published"], "FY2018 10-K, fiscal 2017 and 2018 as revised in the 10-Q for Q1 FY19"
        v["sources"] = [SID["REV"]] + v["sources"]
        v["eps_normalized"]["2017"], v["eps_sources"]["2017"], v["eps_published"]["2017"] = b["eps"][1], SID["REV"], v["published"]
        for y, x in (("2017", b), ("2018", a)):
            v["revenue_usd_b"][y], v["revenue_sources"][y] = round(x["sales_m"][1] / 1000, 6), SID["REV"]
        v["eps_excluded"] = {"2018": X18(a["eps"][1]) + "; as revised ($(3.32) before)"}
        n_ = f"(10-Q for Q1 FY19, '{REVQ}')"
        v["normalization"] += f"; FY2017 and FY2018 are as revised in the 10-Q for Q1 FY19: FY2017's EPS $1.64 instead of $1.65 {n_}"
        v.update(prev_fy_op_margin=r2(a["op_income_m"][1] / s18 * 100), prev_fy_op_margin_note=f"FY18 operating income {M(a['op_income_m'][1])} / revenues {M(s18)}, as revised {n_}",
                 prev_fy_pretax_margin=r2(a["pre_m"][1] / s18 * 100), prev_fy_pretax_margin_note=f"FY18 income before income taxes {M(a['pre_m'][1])} / revenues {M(s18)}, as revised (10-Q for Q1 FY19)",
                 prev_fy_gross_margin=r2(gp18 / s18 * 100), prev_fy_sales_growth=r1(pct(b["sales_m"][1], s18)),
                 tax_rate=round(-a["tax_m"][1] / a["pre_m"][1], 3), tax_note=f"FY18 income tax expense {M(-a['tax_m'][1])} / pre-tax {M(a['pre_m'][1])}, as revised (10-Q for Q1 FY19); the charge on the US tax law is in it",
                 groups_basis=v["groups_basis"].replace("(FY2018 10-K)", "(FY2018 10-K, before the revision)"))
        v["rows"]["revision"] = [REVROW[y][k] for y in ("2018",) for k in ("sales_m", "op_income_m", "pre_m", "tax_m", "eps")]
        V.append(v)

# ── quarters ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for q in NQ18:
    path, L, n = R[q], lines(R[q]), int(q[1])
    cols = 2 if n == 1 else 4
    i = max(k for k, ln in enumerate(L) if ln.strip() in HEADS and any(x.startswith("Three Months Ended") for x in L[k:k + 7]) and any(x.startswith("Total costs and expenses | ") for x in L[k:k + 24]))
    s0 = next(k for k in range(i, i + 60) if L[k].startswith("Shares used in per share calculations"))
    j = s0 + 3
    st, rows = statement(path, cols, i, j)
    e = row(path, DILK, cols, i, j)
    s = row(path, "Diluted", cols, s0, j)
    b = max(k for k, ln in enumerate(L) if ln.strip() in ("CONSOLIDATED BALANCE SHEETS", "CONDENSED CONSOLIDATED BALANCE SHEETS"))
    inv, ca = row(path, "Inventories", 2, b, b + 20), row(path, "Cash and cash equivalents", 2, b, b + 14)
    ms = [ln for ln in L[b:b + 24] if ln.startswith("Marketable securities | ")]
    assert len(ms) == (2 if q[-2:] == "18" else 1), q
    m = re.search(r"(December|March|June|September) (\d+), ?(\d{4})", " ".join(L[i:i + 9]))
    D[q] = dict(st=st, rows=rows, eps=e, sh=s, inv=inv, cash=ca, ms=[note(path, x) for x in ms], cash_m=ca[1][0] + sum(nums(x)[0] for x in ms), i=i, j=j,
                end=f"{m.group(3)}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}")
    YEAR_AGO[q] = f"{q[:2]} FY{int(q[-2:]) - 1:02d}"
RECAST18 = {q: [k for k in LINESET if abs(D[q]["st"][1][k] - D[YEAR_AGO[q]]["st"][0][k]) >= 0.5] for q in NQ18}
assert {q: k for q, k in RECAST18.items() if k} == {q: ["sales_m", "op_income_m"] for q in ("Q1 FY19", "Q2 FY19", "Q3 FY19", "Q4 FY19")}, RECAST18       # the revision, nothing else
for q in ("Q1 FY19", "Q2 FY19", "Q3 FY19", "Q4 FY19"):
    a = REV[YEAR_AGO[q]]
    assert (a["sales_m"][0], a["eps"][0]) == (D[YEAR_AGO[q]]["st"][0]["sales_m"], D[YEAR_AGO[q]]["eps"][1][0]) and (a["sales_m"][1], a["op_income_m"][1], a["eps"][1]) == (D[q]["st"][1]["sales_m"], D[q]["st"][1]["op_income_m"], D[q]["eps"][1][1]), q
for q in ("Q3 FY17", "Q4 FY17"):
    assert REV[q]["sales_m"][0] == D[q]["st"][0]["sales_m"], q
for fy in YEARS18:
    assert abs(sum(D[f"Q{n} FY{fy % 100}"]["st"][0]["sales_m"] for n in range(1, 5)) - IS[fy][fy]["sales_m"]) < 2, fy
TAX18 = "$6.0 billion charge, or ($4.03) per share, relating to the enactment of the Tax Cuts and Jobs Act (the Tax Legislation) in the United States (U.S.)"
WORDS.update({
    "Q1 FY18": [TAX18, "$1.2 billion charge, or ($0.76) per share, for the fine imposed by the European Commission (EC), for which we intend to provide a financial guarantee to satisfy the obligation."],
    "Q2 FY18": ["$310 million of charges, or ($0.18) per share, that resulted from restructuring and restructuring-related costs related to our Cost Plan that was announced in January 2018.",
                "We have entered into a definitive agreement, as amended, to acquire NXP Semiconductors N.V. (NXP) for estimated total cash consideration to be paid to NXP’s shareholders of $44 billion."],
    "Q3 FY18": ["$500 million of revenues, or $0.30 per share for GAAP and $0.26 per share for Non-GAAP, resulting from an interim agreement with the other licensee in dispute for royalties due after the second quarter of fiscal 2017, "
                "while negotiations continue.",
                "In the event of the termination of our proposed acquisition of NXP, we intend to implement a stock repurchase program to repurchase up to $30 billion of our outstanding common stock."],
    "Q4 FY18": [ITEMS18[2018][1][3], ITEMS18[2018][4][3]],
    "Q1 FY19": ["$570 million tax benefit, or $0.47 per share, for GAAP and $552 million tax benefit, or $0.45 per share, for Non-GAAP relating to certain tax elections made in the first quarter of fiscal 2019.",
                "We adopted accounting guidance (ASC 606) in the first quarter of fiscal 2019, which requires us to estimate and recognize QTL royalty revenues in the period in which the licensees’ sales occur, resulting in an "
                "acceleration of royalty revenues by one quarter."],
    "Q2 FY19": ["On April 16, 2019, we entered into settlement agreements with Apple and its contract manufacturers to dismiss all outstanding litigation between the parties. We also entered into a six-year global patent license "
                "agreement with Apple, effective as of April 1, 2019"],
    "Q3 FY19": ["$4.7 billion of revenues, or $3.23 per share, resulting from settlement agreements with Apple and its contract manufacturers, and which were not allocated to our segment results.",
                "$2.5 billion tax expense, or ($2.01) per share, due to the write-off of a deferred tax asset as a result of an agreement with the Internal Revenue Service (IRS) under which we will forgo the federal tax basis step-up in "
                "certain distributed intellectual property."],
    "Q4 FY19": ["Prior period results have not been restated and continue to be reported in accordance with the accounting guidance in effect for those periods (ASC 605).",
                "We did not record any revenues in the fourth quarter of fiscal 2019 for royalties due on the sales of Huawei’s products."],
    "Q1 FY20": [],
    "Q2 FY20": ["Our second quarter fiscal 2020 GAAP and Non-GAAP results were negatively impacted by the global coronavirus (COVID-19) pandemic, which caused a reduction in demand of 3G/4G/5G handsets of approximately 21% compared to "
                "our prior expectation and on a year-over-year basis."],
    "Q3 FY20": ["The third quarter of fiscal 2019 GAAP results included $4.7 billion of revenues, or $3.23 per share, resulting from settlement agreements with Apple and its contract manufacturers, which were not allocated to our segment "
                "results.", "Our third quarter fiscal 2020 GAAP and Non-GAAP results do not include revenues from the Huawei settlement or global patent license agreements."],
    "Q4 FY20": [ITEMS18[2020][0][3], "Beginning in fiscal 2021, we will no longer provide MSM chip shipment guidance or actual results."],
    "Q1 FY21": [], "Q2 FY21": [], "Q3 FY21": [],
    "Q4 FY21": ["Fourth quarter and fiscal 2020 GAAP results included $1.8 billion, or $1.37 per share, resulting from the previously disclosed settlement agreement with Huawei and royalties for sales made in the March 2020 and June 2020 "
                "quarters under the new global patent license agreement with Huawei, both of which were signed in July 2020."]})


def segment_text18(q):
    """The quarter's own segment revenues and earnings before taxes: one block a segment to Q4 FY19, both segments in one row after it."""
    path, L = R[q], lines(R[q])
    if QUARTERS.index(q) <= QUARTERS.index("Q4 FY19"):
        i = next(k for k, ln in enumerate(L) if ln.strip() == "QCT")
        z = next(k for k in range(i, i + 12) if L[k].strip() == "QTL")
        rows_ = [next(x for x in L[a:b] if x.startswith(lab)) for a, b, lab in ((i, z, "Revenues | "), (i, z, ("EBT | ", "EBT 1 | ")), (z, z + 8, "Revenues | "), (z, z + 8, ("EBT | ", "EBT 1 | ")))]
        got = tuple(num(note(path, x).split(" | ")[1]) for x in rows_)
        assert D[q]["st"][0]["sales_m"] * 0.45 < got[0] + got[2] < D[q]["st"][0]["sales_m"] and got[0] > 3000 and got[2] > 1000, (q, got)
        return f"segments: chips (QCT) revenue {M(got[0])}, earnings before taxes {M(got[1])}; licensing (QTL) {M(got[2])}, {M(got[3])}", rows_
    i = next(k for k, ln in enumerate(L) if ln.strip() == "QCT | QTL")
    rv, eb = (next(x for x in L[i:i + 6] if x.startswith(lab)) for lab in ("Revenues | ", "EBT | "))
    note(path, rv), note(path, eb)
    c = lambda ln, k: num(ln.split(" | ")[k])
    got = (c(rv, 1), c(eb, 1), c(rv, 4), c(eb, 4))
    assert D[q]["st"][0]["sales_m"] * 0.75 < got[0] + got[2] < D[q]["st"][0]["sales_m"] and got[2] > 1000, (q, got)
    return f"segments: chips (QCT) revenue {M(got[0])}, earnings before taxes {M(got[1])}; licensing (QTL) {M(got[2])}, {M(got[3])}", [rv, eb]


for q in NQ18:
    d, ya, prev_q = D[q], D[YEAR_AGO[q]], QUARTERS[QUARTERS.index(q) - 1]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    c, p0 = d["st"][0], d["st"][1]
    if n == 4:       # the Q4 release's balance sheet prints the prior fiscal year end beside it
        ip, ips, ipr = d["inv"][1][1], sid, d["inv"][0]
        assert ip == ya["inv"][1][0], q
    else:            # the year-ago quarter end from the year-ago release's own balance sheet
        ip, ips, ipr = ya["inv"][1][0], REL[YEAR_AGO[q]][0], note(R[YEAR_AGO[q]], ya["inv"][0])
    if q == "Q1 FY19":      # the quarter before it as revised that evening (the release's own '(16%)' is measured on it)
        prev_m, prev_src = REV["Q4 FY18"]["sales_m"][1], {"source": SID["REV"], "row": REVROW["Q4 FY18"]["sales_m"]}
    else:
        prev_m, prev_src = D[prev_q]["st"][0]["sales_m"], {"source": REL[prev_q][0], "row": note(R[prev_q], D[prev_q]["rows"][0])}
    raw = dict(sales_m=c["sales_m"], sales_prior_m=p0["sales_m"], sales_prev_q_m=prev_m,
               gross_profit_m=c["sales_m"] - c["cost_m"], gross_profit_prior_m=p0["sales_m"] - p0["cost_m"], opex_m=c["rd_m"] + c["sga_m"],
               opex_prior_m=p0["rd_m"] + p0["sga_m"], op_income_m=c["op_income_m"], op_income_prior_m=p0["op_income_m"],
               inventory_m=d["inv"][1][0], inventory_prior_m=ip)
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    sg, ox, ig = pct(raw["sales_prior_m"], raw["sales_m"]), pct(raw["opex_prior_m"], raw["opex_m"]), pct(raw["inventory_prior_m"], raw["inventory_m"])
    segt, segr = segment_text18(q)
    w = " ".join(f"'{quote(R[q], x)}'" for x in WORDS[q])
    oth = c["other_m"]
    weeks = {"Q4 FY18": "; the quarter has 14 weeks (the fiscal year 53)", "Q4 FY19": "; the year-ago quarter had 14 weeks"}.get(q, "")
    rec = "; the year-ago quarter as revised for an immaterial error" if RECAST18[q] else ""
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
        sales_note=f"revenues {M(raw['sales_m'])} vs {M(raw['sales_prior_m'])} a year earlier, {M(prev_m)} the quarter before{rec}{weeks}; {segt}",
        inventory_note=f"inventories {M(raw['inventory_m'])} ({d['end']}) vs {M(ip)} a year earlier",
        eps_note=f"GAAP diluted EPS {E(d['eps'][1][0])} vs {E(d['eps'][1][1])}"
                 + (f"; operating income is after {M(oth)} of other operating expenses, as published" if oth > 1 else f"; operating income includes {M(-oth)} of other operating income, as published" if oth < -1 else ""),
        shares_note=f"diluted shares {d['sh'][1][0]:,.0f}M", note=f"{w} ({q} release)" if w else "",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
    if RECAST18[q]:
        PRINTS[-1]["prior_recast"] = {k: [ya["st"][0][k], p0[k]] for k in RECAST18[q]}       # [first printed, this release's year-ago column]
assert [p["period_end"] for p in PRINTS[-16:]] == ["2017-12-24", "2018-03-25", "2018-06-24", "2018-09-30", "2018-12-30", "2019-03-31", "2019-06-30", "2019-09-29", "2019-12-29", "2020-03-29", "2020-06-28",
                                                   "2020-09-27", "2020-12-27", "2021-03-28", "2021-06-27", "2021-09-26"]
for fy in YEARS18:         # the Q4 prints' full years: the 10-K of the same evening carries them too
    q = f"Q4 FY{fy % 100}"
    path, d, yy = R[q], D[q], Y2(fy)
    c, c0 = d["st"][2], d["st"][3]
    pre = row(path, ("(Loss) income before income taxes", "Income (loss) before income taxes", "Income before income taxes"), 4, d["i"], d["j"])
    tax = row(path, ("Income tax expense", "Income tax benefit (expense)", "Income tax (expense) benefit"), 4, d["i"], d["j"])
    eps, shy, v = d["eps"][1][2], d["sh"][1][2], next(v for v in V if v["fy_label"] == yy)
    assert (eps == v["eps_normalized"][str(fy)] if fy != 2018 else eps == FIVE[2018][2018]["eps"]) and shy == v["diluted_shares_m"][str(fy)] and c["sales_m"] == IS[fy][fy]["sales_m"] and TENK[fy][3] == REL[q][2], q
    fa = dict(fy=fy, fy_label=yy, eps_normalized=eps if fy != 2018 else None, revenue_usd_b=round(c["sales_m"] / 1000, 6), diluted_shares_m=shy,
              normalization_note=f"{yy} GAAP diluted EPS {E(eps)} from the {q} release" + (", left out as a year distorted by one-off charges" if fy == 2018 else ""),
              op_margin=r2(c["op_income_m"] / c["sales_m"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_m'])} / revenues {M(c['sales_m'])} ({q} release)",
              pretax_margin=r2(pre[1][2] / c["sales_m"] * 100), pretax_margin_note=f"{yy} income before income taxes {M(pre[1][2])} / revenues {M(c['sales_m'])} ({q} release)",
              gross_margin=r2((c["sales_m"] - c["cost_m"]) / c["sales_m"] * 100), sales_growth=r1(pct(c0["sales_m"], c["sales_m"])),
              tax_rate=round(-tax[1][2] / pre[1][2], 3), tax_note=f"{yy} income tax expense {M(-tax[1][2])} / pre-tax {M(pre[1][2])}", rows=[pre[0], tax[0]])
    if fy == 2018:
        fa["excluded_note"] = X18(eps)
    assert (fa["op_margin"], fa["pretax_margin"], fa["tax_rate"]) == (v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["tax_rate"]), q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = fa

# ── guides: the next quarter's revenue ($B) and GAAP EPS; no yearly range ────────────────────────────────────────────────────────────────────────
GT18 = {
    "Q1 FY18": ((4.8, 5.6), (0.41, 0.51)), "Q2 FY18": ((4.8, 5.6), (0.35, 0.50)), "Q3 FY18": ((5.1, 5.9), (0.58, 0.68)), "Q4 FY18": ((4.5, 5.3), (0.78, 0.88)),
    "Q1 FY19": ((4.4, 5.2), (0.40, 0.50)), "Q2 FY19": ((9.2, 10.2), (3.57, 3.77)), "Q3 FY19": ((4.3, 5.1), (0.38, 0.48)), "Q4 FY19": ((4.4, 5.2), (0.51, 0.61)),
    "Q1 FY20": ((4.9, 5.7), (0.50, 0.65)), "Q2 FY20": ((4.4, 5.2), (0.29, 0.49)), "Q3 FY20": ((7.3, 8.1), (2.12, 2.32)), "Q4 FY20": ((7.8, 8.6), (1.67, 1.87)),
    "Q1 FY21": ((7.2, 8.0), (1.17, 1.37)), "Q2 FY21": ((7.1, 7.9), (1.24, 1.44)), "Q3 FY21": ((8.4, 9.2), (1.78, 1.98)), "Q4 FY21": ((10.0, 10.8), (2.53, 2.73))}
EPSG18 = EPSG14 + ("GAAP diluted earnings (loss) per share (EPS)", "GAAP diluted EPS")
GNOTE18 = {
    "Q1 FY18": "Our financial guidance for the second quarter of fiscal 2018 excludes QTL revenues for royalties due on the sale of Apple’s products by Apple’s contract manufacturers, as well as the sale of products by the other "
               "licensee in dispute as we expect the actions taken by these licensees will continue until the respective disputes are resolved.",
    "Q2 FY18": "Our financial guidance for the third quarter of fiscal 2018 excludes QTL revenues for royalties due on sales of Apple products by Apple’s contract manufacturers, as well as sales of products by the other licensee in "
               "dispute, as we expect the actions taken by these licensees will continue until the respective disputes are resolved.",
    "Q3 FY18": "Our financial guidance for the fourth quarter of fiscal 2018 excludes QTL revenues for royalties due on sales of Apple products by Apple’s contract manufacturers, as we expect the actions taken by these companies will "
               "continue until the respective disputes are resolved. Our financial guidance for the fourth quarter of fiscal 2018 includes $100 million of QTL revenues from the other licensee expected to be collected under the interim agreement.",
    "Q4 FY18": "As a result of the Tax Legislation, we made certain tax elections in the first quarter of fiscal 2019, which will result in an estimated income tax benefit of $525 million to $575 million, which is included in our first "
               "quarter of fiscal 2019 guidance for GAAP and Non-GAAP diluted EPS.",
    "Q1 FY19": "Our financial guidance for the second quarter of fiscal 2019 excludes QTL revenues for royalties due on sales of Apple and other products by Apple’s contract manufacturers, as we expect the actions taken by these "
               "companies will continue until the respective disputes are resolved.",
    "Q2 FY19": "our financial guidance for the third quarter of fiscal 2019 includes estimated revenues of $4.5 billion to $4.7 billion resulting from the settlement (which will be excluded from our Non-GAAP results), consisting of a "
               "payment from Apple and the release of our obligations to pay or refund Apple and the contract manufacturers certain customer-related liabilities.",
    "Q1 FY20": "Our guidance for the second quarter of fiscal 2020 includes an estimate of the potential impact of the recent outbreak of a coronavirus; however, the actual impact may differ materially.",
    "Q2 FY20": "our guidance for the third quarter of fiscal 2020 is based on a planning assumption that there will be an approximate 30% reduction in handset shipments relative to our prior expectations",
    "Q3 FY20": "Estimated revenues of approximately $1.8 billion related to amounts due from Huawei under the settlement agreement (which are incremental to amounts previously paid under two interim agreements) and estimated amounts due "
               "for the March 2020 and June 2020 quarters under the new global patent license agreement. This amount will be excluded from our Non-GAAP results."}
for q in NQ18:
    path, L = R[q], lines(R[q])
    n, fy0 = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    nn, fy = n % 4 + 1, fy0 + (1 if n == 4 else 0)
    nq = f"Q{nn} FY{fy % 100:02d}"
    rq, nx = GT18[q]
    a = next(k for k, ln in enumerate(L) if f"Current Guidance {nq} Estimates" in ln)
    e_ = next(k for k in range(a, a + 40) if L[k].startswith(("(1)", "Sums may not equal")))
    assert not any("FISCAL YEAR" in x for x in L[a:e_]), q
    hq = note(path, L[a].strip())
    rr, sub = grow(path, ("Revenues", "GAAP Revenues"), a, e_, rq), grow(path, EPSG18, a, e_, nx)
    extra = [note(path, x) for x in L[a:e_] if x.startswith(("Less revenues attributable to other items", "Non-GAAP Revenues | "))]
    assert len(extra) == (2 if q in ("Q2 FY19", "Q3 FY20") else 0), (q, extra)
    lv, ya = [round(x * 1000, 3) for x in rq], f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}"
    if ya in REV and pub >= "2019-01-31":      # the year-ago quarter as revised (the release's own growth rates are measured on it)
        prior, psrc, prow = REV[ya]["sales_m"][1], SID["REV"], REVROW[ya]["sales_m"]
    else:
        prior, psrc, prow = D[ya]["st"][0]["sales_m"], REL[ya][0], note(R[ya], D[ya]["rows"][0])
    msm = next((note(path, x) for x in L[a:e_] if x.startswith("MSM chip shipments | ")), None)
    assert (msm is None) == (QUARTERS.index(q) >= QUARTERS.index("Q4 FY20")), q
    g = dict(fy=fy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=lv, prior_label=ya, prior_sales_m=prior, prior_source=psrc, prior_row=prow,
             yoy_pct=[r1((x / prior - 1) * 100) for x in lv], quote=f"{hq}, GAAP: {rr}", display=f"{hq}, GAAP: " + "; ".join([sub] + extra + ([msm] if msm else [])))
    gyoy = next((x for x in L[a:e_] if x.startswith("Year-over-year change | ")), None)
    assert (gyoy is None) == (fy0 >= 2020), q      # the last releases of the range print no growth range
    if gyoy:
        g["growth_quote"] = note(path, gyoy)
        st_ = [int(x) for x in re.findall(r"\d+", gyoy)]
        assert st_ and all(min(abs(abs(x) - y) for x in g["yoy_pct"]) <= 0.65 for y in st_), (q, g["yoy_pct"], gyoy)
    if q in GNOTE18:
        g["note"] = f"'{quote(path, GNOTE18[q])}'"
    GUIDES.append(g)
GUIDES.sort(key=lambda g: g["published"])

# ── dividends ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, pth, r, s, nm in (("Q2 FY18", R["Q2 FY18"], 0.62, "On April 17, 2018, we announced a cash dividend of $0.62 per share payable on June 20, 2018 to stockholders of record as of the close of business on May 30, 2018, which represents a 9 "
                          "percent increase over our prior quarterly dividend.", "Q2 FY18 release"),
                         ("DIV20", P18["DIV20"], 0.65, "On March 10, 2020, we announced a 5% increase in our quarterly dividend per share of common stock from $0.62 to $0.65, which is effective for dividends payable after March 26, 2020.",
                          "10-Q for Q2 FY20"),
                         ("DIV21", P18["DIV21"], 0.68, "On March 10, 2021, we announced a 5% increase in our quarterly dividend per share of common stock from $0.65 to $0.68, which is effective for dividends payable after March 25, 2021.",
                          "10-Q for Q2 FY21")):
    DIVIDENDS.append(dict(published=SRC[SID[k]]["published"], source=SID[k], quarterly=r, note=f"{D3(r)} a quarter: '{quote(pth, s)}' ({nm})"))

# ── prices: these 10-Ks print no price table and no closing price; the average prices paid for repurchases stand in ───────────────────────────────
AVG = []
for fy, rowsa in ((2019, (("July 1, 2019 to July 28, 2019", "2019-07-01", "2019-07-28"), ("July 29, 2019 to August 25, 2019", "2019-07-29", "2019-08-25"))),
                  (2021, (("July 26, 2021 to August 22, 2021", "2021-07-26", "2021-08-22"), ("August 23, 2021 to September 26, 2021", "2021-08-23", "2021-09-26")))):
    for lab, a, b in rowsa:
        ln = next(x for x in lines(K[fy]) if x.startswith(lab + " | "))
        AVG.append(dict(source=KID[fy], start=a, end=b, average_price=nums(ln)[1], quote=note(K[fy], ln)))
facts["repurchase_prices"] = AVG

# ── filings that change no fact ─────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, s in (("NXP2", "GAAP diluted EPS | $4.47 - $5.22"), ("NXP2", "Fiscal 2019 estimated EPS and EPS accretion assume close of the pending NXP acquisition."), ("ORDER", "BROADCOM LIMITED"),
             ("NXPEND", "announced the termination of the acquisition of NXP Semiconductors N.V."), ("APPLE", "a six-year license agreement, effective as of April 1, 2019"), ("NUVIA", "NuVia"), ("VNE", "Veoneer")):
    quote(P18[k], s)
ADD18 = {"NXP2": "the raised offer for NXP; its estimate of fiscal 2019 GAAP EPS ($4.47-5.22, non-GAAP $6.75-7.50) assumes that the acquisition closes: a condition, and a year "
                 "after the current one, so no guide in force",
         "ORDER": "the President's order that prohibits Broadcom's takeover gives no guided number and changes no name, symbol or share count; nor do the 8-Ks of March 5 and 6 and the morning of March 12, 2018 on the review",
         "NXPEND": "the termination of the NXP acquisition ($2 billion fee) and the $30 billion repurchase program give no guided number; the condition of the February estimate for fiscal "
                   "2019 is gone with the acquisition, before that year is the current one; the models quote both from the Q4 FY18 release and 10-K on",
         "APPLE": "the agreements with Apple give no range: a slide in the filing expects incremental EPS of about $2.00 'as product shipments ramp', with no year",
         "NUVIA": "the agreement to acquire NuVia ($1.4 billion) gives no guided number", "VNE": "the agreement on Veoneer gives no guided number"}
facts["adds_nothing"] += [dict(source=SID[k], published=SRC[SID[k]]["published"], note=v) for k, v in ADD18.items()]
facts["sources"] = dict(sorted(SRC.items(), key=lambda kv: SNO(kv[0])))

# every earlier fact is unchanged: the lists start with the old entries, the dictionaries hold them
for k in ("history_vintages", "prints", "guides", "dividends", "adds_nothing"):
    assert json.loads(json.dumps(facts[k]))[:len(BASE[k])] == BASE[k], k
for k in ("sources", "one_off_tests"):
    assert all(json.loads(json.dumps(facts[k][x])) == y for x, y in BASE[k].items()), k
assert all(json.loads(json.dumps(facts[k])) == BASE[k] for k in ("splits", "company_names", "distributions", "events", "fiscal_calendar", "price_basis", "printed_prices", "rule_t"))

out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_qcom_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        ok = fh.read() == out
    print("fact sheet matches" if ok else "fact sheet DIFFERS")
    sys.exit(0 if ok else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(DIVIDENDS)} dividends; new checklist {sum(map(len, CHECKLIST.values()))} strings")
print("year-ago columns recast:", {q: k for q, k in RECAST18.items() if k})
for y in ("2017 revised", "2018", "2019", "2020", "2021"):
    print(y, {k: ONE_OFF[y].get(k) for k in ("eps", "eps_without", "share_pct")}, [(x["eps_without"], x.get("share_pct")) for x in ONE_OFF[y].get("other_readings", [])])
for g in GUIDES[len(BASE["guides"]):]:
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"), g.get("growth_quote"))
