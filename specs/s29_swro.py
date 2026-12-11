# -*- coding: utf-8 -*-
# SWRO high-pressure pump trip and start, and the permeate line. December 2026.
# Data: SurgeSpace (specs/surgespace/data/swro-data.js, perm-data.js -> swro.json), my own generic 10,000 m3/d train.
# Checks: hand formula for the start-up rate; clean-room DVCM MOC of the permeate line (specs/surge_data/perm_check.py).
import json, os
_H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(_H, 'surgespace', 'data', 'swro.json')))
PC = json.load(open(os.path.join(_H, 'surge_data', 'perm_check.json')))
F = {k: v['row'] for k, v in D['feed'].items()}; P = {k: v['row'] for k, v in D['perm'].items()}
BS, BF = D['BS'], D['BF']
f1 = lambda x: ('%.1f' % x).replace('-', '&minus;'); f2 = lambda x: ('%.2f' % x).replace('-', '&minus;')
P0 = F['Power failure, HP pump trips']['mr_0'] * BS
hand = lambda T: 2 * P0 / T
pcm = [v['port_max'] for v in PC.values()]

BODY = r"""
<p class="lead">An SWRO train holds 65&nbsp;bar on its membranes. When the high-pressure pump trips, that pressure is gone in about a second, and the surge study of the train is less about the pipe class than about the membranes: how fast the feed pressure may rise at start-up, and what the permeate side does when production stops. A VFD ramp of 30&nbsp;s raises the feed at __R30__&nbsp;bar/s, well above the 0.7&nbsp;bar/s that membrane suppliers commonly allow; a linear speed ramp needs about __T07__&nbsp;s. And an unprotected permeate line rising to a product tank throws a vapour-collapse peak of __PMAXBAR__&nbsp;bar back onto the permeate side of the membranes.</p>

<h2 id="train">1 &middot; The train</h2>
<p>The train is a generic one of my own, 10,000&nbsp;m&sup3;/d of permeate at 45&nbsp;% recovery. The cartridge filters deliver seawater at 3&nbsp;bar to one high-pressure pump (260&nbsp;L/s, 620&nbsp;m of head; the energy recovery device is left out, so the pump carries the whole feed), which feeds the membrane rack through 80&nbsp;m of DN350 super duplex (a = 1,300&nbsp;m/s). The rack runs at __P0__&nbsp;bar. In the model it is represented by two outlets: the concentrate control valve to the brine chamber (144&nbsp;L/s) and the permeate flow (116&nbsp;L/s) as a one-way orifice to a head equal to an average osmotic pressure of about 40&nbsp;bar, so that production stops when the feed pressure falls through it. Membranes pass water in proportion to the net driving pressure and an orifice in proportion to its square root, so the model is right about when production stops and approximate about how it tails off. SurgeSpace runs the feed side as sea water (1,025&nbsp;kg/m&sup3;).</p>
<p>The permeate (fresh water) leaves the rack at 2&nbsp;m and rises through 250&nbsp;m of DN400 GRP (a = 450&nbsp;m/s) to a product tank at 14&nbsp;m with 4&nbsp;m of water, so the permeate side of the membranes runs at __PP0__&nbsp;bar.</p>

<h2 id="trip">2 &middot; The trip</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Feed pressure at the membrane rack after the HP pump stops</div>
    <div class="fsub">SurgeSpace. Power failure (the pump runs down on its inertia) and a normal stop on a 30&nbsp;s VFD ramp. Below about 40&nbsp;bar the membranes stop producing.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="tripChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The pressure falls at __FALL__&nbsp;bar/s</strong> over the first second of a power failure, and production stops __TSTOP__&nbsp;s after the trip. Nothing rises above the running pressure: the HP line is short (2L/a = 0.12&nbsp;s) and the rack drains forward through the concentrate valve, so the pump&rsquo;s check valve never sees reverse flow. A check valve that closes late, at 0.5&nbsp;m/s of reverse velocity, gives exactly the same result.</li>
  <li><strong>A normal stop on a 30&nbsp;s ramp</strong> falls at __FALLVFD__&nbsp;bar/s and production stops after __TSTOPVFD__&nbsp;s.</li>
  <li>The high-pressure side is not the problem. The permeate side is (section 4), because production stops in a second and the permeate column does not.</li>
</ul>

<h2 id="start">3 &middot; The start: speed ramp against pressure ramp</h2>
<p>Membrane suppliers ask for the feed pressure to be raised slowly, commonly no faster than about 0.7&nbsp;bar/s (10&nbsp;psi/s), to protect the elements from mechanical shock. A VFD usually ramps speed, and pump head goes with the square of speed, so the pressure rises slowly at first and fastest at the end of the ramp: about 2&nbsp;&times;&nbsp;__P0I__&nbsp;bar&nbsp;/&nbsp;T.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Feed pressure at the rack during a VFD start</div>
    <div class="fsub">SurgeSpace. Linear speed ramps over 30, 60, 120 and 180&nbsp;s, from the train standing at low pressure.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="startChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>Fastest rise of the feed pressure over any 1&nbsp;s (SurgeSpace; hand formula 2&nbsp;&times;&nbsp;P&nbsp;/&nbsp;T in brackets)</caption>
  <thead><tr><th>Speed ramp</th><th>Fastest rise (bar/s)</th><th>Highest feed pressure (bar)</th></tr></thead>
  <tbody>
__SROWS__
  </tbody>
</table></div>
<p>SurgeSpace is about 10&nbsp;% below the hand formula because the outlets take more flow as the pressure rises, and no ramp overshoots by more than __OVS__&nbsp;bar. A linear speed ramp meets 0.7&nbsp;bar/s only at about __T07__&nbsp;s. A pressure-controlled ramp (the VFD following a pressure set point that rises at 0.5&ndash;0.7&nbsp;bar/s) does it in about __T07P__&nbsp;s, which is why most trains start on a pressure ramp, often with the concentrate valve partly open.</p>

<h2 id="perm">4 &middot; The permeate line</h2>
<p>When production stops, the permeate column in the 250&nbsp;m line keeps moving towards the product tank. The pressure at the rack falls, the water boils at the permeate port, and when the column comes back the cavity collapses against the permeate side of the membranes. Membrane suppliers do not allow the permeate pressure to exceed the feed pressure by more than about 0.3&nbsp;bar, and after a trip the feed side is down to the brine chamber&rsquo;s level.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Permeate pressure at the rack after production stops</div>
    <div class="fsub">SurgeSpace. Production falls to zero over 1&nbsp;s from t = 0.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="permChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>The permeate side after the trip (SurgeSpace; pressures in bar)</caption>
  <thead><tr><th>Arrangement</th><th>At the rack, highest</th><th>At the rack, lowest</th><th>Line to the tank, highest</th></tr></thead>
  <tbody>
__PROWS__
  </tbody>
</table></div>
<ul class="clean">
  <li><strong>Without protection</strong> the collapse puts __PMAXBAR__&nbsp;bar on the permeate side, and the column keeps separating and collapsing for half a minute. The peak is a cavity collapse; a separate method-of-characteristics code with the discrete vapour cavity model, written for this check, gives __PCR__&nbsp;m against SurgeSpace&rsquo;s __PSS__&nbsp;m on four grids.</li>
  <li><strong>A check valve alone changes nothing.</strong> The collapse comes while the flow through the valve is still forward, so the valve is open when the peak passes.</li>
  <li><strong>A vacuum breaker alone</strong> lets air in and cushions the collapse, but the product tank&rsquo;s static head then comes back onto the rack: __VBMAX__&nbsp;bar.</li>
  <li><strong>A check valve with a vacuum breaker on the rack side</strong> holds the permeate side at or below its running pressure and then at atmospheric; the collapse now happens on the tank side of the check valve, where the GRP takes __CVPO__&nbsp;bar at most. An atmospheric break (permeate falling into a tank at the rack&rsquo;s level) or a permeate dump valve that opens on the trip does the same job.</li>
</ul>

<h2 id="checklist">5 &middot; What to put in the study of an RO train</h2>
<ol>
  <li>The start: the pressure rise at the membranes for the chosen VFD logic, against the supplier&rsquo;s limit.</li>
  <li>The trip: the rate of fall, the HP check valve, and the time production stops.</li>
  <li>The permeate line: vapour at the permeate port, the collapse, and the static backpressure after the trip, against the 0.3&nbsp;bar rule.</li>
  <li>The product-water main beyond the product tank is an ordinary pumped main: <a href="surge-vessel.html">the reference main</a> and its protection apply.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="desalination-swro.html">SWRO desalination</a>: the process around the train.</li>
    <li><a href="px-energy-recovery.html">Pressure exchanger energy recovery</a>: the part of the train left out here.</li>
    <li><a href="pump-start-stop-vfd-ramp-surge.html">Pump start, stop and VFD ramps</a>: ramps on a long main.</li>
    <li><a href="column-separation-cavity-collapse.html">Column separation and cavity collapse</a>: why the permeate peak is a range.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>DuPont Water Solutions. <em>FilmTec Reverse Osmosis Membranes Technical Manual</em> (start-up, shutdown and permeate backpressure).</li>
  <li>Voutchkov, N. <em>Desalination Engineering: Planning and Design</em>. McGraw-Hill, 2013.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SWRO #Desalination #ReverseOsmosis #HighPressurePump #WaterHammer #Permeate #VFD #SurgeSpace #MembraneProtection</div>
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
const O=(xmax,xl,ymin,ymax,yl)=>({responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
  scales:{x:{...AX,type:'linear',min:0,max:xmax,title:{display:true,text:xl,font:TTL}},y:{...AX,min:ymin,max:ymax,title:{display:true,text:yl,font:TTL}}},
  plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(2)} bar at ${i.parsed.x.toFixed(2)} s`}}}});
new Chart(document.getElementById('tripChart'),{type:'line',plugins:[hl([[40,'#7c3aed','about 40 bar: production stops']])],
  data:{datasets:[{label:'Power failure',data:XY(D.trip,'mr'),borderColor:'#c2410c',borderWidth:2,pointRadius:0},
    {label:'Normal stop, VFD ramp 30 s',data:XY(D.stop,'mr'),borderColor:'#0f766e',borderWidth:2,pointRadius:0}]},
  options:O(15,'Time after the stop begins, s',0,70,'Feed pressure at the rack, bar')});
new Chart(document.getElementById('startChart'),{type:'line',
  data:{datasets:[['s30','30 s','#c2410c'],['s60','60 s','#b45309'],['s120','120 s','#0f766e'],['s180','180 s','#7c3aed']].map(([k,l,c])=>({label:'Speed ramp '+l,data:XY(D[k],'mr'),borderColor:c,borderWidth:2,pointRadius:0}))},
  options:O(200,'Time after the start, s',0,70,'Feed pressure at the rack, bar')});
new Chart(document.getElementById('permChart'),{type:'line',
  data:{datasets:[{label:'No protection',data:XY(D.p0,'pp'),borderColor:'#94a3b8',borderWidth:1.3,pointRadius:0},
    {label:'Vacuum breaker alone',data:XY(D.p2,'pp'),borderColor:'#c2410c',borderWidth:1.6,pointRadius:0},
    {label:'Check valve and vacuum breaker',data:XY(D.p1,'pp'),borderColor:'#0f766e',borderWidth:2.2,pointRadius:0}]},
  options:O(20,'Time after production starts to fall, s',-1.5,7,'Permeate pressure at the rack, bar')});
"""

def srow(T):
    r = F['Start, VFD ramp %d s' % T]
    return '    <tr><td>%d&nbsp;s</td><td>%s (%s)</td><td>%s</td></tr>' % (T, f2(r['rise_bar_s']), f2(hand(T)), f1(r['mr_max'] * BS))
SROWS = '\n'.join(srow(T) for T in (5, 30, 60, 120, 180))
def prow(lab, k):
    r = P[k]; return '    <tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (lab, f2(r['pp_max'] * BF), f2(r['pp_min'] * BF), f2(r['line_max'] * BF))
PROWS = '\n'.join([prow('No protection', 'No protection'), prow('Check valve at the rack outlet', 'Permeate check valve'),
                   prow('Vacuum breaker at the rack, no check valve', 'Vacuum breaker at the rack, no check valve'),
                   prow('Check valve and vacuum breaker on the rack side', 'Permeate check valve and vacuum breaker at the rack')])
T07 = 2 * P0 / 0.7 * (F['Start, VFD ramp 180 s']['rise_bar_s'] / hand(180))
REPL = {
    '__SROWS__': SROWS, '__PROWS__': PROWS, '__P0__': f1(P0), '__P0I__': '%.0f' % P0, '__PP0__': f2(P['No protection']['pp_0'] * BF),
    '__R30__': f1(F['Start, VFD ramp 30 s']['rise_bar_s']), '__T07__': '%.0f' % (round(T07 / 5) * 5), '__T07P__': '%.0f' % (round(P0 / 0.7 / 10) * 10),
    '__FALL__': '%.0f' % -F['Power failure, HP pump trips']['fall_bar_s'], '__TSTOP__': f1(F['Power failure, HP pump trips']['t_perm_stops']),
    '__FALLVFD__': f1(-F['Normal stop, VFD ramp 30 s']['fall_bar_s']), '__TSTOPVFD__': '%.0f' % F['Normal stop, VFD ramp 30 s']['t_perm_stops'],
    '__OVS__': f1(max(F['Start, VFD ramp %d s' % T]['mr_max'] - F['Power failure, HP pump trips']['mr_0'] for T in (5, 30, 60, 120, 180)) * BS),
    '__PMAXBAR__': f1(P['No protection']['pp_max'] * BF), '__PCR__': '%.1f&ndash;%.1f' % (min(pcm), max(pcm)), '__PSS__': f1(P['No protection']['pp_max']),
    '__VBMAX__': f1(P['Vacuum breaker at the rack, no check valve']['pp_max'] * BF), '__CVPO__': f1(P['Permeate check valve and vacuum breaker at the rack']['po_max'] * BF),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
fd = D['feed']; pm = D['perm']
cut = lambda c, k, tmax: dict(t=[x for x in c['t'] if x - 1 <= tmax], **{k: c[k][:len([x for x in c['t'] if x - 1 <= tmax])]})
dec = lambda c, k, s: dict(t=c['t'][::s], **{k: c[k][::s]})
DATA = dict(trip=cut(fd['Power failure, HP pump trips'], 'mr', 15), stop=cut(fd['Normal stop, VFD ramp 30 s'], 'mr', 15),
            s30=dec(fd['Start, VFD ramp 30 s'], 'mr', 5), s60=dec(fd['Start, VFD ramp 60 s'], 'mr', 5), s120=dec(fd['Start, VFD ramp 120 s'], 'mr', 2), s180=dec(fd['Start, VFD ramp 180 s'], 'mr', 2),
            p0=pm['No protection'], p1=pm['Permeate check valve and vacuum breaker at the rack'], p2=pm['Vacuum breaker at the rack, no check valve'])
for k in ('p0', 'p1', 'p2'): DATA[k] = dict(t=DATA[k]['t'], pp=DATA[k]['pp'])
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='swro-hp-pump-trip-surge', cat='surge', mins=10,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='SWRO High-Pressure Pump Trip and Start: Membrane Pressure Rates and the Permeate Line',
    reg_title='SWRO High-Pressure Pump Trip and Start: Membrane Pressure Rates and the Permeate Line',
    reg_tag='Surge Analysis · Desalination · SWRO',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Desalination &middot; SWRO',
    desc='A generic 10,000 m3/d SWRO train: the HP pump trip drops 65 bar in about a second, a 30 s VFD speed ramp raises the feed at 3.8 bar/s against a 0.7 bar/s limit, and an unprotected permeate line throws a 6.5 bar collapse peak onto the membranes. SurgeSpace with independent checks.',
    og_desc='An SWRO HP pump trip drops 65 bar in a second; a linear VFD speed ramp needs about 165 s to keep the membranes under 0.7 bar/s; and an unprotected permeate line puts a 6.5 bar cavity-collapse peak on the permeate side.',
    ld_desc='Transient analysis of a seawater reverse osmosis train: high-pressure pump trip and VFD start, membrane pressure rise rate, permeate line column separation and backpressure protection.',
    img_alt='A high-pressure pump and energy recovery pipework in front of membrane pressure vessel racks in a seawater reverse osmosis plant',
    en_tag='Surge Analysis &middot; Desalination &middot; SWRO',
    en_title='SWRO High-Pressure Pump Trip and Start: Membrane Pressure Rates and the Permeate Line',
    en_excerpt='The HP pump trip drops 65 bar in about a second; a 30 s VFD ramp raises the feed at <strong>3.8 bar/s</strong> against a 0.7 bar/s limit; an unprotected permeate line puts <strong>6.5 bar</strong> back on the membranes.',
    en_search='SWRO high pressure pump trip start VFD ramp membrane pressure rate 0.7 bar/s permeate backpressure vacuum breaker check valve column separation desalination surge SurgeSpace',
    ar_title='توقف وتشغيل مضخة الضغط العالي في محطات التحلية: معدل تغير الضغط على الأغشية وخط المياه المنتجة',
    ar_excerpt='توقف مضخة الضغط العالي يُسقط ٦٥ بار في نحو ثانية، والتشغيل بمنحدر سرعة ٣٠ ث يرفع الضغط <strong>٣٫٨ بار/ث</strong> مقابل حد ٠٫٧ بار/ث.',
    ar_search='تحلية مياه البحر التناضح العكسي مضخة الضغط العالي الطرق المائي الأغشية الضغط الخلفي',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
