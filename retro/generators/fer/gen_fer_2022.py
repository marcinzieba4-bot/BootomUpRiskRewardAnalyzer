#!/usr/bin/env python3
"""
Ferrovial (Madrid: FER; Yahoo FER.MC, euros): the 2022-2026 facts, appended to the sheet that gen_fer.py, gen_fer_2014.py and gen_fer_2018.py
write (retro/README.md, "FER 2022-2026"). Every figure is read from its labelled row and checked by arithmetic; every earlier fact is asserted unchanged.

    python3 retro/generators/fer/gen_fer_2022.py DIR --prepare   # once: DIR/<file>.pdf (19225.xhtml, 19692.xhtml, iai2025.htm) -> DIR/<file>.txt
    python3 -I retro/generators/fer/gen_fer_2022.py DIR          # extends retro/facts/FER.json, writes DIR/checklist_fer_2022.json
    python3 -I retro/tools/verbatim.py DIR/checklist_fer_2022.json

DIR holds the new documents (SOURCES names them) and urls_2022.json (the links the register builds). The parent is Ferrovial, S.A. to 2023-06-15
(CNMV, nif A81939209), then Ferrovial SE and, from 2026-04-30, Ferrovial N.V. (nif N0119863I). The FY2021 and FY2022 accounts are the
register's ESEF XHTML. The FY2025 report is the exhibit of the SEC filing of the same hour: the CNMV's own copy (no. 39156) arrives cut short.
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
BASE_SHA = "6ab8cfb0445b1309129cc797aa5bd5f44b41d820dd739eefea192c1152f70928"      # the 2008-2021 facts as gen_fer_2018.py writes them
LAST_OLD = 103            # the last source of that sheet
SA, NV = "A81939209", "N0119863I"
AUD = f"https://www.cnmv.es/portal/Consultas/ifa/listadoifa.aspx?id=0&nif={SA}"
IFI = f"https://www.cnmv.es/portal/consultas/ifi/listaifi.aspx?nif={SA}"
OIR = "https://www.cnmv.es/portal/Otra-Informacion-Relevante/Resultado-OIR.aspx?nif="
IPL = "https://www.cnmv.es/portal/Informacion-Privilegiada/Resultado-IP.aspx?nif="
EDG = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001468522"
AFTER = "after the close: counted from the next trading day"
OPEN, DURING = "before the open", "during the session"

SOURCES = {}


def src(published, file, title, supports, when, listed_on, url=None):
    k = f"FR{LAST_OLD + 1 + len(SOURCES)}"
    SOURCES[k] = dict(published=published, release_time=when, file=file + ".txt", listed_on=listed_on, title="Ferrovial, " + title, url=url,
                      supports=supports)
    return k


reg = lambda t, note=AFTER: f"registered with the CNMV {t} (Madrid), {note}"
half = lambda y, s, n: f"informacion financiera intermedia, {s} semestre de {y} (register no. {n})"
no = lambda f: ("other relevant information" if f[0] == "o" else "inside information") + f" no. {f[1:]}"
lst = lambda f, when: (OIR if f[0] == "o" else IPL) + (SA if when < "2023-06-16" else NV)


def notice(published, file, title, supports, when, note=AFTER):
    return src(published, file, f"{title} ({no(file)})", supports, reg(when, note), lst(file, when))


FR = {}
FR["F21"] = src("2022-02-25", "2H21", half(2021, "II", 2022025984), "2021's EPS and income statement", reg("2022-02-24 17:36"), IFI)
FR["R21"] = notice("2022-02-25", "o14323", "Resultados enero-diciembre 2021", "2021's order book, traffic and like-for-like growth", "2022-02-24 17:46")
FR["A21"] = src("2022-02-25", "19225", "cuentas anuales 2021 (audited annual accounts, CNMV register no. 19225, the consolidated XHTML)",
                "2021's one-off items, EPS from continuing operations, share count and segments", reg("2022-02-24 22:07"), AUD)
FR["Q122"] = notice("2022-05-06", "o16061", "Resultados enero-marzo 2022", "the first quarter of 2022", "2022-05-05 17:38")
FR["H122"] = src("2022-07-29", "1H22", "informe de gestion intermedio, junio 2022 (register no. 2022101410)", "the first half of 2022", reg("2022-07-28 17:38"), IFI)
FR["Q322"] = notice("2022-10-28", "o18909", "Resultados enero-septiembre 2022", "the first nine months of 2022", "2022-10-27 17:39")
FR["F22"] = src("2023-03-01", "2H22", half(2022, "II", 2023030377), "2022's income statement", reg("2023-02-28 17:46"), IFI)
FR["R22"] = notice("2023-03-01", "o21000", "Resultados enero-diciembre 2022", "2022's order book, traffic and like-for-like growth", "2023-02-28 18:15")
FR["A22"] = src("2023-03-01", "19692", "cuentas anuales 2022 (audited annual accounts, CNMV register no. 19692, the consolidated XHTML)",
                "2022's one-off items, EPS from continuing operations, share count and segments", reg("2023-02-28 22:58"), AUD)
FR["C22"] = src("2023-03-23", "c19692", "certificado del secretario del consejo sobre la sustitucion del informe financiero anual 2022 (CNMV register no. 19692)",
                "the FY2022 accounts filed again in another file format, their content unchanged since 2023-02-28",
                "the CNMV register's publication date 2023-03-22 (no time): counted from the next trading day", AUD)
FR["Q123"] = notice("2023-05-12", "o22530", "Resultados enero-marzo 2023", "the first quarter of 2023", "2023-05-11 17:39")
FR["H123"] = notice("2023-07-28", "o23917", "informe financiero, primer semestre de 2023", "the first half of 2023", "2023-07-27 18:30")
FR["Q323"] = notice("2023-11-01", "o25180", "Resultados enero-septiembre 2023", "the first nine months of 2023", "2023-10-31 17:44")
FR["A23"] = notice("2024-02-28", "o26835", "Integrated Annual Report 2023", "2023's results, EPS, one-off items, share count and segments, and 2022's EPS restated",
                   "2024-02-28 00:07", OPEN)
FR["Q124"] = notice("2024-05-14", "o28653", "Resultados enero-marzo 2024", "the first quarter of 2024", "2024-05-13 22:38")
FR["H124"] = notice("2024-07-31", "o30052", "Interim Management Report and Interim Condensed Consolidated Financial Statements, June 2024", "the first half of 2024",
                    "2024-07-31 00:34", OPEN)
FR["Q324"] = notice("2024-10-30", "o31085", "Resultados enero-septiembre 2024", "the first nine months of 2024", "2024-10-29 21:37")
FR["A24"] = notice("2025-02-28", "o33169", "Integrated Annual Report 2024", "2024's results, EPS, one-off items, share count and segments", "2025-02-28 11:08", DURING)
FR["Q125"] = notice("2025-05-14", "o34776", "Resultados enero-marzo 2025", "the first quarter of 2025", "2025-05-13 22:19")
FR["H125"] = notice("2025-07-30", "o36153", "informe de gestion y estados financieros intermedios, enero-junio 2025", "the first half of 2025", "2025-07-29 22:41")
FR["Q325"] = notice("2025-10-29", "o37398", "informe de resultados, enero-septiembre 2025", "the first nine months of 2025", "2025-10-28 21:12")
FR["A25"] = src("2026-02-26", "iai2025", "Integrated Annual Report 2025 (CNMV, other relevant information no. 39156; read as exhibit 99.1 of the SEC Form 6-K 0001628280-26-011797)",
                "2025's results, EPS, one-off items, share count and segments", reg("2026-02-25 23:31"), EDG)
FR["Q126"] = notice("2026-05-08", "o40725", "informe de resultados, primer trimestre de 2026", "the first quarter of 2026", "2026-05-07 22:34")
FR["H126"] = notice("2026-07-29", "i3308", "Unaudited Interim Management Report, January-June 2026", "the first half of 2026", "2026-07-28 22:59")
FR["Q326"] = notice("2026-10-28", "i3371", "Unaudited operating results report, January-September 2026", "the first nine months of 2026", "2026-10-27 21:21")

FLEX = "Ferrovial Dividendo Flexible, documento informativo"
SCR, CSH = "the cash price of a flexible dividend, paid in shares or cash", "a cash dividend"
DIV = [(notice(p, f, t, s, w, n), kind) for p, f, t, s, w, n, kind in (
    ("2022-05-06", "o16067", FLEX, "the cash price guaranteed for each free allotment right", "2022-05-05 19:13", AFTER, "right"),
    ("2022-10-28", "o18910", FLEX, "the cash price guaranteed for each free allotment right", "2022-10-27 18:12", AFTER, "right"),
    ("2023-06-23", "o23203", "dividendo flexible a cuenta", SCR, "2023-06-22 19:28", AFTER, "scrip"),
    ("2023-10-17", "o24900", "segundo dividendo flexible a cuenta", SCR, "2023-10-16 19:46", AFTER, "scrip"),
    ("2024-05-10", "o28581", "dividendo flexible a cuenta", SCR, "2024-05-09 22:31", AFTER, "scrip"),
    ("2024-11-05", "o31200", "importe del segundo dividendo flexible a cuenta", SCR, "2024-11-05 08:18", OPEN, "scrip"),
    ("2024-12-05", "o31654", "dividendo a cuenta adicional en metalico", CSH, "2024-12-04 18:04", AFTER, "cash"),
    ("2025-05-21", "o34900", "importe del dividendo flexible a cuenta", SCR, "2025-05-21 08:46", OPEN, "scrip"),
    ("2025-10-23", "o37318", "importe del segundo dividendo flexible", SCR, "2025-10-23 08:13", OPEN, "scrip"),
    ("2025-12-03", "o37982", "importe del dividendo en metalico", CSH, "2025-12-03 08:25", OPEN, "cash"),
    ("2026-05-15", "o40904", "importe del dividendo flexible", SCR, "2026-05-15 08:14", OPEN, "scrip"),
    ("2026-11-03", "o43459", "importe del segundo dividendo flexible", SCR, "2026-11-03 08:17", OPEN, "scrip"))]
BUY = "Programa de recompra de acciones"
PROG = [notice(p, f, BUY, "the buyback programme's maximum", w, n) for p, f, w, n in (
    ("2022-02-25", "o14373", "2022-02-24 20:03", AFTER), ("2023-03-01", "o21053", "2023-02-28 21:14", AFTER), ("2023-12-01", "o25612", "2023-11-30 19:39", AFTER),
    ("2024-04-12", "o27994", "2024-04-11 19:12", AFTER), ("2024-08-23", "o30279", "2024-08-23 16:17", DURING), ("2024-12-16", "o31764", "2024-12-13 18:19", AFTER),
    ("2025-03-17", "o33492", "2025-03-15 00:21", "on a Saturday: counted from the next trading day"), ("2025-12-15", "o38136", "2025-12-12 22:02", AFTER),
    ("2026-09-15", "o42735", "2026-09-14 20:14", AFTER))]
NOTE = {}
for p, f, title, w, n in (
        ("2022-02-18", "i1302", "exclusividad para la Terminal 1 del aeropuerto JFK", "2022-02-18 11:22", DURING),
        ("2022-06-06", "o16624", "acuerdo para la Terminal 1 del aeropuerto JFK", "2022-06-06 08:49", OPEN),
        ("2022-06-10", "o16756", "cierre de la compra en la Terminal 1 del aeropuerto JFK", "2022-06-10 17:19", DURING),
        ("2022-10-11", "o18652", "venta de Amey", "2022-10-11 08:21", OPEN),
        ("2022-12-01", "o19418", "venta del 15% de Ausol", "2022-12-01 14:07", DURING),
        ("2022-12-01", "o19424", "compra de un 7,135% de la I-77", "2022-12-01 16:06", DURING),
        ("2022-12-30", "o19823", "cierre de la venta de Amey", "2022-12-30 11:39", DURING),
        ("2023-03-01", "i1795", "proyecto comun de fusion con Ferrovial International SE", "2023-02-28 22:43", AFTER),
        ("2023-06-12", "o22996", "procedimiento de canje de las acciones", "2023-06-12 17:04", DURING),
        ("2023-06-16", "o23093", "inicio de la cotizacion de Ferrovial SE", "2023-06-16 08:52", OPEN),
        ("2023-11-29", "i2048", "acuerdo para vender Heathrow", "2023-11-28 22:37", AFTER),
        ("2024-01-16", "i2076", "derechos de acompanamiento en la venta de Heathrow", "2024-01-16 08:52", OPEN),
        ("2024-03-14", "o27433", "compra del 24% de IRB Infrastructure Trust", "2024-03-14 07:11", OPEN),
        ("2024-05-09", "o28561", "inicio de la cotizacion en Nasdaq", "2024-05-09 13:34", DURING),
        ("2024-06-11", "o29093", "venta de un 5% de IRB Infrastructure Developers", "2024-06-11 15:56", DURING),
        ("2024-06-14", "i2286", "proceso de venta de Heathrow", "2024-06-14 16:12", DURING),
        ("2024-11-13", "o31349", "venta del 50% de AGS Airports", "2024-11-13 13:59", DURING),
        ("2024-12-13", "o31745", "cierre de la venta del 19,75% de Heathrow", "2024-12-12 19:51", AFTER),
        ("2025-01-29", "o32311", "cierre de la venta de AGS Airports", "2025-01-28 19:36", AFTER),
        ("2025-02-27", "o32846", "acuerdo para vender el resto de Heathrow", "2025-02-26 21:14", AFTER),
        ("2025-03-13", "i2655", "acuerdo para comprar hasta un 5,06% de la 407 ETR", "2025-03-13 11:44", DURING),
        ("2025-06-06", "o35192", "compra de un 5,06% de la 407 ETR", "2025-06-06 16:55", DURING),
        ("2025-07-04", "o35654", "cierre de la venta de Heathrow", "2025-07-03 18:38", AFTER),
        ("2026-04-30", "o40601", "transformacion en Ferrovial N.V.", "2026-04-30 17:07", DURING),
        ("2026-08-20", "i3339", "seleccion para la I-24 en Tennessee", "2026-08-20 02:50", OPEN),
        ("2026-09-11", "o42692", "exclusion de cotizacion de Euronext Amsterdam", "2026-09-11 08:12", OPEN),
        ("2026-10-16", "o43192", "seleccion para la I-285 East en Georgia", "2026-10-15 20:52", AFTER),
        ("2026-12-17", "i3447", "deterioro de la Nueva Terminal Uno de JFK", "2026-12-16 22:33", AFTER)):
    NOTE[f] = notice(p, f, title, title, w, n)

# two notices are images with no text layer: the paragraph used, read from the page by eye
TRANSCRIBED = {
    "i2048": "Ámsterdam, 28 de noviembre de 2023.- Ferrovial anuncia que ha alcanzado un acuerdo para la venta de la totalidad de su participación (alrededor de "
             "un 25%) en FGP Topco, sociedad matriz de Heathrow Airport Holdings Ltd., por 2.368 millones de libras.",
    "i2076": "algunos de los accionistas de FGP Topco han ejercitado dicho derecho sobre acciones que constituyen un 35% del capital social de FGP Topco (Acciones "
             "Acompañadas)."}

CALENDAR = {"o37318": "o37214", "o37982": "o37869", "o40904": "o40729", "o43459": "o43338"}

if "--prepare" in sys.argv:
    for a in CALENDAR.values():
        subprocess.run(["pdftotext", "-layout", os.path.join(DIR, a + ".pdf"), os.path.join(DIR, a + ".txt")], check=True)
    H2R = os.path.join(ROOT, "retro", "tools", "html2rows.py")
    for s in SOURCES.values():
        name = s["file"][:-4]
        base = os.path.join(DIR, name)
        ext = next((e for e in (".xhtml", ".htm") if os.path.exists(base + e)), None)
        if name in TRANSCRIBED:
            text = TRANSCRIBED[name]
        elif ext:
            with open(base + ext, encoding="utf-8", errors="replace") as fh:
                t = re.sub(r'data:[\w/+.;-]*base64,[A-Za-z0-9+/=\s]+', "", fh.read())
            with open(base + ".ent.htm", "w", encoding="ascii") as fh:       # html2rows.py reads single-byte text: entities keep the accents
                fh.write(t.encode("ascii", "xmlcharrefreplace").decode())
            subprocess.run([sys.executable, "-I", H2R, base + ".ent.htm"], check=True, capture_output=True)
            with open(base + ".ent.rows.txt", encoding="utf-8") as fh:
                text = fh.read()
        else:
            text = "\f".join(subprocess.run(["pdftotext", *o, base + ".pdf", "-"], check=True, capture_output=True, text=True).stdout for o in (["-layout"], []))
        with open(base + ".txt", "w", encoding="utf-8") as fh:
            fh.write(text)
    sys.exit(f"{len(SOURCES)} documents converted")

URLS = json.load(open(os.path.join(DIR, "urls_2022.json"), encoding="utf-8"))
for s in SOURCES.values():
    s["url"] = URLS[s["file"][:-4]]

# ── the 2008-2021 sheet, unchanged ──
with open(FACTS, encoding="utf-8") as fh:
    F = json.load(fh)
OLD = {"prints": 36, "history_vintages": 8, "dividends": 16, "buyback_programs": 8, "notes": 18, "theme_reads": 33, "company_names": 0}
if len(F["prints"]) > OLD["prints"]:              # a second run: back to the sheet as gen_fer_2018.py leaves it
    F["sources"] = {k: v for k, v in F["sources"].items() if int(k[2:]) <= LAST_OLD}
    for k, n in OLD.items():
        F[k] = F[k][:n]
    F.pop("stakes", None)
assert {k: len(F[k]) for k in OLD} == OLD, {k: len(F[k]) for k in OLD}
_sha = hashlib.sha256(json.dumps({k: v for k, v in F.items() if k != "_doc"}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert _sha == BASE_SHA, ("the 2008-2021 facts changed", _sha)

norm = lambda s: re.sub(r"\s+", " ", s)
TXT = {k: open(os.path.join(DIR, s["file"]), encoding="utf-8", errors="replace").read() for k, s in SOURCES.items()}
NTXT = {k: norm(t.replace(" | ", " ")) for k, t in TXT.items()}
RAW = {k: norm(t) for k, t in TXT.items()}
quotes = {k: [] for k in TXT}


def quote(k, s):
    """S, which must stand word for word in document K (whitespace collapsed)."""
    assert norm(s) in RAW[k], (k, s)
    quotes[k].append(s)
    return s


def find(k, pattern):
    """The groups of PATTERN's first match in document K (whitespace and cell bars collapsed); the match is kept as a quotation where it stands so."""
    m = re.search(pattern, NTXT[k])
    assert m, (k, pattern)
    if m[0] in RAW[k]:
        quotes[k].append(m[0])
    else:                                    # a table row with cell bars: each cell is quoted by the regular expression over the raw text
        r = re.search(r"\s*\|?\s*".join(re.escape(w) for w in m[0].split(" ")), RAW[k])
        assert r, (k, m[0])
        quotes[k].append(r[0])
    return m


def num(s):
    """A Spanish figure: 1.269 is a thousand and more, 0,97 a decimal, -x or (x) negative."""
    neg = s[0] in "-(–"
    v = float(s.strip("-()–+% ").replace(".", "").replace(",", "."))
    return -v if neg else v


def eng(s):
    """A figure of an English report."""
    neg = s[0] in "-(–"
    v = float(s.strip("-()–+% ").replace(",", ""))
    return -v if neg else v


pct = lambda a, b: (a / b - 1) * 100
near = lambda a, b, tol=0.06: abs(a - b) <= tol
V = r"(\(?-?\d[\d.,]*\)?)"


def form(k, fy):
    """The interim form's consolidated income statement: the year and the year before, EUR million; EPS as printed."""
    t = TXT[k]
    assert re.search(r"FECHA DE CIERRE DEL PERI[OÓ]DO\s+31/12/%d" % fy, t), (k, fy)

    def code(c, want=4):
        for m in re.finditer(r"^[^\n]*\s%d((?:\s+\(?-?[\d.]+(?:,\d+)?\)?)+)\s*$" % c, t, re.M):
            v = [num(x) for x in m[1].split()]
            if len(v) == want or (want is None and len(v) >= 2):
                quotes[k].append(norm(m[0]).strip())
                return v
        raise AssertionError((k, c))
    out = {}
    for name, c in (("sales", 1205), ("amort", 1211), ("ebit_after", 1245), ("pretax", 1265), ("tax", 1270), ("continuing", 1280), ("net", 1300)):
        v = code(c)
        out[name] = [v[2] / 1000, v[3] / 1000]
    b, d = code(1290), code(1295)
    assert b == d, (k, "basic and diluted differ")
    out["eps"] = b[2:]
    out["seg"] = {c: [x / 1000 for x in code(c)[:2]] for c in (2221, 2222, 2223)}
    if fy >= 2022:
        out["seg"][2224] = [x / 1000 for x in code(2224)[:2]]
    return out


def test(net, benefits, charges):
    b, c = sum(benefits.values()), sum(charges.values())
    without = net - b
    return dict(benefits_m=round(b, 1), charges_m=round(c, 1), income_without_benefits_m=round(without, 1), income_without_all_m=round(net - b - c, 1),
                kept=net > 0 and not b > without and not -c > net, kept_if_netted=net > 0 and not (b + c) > net - (b + c))


# ── the full years: EPS from continuing operations as each year's own accounts print it, and the one-off items they list ──
F21, F22 = form(FR["F21"], 2021), form(FR["F22"], 2022)
assert (F21["eps"], F22["eps"]) == ([1.62, -0.59], [0.25, 1.63])


def cells(k, label, n):
    """The N figures after LABEL in an XHTML document, which sets each cell on its own line."""
    m = find(k, re.escape(label) + (" " + V) * n)
    return [num(x) for x in m.groups()]


CE = "Resultado básico por acción Actividades Continuadas (euros)"
E21, E22 = cells(FR["A21"], CE, 2)[0], cells(FR["A22"], CE, 2)[0]
assert (E21, E22) == (1.32, 0.32)
SH = {2021: cells(FR["A21"], "Número medio de acciones para determinar el beneficio básico por acción", 2)[0] / 1000,
      2022: cells(FR["A22"], "Número medio de acciones para determinar el beneficio básico por acción", 2)[0] / 1000}
assert near((F21["continuing"][0] - 8) / SH[2021], E21, 0.006) and near((F22["continuing"][0] - 8) / SH[2022], E22, 0.006)      # before minority interests, after the hybrid coupon

T = {}
# 2021: the accounts' own table of one-off items, net
t21 = {n: cells(FR["A21"], n, 2)[1] for n in ("Plusvalía I-66 (nota 2.5)", "Actividades discontinuadas", "Otras Plusvalías", "Otros impactos", "Resultado del ejercicio tras impactos no recurrentes")}
net21 = F21["net"][0]
b21 = {"I-66 toll road, the stake held before the purchase of control": t21["Plusvalía I-66 (nota 2.5)"], "other disposals": t21["Otras Plusvalías"]}
c21 = {"other items": t21["Otros impactos"]}
assert abs(round(net21) - sum(b21.values()) - sum(c21.values()) - t21["Actividades discontinuadas"] - t21["Resultado del ejercicio tras impactos no recurrentes"]) <= 0.5 and \
    t21["Resultado del ejercicio tras impactos no recurrentes"] == -226
T[2021] = test(round(F21["continuing"][0], 1), b21, c21)
# 2022: the same table: a positive figure is a charge taken out, a negative one a gain
t22 = {n: cells(FR["A22"], n, 1)[0] for n in ("Derivados e inversiones a valor razonable", "Repatriación fondos Canadá", "Otros impactos", "Resultado del ejercicio tras impactos no recurrentes")}
d22 = -num(find(FR["A22"], r"Resultado del ejercicio 186 Actividades discontinuadas (-\d+)")[1])
b22 = {"other items": -t22["Otros impactos"]}
c22 = {"derivatives and investments at fair value": -t22["Derivados e inversiones a valor razonable"], "tax on the repatriation of funds from Canada": -t22["Repatriación fondos Canadá"]}
assert abs(186 - d22 - sum(b22.values()) - sum(c22.values()) - t22["Resultado del ejercicio tras impactos no recurrentes"]) <= 0.5 and t22["Resultado del ejercicio tras impactos no recurrentes"] == 151
T[2022] = test(round(F22["continuing"][0], 1), b22, c22)
T22G = test(186.0, {**b22, "discontinued operations": d22}, c22)                       # on the group's EPS of €0.25: kept too
hedge22 = num(find(FR["A22"], r"ha generado un impacto positivo en resultados de (\d+) millones de euros")[1])
T22S = test(round(F22["continuing"][0], 1), {**b22, "a bond's pre-hedge": hedge22}, c22)   # the derivative line split into its parts: kept too
# 2023: the effects that the accounts name at the head of the notes on the year's result
A23 = FR["A23"]
EPSR = r"Net earnings per share attributed to the parent company \(in euros\) Basic ([\d.]+) ([\d.]+) ([\d.]+)"
q23 = [find(A23, r"with a positive impact of EUR (\d+) million"), find(A23, r"the sale of the Azores toll road in Portugal \(EUR (\d+) million\) and the positive impact of financial derivatives \(EUR (\d+) million\)")]
b23 = {"the Supreme Court's ruling on a 2006 tax deduction": eng(q23[0][1]), "Azores toll road": eng(q23[1][1]), "derivatives": eng(q23[1][2])}
c23 = {"impairments": eng(find(A23, r"Impairment gains/\(losses\) \((\d+)\) \((\d+)\) TOTAL IMPAIRMENT AND DISPOSALS 35 37")[2]) * -1}
n23 = [eng(x) for x in find(A23, r"Continuing operations (444) (121) (840)").groups()]
T[2023] = test(n23[0], b23, c23)
prior23 = [eng(x) for x in find(A23, r"Prior-year tax (\d+) (\d+) (\d+)").groups()]
find(A23, r"EUR 73 million effect on corporate income tax and EUR 46 million on financial results")
T23P = test(n23[0], {"prior-year tax, net": prior23[0], "the ruling's interest": 46.0, "Azores toll road": b23["Azores toll road"], "derivatives": b23["derivatives"]}, c23)     # kept by EUR 10M
T22R = test(n23[1], b22, c22)                                                            # 2022 on the line as the FY2023 accounts restate it
m = find(A23, r"Diluted (0\.60) (0\.16) (1\.14) Net earnings per share attributed to the parent company´s Continuing Operations \(in euros\) Basic (0\.60) (0\.16) (1\.14)")
E23, E22R = eng(m[4]), eng(m[5])
sh = [eng(x) / 1000 for x in find(A23, r"Weighted average number of ordinary shares for basic EPS \(\*\) \(thousands of shares\) (728,255) (723,477) (731,772)").groups()]
SH[2023] = sh[0]
assert sh[1:] == [SH[2022], SH[2021]] and near((n23[0] - 5) / sh[0], E23, 0.006) and near((n23[1] - 8) / sh[1], E22R, 0.006)     # after minority interests
# 2024
A24 = FR["A24"]
m = find(A24, r"19\.75% stake in Heathrow Airports Holdings \(EUR (2\.570) million\), the 5% stake in IRB Infrastucture Developers \(EUR (116) million\) and the 24% stake in Grupo Serveo \(EUR (32) million\)")
b24 = {"Heathrow": num(m[1]), "IRB Infrastructure Developers, 5%": eng(m[2]), "Serveo": eng(m[3])}
n24 = eng(find(A24, r"Continuing operations (3,225) 444 121")[1])
T[2024] = test(n24, b24, {})
E24 = eng(find(A24, r"Continuing Operations \(in euros\) Basic (4\.45) 0\.60 0\.16")[1])
SH[2024] = eng(find(A24, r"Weighted average number of ordinary shares for basic EPS \(\*\) \(thousands of shares\) (724,191) 728,255 723,477")[1]) / 1000
# 2025
A25 = FR["A25"]
g25 = eng(find(A25, r"highlighting the positive impact of the 50% stake in AGS \(EUR (\d+) million\)")[1])
i25 = eng(find(A25, r"AGS Sale 272 272 Capital gains and disposals 272 272 .{0,120}? Impairment gains/\(losses\) \((62)\) \(62\)")[1])
b25, c25 = {"AGS airports": g25}, {"impairments and translation differences": -i25}
n25 = eng(find(A25, r"Continuing operations (868) 3,225 444")[1])
T[2025] = test(n25, b25, c25)
E25 = eng(find(A25, r"continuing operations \(in euros\) Diluted 1\.21 4\.45 0\.60 Basic (1\.21) 4\.45 0\.60")[1])        # 2023 stands at EUR 0.60 in this report too
SH[2025] = eng(find(A25, r"Weighted average number of ordinary shares for basic EPS \(\*\) \(thousands of shares\) (718,716) 724,191 728,255")[1]) / 1000
assert near(n25 / SH[2025], E25, 0.006) and near(n24 / SH[2024], E24, 0.006)
tax25 = eng(find(A25, r"Change to the prior-year tax evaluation and other (94) 26 112")[1])
T25T = test(n25, {**b25, "prior-year tax, net": tax25}, c25)                                                               # kept too
assert [T[y]["kept"] for y in range(2021, 2026)] == [False, True, True, False, True], T
assert T22G["kept"] and T22S["kept"] and T22R["kept"] and T23P["kept"] and T25T["kept"]

# ── the cumulative figures of every period from January 2022 on: each report's total rows, with the changes it states ──
P = {}
PR = {p["quarter"]: p for p in F["prints"]}
P0 = r"(-?[\d.,]+) ?%"


def totals(k, spanish, want):
    """(sales, EBITDA, EBIT before impairments and disposals): the total rows [this year, last year], and the stated like-for-like sales growth.
    A report from 2024 on sets the quarter's own pair before the year to date's."""
    n = num if spanish else eng
    out = []
    for i, lab in enumerate((r"(?:Total Ventas|Ventas|Revenues?)", r"(?:Total RBE|RBE Ajustado\*|Adjusted EBITDA\*)", r"(?:Total RE|RE Ajustado\*|Adjusted EBIT\*)")):
        hit = None
        for m in re.finditer(rf"{lab} (?:(-?[\d.,]+) (-?[\d.,]+) {P0} )?(-?[\d.,]+) (-?[\d.,]+) {P0} {P0}", NTXT[k]):
            v = [n(m[4]), n(m[5]), float(m[6].replace(",", ".")), float(m[7].replace(",", "."))]
            if v[0] == want[i]:
                hit = (m, v)
                break
        assert hit, (k, lab, want[i])
        m, v = hit
        quotes[k].append(m[0])
        assert abs(pct(v[0], v[1]) - v[2]) <= (0.35 if v[1] > 1000 else 1.1), (k, v)            # stated on unrounded figures
        out.append(v)
    return [x[:2] for x in out] + [out[0][3]]


def vkt(k, spanish):
    n = num if spanish else eng
    m = find(k, rf"VKTs \((?:mn|million)\) (?:-?[\d.,]+ -?[\d.,]+ -?[\d.,]+ ?% )?(-?[\d.,]+) (-?[\d.,]+) {P0}")
    st = float(m[3].replace(",", "."))
    assert abs(pct(n(m[1]), n(m[2])) - st) <= 0.21, (k, m[0])
    return st


BOOK_S = r"[Cc]artera\*? (?:alcanzó|se mantuvo|se situó|en niveles)[^.;]{0,40}? (\d\d\.\d{3}) millones de euros"
BOOK_E = r"order book\*?[^.;]{0,60}?EUR (\d\d,\d{3}) million"
NPT = {"H122": r"RESULTADO DEL EJERCICIO (50) (-184)", "H123": r"RESULTADO DEL EJERCICIO (114) (52)", "A23": r"attributed to the parent company (460) (185)",
       "H124": r"attributed to the parent company 280 58 (414) (114)", "A24": r"attributed to the parent company 2,665 96 (3,239) (460)",
       "H125": r"Resultado Neto atribuido a la Sociedad dominante 174 280 (540) (414)", "A25": r"attributed to the parent company 197 2,665 (888) (3,239)",
       "H126": r"attributed to the parent company 189 174 (258) (540)"}
for y, q, key, es, want in ((2022, 1, "Q122", True, (1573, 133, 66)), (2022, 2, "H122", True, (3465, 306, 168)), (2022, 3, "Q322", True, (5446, 521, 300)),
                            (2023, 1, "Q123", True, (1805, 189, 94)), (2023, 2, "H123", True, (3940, 401, 200)), (2023, 3, "Q323", True, (6221, 700, 393)),
                            (2023, 4, "A23", False, (8514, 991, 590)),
                            (2024, 1, "Q124", True, (1879, 254, 152)), (2024, 2, "H124", False, (4267, 603, 385)), (2024, 3, "Q324", True, (6643, 1008, 667)),
                            (2024, 4, "A24", False, (9147, 1342, 901)),
                            (2025, 1, "Q125", True, (2059, 309, 199)), (2025, 2, "H125", True, (4469, 655, 431)), (2025, 3, "Q325", True, (6911, 1031, 691)),
                            (2025, 4, "A25", False, (9627, 1457, 967)),
                            (2026, 1, "Q126", True, (2098, 321, 198)), (2026, 2, "H126", False, (4701, 746, 491)), (2026, 3, "Q326", False, (7402, 1210, 823))):
    k = FR[key]
    s, r, e, lfl = totals(k, es, want)
    n = num if es else eng
    P[(y, q)] = dict(source=k, sales=s, rbe=r, re=e, np=[n(x) for x in find(k, NPT[key]).groups()] if key in NPT else None,
                     order=(num if es else eng)(find(k, BOOK_S if es else BOOK_E)[1]) if key != "Q124" else
                     num(find(k, r"(15\.390) millones de euros \(\+0,3% en términos comparables\)")[1]), traffic=vkt(k, es), comparable=lfl, english=not es)
for y, f, key in ((2021, F21, "21"), (2022, F22, "22")):          # the two years with an interim form: its unrounded figures, checked against the report
    kr = FR["R" + key]
    s, r, e, lfl = totals(kr, True, {2021: (6778, 596, 337), 2022: (7551, 728, 429)}[y])
    imp = {2021: ((1114.264, 24.989), (10.260, 5.190)), 2022: ((0.0, -6.021), (1114.263, 24.986))}[y]       # rows 1214 and 1216, read below
    for c, i in ((1214, 0), (1216, 1)):
        row = re.search(r"^[^\n]*\s%d(\s+[^\n]*)$" % c, TXT[FR["F" + key]], re.M)
        v = [num(x) / 1000 for x in re.findall(r"\(?-?\d[\d.]*\)?", row[1])]
        assert all(abs(a) < 0.0006 or any(abs(a - x) < 0.0006 for x in v) for a in (imp[0][i], imp[1][i])), (y, c, v)
        quotes[FR["F" + key]].append(norm(row[0]).strip())
    re_ = [f["ebit_after"][i] - sum(imp[i]) for i in (0, 1)]
    rbe = [re_[i] - f["amort"][i] for i in (0, 1)]
    assert all(near(a, b, 1.01) for a, b in zip((*f["sales"], *rbe, *re_), (*s, *r, *e))), (y, f, rbe, re_, s, r, e)
    P[(y, 4)] = dict(source=FR["F" + key], sales=[round(x, 3) for x in f["sales"]], rbe=[round(x, 3) for x in rbe], re=[round(x, 3) for x in re_],
                     np=[round(f["net"][0]), {2021: -424.0, 2022: 1198.0}[y]], order=num(find(kr, BOOK_S)[1]), traffic=vkt(kr, True), comparable=lfl, english=False, report=kr)
    assert near(f["net"][1], P[(y, 4)]["np"][1], 0.6)
    P[(y, 4)]["np"][0] = float(P[(y, 4)]["np"][0])
want_book = {(2021, 4): 12216, (2022, 1): 12231, (2022, 2): 12043, (2022, 3): 13109, (2022, 4): 14743, (2023, 1): 14525, (2023, 2): 14857, (2023, 3): 14968, (2023, 4): 15632,
             (2024, 1): 15390, (2024, 2): 15974, (2024, 3): 15586, (2024, 4): 16755, (2025, 1): 17187, (2025, 2): 17265, (2025, 3): 17168, (2025, 4): 17438, (2026, 1): 17555,
             (2026, 2): 18046, (2026, 3): 18994}
assert {k: p["order"] for k, p in P.items()} == want_book, {k: p["order"] for k, p in P.items()}


def order_before(y, q):
    return P[(y - 1, q)]["order"] if (y - 1, q) in P else PR[f"Q{q} {y - 1}"]["raw"]["order_book"]


def ytd(y, q):
    if (y, q) in P:
        return P[(y, q)]
    r = PR[f"Q{q} {y}"]["raw"]
    return dict(source=PR[f"Q{q} {y}"]["source"], sales=r["sales_ytd"], rbe=r["rbe_ytd"], re=r["re_ytd"], np=r["np_ytd"])


prints = []


def add_print(y, q, extra=None):
    p = P[(y, q)]
    k = p["source"]
    raw = dict(months=3 * q, sales_ytd=p["sales"], rbe_ytd=p["rbe"], re_ytd=p["re"], np_ytd=p["np"], order_book=p["order"], order_book_prior=order_before(y, q),
               traffic_pct=None if "report" in p else p["traffic"], comparable_pct=None if "report" in p else p["comparable"])
    if q > 1:
        b = ytd(y, q - 1)
        raw["before"] = {f + "_ytd": b[f] for f in ("sales", "rbe", "re", "np")}
        raw["before"]["source"] = b["source"]
    out = dict(quarter=f"Q{q} {y}", fy=y, q=q, published=SOURCES[k]["published"], source=k, release_time=SOURCES[k]["release_time"],
               release=SOURCES[k]["published"], raw=raw, next_print=f"{'Q1' if q == 4 else 'Q' + str(q + 1)} {y + 1 if q == 4 else y} results")
    if p["english"]:
        out["lfl_words"] = "the 'LfL growth'"
    if "report" in p:          # the interim form gives the income statement, the day's report the rest
        out["accounts_later"] = {"published": SOURCES[p["report"]]["published"], "source": p["report"], "comparable_pct": p["comparable"], "traffic_pct": p["traffic"]}
        out["also_sources"] = [p["report"]]
    out.update(extra or {})
    prints.append(out)


# ── the segments' sales, as each year's own accounts give them ──
GN = {2221: "Construction", 2222: "Toll roads", 2223: "Airports", 2224: "Energy and mobility"}
G = {y: [[GN[c], round(v[0] / 1000, 4), round(pct(*v), 1)] for c, v in f["seg"].items()] for y, f in ((2021, F21), (2022, F22))}
SEGR = lambda lab: re.escape(lab) + rf" (?:-?[\d.,]+ -?[\d.,]+ -?[\d.,]+ ?% )?([\d,]+) ([\d,]+) {P0} {P0}"
for y, k, labs, want in ((2023, A23, (("Construction", "Construction"), ("Toll roads", "Toll Roads"), ("Airports", "Airports"), ("Energy and mobility", "Energy Infrastructure & Mobility")), (7070, 1085, 80, 334)),
                         (2024, A24, (("Construction", "Construction"), ("Toll roads", "Toll Roads"), ("Airports", "Airports"), ("Energy", "Energy")), (7234, 1256, 91, 270)),
                         (2025, A25, (("Construction", "Construction"), ("Highways", "Highways"), ("Airports", "Airports"), ("Energy", "Energy")), (7653, 1374, 111, 339))):
    G[y] = []
    for (name, lab), w in zip(labs, want):
        m = next(m for m in re.finditer(SEGR(lab), NTXT[k]) if eng(m[1]) == w)
        quotes[k].append(m[0])
        assert abs(pct(eng(m[1]), eng(m[2])) - float(m[3])) <= (0.2 if w > 1000 else 1.6), m[0]
        G[y].append([name, w / 1000, round(pct(eng(m[1]), eng(m[2])), 1)])

# ── profit before tax and tax, and cash ──
inc23 = [eng(x) for x in find(A23, r"Profit/\(loss\) before tax from continuing operations (656) 268 966 Income/\(expense\) tax 2\.7 \((42)\)").groups()]
inc25 = [eng(x) for x in find(A25, r"Profit/\(loss\) before tax from continuing operations (1,070) 3,621 656 Income tax benefit/\(expense\) 2\.7 (60) \(145\) \(42\)").groups()]
inc24 = [eng(x) for x in find(A24, r"Profit/\(loss\) before tax from continuing operations (3,621) 656 268 Income/\(expense\) tax 2\.7 \((145)\)").groups()]
margin = {2018: (F["history_vintages"][7]["prev_fy_pretax_margin"], F["history_vintages"][7]["tax_rate"]),
          2022: (round(F22["pretax"][0] / F22["sales"][0] * 100, 2), round(-F22["tax"][0] / F22["pretax"][0], 4)),
          2023: (round(inc23[0] / 8514 * 100, 2), round(inc23[1] / inc23[0], 4)), 2025: (round(inc25[0] / 9627 * 100, 2), round(-inc25[1] / inc25[0], 4))}
own = {2021: (round(F21["pretax"][0] / F21["sales"][0] * 100, 2), round(-F21["tax"][0] / F21["pretax"][0], 4)), 2022: margin[2022], 2023: margin[2023],
       2024: (round(inc24[0] / 9147 * 100, 2), round(inc24[1] / inc24[0], 4)), 2025: margin[2025]}
ocf = {2021: cells(FR["A21"], "Flujo de operaciones sin impuestos", 2)[0], 2022: cells(FR["A22"], "Flujo de operaciones sin impuestos", 2)[0]}
ncash = {2021: cells(FR["A21"], "PNT ex-proyectos infraestructura", 2)[0], 2022: cells(FR["A22"], "PNT ex-proyectos infraestructura", 2)[0]}
for y, k, w, nd in ((2023, A23, "1,433 (946) 904 -417", "1,121"), (2024, A24, "1,485 (1,048) 1,021 -584", "1,794"), (2025, A25, "2,023 (1,385) 1,104 -466", "1,341")):
    ocf[y] = eng(find(k, r"Cash flows from \(used in\) operating activities excluding tax payments " + w)[1])
    ncash[y] = eng(find(k, r"Consolidated Net Debt of ex-infrastructure project companies\* -(" + nd + r") ")[1])

REV = {2020: round(F21["sales"][1] / 1000, 4), 2021: round(F22["sales"][1] / 1000, 4), 2022: 7.551, 2023: 8.514, 2024: 9.148, 2025: 9.627}
find(A25, r"Revenue 2,715 2,505 9,627 9,148")
N21 = (f"€{b21['I-66 toll road, the stake held before the purchase of control']:,.0f}M of capital gain on the I-66 toll road in €{F21['continuing'][0]:,.0f}M from continuing operations (€{E21:.2f} a share; "
       f"€{F21['eps'][0]:.2f} with Services): a loss without it, as in the accounts' own result without one-off items")
N24 = (f"€{T[2024]['benefits_m']:,.0f}M of listed one-off gains after tax (Heathrow €{b24['Heathrow']:,.0f}M) in €{n24:,.0f}M from continuing operations (€{E24:.2f} a share), "
       f"€{T[2024]['income_without_benefits_m']:,.0f}M without them")
FULL = {2021: ("A21", F21["eps"][0], round(net21, 1), b21, c21, E21), 2022: ("A22", F22["eps"][0], round(F22["net"][0], 1), b22, c22, E22),
        2023: ("A23", 0.62, 460.0, b23, c23, E23), 2024: ("A24", 4.47, 3239.0, b24, {}, E24), 2025: ("A25", 1.24, 888.0, b25, c25, E25)}
find(A23, EPSR), find(A24, r"\(in euros\) Basic (4\.47) 0\.62 0\.24"), find(A25, r"Basic (1\.24) 4\.47 0\.62")
EXN = {2021: N21, 2024: N24}


def fy_actual(y):
    a, group, net, b, c, e = FULL[y]
    p = P[(y, 4)]
    out = dict(fy=y, eps=e, eps_group=group, net_income_m=net, accounts=FR[a], accounts_published=SOURCES[FR[a]]["published"], benefits_m=b, charges_m=c, one_off_test=T[y],
               excluded=not T[y]["kept"], quotes=[], revenue_m=p["sales"][0], sales_growth=round(pct(*p["sales"]), 1), pretax_margin=own[y][0], tax_rate=own[y][1])
    if y in EXN:
        out["excluded_note"] = EXN[y]
    return {"fy_actual": out}


for y in range(2021, 2027):
    for q in ((4,) if y == 2021 else (1, 2, 3) if y == 2026 else (1, 2, 3, 4)):
        add_print(y, q, fy_actual(y) if q == 4 else None)

# ── the history vintages ──
V20 = F["history_vintages"][7]
WHY = {2021: "Autopistas: Desarrollo, financiación y explotación de autopistas de peaje.", 2022: "Autopistas: Desarrollo, financiación y explotación de autopistas de peaje.",
       2023: "Toll roads: Development, financing and operation of toll roads.", 2024: "Toll Roads: Development, financing and operation of toll roads.",
       2025: "Highways: Development, financing and operation of highways."}
CYC20, CYCE = V20["why_quotes"][1], "the toll roads and aviation businesses are cyclical by nature and are closely linked to general economic conditions"
CYC = {2021: CYC20, 2022: CYC20, 2023: quote(A23, CYCE), 2024: quote(A24, CYCE), 2025: CYCE}
WF = {2021: "FY2021 accounts for the business, FY2020 accounts for the cycle", 2022: "FY2022 accounts for the business, FY2020 accounts for the cycle", 2023: "FY2023 accounts",
      2024: "FY2024 accounts", 2025: "FY2025 accounts for the business, FY2024 accounts for the cycle"}
BUS = {2021: "Construction, toll roads, airports", 2022: "Construction, toll roads, airports, energy", 2023: "Construction, toll roads, airports, energy",
       2024: "Construction, toll roads, airports, energy", 2025: "Construction, highways, airports, energy"}
OL = {y: V20["ocf_label"] if y < 2023 else "cash flow from operating activities outside infrastructure projects, before tax payments" for y in range(2021, 2026)}
base_norm = "IFRS basic EPS, equal to the diluted; the history starts after 2013, the last of the years out before it (2009 a loss; 2010 to 2013 fail the one-off test on listed gains)"
N18 = "; 2018 from continuing operations, as the FY2019 accounts first print it (a loss of €0.61 with Services); 2014 and 2017 with Services, as no report restates them"
NRM = {2021: base_norm + N18, 2022: base_norm + N18 + "; 2022 from continuing operations, as its own accounts print it (€0.25 for the group)",
       2023: base_norm + N18 + "; 2022 and 2023 from continuing operations: 2022 as the FY2023 accounts restate it (€0.32 in its own, before minority interests)"}
NRM[2024] = NRM[2023].replace("2014 and 2017 with Services", "2017 with Services").replace("no report restates them", "no report restates it")
NRM[2025] = NRM[2024].replace("2022 and 2023 from", "2022, 2023 and 2025 from")
EPSH = {2021: V20["eps_normalized"], 2022: {**V20["eps_normalized"], "2022": E22}, 2023: {**V20["eps_normalized"], "2022": E22R, "2023": E23}}
EPSH[2024] = EPSH[2023]
EPSH[2025] = {**EPSH[2023], "2025": E25}
RN = "sales, each year from the latest report that gives it; from 2017 on without Services, a discontinued operation: a seam, as no report restates the years before"
DOCS = {2021: ("A21", ["F21", "R21"]), 2022: ("A22", ["F22", "R22"]), 2023: ("A23", []), 2024: ("A24", []), 2025: ("A25", [])}
vintages, prev = [], V20
for y in range(2021, 2026):
    a, also = DOCS[y]
    k = FR[a]
    last_kept = max(int(z) for z in EPSH[y])
    rev = {**V20["revenue_b"], **{str(z): (P[(z, 4)]["sales"][0] / 1000 if z == y else REV[z]) for z in range(2020, y + 1)}}
    if y == 2021:
        rev["2021"] = round(F21["sales"][0] / 1000, 4)
    if y == 2022:
        rev["2022"] = round(F22["sales"][0] / 1000, 4)
    tests = {**V20["one_off_tests"], **({"2022": T[2022] if y == 2022 else T22R} if y >= 2022 else {}), **({"2023": T[2023]} if y >= 2023 else {}), **({"2025": T[2025]} if y == 2025 else {})}
    ex = {**V20["eps_excluded"], "2021": N21, **({"2024": N24} if y >= 2024 else {})}
    older = [prev["source"]] + [s for s in prev["also_sources"] if s not in prev.get("day_sources", [])]
    v = dict(published=SOURCES[k]["published"], source=k, also_sources=[FR[x] for x in also] + older, day_sources=[FR[x] for x in also], kind=f"FY{y} accounts", eps_normalized=EPSH[y],
             eps_excluded=ex, eps_reported={**V20["eps_reported"], **{str(z): FULL[z][1] for z in range(2021, y + 1)}}, one_off_tests=tests, normalization=NRM[y], revenue_b=rev,
             revenue_note=RN, shares_m={**V20["shares_m"], **{str(z): SH[z] for z in range(2021, y + 1)}}, shares_note=V20["shares_note"], groups=G[y],
             groups_basis=f"FY{y % 100:02d} segment sales ({SOURCES[k]['title'].split(' (')[0].split(', ')[1]}), before other and eliminations",
             prev_fy_sales_growth=round(pct(*P[(y, 4)]["sales"]), 1), fy_label=f"FY{y % 100:02d}", check_year=last_kept, prev_fy_pretax_margin=margin[last_kept][0], tax_rate=margin[last_kept][1],
             words_from=WF[y], why_quotes=[quote(k, WHY[y]), CYC[y]], ocf_b=ocf[y] / 1000, ocf_label=OL[y], net_cash_b=ncash[y] / 1000, discontinued=True, business=BUS[y])
    vintages.append(v)
    prev = v

# ── the dividends ──
MES = dict(zip("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(), range(1, 13)))
allp = [(d["source"], d["amount"], "right") for d in F["dividends"]]
divs = []
XD = {}                    # four notices of the amount leave the ex-date to the notice that announced the dividend
for f, a in CALENDAR.items():
    with open(os.path.join(DIR, a + ".txt"), encoding="utf-8") as fh:
        x = re.search(r"cotizarán ex-\s?dividendo a partir del (\d+) de (\w+) de (\d{4})", norm(fh.read()))
    XD[f] = f"{x[3]}-{MES[x[2]]:02d}-{int(x[1]):02d}"
for k, kind in DIV:
    f = SOURCES[k]["file"][:-4]
    m = find(k, r"es de (0,\d{2,3}) euros brutos por derecho" if kind == "right" else
             r"(?:dividendo a cuenta (?:adicional en metálico )?de|dividendo(?: a cuenta| en efectivo)? asciende a) (?:EUR )?(0,\d{4})(?: euros)? por")
    note = {"right": "a holder chose new shares, the market price of the right, or this cash price from the company", "scrip": "gross, in cash or new shares at the holder's choice",
            "cash": "gross, in cash"}[kind]
    if kind == "right":
        x = find(k, r"(\d+) de (\w+) de (\d{4})\. Comienzo del periodo de negociación de(?: los)? derechos")
    elif f not in XD:
        x = re.search(r"(\d+) (?:de )?(\w+) de (\d{4}) ?: (?:f|F)echa (?:e|E)x-dividendo", NTXT[k])
        assert x, f
    ex = XD[f] if f in XD else f"{x[3]}-{MES[x[2]]:02d}-{int(x[1]):02d}"
    allp.append((k, num(m[1]), kind))
    flex = [i for i, z in enumerate(allp) if z[2] != "cash"][-2:]
    parts = [z for i, z in enumerate(allp) if i in flex or (i > flex[0] and z[2] == "cash")]        # the last two flexible dividends, and a cash dividend declared since the older of them
    divs.append(dict(published=SOURCES[k]["published"], source=k, amount=num(m[1]), ex_date=ex, quote=m[0], annual=round(sum(z[1] for z in parts), 4), kind=kind,
                     parts=[z[0] for z in parts], note=note))

# ── the buyback programmes ──
programs = []
for k in PROG:
    f = SOURCES[k]["file"][:-4]
    if f == "o31764":
        q = quote(k, "elevando el importe máximo total de la inversión a 600.000.000 euros")
        text = "a buyback programme of up to €600M, raised from €300M"
    elif f == "o42735":
        q = quote(k, "por un importe máximo de 800 millones de euros, un máximo de 15 millones de acciones de Ferrovial")
        text = "a buyback programme of up to 15.0 million shares or €800M, its end date extended"
    else:
        q = find(k, r"Inversión máxima(?: neta)?:? (\d+) millones de euros")
        n = num(find(k, r"podrá exceder de (\d+) millones|no excederá de (\d+) millones")[0].split()[-2])
        text = f"a buyback programme of up to {n:.1f} million shares or €{q[1]}M" + (", for a capital reduction" if f in ("o14373", "o21053", "o25612", "o27994", "o33492") else "")
        q = q[0]
    programs.append(dict(published=SOURCES[k]["published"], source=k, text=text, quote=q))

notes = []
for f, repl, kind, text, q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes_2022.json"), encoding="utf-8")):
    k = NOTE[f]
    n = dict(published=SOURCES[k]["published"], source=k, kind=kind, text=text, quote=quote(k, q))
    if repl:
        n["replaces"] = NOTE[repl]
    notes.append(n)

# ── the parent's names ──
ISIN = "NL0015001FS8"
quote(NOTE["o22996"], "le será adjudicada una (1) Acción nueva por cada Acción de Ferrovial de la que sea titular")
names = [dict(published="2023-06-16", source=NOTE["o23093"], ratio_source=NOTE["o22996"], name="Ferrovial SE", isin=ISIN, home_member_state="the Netherlands",
              text="one share of Ferrovial SE for each share of Ferrovial, S.A., so the price series goes on", quote=quote(NOTE["o23093"], ISIN)),
         dict(published="2026-04-30", source=NOTE["o40601"], ratio_source=NOTE["o22996"], name="Ferrovial N.V.", isin=ISIN, home_member_state="the Netherlands",
              text="the same company in another legal form, after the exchange of one share for one in June 2023, so the price series goes on",
              quote=quote(NOTE["o40601"], "legal y comercial de la Sociedad pasa a ser Ferrovial N.V."))]
quote(NOTE["o40601"], "la Sociedad conserva su personalidad jurídica")

# ── the equity-accounted stakes, for the text on what net profit holds ──
stakes = [dict(published=SOURCES[NOTE["o31745"]]["published"], source=NOTE["o31745"], quote=quote(NOTE["o31745"], "Ferrovial posee ahora acciones representativas del 5,25%"),
               text="The 407 ETR (43.23%) is equity accounted: its profit is in net profit, not in sales or margins. Ferrovial still holds 5.25% of Heathrow"),
          dict(published=SOURCES[NOTE["o35192"]]["published"], source=NOTE["o35192"], quote=quote(NOTE["o35192"], "aumentando su titularidad en la autopista canadiense del 43,23% al 48,29%"),
               text="The 407 ETR (48.29%) is equity accounted: its profit is in net profit, not in sales or margins. Ferrovial still holds 5.25% of Heathrow, with its sale agreed"),
          dict(published=SOURCES[NOTE["o35654"]]["published"], source=NOTE["o35654"], quote=quote(NOTE["o35654"], "COMUNICA EL CIERRE DE LA VENTA DE LA TOTALIDAD DE SU PARTICIPACIÓN EN HEATHROW"),
               text="The 407 ETR (48.29%) is equity accounted: its profit is in net profit, not in sales or margins")]

# ── the themes, read on the accounts' own words ──
reads = []
gone = lambda k, w: not re.search(w, NTXT[k], re.I)
KS = {2021: FR["A21"], 2022: FR["A22"], 2023: A23, 2024: A24, 2025: A25}
assert all(gone(k, r"streaming") and gone(k, r"criptomon|criptoact|bitcoin|\bcrypto(?!gam)") and gone(k, r"\bGLP") for k in KS.values())
CLOUD = {2021: "en entornos cloud", 2022: "En el marco del programa Journey to Cloud", 2023: "mobile devices and cloud environments", 2024: "endpoints and cloud environments",
         2025: "Migration of corporate applications and functions to the cloud"}
ECO = {2021: "patrones de comportamiento relacionados con el teletrabajo y el comercio electrónico", 2022: "relacionado con el aumento del comercio electrónico",
       2023: "impact of e-commerce on heavy vehicles traffic", 2024: "impact of e-commerce on heavy vehicles traffic", 2025: "impact of e-commerce on heavy vehicles traffic"}
ENE = {2021: "Los compromisos de descarbonización demandarán nuevas infraestructuras energéticas", 2022: "los compromisos de descarbonización están acelerando la inversión en energías renovables",
       2023: "Energy transition targets increase the demand for new energy infrastructure", 2024: "Energy is focused on developing projects for the energy transition",
       2025: "Energy is focused on developing projects for the energy transition"}
EV = {2021: "invertir en activos relacionados con el vehículo eléctrico", 2022: "invierte en el sector del vehículo eléctrico", 2023: "invests in the electric vehicle sector",
      2024: "the development of electric vehicle (EV) charging networks", 2025: "the development of electric vehicle (EV) charging networks"}
AI = {2021: ("artificial intelligence", "modelos predictivos basados en inteligencia artificial para la estimación de costes de ofertas"),
      2022: ("artificial intelligence", "establecer sistemas de inteligencia artificial y análisis de datos que permitan predecir los precios"),
      2023: ("generative AI", "Generative AI helps to improve efficiency but also presents risks"), 2024: ("generative AI", "Promotion of generative AI in collaboration with Microsoft"),
      2025: ("generative AI", "driven by generative artificial intelligence, both for optimization purposes")}
AV = {2021: "Será la primera autopista que incorporará AIVIA - el sistema de V2I de Ferrovial para el vehículo autónomo", 2023: "ensures that conventional and autonomous vehicles can coexist in harmony"}
SEG = {2021: "construction, toll roads and airports, with Services discontinued", 2022: "construction, toll roads, airports, and energy and mobility", 2023: "construction, toll roads, airports, and energy and mobility",
       2024: "construction, toll roads, airports and energy", 2025: "construction, highways, airports and energy"}
for y, k in KS.items():
    r = {"CLOUD": f"the mentions are of the group's own systems ('{quote(k, CLOUD[y])}')",
         "ECOMMERCE": f"no segment sells to consumers in shops; the accounts name it for its effect on traffic ('{quote(k, ECO[y])}')",
         "STREAMING": "no mention of streaming",
         "ENERGY_TRANSITION": f"the segments are {SEG[y]}; none holds oil, gas or coal reserves or refines; the accounts name it as a source of demand for infrastructure ('{quote(k, ENE[y])}')",
         "EV": f"no segment makes engines or parts or sells fuel; the accounts name electric vehicles as a source of business ('{quote(k, EV[y])}')",
         "CRYPTO": "no mention of crypto-assets; no segment is a bank, an exchange or a payments network",
         "GENAI": f"no segment sells software, information, teaching or staff hours; the accounts name {AI[y][0]} as a tool of the group's own ('{quote(k, AI[y][1])}')"
                  + (f", and self-driving cars as users of its roads ('{quote(k, AV[y])}')" if y in AV else ""),
         "GLP1": "no mention of GLP-1 drugs; no segment sells food, drinks or medical devices"}
    reads += [dict(theme=t, published=SOURCES[k]["published"], source=k, doc=f"FY{y} accounts", reading="out of scope, " + s) for t, s in r.items()]

F["_doc"] = ("Ferrovial (Bolsa de Madrid: FER; Yahoo FER.MC, euros): dated facts from documents registered with the CNMV, generated by "
             "retro/generators/fer/gen_fer.py, gen_fer_2014.py, gen_fer_2018.py and gen_fer_2022.py (retro/README.md, 'FER'). Never type a number here by hand.")
F["sources"].update(SOURCES)
for k, v in (("prints", prints), ("history_vintages", vintages), ("dividends", divs), ("buyback_programs", programs), ("notes", notes), ("theme_reads", reads), ("company_names", names)):
    F[k] += v
    assert [p["published"] for p in F[k]] == sorted(p["published"] for p in F[k]), k
F["stakes"] = stakes
with open(FACTS, "w", encoding="utf-8") as fh:
    json.dump(F, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_fer_2022.json"), "w", encoding="utf-8") as fh:
    json.dump({os.path.join(DIR, SOURCES[k]["file"]): sorted(set(v)) for k, v in quotes.items() if v}, fh, ensure_ascii=False, indent=1)
for n, t in (*((str(y), T[y]) for y in T), ("2022 group", T22G), ("2022 split", T22S), ("2022 restated", T22R), ("2022 restated, split", test(n23[1], {**b22, "hedge": hedge22}, c22)),
             ("2022 group, split", test(186.0, {**b22, "d": d22, "hedge": hedge22}, c22)), ("2023 prior-year tax", T23P), ("2025 with tax", T25T)):
    print(n, t)
for p in prints:
    r = p["raw"]
    print(p["quarter"], p["published"], r["sales_ytd"], r["rbe_ytd"], r["re_ytd"], r["np_ytd"], r["order_book"], r["order_book_prior"], p["accounts_later"] if "accounts_later" in p else (r["traffic_pct"], r["comparable_pct"]))
print(SH, [(d["ex_date"], d["amount"], d["annual"]) for d in divs], G, ocf, ncash, margin, own)
print([p["text"] for p in programs])
