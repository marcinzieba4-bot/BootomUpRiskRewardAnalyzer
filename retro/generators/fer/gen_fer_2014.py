#!/usr/bin/env python3
"""
Ferrovial, S.A. (Madrid: FER; Yahoo FER.MC, euros): the 2014-2017 facts, appended to the sheet that gen_fer.py writes (retro/README.md,
"FER 2014-2017"). Every figure is read from its labelled row and checked by arithmetic; every 2008-2013 fact is asserted unchanged.

    python3 retro/generators/fer/gen_fer_2014.py DIR --prepare   # once: DIR/<file>.pdf -> DIR/<file>.txt (pdftotext; tesseract for two)
    python3 -I retro/generators/fer/gen_fer.py DIR               # the 2008-2013 sheet
    python3 -I retro/generators/fer/gen_fer_2014.py DIR          # extends retro/facts/FER.json, writes DIR/checklist_fer_2014.json
    python3 -I retro/tools/verbatim.py DIR/checklist_fer_2014.json

DIR holds gen_fer.py's documents, the new ones as <file>.pdf (SOURCES names them) and urls_2014.json (the links the register builds).
A <file>.txt is the page layout (pdftotext -layout) followed by the reading order (pdftotext), so a sentence set in two columns can be quoted.
Ferrovial's reports are cumulative (three, six, nine, twelve months): the sheet stores them so, and retro/build_fer.py derives the quarter.
"""
import hashlib
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FACTS = os.path.join(ROOT, "retro", "facts", "FER.json")
DIR = sys.argv[1]
BASE_SHA = "a917e840a20aa966b714d023ebc636bec1309ce1516e97dbb60623b93db7488a"      # the 2008-2013 facts as gen_fer.py writes them
AUD = "https://www.cnmv.es/portal/Consultas/ifa/listadoifa.aspx?id=0&nif=A81939209"
IFI = "https://www.cnmv.es/portal/consultas/ifi/listaifi.aspx?nif=A81939209"
HRL = "https://www.cnmv.es/portal/HR/ResultadoBusquedaHR.aspx?nif=A81939209"
OCR = {"218980": (5, 6, 7, 8, 15, 17), "1Q15": (3, 4)}      # no usable text layer: the pages read, at 350 dpi
AFTER = "after the close: counted from the next trading day"

SOURCES = {}


def src(k, published, file, title, supports, when, listed_on, url=None):
    SOURCES[k] = dict(published=published, release_time=when, file=file + ".txt", listed_on=listed_on, title="Ferrovial, " + title, url=url,
                      supports=supports)


reg = lambda t, note=AFTER: f"registered with the CNMV {t} (Madrid), {note}"
acc = lambda d, mod="": (f"the CNMV register's publication date {d} (no time){mod}: counted from the next trading day")
aud = lambda y, n: f"https://www.cnmv.es/AUDITA/{y}/{n}.pdf"
half = lambda y, n: f"informacion financiera intermedia, II semestre de {y} (register no. {n})"
src("FR14", "2014-02-26", "2H13", half(2013, 2014025749), "2013's EPS, and 2012's as restated", reg("2014-02-25 17:36"), IFI)
src("FR15", "2014-02-26", "200871", "Resultados enero-diciembre 2013 (relevant fact no. 200871)",
    "2013's gains, public before the accounts", reg("2014-02-25 17:46"), HRL)
src("FR16", "2014-02-27", "14871", "cuentas anuales 2013 (audited annual accounts, CNMV register no. 14871)",
    "2013's net result and its one-off items after tax (notes 9 and 23); 2013's sales, margins, order book and traffic", acc("2014-02-26"), AUD, aud(2013, 14871))
src("FR17", "2014-05-02", "1Q14", "Resultados enero-marzo 2014 (register no. 2014061514)", "the first quarter of 2014", reg("2014-04-30 20:26"), IFI)
src("FR18", "2014-07-29", "1H14", "informe de gestion intermedio, junio 2014 (register no. 2014095101)", "the first half of 2014",
    reg("2014-07-28 17:40"), IFI)
src("FR19", "2014-10-31", "3Q14", "Resultados enero-septiembre 2014 (register no. 2014133358)", "the first nine months of 2014",
    reg("2014-10-30 17:39"), IFI)
src("FR20", "2015-02-25", "2H14", half(2014, 2015024571), "2014's EPS and income statement", reg("2015-02-24 17:36"), IFI)
src("FR21", "2015-02-25", "218980", "FY 2014 Results (presentation, relevant fact no. 218980; a scan-like PDF read by OCR)",
    "the order book at the end of 2014", reg("2015-02-24 17:43"), HRL)
src("FR22", "2015-02-26", "15545", "cuentas anuales 2014 (audited annual accounts, CNMV register no. 15545)",
    "2014's net result, share count, one-off items, segments, like-for-like growth and traffic", acc("2015-02-25"), AUD, aud(2014, 15545))
src("FR23", "2015-05-04", "1Q15", "Resultados enero-marzo 2015 (register no. 2015057294; read by OCR)", "the first quarter of 2015",
    reg("2015-04-30 17:37"), IFI)
src("FR24", "2015-07-31", "1H15", "informe de gestion intermedio, junio 2015 (register no. 2015095086)", "the first half of 2015",
    reg("2015-07-30 17:37"), IFI)
src("FR25", "2015-10-30", "3Q15", "Resultados enero-septiembre 2015 (register no. 2015124897)", "the first nine months of 2015",
    reg("2015-10-29 17:36"), IFI)
src("FR26", "2016-02-26", "2H15", half(2015, 2016024419), "2015's EPS and income statement", reg("2016-02-25 17:37"), IFI)
src("FR27", "2016-02-26", "235394", "FY 2015 Results (presentation, relevant fact no. 235394)",
    "2015's one-off items after tax, order book and traffic, public before the accounts", reg("2016-02-25 17:49"), HRL)
src("FR28", "2016-03-14", "16198", "cuentas anuales 2015 (audited annual accounts, CNMV register no. 16198)",
    "2015's net result, share count, one-off items, segments and like-for-like growth",
    acc("2016-02-26", " and the PDF's modification 2016-03-11"), AUD, aud(2015, 16198))
src("FR29", "2016-05-05", "1Q16", "Resultados enero-marzo 2016 (register no. 2016058977)", "the first quarter of 2016", reg("2016-05-04 17:36"), IFI)
src("FR30", "2016-07-29", "1H16", "informe de gestion intermedio, junio 2016 (register no. 2016092464)", "the first half of 2016",
    reg("2016-07-28 17:36"), IFI)
src("FR31", "2016-10-27", "3Q16", "Resultados enero-septiembre 2016 (register no. 2016118574)", "the first nine months of 2016",
    reg("2016-10-26 17:45"), IFI)
src("FR32", "2017-02-28", "2H16", half(2016, 2017024905), "2016's EPS and income statement", reg("2017-02-27 17:38"), IFI)
src("FR33", "2017-02-28", "248719", "FY 2016 Results (presentation, relevant fact no. 248719)",
    "2016's order book and the one-off items the presentation names", reg("2017-02-27 17:53"), HRL)
src("FR34", "2017-03-01", "16797", "cuentas anuales 2016 (audited annual accounts, CNMV register no. 16797)",
    "2016's net result, share count, one-off items, segments, like-for-like growth and traffic", acc("2017-02-28"), AUD, aud(2016, 16797))
src("FR35", "2017-05-05", "1Q17", "Resultados enero-marzo 2017 (register no. 2017058493)", "the first quarter of 2017", reg("2017-05-04 17:39"), IFI)
src("FR36", "2017-07-28", "1H17", "informe de gestion intermedio, junio 2017 (register no. 2017089396)", "the first half of 2017",
    reg("2017-07-27 17:55"), IFI)
src("FR37", "2017-10-27", "3Q17", "Resultados enero-septiembre 2017 (register no. 2017115935, the Spanish PDF of the ZIP)",
    "the first nine months of 2017", reg("2017-10-26 17:35"), IFI)
FLEX = "Ferrovial Dividendo Flexible, documento informativo (relevant fact no. {})"
for k, pub, n, t, note in (
        ("FR38", "2014-06-27", 207646, "2014-06-26 20:17", AFTER), ("FR39", "2014-10-31", 213396, "2014-10-30 17:37", AFTER),
        ("FR40", "2015-05-04", 222274, "2015-04-30 17:35", AFTER), ("FR41", "2015-10-30", 230275, "2015-10-29 17:36", AFTER),
        ("FR42", "2016-05-24", 238967, "2016-05-23 19:34", AFTER), ("FR43", "2016-10-27", 244071, "2016-10-26 17:37", AFTER),
        ("FR44", "2017-05-04", 251506, "2017-05-04 08:04", "before the open"), ("FR45", "2017-10-25", 257755, "2017-10-25 08:29", "before the open")):
    src(k, pub, str(n), FLEX.format(n), "the cash price guaranteed for each free allotment right", reg(t, note), HRL)
for k, pub, n, t, note in (("FR46", "2014-07-29", 209202, "2014-07-28 18:26", AFTER), ("FR47", "2015-05-04", 222277, "2015-04-30 17:38", AFTER),
                           ("FR48", "2016-05-24", 238968, "2016-05-23 19:43", AFTER), ("FR49", "2017-05-04", 251509, "2017-05-04 08:14", "before the open")):
    src(k, pub, str(n), f"Programa de recompra de acciones (relevant fact no. {n})", "the buyback programme's maximum", reg(t, note), HRL)
src("FR50", "2015-12-07", "232050", "oferta por Broadspectrum Ltd (relevant fact no. 232050)", "the takeover offer for Broadspectrum",
    "registered with the CNMV 2015-12-06 23:29 (Madrid), a Sunday: counted from the next trading day", HRL)
src("FR51", "2016-04-06", "237092", "oferta por Broadspectrum Ltd (relevant fact no. 237092)", "the offer's higher price",
    reg("2016-04-06 08:27", "before the open"), HRL)
src("FR52", "2016-04-29", "238033", "oferta por Broadspectrum Ltd (relevant fact no. 238033)", "acceptances above the minimum",
    reg("2016-04-29 12:46", "during the session"), HRL)
src("FR53", "2016-05-13", "238638", "oferta por Broadspectrum Ltd (relevant fact no. 238638)", "acceptances above 90%",
    reg("2016-05-13 14:17", "during the session"), HRL)

if "--prepare" in sys.argv:
    for s in SOURCES.values():
        base = os.path.join(DIR, s["file"][:-4])
        if s["file"][:-4] in OCR:
            out = []
            for p in OCR[s["file"][:-4]]:
                subprocess.run(["pdftoppm", "-r", "350", "-gray", "-f", str(p), "-l", str(p), "-singlefile", "-png", base + ".pdf", f"{base}_{p}"], check=True)
                out.append(subprocess.run(["tesseract", f"{base}_{p}.png", "-", "-l", "spa", "--psm", "6"], check=True, capture_output=True, text=True).stdout)
            text = "\f".join(out)
        else:
            text = "\f".join(subprocess.run(["pdftotext", *o, base + ".pdf", "-"], check=True, capture_output=True, text=True).stdout for o in (["-layout"], []))
        with open(base + ".txt", "w", encoding="utf-8") as fh:
            fh.write(text)
    sys.exit(f"{len(SOURCES)} documents converted")

URLS = json.load(open(os.path.join(DIR, "urls_2014.json"), encoding="utf-8"))
for s in SOURCES.values():
    s["url"] = s["url"] or URLS[s["file"][:-4]]

# ── the 2008-2013 sheet, unchanged ──
with open(FACTS, encoding="utf-8") as fh:
    F = json.load(fh)
F["sources"] = {k: v for k, v in F["sources"].items() if int(k[2:]) <= 13}
F = {k: v for k, v in F.items() if k in ("_doc", "ticker", "company", "price_basis", "series_start", "listing", "sources", "prints", "history_vintages",
                                       "dividends", "events")}
F["prints"], F["history_vintages"], F["dividends"], F["events"] = F["prints"][:4], F["history_vintages"][:1], [], []
_sha = hashlib.sha256(json.dumps({k: v for k, v in F.items() if k != "_doc"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert _sha == BASE_SHA, ("the 2008-2013 facts changed", _sha)

norm = lambda s: re.sub(r"\s+", " ", s)
TXT = {k: open(os.path.join(DIR, s["file"]), encoding="utf-8", errors="replace").read() for k, s in {**F["sources"], **SOURCES}.items()}
quotes = {k: [] for k in TXT}


def quote(k, s):
    """S, which must stand word for word in document K (whitespace collapsed)."""
    assert norm(s) in norm(TXT[k]), (k, s)
    quotes[k].append(s)
    return s


def num(s):
    """A Spanish figure: 1.269 is a thousand and more, 0,97 a decimal, -x or (x) negative."""
    neg = s[0] in "-(–"
    v = float(s.strip("-()–+%").replace(".", "").replace(",", "."))
    return -v if neg else v


NUM = r"(\(?[-+–]?\d[\d.]*(?:,\d+)?\)?)%?"
NUM_EN = r"([-+–]?\d[\d,]*(?:\.\d+)?)%?"


def row(k, label, n, which=0, after=None, english=False, first=None, tol=1.0):
    """The N figures after LABEL (a table row; the page may set another column beside it), its WHICH-th occurrence in document K; with FIRST,
    the first occurrence whose first figure is FIRST, to TOL (a long report repeats a label in many tables)."""
    t = TXT[k]
    if after:
        assert after in t, (k, after)
        t = t[t.index(after):]
    hits = list(re.finditer(r"(?:^|(?<=\s))" + re.escape(label) + r"(?:\s*\*+|\s*\(\*\))?[ |]+" + r"[ |]+".join([NUM_EN if english else NUM] * n) + r"(?=\s|\||$)", t, re.M))
    if first is not None:
        hits = [h for h in hits if abs(num(h[1].replace(",", "").replace(".", ",") if english else h[1]) - first) <= tol]
    assert len(hits) > which, (k, label, "no such row")
    quotes[k].append(hits[which].group(0).strip())
    g = [x.replace(",", "").replace(".", ",") if english else x for x in hits[which].groups()]
    return [num(x) for x in g]


def table_total(k, pair):
    """The 'Total' row of the table whose two totals are PAIR: this year, last year, stated change, stated like-for-like change."""
    for m in re.finditer(r"^ *Total +" + " +".join([NUM] * 4) + r"(?=\s|$)", TXT[k], re.M):
        v = [num(x) for x in m.groups()]
        if all(abs(a - b) <= 1 for a, b in zip(v[:2], pair)):       # a total re-added from rounded lines may differ by a million
            quotes[k].append(m[0].strip())
            return v
    raise AssertionError((k, pair, "no table with this total"))


pct = lambda a, b: (a / b - 1) * 100
near = lambda a, b, tol=0.06: abs(a - b) <= tol


def form(k, fy):
    """The interim form's consolidated income statement: the full year and the year before, EUR million; EPS as printed."""
    t = TXT[k]
    assert re.search(r"FECHA DE CIERRE DEL PERI[OÓ]DO\s+31/12/%d" % fy, t), (k, fy)

    def code(c, n=2):
        m = re.search(r"^[^\n]*\s%d((?:\s+\(?-?[\d.]+(?:,\d+)?\)?)+)\s*$" % c, t, re.M)
        assert m, (k, c)
        quotes[k].append(norm(m[0]).strip())
        return [num(x) for x in m[1].split()]
    out = {}
    for name, c in (("sales", 1205), ("amort", 1211), ("impair", 1214), ("ebit_after", 1245), ("pretax", 1265), ("tax", 1270)):
        v = code(c)
        assert len(v) == 8, (k, c, v)               # amount and percentage for the half year and the year, this year and the last
        out[name] = [v[4] / 1000, v[6] / 1000]
    b, d = code(1290), code(1295)
    assert b[-2:] == d[-2:], (k, "basic and diluted differ")
    out["eps"] = [b[-2], b[-1]]
    out["re"] = [out["ebit_after"][i] - out["impair"][i] for i in (0, 1)]
    out["rbe"] = [out["re"][i] - out["amort"][i] for i in (0, 1)]       # amortisation is printed negative
    return out


# ── the full years: each year's own one-off items after tax (the same test and the same line-by-line reading as gen_fer.py) ──
def test(net, benefits, charges):
    b, c = sum(benefits.values()), sum(charges.values())
    without = net - b
    return dict(benefits_m=round(b, 1), charges_m=round(c, 1), income_without_benefits_m=round(without, 1), income_without_all_m=round(net - b - c, 1),
                kept=net > 0 and not b > without and not -c > net, kept_if_netted=net > 0 and not (b + c) > net - (b + c))


mill = lambda q: float(re.search(r"(-?\d+) millones de\s+euros", q)[1])
F13, F14, F15, F16 = form("FR14", 2013), form("FR20", 2014), form("FR26", 2015), form("FR32", 2016)
net = {}
for k, y, cur in (("FR16", 2013, 727), ("FR22", 2014, 402)):
    net[y] = row(k, "Resultado neto atribuible a la sociedad dominante (millones euros)", 2)[0]
    assert net[y] == cur, (k, net[y])

# 2013: notes 9 and 23
q13 = [quote("FR16", s) for s in ("euros en el resultado neto asignable a\nFerrovial) y la plusvalía generada por la enajenación del aeropuerto de Stansted",
                                  "resultado neto de 346 millones de libras (137 millones de euros atribuibles a Ferrovial)",
                                  "impuestos diferidos por 287 millones de libras (114 millones de euros atribuibles\na Ferrovial",
                                  "(-28 millones de euros en el resultado neto asignable a\nFerrovial)")]
N23 = "Resultados reconocidos en 2013:"
b13 = {"Stansted airport, HAH's sale": mill(q13[1]), "HAH's tax provisions and deferred taxes": mill(q13[2]),
       "8.65% of Heathrow Airport Holdings": row("FR16", "Heathrow Airport Holdings", 4, after=N23)[3],
       "Danwood (construction, Poland)": row("FR16", "Construcción Polonia", 4, after=N23)[3],
       "Amey's joint ventures": row("FR16", "Join ventures Amey", 4, after=N23)[3], "other disposals": row("FR16", "Otros", 4, after=N23)[3],
       "impairments, net of reversals": row("FR16", "Deterioros de valor", 4, after=N23)[3]}
c13 = {"HAH's derivatives at fair value": mill(q13[3])}
tot13 = row("FR16", "Deterioro y resultados por enajenaciones de inmovilizado", 4, after=N23)[3]
assert abs(sum(list(b13.values())[2:]) - tot13) <= 1.5, (b13, tot13)

# 2014: notes 9, 17 and 23
q14 = [quote("FR22", s) for s in ("es de 51 millones de euros , una vez ajustada la cifra al 25% de participación",
                                  "ingreso extraordinario de 14 millones de euros consecuencia de la modificación de las",
                                  "con impacto en resultado neto\n de 7 millones de euros", "(impacto en resultado neto de -2 millones de euros)",
                                  "(-19 millones de euros en el resultado neto asignable a\nFerrovial)")]
b14 = {"Aberdeen, Glasgow and Southampton airports, HAH's sale": mill(q14[0]), "a pension plan change (before tax)": mill(q14[1]), "SH-130's impairment, reversed": mill(q14[2])}
c14 = {"impairments in Services": mill(q14[3]), "HAH's derivatives at fair value": mill(q14[4])}

# 2015: notes 2.5, 2.7 and 2.8, and the accounts' own list
net[2015] = 720.0
quote("FR28", "El resultado neto del ejercicio alcanza los 720 millones de euros")
q15 = [quote("FR28", s) for s in ("113 millones de libras después de impuestos (39 millones de euros en el resultado neto asignable a Ferrovial)",
                                  "(91 millones de libras, 32 millones de euros atribuibles a Ferrovial)",
                                  "(67 millones de euros netos para Ferrovial)")]
A15 = "Impactos no recurrentes 2015"
tax15 = re.search(r"Cambio estimación impuesto sociedades\s*\n\s*0\s+(\d+)\s*\n\s*\(nota 2\.8\)", TXT["FR28"])
r15 = [quote("FR27", s) for s in ("Non-recurring effects on HAH (+€138mn)", "Extraordinary fiscal impacts (+€175mn)", "OLR & R4 deconsolidation (+€140mn)",
                                  "ITR sale (+€30mn)", "Fair value adjustments (-€55mn)", "Provision registered at Autema (-€55mn)")]
g15 = [float(re.search(r"\((.)€(\d+)mn\)", q)[1] + re.search(r"€(\d+)mn", q)[1]) for q in r15]
lev = re.search(r"con un impacto de (\d+) y (\d+) millones de euros", norm(TXT["FR28"]))      # before tax; no tax on them (the management report)
quote("FR28", lev[0])
b15 = {"HAH's derivatives at fair value": mill(q15[0]), "the UK tax rate cut on HAH's deferred taxes": mill(q15[1]), "HAH's pension plan change": mill(q15[2]),
       "income tax of earlier years re-estimated": float(tax15[1]), "Madrid Levante toll road, deconsolidated": float(lev[1]),
       "R4 Madrid Sur toll road, deconsolidated": float(lev[2]), "Indiana Toll Road": g15[3], "other items": row("FR28", "Otros impactos", 2)[1]}
assert row("FR28", "Impactos no recurrentes Heathrow (nota 2.7)", 2)[1] == sum(list(b15.values())[:3]) == g15[0]
c15 = {"derivatives": row("FR28", "Impacto por derivados financieros (nota 2.6)", 2)[1], "Autema toll road, provision": g15[5]}
tot15 = row("FR28", "TOTAL", 2, after=A15)[1]
assert tot15 == 373 and abs(sum(b15.values()) + sum(c15.values()) - tot15) <= 1.5, (sum(b15.values()) + sum(c15.values()), tot15)
assert abs(sum(g15) - tot15) <= 1.5

# 2016: notes 2.5, 2.7 and 2.8, and the accounts' own list
net[2016] = row("FR34", "Resultado neto atribuible a la sociedad dominante", 2)[0]
assert net[2016] == 376
T25 = "Resultados reconocidos en 2016:"
q16 = [quote("FR34", s) for s in ("(103 millones de euros en el resultado neto atribuible a Ferrovial)", "(-121 millones de euros)",
                                  "impacto positivo en impuestos (15 millones de euros)",
                                  "Este impacto se traslada íntegramente al resultado neto por no ser fiscalmente deducible.",
                                  "Reversión de deterioros de 16 millones de euros (14 millones en resultado neto) en M-203",
                                  "dotación de otros deterioros de -4 millones de euros (5 millones en resultado neto)",
                                  "(AUTEMA) por importe de -21 millones de euros")]
b16 = {"Chicago Skyway": row("FR34", "Chicago Skyway", 3, after=T25)[2], "SH-130 toll road, deconsolidated": row("FR34", "SH-130", 3, after=T25)[2],
       "M4-M6 toll road": row("FR34", "M4-M6", 4, after=T25)[3], "M3 toll road": row("FR34", "M3", 3, after=T25)[2],
       "M-203's impairment, reversed": float(re.search(r"\((\d+) millones", q16[4])[1]),
       "other impairments and reversals": float(re.search(r"\((\d+) millones", q16[5])[1]), "the UK tax rate cut on HAH's deferred taxes": mill(q16[2]),
       "tax items of earlier years": row("FR34", "Impacto fiscales no recurrentes (nota 2.8)", 4)[1]}
c16 = {"HAH's derivatives at fair value": mill(q16[1]), "Autema toll road, impairment": mill(q16[6]), "derivatives": row("FR34", "Impacto por derivados financieros (nota 2.6)", 4)[1],
       "other items": row("FR34", "Otros impactos", 4)[1]}
tot16 = row("FR34", "TOTAL", 4, after="Impactos no recurrentes (Millones de euros)")[1]
assert tot16 == 46 and abs(sum(b16.values()) + sum(c16.values()) - tot16) <= 2.5, (sum(b16.values()) + sum(c16.values()), tot16)   # rounding, eleven lines
r16 = [quote("FR33", s) for s in ("Chicago, M3 & M4 sale (+€124mn)", "SH130 deconsolidation (-€30mn)", "Fair value adjustments (-€31mn)", "Non-recurring effects on HAH (-€107mn)")]

T13, T14, T15, T16 = test(net[2013], b13, c13), test(net[2014], b14, c14), test(net[2015], b15, c15), test(net[2016], b16, c16)
assert [t["kept"] for t in (T13, T14, T15, T16)] == [False, True, False, False], (T13, T14, T15, T16)
# the lists public with the results, for the days before the accounts
R13 = dict(source="FR15", quotes=[quote("FR15", s) for s in ("plusvalía por la venta de Stansted (137 millones de", "La plusvalía neta asciende a 81,7 millones de euros")],
           **test(net[2013], {"Stansted airport, HAH's sale": 137.0, "8.65% of Heathrow Airport Holdings": 81.7}, {}))
R14 = dict(source="FR20", quotes=[], **test(net[2014], {"impairments and disposals (before tax)": round(F14["impair"][0], 1)}, {}))
R15 = dict(source="FR27", quotes=r15, **test(net[2015], {str(i): x for i, x in enumerate(g15) if x > 0}, {str(i): x for i, x in enumerate(g15) if x < 0}))
R16 = dict(source="FR33", quotes=r16, note="the presentation prints the SH-130 item with a minus sign; the accounts of the next day book it as a gain of 30",
           **test(net[2016], {"Chicago, M3 and M4": 124.0}, {"SH-130": -30.0, "fair value": -31.0, "HAH": -107.0}))

# ── the cumulative figures of every period from January 2014 ──
P = {}


def period(q, y, k, sales, rbe, re_, np_, order, traffic, comparable, order_dec=None):
    """One report's cumulative figures: (this year, last year) pairs in EUR million, the order book, the 407 ETR's kilometres' growth (as
    stated) and the like-for-like growth of group sales (as stated)."""
    P[(y, q)] = dict(source=k, sales=sales, rbe=rbe, re=re_, np=np_, order=order, traffic=traffic, comparable=comparable)


S, RB, REX, NP, CC, KM = ("Ventas", "Resultado Bruto de Explotación", "Resultado Explotación", "Resultado neto", "Cartera de Construcción", "ETR 407 (Km recorridos 000)")
for (q, y, k) in ((1, 2014, "FR17"), (2, 2014, "FR18"), (3, 2014, "FR19"), (1, 2015, "FR23"), (2, 2015, "FR24"), (3, 2015, "FR25"), (1, 2016, "FR29"),
                  (2, 2016, "FR30"), (3, 2016, "FR31")):
    en = k == "FR19"        # that report sets its key figures in the English style (6,488 and 10.2%)
    s = row(k, S, 4, english=en)
    if k == "FR17":        # its key-figures table breaks two labels over two lines
        m = re.search(r"^ *183,9 +181,0 +1,6 +4,1 ", TXT[k], re.M)
        assert m and "Resultado Bruto de\n" in TXT[k][:m.start()]
        quotes[k].append(m[0].strip())
        r = [183.9, 181.0, 1.6, 4.1]
    else:
        r = row(k, RB, 4, english=en)
    e, n = row(k, REX, 4, english=en), row(k, NP, 2, english=en)
    for v in (s, r, e):
        assert near(pct(v[0], v[1]), v[2], 0.6), (k, v)              # the stated change on figures rounded to a million
    km = row(k, KM if k != "FR23" else "ETR 407 (Km recorridos OOO)", 3, english=en)
    assert near(pct(km[0], km[1]), km[2]), (k, km)
    period(q, y, k, s[:2], r[:2], e[:2], n[:2], row(k, CC, 2, english=en)[0], km[2], s[3])
for (q, y, k, lab) in ((1, 2017, "FR35", "mar-17"), (2, 2017, "FR36", "jun-17"), (3, 2017, "FR37", "sep-17")):
    s, r, am = row(k, "CIFRA DE VENTAS", 2), row(k, "RBE", 2), row(k, "Amortización de inmovilizado", 2)
    im = row(k, "Deterioros y enajenación de inmovilizado", 2) if k != "FR35" else [
        float(x) for x in re.search(r"Deterioros y enajenación de inmo-\s*\n[^\n]*?(-?\d+) +(\d+) *\n", TXT[k]).groups()]
    ra = [float(x.replace(".", "")) for x in re.search(r"RE\* +([\d.]+) +([\d.]+)", TXT[k]).groups()]
    e = [r[i] - am[i] for i in (0, 1)]
    assert all(abs(e[i] + im[i] - ra[i]) <= 1 for i in (0, 1)), (k, e, im, ra)
    st, et = table_total(k, s), table_total(k, e)          # group sales; and the operating result before impairments and disposals
    assert near(pct(*s), st[2]), (k, st)
    km = row(k, KM, 2)
    period(q, y, k, s, r, et[:2], row(k, "RESULTADO DEL EJERCICIO", 2), row(k, CC, 2)[0], km[1], st[3])
# the Q4 releases: the interim form's year, with the order book (and the traffic, where printed) of the day's presentation
ob14 = row("FR21", "Construction backlog", 2, english=True)
ob15 = row("FR27", "Construction order book", 2, english=True)
ob16 = row("FR33", "Construction order book", 2, english=True)
quote("FR27", "407ETR")
tr15 = float(quote("FR27", "+3.3%").strip("+%"))
Y = {}
for y, k, f in ((2013, "FR16", F13), (2014, "FR22", F14), (2015, "FR28", F15), (2016, "FR34", F16)):
    s, e = row(k, S, 4, first=f["sales"][0]), row(k, REX, 4, first=f["re"][0])
    km, ob = row(k, KM, 3), row(k, CC, 3)
    Y[y] = dict(sales=s, order=ob, traffic=km[2], re=e)
    assert near(pct(km[0], km[1]), km[2]) and near(pct(ob[0], ob[1]), ob[2]) and near(pct(s[0], s[1]), s[2]), (k, s, km, ob)
    if y != 2015:                                   # the FY2015 report breaks this row's label over two lines
        Y[y]["rbe"] = row(k, RB, 4, first=f["rbe"][0])
assert (ob14[0], ob15[0], ob16[0]) == tuple(Y[y]["order"][0] for y in (2014, 2015, 2016)) and Y[2015]["traffic"] == tr15
for y, k, f in ((2014, "FR20", F14), (2015, "FR26", F15), (2016, "FR32", F16)):
    assert near(f["sales"][0], Y[y]["sales"][0], 0.6) and near(f["re"][0], Y[y]["re"][0], 0.6), (y, f["sales"], f["re"], Y[y])
    if "rbe" in Y[y]:
        assert near(f["rbe"][0], Y[y]["rbe"][0], 0.6), (y, f["rbe"], Y[y]["rbe"])
    P[(y, 4)] = dict(source=k, sales=[round(x, 3) for x in f["sales"]], rbe=[round(x, 3) for x in f["rbe"]], re=[round(x, 3) for x in f["re"]],
                     np=[net[y], net[y - 1]], order=Y[y]["order"][0], traffic=tr15 if y == 2015 else None, comparable=None)
# each report's last-year column is the year-ago report's own figure, to the rounding, or a restatement: 2013 -> 2014 is not checked (no 2013 report read)
for (y, q), p in P.items():
    if y > 2014:
        for f in ("sales", "rbe", "re"):
            assert near(p[f][1], P[(y - 1, q)][f][0], 1.01), (y, q, f, p[f], P[(y - 1, q)][f])
# the order book a year before: the year-ago report's own figure (2013's from the FY2014 accounts' table, printed with the level of 2014)
ORDER0 = {(2014, 4): Y[2014]["order"][1]}

prints = []
END = {1: "March", 2: "June", 3: "September", 4: "December"}
NEXT = {1: "H1", 2: "9M", 3: "FY", 4: "Q1"}


def add_print(y, q, extra=None):
    p, k = P[(y, q)], P[(y, q)]["source"]
    before = P.get((y, q - 1)) if q > 1 else None
    prev_order = P[(y - 1, q)]["order"] if (y - 1, q) in P else ORDER0.get((y, q))
    raw = dict(months=3 * q, sales_ytd=p["sales"], rbe_ytd=p["rbe"], re_ytd=p["re"], np_ytd=p["np"], order_book=p["order"], order_book_prior=prev_order,
               traffic_pct=p["traffic"], comparable_pct=p["comparable"])
    if before:
        raw["before"] = {f + "_ytd": before[f] for f in ("sales", "rbe", "re", "np")}
        raw["before"]["source"] = before["source"]
    out = dict(quarter=f"Q{q} {y}", fy=y, q=q, published=SOURCES[k]["published"], source=k, release_time=SOURCES[k]["release_time"],
               release=SOURCES[k]["published"], raw=raw, next_print=f"{'Q1' if q == 4 else 'Q' + str(q + 1)} {y + 1 if q == 4 else y} results")
    if extra:
        out.update(extra)
    prints.append(out)


GN = ("Construction", "Toll roads", "Airports", "Services")
# the year's segment sales, from each year's own accounts; the change on the year before as those accounts print both years
seg14 = [row("FR22", n, 7, after="La distribución de la cifra de ventas por segmentos y su comparación con el ejercicio anterior es la siguiente") for n in
         ("Construcción", "Autopistas", "Aeropuertos", "Servicios")]
G = {2014: [[n, v[2] / 1000, round(pct(v[2], v[5]), 1)] for n, v in zip(GN, seg14)]}
for y, k in ((2015, "FR28"), (2016, "FR34")):
    lab = ("Construcción", "Autopistas", "Aeropuertos", "Servicios")
    a = "La distribución de la cifra de ventas por segmentos y su"
    now_ = [row(k, n, 4, after=a) for n in lab]
    before_ = {n: v for n, v, _ in G[y - 1]}
    G[y] = [[n, v[2] / 1000, round(pct(v[2] / 1000, before_[n]), 1)] for n, v in zip(GN, now_)]
    for g, v in zip(G[y], now_):
        assert abs(g[2] - v[3]) <= (6 if g[1] < 0.02 else 0.6), (k, g, v)      # the accounts' whole percentages; airports are 4 to 9 million
SH = {2014: row("FR22", "Número medio de acciones para determinar el beneficio básico por acción", 2)[0] / 1000}
m = re.search(r"Nª medio acciones para determinar bª básico[^\n]*\n[^\n]*por acción +([\d.]+) +([\d.]+)", TXT["FR28"])
assert m and num(m[2]) / 1000 == SH[2014], "2015's average shares"
SH[2015] = num(m[1]) / 1000
SH[2016] = row("FR34", "Nª medio acciones para determinar bª básico por", 2)[0] / 1000
for y, e in ((2014, F14["eps"][0]), (2015, F15["eps"][0]), (2016, F16["eps"][0])):
    assert abs(net[y] / SH[y] - e) < 0.0071, (y, e, net[y] / SH[y])
assert (F13["eps"], F14["eps"], F15["eps"], F16["eps"]) == ([1.00, 0.94], [0.55, 0.99], [0.98, 0.55], [0.51, 0.98])   # 2013: 1,00 in the form, 0,99 in the accounts


def fy_actual(y, accounts, f, b, c, t, release, note):
    e = f["eps"][0]
    out = dict(fy=y, eps=e, net_income_m=net[y], accounts=accounts, accounts_published=SOURCES[accounts]["published"], benefits_m=b, charges_m=c,
               one_off_test=t, excluded=not t["kept"], quotes=note, release_test=release)
    if y >= 2014:
        out.update(revenue_m=round(f["sales"][0], 3), sales_growth=round(pct(*f["sales"]), 1), pretax_margin=round(f["pretax"][0] / f["sales"][0] * 100, 2),
                   tax_rate=round(-f["tax"][0] / f["pretax"][0], 4))
    return out


def excluded_note(y, t, e, n):
    return (f"€{t['benefits_m']:,.0f}M of listed one-off gains after tax in a net result of €{n:,.0f}M (€{e:.2f} a share), €{t['income_without_benefits_m']:,.0f}M "
            "without them")


prints.append(dict(quarter="Q4 2013", fy=2013, q=4, published="2014-02-26", source="FR14", release_time=SOURCES["FR14"]["release_time"],
                   fy_actual={**fy_actual(2013, "FR16", F13, b13, c13, T13, R13, q13), "restates_eps": {"2012": F13["eps"][1]}}))
for q in (1, 2, 3):
    add_print(2014, q)
LATER = lambda y, k: {"published": SOURCES[k]["published"], "source": k, "comparable_pct": Y[y]["sales"][3], "traffic_pct": Y[y]["traffic"]}
add_print(2014, 4, dict(fy_actual=fy_actual(2014, "FR22", F14, b14, c14, T14, R14, q14), accounts_later=LATER(2014, "FR22")))
for q in (1, 2, 3):
    add_print(2015, q)
add_print(2015, 4, dict(fy_actual={**fy_actual(2015, "FR28", F15, b15, c15, T15, R15, q15), "excluded_note": excluded_note(2015, T15, 0.98, 720),
                                   "excluded_note_release": excluded_note(2015, R15, 0.98, 720)}, accounts_later=LATER(2015, "FR28")))
for q in (1, 2, 3):
    add_print(2016, q)
add_print(2016, 4, dict(fy_actual={**fy_actual(2016, "FR34", F16, b16, c16, T16, R16, q16), "excluded_note": excluded_note(2016, T16, F16["eps"][0], 376)},
                        accounts_later=LATER(2016, "FR34")))
for q in (1, 2, 3):
    add_print(2017, q)

# ── rule T: the annual changes that the reports public on the first built date (2015-02-26) print, one year each from its own report ──
bp = lambda a, b, c, d: round((a / b - c / d) * 10000, 1)
RT = {}
for y, k, s_l, r_l, e_l in ((2010, "FR13", S, RB, "Resultado de Explotación"), (2011, "FR12", S, RB, "Resultado de Explotación"),
                            (2012, "FR10", S, RB, REX), (2013, "FR16", S, RB, REX), (2014, "FR22", S, RB, REX)):
    s, r, e = (row(k, s_l, 4), row(k, r_l, 4), row(k, e_l, 4)) if y < 2013 else (Y[y]["sales"], Y[y]["rbe"], Y[y]["re"])
    ob = row(k, CC, 3) if k != "FR12" else row(k, CC, 2)
    km = row(k, KM, 3) if k != "FR12" else row(k, KM, 2)
    assert near(pct(s[0], s[1]), s[2]) and (len(ob) == 2 or near(pct(ob[0], ob[1]), ob[2])) and (len(km) == 2 or near(pct(km[0], km[1]), km[2])), (y, s, ob, km)
    RT[y] = dict(comparable=s[3], traffic=round(pct(km[0], km[1]), 1), order_book=round(pct(ob[0], ob[1]), 1), rbe_margin=bp(r[0], s[0], r[1], s[1]),
                 re_margin=bp(e[0], s[0], e[1], s[1]))
rh = lambda x, u: math.floor(x / u + 0.5) * u
rule_t = {}
for f, u, unit in (("comparable", 1, "%"), ("traffic", 1, "%"), ("order_book", 1, "%"), ("rbe_margin", 10, "bp"), ("re_margin", 10, "bp")):
    v = sorted(RT[y][f] for y in RT)
    med = v[len(v) // 2]
    rule_t[f] = dict(unit=u, lower_is_better=False, values={str(y): RT[y][f] for y in RT}, sources={str(y): k for y, k in zip(RT, ("FR13", "FR12", "FR10", "FR16", "FR22"))},
                     thresholds=dict(BEAR=rh(v[0] - (med - v[0]), u), BASE=rh(v[0], u), BULL=rh(med, u), XBULL=rh(v[-1], u)))

# ── the history vintages: the audited accounts from the first usable year ──
CYC = {"FR22": "se busca alinear los flujos de ingresos que son cíclicos", "FR28": "El negocio de Ferrovial está sujeto a ciclos económicos",
       "FR34": "El negocio de Ferrovial está sujeto a ciclos económicos"}
WHY = {"FR22": "A través de sus cuatro divisiones de negocio, Ferrovial desarrolla su modelo de negocio",
       "FR28": "Autopistas: Desarrollo, financiación y explotación de autopistas de peaje.", "FR34": "Autopistas: Desarrollo, financiación y explotación de autopistas de peaje."}
ocf = {"FR22": row("FR22", "Flujo de operaciones", 2)[0], "FR28": row("FR28", "Flujo de operaciones", 2)[0], "FR34": row("FR34", "Flujo de operaciones sin IS", 2)[0]}
ncash = {k: row(k, "Deuda neta ex-proyectos Infra", 2)[0] for k in ("FR22", "FR28", "FR34")}
ocf_label = {"FR22": "operating cash flow outside infrastructure projects", "FR28": "operating cash flow outside infrastructure projects",
             "FR34": "operating cash flow outside infrastructure projects, before income tax"}
PM = {y: round(f["pretax"][0] / f["sales"][0] * 100, 2) for y, f in ((2014, F14), (2015, F15), (2016, F16))}
vintages = []
for y, k, also in ((2014, "FR22", ["FR20"]), (2015, "FR28", ["FR26", "FR22"]), (2016, "FR34", ["FR32", "FR28", "FR22"])):
    ys = range(2014, y + 1)
    f = {2014: F14, 2015: F15, 2016: F16}
    ex = {str(z): excluded_note(z, {2015: T15, 2016: T16}[z], f[z]["eps"][0], net[z]) for z in ys if z > 2014}
    vintages.append(dict(
        published=SOURCES[k]["published"], source=k, also_sources=also, kind=f"FY{y} accounts", eps_normalized={"2014": 0.55}, eps_excluded=ex,
        eps_reported={str(z): f[z]["eps"][0] for z in ys}, one_off_tests={"2014": T14},
        normalization="IFRS basic EPS, equal to the diluted, as first reported; the history starts after 2013, the last of the years out before it "
                      "(2009 a loss; 2010 to 2013 fail the one-off test on listed gains)",
        revenue_b={str(z): round(f[z]["sales"][0] / 1000, 4) for z in ys}, revenue_note="importe neto de la cifra de negocios, each year from its own interim form",
        shares_m={str(z): SH[z] for z in ys}, shares_note="average shares for basic EPS, millions, less treasury shares; no dilution",
        groups=G[y], groups_basis=f"FY{y % 100:02d} segment sales ({SOURCES[k]['title'].split(' (')[0].split(', ')[1]}), before other and eliminations",
        prev_fy_sales_growth=round(pct(*f[y]["sales"]), 1), fy_label=f"FY{y % 100:02d}", check_year=2014, prev_fy_pretax_margin=PM[2014],
        tax_rate=round(-F14["tax"][0] / F14["pretax"][0], 4), words_from=f"FY{y} accounts", why_quotes=[quote(k, WHY[k]), quote(k, CYC[k])],
        ocf_b=ocf[k] / 1000, ocf_label=ocf_label[k], net_cash_b=ncash[k] / 1000))

# ── the flexible dividend: what the company guaranteed for each right, the last two together the year's rate ──
divs, amounts = [], []
MES = dict(zip("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(), range(1, 13)))
for k in ("FR38", "FR39", "FR40", "FR41", "FR42", "FR43", "FR44", "FR45"):
    m = re.search(r"es de (0,\d{3}) euros brutos por derecho", norm(TXT[k]))
    q = quote(k, m[0])
    x = re.search(r"(\d+) de (\w+) de (\d{4})\. Comienzo del periodo de negociación de(?: los)? derechos", norm(TXT[k]))
    quote(k, x[0])
    amounts.append(num(m[1]))
    divs.append(dict(published=SOURCES[k]["published"], source=k, amount=amounts[-1], ex_date=f"{x[3]}-{MES[x[2]]:02d}-{int(x[1]):02d}", quote=q,
                     annual=round(sum(amounts[-2:]), 3) if len(amounts) > 1 else None,
                     note="a holder chose new shares, the market price of the right, or this cash price from the company"))
programs = []
for k, n, e in (("FR46", "25.672.859", 350), ("FR47", "18.000.000", 250), ("FR48", "19.000.000", 275), ("FR49", "19.000.000", 275)):
    quote(k, n)
    q = quote(k, re.search(r"Programa de Recompra(?: será de)?:? ?(?:será de )?%d millones de euros" % e, norm(TXT[k]))[0])
    programs.append(dict(published=SOURCES[k]["published"], source=k, text=f"a buyback programme of up to {num(n) / 1e6:.1f} million shares or €{e}M, for a capital reduction", quote=q))
notes = []
for k, repl, text, q in (
        ("FR50", None, "Ferrovial offered A$1.35 a share in cash for all of Broadspectrum Ltd, an Australian services company, about €490M",
         "a un precio en efectivo de 1,35 dólares australianos por acción"),
        ("FR51", "FR50", "Ferrovial raised its offer for Broadspectrum to A$1.50 a share, about €515M",
         "ha incrementado el precio efectivo de dicha oferta a 1,50 dólares australianos por acción"),
        ("FR52", "FR51", "holders of 59.26% of Broadspectrum accepted Ferrovial's offer, above its 50.01% minimum",
         "ha recibido aceptaciones por el 59,26% de las acciones de la compañía Broadspectrum"),
        ("FR53", "FR52", "holders of 92.05% of Broadspectrum accepted Ferrovial's offer, and it will buy out the rest",
         "ha recibido aceptaciones por el 92,05% de las acciones de la compañía Broadspectrum")):
    n = dict(published=SOURCES[k]["published"], source=k, kind="offer", text=text, quote=quote(k, q))
    if repl:
        n["replaces"] = repl
    notes.append(n)

# ── the themes, read on the accounts' own words ──
reads = []


def none_of(k, words):
    for w in words:
        assert not re.search(w, TXT[k], re.I), (k, w)


none_of("FR22", [r"\bnube\b", r"cloud", r"comercio electr[oó]nico", r"e-commerce", r"streaming", r"transici[oó]n energ"])
none_of("FR28", [r"cloud", r"comercio electr[oó]nico", r"e-commerce", r"streaming"])
none_of("FR34", [r"cloud", r"comercio electr[oó]nico", r"e-commerce", r"streaming"])
ENER = {k: quote(k, "transición energética o la pérdida de biodiversidad") and quote(k, "identificar nuevas oportunidades y modelos de negocio") for k in ("FR28", "FR34")}
nube = {"FR28": quote("FR28", "utilizando relojes inteligentes y servicios en la nube"), "FR34": quote("FR34", "solución basada en la nube")}
for k, y in (("FR22", 2014), ("FR28", 2015), ("FR34", 2016)):
    p, d = SOURCES[k]["published"], f"FY{y} accounts"
    reads += [dict(theme="CLOUD", published=p, source=k, doc=d, reading="out of scope, " + (
        f"the one mention is of a tool the group uses ('{nube[k]}')" if k in nube else "no mention of cloud services")),
        dict(theme="ECOMMERCE", published=p, source=k, doc=d, reading="out of scope, no mention of electronic commerce"),
        dict(theme="STREAMING", published=p, source=k, doc=d, reading="out of scope, no mention of streaming"),
        dict(theme="ENERGY_TRANSITION", published=p, source=k, doc=d,
             reading="out of scope, the segments are construction, services, toll roads and airports; none holds oil, gas or coal reserves or refines"
             + (f"; the accounts name the energy transition among the trends in which the group wants to '{ENER[k]}'" if k in ENER else ""))]

F["_doc"] = ("Ferrovial, S.A. (Bolsa de Madrid: FER; Yahoo FER.MC, euros): dated facts from documents registered with the CNMV, generated by "
             "retro/generators/fer/gen_fer.py and gen_fer_2014.py (retro/README.md, 'FER'). Never type a number here by hand.")
F["sources"].update(SOURCES)
F["prints"] += prints
F["history_vintages"] += vintages
F["dividends"] = divs
F.update(rule_t=rule_t, buyback_programs=programs, notes=notes, theme_reads=reads, company_names=[], splits=[], guides=[], restatements=[])
assert [p["published"] for p in F["prints"]] == sorted(p["published"] for p in F["prints"])
with open(FACTS, "w", encoding="utf-8") as fh:
    json.dump(F, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_fer_2014.json"), "w", encoding="utf-8") as fh:
    json.dump({os.path.join(DIR, {**F["sources"]}[k]["file"]): sorted(set(v)) for k, v in quotes.items() if v}, fh, ensure_ascii=False, indent=1)
for y, t, r in ((2013, T13, R13), (2014, T14, R14), (2015, T15, R15), (2016, T16, R16)):
    print(y, net[y], t, "| release:", r["benefits_m"], r["income_without_benefits_m"], r["kept"])
for f, v in rule_t.items():
    print(f, v["values"], v["thresholds"])
print({k: v for k, v in SH.items()}, [d["annual"] for d in divs], F16["eps"], PM, ocf, ncash)
