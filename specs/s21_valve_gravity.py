# -*- coding: utf-8 -*-
# Valve closure on a gravity main. December 2026.
# Data: SurgeSpace engine (specs/surgespace/data/gravity-data.js -> gravity.json) and the clean-room MOC check
# (specs/surge_data/valve_check.py -> valve_check.json). Valve curves: SurgeSpace's defaults (src/engine/devices.ts).
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'gravity.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'valve_check.json')))
import sys; sys.path.insert(0, os.path.join(_H, 'surge_data'))
import valve_check as VC
ROWS = {r['case']: r for r in _S['rows']}
CAP = _S['caps']
V0 = _S['steady']['v_mps']; Q0 = _S['steady']['q_lps']
L, A_W = 8000.0, 1100.0
JOU = A_W * V0 / 9.81; T2 = 2 * L / A_W
P0 = CAP['butterfly 120']['vu'][0]
F = VC.fric(V0); KL = F * L / VC.D; KT = F * 20 / VC.D
def qrel(law, s):
    a = VC.area(law, s)
    return 0.0 if a <= 0 else math.sqrt((KL + VC.K0 + KT) / (KL + VC.K0 / a ** 2 + KT))
def s_at(law, frac):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        if qrel(law, m) < frac: lo = m
        else: hi = m
    return (lo + hi) / 2
S90 = {k: s_at(k, 0.9) for k in ('gate', 'butterfly', 'globe')}
S50 = {k: s_at(k, 0.5) for k in ('gate', 'butterfly', 'globe')}
CS = {(r['law'], r['T']): r for r in _C['sweep']}
BR = {(r['law'], r['b']): r for r in _C['breaks']}

BODY = r"""
<p class="lead">A valve at the end of a long gravity main is the textbook water hammer case, and the textbook answer, close slower than 2L/a, is where most designs go wrong. On the 8&nbsp;km example of this article, 2L/a is <strong>__T2__&nbsp;s</strong>, yet a butterfly valve closing at an even rate over two minutes still sends the line to <strong>__B120__&nbsp;m</strong> against a 160&nbsp;m class, and takes it to vapour on the rebound. The reason is that the flow does not fall with the stroke: it stays almost full until the last quarter of the travel. A two-stage stroke, fast where nothing happens and slow where everything does, brings the same closure to <strong>__TS120__&nbsp;m</strong> without vapour.</p>

<h2 id="main">1 &middot; The main and the hand numbers</h2>
<p>A reservoir at 80&nbsp;m feeds 8&nbsp;km of DN700 ductile iron (a = 1,100&nbsp;m/s, &epsilon; = 0.1&nbsp;mm) that falls from 75&nbsp;m to 30&nbsp;m, through a DN700 butterfly valve into a tank at 50&nbsp;m. The 30&nbsp;m of fall drives __Q0__&nbsp;L/s at __V0__&nbsp;m/s.</p>
<div class="tbl-wrap"><table>
  <caption>Hand numbers for the gravity main</caption>
  <thead><tr><th>Number</th><th>Value</th><th>What it says</th></tr></thead>
  <tbody>
    <tr><td>Joukowsky head a&middot;v/g</td><td>__JOU__&nbsp;m</td><td>A closure faster than 2L/a adds this to the __P0__&nbsp;m at the valve: about 236&nbsp;m.</td></tr>
    <tr><td>Wave return time 2L/a</td><td>__T2__&nbsp;s</td><td>The dividing line between a fast and a slow closure.</td></tr>
    <tr><td>Michaud, closure in T &gt; 2L/a</td><td>2Lv/(gT)</td><td>__M60__&nbsp;m for 60&nbsp;s, __M120__&nbsp;m for 120&nbsp;s, __M240__&nbsp;m for 240&nbsp;s, if the flow fell evenly in time.</td></tr>
    <tr><td>Pipe class</td><td>160&nbsp;m</td><td>A margin of about 140&nbsp;m over the running pressure at the valve.</td></tr>
  </tbody>
</table></div>
<p>By Michaud, any closure longer than about __TM__&nbsp;s would stay under the class. The runs below say otherwise, because the formula assumes the flow falls evenly over the closure time [1][2].</p>

<h2 id="installed">2 &middot; Where in the stroke the flow actually stops</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Installed characteristic: flow against valve stroke on this main</div>
    <div class="fsub">Steady flow at each stroke, as a share of the full-open flow, with the friction factor held at its full-flow value. Typical inherent curves (SurgeSpace&rsquo;s defaults for each valve type). The dashed line is the butterfly valve&rsquo;s own relative area.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="iChart"></canvas></div>
</div>
<p>The line itself is the main resistance: its friction is about 160 velocity heads, the open valve 0.2. A valve throttles only when its own loss becomes comparable, which for the butterfly happens below __SB90__&nbsp;% of the stroke (90&nbsp;% of the flow still passes there) and for half the flow below __SB50__&nbsp;%. The globe and gate curves reach the same point even later, below __SG90__&nbsp;% and __SGA90__&nbsp;%. The <strong>effective closure time</strong> is the time spent in that last part of the stroke: in a linear two-minute butterfly closure the flow falls from 90&nbsp;% to nothing in the last __TEFF__&nbsp;s, about two wave return times [2][3].</p>

<h2 id="time">3 &middot; Closure time and valve type</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Highest pressure head against closure time</div>
    <div class="fsub">Linear stroke. Lines: SurgeSpace. Points: the clean-room code (quasi-steady friction, vapour cavity model). The grey curve is Michaud for an even fall in flow. Open points: the line reaches vapour, and the peak includes a cavity collapse.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="tChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>Below 2L/a the valve type hardly matters:</strong> the 10&nbsp;s closures give 255&ndash;261&nbsp;m in SurgeSpace, every one of them with vapour on the rebound.</li>
  <li><strong>The butterfly needs two minutes to get under the class</strong> (__B120__&nbsp;m, still with a __CAV120__&nbsp;L cavity at the 6&nbsp;km point on the rebound) and four minutes to stay out of vapour (__B240__&nbsp;m). Michaud would have accepted __TM__&nbsp;s.</li>
  <li><strong>The globe and gate curves never get there</strong> within four minutes of linear stroke, because their flow falls in the last few percent of travel.</li>
  <li><strong>The two codes agree within 0.5&nbsp;m</strong> wherever the line stays out of vapour. Where it reaches vapour, the peaks differ by up to 80&nbsp;m, the collapse range explained in <a href="column-separation-cavity-collapse.html">column separation and cavity collapse</a>.</li>
</ul>

<h2 id="twostage">4 &middot; Two-stage closure by stroke curve</h2>
<p>An actuator can move fast through the part of the stroke that does not change the flow and slowly through the part that does. In SurgeSpace this is a stroke curve, a list of time and stroke pairs, on the valve closure.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Linear and two-stage closure of the butterfly valve in 120 s</div>
    <div class="fsub">SurgeSpace. Pressure head upstream of the valve (left axis) and flow in the last 2&nbsp;km (right axis). Two-stage: 70&nbsp;% of the stroke in 10&nbsp;s, then the last 30&nbsp;% in 110&nbsp;s.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="sChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>Butterfly valve, total closure in 120 s, first stage in 10 s, by where the first stage stops</caption>
  <thead><tr><th>First stage ends at stroke</th><th>Flow left after the first stage</th><th>SurgeSpace highest (m)</th><th>Clean-room highest (m)</th><th>Lowest (m)</th></tr></thead>
  <tbody id="bTbl"></tbody>
</table></div>
<p>The first stage may take off some flow, as long as the Joukowsky head of that change fits in the margin: stopping at 20&nbsp;% stroke removes __DQ20__&nbsp;% of the flow in 10&nbsp;s and still gives the lowest peak. The same 10&nbsp;s + 50&nbsp;s curve closes in one minute at __TS60__&nbsp;m, where the linear one-minute closure reached __B60__&nbsp;m and vapour.</p>
<p>The break point belongs to the valve curve. With the gate and globe curves, a first stage to 30&nbsp;% stroke helps little (__G30__ and __GL30__&nbsp;m); the globe needs to go down to 5&nbsp;% before the second stage (__GL05__&nbsp;m), and the gate still reaches vapour at 5&nbsp;%. Take the curve from the valve maker, compute the installed characteristic as in section 2, and put the break where about 70&ndash;90&nbsp;% of the flow is left.</p>

<h2 id="practice">5 &middot; In the specification</h2>
<ol>
  <li><strong>Specify the stroke, not only the time.</strong> State the closure time of each stage and the stroke at the break, and ask for the valve&rsquo;s flow (or Cv) against stroke.</li>
  <li><strong>Check every way the valve can close:</strong> the actuator on normal power, on loss of power (fail-close or fail-last), the local hand wheel, and an emergency trip. A gearbox and hand wheel can close a butterfly far faster than the motor.</li>
  <li><strong>Test it.</strong> Record the stroke against time at commissioning, and compare with the curve used in the surge study (see <a href="surge-model-field-validation.html">field validation</a>).</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="water-hammer-control-valve.html">Control valve closure time and water hammer</a>: the shorter introduction to closure time.</li>
    <li><a href="control-valve-transients-hammer.html">FCVs and PRVs in a surge run</a>: valves that keep controlling during the transient.</li>
    <li><a href="transient-forces-pipe-supports.html">Transient forces on pipe supports</a>: what the closure does to thrust blocks.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
  <li>AWWA M49. <em>Quarter-Turn Valves: Head Loss, Torque, and Cavitation Analysis</em>. American Water Works Association.</li>
  <li>Chaudhry, M.H. <em>Applied Hydraulic Transients</em>, 3rd ed. Springer, 2014.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#ValveClosure #WaterHammer #GravityMain #ButterflyValve #EffectiveClosureTime #Michaud #Joukowsky #TwoStageClosure #StrokeCurve #SurgeSpace #HAMMER</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const COL={gate:'#64748b',butterfly:'#0f766e',globe:'#c2410c'};
const NAME={gate:'Gate',butterfly:'Butterfly',globe:'Globe'};
new Chart(document.getElementById('iChart'),{type:'line',
  data:{datasets:[...['butterfly','globe','gate'].map(k=>({label:NAME[k]+', flow',data:D.inst.s.map((s,i)=>({x:s,y:D.inst[k][i]})),borderColor:COL[k],borderWidth:2,pointRadius:0})),
    {label:'Butterfly, relative area',data:D.inst.s.map((s,i)=>({x:s,y:D.inst.barea[i]})),borderColor:COL.butterfly,borderDash:[5,4],borderWidth:1.3,pointRadius:0}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:100,title:{display:true,text:'Valve stroke, % open',font:TTL}},y:{...AX,min:0,max:100,title:{display:true,text:'Share of full-open flow or area, %',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(0)} % at ${i.parsed.x.toFixed(0)} % stroke`}}}}});
const ds=[];
['butterfly','globe','gate'].forEach(k=>{
  ds.push({label:NAME[k]+', SurgeSpace',data:D.sweep[k].map(r=>({x:r[0],y:r[1]})),borderColor:COL[k],backgroundColor:COL[k],borderWidth:2,pointRadius:2});
  ds.push({label:NAME[k]+', clean-room',data:D.check[k].map(r=>({x:r[0],y:r[1],vap:r[2]})),showLine:false,borderColor:COL[k],backgroundColor:D.check[k].map(r=>r[2]?'rgba(255,255,255,0.9)':COL[k]),pointRadius:5,pointStyle:'circle'});});
ds.push({label:'Michaud',data:D.mich.map(r=>({x:r[0],y:r[1]})),borderColor:'#94a3b8',borderDash:[5,4],borderWidth:1.3,pointRadius:0});
new Chart(document.getElementById('tChart'),{type:'line',plugins:[hl([[160,'#b91c1c','Class 160 m']])],
  data:{datasets:ds},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{...AX,type:'logarithmic',min:4,max:300,title:{display:true,text:'Closure time, s (log scale)',font:TTL},ticks:{...AX.ticks,callback:v=>[5,10,20,40,60,120,240].includes(v)?v:null}},
      y:{...AX,min:0,max:340,title:{display:true,text:'Highest pressure head, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m in ${i.parsed.x} s`+(i.raw.vap?' (vapour on the line)':'')}}}}});
const C=D.caps;
new Chart(document.getElementById('sChart'),{type:'line',plugins:[hl([[160,'#b91c1c','Class 160 m']])],
  data:{datasets:[
    {label:'Linear, head',data:C.lin.t.map((t,i)=>({x:t-1,y:C.lin.h[i]})),borderColor:'#c2410c',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {label:'Two-stage, head',data:C.two.t.map((t,i)=>({x:t-1,y:C.two.h[i]})),borderColor:'#0f766e',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {label:'Linear, flow',data:C.lin.t.map((t,i)=>({x:t-1,y:C.lin.q[i]})),borderColor:'#c2410c',borderDash:[5,4],borderWidth:1.3,pointRadius:0,yAxisID:'y2'},
    {label:'Two-stage, flow',data:C.two.t.map((t,i)=>({x:t-1,y:C.two.q[i]})),borderColor:'#0f766e',borderDash:[5,4],borderWidth:1.3,pointRadius:0,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:200,title:{display:true,text:'Time from the start of closure, s',font:TTL}},
      y:{...AX,min:-20,max:180,title:{display:true,text:'Pressure head at the valve, m',font:TTL}},
      y2:{position:'right',min:-200,max:800,grid:{display:false},ticks:{font:{family:FF,size:11}},title:{display:true,text:'Flow, L/s',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(i.dataset.yAxisID==='y'?1:0)} ${i.dataset.yAxisID==='y'?'m':'L/s'} at ${i.parsed.x.toFixed(1)} s`}}}}});
document.getElementById('bTbl').innerHTML=D.breaks.map(r=>`<tr><td>${r[0]} %</td><td>${r[1]} %</td><td>${r[2].toFixed(1)}</td><td>${r[3].toFixed(1)}</td><td>${r[4].toFixed(1)}</td></tr>`).join('');
"""

r1 = lambda x: '%.1f' % x
mich = lambda T: P0 + 2 * L * V0 / (9.81 * T)
bf_breaks = [(0.5, 'bfly break 0.5'), (0.4, 'bfly break 0.4'), (0.3, 'bfly break 0.3'), (0.2, 'bfly break 0.2')]
BRK = ROWS
REPL = {
    '__TM__': '%.0f' % (2 * L * V0 / (9.81 * (160 - P0))), '__T2__': r1(T2), '__B120__': r1(ROWS['butterfly 120']['max_m']), '__TS120__': r1(ROWS['butterfly two-stage 120']['max_m']),
    '__Q0__': '%d' % round(Q0), '__V0__': '%.2f' % V0, '__JOU__': r1(JOU), '__P0__': r1(P0),
    '__M60__': '%.0f' % (2 * L * V0 / (9.81 * 60)), '__M120__': '%.0f' % (2 * L * V0 / (9.81 * 120)), '__M240__': '%.0f' % (2 * L * V0 / (9.81 * 240)),
    '__SB90__': '%.0f' % (100 * S90['butterfly']), '__SB50__': '%.0f' % (100 * S50['butterfly']), '__SG90__': '%.0f' % (100 * S90['globe']), '__SGA90__': '%.0f' % (100 * S90['gate']),
    '__TEFF__': '%.0f' % (120 * S90['butterfly']), '__B240__': r1(ROWS['butterfly 240']['max_m']), '__B60__': r1(ROWS['butterfly 60']['max_m']),
    '__CAV120__': '%d' % CAP['butterfly 120']['summary']['cavity']['litres'], '__TS60__': r1(ROWS['butterfly two-stage 60']['max_m']),
    '__DQ20__': '%.0f' % (100 * (1 - qrel('butterfly', 0.2))),
    '__G30__': r1(BRK['gate break 0.3']['max_m']), '__GL30__': r1(BRK['globe break 0.3']['max_m']), '__GL05__': r1(BRK['globe break 0.05']['max_m']),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
ss = [i / 2 for i in range(201)]
DATA = dict(
    inst=dict(s=ss, butterfly=[round(100 * qrel('butterfly', s / 100), 2) for s in ss], globe=[round(100 * qrel('globe', s / 100), 2) for s in ss],
              gate=[round(100 * qrel('gate', s / 100), 2) for s in ss], barea=[round(100 * VC.area('butterfly', s / 100), 2) for s in ss]),
    sweep={k: [[T, ROWS['%s %d' % (k, T)]['max_m']] for T in (5, 10, 20, 40, 60, 120, 240)] for k in ('gate', 'butterfly', 'globe')},
    check={k: [[T, CS[(k, T)]['max'], 1 if CS[(k, T)]['min'] < -9 else 0] for T in (5, 10, 20, 40, 60, 120, 240)] for k in ('gate', 'butterfly', 'globe')},
    mich=[[T, round(min(mich(T), P0 + JOU), 1)] for T in [4, 5, 7, 10, T2] + list(range(16, 301, 4))],
    caps=dict(lin=dict(t=CAP['butterfly 120']['t'], h=CAP['butterfly 120']['vu'], q=CAP['butterfly 120']['q']),
              two=dict(t=CAP['butterfly two-stage 120']['t'], h=CAP['butterfly two-stage 120']['vu'], q=CAP['butterfly two-stage 120']['q'])),
    breaks=[[int(b * 100), round(100 * qrel('butterfly', b)), BRK[k]['max_m'], BR[('butterfly', b)]['max'], BRK[k]['min_m']] for b, k in bf_breaks],
)
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='valve-closure-gravity-main', cat='surge', mins=10,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Valve Closure on a Gravity Main: Effective Closure Time and the Two-Stage Stroke',
    reg_title='Valve Closure on a Gravity Main: Effective Closure Time and the Two-Stage Stroke',
    reg_tag='Surge Analysis · Valve Closure',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Valve Closure &middot; Gravity Mains',
    desc='Valve closure on an 8 km DN700 gravity main: why a butterfly valve closing evenly over two minutes still exceeds the pipe class, the installed characteristic and effective closure time, closure time by valve type, and a two-stage stroke curve that fixes it.',
    og_desc='On an 8 km gravity main 2L/a is 14.5 s, yet a butterfly valve closing evenly in 120 s still reaches 155 m against a 160 m class and pulls vapour. A two-stage stroke in the same time gives 81 m. The installed characteristic explains why.',
    ld_desc='Valve closure surge on a gravity transmission main: installed characteristic, effective closure time, valve type, and two-stage closure by stroke curve, checked with two independent codes.',
    img_alt='A large butterfly valve with an electric actuator in a valve house, the gravity main running down the hillside outside',
    en_tag='Surge Analysis &middot; Valve Closure',
    en_title='Valve Closure on a Gravity Main: Effective Closure Time and the Two-Stage Stroke',
    en_excerpt='On an 8 km gravity main 2L/a is 14.5 s, yet a butterfly valve closing evenly in <strong>120 s</strong> still reaches 155 m and pulls vapour. A two-stage stroke in the same time gives <strong>81 m</strong>. The installed characteristic explains why.',
    en_search='valve closure gravity main water hammer butterfly valve effective closure time installed characteristic Michaud 2L/a two-stage closure stroke curve actuator surge',
    ar_title='إغلاق المحبس على خط بالجاذبية: زمن الإغلاق الفعال والإغلاق على مرحلتين',
    ar_excerpt='في خط بالجاذبية بطول ٨ كم يبلغ 2L/a نحو ١٤٫٥ ثانية، ومع ذلك يصل إغلاق محبس فراشة منتظم خلال <strong>١٢٠ ثانية</strong> إلى ١٥٥ م ويسبب التبخر، بينما يعطي الإغلاق على مرحلتين في الزمن نفسه <strong>٨١ م</strong>.',
    ar_search='إغلاق المحبس خط بالجاذبية الطرق المائي محبس فراشة زمن الإغلاق الفعال الإغلاق على مرحلتين',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
