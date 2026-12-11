# -*- coding: utf-8 -*-
# Hydropower load rejection: wicket-gate closure time, penstock pressure, runner overspeed and the surge shaft. December 2026.
# Data: SurgeSpace built-in 'hydro' example (specs/surgespace/data/hydro-data.js -> hydro.json).
# Checks: independent MOC of tunnel + shaft + penstock + gates + runner (specs/surge_data/hydro_check.py), mass oscillation
# by hand (Calame-Gaden friction correction), Michaud bound.
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(_H, 'surgespace', 'data', 'hydro.json')))
C = json.load(open(os.path.join(_H, 'surge_data', 'hydro_check.json')))
R = D['rows']
f0 = lambda x: '%.0f' % x; f1 = lambda x: '%.1f' % x
sp = lambda k: json.loads(R[k]['turbine'])['max_speed_pct']
LR = lambda T: 'Load rejection, gates close in %d s' % T
P0 = R[LR(10)]['inlet_0']
Q = 5.665; AT = math.pi * 1.6 ** 2 / 4; AS = math.pi * 8 ** 2 / 4
ZS = Q * math.sqrt(3000 / (9.81 * AT * AS)); KF = (400 - 388.4) / ZS; ZM = ZS * (1 - 2 / 3 * KF + KF * KF / 9)
TP = 2 * math.pi * math.sqrt(3000 * AS / (9.81 * AT))
V = Q / (math.pi * 1.2 ** 2 / 4); MICH = 2 * 1200 * V / (9.81 * 10)
c5 = [C['T5 N60']['line_max'], C['T5 N120']['line_max'], R['QS friction, gates close in 5 s']['line_max'], R[LR(5)]['line_max']]

BODY = r"""
<p class="lead">When a hydro unit loses its load, the runner speeds up and the governor closes the wicket gates. Close them fast and the penstock takes the water hammer; close them slowly and the unit overspeeds. On an 8.4&nbsp;MW plant with a 1.2&nbsp;km penstock, closing in 10&nbsp;s lifts the turbine inlet from __P0__ to __P10__&nbsp;m with a __S10__&nbsp;% speed rise; 5&nbsp;s puts __P5R__&nbsp;m on a penstock rated for 260&nbsp;m; 40&nbsp;s keeps the pressure down but lets the unit reach __S40__&nbsp;% of its speed. And without the surge shaft the same 10&nbsp;s closure gives __PNS__&nbsp;m.</p>

<h2 id="plant">1 &middot; The plant</h2>
<p>The plant is SurgeSpace&rsquo;s built-in hydropower example, so every number here can be reproduced by loading it (<strong>File &rarr; Examples &rarr; Hydropower plant</strong>):</p>
<ul class="clean">
  <li>a lake at 400&nbsp;m and a 3&nbsp;km concrete headrace tunnel, DN1600 (a = 1,100&nbsp;m/s);</li>
  <li>an open surge shaft 8&nbsp;m in diameter at the end of the tunnel;</li>
  <li>a 1.2&nbsp;km steel penstock, DN1200 (a = 1,150&nbsp;m/s, 2L/a = 2.1&nbsp;s), falling 153&nbsp;m to the powerhouse, with a pressure class of 160&nbsp;m from the shaft to the bend and 260&nbsp;m from the bend down;</li>
  <li>a Francis unit rated 6&nbsp;m&sup3;/s at 160&nbsp;m, 600&nbsp;rpm, 60,000&nbsp;kg&middot;m&sup2;, and a 40&nbsp;m draft tube to the tailwater at 232&nbsp;m.</li>
</ul>
<p>At full load the plant passes 5.67&nbsp;m&sup3;/s and the turbine inlet sits at __P0__&nbsp;m. The load rejection is the generator breaker opening at t = 1&nbsp;s: the electrical load is gone, the runner accelerates on the water power, and the gates close.</p>

<h2 id="closure">2 &middot; The gate closure time</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Pressure at the turbine inlet after a full load rejection</div>
    <div class="fsub">SurgeSpace. Wicket gates closing linearly in area over 5, 10, 20 and 40&nbsp;s.</div>
  </div>
  <div class="chart-box" style="height:330px;"><canvas id="inletChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>Gate closure time against pressure and speed (SurgeSpace)</caption>
  <thead><tr><th>Closure</th><th>Penstock, highest (m)</th><th>Rise at the turbine</th><th>At the bend, highest (m; class 160 above it)</th><th>At the bend, lowest (m)</th><th>Runner speed, highest</th></tr></thead>
  <tbody>
__CROWS__
  </tbody>
</table></div>
<ul class="clean">
  <li><strong>5&nbsp;s is too fast.</strong> The gates close in little more than two wave periods; the inlet goes past both pressure classes and the downsurge after the closure separates the column at the bend. Because a cavity collapse sets the peak, it is a range: __R5__&nbsp;m between the default run, the quasi-steady friction run and the independent check.</li>
  <li><strong>10&nbsp;s</strong> gives __P10__&nbsp;m, inside the 260&nbsp;m class. The Michaud formula, 2LV/(gT), gives a rise of __MICH__&nbsp;m, an upper bound: the area-linear closure throttles most of the flow late, and the shaft feeds the penstock while it closes.</li>
  <li><strong>20 and 40&nbsp;s</strong> keep the rise below 40&nbsp;%, but the runner reaches __S20__ and __S40__&nbsp;% of its synchronous speed.</li>
</ul>

<h2 id="trade">3 &middot; Pressure rise against overspeed</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">The trade every governor setting makes</div>
    <div class="fsub">SurgeSpace. Rise of the turbine inlet pressure and of the runner speed, both in % of the running values.</div>
  </div>
  <div class="chart-box" style="height:300px;"><canvas id="tradeChart"></canvas></div>
</div>
<p>The two curves cross between 10 and 20&nbsp;s. Common targets in hydropower practice are a pressure rise of about 25&ndash;35&nbsp;% and a speed rise below about 40&ndash;50&nbsp;%; here 20&nbsp;s comes closest, at __R20__&nbsp;% and __S20R__&nbsp;%. If no closure time does, the inertia of the unit (a flywheel) or a pressure relief valve beside the turbine that opens as the gates close takes up the difference.</p>
<p>Two refinements change little on this plant:</p>
<ul class="clean">
  <li><strong>A Francis runner characteristic</strong>, flow and efficiency changing with the unit speed, gives __PF__&nbsp;m and __SF__&nbsp;% instead of __P10__&nbsp;m and __S10__&nbsp;%: a high-head Francis passes slightly less water as it speeds up.</li>
  <li><strong>A PI speed governor</strong> limited to a 10&nbsp;s full closure gives __PG__&nbsp;m and __SG__&nbsp;%: after a full rejection the speed error is so large that the governor runs the gates at their rate limit, so the closure time limit is the setting that matters.</li>
</ul>

<h2 id="shaft">4 &middot; The surge shaft</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Water level in the surge shaft after the rejection</div>
    <div class="fsub">SurgeSpace. Gates closing in 10&nbsp;s; the lake is at 400&nbsp;m.</div>
  </div>
  <div class="chart-box" style="height:300px;"><canvas id="shaftChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The shaft rises from 388.4 to __ZMAX__&nbsp;m</strong>, peaking __TZ__&nbsp;s after the rejection, and swings with a period of about __TPS__&nbsp;s. By hand, the frictionless amplitude is Q&radic;(L/(g&middot;A<sub>T</sub>&middot;A<sub>S</sub>)) = __ZS__&nbsp;m with a period of 2&pi;&radic;(L&middot;A<sub>S</sub>/(g&middot;A<sub>T</sub>)) = __TP__&nbsp;s, and the Calame&ndash;Gaden friction correction brings the peak to __ZH__&nbsp;m.</li>
  <li><strong>Without the shaft</strong> the 3&nbsp;km tunnel column has to be stopped by the penstock as well: the 10&nbsp;s closure gives __PNS__&nbsp;m at the turbine, against __P10__&nbsp;m with the shaft. The shaft cuts the water column that has to be stopped quickly from 4.2&nbsp;km to 1.2&nbsp;km.</li>
  <li>The shaft&rsquo;s own slow oscillation is a separate design case: its top must clear the highest level, and its bottom the lowest level after a load acceptance, as in <a href="surge-tank-differential-surge-tank.html">the surge tank article</a>.</li>
</ul>

<h2 id="checks">5 &middot; The checks</h2>
<p>A separate method-of-characteristics code written for this check (elastic tunnel and penstock, the shaft as a junction tank, the gates as an orifice and the runner speed from the power balance, with SurgeSpace&rsquo;s overspeed efficiency rule and 1&nbsp;% windage) against SurgeSpace with quasi-steady friction:</p>
<div class="tbl-wrap"><table>
  <caption>Independent check (pressure head in m; speed in %)</caption>
  <thead><tr><th>Case</th><th>Inlet highest, SurgeSpace</th><th>Inlet highest, check (two grids)</th><th>Speed, SurgeSpace</th><th>Speed, check</th></tr></thead>
  <tbody>
__KROWS__
  </tbody>
</table></div>
<p>They agree within about 1&nbsp;%. SurgeSpace&rsquo;s default unsteady friction damps the penstock ringing that follows the closure, so its default 20&nbsp;s figure (__P20__&nbsp;m) is lower than the quasi-steady __Q20__&nbsp;m.</p>

<h2 id="checklist">6 &middot; What the load rejection study has to show</h2>
<ol>
  <li>The pressure envelope along the penstock for the closure law, against each section&rsquo;s class, and the lowest pressure along the profile.</li>
  <li>The overspeed, against the generator&rsquo;s limit.</li>
  <li>The surge shaft levels, for rejection and for acceptance.</li>
  <li>The closure law itself: two-speed gate closure, a relief valve or extra inertia if no single time meets both limits.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="surge-tank-differential-surge-tank.html">Surge tanks</a>: plain, throttled and differential.</li>
    <li><a href="valve-closure-gravity-main.html">Valve closure on a gravity main</a>: the same closure-time logic on a water main.</li>
    <li><a href="michaud-slow-closure-surge-calculator.html">Michaud slow closure calculator</a>.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Chaudhry, M.H. <em>Applied Hydraulic Transients</em>, 3rd ed. Springer, 2014 (hydroelectric power plants; surge tanks).</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
  <li>Jaeger, C. <em>Fluid Transients in Hydro-Electric Engineering Practice</em>. Blackie, 1977.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#Hydropower #LoadRejection #Penstock #WaterHammer #SurgeShaft #Governor #Overspeed #SurgeSpace #TransientAnalysis</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const XY=(c)=>c.t.map((t,i)=>({x:t,y:c.v[i]}));
const O=(xmin,xmax,xl,ymin,ymax,yl,u)=>({responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
  scales:{x:{...AX,type:'linear',min:xmin,max:xmax,title:{display:true,text:xl,font:TTL}},y:{...AX,min:ymin,max:ymax,title:{display:true,text:yl,font:TTL}}},
  plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} ${u} at ${i.parsed.x.toFixed(1)} s`}}}});
new Chart(document.getElementById('inletChart'),{type:'line',plugins:[hl([[260,'#b91c1c','260 m class (lower penstock)']])],
  data:{datasets:[['in5','5 s','#b91c1c',1.4],['in10','10 s','#c2410c',2.2],['in20','20 s','#0f766e',1.8],['in40','40 s','#7c3aed',1.8]].map(([k,l,c,w])=>({label:'Gates close in '+l,data:XY(D[k]),borderColor:c,borderWidth:w,pointRadius:0}))},
  options:O(0,60,'Time, s',-20,400,'Pressure head at the turbine inlet, m','m')});
new Chart(document.getElementById('tradeChart'),{type:'line',
  data:{datasets:[{label:'Pressure rise at the turbine inlet',data:D.trade.map(r=>({x:r[0],y:r[1]})),borderColor:'#c2410c',backgroundColor:'#c2410c',borderWidth:2,pointRadius:4},
    {label:'Runner speed rise',data:D.trade.map(r=>({x:r[0],y:r[2]})),borderColor:'#0f766e',backgroundColor:'#0f766e',borderWidth:2,pointRadius:4}]},
  options:{...O(0,42,'Gate closure time, s',0,180,'Rise, % of the running value','%'),plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(0)} % for ${i.parsed.x} s`}}}}});
new Chart(document.getElementById('shaftChart'),{type:'line',plugins:[hl([[400,'#64748b','lake 400 m']])],
  data:{datasets:[{label:'Shaft water level',data:XY(D.shaft),borderColor:'#0f766e',borderWidth:2,pointRadius:0}]},
  options:O(0,900,'Time, s',386,406,'Water level, m','m')});
"""

def crow(T):
    r = R[LR(T)]
    p = (f0(c5[3]) + ' (' + '%.0f&ndash;%.0f' % (min(c5), max(c5)) + ')') if T == 5 else f1(r['line_max'])
    return '    <tr><td>%d&nbsp;s</td><td>%s</td><td>%.0f&nbsp;%%</td><td>%s</td><td>%s</td><td>%s&nbsp;%%</td></tr>' % (
        T, p, (r['line_max'] - P0) / P0 * 100, f0(D['bendmax%d' % T]), ('vapour' if r['bend_min'] < -10 else f1(r['bend_min'])), f0(sp(LR(T))))
CROWS = '\n'.join(crow(T) for T in (5, 10, 20, 40))
def krow(T):
    r = R['QS friction, gates close in %d s' % T]; a, b = C['T%d N60' % T], C['T%d N120' % T]
    return '    <tr><td>%d&nbsp;s closure</td><td>%s</td><td>%s / %s</td><td>%s</td><td>%s</td></tr>' % (T, f1(r['line_max']), f1(a['line_max']), f1(b['line_max']), f1(sp('QS friction, gates close in %d s' % T)), f1(a['speed_pct']))
ns = C['T10 N120 no shaft']
KROWS = '\n'.join(krow(T) for T in (10, 20, 40)) + '\n    <tr><td>10&nbsp;s, no shaft</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
    f1(R['Load rejection, 10 s, no surge shaft']['line_max']), f1(ns['line_max']), f1(sp('Load rejection, 10 s, no surge shaft')), f1(ns['speed_pct'])) + \
    '\n    <tr><td>Shaft, highest level (900&nbsp;s run)</td><td>%s</td><td>%s</td><td colspan="2">hand: %s</td></tr>' % (f1(R['Load rejection, 10 s, shaft over 900 s']['shaft_max_level']), f1(C['T10 N60 700 s']['shaft_max']), f1(400 + ZM))
sh = D['shaft']; iz = max(range(len(sh['v'])), key=lambda i: sh['v'][i])
# period: time between the first maximum and the following maximum is beyond the run; use twice the max-to-min interval
im = min(range(iz, len(sh['v'])), key=lambda i: sh['v'][i])
q20 = R['QS friction, gates close in 20 s']['line_max']; c20 = C['T20 N60']['line_max']
REPL = {
    '__CROWS__': CROWS, '__KROWS__': KROWS, '__P0__': f1(P0), '__P10__': f1(R[LR(10)]['line_max']), '__S10__': f0(sp(LR(10)) - 100),
    '__P5R__': '%.0f&ndash;%.0f' % (min(c5), max(c5)), '__R5__': '%.0f&ndash;%.0f' % (min(c5), max(c5)), '__S40__': f0(sp(LR(40))), '__S20__': f0(sp(LR(20))),
    '__PNS__': f0(R['Load rejection, 10 s, no surge shaft']['line_max']), '__MICH__': f0(MICH),
    '__PF__': f1(R['Load rejection, 10 s, Francis runner characteristic']['line_max']), '__SF__': f0(sp('Load rejection, 10 s, Francis runner characteristic') - 100),
    '__PG__': f1(R['Load rejection, PI governor, fastest closure 10 s']['line_max']), '__SG__': f0(sp('Load rejection, PI governor, fastest closure 10 s') - 100),
    '__ZMAX__': f1(sh['v'][iz]), '__TZ__': f0(sh['t'][iz] - 1), '__TPS__': '%.0f' % (round(2 * (sh['t'][im] - sh['t'][iz]) / 10) * 10),
    '__ZS__': f1(ZS), '__TP__': f0(TP), '__ZH__': f1(400 + ZM), '__R20__': f0((R[LR(20)]['line_max'] - P0) / P0 * 100), '__S20R__': f0(sp(LR(20)) - 100), '__Q20__': f1(q20),
    '__P20__': f1(R[LR(20)]['line_max']),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
DATA = {k: D[k] for k in ('in5', 'in10', 'in20', 'in40', 'shaft')}
DATA['trade'] = [[T, round((R[LR(T)]['line_max'] - P0) / P0 * 100, 1), round(sp(LR(T)) - 100, 1)] for T in (5, 10, 20, 40)]
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='hydropower-load-rejection-surge', cat='surge', mins=10,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Hydropower Load Rejection: Gate Closure Time, Penstock Pressure, Overspeed and the Surge Shaft',
    reg_title='Hydropower Load Rejection: Gate Closure Time, Penstock Pressure, Overspeed and the Surge Shaft',
    reg_tag='Surge Analysis · Hydropower · Penstock',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Hydropower &middot; Penstock',
    desc='An 8.4 MW hydro unit loses its load: gates closing in 10 s lift the turbine inlet from 143 to 237 m with a 21 % speed rise, 5 s exceeds the penstock class, 40 s lets the runner reach 148 % speed, and without the surge shaft the inlet sees 463 m. SurgeSpace with independent checks.',
    og_desc='Wicket gate closure time on a hydro load rejection: 5 s overloads the penstock, 40 s overspeeds the unit, 10 to 20 s meets both; the surge shaft cuts the inlet peak from 463 to 237 m.',
    ld_desc='Transient analysis of a hydropower load rejection: wicket gate closure time, penstock pressure envelope, runner overspeed, governor and surge shaft mass oscillation.',
    img_alt='A steel penstock climbing a mountain slope to a surge tank above a small hydropower station beside a river',
    en_tag='Surge Analysis &middot; Hydropower &middot; Penstock',
    en_title='Hydropower Load Rejection: Gate Closure Time, Penstock Pressure, Overspeed and the Surge Shaft',
    en_excerpt='Gates closing in 10 s lift the turbine inlet from 143 to <strong>237 m</strong> with a 21 % speed rise; without the surge shaft the same closure gives <strong>463 m</strong>.',
    en_search='hydropower load rejection wicket gate closure time penstock water hammer overspeed governor surge shaft mass oscillation Francis turbine SurgeSpace',
    ar_title='فصل الحمل في محطات الطاقة الكهرومائية: زمن غلق البوابات وضغط الأنبوب الضاغط وتجاوز السرعة وبئر التهدئة',
    ar_excerpt='غلق البوابات في ١٠ ث يرفع الضغط عند مدخل التوربين من ١٤٣ إلى <strong>٢٣٧ م</strong> مع زيادة سرعة ٢١٪، وبدون بئر التهدئة يصل إلى <strong>٤٦٣ م</strong>.',
    ar_search='طاقة كهرومائية فصل الحمل الطرق المائي الأنبوب الضاغط بئر التهدئة التوربين',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
