#!/usr/bin/env python3
"""
Extend retro/facts/BIIB.json (Biogen Inc., Nasdaq: BIIB, CIK 875045) with 2022-2026: the facts public from 2022-01-01 to 2026-12-18, from the
company's own filings.

    python3 -I retro/generators/biib/gen_biib_2022.py BIIB_DIR [--check]        # after gen_biib.py, _2010, _2014 and _2018 (the base, byte for byte)
    python3 -I retro/tools/verbatim.py BIIB_DIR/checklist_biib_2022.json

BIIB_DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 875045 BIIB_DIR
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 875045 BIIB_DIR --from 2010-01-01 --to 2021-12-31 --forms 10-K        # the words the theme readings search for
Every earlier source, vintage, print, guide and record is asserted unchanged and this script only appends. The reading helpers are gen_biib.py's
own, executed from its text. Figures are kept in $ thousands inside this script; every filing of the range prints $ millions with one decimal.
--check compares the output with the committed sheet, cut back to the base first.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_biib.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_biib.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

LAST_BASE = 95                                      # BI1-BI95 are the sheet's sources to 2021
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names", "company_actions", "distributions")
NEW_DOC = "_doc_2022_2026"
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:                                          # cut the committed sheet back to the base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < "2022-01-01"] for k in LISTS},
            "one_off_tests": {k: v for k, v in BASE["one_off_tests"].items() if int(k) <= 2020},
            "theme_readings": {k: v for k, v in BASE["theme_readings"].items() if k not in ("GENAI", "GLP1")}}
    BASE.pop(NEW_DOC, None)
assert all(x["published"] < "2022-01-01" for k in LISTS for x in BASE[k]) and NEW_DOC not in BASE, "start from gen_biib_2018.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE and [len(BASE[k]) for k in ("prints", "history_vintages", "guides", "company_actions")] == [57, 15, 46, 16]
BASE0 = copy.deepcopy(BASE)
CUTOFF = "2026-12-18"
usd = lambda x: f"${x / 1000:,.1f}M" if x >= 0 else f"$({-x / 1000:,.1f})M"
eps_ = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"          # a loss in parentheses

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2021: ("0000875045-22-000007", "BI96"), 2022: ("0000875045-23-000009", "BI97"), 2023: ("0000875045-24-000009", "BI98"),
        2024: ("0000875045-25-000009", "BI99"), 2025: ("0000875045-26-000013", "BI100")}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Biogen Inc. FY{fy} 10-K", "statements of income, cash flows, product revenues, risk factors")
        for fy, (acc, sid) in TENK.items()}
_acc = ["22-000003", "22-000013", "22-000020", "22-000028", "23-000005", "23-000012", "23-000027", "23-000035", "24-000004", "24-000012", "24-000022", "24-000030",
        "25-000004", "25-000014", "25-000035", "25-000047", "26-000011", "26-000042", "26-000073", "26-000094"]
_when = {1: "late April", 2: "late July", 3: "late October", 4: "early February"}
REL, _y, _q = [], 2021, 4
for _i, _a in enumerate(_acc):
    _ny, _nq = (_y + 1, 1) if _q == 4 else (_y, _q + 1)
    REL.append((f"Q{_q} {_y}", "0000875045-" + _a, f"BI{101 + _i}", f"Q{_nq} {_ny} print ({_when[_nq]})"))
    _y, _q = _ny, _nq
assert REL[-1][0] == "Q3 2026"
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*pressrele.rows.txt", f"Biogen Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)",
                  "statement of income, non-GAAP reconciliation, product revenues, guidance") for q, acc, sid, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
EIGHT = {  # the other 8-Ks used: accession, document, title, what it supports
    "BI121": ("0001193125-23-133476", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2023-05-03 (Item 8.01: TECFIDERA's market protection in the European Union)", "the end of the protection period"),
    "BI122": ("0001193125-23-196808", "EX-99.1__*.rows.txt", "Biogen Inc. 8-K of 2023-07-28 (Item 8.01, exhibit 99.1: the agreement to acquire Reata)", "the price a share and the enterprise value"),
    "BI123": ("0001193125-23-242617", "EX-99.1__*.rows.txt", "Biogen Inc. 8-K of 2023-09-26 (Item 8.01, exhibit 99.1: the acquisition of Reata completed)", "the completion and its expected effect on non-GAAP EPS"),
    "BI124": ("0000875045-25-000027", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2025-07-07 (Item 2.02: acquired research expense of the second quarter)", "the charge and its effect on EPS"),
    "BI125": ("0000875045-25-000040", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2025-10-14 (Item 2.02: acquired research expense of the third quarter)", "the charge and its effect on EPS"),
    "BI126": ("0000875045-26-000003", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2026-01-13 (Item 2.02: acquired research expense of the fourth quarter)", "the charge and its effect on EPS"),
    "BI127": ("0001193125-26-134889", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2026-03-31 (Item 1.01: the agreement to acquire Apellis)", "the offer and its price a share"),
    "BI128": ("0000875045-26-000039", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2026-04-06 (Item 2.02: acquired research expense of the first quarter)", "the charge and its effect on EPS"),
    "BI129": ("0001193125-26-222908", "EX-99.1__*.rows.txt", "Biogen Inc. 8-K of 2026-05-14 (Item 2.01, exhibit 99.1: the acquisition of Apellis completed)", "the completion, the price and the two medicines"),
    "BI130": ("0000875045-26-000068", "8-K__*.rows.txt", "Biogen Inc. 8-K of 2026-07-01 (Item 2.02: acquired research expense of the second and third quarters)", "the charges and their effect on EPS")}
P8K = {sid: source(sid, acc, "eightk", pat, title, sup) for sid, (acc, pat, title, sup) in EIGHT.items()}


def in_millions(p, heading):
    i = line_index(p, heading)
    assert any(re.search(r"(?i)\(.*in millions", l) for l in text(p).split("\n")[i:i + 5]), (p, heading, "the table's unit")
    return i


# ══════════════════════════════════════════════════════════════════
# 2. The one-off test (method r2) on 2021-2025, from each Q4 release's own reconciliation table
# ══════════════════════════════════════════════════════════════════
ONE_OFF = {"impairment charges", "impairment of acquired intangible assets", "impairment of right-of-use asset", "acquired in-process research and development", "restructuring charges",
           "restructuring charges and other cost saving initiatives", "(gain) loss on fair value remeasurement of contingent consideration", "(gain) loss on equity security investments",
           "(gain) loss on divestiture of Hillerød, Denmark manufacturing operations", "gain on sale of equity interest in Samsung Bioepis", "(gain) loss on sale of equity interest in Samsung Bioepis and other investments",
           "litigation settlement agreement and settled fees", "litigation settlement agreement", "litigation matters", "(gain) on sale of building", "premium paid on debt exchange or early debt redemption",
           "amortization of Reata inventory step-up", "amortization of Reata inventory fair value step-up", "acceleration of share-based compensation expense and related taxes",
           "acquisition-related transaction and integration costs", "other"}
AFTER_TAX = {"valuation allowance associated with TECFIDERA IP court decision", "U.S. tax reform"}               # tax items, as printed
RECUR = "amortization of acquired intangible assets"
EQUITY = "net distribution to noncontrolling interests & amortization of equity in (income) loss of investee"      # recurring for the most part, after tax as printed
TAX = {"income tax effect related to Non-GAAP reconciling items", "international reorganization & income tax effect related to Non-GAAP reconciling items"}


def one_offs(p):
    """The fiscal year's column (the third of four) of the net income reconciliation, $ millions."""
    ls = text(p).split("\n")
    i = line_index(p, r"^Total net income (\(loss\) )?attributable to Biogen Inc\., GAAP \|")
    o = dict(ni=cells(ls[i])[2], off=0.0, taxi=0.0, rec=0.0, eq=0.0, tax=0.0, items=[])
    quote(p, ls[i])
    for l in ls[i + 1:i + 30]:
        v = cells(l)
        if len(v) != 4:
            assert "|" not in l, (p, l)
            continue
        quote(p, l)
        if re.match(r"Total net income (\(loss\) )?attributable to Biogen Inc\., Non-GAAP", l):
            assert abs(sum(o[k] for k in ("ni", "off", "taxi", "rec", "eq", "tax")) - v[2]) < 0.35, (p, o, v)       # the table adds up (rounded lines)
            return {k: round(x, 1) if k != "items" else x for k, x in o.items()}
        m = re.fullmatch(r"(?:Plus|Less): (.*?)(?: [A-H])?", l.split("|")[0].strip())
        assert m, (p, l)
        lab, x = m[1], v[2]
        k = "off" if lab in ONE_OFF else "taxi" if lab in AFTER_TAX else "rec" if lab == RECUR else "eq" if lab == EQUITY else "tax" if lab in TAX else None
        assert k, (p, "an item not read as one-off or recurring", lab)
        o[k] += x
        if k in ("off", "taxi") and x:
            o["items"].append([lab, x])
    raise AssertionError(p)


SHOW = {}
for y in range(2021, 2026):
    o = one_offs(PREL[f"Q4 {y}"])
    keep = 1 + o["tax"] / (o["off"] + o["rec"])          # the pre-tax items at the table's own tax rate, the tax items as printed
    after = o["off"] * keep + o["taxi"]
    assert after < o["ni"] and after > -0.5 * o["ni"], (y, "the one-off test and its mirror", o, after)          # no year of the range is distorted
    SHOW[y] = {"net_income_m": o["ni"], "one_offs_m": o["off"], "tax_items_m": o["taxi"], "one_offs_after_tax_m": round(after, 1), "reported_over_without": round(o["ni"] / (o["ni"] + after), 3),
               "items": o["items"], "distorted": False}
    # wider readings: charges the company's table leaves in both measures (2021, 2025), and the gains of 2022 without that year's losses
    extra, what = {2021: (285.0 + 164.0, "with $285M of payments to collaboration partners and $164M of ADUHELM inventory charges, which the company's own table leaves in, read as one-offs too"),
                   2025: (471.8, "with the $471.8M of acquired research, upfront and milestone expense, which the company's own table leaves in, read as a one-off too")}.get(y, (0, ""))
    if extra:
        w = (o["off"] + extra) * keep + o["taxi"]
        assert w < o["ni"], (y, w)
        SHOW[y].update(wider_after_tax_m=round(w, 1), wider_reported_over_without=round(o["ni"] / (o["ni"] + w), 3), wider_note=what)
    if y == 2022:
        gains = sum(x for _, x in o["items"] if x < 0)
        w = gains * keep
        SHOW[y].update(gains_alone_after_tax_m=round(w, 1), gains_alone_reported_over_without=round(o["ni"] / (o["ni"] + w), 3),
                       wider_note="the year's gains alone, its one-off losses left in: more than double, so on that reading FY2022 would be out; the rule's earlier uses net the listed items")
quote(PREL["Q4 2021"], "Full year 2021 GAAP and Non-GAAP R&D expense includes a total of $285 million in payments related to our collaborations")
quote(PREL["Q4 2021"], "Fourth quarter 2021 GAAP and Non-GAAP cost of sales includes approximately $164 million in charges associated with inventory and purchase commitments in excess of forecasted demand related to ADUHELM.")

# ══════════════════════════════════════════════════════════════════
# 3. The earnings releases
# ══════════════════════════════════════════════════════════════════
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
CD20 = r"Revenue from anti-CD20 therapeutic programs"
OTHER = r"Other|Contract manufacturing, royalty and other revenue"
ALZ = r"Revenue from LEQEMBI Collaboration|Alzheimer's collaboration [Rr]evenue"
PRETAX = r"(\(Loss\) )?Income (\(loss\) )?before income tax (\(benefit\) )?expense( and equity in (\(income\) )?loss of investee, net of tax)?"
NETINC = r"Net (\(loss\) )?income (\(loss\) )?attributable to Biogen Inc\."
DIL = r"Diluted earnings (\(loss\) )?per share attributable to Biogen Inc\."
BIOSIM = ("BENEPALI", "FLIXABI", "IMRALDI", "BYOOVIZ", "TOFIDENCE")


def clean(lab):
    lab = re.sub(r"\(\d\)", "", lab.strip())
    return re.sub(r"\W+$", "", re.sub(r"(®|™|TM\b|\*|\^|\+)", "", lab)).strip().upper()


def products(p, lo, want):
    """The product table's rows from line lo to its total: {label: [current, year-ago]} in $ thousands. Two periods, each U.S., rest of world, total."""
    ls, out = text(p).split("\n"), {}
    k0 = line_index(p, r"^TECFIDERA[®TM*]* \|", 0, lo)
    k1 = next(k for k in range(k0, k0 + 45) if re.match(r"Total product revenue", ls[k]))
    two = lambda l: [round(cells(l)[2] * 1000), round(cells(l)[5] * 1000)]
    assert len(cells(ls[k1])) == 6 and two(quote(p, ls[k1])) == want, (p, ls[k1], want)
    for l in ls[k0:k1]:
        if "|" not in l:
            assert re.search(r":$|^\d+$", l.strip()), (p, l)
            continue
        lab, v = clean(l.split("|")[0]), cells(l)
        assert len(v) == 6, (p, l)
        if lab.startswith("SUBTOTAL") or re.match(r"TOTAL .*PRODUCT REVENUE", lab):
            continue
        quote(p, l)
        got = two(l)
        for tot, parts in (("TOTAL FUMARATE", ("TECFIDERA", "VUMERITY")), ("TOTAL INTERFERON", ("AVONEX", "PLEGRIDY"))):
            if lab == tot:
                assert all(abs(sum(out[s][c] for s in parts) - got[c]) <= 101 for c in (0, 1)), (p, lab)
                for s in parts:
                    out.pop(s)
                lab = tot.split()[1]
        assert lab not in out, (p, lab)
        out[lab] = got
    assert all(abs(sum(x[c] for x in out.values()) - want[c]) <= 350 for c in (0, 1)), (p, out, want)
    return out, k1


def release(q):
    """The release's figures ($ thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p, out = PREL[q], {}
    i0 = i = in_millions(p, r"(?i)^(condensed )?consolidated statements? of income$")
    for k, rx in (("product", r"Product, net|Product revenue, net"), ("jv", CD20), ("alz", ALZ), ("roy", OTHER), ("total", r"Total revenue"),
                  ("cos", r"Cost of sales, excluding amortization and impairment of acquired intangible assets"), ("pretax", PRETAX), ("taxes", r"Income tax \(benefit\) expense"), ("ni", NETINC)):
        if k == "alz" and not rows_in(p, i0, i + 8, rx):
            out[k] = None
            continue
        out[k], j = row(p, rx, 0, i0, i0 + 60)
        out[k] = [round(x * 1000) for x in out[k]]
        i = j
    hits = rows_in(p, i, i + 12, DIL)
    assert len(hits) == 2, (q, hits)                      # the EPS, then the share count
    for k, (_, l) in zip(("eps", "shares"), hits):
        quote(p, l)
        out[k] = cells(l)
    out["shares"] = [round(x * 1000) for x in out["shares"]]
    n = len(out["product"])
    assert n == (2 if q[1] == "1" else 4), (q, out)
    out["alz_line"] = out["alz"] is not None
    out["alz"] = out["alz"] or [0] * n
    assert all(len(v) == n for v in out.values() if isinstance(v, list)), (q, out)
    for c in range(n):
        assert abs(out["product"][c] + out["jv"][c] + out["alz"][c] + out["roy"][c] - out["total"][c]) <= 160, (q, c)
        assert abs(out["ni"][c] / out["shares"][c] - out["eps"][c]) < 0.015, (q, c, out["ni"][c] / out["shares"][c], out["eps"][c])
    ng = row(p, r"Total diluted earnings (\(loss\) )?per share, Non-GAAP( 1)?", 0, i)[0]
    assert len(ng) == n
    out["nongaap"] = [ng[0]] + ([ng[2]] if q[1] == "4" else [])
    j = line_index(p, r"^PRODUCT REVENUE", 0, i)
    out["products"], k = products(p, j, out["product"][:2])
    if q[1] == "4":
        out["products_fy"], _ = products(p, k + 1, out["product"][2:])
    oc, _ = row(p, r"OCREVUS royalties|Royalty revenue on sales of OCREVUS", 0, i)
    rg, _ = row(p, r"RITUXAN/GAZYVA®(/LUNSUMIO™)? revenue|Biogen’s share of pre-tax profits in the U\.S\. for RITUXAN, GAZYVA and LUNSUMIO", 0, i)
    ot = rows_in(p, i, 10 ** 9, r"Other revenues? from anti-CD20 (therapeutic )?programs")
    rest = cells(quote(p, ot[0][1]))[0] if ot else 0.0
    out["ocrevus"], out["rituxan"], out["lunsumio"] = oc[0] * 1000, rg[0] * 1000, "LUNSUMIO" in text(p)[text(p).index("TABLE 3"):].split("TABLE 4")[0]
    assert abs((oc[0] + rg[0] + rest) * 1000 - out["jv"][0]) <= 160, (q, oc[0], rg[0], rest, out["jv"][0])
    k = line_index(p, r"^Revenue change at constant currency \|")
    a, b = text(p).split("\n")[k - 2], text(p).split("\n")[k]
    assert a.startswith("Revenue change, as reported") and re.match(r"(?i)total revenue:?$", text(p).split("\n")[k - 3].strip()), (q, a)
    assert abs(cells(quote(p, a))[0] - pct(*out["total"][:2])) < 0.051, (q, a, pct(*out["total"][:2]))
    out["cc"] = cells(quote(p, b))[0]
    return out


R = {q: release(q) for q, *_ in REL}
FUM, IFN = lambda d: d["FUMARATE"], lambda d: d["INTERFERON"]
BIOS = lambda d: [sum(d.get(k, [0, 0])[c] for k in BIOSIM) for c in (0, 1)]
NIL = [0, 0]
grow = lambda v: "new" if v[1] == 0 else f"{pct(*v):+.1f}%"


def groups_of(d, product, jv, alz, total, y):
    """the segment bridge's lines ($ thousands, year and prior year). A line needs a figure for the year before; the rest is in the two 'other' lines"""
    named = [["TECFIDERA and VUMERITY", *FUM(d)], ["AVONEX and PLEGRIDY", *IFN(d)], ["TYSABRI", *d["TYSABRI"]], ["SPINRAZA", *d["SPINRAZA"]], ["Biosimilars", *BIOS(d)]]
    if d.get("SKYCLARYS", NIL)[1]:
        named.append(["SKYCLARYS", *d["SKYCLARYS"]])
    rest = [product[c] - sum(x[1 + c] for x in named) for c in (0, 1)]
    oth = [total[c] - product[c] - jv[c] for c in (0, 1)]
    g = named + [["Other products", *rest], ["Anti-CD20 programs", *jv]]
    if alz[1]:
        g.append(["Alzheimer's collaboration", *alz])
        oth = [oth[c] - alz[c] for c in (0, 1)]
    g.append(["Other revenues", *oth])
    assert all(x[1] > 0 and x[2] > 0 for x in g) and abs(sum(x[1] for x in g) - total[0]) < 3, (y, g)
    return sorted(([n, BN(a), pct(a, b)] for n, a, b in g), key=lambda x: -x[1])


SAID = {  # one or two sentences of the release: what moved the quarter's revenues, earnings or margin
    "Q4 2021": ["Fourth quarter 2021 GAAP and Non-GAAP cost of sales includes approximately $164 million in charges associated with inventory and purchase commitments in excess of forecasted demand related to ADUHELM."],
    "Q1 2022": ["Non-GAAP diluted EPS $3.62; EPS negatively impacted by $0.76 due to ADUHELM inventory write-offs"],
    "Q2 2022": ["Second quarter GAAP other income was $429 million, primarily driven by an approximately $1.5 billion gain on the sale of our equity stake in the Samsung Bioepis Joint Venture, partially offset by net unrealized "
                "losses on strategic equity investments of $77 million, net interest expense of $53 million, and $900 million, plus estimated fees and expenses, related to an agreement in principle to resolve previously "
                "disclosed qui tam litigation relating to conduct prior to 2015."],
    "Q3 2022": ["Third quarter GAAP gain of $504 million resulted from Biogen’s sale of its building at 125 Broadway as part of an initiative to optimize its office footprint in Cambridge, MA to align with reduced space "
                "requirements under hybrid work models."],
    "Q4 2022": ["In the fourth quarter of 2022, Biogen discontinued further development of vixotrigine (BIIB074) for the treatment of neuropathic pain, resulting in a GAAP impairment charge of approximately $120 million.",
                "In addition, this decision resulted in a GAAP pre-tax gain of approximately $195 million due to an adjustment to the value of contingent consideration obligations related to vixotrigine."],
    "Q1 2023": ["First quarter 2023 GAAP and Non-GAAP cost of sales includes approximately $45 million of idle capacity charges."],
    "Q2 2023": ["Second quarter 2023 GAAP other income was $121 million, primarily driven by net unrealized gains on strategic equity investments of $107 million."],
    "Q3 2023": ["The increase in GAAP R&D and SG&A expense in the third quarter of 2023, as compared to the third quarter of 2022, of approximately $187 million and $225 million, respectively, was primarily due to "
                "acquisition related charges incurred in connection with our recent acquisition of Reata, including of stock-based compensation expense associated with the accelerated vesting of stock options previously "
                "granted to Reata employees.",
                "Third quarter 2023 GAAP other expense was $300 million, primarily driven by net unrealized loss on strategic equity investments of $302 million."],
    "Q4 2023": ["GAAP and Non-GAAP diluted EPS negatively impacted by $0.35 related to previously disclosed closeout costs for ADUHELM"],
    "Q1 2024": ["There were no idle capacity charges in the first quarter of 2024.", "First quarter 2024 GAAP other expense was $94 million, primarily driven by net interest expense and net unrealized losses on strategic "
                "equity investments of $31 million."],
    "Q2 2024": ["GAAP and Non-GAAP diluted EPS includes $0.52/share benefit from sale of one of Biogen's two priority review vouchers (PRV)"],
    "Q3 2024": ["In the third quarter 2024 as compared to the third quarter of 2023, the decrease in GAAP SG&A expense of approximately $200 million was primarily due to approximately $196 million of equity-based "
                "compensation expense recognized in 2023 related to the acquisition of Reata and cost-reduction measures realized in 2024 in connection with the Company's Fit for Growth initiative."],
    "Q4 2024": ["Fourth quarter 2024 GAAP other expense was approximately $150 million and includes approximately $78 million of net losses on strategic equity investments and approximately $42 million of net interest expense."],
    "Q1 2025": ["First quarter 2025 GAAP and Non-GAAP diluted EPS reflects the ~($0.95) impact from a $165 million upfront transaction payment to Stoke related to the collaboration agreement for zorevunersen in Dravet syndrome."],
    "Q2 2025": ["Second quarter 2025 GAAP and Non-GAAP diluted EPS reflects the approximately ($0.26) impact from $47 million of acquired IPR&D, upfront and milestone expense."],
    "Q3 2025": ["The increase in third quarter 2025 GAAP cost of sales as a percentage of total revenue was driven primarily by a pre-tax charge related to a judgment on Genentech’s claim for past royalties and interest on "
                "sales of TYSABRI, partially offset by favorable product mix, particularly the year-over-year decrease in contract manufacturing revenue."],
    "Q4 2025": ["Fourth quarter 2025 GAAP and Non-GAAP acquired IPR&D, upfront and milestone expense was approximately $222 million.",
                "Fourth quarter 2025 GAAP other expense was approximately $154 million and includes approximately $131 million related to litigation matters."],
    "Q1 2026": ["Contract manufacturing, royalty and other revenue benefitted from the acceleration of manufacturing activity in the first quarter."],
    "Q2 2026": ["Second quarter 2026 GAAP and Non-GAAP acquired IPR&D, upfront and milestone expense was $164 million.",
                "$97 million of revenue recognized by Biogen following the close of the Apellis acquisition on May 14, 2026"],
    "Q3 2026": ["GAAP diluted EPS of $(0.14) driven primarily by transaction-related charges; Non-GAAP diluted EPS of $2.62, reflecting $284 million of acquired IPR&D, upfront and milestone expense"],
}
BUY = {
    "Q4 2021": "Throughout 2021 Biogen repurchased approximately 6.0 million shares of the Company’s common stock for a total value of $1,800 million.",
    "Q1 2022": "No shares were repurchased in the first quarter of 2022.",
    "Q2 2022": "In the second quarter of 2022 Biogen repurchased approximately 2.4 million shares of the Company's common stock for a total value of $500 million.",
    "Q3 2022": "In the third quarter of 2022 Biogen repurchased approximately 1.2 million shares of the Company's common stock for a total value of $250 million.",
    "Q4 2022": "Throughout 2022 Biogen repurchased approximately 3.6 million shares of the Company's common stock for a total value of $750 million."}
for _q, _w in (("Q1 2023", "first quarter of 2023"), ("Q2 2023", "second quarter of 2023"), ("Q3 2023", "third quarter of 2023"), ("Q4 2023", "fourth quarter of 2023"),
               ("Q1 2024", "first quarter of 2024"), ("Q2 2024", "second quarter of 2024"), ("Q3 2024", "third quarter of 2024")):
    BUY[_q] = f"No shares of the Company’s common stock were repurchased in the {_w}."
EARLIER = {p["quarter"]: p["raw"] for p in BASE["prints"]}
PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "before the open" in filed and pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    t, t0 = r["total"][:2]
    lc = r["cc"]
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    d = r["products"]
    note = " ".join("'" + quote(p, x) + "'" for x in SAID[q])
    last = EARLIER[f"Q{qn} {fy - 1}"]                      # the year-ago column against the release that first printed the quarter
    for k, c in (("rev_m", "total"), ("product_m", "product"), ("jv_m", "jv"), ("cos_m", "cos"), ("pretax_m", "pretax")):
        assert abs(last[k] - M(r[c][1])) <= 0.051, (q, "a restated year-ago column", k, last[k], M(r[c][1]))
    mix = [f"{n} {usd(v[0])} {grow(v)}" for n, v in (("TECFIDERA and VUMERITY", FUM(d)), ("AVONEX and PLEGRIDY", IFN(d)), ("TYSABRI", d["TYSABRI"]), ("SPINRAZA", d["SPINRAZA"]),
                                                    *((n, d[n]) for n in ("SKYCLARYS", "ZURZUVAE", "SYFOVRE", "EMPAVELI") if d.get(n, NIL)[0]), ("biosimilars", BIOS(d)))]
    alz = ""
    if r["alz_line"]:
        alz = f", the company's share of the LEQEMBI collaboration {usd(r['alz'][0])}" + (f" against {usd(r['alz'][1])}" if r["alz"][1] else "")
    if q not in BUY:
        assert not re.search(r"(?i)repurchased", text(p)), (q, "a repurchase sentence")
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "jv_m": M(r["jv"][0]), "jv_prior_m": M(r["jv"][1]), "fx_m": None, "diluted_shares_m": M(r["shares"][0]), "cc_pct": lc},
           "sales_b": round(t / 1e6, 3), "sales_pct": pct(t, t0), "product_pct": pct(*r["product"][:2]), "jv_pct": pct(*r["jv"][:2]),
           "mix_note": (f"product revenues {usd(r['product'][0])} {pct(*r['product'][:2]):+.1f}% ({', '.join(mix)}), revenues from anti-CD20 therapeutic programs "
                        f"{usd(r['jv'][0])} {pct(*r['jv'][:2]):+.1f}% (RITUXAN{', GAZYVA and LUNSUMIO' if r['lunsumio'] else ' and GAZYVA'} {usd(r['rituxan'])}, OCREVUS royalties {usd(r['ocrevus'])}){alz}"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": lc, "lc_stated": True,
           "lc_note": f"total revenues {pct(t, t0):+.1f}% as reported, {lc:+.1f}% at constant currency (the release's own reconciliation)",
           "cash_return_text": "no cash dividend; " + ("'" + quote(p, BUY[q]) + "'" if q in BUY else "the release reports no share repurchase"), "next_print": nxt,
           "eps_note": f"GAAP diluted EPS {eps_(r['eps'][0])} against {eps_(r['eps'][1])}; the company's non-GAAP {eps_(r['nongaap'][0])} is shown only (it removes the amortization of acquired intangible assets, which recurs)",
           "note": note, "jv_name": "Anti-CD20 programs"}
    if qn == 4:
        c = {k: v[2:] for k, v in r.items() if isinstance(v, list) and len(v) == 4}
        y, s = f"FY{fy % 100:02d}", SHOW[fy]
        said = (f"a net gain of ${-s['one_offs_after_tax_m']:,.1f}M after tax against net income of ${s['net_income_m']:,.1f}M" if s["one_offs_after_tax_m"] < 0 else
                f"${s['one_offs_after_tax_m']:,.1f}M net after tax against net income of ${s['net_income_m']:,.1f}M")
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes {usd(c['pretax'][0])} / total revenues {usd(c['total'][0])} ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "product_pct": pct(*c["product"]), "jv_pct": pct(*c["jv"]),
            "groups": groups_of(r["products_fy"], c["product"], c["jv"], c["alz"], c["total"], fy),
            "groups_basis": f"{y} revenues by product and source ({q} release)",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4), "tax_note": f"{y} income taxes {usd(c['taxes'][0])} / pre-tax {usd(c['pretax'][0])}",
            "one_off_test": s,
            "normalization_note": (f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (its listed one-off items are {said}, below the one-off test's line: kept; the company's non-GAAP "
                                   f"${r['nongaap'][1]:.2f} also removes the amortization of acquired intangible assets, which recurs: shown only)")}
        assert abs(s["net_income_m"] - c["ni"][0] / 1000) < 0.06, (q, s)
    PRINTS.append(rec)
    EARLIER[q] = rec["raw"]

# ══════════════════════════════════════════════════════════════════
# 4. The guides: a non-GAAP EPS range only in every year; revenues in dollars for 2022, in words from 2023, 'flat' and 'flat to increasing 1%' in 2025
# ══════════════════════════════════════════════════════════════════
GUIDES = []
FYREV = {2021: R["Q4 2021"]["total"][2]}
NOGAAP = "Biogen does not provide guidance for GAAP reported financial measures (other than revenue)"
NOACQ = "This financial guidance does not include any impact from potential acquisitions or large business development transactions or pending and future litigation, as all are hard to predict, or any impact of potential tax or healthcare reform."
MSD = "Mid-single digit percentage decline versus reported full year 2022"
FLAT = "flat is read as 0%, the growth is at constant currency"
for q, fy, ng, nq, rq, rev, growth, scope in (
        ("Q4 2021", 2022, [14.25, 16.00], "Biogen expects full year 2022 Non-GAAP diluted EPS to be between $14.25 and $16.00.", "Biogen expects full year 2022 revenue to be between $9.7 billion and $10.0 billion.", [9.7, 10.0], None,
         "This guidance assumes we will not have any write-offs of ADUHELM inventory in 2022, which is valued at approximately $225 million as of December 31, 2021."),
        ("Q1 2022", 2022, [14.25, 16.00], "$14.25 to $16.00", "$9.7 to $10.0 billion", [9.7, 10.0], None,
         "Biogen expects the decreased revenue from these high margin products as well as the ADUHELM inventory write-offs to reduce its gross margin percentage compared to 2021."),
        ("Q2 2022", 2022, [15.25, 16.75], "$15.25 to $16.75", "$9.9 to $10.1 billion", [9.9, 10.1], None,
         "This guidance assumes continued declines in RITUXAN revenue due to biosimilar competition, as well as continued erosion of TECFIDERA revenue in the U.S. due to generic entry."),
        ("Q3 2022", 2022, [16.50, 17.15], "$16.50 to $17.15", "$10.0 to $10.15 billion", [10.0, 10.15], None,
         "This guidance assumes continued declines in RITUXAN revenue due to biosimilar competition, as well as continued erosion of TECFIDERA® revenue due to generic entry."),
        ("Q4 2022", 2023, [15.00, 16.00], "$15.00 to $16.00", MSD, None, None,
         "Biogen will record its share of net commercial profits and losses for LEQEMBI in the U.S. as a component of total revenue, which is expected to be a headwind to revenue in 2023."),
        ("Q1 2023", 2023, [15.00, 16.00], "$15.00 to $16.00", MSD, None, None, NOACQ),
        ("Q2 2023", 2023, [15.00, 16.00], "$15.00 to $16.00", MSD, None, None, NOACQ),
        ("Q3 2023", 2023, [14.50, 15.00], "$14.50 to $15.00 Reflecting ~$0.75 of dilution from Reata acquisition which closed September 26, 2023",
         "Low-single digit percentage decline versus reported full year 2022", None, None, NOACQ),
        ("Q4 2023", 2024, [15.00, 16.00], "$15.00 to $16.00", "total revenue is expected to decline by a low- to mid-single digit percentage", None, None,
         "Biogen expects contract manufacturing revenue to be significantly lower in 2024 compared to 2023."),
        ("Q1 2024", 2024, [15.00, 16.00], "$15.00 to $16.00", "total revenue is expected to decline by a low- to mid-single digit percentage", None, None, NOACQ),
        ("Q2 2024", 2024, [15.75, 16.25], "Non-GAAP EPS now expected to be between $15.75 and $16.25", "Biogen now expects total revenue to decline by a low-single digit percentage (previously low to mid-single percentage)", None, None,
         "Biogen expects to reinvest the proceeds from the sale of one of the Company's two priority review vouchers in growth initiatives in 2024."),
        ("Q3 2024", 2024, [16.10, 16.60], "Non-GAAP diluted EPS now expected to be between $16.10 and $16.60", "Biogen continues to expect total revenue to decline by a low-single digit percentage", None, None,
         "This financial guidance does not include any impact from potential acquisitions or business development transactions or pending and future litigation or any impact of potential tax or healthcare reform, as all are hard to predict."),
        ("Q4 2024", 2025, [15.25, 16.25], "$15.25 to $16.25", "Total revenue is expected to decline by a mid-single digit percentage for 2025 compared to 2024", None, None,
         "This financial guidance does not include any impact from potential acquisitions or business development transactions or pending and future litigation or any impact of potential tax or healthcare reform, as all are hard to predict."),
        ("Q1 2025", 2025, [14.50, 15.50], "$14.50 to $15.50", "Biogen expects total revenue to decline by a mid-single digit percentage", None, None,
         "This updated Non-GAAP diluted EPS guidance range reflects the ~($0.95) impact from a $165 million upfront transaction payment to Stoke related to the collaboration agreement for zorevunersen in Dravet syndrome, "
         "partially offset by a $0.20 benefit mainly from foreign exchange."),
        ("Q2 2025", 2025, [15.50, 16.00], "$15.50 to $16.00", "Biogen expects total revenue to be approximately flat, at constant currency", None, [0.0, 0.0],
         "Biogen expects increased competitive pressures on the ex-U.S. MS business in the second half of 2025, particularly for TECFIDERA in Europe."),
        ("Q3 2025", 2025, [14.50, 15.00], "$14.50 to $15.00", "Biogen now expects total revenue to be approximately flat to increasing 1%, at constant currency", None, [0.0, 1.0],
         "This updated Non-GAAP diluted EPS guidance range reflects a $0.25 EPS benefit from an expected stronger business outlook for the full year, partially offset by the expected ~($1.25) EPS impact from business "
         "development transactions expected to close in the fourth quarter of 2025."),
        ("Q4 2025", 2026, [15.25, 16.25], "$15.25 to $16.25", "Total revenue is expected to decline by a mid-single digit percentage for 2026 as compared to 2025", None, None,
         "Unless expressly stated above, this financial guidance does not include any acquired IPR&D, impact from potential acquisitions or business development transactions or pending and future litigation or any impact of "
         "potential healthcare reform, as all are hard to predict."),
        ("Q1 2026", 2026, [14.25, 15.25], "$14.25 to $15.25", "Total revenue is expected to decline by a mid-single digit percentage for 2026 as compared to 2025", None, None,
         "This updated guidance excludes the anticipated Apellis transaction."),
        ("Q2 2026", 2026, [12.00, 13.00], "$12.00 to $13.00", "Full year total revenue is now expected to increase by a mid-single digit percentage for 2026 as compared to 2025", None, None,
         "Expected dilution from the Apellis acquisition | -- | -- | ~($0.85) | ~($0.85)"),
        ("Q3 2026", 2026, [12.20, 13.00], "Biogen raises the lower end of the reported range to $12.20 to $13.00 from $12.00 to $13.00",
         "Full year total revenue is expected to increase by a mid-single digit percentage for 2026 as compared to 2025", None, None,
         "Expected dilution from the Apellis acquisition | ~($0.85) | ~($0.55)")):
    sid, p = SID[q], PREL[q]
    assert not re.search(r"(?<![Nn]on-)GAAP diluted EPS[^.|]{0,40}(expected|guidance)", norm(text(p)).split("TABLE 1")[0].replace("GAAP and Non-GAAP", "Non-GAAP")), (q, "a GAAP range")
    assert [float(x) for x in re.findall(r"\$(\d+\.\d\d)", nq)][:2] == ng, (q, nq)
    lab = next((l for l in text(p).split("\n") if re.match(r"(Non-GAAP diluted EPS|Updated Guidance|Reported Guidance) \|.* to \$", l)), None)
    assert (lab is None) == (q == "Q4 2021"), (q, lab)
    if lab:                                               # the guidance table's latest cell carries the range quoted
        want = f"${ng[0]:.2f} to ${ng[1]:.2f}"
        assert want in quote(p, lab).split("|")[-1], (q, lab)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release", "eps_quote": quote(p, NOGAAP), "rev_quote": quote(p, rq), "nongaap_quote": quote(p, nq), "eps_nongaap_only": ng}
    if rev:
        g.update(rev_guide_usd_b=rev, prior_fy=2021, prior_revenue_m=M(FYREV[2021]), prior_source=SID["Q4 2021"])
    elif growth:
        g.update(rev_growth_guide=growth, basis_note=FLAT)
    quote(p, scope)
    g["scope_quote"] = scope if " | " not in scope else {"Q2 2026": "Expected dilution from the Apellis acquisition: ~($0.85)", "Q3 2026": "Expected dilution from the Apellis acquisition: ~($0.55)"}[q]
    GUIDES.append(g)
assert [g["published"] for g in GUIDES] == sorted(g["published"] for g in GUIDES) and len(GUIDES) == len(REL)

# ══════════════════════════════════════════════════════════════════
# 5. The company actions between two 10-Ks (text only)
# ══════════════════════════════════════════════════════════════════
act = lambda sid, name, words, **kw: {"published": SOURCES[sid]["published"], "source": sid, "name": name, "text": words, **kw}
q_ = lambda p, s: "'" + (quote(p, s) if s.endswith("U.S.") else quote(p, s).rstrip(".")) + "'"
charge = lambda sid, when, s: act(sid, "acquired_research", f"the acquired research, upfront and milestone expense ({when}): " + q_(P8K[sid], s))
_exp = lambda q, m: f"Biogen Inc. (Biogen) expects that its GAAP and non-GAAP results for the {q} will include acquired in-process research and development, upfront and milestone expense of approximately ${m} million on a pre-tax basis."
ACTIONS = [
    act("BI96", "bioepis", "the sale of the stake in Samsung Bioepis, agreed and not closed (FY2021 10-K): " + q_(P10K[2021], "In January 2022 we entered into an agreement to sell to Samsung Biologics our equity in Samsung Bioepis.")
        + "; " + q_(P10K[2021], "Under the terms of the proposed transaction, we would receive $1.0 billion in cash at closing and $1.3 billion to be deferred over two payments of $812.5 million due at the first anniversary and "
                    "$437.5 million due at the second anniversary of the closing of the transaction.")),
    act("BI102", "bioepis", "the stake in Samsung Bioepis (Q1 2022 release): " + q_(PREL["Q1 2022"], "Company completes sale of equity stake in biosimilar joint venture in April for up to $2.3 billion")),
    act("BI102", "aduhelm_2022", "ADUHELM and the cost programme (Q1 2022 release): " + q_(PREL["Q1 2022"], "As a result of the final national coverage determination for antibodies directed against amyloid, Biogen to substantially "
        "eliminate commercial infrastructure for ADUHELM; Biogen to also take additional cost-reduction measures") + "; "
        + q_(PREL["Q1 2022"], "This brings total expected annualized savings to approximately $1 billion, a portion of which will be reinvested in strategic initiatives over the coming years.")),
    act("BI104", "lecanemab", "lecanemab, the partner Eisai's Alzheimer's medicine (Q3 2022 release): " + q_(PREL["Q3 2022"], "Phase 3 study of lecanemab in early Alzheimer’s disease met the primary endpoint and all key secondary endpoints "
        "with highly statistically significant results")),
    act("BI97", "lecanemab", "LEQEMBI (lecanemab, FY2022 10-K): " + q_(P10K[2022], "In January 2023 we and Eisai announced that the FDA granted accelerated approval of LEQEMBI, an anti-amyloid antibody for the treatment of Alzheimer's disease.")),
    act("BI121", "tecfidera_2023", "TECFIDERA in the European Union (8-K of 2023-05-03): " + q_(P8K["BI121"], "On May 3, 2023, the European Commission notified Biogen Inc. of its decision that the period of regulatory market protection for "
        "Tecfidera extends until February 2, 2025.")),
    act("BI107", "lecanemab", "LEQEMBI (Q2 2023 release): " + q_(PREL["Q2 2023"], "LEQEMBI launched in the U.S.")),
    act("BI107", "fit_for_growth", "the cost programme (Q2 2023 release): " + q_(PREL["Q2 2023"], "New \"Fit for Growth\" program expected to generate approximately $1 billion in gross operating expense savings, approximately $300 million of "
        "which will be reinvested into product launches and R&D programs, resulting in approximately $700 million in net operating expense savings by 2025 - program includes net headcount reduction of approximately 1,000")),
    act("BI122", "reata", "the purchase of Reata Pharmaceuticals, agreed and not closed (8-K of 2023-07-28): " + q_(P8K["BI122"], "today announced the companies have entered into a definitive agreement under which Biogen has agreed to acquire "
        "Reata for $172.50 per share in cash, reflecting an enterprise value of approximately $7.3 billion.")),
    act("BI123", "reata", "the purchase of Reata Pharmaceuticals (8-K of 2023-09-26): " + q_(P8K["BI123"], "As a result of the transaction, Biogen has now acquired SKYCLARYS® (omaveloxolone), as well as other clinical and preclinical "
        "pipeline programs.") + "; " + q_(P8K["BI123"], "The acquisition of Reata is expected to be slightly dilutive to Biogen’s Non-GAAP diluted Earnings Per Share (EPS) in 2023, roughly neutral in 2024, and significantly accretive "
                                         "beginning in 2025, inclusive of associated transaction costs.")),
    act("BI108", "zurzuvae", "ZURZUVAE (Q3 2023 release): " + q_(PREL["Q3 2023"], "ZURZUVAE approved in the U.S. for post-partum depression (PPD); expected to be commercially available by end of 2023")),
    act("BI98", "aduhelm_2023", "the end of ADUHELM (FY2023 10-K): " + q_(P10K[2023], "In November 2023 we notified Neurimmune of our decision to terminate our collaboration and license agreement with Neurimmune and to discontinue the "
        "development and commercialization of ADUHELM.")),
    act("BI111", "hibio", "the purchase of Human Immunology Biosciences (Q2 2024 release): " + q_(PREL["Q2 2024"], "Biogen completed the acquisition of Human Immunology Biosciences (HI-Bio), expanding its immunology portfolio and bolstering its "
        "late-stage pipeline with the addition of three potential phase 3 program starts") + "; " + q_(PREL["Q2 2024"], "Subsequent to the end of the quarter, Biogen utilized $1.15 billion of cash to acquire HI-Bio")),
    charge("BI124", "8-K of 2025-07-07", _exp("second quarter of 2025", 46)),
    charge("BI125", "8-K of 2025-10-14", _exp("third quarter of 2025", 2)),
    charge("BI126", "8-K of 2026-01-13", _exp("fourth quarter of 2025", 222)),
    act("BI127", "apellis", "the purchase of Apellis Pharmaceuticals, agreed and not closed (8-K of 2026-03-31): the offer is " + q_(P8K["BI127"], "$41.00 per share of Apellis Common Stock, net to the seller in cash, without interest")
        + " plus one contingent value right"),
    charge("BI128", "8-K of 2026-04-06", _exp("first quarter of 2026", 34)),
    act("BI129", "apellis", "the purchase of Apellis Pharmaceuticals (8-K of 2026-05-14): " + q_(P8K["BI129"], "The acquisition adds two best-in-class commercialized products, EMPAVELI® and SYFOVRE®, significantly bolstering Biogen’s near-term "
        "growth outlook and accelerating the Company’s expansion into nephrology.") + "; " + q_(P8K["BI129"], "Together, the products recorded $689 million in net product revenue in 2025.")),
    act("BI130", "acquired_research", "the acquired research, upfront and milestone expense (8-K of 2026-07-01): " + q_(P8K["BI130"], _exp("second quarter of 2026", 164)) + "; "
        + q_(P8K["BI130"], "Additionally, Biogen anticipates its GAAP and non-GAAP results for the third quarter of 2026 to include acquired in-process research and development, upfront and milestone expense ranging from approximately "
             "$290 million to $320 million relating to potential milestones and transactions that have not yet closed.")),
]
quote(P8K["BI127"], "plus (ii) one contractual, non-transferable contingent value right")
quote(P8K["BI126"], "The estimated charge is expected to impact GAAP and non-GAAP net income per diluted share for the fourth quarter 2025 by approximately $1.26 per share.")
assert [c["published"] for c in ACTIONS] == sorted(c["published"] for c in ACTIONS), [c["published"] for c in ACTIONS]

# ══════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2021-FY2025 10-Ks): the ten years to each 10-K's year; no 10-K of the range holds five-year selected data (Item 6 is reserved)
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    """{year: product, anti-CD20 programs, Alzheimer's line, total, cost of sales, income before taxes, taxes, EPS, shares} of the statement of income ($ thousands)"""
    p, out = P10K[fy], {}
    i0 = in_millions(p, r"^CONSOLIDATED STATEMENTS OF INCOME$")
    for k, rx, nth in (("product", r"Product, net|Product revenue, net", 0), ("jv", CD20, 0), ("alz", ALZ, 0), ("other", OTHER, 0), ("total", r"Total revenue", 0), ("cos", r"Cost of sales.*", 0),
                       ("pretax", PRETAX, 0), ("taxes", r"Income tax \(benefit\) expense", 0), ("ni", NETINC, 0), ("eps", DIL, 0), ("shares", DIL, 1)):
        if k == "alz" and not rows_in(p, i0, i0 + 50, rx):
            out[k] = [0, 0, 0]
            continue
        out[k], _ = row(p, rx, nth, i0, i0 + 50)
        assert len(out[k]) == 3, (fy, k, out[k])
        if k != "eps":
            out[k] = [round(x * 1000) for x in out[k]]
    assert all(abs(a + b + z + c - t) <= 101 for a, b, z, c, t in zip(out["product"], out["jv"], out["alz"], out["other"], out["total"])), fy
    return {y: {k: v[n] for k, v in out.items() if k != "other"} for n, y in enumerate((fy, fy - 1, fy - 2))}


ST = {fy: statement(fy) for fy in TENK}
for fy in ST:                                             # the 10-Ks restate no earlier year's line, and each equals its Q4 release
    for y in ST[fy]:
        for g in ST:
            assert y not in ST[g] or ST[fy][y] == ST[g][y], (fy, g, y)
    a, r = ST[fy][fy], R[f"Q4 {fy}"]
    assert all(a[k] == r[k][2] for k in ("product", "jv", "alz", "total", "cos", "pretax", "taxes", "ni", "eps", "shares")), (fy, a)
_open = "Biogen is a global biopharmaceutical company focused on discovering, developing and delivering "
OPEN = {2021: _open + "worldwide innovative therapies for people living with serious neurological and neurodegenerative diseases as well as related therapeutic adjacencies."}
OPEN[2022] = OPEN[2023] = _open + "innovative therapies for people living with serious and complex diseases worldwide."
OPEN[2024] = OPEN[2025] = _open + "innovative therapies for people living with serious and complex diseases."
RISK1 = {2021: "A significant portion of our revenue is concentrated on sales of our products in increasingly competitive markets and in markets affected directly and indirectly by the COVID-19 pandemic."}
for _y in range(2022, 2026):
    RISK1[_y] = "A significant portion of our revenue is concentrated on sales of our products in increasingly competitive markets."
RISK2 = {y: "Sales of our products depend, to a significant extent, on adequate coverage, pricing and reimbursement from third-party payors, which are subject to increasing and intense pressure from political, social, competitive and "
         "other sources." for y in range(2021, 2025)}
RISK2[2025] = ("Sales of our products depend, to a significant extent, on the availability and extent of adequate coverage, pricing and reimbursement from government health administration authorities, private health insurers and other "
               "organizations, which are subject to increasing and intense pressure from political, social, competitive and other sources.")
_t = lambda s: f"Its revenues depend on its products for multiple sclerosis, {s} and its share of the\n  anti-CD20 programs, by the company's own risk factors; the bear needs one of them to lose its place in treatment."
TAIL = {2021: _t("SPINRAZA"), 2022: _t("SPINRAZA"), 2023: _t("SPINRAZA"), 2024: _t("SPINRAZA, SKYCLARYS"), 2025: _t("SPINRAZA, SKYCLARYS")}
MARGIN_TAIL = {2021: "where research and development, ADUHELM's inventory charges, impairments and gains or losses on equity investments land",
               2022: "where research and development, inventory charges, restructuring and gains or losses on equity investments land",
               2023: "where research and development, restructuring, the costs of the Reata purchase and gains or losses on equity investments land",
               2024: "where research and development, the step-up of the Reata inventory, amortization and gains or losses on equity investments land",
               2025: "where research and development, acquired research, the step-up of the Reata inventory, amortization and litigation land"}
_ms = "biotechnology (TECFIDERA, VUMERITY, AVONEX, PLEGRIDY and TYSABRI for multiple sclerosis, SPINRAZA for spinal muscular atrophy, "
LINE = {2021: _ms + "ADUHELM for Alzheimer's disease, biosimilars in Europe, financial rights in anti-CD20 therapeutic programs)",
        2022: _ms + "the LEQEMBI collaboration in Alzheimer's disease, biosimilars, financial rights in anti-CD20 therapeutic programs)",
        2023: _ms + "SKYCLARYS for Friedreich ataxia, the LEQEMBI collaboration in Alzheimer's disease, biosimilars, financial rights in anti-CD20 therapeutic programs)"}
LINE[2024] = LINE[2025] = LINE[2023]
THEME_WORDS = r"generative (ai|artificial)|glp-1|glucagon|e-?commerce|streaming|electric vehicle|cryptocurrenc|bitcoin|blockchain"


def table(fy):
    """The year's product revenues and the year before's in the 10-K's product table ($ thousands), each matched to the Q4 release"""
    p, out = P10K[fy], {}
    want = R[f"Q4 {fy}"]["products_fy"]
    i = line_index(p, r"^TECFIDERA[®™*]* \|(.*\|){8}") if fy > 2021 else 0
    for lab, w in want.items():
        names = {"FUMARATE": ("FUMARATE", "TOTAL FUMARATE"), "INTERFERON": ("INTERFERON", "TOTAL INTERFERON"), "OTHER": ("OTHER",)}.get(lab, (lab,))
        got = None
        for l in text(p).split("\n")[i:]:
            v = cells(l) if "|" in l else []
            if len(v) == 9 and clean(l.split("|")[0]) in names and abs(v[2] * 1000 - w[0]) < 151 and abs(v[5] * 1000 - w[1]) < 151:
                quote(p, l)
                got = [round(v[2] * 1000), round(v[5] * 1000)]
                break
        assert got, (fy, lab, w, "not in the 10-K's product table")
        out[lab] = got
    return out


def vintage(fy, prev):
    p, s = P10K[fy], ST[fy]
    y, c, c0, sid = f"FY{fy % 100:02d}", s[fy], s[fy - 1], TENK[fy][1]
    first = fy - 9
    eps, esrc, rev, sh = ({k: v for k, v in prev[n].items() if int(k) >= first} for n in ("eps_normalized", "eps_sources", "revenue_usd_b", "diluted_shares_m"))
    for yy in (fy - 2, fy - 1, fy):                       # the years of the statement of income; earlier years keep the latest 10-K that reported them
        k = str(yy)
        assert k not in eps or (eps[k] == s[yy]["eps"] and abs(rev[k] * 1e6 - s[yy]["total"]) <= 51 and abs(sh[k] * 1000 - s[yy]["shares"]) <= 51), (fy, k)
        eps[k], rev[k], sh[k], esrc[k] = s[yy]["eps"], BN(s[yy]["total"]), M(s[yy]["shares"]), sid
    assert sorted(map(int, eps)) == list(range(first, fy + 1)) == sorted(map(int, rev)) == sorted(map(int, sh)), fy
    lo = line_index(p, r"^CONSOLIDATED STATEMENTS OF INCOME$")
    get3 = lambda rx: next(cells(quote(p, l)) for _, l in rows_in(p, lo, 10 ** 9, rx) if len(cells(l)) == 3)[0] * 1000
    ocf, capex, buy = get3(r"Net cash flow provided by (\(used in\) )?operating activities"), get3(r"Purchases of property, plant and equipment"), get3(r"Purchase of treasury stock") if fy < 2025 else 0.0
    if fy == 2025:                                        # its statement of cash flows has no such line
        quote(p, "There were no repurchases of our common stock during the years ended December 31, 2025, 2024 and 2023.")
    cl = "cash and cash equivalents" if fy == 2024 else "cash, cash equivalents and marketable securities"
    cash = cells(quote(p, next(l for _, l in rows_in(p, 0, 10 ** 9, "Total " + cl))))[0] * 1000
    opening, r1, r2 = quote(p, OPEN[fy]), quote(p, RISK1[fy]), quote(p, RISK2[fy])
    quote(p, "ITEM 6. RESERVED")
    t = text(p).lower()
    assert "cyclical" not in t and not re.search(THEME_WORDS, t), fy
    quote(p, "We have not paid cash dividends since our inception.")
    day = SOURCES[sid]["published"]
    older = sorted({x for x in esrc.values() if x != sid}, key=lambda x: int(x[2:]))
    bought = f"purchases of treasury stock {usd(-buy)} in {fy}" if buy else f"no purchase of treasury stock in {fy}"
    return {"published": day, "sources": [sid] + older, "company": "Biogen Inc.", "exchange": "Nasdaq",
            "fy_label": y, "business_line": LINE[fy],
            "eps_gaap": {str(k): s[k]["eps"] for k in sorted(s)}, "eps_normalized": dict(sorted(eps.items())), "eps_published": {k: day for k in sorted(eps)},
            "eps_sources": dict(sorted(esrc.items())), "revenue_usd_b": dict(sorted(rev.items())), "revenue_label": "total revenues", "diluted_shares_m": dict(sorted(sh.items())),
            "shares_published": {k: day for k in sorted(sh)}, "shares_note": prev["shares_note"], "margin_signal_name": "Pre-tax margin change",
            "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2), "prev_fy_pretax_margin_note": f"{y} income before taxes {usd(c['pretax'])} / total revenues {usd(c['total'])} (FY{fy} 10-K)",
            "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
            "prev_fy_product_pct": pct(c["product"], c0["product"]), "prev_fy_jv_pct": pct(c["jv"], c0["jv"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
            "tax_note": f"{y} income taxes {usd(c['taxes'])} / pre-tax {usd(c['pretax'])} (FY{fy} 10-K)", "fcf_label": y, "fcf_b": round((ocf + capex) / 1e6, 2),
            "fcf_note": f"net cash flow provided by operating activities {usd(ocf)} less purchases of property, plant and equipment {usd(-capex)}",
            "cash_b": round(cash / 1e6, 2), "cash_note": f"{cl} {usd(cash)} at year-end", "dividend_annual": 0.0,
            "dividend_note": f"'We have not paid cash dividends since our inception.' (FY{fy} 10-K)",
            "cash_return_text": f"no cash dividend; {bought} (FY{fy} 10-K{', statement of cash flows' if fy < 2025 else ''})",
            "groups": groups_of(table(fy), [c["product"], c0["product"]], [c["jv"], c0["jv"]], [c["alz"], c0["alz"]], [c["total"], c0["total"]], fy),
            "groups_basis": f"{y} revenues by product and source (FY{fy} 10-K)",
            "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2.rstrip('.')}'; the 10-K nowhere calls the business cyclical",
            "key_tail": TAIL[fy], "margin_tail": MARGIN_TAIL[fy], "pe_window_start": "2007-01-01", "eps_first_excluded": {},
            "normalization": "GAAP diluted EPS; the company's non-GAAP EPS also removes the amortization of acquired intangible assets, which recurs, so it is shown only; "
            + ", ".join(f"FY{k[2:]} ${v:.2f}" for k, v in sorted(eps.items())) + f" (FY{fy} 10-K; FY{first % 100:02d}-FY{(fy - 3) % 100:02d} from earlier 10-Ks)"}


VINTAGES, _p = [], BASE["history_vintages"][-1]
for fy in TENK:
    _p = vintage(fy, _p)
    VINTAGES.append(_p)
# the 10-Ks public on each new theme's day: GENAI (2022-11-30, FY2021 the latest) and GLP1 (2023-08-08, FY2022 the latest)
OLD10K = {2009: "0000950123-10-010528", 2010: "0000950123-11-009300", 2011: "0001193125-12-039072", 2012: "0000875045-13-000006", 2013: "0000875045-14-000004", 2014: "0000875045-15-000005",
          2015: "0000875045-16-000042", 2016: "0000875045-17-000009", 2017: "0000875045-18-000005", 2018: "0000875045-19-000006", 2019: "0000875045-20-000005", 2020: "0000875045-21-000010"}
for fy, acc in OLD10K.items():
    assert not re.search(r"(?i)\bgenerative|GLP-1|glucagon", text(path("tenk", acc, "10-K__*.rows.txt"))), fy
READINGS = {**BASE["theme_readings"],
            "GENAI": "names no biotechnology business in its scope, and no Biogen 10-K of FY2009-FY2021 contains the words 'generative AI'",
            "GLP1": "names no neurology business in its scope, and no Biogen 10-K of FY2009-FY2022 contains the words 'GLP-1' or 'glucagon'"}

# ══════════════════════════════════════════════════════════════════
# 7. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS[NEW_DOC] = (
    "Biogen Inc. 2022-2026, appended by retro/generators/biib/gen_biib_2022.py (retro/README.md, 'BIIB 2022-2026'). The rules of 2008-2021 unchanged. Every guide of the range gives a non-GAAP EPS range only "
    "('eps_nongaap_only', shown), so the last full year's GAAP EPS stands in each year. Revenues are guided in dollars for 2022, in words from 2023 (no figure) and as 'approximately flat' and 'flat to increasing 1%' in 2025.")
FACTS["sources"] = {**BASE["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["one_off_tests"] = {**BASE["one_off_tests"], **{str(y): v for y, v in SHOW.items()}}
FACTS["company_actions"] = BASE["company_actions"] + ACTIONS
FACTS["theme_readings"] = READINGS
order = [k for k in BASE if k.startswith("_doc")] + [NEW_DOC] + [k for k in BASE if not k.startswith("_doc")]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
for k in BASE0:                                       # every earlier fact unchanged
    if isinstance(BASE0[k], list):
        assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
    elif k in ("sources", "one_off_tests", "theme_readings"):
        assert all(FACTS[k][s] == v for s, v in BASE0[k].items()), k
    else:
        assert FACTS[k] == BASE0[k], k
assert all(s["published"] <= CUTOFF for s in FACTS["sources"].values())
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("BIIB.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: +{len(PRINTS)} prints, +{len(VINTAGES)} vintages, +{len(GUIDES)} guides, +{len(ACTIONS)} actions, {len(FACTS['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_biib_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
