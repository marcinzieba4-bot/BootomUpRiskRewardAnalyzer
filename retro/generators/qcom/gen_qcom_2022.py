#!/usr/bin/env python3
"""
Extend retro/facts/QCOM.json (Qualcomm Incorporated, CIK 804328) with 2022-2026, every 2008-2021 fact unchanged (retro/README.md, "QCOM 2022-2026").

    python3 retro/tools/edgar.py index 804328 DIR               # and the downloads of the four earlier generators, which this file reads too
    python3 retro/tools/edgar.py fetch 804328 DIR --from 2022-01-01 --to 2026-12-24 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/qcom/gen_qcom_2022.py DIR       # writes retro/facts/QCOM.json and DIR/checklist_qcom_2022.json (--check compares)
    python3 -I retro/tools/verbatim.py DIR/checklist_qcom_2022.json

gen_qcom_2018.py is run first (and the three before it inside it), up to the point where it would write, so every earlier fact is read from the
filings again; their text must have BASE_SHA, the hash of the sheet the 2018-2021 range was built on. Every raw figure is read from its own row by
label, every rate and margin is computed, every quotation is asserted in its own filing. Asserted too: operating income from its lines; every year
printed twice is the same in each 10-K (no recast in the range); each Q4 release's full year against the 10-K of the same evening; each year-ago
column against the release that first printed it (none differs); the four quarters of each year against the year; continuing and discontinued
operations against the EPS on net income; the segments against the total; acceptance times against EDGAR's index.

This is the last range (to 2026-12-18). To extend: write the next generator the same way, with this one's sheet as its base.
"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "gen_qcom_2018.py"), encoding="utf-8") as _fh:
    _src4 = _fh.read()
exec(compile(_src4[:_src4.index("\nout = json.dumps(facts")], "gen_qcom_2018.py", "exec"))
BASE_SHA = "41094ed8ef106460b5b3cf8edf01e8d4b176bd5bd6647d16e390bbc0c73fa836"
BASE = json.loads(json.dumps(facts))
assert hashlib.sha256((json.dumps(facts, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest() == BASE_SHA, "a 2008-2021 fact differs"
CHECKLIST.clear()

# ── sources ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
C_ = "0000804328-"
NEW22 = [  # (key, accession, published, acceptance in ET)
    ("Q1 FY22", B_ + "22-000011", "2022-02-03", "2022-02-02 16:03"), ("Q2 FY22", B_ + "22-000025", "2022-04-28", "2022-04-27 16:02"),
    ("DIV22", B_ + "22-000026", "2022-04-28", "2022-04-27 16:04"), ("Q3 FY22", B_ + "22-000039", "2022-07-28", "2022-07-27 16:02"),
    ("Q4 FY22", C_ + "22-000020", "2022-11-03", "2022-11-02 16:01"), (2022, C_ + "22-000021", "2022-11-03", "2022-11-02 16:04"),
    ("Q1 FY23", C_ + "23-000005", "2023-02-03", "2023-02-02 16:03"), ("Q2 FY23", C_ + "23-000022", "2023-05-04", "2023-05-03 16:04"),
    ("DIV23", C_ + "23-000023", "2023-05-04", "2023-05-03 16:06"), ("Q3 FY23", C_ + "23-000042", "2023-08-03", "2023-08-02 16:01"),
    ("Q4 FY23", C_ + "23-000054", "2023-11-02", "2023-11-01 16:09"), (2023, C_ + "23-000055", "2023-11-02", "2023-11-01 16:10"),
    ("Q1 FY24", C_ + "24-000015", "2024-02-01", "2024-01-31 16:01"), ("Q2 FY24", C_ + "24-000038", "2024-05-02", "2024-05-01 16:05"),
    ("DIV24", C_ + "24-000039", "2024-05-02", "2024-05-01 16:06"), ("HUAWEI", C_ + "24-000042", "2024-05-09", "2024-05-09 07:35"),
    ("Q3 FY24", C_ + "24-000055", "2024-08-01", "2024-07-31 16:01"), ("Q4 FY24", C_ + "24-000074", "2024-11-07", "2024-11-06 16:07"),
    (2024, C_ + "24-000075", "2024-11-07", "2024-11-06 16:09"), ("Q1 FY25", C_ + "25-000010", "2025-02-06", "2025-02-05 16:04"),
    ("Q2 FY25", C_ + "25-000029", "2025-05-01", "2025-04-30 16:04"), ("DIV25", C_ + "25-000031", "2025-05-01", "2025-04-30 16:05"),
    ("ALPHA", "0001104659-25-057814", "2025-06-10", "2025-06-09 16:05"), ("Q3 FY25", C_ + "25-000044", "2025-07-31", "2025-07-30 16:01"),
    ("Q4 FY25", C_ + "25-000084", "2025-11-06", "2025-11-05 16:01"), (2025, C_ + "25-000085", "2025-11-06", "2025-11-05 16:02"),
    ("Q1 FY26", C_ + "26-000016", "2026-02-05", "2026-02-04 16:00"), ("Q2 FY26", C_ + "26-000060", "2026-04-30", "2026-04-29 16:02"),
    ("DIV26", C_ + "26-000061", "2026-04-30", "2026-04-29 16:03"), ("MODULAR", "0001104659-26-077071", "2026-06-24", "2026-06-24 08:10"),
    ("Q3 FY26", C_ + "26-000085", "2026-07-30", "2026-07-29 16:01"), ("AMAZON", "0001104659-26-105718", "2026-09-08", "2026-09-08 09:00"),
    ("Q4 FY26", C_ + "26-000127", "2026-11-05", "2026-11-04 16:03"), (2026, C_ + "26-000128", "2026-11-05", "2026-11-04 16:04")]
NQ22 = [k for k, *_ in NEW22 if re.match(r"Q\d FY", str(k))]
YEARS22 = (2022, 2023, 2024, 2025, 2026)
assert len(NQ22) == 20
QTRE = {"DIV22": ("March 27, 2022", "$0.75"), "DIV23": ("March 26, 2023", "$0.80"), "DIV24": ("March 24, 2024", "$0.85"), "DIV25": ("March 30, 2025", "$0.89"), "DIV26": ("March 29, 2026", "$0.92")}
TITLE22 = {k: (f"Qualcomm Incorporated 10-Q for the quarter ended {a}", f"the dividend raised to {b} a quarter", "tenq", "10-Q__*.rows.txt") for k, (a, b) in QTRE.items()}
TITLE22.update({
    "HUAWEI": ("Qualcomm 8-K of May 9, 2024: the export license for Huawei revoked", "the revocation; the guidance for the quarter unchanged", "eightk", "8-K__*.rows.txt"),
    "ALPHA": ("Qualcomm 8-K of June 9, 2025: the agreement to acquire Alphawave", "the agreement, no guided number", "eightk", "8-K__*.rows.txt"),
    "MODULAR": ("Qualcomm 8-K of June 24, 2026: the agreement to acquire Modular", "the agreement and up to 19.2 million shares, no guided number", "eightk", "8-K__*.rows.txt"),
    "AMAZON": ("Qualcomm 8-K of September 8, 2026: a warrant issued to an affiliate of Amazon", "the warrant on up to 25 million shares, no guided number", "eightk", "8-K__*.rows.txt")})
P22 = {}
for n, (k, acc, pub, acc_t) in enumerate(NEW22, SNO(max(SRC, key=SNO)) + 1):
    SID[k] = f"QC{n}"
    u = next(x for x in IDX[acc] if isinstance(x, str) and re.match(r"\d{4}-\d\d-\d\dT", x))
    hm = acc_t[11:]
    when = "pre" if hm < "09:30" else "day" if hm < "16:00" else "post"
    assert u[14:16] == acc_t[14:16] and (int(u[11:13]) - int(acc_t[11:13])) % 24 in (4, 5) and pub <= "2026-12-18", (acc, u, acc_t)
    assert acc_t[:10] == pub if when != "post" else acc_t[:10] < pub, acc
    filed = f"accepted {acc_t} ET " + {"pre": "(before the open); public that day", "day": "(during market hours); public before that day's close", "post": f"{AFTER} {pub}"}[when]
    if isinstance(k, int):
        KID[k], TENK[k] = SID[k], (SID[k], acc, "10-K__*.rows.txt", pub, filed)
        K[k] = doc(acc, "tenk", "10-K__*.rows.txt")
        title, sup = f"Qualcomm Incorporated 10-K for fiscal {k}", f"the fiscal {k} history vintage (statements {k - 2}-{k}; no five-year data), segments"
    elif k in TITLE22:
        title, sup, kind, pat = TITLE22[k]
        P22[k] = doc(acc, kind, pat)
    else:
        day = f"{MONTH[int(acc_t[5:7]) - 1]} {int(acc_t[8:10])}"
        REL[k] = (SID[k], acc, pub, day, acc_t)
        R[k] = doc(acc, "eightk", "EX-99.1*.rows.txt")
        title, sup = f"Qualcomm {k} earnings release (8-K exhibit 99.1)", f"the {k} statement of operations and balance sheet, the business outlook"
    SRC[SID[k]] = dict(published=pub, filed=filed, title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=sup)
QUARTERS += NQ22

# ── the 10-Ks: three statement years each ───────────────────────────────────────────────────────────────────────────────────────────────
PRE22 = ("Income from continuing operations before income taxes", "Income before income taxes")
TAX22 = ("Income tax expense", "Income tax benefit (expense)", "Income tax (expense) benefit")


def cont_eps(path, cols, i, j):
    """Diluted EPS from continuing operations: its own row under the 'Diluted ... per share:' heading, else the one diluted row (no discontinued
    operations printed). Continuing plus discontinued operations is the EPS on net income."""
    L = lines(path)
    h = next((k for k in range(i, j) if re.fullmatch(r"Diluted (\(loss\) )?earnings( \(loss\))? per share:", L[k].strip())), None)
    if h is None:
        r = row(path, ("Diluted earnings per share", "Diluted earnings (loss) per share"), cols, i, j)
        return r, r, None
    c, d = row(path, "Continuing operations", cols, h, h + 4), row(path, "Discontinued operations", cols, h, h + 4)
    n_ = row(path, "Net income", cols, h, h + 4)
    assert all(abs(a + b - e) < 0.011 for a, b, e in zip(c[1], d[1], n_[1])), (path, c, d, n_)
    return c, n_, d


NETEPS, DISCEPS = {}, {}
for fy in YEARS22:
    path, L = K[fy], lines(K[fy])
    i = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED STATEMENTS OF OPERATIONS" and any(x.strip() == "Costs and expenses:" for x in L[k:k + 12]))
    j = next(k for k in range(i, i + 60) if L[k].startswith("See accompanying notes"))
    out_, rows_ = statement(path, 3, i, j)
    assert re.search(rf"{fy} \| .*{fy - 1} \| .*{fy - 2}", " ".join(L[i:i + 6])), fy
    IS[fy] = {fy - k: out_[k] for k in range(3)}
    IS[fy]["rows"], ISPOS[fy] = rows_, (i, j)
    ed, en, dd = cont_eps(path, 3, i, j)
    assert "(Reserved)" in text(path) and "Statement of Operations Data:" not in text(path)
    FIVE[fy] = {fy - k: dict(eps=ed[1][k], sales_m=out_[k]["sales_m"], op_income_m=out_[k]["op_income_m"]) for k in range(3)}
    FIVE[fy]["rows"] = [rows_[0], rows_[-1], ed[0]]
    NETEPS[fy], DISCEPS[fy] = en[1][0], dd[1][0] if dd else 0.0
    s = row(path, "Diluted", 3, i, j)
    SHARES[fy] = {fy - k: (s[1][k], s[0]) for k in range(3)}
    assert all(SHARES[fy - 1][y][0] == s[1][fy - y] for y in (fy - 1, fy - 2)), fy
    assert all(FIVE[fy][y] == FIVE[fy - 1][y] for y in (fy - 1, fy - 2)), (fy, "a year is recast")

# ── the one-off tests (per share, after tax, on the items the Q4 release lists for the year with their own figures) ─────────────────────────────
VAQ25 = ("this new tax legislation resulted in a non-cash $5.7 billion charge, or $5.29 per share, in the fourth quarter of fiscal 2025 to establish a valuation allowance against our U.S. federal deferred tax assets, as we now expect "
         "to be subject to the U.S. corporate alternative minimum tax beginning in fiscal 2026.")
VAQ26 = ("Fiscal 2026 GAAP results included a $5.7 billion income tax benefit, or $5.32 per share, resulting from the release of a valuation allowance that was established in the fourth quarter of fiscal 2025.")
ITEMS22 = {
    2022: [("European Commission fine reversed", 1100, 0.97, "Fiscal 2022 GAAP results included a $1.1 billion benefit, or $0.97 per share, resulting from the reversal of the accrued fine imposed on us by the European Commission (EC) in fiscal 2018 "
            "(2018 EC fine) and the associated accrued interest.")],
    2023: [("restructuring", 723, -0.53, "Fourth quarter and fiscal 2023 GAAP results included $427 million and $723 million, or $0.30 and $0.53 per share, respectively, of restructuring and restructuring-related charges.")],
    2024: [],
    2025: [("valuation allowance on U.S. federal deferred tax assets", 5700, -5.29, VAQ25)],
    2026: [("release of the valuation allowance", 5700, 5.32, VAQ26)]}
NG22 = {2022: (12.53, "EPS | $11.37 | $7.87 | +44% | $12.53 | $8.54 | +47%"), 2023: (8.43, "EPS | $6.42 | $11.37 | (44%) | $8.43 | $12.53 | (33%)"), 2024: (10.22, "EPS | $8.97 | $6.42 | +40% | $10.22 | $8.43 | +21%"),
        2025: (12.03, "EPS | $5.01 | $8.97 | (44%) | $12.03 | $10.22 | +18%"), 2026: (10.54, "EPS | $12.70 | $5.01 | +153% | $10.54 | $12.03 | (12%)")}
for fy, it in ITEMS22.items():
    q, e = f"Q4 FY{fy % 100}", FIVE[fy][fy]["eps"]
    without = r2(e - sum(x[2] for x in it))
    d = dict(source=REL[q][0], kept=fy != 2025, items=[dict(item=a, amount_m=float(b), eps=c) for a, b, c, _ in it], eps=e, eps_without=without, eps_non_gaap=NG22[fy][0], share_pct=r1(e / without * 100),
             income_m=row(K[fy], "Net income", 3, *ISPOS[fy])[1][0], quotes=[quote(R[q], x[3]) for x in it], rows=[FIVE[fy]["rows"][2], note(R[q], NG22[fy][1])])
    d["verdict"] = {2022: "kept: reported EPS is less than double the year's EPS without the listed benefit", 2023: "kept: reported EPS is more than half the year's EPS without the listed charge",
                    2024: "kept: the Q4 release lists no item of the year with a per-share figure",
                    2025: "excluded: the listed charge ($5.7 billion) is larger than the year's net income, so reported EPS is under half the year's EPS without it (the AAPL FY2002 test), and the company's only figure without it, non-GAAP "
                          "$12.03, also leaves out share-based compensation, acquisition-related charges and the strategic investments (the NKE FY2018 rule: the latest year leaves alone)",
                    2026: "kept: reported EPS is less than double the year's EPS without the listed benefit (the mirror test)"}[fy]
    assert (50 < d["share_pct"] < 200) == d["kept"], (fy, d["share_pct"])
    ONE_OFF[str(fy)] = d
va = row(K[2025], "Valuation allowance on federal deferred tax assets resulting from OBBB", 2)
vb = row(K[2026], "Change in valuation allowance on federal deferred tax assets", 2)
assert va[1][0] == vb[1][1] == 5724.0 > ONE_OFF["2025"]["income_m"] == 5541.0 and vb[1][0] == -5781.0
o25, o26, o24 = (row(R[f"Q4 FY{y}"], "Diluted EPS", 5, next(k for k, ln in enumerate(lines(R[f"Q4 FY{y}"])) if ln.strip() == f"Fiscal 20{y}" and lines(R[f"Q4 FY{y}"])[k + 1].startswith("Revenues | "))) for y in (25, 26, 24))
sh25, sh26 = SHARES[2025][2025][0], SHARES[2026][2026][0]
rd = lambda e, x, n_: dict(note=n_, eps_without=r2(e - x), share_pct=r1(e / (e - x) * 100))
ONE_OFF["2025"]["other_readings"] = [rd(5.01, -va[1][0] / sh25, "the charge of $5,724M (FY2025 10-K) over the year's own 1,105M diluted shares"), rd(5.01, o25[1][3], "the release's whole 'Other Items' column for the year")]
ONE_OFF["2026"]["other_readings"] = [rd(12.70, -vb[1][0] / sh26, "the benefit of $5,781M (FY2026 10-K) over the year's own 1,073M diluted shares"), rd(12.70, o26[1][3], "the release's whole 'Other Items' column for the year")]
ONE_OFF["2024"]["other_readings"] = [rd(8.94, o24[1][3], "the release's whole 'Other Items' column for the year (it holds $0.03 of discontinued operations)")]
assert all(x["share_pct"] < 50 for x in ONE_OFF["2025"]["other_readings"]) and all(100 < x["share_pct"] < 200 for x in ONE_OFF["2026"]["other_readings"] + ONE_OFF["2024"]["other_readings"])
X25 = ("GAAP diluted EPS $5.01 after a non-cash tax charge of $5.7 billion ($5.29 a share in the fourth quarter) that sets a valuation allowance against U.S. federal deferred tax assets, larger than the year's net income of $5,541M; the "
       "company's one figure without it, non-GAAP $12.03, also leaves out share-based compensation, acquisition-related charges and its strategic investments (Q4 FY25 release)")

# ── vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
O22 = ("QCT develops and supplies integrated circuits and system software based on 3G/4G/5G and other technologies, including RFFE, for use in mobile devices; automotive systems for connectivity, digital cockpit and ADAS/AD; and IoT "
       "including consumer electronic devices; industrial devices; and edge networking products.")
O24 = ("QCT develops and supplies integrated circuit platforms and system software with advanced connectivity and high-performance, low-power computing technologies for use in mobile devices; automotive systems for connectivity, digital "
       "cockpit and ADAS/AD; and IoT including consumer electronic devices, industrial devices and edge networking products.")
OPEN.update({2022: O22, 2023: O22, 2024: O24, 2025: O24,
             2026: "QCT develops and supplies integrated circuit platforms and system software with advanced connectivity and high-performance, low-power computing technologies."})
COMP.update({2022: "The industry in which QCT operates is intensely competitive.", 2023: "The industry in which QCT operates is intensely competitive.",
             **{y: "The industries in which QCT operates are intensely competitive." for y in (2024, 2025, 2026)}})
C22 = "We derive a significant portion of our revenues from a small number of customers and licensees, and particularly from their sale of {} devices, and we expect this trend to continue in the foreseeable future."
QCTC.update({2022: C22.format("premium tier"), 2023: C22.format("premium tier handset"), 2024: C22.format("premium tier handset"), 2025: C22.format("premium-tier handset"),
             2026: "Although we expect to derive an increasing portion of our revenues from areas outside of mobile handsets, such as automotive, IoT and data center, we continue to derive a significant portion of our revenues from a small "
                   "number of mobile handset customers and licensees, and particularly from their sale of premium-tier handset devices."})
IPR4.update({y: IPR4[2021] for y in YEARS22})
EXTRA.update({2022: "SSW Partners retained Veoneer’s Tier-1 automotive supplier businesses, primarily consisting of the Active Safety and Restraint Control Systems businesses (the Non-Arriver businesses), which it intends to sell in one or "
                    "more transactions.",
              2023: "Revenues were negatively impacted by the weakness in the macroeconomic environment (which negatively impacted consumer demand for smartphones and other devices that incorporate our products and technologies) and our customers "
                    "drawing down on their inventory (which were at elevated levels).",
              2024: "Accordingly, we do not expect to receive any further product revenues from Huawei.",
              2025: "In particular, we expect that Apple will increasingly use its own modem products, rather than our products, in its future devices, which will have a significant negative impact on our QCT revenues, results of operations "
                    "and cash flows.",
              2026: "Beginning in the first quarter of fiscal 2027, our Data Center business, which has been presented as a nonreportable segment, will be included within our QCT reportable segment, to align to how we plan to manage the "
                    "business going forward."})
CY = ("We operate in the highly cyclical semiconductor industry, which is subject to significant downturns.", "We expect our business to continue to be subject to such cyclical downturns.")
CYCL.update({y: (*CY, n_) for y, n_ in zip(YEARS22, (4, 5, 5, 6, 5))})
DV = "On October {}, {}, we announced a cash dividend of {} per share on our common stock, payable on December {}, {} to stockholders of record as of the close of business on {}, {}."
DIVS.update({2022: (0.75, DV.format(14, 2022, "$0.75", 15, 2022, "December 1", 2022)), 2023: (0.80, DV.format(13, 2023, "$0.80", 14, 2023, "November 30", 2023)),
             2024: (0.85, DV.format(16, 2024, "$0.85", 19, 2024, "December 5", 2024)),
             2025: (0.89, "Q4 Fiscal 2025 | 16 | $2,443 | $0.89 | $957 | $3,400"), 2026: (0.92, "Q4 Fiscal 2026 | 6 | $1,011 | $0.92 | $987 | $1,998")})       # these two 10-Ks print the year's sum only
BUY.update({2022: "On October 12, 2021, we announced a $10.0 billion stock repurchase program.", 2023: "On October 12, 2021, we announced a $10.0 billion stock repurchase program.",
            2024: "On November 6, 2024, we announced a new $15.0 billion stock repurchase authorization, which is in addition to the aforementioned program.",
            2025: "On November 6, 2024, we announced a $15.0 billion stock repurchase program, which has no expiration date.",
            2026: "On March 17, 2026, we announced a new $20.0 billion stock repurchase authorization, which was in addition to the remaining repurchase authority under the previous program."})
LINE22 = {2022: LINE18[2021], 2023: LINE18[2021], **{y: "connectivity and low-power computing chips for mobile and other connected devices (QCT), patent licences and royalties (QTL), strategic investments (QSI)" for y in (2024, 2025, 2026)}}
# the 10-Ks' own words on each theme of taxonomy_eras.json live by the end of the range: {theme: (word counted, how many times, the reading, quotations)}
ECQ, ECQ2, STQ = "applications and services used today, including e-commerce, video streaming", "music and video streaming, photography and video capture, e-commerce", "ultra-high definition (4K) video streaming and sharing"
AIC2, AIC3, DCB = "our cloud computing processing initiative", "our Data Center business (formerly referred to as our cloud computing processing initiative)", "our Data Center, QGOV (Qualcomm Government Technologies) and Modular businesses"
HYP = "The data center industry is characterized by a limited number of large hyperscalers and cloud service providers"
AI22 = "high-performance, low-power computing and on-device artificial intelligence (AI) technologies"
AI23 = "mobile is becoming a pervasive AI platform, with complex large generative AI algorithms running on-device"
AI24 = "mobile handsets and PCs are becoming pervasive AI platforms, with complex large generative AI algorithms running on-device"
AI25 = "smartphones and PCs are becoming pervasive AI platforms, with complex, large generative AI algorithms running on-device"
DIS25 = "They are disrupting traditional methods of search, content creation, recommendation systems and personalized digital assistants"
SHIFT26 = "If AI workloads shift toward competing platforms or architectures that do not rely on our products"
CLS = "it names the cloud as a use of faster mobile networks ('{}'), cloud providers among its partners, and a business of its own in a nonreportable segment ('{}'){}"
GEN = "it names generative AI as software that runs on its own chips ('{}'), never as a substitute for them{}"
TWO = "its two sentences with the word name it among the uses of mobile networks and phones ('{}')"
S22 = "it is named as a use of mobile networks and phones ('{}')"
THEMES22 = {
    2022: dict(CLOUD=("cloud", 14, CLS.format(CLD, AIC, ""), [CLD, AIC]), ECOMMERCE=("e-commerce", 2, TWO.format(ECQ), [ECQ]), STREAMING=("streaming", 4, S22.format(STQ), [STQ]),
               GENAI=("generative", 0, f"it does not name generative AI, and names artificial intelligence as a feature of its own chips ('{AI22}')", [AI22])),
    2023: dict(CLOUD=("cloud", 17, CLS.format(CLD, AIC2, ""), [CLD, AIC2]), ECOMMERCE=("e-commerce", 2, TWO.format(ECQ), [ECQ]), STREAMING=("streaming", 5, S22.format(STQ), [STQ]),
               GENAI=("generative", 6, GEN.format(AI23, ""), [AI23])),
    2024: dict(CLOUD=("cloud", 17, CLS.format(CLD, AIC2, ""), [CLD, AIC2]), ECOMMERCE=("e-commerce", 2, TWO.format(ECQ), [ECQ]), STREAMING=("streaming", 4, S22.format(STQ), [STQ]),
               GENAI=("generative", 11, GEN.format(AI24, ""), [AI24])),
    2025: dict(CLOUD=("cloud", 17, CLS.format(CLD, AIC3, ""), [CLD, AIC3]), ECOMMERCE=("e-commerce", 2, TWO.format(ECQ), [ECQ]), STREAMING=("streaming", 3, S22.format(STQ), [STQ]),
               GENAI=("generative", 9, GEN.format(AI25, f"; what it says such models change is other companies' trade ('{DIS25}')"), [AI25, DIS25])),
    2026: dict(CLOUD=("cloud", 18, CLS.format(CLD, DCB, f", with cloud companies as customers ('{HYP}')"), [CLD, DCB, HYP]),
               ECOMMERCE=("e-commerce", 1, f"its one sentence with the word names it among the uses of phones ('{ECQ2}')", [ECQ2]), STREAMING=("streaming", 2, S22.format(STQ), [STQ]),
               GENAI=("generative", 13, GEN.format(AI25, f"; what it says such models change is other companies' trade ('{DIS25}'), and its new risk factor on AI is about demand for its own AI products and rival chips ('{SHIFT26}')"),
                      [AI25, DIS25, SHIFT26]))}
CLIM22 = {2022: (12, 2), 2023: (14, 2), 2024: (14, 2), 2025: (14, 1), 2026: (14, 1)}
for fy in YEARS22:
    t = text(K[fy]).lower()
    for th, (w, cnt, said, qs) in THEMES22[fy].items():
        assert t.count(w) == cnt, (fy, th, t.count(w))
        for s in qs:
            quote(K[fy], s)
    assert not any(w in t for w in ("fossil", "decarboni", "renewable energy", "energy transition", "crypto", "blockchain", "bitcoin", "combustion", "electric car", "electric vehicle", "glp-1", "semaglutide", "weight loss")), fy
    assert (t.count("climate"), t.count("greenhouse")) == CLIM22[fy], fy
    THEMES22[fy].update(ENERGY_TRANSITION=("climate", CLIM22[fy][0], f"{CLIM[2020][3]} ('{quote(K[fy], CLIM[2020][2])}'), not of fossil fuels", []), EV=("electric vehicle", 0, "it does not speak of electric vehicles", []),
                        CRYPTO=("crypto", 0, CRY, []), GLP1=("glp-1", 0, "it does not speak of GLP-1 drugs", []))
    assert t.count("cyclic") == CYCL[fy][2] and "our business is cyclical" not in t, fy
WEEKS.update({2022: 52, 2023: 52, 2024: 53, 2025: 52, 2026: 52})
quote(K[2022], "The fiscal years presented each included 52 weeks."), quote(K[2023], "The fiscal years presented each included 52 weeks.")
W53C = quote(K[2024], "Fiscal 2024 included 53 weeks, and fiscal years 2023 and 2022 included 52 weeks.")
quote(K[2025], "Our fiscal years for 2025, 2024 and 2023 included 52 weeks, 53 weeks and 52 weeks, respectively."), quote(K[2026], "Our fiscal years for 2026, 2025 and 2024 included 52 weeks, 52 weeks and 53 weeks, respectively.")


def segments22(fy):
    """Segment revenues of the year and the year before: one row a segment to FY2024, one block a segment from FY2025 (the new note on segment expenses)."""
    if fy <= 2024:
        g_, rec, rr = segments18(fy)
        return g_, rec, rr, ""
    path, L = K[fy], lines(K[fy])
    i = next(k for k, ln in enumerate(L) if ln.strip() == "QCT:" and L[k + 1].startswith("Revenues | "))
    rr = [row(path, "Revenues", 3, next(k for k in range(i, i + 24) if L[k].strip() == f"{s}:")) for s in ("QCT", "QTL", "QSI")]
    z = next(k for k in range(i, i + 40) if L[k].startswith("Reportable segments | "))
    tot, non, una = (row(path, x, 3, z, z + 3) for x in ("Reportable segments", "Nonreportable segments", "Unallocated revenues"))
    for k, y in enumerate((fy, fy - 1, fy - 2)):
        assert abs(sum(x[1][k] for x in rr) - tot[1][k]) < 1.01 and tot[1][k] + non[1][k] + una[1][k] == IS[fy][y]["sales_m"], (fy, y)
    assert rr[2][1][0] == 0
    gr_ = [[SEGN[s], round(x[1][0] / 1000, 4), r1(pct(x[1][1], x[1][0]))] for s, x in zip(("QCT", "QTL"), rr)]
    return gr_, non[1][0] + una[1][0], [x[0] for x in rr + [tot, non, una]], f" ({M(non[1][0])} of nonreportable segments, {M(una[1][0])} not allocated); QSI has no revenue in the year"


for fy in YEARS22:
    path, L, q4 = K[fy], lines(K[fy]), f"Q4 FY{fy % 100}"
    for s in (OPEN[fy], COMP[fy], QCTC[fy], IPR4[fy], LIST18, BUY[fy], EXTRA[fy], *CYCL[fy][:2]):
        quote(path, s)
    d = DIVS[fy]
    quote(path, d[1]) if fy <= 2024 else note(R[q4], d[1])
    ddoc = f"FY{fy} 10-K" if fy <= 2024 else f"{q4} release"
    eps, es, ep, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}
    first, OUT_Y = fy - 9, (2018, 2025) if fy >= 2025 else (2018,)
    for y in range(first, fy + 1):
        f5 = max(f for f in FIVE if f <= fy and y in FIVE[f])
        if y not in OUT_Y:
            eps[str(y)], es[str(y)], ep[str(y)] = FIVE[f5][y]["eps"], KID[f5], TENK[f5][3]
        rev[str(y)], rs[str(y)] = round(FIVE[f5][y]["sales_m"] / 1000, 6), KID[f5]
        fs = min(y + 2, fy)
        sh[str(y)], ss[str(y)] = SHARES[fs][y][0], KID[fs]
    st = IS[fy][fy]
    pre, tax = row(path, PRE22, 3, *ISPOS[fy]), row(path, TAX22, 3, *ISPOS[fy])
    groups, rec, seg_rows, seg_n = segments22(fy)
    cfo, capx = row(path, "Net cash provided by operating activities", 3, ISPOS[fy][1]), row(path, "Capital expenditures", 3, ISPOS[fy][1])
    rep = row(path, "Repurchases and retirements of common stock", 3, ISPOS[fy][1])
    bs = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED BALANCE SHEETS" and any(x.startswith("Cash and cash equivalents | ") for x in L[k:k + 10]))
    loan = [row(path, x, 2, bs, bs + 45) for x in ("Short-term debt", "Long-term debt")]
    gp, yy = st["sales_m"] - st["cost_m"], Y2(fy)
    taxt = f"income tax expense {M(-tax[1][0])}" if tax[1][0] < 0 else f"income tax benefit {M(tax[1][0])}"
    exc = {"2018": X18(-3.39)}
    if fy >= 2025:
        exc["2025"] = X25
    V.append(dict(
        published=TENK[fy][3], published_note=f"FY{fy} 10-K", sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values()} - {KID[fy]}, key=SNO) + ([REL[q4][0]] if fy >= 2025 else []),
        fy_label=yy, company="QUALCOMM Incorporated", exchange="Nasdaq", fiscal_year="ends on the last Sunday in September", weeks=WEEKS[fy], kind="DURABLE",
        why=(f"'{OPEN[fy]}' Chips: '{COMP[fy]}' '{QCTC[fy]}' Licensing: '{IPR4[fy]}' '{EXTRA[fy]}' (FY{fy} 10-K)"
             f"; DURABLE: the 10-K calls the semiconductor industry cyclical, not the company's own business (the AVGO and AMD reading: '{CY[0]}' '{CY[1]}')"),
        business_line=LINE22[fy],
        eps_normalized=eps, eps_sources=es, eps_published=ep, eps_excluded=exc, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
        pe_window_start=f"{first - 1}-10-01", eps_first_excluded={},
        normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it "
                       f"(the statements of the FY{fy} 10-K for {fy - 2}-{fy}, earlier years from the 10-Ks before it); the ten fiscal years to the latest one, FY2018 left out as a year distorted by one-off charges (a loss)"
                       + (", FY2025 as a year distorted by a one-off tax charge larger than its net income" if fy >= 2025 else "")
                       + ("; the gain of FY2014 on the sale of Omnitracs operations ($0.25 a share) is in discontinued operations" if first <= 2014 else "")
                       + "; from FY2022 the Veoneer businesses that SSW Partners kept (Non-Arriver) are in discontinued operations: " + ", ".join(f"FY{y} {E(FIVE[y][y]['eps'])} ({E(NETEPS[y])} on net income)" for y in YEARS22 if y <= min(fy, 2024))
                       + "; FY2017, as revised for an immaterial error, holds the KFTC and TFTC fines and the BlackBerry award ($1.49 a share together, the Q4 FY17 release), less than the year's EPS, so it stays (the one-off test)"
                       + "; FY2019 holds the Apple settlement ($3.23 a share), a tax charge ($2.01) and four smaller items, $1.63 net, less than its EPS without them, so it stays"
                       + "; FY2020 holds $1.37 a share on the agreements with Huawei and FY2022 $0.97 on a reversed European fine, each less than half the year's EPS, so they stay"
                       + ("; FY2023 holds $0.53 a share of restructuring charges, so it stays" if fy >= 2023 else "")
                       + ("; FY2026 holds a $5.7 billion tax benefit ($5.32 a share), the release of FY2025's allowance, less than its EPS without it, so it stays (the mirror test)" if fy == 2026 else "")
                       + "; the company's non-GAAP figures also leave out share-based compensation, which recurs, and its strategic investments segment, so GAAP stands (the AVGO, NVDA and MU rule)"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_m"] / st["sales_m"] * 100), prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_m'])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pre[1][0] / st["sales_m"] * 100), prev_fy_pretax_margin_note=f"{yy} income before income taxes {M(pre[1][0])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["sales_m"] * 100), prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["sales_m"], st["sales_m"])),
        tax_rate=round(-tax[1][0] / pre[1][0], 3), tax_note=f"{yy} {taxt} / pre-tax {M(pre[1][0])} (FY{fy} 10-K)" + {2025: "; the valuation allowance is in it", 2026: "; the release of the valuation allowance is in it"}.get(fy, ""),
        fcf_b=round((cfo[1][0] + capx[1][0]) / 1000, 3), fcf_label=yy, fcf_note=f"operating cash flow {M(cfo[1][0])} less capital expenditures {M(-capx[1][0])}",
        debt_note=f"short-term debt of {M(loan[0][1][0])} and long-term debt of {M(loan[1][1][0])} (FY{fy} 10-K)", dividend_annual=round(d[0] * 4, 4), dividend_note=f"{D3(d[0])} a quarter: '{d[1]}' ({ddoc})",
        groups=groups, groups_basis=f"{yy} segment revenues (FY{fy} 10-K), reconciling items of {M(rec)} left out{seg_n}",
        cash_return_text=f"repurchases ${-rep[1][0] / 1000:.2f}B in {yy}; dividend {D3(d[0])} a quarter as of the {yy} 10-K; '{BUY[fy]}'",
        rows=dict(five_year=FIVE[fy]["rows"], statement=IS[fy]["rows"], shares=SHARES[fy][fy][1], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0], repurchases=rep[0], debt=[x[0] for x in loan]),
        listing_quote=LIST18, theme_readings={th: x[2] for th, x in THEMES22[fy].items()}))

# ── quarters ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
for q in NQ22:
    path, L, n = R[q], lines(R[q]), int(q[1])
    cols = 2 if n == 1 else 4
    i = max(k for k, ln in enumerate(L) if ln.strip() in HEADS and any(x.startswith("Three Months Ended") for x in L[k:k + 7]) and any(x.startswith("Total costs and expenses | ") for x in L[k:k + 24]))
    s0 = next(k for k in range(i, i + 60) if L[k].startswith("Shares used in per share calculations"))
    j = s0 + 3
    st, rows = statement(path, cols, i, j)
    e, en, dd = cont_eps(path, cols, i, s0)
    s = row(path, "Diluted", cols, s0, j)
    b = max(k for k, ln in enumerate(L) if ln.strip() in ("CONSOLIDATED BALANCE SHEETS", "CONDENSED CONSOLIDATED BALANCE SHEETS"))
    inv, ca = row(path, "Inventories", 2, b, b + 20), row(path, "Cash and cash equivalents", 2, b, b + 14)
    ms = [ln for ln in L[b:b + 24] if ln.startswith("Marketable securities | ")]
    assert len(ms) == 1, q
    m = re.search(r"(December|March|June|September) (\d+), ?(\d{4})", " ".join(L[i:i + 9]))
    D[q] = dict(st=st, rows=rows, eps=e, net=en, disc=dd, sh=s, inv=inv, cash=ca, ms=[note(path, x) for x in ms], cash_m=ca[1][0] + sum(nums(x)[0] for x in ms), i=i, j=j,
                end=f"{m.group(3)}-{MON[m.group(1)]:02d}-{int(m.group(2)):02d}")
    YEAR_AGO[q] = f"{q[:2]} FY{int(q[-2:]) - 1:02d}"
RECAST22 = {q: [k for k in LINESET if abs(D[q]["st"][1][k] - D[YEAR_AGO[q]]["st"][0][k]) >= 0.5] for q in NQ22}
assert not any(RECAST22.values()) and all(D[q]["eps"][1][1] == D[YEAR_AGO[q]]["eps"][1][0] for q in NQ22), RECAST22
for fy in YEARS22:
    assert abs(sum(D[f"Q{n} FY{fy % 100}"]["st"][0]["sales_m"] for n in range(1, 5)) - IS[fy][fy]["sales_m"]) < 2, fy
WORDS.update({q: [] for q in NQ22})
WORDS.update({
    "Q3 FY22": ["Third quarter fiscal 2022 GAAP results included a $1.1 billion benefit, or $0.94 per share, resulting from the reversal of the accrued fine imposed by the European Commission (EC) in fiscal 2018 and the associated accrued interest."],
    "Q4 FY22": [ITEMS22[2022][0][3]],
    "Q3 FY23": ["Third quarter fiscal 2022 GAAP results included a $1.1 billion benefit, or $0.94 per share, resulting from the reversal of the accrued fine imposed by the European Commission in fiscal 2018 and the associated accrued interest."],
    "Q4 FY23": [ITEMS22[2023][0][3]],
    "Q2 FY25": ["In the second quarter of fiscal 2025, other items excluded from Non-GAAP revenues included licensing revenues resulting from a recent settlement of a licensing dispute, which was not allocated to our segment results."],
    "Q4 FY25": [VAQ25],
    "Q1 FY26": ["—Completed Acquisition of Alphawave Semi Accelerating Our Expansion into Data Centers—"],
    "Q2 FY26": ["Second quarter of fiscal 2026 GAAP results included a $5.7 billion income tax benefit, or $5.33 per share, resulting from the release of a valuation allowance that was established in the fourth quarter of fiscal 2025."],
    "Q3 FY26": ["—Completed Acquisition of Modular Inc Creating an Open Software Foundation for Generative and Agentic AI—"],
    "Q4 FY26": [VAQ26, "—Renewed Long-term QTL License Agreements with Apple, Huawei and Transsion—"]})


def segment_text22(q):
    """The segments as in segment_text18, and the chip segment's revenue streams: the lines the company prints each quarter."""
    path, L = R[q], lines(R[q])
    i = next(k for k, ln in enumerate(L) if ln.strip() == "QCT | QTL")
    rr = [note(path, next(x for x in L[i:i + 6] if x.startswith(lab))) for lab in ("Revenues | ", "EBT | ")]
    v = [num(rr[a].split(" | ")[b]) for b in (1, 4) for a in (0, 1)]
    assert abs(v[0] + v[2] - D[q]["st"][0]["sales_m"]) < 260 and v[2] > 1000, (q, v)       # the rest: strategic investments, nonreportable segments, unallocated
    t_ = f"segments: chips (QCT) revenue {M(v[0])}, earnings before taxes {M(v[1])}; licensing (QTL) {M(v[2])}, {M(v[3])}"
    i = next(k for k, ln in enumerate(L) if ln.startswith("Handsets | "))
    rf = q[-2:] == "22"
    got = [row(path, lab, 2, i, i + 5) for lab in [("Handsets",)] + ([("RF front-end",)] if rf else []) + [("Automotive",), ("IoT", "IoT (internet of things)"), ("Total QCT revenues",)]]
    c = [x[1][0] for x in got]
    assert abs(sum(c[:-1]) - c[-1]) < 1.01 and f"chips (QCT) revenue {M(c[-1])}" in t_, (q, c)
    nm = ["handsets"] + (["RF front-end"] if rf else []) + ["automotive", "IoT"]
    return t_ + "; chip revenue by use: " + ", ".join(f"{a} {M(x)}" for a, x in zip(nm, c)), rr + [x[0] for x in got]


for q in NQ22:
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
    segt, segr = segment_text22(q)
    w = " ".join(f"'{quote(R[q], x)}'" for x in WORDS[q])
    oth = c["other_m"]
    weeks = {"Q4 FY24": "; the quarter has 14 weeks (the fiscal year 53)", "Q4 FY25": "; the year-ago quarter had 14 weeks"}.get(q, "")
    de = d["disc"]
    dtxt = f"; from continuing operations ({E(d['net'][1][0])} on net income)" if de and de[1][0] else "; from continuing operations" if de else ""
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
        sales_note=f"revenues {M(raw['sales_m'])} vs {M(raw['sales_prior_m'])} a year earlier, {M(prev_m)} the quarter before{weeks}; {segt}",
        inventory_note=f"inventories {M(raw['inventory_m'])} ({d['end']}) vs {M(ip)} a year earlier",
        eps_note=f"GAAP diluted EPS {E(d['eps'][1][0])} vs {E(d['eps'][1][1])}{dtxt}"
                 + (f"; operating income is after {M(oth)} of other operating expenses, as published" if oth > 1 else f"; operating income includes {M(-oth)} of other operating income, as published" if oth < -1 else ""),
        shares_note=f"diluted shares {d['sh'][1][0]:,.0f}M", note=f"{w} ({q} release)" if w else "",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
assert [p["period_end"] for p in PRINTS[-20:]] == ["2021-12-26", "2022-03-27", "2022-06-26", "2022-09-25", "2022-12-25", "2023-03-26", "2023-06-25", "2023-09-24", "2023-12-24", "2024-03-24", "2024-06-23", "2024-09-29",
                                                   "2024-12-29", "2025-03-30", "2025-06-29", "2025-09-28", "2025-12-28", "2026-03-29", "2026-06-28", "2026-09-27"]
for fy in YEARS22:         # the Q4 prints' full years: the 10-K of the same evening carries them too
    q = f"Q4 FY{fy % 100}"
    path, d, yy = R[q], D[q], Y2(fy)
    c, c0 = d["st"][2], d["st"][3]
    pre, tax = row(path, PRE22, 4, d["i"], d["j"]), row(path, TAX22, 4, d["i"], d["j"])
    eps, shy, v = d["eps"][1][2], d["sh"][1][2], next(v for v in V if v["fy_label"] == yy)
    assert eps == FIVE[fy][fy]["eps"] == (v["eps_normalized"][str(fy)] if fy != 2025 else 5.01) and shy == v["diluted_shares_m"][str(fy)] and c["sales_m"] == IS[fy][fy]["sales_m"] and TENK[fy][3] == REL[q][2], q
    taxt = f"income tax expense {M(-tax[1][2])}" if tax[1][2] < 0 else f"income tax benefit {M(tax[1][2])}"
    fa = dict(fy=fy, fy_label=yy, eps_normalized=eps if fy != 2025 else None, revenue_usd_b=round(c["sales_m"] / 1000, 6), diluted_shares_m=shy,
              normalization_note=f"{yy} GAAP diluted EPS {E(eps)} from the {q} release" + (", left out as a year distorted by a one-off tax charge" if fy == 2025 else ""),
              op_margin=r2(c["op_income_m"] / c["sales_m"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_m'])} / revenues {M(c['sales_m'])} ({q} release)",
              pretax_margin=r2(pre[1][2] / c["sales_m"] * 100), pretax_margin_note=f"{yy} income before income taxes {M(pre[1][2])} / revenues {M(c['sales_m'])} ({q} release)",
              gross_margin=r2((c["sales_m"] - c["cost_m"]) / c["sales_m"] * 100), sales_growth=r1(pct(c0["sales_m"], c["sales_m"])),
              tax_rate=round(-tax[1][2] / pre[1][2], 3), tax_note=f"{yy} {taxt} / pre-tax {M(pre[1][2])}", rows=[pre[0], tax[0]])
    if fy == 2025:
        fa["excluded_note"] = X25
    assert (fa["op_margin"], fa["pretax_margin"], fa["tax_rate"]) == (v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["tax_rate"]), q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = fa

# ── guides: the next quarter's revenue ($B) and GAAP EPS; no yearly range ────────────────────────────────────────────────────────────────────────
GT22 = {
    "Q1 FY22": ((10.2, 11.0), (2.39, 2.59)), "Q2 FY22": ((10.5, 11.3), (2.35, 2.55)), "Q3 FY22": ((11.0, 11.8), (2.53, 2.83)), "Q4 FY22": ((9.2, 10.0), (1.72, 1.92)),
    "Q1 FY23": ((8.7, 9.5), (1.53, 1.73)), "Q2 FY23": ((8.1, 8.9), (1.24, 1.44)), "Q3 FY23": ((8.1, 8.9), (1.37, 1.57)), "Q4 FY23": ((9.1, 9.9), (1.82, 2.02)),
    "Q1 FY24": ((8.9, 9.7), (1.73, 1.93)), "Q2 FY24": ((8.8, 9.6), (1.74, 1.94)), "Q3 FY24": ((9.5, 10.3), (2.38, 2.58)), "Q4 FY24": ((10.5, 11.3), (2.39, 2.59)),
    "Q1 FY25": ((10.3, 11.2), (2.38, 2.58)), "Q2 FY25": ((9.9, 10.7), (2.14, 2.34)), "Q3 FY25": ((10.3, 11.1), (2.23, 2.43)), "Q4 FY25": ((11.8, 12.6), (2.55, 2.75)),
    "Q1 FY26": ((10.2, 11.0), (1.69, 1.89)), "Q2 FY26": ((9.2, 10.0), (1.26, 1.46)), "Q3 FY26": ((9.7, 10.5), (1.22, 1.42)), "Q4 FY26": ((10.4, 11.2), (1.03, 1.23))}
MACRO23 = "continued impact of the macroeconomic headwinds, weaker global handset units"
GNOTE22 = {
    "Q1 FY22": "Our GAAP financial guidance for the second quarter of fiscal 2022 does not include an estimate of unrealized losses on QSI marketable equity securities based on recent volatility in the stock market as such losses cannot be "
               "accurately forecast.",
    "Q2 FY22": "Our financial guidance for the third quarter of fiscal 2022 excludes the impact from the Arriver and Non-Arriver businesses as we will consolidate their operating results one quarter in arrears.",
    "Q3 FY22": "The mid-point of our fourth quarter fiscal 2022 guidance includes an estimated impact of an approximate $0.20 reduction to EPS due to macroeconomic headwinds and a reduction in the global handset forecast.",
    "Q4 FY22": "The rapid deterioration in demand and easing of supply constraints across the semiconductor industry have resulted in elevated channel inventory. Due to these elevated levels, our largest customers are now drawing down on their "
               "inventory, negatively impacting the mid-point of our EPS guidance for the first quarter of fiscal 2023 by approximately ($0.80).",
    "Q2 FY23": f"The midpoint of our third quarter fiscal 2023 guidance includes the {MACRO23}, and channel inventory drawdown.",
    "Q3 FY23": f"The midpoint of our fourth quarter fiscal 2023 guidance includes the {MACRO23} and channel inventory drawdown.",
    "Q3 FY24": "Our outlook reflects a 14-week fiscal fourth quarter, which occurs every five to six years.",
    "Q1 FY25": "Our guidance for revenues and diluted EPS attributable to other items excluded from Non-GAAP for the second quarter of fiscal 2025 is primarily related to expected revenues resulting from the settlement of a dispute.",
    "Q1 FY26": "Our guidance for the second quarter of fiscal 2026 includes the estimated impact of memory supply constraints and related pricing on demand from several handset customers.",
    "Q2 FY26": "Our guidance for the third quarter of fiscal 2026 includes the estimated impact of memory supply constraints and related pricing on demand from several handset OEMs.",
    "Q3 FY26": "We are taking concrete actions to reflect the higher input costs in our product pricing and expect these actions to benefit our gross margins over time as the pricing changes gradually come into effect.",
    "Q4 FY26": "We anticipate the full benefit of these actions to be reflected in QCT gross margins in the second half of fiscal 2027."}
for q in NQ22:
    path, L = R[q], lines(R[q])
    n, fy0 = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    nn, fy = n % 4 + 1, fy0 + (1 if n == 4 else 0)
    nq = f"Q{nn} FY{fy % 100:02d}"
    rq, nx = GT22[q]
    a = next(k for k, ln in enumerate(L) if f"Current Guidance {nq} Estimates" in ln)
    e_ = next(k for k in range(a, a + 40) if L[k].startswith(("(1)", "Sums may not equal", "Our GAAP financial guidance")))
    assert not any("FISCAL YEAR" in x.upper() for x in L[a:e_]), q
    hq = note(path, L[a].strip())
    rr = grow(path, ("Revenues", "GAAP Revenues"), a, e_, rq)
    sub = grow(path, ("GAAP diluted EPS",), a, e_, nx)
    extra = [note(path, x) for x in L[a:e_] if x.startswith(("Less revenues attributable to other items", "Non-GAAP Revenues | "))]
    assert len(extra) == (2 if q == "Q1 FY25" else 0), (q, extra)
    lv, ya = [round(x * 1000, 3) for x in rq], f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}"
    prior, psrc, prow = D[ya]["st"][0]["sales_m"], REL[ya][0], note(R[ya], D[ya]["rows"][0])
    assert not any(x.startswith(("MSM chip shipments | ", "Year-over-year change | ")) for x in L[a:e_]), q
    g = dict(fy=fy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=lv, prior_label=ya, prior_sales_m=prior, prior_source=psrc, prior_row=prow,
             yoy_pct=[r1((x / prior - 1) * 100) for x in lv], quote=f"{hq}, GAAP: {rr}", display=f"{hq}, GAAP: " + "; ".join([sub] + extra))
    if q in GNOTE22:
        g["note"] = f"'{quote(path, GNOTE22[q])}'"
    if nq in D:      # hindsight check of the transcription only, nothing stored: no print is further than 12% from its range
        assert lv[0] * 0.88 < D[nq]["st"][0]["sales_m"] < lv[1] * 1.12, (q, lv)
    GUIDES.append(g)
GUIDES.sort(key=lambda g: g["published"])

# ── dividends: each raise is announced in March; the 10-Q of the evening of the April release is the first filing that states it ─────────────────────
for k, r, s in (("DIV22", 0.75, "On March 9, 2022, we announced a 10% increase in our quarterly dividend per share of common stock from $0.68 to $0.75, which is effective for dividends payable after March 24, 2022."),
                ("DIV23", 0.80, "On March 8, 2023, we announced a 7% increase in our quarterly dividend per share of common stock from $0.75 to $0.80, which is effective for dividends payable after March 23, 2023."),
                ("DIV24", 0.85, "On March 5, 2024, we announced an increase in our quarterly dividend per share of common stock from $0.80 to $0.85, which is effective for dividends payable after March 21, 2024."),
                ("DIV25", 0.89, "On March 18, 2025, we announced an increase in our quarterly dividend per share of common stock from $0.85 to $0.89, which is effective for dividends payable after March 27, 2025."),
                ("DIV26", 0.92, "On March 17, 2026, we announced an increase in our quarterly dividend per share of common stock from $0.89 to $0.92, which is effective for dividends payable after March 26, 2026.")):
    DIVIDENDS.append(dict(published=SRC[SID[k]]["published"], source=SID[k], quarterly=r, note=f"{D3(r)} a quarter: '{quote(P22[k], s)}' (10-Q for Q2 FY{k[-2:]})"))

# ── prices: the average prices paid for repurchases, by month, stand in for a price table ─────────────────────────────────────────────────────────
BUY22 = {2022: ["July 25, 2022 to August 21, 2022"], 2023: ["August 21, 2023 to September 24, 2023"],
         2024: ["June 24, 2024 to July 21, 2024", "July 22, 2024 to August 25, 2024", "August 26, 2024 to September 29, 2024"],
         2025: ["June 30, 2025 to July 27, 2025", "July 28, 2025 to August 24, 2025", "August 25, 2025 to September 28, 2025"],
         2026: ["June 29, 2026 to July 26, 2026", "July 27, 2026 to August 23, 2026", "August 24, 2026 to September 27, 2026"]}
_iso = lambda s: (lambda p: f"{p[2]}-{MONTH.index(p[0]) + 1:02d}-{int(p[1].strip(',')):02d}")(s.split())
for fy, labs in BUY22.items():
    for lab in labs:
        ln = next(x for x in lines(K[fy]) if x.startswith(lab + " | "))
        a, b = lab.split(" to ")
        AVG.append(dict(source=KID[fy], start=_iso(a), end=_iso(b), average_price=nums(ln)[1], quote=note(K[fy], ln)))
facts["repurchase_prices"] = AVG

# ── filings that change no fact ─────────────────────────────────────────────────────────────────────────────────────────────────────────
for k, s in (("HUAWEI", "Despite the revocation, we are not changing our financial guidance for the third quarter of fiscal year 2024 previously provided"), ("ALPHA", "Alphawave IP Group plc"),
             ("MODULAR", "the Company expects to issue up to 19.2 million shares"), ("AMAZON", "up to an aggregate of 25,000,000 shares")):
    quote(P22[k], s)
ADD22 = {"HUAWEI": "the revocation of the license to export chips to Huawei: 'Despite the revocation, we are not changing our financial guidance for the third quarter of fiscal year 2024 previously provided', so the range stands",
         "ALPHA": "the agreement to acquire Alphawave gives no guided number", "MODULAR": "the agreement to acquire Modular gives no guided number; its shares reach the models through the diluted shares, as published",
         "AMAZON": "the warrant issued to an affiliate of Amazon gives no guided number; the models show the diluted shares as published"}
facts["adds_nothing"] += [dict(source=SID[k], published=SRC[SID[k]]["published"], note=v) for k, v in ADD22.items()]
facts["sources"] = dict(sorted(SRC.items(), key=lambda kv: SNO(kv[0])))

# every earlier fact is unchanged: the lists start with the old entries, the dictionaries hold them
for k in ("history_vintages", "prints", "guides", "dividends", "adds_nothing", "repurchase_prices"):
    assert json.loads(json.dumps(facts[k]))[:len(BASE[k])] == BASE[k], k
for k in ("sources", "one_off_tests"):
    assert all(json.loads(json.dumps(facts[k][x])) == y for x, y in BASE[k].items()), k
assert all(json.loads(json.dumps(facts[k])) == BASE[k] for k in ("splits", "company_names", "distributions", "events", "fiscal_calendar", "price_basis", "printed_prices", "rule_t"))
assert set(facts) == set(BASE)

out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_qcom_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        ok = fh.read() == out
    print("fact sheet matches" if ok else "fact sheet DIFFERS")
    sys.exit(0 if ok else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(DIVIDENDS)} dividends; new checklist {sum(map(len, CHECKLIST.values()))} strings")
for y in ("2022", "2023", "2024", "2025", "2026"):
    print(y, {k: ONE_OFF[y].get(k) for k in ("eps", "eps_without", "share_pct")}, [(x["eps_without"], x.get("share_pct")) for x in ONE_OFF[y].get("other_readings", [])])
for g in GUIDES[len(BASE["guides"]):]:
    print(g["published"], g["doc"], g.get("quarter"), g.get("yoy_pct"))
