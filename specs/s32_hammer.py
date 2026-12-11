# -*- coding: utf-8 -*-
# The same pump trip in SurgeSpace and in HAMMER: the model as data, the settings side by side, SurgeSpace's results and
# the band that modelling choices put on them. No HAMMER numbers are given (none run for this article). December 2026.
# Data: SurgeSpace built-in 'rising' example (specs/surgespace/data/hammer-data.js -> hammer.json).
# Check: specs/surge_data/hammer_check.py (own MOC with vessel, isothermal air valve, DVCM, DW friction).
import json, os
_H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(_H, 'surgespace', 'data', 'hammer.json')))
C = json.load(open(os.path.join(_H, 'surge_data', 'hammer_check.json')))
R = D['rows']; B = R['Base: vessel 30 m3, 400 s']
f1 = lambda x: ('%.1f' % x).replace('-', '&minus;'); f0 = lambda x: '%.0f' % x
tm = lambda r: float(r['min_at'].split(' t')[1])
SENS = [('Base: vessel 30 m3, 400 s', 'Base case, 400&nbsp;s run'), ('Run of 60 s (the example default)', 'Run of 60&nbsp;s'), ('Run of 200 s', 'Run of 200&nbsp;s'), ('Run of 600 s', 'Run of 600&nbsp;s'),
        ('Quasi-steady friction', 'Quasi-steady friction (unsteady off)'), ('Four-quadrant pump data (generic)', 'Four-quadrant pump data'),
        ('Gas law exponent 1', 'Gas law exponent 1.0'), ('Gas law exponent 1.4', 'Gas law exponent 1.4'), ('Vessel losses equal both ways (k 1.0 / 1.0)', 'Vessel losses 1.0 both ways'),
        ('Wave speed adjustment up to 5 %', 'Wave speed adjustment up to 5&nbsp;%'), ('Coarse grid (about 400 reaches)', 'Coarse grid (about 400 reaches)'), ('Inertia halved', 'Pump inertia halved')]
def srow(k, l):
    r = R[k]; return '    <tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (l, f1(r['psd_min']), f1(r['hp_min']), f1(r['line_min']), f0(tm(r)))
SROWS = '\n'.join(srow(k, l) for k, l in SENS)
mins = [R[k]['line_min'] for k, _ in SENS if k not in ('Run of 60 s (the example default)', 'Run of 200 s')] + [C['N100']['line_min'], C['N200']['line_min'], R['Check twin: pumps stop at once, quasi-steady friction']['line_min']]
TW = R['Check twin: pumps stop at once, quasi-steady friction']; T = D['twin']; c1, c2 = C['N100'], C['N200']
KROWS = '\n'.join([
    '    <tr><td>Vessel gas, largest (m&sup3;)</td><td>%.1f at %.0f&nbsp;s</td><td>%.1f / %.1f at %.0f&nbsp;s</td></tr>' % (T['gas_max'], T['gas_t'], c1['gas_max'], c2['gas_max'], c2['gas_max_t']),
    '    <tr><td>Air at the high point, largest (m&sup3;)</td><td>%.1f at %.0f&nbsp;s</td><td>%.1f / %.1f at %.0f&nbsp;s</td></tr>' % (T['air_max'], T['air_t'], c1['air_max'], c2['air_max'], c2['air_max_t']),
    '    <tr><td>Last air vented (s)</td><td>%.0f</td><td>%.0f / %.0f</td></tr>' % (T['gone'], c1['air_gone_t'], c2['air_gone_t']),
    '    <tr><td>Pump discharge, lowest (m)</td><td>%s</td><td>%s / %s</td></tr>' % (f1(T['psd_min']), f1(c1['psd_min']), f1(c2['psd_min'])),
    '    <tr><td>High point, lowest (m)</td><td>%s</td><td>%s / %s</td></tr>' % (f1(TW['hp_min']), f1(c1['hp_min']), f1(c2['hp_min'])),
    '    <tr><td>Line, lowest after the air has gone (m)</td><td>%s at %.0f&nbsp;s</td><td>%s / %s at %.0f&nbsp;s</td></tr>' % (f1(TW['line_min']), tm(TW), f1(c1['line_min']), f1(c2['line_min']), c2['line_min_t'])])

BODY = r"""
<p class="lead">Readers who use HAMMER ask how SurgeSpace compares. Rather than set one program&rsquo;s numbers against the other&rsquo;s, this article gives the study in a form both can run: the model as data, the settings side by side, SurgeSpace&rsquo;s results, and how far each modelling choice moves them. On this main the vessel results hardly move: the gas reaches __GAS__&nbsp;m&sup3; and the pump discharge does not fall below __PSDMIN__&nbsp;m in any variant. The lowest pressure in the line comes six minutes after the trip, when the air valve at the high point has vented the last of the __AIR__&nbsp;m&sup3; of air it let in: __LMIN__&nbsp;m, between __RLO__ and __RHI__&nbsp;m across the choices and the independent check. A run of 60 or 200&nbsp;s reports __L60__&nbsp;m.</p>

<h2 id="model">1 &middot; The model</h2>
<p>The main is SurgeSpace&rsquo;s built-in rising main (<strong>File &rarr; Examples &rarr; Rising main</strong>). To build it in HAMMER, enter:</p>
<div class="tbl-wrap"><table>
  <caption>The rising main as data</caption>
  <thead><tr><th>Element</th><th>Data</th></tr></thead>
  <tbody>
    <tr><td>Sump</td><td>reservoir, water level 100.0&nbsp;m; suction pipe 15&nbsp;m DN700</td></tr>
    <tr><td>Pumps</td><td>two in parallel, each: 98&nbsp;m at 0, 74&nbsp;m at 250&nbsp;L/s, 52&nbsp;m at 375&nbsp;L/s; 1,480&nbsp;rpm; efficiency 84&nbsp;%; inertia (pump and motor) 8.9&nbsp;kg&middot;m&sup2;; non-return valve on each</td></tr>
    <tr><td>Main</td><td>DN600 (600&nbsp;mm bore) ductile iron, a = 1,100&nbsp;m/s, roughness 0.1&nbsp;mm (Darcy&ndash;Weisbach), class 160&nbsp;m, 5.0&nbsp;km</td></tr>
    <tr><td>Profile (chainage: pipe level)</td><td>0: 96; 500: 104; 900: 116; 1,200: 121; 1,900: 136; <strong>2,600: 146 (high point)</strong>; 3,200: 140; 3,800: 138; 4,400: 143; 5,000: 147&nbsp;m</td></tr>
    <tr><td>Tank</td><td>reservoir, water level 150.0&nbsp;m</td></tr>
    <tr><td>Vessel at the pump discharge</td><td>30&nbsp;m&sup3;, 15&nbsp;m&sup3; of gas at the running pressure, gas law exponent 1.2, connection 400&nbsp;mm, loss coefficient 0.5 out of the vessel and 2.5 into it</td></tr>
    <tr><td>Air valve at the high point</td><td>double-acting, 100&nbsp;mm inflow, 25&nbsp;mm outflow, discharge coefficient 0.6</td></tr>
    <tr><td>Event</td><td>both pumps lose power at t = 1&nbsp;s</td></tr>
  </tbody>
</table></div>
<p>The steady flow is __Q__&nbsp;L/s, not the 500&nbsp;L/s of the example&rsquo;s description, with __PSD0__&nbsp;m at the pump discharge and 14.3&nbsp;m at the high point. Match these first: every transient comparison starts from the steady state.</p>

<h2 id="terms">2 &middot; The settings side by side</h2>
<p>Field names in HAMMER differ a little between versions; read the right-hand column as a description of the field.</p>
<div class="tbl-wrap"><table>
  <caption>Where each input lives</caption>
  <thead><tr><th>Input</th><th>SurgeSpace</th><th>HAMMER</th></tr></thead>
  <tbody>
    <tr><td>Power failure</td><td>Operation <em>pump trip</em> on both pumps</td><td>Pump transient type <em>Shut Down After Time Delay</em>, with the delay</td></tr>
    <tr><td>Run-down</td><td>Pump <em>inertia</em> (estimated from the duty if left blank)</td><td>Pump definition, Transient tab: <em>Inertia</em> (with its calculator) and <em>Speed</em></td></tr>
    <tr><td>Reverse quadrants</td><td><em>Four-quadrant behaviour</em>: off, generic or a Suter table</td><td><em>Specific Speed</em>, which picks the four-quadrant curve set</td></tr>
    <tr><td>Wave speed</td><td>On each pipe, or from material, bore and wall</td><td><em>Wave Speed Calculator</em> (Tools), applied to the pipes</td></tr>
    <tr><td>Time step</td><td>Automatic; wave speeds adjusted by at most 0.5&nbsp;%</td><td><em>Transient Time Step Options</em>, with the Max, Mean and RMS adjustment report</td></tr>
    <tr><td>Run length</td><td>Run settings, <em>duration</em></td><td><em>Transient Calculation Options</em>, run duration in time</td></tr>
    <tr><td>Friction</td><td>Unsteady friction on by default</td><td>Friction method in the transient calculation options; check which is set</td></tr>
    <tr><td>Vessel</td><td>Volume, gas volume, exponent, connection, losses in and out</td><td><em>Hydropneumatic Tank</em>: tank volume, initial gas volume, gas law exponent, connection losses (ratio of losses)</td></tr>
    <tr><td>Air valve</td><td>Inflow and outflow sizes, type; <em>treat as junction</em> to switch it off</td><td><em>Air Valve</em> element; <em>Treat Air Valve as Junction During Transient</em></td></tr>
    <tr><td>Starting state from an extended run</td><td><strong>Surge run from&hellip;</strong> a chosen hour</td><td>Transient initialisation time from the EPS</td></tr>
    <tr><td>Run</td><td>Run</td><td>Compute Initial Conditions, Validate, Compute</td></tr>
    <tr><td>Results</td><td>Envelope, graphs, animation</td><td><em>Transient Results Viewer</em> and <em>Profiles</em></td></tr>
  </tbody>
</table></div>

<h2 id="results">3 &middot; SurgeSpace&rsquo;s results</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Pressure at the pump discharge and at the high point</div>
    <div class="fsub">SurgeSpace, both pumps trip at t = 1&nbsp;s, vessel and air valve in place, 400&nbsp;s.</div>
  </div>
  <div class="chart-box" style="height:300px;"><canvas id="pChart"></canvas></div>
</div>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Gas in the vessel and air at the high point</div>
    <div class="fsub">SurgeSpace. The air valve lets air in while the vessel is still feeding the line, and vents it slowly through its 25&nbsp;mm outflow.</div>
  </div>
  <div class="chart-box" style="height:280px;"><canvas id="vChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The vessel</strong> gas grows from 15 to __GAS__&nbsp;m&sup3; at __GT__&nbsp;s; the pump discharge stays above __PSDMIN__&nbsp;m, and nothing in the line rises above the running pressure.</li>
  <li><strong>The high point still drops to atmospheric</strong> and the air valve lets in __AIR__&nbsp;m&sup3; of air by __AT__&nbsp;s. The vessel holds the line near the pumps; 2.6&nbsp;km away, the column beyond the summit runs on towards the tank.</li>
  <li><strong>The air leaves through the 25&nbsp;mm outflow</strong> over four minutes. The last of it goes at __GONE__&nbsp;s, the valve closes with a surge of __SLAM__&nbsp;m, and the columns meeting at the summit pull the pressure just beyond it to __LMIN__&nbsp;m at __LT__&nbsp;s. That is the lowest pressure of the whole event.</li>
  <li><strong>Without the vessel</strong> the column separates at CH&nbsp;1,900 within 5&nbsp;s and the pump discharge reaches __NVMAX__&nbsp;m on the return.</li>
</ul>

<h2 id="band">4 &middot; How far the modelling choices move the answer</h2>
<p>Times are run times; the pumps trip at t = 1&nbsp;s. These are the settings that most often differ between two models of the same main, changed one at a time in SurgeSpace (400&nbsp;s runs unless stated):</p>
<div class="tbl-wrap"><table>
  <caption>Lowest pressure head (m) for each modelling choice (SurgeSpace)</caption>
  <thead><tr><th>Choice</th><th>Pump discharge</th><th>High point</th><th>Line</th><th>Time of the line minimum (s)</th></tr></thead>
  <tbody>
__SROWS__
  </tbody>
</table></div>
<ul class="clean">
  <li><strong>The run length decides the answer.</strong> Any run shorter than about __GONE__&nbsp;s misses the event that governs the lowest pressure. 400 and 600&nbsp;s agree.</li>
  <li><strong>The gas law exponent</strong> moves the pump discharge minimum by about 2&nbsp;m each way and the late minimum by about 1&nbsp;m.</li>
  <li><strong>Friction</strong> moves the late minimum by 1.6&nbsp;m: the air valve closure is a column collision, and as with every cavity collapse its peak depends on the friction model. Quote it as a range.</li>
  <li><strong>Four-quadrant data, vessel losses, wave speed adjustment, grid and inertia</strong> move nothing by more than 0.2&nbsp;m here. On a main without a vessel the inertia and the four-quadrant data matter far more; see <a href="pump-trip-data-inertia-specific-speed.html">the pump data article</a>.</li>
</ul>
<p>So a HAMMER model of this main that agrees with SurgeSpace on the steady state should give a vessel gas peak within a few per cent of __GAS__&nbsp;m&sup3;, a high point at about atmospheric, and, run long enough, a late minimum somewhere between __RLO__ and __RHI__&nbsp;m. A larger difference points to an input, not to the programs.</p>

<h2 id="check">5 &middot; The independent check</h2>
<p>A separate method-of-characteristics code written for this article: the vessel and the isothermal air valve (Wylie and Streeter&rsquo;s orifice mass-flow equations) as its own boundary conditions, discrete vapour cavities elsewhere, Darcy&ndash;Weisbach friction. The pumps stop at once and friction is quasi-steady, so it is compared with a SurgeSpace run set up the same way:</p>
<div class="tbl-wrap"><table>
  <caption>SurgeSpace against the check (pumps stopping at once, quasi-steady friction, 400&nbsp;s; check on two grids)</caption>
  <thead><tr><th>Result</th><th>SurgeSpace</th><th>Check</th></tr></thead>
  <tbody>
__KROWS__
  </tbody>
</table></div>
<p>Everything up to the venting agrees within 2&nbsp;%. The late minimum differs by 1&ndash;2&nbsp;m between the codes and between the two grids of the check, which is why it is quoted as a range.</p>

<h2 id="list">6 &middot; When the two programs disagree</h2>
<ol>
  <li>Steady state first: flow, the head at the pumps and at the high point.</li>
  <li>The vessel&rsquo;s initial gas: a volume at the running pressure, or a pre-charge pressure, and whether that pressure is gauge or absolute.</li>
  <li>The air valve sizes, both of them, and whether the valve is switched off as a junction.</li>
  <li>The run length: past the last air venting and past the vessel&rsquo;s return swing.</li>
  <li>The friction model and the gas law exponent: they bound the result; neither is a bug.</li>
  <li>Then compare the envelope, not one number, and quote collapse-governed minima as ranges.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="hammer-transient-simulation-workflow.html">Computing a transient simulation in HAMMER</a>: the HAMMER workflow step by step.</li>
    <li><a href="surge-model-time-step-convergence.html">Is your HAMMER run right?</a> Time step, wave speed adjustment and run length.</li>
    <li><a href="air-valves-pipeline-safety.html">Air valves</a>: what the valve at the summit is doing.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Bentley Systems. <em>OpenFlows HAMMER CONNECT Edition Help</em> (transient calculation options, hydropneumatic tank, air valve).</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993 (air valve boundary condition).</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeAnalysis #WaterHammer #HAMMER #OpenFlowsHAMMER #SurgeSpace #PumpTrip #SurgeVessel #AirValves #ModelVerification #RisingMain</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const XY=(k)=>D.t.map((t,i)=>({x:t,y:D[k][i]}));
const O=(ymin,ymax,yl,u)=>({responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
  scales:{x:{...AX,type:'linear',min:0,max:400,title:{display:true,text:'Time, s',font:TTL}},y:{...AX,min:ymin,max:ymax,title:{display:true,text:yl,font:TTL}}},
  plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} ${u} at ${i.parsed.x.toFixed(0)} s`}}}});
new Chart(document.getElementById('pChart'),{type:'line',
  data:{datasets:[{label:'Pump discharge',data:XY('psd'),borderColor:'#c2410c',borderWidth:2,pointRadius:0},
    {label:'High point (CH 2,600)',data:XY('hp'),borderColor:'#0f766e',borderWidth:2,pointRadius:0}]},
  options:O(-5,80,'Pressure head, m','m')});
new Chart(document.getElementById('vChart'),{type:'line',
  data:{datasets:[{label:'Gas in the vessel',data:XY('gas'),borderColor:'#7c3aed',borderWidth:2,pointRadius:0},
    {label:'Air at the high point',data:XY('air'),borderColor:'#0369a1',borderWidth:2,pointRadius:0}]},
  options:O(0,30,'Volume, m³','m³')});
"""

REPL = {'__SROWS__': SROWS, '__KROWS__': KROWS, '__GAS__': f1(D['base']['gas_max']), '__GT__': f0(D['base']['gas_t']), '__AIR__': f0(D['base']['air_max']), '__AT__': f0(D['base']['air_t']),
        '__GONE__': f0(D['base']['gone']), '__SLAM__': f0(D['slams'][0]['surge_m']), '__LMIN__': f1(B['line_min']), '__LT__': f0(tm(B)),
        '__RLO__': f1(max(mins)), '__RHI__': f1(min(mins)), '__L60__': f1(R['Run of 60 s (the example default)']['line_min']),
        '__PSDMIN__': f0(min(R[k]['psd_min'] for k, _ in SENS)), '__Q__': '531.8', '__PSD0__': '75.5', '__NVMAX__': f0(R['No vessel (air valve only)']['psd_max'])}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
DATA = {k: D[k] for k in ('t', 'psd', 'hp', 'air', 'gas')}
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='surgespace-vs-hammer-pump-trip', cat='surge', mins=10,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='The Same Pump Trip in SurgeSpace and in HAMMER: Settings, Terms and What Should Match',
    reg_title='The Same Pump Trip in SurgeSpace and in HAMMER: Settings, Terms and What Should Match',
    reg_tag='Surge Analysis · SurgeSpace · HAMMER',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; SurgeSpace &middot; HAMMER',
    desc='A pump trip on a 5 km rising main with a vessel and an air valve, set out so it can be run in SurgeSpace and in HAMMER: the model as data, the settings side by side, and how far each modelling choice moves the result. The lowest pressure comes six minutes after the trip.',
    og_desc='The same pump trip in SurgeSpace and HAMMER: model data, settings side by side, and the band of modelling choices. The vessel results hardly move; the lowest pressure comes six minutes later, when the air valve vents its last air.',
    ld_desc='Comparing a pump trip surge study between SurgeSpace and Bentley HAMMER: model data, equivalent settings, sensitivity to modelling choices and an independent check.',
    img_alt='Two laptop screens side by side showing the same pipeline surge envelope in two analysis programs',
    en_tag='Surge Analysis &middot; SurgeSpace &middot; HAMMER',
    en_title='The Same Pump Trip in SurgeSpace and in HAMMER: Settings, Terms and What Should Match',
    en_excerpt='The vessel results hardly move between modelling choices. The lowest pressure comes <strong>six minutes</strong> after the trip, when the air valve vents its last air: a 200 s run in either program misses it.',
    en_search='SurgeSpace HAMMER comparison pump trip settings terms hydropneumatic tank air valve run duration friction gas law exponent specific speed inertia time step OpenFlows',
    ar_title='توقف المضخة نفسه في SurgeSpace وفي HAMMER: الإعدادات والمصطلحات وما يجب أن يتطابق',
    ar_excerpt='نتائج خزان التهدئة لا تتغير تقريبًا، وأدنى ضغط يأتي بعد <strong>ست دقائق</strong> عندما يطرد صمام الهواء آخر هواء دخل.',
    ar_search='SurgeSpace HAMMER مقارنة توقف المضخة خزان التهدئة صمام الهواء مدة التشغيل',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
