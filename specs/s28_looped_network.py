# -*- coding: utf-8 -*-
# Surge in looped distribution networks: PRVs, dead ends and demands. December 2026.
# Data: SurgeSpace (specs/surgespace/data/loop-data.js -> loop.json), my own hillside network.
# Independent check: own steady solve and clean-room network MOC with the PRV locked (specs/surge_data/loop_check.py).
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'loop.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'loop_check.json')))
R = {r['case']: r for r in _S['rows']}
CAP = _S['caps']
f1 = lambda x: '%.1f' % x
A150, A100 = math.pi * 0.15 ** 2 / 4, math.pi * 0.1 ** 2 / 4
qH = _C['H, 2 s, PRV locked']['qh_lps'] / 1000; qJ = _C['J, 2 s, PRV locked']['qh_lps'] / 1000
DH_H = qH / (9.81 / 420 * (2 * A150 + A100))
DH_J = 420 * (qJ / A100) / 9.81

BODY = r"""
<p class="lead">In a looped distribution network a fast closure does not meet one pipe but a web of them, and the web is kind: at a junction of three pipes the surge from stopping a hydrant is shared, and demands that follow pressure soak up part of what is left. Dead ends, PRVs and fixed-demand models undo that kindness. On a hillside town with a PRV into its low zone, a hydrant closing in 2&nbsp;s raises the low zone to __HL1__&nbsp;m when it stands on the loop and to __JL__&nbsp;m when it stands at the end of a 420&nbsp;m dead end, against a 100&nbsp;m class. Modelled with fixed demands the loop case gives __HF1__&nbsp;m; with the PRV stuck at its opening the zone keeps filling, to __HL__&nbsp;m, and __HF__&nbsp;m with fixed demands.</p>

<h2 id="town">1 &middot; The network</h2>
<p>The town is my own layout, small enough to check by hand and by a second code. A service reservoir at 125&nbsp;m feeds 2.2&nbsp;km of DN300 ductile iron (a = 1,100&nbsp;m/s) to a high zone: a loop of four 840&nbsp;m DN200 PVC pipes on ground at 60&ndash;68&nbsp;m (a = 420&nbsp;m/s). From its lowest corner a DN150 PRV set at 55&nbsp;m feeds the low zone, about 40&nbsp;m further down the hill: 420&nbsp;m of DN200 to a loop of four 630&nbsp;m DN150 pipes on ground at 20&ndash;25&nbsp;m, and a 420&nbsp;m DN100 dead end to J at 18&nbsp;m. The PVC is PN10, a class of 100&nbsp;m. Demands total 49&nbsp;L/s, 21 of them in the low zone, and follow pressure during the transient unless stated. Steady pressures are __PHI__&nbsp;m in the high zone and __PLO__&nbsp;m in the low zone; without the PRV the low zone would sit at about 95&nbsp;m. A fire hydrant drawing about 20&nbsp;L/s (a DN100 outlet to atmosphere) is opened at H on the low-zone loop, at the dead end J, or at B in the high zone, and closed.</p>
<div class="tbl-wrap"><table>
  <caption>Hand numbers for a 2&nbsp;s hydrant closure</caption>
  <thead><tr><th>Number</th><th>Value</th><th>What it says</th></tr></thead>
  <tbody>
    <tr><td>Hydrant at H on the loop: Joukowsky rise shared by three pipes, &Delta;q&middot;a/(g&middot;&Sigma;A)</td><td>__DHH__&nbsp;m</td><td>__QH__&nbsp;L/s stopped at a junction of two DN150 and one DN100 pipe: a modest first wave.</td></tr>
    <tr><td>Hydrant at J at the dead end: a&middot;&Delta;v/g in DN100</td><td>__DHJ__&nbsp;m</td><td>__QJ__&nbsp;L/s stopped in one small pipe: the full Joukowsky rise, nothing to share it.</td></tr>
    <tr><td>2L/a of the dead end</td><td>2.0&nbsp;s</td><td>A 2&nbsp;s closure is a rapid closure for the dead end; 10&nbsp;s and 30&nbsp;s are slow.</td></tr>
  </tbody>
</table></div>

<h2 id="loop">2 &middot; A hydrant on the loop</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Hydrant at H closes in 2 s: pressure at the dead end J</div>
    <div class="fsub">SurgeSpace. The first peak, 3&nbsp;s after the closure starts, is the same with the PRV locked or acting; with the PRV locked the zone then fills through it.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="jChart"></canvas></div>
</div>
<p>The first wave leaving H is about __DHH__&nbsp;m. At the closed end of J it builds to __HL1__&nbsp;m within 3&nbsp;s, __JRISE__&nbsp;m above the steady pressure there: the loop shares the surge and the dead end amplifies it. This first peak is the same whether the PRV is locked or acting, because the PRV has not moved yet.</p>
<ul class="clean">
  <li><strong>Demands that follow pressure damp it.</strong> With every demand an orifice (SurgeSpace&rsquo;s default, <em>demands follow pressure during the transient</em>) the first peak is __HL1__&nbsp;m. With fixed demands, which do not take more water when the pressure rises, it is __HF1__&nbsp;m. Fixed demands are the conservative model only for the maximum; real taps, leaks and tanks behave between the two.</li>
  <li><strong>A locked PRV is a stuck PRV.</strong> Once the hydrant has shut, the low zone needs __QH__&nbsp;L/s less; a PRV frozen at its steady opening then loses less head, and the zone climbs towards the pressure of the zone above: __HL__&nbsp;m at J about 19&nbsp;s after the closure (__HF__&nbsp;m with fixed demands, above the class), and still __JEND__&nbsp;m after a minute. That is the case of a pilot that fails or sticks, worth running as a failure case, not as normal operation.</li>
  <li><strong>An acting PRV brings the zone back to its set point, at a price.</strong> The rising pressure at its outlet closes it from 5&nbsp;% to __PRVMIN__&nbsp;% open within seconds. That cuts the zone&rsquo;s 42&nbsp;L/s supply quickly: the low zone dips to __HAMIN__&nbsp;m, and the closing PRV sends its own surge up into the high zone, which rises to __HAHI__&nbsp;m against __HLHI__&nbsp;m with the PRV locked.</li>
</ul>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">The acting PRV as a second valve closure</div>
    <div class="fsub">SurgeSpace. Hydrant at H closes in 2&nbsp;s. Pressure at D, upstream of the PRV, and the PRV opening (right axis).</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="prvChart"></canvas></div>
</div>

<h2 id="dead">3 &middot; A hydrant at the dead end</h2>
<p>At J the hydrant&rsquo;s flow comes through a single DN100 pipe, and stopping it in 2&nbsp;s gives nearly the full Joukowsky rise: J reaches __JL__&nbsp;m against a steady __JST__&nbsp;m (with the hydrant open), above the 100&nbsp;m class, whatever the PRV does. Closing it over 10&nbsp;s gives __J10__&nbsp;m and over 30&nbsp;s __J30__&nbsp;m. Dead ends are where hydrant and washout valves need slow operation, and where a network&rsquo;s highest transient pressures are found.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Hydrant at J: closure time</div>
    <div class="fsub">SurgeSpace. Pressure at J, PRV acting.</div>
  </div>
  <div class="chart-box" style="height:300px;"><canvas id="tChart"></canvas></div>
</div>

<h2 id="high">4 &middot; A closure in the high zone</h2>
<p>A hydrant closing in 2&nbsp;s at B, on the high-zone loop, raises the high zone to __BL_HI__&nbsp;m. With the PRV locked at its steady opening the wave passes through it and the low zone fills behind it, to __BL_LO__&nbsp;m. With the PRV acting it throttles further as its outlet pressure rises and holds the low zone to __BA_LO__&nbsp;m. For waves from upstream an acting PRV is a barrier; for waves from downstream it is a closing valve.</p>

<h2 id="all">5 &middot; All the cases</h2>
<div class="tbl-wrap"><table>
  <caption>Hydrant closures over 60&nbsp;s (SurgeSpace; clean-room network MOC in brackets for the locked-PRV cases). With the PRV locked the low zone&rsquo;s highest pressure comes 10&ndash;20&nbsp;s after the closure, as the zone fills through it.</caption>
  <thead><tr><th>Case</th><th>Low zone, highest (m)</th><th>Low zone, lowest (m)</th><th>High zone, highest (m)</th><th>High zone, lowest (m)</th></tr></thead>
  <tbody>
__ROWS__
  </tbody>
</table></div>
<p>The second code solves the steady state on its own (Darcy&ndash;Weisbach, the PRV holding 55&nbsp;m) and agrees with SurgeSpace&rsquo;s to 0.05&nbsp;m and 0.03&nbsp;L/s; its peaks agree within 0.7&nbsp;m. It models the PRV only as locked; the acting cases are SurgeSpace&rsquo;s alone, with a 3&nbsp;s response and a 20&nbsp;s full stroke.</p>

<h2 id="rules">6 &middot; What to take into a network surge study</h2>
<ol>
  <li><strong>Find the dead ends and the closures at them</strong>: hydrants, washouts, customer valves on long single connections. They govern, not the loops.</li>
  <li><strong>Model the PRVs both ways.</strong> Locked (stuck) shows what passes through from upstream and how far the zone fills if the pilot fails; acting shows the PRV closing on a downstream event and surging the zone above it.</li>
  <li><strong>Run demands both ways</strong> where the margin is small: pressure-following for the best estimate, fixed for a bound on the maximum.</li>
  <li><strong>Set operating rules</strong>: hydrants and washouts at dead ends closed over at least five times 2L/a of the branch (10&nbsp;s here, which keeps J inside its class).</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="transient-model-demands-network-detail.html">Demands, branches and dead ends in a transient model</a>: what skeletonisation must keep.</li>
    <li><a href="control-valve-transients-hammer.html">FCVs and PRVs in a surge run</a>: the PRV on a transmission main.</li>
    <li><a href="valve-closure-gravity-main.html">Valve closure on a gravity main</a>: effective closure time.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005.</li>
  <li>Karney, B.W. &amp; McInnis, D. &ldquo;Transient analysis of water distribution systems.&rdquo; <em>Journal AWWA</em>, 82(7), 1990.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeAnalysis #WaterDistribution #PRV #DeadEnd #FireHydrant #WaterHammer #PressureDependentDemand #SurgeSpace #PVC</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const XY=(c,k)=>c.t.map((t,i)=>({x:+(t-1).toFixed(2),y:c[k][i]}));
const XT={...AX,type:'linear',min:0,max:25,title:{display:true,text:'Time after the hydrant starts to close, s',font:TTL}};
const opt=(ymin,ymax,yl,extra)=>({responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
  scales:{x:XT,y:{...AX,min:ymin,max:ymax,title:{display:true,text:yl,font:TTL}},...(extra||{})},plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} at ${i.parsed.x.toFixed(2)} s`}}}});
new Chart(document.getElementById('jChart'),{type:'line',plugins:[hl([[100,'#b91c1c','PN10 class 100 m']])],
  data:{datasets:[
    {label:'Fixed demands, PRV locked',data:XY(D.hf,'J'),borderColor:'#94a3b8',borderWidth:1.3,pointRadius:0},
    {label:'Demands follow pressure, PRV locked',data:XY(D.hl,'J'),borderColor:'#c2410c',borderWidth:2,pointRadius:0},
    {label:'Demands follow pressure, PRV acting',data:XY(D.ha,'J'),borderColor:'#0f766e',borderWidth:1.6,pointRadius:0}]},
  options:opt(20,120,'Pressure head at J, m')});
new Chart(document.getElementById('prvChart'),{type:'line',
  data:{datasets:[
    {label:'D, PRV locked',data:XY(D.hl,'D'),borderColor:'#c2410c',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {label:'D, PRV acting',data:XY(D.ha,'D'),borderColor:'#0f766e',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {label:'PRV opening, acting (%)',data:D.ha.t.map((t,i)=>({x:+(t-1).toFixed(2),y:D.ha.prv[i]*100})),borderColor:'#7c3aed',borderDash:[5,4],borderWidth:1.5,pointRadius:0,yAxisID:'y1'}]},
  options:opt(20,100,'Pressure head at D, m',{y1:{...AX,position:'right',min:0,max:10,grid:{drawOnChartArea:false},title:{display:true,text:'PRV opening, %',font:TTL}}})});
new Chart(document.getElementById('tChart'),{type:'line',plugins:[hl([[100,'#b91c1c','PN10 class 100 m']])],
  data:{datasets:[['j2','2 s','#c2410c'],['j10','10 s','#0f766e'],['j30','30 s','#7c3aed']].map(([k,l,c])=>({label:'Closes in '+l,data:XY(D[k],'J'),borderColor:c,borderWidth:2,pointRadius:0}))},
  options:{...opt(20,140,'Pressure head at J, m'),scales:{x:{...XT,max:30},y:{...AX,min:20,max:140,title:{display:true,text:'Pressure head at J, m',font:TTL}}}}});
"""

def row(lab, k):
    s = R[k]; c = _C.get(k)
    b = lambda v, cv: f1(v) + (' (%s)' % f1(cv) if cv is not None else '')
    return '    <tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (lab, b(s['low_max'], c and c['low_max']), b(s['low_min'], c and c['low_min']), b(s['high_max'], c and c['high_max']), b(s['high_min'], c and c['high_min']))
ROWS = '\n'.join([
    row('Hydrant at H, 2&nbsp;s, PRV locked', 'H, 2 s, PRV locked'),
    row('Hydrant at H, 2&nbsp;s, PRV acting', 'H, 2 s, PRV acting'),
    row('Hydrant at H, 2&nbsp;s, PRV locked, fixed demands', 'H, 2 s, PRV locked, fixed demands'),
    row('Hydrant at H, 2&nbsp;s, PRV acting, fixed demands', 'H, 2 s, PRV acting, fixed demands'),
    row('Hydrant at H, 10&nbsp;s, PRV acting', 'H, 10 s, PRV acting'),
    row('Hydrant at H, 30&nbsp;s, PRV acting', 'H, 30 s, PRV acting'),
    row('Hydrant at J, 2&nbsp;s, PRV locked', 'J, 2 s, PRV locked'),
    row('Hydrant at J, 2&nbsp;s, PRV acting', 'J, 2 s, PRV acting'),
    row('Hydrant at J, 10&nbsp;s, PRV acting', 'J, 10 s, PRV acting'),
    row('Hydrant at J, 30&nbsp;s, PRV acting', 'J, 30 s, PRV acting'),
    row('Hydrant at B, 2&nbsp;s, PRV locked', 'B, 2 s, PRV locked'),
    row('Hydrant at B, 2&nbsp;s, PRV acting', 'B, 2 s, PRV acting'),
])
sp = _C['H, 2 s, PRV locked']['steady_p']
first = lambda c: max(v for x, v in zip(c['t'], c['J']) if x - 1 < 6)
CAPEND = json.load(open(os.path.join(_H, 'surgespace', 'data', 'results', 'loop-data.json')))['captures'][0]['nodes']['J'][-1]
REPL = {
    '__HL1__': f1(first(CAP['H, 2 s, PRV locked'])), '__HF1__': f1(first(CAP['H, 2 s, PRV locked, fixed demands'])),
    '__JRISE__': '%.0f' % (first(CAP['H, 2 s, PRV locked']) - _C['H, 2 s, PRV locked']['steady_p']['J']), '__JEND__': '%.0f' % CAPEND,
    '__ROWS__': ROWS, '__HL__': f1(R['H, 2 s, PRV locked']['low_max']), '__HF__': f1(R['H, 2 s, PRV locked, fixed demands']['low_max']),
    '__JL__': f1(R['J, 2 s, PRV locked']['low_max']), '__JST__': f1(R['J, 2 s, PRV locked']['steady_at']),
    '__J10__': f1(R['J, 10 s, PRV acting']['j_max']), '__J30__': f1(R['J, 30 s, PRV acting']['j_max']),
    '__PHI__': '%.0f&ndash;%.0f' % (min(sp[n] for n in 'ABCD'), max(sp[n] for n in 'ABCD')), '__PLO__': '%.0f&ndash;%.0f' % (min(sp[n] for n in 'EFGHIJ'), max(sp[n] for n in 'EFGHIJ')),
    '__DHH__': '%.0f' % DH_H, '__DHJ__': '%.0f' % DH_J, '__QH__': f1(qH * 1000), '__QJ__': f1(qJ * 1000),
    '__PRVMIN__': '%.0f' % (R['H, 2 s, PRV acting']['prv_min'] * 100), '__HA__': f1(R['H, 2 s, PRV acting']['low_max']), '__HAMIN__': f1(R['H, 2 s, PRV acting']['low_min']),
    '__HAHI__': f1(R['H, 2 s, PRV acting']['high_max']), '__HLHI__': f1(R['H, 2 s, PRV locked']['high_max']),
    '__BL_HI__': f1(R['B, 2 s, PRV locked']['high_max']), '__BL_LO__': f1(R['B, 2 s, PRV locked']['low_max']), '__BA_LO__': f1(R['B, 2 s, PRV acting']['low_max']),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
dec = lambda c, keys: dict(t=c['t'][::2], **{k: c[k][::2] for k in keys})
DATA = dict(hl=dec(CAP['H, 2 s, PRV locked'], ['J', 'D']), ha=dec(CAP['H, 2 s, PRV acting'], ['J', 'D', 'prv']), hf=dec(CAP['H, 2 s, PRV locked, fixed demands'], ['J']),
            j2=dec(CAP['J, 2 s, PRV acting'], ['J']), j10=dec(CAP['J, 10 s, PRV acting'], ['J']), j30=dec(CAP['J, 30 s, PRV acting'], ['J']))
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='looped-network-prv-transients', cat='surge', mins=10,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Surge in Looped Distribution Networks: PRVs, Dead Ends and Demands',
    reg_title='Surge in Looped Distribution Networks: PRVs, Dead Ends and Demands',
    reg_tag='Surge Analysis · Distribution Networks · PRV',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Distribution Networks &middot; PRV',
    desc='A hydrant closing in 2 s on a hillside town with a PRV into its low zone: the loop shares the surge, the dead end amplifies it, fixed demands overstate it, a stuck PRV lets the zone fill and an acting one becomes a second valve closure. SurgeSpace checked with a clean-room network code.',
    og_desc='A hydrant closing in 2 s: 91 m on the loop, 125 m at a dead end against a 100 m class, 98 m with fixed demands. A stuck PRV lets the zone keep filling; an acting one surges the zone above it.',
    ld_desc='Transients in looped water distribution networks: hydrant closure, dead ends, pressure reducing valves locked and acting, pressure-dependent demands.',
    img_alt='A fire hydrant on a hillside street with a pressure reducing valve chamber cover in the pavement and a town below',
    en_tag='Surge Analysis &middot; Distribution Networks &middot; PRV',
    en_title='Surge in Looped Distribution Networks: PRVs, Dead Ends and Demands',
    en_excerpt='A hydrant closing in 2 s: <strong>91 m</strong> on the loop, <strong>125 m</strong> at a dead end against a 100 m class. Fixed demands overstate it; an acting PRV becomes a second valve closure.',
    en_search='looped distribution network surge transient PRV pressure reducing valve dead end fire hydrant closure pressure dependent demand PVC water hammer SurgeSpace',
    ar_title='الطرق المائي في شبكات التوزيع الحلقية: صمامات تخفيض الضغط والنهايات المغلقة والاستهلاك',
    ar_excerpt='إغلاق حنفية حريق في ثانيتين: <strong>٩١ م</strong> على الحلقة و<strong>١٢٥ م</strong> عند نهاية مغلقة مقابل فئة ١٠٠ م.',
    ar_search='الطرق المائي شبكات التوزيع صمام تخفيض الضغط نهاية مغلقة حنفية حريق',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
