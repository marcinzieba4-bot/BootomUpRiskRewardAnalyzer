#!/usr/bin/env python3
"""Extend retro/facts/STT.json to 2022-2026 from State Street Corporation's own filings (edgar.py's converted rows).

gen_stt_2018.py runs first (and the three earlier generators inside it), into a temporary file: every fact of 2008-2021 is asserted unchanged, and
their readers are used here. Every raw figure is read from its own row by label (the row is kept), every rate is computed, every quoted sentence is
asserted present in its own filing, and a verbatim checklist of this range's strings is written. Only filings accepted on or before 2026-12-18 are
read. Run (after the downloads of the four earlier generators):

    edgar.py fetch 93751 <dir>/stt --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/stt/gen_stt_2022.py --filings <dir> [--out retro/facts/STT.json] [--checklist <dir>/checklist_stt_2022.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_stt_2022.json
"""
import argparse
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder holding stt/ as edgar.py wrote it; keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/STT.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_stt_2022.json)")
H = _ap.parse_args()
OUT = H.out or os.path.join(REPO, "retro", "facts", "STT.json")

# ── 2008-2021, by their own generators ───────────────────────────────────────────
tmp = tempfile.mkdtemp()
base_path = os.path.join(HERE, "gen_stt_2018.py")
G3 = {"__name__": "gen_stt_2018", "__file__": base_path}
sys.argv = [base_path, "--filings", H.filings, "--out", os.path.join(tmp, "STT.json"), "--checklist", os.path.join(tmp, "c.json")]
_real, sys.stdout = sys.stdout, open(os.devnull, "w")
exec(compile(open(base_path, encoding="utf-8").read(), base_path, "exec"), G3)
sys.stdout = _real
base = json.load(open(os.path.join(tmp, "STT.json"), encoding="utf-8"))
G2, G0 = G3["G2"], G3["G0"]
G0["CUT"] = "2026-12-18"
G0["CHECK"].clear()
lines, numbers, quote, first, doc, source, derived = (G0[k] for k in ("lines", "numbers", "quote", "first", "doc", "source", "derived"))
SRC, S, CHECK, TAB, ROWS, PUB, r1, r2, pct = (G0[k] for k in ("SRC", "S", "CHECK", "TAB", "ROWS", "PUB", "r1", "r2", "pct"))
find, make, company_eps, SSC = G2["find"], G3["make"], G3["company_eps"], G3["SSC"]

# ── filings ─────────────────────────────────────────────────────────────────────
A = lambda n: "0000093751-" + n
B_ = lambda n: "0001193125-" + n
K = {2021: (A("22-000424"), "10-K__"), 2022: (A("23-000489"), "10-K__"), 2023: (A("24-000498"), "10-K__"), 2024: (A("25-000111"), "10-K__"), 2025: (A("26-000124"), "10-K__")}
F = {y: doc(*K[y]) for y in K}
G3["F"].update(F)                                                       # make() reads its quotations there
REL = {"Q4 2021": A("22-000013"), "Q1 2022": A("22-000496"), "Q2 2022": A("22-000578"), "Q3 2022": A("22-000614"), "Q4 2022": A("23-000016"), "Q1 2023": A("23-000550"), "Q2 2023": A("23-000639"),
       "Q3 2023": A("23-000690"), "Q4 2023": A("24-000022"), "Q1 2024": A("24-000584"), "Q2 2024": A("24-000662"), "Q3 2024": A("24-000722"), "Q4 2024": A("25-000004"), "Q1 2025": A("25-000220"),
       "Q2 2025": A("25-000403"), "Q3 2025": A("25-000560"), "Q4 2025": A("26-000008"), "Q1 2026": A("26-000184"), "Q2 2026": A("26-000387"), "Q3 2026": A("26-000592")}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FTAB = {q: doc(a, "EX-99.2__") for q, a in REL.items()}
FDECK = {q: doc(REL[q], "EX-99.3__") for q in REL}
TENQ = {"Q1 2022": A("22-000500"), "Q2 2022": A("22-000582"), "Q3 2022": A("22-000617"), "Q1 2023": A("23-000554"), "Q2 2023": A("23-000642"), "Q3 2023": A("23-000694"), "Q1 2024": A("24-000587"),
        "Q2 2024": A("24-000665"), "Q3 2024": A("24-000909"), "Q1 2025": A("25-000226"), "Q2 2025": A("25-000425"), "Q3 2025": A("25-000575"), "Q1 2026": A("26-000196"), "Q2 2026": A("26-000397"),
        "Q3 2026": A("26-000600")}
FQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
OTH = {"lines22": (A("22-000477"), "EX-99.1__"), "targets22": (A("22-000557"), "EX-99.1__"), "deal sep": (A("22-000604"), "8-K__"), "deal end": (A("22-000645"), "8-K__"),
       "prefi": (B_("24-020921"), "8-K__"), "redeemdf": (A("24-000481"), "8-K__"), "conf24": (A("24-000535"), "EX-99.1__"), "prefj": (B_("24-183784"), "8-K__"), "redeemh": (A("24-000669"), "8-K__"),
       "prefk": (B_("25-021776"), "8-K__"), "prefl": (B_("26-346938"), "8-K__")}
OTH.update({f"10-Q {q}": (TENQ[q], "10-Q__") for q in ("Q2 2022", "Q2 2023", "Q2 2024", "Q2 2025")})
FO = {k: doc(a, p) for k, (a, p) in OTH.items()}

QS = "statement of income, assets under custody, diluted EPS"
WHAT = {"Q4 2021": "; FY2021 actuals at GAAP and excluding notable items; the 2022 outlook", "Q4 2022": "; FY2022 actuals at GAAP and excluding notable items; the 2023 outlook; a share purchase programme",
        "Q3 2023": "; the loss on securities sold", "Q4 2023": "; FY2023 actuals at GAAP and excluding notable items; the 2024 outlook; a share purchase programme", "Q4 2024": "; FY2024 actuals at GAAP and excluding "
        "notable items; the 2025 outlook", "Q4 2025": "; FY2025 actuals at GAAP and excluding notable items; the 2026 outlook", "Q2 2026": "; the dividend of $.92; the 2026 outlook and medium-term targets",
        "Q3 2026": "; the 2026 outlook"}
items = [(REL[q], FREL[q], q, f"{SSC} {q} earnings release (8-K exhibits 99.1 to 99.3)", f"{q} {QS}{WHAT.get(q, '')}") for q in REL]
items += [(K[y][0], F[y], y, f"{SSC} FY{y} 10-K (annual report)", f"the statement of income ({y - 2}-{y}): the FY{y % 100} history vintage; the risk factors, the listing") for y in K]
OT = {"lines22": ("8-K of 2022-03-09 (exhibit 99.1): conference slides with the fee lines of 2020 and 2021 presented again", "servicing fees of 2020, 2021 and their quarters after a change of presentation"),
      "targets22": ("8-K of 2022-06-13 (exhibit 99.1): conference slides", "the medium-term targets"),
      "deal sep": ("8-K (Item 7.01): an update on the servicing business to be bought", "the terms are being changed"), "deal end": ("8-K (Item 8.01): the agreement to buy the servicing business ended", "the end of the agreement"),
      "prefi": ("8-K (Item 8.01): preferred stock sold", "1,500,000 depositary shares at $1,000"), "redeemdf": ("8-K (Item 8.01): preferred stock to be redeemed", "Series D and Series F"),
      "conf24": ("8-K of 2024-02-27 (exhibit 99.1): conference slides", "the 2024 outlook again"), "prefj": ("8-K (Item 8.01): preferred stock sold", "850,000 depositary shares at $1,000"),
      "redeemh": ("8-K (Item 8.01): preferred stock to be redeemed", "Series H"), "prefk": ("8-K (Item 8.01): preferred stock sold", "750,000 depositary shares at $1,000"),
      "prefl": ("8-K (Item 8.01): preferred stock sold", "500,000 depositary shares at $1,000")}
OT.update({f"10-Q {q}": (f"{q} 10-Q", f"the dividend of ${x} declared") for q, x in (("Q2 2022", ".63"), ("Q2 2023", ".69"), ("Q2 2024", ".76"), ("Q2 2025", ".84"))})
items += [(OTH[k][0], FO[k], k, f"{SSC} {t}", s_) for k, (t, s_) in OT.items()]
items.sort(key=lambda x: (G0["FILINGS"][x[0]][1][1], str(x[2])))
n0 = len(base["sources"])
for i, (acc, path, key, title, sup) in enumerate(items, start=n0 + 1):
    S[key] = source(i, acc, path, title, sup)
    if key in K:
        PUB[key] = SRC[S[key]]["published"]
NEW = [f"STT{i}" for i in range(n0 + 1, n0 + 1 + len(items))]
assert [SRC[x]["published"] for x in NEW] == sorted(SRC[x]["published"] for x in NEW) and "2021-12-31" < SRC[NEW[0]]["published"] and SRC[NEW[-1]]["published"] <= "2026-12-18"
pub = lambda key: SRC[S[key]]["published"]

# ── history vintages: the 10-Ks' statements of income, three years (Item 6's five years are gone from the FY2021 10-K on) ─────────────────────
for y, f in F.items():
    ys = [y, y - 1, y - 2]
    assert not any(re.match(r"Total revenue(\(\d\))* \|", x) and len(numbers(x.split("|", 1)[1])) >= 5 and "%" not in x and re.search(rf"\| {y - 3} \| {y - 4}", " ".join(lines(f)[i - 12:i]))
                   for i, x in enumerate(lines(f)[:3000])), y
    ov = [i for i, x in enumerate(lines(f)) if re.match(r"Total revenue(\(\d\))* \|", x) and any(re.match(r"Income tax expense", z) for z in lines(f)[i:i + 18])][0]
    fee = [i for i in range(ov, len(lines(f))) if re.match(r"Servicing fees(\(\d\))* \|", lines(f)[i])][0]
    for m, lab in G2["LAB"].items():
        a, b = (fee, fee + 20) if m in ("fees", "mgmt", "trading", "finance", "nii") else (ov, ov + 45)
        r_, v_ = find(f, lab, a, b, 3)
        TAB[m][y], ROWS[m][y] = dict(zip(ys, v_)), [r_]
    j = [i for i in range(ov, ov + 45) if lines(f)[i].startswith("Average common shares outstanding")][0]
    r_, v_ = find(f, "Diluted", j, j + 4, 3)
    TAB["shares"][y], ROWS["shares"][y] = {z: x / 1000 for z, x in zip(ys, v_)}, [r_]
    r_, v_ = find(f, "Provision for credit losses", ov, ov + 6, 3)
    for z, p_ in zip(ys, v_):
        assert abs(TAB["revenue"][y][z] - TAB["expense"][y][z] - p_ - TAB["pretax"][y][z]) <= 1, (y, z)
    text = " ".join(lines(f))
    assert not re.search(r"(?<!counter)(?<!counter-)(?<!counter- )cyclical", text, re.I), y                           # no 10-K of the range uses the word
    assert not re.search(r"\$ ?(6\.70|7\.44|7\.41|7\.66|8\.67|10\.30)\b(?! (b|m)illion)", text), (y, "an EPS without one-offs")
    for m in ("revenue", "eps", "pretax", "shares"):                      # no 10-K revises an earlier year of the measures the rules use
        assert all(TAB[m][y][z] == TAB[m][y - 1][z] for z in TAB[m][y] if z in TAB[m][y - 1]), (y, m)
assert [TAB["eps"][y][y] for y in F] == [7.19, 7.19, 5.58, 8.21, 9.40]

REP = {2021: "we provide a broad range of financial products and services to institutional investors worldwide", 2022: "We provide a broad range of financial products and services to institutional investors worldwide",
       2023: "We provide a broad range of financial products and services to institutional investors worldwide", 2024: "We provide a broad range of financial products and services to institutional investors globally"}
LEAD = {y: f"{REP[y]}, with ${a} trillion of AUC/A and ${b} trillion of AUM as of December 31, {y}." for y, a, b in ((2021, "43.68", "4.14"), (2022, "36.74", "3.48"), (2023, "41.81", "4.13"), (2024, "46.56", "4.72"))}
LEAD[2025] = "providing a broad range of financial products and services to institutional investors globally. As of December 31, 2025, we reported $53.80 trillion in AUC/A and $5.67 trillion in AUM."
FEE = ("A 10% increase or decrease in worldwide equity valuations, on a weighted average basis, over the relevant periods for which our management fees are calculated, would result in a corresponding change in "
       "our total management fee revenues, on average and over multiple quarters, of approximately 5%")
CMP = "We operate in a highly competitive environment in all areas of our business globally."
LST = "Our common stock is listed on the New York Stock Exchange under the ticker symbol STT."
for y, f in F.items():
    for x in (LEAD[y], FEE, CMP, LST):
        quote(f, x)
    G0["LEAD"][y], G0["FEE"][y], G3["CMP"][y] = "... " + LEAD[y], FEE + " ...", CMP

# the live themes, each read on the 10-K in force (the USB encoding, 'theme_text')
for y in F:
    assert bool(re.search(r"\bcloud\b", " ".join(lines(F[y])), re.I)) == (y == 2025), y
    G3["CLOUD_NOTE"][y] = f"the FY{y} 10-K does not name the cloud"
G3["CLOUD_NOTE"][2025] = f"the FY2025 10-K names the cloud only among the vendors it relies on ('{quote(F[2025], 'Some of the vendors on which we rely, including cloud service providers, are large')}')"
W1 = "Climate change may increase the frequency and severity of major weather events"
WEATHER = {2021: W1 + " and could adversely affect our business operations and resiliency", 2025: W1 + ", and measures to transition to a low carbon economy may drive regulatory and business model change"}
WEATHER.update({y: W1 + " and the ongoing transition to a low carbon economy may drive regulatory and business model change" for y in (2022, 2023, 2024)})
BLK = "financial institutions are investing significantly in evaluating new technologies, such as distributed ledger technology "
CHAIN = {y: BLK + "(“Blockchain\"), and developing potentially industry-changing products, services and standards." for y in (2021, 2022)}
CHAIN.update({y: BLK + "(e.g., blockchain and artificial intelligence), and developing potentially industry-changing products, services and standards." for y in (2023, 2024)})
CHAIN[2025] = ("the adoption and implementation of evolving and emerging technologies, such as artificial intelligence and distributed ledger technology, and related regulatory frameworks, have the potential to disrupt "
               "materially the activities of the financial services industry, the operation of financial markets, processes, infrastructure and service providers, including State Street")
OWN = "We also use artificial intelligence and machine learning models to automate or enhance certain business processes."
COAL = "in the form of higher electricity costs"
for y, f in F.items():
    text = " ".join(lines(f))
    assert not re.search(r"e-commerce|electronic commerce|online retail|retailer|television|\bstreaming|cord-cutting|decarbon|greenhouse|fossil|electric vehicle|GLP-1|obesity|weight.loss|semaglutide", text, re.I), y
    assert not re.search(r"generative|ChatGPT", text, re.I) or y >= 2024, y
    assert bool(re.search(r"coal\b", text, re.I)) == (y >= 2024), y
    for x in (WEATHER[y], CHAIN[y]):
        quote(f, x)
    coal = f"; the coal industry stands there only as the subject of an antitrust suit against asset managers, the company among them ('{quote(f, COAL)}')" if y >= 2024 else ""
    t = {"ECOMMERCE": f"the FY{y} 10-K names no electronic commerce, and no retailer among the company's risks: its business serves institutional investors",
         "STREAMING": f"the FY{y} 10-K names neither streaming nor television",
         "ENERGY_TRANSITION": f"the FY{y} 10-K names climate change as weather and rules that could reach the company and its clients ('{WEATHER[y]}'), not as a risk to energy reserves{coal}",
         "EV": f"the FY{y} 10-K names no electric vehicle"}
    t["GENAI"] = "the scope names no custodian; " + (
        f"the FY{y} 10-K names artificial intelligence only as models the company runs itself ('{quote(f, OWN)}')" if y <= 2022 else
        f"the FY{y} 10-K names artificial intelligence beside blockchain among new technologies other institutions invest in and in products of its own, and says of no service that it is being replaced" if y <= 2024 else
        "the FY2025 10-K says for the first time that artificial intelligence has 'the potential to disrupt materially' its industry, 'including State Street', and says of no service that it is being replaced")
    if y >= 2022:
        t["GLP1"] = f"the FY{y} 10-K names no such drug and no client industry that depends on one"
    G3["THEMES"][y], G3["CHAIN"][y] = t, CHAIN[y]
quote(F[2025], "have the potential to disrupt materially")

N17, N18, N19, N20 = (G3[k] for k in ("N17", "N18", "N19", "N20"))
N21 = "acquisition, restructuring and legal costs, an amendment that brought deferred pay forward, gains on a business and on securities sold and the cost of redeeming preferred stock"
N22 = "repositioning and acquisition costs and a legal recovery"
N23 = "the FDIC's special assessment, repositioning costs and a loss on securities sold to reposition the portfolio"
N24 = "the FDIC's special assessment, deferred pay brought forward, a loss on securities sold to reposition the portfolio, a gain on an equity investment and a legal recovery"
N25 = "repositioning and client rescoping costs, legal costs and a release of the FDIC's special assessment"
OLD_ = {2017: (6.26, "Q4 2018", N17), 2018: (7.21, "Q4 2019", N18), 2019: (6.17, "Q4 2020", N19)}
OWNF = {2020: (6.70, N20), 2021: (7.44, N21), 2022: (7.41, N22), 2023: (7.66, N23), 2024: (8.67, N24), 2025: (10.30, N25)}
for y in F:                                                              # each year from the latest release that prints it (each Q4 release prints its year and the one before)
    G3["KNOWN"][y] = {**OLD_, **{z: (e_, f"Q4 {min(z + 1, y)}", w) for z, (e_, w) in OWNF.items() if z <= y}}


def vint(y, recast=False):
    v = make(y, recast)
    v["normalization"] = v["normalization"].replace("; FY16-FY16 are GAAP, because the operating basis of those years also left out", "; FY16 is GAAP, because the operating basis of that year also left out")
    return v


V = [vint(2021)]
# the slides of 2022-03-09 present the fee lines of 2020 and 2021 again: servicing fees move, no total does
f = FO["lines22"]
LQ = quote(f, "Effective 1Q22, State Street will reclassify certain fee revenue in its Consolidated Statement of Operations")
LROW = quote(f, "Servicing fees 1,283 1,270 1,298 1,306 1,369 1,394 1,391 1,377 5.4 (1.0) 5,157 5,531 7.3")
LV = [float(x.replace(",", "")) for x in re.findall(r"\d,\d{3}", LROW)]
assert "2020 2021 Fee revenue" in " ".join(lines(f)) and len(LV) == 10
for x in ("Management fees 464 444 479 493 493 504 526 530 7.5 0.8 1,880 2,053 9.2", "Total revenue 3,065 2,937 2,784 2,917 2,950 3,034 2,990 3,053 4.7 2.1 11,703 12,027 2.8",
          "Total expenses 2,255 2,082 2,103 2,276 2,332 2,111 2,116 2,330 2.4 10.1 8,716 8,889 2.0"):
    quote(f, x)
keep = dict(TAB["fees"][2021]), list(ROWS["fees"][2021]), S[2021], PUB[2021]
TAB["fees"][2021], ROWS["fees"][2021], S[2021], PUB[2021] = {2021: LV[9], 2020: LV[8]}, [LROW], S["lines22"], pub("lines22")
v = vint(2021)
v["sources"] = [S["lines22"], keep[2]] + [x for x in v["sources"] if x not in (S["lines22"], keep[2])]
v["notices_from"] = keep[3]                                              # the 10-K's notices stay in scope: this is no new annual report
v["recast_note"] = f"the fee lines of 2020 and 2021 as the slides of 2022-03-09 present them again: '{LQ}'"
for m in ("eps", "revenue", "shares"):                                   # only the servicing fees line moves
    src_ = {"eps": "eps_sources", "revenue": "revenue_sources", "shares": "shares_sources"}[m]
    v[src_] = {z: keep[2] if s == S["lines22"] else s for z, s in v[src_].items()}
V.append(v)
TAB["fees"][2021], ROWS["fees"][2021], S[2021], PUB[2021] = keep
assert {k: V[0][k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "tax_rate")} == {k: V[1][k] for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "tax_rate")}
V += [vint(y) for y in (2022, 2023, 2024, 2025)]
# the Q1 2026 release moves $170 million of 2025 from the exchange trading line to management fees, but prints no 2024 beside it: the FY2025 10-K's lines, two years on one basis, stand
quote(FDECK["Q1 2026"], "Impact of reclassifications")
YV = [2021, 2021, 2022, 2023, 2024, 2025]
assert [v["eps_normalized"][str(y)] for y, v in zip(YV, V)] == [7.44, 7.44, 7.41, 7.66, 8.67, 10.30]
assert all(len(v["eps_normalized"]) == 10 for v in V) and all(TAB["fees"][y][y - 1] == TAB["fees"][y - 1][y - 1] for y in (2023, 2024, 2025)) and TAB["fees"][2022][2021] == LV[9]

# ── prints ──────────────────────────────────────────────────────────────────────
Q_END, PE, MON, back, split = G0["Q_END"], G0["PE"], G2["MON"], G2["back"], G2["split"]
TL = {**G3["TL18"], "eps": r"Diluted earnings( per common share)?", "shares": r"(Average diluted common shares outstanding \(in thousands\)|Diluted)"}


def tables(f):
    G2["TLAB"].clear()
    G2["TLAB"].update(TL)
    d, rows, fy = G2["tables"](f)
    d["aum"] = {k: x / 1000 for k, x in d["aum"].items()}
    return d, rows, fy


REPO_ = "Net repositioning charges of $203 million"
NOTES = {
    "Q4 2021": ("as published, deferred pay brought forward and a gain on securities sold in", ["Deferred compensation expense acceleration of $147 million is associated with an amendment of certain outstanding deferred "
                "cash incentive compensation awards", "Gain on sale of $58 million reflects a one-time sale of Libor and Euribor based securities previously classified as held-to-maturity"]),
    "Q1 2022": ("as published; the year-ago figures are the release's own, after its change of presentation", ["Fee revenue increased 4%, primarily reflecting solid growth in Management fees, Front office software and data, and "
                "FX trading services"]),
    "Q2 2022": ("as published; the year-ago quarter's revenue held a gain on a business sold", ["Investment Servicing AUC/A as of quarter-end decreased (10)% to $38.2 trillion, primarily driven by lower equity and fixed "
                "income market levels, partially offset by net new business and client flows"]),
    "Q3 2022": ("as published", ["Investment Servicing AUC/A as of quarter-end decreased 18% to $35.7 trillion, primarily driven by lower market levels, a previously disclosed client transition and the impact of currency "
                "translation, partially offset by new business installations"]),
    "Q4 2022": ("as published, repositioning and acquisition costs in", ["Repositioning charges of $70 million in 4Q22 related to streamlining the Investment Services organization and real estate footprint optimization"]),
    "Q1 2023": ("as published, a provision tied to support for another bank in", ["an episodic provision of $29 million associated with industry support for a U.S. financial institution"]),
    "Q2 2023": ("as published; a change in accounting for tax credit investments lifts revenue and tax alike", ["The impact of adoption results in an increase in Other fee revenue, an increase in Tax expense and was not material "
                "to net income."]),
    "Q3 2023": ("as published, the loss on securities sold in", ["Loss on sale of $294 million, or $0.68 per share after tax, included in 3Q23 Other income, related to the investment portfolio repositioning, which will benefit "
                "NII in future periods"]),
    "Q4 2023": ("as published, the special assessment and repositioning costs in", ["FDIC special assessment of $387 million, reflected in Other expenses", REPO_]),
    "Q1 2024": ("as published, a further special assessment in", ["a $130 million notable item representing the increased FDIC special assessment"]),
    "Q2 2024": ("as published", ["Total revenue increased 3%, reflecting both higher Net interest income (NII) and Fee revenue"]),
    "Q3 2024": ("as published; the year-ago quarter's revenue held the loss on securities sold, and this one's a gain and a further loss", ["Total revenue increased 21%, primarily driven by the impact of a notable item in the "
                "prior year period.", "primarily driven by the gain on sale of an equity investment"]),
    "Q4 2024": ("as published, deferred pay brought forward in; the year-ago quarter's expenses held the special assessment", ["Deferred compensation expense acceleration of $79 million in 4Q24 related to prior period incentive "
                "compensation awards to align State Street's deferred pay mix with peers"]),
    "Q1 2025": ("as published; the year-ago quarter's expenses held a further special assessment", ["Total expenses decreased 3%, reflecting the absence of a prior-year notable item."]),
    "Q2 2025": ("as published, repositioning and client rescoping costs in", ["Repositioning charge of $100 million related to Compensation and employee benefits primarily from workforce rationalization"]),
    "Q3 2025": ("as published; the year-ago quarter held a gain on an equity investment and a loss on securities sold", ["Total revenue increased 9%, driven by higher Fee revenue"]),
    "Q4 2025": ("as published, repositioning and legal costs and a release of the special assessment in", ["Repositioning charges (net) of $226 million in 4Q25 represents a $111 million charge reflected in Compensation and "
                "employee benefits primarily from workforce rationalization", "FDIC special assessment release of $60 million, partially offset by $40 million in Legal and related costs"]),
    "Q1 2026": ("as published, repositioning and client rescoping costs in; the year-ago management fees are the release's own, after a change of presentation", [
                "In the first quarter of 2026, revenue related to distribution and marketing activities was reclassified from Foreign exchange trading services to Management fees.",
                "Repositioning charges of $89 million in 1Q26", "Client rescoping of $41 million reflected in Information systems and communications"]),
    "Q2 2026": ("as published; the year-ago quarter's expenses held a repositioning charge", ["Total expenses increased 5%, reflecting higher revenue-related costs and continued strategic investments, partially offset by the "
                "absence of prior-year notable items."]),
    "Q3 2026": ("as published", ["Total revenue increased 13%, driven by higher Fee revenue and Net Interest Income (NII)"]),
}


def full_year(q, rows, fy, f, src, what):
    y = int(q[3:])
    got = {m: v[:2][::-1] for m, v in fy.items()}
    (rev1, rev0), pt, tax = got["revenue"], got["pretax"][0], got["tax"][0]
    lab, g_, m_ = f"FY{y % 100:02d}", got["eps"][0], r2(got["pretax"][0] / got["revenue"][0] * 100)
    r_, e_, e0 = company_eps(f, y)
    mnote = f"{lab} income before income taxes ${pt:,.0f}M / revenue ${rev1:,.0f}M ({src})"
    a = dict(fy=y, fy_label=lab, eps_normalized=e_, eps_gaap=g_, revenue_usd_b=round(rev1 / 1000, 3), diluted_shares_m=round(got["shares"][0] / 1000, 3),
             normalization_note=f"{lab} ${e_:.2f} as the company prints it excluding notable items: {what} (GAAP ${g_:.2f}; {src})", op_margin=m_, op_margin_note=mnote, pretax_margin=m_, pretax_margin_note=mnote,
             sales_growth=r1(pct(rev0, rev1)), tax_rate=round(tax / pt, 4), tax_note=f"{lab} income taxes ${tax:,.0f}M on pre-tax ${pt:,.0f}M",
             rows=[rows[k] for k in ("revenue", "expense", "pretax", "tax", "shares", "eps")] + [r_])
    assert e0 == OWNF[y - 1][0], (q, e0)                                 # no release revises the year before
    return a


ALLT, prints, EXN = {}, [], {}
for q in REL:
    f, t, qn, fy_ = FREL[q], FTAB[q], int(q[1]), int(q[3:])
    d, rows, fyv = tables(t)
    cu, rows["custody"] = G3["custody"](t, list(d["revenue"]), q)
    ALLT[q] = d, cu, rows
    raw = G2["raw_of"](d, cu, q)
    ve = d["eps"][q], d["eps"][back(q, 4)]
    if q in FQ:                                                          # the 10-Q's own statement of income matches the release: no quarter is restated by it
        g = FQ[q]
        for lab, want in (("Servicing fees", [raw["fees_m"], raw["fees_m_prior"]]), ("Total revenue", [raw["revenue_m"], raw["revenue_m_prior"]]),
                          ("Total expenses", [raw["expense_m"], raw["expense_m_prior"]]), ("Diluted", list(ve))):
            assert any(re.match(lab + r"(\(\d\))*( \||$)", x) and "|" in x and numbers(x.split("|", 1)[1])[:2] == want for x in lines(g)), (q, lab, want)
    p_ = pub(q)
    quote(f, f"{MON[qn]} {int(p_[8:])}, {p_[:4]}")
    issued = f"{MON[qn][:3]} {int(p_[8:])}"
    assert "before the open" in SRC[S[q]]["filed"], q
    for x in rows.values():
        CHECK.setdefault(t, []).append(x)
    p = dict(quarter=q, fy=fy_, q=qn, published=p_, source=S[q], raw=raw, **derived(raw), eps_q=ve[0], eps_q_prior=ve[1], diluted_shares_m=round(d["shares"][q] / 1000, 3), rows=rows,
             release=issued, period_end=f"{fy_}-{PE[qn]}", release_time=f"dated {issued}, {fy_ + (1 if qn == 4 else 0)}; filed with the 8-K {SRC[S[q]]['filed']}")
    p.update(G0["notes"](p))
    p["next_print"] = f"Q{qn % 4 + 1} {fy_ + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})"
    note, qs = NOTES[q]
    for x in qs:
        quote(f, x)
    p["note"] = note + " (" + " ".join(f"'{x}'" for x in qs) + ")"
    r_ = [x for x in lines(t) if x.startswith("Diluted earnings per share, excluding notable items |")]
    assert len(r_) == 1, (q, r_)
    EXN[q] = [G2["value"](c) for c in split(r_[0])][list(d["revenue"]).index(q)]
    CHECK.setdefault(t, []).append(r_[0])
    if EXN[q] != ve[0]:
        p["note"] += f"; the company's EPS excluding notable items is ${EXN[q]:.2f}"
    if qn == 4:
        a = p["fy_actual"] = full_year(q, rows, fyv, t, f"{q} release", OWNF[fy_][1])
        v = V[{2021: 0, 2022: 2, 2023: 3, 2024: 4, 2025: 5}[fy_]]          # the 10-K that follows confirms the figures
        assert (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"], a["pretax_margin"], a["tax_rate"]) == (
            v["eps_normalized"][str(fy_)], v["revenue_usd_b"][str(fy_)], v["diluted_shares_m"][str(fy_)], v["prev_fy_pretax_margin"], v["tax_rate"]), q
    if q == "Q4 2021":                                                   # the slides of 2022-03-09 present its servicing fees again
        raw2 = dict(raw, fees_m=LV[7], fees_m_prior=LV[3])
        rs = dict(published=pub("lines22"), source=S["lines22"], raw=raw2, **derived(raw2), rows=dict(fees=LROW))
        rs.update({k: x for k, x in G0["notes"]({**p, **rs}).items() if k == "custody_note"})
        rs["note"] = p["note"] + f"; servicing fees as the slides of 2022-03-09 present them again ('{LQ}')"
        p["restated"] = [rs]
    prints.append(p)
assert [EXN[f"Q4 {y}"] for y in range(2021, 2026)] == [2.00, 2.07, 2.04, 2.60, 2.97]
SEEN = {}
for q, (d, cu, _) in ALLT.items():
    for m, tab in (("revenue", d["revenue"]), ("expense", d["expense"]), ("pretax", d["pretax"]), ("fees", d["fees"]), ("mgmt", d["mgmt"]), ("eps", d["eps"]), ("custody", cu), ("aum", d["aum"])):
        for z, x in tab.items():
            if (m, z) in SEEN and SEEN[m, z][-1][1] != x:
                SEEN[m, z].append((q, x))
            SEEN.setdefault((m, z), [(q, x)])
REVISIONS = {k: v for k, v in SEEN.items() if len(v) > 1}
assert not any(k[0] in ("revenue", "expense", "pretax", "eps") for k in REVISIONS), REVISIONS       # no release revises a quarter's totals

# ── outlooks: no goal for total revenue or EPS of the current year in any filing ─────────────────────────────────────────────
G = []


def guide(key, fy, text, quotes, f, **kw):
    for x in quotes:
        quote(f, x)
    G.append(dict(published=pub(key), source=S[key], fy=fy, text=text, quotes=quotes, **kw))


COMP = "components of revenue, no goal for the total, so no guide is derived"
LT = "goals for later years, no goal for the current one"
guide("Q4 2021", 2022, f"fee revenue 'Up 3-4%; includes currency translation headwind of ~1%' and net interest income 'Up 10-12%, with 3 U.S. rate hikes in 2022': {COMP} (slides of the Q4 2021 release)",
      ["Up 3-4%; includes currency translation headwind of ~1%", "Up 10-12%, with 3 U.S. rate hikes in 2022"], FDECK["Q4 2021"], components=True)
T22 = "State Street medium-term financial targetsA Revenue growth 4-5%, Pre-tax margin 31%, EPS growth 10-15%, ROE 12-15%"
guide("targets22", 2022, f"medium-term targets of revenue growth of 4-5% and EPS growth of 10-15% a year ('{T22}'): {LT} (conference slides)", [T22], FO["targets22"])
guide("Q4 2022", 2023, f"fee revenue 'Flat to up 1% YoY' and net interest income up '~20% YoY': {COMP} (slides of the Q4 2022 release)", ["Flat to up 1% YoY", "~20% YoY"], FDECK["Q4 2022"], components=True)
guide("Q4 2023", 2024, f"fee revenue up '~3-4% YoY' and net interest income '~(10)% YoY': {COMP} (slides of the Q4 2023 release)", ["~3-4% YoY; positive fee operating leverage", "~(10)% YoY"], FDECK["Q4 2023"], components=True)
guide("conf24", 2024, f"'Deliver full-year fee revenue growth of ~3-4%': {COMP} (conference slides)", ["Deliver full-year fee revenue growth of ~3-4%"], FO["conf24"], components=True)
guide("Q4 2024", 2025, f"fee revenue 'Up ~3-5% YoY' and 'NII roughly flat YoY (+/- low-single-digits % YoY)': {COMP} (slides of the Q4 2024 release)", ["Up ~3-5% YoY", "NII roughly flat YoY (+/- low-single-digits % YoY)"],
      FDECK["Q4 2024"], components=True)
guide("Q4 2025", 2026, f"fee revenue 'Up ~4 – 6% YoY' and net interest income 'Up low-single-digits % YoY': {COMP} (slides of the Q4 2025 release)", ["Up ~4 – 6% YoY", "Up low-single-digits % YoY"], FDECK["Q4 2025"],
      components=True)
T26 = "Medium-term refers to a 3-to-5-year time horizon"
guide("Q2 2026", 2026, f"fee revenue 'Up ~12 – 13% YoY' and net interest income 'Up ~14 – 15% YoY': {COMP}; and medium-term targets for the pre-tax margin (35%) and the return on tangible equity ('{T26}'): {LT} "
      "(slides of the Q2 2026 release)", ["Up ~12 – 13% YoY", "Up ~14 – 15% YoY", T26, "35% Pre-Tax Margin"], FDECK["Q2 2026"], components=True)
guide("Q3 2026", 2026, f"fee revenue 'Up ~13 – 14% YoY' and net interest income 'Up ~15 – 16% YoY': {COMP} (slides of the Q3 2026 release)", ["Up ~13 – 14% YoY", "Up ~15 – 16% YoY"], FDECK["Q3 2026"], components=True)
assert [g["published"] for g in G] == sorted(g["published"] for g in G)
for q in REL:                                                            # no release or deck gives a figure for the current year's total revenue or EPS
    for f in (FREL[q], FDECK[q]):
        for x in re.findall(r"[^.•]{0,80}(?:expect|outlook|guidance|target)[^.•]{0,60}(?:total revenue|EPS|earnings per share)[^.•]{0,80}", " ".join(lines(f)), re.I):
            if re.search(r"\d ?%|\$\d", x) and not re.search(r"medium|three-year|accretion|EPS accretive", x, re.I):
                print("look at:", q, x[:220])

# ── dividends, tier 1 ratios, capital actions, notices (text) ─────────────────────────────────────
RATE = {}
for y, a, b in ((2022, .57, .63), (2023, .63, .69), (2024, .69, .76), (2025, .76, .84), (2026, .84, .92)):
    RATE.update({f"Q1 {y}": a, f"Q2 {y}": a, f"Q3 {y}": b, f"Q4 {y}": b})
RATE["Q4 2021"] = .57
for q in REL:
    assert ALLT[q][0]["dividend"][q] == RATE[q], (q, ALLT[q][0]["dividend"])
div = lambda k, x, how, **kw: dict(published=pub(k), quarterly=x, source=S[k], note=f"${x:.2f} a quarter ({how})", **kw)
DQ = {"Q2 2022": "In July 2022, we declared third quarter common stock dividends of $0.63 per share", "Q2 2023": "In July 2023, we declared third quarter common stock dividends of $0.69 per share",
      "Q2 2024": "In July 2024, we declared third quarter common stock dividends of $0.76 per share", "Q2 2025": "In July 2025, we declared third quarter common stock dividends of $0.84 per share"}
dividends = [div(f"10-Q {q}", RATE["Q3" + q[2:]], f"{q} 10-Q: '{quote(FO[f'10-Q {q}'], x)}'") for q, x in DQ.items()]
PLAN = {"Q2 2022": (FREL, "subject to approval by the Board of Directors"), "Q2 2023": (FDECK, "Subject to the approval by State Street’s Board of Directors"), "Q2 2024": (FREL, "subject to approval by the Board of Directors"),
        "Q2 2025": (FREL, "subject to approval by the Board of Directors")}
for q, (w, x) in PLAN.items():                                           # each July release names the new rate as a plan: not yet declared
    quote(w[q], x)
D92 = quote(FDECK["Q2 2026"], "Announced intention to increase quarterly common stock dividend by 10% to $0.92 per share in 3Q26 (subsequently declared on July 14, 2026)")
dividends.append(div("Q2 2026", .92, f"slides of the Q2 2026 release: '{D92}'"))
tier1 = []
for q in REL:
    d, _, rows = ALLT[q]
    tier1.append(dict(published=pub(q), source=S[q], ratio=d["tier1"][q], as_of=f"{Q_END[int(q[1])]} {PE[int(q[1])][3:]}, {q[3:]}", row=rows["tier1"]))
for y, f in F.items():                                                   # the lower of the two approaches, as the releases print it
    r_ = [x for x in lines(f) if re.match(r"Tier 1 capital \| [\d.]+ \| [\d.]+ \|", x)][0]
    CHECK.setdefault(f, []).append(r_)
    v_ = [float(c.strip("% ")) for c in r_.split("|")[1:]]
    tier1.append(dict(published=PUB[y], source=S[y], ratio=min(v_[2:4]), as_of=f"December 31, {y}", row=r_))
    assert min(v_[2:4]) == ALLT[f"Q4 {y}"][0]["tier1"][f"Q4 {y}"] or y == 2021, (y, v_)
tier1.sort(key=lambda x: x["published"])

SOLD = "issued and sold {} depositary shares"
CQ = {"Q4 2021": ["In 4Q21, State Street returned a total of $209 million of capital to shareholders in the form of common stock dividends paid"],
      "Q2 2022": ["its intention to resume its common share repurchase program in 4Q22"], "Q3 2022": ["INTEND TO REPURCHASE APPROXIMATELY $1 BILLION OF COMMON STOCK IN FOURTH QUARTER 2022"],
      "Q4 2022": ["New authorization to repurchase up to $4.5 billion of common stock during 2023"], "Q4 2023": ["Announced new common share repurchase authorization of up to $5 billion, with no set expiration date"],
      "prefi": [SOLD.format("1,500,000")], "redeemdf": ["all 7,500 of its outstanding shares of non-cumulative perpetual preferred stock, Series D", "all 2,500 of its remaining outstanding shares of non-cumulative perpetual "
                                                        "preferred stock, Series F"],
      "Q2 2024": ["In 2Q24, State Street returned a total of $407 million of capital to shareholders, consisting of $200 million of common share repurchases"], "prefj": [SOLD.format("850,000")],
      "redeemh": ["it will redeem all 5,000 of its outstanding shares of non-cumulative perpetual preferred stock, Series H"], "Q3 2024": ["consisting of $450 million of share repurchases"],
      "prefk": [SOLD.format("750,000")], "Q3 2025": ["In 3Q25, State Street returned a total of $637 million of capital to common shareholders, including $400 million of share repurchases"],
      "Q4 2025": ["In 4Q25, State Street returned a total of $635 million of capital to common shareholders, including $400 million of share repurchases"],
      "Q2 2026": ["In 2Q26, State Street returned a total of $631 million of capital to common shareholders, including $400 million of share repurchases"], "prefl": [SOLD.format("500,000")],
      "Q3 2026": ["In 3Q26, State Street returned a total of $651 million of capital to common shareholders, including $400 million of share repurchases"]}
where = lambda k: f"(FY{k} 10-K)" if k in F else f"({k} release)" if k in FREL else f"(8-K, {pub(k)})"
capital = []
for k, qs in CQ.items():
    for x in qs:
        quote(FO.get(k) or FREL[k], x)
    capital.append(dict(published=pub(k), source=S[k], text=" ".join(f"'{x}'" for x in qs) + " " + where(k)))
capital.sort(key=lambda x: x["published"])
FD = "to implement a special assessment to recover the cost associated with protecting"
DPA = "in May 2021, we entered into a deferred prosecution agreement"
NQ = {2021: ["The consummation of our planned acquisition of the BBH Investor Services business is subject to the receipt of regulatory approvals and the satisfaction of other closing conditions", DPA],
      "deal sep": ["State Street and BBH are working together on a modified structure, terms and valuation of State Street’s proposed acquisition of BBH’s Investor Services business"],
      "deal end": ["it has mutually agreed with Brown Brothers Harriman & Co. (BBH) to terminate the previously announced agreement for State Street to acquire BBH’s Investor Services business."],
      "Q4 2022": ["Repositioning charges of $70 million in 4Q22 related to streamlining the Investment Services organization and real estate footprint optimization"],
      2022: ["we determined in November 2022 to no longer pursue our acquisition of the Brown Brothers Harriman's Investor Services business announced in September 2021.", DPA],
      "Q3 2023": ["Loss on sale of $294 million, or $0.68 per share after tax, included in 3Q23 Other income, related to the investment portfolio repositioning"],
      "Q4 2023": ["FDIC special assessment of $387 million, reflected in Other expenses", REPO_], 2023: ["the FDIC adopted a final rule on November 16, 2023 " + FD],
      "Q1 2024": ["a $130 million notable item representing the increased FDIC special assessment"], 2024: ["the FDIC adopted a final rule on November 16, 2023 " + FD],
      "Q2 2025": ["Repositioning charge of $100 million related to Compensation and employee benefits primarily from workforce rationalization"], "Q4 2025": ["Repositioning charges (net) of $226 million in 4Q25"],
      2025: ["the FDIC adopted a final rule in November 2023 " + FD], "Q1 2026": ["Repositioning charges of $89 million in 1Q26"]}
notices = []
for k, qs in NQ.items():
    for x in qs:
        quote(FO.get(k) or FREL.get(k) or F[k], x)
    notices.append(dict(published=pub(k), source=S[k], text=" ".join(f"'{x}'" for x in qs) + " " + where(k)))
notices.sort(key=lambda x: x["published"])

# ── the priced share against the prices the releases print (asserted) ─────────
n_ok, odd = G0["n_ok"], G0["odd"]
for k in n_ok:
    n_ok[k] = 0
odd.clear()
for q in REL:
    for z, w in ALLT[q][0]["close"].items():
        G0["match"](f"{q} release", int(z[3:]), int(z[1]), "close", w)
assert not odd, odd

# ── the sheet: every earlier fact unchanged, this range's appended ─────────────────────────────────
facts = dict(base)
facts["_doc"] = base["_doc"].replace("and gen_stt_2018.py (2018-2021) from", "gen_stt_2018.py (2018-2021) and gen_stt_2022.py (2022-2026) from").replace("(2014-2017) gen", "(2014-2017), gen")
assert facts["_doc"] != base["_doc"]
facts["sources"] = SRC
for k, add in (("history_vintages", V), ("prints", prints), ("guides", G), ("dividends", dividends), ("tier1", tier1), ("capital", capital), ("notices", notices)):
    assert all(x["published"] > "2021-12-31" for x in add) and [x["published"] for x in add] == sorted(x["published"] for x in add), k
    facts[k] = base[k] + add
facts["price_basis_2022"] = f"{sum(n_ok.values())} printed closing prices of 2020-2026 match Yahoo's series within two cents: every one."
new = json.loads(json.dumps(facts, ensure_ascii=False))
for k, v in base.items():                                                # asserted: 2008-2021 is a prefix of the new sheet
    if k == "_doc":
        continue
    assert (new[k][:len(v)] == v) if isinstance(v, list) else ({x: new[k][x] for x in v} == v) if isinstance(v, dict) else new[k] == v, k
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
with open(H.checklist or os.path.join(os.path.abspath(H.filings), "checklist_stt_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(OUT, len(prints), "prints;", sum(len(v) for v in CHECK.values()), "checklist strings; printed prices matched", n_ok, "not matched", odd)
print("revised by a later release:", REVISIONS)
for v in V:
    print(v["fy_label"], v["published"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
    print("   ", v["normalization"])
for p in prints:
    for x in [p] + p.get("restated", []):
        print(p["quarter"], x["published"], *(x[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp")), p["eps_q"], p["eps_q_prior"], EXN[p["quarter"]],
              p["diluted_shares_m"], {k: v for k, v in x.get("fy_actual", {}).items() if k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "tax_rate", "sales_growth", "pretax_margin")})
for g in G:
    print(g["published"], g["fy"], g["text"][:150])
for x in dividends + capital + notices:
    print(x["published"], x.get("quarterly"), x.get("text", "")[:170])
print([(t["published"], t["ratio"]) for t in tier1])
for s_ in NEW:
    print(s_, SRC[s_]["published"], SRC[s_]["filed"], SRC[s_]["title"][24:])
