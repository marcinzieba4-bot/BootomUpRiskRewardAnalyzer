#!/usr/bin/env python3
"""Extend retro/facts/BKNG.json to 2022-2026 from the filings of Booking Holdings Inc.: the last range.

Runs gen_bkng_2018.py first (which runs the three before it: the 2008-2021 sheet, rebuilt from the filings), asserts that the committed sheet
still holds every one of those facts unchanged, and appends the facts published from 2022-01-01 to 2026-12-18: the releases of Q4 2021 to
Q3 2026, the FY2021-FY2025 10-Ks, the revenue guides (constant currency; none in numbers before the Q2 2025 release), the dividends (the first
with the Q4 2023 release) and the 25-for-one split effective 2026-04-06. Only filings accepted on or before 2026-12-18 are read.

    python3 retro/tools/edgar.py index 1075531 <dir>
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2006-10-01 --to 2026-12-18 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2019-05-01 --to 2020-05-31 --forms 10-Q
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2025-04-01 --to 2026-12-18 --forms 10-Q
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 1999-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 424B4

    python3 -I retro/generators/bkng/gen_bkng_2022.py --filings <dir> [--out retro/facts/BKNG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bkng_2022.json

From the Q4 2024 release the exhibit is a set of slides whose text EDGAR carries as one line a page, without table rows. flat() reads a labelled
row from that line; every statement figure read so is asserted equal to the row of the 10-Q or 10-K filed the same evening.
"""
import argparse
import datetime as dt
import glob
import importlib.util
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
SHEET = os.path.join(REPO, "retro", "facts", "BKNG.json")

# ── the 2008-2021 sheet, rebuilt by its own generators into a temporary file ──
_tmp = tempfile.mkdtemp()
_argv, sys.argv = sys.argv, ["gen_bkng_2018.py", "--filings", SP, "--out", os.path.join(_tmp, "b.json"), "--checklist", os.path.join(_tmp, "c.json")]
_spec = importlib.util.spec_from_file_location("gen_bkng_2018", os.path.join(HERE, "gen_bkng_2018.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
sys.argv = _argv
G = P.G
with open(os.path.join(_tmp, "b.json"), encoding="utf-8") as fh:
    FACTS = json.load(fh)
G.CUT = "2026-12-18"
G.CHECK.clear()             # this batch's own checklist
OLD_CUT = "2021-12-31"
upto = P.P.upto
with open(SHEET, encoding="utf-8") as fh:
    assert upto(json.load(fh), OLD_CUT) == upto(FACTS, OLD_CUT), "a fact of 2008-2021 differs from the committed sheet"

text, quote, row, rows, num, pub, src, pct1, sentence, split_neg = (G.text, G.quote, G.row, G.rows, G.num, G.pub, G.src, G.pct1, G.sentence, P.split_neg)
SOURCES, TDAYS, CLOSE, CHECK = G.SOURCES, G.TDAYS, G.CLOSE, G.CHECK

# ── sources, in the order they were published ──
ACC = {"F2021": "0001075531-22-000008", "F2022": "0001075531-23-000016", "F2023": "0001075531-24-000014", "F2024": "0001075531-25-000010",
       "F2025": "0001075531-26-000009"}
REL = {"Q4 2021": ("0001075531-22-000006", "PC90"), "Q1 2022": ("0001075531-22-000020", "PC92"), "Q2 2022": ("0001075531-22-000031", "PC93"),
       "Q3 2022": ("0001075531-22-000042", "PC94"), "Q4 2022": ("0001075531-23-000012", "PC95"), "Q1 2023": ("0001075531-23-000029", "PC97"),
       "Q2 2023": ("0001075531-23-000045", "PC98"), "Q3 2023": ("0001075531-23-000060", "PC99"), "Q4 2023": ("0001075531-24-000011", "PC100"),
       "Q1 2024": ("0001075531-24-000026", "PC102"), "Q2 2024": ("0001075531-24-000039", "PC103"), "Q3 2024": ("0001075531-24-000047", "PC104"),
       "Q4 2024": ("0001075531-25-000009", "PC105"), "Q1 2025": ("0001075531-25-000021", "PC107"), "Q2 2025": ("0001075531-25-000035", "PC108"),
       "Q3 2025": ("0001075531-25-000050", "PC109"), "Q4 2025": ("0001075531-26-000008", "PC110"), "Q1 2026": ("0001075531-26-000024", "PC113"),
       "Q2 2026": ("0001075531-26-000036", "PC114"), "Q3 2026": ("0001075531-26-000044", "PC115")}
SPLIT8K = "0000950157-26-000465"
SID = {k: src(s, ACC[k], f"Booking Holdings FY{k[1:]} 10-K", f"history vintage FY{k[1:]}; the 'why'")
       for k, s in (("F2021", "PC91"), ("F2022", "PC96"), ("F2023", "PC101"), ("F2024", "PC106"), ("F2025", "PC111"))}
GUIDED = [q for q in REL if REL[q][0] >= "0001075531-25-000030"]
DIVS = {"Q4 2023": 8.75, "Q4 2024": 9.60, "Q4 2025": 10.50, "Q1 2026": 0.42}          # each rate's first release (asserted below)
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"Booking Holdings {qq} earnings release (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet, statistical data (gross bookings, room nights)"
        + (", guidance" if qq in GUIDED else "") + (", the quarterly dividend" if qq in DIVS else ""))
SPLITS = src("PC112", SPLIT8K, "Booking Holdings 8-K on the twenty-five-for-one stock split", "the split and its first trading day")
D = {k: G.path(a, "10-K__*.rows.txt") for k, a in ACC.items()}
R = {qq: G.path(acc, "EX-99*.rows.txt") for qq, (acc, _) in REL.items()}
order = [SOURCES[f"PC{i}"]["published"] for i in range(90, 116)]
assert order == sorted(order), order
FLAT = {qq for qq in REL if len(text(R[qq])[1]) < 30}
assert FLAT == set(list(REL)[list(REL).index("Q4 2024"):])

# ── the split: effective on the first trading day at the split price, which is also the day its 8-K counts from (accepted after the close
# of Thursday 2026-04-02; Friday was Good Friday) ──
fx = G.fx
_s = G.path(SPLIT8K, "8-K__*.rows.txt")
SPLIT = {"published": pub(SPLIT8K)[0], "source": SPLITS, "effective": "2026-04-06", "ratio": 25, "label": "25-for-one",
         "quote": quote(_s, "Trading is expected to commence on a split-adjusted basis at market open on Monday, April 6, 2026."),
         "note": "'" + quote(_s, "On April 2, 2026, Booking Holdings Inc. (the “Company”) filed an amendment to its Restated Certificate of Incorporation with "
                                 "the Delaware Secretary of State to effect the previously announced twenty-five-for-one forward stock split of the Company’s common stock")
                 + "' (the 8-K of 2026-04-02, accepted after the close); effective on Yahoo's split date, 2026-04-06, the first trading day at the "
                   "post-split price; a per-share figure published before it is divided by 25 and a share count multiplied by 25 (the on_basis "
                   "helper, each figure by its own filing's date)"}
assert SPLIT["published"] == SPLIT["effective"] and fx == 25
assert G.retro_tool.split_factor(G.chart, "2026-04-02") == 25 and G.retro_tool.split_factor(G.chart, "2026-04-06") == 1

# ── prices as traded: each month's average repurchase price in the 10-Ks and two 10-Qs lies between that month's low and high ──
MON = {m: i for i, m in enumerate(("January February March April May June July August September October November December").split(), 1)}
_q, _off = G.chart["indicators"]["quote"][0], G.chart["meta"]["gmtoffset"]
HILO = {dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat(): (h, lo)
        for t, h, lo in zip(G.chart["timestamp"], _q["high"], _q["low"]) if h is not None and lo is not None}
PRICE_CHECKS = 0
for f, basis in [(D["F2022"], 25), (D["F2023"], 25), (D["F2024"], 25), (D["F2025"], 25), (G.path("0001075531-26-000025", "10-Q__*.rows.txt"), 1),
                 (G.path("0001075531-26-000045", "10-Q__*.rows.txt"), 1)]:
    for ln in text(f)[1]:
        m = re.match(r"([A-Z][a-z]+) 1, (20\d\d) [–—] \| ([\d,]+) \| (?:\(\d\) ?)+\| ([\d,.]+) \|", ln)
        if m and m.group(1) in MON:
            span = [v for d, v in HILO.items() if d[:7] == f"{m.group(2)}-{MON[m.group(1)]:02d}"]
            avg, hi, lo = num(m.group(4)), max(v[0] for v in span) * basis, min(v[1] for v in span) * basis
            assert lo - 0.51 <= avg <= hi + 0.51, (f, ln, lo, hi)
            PRICE_CHECKS += 1
assert PRICE_CHECKS == 18, PRICE_CHECKS

# ── a slide page's text: a labelled row's values, the exact words kept ──
VAL = r"(?:\$ ?)?(?:\([\d,]*\.?\d+\)|[\d,]*\.?\d+|—)(?: ?%)?"


def flat(p, label, n, page):
    """(values, the words as printed) of the first `label` followed by n values on the page that holds `page` (a regex)."""
    pages = [ln for ln in text(p)[1] if re.search(page, ln)]
    assert len(pages) == 1, (p, page, len(pages))
    m = re.search(rf"(?:{label})((?: {VAL}){{{n}}})(?= |$)", re.sub(r"\s+", " ", pages[0]))
    assert m, (p, label, n)
    quote(p, m.group(0))
    vals = [num(re.sub(r"[ $%]", "", x)) for x in re.findall(VAL, m.group(1))]
    assert len(vals) == n, (p, label, vals)
    return vals, m.group(0)


STP, BSP, STATP, RECP = "Merchant revenues .*Total operating expenses", "Consolidated Balance Sheets", "Units Sold Room Nights", "RECONCILIATION OF NET INCOME TO ADJUSTED NET INCOME"
PRE = r"^(Booking Holdings Inc\.)?(UNAUDITED )?CONSOLIDATED "
STMT, BAL = PRE + "STATEMENTS OF OPERATIONS", PRE + "BALANCE SHEETS"
QCOL = r"[1-4]Q\d\d|FY \d{4}"


def stats_rows(p):
    """The statistical data by column label ('1Q22'): gross bookings and total revenues in $ millions, room nights in millions, and the unit
    the bookings are rounded to ($ thousands)."""
    lines = [split_neg(x) for x in text(p)[1]]
    raw = text(p)[1]
    i = next(k for k in range(len(lines)) if lines[k].strip() == "Statistical Data")
    bn = lines[i + 1].startswith("Units Sold in millions and Gross Bookings and Total Revenues in billions")
    assert bn or lines[i + 1].startswith("In millions"), (p, lines[i + 1])
    out, cols = {}, None
    want = {"nights": "Room Nights", "bookings": "Total", "rev": "Total Revenues"}
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        q = [c for c in cells if re.fullmatch(QCOL, c)]
        if len(q) >= 9:
            cols = q
            CHECK.setdefault(p, []).append(raw[k])
        for key, lab in want.items():
            if key not in out and cols and cells[0] == lab and len(cells) == len(cols) + 1:
                f = 1000 if bn and key != "nights" else 1
                out[key], out[key + "_row"] = dict(zip(cols, [round(num(c) * f, 1) for c in cells[1:]])), raw[k]
                j = next(j for j in range(k + 1, len(lines)) if re.match(r"(Total|Year/Year[^|]*) \|", lines[j]) and lines[j].count("|") == len(cols))
                out[key + "_pct"], out[key + "_pct_row"] = dict(zip(cols, map(num, [c.strip() for c in lines[j].split("|")][1:]))), raw[j]
                if key != "nights":
                    assert re.match(r"Constant[ -][Cc]urrency", lines[j + 1]), (p, lines[j + 1])
                    out[key + "_lc"], out[key + "_lc_row"] = dict(zip(cols, map(num, [c.strip() for c in lines[j + 1].split("|")][1:]))), raw[j + 1]
    return out, cols, 100000 if bn else 1000


def stats_flat(p):
    page = re.sub(r"\s+", " ", next(ln for ln in text(p)[1] if re.search(STATP, ln)))
    cols = re.findall(QCOL, page.split("Units Sold Room Nights")[0])
    assert len(cols) in (9, 10) and "Gross Bookings and Total Revenues in billions" in text(p)[0], (p, cols)
    foot = r"(?: ?\(\d\)(?! ?%))?"                 # a footnote mark after a label or a value, never a value: a negative one ends in %
    out, v = {}, rf"((?: {VAL}{foot}){{{len(cols)}}})"
    for key, lab in (("nights", "Room Nights"), ("bookings", "Total Gross Bookings"), ("rev", "Total Revenues")):
        m = re.search(rf"{lab}{v} Year/Year [A-Z][A-Za-z() ]*?{v}(?: Constant[- ]currency Basis{foot}{v})?", page)
        assert m and (m.group(3) or key != "bookings"), (p, key)
        quote(p, m.group(0))
        vals = [[num(re.sub(r"[ $%]", "", x)) for x in re.findall(VAL, re.sub(foot[3:-2], "", g))] for g in m.groups() if g]
        assert all(len(x) == len(cols) for x in vals), (p, key, vals)
        f = 1 if key == "nights" else 1000
        out[key], out[key + "_pct"], out[key + "_row"] = dict(zip(cols, [round(x * f, 1) for x in vals[0]])), dict(zip(cols, vals[1])), m.group(0)
        if key == "bookings":
            out[key + "_lc"] = dict(zip(cols, vals[2]))
    return out, cols, 100000


def stats(qq):
    out, cols, unit = (stats_flat if qq in FLAT else stats_rows)(R[qq])
    out["cols"], out["bookings_unit_k"] = [c for c in cols if c[0] != "F"], unit
    out["rows"] = [v for k, v in out.items() if k.endswith("_row")]
    CHECK.setdefault(R[qq], []).extend(out["rows"] if qq not in FLAT else [])
    return out


# ── what the release's own reconciliation leaves out of its non-GAAP net income, but for the amortization, the tax effect and rounding:
# the quarter's items for the note, the year's for the one-off tests ──
RECUR_ROW = r"Amortization of intangible assets|Tax impact|Net income|Debt discount amortization"


def recon(qq):
    """[(label, values)] of the net income reconciliation, $ millions; the last two columns of a Q4 release are the years."""
    p, q = R[qq], int(qq[1])
    n = 2 if q == 1 else 4
    out = []
    if qq in FLAT:
        page = re.sub(r"\s+", " ", next(ln for ln in text(p)[1] if RECP in ln))
        page = page[page.index(RECP):]
        page = page[:page.index("Adjusted Net income $")]
        for part in re.split(r" (?=\([a-z]\) )", page)[1:]:
            m = re.fullmatch(rf"\([a-z]\) (.*?)((?: {VAL}){{{n}}}) ?", part)
            assert m, (qq, part)
            quote(p, m.group(0).strip())
            out.append((m.group(1), [num(re.sub(r"[ $%]", "", x)) for x in re.findall(VAL, m.group(2))]))
    else:
        ls = text(p)[1]
        i = next(k for k in range(len(ls)) if re.match(r"^RECONCILIATION OF NET (INCOME|LOSS).* TO (NON-GAAP|ADJUSTED) NET", ls[k]))
        end = next(k for k in range(i, len(ls)) if re.match(r"(Non-GAAP|Adjusted) Net (income|loss)", ls[k], re.I))
        for ln in ls[i:end]:
            cells = [c.strip() for c in split_neg(ln).split("|")]
            if re.fullmatch(r"\([a-z]\)", cells[0]):
                assert len(cells) == n + 2, (qq, ln)
                CHECK.setdefault(p, []).append(ln)
                out.append((cells[1], [num(c) for c in cells[2:]]))
    assert len(out) >= 4, (qq, out)
    return [(lab, v) for lab, v in out if not re.match(RECUR_ROW, lab)]


def items(qq, col):
    """The items of one column as words: '… $276M' for a charge, '… $(240)M' for a gain."""
    f = lambda x: f"${x:,.0f}M" if x > 0 else f"$({-x:,.0f})M"
    w = lambda lab: re.sub(r"(?<=[a-z])- (?=[a-z])", "-", lab if lab.startswith("FTC") else lab[0].lower() + lab[1:])      # (a slide's line break)
    return ", ".join(f"{w(lab)} {f(v[col])}" for lab, v in recon(qq) if v[col])


IMPAIRED = {"Q3 2025": 457}


def note_text(qq, p):
    q, fy = int(qq[1]), int(qq[3:])
    out = [f"GAAP items the release's non-GAAP net income leaves out besides amortization and taxes (a gain in parentheses): {items(qq, 0) or 'none'}; a "
           f"year earlier: {items(qq, 1) or 'none'}",
           "the statements present no cost of revenues or gross profit, so the gross margin has no value (the signal scores BASE) and advertising is set "
           "against total revenues"]
    if qq == "Q3 2025":
        quote(p, "the Company recorded an impairment charge of $457 million related to KAYAK’s goodwill and certain intangible assets")
        out += ["the operating income holds the $457 million impairment of KAYAK's goodwill and intangible assets; no filing states an operating income "
                "excluding only it, so the operating margin keeps it"]
    if qq == "Q3 2026":
        out += ["'" + quote(p, "The Company recorded a reduction in revenue of $900 million and accrued a loss of $100 million related to an FTC matter") + "' "
                "(the release): revenues, operating income and EPS are GAAP with it, as in every print of the series; the release's Adjusted Revenue without "
                f"it is ${flat(p, 'Adjusted revenue', 4, 'RECONCILIATION OF TOTAL REVENUES TO ADJUSTED REVENUE')[0][0]:,.0f}M",
                "the year-ago quarter's operating income holds the $457 million impairment"]
    return out


PREV = dict(P.PREV)
TENQ = {"Q1 2025": "0001075531-25-000024", "Q2 2025": "0001075531-25-000036", "Q3 2025": "0001075531-25-000051", "Q1 2026": "0001075531-26-000025",
        "Q2 2026": "0001075531-26-000037", "Q3 2026": "0001075531-26-000045"}
NO_STI = ([0.0, 0.0], "no short-term investments on the balance sheet")
CROSS = 0
PRINTS = []
for qq, (acc, sid) in REL.items():
    q, fy = int(qq[1]), int(qq[3:])
    p = R[qq]
    pubd, when = pub(acc)
    st = stats(qq)
    c, ya, pq = f"{q}Q{fy % 100:02d}", f"{q}Q{fy % 100 - 1:02d}", (f"{q - 1}Q{fy % 100:02d}" if q > 1 else f"4Q{fy % 100 - 1:02d}")
    assert st["cols"][-1] == c and st["cols"][-5] == ya and st["cols"][-2] == pq, (qq, st["cols"])
    n = 2 if q == 1 else 4
    post = pubd >= SPLIT["effective"]
    if qq in FLAT:
        page = re.sub(r"\s+", " ", next(ln for ln in text(p)[1] if re.search(STP, ln)))
        hdr = [re.match(r".*?(?= Merchant revenues| \(unaudited\))", page).group(0).strip()]
        assert re.search(rf"Three Months Ended {G.MONTH[q]}.* {fy} {fy - 1}", hdr[0]), (qq, hdr)
        quote(p, hdr[0])
        assert "In millions" in page
        g = lambda lab, scale=1000: (lambda r: ([x * scale for x in r[0]], r[1]))(flat(p, lab, n, STP))
        b = lambda lab: flat(p, lab, 2, BSP)
        s = {"rev": g("Total revenues"), "oi": g("Operating income"), "pti": g("Income before income taxes"), "tax": g("Income tax expense"),
             "adv": g("Marketing expenses"), "eps": g("Net income applicable to common stockholders per diluted common share", 1),
             "shares": g(r"Weighted-average number of diluted common shares outstanding(?: \(in 000's\))?", 1000 if post else 1),
             "cash": b("Cash and cash equivalents")}
        sti = b(r"Short-term investments \([^)]*\)") if "Short-term investments" in text(p)[0] else NO_STI
        debt = {"short_term_debt": b("Short-term debt"), "long_term_debt": b("Long-term debt")}
        # the same figures in the tables of the 10-Q or 10-K filed that evening
        t = G.path(TENQ[qq], "10-Q__*.rows.txt") if q < 4 else D[f"F{fy}"]
        col = 0 if q < 4 else 2
        for key, lab, k in (("rev", "Total revenues", 1000), ("oi", "Operating income", 1000), ("pti", "Income before income taxes", 1000),
                            ("adv", "Marketing expenses", 1000), ("tax", "Income tax expense", 1000),
                            ("eps", "Net income applicable to common stockholders per diluted common share", 1),
                            ("shares", r"Weighted-average number of diluted common shares outstanding.*", 1000 if post else 1)):
            got = [r[0] for r in rows(t, lab)]
            assert any(abs(x[0] * k - s[key][0][col]) < 0.001 and abs(x[1] * k - s[key][0][col + 1]) < 0.001 for x in got if len(x) > 1), (qq, key, got, s[key])
            CROSS += 1
        for lab, v in (("Cash and cash equivalents", s["cash"]), ("Short-term debt", debt["short_term_debt"]), ("Long-term debt", debt["long_term_debt"])):
            assert any(x[0][:2] == v[0] for x in rows(t, lab)), (qq, lab, v[0])
            CROSS += 1
        s["sti"] = sti
    else:
        lines = text(p)[1]
        i = next(j for j in range(len(lines)) if re.search(STMT, lines[j]))
        assert "millions" in lines[i] + lines[i + 1], qq
        hdr = [ln for ln in lines[i + 1:i + 9] if re.search(r"Months Ended|Year Ended|^\d{4}", ln)]
        assert "Three Months Ended" + G.MONTH[q] in hdr[0].replace("Ended ", "Ended") and re.match(rf"^{fy} \| {fy - 1}(?!\d)", hdr[1]), (qq, hdr)
        CHECK.setdefault(p, []).extend(hdr[:2] + [lines[i]])

        def g(lab, scale=1000):
            v, ln = row(p, lab, anchor=STMT)
            assert len(v) == n, (qq, lab, v)
            return [x * scale for x in v], ln
        s = {"rev": g("Total revenues"), "oi": g(r"Operating (income|loss|\(loss\) income|income \(loss\))"),
             "pti": g(r"(Income|Loss|\(Loss\) income|Income \(loss\)) before income taxes"),
             "tax": g(r"Income tax (expense|benefit|\(benefit\) expense|expense \(benefit\))"), "adv": g("Marketing expenses"),
             "eps": g(r"Net (income|loss|income \(loss\)|\(loss\) income) applicable to common stockholders per diluted common share", 1),
             "shares": g(r"Weighted[ -]average number of diluted common shares outstanding( \(in 000's\))?", 1),
             "cash": row(p, "Cash and cash equivalents", anchor=BAL),
             "sti": (row(p, "Short-term investments.*", anchor=BAL, stop=STMT) if rows(p, "Short-term investments.*", anchor=BAL, stop=STMT) else NO_STI)}
        assert not rows(p, "Gross profit|Convertible debt", anchor=BAL), qq
        debt = {"short_term_debt": row(p, "Short-term debt", anchor=BAL), "long_term_debt": row(p, "Long-term debt", anchor=BAL)}
    v = lambda key, j=0: s[key][0][j]
    ago, prev_q = f"Q{ya[0]} 20{ya[2:]}", f"Q{pq[0]} 20{pq[2:]}"
    assert v("rev", 1) == PREV[ago], (qq, "the year-ago quarter's revenues were restated", v("rev", 1), PREV[ago])
    base, prevq, PREV[qq] = v("rev", 1), PREV[prev_q], v("rev")
    ru = 0.51 if st["bookings_unit_k"] == 1000 else 51
    assert abs(v("rev") / 1000 - st["rev"][c]) <= ru and abs(pct1(base, v("rev")) - st["rev_pct"][c]) < 0.11, (qq, pct1(base, v("rev")), st["rev_pct"][c])
    adv = s["adv"][0]
    raw = {"sales_k": v("rev"), "sales_prior_k": base, "sales_prev_q_k": prevq, "gross_profit_k": None, "gross_profit_prior_k": None,
           "op_income_k": v("oi"), "op_income_prior_k": v("oi", 1), "pretax_k": v("pti"), "advertising_k": adv[0], "advertising_prior_k": adv[1],
           "bookings_k": round(st["bookings"][c] * 1000, 1), "bookings_prior_k": round(st["bookings"][ya] * 1000, 1),
           "nights_k": round(st["nights"][c] * 1000, 1), "nights_prior_k": round(st["nights"][ya] * 1000, 1), "nights_unit_k": 1000,
           "cash_k": v("cash") * 1000, "sti_k": v("sti") * 1000, "convertible_debt_k": 0.0}
    if st["bookings_unit_k"] != 1000:
        raw["bookings_unit_k"] = st["bookings_unit_k"]           # (from the Q4 2023 release) $0.1 billion
    for key, got in debt.items():
        raw[key + "_k"] = got[0][0] * 1000
    raw["bookings_stated_pct"], raw["nights_stated_pct"] = st["bookings_pct"][c], st["nights_pct"][c]
    for key, u in (("bookings", st["bookings_unit_k"]), ("nights", 1000)):
        x0, x1 = raw[key + "_prior_k"], raw[key + "_k"]
        assert (x1 - u) / (x0 + u) - 1.0006 <= raw[key + "_stated_pct"] / 100 <= (x1 + u) / (x0 - u) - 0.9994, (qq, key)
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ratio = raw["sales_k"] / raw["sales_prior_k"]
    m = re.search(r"NORWALK, CT [–-] ([A-Z][a-z]+ \d+, \d{4})", text(p)[0])
    quote(p, m.group(0))
    rd = dt.datetime.strptime(m.group(1), "%B %d, %Y").date()
    assert rd.year == int(acc[11:13]) + 2000
    week = lambda d: dt.date.fromisoformat(d).isocalendar()[:2]
    last_of_week = not any(d > pubd and week(d) == week(pubd) for d in TDAYS)
    assert "after the close" in when, (qq, when)
    release_time = f"after the close: 8-K {when.split(',')[0]}, the release dated {m.group(1)}; public before the open of the next trading day {pubd}"
    assert re.search(r"mortization (expense )?of intangible assets", text(p)[0]) and "equity securities" in text(p)[0], qq
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m1 = lambda x: f"{x / 1000:,.0f}M"
    bk = lambda x: f"${x / 1000:,.0f}M" if st["bookings_unit_k"] == 1000 else f"${x / 1e6:,.1f}B"
    notes = note_text(qq, p)
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{rd:%b %d}", "release_time": release_time,
          "last_day_of_week": last_of_week, "period_end": f"{fy}-{G.ENDS[q]}", "raw": raw,
          "rows": {**{key: x[1] for key, x in s.items()}, **{key: x[1] for key, x in debt.items()}, "statistics": st["rows"]},
          "header": hdr[:2], "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(base, v("rev")),
          "seq_pct": pct1(prevq, v("rev")), "bookings_b": round(raw["bookings_k"] / 1e6, 4),
          "bookings_pct": raw["bookings_stated_pct"], "intl_pct": None, "intl_lc_pct": None, "total_lc_pct": st["bookings_lc"][c],
          "nights_m": round(raw["nights_k"] / 1000, 3), "nights_pct": raw["nights_stated_pct"], "gross_margin": None, "gross_margin_bp": None,
          "adv_pct": pct1(adv[1], adv[0]), "gp_pct": round((ratio - 1) * 100 + 0.0, 1), "adv_gap": round((adv[0] / adv[1] - ratio) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": round(v("shares") / 1000, 3), "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "debt_b": round(sum(raw[k + "_k"] for k in debt) / 1e6, 4),
          "sales_note": f"total revenues ${m1(raw['sales_k'])} vs ${m1(base)} a year earlier, ${m1(prevq)} the quarter before",
          "volume_note": (f"gross bookings {bk(raw['bookings_k'])} vs {bk(raw['bookings_prior_k'])} ({st['bookings_lc'][c]:+.0f}% at "
                          f"constant currency, as the release states it); room nights {raw['nights_k'] / 1000:,g}M vs {raw['nights_prior_k'] / 1000:,g}M "
                          "(levels as the release rounds them; the growth rates are the release's own)"),
          "adv_note": f"advertising (the marketing expenses) ${m1(adv[0])} vs ${m1(adv[1])}",
          "eps_note": f"GAAP diluted EPS {usd(v('eps'))} vs {usd(v('eps', 1))}; the release's non-GAAP net income excludes the amortization of intangibles and "
                      "the gains and losses on equity securities, which recur, so GAAP is used",
          "shares_note": f"diluted shares {v('shares') / 1000:,.1f}M", "next_print": G.NEXT[q].format(fy + (q == 4)), "note": "; ".join(notes)}
    if pr["period_end"] > "2025-05-31":            # the last convertible notes fell due in May 2025 (the Q4 2024 release states the date)
        quote(R["Q4 2024"], "the conversion option on the convertible senior notes due in May 2025")
        pr["convertible_outstanding"] = False
    if q == 3:
        pr["ytd_eps"] = v("eps", 2)
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a, a0 = (lambda key: s[key][0][2]), (lambda key: s[key][0][3])
        y2 = f"FY{fy % 100:02d}"
        yr = lambda y: sum(st["bookings"][f"{k}Q{y % 100:02d}"] for k in (1, 2, 3, 4))
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6), "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"{y2} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"{y2} operating income ${m1(a('oi'))} / revenues ${m1(a('rev'))} ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"{y2} earnings before income taxes ${m1(a('pti'))} / revenues ${m1(a('rev'))} ({qq} release)",
            "gross_margin": None, "sales_growth": pct1(a0("rev"), a("rev")), "bookings_growth": pct1(yr(fy - 1), yr(fy)),
            "tax_rate": round(a("tax") / a("pti") + 0.0, 3), "tax_note": f"{y2} income tax expense ${m1(a('tax'))} / pre-tax ${m1(a('pti'))}",
            "rows": [s[key][1] for key in ("rev", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)

# ── guides: from the Q2 2025 release a table again gives the next quarter's revenue growth at constant currency (method r2's local-currency
# guide) and, in words but for one figure, the year's. The releases from Q4 2021 to Q1 2025 give none in numbers ──
GUIDES = []
LAB = re.compile(r"(?:Constant Currency )?(?:Room Nights|Gross Bookings|Adjusted Revenue|Revenue|Adjusted EBITDA|Adjusted EPS)(?: Growth)?(?= (?:\(|\$?\d|About|Low|Mid|High|Faster|Slightly))")
RNG = re.compile(r"(\$?[\d.]+(?: billion|%)) - (\$?[\d.]+(?: billion|%))|About Flat")
for qq, (acc, sid) in REL.items():
    p, pubd = R[qq], pub(acc)[0]
    q, fy = int(qq[1]), int(qq[3:])
    gq, gfy = f"Q{q % 4 + 1} {fy + (q == 4)}", fy + (q == 4)
    t = text(p)[0]
    if qq not in GUIDED:
        assert not re.search(r"[Gg]uidance for the|Guidance Ranges|we (currently )?expect [^.]*(revenue growth|per share)", t), qq
        continue
    quote(p, f"Booking Holdings' guidance for the {('first', 'second', 'third', 'fourth')[q % 4]} quarter and full year of {gfy} is as follows")
    m = re.search(rf"{gq} FY {gfy} (Room Nights Growth .*?) (?:3 )?\(1\) (?=[A-Z])", t)
    quote(p, m.group(0))
    tab, cells, yr_words = m.group(1), {}, []
    hits = list(LAB.finditer(tab))
    for h, nx in zip(hits, hits[1:] + [None]):
        rest = tab[h.end():nx.start() if nx else None].strip()
        body = re.sub(r"\(\d\)", "", rest).strip()
        r = RNG.match(body)
        if r:
            cells[h.group(0)] = (r.group(0), tab[h.start():h.end()] + " " + rest[:rest.index(r.group(0)) + len(r.group(0))])
        w = body[r.end():].strip() if r else body
        if w:
            yr_words.append((h.group(0), w))
    adj = "Adjusted Revenue" if qq == "Q3 2026" else "Revenue"
    cc, rep = cells[f"Constant Currency {adj} Growth"], cells[f"{adj} Growth"]
    lo, hi = (num(x) for x in cc[0].split(" - "))
    assert lo < hi and len(cells) >= 6, (qq, cells)
    first = re.search(r"\(1\) (?:Adjusted )?Revenue Growth includes [^.]*(?:\.\d[^.]*)*\.", t)
    note = ["'" + quote(p, first.group(0)[4:]) + "' (the release)"] if first else []
    if qq == "Q3 2026":
        note += ["the revenue rows are given for the release's Adjusted Revenue only, which leaves out the FTC matter of the third quarter"]
    rng = lambda x: x.replace(" - ", " to ") if " - " in x else f"'{x}'"
    GUIDES.append({"fy": gfy, "published": pubd, "source": sid, "doc": f"{qq} release", "quarter": gq, "growth_stated": True, "basis": "constant currency",
                   "yoy_pct": [lo, hi], "quote": quote(p, cc[1]),
                   "display": "; ".join([f"{adj} Growth {rng(rep[0])} as reported"] + [f"{k} {rng(x[0])}" for k, x in cells.items() if x not in (cc, rep)]),
                   **({"note": "; ".join(note)} if note else {})})
    g = {"fy": gfy, "published": pubd, "source": sid, "doc": f"{qq} release",
         "display": f"the {qq} release's FY{gfy % 100:02d} column: " + "; ".join(f"{k} '{w}'" for k, w in yr_words)}
    fyrev = dict(yr_words)[f"{adj} Growth"]
    if re.fullmatch(r"About \d+%", fyrev):          # one yearly revenue guide in numbers (the Q3 2025 release)
        g.update(fy_growth_stated=num(fyrev[6:]), fy_quote=quote(p, f"Revenue Growth (1) {rep[0]} {fyrev}"))
    GUIDES.append(g)
assert [g["fy_growth_stated"] for g in GUIDES if "fy_growth_stated" in g] == [12.0]
assert [g["yoy_pct"] for g in GUIDES if g.get("quarter")] == [[3, 5], [5, 7], [7, 9], [2, 4], [5, 7], [2, 4]]

# ── the dividends: each rate from the first filing that states it (the Q4 releases, and the Q1 2026 release on the post-split basis) ──
DIVIDENDS, rate = [], None
for qq, (acc, sid) in REL.items():
    m = re.search(r"Our Board of Directors declared a (?:quarterly )?cash dividend of \$([\d.]+) per share", text(R[qq])[0])
    assert bool(m) == (REL[qq][0] >= "0001075531-24-000011"), qq
    if m and float(m.group(1)) != rate:
        rate = float(m.group(1))
        assert DIVS[qq] == rate, qq
        DIVIDENDS.append({"published": pub(acc)[0], "quarterly": rate, "source": sid, "doc": f"{qq} release",
                          "note": f"${rate:.2f} a quarter: '{quote(R[qq], m.group(0))}' ({qq} release)"})
assert len(DIVIDENDS) == len(DIVS) and DIVIDENDS[2]["quarterly"] / 25 == DIVIDENDS[3]["quarterly"]

# ── history vintages ──
F, EPS, REVS, SHS, pick = D, P.EPS, P.REVS, P.SHS, P.pick
EPS_SEL = "Net income applicable to common stockholders per diluted common share"
ST10K = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"
YEARS = (2021, 2022, 2023, 2024, 2025)


def vintage(f, note, why, business, cash_return):
    p, sid = F[f], SID[f]
    y0 = int(f[1:])
    fyl, doc = f"FY{f[3:]}", f"FY{f[1:]} 10-K"
    cols = [y0 - i for i in range(3)]                  # no five-year selected data: the three years of the statements
    ls = text(p)[1]
    i = next(k for k in range(len(ls)) if re.search(ST10K, ls[k]))
    assert "millions" in ls[i + 1], f
    head = next(ln for ln in ls[i:i + 6] if ln.strip() == " | ".join(map(str, cols)))
    CHECK.setdefault(p, []).append(head)
    g = lambda lab, k=3: row(p, lab, anchor=ST10K, n=k)
    srev, s1 = g("Total revenues")
    soi, s3 = g(r"Operating income( \(loss\))?")
    spt, s4 = g("Income before income taxes")
    stx, s5 = g("Income tax expense")
    ssh, s6 = g(r"Weighted-average number of diluted common shares outstanding \(in 000's\)")
    seps, s7 = g(EPS_SEL)
    mer, m1 = g("Merchant revenues")
    age, m2 = g("Agency revenues")
    oth, m3 = g("Advertising and other revenues")
    assert abs(mer[0] + age[0] + oth[0] - srev[0]) < 1.01 and abs(mer[1] + age[1] + oth[1] - srev[1]) < 1.01, f
    gb, b1 = row(p, "Total gross bookings", n=3)
    cfo, c1 = row(p, "Net cash provided by operating activities", n=3)
    cap, c2 = row(p, "Additions to property and equipment", n=3)
    assert abs(pct1(gb[1], gb[0]) - gb[2]) < 0.11, (f, gb)
    EPS[sid] = dict(zip(cols, seps))
    REVS[sid] = {y: x * 1000 for y, x in zip(cols, srev)}
    SHS[sid] = {y: round(x / 1000, 3) for y, x in zip(cols, ssh)}
    years = range(y0 - 9, y0 + 1)                                  # the ten fiscal years to the latest one
    ep, rv, sh = ({y: pick(t, sid, y) for y in years} for t in (EPS, REVS, SHS))
    used = sorted({x[1] for d in (ep, rv, sh) for x in d.values()}, key=lambda x: -int(x[2:]))
    assert used[0] == sid
    M = lambda x: f"{x:,.0f}M"
    if y0 <= 2022:
        div = {"dividend_annual": 0.0, "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends on our capital stock since our "
               "inception and do not expect to pay any cash dividends for the foreseeable future.") + f"' ({doc})"}
    else:       # the rate comes from the release of the same day (dividends)
        quote(p, f"declared a {'quarterly ' if y0 == 2023 else ''}cash dividend of ${ {2023: 8.75, 2024: 9.60, 2025: 10.50}[y0]:.2f} per share of common stock")
        div = {"dividend_annual": None, "dividend_note": ""}
    return {
        "published": SOURCES[sid]["published"], "vintage": doc, "sources": used, "fiscal_year": "ends December 31",
        "company": "Booking Holdings Inc.", "exchange": "NASDAQ Global Select Market", "symbol": "BKNG",
        "listing_quote": quote(p, 'Our common stock is quoted on the NASDAQ Global Select Market under the symbol "BKNG."'),
        "fy_label": fyl, "eps_normalized": {str(y): ep[y][0] for y in years if y != 2020},
        "eps_sources": {str(y): ep[y][1] for y in years}, "eps_first_excluded": {}, "pe_window_start": "2006-01-01", "normalization": note(ep),
        "revenue_usd_b": {str(y): round(rv[y][0] / 1e6, 6) for y in years},
        "diluted_shares_m": {str(y): sh[y][0] for y in years}, "shares_sources": {str(y): sh[y][1] for y in years},
        "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_op_margin_note": f"{fyl} operating income ${M(soi[0])} / revenues ${M(srev[0])} ({doc})",
        "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_pretax_margin_note": f"{fyl} earnings before income taxes ${M(spt[0])} / revenues ${M(srev[0])} ({doc})",
        "prev_fy_gross_margin": None, "prev_fy_sales_growth": pct1(srev[1], srev[0]), "prev_fy_bookings_growth": gb[2],
        "tax_rate": round(stx[0] / spt[0] + 0.0, 3), "tax_note": f"{fyl} income tax expense ${M(stx[0])} / pre-tax ${M(spt[0])} ({doc})",
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "why": why, "business_line": business,
        "fcf_b": round((cfo[0] + cap[0]) / 1000, 4), "fcf_label": fyl,
        "fcf_note": f"operating cash ${M(cfo[0])} less additions to property and equipment ${M(-cap[0])}, {doc}", **div,
        "groups": [["Merchant revenues", round(mer[0] / 1000, 4), pct1(mer[1], mer[0])], ["Agency revenues", round(age[0] / 1000, 4), pct1(age[1], age[0])],
                   ["Advertising and other revenues", round(oth[0] / 1000, 4), pct1(oth[1], oth[0])]],
        "groups_basis": f"{fyl} revenues ({doc}: merchant, agency, and advertising and other), growth on the year before",
        "cash_return_text": cash_return, "rows": [s1, s3, s4, s5, s6, s7, m1, m2, m3, b1, c1, c2], "eps_excluded": {"2020": P.EXCL20}}


# the one-off tests: every item of the Q4 release's reconciliation but amortization and tax effects, before tax
NI = {y: row(F[f"F{y}"], "Net income", anchor=ST10K, n=3)[0][0] * 1000 for y in YEARS}
T = dict(FACTS["one_off_tests"])
STAY = {}
for y in YEARS:
    its = [(lab, v[2]) for lab, v in recon(f"Q4 {y}") if v[2]]
    ch, be = {k: x * 1000 for k, x in its if x > 0}, {k: -x * 1000 for k, x in its if x < 0}
    b, c_ = sum(be.values()), sum(ch.values())
    T[f"FY{y}"] = {"benefits_k": be, "charges_k": ch, "net_income_k": NI[y], "net_income_without_k": round(NI[y] - b + c_, 1)}
    assert not (c_ > NI[y]) and not (b > NI[y] - b + c_), (y, c_, b, NI[y])       # neither the AAPL FY2002 test nor its mirror is met
    STAY[y] = f"FY{y} lists ${c_ / 1000:,.0f}M of charges and ${b / 1000:,.0f}M of gains against ${NI[y] / 1000:,.0f}M of net income"


def note_of(y0):
    def f(ep):
        by = {}
        for y, (_, s) in ep.items():
            by.setdefault(s, []).append(y)
        docs = ", ".join(f"the {re.search(r'FY.*', SOURCES[s]['title']).group(0)} for "
                         f"{min(ys)}{'-' + str(max(ys)) if len(ys) > 1 else ''}" for s, ys in sorted(by.items(), key=lambda kv: -max(kv[1])))
        return (P._lead.format(docs) + "each year's one-off items were tested on its own filing: " + P.IMP16 + ", and " + P.TAX17
                + "; the net unrealized gains and losses on marketable equity securities ($367M of losses in FY2018, $745M of gains in FY2019) are far under "
                "each year's net income; FY2020 " + P.EXCL20 + "; " + "; ".join(STAY[y] for y in YEARS if y <= y0) + ", so neither test is met and GAAP stands")
    return f


SALES = {"F2021": "Sales of travel services decline during general economic downturns and recessions"}
COMP = {"F2021": "The markets for the services we offer are intensely competitive, constantly evolving, and subject to rapid change",
        "F2022": "The markets for the services we offer are intensely competitive, constantly evolving, and subject to rapid change",
        "F2025": "We operate in highly competitive and rapidly evolving global markets for travel and restaurant reservation services."}
WHY = {f: P.why(f, [quote(F[f], P.BRAND), quote(F[f], COMP.get(f, "The markets for the services we offer are intensely competitive and constantly evolving.")),
                    sentence(F[f], SALES[f]) if f in SALES else quote(F[f], "sales of travel services often decline during periods of perceived or actual adverse "
                                                                         "economic conditions and times of political or economic uncertainty")]
                    + ([quote(F[f], "The COVID-19 pandemic has materially adversely affected, and may further adversely impact, our business and financial performance.")]
                       if f in ("F2021", "F2022") else [])) for f in F}
for f in F:
    assert "cyclical" not in text(F[f])[0].lower(), f          # no 10-K calls the business cyclical: DURABLE
CR = {f: "'" + "' '".join(quote(F[f], q) for q in qs) + f"' (FY{f[1:]} 10-K)" for f, qs in (
    ("F2021", ["At December 31, 2021 and 2020, the Company had a total remaining authorization of $10.4 billion to repurchase its common stock",
               "We resumed repurchases in early 2022 under this authorization and, as of February 22, 2022, have repurchased approximately $500 million of our common "
               "stock in the first quarter of 2022."]),
    ("F2022", ["At December 31, 2022, we had a total remaining amount of $3.9 billion authorized by our Board of Directors to repurchase our common stock.",
               "In February 2023, our Board authorized a program to repurchase up to an additional $20.0 billion of our common stock."]),
    ("F2023", ["In the first quarter of 2023, the Board authorized a program to repurchase up to $20 billion of our common stock and at December 31, 2023, we had a "
               "total remaining authorization of $13.7 billion."]),
    ("F2024", ["We expect to complete the share repurchases under the remaining authorization of $7.7 billion of the program authorized by our Board of Directors "
               "(\"the Board\") in 2023 by the end of 2026, assuming no major downturn in the travel market.",
               "In January 2025, our Board authorized a program to repurchase up to an additional $20 billion of our common stock."]),
    ("F2025", ["At December 31, 2025, we had a total remaining authorization of $21.8 billion related to share repurchase programs authorized by the Board."]))}
for f in ("F2021", "F2022"):
    CR[f] += "; no dividend"
V = [vintage(f, note_of(int(f[1:])), WHY[f], P.BIZ, CR[f]) for f in F]
assert V[0]["eps_normalized"] == {"2012": 27.66, "2013": 36.11, "2014": 45.67, "2015": 49.45, "2016": 42.65, "2017": 46.86, "2018": 83.26, "2019": 111.82,
                                  "2021": 28.17}
assert V[-1]["eps_normalized"] == {"2016": 42.65, "2017": 46.86, "2018": 83.26, "2019": 111.82, "2021": 28.17, "2022": 76.35, "2023": 117.40, "2024": 172.69,
                                   "2025": 165.57}

# ── the readings of the live themes, each vintage's own words (GENAI from 2022-11-30, GLP1 from 2023-08-08, the others as before) ──
low = {f: text(F[f])[0].lower() for f in F}
count = lambda f, w: len(re.findall(w, low[f]))
GEN = {"F2021": ("names artificial intelligence only as a technology it uses and one it may have to spend on",
                 "the widespread adoption of new internet, networking, or telecommunications technologies, such as smart home devices, artificial intelligence, chatbot, "
                 "virtual reality technologies, and the creation of \"super-apps\" could require us to incur substantial expenditures to modify or adapt our services or "
                 "infrastructure to these new technologies"),
       "F2022": ("names artificial intelligence among new technologies, not as a substitute for its services", "could influence how customers search for and book travel"),
       "F2023": ("names generative AI as a tool of large competitors and as what may change how customers search and book",
                 "may be able to leverage other aspects of their businesses (e.g., search or mobile device businesses or generative AI capabilities) to compete with us"),
       "F2024": ("names generative AI as a tool of large competitors", "or Gen AI capabilities) to compete more effectively with us"),
       "F2025": ("names generative AI assistants of large technology platforms as competitors for the booking itself",
                 "These offerings may reduce consumers choosing to visit dedicated online travel platforms, reducing direct traffic, bookings, and customer relationships.")}
for f, v in zip(F, V):
    doc = v["vintage"]
    if f in ("F2021", "F2022"):
        cloud = quote(F[f], "New developments in other areas such as cloud computing could make entering our markets easier for competitors due to lower upfront technology costs.")
        reads = {"CLOUD": f"its {doc} names cloud computing among its own costs and as what may let competitors in ('{cloud}')"}
    else:
        assert "easier for competitors" not in text(F[f])[0], f
        reads = {"CLOUD": f"its {doc} names cloud computing only as infrastructure it uses ('{quote(F[f], 'we increasingly rely upon public cloud infrastructure')}')"}
    reads["ECOMMERCE"] = (f"the company is itself an e-commerce seller of reservations: its {doc} says it has '"
                          + quote(F[f], "established widely used and recognized e-commerce brands") + "'")
    assert count(f, "streaming") == 0 and count(f, r"pay[- ]tv|cord[- ]cut") == 0, f
    reads["STREAMING"] = f"its {doc} does not name streaming"
    if f == "F2025":
        assert count(f, r"decarboni[sz]|greenhouse|carbon|fossil|energy transition") == 0
        reads["ENERGY_TRANSITION"] = f"its {doc} does not name carbon or decarbonisation"
    else:
        reads["ENERGY_TRANSITION"] = (f"its {doc} names carbon only for its own energy use ('" + quote(F[f], "our use of carbon-based energy sources and technologies") + "')")
    assert count(f, r"electric (vehicle|car)|battery") == 0 and count(f, r"crypto|blockchain|bitcoin|digital currenc|virtual currenc") == 0, f
    assert count(f, r"glp-1|obesity|semaglutide|weight[- ]loss") == 0, f
    reads["EV"], reads["CRYPTO"] = f"its {doc} does not name electric vehicles", f"its {doc} does not name crypto-currencies"
    reads["GENAI"] = f"its {doc} {GEN[f][0]} ('{quote(F[f], GEN[f][1])}'), and the scope does not name travel reservations"
    reads["GLP1"] = f"its {doc} does not name obesity drugs"
    v["theme_reads"] = reads

FACTS["_doc"] = FACTS["_doc"].replace("gen_bkng_2014.py (2014-2017) and gen_bkng_2018.py (2018-2021) from",
                                      "gen_bkng_2014.py (2014-2017), gen_bkng_2018.py (2018-2021) and gen_bkng_2022.py (2022-2026) from")
assert "gen_bkng_2022.py" in FACTS["_doc"]
FACTS["sources"] = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] += V
FACTS["prints"] += PRINTS
FACTS["guides"] += GUIDES
FACTS["dividends"] += DIVIDENDS
FACTS["splits"].append(SPLIT)
FACTS["one_off_tests"] = T
out = A.out or SHEET
with open(out, "w", encoding="utf-8") as fh:
    json.dump(FACTS, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_bkng_2022.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if __name__ == "__main__":
    print(f"{out}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, {len(SOURCES)} sources; "
          f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}; monthly repurchase prices matched: {PRICE_CHECKS}; "
          f"slide figures matched to the 10-Q or 10-K: {CROSS}")
    for p in PRINTS:
        g = next((x for x in GUIDES if x["doc"] == f"{p['quarter']} release" and x.get("quarter")), None)
        print(p["quarter"], p["published"], "last day of its week" if p["last_day_of_week"] else "", *(p[k] for k in (
            "sales_pct", "seq_pct", "bookings_pct", "total_lc_pct", "nights_pct", "adv_gap", "op_margin_bp", "eps_q", "diluted_shares_m", "cash_b", "debt_b")),
              (g["quarter"], g["yoy_pct"]) if g else "no guide")
    for y in YEARS:
        print(STAY[y])
