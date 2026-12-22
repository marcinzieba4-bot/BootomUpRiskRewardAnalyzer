#!/usr/bin/env python3
"""
Extend retro/facts/DHR.json (Danaher Corporation, NYSE: DHR, CIK 313616) with 2022-2026: filings accepted 2021-12-20 to 2026-12-18,
asserting every earlier fact unchanged. Same discipline as gen_dhr.py and the later batches: every figure is typed once beside the row
(or plain-text snippet) that holds it and the script asserts the row is in its filing (whitespace collapsed); every rate, margin and
change is computed here; every quotation is written to the verbatim checklist. Nothing accepted after 2026-12-18 is read.

    python3 retro/tools/edgar.py index 313616 <dir>
    python3 retro/tools/edgar.py fetch 313616 <dir> --from 2021-12-20 --to 2026-12-22 --forms 8-K 8-K/A 10-K 10-K/A
    python3 -I retro/generators/dhr/gen_dhr_2226.py --filings <dir> [--facts-in <2008-2021 sheet>]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dhr_2226.json

--facts-in is the 2008-2021 sheet gen_dhr_1821.py writes (default: retro/facts/DHR.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "DHR 2022-2026".
"""
import argparse
import copy
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "DHR.json")
A = "https://www.sec.gov/Archives/edgar/data/313616/"
START, CUT = "2022-01-01", "2026-12-18"

R = lambda acc, doc: f"eightk/{acc}/{doc}"
K = lambda acc, doc: f"tenk/{acc}/{doc}"
AC = "after the close), so dated the next trading day"
BO = "before the open)"
REL = "Danaher Corporation {} earnings release (8-K, exhibit 99.1)"
# id: (published, filed, title, accession, document, supports)
SRC = {
    "DH109": ("2022-01-11", f"accepted 2022-01-11 07:28 ET ({BO}",
              "Danaher Corporation 8-K of 2022-01-11 (Item 2.02, exhibit 99.1 and conference slides: the chief executive to comment on "
              "the fourth quarter)", "0000313616-22-000003", R("0000313616-22-000003", "EX-99.1__dhr-20220111xex991.rows.txt"),
              "text only: Q4 2021 core growth above guidance, in the high-teens percent range (words)"),
    "DH110": ("2022-01-27", f"accepted 2022-01-26 17:46 ET ({AC}", REL.format("Q4 2021"), "0000313616-22-000005",
              R("0000313616-22-000005", "EX-99.1__dhr-20220127xex991.rows.txt"),
              "the Q4 2021 print and FY2021 actuals; the Q1 2022 core sales growth forecast"),
    "DH111": ("2022-02-24", f"accepted 2022-02-23 16:49 ET ({AC}", "Danaher Corporation FY2021 10-K", "0000313616-22-000061",
              K("0000313616-22-000061", "10-K__dhr-20211231.rows.txt"),
              "the statements (2019-2021; Item 6 reserved), segments, risk factors"),
    "DH112": ("2022-04-21", f"accepted 2022-04-20 18:04 ET ({AC}", REL.format("Q1 2022"), "0000313616-22-000111",
              R("0000313616-22-000111", "EX-99.1__dhr-20220421xex991.rows.txt"), "the Q1 2022 print"),
    "DH113": ("2022-07-21", f"accepted 2022-07-20 17:49 ET ({AC}", REL.format("Q2 2022"), "0000313616-22-000173",
              R("0000313616-22-000173", "EX-99.1__dhr-20220721xex991.rows.txt"), "the Q2 2022 print"),
    "DH114": ("2022-10-20", f"accepted 2022-10-19 17:58 ET ({AC}", REL.format("Q3 2022"), "0000313616-22-000227",
              R("0000313616-22-000227", "EX-99.1__dhr-20221020xex991.rows.txt"), "the Q3 2022 print"),
    "DH115": ("2023-01-10", f"accepted 2023-01-09 16:17 ET ({AC}",
              "Danaher Corporation 8-K of 2023-01-09 (Item 2.02, exhibit 99.1 and conference slides: the chief executive to comment on "
              "the fourth quarter)", "0000313616-23-000002", R("0000313616-23-000002", "EX-99.1__dhr-20230109xex991.rows.txt"),
              "text only: Q4 2022 core growth in the high-single digit percent range (words)"),
    "DH116": ("2023-01-24", f"accepted 2023-01-23 19:58 ET ({AC}", REL.format("Q4 2022"), "0000313616-23-000006",
              R("0000313616-23-000006", "EX-99.1__dhr-20230124xex991.rows.txt"), "the Q4 2022 print and FY2022 actuals"),
    "DH117": ("2023-02-23", f"accepted 2023-02-22 16:40 ET ({AC}", "Danaher Corporation FY2022 10-K", "0000313616-23-000087",
              K("0000313616-23-000087", "10-K__dhr-20221231.rows.txt"),
              "the statements (2020-2022; Item 6 reserved), segments, risk factors"),
    "DH118": ("2023-04-25", f"accepted 2023-04-24 18:11 ET ({AC}", REL.format("Q1 2023"), "0000313616-23-000129",
              R("0000313616-23-000129", "EX-99.1__dhr-20230425xex991.rows.txt"), "the Q1 2023 print"),
    "DH119": ("2023-07-25", f"accepted 2023-07-24 17:59 ET ({AC}", REL.format("Q2 2023"), "0000313616-23-000218",
              R("0000313616-23-000218", "EX-99.1__dhr-20230725xex991.rows.txt"), "the Q2 2023 print"),
    "DH120": ("2023-10-02", f"accepted 2023-10-02 08:51 ET ({BO}",
              "Danaher Corporation 8-K of 2023-10-02 (Items 1.01, 5.02, 8.01: the Veralto separation and distribution completed; "
              "exhibit 99.2)", "0000313616-23-000252", R("0000313616-23-000252", "EX-99.2__exhibit992.rows.txt"),
              "the Veralto distribution (one Veralto share for every three Danaher shares), the distributions record"),
    "DH121": ("2023-10-24", f"accepted 2023-10-23 17:47 ET ({AC}", REL.format("Q3 2023"), "0000313616-23-000258",
              R("0000313616-23-000258", "EX-99__dhr-20231023xex991.rows.txt"), "the Q3 2023 print (Veralto in)"),
    "DH122": ("2024-01-09", f"accepted 2024-01-08 16:22 ET ({AC}",
              "Danaher Corporation 8-K of 2024-01-08 (Item 2.02, exhibit 99.1 and conference slides: fourth quarter estimates)",
              "0000313616-24-000004", R("0000313616-24-000004", "EX-99.1__dhr-20240108xex991.rows.txt"),
              "text only: Q4 2023 core revenue to decline in the low-double digit percent range (words)"),
    "DH123": ("2024-01-30", f"accepted 2024-01-29 17:56 ET ({AC}", REL.format("Q4 2023"), "0000313616-24-000006",
              R("0000313616-24-000006", "EX-99.1__dhr-20240130xex991.rows.txt"),
              "the Q4 2023 print and FY2023 actuals (Veralto discontinued)"),
    "DH124": ("2024-02-22", f"accepted 2024-02-21 16:38 ET ({AC}", "Danaher Corporation FY2023 10-K", "0000313616-24-000052",
              K("0000313616-24-000052", "10-K__dhr-20231231.rows.txt"),
              "the statements (2021-2023 from continuing operations, Veralto discontinued; Item 6 reserved), segments, risk factors"),
    "DH125": ("2024-04-23", f"accepted 2024-04-22 18:00 ET ({AC}", REL.format("Q1 2024"), "0000313616-24-000106",
              R("0000313616-24-000106", "EX-99.1__dhr-20240423xex991.rows.txt"), "the Q1 2024 print"),
    "DH126": ("2024-07-23", f"accepted 2024-07-22 17:47 ET ({AC}", REL.format("Q2 2024"), "0000313616-24-000188",
              R("0000313616-24-000188", "EX-99.1__dhr-20240723xex991.rows.txt"), "the Q2 2024 print"),
    "DH127": ("2024-10-22", f"accepted 2024-10-21 17:47 ET ({AC}", REL.format("Q3 2024"), "0000313616-24-000223",
              R("0000313616-24-000223", "EX-99.1__dhr-20241022xex991.rows.txt"), "the Q3 2024 print"),
    "DH128": ("2025-01-14", f"accepted 2025-01-13 16:22 ET ({AC}",
              "Danaher Corporation 8-K of 2025-01-13 (Item 2.02, exhibit 99.1 and conference slides: fourth quarter estimates)",
              "0000313616-25-000002", R("0000313616-25-000002", "EX-99.1__dhr-20250113xex991.rows.txt"),
              "Q4 2024 core revenue estimated for the quarter just ended ('essentially flat')"),
    "DH129": ("2025-01-29", f"accepted 2025-01-28 17:45 ET ({AC}", REL.format("Q4 2024"), "0000313616-25-000004",
              R("0000313616-25-000004", "EX-99.1__dhr-20250129xex991.rows.txt"),
              "the Q4 2024 print and FY2024 actuals; the FY2025 core revenue growth point"),
    "DH130": ("2025-02-21", f"accepted 2025-02-20 16:18 ET ({AC}", "Danaher Corporation FY2024 10-K", "0000313616-25-000043",
              K("0000313616-25-000043", "10-K__dhr-20241231.rows.txt"),
              "the statements (2022-2024; Item 6 reserved), segments, risk factors"),
    "DH131": ("2025-04-22", f"accepted 2025-04-22 06:08 ET ({BO}", REL.format("Q1 2025"), "0000313616-25-000090",
              R("0000313616-25-000090", "EX-99.1__dhr-20250422xex991.rows.txt"),
              "the Q1 2025 print; the FY2025 core growth point; the adjusted EPS range (shown only)"),
    "DH132": ("2025-07-22", f"accepted 2025-07-21 17:47 ET ({AC}", REL.format("Q2 2025"), "0000313616-25-000152",
              R("0000313616-25-000152", "EX-99.1__dhr-20250722xex991.rows.txt"),
              "the Q2 2025 print; the FY2025 core growth point; the adjusted EPS range (shown only)"),
    "DH133": ("2025-10-21", f"accepted 2025-10-20 17:39 ET ({AC}", REL.format("Q3 2025"), "0000313616-25-000180",
              R("0000313616-25-000180", "EX-99.1__dhr-20251021xex991.rows.txt"),
              "the Q3 2025 print; the adjusted EPS range (shown only)"),
    "DH134": ("2026-01-12", f"accepted 2026-01-12 09:07 ET ({BO}",
              "Danaher Corporation 8-K of 2026-01-12 (Item 2.02, exhibit 99.1 and conference slides: fourth quarter estimates and "
              "initial 2026 expectations)", "0000313616-26-000002", R("0000313616-26-000002", "EX-99.1PRE__selecteddanaherpresentat.rows.txt"),
              "the FY2026 core revenue growth range on the slides' text layer"),
    "DH135": ("2026-01-28", f"accepted 2026-01-27 17:37 ET ({AC}", REL.format("Q4 2025"), "0000313616-26-000004",
              R("0000313616-26-000004", "EX-99.1__dhr-20260128xex991.rows.txt"),
              "the Q4 2025 print and FY2025 actuals; the FY2026 core growth range; the adjusted EPS range (shown only)"),
    "DH136": ("2026-02-17", f"accepted 2026-02-17 08:08 ET ({BO}",
              "Danaher Corporation 8-K of 2026-02-17 (Item 8.01, exhibit 99.1: the agreement to acquire Masimo Corporation)",
              "0001193125-26-053124", R("0001193125-26-053124", "EX-99.1__d110495dex991.rows.txt"),
              "text only: the pending Masimo acquisition"),
    "DH137": ("2026-02-25", f"accepted 2026-02-24 16:36 ET ({AC}", "Danaher Corporation FY2025 10-K", "0000313616-26-000062",
              K("0000313616-26-000062", "10-K__dhr-20251231.rows.txt"),
              "the statements (2023-2025; Item 6 reserved), segments, risk factors"),
    "DH138": ("2026-04-21", f"accepted 2026-04-20 17:44 ET ({AC}", REL.format("Q1 2026"), "0000313616-26-000109",
              R("0000313616-26-000109", "EX-99.1__dhr-20260421xex991.rows.txt"),
              "the Q1 2026 print; the FY2026 core growth range; the adjusted EPS range (shown only)"),
    "DH139": ("2026-07-21", f"accepted 2026-07-20 17:55 ET ({AC}", REL.format("Q2 2026"), "0000313616-26-000163",
              R("0000313616-26-000163", "EX-99.1__dhr-20260721xex991.rows.txt"),
              "the Q2 2026 print (Masimo completed); the Q3 2026 and FY2026 core growth ranges; the adjusted EPS range (shown only)"),
    "DH140": ("2026-08-04", f"accepted 2026-08-03 16:27 ET ({AC}",
              "Danaher Corporation 8-K of 2026-08-03 (Items 5.02, 7.01, 8.01, exhibit 99.1: the chief executive's succession)",
              "0001193125-26-330652", R("0001193125-26-330652", "EX-99.1__d161342dex991.rows.txt"),
              "text only: no change to the third quarter and full-year 2026 guidance (words)"),
    "DH141": ("2026-10-21", f"accepted 2026-10-20 17:43 ET ({AC}", REL.format("Q3 2026"), "0000313616-26-000201",
              R("0000313616-26-000201", "EX-99.1__dhr-20261021xex991.rows.txt"),
              "the Q3 2026 print; the Q4 2026 and FY2026 core growth points; the adjusted EPS range (shown only)"),
}

CHECK = []
_TEXT = {}
D = None


def text(sid):
    p = os.path.join(D, SRC[sid][4])
    if p not in _TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TEXT[p] = re.sub(r"\s+", " ", fh.read().replace("&nbsp;", " "))
    return _TEXT[p]


def need(sid, snippet):
    """Assert a row or snippet is in the filing (whitespace collapsed) and record it for verbatim.py."""
    s = re.sub(r"\s+", " ", snippet)
    assert s in text(sid), (sid, snippet)
    CHECK.append({"source": sid, "file": SRC[sid][4], "text": snippet})
    return snippet


def find(sid, pattern):
    m = re.search(pattern, text(sid))
    assert m, (sid, pattern)
    return need(sid, m.group(0))


def pct(a, b, n=1):
    return round((a / b - 1) * 100 + 0.0, n)


def margin(x, s):
    return round(x / s * 100, 2)


def main():
    global D
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in")
    ap.add_argument("--out")
    a = ap.parse_args()
    D = a.filings
    old = json.load(open(a.facts_in or OUT, encoding="utf-8"))
    assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
    f = copy.deepcopy(old)
    sources = {k: {"published": v[0], "filed": v[1], "title": v[2], "url": A + v[3].replace("-", "") + "/" + v[3] + ".txt",
                   "supports": v[5]} for k, v in SRC.items()}

    # ── the 10-Ks: Item 6 reserved, so each vintage takes its statement of earnings' three years (the rest carried) ──
    TENK = {"DH111": "2021", "DH117": "2022", "DH124": "2023", "DH130": "2024", "DH137": "2025"}
    item6 = {sid: need(sid, "ITEM 6. RESERVED") for sid in TENK}
    st = {
        "DH111": dict(sales="Sales | 29,453 | 22,284 | 17,911", oi="Operating profit | 7,465 | 4,231 | 3,269",
                      pti="Earnings from continuing operations before income taxes | 7,598 | 4,495 | 3,305",
                      tax="Income taxes | (1,251) | (849) | (873)", eps="Diluted | 8.50 | 4.89 | 3.26", sh="Diluted | 736.8 | 718.7 | 725.5",
                      ocf="Total operating cash provided by continuing operations | 8,358 | 6,215 | 3,657",
                      capex="Payments for additions to property, plant and equipment | (1,294) | (791) | (636)",
                      v=dict(sales=(29453, 22284, 17911), oi=7465, pti=7598, tax=1251, eps=(8.50, 4.89, 3.26), sh=(736.8, 718.7, 725.5),
                             ocf=8358, capex=1294)),
        "DH117": dict(sales="Sales | 31,471 | 29,453 | 22,284", oi="Operating profit | 8,688 | 7,465 | 4,231",
                      pti="Earnings from continuing operations before income taxes | 8,292 | 7,598 | 4,495",
                      tax="Income taxes | (1,083) | (1,251) | (849)", eps="Diluted | 9.66 | 8.50 | 4.89", sh="Diluted | 737.1 | 736.8 | 718.7",
                      ocf="Total operating cash provided by continuing operations | 8,519 | 8,358 | 6,215",
                      capex="Payments for additions to property, plant and equipment | (1,152) | (1,294) | (791)",
                      v=dict(sales=(31471, 29453, 22284), oi=8688, pti=8292, tax=1083, eps=(9.66, 8.50, 4.89), sh=(737.1, 736.8, 718.7),
                             ocf=8519, capex=1152)),
        "DH124": dict(sales="Sales | 23,890 | 26,643 | 24,802", oi="Operating profit | 5,202 | 7,536 | 6,377",
                      pti="Earnings from continuing operations before income taxes | 5,044 | 7,146 | 6,511",
                      tax="Income taxes | (823) | (818) | (1,064)", eps="Diluted | 5.65 | 8.47 | 7.28", sh="Diluted | 743.1 | 737.1 | 736.8",
                      ocf="Total operating cash provided by continuing operations | 6,490 | 7,613 | 7,423",
                      capex="Payments for additions to property, plant and equipment | (1,383) | (1,118) | (1,240)",
                      v=dict(sales=(23890, 26643, 24802), oi=5202, pti=5044, tax=823, eps=(5.65, 8.47, 7.28), sh=(743.1, 737.1, 736.8),
                             ocf=6490, capex=1383)),
        "DH130": dict(sales="Sales | 23,875 | 23,890 | 26,643", oi="Operating profit | 4,863 | 5,202 | 7,536",
                      pti="Earnings from continuing operations before income taxes | 4,646 | 5,044 | 7,146",
                      tax="Income taxes | (747) | (823) | (818)", eps="Diluted | 5.29 | 5.65 | 8.47", sh="Diluted | 737.2 | 743.1 | 737.1",
                      ocf="Total operating cash provided by continuing operations | 6,688 | 6,490 | 7,613",
                      capex="Payments for additions to property, plant and equipment | (1,392) | (1,383) | (1,118)",
                      v=dict(sales=(23875, 23890, 26643), oi=4863, pti=4646, tax=747, eps=(5.29, 5.65, 8.47), sh=(737.2, 743.1, 737.1),
                             ocf=6688, capex=1392)),
        "DH137": dict(sales="Sales | 24,568 | 23,875 | 23,890", oi="Operating profit | 4,690 | 4,863 | 5,202",
                      pti="Earnings from continuing operations before income taxes | 4,233 | 4,646 | 5,044",
                      tax="Income taxes | (633) | (747) | (823)", eps="Diluted | 5.03 | 5.29 | 5.65", sh="Diluted | 716.1 | 737.2 | 743.1",
                      ocf="Total operating cash provided by continuing operations | 6,416 | 6,688 | 6,490",
                      capex="Payments for additions to property, plant and equipment | (1,156) | (1,392) | (1,383)",
                      v=dict(sales=(24568, 23875, 23890), oi=4690, pti=4233, tax=633, eps=(5.03, 5.29, 5.65), sh=(716.1, 737.2, 743.1),
                             ocf=6416, capex=1156))}
    for sid, x in st.items():
        for kk in ("sales", "oi", "pti", "tax", "eps", "sh", "ocf", "capex"):
            need(sid, x[kk])
        n = lambda s: float(s.replace(",", "").replace("(", "").replace(")", ""))
        cells = lambda row: [n(c) for c in row.split(" | ")[1:]]
        assert tuple(cells(x["sales"])) == x["v"]["sales"] and cells(x["oi"])[0] == x["v"]["oi"], sid
        assert cells(x["pti"])[0] == x["v"]["pti"] and cells(x["tax"])[0] == x["v"]["tax"], sid
        assert tuple(cells(x["eps"])) == x["v"]["eps"] and tuple(cells(x["sh"])) == x["v"]["sh"], sid
        assert cells(x["ocf"])[0] == x["v"]["ocf"] and cells(x["capex"])[0] == x["v"]["capex"], sid

    # segments ($ millions), current year and prior year
    segs = {"DH111": [("Life Sciences", "Life Sciences | 14,958 | 10,576 | 6,951", 14958.0, 10576.0),
                      ("Diagnostics", "Diagnostics | 9,844 | 7,403 | 6,561", 9844.0, 7403.0),
                      ("Environmental & Applied Solutions", "Environmental & Applied Solutions | 4,651 | 4,305 | 4,399", 4651.0, 4305.0)],
            "DH117": [("Biotechnology", "Biotechnology | 8,758 | 8,570 | 5,276", 8758.0, 8570.0),
                      ("Life Sciences", "Life Sciences | 7,036 | 6,388 | 5,300", 7036.0, 6388.0),
                      ("Diagnostics", "Diagnostics | 10,849 | 9,844 | 7,403", 10849.0, 9844.0),
                      ("Environmental & Applied Solutions", "Environmental & Applied Solutions | 4,828 | 4,651 | 4,305", 4828.0, 4651.0)],
            "DH124": [("Biotechnology", "Biotechnology | 7,172 | 8,758 | 8,570", 7172.0, 8758.0),
                      ("Life Sciences", "Life Sciences | 7,141 | 7,036 | 6,388", 7141.0, 7036.0),
                      ("Diagnostics", "Diagnostics | 9,577 | 10,849 | 9,844", 9577.0, 10849.0)],
            "DH130": [("Biotechnology", "Biotechnology | 6,759 | 7,172 | 8,758", 6759.0, 7172.0),
                      ("Life Sciences", "Life Sciences | 7,329 | 7,141 | 7,036", 7329.0, 7141.0),
                      ("Diagnostics", "Diagnostics | 9,787 | 9,577 | 10,849", 9787.0, 9577.0)],
            "DH137": [("Biotechnology", "Biotechnology | 7,293 | 6,759 | 7,172", 7293.0, 6759.0),
                      ("Life Sciences", "Life Sciences | 7,334 | 7,329 | 7,141", 7334.0, 7329.0),
                      ("Diagnostics", "Diagnostics | 9,941 | 9,787 | 9,577", 9941.0, 9787.0)]}
    for sid, rows in segs.items():
        for _, row, _, _ in rows:
            need(sid, row)
        cur = sum(c for _, _, c, _ in rows)
        assert abs(cur - st[sid]["v"]["sales"][0]) < 0.5, (sid, cur)
    seg = lambda rows: [[n, round(c / 1000, 4), pct(c, p)] for n, _, c, p in rows]

    # company-wide core growth as each 10-K's components of sales growth state it (the company's first such row)
    core10k = {"DH111": (25.0, need("DH111", "Core sales growth including Cytiva (non-GAAP) | 25.0% | 9.5%")),
               "DH117": (9.5, need("DH117", "Core sales growth (non-GAAP) | 9.5% | 23.0%")),
               "DH124": (-10.0, need("DH124", "Core sales (decline) growth (non-GAAP) | (10.0)% | 10.0%")),
               "DH130": (-1.5, need("DH130", "Core sales decline (non-GAAP) | (1.5)% | (10.0)%")),
               "DH137": (2.0, need("DH137", "Core sales growth (decline) (non-GAAP) | 2.0% | (1.5)%"))}

    # dividends: no Item 6, so each 10-K's stated quarterly rate times four (the FY2020 vintage's SYK reading)
    divs = {"DH111": (0.21, need("DH111", "The Company declared a regular quarterly dividend of $0.21 per share of Company common stock that "
                                          "was paid on January 28, 2022 to holders of record on December 30, 2021.")),
            "DH117": (0.25, need("DH117", "The Company declared a regular quarterly dividend of $0.25 per share of Company common stock that "
                                          "was paid on January 27, 2023 to holders of record on December 30, 2022.")),
            "DH124": (0.24, need("DH124", "The Company declared a regular quarterly cash dividend of $0.24 per share of Company common stock "
                                          "that was paid on January 26, 2024 to holders of record on December 29, 2023.")),
            "DH130": (0.27, need("DH130", "The Company declared a regular quarterly cash dividend of $0.27 per share of Company common stock "
                                          "that was paid on January 31, 2025 to holders of record on December 27, 2024.")),
            "DH137": (0.32, need("DH137", "The Company declared a regular quarterly cash dividend of $0.32 per share of Company common stock "
                                          "that was paid on January 30, 2026 to holders of record on December 26, 2025."))}

    # business, segments, risk factors (the kind), repurchase programs
    biz_a = ("Danaher is a global science and technology innovator committed to helping customers solve complex challenges and improving "
             "quality of life around the world.")
    biz_b = ("Danaher is a global science and technology innovator committed to accelerating the power of science and technology to "
             "improve human health.")
    segs_t = {"DH111": ("Danaher is comprised of more than 20 operating companies with leadership positions in the life sciences, "
                        "diagnostics, environmental and applied sectors, organized under three segments (Life Sciences; Diagnostics; and "
                        "Environmental & Applied Solutions)."),
              "DH117": ("Danaher is comprised of more than 20 operating companies with leadership positions in the biotechnology, life "
                        "sciences, diagnostics, environmental and applied sectors, organized under four segments (Biotechnology; Life "
                        "Sciences; Diagnostics; and Environmental & Applied Solutions)."),
              "DH124": ("Danaher is comprised of more than 15 operating companies with leadership positions in the biotechnology, life "
                        "sciences and diagnostics sectors, organized under three segments (Biotechnology, Life Sciences and Diagnostics).")}
    segs_t["DH130"] = segs_t["DH137"] = segs_t["DH124"]
    cyc_h = ("Our growth can suffer if the markets into which we sell our products and services decline, do not grow as anticipated or "
             "experience cyclicality.")
    cyc_b1 = "Certain of our businesses operate in industries that have experienced and may experience periodic, cyclical downturns."
    cyc_b2 = ("Certain of our businesses operate in industries that experience seasonality, or industries that have experienced and may "
              "continue to experience periodic, cyclical downturns.")
    cyc_b = {"DH111": cyc_b1, "DH117": cyc_b1, "DH124": cyc_b1, "DH130": cyc_b2, "DH137": cyc_b2}
    for sid in TENK:
        need(sid, biz_a if sid in ("DH111", "DH117") else biz_b)
        need(sid, segs_t[sid])
        need(sid, cyc_h)
        need(sid, cyc_b[sid])
    buy13 = ("On July 16, 2013, the Company’s Board of Directors approved a repurchase program (the “Repurchase Program”) authorizing the "
             "repurchase of up to 20 million shares of the Company’s common stock from time to time on the open market or in privately "
             "negotiated transactions.")
    cash = {sid: need(sid, buy13) for sid in ("DH111", "DH117", "DH124")}
    cash["DH130"] = need("DH130", "On July 22, 2024, the Company’s Board of Directors approved a new repurchase program (the “New "
                                  "Repurchase Program”) authorizing the repurchase of up to 20 million shares of the Company’s common stock "
                                  "from time to time on the open market or in privately negotiated transactions.")
    r25 = [need("DH137", "2024 Repurchase Program | July 22, 2024 | 20,000,000 | 2,000,000"),
           need("DH137", "2025 Repurchase Program | September 9, 2025 | 35,000,000 | 35,000,000")]
    cash["DH137"] = (f"the repurchase programs Note 18 lists: '{r25[0]}' and '{r25[1]}' (approval date, shares approved, shares remaining at "
                     "December 31, 2025)")

    # theme words (each live theme read on the vintage's own 10-K)
    W = ("cloud", "e-commerce", "streaming", "climate", "greenhouse", "electric vehicle", "crypto", "blockchain", "generative",
         "artificial intelligence", "GLP-1", "obesity", "weight loss", "diabetes")
    words = {sid: {w: len(re.findall(re.escape(w), text(sid), re.I)) for w in W} for sid in TENK}
    z = {w: 0 for w in W}
    assert words["DH111"] == {**z, "e-commerce": 2, "climate": 8, "greenhouse": 2, "artificial intelligence": 1}, words["DH111"]
    assert words["DH117"] == {**z, "e-commerce": 2, "climate": 10, "greenhouse": 2, "artificial intelligence": 1}, words["DH117"]
    assert words["DH124"] == {**z, "climate": 11, "greenhouse": 2, "artificial intelligence": 5}, words["DH124"]
    assert words["DH130"] == {**z, "climate": 12, "greenhouse": 2, "artificial intelligence": 6}, words["DH130"]
    assert words["DH137"] == {**z, "climate": 13, "greenhouse": 3, "artificial intelligence": 2}, words["DH137"]
    ecom = {sid: need(sid, "Sales are made through the business’ direct sales personnel, e-commerce, independent representatives and "
                           "independent distributors.") for sid in ("DH111", "DH117")}
    petro = {sid: need(sid, "plastics and other petroleum-based products") for sid in TENK}
    clim = {sid: need(sid, "Physical risk resulting from acute changes (such as hurricane, tornado, wildfire or flooding) or chronic changes "
                           "(such as droughts, heat waves or sea level changes) in climate patterns can adversely impact our facilities and "
                           "operations and disrupt our supply chains and distribution systems.") for sid in TENK}
    ai_mkt = ("rapid technological development (particularly with respect to computing, automation, artificial intelligence, mobile "
              "connectivity, communications and digitization) in most of the Company’s served markets")
    for sid in ("DH111", "DH117", "DH124"):
        need(sid, ai_mkt)
    ai_own = {sid: need(sid, "We are in the initial stages of incorporating artificial intelligence (“AI”) into our business activities and "
                             "our product and service offerings.") for sid in ("DH124",)}
    ai_own["DH130"] = need("DH130", "In addition, any disruption or failure in the AI functionality we incorporate into our business "
                                    "activities, products or services could adversely impact our business or result in delays or errors in our "
                                    "offerings.")
    ai_own["DH137"] = need("DH137", "Uncertainties with respect to the development, deployment, and use of artificial intelligence (“AI”) in "
                                    "our business and products may result in harm to our business and reputation.")

    def reads(doc, sid):
        no = lambda w: f"the {doc} does not contain the word '{w}'"
        ai = (f"the {doc} names artificial intelligence only among the technological developments of its served markets ('{ai_mkt}')"
              if sid not in ai_own else f"the {doc}'s AI words are Danaher's own adoption and its risks ('{ai_own[sid]}')")
        return {"CLOUD": f"{no('cloud')}: Danaher is not a provider of on-premise hardware, storage, databases or data-center outsourcing "
                         "that the cloud displaces",
                "ECOMMERCE": (f"the {doc} names e-commerce as one of its own water quality business's sales channels ('{ecom[sid]}'): "
                              "Danaher's own channel, not physical retail that e-commerce displaces") if sid in ecom else
                             f"{no('e-commerce')} (its water quality business left with Veralto): Danaher is not a physical retailer",
                "STREAMING": f"{no('streaming')}: Danaher has no television network or pay-TV business",
                "ENERGY_TRANSITION": (f"Danaher holds no oil, gas or coal reserves and no refinery; petroleum is an input it buys "
                                      f"('{petro[sid]}'), and the {doc}'s climate words are risks to its own facilities and supply chains "
                                      f"('{clim[sid]}') and regulation of emissions"),
                "EV": (f"{no('electric vehicle')}: Danaher makes no internal-combustion powertrains or auto parts and no longer sells "
                       "fuel-station equipment (the retail/commercial petroleum business left with Fortive in 2016)"),
                "CRYPTO": f"{no('crypto')}: Danaher is not a payments network, bank, exchange or remittance business",
                "GENAI": (f"{no('generative')}; {ai}: Danaher sells instruments, consumables, software tied to them and diagnostic tests, "
                          "not the software seats, IT services, BPO hours, professional information, search or content that generative AI "
                          "substitutes"),
                "GLP1": (f"{no('GLP-1')}, 'obesity', 'weight loss' or 'diabetes': Danaher sells laboratory instruments, consumables and "
                         "diagnostic tests, not snacks, beverages or sleep-apnea, diabetes or cardio devices")}

    base = old["history_vintages"][-1]       # the FY2020 10-K vintage: carried years keep their own source and dates
    norm = base["normalization"]

    def carry(prev, years):
        return ({y: prev["eps_normalized"][y] for y in years}, {y: prev["eps_published"][y] for y in years},
                {y: prev["eps_sources"][y] for y in years}, {y: prev["revenue_usd_b"][y] for y in years},
                {y: prev["diluted_shares_m"][y] for y in years}, {y: prev["shares_published"][y] for y in years})

    def why(sid, doc):
        return (f"'{biz_a if sid in ('DH111', 'DH117') else biz_b}' '{segs_t[sid]}' The {doc}'s risk factors say '{cyc_h}' and "
                f"'{cyc_b[sid]}', so the kind is CYCLICAL (label only: the class, scenarios and tier do not depend on it)")

    gaap_rule = ("GAAP from continuing operations per common share: the company's adjusted EPS also removes the amortization of "
                 "acquisition-related intangible assets, which recurs (the AVGO, PFE, V, TMO, SYK and AMGN rule), so no adjusted figure "
                 "excludes only one-offs")
    line3a = ("Life Sciences, Diagnostics and Environmental & Applied Solutions: professional, medical, industrial and commercial "
              "products and services")
    line4 = "Biotechnology, Life Sciences, Diagnostics and Environmental & Applied Solutions: life science, diagnostic and applied products"
    line3b = "Biotechnology, Life Sciences and Diagnostics: life science and diagnostic instruments, consumables and services"
    tail3a = ("Three segments, life-science and diagnostic instruments and consumables\n  beside water quality and product "
              "identification; the bear needs all to fall.")
    tail4 = ("Four segments, bioprocessing, life-science and diagnostic instruments and\n  consumables beside water quality and product "
             "identification; the bear needs all to fall.")
    tail3b = ("Three segments, bioprocessing, life-science instruments and diagnostics;\n  the bear needs all to fall.")

    def vintage(sid, sids, carried_from, years_carried, line, label, groups_basis, core_note_extra, tail, note):
        fy = TENK[sid]
        x = st[sid]["v"]
        y3 = [str(int(fy) - 2), str(int(fy) - 1), fy]
        e, ep, es, r, s, sp = carry(carried_from, years_carried)
        pub_ = SRC[sid][0]
        eps = {**e, **{y: x["eps"][2 - i] for i, y in enumerate(y3)}}
        ep = {**ep, **{y: pub_ for y in y3}}
        es = {**es, **{y: sid for y in y3}}
        rev = {**r, **{y: round(x["sales"][2 - i] / 1e3, 4) for i, y in enumerate(y3)}}
        sh = {**s, **{y: x["sh"][2 - i] for i, y in enumerate(y3)}}
        sp = {**sp, **{y: pub_ for y in y3}}
        ys = sorted(eps)
        assert len(ys) == 10 and set(ys) == set(rev) == set(sh) == set(ep) == set(es) == set(sp), pub_
        srt = lambda dd: {y: dd[y] for y in sorted(dd)}
        q, q0 = divs[sid]
        core, core_row = core10k[sid]
        v = {"published": pub_, "sources": sids, "company": "Danaher Corporation", "exchange": "NYSE", "business_line": line,
             "fiscal_year_ends": {y: f"{y}-12-31" for y in ys},
             "eps_normalized": srt(eps), "eps_published": srt(ep), "eps_sources": srt(es), "normalization": norm,
             "revenue_usd_b": srt(rev), "diluted_shares_m": srt(sh), "shares_published": srt(sp), "fy_label": label,
             "prev_fy_op_margin": margin(x["oi"], x["sales"][0]), "prev_fy_op_margin_note": f"{label} operating profit on sales, as reported",
             "prev_fy_pretax_margin": margin(x["pti"], x["sales"][0]),
             "prev_fy_pretax_margin_note": f"{label} earnings from continuing operations before income taxes on sales, as reported",
             "tax_rate": round(x["tax"] / x["pti"], 4),
             "tax_note": f"{label} income taxes on earnings from continuing operations before income taxes",
             "prev_fy_sales_growth": pct(x["sales"][0], x["sales"][1]), "prev_fy_organic_growth": core,
             "prev_fy_organic_note": f"the {fy} 10-K's components of sales growth{core_note_extra}: '{core_row}'",
             "dividend_annual": round(q * 4, 2),
             "dividend_note": (f"{label} dividends: the 10-K has no Item 6 ('{item6[sid]}'), so the quarterly rate it states times four "
                               f"(${q * 4:.2f}; '{q0}'; the SYK reading; no release states a rate)"),
             "groups": seg(segs[sid]), "groups_basis": groups_basis, "why": why(sid, f"FY{fy} 10-K"),
             "kind": "CYCLICAL", "ocf_b": round(x["ocf"] / 1e3, 3), "capex_b": round(x["capex"] / 1e3, 3),
             "fcf_b": round((x["ocf"] - x["capex"]) / 1e3, 3), "fcf_label": label, "cash_return_text": cash[sid].replace("’", "'").replace("“", '"').replace("”", '"'),
             "pe_window_start": None, "recast": False, "theme_reads": reads(f"FY{fy} 10-K", sid), "key_tail": tail,
             "eps_note_0709": note}
        return v

    v18 = base
    v19 = vintage("DH111", ["DH111", "DH110", "DH104", "DH96", "DH86", "DH80", "DH73"], v18,
                  ["2012", "2013", "2014", "2015", "2016", "2017", "2018"], line3a, "FY21", "2021 sales by segment ($ millions)",
                  ", Cytiva included", tail3a,
                  f"the 10-K's Item 6 is reserved ('{item6['DH111']}'), so 2019-2021 come from its statement of earnings and 2012-2018 are "
                  f"carried; 2015-2021 are {gaap_rule}, without Envista; Aldevron from its 2021 completion as published")
    v20 = vintage("DH117", ["DH117", "DH116", "DH111", "DH104", "DH96", "DH86", "DH80"], v19,
                  ["2013", "2014", "2015", "2016", "2017", "2018", "2019"], line4, "FY22", "2022 sales by segment ($ millions)",
                  "", tail4,
                  f"Item 6 reserved, so 2020-2022 from the statement of earnings and 2013-2019 carried; 2015-2022 are {gaap_rule}")
    v21 = vintage("DH124", ["DH124", "DH123", "DH117", "DH111", "DH104", "DH96", "DH86"], v20,
                  ["2014", "2015", "2016", "2017", "2018", "2019", "2020"], line3b, "FY23",
                  "2023 sales by segment ($ millions), continuing operations", ", continuing operations", tail3b,
                  f"Item 6 reserved, so 2021-2023 come from the statement of earnings from continuing operations without Veralto (the "
                  f"Environmental & Applied Solutions segment, distributed on 2023-09-30); 2014-2020 are carried from the FY2022 vintage with "
                  f"that business in, a seam as published; 2015-2023 are {gaap_rule}; Abcam from its December 2023 completion as published")
    v22 = vintage("DH130", ["DH130", "DH129", "DH124", "DH117", "DH111", "DH104", "DH96"], v21,
                  ["2015", "2016", "2017", "2018", "2019", "2020", "2021"], line3b, "FY24", "2024 sales by segment ($ millions)",
                  "", tail3b,
                  f"Item 6 reserved, so 2022-2024 from the statement of earnings and 2015-2021 carried (2015-2020 with the Veralto businesses "
                  f"in, a seam as published); every year is {gaap_rule}")
    v23 = vintage("DH137", ["DH137", "DH135", "DH130", "DH124", "DH117", "DH111", "DH104"], v22,
                  ["2016", "2017", "2018", "2019", "2020", "2021", "2022"], line3b, "FY25", "2025 sales by segment ($ millions)",
                  "", tail3b,
                  f"Item 6 reserved, so 2023-2025 from the statement of earnings and 2016-2022 carried (2016-2020 with the Veralto businesses "
                  f"in, a seam as published); every year is {gaap_rule}")
    vintages = [v19, v20, v21, v22, v23]
    assert v21["eps_normalized"]["2021"] == 7.28 and v21["eps_normalized"]["2020"] == 4.89

    # ── prints: GAAP figures from each release's statement of earnings (continuing operations once a business is discontinued; net
    # earnings before the preferred dividends for the margin), diluted EPS per common share from continuing operations as reported (the
    # adjusted figures remove amortization); core sales growth as the release's table states it (the total company's quarter column) ──
    amort = "the adjusted figures also remove amortization"
    P = [
        ("Q4 2021", "DH110", ["Sales | 8,148 | 6,760 | 29,453 | 22,284", "Operating profit | 2,154 | 1,601 | 7,465 | 4,231",
                              "Net earnings from continuing operations | 1,788 | 1,241 | 6,347 | 3,646", "Diluted | 2.39 | 1.66 | 8.50 | 4.89 | (a)",
                              "Diluted | 738.4 | 724.5 | 736.8 | 718.7"], "Core sales growth (non-GAAP) | 19.5% | 23.0%",
         dict(rev=8148, rev0=6760, oi=2154, oi0=1601, ni=1788, ni0=1241, eps=2.39, eps0=1.66, sh=738.4, core=19.5),
         f"GAAP diluted EPS per common share from continuing operations, with the loss on the 2025 Euronotes' early retirement and the "
         f"investment gains ({amort})"),
        ("Q1 2022", "DH112", ["Sales | 7,688 | 6,858", "Operating profit | 2,172 | 1,997", "Net earnings | 1,725 | 1,702", "Diluted | 2.31 | 2.29",
                              "Diluted | 737.7 | 735.1"], "Core sales growth (non-GAAP) | 12.0%",
         dict(rev=7688, rev0=6858, oi=2172, oi0=1997, ni=1725, ni0=1702, eps=2.31, eps0=2.29, sh=737.7, core=12.0),
         f"GAAP diluted EPS per common share ({amort}); the release also states base business core growth, display only"),
        ("Q2 2022", "DH113", ["Sales | 7,751 | 7,218 | 15,439 | 14,076", "Operating profit | 2,205 | 2,005 | 4,377 | 4,002",
                              "Net earnings from continuing operations | 1,680 | 1,699 | 3,405 | 3,401", "Diluted | 2.25 | 2.28 | 4.56 | 4.57",
                              "Diluted | 736.0 | 736.0 | 736.8 | 735.6"], "Core sales growth (non-GAAP) | 9.5% | 10.5%",
         dict(rev=7751, rev0=7218, oi=2205, oi0=2005, ni=1680, ni0=1699, eps=2.25, eps0=2.28, sh=736.0, core=9.5),
         f"GAAP diluted EPS per common share from continuing operations ({amort})"),
        ("Q3 2022", "DH114", ["Sales | 7,663 | 7,229 | 23,102 | 21,305", "Operating profit | 2,015 | 1,309 | 6,392 | 5,311",
                              "Net earnings from continuing operations | 1,572 | 1,158 | 4,977 | 4,559",
                              "Diluted | 2.10 | 1.54 | 6.67 | (a) | 6.10 | (a)", "Diluted | 737.4 | 727.0 | 737.0 | 736.4"],
         "Core sales growth (non-GAAP) | 10.0% | 10.5%",
         dict(rev=7663, rev0=7229, oi=2015, oi0=1309, ni=1572, ni0=1158, eps=2.10, eps0=1.54, sh=737.4, core=10.0),
         f"GAAP diluted EPS per common share from continuing operations (the year-ago quarter with its contract settlement expense; {amort})"),
        ("Q4 2022", "DH116", ["Sales | 8,369 | 8,148 | 31,471 | 29,453", "Operating profit | 2,296 | 2,154 | 8,688 | 7,465",
                              "Net earnings from continuing operations | 2,232 | 1,788 | 7,209 | 6,347", "Diluted | 2.99 | 2.39 | 9.66 | (a) | 8.50",
                              "Diluted | 745.7 | 738.4 | 737.1 | 736.8"], "Core sales growth (non-GAAP) | 7.5% | 4.0% | 13.0% | 7.5% | 5.5%",
         dict(rev=8369, rev0=8148, oi=2296, oi0=2154, ni=2232, ni0=1788, eps=2.99, eps0=2.39, sh=745.7, core=7.5),
         f"GAAP diluted EPS per common share from continuing operations, with the quarter's $452 million of net discrete tax benefits "
         f"(four segments from this release; {amort})"),
        ("Q1 2023", "DH118", ["Sales | 7,167 | 7,688", "Operating profit | 1,794 | 2,172", "Net earnings | 1,450 | 1,725", "Diluted | 1.94 | 2.31",
                              "Diluted | 737.2 | 737.7"], "Core sales (decline) growth (non-GAAP) | (4.0)% | (13.0)% | 5.0% | (7.5)% | 6.5%",
         dict(rev=7167, rev0=7688, oi=1794, oi0=2172, ni=1450, ni0=1725, eps=1.94, eps0=2.31, sh=737.2, core=-4.0),
         f"GAAP diluted EPS per common share ({amort})"),
        ("Q2 2023", "DH119", ["Sales | 7,157 | 7,751 | 14,324 | 15,439", "Operating profit | 1,429 | 2,205 | 3,223 | 4,377",
                              "Net earnings | 1,106 | 1,680 | 2,556 | 3,405", "Diluted | 1.49 | 2.25 | 3.42 | (a) | 4.56",
                              "Diluted | 744.7 | 736.0 | 740.2 | 736.8"],
         "Core sales (decline) growth (non-GAAP) | (7.0)% | (16.5)% | 5.5% | (11.5)% | 1.5%",
         dict(rev=7157, rev0=7751, oi=1429, oi0=2205, ni=1106, ni0=1680, eps=1.49, eps0=2.25, sh=744.7, core=-7.0),
         f"GAAP diluted EPS per common share ({amort})"),
        ("Q3 2023", "DH121", ["Sales | 6,873 | 7,663 | 21,197 | 23,102", "Operating profit | 1,438 | 2,015 | 4,661 | 6,392",
                              "Net earnings | 1,129 | 1,572 | 3,685 | 4,977", "Diluted | 1.51 | 2.10 | 4.94 | 6.67 | (a)",
                              "Diluted | 745.9 | 737.4 | 742.1 | 737.0"],
         "Core sales (decline) growth (non-GAAP) | (11.5)% | (21.0)% | (2.5)% | (15.5)% | 1.0%",
         dict(rev=6873, rev0=7663, oi=1438, oi0=2015, ni=1129, ni0=1572, eps=1.51, eps0=2.10, sh=745.9, core=-11.5),
         f"GAAP diluted EPS per common share, the quarter with Veralto's operations (distributed on 2023-09-30, after the quarter; "
         f"{amort})"),
        ("Q4 2023", "DH123", ["Sales | 6,405 | 7,134 | 23,890 | 26,643", "Operating profit | 1,337 | 1,997 | 5,202 | 7,536",
                              "Net earnings from continuing operations | 1,121 | 2,012 | 4,221 | 6,328", "Diluted | 1.50 | 2.70 | 5.65 | 8.47 | (a)",
                              "Diluted | 746.1 | 745.7 | 743.1 | 737.1"], "Core sales decline (non-GAAP) | (11.5)% | (22.5)% | (4.0)% | (8.5)%",
         dict(rev=6405, rev0=7134, oi=1337, oi0=1997, ni=1121, ni0=2012, eps=1.50, eps0=2.70, sh=746.1, core=-11.5),
         f"GAAP diluted EPS per common share from continuing operations (Veralto discontinued, the year-ago quarter restated; Abcam from "
         f"its December 2023 completion; {amort})"),
        ("Q1 2024", "DH125", ["Sales | 5,796 | 5,949", "Operating profit | 1,312 | 1,517", "Net earnings from continuing operations | 1,088 | 1,240",
                              "Diluted | 1.45 | 1.65", "Diluted | 748.6 | 737.2"],
         "Core sales (decline) growth (non-GAAP) | (4.0)% | (17.0)% | (3.0)% | 7.5%",
         dict(rev=5796, rev0=5949, oi=1312, oi0=1517, ni=1088, ni0=1240, eps=1.45, eps0=1.65, sh=748.6, core=-4.0),
         f"GAAP diluted EPS per common share from continuing operations ({amort})"),
        ("Q2 2024", "DH126", ["Sales | 5,743 | 5,912 | 11,539 | 11,861", "Operating profit | 1,168 | 1,163 | 2,480 | 2,680",
                              "Net earnings from continuing operations | 907 | 920 | 1,995 | 2,160", "Diluted | 1.22 | 1.24 | 2.68 | (a) | 2.89",
                              "Diluted | 742.4 | 744.7 | 745.5 | 740.2"],
         "Core sales (decline) growth (non-GAAP) | (3.5)% | (7.0)% | (5.5)% | 3.0%",
         dict(rev=5743, rev0=5912, oi=1168, oi0=1163, ni=907, ni0=920, eps=1.22, eps0=1.24, sh=742.4, core=-3.5),
         f"GAAP diluted EPS per common share from continuing operations ({amort})"),
        ("Q3 2024", "DH127", ["Sales | 5,798 | 5,624 | 17,337 | 17,485", "Operating profit | 958 | 1,185 | 3,438 | 3,865",
                              "Net earnings from continuing operations | 818 | 940 | 2,813 | 3,100", "Diluted | 1.12 | 1.26 | 3.80 | (a) | 4.15",
                              "Diluted | 729.4 | 745.9 | 740.1 | 742.1"],
         "Core sales growth (decline) (non-GAAP) | 0.5% | —% | (2.0)% | 5.0%",
         dict(rev=5798, rev0=5624, oi=958, oi0=1185, ni=818, ni0=940, eps=1.12, eps0=1.26, sh=729.4, core=0.5),
         f"GAAP diluted EPS per common share from continuing operations (the quarter's impairment charges in; {amort})"),
        ("Q4 2024", "DH129", ["Sales | 6,538 | 6,405 | 23,875 | 23,890", "Operating profit | 1,425 | 1,337 | 4,863 | 5,202",
                              "Net earnings from continuing operations | 1,086 | 1,121 | 3,899 | 4,221", "Diluted | 1.49 | 1.50 | 5.29 | (a) | 5.65",
                              "Diluted | 728.2 | 746.1 | 737.2 | 743.1"],
         "Core sales growth (decline) (non-GAAP) | 1.0% | 8.0% | 1.0% | (2.0)%",
         dict(rev=6538, rev0=6405, oi=1425, oi0=1337, ni=1086, ni0=1121, eps=1.49, eps0=1.50, sh=728.2, core=1.0),
         f"GAAP diluted EPS per common share from continuing operations (the contract termination expense in; {amort})"),
        ("Q1 2025", "DH131", ["Sales | 5,741 | 5,796", "Operating profit | 1,274 | 1,312", "Net earnings | 954 | 1,088", "Diluted | 1.32 | 1.45",
                              "Diluted | 720.8 | 748.6"], "Core sales growth (decline) (non-GAAP) | —% | 7.0% | (4.0)% | (1.5)%",
         dict(rev=5741, rev0=5796, oi=1274, oi0=1312, ni=954, ni0=1088, eps=1.32, eps0=1.45, sh=720.8, core=0.0),
         f"GAAP diluted EPS per common share (core sales growth '—%' is 0; {amort})"),
        ("Q2 2025", "DH132", ["Sales | 5,936 | 5,743 | 11,677 | 11,539", "Operating profit | 760 | 1,168 | 2,034 | 2,480",
                              "Net earnings | 555 | 907 | 1,509 | 1,995", "Diluted | 0.77 | 1.22 | 2.10 | (a) | 2.68 | (a)",
                              "Diluted | 719.1 | 742.4 | 719.9 | 745.5"],
         "Core sales growth (decline) (non-GAAP) | 1.5% | 6.0% | (2.5)% | 2.0%",
         dict(rev=5936, rev0=5743, oi=760, oi0=1168, ni=555, ni0=907, eps=0.77, eps0=1.22, sh=719.1, core=1.5),
         f"GAAP diluted EPS per common share (the quarter's impairment charges in; {amort})"),
        ("Q3 2025", "DH133", ["Sales | 6,053 | 5,798 | 17,730 | 17,337", "Operating profit | 1,154 | 958 | 3,188 | 3,438",
                              "Net earnings | 908 | 818 | 2,417 | 2,813", "Diluted | 1.27 | 1.12 | 3.37 | (a) | 3.80 | (a)",
                              "Diluted | 713.7 | 729.4 | 717.9 | 740.1"],
         "Core sales growth (decline) (non-GAAP) | 3.0% | 6.5% | (1.0)% | 3.5%",
         dict(rev=6053, rev0=5798, oi=1154, oi0=958, ni=908, ni0=818, eps=1.27, eps0=1.12, sh=713.7, core=3.0),
         f"GAAP diluted EPS per common share ({amort})"),
        ("Q4 2025", "DH135", ["Sales | 6,838 | 6,538 | 24,568 | 23,875", "Operating profit | 1,502 | 1,425 | 4,690 | 4,863",
                              "Net earnings from continuing operations | 1,183 | 1,086 | 3,600 | 3,899", "Diluted | 1.66 | 1.49 | 5.03 | (a) | 5.29 | (a)",
                              "Diluted | 711.0 | 728.2 | 716.1 | 737.2"], "Core sales growth (non-GAAP) | 2.5% | 6.0% | 0.5% | 2.0%",
         dict(rev=6838, rev0=6538, oi=1502, oi0=1425, ni=1183, ni0=1086, eps=1.66, eps0=1.49, sh=711.0, core=2.5),
         f"GAAP diluted EPS per common share from continuing operations (the quarter's $0.02 from discontinued operations left out; {amort})"),
        ("Q1 2026", "DH138", ["Sales | 5,951 | 5,741", "Operating profit | 1,344 | 1,274", "Net earnings | 1,029 | 954", "Diluted | 1.45 | 1.32",
                              "Diluted | 711.2 | 720.8"], "Core sales growth (decline) (non-GAAP) | 0.5% | 7.0% | 0.5% | (4.0)%",
         dict(rev=5951, rev0=5741, oi=1344, oi0=1274, ni=1029, ni0=954, eps=1.45, eps0=1.32, sh=711.2, core=0.5),
         f"GAAP diluted EPS per common share (the pending Masimo acquisition's transaction costs in; {amort})"),
        ("Q2 2026", "DH139", ["Sales | 6,265 | 5,936 | 12,216 | 11,677", "Operating profit | 1,127 | 760 | 2,471 | 2,034",
                              "Net earnings | 870 | 555 | 1,899 | 1,509", "Diluted | 1.23 | 0.77 | 2.68 | 2.10 | (a)",
                              "Diluted | 707.6 | 719.1 | 709.4 | 719.9"], "Core sales growth (non-GAAP) | 3.0% | 2.5% | 5.5% | 2.0%",
         dict(rev=6265, rev0=5936, oi=1127, oi0=760, ni=870, ni0=555, eps=1.23, eps0=0.77, sh=707.6, core=3.0),
         f"GAAP diluted EPS per common share (Masimo from its completion in the quarter, as published; the release's new core growth "
         f"excluding respiratory testing display only; {amort})"),
        ("Q3 2026", "DH141", ["Sales | 6,554 | 6,053 | 18,770 | 17,730", "Operating profit | 1,245 | 1,154 | 3,716 | 3,188",
                              "Net earnings from continuing operations | 1,207 | 908 | 3,106 | 2,417", "Diluted | 1.71 | 1.27 | 4.38 | (a) | 3.37",
                              "Diluted | 706.8 | 713.7 | 708.5 | 717.9"], "Core sales growth (non-GAAP) | 3.0% | 5.0% | 4.5% | 0.5%",
         dict(rev=6554, rev0=6053, oi=1245, oi0=1154, ni=1207, ni0=908, eps=1.71, eps0=1.27, sh=706.8, core=3.0),
         f"GAAP diluted EPS per common share from continuing operations (the quarter's $0.04 from discontinued operations left out; "
         f"core growth as stated, tariff refunds to customers excluded by the release's own note; {amort})"),
    ]
    qs = [p[0] for p in P]
    nxt = {q: qs[i + 1] for i, q in enumerate(qs[:-1])}
    nxt["Q3 2026"] = "Q4 2026"
    prints = []
    for q, sid, rows, core_row, r, note in P:
        for row in rows:
            need(sid, row)
        need(sid, core_row)
        fy, qq = int(q[-4:]), int(q[1])
        k = lambda x: int(round(x * 1000))
        raw = {"rev_k": k(r["rev"]), "rev_prior_k": k(r["rev0"]), "oi_k": k(r["oi"]), "oi_prior_k": k(r["oi0"]), "ni_k": k(r["ni"]),
               "ni_prior_k": k(r["ni0"]), "eps_q": r["eps"], "eps_q_prior": r["eps0"], "dil_sh_k": k(r["sh"]), "core_stated": r["core"]}
        m, m0 = margin(r["oi"], r["rev"]), margin(r["oi0"], r["rev0"])
        n, n0 = margin(r["ni"], r["rev"]), margin(r["ni0"], r["rev0"])
        p = {"quarter": q, "fy": fy, "q": qq, "source": sid, "published": SRC[sid][0], "release_time": SRC[sid][1],
             "release": SRC[sid][0], "raw": raw, "sales_b": round(raw["rev_k"] / 1e6, 4), "sales_pct": pct(r["rev"], r["rev0"]),
             "organic_pct": r["core"], "opm": m, "opm_bp": round((m - m0) * 100, 1), "nm": n, "nm_bp": round((n - n0) * 100, 1),
             "eps_q": r["eps"], "eps_q_prior": r["eps0"], "eps_pct": pct(r["eps"], r["eps0"]), "diluted_shares_m": round(r["sh"], 3),
             "rows": rows + [core_row], "next_print": f"{nxt[q]} print",
             "organic_note": f"core sales growth as the release's table states it, the total company's quarter ('{core_row}')",
             "note": f"{note}; sales, operating profit and net earnings (from continuing operations once a business is discontinued, before "
                     "the preferred dividends) from the release's statements, the year-ago quarter from its own column"}
        prints.append(p)
    fa = {"Q4 2021": dict(fy=2021, eps=8.50, rev=29453, rev0=22284, sh=736.8, oi=7465, pti=7598, tax=1251, core=25.0,
                          core_row="Core sales growth including Cytiva (non-GAAP) | 25.0%", restates={},
                          rows=["Earnings from continuing operations before income taxes | 2,085 | 1,542 | 7,598 | 4,495",
                                "Income taxes | (297) | (301) | (1,251) | (849)",
                                "Diluted Net Earnings Per Common Share From Continuing Operations (GAAP) | 2.39 | 1.66 | 8.50 | 4.89"]),
          "Q4 2022": dict(fy=2022, eps=9.66, rev=31471, rev0=29453, sh=737.1, oi=8688, pti=8292, tax=1083, core=9.5,
                          core_row="Core sales growth (non-GAAP) | 9.5% | 6.0% | 9.5% | 13.5% | 8.0%", restates={},
                          rows=["Earnings from continuing operations before income taxes | 2,193 | 2,085 | 8,292 | 7,598",
                                "Income taxes | 39 | (297) | (1,083) | (1,251)",
                                "Diluted Net Earnings Per Common Share From Continuing Operations (GAAP) | 2.99 | 2.39 | 9.66 | 8.50"]),
          "Q4 2023": dict(fy=2023, eps=5.65, rev=23890, rev0=26643, sh=743.1, oi=5202, pti=5044, tax=823, core=-10.0,
                          core_row="Core sales (decline) growth (non-GAAP) | (10.0)% | (18.0)% | 1.0% | (10.5)%",
                          restates={"2022": 8.47}, restates_label="GAAP, continuing without Veralto, the Q4 2023 release",
                          rows=["Earnings from continuing operations before income taxes | 1,232 | 1,895 | 5,044 | 7,146",
                                "Income taxes | (111) | 117 | (823) | (818)",
                                "Diluted Net Earnings Per Common Share From Continuing Operations (GAAP) | 1.50 | 2.70 | 5.65 | 8.47"]),
          "Q4 2024": dict(fy=2024, eps=5.29, rev=23875, rev0=23890, sh=737.2, oi=4863, pti=4646, tax=747, core=-1.5,
                          core_row="Core sales (decline) growth (non-GAAP) | (1.5)% | (4.5)% | (2.0)% | 3.0%", restates={},
                          rows=["Earnings from continuing operations before income taxes | 1,315 | 1,232 | 4,646 | 5,044",
                                "Income taxes | (229) | (111) | (747) | (823)",
                                "Diluted Net Earnings Per Common Share From Continuing Operations (GAAP) | 1.49 | 1.50 | 5.29 | 5.65"]),
          "Q4 2025": dict(fy=2025, eps=5.03, rev=24568, rev0=23875, sh=716.1, oi=4690, pti=4233, tax=633, core=2.0,
                          core_row="Core sales growth (decline) (non-GAAP) | 2.0% | 6.5% | (1.5)% | 1.5%", restates={},
                          rows=["Earnings from continuing operations before income taxes | 1,373 | 1,315 | 4,233 | 4,646",
                                "Income taxes | (190) | (229) | (633) | (747)",
                                "Diluted Net Earnings Per Common Share From Continuing Operations (GAAP) | 1.66 | 1.49 | 5.03 | 5.29"])}
    for p in prints:
        if p["quarter"] in fa:
            x = fa[p["quarter"]]
            for row in x["rows"] + [x["core_row"]]:
                need(p["source"], row)
            lbl = f"FY{x['fy'] % 100:02d}"
            p["fy_actual"] = {"fy": x["fy"], "fy_label": lbl, "eps_normalized": x["eps"], "revenue_usd_b": round(x["rev"] / 1e3, 6),
                              "diluted_shares_m": round(x["sh"], 3), "op_margin": margin(x["oi"], x["rev"]),
                              "pretax_margin": margin(x["pti"], x["rev"]),
                              "pretax_margin_note": f"{lbl} earnings (from continuing operations) before income taxes on sales, as reported ({p['source']})",
                              "sales_growth": pct(x["rev"], x["rev0"]), "organic_growth": x["core"],
                              "organic_note": f"'{x['core_row']}' (the year's total company column)",
                              "tax_rate": round(x["tax"] / x["pti"], 4),
                              "tax_note": f"{lbl} income taxes on earnings (from continuing operations) before income taxes",
                              "normalization_note": (f"{lbl} ${x['eps']:.2f} GAAP, continuing, per common share, from the {p['quarter']} "
                                                     "release (its adjusted figure also removes amortization, which recurs)"),
                              "restates": x["restates"], "basis": "GAAP"}
            if "restates_label" in x:
                p["fy_actual"]["restates_label"] = x["restates_label"]

    # ── guides. EPS: every fiscal-year EPS range of the range is the company's adjusted figure, which also removes the amortization of
    # acquisition-related intangible assets (recurring), and no GAAP range is filed, so none gives a field (shown only) ──
    amort_q = find("DH132", r"except for estimated amortization of acquisition-related intangible assets of \$1\.7 billion for the year "
                            r"ending December 31, 2025")
    adj_why = ("the range is the company's adjusted diluted EPS, which also removes the amortization of acquisition-related intangible "
               "assets, a recurring cost (the AVGO, PFE, V, TMO, SYK and AMGN rule), and no GAAP range is filed (the releases reconcile only "
               f"the amortization: '{amort_q}'); nothing is derived, so the last full year's GAAP EPS stands (the rollover rule)")
    AG = []
    for fy, sid, doc, rng, quote_ in [
            (2025, "DH131", "Q1 2025 release", [7.60, 7.75], "The Company is also initiating full year adjusted diluted net earnings per "
             "common share guidance in the range of $7.60 to $7.75."),
            (2025, "DH132", "Q2 2025 release", [7.70, 7.80], "The Company is also increasing its full year adjusted diluted net earnings per "
             "common share guidance to a range of $7.70 to $7.80 versus previous guidance of $7.60 to $7.75."),
            (2025, "DH133", "Q3 2025 release", [7.70, 7.80], "For full year 2025, the Company is maintaining its full year adjusted diluted net "
             "earnings per common share guidance range of $7.70 to $7.80."),
            (2026, "DH135", "Q4 2025 release", [8.35, 8.50], "The Company is also initiating full year adjusted diluted net earnings per "
             "common share guidance in the range of $8.35 to $8.50."),
            (2026, "DH138", "Q1 2026 release", [8.35, 8.55], "The Company is also increasing its full year adjusted diluted net earnings per "
             "common share guidance to a range of $8.35 to $8.55 versus previous guidance of $8.35 to $8.50."),
            (2026, "DH139", "Q2 2026 release", [8.45, 8.60], "The Company is also increasing its full year adjusted diluted net earnings per "
             "common share guidance to a range of $8.45 to $8.60 versus previous guidance of $8.35 to $8.55."),
            (2026, "DH141", "Q3 2026 release", [8.57, 8.62], "For full year 2026, the Company is increasing its full year adjusted diluted net "
             "earnings per common share guidance to a range of $8.57 to $8.62 versus previous guidance of $8.45 to $8.60.")]:
        AG.append({"fy": fy, "published": SRC[sid][0], "source": sid, "doc": doc, "quote": need(sid, quote_), "adj_range": rng,
                   "adj_why": adj_why})
    need("DH135", "Adjusted operating profit margin (non-GAAP) | ~28.5%")

    # revenue: the fiscal-year core revenue growth guides in numbers (points and ranges), words no field
    rg_note = ("the fiscal year's core revenue growth (Danaher's organic measure, the basis of the prints' core growth): method r2's "
               "fiscal-year revenue guide, ahead of the latest quarter (the MMM and PG organic rule)")
    RG = []
    for fy, sid, doc, rng, quote_, extra in [
            (2025, "DH129", "Q4 2024 release", [3.0, 3.0], "For full year 2025, the Company expects that non-GAAP core revenue will increase "
             "approximately 3% year-over-year.", "; 'approximately 3%' a point"),
            (2025, "DH131", "Q1 2025 release", [3.0, 3.0], "For full year 2025, there is no change to the Company’s expectation that non-GAAP "
             "core revenue will grow approximately 3% year-over-year.", "; 'approximately 3%' a point"),
            (2025, "DH132", "Q2 2025 release", [3.0, 3.0], "For full year 2025, there is no change to the Company’s expectation that non-GAAP "
             "core revenue will grow approximately 3% year-over-year.", "; 'approximately 3%' a point (the table's '3.0%')"),
            (2026, "DH134", "8-K of 2026-01-12 (slides)", [3.0, 6.0], "Initial 2026 Expectations Core Revenue Growth + +3% to 6%",
             "; the slide's text layer ('+3% to 6%')"),
            (2026, "DH135", "Q4 2025 release", [3.0, 6.0], "For full year 2026, the Company expects that non-GAAP core revenue will increase "
             "in the 3% to 6% range year-over-year.", ""),
            (2026, "DH138", "Q1 2026 release", [3.0, 6.0], "For full year 2026, the Company continues to expect that non-GAAP core revenue "
             "will increase in the 3% to 6% range year-over-year.", ""),
            (2026, "DH139", "Q2 2026 release", [3.0, 4.0], "For full year 2026, the Company expects non-GAAP core revenue will increase in "
             "the 3.0% to 4.0% range year-over-year.", ""),
            (2026, "DH141", "Q3 2026 release", [2.5, 2.5], "Total Company | ~+3.0% | ~+2.5%",
             "; the forward-looking table's total company row, the year's column '~+2.5%' a point")]:
        RG.append({"fy": fy, "published": SRC[sid][0], "source": sid, "doc": doc, "quote": need(sid, quote_), "core_range": rng,
                   "note": rg_note + extra})
    need("DH129", "Core sales (decline) growth (non-GAAP) | -Low single digit | ~3.0%")
    need("DH132", "Core sales growth (non-GAAP) | +Low-single digit | 3.0%")
    need("DH135", "Total Company core sales growth (non-GAAP) | +Low-single digit | +3.0% - +6.0%")
    need("DH139", "Total Company | +2.0% - +3.0% | +Mid-single digit | +3.0% - +4.0%")
    QG = []
    for quarter, sid, rng, quote_, kind in [
            ("Q1 2022", "DH110", [10.0, 10.0], "Core sales growth (non-GAAP) | ~10% | +Mid-single digit",
             "the next quarter's point ('~10%', the forecast table's three-month column), the total company's core sales growth"),
            ("Q4 2024", "DH128", [0.0, 0.0], "Estimated non-GAAP core revenue for the fourth quarter of 2024 is expected to be essentially "
             "flat year-over-year, which would be above the Company’s previously announced guidance of a low-single digit percent decline.",
             "an estimate for the quarter just ended, read as its guide (the TMO and AMD rule; 'essentially flat' is 0, the LLY rule)"),
            ("Q3 2026", "DH139", [2.0, 3.0], "For the third quarter 2026, the Company anticipates that non-GAAP core revenue will increase in "
             "the 2.0% to 3.0% range year-over-year.", "the next quarter's range"),
            ("Q4 2026", "DH141", [3.0, 3.0], "We expect respiratory revenue to be an approximately 150 basis point headwind, resulting in "
             "core revenue growth of approximately 3.0%.", "the next quarter's point ('approximately 3.0%'), core revenue growth with "
             "respiratory revenue, as the prints state it")]:
        QG.append({"quarter": quarter, "fy": int(quarter[-4:]), "q": int(quarter[1]), "published": SRC[sid][0], "source": sid,
                   "doc": SRC[sid][2].split(" (")[0].replace("Danaher Corporation ", ""), "quote": need(sid, quote_), "core_range": rng,
                   "note": kind})

    # the one-off test (the AAPL FY2002 test and its mirror): each year's items other than amortization, net after tax ($ millions) =
    # (adjusted less GAAP EPS) x diluted shares less the after-tax amortization the release states
    tests = [(2021, "DH110", 10.05, 8.50, 736.8, 1157.0, 6347.0,
              "Adjusted Diluted Net Earnings Per Common Share From Continuing Operations (Non-GAAP) | 2.69 | 2.08 | 10.05 | 6.31",
              "After-tax | 315 | 270 | 1,157 | 915",
              "the contract settlement expense and the debt extinguishment loss against the investment gains and discrete tax benefits"),
             (2022, "DH116", 10.95, 9.66, 737.1, 1198.0, 7209.0,
              "Adjusted Diluted Net Earnings Per Common Share From Continuing Operations (Non-GAAP) | 2.87 | 2.69 | 10.95 | 10.05",
              "After-tax | 294 | 315 | 1,198 | 1,157",
              "the $504 million of net discrete tax benefits against the investment losses and the separation and acquisition costs"),
             (2023, "DH123", 7.58, 5.65, 743.1, 1226.0, 4221.0,
              "Adjusted Diluted Net Earnings Per Common Share From Continuing Operations (Non-GAAP) | 2.09 | 2.54 | 7.58 | 9.71",
              "After-tax | 317 | 286 | 1,226 | 1,166",
              "the investment losses, impairments and the Abcam acquisition costs against the discrete tax items"),
             (2024, "DH129", 7.48, 5.29, 737.2, 1346.0, 3899.0,
              "Adjusted Diluted Net Earnings Per Common Share From Continuing Operations (Non-GAAP) | 2.14 | 2.09 | 7.48 | 7.58",
              "After-tax | 338 | 317 | 1,346 | 1,226",
              "the impairments, the contract termination expense and the investment losses"),
             (2025, "DH135", 7.80, 5.03, 716.1, 1412.0, 3600.0,
              "Adjusted Diluted Net Earnings Per Common Share From Continuing Operations (Non-GAAP) | 2.23 | 2.14 | 7.80 | 7.48",
              "After-tax | 359 | 338 | 1,412 | 1,346",
              "the impairments and the investment losses against a facility gain and an acquisition contingency's resolution")]
    one_off = []
    for fy, sid, adj, gaap, sh, am, ni, adj_row, am_row, what in tests:
        need(sid, adj_row)
        need(sid, am_row)
        net = round((adj - gaap) * sh - am, 1)
        base_ = ni + net
        assert abs(net) < base_ / 2, fy
        one_off.append({"fy": fy, "source": sid,
                        "item": f"(adjusted ${adj:.2f} less GAAP ${gaap:.2f}) x {sh}M diluted shares less ${am:,.1f}M of after-tax amortization: {what}",
                        "items_m": net, "income_m": round(base_, 1),
                        "verdict": f"kept (net ${abs(net):,.1f}M of {'charges' if net > 0 else 'benefits'} after tax against ${base_:,.1f}M "
                                   "without them; under half)"})

    # the Veralto distribution (one Veralto share for every three Danaher shares, completed 2023-09-30): Yahoo books it as a 1128:1000
    # split on 2023-10-02, the first trading day without Veralto; the Fortive encoding (DHR 2014-2017)
    vq1 = need("DH120", "In connection with the separation, on September 30, 2023, Danaher stockholders received one share of common stock of "
                        "Veralto for every three shares of Danaher common stock held at the close of business on September 13, 2023 (other "
                        "than fractional shares, which will be aggregated and sold and the proceeds distributed to Danaher stockholders).")
    vq2 = need("DH120", "Veralto will begin \"regular way\" trading on the New York Stock Exchange on October 2, 2023, under the symbol \"VLTO.\"")
    dist = {"effective": "2023-10-02", "yahoo_factor": 1.128, "source": "DH120", "kind": "spin-off", "completed_source": "DH120",
            "note": (f"the spin-off of Veralto Corporation (the Environmental & Applied Solutions segment): '{vq1}' (8-K accepted 2023-10-02 "
                     f"08:51 ET, before the open, DH120; '{vq2}'); Yahoo books it as a 1128:1000 split on 2023-10-02, the first trading day "
                     "without Veralto; it is not a split, so from that date its factor is undone for the days before it and prices stay as "
                     "traded (the window's days before it with Veralto, the Fortive reading); per-share facts are not restated, and the history "
                     "keeps Veralto until a filing restates it (the Q4 2023 release and the FY2023 10-K)"),
            "completed_note": f"completed: '{vq1}' (DH120)"}

    text_only = {
        "DH109_outlook_8k": ("the 8-K of 2022-01-11 (Item 2.02): '" + need("DH109", "For the fourth quarter 2021, estimated revenues increased at "
                             "a high-teens to low-twenties percent range year-over-year, with estimated non-GAAP core revenue growth in the "
                             "high-teens percent range.") + "' (words for a quarter just ended: no field)"),
        "DH115_outlook_8k": ("the 8-K of 2023-01-09 (Item 2.02): '" + need("DH115", "The Company expects estimated non-GAAP core revenue growth "
                             "in the high-single digit percent range, which would be above the Company’s previously announced guidance of flat "
                             "to a low-single digit percent decline.") + "' (words: no field)"),
        "DH122_outlook_8k": ("the 8-K of 2024-01-08 (Item 2.02): '" + need("DH122", "Estimated non-GAAP core revenue for the fourth quarter of "
                             "2023 is expected to decline in the low-double digit percent range, which would be above the Company’s previously "
                             "announced guidance of a high-teens percent decline.") + "' (words: no field)"),
        "DH134_eps_words": ("the slides of 2026-01-12: '" + need("DH134", "FY 2025 adjusted EPS expected to be toward the high-end of our "
                            "guidance range of $7.70 to $7.80") + "' (the adjusted range, words: no field)"),
        "DH140_guide_words": ("the 8-K of 2026-08-03: '" + need("DH140", "There is no change to Danaher’s previously communicated third "
                              "quarter and full-year 2026 guidance.") + "' (a reaffirmation in words: no field)"),
        "words_guides_2226": ("the core growth outlooks in words give no field: the Q4 2021 release's year ('+Mid-single digit') and base business "
                         "('high-single digit'), the 2022 releases' 'low-single digit', 'high-single digit' and 'Flat to (low-single digit)', "
                         "the 2023 releases' 'mid-single digits', '-High-single digit', '-Low-teens to mid-teens' and base business words, the "
                         "2024 releases' 'down high-single digits', 'down low-single digits', 'down mid-single digits', the 2025-2026 releases' "
                         "next-quarter 'low-single digit(s)' and the Q3 2025 release's year 'low-single digits', which does not withdraw the "
                         "'approximately 3%' point"),
        "fy2025_words_2226": ("the Q3 2025 release: '" + need("DH133", "This includes an expectation that non-GAAP core revenue will grow "
                         "low-single digits year-over-year for the full year 2025.") + "' (words: the FY2025 point of the Q2 2025 release "
                         "stands)"),
        "base_business_2226": ("from Q1 2022 to Q4 2023 the releases also state base business core growth (COVID-19 related testing, vaccines "
                          "and therapeutics out) and guide it in words; display only: the prints' core growth stays the total company's, "
                          "the measure of 2008-2021 ('" + need("DH123", "Beginning with the first quarter of 2024 the Company will continue to "
                          "provide guidance for core revenue growth, but will no longer provide guidance for, or report base business core "
                          "revenue as the pandemic has transitioned to an endemic state.") + "')"),
        "respiratory_2226": ("from Q2 2026 the releases also state core sales growth excluding respiratory testing, display only (the prints' core "
                        "growth stays the total company's)"),
        "abcam_2226": ("Abcam in the figures from its December 2023 completion, as published ('" + need("DH123", "Additionally, the recently closed "
                  "acquisition of Abcam enhances our portfolio and expands our capabilities in the highly attractive proteomics market.")
                  + "'; pro forma unused)"),
        "DH136_masimo": ("the 8-K of 2026-02-17: '" + need("DH136", "Danaher Corporation (NYSE: DHR), a global science and technology innovator, "
                         "announced today that it has entered into a definitive agreement to acquire Masimo Corporation (NASDAQ: MASI) a "
                         "leading specialty diagnostics provider of pulse oximetry and other patient monitoring solutions, primarily in acute "
                         "care settings.") + "' (pending: text until its completion, which the Q2 2026 release states ('"
                         + need("DH139", "earlier-than-anticipated completion of Masimo acquisition") + "'), then in the figures as "
                         "published; the accretion estimates are adjusted EPS, no field)"),
        "statlab_2226": ("the Q2 2026 release: the pending StatLab acquisition ('" + need("DH139", "Earlier this month, Leica Biosystems, our anatomic "
                    "pathology business, announced their intention to acquire StatLab") + "'), text only"),
        "adj_margin_2226": ("from the Q4 2025 release the forecast tables give an adjusted operating profit margin (the next quarter's, "
                       "amortization out): display only, no guided margin step"),
    }

    # ── assemble, asserting every earlier fact is unchanged ──
    for kk, s in sources.items():
        assert START <= s["published"] <= CUT, kk
    f["sources"].update(sources)
    f["history_vintages"] += vintages
    f["prints"] += prints
    f["distributions"] = old["distributions"] + [dist]
    f["rev_guides"] = old["rev_guides"] + RG
    f["q_rev_guides"] = old["q_rev_guides"] + QG
    f["adj_only_guides"] = AG
    f["one_off_tests"] += one_off
    f["text_only"].update(text_only)
    f["no_guide_2226"] = {"note": ("from 2022-01-01 no filing states a GAAP EPS range (the 2020 withdrawal was never followed by one); from "
                                   "the Q1 2025 release the releases state the year's adjusted EPS range only (adj_only_guides, shown "
                                   "only); core revenue growth guides in numbers as encoded (rev_guides, q_rev_guides), words otherwise; "
                                   "no filing guides a GAAP margin")}
    f["_doc"] = old["_doc"].replace("gen_dhr_1417.py (2014-2017) and gen_dhr_1821.py (2018-2021) from the filings",
                                    "gen_dhr_1417.py (2014-2017), gen_dhr_1821.py (2018-2021) and gen_dhr_2226.py (2022-2026) from the filings")
    assert f["_doc"] != old["_doc"]
    for kk in old:
        if kk == "_doc":
            continue
        if isinstance(old[kk], list):
            assert f[kk][:len(old[kk])] == old[kk], kk
        elif isinstance(old[kk], dict):
            assert all(f[kk][x] == y for x, y in old[kk].items()), kk
        else:
            assert f[kk] == old[kk], kk
    out = a.out or OUT
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(f, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(D, "checklist_dhr_2226.json"), "w", encoding="utf-8") as fh:
        cl = {}
        for c in CHECK:
            cl.setdefault(os.path.join(D, c["file"]), []).append(c["text"])
        json.dump(cl, fh, ensure_ascii=False, indent=1)
    print(f"{out}: +{len(sources)} sources, +{len(vintages)} vintages, +{len(prints)} prints, +{len(AG)} adjusted-only EPS ranges, "
          f"+{len(RG)} revenue guides, +{len(QG)} quarter guides; {len(CHECK)} quotations")
    for v in vintages:
        print(f"  vintage {v['published']}: EPS {v['eps_normalized']}")
    for p in prints:
        print(f"  {p['quarter']} {p['published']}: sales {p['sales_pct']:+.1f}% core {p['organic_pct']:+g} eps {p['eps_q']} ({p['eps_pct']:+.1f}%) "
              f"opm {p['opm_bp']:+.0f}bp nm {p['nm_bp']:+.0f}bp")
    for t in one_off:
        print(f"  one-off {t['fy']}: {t['verdict']}")


if __name__ == "__main__":
    main()
