# -*- coding: utf-8 -*-
# Rewrite of surge-analysis-risk.html (April 2026 post), December 2026.
# Data: SurgeSpace risk-data.js (specs/surgespace/data), the series checks in specs/surge_data/practice2.json (net_moc).
BODY = r"""
<p class="lead">Surge analysis is risk management before it is hydraulics: it decides the pipe class, the space at the pump station and the profile while those are still cheap to change. Four hand numbers and three runs on the series reference main are enough to show it. The hand numbers say on day one that the line will reach vapour. The runs say the unprotected peak, <strong>154&ndash;190&nbsp;m</strong> depending on the model, is above the 136&nbsp;m pipe class, and that a 20&nbsp;m&sup3; vessel brings the line to <strong>116.9&nbsp;m and +4.9&nbsp;m</strong>. All of it fits in a concept report, weeks before the pipe is ordered.</p>

<h2 id="four">1 &middot; Four numbers at concept stage</h2>
<p>For the reference main (12&nbsp;km of DN800 ductile iron laid level, 700&nbsp;L/s, 85.0&nbsp;m at the pump, a = 1,050&nbsp;m/s). Its roughness, 2.7&nbsp;mm, is high for ductile iron and closer to an aged main, so friction takes 40.2&nbsp;m between the pump and the reservoir at 44.8&nbsp;m. Less friction means a larger surge: at 1.6&nbsp;mm the protected peak in the <a href="surge-sensitivity-uncertainty.html">sensitivity runs</a> is 124.3&nbsp;m instead of 116.9&nbsp;m.</p>
<div class="tbl-wrap"><table>
  <caption>Concept-stage screening of the reference main</caption>
  <thead><tr><th>Number</th><th>Value</th><th>What it says</th></tr></thead>
  <tbody>
    <tr><td>Velocity v = Q / A</td><td>1.39&nbsp;m/s</td><td>Ordinary for a transmission main; the surge will not be small.</td></tr>
    <tr><td>Joukowsky head a&middot;v / g</td><td>149.1&nbsp;m</td><td>The head the pump end can lose at once. 85.0 &minus; 149.1 is far below vapour (&minus;10&nbsp;m): the column will separate.</td></tr>
    <tr><td>Wave return time 2L/a</td><td>22.9&nbsp;s</td><td>Any pump stop faster than this acts as sudden; pumps run down in a few seconds.</td></tr>
    <tr><td>Pipe class against steady head</td><td>136 against 85.0&nbsp;m</td><td>51&nbsp;m of margin for the upsurge, against a Joukowsky head of 149&nbsp;m.</td></tr>
  </tbody>
</table></div>
<p>That is enough to put surge on the risk register as likely and serious, and to keep space for a vessel in the station layout. The <a href="water-hammer-joukowsky-calculator.html">Joukowsky</a> and <a href="pipeline-critical-time-calculator.html">critical time</a> calculators give the same numbers [1][2].</p>

<h2 id="runs">2 &middot; Three runs</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">From screening to a protected design</div>
    <div class="fsub">Highest and lowest pressure head along the main for each case (SurgeSpace). Bars span lowest to highest; the lighter part of the unprotected bar is the spread of the collapse peak between models.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="rChart"></canvas></div>
</div>
<div class="tbl-wrap"><table>
  <caption>The reference main, by case (pipe class 136&nbsp;m; minimum pressure criterion 3&nbsp;m)</caption>
  <thead><tr><th>Case</th><th>Highest (m)</th><th>Lowest (m)</th><th>Vapour cavity</th></tr></thead>
  <tbody id="rTbl"></tbody>
</table></div>
<ul class="clean">
  <li><strong>The station stops at once</strong> (the design case: the discharge valve and pump stop together). The line separates at the pump and the cavity, 6,368&nbsp;L, collapses. Collapse peaks depend on the cavity model: SurgeSpace gives 153.9&ndash;163.0&nbsp;m over its default and two variants (quasi-steady friction; ten times the free gas), and the series network code with quasi-steady friction and a discrete vapour cavity gives 189.9&nbsp;m. Every value is above the class [3][4].</li>
  <li><strong>A real pump trip</strong>, the pump running down on its inertia, keeps the peak at the steady 85.0&nbsp;m but still pulls a 3&nbsp;L cavity at 8.3&nbsp;km. Inertia alone does not protect this main.</li>
  <li><strong>With the series vessel</strong> (20&nbsp;m&sup3;, 3.5&nbsp;m&sup3; of air) the line stays between +4.9 and 116.9&nbsp;m (series code 4.3 and 119.1&nbsp;m). Run with only 2&nbsp;m&sup3; of air, the low point falls to &minus;2.0&nbsp;m: the vessel&rsquo;s charge is itself a risk to manage in operation.</li>
</ul>

<h2 id="register">3 &middot; The risk register entry</h2>
<div class="tbl-wrap"><table>
  <caption>Surge risks of the reference main, with the evidence for each</caption>
  <thead><tr><th>Risk</th><th>Evidence</th><th>Treatment</th><th>Owner and stage</th></tr></thead>
  <tbody>
    <tr><td>Upsurge above the pipe class after a power failure</td><td>Unprotected stop: 154&ndash;190&nbsp;m against 136&nbsp;m</td><td>Vessel at the pump; class kept at 136&nbsp;m</td><td>Designer, concept</td></tr>
    <tr><td>Vapour and cavity collapse on the line</td><td>6,368&nbsp;L cavity unprotected; 3&nbsp;L with a real trip</td><td>Vessel sized for &ge; 3&nbsp;m everywhere; air valves only as a second line</td><td>Designer, concept</td></tr>
    <tr><td>Space and structure for the vessel</td><td>20&nbsp;m&sup3; vessel</td><td>Plot and foundation reserved in the station layout</td><td>Designer, concept</td></tr>
    <tr><td>Loss of vessel air in operation</td><td>2&nbsp;m&sup3; of air gives &minus;2.0&nbsp;m</td><td>Level alarm band and compressor interlock in SCADA</td><td>Operator, commissioning</td></tr>
    <tr><td>Model error</td><td>Collapse peak spread of 36&nbsp;m between models</td><td>Range quoted; wave speed and pump inertia checked; field test at commissioning</td><td>Reviewer, detailed design</td></tr>
  </tbody>
</table></div>
<p>The pattern is the one of any project risk: identify early, quantify with the cheapest method that is good enough, treat, and keep the evidence. What surge adds is that the expensive treatments (a heavier pipe class, a different route, a larger station) are only available at the start [5][6].</p>

<h2 id="when">4 &middot; What to run, and when</h2>
<ol>
  <li><strong>Concept:</strong> the four numbers and the three runs above, on a single-line model from the long section. Reserve the space.</li>
  <li><strong>Preliminary design:</strong> the full scenario set (power failure, single pump trip, starts, valve closures), sizing of protection, and the pipe class against the envelope (see <a href="surge-scenarios-pump-stations.html">surge scenarios</a> and <a href="surge-envelope-pipe-pressure-limits.html">pressure limits</a>).</li>
  <li><strong>Detailed design:</strong> vendor data (pump inertia, check valve characteristic, vessel), sensitivity and the report (see <a href="surge-study-report-review-checklist.html">the surge study report</a>).</li>
  <li><strong>Commissioning and operation:</strong> a field pump-trip test, and the alarm limits in SCADA (see <a href="transient-analysis-scada.html">surge and SCADA</a>).</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="surge-sensitivity-uncertainty.html">Sensitivity and uncertainty</a>: bounding the result.</li>
    <li><a href="surge-vessel.html">Sizing the surge vessel</a>: the reference main and its vessel.</li>
    <li><a href="choosing-surge-protection.html">Choosing surge protection</a>: the alternatives to a vessel.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the whole reading order, with a SurgeSpace exercise in each module.</li>
  </ul>
</div>
"""

CHARTS = r"""
const C=[{n:'Station stops at once, unprotected',lo:-10.1,hi:153.9,hi2:189.9,cav:'6,368 L',maxt:'153.9–163.0 (series code 189.9)'},
         {n:'Real pump trip, unprotected',lo:-10.1,hi:85.0,cav:'3 L at 8.3 km',maxt:'85.0'},
         {n:'Station stop, series vessel (3.5 m³ air)',lo:4.9,hi:116.9,cav:'none',maxt:'116.9'},
         {n:'Station stop, vessel with 2 m³ air',lo:-2.0,hi:124.5,cav:'none',maxt:'124.5'}];
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const sg=v=>(v<0?'−':'')+Math.abs(v).toFixed(1);
document.getElementById('rTbl').innerHTML=C.map(c=>`<tr><td>${c.n}</td><td${c.hi>136?' style="color:#b91c1c;font-weight:600"':''}>${c.maxt}</td><td${c.lo<3?' style="color:#b91c1c;font-weight:600"':''}>${sg(c.lo)}</td><td>${c.cav}</td></tr>`).join('');
const lines={id:'lines',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{x}}=ch;ctx.save();
  [[136,'#b91c1c','Class 136 m',a.top+12],[3,'#1d4ed8','3 m criterion',a.bottom-6],[-10.1,'#64748b','Vapour',a.top+12]].forEach(([v,c,l,yy])=>{const px=x.getPixelForValue(v);ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(px,a.top);ctx.lineTo(px,a.bottom);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,px+4,yy);});ctx.restore();}};
new Chart(document.getElementById('rChart'),{type:'bar',plugins:[lines],
  data:{labels:C.map(c=>c.n),datasets:[
    {label:'Range of pressure head',data:C.map(c=>[c.lo,c.hi]),backgroundColor:C.map(c=>c.hi>136||c.lo<3?'rgba(194,65,12,0.55)':'rgba(15,118,110,0.55)'),borderWidth:0,barPercentage:0.6},
    {label:'Spread of the collapse peak between models',data:C.map(c=>c.hi2?[c.hi,c.hi2]:null),backgroundColor:'rgba(194,65,12,0.22)',borderColor:'#c2410c',borderWidth:1,barPercentage:0.6}]},
  options:{indexAxis:'y',responsive:true,maintainAspectRatio:false,animation:false,
    scales:{x:{...AX,min:-20,max:200,title:{display:true,text:'Pressure head, m',font:TTL}},y:{...AX,stacked:true,ticks:{font:{family:FF,size:11.5}}}},
    plugins:{legend:{labels:{font:{family:FF,size:11.5}}},tooltip:{callbacks:{label:(i)=>i.raw?`${sg(i.raw[0])} to ${sg(i.raw[1])} m`:''}}}}});
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Joukowsky, N. &ldquo;Water hammer.&rdquo; Translated by O. Simin, <em>Proceedings AWWA</em>, 24, 1904.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
  <li>Bergant, A., Simpson, A.R. &amp; Tijsseling, A.S. &ldquo;Water hammer with column separation: a historical review.&rdquo; <em>Journal of Fluids and Structures</em>, 22(2), 2006.</li>
  <li>Abokhatwa, M. <em>Surge protection design series</em>, abokhatwa.com, 2026: the reference main, its vessel and the series network code.</li>
  <li>ISO 31000:2018. <em>Risk management: Guidelines</em>.</li>
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeAnalysis #RiskManagement #RiskRegister #WaterHammer #Joukowsky #ColumnSeparation #SurgeVessel #PipeClass #ConceptDesign #SurgeSpace #TransmissionMain</div>
"""

SPEC = dict(
    slug='surge-analysis-risk', cat='surge', mins=8, rewrite=True,
    date_iso='2026-04-01', date_mod='2026-12-11', date_human='Updated December 2026', date_ar='ديسمبر 2026',
    title='Surge Risk at Concept Stage: Four Numbers, Three Runs and the Decisions They Fix',
    reg_title='Surge Risk at Concept Stage: Four Numbers, Three Runs and the Decisions They Fix',
    reg_tag='Surge Analysis · Risk Management',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Risk Management &middot; Concept Design',
    desc='Surge analysis as risk management: four hand numbers and three SurgeSpace runs on a 12 km main show at concept stage that the line separates, that the unprotected peak exceeds the pipe class, and what a vessel does, with a risk register entry built from the evidence.',
    og_desc='Four hand numbers say on day one that the line reaches vapour; three runs put the unprotected peak at 154-190 m against a 136 m class, and a 20 m3 vessel brings the line to 116.9 m and +4.9 m. The surge risk register entry, with its evidence.',
    ld_desc='Surge risk at concept stage: screening numbers, first runs, and a risk register with evidence for a water transmission main.',
    img_alt='Engineers reviewing a pipeline long section and a risk register at the concept stage of a water transmission project',
    en_tag='Surge Analysis &middot; Risk Management',
    en_title='Surge Risk at Concept Stage: Four Numbers, Three Runs and the Decisions They Fix',
    en_excerpt='Four hand numbers say on day one that the line reaches vapour; three runs put the unprotected peak at <strong>154&ndash;190 m</strong> against a 136 m class, and a 20 m&sup3; vessel brings it to <strong>116.9 m</strong>. The risk register entry, with its evidence.',
    en_search='surge analysis risk management risk register concept stage Joukowsky screening 2L/a pipe class column separation surge vessel early surge study evidence',
    ar_title='مخاطر الطرق المائي في مرحلة الفكرة: أربعة أرقام وثلاثة تحليلات والقرارات التي تحددها',
    ar_excerpt='تقول أربعة أرقام يدوية من اليوم الأول إن الخط سيصل إلى التبخر، وتضع ثلاثة تحليلات ذروة الخط دون حماية عند <strong>١٥٤–١٩٠ م</strong> مقابل فئة ١٣٦ م، ويحدها خزان طرق سعته ٢٠ م³ عند <strong>١١٦٫٩ م</strong>. بند سجل المخاطر مع أدلته.',
    ar_search='تحليل الطرق المائي إدارة المخاطر سجل المخاطر مرحلة الفكرة معادلة جوكوفسكي فئة الأنبوب انفصال العمود المائي خزان الطرق',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
