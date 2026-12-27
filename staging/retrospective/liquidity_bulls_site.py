#!/usr/bin/env python3
"""
Build (and optionally deploy) LiquidityBulls' pages in the Discretionary AI Strategies section of zembihf.xyz.

    python3 staging/retrospective/liquidity_bulls_state.py compute OUT   # the engine (minutes)
    python3 staging/retrospective/liquidity_bulls_state.py assemble OUT  # state.json and the CSVs
    python3 staging/retrospective/liquidity_bulls_site.py OUT            # the pages, into OUT/site/
    python3 staging/retrospective/liquidity_bulls_site.py OUT --deploy   # also: back up, upload, invalidate
    python3 staging/retrospective/liquidity_bulls_refresh.py              # all of it, as the daily scheduled task runs it

The section's layout is CycleAnalyzer's (scripts/site_discretionary.py there): a registry the hub renders from, and
for each strategy four tab pages, a feed and downloads. Deploying upserts this strategy's registry entry and keeps every
other entry, refreshes the hub's inline copy of the registry, backs up every object it replaces under
backups/<stamp>-discretionary/, uploads, and invalidates the CloudFront paths. The page style (liquidity_bulls_site.css)
is the section's own. It renders a version-2.0 state (liquidity_bulls_state.py compute without --v1). HINDSIGHT: see
LIQUIDITY_BULLS.md. Model output, not investment advice.
"""
import datetime
import html
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SID, NAME = "liquiditybulls", "LiquidityBulls"
BASE = f"/discretionary-ai/{SID}"
TABS = [("now", "What is on now"), ("strategy", "Strategy"), ("backtest", "Backtest"), ("trades", "Trades")]
BUCKET, PREFIX, DIST = "s3bucketmz", "veerock-site/static", "E15IJW4438D21G"
MINUS = "−"
CSS = open(os.path.join(HERE, "liquidity_bulls_site.css")).read()
GOLD, INK, BLUE, GREEN, RED, GREY = "#9a6f12", "#12122a", "#2a78d6", "#1baf7a", "#dc2626", "#8b90ab"
PICKS = "The ten picks, always held"
SECTOR_NAME = {"TECH": "Tech", "MEDIA": "Media & telecom", "ENERGY": "Energy", "MATERIALS": "Materials",
               "INDUSTRIALS": "Industrials", "DISCRETIONARY": "Consumer disc.", "STAPLES": "Staples", "HEALTH": "Health",
               "FINANCIALS": "Financials", "UTILITIES": "Utilities"}
FRAME_JS = """
(function(){
  var inFrame=false;try{inFrame=window.self!==window.top}catch(e){inFrame=true}
  if(inFrame)document.documentElement.classList.add('embedded');
  function post(){if(!inFrame)return;try{parent.postMessage({daiHeight:document.documentElement.scrollHeight,daiPage:location.pathname},location.origin)}catch(e){}}
  window.addEventListener('load',post);
  document.addEventListener('DOMContentLoaded',function(){
    if(window.ResizeObserver){new ResizeObserver(post).observe(document.body)}else{setInterval(post,1000)}
    post();
  });
  document.addEventListener('toggle',post,true);
})();
"""
CHART_HELPERS = r"""
var MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];function MON(l){var m=/^(\d{4})-(\d{2})/.exec(l);return m?MN[+m[2]-1]+' '+m[1].slice(2):l}
function C(id,cfg){var el=document.getElementById(id);if(!el||!window.Chart)return;return new Chart(el,cfg)}
var GRID='#eeeef3',TICK='#8b90ab';
function base(yfmt,nd){nd=(nd===undefined)?2:nd;return{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
 plugins:{legend:{display:false},tooltip:{callbacks:{label:function(c){return ' '+c.dataset.label+': '+(yfmt==='%'&&c.parsed.y>0?'+':'')+c.parsed.y.toFixed(nd)+(yfmt||'')}}}},
 scales:{x:{grid:{display:false},ticks:{color:TICK,maxTicksLimit:6,autoSkip:true,maxRotation:0,callback:function(v){var l=this.getLabelForValue(v);return l?MON(l):l}}},y:{grid:{color:GRID},ticks:{color:TICK,callback:function(v){return v+(yfmt||'')}}}}}}
function line(label,data,color,w,dash){return{label:label,data:data,borderColor:color,backgroundColor:color,borderWidth:w||2,pointRadius:0,pointHoverRadius:4,tension:0,borderDash:dash||[]}}
var shade={id:'shade',beforeDatasetsDraw:function(ch){var o=ch.options.plugins.shade;if(!o||!o.on)return;var x=ch.scales.x,a=ch.chartArea,c=ch.ctx,n=o.on.length;c.save();c.fillStyle=o.color||'rgba(21,128,61,.08)';
 var s=-1;for(var i=0;i<=n;i++){var v=i<n&&o.on[i];if(v&&s<0)s=i;if(!v&&s>=0){var x0=x.getPixelForValue(s),x1=x.getPixelForValue(Math.min(i,n-1));c.fillRect(x0,a.top,Math.max(1,x1-x0),a.bottom-a.top);s=-1}}c.restore()}};
"""


# ---------------------------------------------------------------- formatting
def e(x):
    return html.escape(str(x), quote=True)


def sg(x, nd=1, unit="%", plus=True):
    if x is None:
        return "—"
    if round(abs(x), nd) == 0:
        return f"{0:.{nd}f}{unit}"
    s = f"{abs(x):.{nd}f}{unit}"
    return (MINUS if x < 0 else ("+" if plus else "")) + s


def cl(x):
    return "" if x is None or round(x, 2) == 0 else ("pos" if x > 0 else "neg")


MO = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def day(s, year=True):
    if not s:
        return "—"
    d = datetime.date.fromisoformat(s[:10])
    return f"{d.day} {MO[d.month - 1]}" + (f" {d.year}" if year else "")


def wday(s):
    d = datetime.date.fromisoformat(s[:10])
    return ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][d.weekday()] + " " + day(s)


def next_day(s):
    d = datetime.date.fromisoformat(s) + datetime.timedelta(days=1)
    while d.weekday() >= 5:
        d += datetime.timedelta(days=1)
    return d.isoformat()


def lc(s):
    """Lower-case a reason's first letter for use mid-sentence, but keep an acronym such as SPY."""
    return s if s[:2].isupper() else s[:1].lower() + s[1:]


def legend(items):
    return '<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{e(t)}</span>' for t, c in items) + "</div>"


def tile(k, v, s="", c=""):
    return f'<div class="tile"><div class="k">{e(k)}</div><div class="v {c}">{v}</div><div class="s">{s}</div></div>'


def shell(title, active, body, data=None, charts=""):
    nav = "".join(f'<a href="{BASE}/{k}/index.html" class="{"on" if k == active else ""}">{e(v)}</a>' for k, v in TABS)
    js_data = f"<script>window.D={json.dumps(data, separators=(',', ':'))};</script>" if data is not None else ""
    chart_js = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>'
                f"<script>{CHART_HELPERS}{charts}</script>") if charts else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} — ZembiHF</title><meta name="description" content="{NAME}, a Discretionary AI strategy on ZembiHF: {e(title)}.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Playfair+Display:wght@700&display=swap">
<style>{CSS}
.kv{{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;font-size:14px}}.kv b{{font-weight:600}}
.names{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}}.names span{{font-size:12.5px;font-weight:600;padding:3px 8px;border:1px solid var(--line);border-radius:6px;background:#fff;font-variant-numeric:tabular-nums}}
.names span small{{color:var(--faint);font-weight:400;margin-left:4px}}
td.wrap{{white-space:normal;min-width:240px;max-width:360px;text-align:left;font-size:12px}}td.why{{white-space:normal;min-width:130px;text-align:left}}
.doc td,.doc th{{text-align:left}}
</style><script>{FRAME_JS}</script></head><body>
<nav class="topnav"><div class="in"><a class="brand" href="/discretionary-ai/#{SID}/{active}">ZembiHF <span>·</span> {NAME}</a>{nav}<a href="/discretionary-ai/">All strategies</a></div></nav>
<div class="wrap">{body}
<footer class="pg">{NAME} is model output from AI-written company research and public Fed data, tracked on paper; it is not investment advice. Its rules were chosen with hindsight on 2008–2026 data. Past and simulated performance is not indicative of future results.</footer>
</div>{js_data}{chart_js}</body></html>"""


# ---------------------------------------------------------------- What is on now
def page_now(S):
    A, G, P = S["asof"], S["signals"], S["performance"]
    L, T = G["liquidity"], G["trend"]
    per = {r["label"]: r for r in P["periods"]}
    on = G["position"] == "IN"
    lt = S["last_trade"]
    book = S["book_now"]["weights"]
    nb = len(book)
    wk = datetime.date.fromisoformat(A["h41_week"])
    h41_wed, h41_rel, h41_use = ((wk + datetime.timedelta(days=n)).isoformat() for n in (7, 8, 12))
    pos_line = (f"<b>Position: in the market</b>, holding the {nb}-name book." if on else
                f"<b>Position: cash</b>, earning the federal funds rate ({G['cash_rate']:.2f}%)."
                + (f" Out since the close of {day(lt['exit'])} ({e(lc(lt['why_out']))})." if lt and lt["exit"] else ""))
    liq_line = (f"<b>Liquidity: {L['state']}</b> since {day(L['since'])}. Net liquidity's 100-day average moved "
                f"<b>{sg(L['c20'], 2)}</b> over 20 trading days; the regime turns {'DOWN below ' + sg(-L['band'], 2) if L['state'] == 'UP' else 'UP above ' + sg(L['band'], 2)}.")
    tr_line = (f"<b>Market trend: {'UP' if T['state'] == 'UP' else 'DOWN'}</b> since {day(T['since'])}. SPY (total return) is "
               f"<b>{sg(T['dist'], 1)}</b> {'above' if T['dist'] >= 0 else 'below'} its 200-day average; SPY closed at ${T['close']:.2f}.")
    if L["state"] != "UP":
        need_line = (f"<b>To go back in, both must be on.</b> For liquidity to turn UP within 20 trading days, net liquidity "
                     f"must average about <b>${L['need']:.3f} trillion</b> over them, against ${L['level']:.3f} trillion now "
                     f"(${(L['need'] - L['level']) * 1000:,.0f} billion more): a smaller Treasury account or a larger Fed balance sheet."
                     + ("" if T["state"] == "UP" else " SPY must also close above its 200-day average."))
    elif T["state"] != "UP":
        need_line = "<b>To go back in:</b> SPY must close above its 200-day average; liquidity is already UP."
    else:
        need_line = "<b>Both filters are on.</b> The book stays in until either turns off."
    act = f"""<div class="action"><h3>{'In the market' if on else 'Out of the market'}</h3><ul>
<li>{pos_line}</li><li>{liq_line}</li><li>{tr_line}</li><li>{need_line}</li>
<li><b>Next data:</b> the Fed's H.4.1 for Wednesday {day(h41_wed)}, normally released the next day ({wday(h41_rel)}; holiday weeks can run later). The rules use it from {wday(h41_use)}, and never before it is published. SPY's trend is checked at every close. The ten picks refresh each month from the company models dated by the 7th.</li></ul></div>"""

    tiles = ""
    for lab in ("MTD", "QTD", "YTD", "Last 12 months", "Since live signals", "Since inception"):
        r = per[lab]
        sub = f"SPY {sg(r['spy'], 1)} · {e(r['note'])}"
        if r.get("invested") is not None:
            sub += f" · invested {r['invested']:.0f}%"
        tiles += tile(lab, sg(r["strategy"], 2), sub, cl(r["strategy"]))
    tiles += tile("Drawdown now", sg(P["dd_now"], 2), "from the book's highest value", cl(P["dd_now"]))

    weeks = S["indicators"]["weeks"]
    wrows = ""
    for i in range(len(weeks) - 1, max(0, len(weeks) - 11), -1):
        w = weeks[i]
        ch = (w["net"] - weeks[i - 1]["net"]) / 1e3 if i else None
        wrows += (f"<tr><td>{day(w['wed'])}</td><td>{w['ta'] / 1e6:.3f}</td><td>{w['tga'] / 1e6:.3f}</td><td>{w['rrp'] / 1e6:.3f}</td>"
                  f"<td><b>{w['net'] / 1e6:.3f}</b></td><td class='{cl(ch)}'>{'' if ch is None else sg(ch, 0, ' bn')}</td><td>{wday(next_day(w['usable']))}</td></tr>")
    sp = S["indicators"]["reg_spells"]
    srows = "".join(f"<tr><td><span class='pill {'on' if s == 'UP' else 'off'}'>{s}</span></td><td>{day(a)}</td><td>{day(b) if b < A['market'] else 'now'}</td></tr>"
                    for s, a, b in reversed(sp))
    bulls = "".join(f"<span>{e(t)}<small>{f:.2f}</small></span>" for t, f, _ in S["bulls_now"])
    LV, MD = S.get("live") or {}, S.get("models") or {}
    jrows = "".join(
        f"<tr><td>{day(r['date'])}</td><td>{'in' if r['invested'] == '1' else 'cash'}</td><td>{e(r['liquidity'])}</td>"
        f"<td>{'UP' if r['trend_up'] == '1' else 'DOWN'}</td><td class='{cl(float(r['strategy_return']))}'>{sg(float(r['strategy_return']) * 100, 2)}</td>"
        f"<td>{float(r['nav']):.2f}</td><td class='l'>{e(r['stops']) or '—'}</td></tr>" for r in reversed(LV.get("rows", [])[-15:]))
    hold = LV.get("holdings", [])
    usd = lambda x: "—" if x is None else f"${x:,.2f}"  # noqa: E731
    hrows = "".join(
        f"<tr><td><b>{e(h['ticker'])}</b></td><td class='l'>{e(SECTOR_NAME.get(h['sector'], h['sector']))}</td><td>{h['weight'] * 100:.1f}%</td>"
        f"<td>{usd(h['entry_close'])}</td><td>{usd(h['stop_price'])}</td>"
        f"<td class='{cl(h['move'])}'>{sg(h['move'] * 100, 1)}</td><td class='l'>{e(('stopped ' + day(h['status'][8:])) if h['status'].startswith('stopped ') else h['status'])}</td></tr>" for h in hold)
    n_held = sum(1 for h in hold if h["status"] == "held")
    nxt = (datetime.date.fromisoformat(A["market"][:8] + "01") + datetime.timedelta(days=32)).replace(day=8)
    picks = "".join(f"<tr><td><b>{e(t)}</b></td><td class='l'>{e(SECTOR_NAME.get(sec, sec))}</td><td class='{cl(g)}'>{sg(None if g is None else g * 100, 0)}</td><td>{f:.2f}</td></tr>"
                    for t, g, f, sec in S["picks_today"])
    brows = "".join(f"<span>{e(t)}<small>{w * 100:.1f}%</small></span>" for t, w in book)
    ltxt = ""
    if lt:
        ltxt = (f"<p class='sub'>Last trade: in at the close of {day(lt['entry'])} ({e(lc(lt['why_in']))}), "
                + (f"out at the close of {day(lt['exit'])} ({e(lc(lt['why_out']))}), " if lt["exit"] else "still open, ")
                + f"{lt['days']} trading days, <b class='{cl(lt['ret'])}'>{sg(lt['ret'], 2)}</b> after costs (SPY {sg(lt['spy'], 2)}).</p>")

    body = f"""<div class="eyebrow">What is on now</div>
<h1>{NAME} on {day(A['market'])}</h1>
<p class="sub">Version 2.0 · refreshed every weekday after the US close · liquidity from the Fed's H.4.1 of <b>{day(A['h41_week'])}</b> · prices to {day(A['market'])} · picks from the company
models to {day(A['models'])} · paper-tracked from {day(S['strategy']['live_from'])}; returns in % of capital, after costs.</p>
{act}
<h2>Performance</h2>
<p class="sub">Before {day(S['strategy']['live_from'])} the figures are the backtest: the same rules on point-in-time signals. From then on they are the signals as published.</p>
<div class="grid">{tiles}</div>
<div class="panel">{legend([(NAME, GOLD), ('SPY', INK), (PICKS, BLUE)])}
<div class="chart"><canvas id="c_1y"></canvas></div><p class="note">Cumulative return over the last 12 months, %. Green bands: days {NAME} was in the market.</p></div>
{ltxt}
<h2>The indicators</h2>
<div class="grid2">
<div class="panel"><h3 style="margin-top:0">1 · Net liquidity and its 100-day average ($ trillion)</h3>{legend([('Net liquidity', BLUE), ('100-day average', GOLD)])}
<div class="chart sm"><canvas id="c_liq"></canvas></div><p class="note">Fed total assets less the Treasury General Account less reverse repos with others, weekly (H.4.1), carried daily.</p></div>
<div class="panel"><h3 style="margin-top:0">2 · The regime: 20-day change of the 100-day average (%)</h3>{legend([('20-day change', GOLD), ('±0.25% band', RED)])}
<div class="chart sm"><canvas id="c_c20"></canvas></div><p class="note">UP once it rises above +0.25%, DOWN once it falls below −0.25%; inside the band the regime holds. Green bands: UP.</p></div>
<div class="panel"><h3 style="margin-top:0">3 · Market trend: SPY against its 200-day average (%)</h3>{legend([('Distance from the 200-day average', INK)])}
<div class="chart sm"><canvas id="c_tr"></canvas></div><p class="note">SPY's total-return index (dividends reinvested), as backtested. Above 0: the trend is UP.</p></div>
<div class="panel"><h3 style="margin-top:0">Liquidity regimes since 2017</h3><div class="tscroll" style="max-height:290px;overflow:auto"><table><thead><tr><th>Regime</th><th>From</th><th>To</th></tr></thead><tbody>{srows}</tbody></table></div></div>
</div>
<h3>The latest H.4.1 weeks ($ trillion)</h3>
<div class="tscroll"><table><thead><tr><th>Wednesday</th><th>Total assets</th><th>TGA</th><th>Reverse repos</th><th>Net liquidity</th><th>Week change</th><th>Used from</th></tr></thead><tbody>{wrows}</tbody></table></div>
<h2>Live record</h2>
<p class="sub">Version 2.0 is paper-tracked from {day(LV.get('from'))}. Each trading day is written once to the journal after its close
and never changed; a later recomputation that differs is listed in revisions.csv instead. {f"Journal through {day(LV['through'])}: {LV['days']} trading days, invested on {LV['invested_days']}, <b class='{cl(LV['since'])}'>{sg(LV['since'], 2)}</b>." if LV.get('days') else f"The first live day is {wday(LV.get('from') or A['market'])}; the journal starts with that day's close."}</p>
{f'<div class="tscroll" style="max-width:820px"><table><thead><tr><th>Day</th><th>Book</th><th>Liquidity</th><th>SPY trend</th><th>Return</th><th>NAV</th><th class="l">Stops</th></tr></thead><tbody>{jrows}</tbody></table></div>' if jrows else ''}
<div class="dl" style="margin:12px 0"><a href="{BASE}/data/journal/nav.csv">nav.csv</a><a href="{BASE}/data/journal/picks.csv">picks.csv</a><a href="{BASE}/data/journal/revisions.csv">revisions.csv</a><a href="{BASE}/data/journal/runs.csv">runs.csv</a></div>
<h2>The book</h2>
<p class="sub">The {e(LV.get('book_month', ''))} rebalance, bought at the close of {day(LV.get('book_entry'))}: the three newest monthly picks
({e(', '.join(S['book_now']['months']))}) held together. {n_held} of {len(hold)} positions held. The book is in the market only while both
filters are on; out of the market the positions are still tracked, so stops and the next rebalance follow the rules. The stop is 10% below
the purchase close (total return; the price shown ignores dividends) and sells at the next close.</p>
<div class="tscroll" style="max-width:880px"><table><thead><tr><th>Stock</th><th class="l">Sector</th><th>Weight</th><th>Bought at</th><th>Stop near</th><th>Since purchase<br>(to the exit if stopped)</th><th class="l">Status</th></tr></thead><tbody>{hrows}</tbody></table></div>
<h2>The next picks</h2>
<p class="sub">The {nxt.strftime('%B')} picks form on the first run on or after {day(nxt.isoformat())}, from each company's latest model dated
by the 7th, and are then frozen. From today's models they would be: of the {len(S['bulls_now'])} stocks rated Bull or Extreme Bull
(of {len(S['universe'])}), the ten with the highest latest-quarter EPS growth, at most three from one sector.</p>
<div class="tscroll" style="max-width:560px"><table><thead><tr><th>Stock</th><th class="l">Sector</th><th>EPS growth, latest quarter</th><th>Composite</th></tr></thead><tbody>{picks}</tbody></table></div>
<p class="sub"><b>Company models:</b> newest {day(MD.get('newest'))}, {MD.get('fresh14', 0)} of {MD.get('n', 0)} dated within 14 days
of {day(A['market'])}, oldest {day(MD.get('oldest'))}. The models are point-in-time research built in batches; a company whose newest
model is more than 45 days old on the 7th is left out of that month's picks.</p>
<p class="sub"><b>All {len(S['bulls_now'])} stocks rated bullish today</b> (composite of at least {S['label_cut']}), composite in grey:</p>
<div class="names">{bulls}</div>
"""
    d1 = S["d1y"]
    ind = S["indicators"]
    data = {"d": d1["dates"], "s": d1["strategy"], "p": d1["spy"], "b": d1["bulls_always"], "on": d1["inv"],
            "ld": [x["date"] for x in ind["liq"]], "lv": [x["level"] for x in ind["liq"]], "lm": [x["ma"] for x in ind["liq"]],
            "lc": [x["c20"] for x in ind["liq"]], "lu": [1 if x["state"] == "UP" else 0 for x in ind["liq"]],
            "td": [x["date"] for x in ind["trend"]], "tv": [x["dist"] for x in ind["trend"]], "band": S["signals"]["liquidity"]["band"]}
    charts = f"""
C('c_1y',{{type:'line',data:{{labels:D.d,datasets:[line('{NAME}',D.s,'{GOLD}',2.4),line('SPY',D.p,'{INK}',1.4),line('{PICKS}',D.b,'{BLUE}',1.4)]}},options:Object.assign(base('%'),{{}})}});
(function(){{var c=Chart.getChart('c_1y');if(c){{c.options.plugins.shade={{on:D.on}};c.update()}}}})();
C('c_liq',{{type:'line',data:{{labels:D.ld,datasets:[line('Net liquidity',D.lv,'{BLUE}',1.4),line('100-day average',D.lm,'{GOLD}',2.4)]}},options:base('T',3)}});
C('c_c20',{{type:'line',data:{{labels:D.ld,datasets:[line('20-day change',D.lc,'{GOLD}',2),line('+band',D.ld.map(function(){{return D.band}}),'{RED}',1,[5,4]),line('−band',D.ld.map(function(){{return -D.band}}),'{RED}',1,[5,4])]}},options:base('%')}});
(function(){{var c=Chart.getChart('c_c20');if(c){{c.options.plugins.shade={{on:D.lu}};c.update()}}}})();
C('c_tr',{{type:'line',data:{{labels:D.td,datasets:[line('Distance from the 200-day average',D.tv,'{INK}',1.8),line('zero',D.td.map(function(){{return 0}}),'{GREY}',1,[4,4])]}},options:base('%',1)}});
"""
    return shell(f"{NAME} — What is on now", "now", body, data, "Chart.register(shade);" + charts)


# ---------------------------------------------------------------- Strategy
def page_strategy(S, md_text):
    import markdown
    doc = markdown.markdown(md_text, extensions=["tables", "sane_lists", "fenced_code"])
    doc = doc.replace("<table>", '<div class="tscroll"><table>').replace("</table>", "</table></div>")
    return shell(f"{NAME} — Strategy", "strategy", f'<div class="doc"><div class="eyebrow">Strategy document</div>{doc}</div>')


# ---------------------------------------------------------------- Backtest
LAB = {"strategy": NAME, "all_bulls": "All bulls, both filters (v1's pick on 182)", "liquidity_only": "Liquidity filter only",
       "trend_only": "Trend filter only", "bulls_always": PICKS, "equal": "Equal weight, all 182", "spy": "SPY"}


def stat_row(lab, era, s, hl=False):
    wy = s["worst_year"]
    calmar = "—" if s["calmar"] is None else f"{s['calmar']:.2f}"
    inv = "" if s.get("invested") is None else f"{s['invested']:.0f}%"
    worst = f"{sg(wy[1], 1)} ({wy[0]})" if wy else "—"
    return (f"<tr class='{'hl' if hl else ''}'><td>{e(lab)}</td><td>{era}</td><td class='{cl(s['ann'])}'>{sg(s['ann'], 1)}</td>"
            f"<td>{s['vol']:.1f}%</td><td><b>{s['sharpe']:.2f}</b></td><td>{s['sortino']:.2f}</td><td class='neg'>{sg(s['maxdd'], 1)}</td>"
            f"<td>{calmar}</td><td>{s['ulcer']:.1f}%</td><td>{s['pos_years'][0]}/{s['pos_years'][1]}</td>"
            f"<td class='{cl(wy[1]) if wy else ''}'>{worst}</td><td>{inv}</td></tr>")


def page_backtest(S):
    st = S["stats"]
    a, b = st["2019-2026"]["strategy"], st["2008-2026"]["strategy"]
    ab = st["2019-2026"]["all_bulls"]
    t1 = (tile("Return a year", sg(a["ann"], 1), f"2019–2026 · all bulls {sg(ab['ann'], 1)}", cl(a["ann"]))
          + tile("Max drawdown", sg(a["maxdd"], 1), f"all bulls {sg(ab['maxdd'], 1)} · SPY {sg(st['2019-2026']['spy']['maxdd'], 1)}", "neg")
          + tile("Sharpe", f"{a['sharpe']:.2f}", f"all bulls {ab['sharpe']:.2f} · Sortino {a['sortino']:.2f}")
          + tile("Return / max drawdown", f"{a['calmar']:.2f}", f"all bulls {ab['calmar']:.2f} · SPY {st['2019-2026']['spy']['calmar']:.2f}")
          + tile("Volatility", f"{a['vol']:.1f}%", "annualized, daily")
          + tile("Invested", f"{a['invested']:.0f}%", "of trading days"))
    t2 = (tile("Return a year", sg(b["ann"], 1), "2008–2026, compounded", cl(b["ann"]))
          + tile("Max drawdown", sg(b["maxdd"], 1), f"SPY {sg(st['2008-2026']['spy']['maxdd'], 1)}", "neg")
          + tile("Sharpe", f"{b['sharpe']:.2f}", f"Sortino {b['sortino']:.2f}")
          + tile("Return / max drawdown", f"{b['calmar']:.2f}", f"SPY {st['2008-2026']['spy']['calmar']:.2f}")
          + tile("Positive years", f"{b['pos_years'][0]}/{b['pos_years'][1]}", f"worst {sg(b['worst_year'][1], 1)} ({b['worst_year'][0]})")
          + tile("Worst month", sg(b["worst_month"][1], 1), b["worst_month"][0], "neg"))
    rows = ""
    for k in ("strategy", "all_bulls", "liquidity_only", "trend_only", "bulls_always", "equal", "spy"):
        for era in ("2019-2026", "2008-2018", "2008-2026"):
            rows += stat_row(LAB[k], era.replace("-", "–"), st[era][k], k == "strategy")
    yrs = sorted(S["years"]["strategy"], reverse=True)
    yr_rows = "".join(
        f"<tr><td>{y}</td><td>{S['invested_years'][y]:.0f}%</td>"
        + "".join(f"<td class='{cl(S['years'][k][y])}'>{'<b>' if k == 'strategy' else ''}{sg(S['years'][k][y], 1)}{'</b>' if k == 'strategy' else ''}</td>"
                  for k in ("strategy", "all_bulls", "liquidity_only", "trend_only", "spy")) + "</tr>" for y in yrs)
    cr = "".join(
        f"<tr><td>{day(c['peak'])} → {day(c['trough'])}</td><td class='neg'>{sg(c['spy'], 1)}</td><td>{c['invested']:.0f}%</td>"
        + "".join(f"<td class='{cl(c[k])}'>{'<b>' if k == 'strategy' else ''}{sg(c[k], 1)}{'</b>' if k == 'strategy' else ''}</td>"
                  for k in ("strategy", "liquidity_only", "trend_only", "bulls_always")) + "</tr>" for c in S["crashes"])
    own = "".join(f"<tr><td>{day(o['peak'])}</td><td>{day(o['trough'])}</td><td>{day(o['recovered']) if o['recovered'] else 'not yet'}</td>"
                  f"<td class='neg'>{sg(o['depth'], 1)}</td><td class='{cl(o['spy'])}'>{sg(o['spy'], 1)}</td></tr>" for o in S["own_dd"])
    SETN = {"A": "Half A (every other of the 182; top 5)", "B": "Half B (the rest; top 5)",
            "NEW114": "The 114 added in the wide run", "OLD68": "The original 68"}
    sets = ""
    for un, d in S["sets"].items():
        for era in ("2019-2026", "2008-2018"):
            x, y = d[era]["strategy"], d[era]["bulls_always"]
            sets += (f"<tr><td>{e(SETN.get(un, un))}</td><td>{era.replace('-', '–')}</td><td class='{cl(x['ann'])}'>{sg(x['ann'], 1)}</td><td class='neg'>{sg(x['maxdd'], 1)}</td>"
                     f"<td>{x['calmar']:.2f}</td><td class='{cl(y['ann'])}'>{sg(y['ann'], 1)}</td><td class='neg'>{sg(y['maxdd'], 1)}</td><td>{y['calmar']:.2f}</td></tr>")
    for era in ("2008-2018", "2019-2026"):
        x, y = st[era]["strategy"], st[era]["bulls_always"]
        sets = (f"<tr class='hl'><td>All 182 (top 10)</td><td>{era.replace('-', '–')}</td><td class='{cl(x['ann'])}'>{sg(x['ann'], 1)}</td><td class='neg'>{sg(x['maxdd'], 1)}</td>"
                f"<td>{x['calmar']:.2f}</td><td class='{cl(y['ann'])}'>{sg(y['ann'], 1)}</td><td class='neg'>{sg(y['maxdd'], 1)}</td><td>{y['calmar']:.2f}</td></tr>") + sets
    CT = S["captest"]
    CTN = [("W182|CAP3", "Top 10 by EPS growth, max 3 a sector (v2)"), ("W182|EPSG", "Top 10 by EPS growth, no cap"),
           ("W182|ALL", "All bulls (v1's pick)")]
    cap_rows = ""
    for key, lab in CTN:
        u, g = CT["2008-2018"][key + "|ungated"], CT["2019-2026"][key + "|both"]
        g8 = CT["2019-2026"][key + "|ungated"]
        cap_rows += (f"<tr class='{'hl' if key.endswith('CAP3') else ''}'><td>{e(lab)}</td><td class='{cl(u['ann'])}'>{sg(u['ann'], 1)}</td>"
                     f"<td class='{cl(g8['ann'])}'>{sg(g8['ann'], 1)}</td><td class='{cl(g['ann'])}'>{sg(g['ann'], 1)}</td>"
                     f"<td class='neg'>{sg(g['maxdd'], 1)}</td><td>{g['calmar']:.2f}</td><td>{g['sharpe']:.2f}</td></tr>")
    tsec = S.get("top_sector", {})
    body = f"""<div class="eyebrow">Backtest</div>
<h1>{NAME}, {day(st['2008-2026']['strategy']['from'])} – {day(S['asof']['market'])}</h1>
<p class="sub">Daily, after 0.10% costs on every trade and switch, cash at the effective federal funds rate. The rules were chosen on
2017–2026 and the ten-pick selection was tested on 2008–2026, so no part of this history is untouched. Liquidity data is taken as valid
from 2019. Every figure is simulated; read LiquidityBulls' strategy document for the hindsight in it.</p>
<h3>2019–2026: the years the liquidity signal is trusted</h3><div class="grid">{t1}</div>
<h3>2008–2026: the full history</h3><div class="grid">{t2}</div>
<div class="panel">{legend([(NAME, GOLD), ('SPY', INK), (PICKS, BLUE)])}
<div class="chart"><canvas id="c_eq"></canvas></div><p class="note">Growth of $100, log scale, weekly. Green bands: weeks {NAME} was in the market.</p></div>
<div class="panel"><h3 style="margin-top:0">Drawdown from the highest value (%)</h3>{legend([(NAME, GOLD), ('SPY', INK), (PICKS, BLUE)])}
<div class="chart sm"><canvas id="c_dd"></canvas></div></div>
<h2>By period</h2>
<p class="sub">Return / max drawdown is the yearly return over the worst drawdown. Ulcer is the root mean square of the daily drawdown: how deep and how long the typical drawdown runs.</p>
<div class="tscroll"><table><thead><tr><th>Book</th><th>Period</th><th>Return / yr</th><th>Vol</th><th>Sharpe</th><th>Sortino</th><th>Max DD</th><th>Return / max DD</th><th>Ulcer</th><th>Positive years</th><th>Worst year</th><th>Invested</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Where the crashes went</h2>
<p class="sub">SPY's eight worst drawdowns since 2008, peak to trough, and each book over the same days.</p>
<div class="tscroll"><table><thead><tr><th>SPY peak → trough</th><th>SPY</th><th>{NAME} invested</th><th>{NAME}</th><th>Liquidity only</th><th>Trend only</th><th>Picks always</th></tr></thead><tbody>{cr}</tbody></table></div>
<p class="sub">The two filters catch different falls. The liquidity regime stands aside in slow, Fed-driven bear markets (2018's quantitative
tightening, 2022). The 200-day trend steps aside in fast shocks that come while liquidity is still rising (2020, 2025). Before 2017 the
liquidity regime was UP through the 2008–2011 crises (quantitative easing), and only the trend filter helped.</p>
<h3>{NAME}'s own worst drawdowns</h3>
<div class="tscroll"><table><thead><tr><th>Peak</th><th>Trough</th><th>Recovered</th><th>Depth</th><th>SPY over the same days</th></tr></thead><tbody>{own}</tbody></table></div>
<h2>Calendar years</h2>
<div class="panel">{legend([(NAME, GOLD), ('SPY', INK)])}<div class="chart sm"><canvas id="c_yr"></canvas></div></div>
<div class="tscroll" style="max-height:460px;overflow:auto"><table><thead><tr><th>Year</th><th>Invested</th><th>{NAME}</th><th>All bulls, both filters</th><th>Liquidity only</th><th>Trend only</th><th>SPY</th></tr></thead><tbody>{yr_rows}</tbody></table></div>
<h2>The sector cap</h2>
<p class="sub">Version 2.0 caps any one sector at three of the ten picks; the next-best bull from another sector takes the place. The cap
was added when v2 was adopted, and tested before deployment against the uncapped rule and against all bulls (BULL_SELECTION_182.md,
section 7). Without the cap the largest sector averaged {tsec.get('uncapped', 0):.0f}% of the picks; with it, {tsec.get('cap3', 0):.0f}%.</p>
<div class="tscroll"><table><thead><tr><th>Selection, all 182</th><th>2008–2018, no filters</th><th>2019–2026, no filters</th><th>2019–2026, both filters</th><th>Max DD</th><th>Return / max DD</th><th>Sharpe</th></tr></thead><tbody>{cap_rows}</tbody></table></div>
<h2>Other sets of stocks</h2>
<p class="sub">The same rules on halves of the 182 (A: every other name, B: the rest; top 5 with at most 3 a sector), on the 114 names added
in the wide run and on the original 68 (top 10 each).</p>
<div class="tscroll"><table><thead><tr><th>Stocks</th><th>Period</th><th>{NAME} return</th><th>Max DD</th><th>Return / max DD</th><th>Picks always held</th><th>Max DD</th><th>Return / max DD</th></tr></thead><tbody>{sets}</tbody></table></div>
<h2>How this version was picked</h2>
<p class="sub">Version 1.0 held every bull among 68 stocks; the filters were picked from four versions run with the comparison fixed in advance
(net_liquidity_gate.py). Version 2.0 keeps those filters and holding rules and widens the list to all 182 series. Nine ways of choosing
ten bulls a month were then run, with four checks fixed before the first run: beat holding all bulls before 2019 and since, under the
filters, and on both halves of the stocks. Only the latest-quarter EPS growth passed all four. Momentum earned the most since 2019 but
lagged all bulls before it. Nine rules were tried, so a winner by chance is possible; paper tracking is the real test.</p>
"""
    c = S["curve"]
    data = {"d": c["dates"], "s": [round(100 * (1 + x / 100), 2) for x in c["strategy"]],
            "p": [round(100 * (1 + x / 100), 2) for x in c["spy"]], "b": [round(100 * (1 + x / 100), 2) for x in c["bulls_always"]],
            "sd": c["strategy_dd"], "pd": c["spy_dd"], "bd": c["bulls_always_dd"], "on": c["inv"],
            "y": sorted(S["years"]["strategy"]), "ys": [round(S["years"]["strategy"][y], 2) for y in sorted(S["years"]["strategy"])],
            "yp": [round(S["years"]["spy"][y], 2) for y in sorted(S["years"]["spy"])]}
    charts = f"""Chart.register(shade);
var o=base('');o.scales.y.type='logarithmic';o.scales.y.ticks.callback=function(v){{var s=String(v);return /^(1|2|5)0*$/.test(s)?'$'+v:''}};
o.plugins.tooltip.callbacks.label=function(c){{return ' '+c.dataset.label+': $'+c.parsed.y.toFixed(0)}};o.plugins.shade={{on:D.on}};
C('c_eq',{{type:'line',data:{{labels:D.d,datasets:[line('{NAME}',D.s,'{GOLD}',2.4),line('SPY',D.p,'{INK}',1.4),line('{PICKS}',D.b,'{BLUE}',1.4)]}},options:o}});
C('c_dd',{{type:'line',data:{{labels:D.d,datasets:[line('{NAME}',D.sd,'{GOLD}',2),line('SPY',D.pd,'{INK}',1.2),line('{PICKS}',D.bd,'{BLUE}',1.2)]}},options:base('%',1)}});
var yo=base('%',1);yo.interaction={{mode:'index',intersect:false}};
C('c_yr',{{type:'bar',data:{{labels:D.y,datasets:[{{label:'{NAME}',data:D.ys,backgroundColor:'{GOLD}',borderRadius:4}},{{label:'SPY',data:D.yp,backgroundColor:'{INK}',borderRadius:4}}]}},options:yo}});
"""
    return shell(f"{NAME} — Backtest", "backtest", body, data, charts)


# ---------------------------------------------------------------- Trades
def page_trades(S):
    T = S["trades"]
    closed = [t for t in T if t["exit"]]
    wins = sum(1 for t in closed if t["ret"] > 0)
    avg = sum(t["ret"] for t in closed) / len(closed)
    avg_d = sum(t["days"] for t in closed) / len(closed)
    beat = sum(1 for t in closed if t["ret"] > t["spy"])
    t17 = [t for t in closed if t["entry"] >= "2017"]
    tiles = (tile("Trades", f"{len(T)}", f"{len(t17)} since 2017") + tile("Winners", f"{wins}/{len(closed)}", f"{wins / len(closed) * 100:.0f}% of closed trades")
             + tile("Average trade", sg(avg, 1), f"{avg_d:.0f} trading days held", cl(avg))
             + tile("Beat SPY", f"{beat}/{len(closed)}", "over the trade's own days")
             + tile("Best trade", sg(max(t['ret'] for t in closed), 1), "", "pos")
             + tile("Worst trade", sg(min(t['ret'] for t in closed), 1), "", "neg"))
    rows = "".join(
        f"<tr><td>{day(t['entry'])}</td><td>{day(t['exit']) if t['exit'] else 'open'}</td><td>{t['days']}</td>"
        f"<td class='{cl(t['ret'])}'><b>{sg(t['ret'], 2)}</b></td><td class='{cl(t['spy'])}'>{sg(t['spy'], 2)}</td>"
        f"<td class='neg'>{sg(t['maxdd'], 1)}</td><td class='why'>{e(t['why_in'])}</td><td class='why'>{e(t['why_out'])}</td>"
        f"<td class='wrap'>{len(t['names'])}: {e(', '.join(t['names']))}</td></tr>" for t in reversed(T))
    fmt = lambda m, t: f"{t} ({SECTOR_NAME.get(m['sector'].get(t), '')}{'' if m['eps'].get(t) is None else ', ' + sg(m['eps'][t] * 100, 0)})"  # noqa: E731
    mrows = "".join(f"<tr><td>{e(m['month'])}</td><td>{('formed ' + day(m['formed_on']) + '<br>') if m.get('formed_on') else ''}{day(m['entry']) if m['entry'] else 'pending'}</td><td>{m['n']} of {m['bulls']} bulls</td>"
                    f"<td class='wrap'>{e(', '.join(fmt(m, t) for t in m['names']))}</td></tr>" for m in reversed(S["monthly_sets"]))
    body = f"""<div class="eyebrow">Trades</div>
<h1>{NAME}: every trade</h1>
<p class="sub">A trade is one stretch in the market: bought at the close on the day both filters are on, sold at the close on the day
either turns off. Inside a trade the book holds the last three monthly picks of ten, renewed each month, with a 10% stop on each position.
Returns after costs; trades before {day(S['strategy']['live_from'])} are the backtest.</p>
<div class="grid">{tiles}</div>
<div class="dl" style="margin:16px 0"><a href="{BASE}/data/trades.csv">trades.csv</a><a href="{BASE}/data/bull_sets.csv">bull_sets.csv</a><a href="{BASE}/data/daily.csv">daily.csv</a></div>
<h2>Trades, newest first</h2>
<input class="filter" placeholder="Filter, e.g. 2022 or NVDA" oninput="flt(this,'tt')">
<div class="tscroll" style="max-height:720px;overflow:auto"><table id="tt"><thead><tr><th>In (close)</th><th>Out (close)</th><th>Days</th><th>Return</th><th>SPY</th><th>Max DD</th><th class="l">Why in</th><th class="l">Why out</th><th class="l">Newest picks at entry</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>The monthly picks</h2>
<p class="sub">Each month's ten picks: of the stocks rated Bull or Extreme Bull by their models dated by the 7th, the ten with the highest
latest-quarter EPS growth, at most three from one sector (sector and EPS growth in brackets). Bought on the purchase day when the filters
are on; the book holds the last three sets equally.</p>
<input class="filter" placeholder="Filter, e.g. MSFT" oninput="flt(this,'tm')">
<div class="tscroll" style="max-height:640px;overflow:auto"><table id="tm"><thead><tr><th>Month</th><th>Purchase day</th><th>Picked</th><th class="l">Picks</th></tr></thead><tbody>{mrows}</tbody></table></div>
<script>function flt(i,id){{var q=i.value.toLowerCase();document.querySelectorAll('#'+id+' tbody tr').forEach(function(r){{r.style.display=r.textContent.toLowerCase().indexOf(q)<0?'none':''}})}}</script>
"""
    return shell(f"{NAME} — Trades", "trades", body)


# ---------------------------------------------------------------- registry
def registry_entry(S):
    per = {r["label"]: r for r in S["performance"]["periods"]}
    st = S["stats"]["2008-2026"]["strategy"]
    G = S["signals"]
    L, T = G["liquidity"], G["trend"]
    if G["position"] == "IN":
        sig = f"In the market: liquidity UP and SPY above its 200-day average; holding {len(S['book_now']['weights'])} stocks."
    else:
        sig = (f"Cash. Liquidity {L['state']} since {day(L['since'])}"
               + (f" (needs net liquidity near ${L['need']:.2f}T to turn UP)" if L["state"] != "UP" else "")
               + f"; SPY {sg(T['dist'], 1)} vs its 200-day average. Picks if it turns on: {', '.join(x[0] for x in S['picks_today'])}.")
    return dict(
        id=SID, name=NAME, group="Equities", eyebrow="Equities · US stocks",
        tagline="Of 182 US stocks, hold the ten rated Bull or Extreme Bull by the AI-written company models with the fastest "
                "quarterly EPS growth (at most three per sector), but only while Fed net liquidity is rising and SPY is above its "
                "200-day average; otherwise sit in cash. A 10% stop on every position.",
        assets=["US stocks (182)", "Cash"], horizon="Weeks to months", rebalance="Monthly picks · daily gate",
        status="Paper-tracked", live_since=S["strategy"]["live_from"], asof=S["asof"]["market"],
        stats=[dict(label="YTD", value=round(per["YTD"]["strategy"], 2), unit="%"),
               dict(label="Since live signals", value=round(per["Since live signals"]["strategy"], 2), unit="%"),
               dict(label="Sharpe since 2019", value=round(S["stats"]["2019-2026"]["strategy"]["sharpe"], 2), unit=""),
               dict(label="Max drawdown since 2019", value=round(S["stats"]["2019-2026"]["strategy"]["maxdd"], 1), unit="%")],
        compare=dict(ytd=round(per["YTD"]["strategy"], 2), since_live=round(per["Since live signals"]["strategy"], 2),
                     ann=round(st["ann"], 1), vol=round(st["vol"], 1), sharpe=round(st["sharpe"], 2), maxdd=round(st["maxdd"], 1)),
        signal=sig, signal_asof=S["asof"]["market"],
        tabs=[dict(id=k, label=v, url=f"{BASE}/{k}/index.html") for k, v in TABS],
        feed=f"/data/discretionary-ai/{SID}.json", research=f"{BASE}/strategy/index.html",
        updated=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"))


def redirect_page():
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{NAME} — ZembiHF</title>'
            f'<meta http-equiv="refresh" content="0;url=/discretionary-ai/#{SID}/now"><link rel="canonical" href="/discretionary-ai/#{SID}/now">'
            f'</head><body><a href="/discretionary-ai/#{SID}/now">{NAME}</a></body></html>')


def build(out):
    S = json.load(open(os.path.join(out, "state.json")))
    md = open(os.path.join(HERE, "LIQUIDITY_BULLS.md")).read()
    pages = {f"discretionary-ai/{SID}/now/index.html": page_now(S), f"discretionary-ai/{SID}/strategy/index.html": page_strategy(S, md),
             f"discretionary-ai/{SID}/backtest/index.html": page_backtest(S), f"discretionary-ai/{SID}/trades/index.html": page_trades(S),
             f"discretionary-ai/{SID}/index.html": redirect_page()}
    files = {k: v.encode() for k, v in pages.items()}
    for f in ("trades.csv", "bull_sets.csv", "daily.csv"):
        files[f"discretionary-ai/{SID}/data/{f}"] = open(os.path.join(out, f), "rb").read()
    jdir = (S.get("live") or {}).get("jdir")
    for f in ("picks.csv", "nav.csv", "revisions.csv", "runs.csv"):
        if jdir and os.path.exists(os.path.join(jdir, f)):
            files[f"discretionary-ai/{SID}/data/journal/{f}"] = open(os.path.join(jdir, f), "rb").read()
    feed = {k: S[k] for k in ("strategy", "asof", "signals", "performance", "bulls_now", "picks_today", "book_now", "last_trade", "models")}
    feed["live"] = {k: v for k, v in (S.get("live") or {}).items() if k not in ("jdir", "rows")}
    feed["stats"] = {era: {k: S["stats"][era][k] for k in ("strategy", "spy", "bulls_always", "all_bulls")} for era in S["stats"]}
    files[f"data/discretionary-ai/{SID}.json"] = json.dumps(feed, indent=1).encode()
    site = os.path.join(out, "site")
    for k, v in files.items():
        p = os.path.join(site, k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(v)
    print("built", len(files), "files into", site)
    return S, files


# ---------------------------------------------------------------- deploy
def ctype(k):
    if k.endswith(".html"):
        return {"ContentType": "text/html; charset=utf-8", "CacheControl": "public, max-age=60, must-revalidate"}
    if k.endswith(".json"):
        return {"ContentType": "application/json", "CacheControl": "public, max-age=60, must-revalidate"}
    if k.endswith(".csv"):
        return {"ContentType": "text/csv; charset=utf-8", "CacheControl": "public, max-age=300"}
    return {}


def hub_inline(cur, reg):
    """The hub page with its inline registry (window.__DAI__) replaced; nothing else changes."""
    i = cur.index("window.__DAI__=") + len("window.__DAI__=")
    _, n = json.JSONDecoder().raw_decode(cur[i:])
    return cur[:i] + json.dumps(reg, separators=(",", ":")) + cur[i + n:]


def deploy(S, files, out):
    import boto3
    sess = boto3.Session(aws_access_key_id=os.environ.get("AWS_Key") or os.environ.get("AWS_ACCESS_KEY_ID"),
                         aws_secret_access_key=os.environ.get("AWS_Pass") or os.environ.get("AWS_SECRET_ACCESS_KEY"))
    c, cf = sess.client("s3"), sess.client("cloudfront")
    get = lambda k: c.get_object(Bucket=BUCKET, Key=f"{PREFIX}/{k}")["Body"].read()  # noqa: E731
    stamp = time.strftime("%Y%m%d-%H%M%S")
    reg = json.loads(get("data/discretionary-ai/registry.json"))
    others = [x for x in reg.get("strategies", []) if x.get("id") != SID]
    reg["strategies"] = others + [registry_entry(S)]
    reg["updated"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    files["data/discretionary-ai/registry.json"] = json.dumps(reg, indent=1).encode()
    files["discretionary-ai/index.html"] = hub_inline(get("discretionary-ai/index.html").decode(), reg).encode()
    for k in ("data/discretionary-ai/registry.json", "discretionary-ai/index.html"):
        p = os.path.join(out, "site", k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(files[k])
    for k in files:
        try:
            old = get(k)
        except c.exceptions.NoSuchKey:
            continue
        c.put_object(Bucket=BUCKET, Key=f"{PREFIX}/backups/{stamp}-discretionary/{k}", Body=old, **ctype(k))
    for k, v in files.items():
        c.put_object(Bucket=BUCKET, Key=f"{PREFIX}/{k}", Body=v, **ctype(k))
        print("put", k, len(v))
    inv = cf.create_invalidation(DistributionId=DIST, InvalidationBatch={
        "Paths": {"Quantity": 2, "Items": ["/discretionary-ai/*", "/data/discretionary-ai/*"]},
        "CallerReference": f"lb-{stamp}"})
    print("kept registry entries:", [x["id"] for x in others], "| backups under", f"backups/{stamp}-discretionary/",
          "| invalidation", inv["Invalidation"]["Id"])


if __name__ == "__main__":
    out = sys.argv[1]
    S, files = build(out)
    if "--deploy" in sys.argv:
        deploy(S, files, out)
