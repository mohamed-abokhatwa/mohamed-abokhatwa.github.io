# -*- coding: utf-8 -*-
# Surge tanks: plain, throttled and differential, on a long low-head main closed by a throttling valve. December 2026.
# Data: SurgeSpace engine (specs/surgespace/data/tank-data.js -> tank.json) and the clean-room rigid-column check
# (specs/surge_data/tank_check.py -> tank_check.json).
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'tank.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'tank_check.json')))
R = {r['case']: r for r in _S['rows']}
CAP = _S['caps']
G = 9.81; A = math.pi / 4; Q0 = _S['steady']['q_lps'] / 1000; L = 4000.0
ZS = lambda D: Q0 * math.sqrt(L / (G * A * math.pi * D * D / 4))
TP = lambda D: 2 * math.pi * math.sqrt(L * math.pi * D * D / 4 / (G * A))
HF = 100 - _C['plain 4 m']['z0']
pk = _C['plain 4 m']['peaks']; TCHK = pk[1][0] - pk[0][0]
ZS_OPEN = (Q0 - _C['plain 4 m opening 30 to 100']['q0'] / 1000) * math.sqrt(L / (G * A * math.pi * 4))

BODY = r"""
<p class="lead">A valve that shuts in 10&nbsp;s at the end of 4.5&nbsp;km of DN1000 drives the last 500&nbsp;m of pipe to <strong>__N0__&nbsp;m</strong> against a 160&nbsp;m class, with vapour behind the valve. A 4&nbsp;m surge tank at the top of that 500&nbsp;m brings the line down to <strong>__P4__&nbsp;m</strong>. Its own job then starts: the water in the long main swings in and out of it with a period of about <strong>__TP4__&nbsp;minutes</strong>, and the size, the throttle and the riser of the tank are chosen for that slow swing, not for the pressure wave.</p>

<h2 id="system">1 &middot; The main and the hand numbers</h2>
<p>A reservoir at 100&nbsp;m feeds 4&nbsp;km of DN1000 steel (a = 1,000&nbsp;m/s, roughness 0.5&nbsp;mm) to a surge tank site at ground level 60&nbsp;m, then 500&nbsp;m of DN1000 down to a throttling valve at 20&nbsp;m that discharges into a tank at 30&nbsp;m. The valve burns most of the head, as a turbine or an energy-dissipating valve would. It runs at __Q0__&nbsp;L/s and closes in 10&nbsp;s. The tank is open, 55&nbsp;m tall (bottom 60&nbsp;m, top 115&nbsp;m), and connected through a full-bore DN1000 branch.</p>
<div class="tbl-wrap"><table>
  <caption>Hand numbers for the plain 4&nbsp;m tank</caption>
  <thead><tr><th>Number</th><th>Value</th><th>What it says</th></tr></thead>
  <tbody>
    <tr><td>Velocity in the main</td><td>__V0__&nbsp;m/s</td><td>High for a long main; it sets both the friction and the swing.</td></tr>
    <tr><td>Friction loss in the 4&nbsp;km main</td><td>__HF__&nbsp;m</td><td>The running level in the tank is 100 &minus; __HF__ = __Z0__&nbsp;m.</td></tr>
    <tr><td>2L/a of the 500&nbsp;m line below the tank</td><td>1.0&nbsp;s</td><td>The 10&nbsp;s closure is slow for this line, so the wave below the tank stays small.</td></tr>
    <tr><td>2L/a of the whole 4.5&nbsp;km without a tank</td><td>9.0&nbsp;s</td><td>The same closure is almost sudden for the whole main: Joukowsky a&middot;v/g is about 200&nbsp;m.</td></tr>
    <tr><td>Frictionless swing Z* = Q&middot;&radic;(L/(g&middot;A&middot;A<sub>s</sub>))</td><td>__ZS4__&nbsp;m</td><td>How far the level would rise above the reservoir level with no friction.</td></tr>
    <tr><td>Period T = 2&pi;&middot;&radic;(L&middot;A<sub>s</sub>/(g&middot;A))</td><td>__TS4__&nbsp;s</td><td>About __TP4__&nbsp;minutes; the clean-room code gives __TCHK__&nbsp;s between the first two peaks.</td></tr>
  </tbody>
</table></div>
<p>The friction loss is larger than Z*, so the swing is heavily damped: the level rises from __Z0__&nbsp;m to only __L4__&nbsp;m, __L4R__&nbsp;m above the reservoir [1][2].</p>

<h2 id="without">2 &middot; Without the tank and with it</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Highest pressure head along the main after the valve closes</div>
    <div class="fsub">SurgeSpace. Station measured from the reservoir; the surge tank stands at 4&nbsp;km and the valve at 4.5&nbsp;km.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="pChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>Without the tank</strong> the closure is almost sudden for the 4.5&nbsp;km main: __N0__&nbsp;m at the valve, and the line reaches vapour pressure (__NMIN__&nbsp;m) as the wave reflects.</li>
  <li><strong>With the tank</strong> the free surface reflects the wave after 500&nbsp;m. The valve end reaches __P4__&nbsp;m, which is the tank level of __L4__&nbsp;m over the valve at 20&nbsp;m plus a small wave in the short line. The 4&nbsp;km main above the tank only sees the slow rise of the tank level.</li>
  <li>The lowest pressure on the line in every run with a tank is 5&nbsp;m: the steady pressure at the intake, which no event lowers.</li>
</ul>

<h2 id="swing">3 &middot; The mass oscillation</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Water level in the surge tank for 20 minutes after the closure</div>
    <div class="fsub">Lines: SurgeSpace. Dashed: the clean-room rigid-column code for the plain 4&nbsp;m tank and the differential tank&rsquo;s riser.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="lChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>Plain tank diameter against the swing (SurgeSpace; clean-room code in brackets)</caption>
  <thead><tr><th>Diameter</th><th>Z* (m)</th><th>Period (s)</th><th>Highest level (m)</th><th>Highest head on the line (m)</th></tr></thead>
  <tbody>
__SIZEROWS__
  </tbody>
</table></div>
<p>A larger tank swings less and more slowly, and the line below it sees less, because the line pressure follows the tank level. A smaller tank needs less concrete but more height, and a slower damping of the swing; at 3&nbsp;m the level still rises __L3R__&nbsp;m above the reservoir. The two codes agree within 0.05&nbsp;m on the highest level in every case.</p>

<h2 id="throttle">4 &middot; Throttled and differential tanks</h2>
<div class="tbl-wrap"><table>
  <caption>4&nbsp;m tank, throttle and differential arrangements (SurgeSpace; clean-room code in brackets; the chamber level from the clean-room code only)</caption>
  <thead><tr><th>Arrangement</th><th>Highest level in the tank or riser (m)</th><th>Highest level in the outer chamber (m)</th><th>Highest head on the line (m)</th></tr></thead>
  <tbody>
    <tr><td>Plain, DN1000 connection</td><td>__L4__ (__C4__)</td><td>&nbsp;</td><td>__P4__</td></tr>
    <tr><td>Throttled, DN600 connection</td><td>__LT6__ (__CT6__)</td><td>&nbsp;</td><td>__PT6__</td></tr>
    <tr><td>Throttled, DN400 connection</td><td>__LT4__ (__CT4__)</td><td>&nbsp;</td><td>__PT4__</td></tr>
    <tr><td>Differential: riser 1.2&nbsp;m, ports 0.2&nbsp;m&sup2;</td><td>__LD2__ (__CD2__)</td><td>(__KD2__)</td><td>__PD2__</td></tr>
    <tr><td>Differential: riser 1.2&nbsp;m, ports 0.1&nbsp;m&sup2;</td><td>__LD1__ (__CD1__)</td><td>(__KD1__)</td><td>__PD1__</td></tr>
    <tr><td>Differential: riser 1.2&nbsp;m, ports 0.05&nbsp;m&sup2;</td><td>__LD05__ (__CD05__)</td><td>(__KD05__)</td><td>__PD05__</td></tr>
  </tbody>
</table></div>
<ul class="clean">
  <li><strong>A throttle</strong> at the connection adds a loss that brakes the main as water enters the tank. The level rises less (__LT4__&nbsp;m with DN400). The line below also sees the throttle loss on top of the level: DN600 lowers its peak to __PT6__&nbsp;m, but DN400 gives back almost all of that gain (__PT4__&nbsp;m).</li>
  <li><strong>A differential tank</strong> puts a narrow riser inside the main tank, with ports between them. The riser fills fast and builds a decelerating head on the main at once; the outer chamber fills slowly through the ports. With 0.1&nbsp;m&sup2; of ports the riser jumps to __LD1__&nbsp;m within a minute and falls back, while the chamber rises only to about __KD1__&nbsp;m, against __L4__&nbsp;m in the plain tank, and the swing that follows is smaller (chart above). The price is a sharper first peak below the tank: __PD1__&nbsp;m against __P4__.</li>
  <li><strong>The port area is the setting that matters.</strong> Too small (0.05&nbsp;m&sup2;) and the riser overshoots to __LD05__&nbsp;m before the chamber can take the water; too large (0.2&nbsp;m&sup2;) and riser and chamber rise together, so the tank swings like a plain one.</li>
</ul>

<h2 id="engine">5 &middot; Rigid column or full wave model</h2>
<p>A tank study is often run on a rigid-column (mass oscillation) model, which ignores the elasticity of the water and the pipe. On this main the rigid-column engine of SurgeSpace gives the same tank level, __LR__&nbsp;m against __L4__, but __PR__&nbsp;m below the tank against __P4__&nbsp;m from the wave engine: it cannot see the wave in the 500&nbsp;m line. Size the tank on the swing, and check the lines on each side of it with a wave model.</p>
<p>When the valve opens again, from 30 to 100&nbsp;% in 10&nbsp;s, the level falls from __ZOP__ to __Z0__&nbsp;m without overshooting: the friction of the main at the new flow, __HF__&nbsp;m, is twice the frictionless swing for this change of flow, __ZSO__&nbsp;m. A main with less friction would dip below the running level, and that dip, not the upsurge, sets the bottom of the tank and the cover over the connection.</p>

<h2 id="design">6 &middot; Design checks</h2>
<ol>
  <li><strong>Top of the tank:</strong> the highest level on full closure, plus freeboard, or an overflow sized for the flow at the moment the level reaches it.</li>
  <li><strong>Bottom and connection:</strong> the lowest level on opening or on a fast load increase, with enough cover to keep air out of the main.</li>
  <li><strong>Stability:</strong> on a governed turbine the tank must be larger than the Thoma area, or the governor and the swing feed each other.</li>
  <li><strong>The lines on each side:</strong> the main above the tank sees the swing; the line below sees the closure wave on top of the tank level. Check both with a wave model.</li>
  <li><strong>Throttle and ports:</strong> run a range. They change the first peak below the tank and the damping, in opposite directions.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="choosing-surge-protection.html">Choosing surge protection</a>: where a surge tank fits among vessels, feed tanks and valves.</li>
    <li><a href="valve-closure-gravity-main.html">Valve closure on a gravity main</a>: the same event on a main with no tank.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Chaudhry, M.H. <em>Applied Hydraulic Transients</em>, 3rd ed. Springer, 2014.</li>
  <li>Jaeger, C. <em>Fluid Transients in Hydro-Electric Engineering Practice</em>. Blackie, 1977.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeTank #DifferentialSurgeTank #MassOscillation #WaterHammer #Hydropower #SurgeProtection #SurgeSpace #TransientAnalysis</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const P=(k)=>D.prof[k];
new Chart(document.getElementById('pChart'),{type:'line',plugins:[hl([[160,'#b91c1c','Class 160 m']])],
  data:{datasets:[['none','No surge tank','#94a3b8'],['plain','Plain tank, 4 m','#0f766e'],['diff','Differential tank','#c2410c']].map(([k,l,c])=>(
    {label:l,data:P(k).s.map((s,i)=>({x:s/1000,y:P(k).hmax[i]})),borderColor:c,borderWidth:2,pointRadius:0}))},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:4.5,title:{display:true,text:'Station, km',font:TTL}},y:{...AX,min:0,max:280,title:{display:true,text:'Highest pressure head, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at ${i.parsed.x.toFixed(2)} km`}}}}});
const XY=(t,v)=>t.map((x,i)=>({x:+(x/60).toFixed(3),y:v[i]}));
new Chart(document.getElementById('lChart'),{type:'line',plugins:[hl([[100,'#1d4ed8','Reservoir 100 m']])],
  data:{datasets:[
    {label:'Plain 4 m',data:XY(D.lvl.t,D.lvl.plain),borderColor:'#0f766e',borderWidth:2,pointRadius:0},
    {label:'Plain 4 m, clean-room',data:D.chk.plain.map(r=>({x:r[0]/60,y:r[1]})),borderColor:'#0f766e',borderDash:[5,4],borderWidth:1.3,pointRadius:0},
    {label:'Throttled DN400',data:XY(D.lvl.t,D.lvl.thr),borderColor:'#7c3aed',borderWidth:1.5,pointRadius:0},
    {label:'Differential, riser',data:XY(D.lvl.t,D.lvl.diff),borderColor:'#c2410c',borderWidth:2,pointRadius:0},
    {label:'Differential riser, clean-room',data:D.chk.diff.map(r=>({x:r[0]/60,y:r[1]})),borderColor:'#c2410c',borderDash:[5,4],borderWidth:1.3,pointRadius:0}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:20,title:{display:true,text:'Time after the closure starts, min',font:TTL}},y:{...AX,min:84,max:106,title:{display:true,text:'Water level in the tank, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(2)} m at ${i.parsed.x.toFixed(1)} min`}}}}});
"""

r1 = lambda x: '%.1f' % x
r2 = lambda x: '%.2f' % x
rows = []
for d in (3, 4, 6, 8):
    k = 'plain %d m' % d
    rows.append('    <tr><td>%d&nbsp;m</td><td>%.1f</td><td>%.0f</td><td>%s (%s)</td><td>%s</td></tr>' % (d, ZS(d), TP(d), r2(R[k]['lvl_max']), r2(_C[k]['zmax']), r1(R[k]['max_m'])))
REPL = {
    '__SIZEROWS__': '\n'.join(rows),
    '__N0__': r1(R['no tank']['max_m']), '__NMIN__': r1(R['no tank']['min_m']).replace('-', '&minus;'),
    '__P4__': r1(R['plain 4 m']['max_m']), '__L4__': r2(R['plain 4 m']['lvl_max']), '__C4__': r2(_C['plain 4 m']['zmax']),
    '__L4R__': '%.1f' % (R['plain 4 m']['lvl_max'] - 100), '__L3R__': '%.1f' % (R['plain 3 m']['lvl_max'] - 100),
    '__TP4__': '%.1f' % (TP(4) / 60), '__TS4__': '%.0f' % TP(4), '__TCHK__': '%.0f' % TCHK, '__ZS4__': '%.1f' % ZS(4),
    '__Q0__': '{:,.0f}'.format(Q0 * 1000), '__V0__': '%.2f' % (Q0 / A), '__HF__': '%.1f' % HF, '__Z0__': '%.1f' % _C['plain 4 m']['z0'],
    '__LT6__': r2(R['throttled 4 m DN600']['lvl_max']), '__CT6__': r2(_C['throttled 4 m DN600']['zmax']), '__PT6__': r1(R['throttled 4 m DN600']['max_m']),
    '__LT4__': r2(R['throttled 4 m DN400']['lvl_max']), '__CT4__': r2(_C['throttled 4 m DN400']['zmax']), '__PT4__': r1(R['throttled 4 m DN400']['max_m']),
    '__LD2__': r2(R['differential ports 0.2']['lvl_max']), '__CD2__': r2(_C['differential ports 0.2']['zmax']), '__PD2__': r1(R['differential ports 0.2']['max_m']),
    '__LD1__': r2(R['differential 4 m riser 1.2 ports 0.1']['lvl_max']), '__CD1__': r2(_C['differential ports 0.1']['zmax']), '__PD1__': r1(R['differential 4 m riser 1.2 ports 0.1']['max_m']),
    '__LD05__': r2(R['differential ports 0.05']['lvl_max']), '__CD05__': r2(_C['differential ports 0.05']['zmax']), '__PD05__': r1(R['differential ports 0.05']['max_m']),
    '__KD2__': r2(_C['differential ports 0.2']['zcmax']), '__KD1__': r2(_C['differential ports 0.1']['zcmax']), '__KD05__': r2(_C['differential ports 0.05']['zcmax']),
    '__LR__': r2(R['plain 4 m rigid']['lvl_max']), '__PR__': r1(R['plain 4 m rigid']['max_m']),
    '__ZOP__': '%.1f' % R['plain 4 m opening 30 to 100']['lvl_max'], '__ZSO__': '%.1f' % ZS_OPEN,
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
st = lambda a: a[::2]
DATA = dict(
    prof=dict(none=CAP['no tank']['prof'], plain=CAP['plain 4 m']['prof'], diff=CAP['differential 4 m riser 1.2 ports 0.1']['prof']),
    lvl=dict(t=st(CAP['plain 4 m']['t']), plain=st(CAP['plain 4 m']['lvl']), thr=st(CAP['throttled 4 m DN400']['lvl']), diff=st(CAP['differential 4 m riser 1.2 ports 0.1']['lvl'])),
    chk=dict(plain=[r[:2] for r in _C['plain 4 m']['hist'][::8]], diff=[r[:2] for r in _C['differential ports 0.1']['hist'][::8]]),
)
for k in DATA['prof']:
    DATA['prof'][k] = dict(s=DATA['prof'][k]['s'], hmax=DATA['prof'][k]['hmax'])
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='surge-tank-differential-surge-tank', cat='surge', mins=10,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Surge Tanks: Plain, Throttled and Differential, Sized on the Mass Oscillation',
    reg_title='Surge Tanks: Plain, Throttled and Differential, Sized on the Mass Oscillation',
    reg_tag='Surge Protection · Surge Tank · Mass Oscillation',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Protection &middot; Surge Tank &middot; Mass Oscillation',
    desc='A surge tank on a 4.5 km DN1000 main: without it a 10 s closure reaches 260 m with vapour; with it the line stays below 92 m. Tank diameter, throttle and differential riser compared on the mass oscillation, SurgeSpace checked with a rigid-column code.',
    og_desc='A 10 s valve closure at the end of 4.5 km of DN1000 reaches 260 m against a 160 m class. A 4 m surge tank brings it to 86 m, and the tank level swings with an 8.5 minute period: diameter, throttle and differential riser compared.',
    ld_desc='Surge tank design on a long water main: plain, throttled and differential surge tanks, mass oscillation period and amplitude, rigid-column against wave models.',
    img_alt='A tall steel surge tank with an open inspection door on a hillside beside a large pipeline at dusk',
    en_tag='Surge Protection &middot; Surge Tank &middot; Mass Oscillation',
    en_title='Surge Tanks: Plain, Throttled and Differential, Sized on the Mass Oscillation',
    en_excerpt='A 10 s closure at the end of 4.5 km of DN1000 reaches <strong>260 m</strong>. A 4 m surge tank brings the line to <strong>86 m</strong>, and then the tank level swings with an 8.5 minute period: diameter, throttle and differential riser compared.',
    en_search='surge tank differential surge tank throttled surge tank mass oscillation Thoma hydropower penstock water hammer rigid column',
    ar_title='خزانات التموج: العادي والمخنوق والتفاضلي، وتصميمها على التذبذب الكتلي',
    ar_excerpt='إغلاق صمام خلال ١٠ ثوان في نهاية خط بقطر ١٠٠٠ مم وطول ٤٫٥ كم يرفع الضغط إلى <strong>٢٦٠ م</strong>، وخزان تموج بقطر ٤ م يخفضه إلى <strong>٨٦ م</strong>.',
    ar_search='خزان التموج خزان تموج تفاضلي التذبذب الكتلي الطرق المائي خط مياه طويل',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
