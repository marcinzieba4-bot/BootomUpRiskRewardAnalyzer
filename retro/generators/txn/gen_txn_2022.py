#!/usr/bin/env python3
"""
Extend retro/facts/TXN.json (Texas Instruments Incorporated, Nasdaq: TXN, CIK 97476) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "TXN 2022-2026"). The constants, readers and helpers are those of gen_txn.py and its successors to gen_txn_2018.py, taken from their sources.

    python3 retro/tools/edgar.py index 97476 DIR
    python3 retro/tools/edgar.py fetch 97476 DIR --from 2021-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/txn/gen_txn_2022.py DIR       # -> retro/facts/TXN.json, DIR/checklist_2022.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_txn_2018.py writes. To rebuild from
nothing, run the generators in the order of their years, then this file. Asserted: revenue less every cost line equals operating profit in each
statement; each year-ago column equals that quarter's own release, without exception; the quarters add to the year within $3M of rounding; each Q4
release against the 10-K after it; the segments add to revenue; no year's listed one-off items reach half of its net income; the average prices of the
shares bought in each month of the 10-Ks' tables against that month's range. Only filings dated to 2026-12-18 are read.

From the 10-K for 2021 there is no five-year table: a 10-K supplies the three years of its statement of income, and an earlier year keeps the latest
10-K that reported it (the ACN FY21 rule). The free cash flow stays operating cash flow less capital expenditures; from 2025 the company also counts
the proceeds of incentives under the CHIPS Act, which the note names. The agreement of February 4, 2026 outlasts the 10-K filed two days later, which
repeats it (notes_since).

Quarter figures. No release prints an operating profit or an EPS without one-off items, so both sides are as reported; the cents a release gives for items
outside its outlook are quoted in the print's note. The words quoted from a release are its chief executive's first comment, at most two sentences, picked
by position.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_one, _two, _three, _four = (open(os.path.join(HERE, x), encoding="utf-8").read() for x in ("gen_txn.py", "gen_txn_2010.py", "gen_txn_2014.py", "gen_txn_2018.py"))
_part = lambda t, a, b: t[t.index(a):t.index(b, t.index(a))]
_run = lambda t, a, b, what: exec(compile(_part(t, a, b), what, "exec"), globals())
_run(_one, "import datetime as dt", "SOURCES = {}\n", "gen_txn.py (constants, sources, readers, prices)")
_run(_one, "pct = lambda a, b", "# ── rule T", "gen_txn.py (helpers)")
_run(_one, "REV_L, COR_L, GP_OI = ", "FIVE = {", "gen_txn.py (labels)")
_run(_one, "NEXT = {1:", "NOGAAP = ", "gen_txn.py (headings)")
_run(_two, "R8, MID, AN = ", "# ── the 2008-2009 sheet ──", "gen_txn_2010.py (sources)")
_run(_three, "NEW = {", "# ── the 2008-2013 sheet ──", "gen_txn_2014.py (sources)")
_run(_four, "REX = (", "# ── the 2008-2017 sheet ──", "gen_txn_2018.py (sources)")
_run(_two, 'RS_L = r"', "END = {", "gen_txn_2010.py (labels)")
_run(_two, "def opt(", "def lines(", "gen_txn_2010.py (optional lines)")
_run(_two, "def items(", "def add_print(", "gen_txn_2010.py (one-off lines)")
_run(_two, "PT_L, TX_L = ", "SEL5, IS = ", "gen_txn_2010.py (tax labels)")
_run(_two, "def annual(", "for y, (s, _) in VSRC", "gen_txn_2010.py (annual statements)")
_run(_two, "nt = lambda s, topic", "PLAN = ", "gen_txn_2010.py (notes)")
_run(_two, "PLAN = ", "NOTES = [", "gen_txn_2010.py (planned dividends)")
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "50d031fe49daf294f3d6695efda5c792d3bb24fbeabf2d28a898f69ca062bbac"
OLD_SRC = dict(SRC)
Q10 = ("tenq", "10-Q__*")
NEW = {
    "TI147": ("0000097476-22-000004", REX, f"Q4 and full-year 2021 {R8}", "the Q4 2021 print, the 2021 figures and the Q1 2022 outlook; the quarterly dividend of $1.15 declared"),
    "TI148": ("0000097476-22-000009", K10, "2021 Form 10-K", "the 2021 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI149": ("0000097476-22-000026", REX, f"Q1 2022 {R8}", "the Q1 2022 print and the Q2 2022 outlook"),
    "TI150": ("0000097476-22-000028", Q10, "Q1 2022 Form 10-Q", "the charges at the factory in Lehi, Utah"),
    "TI151": ("0000097476-22-000038", REX, f"Q2 2022 {R8}", "the Q2 2022 print and the Q3 2022 outlook"),
    "TI152": ("0000097476-22-000043", REX, "Form 8-K of September 15, 2022", "a further $15 billion of repurchases authorized; a dividend of $1.24 planned"),
    "TI153": ("0000097476-22-000047", REX, f"Q3 2022 {R8}", "the Q3 2022 print and the Q4 2022 outlook"),
    "TI154": ("0000097476-22-000048", Q10, "Q3 2022 Form 10-Q", "the investment tax credit for factories; the charges at the factory in Lehi, Utah"),
    "TI155": ("0000097476-23-000003", REX, f"Q4 and full-year 2022 {R8}", "the Q4 2022 print, the 2022 figures and the Q1 2023 outlook; the quarterly dividend of $1.24 declared"),
    "TI156": ("0000097476-23-000007", K10, "2022 Form 10-K", "the 2022 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI157": ("0000097476-23-000023", REX, f"Q1 2023 {R8}", "the Q1 2023 print and the Q2 2023 outlook"),
    "TI158": ("0000097476-23-000033", REX, f"Q2 2023 {R8}", "the Q2 2023 print and the Q3 2023 outlook"),
    "TI159": ("0000950103-23-013859", REX, "Form 8-K of September 21, 2023", "a dividend of $1.30 planned"),
    "TI160": ("0000097476-23-000039", REX, f"Q3 2023 {R8}", "the Q3 2023 print and the Q4 2023 outlook"),
    "TI161": ("0000097476-24-000004", REX, f"Q4 and full-year 2023 {R8}", "the Q4 2023 print, the 2023 figures and the Q1 2024 outlook; the quarterly dividend of $1.30 declared"),
    "TI162": ("0000097476-24-000007", K10, "2023 Form 10-K", "the 2023 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI163": ("0000097476-24-000020", REX, f"Q1 2024 {R8}", "the Q1 2024 print and the Q2 2024 outlook"),
    "TI164": ("0000097476-24-000021", Q10, "Q1 2024 Form 10-Q", "the gain on the sale of a property"),
    "TI165": ("0000097476-24-000029", REX, f"Q2 2024 {R8}", "the Q2 2024 print and the Q3 2024 outlook"),
    "TI166": ("0000097476-24-000036", REX, "Form 8-K of September 19, 2024", "a dividend of $1.36 planned"),
    "TI167": ("0000097476-24-000040", REX, f"Q3 2024 {R8}", "the Q3 2024 print and the Q4 2024 outlook"),
    "TI168": ("0000097476-24-000042", Q10, "Q3 2024 Form 10-Q", "the size of the incentives expected for factories"),
    "TI169": ("0000097476-25-000003", REX, f"Q4 and full-year 2024 {R8}", "the Q4 2024 print, the 2024 figures and the Q1 2025 outlook; the quarterly dividend of $1.36 declared"),
    "TI170": ("0000097476-25-000007", K10, "2024 Form 10-K", "the 2024 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI171": ("0000097476-25-000025", REX, f"Q1 2025 {R8}", "the Q1 2025 print and the Q2 2025 outlook"),
    "TI172": ("0000097476-25-000033", REX, f"Q2 2025 {R8}", "the Q2 2025 print and the Q3 2025 outlook"),
    "TI173": ("0000097476-25-000036", Q10, "Q2 2025 Form 10-Q", "the larger investment tax credit; the capital spending cycle"),
    "TI174": ("0000097476-25-000048", REX, "Form 8-K of September 18, 2025", "a dividend of $1.42 planned"),
    "TI175": ("0000097476-25-000056", REX, f"Q3 2025 {R8}", "the Q3 2025 print and the Q4 2025 outlook"),
    "TI176": ("0000097476-25-000060", Q10, "Q3 2025 Form 10-Q", "the restructuring charges and the planned closure of two factories"),
    "TI177": ("0000097476-26-000003", REX, f"Q4 and full-year 2025 {R8}", "the Q4 2025 print, the 2025 figures and the Q1 2026 outlook; the quarterly dividend of $1.42 declared"),
    "TI178": ("0001193125-26-036727", ("eightk", "EX-99.1__*"), "Form 8-K of February 4, 2026", "the agreement to buy Silicon Labs"),
    "TI179": ("0000097476-26-000059", K10, "2025 Form 10-K", "the 2025 history vintage; the business and industry sentences; the repurchase authorization; the exchange"),
    "TI180": ("0000097476-26-000097", REX, f"Q1 2026 {R8}", "the Q1 2026 print and the Q2 2026 outlook"),
    "TI181": ("0000097476-26-000148", REX, f"Q2 2026 {R8}", "the Q2 2026 print and the Q3 2026 outlook"),
    "TI182": ("0000097476-26-000152", Q10, "Q2 2026 Form 10-Q", "the loan arranged for the purchase of Silicon Labs; the capital spending expected for 2026"),
    "TI183": ("0000950103-26-014118", REX, "Form 8-K of September 17, 2026", "a dividend of $1.52 planned"),
    "TI184": ("0000097476-26-000165", REX, f"Q3 2026 {R8}", "the Q3 2026 print and the Q4 2026 outlook"),
}
SRC.update(NEW)

# ── the 2008-2021 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
sheet["sources"] = {s: v for s, v in sheet["sources"].items() if v["published"] < RANGE_START}
for key in ("history_vintages", "prints", "guides", "notes", "dividends", "events", "company_names", "exchanges"):
    sheet[key] = [x for x in sheet[key] if x["published"] < RANGE_START]
base_text = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, ("a 2008-2021 fact differs from gen_txn_2018.py's sheet", hashlib.sha256(base_text.encode()).hexdigest())
assert set(sheet["sources"]) == set(OLD_SRC)
_run(_four, "for sid, (acc, doc, title, supports) in NEW.items():", "# ── the prints ──", "gen_txn_2018.py (dates of the sources)")

# ── the prints ──
MNAME = {3: r"(?:March|Mar\.) 31, ", 6: "June 30, ", 9: r"(?:September|Sept\.) 30, ", 12: r"(?:December|Dec\.) 31, "}
END = {f"Q{n} FY{y % 100:02d}": f"{y}-{md}" for y in range(2020, 2027) for n, md in ((1, "03-31"), (2, "06-30"), (3, "09-30"), (4, "12-31"))}
Q, PR = {}, []
_run(_four, "def lines(s, i, n, bs):", "# the quarters of 2016 and 2017", "gen_txn_2018.py (statements, segments, comments)")
# the quarters of 2020 and 2021 that the first year-ago columns repeat, from their own releases (sources of the 2008-2021 sheet)
for q, s, n in (("Q4 FY20", "TI139", 4), ("Q1 FY21", "TI141", 2), ("Q2 FY21", "TI142", 2), ("Q3 FY21", "TI145", 2)):
    Q[q] = dict(lines(s, 0, n, 2), source=s)
    p0 = next(p for p in sheet["prints"] if p["quarter"] == q)
    assert (p0["raw"]["sales_m"], p0["raw"]["op_income_m"], p0["raw"]["inventory_m"], p0["eps_gaap"]) == (Q[q]["sales"], Q[q]["oi"], Q[q]["inv"], Q[q]["eps"]), q
CHECK.clear()
ASU = None      # no release of the range restates a year-ago column
_run(_four, "def add_print(q, s, note=None", "for a in (\n", "gen_txn_2018.py (a print)")
OUT_ = {"Q4 FY21": "a 4-cent net cost that was", "Q1 FY22": "a 2-cent benefit for items that were", "Q3 FY22": "a 2-cent benefit for items that were", "Q4 FY22": "an 11-cent benefit that was",
        "Q1 FY23": "a 3-cent benefit for items that were", "Q3 FY23": "a 5-cent benefit for items that were", "Q4 FY23": "a 3-cent benefit that was", "Q1 FY24": "a 10-cent benefit for items that were",
        "Q2 FY24": "a 5-cent benefit for items that were", "Q3 FY24": "a 3-cent benefit for items that were", "Q4 FY24": "a 2-cent benefit that was", "Q1 FY25": "a 5-cent benefit that was",
        "Q2 FY25": "a 2-cent benefit that was", "Q3 FY25": "a 10-cent reduction that was", "Q4 FY25": "a 6-cent reduction that was", "Q1 FY26": "a 5-cent benefit that was", "Q2 FY26": "a 5-cent benefit that was",
        "Q3 FY26": "a 1-cent reduction that was"}
RELS = ("TI147", "TI149", "TI151", "TI153", "TI155", "TI157", "TI158", "TI160", "TI161", "TI163", "TI165", "TI167", "TI169", "TI171", "TI172", "TI175", "TI177", "TI180", "TI181", "TI184")
for i, s in enumerate(RELS):
    q = f"Q{(i + 3) % 4 + 1} FY{21 + (i + 3) // 4}"
    if q in OUT_:
        add_print(q, s, f"Earnings per share included {OUT_[q]} not in the company's original guidance")
    else:
        add_print(q, s)
        assert not re.search(r"(?i)not in (?:the company.s|our) (?:original |prior )?(?:guidance|outlook)", load(s)), q
# the cents a share of items outside the outlooks, by quarter
CENTS = {q: int(re.search(r"(\d+)-cent", t)[1]) * (1 if "benefit" in t else -1) for q, t in OUT_.items()}

# ── full years: the vintages and the Q4 releases ──
VSRC = {2021: "TI148", 2022: "TI156", 2023: "TI162", 2024: "TI170", 2025: "TI179"}
Q4S = {2021: "TI147", 2022: "TI155", 2023: "TI161", 2024: "TI169", 2025: "TI177"}
STMT = r"Consolidated Statements of Income \| For Years Ended"
TAB, IS = {}, {}
for y, s in VSRC.items():
    e, sh = nums(s, "Diluted", 3, after=STMT), k(s, "Diluted", 3, after=STMT, nth=1)
    v = annual(s, 3, STMT)
    TAB[y] = {y - i: (e[i], v["rev"][i], float(sh[i])) for i in range(3)}
    ni = k(s, "Net income", 3, after=STMT)[0]
    ocf, cx = k(s, "Cash flows from operating activities", 3, after=STMT)[0], -k(s, "Capital expenditures", 3, after=STMT)[0]
    inc = k(s, r"Proceeds from U\.S\. CHIPS and Science Act \(CHIPS Act\) incentives", 3, after=STMT)[0] if y == 2025 else 0
    assert y == 2025 or not re.search(r"Proceeds from [^|]{0,60}incentives \|", load(s)), y
    IS[y] = dict(rev=v["rev"][0], revp=v["rev"][1], gp=v["rev"][0] - v["cor"][0], oi=v["oi"][0], pt=v["pt"][0], tax=v["tax"][0], ni=ni, ocf=ocf, capex=cx, inc=inc, restr=v["restr"][0], acq=v["acq"][0])
    assert IS[y]["pt"] - IS[y]["tax"] == ni and cx > 0 and k(s, r"Free cash flow \(non-GAAP\)", 2)[0] == ocf - cx + inc, y
    assert max(abs(IS[y]["restr"]), IS[y]["acq"], abs(IS[y]["restr"] + IS[y]["acq"])) < ni / 2, (y, "one-off items approach the year's net income: test the year")
    assert 0 <= ni / sh[0] - e[0] < 0.05, (y, "EPS")      # net income also goes to share awards
    for z in TAB[y]:                    # no 10-K of the range restates an earlier year's EPS or revenue
        for w in TAB:
            assert z not in TAB[w] or TAB[w][z] == TAB[y][z], (y, z)

FYA = {}
# each year's listed one-off items: to 2020 as the last vintage of the 2008-2021 sheet words them
ONE = {2000 + int(z): x for z, x in re.findall(r"FY(\d\d): (.*?)(?=; FY\d\d: |; no figure)", sheet["history_vintages"][-1]["normalization"])}
assert sorted(ONE) == list(range(2011, 2021))
CENTS |= {"Q1 FY21": 2, "Q2 FY21": 6}      # the prints of the 2008-2021 sheet
assert ["2-cent net benefit" in p["note"] for p in sheet["prints"] if p["quarter"] == "Q1 FY21"] == ["6-cent benefit" in p["note"] for p in sheet["prints"] if p["quarter"] == "Q2 FY21"] == [True]
NTH = {1: "first", 2: "second", 3: "third", 4: "fourth"}


def outside(y):
    """The items outside the year's outlooks, in words, from the quarters' own releases."""
    out = []
    for word, sg in (("benefits", 1), ("costs", -1)):
        w = [(j, abs(CENTS[f"Q{j} FY{y % 100}"])) for j in (1, 2, 3, 4) if CENTS.get(f"Q{j} FY{y % 100}", 0) * sg > 0]
        if w:
            a, b = [f"${c / 100:.2f}" for _, c in w], [NTH[j] for j, _ in w]
            join = lambda z: z[0] if len(z) == 1 else ", ".join(z[:-1]) + " and " + z[-1]
            out.append(f"{word if len(w) > 1 else 'a ' + word.rstrip('s')} outside the outlooks of {join(a)} a share in the {join(b)} quarter{'s' if len(w) > 1 else ''}")
    return "; " + " and ".join(out)


for y, s in Q4S.items():
    n, i = 4, 2
    x = lines(s, i, n, 0)
    x.update(pt=k(s, PT_L, n, after=IS_)[i], tax=k(s, TX_L, n, after=IS_)[i], revp=k(s, REV_L, n, after=IS_)[i + 1])
    assert (x["sales"], x["revp"], x["gp"], x["oi"], x["pt"], x["tax"], x["restr"], x["acq"]) == tuple(IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "restr", "acq")), (y, x, IS[y])
    assert (x["eps"], x["shares"]) == (TAB[y][y][0], TAB[y][y][2]), (y, x)
    for z in ("sales", "cor", "oi", "gp", "rd", "sga", "restr", "acq"):
        assert sum(Q[f"Q{j} FY{y % 100:02d}"][z] for j in (1, 2, 3, 4)) - x[z] in range(-3, 4), (y, z)      # rounding: at most $3M
    FYA[y] = x
    ONE[y] = (f"{items(x)} included" if items(x) else "no restructuring or acquisition charges") + outside(y)
_run(_four, "def fya(y, s):", "CYC = {", "gen_txn_2018.py (a Q4 release's full year)")

CYC = "The cyclical nature of the semiconductor market occasionally leads to significant and rapid increases and decreases in product demand"
# the rate a filing states as declared: the 10-Ks give yearly totals only, so the row of the Q4 release before them stands
RATE = {2020: 1.02, 2021: 1.15, 2022: 1.24, 2023: 1.30, 2024: 1.36, 2025: 1.42}
c_ = lambda x: f"{x:.2f}".lstrip("0")
DROW = {y: f"Cash dividends declared per common share | {c_(RATE[y])} | {c_(RATE[y - 1])}" for y in Q4S}
AUTH = {y: f"As of December 31, {y}, ${left} billion of stock repurchase authorizations remain, and no expiration date has been specified"
        for y, left in ((2021, "10.10"), (2022, "21.48"), (2023, "21.20"), (2024, "20.26"), (2025, "18.79"))}
ANALOG = {2021: "14.05", 2022: "15.36", 2023: "13.04", 2024: "12.16", 2025: "14.01"}
CHIP = "TI sells chips to the makers of electronic equipment"
GRID = {2021: "Grid infrastructure", 2022: "Grid infrastructure", 2023: "Grid infrastructure", 2024: "Energy infrastructure", 2025: "Energy infrastructure"}
CAR = "Hybrid, electric & powertrain systems"
SHOP = {2021: "website and e-commerce enhancements", 2022: "website and e-commerce enhancements", 2023: "website and e-commerce enhancements",
        2024: "website and e-commerce capabilities", 2025: "website and e-commerce capabilities"}
# the 10-K's words on capital spending and the credits for it
SPEND = {2021: ("we expect our capital expenditures to be higher than historical levels",),
         2022: ("With our planned capacity expansions, we expect capital expenditures and depreciation to increase",
                "We expect to receive the cash benefit associated with the investment tax credit for qualifying capital expenditures in future periods and to apply for other incentives provided by the legislation"),
         2023: ("our capital expenditures are expected to continue to be higher than historical levels", "In 2023, cost of revenue benefited by $45 million from the investment tax credit, recognized as a reduction of depreciation expense"),
         2024: ("our capital expenditures are expected to remain at elevated levels", "Cost of revenue benefited by $159 million and $45 million from the CHIPS Act incentives, recognized as a reduction of depreciation expense in 2024 and 2023, respectively"),
         2025: ("We are nearing the end of our six-year elevated capital expenditures cycle, and consistent with our capital management strategy, we are expecting to spend about $2 billion to $3 billion in 2026",)}


def themes(y):
    """The registry's themes that go live while the vintage is current, or before, read on the 10-K's own words."""
    doc, s = f"FY{y} 10-K", VSRC[y]
    has = lambda w: len(re.findall(w, load(s), re.I))
    assert not has(r"\bcloud\b") and not has("streaming") and not has(r"\bcoal\b|crude oil|natural gas|oil and gas") and not has("bitcoin|crypto|blockchain|digital currenc"), y
    assert not has(r"GLP-?1|obesity|weight.loss|semaglutide") and has(r"generative|\bAI\b|artificial intelligence|machine learning") == (2 if y > 2023 else 0), (y, has(r"generative|\bAI\b|artificial intelligence|machine learning"))
    assert has("e-commerce") == (1 if y > 2023 else 2), y
    need(s, GRID[y]), need(s, CAR), need(s, "Medical")
    ai = f"the {doc} contains no word on it" if y < 2024 else f"the {doc} names it only among the possible causes of a breach of information systems ('{need(s, 'use of artificial intelligence (AI) tools')}')"
    out = {"CLOUD": f"does not apply: the {doc} does not contain the word 'cloud', and TI sells the chips inside such equipment, none of the products in that scope",
           "ECOMMERCE": f"does not apply: the {doc} uses the word only of TI's own site for selling its chips ('{need(s, SHOP[y])}'); {CHIP} and runs no shops",
           "STREAMING": f"does not apply: the {doc} does not contain the word 'streaming'; {CHIP} and owns no networks",
           "ENERGY_TRANSITION": f"does not apply: the {doc} names no oil, gas or coal business, and it names '{GRID[y]}' and '{CAR}' among the uses of its chips",
           "EV": f"does not apply: TI makes no vehicles, powertrains or fuel, and the {doc} names '{CAR}' among the uses of its chips",
           "CRYPTO": f"does not apply: the {doc} contains no word on cryptocurrency or blockchain; {CHIP} and runs no payment network, bank or exchange",
           "GENAI": f"does not apply: {ai}; TI sells physical chips, no software seats, services, information or content"}
    if y > 2021:
        out["GLP1"] = f"does not apply: the {doc} contains no word on these drugs; medical equipment is one of many uses of its chips, and TI sells no food, drink or medical device of its own"
    return out


VINT = []
last = sheet["history_vintages"][-1]
LAB = {"TI115": "FY2016 10-K", "TI121": "FY2017 10-K", "TI128": "FY2018 10-K", "TI134": "FY2019 10-K", "TI140": "FY2020 10-K"} | {v_: f"FY{z} 10-K" for z, v_ in VSRC.items()}
for y in IS:
    s = VSRC[y]
    doc, f = f"FY{y} 10-K", f"FY{y % 100:02d}"
    val = {int(z): (last["eps_normalized"][z], last["revenue_usd_b"][z], last["diluted_shares_m"][z], last["eps_sources"][z]) for z in last["eps_normalized"]}
    for w in TAB:                       # each year from the latest 10-K that reports it
        if w <= y:
            for z, (e, rv, sh) in TAB[w].items():
                assert z not in val or (val[z][:2] == (e, round(rv / 1e3, 6)) and round(val[z][2]) == sh), (y, z, val[z], e, rv, sh)
                val[z] = (e, round(rv / 1e3, 6), sh, VSRC[w])
    val = {z: val[z] for z in range(y - 9, y + 1)}
    eps, rev, sh, es = ({str(z): v[i] for z, v in val.items()} for i in range(4))
    x, ds, rate = IS[y], Q4S[y], RATE[y]
    share = need(s, f"Our Analog segment generated ${ANALOG[y]} billion of revenue in {y}")
    comp = need(s, "we face significant global competition from dozens of large and small companies, including both broad-based suppliers and niche suppliers")
    need(s, CYC), need(ds, DROW[y]), need(s, AUTH[y])
    yr_ = need(s, f"Dividends declared and paid (${3 * RATE[y - 1] + rate:.2f} per share)")      # three quarters at the old rate and one at the new
    assert load(s).count(yr_) == 1, y
    need(s, "Common Stock, par value $1.00 | TXN | The Nasdaq Global Select Market")
    seg = []
    for n in ("Analog", "Embedded Processing", "Other"):
        a, b = k(s, "Revenue", 2, after=rf"{n} \(includes [^)]*\) {y} \| {y - 1} \| Change ")
        seg.append((n, a, b))
    assert (sum(z[1] for z in seg), sum(z[2] for z in seg)) == (x["rev"], x["revp"]), (y, seg)
    fcf = f"cash flows from operating activities {mil(x['ocf'])} less capital expenditures {mil(x['capex'])}"
    if x["inc"]:
        fcf += f"; the company's own figure adds {mil(x['inc'])} of incentives for its factories, {mil(x['ocf'] - x['capex'] + x['inc'])}"
    fcf += "; the 10-K: " + ", ".join(f"'{need(s, z)}'" for z in SPEND[y])
    VINT.append({
        "published": PUB[s], "sources": list(dict.fromkeys([s, ds] + list(es.values()))), "fy_label": f, "kind": "CYCLICAL",
        "why": f"'{share}'. CYCLICAL on its own words: '{CYC}'. '{comp}' ({doc})",
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": dict(es), "diluted_shares_m": sh, "shares_sources": dict(es), "fiscal_year_ends": {str(y): f"{y}-12-31"},
        "normalization": ("diluted EPS from continuing operations under U.S. GAAP, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(z) % 100:02d} {usd(e)} ({LAB[es[z]]})" for z, e in eps.items())
                          + "".join(f"; FY{z % 100:02d}: {ONE[z]}" for z in ONE if y - 10 < z <= y)
                          + "; no figure for a full year's EPS without such items is published"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{f} operating profit {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{f} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{f} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 4), "fcf_label": f, "fcf_note": fcf,
        "dividend_annual": round(rate * 4, 4), "dividend_note": f"${rate:.2f} a quarter (Q4 {f} release)",
        "cash_return_text": f"dividend of ${rate:.2f} a quarter: '{DROW[y]}' (Q4 {f} release); on share repurchases: '{AUTH[y]}' ({doc})",
        "business_line": "analog and embedded processing semiconductors",
        "groups": [[n, round(a / 1e3, 6), r1(pct(b, a))] for n, a, b in sorted(seg, key=lambda z: -z[1])], "groups_basis": f"{f} revenue by segment ({doc})",
        "company": "Texas Instruments Incorporated", "exchange": "Nasdaq", "symbol": "TXN", "pe_window_start": "2003-01-01", "theme_reads": themes(y)})
VINT[-1]["notes_since"] = "2026-02-03"      # the agreement of February 4, 2026 is no annual fact: the 10-K filed two days later repeats it, so its note stands
need("TI179", "As announced on February 4, 2026, we have entered into a definitive agreement to acquire Silicon Labs for $231.00 per share in an all-cash transaction")
assert PUB["TI178"] == "2026-02-04" and PUB["TI179"] == "2026-02-06" and not [s for s in NEW if "2026-02-03" <= PUB[s] <= "2026-02-06" and s not in ("TI178", "TI179")]
# the 10-K for 2021 is current when GENAI goes live, the one for 2022 when GLP1 does
assert PUB[VSRC[2021]] < "2022-11-30" < PUB[VSRC[2022]] < "2023-08-08" < PUB[VSRC[2023]]

# ── the outlooks: one range a quarter, in the release ──
GUIDES = []
CONT = "We continue to expect our {} effective tax rate to be about {}"
MORE = {
    "TI147": ("We expect our 2022 annual operating tax rate to be about 14%",),
    "TI149": ("This outlook comprehends an impact due to reduced demand from COVID-19 restrictions in China", "We continue to expect our 2022 annual operating tax rate to be about 14%"),
    "TI151": ("We expect our 2022 effective tax rate to be about 14%",), "TI153": (CONT.format(2022, "14%"),),
    "TI155": ("We now expect our 2023 annual effective tax rate to be about 13% to 14%",),
    "TI157": (CONT.format(2023, "13% to 14%"),), "TI158": (CONT.format(2023, "13% to 14%"),), "TI160": (CONT.format(2023, "13% to 14%"),),
    "TI161": ("We now expect our 2024 effective tax rate to be about 13%",),
    "TI163": ("We continue to expect our effective tax rate to be about 13%",), "TI165": ("We continue to expect our effective tax rate to be about 13%",),
    "TI167": ("We continue to expect our fourth quarter effective tax rate to be about 13%",), "TI169": ("We now expect our 2025 effective tax rate to be about 12%",),
    "TI171": ("in second quarter, we now expect our effective tax rate to be about 12% to 13%",),
    "TI172": ("which does not include changes related to recently enacted U.S. tax legislation",),
}
WORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
_run(_four, "for p in PR:\n    s = p[\"source\"]", "# the 8-K of July 17, 2018 (a change", "gen_txn_2018.py (outlooks)")
assert len(GUIDES) == len(PR) == 20
GUIDES.sort(key=lambda g: g["published"])

# ── dividends as declared, and notes ──
DIVIDENDS = [{"published": PUB[s], "source": s, "quarterly": RATE[y], "note": f"${RATE[y]:.2f} a quarter: '{need(s, DROW[y])}'"} for y, s in Q4S.items()]
RAISE = "today said it will raise its quarterly cash dividend "
NOTES = [
    nt("TI150", "action", "", "During the first quarter of 2022, restructuring charges/other included $66 million related to integration charges at our Lehi, Utah, manufacturing facility"),
    nt("TI152", "buyback", "on September 15, 2022 the board ", "authorized the company to repurchase an additional $15 billion of its common stock over time"),
    nt("TI152", "dividend", PLAN, RAISE + "8%, from $1.15 per share to $1.24, or $4.96 annualized"),
    nt("TI154", "action", "", "For qualifying capital expenditures in the U.S., we expect to receive the cash benefit associated with the 25% investment tax credit that was established under the CHIPS Act in future periods"),
    nt("TI154", "action", "", "During the third quarter and first nine months of 2022, restructuring charges/other included $77 million and $209 million, respectively, related to integration charges at our Lehi, Utah, manufacturing facility"),
    nt("TI159", "dividend", PLAN, RAISE + "5%, from $1.24 per share to $1.30, or $5.20 annualized"),
    nt("TI164", "action", "", "During the first quarter of 2024, restructuring charges/other was a credit of $124 million primarily due to a gain on the sale of a property"),
    nt("TI166", "dividend", PLAN, RAISE + "5%, from $1.30 per share to $1.36, or $5.44 annualized"),
    nt("TI168", "action", "", "We expect to receive an estimated $6 billion to $8 billion through 2034 from the U.S. Department of Treasury’s investment tax credit for qualified U.S. manufacturing investments"),
    nt("TI173", "action", "", "an increase to the CHIPS Act ITC from 25% to 35% for qualifying manufacturing investments placed in service after December 31, 2025"),
    nt("TI173", "action", "", "We are now mostly through a six-year elevated capital expenditures cycle, and consistent with our capital management strategy, we are currently evaluating our capital expenditure levels to determine if they will "
       "remain at elevated levels in 2026 and beyond, dependent on revenue and growth expectations"),
    nt("TI174", "dividend", PLAN, RAISE + "4%, from $1.36 per share to $1.42, or $5.68 annualized"),
    nt("TI176", "action", "", "we recognized $85 million of restructuring charges related to efforts to drive operational efficiencies to support our long-term strategy, including the planned closures of our two remaining factories with 150mm production"),
    nt("TI178", "action", "", "Texas Instruments will acquire Silicon Labs for $231.00 per share in an all-cash transaction, representing a total enterprise value of approximately $7.5 billion"),
    nt("TI179", "action", "on that purchase, ", "Silicon Labs stockholders will receive $231.00 in cash for each share of Silicon Labs common stock they hold at the time of closing, which is currently expected to close in the first half of 2027, "
       "subject to receipt of regulatory approvals and other customary closing conditions, including approval by Silicon Labs stockholders"),
    nt("TI182", "action", "", "In June 2026, we entered into a 364-day delayed draw term loan credit facility for borrowings up to $5 billion to support the Silicon Labs acquisition consideration and related transaction expenses"),
    nt("TI183", "dividend", PLAN, RAISE + "7%, from $1.42 per share to $1.52, or $6.08 annualized")]
for s in ("TI152", "TI159", "TI166", "TI174", "TI183"):
    assert re.search("(?i)contingent upon formal declaration by the board of directors", load(s)), s

# ── prices: the average price paid in each month of the 10-Ks' fourth-quarter tables against that month's range ──
AV = 0
for y, s in VSRC.items():
    for mo, name in ((10, "October"), (11, "November"), (12, "December")):
        m = re.search(rf"{name} 1(?:, {y} through {name} \d\d| - \d\d), {y} \| [\d,]+ \| ([\d.]+) \|", load(s))
        c = [PX[z] for z in DAYS if z[:7] == f"{y}-{mo}"]
        assert min(x[1] for x in c) <= float(m[1]) <= max(x[0] for x in c), (y, name, m[1])
        AV += 1
print(f"price checks: {AV} average prices paid in a month, each inside that month's range")

for key, new in (("history_vintages", VINT), ("prints", PR), ("guides", GUIDES), ("notes", NOTES), ("dividends", DIVIDENDS)):
    assert all(RANGE_START <= x["published"] <= RANGE_END for x in new), key
    assert [x["published"] for x in new] == sorted(x["published"] for x in new), key
    sheet[key] = sheet[key] + new
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(sheet))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(NEW)} new sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} guides, {len(NOTES)} notes, {len(DIVIDENDS)} dividends, {sum(map(len, CHECK.values()))} strings on the checklist")
