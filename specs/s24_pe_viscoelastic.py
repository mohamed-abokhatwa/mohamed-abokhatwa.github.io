# -*- coding: utf-8 -*-
# Viscoelastic damping in PE pipe: elastic and viscoelastic surge runs on a PE100 gravity main. December 2026.
# Data: SurgeSpace engine (specs/surgespace/data/pe-data.js -> pe.json) and the clean-room viscoelastic MOC
# (specs/surge_data/pe_check.py -> pe_check.json).
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'pe.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'pe_check.json')))
R = {r['case']: r for r in _S['rows']}
CAP = _S['caps']
K, RHO, DE = 2.19e9, 1000.0, 441.2 / 29.4
AW = lambda E: math.sqrt(K / RHO / (1 + K * DE / (E * 1e9)))
V0 = _S['steady']['v']; Q0 = _S['steady']['q_lps']
HV0 = _C['elastic a 300']['hv0']
JOU = 300 * V0 / 9.81

BODY = r"""
<p class="lead">Polyethylene pipe creeps: under a pressure step its wall keeps stretching for seconds after the elastic response, and that delayed strain soaks up energy from every pressure wave. On the 2&nbsp;km PE100 main of this article a 1&nbsp;s valve closure reaches <strong>__E1__&nbsp;m</strong> in an elastic model and <strong>__V1__&nbsp;m</strong> with the creep included, and two minutes later the viscoelastic swing is <strong>half</strong> the elastic one. The elastic model is conservative for the first peak and pessimistic about everything after it.</p>

<h2 id="pipe">1 &middot; The pipe and its wave speed</h2>
<p>The main is 2&nbsp;km of PE100 OD&nbsp;500 SDR17 (bore 441.2&nbsp;mm, wall 29.4&nbsp;mm, PN10, so a class of about 100&nbsp;m) from a reservoir at 60&nbsp;m to a valve that discharges into a tank at 50&nbsp;m. It carries __Q0__&nbsp;L/s at __V0__&nbsp;m/s, and the head at the valve is __HV0__&nbsp;m.</p>
<p>The wave speed of a thin-walled pipe is a = &radic;((K/&rho;)/(1 + K&middot;D/(E&middot;e))), with K = 2.19&nbsp;GPa for water and D/e = __DE__ here. For PE the modulus E is the difficulty: it depends on how long the load lasts.</p>
<div class="tbl-wrap"><table>
  <caption>PE100 modulus and wave speed on this pipe</caption>
  <thead><tr><th>Modulus</th><th>E (GPa)</th><th>Wave speed (m/s)</th><th>Joukowsky a&middot;v/g (m)</th></tr></thead>
  <tbody>
    <tr><td>Instantaneous (dynamic), the front of a surge wave</td><td>1.4</td><td>__A14__</td><td>__J14__</td></tr>
    <tr><td>Short-term, as in most catalogues</td><td>1.1</td><td>__A11__</td><td>__J11__</td></tr>
    <tr><td>After seconds of creep</td><td>0.8</td><td>__A08__</td><td>__J08__</td></tr>
  </tbody>
</table></div>
<p>The surge front travels at the instantaneous wave speed, about 300&nbsp;m/s here; the creep then acts behind it. A viscoelastic model takes the instantaneous wave speed and adds the creep as a set of Kelvin-Voigt elements, each a creep compliance J<sub>k</sub> with a retardation time &tau;<sub>k</sub> [1][2]. The values used here are J = 0.05, 0.10 and 0.15&nbsp;GPa<sup>&minus;1</sup> at &tau; = 0.05, 0.5 and 5&nbsp;s: of the order of those fitted to laboratory tests on PE pipe, and to be replaced by fitted values on a real job.</p>

<h2 id="runs">2 &middot; Elastic and viscoelastic runs</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Head at the valve after a 1&nbsp;s closure</div>
    <div class="fsub">SurgeSpace, sampled every second. Dashed: the clean-room viscoelastic code, every half second.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="hChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>Head at the valve (SurgeSpace; clean-room code in brackets). The SurgeSpace troughs, second peaks and swings are read from samples one second apart.</caption>
  <thead><tr><th>Model</th><th>First peak (m)</th><th>First trough (m)</th><th>Second peak (m)</th><th>Swing, last 20&nbsp;s (m)</th></tr></thead>
  <tbody>
__ROWS__
  </tbody>
</table></div>
<ul class="clean">
  <li><strong>The first peak:</strong> __E1__&nbsp;m elastic (a little over the PN10 class, as the Joukowsky head of __J14__&nbsp;m on __HV0__&nbsp;m suggests, plus some line packing) and __V1__&nbsp;m viscoelastic. The creep acts during the 13&nbsp;s round trip and takes the top off the first wave.</li>
  <li><strong>After it</strong> the two models part. Each elastic cycle loses only what friction takes; each viscoelastic cycle loses a large share to the creep. Two minutes after the closure the swing is __VE__&nbsp;m against __EE__&nbsp;m.</li>
  <li><strong>The two codes</strong> agree within 0.5&nbsp;m on every row but the doubled creep, where the first peaks differ by 1.1&nbsp;m.</li>
  <li><strong>Unsteady friction</strong> on the elastic model changes the swing by about 1&nbsp;m: in PE pipe the wall, not the fluid, does the damping.</li>
  <li><strong>The slow elements carry the damping.</strong> With only the 0.05&nbsp;s element the first peak is __F1__&nbsp;m and the swing at two minutes __FE__&nbsp;m, close to elastic; doubling all three compliances gives __D1__&nbsp;m and __DE2__&nbsp;m.</li>
</ul>

<h2 id="shortcut">3 &middot; The low wave speed shortcut</h2>
<p>A common shortcut is to run an elastic model with a lower wave speed, from the short-term or a creep modulus. On this main a = 228&nbsp;m/s gives a first peak of __L1__&nbsp;m, close to the viscoelastic __V1__&nbsp;m, and a period a third longer. It still swings at __LE__&nbsp;m after two minutes, against __VE__&nbsp;m. It also understates the first peak whenever the closure is fast against the creep times, because the front of a real wave travels at the instantaneous speed. Use the instantaneous wave speed in an elastic model for the peak, and a viscoelastic model when the decay matters: repeated pump starts and trips, resonance, a trace from a field test.</p>

<h2 id="rating">4 &middot; Pressure class and fatigue</h2>
<ol>
  <li><strong>Surge allowance.</strong> AWWA C906 and the AWWA M55 manual let PE pipe of a given pressure class take recurring surges up to 1.5 times the class and occasional surges up to twice it [3][4]. The __E1__&nbsp;m elastic peak on this PN10 main is inside the occasional allowance.</li>
  <li><strong>Fatigue.</strong> Recurring surges count by cycles; the viscoelastic model gives far fewer large cycles per event than the elastic one, and that is where the creep matters for the design.</li>
  <li><strong>PVC</strong> is stiffer (E about 3&nbsp;GPa, wave speeds of about 350&ndash;460&nbsp;m/s for common pressure classes) and creeps less, so its damping lies between ductile iron and PE. Its fatigue rules are stricter, so the cycle count matters more.</li>
  <li><strong>Temperature</strong> lowers the modulus of both. A warm main has a lower wave speed and more creep than the same main in winter.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="wave-speed-surge-analysis.html">Wave speed in surge analysis</a>: the wave speed of every pipe material.</li>
    <li><a href="valve-closure-gravity-main.html">Valve closure on a gravity main</a>: the same event on a ductile iron main.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Covas, D., Stoianov, I., Mano, J.F., Ramos, H., Graham, N. &amp; Maksimovi&cacute;, &Ccaron;. &ldquo;The dynamic effect of pipe-wall viscoelasticity in hydraulic transients. Part II: model development, calibration and verification.&rdquo; <em>Journal of Hydraulic Research</em>, 43(1), 2005.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
  <li>AWWA C906. <em>Polyethylene (PE) Pressure Pipe and Fittings, 4 In. (100 mm) Through 65 In. (1,650 mm), for Waterworks</em>. American Water Works Association.</li>
  <li>AWWA M55. <em>PE Pipe: Design and Installation</em>. American Water Works Association.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#HDPE #PE100 #PVC #Viscoelastic #WaterHammer #WaveSpeed #SurgeAnalysis #SurgeSpace #PipeCreep</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const XY=(c)=>c.t.map((x,i)=>({x,y:c.vu[i]}));
new Chart(document.getElementById('hChart'),{type:'line',plugins:[hl([[100,'#b91c1c','PN10, 100 m']])],
  data:{datasets:[
    {label:'Elastic, a = 300 m/s',data:XY(D.el),borderColor:'#94a3b8',borderWidth:1.6,pointRadius:0},
    {label:'Elastic, a = 228 m/s',data:XY(D.low),borderColor:'#7c3aed',borderWidth:1.3,pointRadius:0},
    {label:'Viscoelastic, a = 300 m/s',data:XY(D.ve),borderColor:'#0f766e',borderWidth:2.2,pointRadius:0},
    {label:'Viscoelastic, clean-room',data:D.chk.map(r=>({x:r[0],y:r[1]})),borderColor:'#0f766e',borderDash:[5,4],borderWidth:1.2,pointRadius:0}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:120,title:{display:true,text:'Time, s',font:TTL}},y:{...AX,min:10,max:110,title:{display:true,text:'Head at the valve, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at ${i.parsed.x.toFixed(1)} s`}}}}});
"""

r1 = lambda x: '%.1f' % x
names = [('elastic a 300', 'Elastic, a = 300&nbsp;m/s'), ('elastic a 266', 'Elastic, a = 266&nbsp;m/s'), ('elastic a 228', 'Elastic, a = 228&nbsp;m/s'),
         ('elastic a 300 unsteady friction', 'Elastic, a = 300&nbsp;m/s, unsteady friction'), ('viscoelastic a 300', 'Viscoelastic, a = 300&nbsp;m/s'),
         ('viscoelastic a 300 unsteady friction', 'Viscoelastic, unsteady friction'), ('viscoelastic a 300 fast only', 'Viscoelastic, 0.05&nbsp;s element only'),
         ('viscoelastic a 300 creep x2', 'Viscoelastic, creep doubled')]
rows = []
for k, lab in names:
    s = R[k]; c = _C.get(k)
    f = (lambda key: '%s (%s)' % (r1(s[key]), r1(c[key])) if c else r1(s[key]))
    pk = '%s (%s)' % (r1(s['max_m']), r1(c['valve_1'])) if c else r1(s['max_m'])
    rows.append('    <tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (lab, pk, f('valve_min1'), f('valve_2'), f('swing_end')))
REPL = {
    '__ROWS__': '\n'.join(rows),
    '__E1__': r1(R['elastic a 300']['max_m']), '__V1__': r1(R['viscoelastic a 300']['max_m']), '__L1__': r1(R['elastic a 228']['max_m']),
    '__F1__': r1(R['viscoelastic a 300 fast only']['max_m']), '__D1__': r1(R['viscoelastic a 300 creep x2']['max_m']),
    '__EE__': r1(R['elastic a 300']['swing_end']), '__VE__': r1(R['viscoelastic a 300']['swing_end']), '__LE__': r1(R['elastic a 228']['swing_end']),
    '__FE__': r1(R['viscoelastic a 300 fast only']['swing_end']), '__DE2__': r1(R['viscoelastic a 300 creep x2']['swing_end']),
    '__Q0__': '%.0f' % Q0, '__V0__': '%.2f' % V0, '__HV0__': r1(HV0), '__DE__': '%.1f' % DE,
    '__A14__': '%.0f' % AW(1.4), '__A11__': '%.0f' % AW(1.1), '__A08__': '%.0f' % AW(0.8),
    '__J14__': '%.0f' % (AW(1.4) * V0 / 9.81), '__J11__': '%.0f' % (AW(1.1) * V0 / 9.81), '__J08__': '%.0f' % (AW(0.8) * V0 / 9.81),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
DATA = dict(el=CAP['elastic a 300'], ve=CAP['viscoelastic a 300'], low=CAP['elastic a 228'], chk=_C['viscoelastic a 300']['hist'])
for k in ('el', 've', 'low'): DATA[k] = dict(t=DATA[k]['t'], vu=DATA[k]['vu'])
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='hdpe-pvc-viscoelastic-surge', cat='surge', mins=9,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Surge in HDPE and PVC Pipe: Wave Speed, Creep and Why the Swing Dies Away',
    reg_title='Surge in HDPE and PVC Pipe: Wave Speed, Creep and Why the Swing Dies Away',
    reg_tag='Surge Analysis · HDPE · Viscoelastic Pipe',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; HDPE and PVC &middot; Viscoelastic Damping',
    desc='Elastic and viscoelastic surge runs on a 2 km PE100 SDR17 main: the creep lowers the first peak from 100.7 to 94.0 m and halves the swing after two minutes. Wave speed of PE, the low wave speed shortcut, surge allowance and fatigue. SurgeSpace checked with a clean-room code.',
    og_desc='On a 2 km PE100 main a 1 s valve closure reaches 100.7 m in an elastic model and 94.0 m with pipe-wall creep; two minutes later the viscoelastic swing is half the elastic one. Wave speed, the low wave speed shortcut, surge allowance.',
    ld_desc='Water hammer in HDPE and PVC pipe: wave speed from the instantaneous modulus, Kelvin-Voigt creep, viscoelastic damping, unsteady friction, surge allowance and fatigue.',
    img_alt='A large black HDPE pipeline being butt-fused in a trench beside a row of blue PVC pipes',
    en_tag='Surge Analysis &middot; HDPE &middot; Viscoelastic Pipe',
    en_title='Surge in HDPE and PVC Pipe: Wave Speed, Creep and Why the Swing Dies Away',
    en_excerpt='On a 2 km PE100 main a 1 s closure reaches <strong>100.7 m</strong> elastic and <strong>94.0 m</strong> with pipe-wall creep; two minutes later the viscoelastic swing is half the elastic one.',
    en_search='HDPE PVC PE100 viscoelastic pipe water hammer creep Kelvin-Voigt wave speed damping surge allowance AWWA C906 M55 fatigue',
    ar_title='الطرق المائي في أنابيب البولي إيثيلين والبي في سي: سرعة الموجة والزحف وتخامد التذبذب',
    ar_excerpt='في خط بولي إيثيلين PE100 بطول ٢ كم يصل إغلاق صمام خلال ثانية إلى <strong>١٠٠٫٧ م</strong> في النموذج المرن و<strong>٩٤٫٠ م</strong> مع زحف جدار الأنبوب.',
    ar_search='أنابيب البولي إيثيلين البي في سي الطرق المائي اللزوجة المرنة سرعة الموجة الزحف',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
