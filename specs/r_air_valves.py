# -*- coding: utf-8 -*-
# Rewrite of air-admission-networks.html (April 2026 post), December 2026.
# Data: specs/surgespace/data/air-plan.json (SurgeSpace runs of the built-in rising main, extract.py air_plan).
BODY = r"""
<p class="lead">Air valves have two jobs on a transmission main. In operation they let air out while the line fills and runs, and let it in while the line drains. In a pump trip they are asked to stop vacuum by admitting air where the column separates. A plan drawn for the first job is not a plan for the second. On SurgeSpace&rsquo;s rising main (5&nbsp;km of DN600, 500&nbsp;L/s over a high point) an AWWA M51 plan of eight double air valves, each sized correctly, raises the pump-trip peak to <strong>211&ndash;251&nbsp;m</strong>, against 198&nbsp;m with no air valves at all and 88&ndash;99&nbsp;m with the single high-point valve the main already has. This article draws the plan, tests it with surge runs, and shows what the test changes.</p>

<h2 id="two-jobs">1 &middot; Two jobs for one valve</h2>
<p>In steady operation, trapped air is the enemy: it reduces the bore, adds head loss and can block a high point. Air valves release it, through a large orifice while the line fills and a small pressurised orifice in service, and admit air through the large orifice when the line is drained [1]. In a transient the roles reverse. When a pump trips the head falls along the line; where it reaches vapour pressure the column separates, and when the column comes back the cavity collapses with a Joukowsky impact. An air valve at that point lets air in instead, so the pressure stays near atmospheric and the returning water meets a cushion. The cushion works only if the air leaves slowly: a large orifice lets the last of the air out fast, the water columns meet at speed and the valve itself slams shut [2][3].</p>
<p>The April version of this article made that point in words. The rest of it does it with numbers.</p>

<h2 id="plan">2 &middot; The M51 plan</h2>
<p>AWWA M51 places air valves at high points, at decreases in an upward slope and increases in a downward slope, at the pump discharge, and at intervals along long runs (here 600&nbsp;m), and sizes them so that the inflow at a vacuum of 35&nbsp;kPa passes the gravity draining flow and the outflow at 14&nbsp;kPa passes the filling flow [1]. SurgeSpace&rsquo;s air valve planner applies those rules to the rising main:</p>
<div class="tbl-wrap"><table id="planTbl">
  <caption>Air valve plan for the rising main (SurgeSpace, AWWA M51 practice)</caption>
  <thead><tr><th>Where</th><th>Level (m)</th><th>Why</th><th>Inflow / outflow (mm)</th><th>Draining flow (L/s)</th></tr></thead>
  <tbody></tbody>
</table></div>
<p><strong>Checking the sizes by hand.</strong> At the high point the main drains both ways: 1,103&nbsp;L/s down the 1.8&nbsp;% rising leg and 667&nbsp;L/s down the 0.67&nbsp;% falling leg (full-bore flow at the pipe slope, Colebrook, &epsilon; = 0.1&nbsp;mm), 1,770&nbsp;L/s in all against 1,738&nbsp;L/s in the plan. A DN150 inlet with a discharge coefficient of 0.6 admits 2,034&nbsp;L/s of free air at 35&nbsp;kPa (subsonic orifice with expansion factor); DN100 would admit only 904&nbsp;L/s. The plan&rsquo;s sizes hold. The same numbers can be had from the <a href="air-valve-sizing-calculator.html">air valve sizing calculator</a>.</p>

<h2 id="test">3 &middot; The surge test</h2>
<p>Now trip both pumps with each arrangement. The figure shows the head envelopes along the main and the histories at the pump discharge and the high point. Peaks set by cavity collapse are shown as a range: SurgeSpace&rsquo;s default (discrete gas cavity, unsteady friction) and two variants (quasi-steady friction; ten times the free gas), as in the rest of this series [4].</p>

<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Pump trip on the rising main: head envelopes and histories</div>
    <div class="fsub">Upper: pipe, steady hydraulic grade line, maximum and minimum head along the 5&nbsp;km main (SurgeSpace, 60&nbsp;s). Triangles mark the air valves of the arrangement chosen. Lower: pressure head at the pump discharge and at the high point, and the air held at the high-point valve.</div>
  </div>
  <div class="chart-box"><canvas id="envChart"></canvas></div>
  <div class="chart-box" style="height:260px;"><canvas id="hisChart"></canvas></div>
  <div class="controls">
    <div class="ctrl">
      <label>Arrangement</label>
      <select id="sCase"></select>
    </div>
  </div>
  <div class="readout">
    <div class="cell"><div class="k">Highest head</div><div class="v" id="rMax">&ndash;</div></div>
    <div class="cell"><div class="k">Lowest pressure</div><div class="v" id="rMin">&ndash;</div></div>
    <div class="cell"><div class="k">Largest vapour cavity</div><div class="v" id="rCav">&ndash;</div></div>
    <div class="cell"><div class="k">Air admitted</div><div class="v" id="rAir">&ndash;</div></div>
    <div class="cell"><div class="k">Valve slams (worst)</div><div class="v" id="rSl">&ndash;</div></div>
  </div>
</div>

<div class="tbl-wrap"><table>
  <caption>Pump trip on the rising main, by air valve arrangement (pipe class 160&nbsp;m)</caption>
  <thead><tr><th>Arrangement</th><th>Highest pressure (m)</th><th>Lowest (m)</th><th>Air admitted (m&sup3;)</th><th>Air valve slams, worst (m)</th></tr></thead>
  <tbody id="resTbl"></tbody>
</table></div>

<h2 id="why">4 &middot; Why more valves made it worse</h2>
<p>Three things show in the runs:</p>
<ul class="clean">
  <li><strong>The one existing valve already does most of the work.</strong> The high point is where the column separates first and most. One valve there, admitting through DN100 and releasing through DN25, takes the peak from 198&nbsp;m to 88&ndash;99&nbsp;m: it admits 12.7&nbsp;m&sup3; of air and lets it out slowly.</li>
  <li><strong>Valves along the rising leg admit air where it does harm.</strong> With the full plan, five valves on the rising leg admit another 2.8&nbsp;m&sup3; between them and divide the line into separate columns. Released through DN80 to DN150 orifices, the pockets close one after another; the last closure, 25.9&nbsp;s after the trip, sends the peak into the pump end.</li>
  <li><strong>Anti-slam valves cure the valve, not the line.</strong> Three-stage valves throttle the last of the air and the worst valve slam falls from 85.7&nbsp;m to 5.1&nbsp;m, but the peak at the pump does not fall (215&ndash;293&nbsp;m), because it is set by the water columns meeting in the pipe.</li>
</ul>
<p>Releasing slowly everywhere (every valve&rsquo;s outflow cut to DN25) brings the full plan down to 134&ndash;140&nbsp;m, inside the 160&nbsp;m class but well above the single high-point valve. And no arrangement of air valves alone keeps the rising leg out of vapour: even the best leaves a vapour cavity of about 45&nbsp;L on the rising leg, 700&nbsp;m below the summit. This main needs its vessel: with the 30&nbsp;m&sup3; vessel at the pump the maximum stays at the steady 75.5&nbsp;m, and the high-point valve holds the summit at &minus;0.4&nbsp;m by admitting 9.2&nbsp;m&sup3; of air [3][5].</p>

<h2 id="design">5 &middot; Designing the plan for both jobs</h2>
<ol>
  <li><strong>Draw the M51 plan</strong> for filling, draining and air release, and size it as above.</li>
  <li><strong>Run the surge cases with the plan in the model.</strong> Read where air is admitted and how much; every valve that admits air in a trip is now a surge device.</li>
  <li><strong>Separate the duties where they conflict.</strong> At points where air must not enter in a trip, an air-release-only valve or a valve with a restricted inflow keeps the operating function. At the points that must admit air, the outflow is throttled (an anti-shock orifice, a three-stage valve, or a separate small release valve).</li>
  <li><strong>Check the filling plan against the throttled outflow.</strong> A DN25 release passes 45&nbsp;L/s of air at 14&nbsp;kPa, so the line fills at that rate (0.16&nbsp;m/s in DN600) or the release is enlarged and tested again: DN40 passes 115&nbsp;L/s. See <a href="pipeline-filling-draining-restart-surge.html">filling, draining and restart</a>.</li>
  <li><strong>Treat air valves as the second line of defence</strong> on a main that separates: the vessel or the feed tank keeps the line up, and the air valves cover the summit.</li>
</ol>
<p>A caution carried over from the April article: SurgeSpace, like HAMMER, holds the admitted air as a pocket at the valve node; it does not follow air along the pipe. Air that migrates to another high point after the event, or is carried to the reservoir, is outside the model and has to be judged by the engineer [2][6].</p>

<h2 id="software">6 &middot; In SurgeSpace and in Bentley HAMMER</h2>
<p><strong>SurgeSpace.</strong> <em>plan_air_valves</em> (or <strong>Analysis &rarr; Size protection</strong>) draws and sizes the M51 plan; with the 14-day evaluation or a licence it also runs the surge test and turns the valves that slam into anti-slam valves. Each air valve has its type (double, three-stage, vacuum breaker, release only), inflow, outflow and small orifice; the run lists the air held at each valve and every slam [7].</p>
<p><strong>Bentley HAMMER.</strong> Air valves are nodes with inflow and outflow orifice sizes; the triple-acting option and its transition volume or pressure model the anti-slam stage. Plot the air volume at each valve as well as the envelopes, and run the case with and without the valves [8].</p>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="pipeline-filling-draining-restart-surge.html">Filling, draining and restarting a main</a>: the operating side of the same valves.</li>
    <li><a href="hammer-transient-tips.html">HAMMER transient tips</a>: why air valves can make results worse.</li>
    <li><a href="choosing-surge-protection.html">Choosing surge protection</a>: where air valves sit among the devices.</li>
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
const sg=v=>(v<0?'−':'+')+Math.abs(v).toFixed(1);
const NAMES={'As built: one air valve at the high point':'As built: one valve at the high point (DN100 in, DN25 out)','No air valves':'No air valves',
 'M51 plan, double air valves':'M51 plan, eight double air valves','M51 plan, three-stage anti-slam':'M51 plan, three-stage anti-slam valves',
 'M51 plan, admit freely, release through DN25':'M51 plan, every valve releasing through DN25','High point only, admit freely, release through DN25':'High point only (DN150 in, DN25 out)',
 'Vessel 30 m³ at the pump, the one high-point valve':'Vessel 30 m³ at the pump and the high-point valve'};
/* plan table */
document.querySelector('#planTbl tbody').innerHTML=D.plan.map(p=>`<tr><td>${p.at}</td><td>${p.level_m.toFixed(1)}</td><td>${p.why.join('; ')}</td><td>${p.inflow_mm} / ${p.outflow_mm}</td><td>${p.drain_flow_lps.toLocaleString('en')}</td></tr>`).join('');
/* results table */
document.getElementById('resTbl').innerHTML=D.cases.map(c=>`<tr><td>${NAMES[c.label]}</td><td>${c.rmin===c.rmax?c.max.toFixed(1):c.rmin.toFixed(0)+'&ndash;'+c.rmax.toFixed(0)}</td><td>${sg(c.min)}</td><td>${c.air_m3.toFixed(1)}</td><td>${c.slams?c.slams+' ('+c.worst.toFixed(1)+')':'none'}</td></tr>`).join('');
const sCase=document.getElementById('sCase');
sCase.innerHTML=D.cases.map((c,k)=>`<option value="${k}"${k===2?' selected':''}>${NAMES[c.label]}</option>`).join('');
const env=new Chart(document.getElementById('envChart'),{type:'line',
  data:{datasets:[
    {label:'Pipe',data:[],borderColor:'#475569',borderWidth:2,pointRadius:0,fill:{target:'origin'},backgroundColor:'rgba(71,85,105,0.08)'},
    {label:'Steady HGL',data:[],borderColor:'#64748b',borderDash:[5,4],borderWidth:1.4,pointRadius:0},
    {label:'Maximum head',data:[],borderColor:'#c2410c',borderWidth:2,pointRadius:0},
    {label:'Minimum head',data:[],borderColor:'#1d4ed8',borderWidth:2,pointRadius:0},
    {label:'Air valves',data:[],showLine:false,pointStyle:'triangle',pointRadius:7,borderColor:'#0f766e',backgroundColor:'#0f766e'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',min:0,max:5000,...AX,title:{display:true,text:'Station, m',font:TTL}},y:{...AX,min:80,title:{display:true,text:'Head (elevation + pressure), m',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}}}}});
const his=new Chart(document.getElementById('hisChart'),{type:'line',
  data:{datasets:[{label:'Pump discharge',data:[],borderColor:'#c2410c',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
                  {label:'High point',data:[],borderColor:'#1d4ed8',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
                  {label:'Air at the high-point valve, m³',data:[],borderColor:'#0f766e',borderDash:[4,3],borderWidth:1.6,pointRadius:0,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',min:0,max:60,...AX,title:{display:true,text:'Time, s',font:TTL}},y:{...AX,title:{display:true,text:'Pressure head, m',font:TTL}},
            y2:{...AX,position:'right',min:0,grid:{drawOnChartArea:false},title:{display:true,text:'Air, m³',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}}}}});
// station of each air valve node in the planned model (the planner names the nodes it inserts J-1 to J-6)
const PLAN_S={'HP2600':2600,'PS-D':0,'J-2':450,'J-1':900,'J-4':1467,'J-3':2033,'J-5':3200,'J-6':4400};
function upd(){const c=D.cases[+sCase.value];
  env.data.datasets[0].data=c.s.map((s,k)=>({x:s,y:c.z[k]}));env.data.datasets[1].data=c.s.map((s,k)=>({x:s,y:c.h0[k]}));
  env.data.datasets[2].data=c.s.map((s,k)=>({x:s,y:c.hx[k]}));env.data.datasets[3].data=c.s.map((s,k)=>({x:s,y:c.hn[k]}));
  const zAt=x=>{let k=c.s.findIndex(s=>s>=x);if(k<0)k=c.s.length-1;return c.z[k];};
  env.data.datasets[4].data=c.valves.filter(v=>v in PLAN_S).map(v=>({x:PLAN_S[v],y:zAt(PLAN_S[v])}));env.update('none');
  his.data.datasets[0].data=c.t.map((t,k)=>({x:t,y:c.psd[k]}));his.data.datasets[1].data=c.t.map((t,k)=>({x:t,y:c.hp[k]}));
  his.data.datasets[2].data=c.air?c.t.map((t,k)=>({x:t,y:c.air[k]})):[];his.update('none');
  document.getElementById('rMax').innerHTML=(c.rmin===c.rmax?c.max.toFixed(1):c.rmin.toFixed(0)+'–'+c.rmax.toFixed(0))+' <small>m</small>';
  document.getElementById('rMin').innerHTML=sg(c.min)+' <small>m</small>';
  document.getElementById('rCav').innerHTML=c.cav.toLocaleString('en')+' <small>L</small>';
  document.getElementById('rAir').innerHTML=c.air_m3.toFixed(1)+' <small>m³</small>';
  document.getElementById('rSl').innerHTML=c.slams?c.slams+' <small>('+c.worst.toFixed(1)+' m)</small>':'<small>none</small>';}
sCase.addEventListener('input',upd);upd();
window.addEventListener('load',function(){try{[env,his].forEach(c=>c.resize());}catch(e){}});
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>AWWA. <em>Manual M51: Air Valves: Air-Release, Air/Vacuum, and Combination</em>, 2nd ed. American Water Works Association, 2016: location, sizing for filling and draining, and surge considerations.</li>
  <li>Lingireddy, S., Wood, D.J. &amp; Zloczower, N. &ldquo;Pressure surges in pipeline systems resulting from air releases.&rdquo; <em>Journal AWWA</em>, 96(7), 2004.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004: air admission and column separation.</li>
  <li>Abokhatwa, M. <em>Surge protection design series</em>, abokhatwa.com, 2026: why collapse-governed peaks are quoted as ranges.</li>
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993: air inflow and outflow at a node.</li>
  <li>SurgeSpace manual: elements (air valves) and surge protection sizing, <a href="https://surgespace.engspace.app/">surgespace.engspace.app</a>.</li>
  <li>Bentley Systems. <em>OpenFlows HAMMER</em> documentation: air valves, triple-acting air valves and transient scenarios.</li>
  <li>EN 1074-4. <em>Valves for water supply: air valves</em>.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#AirValve #AirValves #AWWAM51 #AirAdmission #ColumnSeparation #CavityCollapse #AntiSlam #ThreeStageAirValve #PumpTrip #SurgeAnalysis #WaterHammer #SurgeSpace #BentleyHAMMER #TransmissionMain</div>
"""

import json, os
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'surgespace', 'data', 'air-plan.json')))
CHARTS = CHARTS.replace('__DATA__', json.dumps(_D, separators=(',', ':')))

SPEC = dict(
    slug='air-admission-networks', cat='surge', mins=13, rewrite=True,
    date_iso='2026-04-01', date_mod='2026-12-10', date_human='Updated December 2026', date_ar='ديسمبر 2026',
    title='Air Valves on a Rising Main: The M51 Plan, Tested by a Surge Run',
    reg_title='Air Valves on a Rising Main: The M51 Plan, Tested by a Surge Run',
    reg_tag='Surge Analysis · Air Valves · AWWA M51',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Air Valves &middot; AWWA M51',
    desc='An AWWA M51 air valve plan for a 5 km DN600 rising main, checked by hand and tested with pump-trip surge runs in SurgeSpace: why eight correctly sized valves raised the peak, what anti-slam valves do and do not fix, and how to plan for both jobs.',
    og_desc='Eight correctly sized M51 air valves raised the pump-trip peak on a 5 km rising main to 211-251 m, against 198 m with no valves and 88-99 m with the one high-point valve. Anti-slam valves cured the valve slams, not the peak. Planning air valves for operation and for surge.',
    ld_desc='An AWWA M51 air valve plan for a rising main, hand-checked and tested in surge runs: air admission, anti-slam valves, release orifice and the vessel.',
    img_alt='A double-orifice air valve above its isolating valve in an open concrete chamber, at the high point of a water transmission main',
    en_tag='Surge Analysis &middot; Air Valves &middot; AWWA M51',
    en_title='Air Valves on a Rising Main: The M51 Plan, Tested by a Surge Run',
    en_excerpt='Eight correctly sized M51 air valves raised the pump-trip peak on a 5 km rising main to <strong>211&ndash;251 m</strong>, against 198 m with no valves and <strong>88&ndash;99 m</strong> with the one high-point valve. Anti-slam valves cured the valve slams, not the peak. Planning air valves for both jobs.',
    en_search='air valve plan AWWA M51 air admission air release vacuum rising main pump trip column separation cavity collapse anti-slam three-stage air valve release orifice filling draining surge test SurgeSpace HAMMER',
    ar_title='صمامات الهواء على خط ضخ صاعد: خطة AWWA M51 مختبرة بتحليل الطرق المائي',
    ar_excerpt='رفعت ثمانية صمامات هواء مصممة وفق M51 ذروة توقف المضخات على خط صاعد طوله ٥ كم إلى <strong>٢١١–٢٥١ م</strong>، مقابل ١٩٨ م دون صمامات و<strong>٨٨–٩٩ م</strong> مع صمام النقطة العالية وحده. عالجت الصمامات المضادة للصدم صدمة الصمام لا الذروة. كيف تُخطط صمامات الهواء للتشغيل وللطرق المائي معاً.',
    ar_search='صمامات الهواء خطة M51 إدخال الهواء تصريف الهواء التفريغ خط ضخ صاعد توقف المضخة انفصال العمود المائي انهيار التجويف صمام مضاد للصدم ثلاثي المراحل ملء الخط تفريغه air valve',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
