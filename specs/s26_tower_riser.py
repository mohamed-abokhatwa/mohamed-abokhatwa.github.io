# -*- coding: utf-8 -*-
# Pumped risers in the 1,006 m tower: transfer pump trip on a 250 m vertical riser. December 2026.
# Data: SurgeSpace (specs/surgespace/data/riser-data.js -> riser.json) and the clean-room DVCM check
# (specs/surge_data/riser_check.py -> riser_check.json). A generic design, not taken from any project document.
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'riser.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'riser_check.json')))
R = {r['case']: r for r in _S['rows']}
CAP = _S['caps']
V0 = _S['steady']['v']; Q0 = _S['steady']['q_lps']
JOU = 1300 * V0 / 9.81; T2 = 2 * 300 / 1300; DEC = 9.81 * 250 / 300
ci = [_C['instant stop N%d' % n]['max'] for n in (60, 120, 240, 480)]

BODY = r"""
<p class="lead">Water for the top of the 1,006&nbsp;m tower climbs in stages: transfer pumps lift it a few hundred metres to a transfer tank, the next set of pumps lifts it again, and each zone is fed down from a tank through PRVs. Every stage has a vertical rising main, and a power failure on one of them is a surge problem of its own: the column above the pumps is 250&nbsp;m tall and falls back the moment they stop. With check valves that shut as the flow reverses the stage stays inside its PN40 class (<strong>__TI__&nbsp;m</strong>). With check valves that let the column reverse first, it goes beyond <strong>1,000&nbsp;m</strong>.</p>

<h2 id="stage">1 &middot; One transfer stage</h2>
<p>The stage of this article is a generic design: two duty pumps in the basement, each 30&nbsp;L/s, lift from a tank at 2&nbsp;m through 50&nbsp;m of horizontal header and a 250&nbsp;m vertical riser of DN200 steel (a = 1,300&nbsp;m/s, PN40, a class of 408&nbsp;m) into a transfer tank whose water level is 252&nbsp;m. A stage of 250&nbsp;m keeps the pumps, valves and riser within PN40 with room left for surge.</p>
<div class="tbl-wrap"><table>
  <caption>Hand numbers for the stage</caption>
  <thead><tr><th>Number</th><th>Value</th><th>What it says</th></tr></thead>
  <tbody>
    <tr><td>Flow and velocity</td><td>__Q0__&nbsp;L/s, __V0__&nbsp;m/s</td><td>An ordinary riser velocity.</td></tr>
    <tr><td>Head at the pumps</td><td>__H0__&nbsp;m</td><td>250&nbsp;m of lift, the tank depth and a few metres of friction.</td></tr>
    <tr><td>Joukowsky head a&middot;v/g</td><td>__JOU__&nbsp;m</td><td>The full drop if the flow stopped at once: the head at the pumps would fall to about 0.</td></tr>
    <tr><td>2L/a</td><td>__T2__&nbsp;s</td><td>The riser answers the pumps within half a second.</td></tr>
    <tr><td>Deceleration of the column, g&middot;H/L</td><td>about __DEC__&nbsp;m/s&sup2;</td><td>With the pumps stopped, 250&nbsp;m of static head acts on 300&nbsp;m of pipe: the flow reverses a fraction of a second after the pumps lose their head.</td></tr>
  </tbody>
</table></div>

<h2 id="trip">2 &middot; Power failure</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Pressure head at the pumps after the power fails</div>
    <div class="fsub">SurgeSpace. Both pumps run down on their inertia (3.2&nbsp;kg&middot;m&sup2; each) behind their check valves. The traces are SurgeSpace&rsquo;s stored frames, 0.08&nbsp;s apart; the sharpest spikes fall between frames, so the table below gives the true peaks.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="hChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>The stage after a power failure (SurgeSpace; clean-room DVCM code in brackets where it models the case)</caption>
  <thead><tr><th>Case</th><th>At the pumps, highest (m)</th><th>At the pumps, lowest (m)</th><th>25&nbsp;m below the tank, lowest (m)</th></tr></thead>
  <tbody>
__ROWS__
  </tbody>
</table></div>
<ul class="clean">
  <li><strong>Ideal check valves:</strong> the pumps run down in under a second, the head at the pumps falls to __TMIN__&nbsp;m, the column stops and reverses, and the check valves shut as it does. The returning column brings the pumps to __TI__&nbsp;m, 96&nbsp;% of the class, with no vapour anywhere.</li>
  <li><strong>Check valves that close late</strong> let the column run back through the pumps first. The head at the pumps collapses, vapour forms high in the riser, and the valves close and reopen several times as the column swings. SurgeSpace gives __L25__, __L50__ and __L100__&nbsp;m for closure at 0.25, 0.5 and 1.0&nbsp;m/s of reverse velocity. These peaks come from cavity collapse and repeated slams with reverse flow through the pumps, so their height depends on the grid, the free gas and four-quadrant pump data that a design study would need; every one is more than twice the class, and that verdict does not depend on the detail.</li>
  <li><strong>An instant stop</strong> (the pumps and the station valve stop dead) gives vapour and a collapse peak of __IR__&nbsp;m across SurgeSpace and the clean-room code on four grids: a bound, not a design case.</li>
</ul>

<h2 id="protect">3 &middot; What keeps the stage inside its class</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Highest and lowest pressure head up the riser</div>
    <div class="fsub">SurgeSpace. Height above the pumps against pressure head; the 50&nbsp;m header is at height 0.</div>
  </div>
  <div class="chart-box" style="height:380px;"><canvas id="pChart"></canvas></div>
</div>
<ol>
  <li><strong>A fast check valve.</strong> The column reverses within a second, so the valve has to close in a fraction of that: a nozzle or spring-assisted valve, chosen from its dynamic characteristic at a deceleration of several m/s&sup2; (see <a href="check-valve-hammer.html">check valve slam</a>). A swing valve without assistance is the wrong valve for a riser.</li>
  <li><strong>A small vessel at the pumps.</strong> 0.5, 1 and 2&nbsp;m&sup3; (half full of gas) give __V05__, __V1__ and __V2__&nbsp;m at the pumps. The vessel feeds the riser while the pumps stop, so the column slows instead of stopping, and with the 2&nbsp;m&sup3; vessel even a check valve that closes at 0.5&nbsp;m/s gives __V2C__&nbsp;m: the reversal is slow enough for the valve to follow. The clean-room code gives the same three peaks within 0.2&nbsp;m.</li>
  <li><strong>A soft stop for every normal stop.</strong> A VFD ramp over 10&nbsp;s gives __F10__&nbsp;m, over 30&nbsp;s __F30__&nbsp;m. It does nothing for a power failure, which is why the check valve and the vessel are still needed.</li>
  <li><strong>One pump of two</strong> tripping while the other runs on is a mild event: the head at the pumps falls to __OP__&nbsp;m and never rises above the running head.</li>
</ol>
<p>The top of the riser is safe in every protected case: the tank holds the head there, and 25&nbsp;m below it the lowest head is 21&ndash;24&nbsp;m with a vessel or a soft stop. Without protection the upper riser is where vapour forms.</p>

<h2 id="tower">4 &middot; Across the tower</h2>
<ul class="clean">
  <li><strong>Each stage is its own surge system.</strong> The transfer tank at the top cuts the wave off, so stages do not add, but every stage needs its own check of the power failure.</li>
  <li><strong>Downfeed through PRVs</strong> has the problem of the <a href="control-valve-transients-hammer.html">PRV zone</a>: a fast closure downstream of a PRV passes the full static head of the zone above into the zone below. Slow-closing zone valves and relief valves at the closure point are the answer there.</li>
  <li><strong>Pressure class is the budget.</strong> A 250&nbsp;m stage uses 63&nbsp;% of PN40 in steady running; the surge allowance is what is left. A taller stage leaves less, and a lower stage costs another set of pumps and a tank.</li>
</ul>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="domestic-water-tall-buildings.html">Domestic water in megatall buildings</a>: zones, transfer stages and the energy of height.</li>
    <li><a href="check-valve-hammer.html">Check valve slam</a>: reading the dynamic characteristic.</li>
    <li><a href="surge-vessel.html">Surge vessel sizing</a>: the vessel on the reference main.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
  <li>Thorley, A.R.D. &ldquo;Check valve behavior under transient flow conditions: a state-of-the-art review.&rdquo; <em>Journal of Fluids Engineering</em>, 111(2), 1989.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#TallBuildings #Megatall #TransferPumps #Riser #WaterHammer #CheckValve #SurgeVessel #SurgeSpace #PlumbingDesign</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const vl=(lines)=>({id:'vl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{x}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const px=x.getPixelForValue(v);if(px<a.left||px>a.right)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(px,a.top);ctx.lineTo(px,a.bottom);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,px+4,a.top+12);});ctx.restore();}});
const XY=(c)=>c.t.map((x,i)=>({x:+(x-1).toFixed(2),y:c.m0[i]}));
new Chart(document.getElementById('hChart'),{type:'line',plugins:[hl([[408,'#b91c1c','PN40 class 408 m']])],
  data:{datasets:[
    {label:'Check valves closing at 0.5 m/s reverse',data:XY(D.late),borderColor:'#94a3b8',borderWidth:1.2,pointRadius:0},
    {label:'Ideal check valves',data:XY(D.ideal),borderColor:'#c2410c',borderWidth:2,pointRadius:0},
    {label:'1 m³ vessel',data:XY(D.ves),borderColor:'#0f766e',borderWidth:2,pointRadius:0},
    {label:'VFD ramp stop, 10 s',data:XY(D.vfd),borderColor:'#7c3aed',borderWidth:1.5,pointRadius:0}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:20,title:{display:true,text:'Time after the power fails, s',font:TTL}},y:{...AX,min:-20,max:1100,title:{display:true,text:'Pressure head at the pumps, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at ${i.parsed.x.toFixed(2)} s`}}}}});
const PR=(p,k)=>p.s.map((s,i)=>({x:p[k][i],y:p.z[i]}));
new Chart(document.getElementById('pChart'),{type:'line',plugins:[vl([[408,'#b91c1c','PN40']])],
  data:{datasets:[['ideal','Ideal check valves','#c2410c'],['ves','1 m³ vessel','#0f766e'],['late','Check valves closing at 0.5 m/s','#94a3b8']].flatMap(([k,l,c])=>[
    {label:l+', highest',data:PR(D.prof[k],'pmax'),borderColor:c,borderWidth:2,pointRadius:0},
    {label:l+', lowest',data:PR(D.prof[k],'pmin'),borderColor:c,borderDash:[5,4],borderWidth:1.3,pointRadius:0}])},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{...AX,type:'linear',min:-20,max:1100,title:{display:true,text:'Pressure head, m',font:TTL}},y:{...AX,min:0,max:255,title:{display:true,text:'Height above the pumps, m',font:TTL}}},
    plugins:{legend:{...LEG,labels:{...LEG.labels,filter:(i)=>!i.text.endsWith('lowest')}},tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.x.toFixed(1)} m at ${i.parsed.y.toFixed(0)} m height`}}}}});
"""

r1 = lambda x: ('{:,.1f}'.format(x)).replace('-', '&minus;')
def row(lab, k, ck=None):
    s = R[k]; c = _C.get(ck + ' N240') if ck else None
    b = lambda v, cv: r1(v) + (' (%s)' % r1(cv) if cv is not None else '')
    return '    <tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (lab, b(s['pump_max'], c['pump_max'] if c else None), b(s['pump_min'], c['pump_min'] if c else None), r1(s['r225_min']))
ROWS = '\n'.join([
    row('Ideal check valves', 'trip ideal check'),
    row('Check valves closing at 0.25&nbsp;m/s reverse', 'trip check closes at 0.25 m/s'),
    row('Check valves closing at 0.5&nbsp;m/s reverse', 'trip check closes at 0.5 m/s'),
    row('Check valves closing at 1.0&nbsp;m/s reverse', 'trip check closes at 1 m/s'),
    row('0.5&nbsp;m&sup3; vessel, ideal check valves', 'vessel 0.5 m3 gas 0.25', 'instant stop vessel 0.5 m3'),
    row('1&nbsp;m&sup3; vessel, ideal check valves', 'vessel 1 m3 gas 0.5', 'instant stop vessel 1 m3'),
    row('2&nbsp;m&sup3; vessel, ideal check valves', 'vessel 2 m3 gas 1', 'instant stop vessel 2 m3'),
    row('2&nbsp;m&sup3; vessel, check valves closing at 0.5&nbsp;m/s', 'vessel 2 m3 + check at 0.5'),
    row('One pump of two trips', 'one of two pumps trips'),
    row('Normal stop, VFD ramp over 10&nbsp;s', 'VFD ramp stop 10 s'),
    row('Normal stop, VFD ramp over 30&nbsp;s', 'VFD ramp stop 30 s'),
    row('Instant stop (bound)', 'instant stop').replace('<td>728.8</td>', '<td>728.8 (%.1f)</td>' % _C['instant stop N240']['max']),
])
REPL = {
    '__ROWS__': ROWS, '__TI__': r1(R['trip ideal check']['pump_max']), '__TMIN__': r1(R['trip ideal check']['pump_min']),
    '__Q0__': r1(Q0), '__V0__': '%.2f' % V0, '__H0__': '%.1f' % CAP['trip ideal check']['m0'][0], '__JOU__': '%.0f' % JOU, '__T2__': '%.2f' % T2, '__DEC__': '%.0f' % DEC,
    '__L25__': '{:,.0f}'.format(R['trip check closes at 0.25 m/s']['pump_max']), '__L50__': '{:,.0f}'.format(R['trip check closes at 0.5 m/s']['pump_max']), '__L100__': '{:,.0f}'.format(R['trip check closes at 1 m/s']['pump_max']),
    '__IR__': '%.0f&ndash;%.0f' % (min(ci), max(ci + [R['instant stop']['pump_max']])),
    '__V05__': r1(R['vessel 0.5 m3 gas 0.25']['pump_max']), '__V1__': r1(R['vessel 1 m3 gas 0.5']['pump_max']), '__V2__': r1(R['vessel 2 m3 gas 1']['pump_max']), '__V2C__': r1(R['vessel 2 m3 + check at 0.5']['pump_max']),
    '__F10__': r1(R['VFD ramp stop 10 s']['pump_max']), '__F30__': r1(R['VFD ramp stop 30 s']['pump_max']), '__OP__': r1(R['one of two pumps trips']['pump_min']),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
cut = lambda c: dict(t=[x for x in c['t'] if x <= 22], m0=c['m0'][:len([x for x in c['t'] if x <= 22])])
DATA = dict(ideal=cut(CAP['trip ideal check']), late=cut(CAP['trip check closes at 0.5 m/s']), ves=cut(CAP['vessel 1 m3 gas 0.5']), vfd=cut(CAP['VFD ramp stop 10 s']),
            prof=dict(ideal=CAP['trip ideal check']['prof'], ves=CAP['vessel 1 m3 gas 0.5']['prof'], late=CAP['trip check closes at 0.5 m/s']['prof']))
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='tower-pumped-riser-surge', cat='surge', mins=9,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Pumped Risers in a 1,006 m Tower: Transfer Pump Trip, Check Valves and Vessels',
    reg_title='Pumped Risers in a 1,006 m Tower: Transfer Pump Trip, Check Valves and Vessels',
    reg_tag='Surge Analysis · Tall Buildings · Transfer Riser',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Tall Buildings &middot; Transfer Riser',
    desc='A power failure on one transfer stage of a 1,006 m tower: two pumps lifting 61 L/s up a 250 m DN200 riser. Ideal check valves keep it at 391 m against PN40; late check valves drive it beyond 1,000 m. A 1 m³ vessel or a soft stop keeps it below 300 m. SurgeSpace checked with a clean-room code.',
    og_desc='A transfer pump stage in a 1,006 m tower: 250 m of vertical riser falls back when the power fails. Fast check valves keep it inside PN40 at 391 m; check valves that close late drive it beyond 1,000 m. A 1 m³ vessel holds it at 293 m.',
    ld_desc='Surge on a transfer pump riser in a megatall building: power failure, column reversal, check valve closure, vessel and VFD ramp stop, PN40 class.',
    img_alt='Stainless steel pumped risers with check valves and a small surge vessel in a high-level tower plant room, the city far below',
    en_tag='Surge Analysis &middot; Tall Buildings &middot; Transfer Riser',
    en_title='Pumped Risers in a 1,006 m Tower: Transfer Pump Trip, Check Valves and Vessels',
    en_excerpt='A power failure on a 250 m transfer riser: fast check valves keep the stage inside PN40 at <strong>391 m</strong>; check valves that close late drive it beyond <strong>1,000 m</strong>. A 1 m³ vessel holds it at 293 m.',
    en_search='tall building transfer pump riser water hammer pump trip check valve slam surge vessel VFD ramp megatall tower PN40 SurgeSpace',
    ar_title='صواعد الضخ في برج بارتفاع ١٠٠٦ م: توقف مضخات النقل وصمامات عدم الرجوع وأوعية الضغط',
    ar_excerpt='انقطاع الكهرباء عن مرحلة نقل بصاعد رأسي طوله ٢٥٠ م: صمامات عدم الرجوع السريعة تبقي الضغط عند <strong>٣٩١ م</strong>، والبطيئة ترفعه فوق <strong>١٠٠٠ م</strong>.',
    ar_search='المباني الشاهقة مضخات النقل الصاعد الطرق المائي صمام عدم الرجوع وعاء الضغط',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
