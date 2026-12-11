# -*- coding: utf-8 -*-
# From the daily-operation model to the surge run: choosing the governing hour. December 2026.
# Data: SurgeSpace built-in town supply example; 48 h extended-period run, then a pump-trip surge run (150 s) from every
# quarter hour, with and without the 6 m3 vessel (specs/surgespace/data/daily.ts -> daily.json). Independent checks:
# tank mass balance (specs/surge_data/daily_eps_check.py) and clean-room MOC with the vessel (daily_check.py).
import json, os
_H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(_H, 'surgespace', 'data', 'daily.json')))
CK = json.load(open(os.path.join(_H, 'surge_data', 'daily_check.json')))
EK = json.load(open(os.path.join(_H, 'surge_data', 'daily_eps_check.json')))
V = [r for r in D['v'] if r['on'] and not r['case']]; NV = [r for r in D['nv'] if r['on'] and not r['case']]
CV = {r['case']: r for r in D['v'] if r['case']}; CN = {r['case']: r for r in D['nv'] if r['case']}
at = lambda R, h: next(r for r in R if abs(r['h'] - h) < 1e-6)
clk = lambda h: '%02d:%02d' % (int(h) % 24, round((h % 1) * 60))
SW = [(l['t'] / 3600, l['text']) for l in D['log']]
f1 = lambda x: '%.1f' % x
one_nv = [r['rm_max'] for r in NV if r['on'] == 1]

BODY = r"""
<p class="lead">A surge run starts from one steady state: one tank level, one set of demands, one or two pumps running. A daily-operation model has 96 of them a day. Running the pump trip from every quarter hour of a 48&nbsp;h run of a small town supply shows which hour governs: the start of pumping, with the tank low and the flow highest, gives the lowest pressure (__HPMIN__&nbsp;m at the high point); the end of pumping, with the tank nearly full, gives the highest (__PMAXEND__&nbsp;m). Two pumps together, which the normal day never runs, give the true design case. And a 40&nbsp;s surge run would have missed the highest pressure altogether.</p>

<h2 id="model">1 &middot; The town and its day</h2>
<p>The model is SurgeSpace&rsquo;s built-in <em>Town supply</em> example: a works sump at 102&nbsp;m, two pumps (82&nbsp;m shut-off, 64&nbsp;m at 60&nbsp;L/s), 3&nbsp;km of DN300 ductile iron (a = 1,080&nbsp;m/s, PN10) over a high point at 128&nbsp;m into an 18&nbsp;m diameter elevated tank on a 150&nbsp;m floor, and a small PVC network below the tank taking 45&nbsp;L/s on a 24&nbsp;h pattern. A 6&nbsp;m&sup3; vessel (3&nbsp;m&sup3; of gas) sits at the pumps and a double air valve at the high point. Pump 1 starts when the tank falls to 2&nbsp;m and stops at 5.5&nbsp;m; pump 2 starts at 1.2&nbsp;m and stops at 4.5&nbsp;m.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">48 hours of operation</div>
    <div class="fsub">SurgeSpace extended-period run, 15&nbsp;min steps. Tank level and the flow up the rising main.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="epsChart"></canvas></div>
</div>
<p>The run starts with both pumps on and the tank at 4&nbsp;m, the state the example is drawn in. Pump 2 stops after __PU2OFF__ minutes and does not run again. Pump 1 fills the tank to 5.5&nbsp;m by __S1__, the tank drains overnight, pump 1 starts again at __S2__ and runs until __S3__, and the second day repeats it (__S4__ to __S5__): __HRS__&nbsp;h of pumping in 48&nbsp;h. One pump delivers __QSTART__&nbsp;L/s when it starts with the tank at 2&nbsp;m and __QEND__&nbsp;L/s when it stops at 5.5&nbsp;m, because the static lift grows as the tank fills.</p>
<p>A separate mass balance of the tank (the same pump curve, Darcy&ndash;Weisbach friction and the demand pattern, written without SurgeSpace) switches the pumps at __E1__, __E2__, __E3__ and __E4__, within two minutes of SurgeSpace, and gives __EQ1__ and __EQ2__&nbsp;L/s for the same two flows.</p>

<h2 id="sweep">2 &middot; A pump trip from every quarter hour</h2>
<p>Each run below takes SurgeSpace&rsquo;s state at that moment (tank level, demands, the pumps that are running), trips the running pumps and runs 150&nbsp;s. When no pump is running there is nothing to trip.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Pump trip with the vessel, by time of day</div>
    <div class="fsub">SurgeSpace. Highest pressure head at the pumps and lowest at the high point, for a trip at each quarter hour; gaps are the hours with no pump running.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="tripChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The lowest pressure comes when the pump starts.</strong> The tank is at its lowest, so the line runs closest to the profile, and the flow is at its highest, so the downsurge is largest: __HPMIN__&nbsp;m at the high point for a trip in the first quarter hour of pumping. An hour before the pump stops it is __HPEND__&nbsp;m.</li>
  <li><strong>The highest pressure comes just before the pump stops.</strong> The vessel&rsquo;s gas expands during the downsurge and the column swings back 70&ndash;75&nbsp;s after the trip; with the tank nearly full the swing reaches __PMAXEND__&nbsp;m at the pumps, against __PMAXSTART__&nbsp;m from the start of pumping.</li>
  <li><strong>Both are mild.</strong> With the vessel no trip, at any hour, takes the main above __VMAX__&nbsp;m against its 100&nbsp;m class or the high point below __HPMIN__&nbsp;m.</li>
  <li><strong>The town does not feel the trip.</strong> The tank stands between the rising main and the network, so the highest pressure in the town during every trip is its steady pressure at that hour: __T3NIGHT__&nbsp;m at the lowest node in the small hours, when the tank is full and the demand lowest, and __T3DAY__&nbsp;m at the morning peak of the second day. For the network, the governing hour of the static pressure is the night.</li>
</ul>

<h2 id="long">3 &middot; Run long enough to see the swing</h2>
<p>The example&rsquo;s own surge run lasts 40&nbsp;s. That is ample for the downsurge, which reaches the high point within a few seconds, but the vessel&rsquo;s mass oscillation has a period of about two and a half minutes and its first upswing peaks about __TPK__&nbsp;s after the trip. A 40&nbsp;s run from 09:00 reports __P40__&nbsp;m, the steady head at the pumps; 150&nbsp;s reports __PMAXSTART__&nbsp;m. The rule is to run at least one full period of the slowest oscillation in the system, and to check that the envelope has stopped growing before the run ends.</p>

<h2 id="design">4 &middot; The states a normal day never reaches</h2>
<div class="tbl-wrap"><table>
  <caption>The governing states (SurgeSpace, 150&nbsp;s runs; clean-room MOC in brackets, which models an instant stop with the same vessel)</caption>
  <thead><tr><th>State</th><th>Flow (L/s)</th><th>With vessel: pumps, highest (m)</th><th>With vessel: high point, lowest (m)</th><th>No vessel: main, highest (m)</th></tr></thead>
  <tbody>
__ROWS__
  </tbody>
</table></div>
<p>Two pumps run together only when the tank falls to 1.2&nbsp;m: on a day of higher demand, after a long outage, or with pump 1 out of service and pump 2 starting late. The normal day of the model never gets there, but the design has to. With both pumps the flow is __Q2__&nbsp;L/s, the lowest head at the high point falls to __HP2__&nbsp;m with the tank at 0.5&nbsp;m, and the highest pressure is the running head itself, __P2__&nbsp;m: with this much flow the swing back up never climbs above it.</p>
<p>Without the vessel the same sweep puts vapour at the pump discharge in every run, and the collapse drives the main to __NV1__&nbsp;m through the day on one pump and __NV2__&nbsp;m on two, against its 100&nbsp;m class. These are cavity-collapse peaks, sensitive to the grid and the free gas, so they are ranges; the order of the hours (start of pumping lowest, end of pumping and two pumps highest) is the robust part.</p>

<h2 id="method">5 &middot; How to choose the governing hour</h2>
<ol>
  <li><strong>Run the day first.</strong> An extended-period run of a normal day and of the design day shows which pump combinations, tank levels and flows actually occur.</li>
  <li><strong>Sweep the trip across it.</strong> A trip from every hour (SurgeSpace: Results dock, Daily operation, the time slider, <em>Surge run from&hellip;</em>) costs minutes and shows which state governs the minimum and which the maximum; here they are different hours.</li>
  <li><strong>Add the credible states the day does not reach</strong>: all duty pumps on, the tank at its lowest control level, the standby pump in service, the highest suction level.</li>
  <li><strong>Run each long enough</strong> to see the slowest oscillation, and keep the governing cases in the report with their hour and state.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="pump-start-stop-vfd-ramp-surge.html">Pump start, stop and VFD ramps</a>: the normal operations of the same day.</li>
    <li><a href="boundary-conditions-reservoir-tank.html">The downstream end of a surge model</a>: why the tank isolates the town.</li>
    <li><a href="transient-analysis-scada.html">Surge and SCADA</a>: checking the daily model against the historian.</li>
    <li><a href="surge-vessel.html">Surge vessel sizing</a>: the vessel&rsquo;s mass oscillation.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Rossman, L.A. et al. <em>EPANET 2.2 User Manual</em>. US EPA, 2020.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeAnalysis #ExtendedPeriod #DailyOperation #PumpTrip #SurgeVessel #WaterHammer #SurgeSpace #EPANET #WaterSupply</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const XH={...AX,type:'linear',min:0,max:48,ticks:{...AX.ticks,stepSize:6,callback:(v)=>String(v%24).padStart(2,'0')+':00'},title:{display:true,text:'Time of day (two days)',font:TTL}};
new Chart(document.getElementById('epsChart'),{type:'line',
  data:{datasets:[
    {label:'Tank level, m',data:D.eps.map(r=>({x:r[0],y:r[1]})),borderColor:'#0f766e',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {label:'Flow up the rising main, L/s',data:D.eps.map(r=>({x:r[0],y:r[2]})),borderColor:'#c2410c',borderWidth:1.5,pointRadius:0,stepped:true,yAxisID:'y1'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:XH,y:{...AX,min:0,max:6,title:{display:true,text:'Tank level, m',font:TTL}},y1:{...AX,position:'right',min:0,max:120,grid:{drawOnChartArea:false},title:{display:true,text:'Flow, L/s',font:TTL}}},
    plugins:{legend:LEG}}});
const pts=(k)=>D.trip.map(r=>({x:r[0],y:r[k]}));
new Chart(document.getElementById('tripChart'),{type:'line',
  data:{datasets:[
    {label:'Pumps, highest',data:pts(1),borderColor:'#c2410c',borderWidth:2,pointRadius:0,spanGaps:false},
    {label:'High point, lowest',data:pts(2),borderColor:'#0f766e',borderWidth:2,pointRadius:0,spanGaps:false}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:XH,y:{...AX,min:0,max:80,title:{display:true,text:'Pressure head, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{title:(i)=>'Trip at '+String(Math.floor(i[0].parsed.x)%24).padStart(2,'0')+':'+String(Math.round((i[0].parsed.x%1)*60)).padStart(2,'0'),label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m`}}}}});
"""

ck = lambda k, f: CK['%s N240' % k][f]
def row(lab, r, rn, k=None):
    b = lambda v, c: f1(v) + (' (%s)' % f1(c) if c is not None else '')
    return '    <tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (lab, f1(r['q_lps']), b(r['psd_max'], ck(k, 'psd_max') if k else None), b(r['hp_min'], ck(k, 'hp_min') if k else None), f1(rn['rm_max']))
h0 = SW[2][0]; h_end = 23.0
ROWS = '\n'.join([
    row('One pump starts, tank at 2.0&nbsp;m', CV['one pump, tank 2.0 m'], CN['one pump, tank 2.0 m'], 'one pump, tank 2.0 m'),
    row('One pump about to stop, tank at 5.5&nbsp;m', CV['one pump, tank 5.5 m'], CN['one pump, tank 5.5 m'], 'one pump, tank 5.5 m'),
    row('Two pumps, tank at 4.5&nbsp;m', CV['two pumps, tank 4.5 m'], CN['two pumps, tank 4.5 m'], 'two pumps, tank 4.5 m'),
    row('Two pumps, tank at 1.2&nbsp;m', CV['two pumps, tank 1.2 m'], CN['two pumps, tank 1.2 m'], 'two pumps, tank 1.2 m'),
    row('Two pumps, tank at 0.5&nbsp;m', CV['two pumps, tank 0.5 m'], CN['two pumps, tank 0.5 m']),
])
H = D['hourly']
hpmin = min(r['hp_min'] for r in V if r['on'] == 1)
REPL = {
    '__ROWS__': ROWS, '__HPMIN__': f1(hpmin), '__HPEND__': f1(at(V, 22)['hp_min']),
    '__PMAXEND__': f1(max(r['psd_max'] for r in V if r['on'] == 1)), '__PMAXSTART__': f1(CV['one pump, tank 2.0 m']['psd_max']),
    '__VMIN__': f1(min(r['hp_min'] for r in V)), '__VMAX__': f1(max(r['rm_max'] for r in V)),
    '__PU2OFF__': '%.0f' % (SW[0][0] * 60), '__S1__': clk(SW[1][0]), '__S2__': clk(SW[2][0]), '__S3__': clk(SW[3][0]), '__S4__': clk(SW[4][0]), '__S5__': clk(SW[5][0]),
    '__HRS__': '31.3', '__QSTART__': f1(CV['one pump, tank 2.0 m']['q_lps']), '__QEND__': f1(CV['one pump, tank 5.5 m']['q_lps']),
    '__E1__': clk(EK['log'][1][1]), '__E2__': clk(EK['log'][2][1]), '__E3__': clk(EK['log'][3][1]), '__E4__': clk(EK['log'][4][1]),
    '__EQ1__': f1(EK['q1_2']), '__EQ2__': f1(EK['q1_55']),
    '__T3NIGHT__': f1(max(r['p_t3'] for r in H)), '__T3DAY__': f1(min(r['p_t3'] for r in H)),
    '__TPK__': '%.0f' % (CV['one pump, tank 2.0 m']['t_psd_max'] - 1), '__P40__': '60.6',
    '__Q2__': '%.0f&ndash;%.0f' % (CV['two pumps, tank 4.5 m']['q_lps'], CV['two pumps, tank 0.5 m']['q_lps']),
    '__HP2__': f1(CV['two pumps, tank 0.5 m']['hp_min']), '__P2__': '%.1f&ndash;%.1f' % (CV['two pumps, tank 0.5 m']['psd_max'], CV['two pumps, tank 4.5 m']['psd_max']),
    '__NV1__': '%.0f&ndash;%.0f' % (min(one_nv), max(one_nv)), '__NV2__': '%.0f&ndash;%.0f' % (min(r['rm_max'] for r in D['nv'] if r['on'] == 2), max(r['rm_max'] for r in D['nv'] if r['on'] == 2)),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
trip = []
for r in D['v']:
    if r['case']: continue
    trip.append([r['h'], r['psd_max'] if r['on'] else None, r['hp_min'] if r['on'] else None])
DATA = dict(eps=[[r['h'], r['level'], r['q_lps']] for r in H], trip=trip)
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='daily-operation-governing-hour', cat='surge', mins=9,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='The Governing Hour: From the Daily Operation Model to the Surge Run',
    reg_title='The Governing Hour: From the Daily Operation Model to the Surge Run',
    reg_tag='Surge Analysis · Daily Operation · Pump Trip',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Daily Operation &middot; Pump Trip',
    desc='A 48 h extended-period run of a small town supply, then a pump trip from every quarter hour. The start of pumping governs the lowest pressure, the end of pumping the highest, two pumps the design case, and a 40 s run misses the vessel swing. SurgeSpace, checked independently.',
    og_desc='A pump trip from every quarter hour of a 48 h daily-operation run: the start of pumping gives the lowest pressure, a nearly full tank the highest, and two pumps, which the normal day never runs, the design case.',
    ld_desc='Choosing the governing steady state for a surge run from an extended-period simulation: tank level, pump combinations, run duration and the vessel mass oscillation.',
    img_alt='An elevated water tank above a small town at dusk with a pumping station and rising main in the foreground',
    en_tag='Surge Analysis &middot; Daily Operation &middot; Pump Trip',
    en_title='The Governing Hour: From the Daily Operation Model to the Surge Run',
    en_excerpt='A pump trip from every quarter hour of a 48 h run: the start of pumping governs the lowest pressure, a nearly full tank the highest, and <strong>two pumps</strong>, which the normal day never runs, the design case.',
    en_search='governing hour extended period simulation EPS surge run pump trip tank level daily operation surge vessel mass oscillation run duration SurgeSpace EPANET',
    ar_title='الساعة الحاكمة: من نموذج التشغيل اليومي إلى تحليل الطرق المائي',
    ar_excerpt='توقف المضخات من كل ربع ساعة خلال تشغيل ٤٨ ساعة: بداية الضخ تحكم أدنى ضغط، والخزان الممتلئ يحكم أعلى ضغط، وتشغيل <strong>مضختين</strong> هو حالة التصميم.',
    ar_search='الطرق المائي التشغيل اليومي محاكاة ممتدة توقف المضخات خزان علوي وعاء الضغط',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
