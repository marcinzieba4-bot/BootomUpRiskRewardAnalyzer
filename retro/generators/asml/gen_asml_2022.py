#!/usr/bin/env python3
"""
Extend retro/facts/ASML.json (ASML Holding N.V., Euronext Amsterdam: ASML; SEC CIK 937966) with 2022-2026, asserting every 2008-2021 fact unchanged
(retro/README.md, "ASML 2022-2026"). The constants, load(), check(), need(), num() and row() are gen_asml.py's own, prices(), the source loop, five() and
note() gen_asml_2014.py's, guide() gen_asml_2018.py's, each taken from its source.

    python3 retro/tools/edgar.py index 937966 DIR             # and the downloads of the earlier generators, if the sheet is to be rebuilt from nothing
    python3 retro/tools/edgar.py fetch 937966 DIR --from 2022-01-01 --to 2026-12-18 --forms 6-K 6-K/A 20-F 20-F/A
    python3 -I retro/generators/asml/gen_asml_2022.py DIR     # -> retro/facts/ASML.json, DIR/checklist_asml_2022.json (--check compares; --urls lists documents)
    python3 -I retro/tools/verbatim.py DIR/checklist_asml_2022.json

The sheet is read as it stands and cut at 2021-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_asml_2018.py writes. To rebuild from nothing,
run gen_asml.py, gen_asml_2010.py, gen_asml_2014.py, gen_asml_2018.py, then this file. Asserted: sales less cost of sales give the gross profit; the operating
result adds up; the printed margins; EPS against net income and shares; the column order by the sales of the quarter before; each quarter shown again against
that quarter's own release (none moved in this range); the quarters add to the year; each full year agrees between the release and the 20-F after it; a later 20-F
repeats the earlier ones; regions add to sales; the one-off test; the words of every later theme, counted in each 20-F; and the closes agree with the year-end
closes the 20-Fs print and the monthly average prices of the shares bought back. From the release of 2025-07-16 the statements are filed as page images whose
text EDGAR's copy holds in one line a page: flat() reads the rows from it. Only filings dated to 2026-12-18 are read.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src, _src14, _src18 = (open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("gen_asml.py", "gen_asml_2014.py", "gen_asml_2018.py"))
_part = lambda a, b, s=_src: s[s.index(a):s.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_asml.py (constants)", "exec"))
RANGE_START, RANGE_END = "2022-01-01", "2026-12-18"
BASE_SHA = "48b1178daef99e3344e8eba8bad3deae7729e35ae83a57c46ea54c8eb5573576"
# accession, dateline as printed (None: a 20-F, dated by its acceptance), its day, title, what it supports
SRC = {
    "AM100": ("0001193125-22-004166", "January 3, 2022", "2022-01-03", "Fire incident at ASML Berlin", "the fire in the Berlin factory"),
    "AM101": ("0001193125-22-004166", "January 7, 2022", "2022-01-07", "Update fire incident at ASML Berlin", "the first view of the fire's effect on output"),
    "AM102": ("0000937966-22-000004", "January 19, 2022", "2022-01-19", "Q4 and full-year 2021 results", "the Q4 2021 print, the FY2021 figures, the gain on the sale of Berliner Glas subsidiaries, the dividend proposed for 2021 and the outlook for Q1 2022"),
    "AM103": ("0000937966-22-000013", None, None, "FY2021 Form 20-F", "the FY2021 history vintage; the business, industry and dividend sentences"),
    "AM104": ("0000937966-22-000016", "April 20, 2022", "2022-04-20", "Q1 2022 results", "the Q1 2022 print and the outlook for Q2 2022"),
    "AM105": ("0000937966-22-000019", "July 20, 2022", "2022-07-20", "Q2 2022 results", "the Q2 2022 print, the quarterly dividend payments and the outlook for Q3 2022"),
    "AM106": ("0000937966-22-000022", "October 19, 2022", "2022-10-19", "Q3 2022 results", "the Q3 2022 print, the first view of the US export rules and the outlook for Q4 2022"),
    "AM107": ("0001193125-22-282132", "November 10, 2022", "2022-11-10", "Investor Day 2022", "the revenue named for 2025 and 2030 and the share buyback program"),
    "AM108": ("0000937966-23-000003", "January 25, 2023", "2023-01-25", "Q4 and full-year 2022 results", "the Q4 2022 print, the FY2022 figures, the dividend proposed for 2022 and the outlook for Q1 2023"),
    "AM109": ("0000937966-23-000014", None, None, "FY2022 Form 20-F", "the FY2022 history vintage; the business, industry and dividend sentences"),
    "AM110": ("0000937966-23-000019", "April 19, 2023", "2023-04-19", "Q1 2023 results", "the Q1 2023 print and the outlook for Q2 2023"),
    "AM111": ("0000937966-23-000026", "July 19, 2023", "2023-07-19", "Q2 2023 results", "the Q2 2023 print and the outlook for Q3 2023"),
    "AM112": ("0000937966-23-000029", "October 18, 2023", "2023-10-18", "Q3 2023 results", "the Q3 2023 print and the outlook for Q4 2023"),
    "AM113": ("0000937966-24-000003", "January 24, 2024", "2024-01-24", "Q4 and full-year 2023 results", "the Q4 2023 print, the FY2023 figures, the dividend proposed for 2023 and the outlook for Q1 2024"),
    "AM114": ("0000937966-24-000008", None, None, "FY2023 Form 20-F", "the FY2023 history vintage; the business, industry and dividend sentences"),
    "AM115": ("0000937966-24-000013", "April 17, 2024", "2024-04-17", "Q1 2024 results", "the Q1 2024 print and the outlook for Q2 2024"),
    "AM116": ("0000937966-24-000019", "July 17, 2024", "2024-07-17", "Q2 2024 results", "the Q2 2024 print and the outlook for Q3 2024"),
    "AM117": ("0000937966-24-000022", "October 15, 2024", "2024-10-15", "Q3 2024 results", "the Q3 2024 print and the outlook for Q4 2024"),
    "AM118": ("0000937966-24-000024", "November 14, 2024", "2024-11-14", "Investor Day 2024", "the revenue named for 2030"),
    "AM119": ("0000937966-25-000003", "January 29, 2025", "2025-01-29", "Q4 and full-year 2024 results", "the Q4 2024 print, the FY2024 figures, the dividend proposed for 2024 and the outlook for Q1 2025"),
    "AM120": ("0000937966-25-000009", None, None, "FY2024 Form 20-F", "the FY2024 history vintage; the business, industry and dividend sentences"),
    "AM121": ("0000937966-25-000014", "April 16, 2025", "2025-04-16", "Q1 2025 results", "the Q1 2025 print and the outlook for Q2 2025"),
    "AM122": ("0001628280-25-034992", "July 16, 2025", "2025-07-16", "Q2 2025 results", "the Q2 2025 print and the outlook for Q3 2025"),
    "AM123": ("0001628280-25-045043", "October 15, 2025", "2025-10-15", "Q3 2025 results", "the Q3 2025 print, the partnership with Mistral AI and the outlook for Q4 2025"),
    "AM124": ("0001628280-26-003701", "January 28, 2026", "2026-01-28", "Q4 and full-year 2025 results", "the Q4 2025 print, the FY2025 figures, the dividend proposed for 2025, the share buyback program and the outlook for Q1 2026"),
    "AM125": ("0001628280-26-011378", None, None, "FY2025 Form 20-F", "the FY2025 history vintage; the business, industry and dividend sentences"),
    "AM126": ("0001628280-26-025147", "April 15, 2026", "2026-04-15", "Q1 2026 results", "the Q1 2026 print, the first without net bookings, and the outlook for Q2 2026"),
    "AM127": ("0001628280-26-048235", "July 15, 2026", "2026-07-15", "Q2 2026 results", "the Q2 2026 print and the outlook for Q3 2026"),
    "AM128": ("0001628280-26-065813", "October 14, 2026", "2026-10-14", "Q3 2026 results", "the Q3 2026 print and the outlook for Q4 2026"),
}
RESULTS = {"Q4 FY21": "AM102", "Q1 FY22": "AM104", "Q2 FY22": "AM105", "Q3 FY22": "AM106", "Q4 FY22": "AM108", "Q1 FY23": "AM110",
           "Q2 FY23": "AM111", "Q3 FY23": "AM112", "Q4 FY23": "AM113", "Q1 FY24": "AM115", "Q2 FY24": "AM116", "Q3 FY24": "AM117", "Q4 FY24": "AM119", "Q1 FY25": "AM121",
           "Q2 FY25": "AM122", "Q3 FY25": "AM123", "Q4 FY25": "AM124", "Q1 FY26": "AM126", "Q2 FY26": "AM127", "Q3 FY26": "AM128"}
TWENTYF = {2021: "AM103", 2022: "AM109", 2023: "AM114", 2024: "AM120", 2025: "AM125"}
DOC = {s: {"t": "20-F"} if v[1] is None else {"t": "EX-99.1", "f": "EX-99.3"} if s in RESULTS.values() else {"t": "EX-99.2" if s == "AM101" else "EX-99.1"} for s, v in SRC.items()}
NEW_FIRST = set()                                              # every table is oldest first in this range
exec(compile(_part("FILE, TXT, LINES, CHECK", "# ── prices as traded ──"), "gen_asml.py (readers)", "exec"))
KIND["pc"] = r"\(?\d[\d,]*\.\d%?"

# ── the 2008-2021 sheet, unchanged ──
sheet = json.load(open(OUT, encoding="utf-8"))
exec(compile(_part('sheet["sources"] = {k: v', "base = hashlib", _src14), "gen_asml_2014.py (the cut)", "exec"))
base = hashlib.sha256((json.dumps(sheet, ensure_ascii=False, indent=1) + "\n").encode()).hexdigest()
assert base == BASE_SHA, ("the 2008-2021 facts are not the ones gen_asml_2018.py writes", base)

exec(compile(_part("def prices():", "# ── price proof", _src14), "gen_asml_2014.py (prices, sources)", "exec"))
sheet["sources"]["AM101"]["filed"] = "dated by the release's own dateline; its 6-K was accepted at 16:33 Amsterdam time that day, before the close"

# ── price proof: year-end closes and the average prices of shares bought back ──
n_end = n_buy = 0
for y, sid in TWENTYF.items():                                  # year-end closes, to a tenth of a euro, some tables with each year's change beside them
    load(sid)
    x = next(x for x in LINES[(sid, "t")] if x.startswith("ASML share price (closing price on Euronext Amsterdam in €) |"))
    check(sid, x)
    c = [z.strip() for z in x.split(" | ")[1:]]
    c = c if len(c) == 5 else c[0::2] if len(c) == 10 else [c[0], *c[1::2]]
    assert len(c) == 5, (sid, x)
    for i, z in enumerate(c):
        d = max(d for d in DAYS if d[:4] == str(y - 4 + i))
        assert abs(PX[d] - float(z)) < 0.0501, (sid, d, z, PX[d])
        n_end += 1
        sheet["price_basis"]["single_closes"].setdefault(d, {"source": sid, "printed": float(z), "close": round(PX[d], 2)})
MON = {m: i for i, m in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"), 1)}
_raw = {d: v for d, v in __import__("build_acn").load_series("ASML.AS").items()}
for y, sid in TWENTYF.items():                                  # each month's average price paid lies between its lowest and highest price
    for x in LINES[(sid, "t")]:
        m = re.match(rf"([A-Z][a-z]+) (\d+) ?[-–] ?(\d+), {y} \| [\d,]+ \| ([\d,]+\.\d\d) \|", x)
        if m:
            days = [d for d in DAYS if d[:7] == f"{y}-{MON[m.group(1)]:02d}" and int(m.group(2)) <= int(d[8:]) <= int(m.group(3))]
            assert min(_raw[d][1] for d in days) <= float(m.group(4).replace(",", "")) <= max(_raw[d][0] for d in days), (sid, x)
            check(sid, x)
            n_buy += 1
print(f"price proof: {n_end} year-end closes; {n_buy} monthly average prices of shares bought lie within the month's range")

# ── the prints ──
NEXT = {1: "Q2 {} print (the quarter ends around the end of June)", 2: "Q3 {} print (the quarter ends around the end of September)",
        3: "Q4 {} print (the quarter ends in December)", 4: "Q1 {} print (the quarter ends around the end of March)"}
PR = []
exec(compile(_part("OWN = {p[", "def add_print(", _src14), "gen_asml_2014.py (five quarters)", "exec"))
RAT, table = "Quarterly Summary Ratios", five                  # 'table': the reader of tables; from 2025-07-16 the statements are page images with a line of text a page
NUMS = {"m": r"(?:\(?\d[\d,]*\.\d\)?|—)", "eps": r"\(?\d+\.\d\d\)?", "int": r"\d[\d,]*", "pc": r"\d+\.\d ?%"}
FLAT = {v for k, v in RESULTS.items() if k >= "Q" and PUB[v] >= "2025-07-16"}


def flat(sid, page, label, n, kind="m", optional=False):
    """n figures after a label on the page of the statements that matches 'page'; a one-digit footnote number after the label drops out."""
    load(sid, "f")
    hits = [x for x in LINES[(sid, "f")] if re.match(page, x)]
    assert len(hits) == 1, (sid, page, len(hits))
    m = re.search(rf"(?<=[ ])(?:{label})(?: \d)?((?: {NUMS[kind]}){{{n}}})(?= [A-Z(\d]|$)", hits[0])
    if not m:
        assert optional, (sid, label)
        return None
    check(sid, m.group(0), "f")
    return [0.0 if c == "—" else num(re.sub(r" ?%", "", c)) for c in re.findall(NUMS[kind], m.group(1))]


Q5 = r"(?:[A-Z][a-z]{2} \d\d, ){5}"
PAGE = {OPS: rf"Three months ended {Q5}.*? Net system sales ", RAT: rf"Three months ended {Q5}.*? Gross (?:margin|profit as a percentage of net sales) ", BAL: rf"{Q5}.*? Assets Cash and cash equivalents "}


def five(sid, label, kind="m", after=OPS, optional=False):
    return flat(sid, PAGE[after], label, 5, kind, optional) if sid in FLAT else table(sid, label, kind, after, optional)


SCOPE = {"Q4 FY21": ("As of Q4 2021 and for FY 2021, this includes EUV 0.55 NA (High-NA) systems. We have not restated comparable periods for previously received EUV 0.55 NA (High-NA) sales orders.",
                     "all system orders, High-NA EUV from this quarter on, with no earlier quarter restated"),
         "Q1 FY22": ("Our systems net bookings include all system sales orders for which written authorizations have been accepted.", "all system orders, High-NA EUV included, but not in the figure of a year before"),
         "Q2 FY22": ("Our systems net bookings include all system sales orders for which written authorizations have been accepted.", "all system orders, High-NA EUV included, but not in the figure of a year before"),
         "Q3 FY22": ("Net bookings include all system sales orders for which written authorizations have been accepted", "all system orders, High-NA EUV included, but not in the figure of a year before")}
ADJ = r"Net bookings include all system sales orders and inflation.related adjustments, for which written authorizations have been accepted\."


def add_print(q, quote, cash_return=None, note=None):
    sid, n, y = RESULTS[q], int(q[1]), 2000 + int(q[-2:])
    F = {k: five(sid, lab, optional=k == "other") or [0.0] * 5 for k, lab in LINE.items()}
    for k in ("cogs", "rd", "sga"):                      # costs are printed in parentheses
        assert max(F[k]) < 0
        F[k] = [-x for x in F[k]]
    oth = F["other"]
    gpp, oip = (five(sid, lab, "pc", RAT) for lab in ("Gross profit as a percentage of net sales|Gross margin", "Income from operations as a percentage of net sales"))
    eps, basic, sh = five(sid, "Diluted net income per ordinary share", "eps"), five(sid, "Basic net income per ordinary share", "eps"), five(sid, "Diluted")
    B = lambda lab: five(sid, lab, after=BAL)
    inv, cash, debt, sti = B("Inventories, net"), B("Cash and cash equivalents"), B("Long-term debt"), B("Short-term investments")
    assert OWN[qkey(q, 1)]["sales"] == F["sales"][3], (q, "the order of the columns")
    for i in range(5):
        assert abs(F["sales"][i] - F["cogs"][i] - F["gp"][i]) < 0.11 and abs(F["gp"][i] + oth[i] - F["rd"][i] - F["sga"][i] - F["oi"][i]) < 0.21, (q, i, "the statement does not add up")
        assert abs(F["gp"][i] / F["sales"][i] * 100 - gpp[i]) < 0.09 and abs(F["oi"][i] / F["sales"][i] * 100 - oip[i]) < 0.09, (q, i, "margins")
        assert abs(F["ni"][i] / sh[i] - eps[i]) < 0.0151, (q, i, "diluted EPS")
        k0 = qkey(q, 4 - i)
        o = OWN[k0] if i < 4 else {}                     # the quarter shown again against its own release
        for k, x in () if i == 4 else (("sales", F["sales"][i]), ("gp", F["gp"][i]), ("rd", F["rd"][i]), ("sga", F["sga"][i]), ("oi", F["oi"][i]), ("eps", eps[i]), ("inv", inv[i])):
            if abs(x - o[k]) >= 0.111 or (k == "eps" and x != o[k]):
                RESTATED.setdefault((k0, k), []).append((q, o[k], x))
    bv = five(sid, r"Value of booked systems(?: \(EUR millions?\))?|Net bookings", "int", RAT, optional=True)
    bu = five(sid, r"Net bookings lithography systems \(in units\)", "int", RAT, optional=True)
    sold = five(sid, r"Sales of lithography systems \(in units\)", "int", RAT)
    assert (bv is None) == (PUB[sid] >= "2026-04-15") and (bu is None) == (PUB[sid] >= "2023-04-19")     # the tables give net bookings for the last time on 2026-01-28, their number of systems on 2023-01-25
    if bv:
        if q in SCOPE:
            said, scope = SCOPE[q]
            need(sid, said, "f")
        else:
            m = re.search(ADJ, load(sid, "f"))
            check(sid, m.group(0), "f")
            scope = "all system orders and inflation-related adjustments"
        book = f"net bookings €{bv[4]:,.0f}M" + (f" for {bu[4]:.0f} lithography systems (€{bv[0]:,.0f}M and {bu[0]:.0f} a year before)" if bu else f" (€{bv[0]:,.0f}M a year before)") + f"; the value holds {scope}"
    else:
        assert "bookings" not in load(sid, "f").lower() and "bookings of" not in load(sid).lower()
        book = "the release gives no net bookings"
    k1 = lambda k, i: round(F[k][i] * 1000)
    raw = dict(sales_k=k1("sales", 4), sales_prior_k=k1("sales", 0), sales_m=F["sales"][4], sales_prev_q_m=F["sales"][3], gross_profit_k=k1("gp", 4), gross_profit_prior_k=k1("gp", 0),
               op_income_k=k1("oi", 4), op_income_prior_k=k1("oi", 0), rd_k=k1("rd", 4), rd_prior_k=k1("rd", 0), sga_k=k1("sga", 4), sga_prior_k=k1("sga", 0), inventory_m=inv[4], inventory_prior_m=inv[0])
    s1, s0 = raw["sales_k"], raw["sales_prior_k"]
    gm, gm0, om, om0 = raw["gross_profit_k"] / s1 * 100, raw["gross_profit_prior_k"] / s0 * 100, raw["op_income_k"] / s1 * 100, raw["op_income_prior_k"] / s0 * 100
    margin = f"reported gross margin {gm:.1f}% against {gm0:.1f}% a year before, operating margin {om:.1f}% against {om0:.1f}%"
    if oth[4] or oth[0]:
        assert (q, oth[4] or oth[0]) in (("Q4 FY21", 213.7), ("Q4 FY22", 213.7))
        need(sid, "Other income includes the gain on sale of Berliner Glas subsidiaries", "f")
        margin += (f"; the operating result holds other income of €{oth[4]:.1f}M, the gain on the sale of Berliner Glas subsidiaries" if oth[4] else
                   f"; the year-ago operating result holds a gain of €{oth[0]:.1f}M on the sale of Berliner Glas subsidiaries, this one none")
    ox, g = pct(raw["rd_prior_k"] + raw["sga_prior_k"], raw["rd_k"] + raw["sga_k"]), pct(s0, s1)
    eq = five(sid, r"Gain \(loss\) on equity investments", optional=True) if sid in FLAT else None
    assert (eq is None) == (q != "Q3 FY26")
    PR.append({"quarter": q, "fy": y, "q": n, "published": PUB[sid], "source": sid, "release": f"released {PUB[sid]}", "raw": raw,
               "sales_b": round(s1 / 1e6, 6), "sales_pct": r1(g), "seq_pct": r1(pct(F["sales"][3], F["sales"][4])), "gross_margin": round(gm, 2), "gross_margin_bp": r1((gm - gm0) * 100),
               "op_margin": round(om, 2), "op_margin_bp": r1((om - om0) * 100), "opex_pct": r1(ox), "opex_gap_pp": r1(ox - g),
               "inventory_b": round(inv[4] / 1000, 4), "inventory_pct": r1(pct(inv[0], inv[4])), "inventory_gap_pp": r1(pct(inv[0], inv[4]) - g), "eps_q": eps[4], "eps_q_prior": eps[0],
               "sales_note": f"net sales €{s1 / 1000:,.1f}M against €{s0 / 1000:,.1f}M", "margin_note": margin, "inventory_note": f"inventories €{inv[4]:,.1f}M against €{inv[0]:,.1f}M a year before",
               "eps_note": f"net income €{F['ni'][4]:,.1f}M, basic EPS {eur(basic[4])}" + (f", with a gain of €{eq[4]:.1f}M before tax on equity investments" if eq else ""),
               "activity_note": f"{book}; {sold[4]:.0f} lithography systems sold ({sold[0]:.0f} a year before)",
               "diluted_shares_m": round(sh[4], 3), "cash_text": f"cash and cash equivalents of €{cash[4]:,.1f}M and short-term investments of €{sti[4]:,.1f}M",
               "debt_note": f"long-term debt €{debt[4]:,.1f}M", "next_print": NEXT[n].format(f"FY{(y + (n == 4)) % 100:02d}"),
               "cash_return_text": need(sid, cash_return) if cash_return else None, "note": need(sid, note) if note else None, "outlook": need(sid, quote)})
    OWN[q] = {k: F[k][4] for k in ("sales", "gp", "rd", "sga", "oi", "ni")} | {"inv": inv[4], "eps": eps[4], "five": F["sales"]}


P, RESTATED = add_print, {}
P("Q4 FY21", "We experience higher demand for our systems than our production capacity can accommodate.", cash_return="In the fourth quarter, we purchased around €2.5 billion of shares under the current program.",
  note="Approximately €2 billion worth of sales that are expected to ship in the first quarter are not included in this number, and will be recognized in subsequent quarters after formal customer acceptance tests are completed in the field")
P("Q1 FY22", "We continue to see that the demand for our systems is higher than our current production capacity.", cash_return="In the first quarter, we purchased around €2.1 billion worth of shares under the current program.",
  note="We accommodate our customers through offering high-productivity upgrades and reducing cycle time in our factories, and we continue to offer a fast shipment process.")
P("Q2 FY22", "Some customers are indicating signs of slowing demand in certain consumer-driven market segments, yet we still see strong demand for our systems",
  cash_return="ASML has revised its dividend policy to provide for dividend payments on a quarterly basis, starting with an interim dividend of €1.37 per ordinary share",
  note="The value of fast shipments* in 2022 leading to delayed revenue recognition into 2023 is expected to increase from around €1 billion to around €2.8 billion")
P("Q3 FY22", "While we are starting to see diverging demand dynamics per market segment, the overall demand for our systems continues to be strong.",
  cash_return="An interim dividend of €1.37 per ordinary share will be made payable on November 14, 2022.",
  note="Based on our initial assessment, the new restrictions do not amend the rules governing lithography equipment shipped by ASML out of the Netherlands and we expect the direct impact on ASML's overall 2023 shipment plan to be limited.")
P("Q4 FY22", "We continue to see uncertainty in the market caused by inflation, rising interest rates, risk of recession and geopolitical developments related to export controls.",
  cash_return="An interim dividend of €1.37 per ordinary share will be made payable on February 15, 2023.",
  note="The gross margin of 51.5% was above our guidance due to additional upgrades and insurance settlement for last year's ASML Berlin fire.")
P("Q1 FY23", "The overall demand still exceeds our capacity for this year and we currently have a backlog of over €38.9 billion.", cash_return="In the first quarter we purchased around €400 million worth of shares under the current 2022-2025 program.",
  note="Some major customers are making further adjustments to demand timing while we also see other customers absorbing this demand change, particularly in DUV at more mature nodes.")
P("Q2 FY23", "Our customers across different market segments are currently more cautious due to continued macro-economic uncertainties, and therefore expect a later recovery of their markets.",
  cash_return="An interim dividend of €1.45 per ordinary share will be made payable on August 10, 2023.", note="our strong backlog of around €38 billion provides us with a good basis to navigate these short-term uncertainties.")
P("Q3 FY23", "The semiconductor industry is currently working through the bottom of the cycle and our customers expect the inflection point to be visible by the end of this year.",
  cash_return="An interim dividend of €1.45 per ordinary share will be made payable on November 10, 2023.", note="We therefore expect 2024 to be a transition year.")
P("Q4 FY23", "Although our customers are still not certain about the shape of the semiconductor market recovery this year, there are some positive signs.",
  cash_return="In the fourth quarter we did not purchase any shares under the current 2022-2025 share buyback program.", note="Our strong order intake in the fourth quarter clearly supports future demand.")
P("Q1 FY24", "We see 2024 as a transition year with continued investments in both capacity ramp and technology, to be ready for the turn in the cycle",
  cash_return="In the first quarter, we purchased around €400 million worth of shares under the current 2022-2025 share buyback program.",
  note="Our outlook for the full year 2024 is unchanged, with the second half of the year expected to be stronger than the first half, in line with the industry's continued recovery from the downturn.")
P("Q2 FY24", "While there are still uncertainties in the market, primarily driven by the macro environment, we expect industry recovery to continue in the second half of the year.",
  cash_return="An interim dividend of €1.52 per ordinary share will be made payable on August 7, 2024.", note="We currently see strong developments in AI, driving most of the industry recovery and growth, ahead of other market segments")
P("Q3 FY24", "While there continue to be strong developments and upside potential in AI, other market segments are taking longer to recover.",
  cash_return="An interim dividend of €1.52 per ordinary share will be made payable on November 7, 2024.",
  note="Regarding Logic, the competitive foundry dynamics have resulted in a slower ramp of new nodes at certain customers, leading to several fab push outs and resulting changes in litho demand timing, in particular EUV.")
P("Q4 FY24", "Consistent with our view from the last quarter, the growth in artificial intelligence is the key driver for growth in our industry.",
  cash_return="In the fourth quarter, we did not purchase any shares under the current 2022-2025 share buyback program.", note="We also recognized revenue on two High NA EUV systems.")
P("Q1 FY25", "Our conversations so far with customers support our expectation that 2025 and 2026 will be growth years.", cash_return="In the first quarter, we purchased around €2.7 billion worth of shares under the current 2022-2025 share buyback program.",
  note="However, the recent tariff announcements have increased uncertainty in the macro environment and the situation will remain dynamic for a while.")
P("Q2 FY25", "Therefore, while we still prepare for growth in 2026, we cannot confirm it at this stage.", cash_return="An interim dividend of €1.60 per ordinary share will be made payable on August 6, 2025.",
  note="At the same time, we continue to see increasing uncertainty driven by macro-economic and geopolitical developments.")
P("Q3 FY25", "We do not expect 2026 total net sales to be below 2025.", cash_return="An interim dividend of €1.60 per ordinary share will be made payable on November 6, 2025.",
  note="we expect China customer demand, and therefore our China total net sales in 2026 to decline significantly compared to our very strong business there in 2024 and 2025.")
P("Q4 FY25", "This is reflected in a marked step-up in their medium-term capacity plans and in our record order intake.",
  cash_return="We intend to repurchase shares of an amount up to €12 billion, of which we expect a total of up to 2 million shares will be used to cover employee share plans.", note="Backlog at the end of 2025 of €38.8 billion")
P("Q1 FY26", "In the past months, our customers have increased their expected short- and medium-term demand for our products.",
  cash_return="In the first quarter, we purchased around €1.1 billion worth of shares under the 2026–2028 share buyback program.", note="ASML's order intake continues to be very strong as a result")
P("Q2 FY26", "This is translating into customer commitments across our product portfolio, providing ASML with increased visibility into longer-term demand.",
  cash_return="An interim dividend over 2026 of €1.88 per ordinary share will be made payable on August 5, 2026.", note="Our order intake remained extremely strong in the first half of the year.")
P("Q3 FY26", "Our customers continue to increase their short- and medium-term equipment demand forecasts with us, driven primarily by their views on the size and duration of AI-related investments.",
  cash_return="An interim dividend over 2026 of €1.88 per ordinary share will be made payable on November 4, 2026.",
  note="we now expect that our supply as currently planned for both 2027 and 2028 will not fully meet the demand of our customers")
assert not RESTATED, RESTATED                               # every quarter shown again repeats its own release
PQ = {p["quarter"]: p for p in PR}
sheet["prints"] += PR

# ── the full years: the Q4 release, then the 20-F ──
N12 = "FY12 with its tax benefit of €92.5 million from released tax liabilities: no figure for the year without it is given"
N13, N16 = "FY13 with the costs and the accounting of the purchase of Cymer: no EPS without them is given", "FY16 with the effects of the purchase of HMI: no figure for the year without them is given"
N17 = "FY17 with the effects of the US tax law of December 2017, for which no figure is given"
N1617 = "FY16 and FY17 as restated for the revenue and lease standards adopted on 2018-01-01"
N18 = "FY18 with the charge of €131 million for the settlement with Nikon: no EPS without it is given"
N19 = "FY19 with the tax benefits named for its low tax rate: no figure for the year without them is given"
N21 = "FY21 with the gain of €213.7 million on the sale of Berliner Glas subsidiaries: no EPS without it is given"
OLD = ", the years before them not"                          # while the ten years hold one from before FY16
NORM = {2021: [N12, N13, N1617 + OLD, N16, N17, N18, N19, N21], 2022: [N13, N1617 + OLD, N16, N17, N18, N19, N21], 2023: [N1617 + OLD, N16, N17, N18, N19, N21],
        2024: [N1617 + OLD, N16, N17, N18, N19, N21], 2025: [N1617, N16, N17, N18, N19, N21]}
NOTE = {2021: "FY2021 as released on 2022-01-19, with the gain of €213.7 million on the sale of Berliner Glas subsidiaries: no EPS without it is given", 2022: "FY2022 as released on 2023-01-25",
        2023: "FY2023 as released on 2024-01-24", 2024: "FY2024 as released on 2025-01-29", 2025: "FY2025 as released on 2026-01-28"}
LAB = {"revenue": "Total net sales", "gp": "Gross profit", "oi": "Income from operations", "pt": "Income before income taxes", "tx": "Income tax expense", "eq": "Profit from equity method investments",
       "ni": "Net income", "sh": "Diluted", "cfo": "Net cash provided by operating activities", "cx": "Purchase of property, plant and equipment"}
YEARS = {}


def g3(sid, y, lab, kind="m"):
    """Three years from the 20-F's statements (no five-year table of them any more), in EUR millions; a note number in a cell of its own drops out."""
    load(sid)
    L = LINES[(sid, "t")]
    head = f"Year ended December 31 (€, in millions, except per share data) | Notes | {y - 2} | {y - 1} | {y}"
    a = L.index(head)
    x = next(x for x in L[a:] if re.match(rf"(?:{lab})(?: ?\d)? \|", x))
    v = [num(z) for z in (c.strip() for c in x.split(" | ")[1:]) if re.fullmatch(KIND[kind] + r"\)?|—", z)]
    assert len(v) == 3, (sid, lab, x)
    check(sid, x)
    return v


def year4(sid, lab, kind="m"):
    """The full year before and the full year, from the first statement of a Q4 release: two quarters, then two years."""
    if sid in FLAT:
        return flat(sid, r"Three months ended Twelve months ended .*? Net system sales ", lab, 4, kind)[2:]
    return row(sid, lab, 4, kind)[2:4]


for y, sid in TWENTYF.items():
    YEARS[y] = v = {k: g3(sid, y, lab) for k, lab in LAB.items()} | {"eps": g3(sid, y, "Diluted net income per ordinary share", "eps")}
    assert all(abs(a + b + c - d) < 0.21 for a, b, c, d in zip(v["pt"], v["tx"], v["eq"], v["ni"])), y
    r, fy = RESULTS[f"Q4 FY{y % 100:02d}"], f"FY{y % 100:02d}"
    A = {k: year4(r, LINE[k]) for k in ("sales", "gp", "oi")}
    A.update(pt=year4(r, "Income before income taxes"), tx=year4(r, r"Benefit from \(provision for\) income taxes|Provision for income taxes|Income tax expense"), sh=year4(r, "Diluted"))
    e = year4(r, "Diluted net income per ordinary share", "eps")
    for k, kk in (("sales", "revenue"), ("gp", "gp"), ("oi", "oi"), ("pt", "pt"), ("tx", "tx"), ("sh", "sh")):
        assert abs(A[k][1] - v[kk][2]) < 0.11 and abs(A[k][0] - v[kk][1]) < 0.11, (y, k, A[k], v[kk])
    assert e == v["eps"][1:], (y, e)
    assert abs(sum(OWN[f"Q{q} {fy}"]["sales"] for q in range(1, 5)) - v["revenue"][2]) < 0.21, y
    PQ[f"Q4 {fy}"]["fy_actual"] = {
        "fy": y, "fy_label": fy, "eps_normalized": e[1], "revenue_eur_b": round(A["sales"][1] / 1e3, 6), "diluted_shares_m": round(A["sh"][1], 3), "normalization_note": NOTE[y],
        "op_margin": round(A["oi"][1] / A["sales"][1] * 100, 2), "op_margin_note": f"{fy}, {r}", "pretax_margin": round(A["pt"][1] / A["sales"][1] * 100, 2), "pretax_margin_note": f"{fy}, {r}",
        "gross_margin": round(A["gp"][1] / A["sales"][1] * 100, 2), "sales_growth": r1(pct(*A["sales"])), "tax_rate": round(-A["tx"][1] / A["pt"][1], 4), "tax_note": f"{fy} income taxes over pre-tax income"}
assert [PQ[f"Q4 FY{y}"]["fy_actual"]["eps_normalized"] for y in range(21, 26)] == [14.34, 14.13, 19.89, 19.24, 24.71]

prevv = sheet["history_vintages"][-1]
chain = list(prevv["sources"])
assert chain[0] == "AM94" and prevv["fy_label"] == "FY20"
LEAD = {2021: "one of the world’s leading manufacturers of chip-making equipment", **{y: "one of the world’s leading manufacturers of chipmaking equipment" for y in (2022, 2023, 2024)}, 2025: "a leading supplier to the semiconductor industry"}
CYC1 = {**{y: "The semiconductor industry can be cyclical and we may be adversely affected by any downturn" for y in range(2021, 2025)}, 2025: "The semiconductor industry can be cyclical, and we may be adversely affected by any downturn"}
CYC2 = {2021: "As a supplier to the global semiconductor industry, we are subject to the industry’s business cycles, of which the timing, duration and volatility are difficult to predict.",
        2022: "As a supplier to the global semiconductor industry, we are subject to the industry’s business cycles, and the timing, duration and volatility are difficult to predict",
        **{y: "As a supplier to the global semiconductor industry, we are subject to the industry’s business cycles." for y in (2023, 2024)},
        2025: "As a supplier to the global semiconductor industry, we are subject to its business cycles."}
CASH = "In addition to dividend payments, we intend to return cash to our shareholders on a regular basis through share buybacks or capital repayment, subject to our actual and anticipated level of liquidity requirements and other relevant factors."
DIVQ = {2021: (5.50, "ASML intends to declare a total dividend in respect of 2021 of €5.50 per ordinary share."), 2022: (5.80, "ASML intends to declare a total dividend in respect of 2022 of €5.80 per ordinary share."),
        2023: (6.10, "ASML intends to declare a total dividend in respect of 2023 of €6.10 per ordinary share."), 2024: (6.40, "ASML intends to declare a total dividend for the year of 2024 of €6.40 per ordinary share"),
        2025: (7.50, "ASML intends to declare a total dividend for the year of 2025 of €7.50 per ordinary share")}
# the words of each later theme are counted in the whole 20-F; the models show a reading only once its theme is live
THEMES = {"CLOUD": ("cloud",), "ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail", "online shopping"), "STREAMING": ("streaming", "cord-cutting", "video on demand"),
          "ENERGY_TRANSITION": ("energy transition", "decarboni", "fossil", "renewable"),
          "EV": ("electric vehicle", "electric car", "electric driv", "electrification", "electric mobility", "battery-electric", "hybrid car", "hybrid vehicle"),
          "CRYPTO": ("crypto", "bitcoin", "blockchain", "digital currenc"), "GENAI": ("artificial intelligence", "generative ai", "(generative) ai", "chatgpt", "large language model"),
          "GLP1": ("glp-1", "obesity", "semaglutide", "weight-loss", "weight loss")}
COUNT = {2021: {"cloud": 7, "fossil": 7, "renewable": 23, "artificial intelligence": 9},
         2022: {"cloud": 6, "energy transition": 9, "fossil": 11, "renewable": 32, "electrification": 2, "artificial intelligence": 7},
         2023: {"cloud": 5, "energy transition": 12, "decarboni": 1, "fossil": 14, "renewable": 36, "electric vehicle": 3, "electrification": 9, "crypto": 1, "blockchain": 1, "artificial intelligence": 6, "generative ai": 2, "(generative) ai": 1},
         2024: {"cloud": 6, "energy transition": 8, "decarboni": 21, "fossil": 18, "renewable": 90, "electric vehicle": 8, "electrification": 9, "hybrid car": 1, "crypto": 1, "blockchain": 1, "artificial intelligence": 8, "generative ai": 2},
         2025: {"cloud": 6, "energy transition": 6, "decarboni": 21, "fossil": 10, "renewable": 86, "electric vehicle": 8, "electric car": 1, "electrification": 7, "hybrid car": 1, "artificial intelligence": 12, "generative ai": 6, "large language model": 1}}
NOT = "is not named in the FY{} 20-F"
SAY = {y: {k: NOT for k in THEMES} for y in TWENTYF}
SAY[2021].update(CLOUD="is in the FY{} 20-F only as a use that drives demand for chips", ENERGY_TRANSITION="is in the FY{} 20-F only as the energy ASML uses itself",
                 GENAI="is not named in the FY{} 20-F, which has artificial intelligence only as a use that drives demand for chips")
SAY[2022].update(CLOUD="is in the FY{} 20-F only as a use that drives demand for chips", ENERGY_TRANSITION="is in the FY{} 20-F only as a use that drives demand for chips and the energy that ASML, its suppliers and its customers use",
                 EV="is in the FY{} 20-F only as electrification, a use that drives demand for chips", GENAI=SAY[2021]["GENAI"])
SAY[2023].update(CLOUD="is in the FY{} 20-F only as a use that drives demand for chips and a technology ASML uses", ENERGY_TRANSITION=SAY[2022]["ENERGY_TRANSITION"],
                 EV="is in the FY{} 20-F only as a use that drives demand for chips and the cars its staff rent", CRYPTO="is in the FY{} 20-F only as a technology that raises the demand for energy",
                 GENAI="is in the FY{} 20-F as a use that drives demand for chips, not as a substitute for lithography systems")
SAY[2024].update(CLOUD=SAY[2022]["CLOUD"], ENERGY_TRANSITION=SAY[2022]["ENERGY_TRANSITION"], EV="is in the FY{} 20-F only as a use that drives demand for chips and as its staff's transport", CRYPTO=SAY[2023]["CRYPTO"],
                 GENAI="is in the FY{} 20-F as a use that drives demand for chips and a tool in ASML's own work, not as a substitute for lithography systems")
SAY[2025].update(CLOUD=SAY[2022]["CLOUD"], ENERGY_TRANSITION=SAY[2022]["ENERGY_TRANSITION"], EV=SAY[2024]["EV"],
                 GENAI="is in the FY{} 20-F as a use that drives demand for chips and a tool in ASML's own work (its investment in Mistral AI), not as a substitute for lithography systems")
need("AM103", "The convergence of wireless communication, telecom, media and cloud via connected devices continues to drive demand for advanced semiconductors across the globe.")
need("AM103", "the most advanced chips are powering leading-edge technology in artificial intelligence (AI), big data and automotive technology")
need("AM109", "ongoing electrification to support smart mobility are creating increasing demand for advanced electronic devices")
need("AM109", "the most advanced chips power leading-edge technology in AI, big data and automotive technology")
need("AM114", "During 2023 generative AI got a lot of traction, which resulted in strong demand for GPU chips (Logic) and High-Bandwidth")
need("AM114", "we aim to use only electric vehicles in our rental car program in Veldhoven")
need("AM114", "technologies that increase energy demand, such as AI, IoT, blockchain and cryptocurrency mining")
need("AM120", "Generative AI gained a lot of traction during 2024, resulting in strong demand for GPU chips (Logic)")
need("AM120", "harness the potential of both predictive and generative AI across various domains")
need("AM120", "technologies that increase energy demand, such as artificial intelligence (AI), internet of things (IoT), blockchain and cryptocurrency mining")
need("AM125", "Generative AI remained a key demand driver in 2025, resulting in strong demand for graphics processing unit")
need("AM125", "We have invested €1.3 billion in Mistral AI as lead investor and hold an approximately 11% share on a fully diluted basis in the company.")
LIVE = {2021: ("GLP1",), 2022: (), 2023: (), 2024: (), 2025: ()}             # themes that are not live while the vintage stands


def regions_of(sid, y):
    """Net sales by region of the year and the year before: tables under each year, from the FY2024 20-F one table of three years."""
    L, regions = LINES[(sid, "t")], []
    for z in (y, y - 1):
        i, col = (next(j for j, x in enumerate(L) if x.startswith("Japan |") and re.fullmatch(rf"{z}(?: 1)?", L[j - 1])), 1) if y < 2024 else (L.index(f"Year ended December 31 (€, in millions) | {y - 2} | {y - 1} | {y}", L.index(
            "Total net sales | Long-lived assets | Total net sales | Long-lived assets | Total net sales | Long-lived assets") - 1) + 2, 5 if z == y else 3)
        out = {}
        for x in L[i:]:
            c = x.split(" | ")
            k = "EMEA" if c[0] == "Netherlands" else c[0]
            out[k] = out.get(k, 0) + num(c[col])
            check(sid, x)
            if c[0] == "Total":
                break
        regions.append(out)
    return regions


for y, sid in TWENTYF.items():
    v, fy = YEARS[y], f"FY{y % 100:02d}"
    H = {k: dict(prevv[k]) for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m")}
    for i, z in enumerate(str(z) for z in range(y - 2, y + 1)):       # each year from the latest 20-F that prints it; one that repeats it to its last decimal leaves the finer figure
        for k, x, tol in (("eps_normalized", v["eps"][i], 1e-9), ("revenue_eur_b", round(v["revenue"][i] / 1e3, 6), 5.1e-5), ("diluted_shares_m", v["sh"][i], 0.0501)):
            if z in H[k] and abs(H[k][z] - x) < tol:
                continue
            assert z not in H[k], (sid, z, k, H[k].get(z), x)         # no 20-F of this range restates a year
            H[k][z] = x
    H = {k: {z: h[z] for z in sorted(h) if int(z) > y - 10} for k, h in H.items()}       # the ten fiscal years to the latest
    chain.insert(0, sid)
    r1_, r0 = regions_of(sid, y)
    names = [z for z in r1_ if z != "Total"]
    assert set(r0) == set(r1_) and len(names) == 8 and r1_["Total"] == v["revenue"][2] and r0["Total"] == v["revenue"][1]
    assert abs(sum(r1_[z] for z in names) - r1_["Total"]) < 0.31 and abs(sum(r0[z] for z in names) - r0["Total"]) < 0.31, (sid, r0, r1_)
    lead, cyc, cyc2, few = need(sid, LEAD[y]), need(sid, CYC1[y]), need(sid, CYC2[y]).rstrip("."), need(sid, "A high percentage of net sales is derived from a few customers")
    div, dq = DIVQ[y]
    need(sid, dq)
    low = load(sid).lower()
    count = {w: low.count(w) for ws in THEMES.values() for w in ws if w in low}
    assert count == COUNT[y], (sid, count)
    vint = {
        "published": PUB[sid], "sources": list(chain), "fy_label": fy, "company": "ASML Holding N.V.", "exchange": "Euronext Amsterdam", "symbol": "ASML",
        "business_line": "lithography systems for makers of integrated circuits", "kind": "CYCLICAL",
        "why": f"The FY{y} 20-F calls ASML '{lead}' and names as a risk: '{cyc}'; '{cyc2}.' It adds: '{few}'",
        **{k: H[k] for k in H}, "eps_excluded": {}, "eps_first_excluded": {"2003": prevv["eps_first_excluded"]["2003"]}, "pe_window_start": "2004-01-01",
        "normalization": "; ".join(["U.S. GAAP diluted EPS", *NORM[y]]),
        "prev_fy_op_margin": round(v["oi"][2] / v["revenue"][2] * 100, 2), "prev_fy_op_margin_note": f"{fy}, {sid}", "prev_fy_pretax_margin": round(v["pt"][2] / v["revenue"][2] * 100, 2),
        "prev_fy_pretax_margin_note": f"{fy}, {sid}", "prev_fy_gross_margin": round(v["gp"][2] / v["revenue"][2] * 100, 2), "prev_fy_sales_growth": r1(pct(v["revenue"][1], v["revenue"][2])),
        "tax_rate": round(-v["tx"][2] / v["pt"][2], 4), "tax_note": f"{fy} income taxes over pre-tax income, {sid}",
        "margin_signal_name": "Operating margin change", "groups": [[z, round(r1_[z] / 1e3, 6), r1(pct(r0[z], r1_[z]))] for z in sorted(names, key=lambda z: -r1_[z])],
        "groups_basis": f"{fy} net sales by customer location", "fcf_label": fy, "fcf_b": round((v["cfo"][2] + v["cx"][2]) / 1e3, 4),
        "fcf_note": f"operating cash flow €{v['cfo'][2]:,.1f}M less property, plant and equipment €{-v['cx'][2]:,.1f}M",
        "dividend_annual": div, "dividend_note": f"proposed for {y} ({sid})", "cash_return_text": need(sid, CASH), "theme_reads": {k: SAY[y][k].format(y) for k in THEMES if k not in LIVE[y]}}
    sheet["history_vintages"].append(vint)
    prevv = vint
assert prevv["eps_normalized"] == {"2016": 3.64, "2017": 4.79, "2018": 6.08, "2019": 6.15, "2020": 8.48, "2021": 14.34, "2022": 14.13, "2023": 19.89, "2024": 19.24, "2025": 24.71}


# ── outlooks: next-quarter net sales as a level against the year-ago quarter, in every release ──
exec(compile(_part("def guide(q, quote", 'guide("Q4 FY17"', _src18), "gen_asml_2018.py (guide)", "exec"))
guide("Q4 FY21", "ASML expects first-quarter net sales between €3.3 billion and €3.5 billion with a gross margin of around 49%.", [3300, 3500], "ASML expects 2022 net sales to grow around 20% compared to 2021.")
guide("Q1 FY22", "ASML expects second-quarter net sales between €5.1 billion and €5.3 billion with a gross margin between 49% and 50%.", [5100, 5300], "For the full year, we continue to expect a revenue growth of around 20%")
guide("Q2 FY22", "ASML expects third-quarter net sales between €5.1 billion and €5.4 billion with a gross margin between 49% and 50%.", [5100, 5400],
      "For the full year, we expect a revenue growth of around 10%. This growth is lower than previously guided as a result of an increase in the number of fast shipments expected in the remainder of 2022")
guide("Q3 FY22", "ASML expects fourth-quarter net sales between €6.1 billion and €6.6 billion with a gross margin around 49%.", [6100, 6600], "For the full year, we expect revenue of €21.1 billion with a gross margin approaching 50%")
guide("Q4 FY22", "We expect first-quarter net sales between €6.1 billion and €6.5 billion with a gross margin between 49% and 50%.", [6100, 6500], "ASML expects 2023 net sales to grow over 25% compared to 2022")
guide("Q1 FY23", "We expect second-quarter net sales between €6.5 billion and €7.0 billion with a gross margin between 50% and 51%.", [6500, 7000], "ASML expects 2023 net sales to grow over 25% compared to 2022")
guide("Q2 FY23", "We expect third-quarter net sales between €6.5 billion and €7.0 billion with a gross margin of around 50%.", [6500, 7000], "ASML expects 2023 net sales growth towards 30% compared to 2022")
guide("Q3 FY23", "We expect fourth-quarter net sales between €6.7 billion and €7.1 billion with a gross margin between 50% and 51%.", [6700, 7100],
      "Based on our current perspective, we take a more conservative view and expect a revenue number similar to 2023.")
guide("Q4 FY23", "We expect first-quarter net sales between €5.0 billion and €5.5 billion with a gross margin between 48% and 49%.", [5000, 5500], "ASML expects 2024 net sales to be similar to 2023")
guide("Q1 FY24", "We expect second-quarter total net sales between €5.7 billion and €6.2 billion with a gross margin between 50% and 51%.", [5700, 6200], "ASML expects 2024 total net sales to be similar to 2023")
guide("Q2 FY24", "We expect third-quarter total net sales between €6.7 billion and €7.3 billion with a gross margin between 50% and 51%.", [6700, 7300], "Our outlook for the full year 2024 remains unchanged.")
guide("Q3 FY24", "We expect fourth-quarter total net sales between €8.8 billion and €9.2 billion with a gross margin between 49% and 50%", [8800, 9200],
      "ASML expects 2025 total net sales to be between €30 billion and €35 billion, with a gross margin between 51% and 53%")
guide("Q4 FY24", "We expect first-quarter total net sales between €7.5 billion and €8.0 billion, with a gross margin between 52% and 53%.", [7500, 8000],
      "ASML expects 2025 total net sales to be between €30 billion and €35 billion, with a gross margin between 51% and 53%")
guide("Q1 FY25", "We expect second-quarter total net sales between €7.2 billion and €7.7 billion, with a gross margin between 50% and 53%", [7200, 7700],
      "ASML continues to expect 2025 total net sales to be between €30 billion and €35 billion, with a gross margin between 51% and 53%")
guide("Q2 FY25", "We expect third-quarter total net sales between €7.4 billion and €7.9 billion, with a gross margin between 50% and 52%.", [7400, 7900], "For the full year 2025, we expect a 15% increase in total net sales and a gross margin of around 52%")
guide("Q3 FY25", "We expect fourth-quarter total net sales between €9.2 billion and €9.8 billion, with a gross margin between 51% and 53%.", [9200, 9800], "For the full year 2025, we expect an increase of around 15% in total net sales")
guide("Q4 FY25", "We expect first-quarter 2026 total net sales between €8.2 billion and €8.9 billion, with a gross margin between 51% and 53%.", [8200, 8900],
      "For the full year 2026, we expect total net sales to be between €34 billion and €39 billion, with a gross margin between 51% and 53%")
guide("Q1 FY26", "We expect second-quarter 2026 total net sales between €8.4 billion and €9.0 billion, with a gross margin between 51% and 52%.", [8400, 9000],
      "we now expect total net sales for 2026 to be between €36 billion and €40 billion, with a gross margin between 51% and 53%")
guide("Q2 FY26", "We expect third-quarter 2026 total net sales between €11.0 billion and €12.0 billion, with a gross margin between 55% and 57%.", [11000, 12000],
      "we now expect total net sales for 2026 to be between €43 billion and €45 billion, with a gross margin between 54% and 56%")
guide("Q3 FY26", "We expect fourth-quarter 2026 total net sales between €14.2 billion and €15.2 billion, with a gross margin around 57%.", [14200, 15200],
      "We expect total net sales for 2026 to be between €44 billion and €45 billion, with a gross margin around 56%")

for g in sheet["guides"]:                                    # every release of the range also gives the current year's net sales, in figures or words: display only
    if g["published"] >= RANGE_START:
        g["year_words"] = True
for sid, words in (("AM106", "Expected sales for the full year €21.1 billion at the midpoint of the Q4 guidance"), ("AM112", "ASML confirms its expectation to grow net sales towards 30% in 2023"),
                   ("AM116", "ASML continues to expect 2024 total net sales to be similar to 2023"), ("AM117", "ASML expects 2024 total net sales of around €28 billion")):
    need(sid, words)

# the year's dividend; an interim dividend states no rate for the year, so the last year's stands beside it (the interims are in the prints' cash_return_text)
for sid, x, words in (("AM102", 5.50, "ASML intends to declare a total dividend in respect of 2021 of €5.50 per ordinary share."), ("AM108", 5.80, "ASML intends to declare a total dividend for the year 2022 of €5.80 per ordinary share"),
                      ("AM113", 6.10, "ASML intends to declare a total dividend for the year 2023 of €6.10 per ordinary share"), ("AM119", 6.40, "ASML intends to declare a total dividend for the year 2024 of €6.40 per ordinary share"),
                      ("AM124", 7.50, "ASML intends to declare a total dividend for the year 2025 of €7.50 per ordinary share")):
    sheet["dividends"].append({"published": PUB[sid], "source": sid, "annual": x, "note": f"the release of {PUB[sid]}: '{need(sid, words)}'"})
exec(compile(_part("def note(sid, *quotes", 'note("AM54", "ASML Holding', _src14), "gen_asml_2014.py (notes)", "exec"))
note("AM100", "there was a fire last night inside a part of its factory in Berlin, Germany.", "At this point it is too early to make any statement on the damage or whether the incident will have any impact on the output plan for this year.")
note("AM101", "As to EUV, the fire affected part of the production area of the wafer clamp, a module in our EUV systems.", "We are still in the process of completing the recovery plan for this production area")
note("AM102", "Based on our current insights, we believe we can manage the consequences of this fire without significant impact on our system output for 2022")
note("AM107", "2025: annual revenue between approximately €30 billion and €40 billion with a gross margin between approximately 54% and 56%",
     "2030: annual revenue between approximately €44 billion and €60 billion with a gross margin between approximately 56% and 60%", tail=AIM)
note("AM107", "We intend to repurchase shares up to an amount of €12.0 billion")
note("AM118", "we expect annual revenue between approximately €44 billion and €60 billion with gross margin between approximately 56% and 60% by 2030", tail=AIM)
note("AM123", "our partnership with Mistral AI allows us to embed AI across our entire holistic portfolio")
note("AM124", "ASML intends to strengthen its focus on engineering and innovation in critical areas of the company through the streamlining of the Technology and the IT organizations.")
sheet["notes"].sort(key=lambda n: n["published"])

# the one-off test, EUR millions: reported net income against that without the listed items
ONE = {"2021": {"items": {"gain on the sale of Berliner Glas subsidiaries": 213.7}, "source": "AM103"}, "2022": {"items": {}, "source": "AM109"}, "2023": {"items": {}, "source": "AM114"}, "2024": {"items": {}, "source": "AM120"},
       "2025": {"items": {}, "source": "AM125"}}
ONE["2021"]["quote"] = need("AM103", "A pre-tax gain of €213.7 million was recognized on these transactions which was recorded in the line item Other income")
for y, o in ONE.items():
    o = ONE[y] = {"net_income": r1(YEARS[int(y)]["ni"][2]), **o}
    clean = o["net_income"] - sum(o["items"].values())
    o["net_income_without"] = r1(clean)
    assert 0.5 * clean < o["net_income"] < 2 * clean
    o["verdict"] = "kept"
sheet["one_off_tests"].update(ONE)

out = json.dumps(sheet, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_asml_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{len(sheet['sources'])} sources, {len(sheet['history_vintages'])} vintages, {len(sheet['prints'])} prints, {len(sheet['guides'])} outlooks, {sum(map(len, CHECK.values()))} strings on the new checklist")
