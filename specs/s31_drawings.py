# -*- coding: utf-8 -*-
# From drawings to a surge model: SurgeSpace's document intake on my own generic document pack, and the reading errors
# that matter. December 2026. Data: specs/surgespace/data/drawings.ts -> drawings.json (intake run headless).
# Check: specs/surge_data/drawings_check.py (clean-room DVCM MOC of the true line with the vessels).
import json, os
_H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(_H, 'surgespace', 'data', 'drawings.json')))
C = json.load(open(os.path.join(_H, 'surge_data', 'drawings_check.json')))
K = {c['label']: c for c in D['cases']}
f0 = lambda x: '%.0f' % x; f1 = lambda x: ('%.1f' % x).replace('-', '&minus;')
A = K['As read']; SP = K['Long section read at 1,000 m intervals only']; TK = K['Tank bottom 72.5 m read as the water level']
PU = K['Pump curve in m3/h read as L/s']; IN = K['Inertia not on the data sheet (Thorley estimate)']; PE = K['Material read as PE100']
HP = K['High point level misread, 64.0 read as 54.0']; DN = K['Nominal DN500 used as the bore']

BODY = r"""
<p class="lead">A surge model is only as good as the levels, sizes and curves read into it. SurgeSpace builds a rising main from its documents (a long-section table, a pump data sheet and the design notes) and checks the model against them: flow, steady pressures, class, pump curve, velocity. On a 6.2&nbsp;km main those checks caught one reading error out of seven. The dangerous one passed every check: a long section read at 1,000&nbsp;m intervals gave a vessel __SPV__&nbsp;m&sup3; where the line needs __AV__&nbsp;m&sup3;. And before any reading error, the run length the build sets (__WD__&nbsp;s) sizes a vessel of __V0__&nbsp;m&sup3; that still lets the column separate.</p>

<h2 id="pack">1 &middot; The documents</h2>
<p>The main is a generic one of my own: a 6.2&nbsp;km DN500 ductile iron rising main (bore 504&nbsp;mm, PN16) from a sump at 12&nbsp;m to a tank with its top water level at 78&nbsp;m, two duty pumps of 150&nbsp;L/s. The document pack has three parts:</p>
<ul class="clean">
  <li><strong>The long-section table</strong>: station, ground level and pipe invert at 26 points, about every 250&nbsp;m and at every change of grade. The summit is at STA&nbsp;3+800, that is 3&nbsp;km plus 800&nbsp;m along the main from the pump station (invert 64.0&nbsp;m).</li>
  <li><strong>The pump data sheet</strong>: six points of the head curve per pump, from 112&nbsp;m at shut-off to 70&nbsp;m at 200&nbsp;L/s; 1,480&nbsp;rpm; pump and motor inertia 11&nbsp;kg&middot;m&sup2;.</li>
  <li><strong>The design notes</strong> on the drawings: design flow 300&nbsp;L/s, pipe data, the water levels and two air valves (STA&nbsp;1+500 and STA&nbsp;3+800).</li>
</ul>
<p>SurgeSpace reads spreadsheets with station/level or flow/head columns directly, without AI (<strong>AI &rarr; Model from documents</strong>, or <strong>Build from drawings</strong> on the start page); drawings and scanned sheets go to an AI model, and every value is listed with its source and a confidence before anything is built. The model here came out with 25 pipes, a wave speed of 1,128&nbsp;m/s for the cement-lined DI, the fitted pump curve (87.6&nbsp;m at 150&nbsp;L/s against 88&nbsp;m stated), and the two air valves where the drawings show them.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">The long section, as tabulated and as read at 1,000&nbsp;m intervals</div>
    <div class="fsub">Pipe invert. Reading only the drawing&rsquo;s grid lines straightens the line through STA&nbsp;3+000 to 5+000.</div>
  </div>
  <div class="chart-box" style="height:300px;"><canvas id="profChart"></canvas></div>
</div>

<h2 id="checks">2 &middot; What the built-in checks look at</h2>
<p>After the build SurgeSpace compares the model with the documents:</p>
<div class="tbl-wrap"><table>
  <caption>The model as read, against the documents (SurgeSpace)</caption>
  <thead><tr><th>Check</th><th>Result</th></tr></thead>
  <tbody>
__VROWS__
  </tbody>
</table></div>
<p>Every one of these is a steady-state check. They catch an error that moves the flow or the steady pressures. They cannot catch an error that only changes the transient: a level, a wave speed, the run length.</p>

<h2 id="runlength">3 &middot; The run length comes first</h2>
<p>The build sets the run to 8L/a, __WD__&nbsp;s here: eight wave periods, enough for the unprotected trip. With a vessel the line swings at the much slower vessel&ndash;column period, and the lowest pressure arrives later. <strong>Size the air vessel</strong> on the __WD__&nbsp;s run gives __V0__&nbsp;m&sup3;; run that vessel for 200&nbsp;s and the column separates at __T0__&nbsp;s. Sized on a 200&nbsp;s run, the vessel is __AV__&nbsp;m&sup3; (__AG__&nbsp;m&sup3; of gas) and the lowest pressure is __AMIN__&nbsp;m. Lengthen the run before sizing anything: at least two or three vessel periods.</p>

<h2 id="errors">4 &middot; Seven reading errors</h2>
<p>Each error below was put into the documents, the model rebuilt and checked, the vessel sized on a 200&nbsp;s run, and that vessel then tested on the true line.</p>
<div class="tbl-wrap"><table>
  <caption>Reading errors, the checks and the vessel (SurgeSpace; vessel at the pumps, 200&nbsp;s runs)</caption>
  <thead><tr><th>Error</th><th>Caught by the checks?</th><th>Vessel sized (m&sup3;)</th><th>That vessel on the true line</th></tr></thead>
  <tbody>
__EROWS__
  </tbody>
</table></div>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Lowest pressure along the true line with three vessels</div>
    <div class="fsub">SurgeSpace, two-pump trip, 200&nbsp;s. At &minus;10.1&nbsp;m the water boils and the column separates; the air valves at STA&nbsp;1+500 and 3+800 hold their nodes near atmospheric.</div>
  </div>
  <div class="chart-box" style="height:330px;"><canvas id="minChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The sparse long section is the dangerous error.</strong> It passes every check, because the steady state hardly depends on the shape of the line between the grid points. The vessel it sizes is __SPV__&nbsp;m&sup3;, and on the true line the pressure falls to vapour along most of the main beyond STA&nbsp;1+000, with cavities of up to __SPCAV__&nbsp;L. Read the long-section table, or every change of grade on the drawing, never the grid.</li>
  <li><strong>The tank level decides the vessel by a factor of __TKF__.</strong> Reading the tank bottom (72.5&nbsp;m) as the water level lowers the whole grade line; the checks see only a 7&nbsp;% change in flow and pass it, and the vessel needed is __TKV__&nbsp;m&sup3;. Taken as an error it is a costly one; taken as the low-level case it is a case the study must run anyway, so the documents must give both the top and the bottom water level.</li>
  <li><strong>A pump curve in m&sup3;/h read as L/s</strong> is the one error the checks catch: the model passes __PUQ__&nbsp;L/s against 300&nbsp;L/s.</li>
  <li><strong>The wrong material</strong> (PE100 for ductile iron) changes the wave speed from 1,128 to __PEA__&nbsp;m/s. The checks pass; the vessel comes out __PEV__&nbsp;m&sup3; and leaves a small cavity at the summit of the true line.</li>
  <li><strong>Three errors did not matter here</strong>: the nominal DN500 for the 504&nbsp;mm bore, the Thorley estimate of the inertia (__INI__&nbsp;kg&middot;m&sup2; against 11, because the vessel carries the line long after the pumps have stopped either way), and the summit level misread as 54.0&nbsp;m (the point 150&nbsp;m before it, at 62.8&nbsp;m, governs the vessel just as well). The last is luck: a misread summit on a sharper profile would not be covered by its neighbour.</li>
</ul>

<h2 id="check">5 &middot; The independent check</h2>
<p>A separate method-of-characteristics code with the discrete vapour cavity model, written for these articles, run on the true long section with the three vessels and without air valves, against SurgeSpace with the air valves removed:</p>
<div class="tbl-wrap"><table>
  <caption>Lowest and highest pressure head on the true line (m), two-pump trip, 200&nbsp;s</caption>
  <thead><tr><th>Vessel</th><th>Lowest, SurgeSpace</th><th>Lowest, check (two grids)</th><th>Highest, SurgeSpace</th><th>Highest, check</th></tr></thead>
  <tbody>
__KROWS__
  </tbody>
</table></div>
<p>Both say the same about each vessel: __AV__&nbsp;m&sup3; protects the line, 9 and 5.5&nbsp;m&sup3; do not.</p>

<h2 id="list">6 &middot; Checking a model built from documents</h2>
<ol>
  <li>Every value has a source. Keep the list SurgeSpace makes (green from a document, blue entered, orange assumed) with the report.</li>
  <li>The long section has every high point and every change of grade, from the table, not from the grid.</li>
  <li>The water levels: top, bottom and normal operating level, each with its own case.</li>
  <li>Units on every curve: L/s, m&sup3;/h or US gpm; m, bar or ft.</li>
  <li>Bore, material and lining give the wave speed; check it against the formula, not only against the material name.</li>
  <li>The run length: several vessel periods once a vessel is in the model.</li>
  <li>Then the steady checks: flow, pressures, class, pump duty point.</li>
</ol>

<p><button type="button" id="csvBtn" class="btn-ghost">Download the long section and pump curve (CSV)</button></p>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="surge-vessel.html">Surge vessel sizing</a>: the reference main and its vessel.</li>
    <li><a href="surge-model-time-step-convergence.html">Time step and convergence</a>: the other model setting that moves the answer.</li>
    <li><a href="column-separation-cavity-collapse.html">Column separation and cavity collapse</a>.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>AWWA M51. <em>Air Valves: Air Release, Air/Vacuum and Combination</em>, 2nd ed. American Water Works Association, 2016.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeAnalysis #WaterHammer #LongSection #SurgeVessel #ModelBuilding #QualityAssurance #RisingMain #SurgeSpace #PipelineDesign</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const O=(ymin,ymax,yl)=>({responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
  scales:{x:{...AX,type:'linear',min:0,max:6200,title:{display:true,text:'Station, m',font:TTL}},y:{...AX,min:ymin,max:ymax,title:{display:true,text:yl,font:TTL}}},
  plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at CH ${i.parsed.x.toFixed(0)}`}}}});
new Chart(document.getElementById('profChart'),{type:'line',
  data:{datasets:[{label:'Long-section table (26 points)',data:D.LS.map(r=>({x:r[0],y:r[2]})),borderColor:'#0f766e',backgroundColor:'#0f766e',borderWidth:2,pointRadius:2.5},
    {label:'Read at 1,000 m intervals',data:D.LS.filter(r=>r[0]%1000===0||r[0]===6200).map(r=>({x:r[0],y:r[2]})),borderColor:'#c2410c',backgroundColor:'#c2410c',borderWidth:2,borderDash:[6,4],pointRadius:4},
    {label:'Ground',data:D.LS.map(r=>({x:r[0],y:r[1]})),borderColor:'#a8a29e',borderWidth:1,pointRadius:0}]},
  options:O(0,80,'Level, m')});
const P=(e)=>e.ch.map((c,i)=>({x:c,y:Math.max(e.lo[i]-e.z[i],-10.1)}));
new Chart(document.getElementById('minChart'),{type:'line',
  data:{datasets:[{label:'Vapour',data:[{x:0,y:-10.1},{x:6200,y:-10.1}],borderColor:'#94a3b8',borderWidth:1,borderDash:[4,3],pointRadius:0},
    {label:'__AV__ m³ (sized on 200 s, correct reading)',data:P(D.e115),borderColor:'#0f766e',borderWidth:2.2,pointRadius:0},
    {label:'9 m³ (from the 1,000 m reading)',data:P(D.e9),borderColor:'#c2410c',borderWidth:1.8,pointRadius:0},
    {label:'__V0__ m³ (sized on the __WD__ s run)',data:P(D.e55),borderColor:'#7c3aed',borderWidth:1.6,pointRadius:0}]},
  options:O(-12,40,'Lowest pressure head, m')});
document.getElementById('csvBtn').addEventListener('click',()=>{
  const rows=[['Station (m)','Ground level (m)','Invert level (m)'],...D.LS,[],['Flow per pump (L/s)','Head (m)'],...D.PC];
  const blob=new Blob([rows.map(r=>r.join(',')).join('\n')],{type:'text/csv'});const mk=URL.createObjectURL.bind(URL);Object.assign(document.createElement('a'),{href:mk(blob),download:'rising-main-long-section.csv'}).click();});
"""

def vrow(v): return '    <tr><td>%s</td><td>%s%s</td></tr>' % (v['what'], 'pass: ' if v['ok'] else 'flag: ', v['detail'].replace(' — ', '; ').replace('-', '&minus;') if v['detail'].startswith('the curve') else v['detail'].replace(' — ', '; '))
VROWS = '\n'.join(vrow(v) for v in D['verify']).replace('(+0 %)', '(0 %)').replace('(&minus;0 %)', '(0 %)')
def tv(c):
    o = c['onTrue']
    return ('protects it (lowest %s&nbsp;m)' % f1(o['min'])) if o['cav_l'] == 0 and o['min'] > -5 else ('<strong>vapour</strong>, largest cavity %s&nbsp;L' % f1(o['cav_l']))
ROWS = [('As read', A, 'nothing to catch'), ('Long section read at 1,000&nbsp;m intervals', SP, 'no'), ('Tank bottom (72.5&nbsp;m) read as the water level (78&nbsp;m)', TK, 'no (flow +7&nbsp;%)'),
        ('Pump curve in m&sup3;/h read as L/s', PU, '<strong>yes</strong>: flow +40&nbsp;%'), ('Material read as PE100', PE, 'no'),
        ('Nominal DN500 used as the 504&nbsp;mm bore', DN, 'no'), ('Inertia not on the data sheet (Thorley estimate)', IN, 'no'), ('Summit invert 64.0 read as 54.0', HP, 'no')]
EROWS = '\n'.join('    <tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (l, k, f1(c['vessel']['volume']), tv(c)) for l, k, c in [(r[0], r[2], r[1]) for r in ROWS])
NA = D['noAV']
def krow(V, key):
    a, b = C['V%.1f N124' % V], C['V%.1f N248' % V]; s = NA[key]
    lo = lambda x: 'vapour' if x <= -9.79 else f1(x)
    return '    <tr><td>%s&nbsp;m&sup3;</td><td>%s</td><td>%s / %s</td><td>%s</td><td>%s / %s</td></tr>' % (
        f1(V), lo(s['min']), lo(a['summary']['line_min_pressure_head_m']), lo(b['summary']['line_min_pressure_head_m']), f1(s['max']),
        f1(a['summary']['line_max_pressure_head_m']), f1(b['summary']['line_max_pressure_head_m']))
KROWS = '\n'.join([krow(11.5, '11.5'), krow(9.0, '9'), krow(5.5, '5.5')])
REPL = {'__VROWS__': VROWS, '__EROWS__': EROWS, '__KROWS__': KROWS, '__SPV__': f0(SP['vessel']['volume']), '__AV__': f1(A['vessel']['volume']), '__AG__': '%.2f' % A['vessel']['gas'],
        '__WD__': f0(A['wizDur']), '__V0__': f1(A['vessel0']['volume']), '__T0__': f0(A['own0']['tMin']), '__AMIN__': f1(A['own']['min']),
        '__SPAT__': '{:,}'.format(SP['onTrue']['minAt']), '__SPCAV__': f0(SP['onTrue']['cav_l']), '__TKF__': '%.1f' % (TK['vessel']['volume'] / A['vessel']['volume']), '__TKV__': f0(TK['vessel']['volume']),
        '__PUQ__': f0(PU['q']), '__PEA__': f0(PE['a']), '__PEV__': f0(PE['vessel']['volume']), '__INI__': f1(IN['inertia'])}
for k, v in REPL.items(): BODY = BODY.replace(k, v); CHARTS = CHARTS.replace(k, v)
DATA = dict(LS=D['LS'], PC=D['PC'], e115=A['own']['env'], e9=SP['envTrue'], e55=A['own0env'])
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='drawings-to-surge-model', cat='surge', mins=10,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='From Drawings to a Surge Model: Reading the Long Section and Checking Every Value',
    reg_title='From Drawings to a Surge Model: Reading the Long Section and Checking Every Value',
    reg_tag='Surge Analysis · Modelling · Quality',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Modelling &middot; Quality',
    desc='A 6.2 km rising main built in SurgeSpace from its long-section table, pump data sheet and design notes, then seven reading errors: only one is caught by the steady checks, and a long section read at 1,000 m intervals sizes a vessel 22 % too small. Plus the run length trap.',
    og_desc='Built from documents, checked against them: the steady checks caught one reading error in seven. A long section read at the grid lines sized a vessel 22 % too small, and an 8L/a run length sized one half the size needed.',
    ld_desc='Building a pipeline surge model from drawings and spreadsheets in SurgeSpace, the built-in checks, and the effect of common reading errors on the surge vessel.',
    img_alt='Pipeline profile and pump station drawings on a desk beside a laptop showing a network model',
    en_tag='Surge Analysis &middot; Modelling &middot; Quality',
    en_title='From Drawings to a Surge Model: Reading the Long Section and Checking Every Value',
    en_excerpt='The steady checks caught one reading error in seven. A long section read at 1,000 m intervals sized a vessel of <strong>9 m³</strong> where the line needs <strong>11.5 m³</strong>.',
    en_search='surge model from drawings long section reading errors pump curve units tank level wave speed surge vessel sizing run length SurgeSpace model from documents checks',
    ar_title='من المخططات إلى نموذج الطرق المائي: قراءة المقطع الطولي والتحقق من كل قيمة',
    ar_excerpt='الفحوص المستقرة كشفت خطأ قراءة واحدًا من سبعة، والمقطع الطولي المقروء كل ١٠٠٠ م أعطى خزانًا <strong>٩ م³</strong> بدل <strong>١١٫٥ م³</strong>.',
    ar_search='نموذج الطرق المائي المخططات المقطع الطولي أخطاء القراءة خزان التهدئة',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
