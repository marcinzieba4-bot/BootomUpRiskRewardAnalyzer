#!/usr/bin/env python3
"""
Ferrovial, S.A. (Madrid: FER; Yahoo FER.MC, euros): retro/facts/FER.json from the documents registered with the CNMV, the Spanish
regulator (retro/README.md, "FER"). Every figure is read from its labelled row and checked by arithmetic; none is typed.

    python3 -I retro/generators/fer/gen_fer.py DIR            # writes retro/facts/FER.json and DIR/checklist_fer.json
    python3 -I retro/tools/verbatim.py DIR/checklist_fer.json

DIR holds each document as <file>.txt (pdftotext -layout of the PDF at the source's url): SOURCES names them.

What the sheet holds so far: whose share the price series is (the listing), and each full year reported on the merged share with the
one-off items its own accounts list after tax, for the gate in retro/build_fer.py. The range that builds the first model adds the
quarters, signals and thresholds here.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
DIR = sys.argv[1]
AUD = "https://www.cnmv.es/portal/Consultas/ifa/listadoifa.aspx?id=0&nif=A81939209"
IFI = "https://www.cnmv.es/portal/consultas/ifi/listaifi.aspx?nif=A81939209"
HRG = "https://www.cnmv.es/portal/HR/ResultadoBusquedaHR.aspx?nif=A-28606556"
DOC = "https://www.cnmv.es/webservices/verdocumento/ver?e="

SOURCES = {
    "FR1": dict(published="2009-12-01", release_time="registered with the CNMV 2009-12-01 18:10 (Madrid)", file="116994.txt", listed_on=HRG,
                title="Cintra and Grupo Ferrovial, documento equivalente al folleto informativo of the merger (relevant fact no. 116994)",
                url=DOC + "Hw913Z%2fOQzEHmnDWffszFrojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV",
                supports="the official closes of Grupo Ferrovial and of Cintra at 30 April 2009, printed side by side"),
    "FR2": dict(published="2009-12-03", release_time="registered with the CNMV 2009-12-03 19:26 (Madrid)", file="117120.txt", listed_on=HRG,
                title="Sociedad de Bolsas, Instruccion Operativa 124/2009 (relevant fact no. 117120)",
                url=DOC + "pxbx%2bqdXXx%2bLwELJcDC89Lojc5caDaczWitwUsYwRmRQSRh0dt1K2vXNhAR3mLSV",
                supports="Grupo Ferrovial's exclusion from trading, and the admission of the merged company's 733,510,255 shares"),
    "FR3": dict(published="2010-02-23", release_time="registered with the CNMV 2010-02-23 10:20 (Madrid), during the session", file="2H09.txt",
                listed_on=IFI, title="Ferrovial, S.A., informacion financiera intermedia, II semestre de 2009 (register no. 2010025442)",
                url=DOC + "91YXr2XbOroPeesZQc2BDdvu4DWBrhQEWYJGYjBHx5L1xVx9TYwe6nqlQTLZolJy", supports="2009's EPS"),
    "FR4": dict(published="2010-03-03", release_time="the CNMV register's publication date 2010-02-24 (no time) and the PDF's modification "
                "2010-03-02: counted from the next trading day after 2010-03-02", file="11710.txt", listed_on=AUD,
                title="Ferrovial, S.A., cuentas anuales 2009 (audited annual accounts, CNMV register no. 11710)",
                url="https://www.cnmv.es/AUDITA/2009/11710.pdf",
                supports="2009's net result; the four-for-one exchange and how the average shares are counted"),
    "FR5": dict(published="2011-02-23", release_time="registered with the CNMV 2011-02-23 08:50 (Madrid), before the open", file="2H10.txt",
                listed_on=IFI, title="Ferrovial, S.A., informacion financiera intermedia, II semestre de 2010 (register no. 2011026499)",
                url=DOC + "H64%2bf%2bAse8mLErODej6DVKYGvByQn2t6cnzB74nRVmj1xVx9TYwe6nqlQTLZolJy", supports="2010's EPS"),
    "FR6": dict(published="2011-02-25", release_time="the CNMV register's publication date 2011-02-24 (no time) and the PDF's modification of "
                "that day: counted from the next trading day", file="12501.txt", listed_on=AUD,
                title="Ferrovial, S.A., cuentas anuales 2010 (audited annual accounts, CNMV register no. 12501)",
                url="https://www.cnmv.es/AUDITA/2010/12501.pdf", supports="2010's net result and its one-off items after tax (note 25)"),
    "FR7": dict(published="2012-02-24", release_time="registered with the CNMV 2012-02-23 17:41 (Madrid), after the close: counted from the "
                "next trading day", file="2H11.txt", listed_on=IFI,
                title="Ferrovial, S.A., informacion financiera intermedia, II semestre de 2011 (register no. 2012027573)", url=None,
                supports="2011's EPS, and 2010's on the shares of the merged company"),
    "FR8": dict(published="2012-02-27", release_time="the CNMV register's publication date 2012-02-24 (no time): counted from the next trading "
                "day", file="13310.txt", listed_on=AUD,
                title="Ferrovial, S.A., cuentas anuales 2011 (audited annual accounts, CNMV register no. 13310)",
                url="https://www.cnmv.es/AUDITA/2011/13310.pdf",
                supports="2011's net result, the gain on losing control of BAA and the other one-off items after tax (note 26)"),
    "FR9": dict(published="2013-02-20", release_time="registered with the CNMV 2013-02-19 17:58 (Madrid), after the close: counted from the "
                "next trading day", file="2H12.txt", listed_on=IFI,
                title="Ferrovial, S.A., informacion financiera intermedia, II semestre de 2012 (register no. 2013025459)",
                url=DOC + "qGFQejX1JcUIaO7O6W%2f25bfW1kklNM0LN1GCy7jQ2571xVx9TYwe6nqlQTLZolJy",
                supports="2012's EPS, and 2011's as restated"),
    "FR10": dict(published="2013-02-20", release_time="registered with the CNMV 2013-02-19 18:00 (Madrid), after the close: counted from the "
                 "next trading day", file="182435.txt",
                 listed_on="https://www.cnmv.es/portal/HR/ResultadoBusquedaHR.aspx?nif=A81939209",
                 title="Ferrovial, Resultados enero-diciembre 2012 (relevant fact no. 182435)", url=None,
                 supports="2012's gains, which the report calls 'extraordinarios'"),
    "FR11": dict(published="2013-02-21", release_time="the CNMV register's publication date 2013-02-20 (no time): counted from the next trading "
                 "day", file="14103.txt", listed_on=AUD,
                 title="Ferrovial, S.A., cuentas anuales 2012 (audited annual accounts, CNMV register no. 14103)",
                 url="https://www.cnmv.es/AUDITA/2012/14103.pdf", supports="2012's net result and its one-off items after tax (notes 9 and 24)"),
    "FR12": dict(published="2012-02-24", release_time="registered with the CNMV 2012-02-23 18:37 (Madrid), after the close: counted from the "
                 "next trading day", file="158709.txt",
                 listed_on="https://www.cnmv.es/portal/HR/ResultadoBusquedaHR.aspx?nif=A81939209",
                 title="Ferrovial, Resultados enero-diciembre 2011 (relevant fact no. 158709)", url=None,
                 supports="2011's net result and the gain on losing control of BAA, public before the accounts"),
    "FR13": dict(published="2011-02-23", release_time="registered with the CNMV 2011-02-23 09:37 (Madrid), during the session",
                 file="138672.txt", listed_on="https://www.cnmv.es/portal/HR/ResultadoBusquedaHR.aspx?nif=A81939209",
                 title="Ferrovial, Resultados enero-diciembre 2010 (relevant fact no. 138672)", url=None,
                 supports="2010's net result and the gain on the 407 ETR, public before the accounts"),
}
URLS = json.load(open(os.path.join(DIR, "urls.json"), encoding="utf-8"))      # the links the register builds per document
for k in ("FR7", "FR10", "FR12", "FR13"):
    SOURCES[k]["url"] = URLS[k]

norm = lambda s: re.sub(r"\s+", " ", s)
TXT = {k: open(os.path.join(DIR, s["file"]), encoding="utf-8", errors="replace").read() for k, s in SOURCES.items()}
quotes = {k: [] for k in SOURCES}


def quote(src, s):
    """S, which must stand word for word in SRC (whitespace collapsed)."""
    assert norm(s) in norm(TXT[src]), (src, s)
    quotes[src].append(s)
    return s


def num(s):
    """A Spanish figure: 1.269 is a thousand and more, 0,97 a decimal, -x or (x) negative."""
    neg = s.startswith("-") or s.startswith("(")
    v = float(s.strip("-()").replace(".", "").replace(",", "."))
    return -v if neg else v


NUM = r"(\(?-?\d[\d.]*(?:,\d+)?\)?)"


def row(src, label, n, after=None, which=0):
    """The N figures at the end of the WHICH-th line that starts with LABEL (after the text AFTER)."""
    t = TXT[src]
    if after:
        assert after in t, (src, after)
        t = t[t.rindex(after):]
    hits = re.findall(r"^[ ]*" + re.escape(label) + r"[^\n]*?" + r"\s+".join([NUM] * n) + r"[ ]*$", t, re.M)
    assert len(hits) > which, (src, label, "no such row")
    h = hits[which]
    return [num(x) for x in ((h,) if isinstance(h, str) else h)]


def eps(src, fy):
    """Basic and diluted EPS of the year and the year before, from the interim form's consolidated chapter."""
    t = TXT[src]
    assert re.search(r"FECHA DE CIERRE DEL PERIODO\s+31/12/%d" % fy, t), (src, fy)
    out = []
    for label, code in (("Básico", "1290"), ("Diluido", "1295")):
        m = re.search(r"^ *%s +%s +(?:%s +%s +)?%s +%s *$" % (label, code, NUM, NUM, NUM, NUM), t, re.M)
        assert m, (src, label)
        out.append((num(m[3]), num(m[4])))
    assert out[0] == out[1], (src, "basic and diluted differ")
    return out[1]


def test(net, benefits, charges):
    """r2's two one-off tests on the after-tax items the accounts list, in EUR million (benefits > 0, charges < 0)."""
    b, c = sum(benefits.values()), sum(charges.values())
    without = net - b
    kept = net > 0 and not b > without and not -c > net
    netted = net > 0 and not (b + c) > net - (b + c)
    return dict(benefits_m=round(b, 1), charges_m=round(c, 1), income_without_benefits_m=round(without, 1),
                income_without_all_m=round(net - b - c, 1), kept=kept, kept_if_netted=netted)


# ── the listing ──
quote("FR2", "código Isin ES0162601019, y código de contratación en SIBE FER")
last_day = quote("FR2", "todas las órdenes que queden pendientes al término de la sesión del día 3 de Diciembre de 2009 quedarán automáticamente canceladas")
adm = quote("FR2", "con fecha 7 de diciembre de 2009, se admiten a negociación 733.510.255 acciones pertenecientes a la Sociedad FERROVIAL, S.A.")
ex = quote("FR4", "canje de cuatro acciones de Cintra por una de Grupo")
gf, ci, _ = row("FR1", "A 30 de Abril de 2009", 3)
listing = dict(first_trading_day="2009-12-07", exchange="Bolsa de Madrid", symbol="FER", yahoo="FER.MC", currency="EUR", isin="ES0118900010",
               shares=733510255, source="FR2", quote=adm,
               predecessor=dict(name="Grupo Ferrovial, S.A.", isin="ES0162601019", last_trading_day="2009-12-03", quote=last_day),
               before=dict(name="Cintra, Concesiones de Infraestructuras de Transporte, S.A.", first_trading_day="2004-10-27",
                           note="Yahoo's FER.MC closes from 2004-10-27 to 2009-12-04 are Cintra's: never read by the builder"),
               side_by_side=dict(date="2009-04-30", grupo_ferrovial=gf, cintra=ci, source="FR1"),
               exchange_ratio=dict(cintra=4, grupo_ferrovial=1, source="FR4", quote=ex))

# ── the full years reported on the merged share, each with its own accounts' items after tax ──
# 2009: a loss. The accounts divide by the shares of two companies in time, as they say
e09, _ = eps("FR3", 2009)
net09, _ = row("FR4", "Resultado neto atribuible a la sociedad dominante (*)", 2)
sh09, _ = row("FR4", "Número medio ponderado de acciones en circulación (miles acciones)", 2)
assert round(net09 / (sh09 / 1000), 2) == e09 == -0.16

# 2010: note 25
e10, _ = eps("FR5", 2010)
net10, _ = row("FR6", "Resultado neto atribuible a la sociedad dominante (*)", 2)
sh10, _ = row("FR6", "Número medio ponderado de acciones en circulación (miles acciones)", 2)
assert round(net10 / (sh10 / 1000), 2) == e10 == 3.67
N25 = "Resultados reconocidos en 2010"
last1 = lambda src, label, after, which=0: row(src, label, 4, after, which)[3]
b10 = {"10% of the 407 ETR toll road and the retained stake at market value": last1("FR6", "10% ETR 407", N25),
       "Chilean toll roads": last1("FR6", "Autopistas Chilenas", N25), "APP": last1("FR6", "APP", N25),
       "US Retail": last1("FR6", "US Retail", N25), "Naples airport": last1("FR6", "Aeropuerto de Nápoles", N25),
       "other airport disposals": last1("FR6", "Otras enajenaciones", N25), "Tubelines": last1("FR6", "Plusvalía Tubelines", N25),
       "other disposals": last1("FR6", "Otros resultados por enajenaciones", N25)}
c10 = {"impairments at BAA": last1("FR6", "Deterioros de valor (Ver Nota 24)", N25), "impairments at Cintra": last1("FR6", "Deterioros de valor (Ver Nota 24)", N25, 1),
       "other impairments": last1("FR6", "Otros resultados por deterioros", N25)}
tot10 = last1("FR6", "Deterioro y resultados por enajenaciones de inmovilizado", N25)
assert abs(sum(b10.values()) + sum(c10.values()) - tot10) <= 1.5, (sum(b10.values()), sum(c10.values()), tot10)   # rounding to millions

# 2011: note 26 and the gain in discontinued operations
e11, e10r = eps("FR7", 2011)
net11, net10r = row("FR8", "Resultado del ejercicio atribuido a la sociedad dominante", 6)[2::3]
assert net10r == net10 and round(net11 / 733.51025, 2) == e11 == 1.73 and round(net10 / 733.51025, 2) == e10r == 2.95
N26 = "Resultados reconocidos en 2011:"
b11 = {"BAA, on losing control": row("FR8", "- Plusvalía", 6)[2], "Swissport": last1("FR8", "Swissport", N26), "Trados 45": last1("FR8", "Trados 45", N26)}
c11 = {"Chilean toll roads": last1("FR8", "Autopistas Chilenas", N26), "impairments": last1("FR8", "Deterioros de valor", N26)}
q11 = [quote("FR12", s) for s in ("El Resultado neto alcanza 1.269 millones de euros", "una plusvalía de 847 millones de euros")]
assert net11 == 1269 and b11["BAA, on losing control"] == 847
tot11 = last1("FR8", "Deterioro y resultados por enajenaciones de inmovilizado", N26)
assert abs(sum(b11.values()) - b11["BAA, on losing control"] + sum(c11.values()) - tot11) <= 1.5

# 2012: note 24, and note 9's items inside HAH's contribution, which the accounts call 'impactos positivos no recurrentes'
e12, e11r = eps("FR9", 2012)
net12, net11r = row("FR11", "Resultado neto atribuible a la sociedad dominante (millones euros)", 2)
assert round(net12 / 733.51025, 2) == e12 == 0.97 and round(net11r / 733.51025, 2) == e11r == 1.69
N24 = "Resultados reconocidos en 2012:"
q12 = [quote("FR11", s) for s in (
    "son de señalar determinados impactos positivos no recurrentes, destacando el impacto generado por los ajustes de valor razonable por derivados",
    "(65 millones de euros en el resultado neto asignable a Ferrovial)", "a Ferrovial de 90 millones de euros)",
    "(98 millones de euros atribuibles a Ferrovial)")]
q12r = [quote("FR10", s) for s in ("siguientes extraordinarios: 98 millones por la plusvalía de la venta del", "puntos de la tasa impositiva en RU (€90Mn) y 65 millones por valoración",
                                   "del 16,34% en HAH ascendió a 186 millones")]
grab = lambda q: float(re.search(r"(\d+) millones de euros", q)[1])
b12 = {"16.34% of Heathrow Airport Holdings": row("FR11", "Heathrow Airport Holdings", 3, N24)[2], "Edinburgh airport, HAH's sale": grab(q12[3]),
       "the UK tax rate cut on HAH's deferred taxes": grab(q12[2]), "HAH's derivatives at fair value": grab(q12[1])}
c12 = {"impairments": row("FR11", "Deterioros de valor", 4, N24)[3]}
tot12 = row("FR11", "Deterioro y resultados por enajenaciones de inmovilizado", 4, N24)[3]
assert b12["16.34% of Heathrow Airport Holdings"] == 186 and abs(186 + sum(c12.values()) - tot12) <= 1.5

prints = []


def full_year(fy, src, accounts, e, net, b, c, quotes_=(), also=()):
    t = test(net, b, c)
    p = dict(quarter=f"Q4 {fy}", fy=fy, q=4, published=SOURCES[src]["published"], source=src, release_time=SOURCES[src]["release_time"],
             fy_actual=dict(fy=fy, eps=e, net_income_m=net, accounts=accounts, accounts_published=SOURCES[accounts]["published"],
                            benefits_m=b, charges_m=c, one_off_test=t, excluded=not t["kept"], quotes=list(quotes_)))
    if also:
        p["fy_actual"]["also_sources"] = list(also)
    assert SOURCES[accounts]["published"] >= p["published"]
    prints.append(p)


full_year(2009, "FR3", "FR4", e09, net09, {}, {})
full_year(2010, "FR5", "FR6", e10, net10, b10, c10)
full_year(2011, "FR7", "FR8", e11, net11, b11, c11)
full_year(2012, "FR9", "FR11", e12, net12, b12, c12, q12 + q12r, ("FR10",))
# the results reports' own lists, for the days between a year's results and its audited accounts
q10 = [quote("FR13", s) for s in ("Resultado neto positivo 2.163 millones", "2.471 millones de euros, correspondientes a la venta del 10%")]
assert net10 == 2163 and b10["10% of the 407 ETR toll road and the retained stake at market value"] == 2471
prints[1]["fy_actual"]["release_test"] = dict(source="FR13", quotes=q10, **test(net10, {"407 ETR": 2471.0}, {}))
prints[3]["fy_actual"]["release_test"] = dict(source="FR10", quotes=q12r, **test(net12, b12, {}))      # the same four gains
prints[2]["fy_actual"]["release_test"] = dict(source="FR12", quotes=q11, **test(net11, {"BAA": 847.0}, {}))   # until the accounts are public
prints[2]["fy_actual"]["restates_eps"] = {"2010": e10r}
prints[3]["fy_actual"]["restates_eps"] = {"2011": e11r}
assert [p["fy_actual"]["excluded"] for p in prints] == [True] * 4

facts = dict(
    _doc="Ferrovial, S.A. (Bolsa de Madrid: FER; Yahoo FER.MC, euros): dated facts from documents registered with the CNMV, generated by "
         "retro/generators/fer/gen_fer.py (retro/README.md, 'FER'). Never type a number here by hand. It holds what the gate reads; the "
         "range that builds the first model adds the quarters, signals and thresholds.",
    ticker="FER", company="Ferrovial, S.A.", price_basis="Yahoo's close as traded (no split or factor recorded), read from the merged share's first session on",
    series_start=listing["first_trading_day"], listing=listing, sources=SOURCES, prints=prints,
    history_vintages=[dict(published=SOURCES["FR2"]["published"], source="FR2", kind="admission notice", eps_normalized={},   # no year yet
                           note="the merged share's first record: it has reported no full year")], dividends=[], events=[])
with open(os.path.join(ROOT, "retro", "facts", "FER.json"), "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_fer.json"), "w", encoding="utf-8") as fh:
    json.dump({os.path.join(DIR, SOURCES[k]["file"]): v for k, v in quotes.items() if v}, fh, ensure_ascii=False, indent=1)
for p in prints:
    a = p["fy_actual"]
    print(p["fy"], a["eps"], a["net_income_m"], a["one_off_test"])
