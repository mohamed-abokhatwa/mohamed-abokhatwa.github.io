# -*- coding: utf-8 -*-
# Rewrite of transient-analysis-scada.html (April 2026 post), December 2026.
# Data: specs/surgespace/data/scada.json (SurgeSpace scada-data.js, extract.py scada); independent check: net_moc vessel runs.
BODY = r"""
<p class="lead">SCADA was built for steady operation, and a surge study was built for the design review. Joined up, they do two useful things: SCADA records the events the model predicts, and the model tells SCADA which live number warns of the next bad one. On the series reference main the pump trip peaks at <strong>116.1&nbsp;m</strong>. A one-second poll records 116.1&nbsp;m; a one-minute historian average records <strong>62.0&nbsp;m</strong> and shows no event at all. And the live number that matters most is the air in the surge vessel: with half its 3.5&nbsp;m&sup3; gone, the same trip takes the line from +5.1&nbsp;m to <strong>&minus;3.5&nbsp;m</strong>.</p>

<h2 id="timescales">1 &middot; Two timescales</h2>
<p>A pump trip on a long main is slow. The reference main (12&nbsp;km of DN800, a = 1,050&nbsp;m/s) has a wave period 4L/a of 45.7&nbsp;s, and with its vessel the head at the pump rises and falls over tens of seconds. A logger that samples once a second follows it. Local events are fast: a check valve slam or a cavity collapse lasts about the time a wave takes to reach the nearest reflection and come back, 0.1&nbsp;s for a 50&nbsp;m header at 1,000&nbsp;m/s. No SCADA poll sees those; a dedicated transient logger at 100 samples a second or more, triggered by the pump trip, does [1][2].</p>

<h2 id="sampling">2 &middot; What the historian records of a pump trip</h2>
<p>The reference main with its 20&nbsp;m&sup3; vessel (3.5&nbsp;m&sup3; of air) and a real power failure: the pump runs down on its inertia. SurgeSpace&rsquo;s trace at 10 samples a second is sampled as a SCADA system would sample it. Polls depend on when the first sample falls, so each poll interval was tried at ten starting offsets; the table gives the range.</p>

<div class="fig">
  <div class="fig-head">
    <div class="ftitle">One pump trip, six ways of recording it</div>
    <div class="fsub">Pressure head from SurgeSpace (10 samples a second) and what each recording method keeps of it.</div>
  </div>
  <div class="chart-box"><canvas id="sChart"></canvas></div>
  <div class="controls">
    <div class="ctrl"><label>Recording</label><select id="sMeth"></select></div>
    <div class="ctrl"><label>Where</label><select id="sNode"><option value="pump">At the pump (vessel)</option><option value="mid">Mid-line, 6 km</option></select></div>
  </div>
  <div class="readout">
    <div class="cell"><div class="k">Recorded highest</div><div class="v" id="rMax">&ndash;</div></div>
    <div class="cell"><div class="k">Recorded lowest</div><div class="v" id="rMin">&ndash;</div></div>
    <div class="cell"><div class="k">True highest / lowest</div><div class="v" id="rTrue">&ndash;</div></div>
    <div class="cell"><div class="k">Values stored (150 s)</div><div class="v" id="rN">&ndash;</div></div>
  </div>
</div>

<div class="tbl-wrap"><table>
  <caption>Recorded highest and lowest pressure head (m) of the same trip; true values 116.1 / 5.2 at the pump, 85.2 / 6.1 mid-line</caption>
  <thead><tr><th>Recording</th><th>Pump, highest</th><th>Pump, lowest</th><th>Mid-line, highest</th><th>Mid-line, lowest</th></tr></thead>
  <tbody id="mTbl"></tbody>
</table></div>
<p>One-second polls and one-second averages keep this event. Ten-second polls can miss 9&nbsp;m of the peak, depending on their phase. A one-minute average, the default of many historians, records 62.0&nbsp;m at the pump against a steady 85&nbsp;m: the trip looks like a drop in pressure, not a surge. Report-by-exception with a 0.5&nbsp;bar deadband stores 38 values and misses 3.4&nbsp;m of the peak and 4.4&nbsp;m of the low. The specification therefore has two lines: pressure at the pump station, the vessel and the high points logged at 1&nbsp;s or faster as raw values, not averages; and a transient logger at the pump header triggered by the pump trip for the fast events [3].</p>

<h2 id="air">3 &middot; The live number that matters: the air in the vessel</h2>
<p>A vessel loses air into solution and through leaks, and a compressor or a controller tops it up. The air at steady pressure is read from the vessel&rsquo;s water level, which SCADA already has. Run the same trip with different charges:</p>
<div class="tbl-wrap"><table>
  <caption>Pump trip with the vessel&rsquo;s air charge changed (SurgeSpace, real power failure; minimum pressure criterion 3&nbsp;m)</caption>
  <thead><tr><th>Air at steady pressure (m&sup3;)</th><th>Water in the vessel (m&sup3;)</th><th>Highest (m)</th><th>Lowest (m)</th><th>Largest air volume in the trip (m&sup3;)</th></tr></thead>
  <tbody id="aTbl"></tbody>
</table></div>
<p>The design charge, 3.5&nbsp;m&sup3;, holds the line at +5.1&nbsp;m. At 3.0&nbsp;m&sup3; the low point is 3.2&nbsp;m, on the criterion; at 2.5&nbsp;m&sup3; it is 0.8&nbsp;m, and with half the air gone the line goes sub-atmospheric at &minus;3.5&nbsp;m, 5.5&nbsp;km from the pump. Too much air is the other limit: at 4.5&nbsp;m&sup3; the air expands to 18.6&nbsp;m&sup3; in a vessel of 20&nbsp;m&sup3;, leaving 1.4&nbsp;m&sup3; of water before air would enter the main. So the model gives SCADA an alarm band on the vessel level: a low-air alarm at the level equivalent to 3.0&nbsp;m&sup3; here, a high-air alarm set so that the expanded air still leaves a water seal above the outlet, and an interlock that the compressor has restored the charge before the pumps restart.</p>
<p><strong>Checked by a second method.</strong> With the station stopping at once, SurgeSpace gives 116.9 / 4.9, 124.6 / 0.8 and 126.4 / &minus;3.5&nbsp;m for 3.5, 2.5 and 1.75&nbsp;m&sup3;; the series network code gives 119.1 / 4.3, 124.3 / &minus;0.7 and 131.9 / &minus;5.5&nbsp;m. Both show the same fall of the low point with lost air [4].</p>

<h2 id="loop">4 &middot; Closing the loop</h2>
<ol>
  <li><strong>From the model to SCADA:</strong> alarm limits that the surge study sets (vessel level band, low suction level, pump restart interlocks), each traceable to a run.</li>
  <li><strong>From SCADA to the logger:</strong> the pump-trip signal triggers high-rate recording at the header and the vessel, so every real trip becomes a test.</li>
  <li><strong>From the record back to the model:</strong> overlay the recorded trip on the model run, adjust wave speed and pump inertia where the evidence supports it, and keep the model as the asset&rsquo;s reference (see <a href="surge-model-field-validation.html">validating a surge model with a field test</a>).</li>
  <li><strong>Automatic valve actions belong in the surge model.</strong> A &ldquo;smart&rdquo; valve that closes or opens on a pressure signal is a control valve with a response time; model it as one (see <a href="control-valve-transients-hammer.html">FCVs and PRVs in a surge run</a>).</li>
</ol>

<h2 id="software">5 &middot; In SurgeSpace and in Bentley HAMMER</h2>
<p><strong>SurgeSpace.</strong> Its live data panel reads a historian export (CSV) or live tags (MQTT, or OPC UA and Modbus through the SurgeSpace data bridge), maps each tag to a model element, compares the data with the daily run, and can set source and tank levels, pump states and speeds from the latest values before a surge run [5].</p>
<p><strong>Bentley HAMMER.</strong> Use the same model for the alarm limits: run the vessel&rsquo;s air charge as a sensitivity case, and compare recorded pump trips with the transient results at the logger locations [6].</p>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="surge-model-field-validation.html">Field validation</a>: loggers, wave speed and calibration from a pump-trip test.</li>
    <li><a href="pre-charge-pressure.html">The pre-charge pressure of the surge vessel</a>: how the air charge changes the protection.</li>
    <li><a href="surge-sensitivity-uncertainty.html">Sensitivity and uncertainty</a>: bounding the result.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the whole reading order, with a SurgeSpace exercise in each module.</li>
  </ul>
</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEGF={family:FF,size:11.5};
const sg=v=>(v<0?'−':'')+Math.abs(v).toFixed(1);
const ORD=['logger','poll1','avg1','poll10','avg60','rbe'];
const rg=(a,b)=>a===b?a.toFixed(1):a.toFixed(1)+'–'+b.toFixed(1);
document.getElementById('mTbl').innerHTML=ORD.map(k=>{const m=D.methods[k];return `<tr><td>${m.label}</td><td>${rg(m.pump.max_lo,m.pump.max_hi)}</td><td>${rg(m.pump.min_lo,m.pump.min_hi)}</td><td>${rg(m.mid.max_lo,m.mid.max_hi)}</td><td>${rg(m.mid.min_lo,m.mid.min_hi)}</td></tr>`;}).join('');
document.getElementById('aTbl').innerHTML=D.air.slice().sort((a,b)=>parseFloat(b.case.split(' ')[2])-parseFloat(a.case.split(' ')[2])).map(r=>{const g=parseFloat(r.case.split(' ')[2]);return `<tr><td>${g.toFixed(2)}${g===3.5?' (design)':''}</td><td>${(20-g).toFixed(2)}</td><td>${r.max_m.toFixed(1)}</td><td${r.min_m<3?' style="color:#b91c1c;font-weight:600"':''}>${sg(r.min_m)}</td><td>${r.gas_max.toFixed(1)}</td></tr>`;}).join('');
const sM=document.getElementById('sMeth'),sN=document.getElementById('sNode');
sM.innerHTML=ORD.map(k=>`<option value="${k}"${k==='avg60'?' selected':''}>${D.methods[k].label}</option>`).join('');
const ch=new Chart(document.getElementById('sChart'),{type:'line',
  data:{datasets:[{label:'SurgeSpace, 10 samples/s',data:[],borderColor:'#94a3b8',borderWidth:1.4,pointRadius:0},
                  {label:'Recorded',data:[],borderColor:'#c2410c',borderWidth:2,pointRadius:2,stepped:false}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',min:0,max:150,...AX,title:{display:true,text:'Time, s (power fails at 1 s)',font:TTL}},y:{...AX,min:0,max:130,title:{display:true,text:'Pressure head, m',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}}}}});
function upd(){const m=D.methods[sM.value],n=sN.value,r=m[n],y=D.nodes[n];
  ch.data.datasets[0].data=D.t.map((t,k)=>({x:t,y:y[k]}));
  const step=sM.value==='rbe'||sM.value.startsWith('avg');
  ch.data.datasets[1].stepped=step?'before':false;ch.data.datasets[1].pointRadius=r.n>200?0:2.5;
  ch.data.datasets[1].data=r.t.map((t,k)=>({x:t,y:r.y[k]}));ch.update('none');
  document.getElementById('rMax').innerHTML=rg(r.max_lo,r.max_hi)+' <small>m</small>';
  document.getElementById('rMin').innerHTML=rg(r.min_lo,r.min_hi)+' <small>m</small>';
  document.getElementById('rTrue').innerHTML=Math.max(...y).toFixed(1)+' / '+Math.min(...y).toFixed(1)+' <small>m</small>';
  document.getElementById('rN').innerHTML=r.n.toLocaleString('en');}
sM.addEventListener('input',upd);sN.addEventListener('input',upd);upd();
window.addEventListener('load',function(){try{ch.resize();}catch(e){}});
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993: wave periods and local reflections.</li>
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005: transient monitoring.</li>
  <li>AWWA. <em>Manual M50: Water Resources Planning</em> and <em>Manual M2: Instrumentation and Control</em>. American Water Works Association.</li>
  <li>Abokhatwa, M. <em>Surge protection design series</em>, abokhatwa.com, 2026: the reference main, its vessel and the series network code.</li>
  <li>SurgeSpace manual: live data and SCADA, <a href="https://surgespace.engspace.app/">surgespace.engspace.app</a>.</li>
  <li>Bentley Systems. <em>OpenFlows HAMMER</em> documentation: transient scenarios and comparing results with field data.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SCADA #Historian #TransientLogger #SurgeVessel #AirCharge #Alarm #PumpTrip #SurgeAnalysis #WaterHammer #DigitalTwin #SurgeSpace #BentleyHAMMER #TransmissionMain</div>
"""

import json, os
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'surgespace', 'data', 'scada.json')))
CHARTS = CHARTS.replace('__DATA__', json.dumps(_D, separators=(',', ':')))

SPEC = dict(
    slug='transient-analysis-scada', cat='surge', mins=9, rewrite=True,
    date_iso='2026-04-01', date_mod='2026-12-11', date_human='Updated December 2026', date_ar='ديسمبر 2026',
    title='Surge and SCADA: What the Historian Records of a Pump Trip, and the Alarm That Matters',
    reg_title='Surge and SCADA: What the Historian Records of a Pump Trip, and the Alarm That Matters',
    reg_tag='Surge Analysis · SCADA · Live Data',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; SCADA &middot; Live Data',
    desc='Joining a surge study to SCADA: what a historian records of a pump trip at different sampling rates, why a one-minute average shows no event, and why the surge vessel air charge is the live number to alarm, with SurgeSpace runs and a second-code check.',
    og_desc='A pump trip peaking at 116.1 m: a 1 s poll records 116.1 m, a 1 min historian average 62.0 m. With half the vessel air gone the same trip takes the line from +5.1 m to -3.5 m. What to log, and the alarm band the surge model gives SCADA.',
    ld_desc='Surge analysis and SCADA: sampling of transient events, historian settings, transient loggers and the surge vessel air alarm.',
    img_alt='A control room screen with the pressure trace of a pump trip, in front of a window onto three pumps and the surge vessels',
    en_tag='Surge Analysis &middot; SCADA &middot; Live Data',
    en_title='Surge and SCADA: What the Historian Records of a Pump Trip, and the Alarm That Matters',
    en_excerpt='A pump trip peaking at <strong>116.1 m</strong>: a 1 s poll records it, a 1 min historian average records <strong>62.0 m</strong>. With half the vessel air gone the same trip takes the line to <strong>&minus;3.5 m</strong>. What to log, and the alarm the surge model gives SCADA.',
    en_search='SCADA historian sampling rate pump trip transient logger report by exception surge vessel air charge vessel level alarm live data digital twin OPC UA MQTT surge analysis SurgeSpace HAMMER',
    ar_title='الطرق المائي ونظام سكادا: ماذا يسجل المؤرخ من توقف المضخة، والإنذار الذي يهم',
    ar_excerpt='توقف مضخة ذروته <strong>١١٦٫١ م</strong>: تسجله قراءة كل ثانية، ويسجل متوسط الدقيقة في المؤرخ <strong>٦٢٫٠ م</strong> فقط. ومع فقدان نصف هواء خزان الطرق ينخفض الخط في التوقف نفسه إلى <strong>−٣٫٥ م</strong>. ماذا نسجل، والإنذار الذي يعطيه نموذج الطرق لنظام سكادا.',
    ar_search='سكادا المؤرخ معدل أخذ العينات توقف المضخة مسجل الطرق المائي خزان الطرق شحنة الهواء إنذار منسوب الخزان البيانات الحية التوأم الرقمي',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
