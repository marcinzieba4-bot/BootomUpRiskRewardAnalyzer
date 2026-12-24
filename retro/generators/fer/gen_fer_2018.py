#!/usr/bin/env python3
"""
Ferrovial, S.A. (Madrid: FER; Yahoo FER.MC, euros): the 2018-2021 facts, appended to the sheet that gen_fer.py and gen_fer_2014.py write
(retro/README.md, "FER 2018-2021"). Every figure is read from its labelled row and checked by arithmetic; every earlier fact is asserted unchanged.

    python3 retro/generators/fer/gen_fer_2018.py DIR --prepare   # once: DIR/<file>.pdf (and 18775.xhtml) -> DIR/<file>.txt
    python3 -I retro/generators/fer/gen_fer.py DIR               # the 2008-2013 sheet
    python3 -I retro/generators/fer/gen_fer_2014.py DIR          # 2014-2017
    python3 -I retro/generators/fer/gen_fer_2018.py DIR          # extends retro/facts/FER.json, writes DIR/checklist_fer_2018.json
    python3 -I retro/tools/verbatim.py DIR/checklist_fer_2018.json

DIR holds the earlier generators' documents, the new ones as <file>.pdf (SOURCES names them; the FY2020 accounts are the consolidated XHTML of
the register's ESEF package) and urls_2018.json (the links the register builds). A <file>.txt is the page layout, then the reading order.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FACTS = os.path.join(ROOT, "retro", "facts", "FER.json")
DIR = sys.argv[1]
BASE_SHA = "6b5d00b375d88af46360b2672d978ca73bb066f60bdbc8cf7b30bcde900e773f"      # the 2008-2017 facts as gen_fer_2014.py writes them
LAST_OLD = 53             # the last source of that sheet
AUD = "https://www.cnmv.es/portal/Consultas/ifa/listadoifa.aspx?id=0&nif=A81939209"
IFI = "https://www.cnmv.es/portal/consultas/ifi/listaifi.aspx?nif=A81939209"
HRL = "https://www.cnmv.es/portal/HR/ResultadoBusquedaHR.aspx?nif=A81939209"
OIR = "https://www.cnmv.es/portal/Otra-Informacion-Relevante/Resultado-OIR.aspx?nif=A81939209"
IPL = "https://www.cnmv.es/portal/Informacion-Privilegiada/Resultado-IP.aspx?nif=A81939209"
AFTER = "after the close: counted from the next trading day"
OPEN, DURING = "before the open", "during the session"

SOURCES = {}


def src(k, published, file, title, supports, when, listed_on, url=None):
    assert int(k[2:]) == LAST_OLD + 1 + len(SOURCES), k
    SOURCES[k] = dict(published=published, release_time=when, file=file + ".txt", listed_on=listed_on, title="Ferrovial, " + title, url=url,
                      supports=supports)


reg = lambda t, note=AFTER: f"registered with the CNMV {t} (Madrid), {note}"
acc = lambda d, mod="": f"the CNMV register's publication date {d} (no time){mod}: counted from the next trading day"
half = lambda y, n: f"informacion financiera intermedia, II semestre de {y} (register no. {n})"
src("FR54", "2018-03-01", "2H17", half(2017, 2018027230), "2017's EPS and income statement", reg("2018-02-28 17:35"), IFI)
src("FR55", "2018-03-01", "262344", "FY 2017 Results (presentation, relevant fact no. 262344)", "2017's order book", reg("2018-02-28 17:50"), HRL)
src("FR56", "2018-03-01", "17387", "cuentas anuales 2017 (audited annual accounts, CNMV register no. 17387)",
    "2017's net result, share count, one-off items, segments, like-for-like growth and traffic", acc("2018-02-28"), AUD,
    "https://www.cnmv.es/AUDITA/2017/17387.pdf")
src("FR57", "2018-05-11", "1Q18", "Resultados enero-marzo 2018 (register no. 2018062340)", "the first quarter of 2018", reg("2018-05-10 17:34"), IFI)
src("FR58", "2018-07-27", "1H18", "informe de gestion intermedio, junio 2018 (register no. 2018090832)", "the first half of 2018", reg("2018-07-26 17:33"), IFI)
src("FR59", "2018-10-31", "3Q18", "Resultados enero-septiembre 2018 (register no. 2018125710)", "the first nine months of 2018", reg("2018-10-30 17:45"), IFI)
src("FR60", "2019-03-01", "2H18", half(2018, 2019026724), "2018's EPS and income statement, and 2017's without Services", reg("2019-02-28 18:37"), IFI)
src("FR61", "2019-03-01", "275520", "FY 2018 Results (presentation, relevant fact no. 275520)", "2018's order book and traffic, public before the accounts",
    reg("2019-02-28 19:33"), HRL)
src("FR62", "2019-03-04", "17880", "cuentas anuales 2018 (audited annual accounts, CNMV register no. 17880)",
    "2018's net result, share count, one-off items and like-for-like growth", acc("2019-03-01"), AUD, "https://www.cnmv.es/AUDITA/2018/17880.pdf")
src("FR63", "2019-05-08", "1Q19", "Resultados enero-marzo 2019 (register no. 2019059496)", "the first quarter of 2019", reg("2019-05-07 17:47"), IFI)
src("FR64", "2019-07-31", "1H19", "informe de gestion intermedio, junio 2019 (register no. 2019091840)", "the first half of 2019", reg("2019-07-30 17:59"), IFI)
src("FR65", "2019-10-31", "3Q19", "Resultados enero-septiembre 2019 (register no. 2019120982)", "the first nine months of 2019", reg("2019-10-30 17:31"), IFI)
src("FR66", "2020-02-28", "2H19", half(2019, 2020024885), "2019's EPS and income statement", reg("2020-02-27 17:42"), IFI)
src("FR67", "2020-02-28", "o462", "FY 2019 Results (presentation, other relevant information no. 462)",
    "2019's order book, traffic and the gain on Ausol, public before the accounts", reg("2020-02-27 17:51"), OIR)
src("FR68", "2020-03-05", "18333", "cuentas anuales 2019 (audited annual accounts, CNMV register no. 18333)",
    "EPS from continuing operations of 2019 and 2018, 2019's share count, one-off items and like-for-like growth",
    acc("2020-02-28", " and the PDF's modification 2020-03-04"), AUD, "https://www.cnmv.es/AUDITA/2019/18333.pdf")
src("FR69", "2020-05-08", "1Q20", "Resultados enero-marzo 2020 (register no. 2020052431)", "the first quarter of 2020", reg("2020-05-07 17:39"), IFI)
src("FR70", "2020-07-31", "1H20", "informe de gestion intermedio, junio 2020 (register no. 2020085441)", "the first half of 2020", reg("2020-07-30 17:35"), IFI)
src("FR71", "2020-10-30", "3Q20", "Resultados enero-septiembre 2020 (register no. 2020114837)", "the first nine months of 2020", reg("2020-10-29 17:40"), IFI)
src("FR72", "2021-02-26", "2H20", half(2020, 2021025421), "2020's EPS and income statement", reg("2021-02-25 17:44"), IFI)
src("FR73", "2021-02-26", "o7409", "Resultados enero-diciembre 2020 (other relevant information no. 7409)",
    "2020's order book, traffic and like-for-like growth", reg("2021-02-25 17:52"), OIR)
src("FR74", "2021-03-01", "18775", "cuentas anuales 2020 (audited annual accounts, CNMV register no. 18775, the consolidated XHTML)",
    "2020's net result, share count, one-off items and segments", acc("2021-02-26"), AUD)
src("FR75", "2021-05-07", "o9263", "Resultados enero-marzo 2021 (other relevant information no. 9263)", "the first quarter of 2021", reg("2021-05-06 17:45"), OIR)
src("FR76", "2021-07-28", "1H21", "informe de gestion intermedio, junio 2021 (register no. 2021102786)", "the first half of 2021", reg("2021-07-27 18:00"), IFI)
src("FR77", "2021-10-29", "o12438", "Resultados enero-septiembre 2021 (other relevant information no. 12438)", "the first nine months of 2021",
    reg("2021-10-28 17:36"), OIR)
FLEX = "Ferrovial Dividendo Flexible, documento informativo ({} no. {})"
RF, OR_, IP_ = "relevant fact", "other relevant information", "inside information"
for k, pub, f, t, note in (
        ("FR78", "2018-05-11", "265498", "2018-05-11 08:27", OPEN), ("FR79", "2018-10-31", "271047", "2018-10-30 18:19", AFTER),
        ("FR80", "2019-05-08", "277861", "2019-05-07 20:17", AFTER), ("FR81", "2019-10-31", "283119", "2019-10-30 18:29", AFTER),
        ("FR82", "2020-05-07", "o2093", "2020-05-07 16:54", DURING), ("FR83", "2020-10-30", "o5387", "2020-10-29 17:50", AFTER),
        ("FR84", "2021-05-07", "o9268", "2021-05-06 17:56", AFTER), ("FR85", "2021-10-29", "o12447", "2021-10-28 17:46", AFTER)):
    src(k, pub, f, FLEX.format(OR_ if f[0] == "o" else RF, f.strip("o")), "the cash price guaranteed for each free allotment right", reg(t, note),
        OIR if f[0] == "o" else HRL)
for k, pub, f, t, note in (("FR86", "2018-05-11", "265501", "2018-05-11 08:33", OPEN), ("FR87", "2019-05-08", "277862", "2019-05-07 20:20", AFTER),
                           ("FR88", "2020-02-28", "o490", "2020-02-27 19:24", AFTER), ("FR89", "2021-02-26", "o7449", "2021-02-25 21:00", AFTER)):
    src(k, pub, f, f"Programa de recompra de acciones ({OR_ if f[0] == 'o' else RF} no. {f.strip('o')})", "the buyback programme's maximum", reg(t, note),
        OIR if f[0] == "o" else HRL)
for k, pub, f, t, note, title in (
        ("FR90", "2018-04-27", "264777", "2018-04-26 20:26", AFTER, "provision por el contrato de Birmingham"),
        ("FR91", "2018-10-16", "270505", "2018-10-16 08:23", OPEN, "posible desinversion de Servicios"),
        ("FR92", "2018-12-13", "272463", "2018-12-13 13:29", DURING, "venta de autopistas griegas"),
        ("FR93", "2019-02-28", "275263", "2019-02-27 17:58", AFTER, "clasificacion de Servicios"),
        ("FR94", "2019-06-14", "279157", "2019-06-14 08:25", OPEN, "venta del 65% de Ausol"),
        ("FR95", "2019-12-04", "284125", "2019-12-03 18:37", AFTER, "cierre de la venta de Ausol"),
        ("FR96", "2019-12-23", "285192", "2019-12-23 06:44", OPEN, "venta de Broadspectrum"),
        ("FR97", "2020-06-30", "o3071", "2020-06-30 08:01", OPEN, "cierre de la venta de Broadspectrum"),
        ("FR98", "2020-09-15", "o4414", "2020-09-14 17:38", AFTER, "venta de autopistas portuguesas"),
        ("FR99", "2021-07-27", "i1005", "2021-07-27 08:06", OPEN, "venta de Medioambiente"),
        ("FR100", "2021-10-26", "i1111", "2021-10-26 12:37", DURING, "oferta por IRB Infrastructure Developers"),
        ("FR101", "2021-10-28", "o12418", "2021-10-28 10:47", DURING, "venta del negocio de conservacion"),
        ("FR102", "2021-12-01", "o13006", "2021-12-01 12:55", DURING, "cierre de la venta de Medioambiente"),
        ("FR103", "2021-12-29", "o13419", "2021-12-29 12:08", DURING, "cierre de la compra en IRB")):
    kind, lst = (OR_, OIR) if f[0] == "o" else (IP_, IPL) if f[0] == "i" else (RF, HRL)
    src(k, pub, f, f"{title} ({kind} no. {f.strip('oi')})", title, reg(t, note), lst)

if "--prepare" in sys.argv:
    for s in SOURCES.values():
        base = os.path.join(DIR, s["file"][:-4])
        if os.path.exists(base + ".xhtml"):
            with open(base + ".xhtml", encoding="utf-8") as fh:
                t = re.sub(r'data:[\w/+.;-]*base64,[A-Za-z0-9+/=\s]+', "", fh.read())
            with open(base + ".ent.htm", "w", encoding="ascii") as fh:       # html2rows.py reads single-byte text: entities keep the accents
                fh.write(t.encode("ascii", "xmlcharrefreplace").decode())
            subprocess.run([sys.executable, "-I", os.path.join(ROOT, "retro", "tools", "html2rows.py"), base + ".ent.htm"], check=True, capture_output=True)
            with open(base + ".ent.rows.txt", encoding="utf-8") as fh:
                text = fh.read()
        else:
            text = "\f".join(subprocess.run(["pdftotext", *o, base + ".pdf", "-"], check=True, capture_output=True, text=True).stdout for o in (["-layout"], []))
        with open(base + ".txt", "w", encoding="utf-8") as fh:
            fh.write(text)
    sys.exit(f"{len(SOURCES)} documents converted")

URLS = json.load(open(os.path.join(DIR, "urls_2018.json"), encoding="utf-8"))
for s in SOURCES.values():
    s["url"] = s["url"] or URLS[s["file"][:-4]]

# ── the 2008-2017 sheet, unchanged ──
with open(FACTS, encoding="utf-8") as fh:
    F = json.load(fh)
OLD = {"prints": 20, "history_vintages": 4, "dividends": 8, "buyback_programs": 4, "notes": 4, "theme_reads": 12}
if len(F["prints"]) > OLD["prints"]:              # a second run: back to the sheet as gen_fer_2014.py leaves it
    F["sources"] = {k: v for k, v in F["sources"].items() if int(k[2:]) <= LAST_OLD}
    for k, n in OLD.items():
        F[k] = F[k][:n]
assert {k: len(F[k]) for k in OLD} == OLD, {k: len(F[k]) for k in OLD}
_sha = hashlib.sha256(json.dumps({k: v for k, v in F.items() if k != "_doc"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert _sha == BASE_SHA, ("the 2008-2017 facts changed", _sha)

norm = lambda s: re.sub(r"\s+", " ", s)
TXT = {k: open(os.path.join(DIR, s["file"]), encoding="utf-8", errors="replace").read() for k, s in SOURCES.items()}
NTXT = {k: norm(t) for k, t in TXT.items()}
quotes = {k: [] for k in TXT}


def quote(k, s):
    """S, which must stand word for word in document K (whitespace collapsed)."""
    assert norm(s) in NTXT[k], (k, s)
    quotes[k].append(s)
    return s


def find(k, pattern):
    """The groups of PATTERN's first match in document K (whitespace collapsed), kept as a quotation."""
    m = re.search(pattern, NTXT[k])
    assert m, (k, pattern)
    quotes[k].append(m[0])
    return m


def num(s):
    """A Spanish figure: 1.269 is a thousand and more, 0,97 a decimal, -x, - x or (x) negative."""
    neg = s[0] in "-(–"
    v = float(s.strip("-()–+% ").replace(".", "").replace(",", "."))
    return -v if neg else v


def eng(s):
    """A figure of an English presentation, or of a row that the Spanish report sets in the English style."""
    return float(s.strip("+%").replace(",", ""))


NUM = r"(\(?[-+–]?\d[\d.]*(?:,\d+)?\)?)"


def row(k, label, n, after=None, span=None):
    """The N figures after LABEL (a table row; the page may set another column beside it), the first in document K after AFTER, within SPAN."""
    t = TXT[k]
    if after is not None:
        i = t.index(after) if isinstance(after, str) else after
        t = t[i:i + span if span else None]
    m = re.search(r"(?:^|(?<=\s))" + re.escape(label) + r"(?:\s*\*+|\s*\(\*+\))?[ |]+" + r"[ |]+".join([NUM + r" ?%?"] * n) + r"(?=\s|\||$)", t, re.M)
    assert m, (k, label, "no such row")
    quotes[k].append(m[0].strip())
    return [num(x) for x in m.groups()]


pct = lambda a, b: (a / b - 1) * 100
near = lambda a, b, tol=0.06: abs(a - b) <= tol


def form(k, fy, percent):
    """The interim form's consolidated income statement: the full year and the year before, EUR million; EPS as printed. PERCENT: the old
    form, with a percentage beside each amount; the new one prints the second half and the year, this year and the last."""
    t = TXT[k]
    assert re.search(r"FECHA DE CIERRE DEL PERI[OÓ]DO\s+31/12/%d" % fy, t), (k, fy)

    def code(c, want):
        for m in re.finditer(r"^[^\n]*\s%d((?:\s+\(?-?[\d.]+(?:,\d+)?\)?)+)\s*$" % c, t, re.M):
            v = [num(x) for x in m[1].split()]
            if len(v) == want:
                quotes[k].append(norm(m[0]).strip())
                return v
        raise AssertionError((k, c))
    out, w, i, j = {}, (8 if percent else 4), (4 if percent else 2), (6 if percent else 3)
    for name, c in (("sales", 1205), ("amort", 1211), ("impair", 1214), ("ebit_after", 1245), ("pretax", 1265), ("tax", 1270)) + (() if percent else (("disp", 1216),)):
        v = code(c, w)
        out[name] = [v[i] / 1000, v[j] / 1000]
    if not percent:                    # the new form prints impairments and disposals on two lines
        out["impair"] = [out["impair"][x] + out["disp"][x] for x in (0, 1)]
    v = code(1300, w)
    out["net"] = [v[i] / 1000, v[j] / 1000]
    b, d = code(1290, 4), code(1295, 4)
    assert b[-2:] == d[-2:], (k, "basic and diluted differ")
    out["eps"] = [b[-2], b[-1]]
    out["re"] = [out["ebit_after"][x] - out["impair"][x] for x in (0, 1)]
    out["rbe"] = [out["re"][x] - out["amort"][x] for x in (0, 1)]       # amortisation is printed negative
    if not percent:
        out["seg"] = {n: (lambda v: [v[0] / 1000, v[1] / 1000])(code(c, 4)) for n, c in (("Construction", 2221), ("Toll roads", 2222), ("Airports", 2223))}
    return out


def test(net, benefits, charges):
    b, c = sum(benefits.values()), sum(charges.values())
    without = net - b
    return dict(benefits_m=round(b, 1), charges_m=round(c, 1), income_without_benefits_m=round(without, 1), income_without_all_m=round(net - b - c, 1),
                kept=net > 0 and not b > without and not -c > net, kept_if_netted=net > 0 and not (b + c) > net - (b + c))


F17, F18, F19, F20 = form("FR54", 2017, True), form("FR60", 2018, False), form("FR66", 2019, False), form("FR72", 2020, False)
assert (F17["eps"], F18["eps"], F19["eps"], F20["eps"]) == ([0.62, 0.51], [-0.61, 0.62], [0.35, -0.61], [-0.57, 0.35])
NETROW = r"Resultado neto atribuible a la sociedad dominante"
net = {2017: 454.0, 2018: -448.0, 2019: 268.0, 2020: -410.0}
for y, f in ((2017, F17), (2018, F18), (2019, F19), (2020, F20)):
    assert round(f["net"][0]) == net[y], (y, f["net"])

# ── 2017: notes 2.5 to 2.8, line by line, against the accounts' own list ──
A17 = "IMPACTOS NO RECURRENTES (MILLONES DE EUROS)"
quote("FR56", "El resultado neto del ejercicio alcanza los 454 millones de euros")
q17 = [quote("FR56", s) for s in ("Norte Litoral, que asciende a 48 millones de euros (56 millones de euros en resultado neto)",
                                  "Algarve, que asciende a 42 millones de euros (42 millones de euros en resultado neto)",
                                  "infraestructuras de 25 millones de euros (17 millones en resultado neto)",
                                  "Manresa (AUTEMA) por importe de -29 millones de euros",
                                  "Dotación de otros deterioros por -10 millones de euros (-7 millones en resultado neto)",
                                  "(+48 millones de euros netos atribuibles a Ferrovial)")]
last_m = lambda q: float(re.findall(r"(-?\+?\d+) millones", q)[-1])
deriv17 = row("FR56", "Impacto por derivados financieros (nota 2.6)", 4, A17)
hah17 = row("FR56", "Impactos no recurrentes HAH (nota 2.7)", 4, A17)
usa17 = row("FR56", "Reforma fiscal Estados Unidos (nota 2.8)", 4, A17)
tax17 = row("FR56", "Otros impactos fiscales no recurrentes (nota 2.8)", 4, A17)
div17 = row("FR56", "Desinversión, desconsolidación y deterioro de proyectos (nota 2.5)", 4, A17)
tot17 = row("FR56", "Total", 4, A17)
b17 = {"Norte Litoral toll road": last_m(q17[0]), "Algarve toll road": last_m(q17[1]), "HAH's derivatives at fair value": hah17[1],
       "the US tax rate cut on deferred taxes": usa17[1], "derivatives": deriv17[1], "Euroscut Azores toll road's impairment, reversed": last_m(q17[2])}
c17 = {"Autema toll road, impairment": last_m(q17[3]), "other impairments, mainly in Services": last_m(q17[4]), "tax items of earlier years": tax17[1]}
assert last_m(q17[5]) == hah17[1]
assert tot17[1] == 173 and abs(sum(b17.values()) + sum(c17.values()) - tot17[1]) <= 4, (sum(b17.values()) + sum(c17.values()), tot17)   # 'fundamentalmente': 4 unlisted in note 2.5
assert abs(last_m(q17[0]) + last_m(q17[1]) + last_m(q17[2]) + last_m(q17[3]) + last_m(q17[4]) - div17[1]) == 4
T17 = test(net[2017], b17, c17)
assert T17["kept"] and T17["benefits_m"] == 220 and T17["benefits_m"] + 4 < T17["income_without_benefits_m"] - 4

# ── 2018: a loss on the one EPS line that its own accounts print for the group; no line for continuing operations ──
quote("FR62", "dando lugar" if "dando lugar" in NTXT["FR62"] else "774 millones de euros")
T18 = test(net[2018], {}, {})
q18 = [quote("FR62", s) for s in ("Resultado básico/diluido por acción (euros)", "Provisión de valor razonable de -774 millones de euros")]
assert not re.search(r"por acci[oó]n actividades continuadas", NTXT["FR62"], re.I) and re.search(r"por acción actividades discontinuadas", NTXT["FR62"], re.I)
# its one-off items in continuing operations: the FY2018 accounts' note 2.5 and list
q18c = [quote("FR62", s) for s in ("Plusvalía por la desinversión de las autopistas griegas Ionian Roads y Central Greece por importe de 84 millones de euros (80 millones de euros en el Resultado Neto)",
                                   "por importe de 10 millones de euros (4 millones en el Resultado Neto)")]
A18 = "IMPACTOS NO RECURRENTES (Millones de euros)"
b18 = {"Greek toll roads": last_m(q18c[0]), "a Budimex subsidiary": last_m(q18c[1]), "other disposals": row("FR62", "Otras plusvalías", 4)[3],
       "tax items of earlier years": row("FR62", "Otros impactos fiscales no recurrentes (Nota 2.8)", 4, A18)[1],
       "derivatives": row("FR62", "Impacto por derivados financieros (Nota 2.6)", 4, A18)[1]}
c18 = {"Autema toll road, impairment": row("FR62", "Autema", 4, "Resultado por plusvalías y")[3], "HAH": row("FR62", "Impactos no recurrentes HAH (Nota 2.7)", 4, A18)[1],
       "other items": row("FR62", "Otros impactos", 4, A18)[1]}
disc18 = row("FR62", "Impactos no recurrentes actividades discontinuadas", 4, A18)[1]
tot18 = row("FR62", "TOTAL", 4, A18)[1]
assert abs(sum(b18.values()) + sum(c18.values()) + disc18 - tot18) <= 1.5, (b18, c18, disc18, tot18)

# ── 2019: the first accounts that print EPS from continuing operations, for 2019 and 2018 ──
i19 = TXT["FR68"].index("RESULTADO BÁSICO/DILUIDO TOTAL POR ACCIÓN")
sh19 = row("FR68", "Nª medio acciones para determinar bª básico por acción", 2)
find("FR68", r"RESULTADO BÁSICO POR ACCIÓN ACTIVIDADES CONTINUADAS \(EUROS\)")
two = [[num(x) for x in m] for m in re.findall(r" {8,}(-?\d[\d.]*(?:,\d+)?) +(-?\d[\d.]*(?:,\d+)?) *$", TXT["FR68"][i19 - 400:i19 + 2600], re.M)]
ctn = [v for v in two if v in ([0.61, 0.61], [448.0, 449.0], [0.35, -0.61], [-0.27, -1.16])]
assert ctn == [[0.35, -0.61], [448.0, 449.0], [0.61, 0.61], [-0.27, -1.16]], two
E19C, E18C, N19C, N18C = 0.61, 0.61, 448.0, 449.0
assert near(N18C / sh19[1] * 1000, E18C, 0.006) and near(N19C / sh19[0] * 1000, E19C, 0.006)
A19 = "IMPACTOS NO RECURRENTES (Millones de euros)"
b19 = {"Ausol toll road, 65%": row("FR68", "Desinversión 65% Autopista del Sol (Nota 2.5)", 4, A19)[1], "derivatives": row("FR68", "Impacto por derivados financieros (Nota 2.6)", 4, A19)[1],
       "HAH's derivatives at fair value": row("FR68", "Impactos no recurrentes HAH (Nota 2.7)", 4, A19)[1], "tax items of earlier years": row("FR68", "Otros impactos fiscales no recurrentes", 4, A19)[1]}
c19 = {"other disposals and impairments, net": row("FR68", "Desinversión, desconsolidación y deterioro de proyectos (Nota 2.5)", 4, A19)[1], "other items": row("FR68", "Otros impactos", 4, A19)[1]}
disc19, tot19 = row("FR68", "Impactos no recurrentes actividades discontinuadas", 4, A19)[1], row("FR68", "TOTAL", 4, A19)[1]
assert abs(sum(b19.values()) + sum(c19.values()) + disc19 - tot19) <= 1.5
T18C, T19C, T19 = test(N18C, b18, c18), test(N19C, b19, c19), test(net[2019], b19, {**c19, "discontinued operations": disc19})
assert T18C["kept"] and not T19C["kept"] and not T19["kept"], (T18C, T19C, T19)
r19 = find("FR67", r"€474mn Ausol Capital gain \(net\)")[0]
R19 = dict(source="FR67", quotes=[r19], **test(net[2019], {"Ausol toll road, 65%": 474.0}, {}))

# ── 2020: a loss on both lines ──
A20 = "Impactos no recurrentes | Rdo. antes impuestos"
e20 = [row("FR74", "Resultado básico por acción (euros)", 2), row("FR74", "Resultado básico por acción Actividades Continuadas (euros)", 2)]
assert e20 == [[-0.57, 0.35], [-0.50, 0.61]], e20
T20 = test(net[2020], {}, {})
quote("FR74", "El resultado neto del ejercicio es -410 millones de euros")

# ── the cumulative figures of every period from January 2017 on ──
P = {}
S_OLD = {k: v for k, v in ((p["quarter"], p["raw"]) for p in F["prints"] if "raw" in p)}
for q in (1, 2, 3):
    r = S_OLD[f"Q{q} 2017"]
    P[(2017, q)] = dict(source=None, sales=r["sales_ytd"], rbe=r["rbe_ytd"], re=r["re_ytd"], np=r["np_ytd"], order=r["order_book"])


def income(k, ex16=False):
    """The income statement table of a results report: sales, EBITDA, depreciation, impairments and disposals, net profit. EX16: 2019's
    reports, which set EBITDA before IFRS 16 against 2018's."""
    m = re.search(r"(?:CIFRA DE VENTAS|(?<![\w])VENTAS) {3,}\d\.\d{3} +\d\.\d{3}(?=\s)", TXT[k])
    at = m.start()
    g = lambda label, n=2: row(k, label, n, at, 6500)
    s = g("CIFRA DE VENTAS" if m[0].startswith("CIFRA") else "VENTAS")
    am, im, n = g("Amortización de inmovilizado"), g("Deterioros y enajenación de inmovilizado"), g("RESULTADO DEL EJERCICIO")
    label = next(x for x in ("RBE ex-NIIF 16", "RBE Ex NIIF 16") if re.search(re.escape(x) + r" {3,}", TXT[k])) if ex16 else "RBE"
    r = g(label)
    e = [r[i] - abs(am[i]) for i in (0, 1)]
    ra = g("RE", 2)                                     # after impairments and disposals
    if ex16:                                            # depreciation includes IFRS 16's: the operating result is the printed one
        full = row(k, "RBE", 1, at, 6500)[0]
        assert abs(full - abs(am[0]) + im[0] - ra[0]) <= 1.01, (k, full, am, im, ra)
        e = [ra[i] - im[i] for i in (0, 1)]
        assert abs(r[1] - abs(am[1]) - e[1]) <= 1.01
    else:
        assert all(abs(e[i] + im[i] - ra[i]) <= 1.51 for i in (0, 1)), (k, e, im, ra)
    return s, r, e, n


def period(y, q, k, inc, order, traffic, comparable):
    P[(y, q)] = dict(source=k, sales=inc[0], rbe=inc[1], re=inc[2], np=inc[3], order=order, traffic=traffic, comparable=comparable)


for q, k, ex in ((1, "FR57", "Ventas ex-BMH"), (2, "FR58", "Ventas ex-BHM"), (3, "FR59", "Ventas ex-BHM")):
    inc = income(k)
    v = row(k, ex, 4)                      # like-for-like growth, before the Birmingham contract's provision, as the report states it
    assert near(pct(v[0], v[1]), v[2]) and abs(v[0] - inc[0][0]) < 30, (k, v, inc[0])
    km = row(k, "ETR 407 (Km recorridos 000)", 2)
    period(2018, q, k, inc, row(k, "Cartera de Construcción", 2)[0], km[1], v[3])
    for f in ("sales", "rbe", "re"):       # the year-ago column is the 2017 report's own figure
        assert near(P[(2018, q)][f][1], P[(2017, q)][f][0], 1.01), (k, f, P[(2018, q)][f], P[(2017, q)][f])


def vkt(k):
    """The 407 ETR's kilometres, in millions, this year and last, with the stated change; some reports set the row in the English style."""
    m = re.search(r"VKTs \(mn\)[ |]+([\d.,]+) +([\d.,]+) +([-+]?[\d.,]+)%", TXT[k])
    quotes[k].append(m[0])
    st = float(m[3].replace(",", "."))
    v = [num(m[i]) if "," in m[i] or re.fullmatch(r"\d\.\d{3}|\d+", m[i]) else float(m[i]) for i in (1, 2)]
    assert near(pct(*v), st, 0.16), (k, v, st)            # stated on unrounded kilometres
    return st


BOOK = r"[Cc]artera (?:se situó en|alcanzó (?:los|máximos históricos de)) ([\d.]+) millones de euros"
for y, q, k, x16, lfl in ((2019, 1, "FR63", True, r"En términos comparables, las ventas se incrementaron un ([+-][\d,]+)%"),
                          (2019, 2, "FR64", True, r"Las ventas consolidadas alcanzaron [\d.]+ millones de euros \(([+-][\d,]+)% en términos comparables\)"),
                          (2019, 3, "FR65", True, None),
                          (2020, 1, "FR69", False, r"Ventas: [\d.]+ millones de euros \(([+-][\d,]+)% comparable\)"),
                          (2020, 2, "FR70", False, r"Ventas se mantuvieron en [\d.]+ millones de euros \(([+-][\d,]+)% comparable\)"),
                          (2020, 3, "FR71", False, r"Ventas: [\d.]+ millones de euros \(([+-][\d,]+)% comparable\)"),
                          (2021, 1, "FR75", False, r"Ventas se mantuvieron en [\d.]+ millones de euros \(([+-][\d,]+)% comparable\)"),
                          (2021, 2, "FR76", False, r"Ventas alcanzaron [\d.]+ millones de euros \(([+-][\d,]+)% comparable\)"),
                          (2021, 3, "FR77", False, r"Ventas alcanzaron [\d.]+ millones de euros \(([+-][\d,]+)% comparable\)")):
    inc = income(k, x16)
    book = num(find(k, BOOK)[1]) if (y, q) not in ((2021, 1), (2021, 2)) else next(
        num(m[1]) for m in re.finditer(r"Cartera\* +([\d.]+) +10\.129 ", TXT[k]) if not quotes[k].append(m[0].strip()))
    period(y, q, k, inc, book, vkt(k), num(find(k, lfl)[1]) if lfl else None)
if True:                                                 # nine months of 2019: no document states the group's like-for-like growth
    quote("FR65", "Ventas consolidadas: 4.292 millones de euros (-0,2%)")
    assert not re.search(r"4\.292 millones de euros \([^)]*comparable", NTXT["FR65"])

# the full years: the interim form, with the order book of the day's presentation or report, and the figures of the accounts
en2 = lambda k, label: re.search(re.escape(label) + r" +([\d,]+) +([-+]?[\d.]+)%", TXT[k])
ob = {}
for y, k, lab in ((2017, "FR55", "Order book"), (2018, "FR61", "Order book"), (2019, "FR67", "Order book")):
    hits = [m for m in re.finditer(lab + r" +([\d,]+) +([-+]?[\d.]+)%", TXT[k])]
    want = {2017: 11145, 2018: 10965, 2019: 11424}[y]
    m = next(m for m in hits if eng(m[1]) == want)
    quotes[k].append(m[0])
    ob[y] = eng(m[1])
assert eng(find("FR56", r"Cartera de Construcción ([\d,]+) 22\.6%")[1]) == ob[2017] and row("FR62", "Cartera de Construcción", 2)[0] == ob[2018]
assert num(find("FR68", r"situó en ([\d.]+) millones de euros \(\+2,8% comparable\)")[1]) == ob[2019]
ob[2020] = num(find("FR73", r"La cartera alcanzó los ([\d.]+) millones de euros")[1])
km17 = [eng(x) for x in re.search(r"ETR 407 \(Km recorridos 000\) +([\d,]+) +([\d.]+)%", TXT["FR56"]).groups()]
quotes["FR56"].append(re.search(r"ETR 407 \(Km recorridos 000\) +[\d,]+ +[\d.]+%", TXT["FR56"])[0])
km18 = row("FR62", "ETR 407 (Km recorridos 000)", 2)
assert near(pct(km18[0], km17[0]), km18[1])
tr = {2017: km17[1], 2018: km18[1], 2019: vkt("FR68"), 2020: vkt("FR73")}
quote("FR61", "+1.4%"), quote("FR67", "-0.2%")
assert (tr[2018], tr[2019]) == (1.4, -0.2)


def total_row(k, a, b, decimal_point=False):
    """The 'Total' sales row A, B with its stated change and its stated like-for-like change."""
    for m in re.finditer(r"(?:Total|TOTAL) +([\d.,]+) +([\d.,]+) +([-+]?[\d.,]+)% +([-+]?[\d.,]+)%", TXT[k]):
        v = [float(x.replace(",", "")) if decimal_point else num(x) for x in m.groups()]
        if v[:2] == [a, b]:
            quotes[k].append(m[0])
            assert near(pct(a, b), v[2], 0.11), v
            return v[3]
    raise AssertionError((k, a, b))


lfl = {2017: total_row("FR56", 12208, 10759, True), 2018: total_row("FR62", 5737, 5152), 2019: total_row("FR68", 6054, 5737),
       2020: num(find("FR73", r"Ventas se mantuvieron en 6\.341 millones de euros \(([+-][\d,]+)% comparable\)")[1])}
for y, f in ((2017, F17), (2018, F18), (2019, F19), (2020, F20)):
    k = {2017: "FR54", 2018: "FR60", 2019: "FR66", 2020: "FR72"}[y]
    P[(y, 4)] = dict(source=k, sales=[round(x, 3) for x in f["sales"]], rbe=[round(x, 3) for x in f["rbe"]], re=[round(x, 3) for x in f["re"]],
                     np=[net[y], net[y - 1] if y > 2017 else 376.0], order=ob[y], traffic=tr[y] if y in (2018, 2019) else None, comparable=None)
# the forms against the reports: EBITDA and depreciation in EUR million
assert near(F17["rbe"][0], 932, 0.6) and near(F17["re"][0], 557, 0.6)
at18 = re.search(r"Revenues +5,737 +5,152", TXT["FR61"]).start()
pl18 = [[eng(x) for x in re.search(l + r" +(-?[\d,]+) +(-?[\d,]+)", TXT["FR61"][at18:]).groups()] for l in ("Revenues", "EBITDA", "Depreciation")]
assert all(near(F18["sales"][i], pl18[0][i], 0.6) and near(F18["rbe"][i], pl18[1][i], 1.01) and near(F18["amort"][i], pl18[2][i], 0.6) for i in (0, 1)), (F18, pl18)
m = re.search(r"EBITDA ex-IFRS 16 +(\d+) +(\d+)", TXT["FR67"])          # 2019: EBITDA before IFRS 16, the pair that the presentation sets side by side
quotes["FR67"].append(m[0])
ex19 = [float(m[1]), float(m[2])]
quote("FR67", re.search(r"EBITDA +121\b", TXT["FR67"])[0])
assert near(F19["rbe"][0], 121, 0.6) and near(F19["rbe"][1], ex19[1], 1.01), (F19["rbe"], ex19)
P[(2019, 4)]["rbe"] = ex19
inc20 = income("FR73")
assert all(near(F20[f][0], inc20[i][0], 1.01) for i, f in enumerate(("sales", "rbe", "re"))), (F20, inc20)

prints = []


def add_print(y, q, extra=None):
    p, k = P[(y, q)], P[(y, q)]["source"]
    raw = dict(months=3 * q, sales_ytd=p["sales"], rbe_ytd=p["rbe"], re_ytd=p["re"], np_ytd=p["np"], order_book=p["order"],
               order_book_prior=P[(y - 1, q)]["order"], traffic_pct=p["traffic"], comparable_pct=p["comparable"])
    if q > 1 and (y, q) != (2018, 4):
        b = P[(y, q - 1)]
        raw["before"] = {f + "_ytd": b[f] for f in ("sales", "rbe", "re", "np")}
        raw["before"]["source"] = b["source"] or {3: "FR37"}[q - 1]
    if (y, q) == (2018, 4):      # the form restates the year without Services and no document public that day restates the nine months: the year as a whole
        raw["whole_year"] = True
    out = dict(quarter=f"Q{q} {y}", fy=y, q=q, published=SOURCES[k]["published"], source=k, release_time=SOURCES[k]["release_time"],
               release=SOURCES[k]["published"], raw=raw, next_print=f"{'Q1' if q == 4 else 'Q' + str(q + 1)} {y + 1 if q == 4 else y} results")
    out.update(extra or {})
    prints.append(out)


m16 = [p for p in F["prints"] if p["quarter"] == "Q4 2016"][0]["raw"]["order_book"]
assert near(pct(ob[2017], m16), 22.6), (ob[2017], m16)
P[(2016, 4)] = dict(order=m16)
GN = ("Construction", "Toll roads", "Airports", "Services")
A = "La distribución de la cifra de ventas por segmentos y su"
s17 = {}
for n, lab in zip(GN, ("Construcción", "Autopistas", "Aeropuertos", "Servicios")):
    s17[n] = row("FR56", lab, 4, A)
G16 = {n: v for n, v, _ in F["history_vintages"][3]["groups"]}
G = {2017: [[n, s17[n][2] / 1000, round(pct(s17[n][2] / 1000, G16[n]), 1)] for n in GN]}
for g, n in zip(G[2017], GN):
    assert abs(g[2] - s17[n][3]) <= (6 if g[1] > 0.1 else 60), (g, s17[n])
for y, f in ((2018, F18), (2019, F19), (2020, F20)):
    G[y] = [[n, round(v[0] / 1000, 4), round(pct(*v), 1)] for n, v in f["seg"].items()]
SH = {2017: row("FR56", "Nª medio acciones para determinar bª básico por acción", 2)[0] / 1000}
two18 = re.search(r"determinar bª básico\s*\n[^\n]*?(\d{3}\.\d{3}) +(\d{3}\.\d{3})", TXT["FR62"])
quotes["FR62"].append(two18[0])
SH[2018], SH[2019] = num(two18[1]) / 1000, sh19[0] / 1000
v = row("FR74", "Número medio de acciones para determinar el beneficio básico por acción", 2)
SH[2020] = v[0] / 1000
assert num(two18[2]) / 1000 == SH[2017] and sh19[1] / 1000 == SH[2018] and v[1] / 1000 == SH[2019]
for y, f, coupon in ((2017, F17, 0), (2018, F18, 0), (2019, F19, 8), (2020, F20, 8)):
    assert abs((net[y] - coupon) / SH[y] - f["eps"][0]) < 0.0071, (y, f["eps"], net[y] / SH[y])


def fy_actual(y, accounts, f, b, c, t, release, note, **more):
    out = dict(fy=y, eps=f["eps"][0], net_income_m=net[y], accounts=accounts, accounts_published=SOURCES[accounts]["published"], benefits_m=b, charges_m=c,
               one_off_test=t, excluded=not t["kept"], quotes=note, release_test=release, revenue_m=round(f["sales"][0], 3), sales_growth=round(pct(*f["sales"]), 1),
               pretax_margin=round(f["pretax"][0] / f["sales"][0] * 100, 2), tax_rate=round(-f["tax"][0] / f["pretax"][0], 4))
    out.update(more)
    return out


LATER = lambda y, k, **kw: {"published": SOURCES[k]["published"], "source": k, "comparable_pct": lfl[y], "traffic_pct": tr[y]}
N18 = ("a loss of €0.61 a share (€448M), after a €774M fair-value provision on Amey, with Services a discontinued operation; no report public on this date "
       "prints an EPS from continuing operations")
N19R = "€474M of capital gain on the Ausol toll road, net, in a net result of €268M (€0.35 a share): a loss without it"
N19 = (f"€{T19C['benefits_m']:,.0f}M of listed one-off gains after tax (the Ausol toll road €473M) in €{N19C:,.0f}M from continuing operations (€{E19C:.2f} a share; "
       "€0.35 with Services): a loss without them")
N20 = "a loss: €0.57 a share (€410M), €0.50 from continuing operations"
add_print(2017, 4, dict(fy_actual=fy_actual(2017, "FR56", F17, b17, c17, T17, dict(source="FR56", quotes=q17, **T17), q17), accounts_later=LATER(2017, "FR56"),
                        also_sources=["FR55"]))
for q in (1, 2, 3):
    add_print(2018, q)
grp = lambda y, k: dict(groups=G[y], groups_basis=f"FY{y % 100:02d} segment sales ({SOURCES[k]['title'].split(' (')[0].split(', ', 1)[1]}), before other and eliminations")
add_print(2018, 4, dict(fy_actual=fy_actual(2018, "FR62", F18, {}, {}, T18, dict(source="FR60", quotes=[], **T18), q18, excluded_note=N18, excluded_note_release=N18,
                                            restates_revenue={"2017": round(F18["sales"][1] / 1000, 4)}, restates_margin=[round(F18["pretax"][1] / F18["sales"][1] * 100, 2), round(-F18["tax"][1] / F18["pretax"][1], 4)], **grp(2018, "FR60")),
                        accounts_later=LATER(2018, "FR62"), also_sources=["FR61"]))
for q in (1, 2, 3):
    add_print(2019, q)
add_print(2019, 4, dict(fy_actual=fy_actual(2019, "FR68", F19, b19, {**c19, "discontinued operations": disc19}, T19, R19, [], excluded_note=N19,
                                            excluded_note_release=N19R, **grp(2019, "FR66")),
                        accounts_later=LATER(2019, "FR68"), also_sources=["FR67"]))
for q in (1, 2, 3):
    add_print(2020, q)
add_print(2020, 4, dict(fy_actual=fy_actual(2020, "FR74", F20, {}, {}, T20, dict(source="FR72", quotes=[], **T20), [],
                                            excluded_note=N20, excluded_note_release="a loss: €0.57 a share (€410M)", **grp(2020, "FR72")),
                        accounts_later=LATER(2020, "FR73"), also_sources=["FR73"]))
for q in (1, 2, 3):
    add_print(2021, q)

# ── the history vintages ──
CYC = {"FR56": "Los negocios de Ferrovial están sujeto a cambios en los ciclos económicos", "FR62": "Los negocios de Ferrovial están sujeto a cambios en los ciclos económicos",
       "FR68": "Los negocios de Ferrovial están sujetos a cambios en los ciclos económicos", "FR74": "Los negocios de Ferrovial están expuesto a los ciclos económicos"}
WHY = "Autopistas: Desarrollo, financiación y explotación de autopistas de peaje."
ocf = {"FR56": [eng(x) for x in find("FR56", r"Flujo de operaciones sin impuestos ([\d.,]+) ([\d.,]+)").groups()][0]}
for k in ("FR62", "FR68", "FR74"):
    ocf[k] = row(k, "Flujo de operaciones sin impuestos", 2)[0]
m = find("FR56", r"PNT sin proyectos infraestructura ([\d,]+) ([\d,]+)")
assert eng(m[2]) / 1000 == F["history_vintages"][3]["net_cash_b"]
ncash = {"FR56": eng(m[1])}
for k in ("FR62", "FR68", "FR74"):
    ncash[k] = row(k, "PNT ex-proyectos infraestructura", 2)[0]
V16 = F["history_vintages"][3]
f_of = {2017: F17, 2018: F18, 2019: F19, 2020: F20}
rev_old = V16["revenue_b"]
rv = lambda y, i=0: round(f_of[y]["sales"][i] / 1000, 4)
X1516 = V16["eps_excluded"]
base_norm = ("IFRS basic EPS, equal to the diluted, as first reported; the history starts after 2013, the last of the years out before it "
             "(2009 a loss; 2010 to 2013 fail the one-off test on listed gains)")
SEAM = "; from 2017 on without Services, a discontinued operation: a seam, as no report restates the years before"
RN = "importe neto de la cifra de negocios, each year from its own interim form"
T14 = V16["one_off_tests"]["2014"]
OL = "operating cash flow outside infrastructure projects, before income tax"
vintages = []
for y, k, also, eps, ex, rev, note, extra in (
        (2017, "FR56", ["FR54", "FR34", "FR28", "FR22"], {"2014": 0.55, "2017": 0.62}, X1516, {**rev_old, "2017": rv(2017)}, RN, {}),
        (2018, "FR62", ["FR60", "FR56", "FR34", "FR28", "FR22"], {"2014": 0.55, "2017": 0.62}, {**X1516, "2018": N18}, {**rev_old, "2017": rv(2018, 1), "2018": rv(2018)},
         RN + ", 2017 as the 2018 form restates it" + SEAM, dict(discontinued=True)),
        (2019, "FR68", ["FR66", "FR62", "FR56", "FR34", "FR28", "FR22"], {"2014": 0.55, "2017": 0.62, "2018": E18C}, {**X1516, "2019": N19},
         {**rev_old, "2017": rv(2018, 1), "2018": rv(2018), "2019": rv(2019)}, RN + ", 2017 as the 2018 form restates it" + SEAM, dict(discontinued=True)),
        (2020, "FR74", ["FR72", "FR68", "FR62", "FR56", "FR34", "FR28", "FR22"], {"2014": 0.55, "2017": 0.62, "2018": E18C}, {**X1516, "2019": N19, "2020": N20},
         {**rev_old, "2017": rv(2018, 1), "2018": rv(2018), "2019": rv(2019), "2020": rv(2020)}, RN + ", 2017 as the 2018 form restates it" + SEAM, dict(discontinued=True))):
    chk = {2017: (F17, 0, 2017), 2018: (F18, 1, 2017), 2019: (F18, 0, 2018), 2020: (F18, 0, 2018)}[y]      # the last kept year, on the basis of the sales history
    pm, tax = round(chk[0]["pretax"][chk[1]] / chk[0]["sales"][chk[1]] * 100, 2), round(-chk[0]["tax"][chk[1]] / chk[0]["pretax"][chk[1]], 4)
    tests = {"2014": T14, "2017": T17, **({"2018": T18C} if "2018" in eps else {})}
    nrm = base_norm + ("; 2018 from continuing operations, as the FY2019 accounts first print it (a loss of €0.61 with Services); 2014 and 2017 with Services, as no report "
                       "restates them" if "2018" in eps else "")
    vintages.append(dict(
        published=SOURCES[k]["published"], source=k, also_sources=also, kind=f"FY{y} accounts", eps_normalized=eps, eps_excluded=ex,
        eps_reported={**V16["eps_reported"], **{str(z): f_of[z]["eps"][0] for z in range(2017, y + 1)}}, one_off_tests=tests, normalization=nrm,
        revenue_b=rev, revenue_note=note, shares_m={**V16["shares_m"], **{str(z): SH[z] for z in range(2017, y + 1)}}, shares_note=V16["shares_note"],
        groups=G[y], groups_basis=f"FY{y % 100:02d} segment sales ({SOURCES[k]['title'].split(' (')[0].split(', ')[1]}), before other and eliminations",
        prev_fy_sales_growth=round(pct(*f_of[y]["sales"]), 1), fy_label=f"FY{y % 100:02d}", check_year=chk[2], prev_fy_pretax_margin=pm, tax_rate=tax,
        words_from=f"FY{y} accounts", why_quotes=[quote(k, WHY), quote(k, CYC[k])], ocf_b=ocf[k] / 1000, ocf_label=OL, net_cash_b=ncash[k] / 1000, **extra))

# ── the flexible dividend ──
divs = []
amounts = [d["amount"] for d in F["dividends"]]
MES = dict(zip("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(), range(1, 13)))
for i in range(78, 86):
    k = f"FR{i}"
    m = find(k, r"es de (0,\d{2,3}) euros brutos por derecho")
    x = find(k, r"(\d+) de (\w+) de (\d{4})\. Comienzo del periodo de negociación de(?: los)? derechos")
    amounts.append(num(m[1]))
    divs.append(dict(published=SOURCES[k]["published"], source=k, amount=amounts[-1], ex_date=f"{x[3]}-{MES[x[2]]:02d}-{int(x[1]):02d}", quote=m[0],
                     annual=round(sum(amounts[-2:]), 3), note="a holder chose new shares, the market price of the right, or this cash price from the company"))
programs = []
for k in ("FR86", "FR87", "FR88", "FR89"):
    q = find(k, r"Inversión máxima neta: (\d+) millones de euros")
    n = num(find(k, r"un máximo de ([\d.]+) (?:de )?acciones propias, representativas")[1]) / 1e6 if k in ("FR86", "FR87") else \
        num(find(k, r"podrá exceder de (\d+) millones(?: de acciones)?, representativas")[1])
    programs.append(dict(published=SOURCES[k]["published"], source=k, text=f"a buyback programme of up to {n:.1f} million shares or €{q[1]}M, for a capital reduction", quote=q[0]))
notes = []
for k, repl, kind, text, q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes_2018.json"), encoding="utf-8")):
    n = dict(published=SOURCES[k]["published"], source=k, kind=kind, text=text, quote=quote(k, q))
    if repl:
        n["replaces"] = repl
    notes.append(n)

# ── the themes, read on the accounts' own words ──
reads = []
gone = lambda k, w: not re.search(w, NTXT[k], re.I)
assert all(gone(k, r"\bnube\b|\bcloud\b") for k in ("FR56", "FR62", "FR68")) and all(gone(k, "streaming") for k in ("FR56", "FR62", "FR68"))
assert gone("FR56", r"comercio electr[oó]nico|e-commerce") and all(gone(k, r"criptomon|bitcoin|criptoact") for k in ("FR68", "FR74"))
CLOUD20, STR20 = quote("FR74", "en los perímetros y en los entornos cloud"), quote("FR74", "actividades diarias en streaming")
ECO = {"FR62": quote("FR62", "movilidad como servicio, comercio electrónico, etc."), "FR68": quote("FR68", "El comercio electrónico y la distribución on-demand contribuirán a cambios en el transporte"),
       "FR74": quote("FR74", "Queda por evaluar el efecto a largo plazo del teletrabajo y del comercio electrónico en los tráficos de las autopistas")}
ENE = {"FR56": quote("FR56", "descarbonización de sus economías que generará nuevas oportunidades"), "FR62": quote("FR62", "transición energética"),
       "FR68": quote("FR68", "descarbonización también exigirán nuevas soluciones en el desarrollo y operación de infraestructuras"),
       "FR74": quote("FR74", "descarbonización demandarán el desarrollo de nuevas infraestructuras")}
EV = {"FR68": quote("FR68", "las redes de recarga de vehículos eléctricos"), "FR74": quote("FR74", "Zity es un servicio de coche eléctrico compartido que se alquila por minutos")}
SEGT = "the segments are construction, services, toll roads and airports; none holds oil, gas or coal reserves or refines"
for k, y in (("FR56", 2017), ("FR62", 2018), ("FR68", 2019), ("FR74", 2020)):
    r = {"CLOUD": f"the one mention is of the group's own systems ('{CLOUD20}')" if k == "FR74" else "no mention of cloud services",
         "ECOMMERCE": f"no segment sells to consumers in shops; the accounts name it for its effect on traffic and mobility ('{ECO[k]}')" if k in ECO else "no mention of electronic commerce",
         "STREAMING": f"the one mention is of an exercise platform for employees ('{STR20}')" if k == "FR74" else "no mention of streaming",
         "ENERGY_TRANSITION": f"{SEGT}; the accounts name it among the trends that shape demand for infrastructure ('{ENE[k]}')"}
    if k in EV:
        r["EV"] = f"no segment makes engines or parts or sells fuel; the accounts name electric vehicles as a source of business ('{EV[k]}')"
        r["CRYPTO"] = "no mention of crypto-assets; no segment is a bank, an exchange or a payments network"
    reads += [dict(theme=t, published=SOURCES[k]["published"], source=k, doc=f"FY{y} accounts", reading="out of scope, " + s) for t, s in r.items()]
# EV is live from 2020-01-01, before the FY2019 accounts: the FY2018 accounts' words stand for the weeks between
reads.insert(4 * 2, dict(theme="EV", published=SOURCES["FR62"]["published"], source="FR62", doc="FY2018 accounts",
                         reading=f"out of scope, no segment makes engines or parts or sells fuel; the accounts name electric vehicles as a source of business "
                                 f"('{quote('FR62', 'INFRAESTRUCTURAS PARA VEHÍCULOS ELÉCTRICOS')}')"))

F["_doc"] = ("Ferrovial, S.A. (Bolsa de Madrid: FER; Yahoo FER.MC, euros): dated facts from documents registered with the CNMV, generated by "
             "retro/generators/fer/gen_fer.py, gen_fer_2014.py and gen_fer_2018.py (retro/README.md, 'FER'). Never type a number here by hand.")
F["sources"].update(SOURCES)
for k, v in (("prints", prints), ("history_vintages", vintages), ("dividends", divs), ("buyback_programs", programs), ("notes", notes), ("theme_reads", reads)):
    F[k] += v
    assert [p["published"] for p in F[k]] == sorted(p["published"] for p in F[k]), k
with open(FACTS, "w", encoding="utf-8") as fh:
    json.dump(F, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_fer_2018.json"), "w", encoding="utf-8") as fh:
    json.dump({os.path.join(DIR, SOURCES[k]["file"]): sorted(set(v)) for k, v in quotes.items() if v}, fh, ensure_ascii=False, indent=1)
for n, t in (("2017", T17), ("2018 continuing", T18C), ("2019 continuing", T19C), ("2019", T19)):
    print(n, t)
for p in prints:
    r = p["raw"]
    print(p["quarter"], p["published"], r["sales_ytd"], r["rbe_ytd"], r["re_ytd"], r["np_ytd"], r["order_book"], r["order_book_prior"], r["traffic_pct"], r["comparable_pct"])
print(SH, [(d["ex_date"], d["amount"]) for d in divs], G, ocf, ncash, [(v["prev_fy_pretax_margin"], v["tax_rate"]) for v in vintages])
