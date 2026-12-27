# -*- coding: utf-8 -*-
# Rewrite of boundary-conditions-reservoir-tank.html (April 2026 post), December 2026.
# Data: specs/surgespace/data/boundaries.json (SurgeSpace bnd-data.js and bnd-range.js, extract.py boundaries);
# independent check: specs/surge_data/bnd_check.py (net_moc with an open tank and a one-way outlet).
BODY = r"""
<p class="lead">The downstream end of a surge model is a modelling decision, and it can decide the answer. On the series reference main (12&nbsp;km of DN800 with a 20&nbsp;m&sup3; vessel at the pump) the same pump stop gives a peak of 116.9&nbsp;m with a reservoir at the end, 108.7&nbsp;m with a 5&nbsp;m diameter tank, and no peak at all but <strong>vapour at the far end</strong> with a fixed demand or an inlet above the water. This article runs the five ends side by side in SurgeSpace, checks them with a second code, and gives a rule for when a tank can be modelled as a reservoir.</p>

<h2 id="ends">1 &middot; What each end does to a wave</h2>
<div class="tbl-wrap"><table>
  <caption>Downstream boundaries in a surge model</caption>
  <thead><tr><th>Boundary</th><th>What it holds</th><th>What it does to a wave</th></tr></thead>
  <tbody>
    <tr><td><strong>Reservoir</strong></td><td>The head, at a fixed level</td><td>Reflects a pressure wave with the opposite sign; it can supply or take any flow.</td></tr>
    <tr><td><strong>Tank</strong></td><td>The head, at a level that moves with the net flow (&Delta;H = Q&nbsp;&Delta;t / A)</td><td>Reflects like a reservoir while its level hardly moves; a small tank&rsquo;s level falls or rises and softens the reflection.</td></tr>
    <tr><td><strong>Fixed demand</strong></td><td>The flow, whatever the pressure</td><td>Does not answer the wave with a change of flow; it keeps drawing as the pressure falls.</td></tr>
    <tr><td><strong>Inlet above the water</strong></td><td>Atmospheric pressure at the inlet while water flows out; no flow back</td><td>Acts as a reservoir while the main delivers and as a closed end once the flow tries to reverse.</td></tr>
  </tbody>
</table></div>
<p>The first two are the April article&rsquo;s subject. The last two are the ends that turn up in real models without being chosen: a demand left where a tank was skeletonised out, and a tank inlet that discharges above the top water level, which is common on ground and elevated tanks [1][2].</p>

<h2 id="test">2 &middot; Five ends on the same main</h2>
<p>The reference main delivers 700&nbsp;L/s from 85.0&nbsp;m at the pump to 44.8&nbsp;m at the end. The station stops at 1&nbsp;s and the 20&nbsp;m&sup3; vessel (3.5&nbsp;m&sup3; of air) protects the pump end. Only the downstream end changes. For the tanks, the 700&nbsp;L/s that the main delivered is drawn from the tank by the town it serves, so the steady state is the same in every case.</p>

<div class="fig">
  <div class="fig-head">
    <div class="ftitle">The same pump stop with five downstream ends</div>
    <div class="fsub">Upper: steady hydraulic grade line and the maximum and minimum head along the main (SurgeSpace, 150&nbsp;s). Lower: pressure head at the pump end and at the end of the main, and the tank level.</div>
  </div>
  <div class="chart-box"><canvas id="envChart"></canvas></div>
  <div class="chart-box" style="height:260px;"><canvas id="hisChart"></canvas></div>
  <div class="controls"><div class="ctrl"><label>Downstream end</label><select id="sEnd"></select></div></div>
  <div class="readout">
    <div class="cell"><div class="k">Highest head</div><div class="v" id="rMax">&ndash;</div></div>
    <div class="cell"><div class="k">Lowest pressure</div><div class="v" id="rMin">&ndash;</div></div>
    <div class="cell"><div class="k">End of the main, lowest</div><div class="v" id="rEnd">&ndash;</div></div>
    <div class="cell"><div class="k">Tank level, fall</div><div class="v" id="rLvl">&ndash;</div></div>
    <div class="cell"><div class="k">Vapour cavity</div><div class="v" id="rCav">&ndash;</div></div>
  </div>
</div>

<div class="tbl-wrap"><table>
  <caption>Pump stop on the reference main, by downstream end (SurgeSpace, and the second code in brackets)</caption>
  <thead><tr><th>Downstream end</th><th>Highest (m)</th><th>Lowest (m)</th><th>End of the main, lowest (m)</th><th>Tank level, fall (m)</th></tr></thead>
  <tbody id="resTbl"></tbody>
</table></div>
<p><strong>Checked by a second method.</strong> The series network code (method of characteristics with a discrete vapour cavity, given an open-tank node and a one-way outlet for this article) gives the same ranking and the same tank levels to within 0.2&nbsp;m; its peaks are 2.2&ndash;3.2&nbsp;m higher throughout because it uses quasi-steady friction where SurgeSpace uses unsteady friction [3][4].</p>

<h2 id="read">3 &middot; What the runs say</h2>
<ul class="clean">
  <li><strong>A large tank is a reservoir.</strong> The 30&nbsp;m tank (707&nbsp;m&sup2;) falls 0.14&nbsp;m while it feeds the town for the 150&nbsp;s run, and the peak is within 1&nbsp;m of the reservoir&rsquo;s. The hand check is the volume: 700&nbsp;L/s for 150&nbsp;s is 105&nbsp;m&sup3;, 0.15&nbsp;m over 707&nbsp;m&sup2;.</li>
  <li><strong>A small tank softens the return.</strong> The 5&nbsp;m tank (19.6&nbsp;m&sup2;) falls 4.7&nbsp;m, so the head that drives the water back toward the pump is lower and the peak falls from 116.9 to 108.7&nbsp;m. Modelled as a reservoir it would have been conservative for the peak here; the large level swing is real, not a numerical artefact, and the tank&rsquo;s low level has to be checked against its outlet.</li>
  <li><strong>A fixed demand drains the main.</strong> With the end drawing 700&nbsp;L/s whatever the pressure, the town takes the water the pump no longer delivers: the vessel empties completely, and the line falls to vapour with a cavity of 5,452&nbsp;L. No real outlet does this. A demand at the end of a main belongs in the surge model only as a tank, a reservoir or a pressure-dependent demand.</li>
  <li><strong>An inlet above the water removes the return wave and the support.</strong> Nothing comes back from the tank, so there is no peak above the steady 85.1&nbsp;m, but the main runs on after the stop and pulls away from the closed end: vapour 131&nbsp;m from the tank, a cavity of 21&nbsp;L. A vacuum breaker or air valve at the inlet, or a submerged inlet, is part of the design, and the model has to show which.</li>
</ul>
<p>None of the cavities in these runs collapses above the steady head in 150&nbsp;s, in the default model or the two variants (quasi-steady friction; ten times the free gas), so these peaks are single values, not ranges [5].</p>

<h2 id="rule">4 &middot; When a tank can be a reservoir</h2>
<p>Compare the tank&rsquo;s level change over the event with the surge it is meant to bound. For an event of duration T (the run, or a few periods 4L/a), &Delta;H = Q&nbsp;T / A, with Q the flow the tank gives or takes. Where &Delta;H is a few per cent of the surge, a reservoir at the tank&rsquo;s level gives the same answer and is simpler; here the 30&nbsp;m tank qualifies, the 5&nbsp;m tank does not. Either way the level is a choice: a reservoir or tank stands at the level of the hour being studied, so run the low and high operating levels, not only the top water level [6].</p>
<p>The April article warned that a tank given too small an area in HAMMER gives large, false head drops. The fault there is the input, not the method: check the area against the drawings, and the level change against the hand figure above.</p>

<h2 id="software">5 &middot; In SurgeSpace and in Bentley HAMMER</h2>
<p><strong>SurgeSpace.</strong> A reservoir node holds its level. A storage tank node takes part in the daily (extended-period) run; in the surge run it is held at the level of the chosen hour. For a tank whose level must move during the surge, put an open standpipe device on the node with its diameter, bottom and overflow levels. An inlet above the water is a non-return valve into a reservoir at the inlet level [7].</p>
<p><strong>Bentley HAMMER.</strong> A reservoir is a fixed hydraulic grade; a tank&rsquo;s level follows its cross-section during the transient, so give it the real section. Replace demands at the end of a main with the tank or reservoir they stand for, or make them pressure-dependent [8].</p>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="transient-model-demands-network-detail.html">Demands, branches and dead ends</a>: what skeletonisation must keep.</li>
    <li><a href="surge-vessel.html">Sizing the surge vessel</a>: the reference main and its vessel.</li>
    <li><a href="one-way-surge-tank-design.html">One-way surge tanks</a>: a tank used as protection.</li>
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
const NM={'res':'Reservoir at 44.8 m','demand':'Junction drawing a fixed 700 L/s','30':'Tank, 30 m diameter','10':'Tank, 10 m diameter','5':'Tank, 5 m diameter','oneway':'Inlet above the water (no return flow)'};
const fall=c=>c.level_min==null?null:(c.level[0]-c.level_min);
const cfall=c=>c.check.level_min==null?null:(44.8-c.check.level_min);
document.getElementById('resTbl').innerHTML=D.cases.map(c=>`<tr><td>${NM[c.key]}</td><td>${c.max.toFixed(1)} (${c.check.max.toFixed(1)})</td><td>${sg(c.min)} (${sg(c.check.min)})</td><td>${sg(c.end_min)} (${sg(c.check.end_min)})</td><td>${fall(c)==null?'&ndash;':fall(c).toFixed(2)+' ('+cfall(c).toFixed(2)+')'}</td></tr>`).join('');
const sE=document.getElementById('sEnd');
sE.innerHTML=D.cases.map((c,k)=>`<option value="${k}">${NM[c.key]}</option>`).join('');
const env=new Chart(document.getElementById('envChart'),{type:'line',
  data:{datasets:[{label:'Steady HGL',data:[],borderColor:'#64748b',borderDash:[5,4],borderWidth:1.4,pointRadius:0},
                  {label:'Maximum head',data:[],borderColor:'#c2410c',borderWidth:2,pointRadius:0},
                  {label:'Minimum head',data:[],borderColor:'#1d4ed8',borderWidth:2,pointRadius:0},
                  {label:'Pipe (level 0 m)',data:[{x:0,y:0},{x:12000,y:0}],borderColor:'#475569',borderWidth:2,pointRadius:0}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',min:0,max:12000,...AX,title:{display:true,text:'Station from the pump, m',font:TTL}},y:{...AX,min:-20,max:130,title:{display:true,text:'Head, m',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}}}}});
const his=new Chart(document.getElementById('hisChart'),{type:'line',
  data:{datasets:[{label:'Pump end',data:[],borderColor:'#c2410c',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
                  {label:'End of the main',data:[],borderColor:'#1d4ed8',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
                  {label:'Tank level, m',data:[],borderColor:'#0f766e',borderDash:[4,3],borderWidth:1.6,pointRadius:0,yAxisID:'y'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',min:0,max:150,...AX,title:{display:true,text:'Time, s (station stops at 1 s)',font:TTL}},y:{...AX,min:-20,max:130,title:{display:true,text:'Pressure head or level, m',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}}}}});
function upd(){const c=D.cases[+sE.value];
  env.data.datasets[0].data=c.s.map((s,k)=>({x:s,y:c.h0[k]}));env.data.datasets[1].data=c.s.map((s,k)=>({x:s,y:c.hx[k]}));env.data.datasets[2].data=c.s.map((s,k)=>({x:s,y:c.hn[k]}));env.update('none');
  his.data.datasets[0].data=c.t.map((t,k)=>({x:t,y:c.m0[k]}));his.data.datasets[1].data=c.t.map((t,k)=>({x:t,y:c.end[k]}));
  his.data.datasets[2].data=c.level?c.t.map((t,k)=>({x:t,y:c.level[k]})):[];his.update('none');
  document.getElementById('rMax').innerHTML=c.max.toFixed(1)+' <small>m</small>';
  document.getElementById('rMin').innerHTML=sg(c.min)+' <small>m</small>';
  document.getElementById('rEnd').innerHTML=sg(c.end_min)+' <small>m</small>';
  document.getElementById('rLvl').innerHTML=fall(c)==null?'<small>no tank</small>':fall(c).toFixed(2)+' <small>m</small>';
  document.getElementById('rCav').innerHTML=c.cav?c.cav.toLocaleString('en')+' <small>L</small>':'<small>none</small>';}
sE.addEventListener('input',upd);upd();
window.addEventListener('load',function(){try{[env,his].forEach(c=>c.resize());}catch(e){}});
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993: boundary conditions in the method of characteristics.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
  <li>Abokhatwa, M. <em>Surge protection design series</em>, abokhatwa.com, 2026: the reference main, its vessel and the series network code.</li>
  <li>Vardy, A.E. &amp; Brown, J.M.B. &ldquo;Transient turbulent friction in smooth pipe flows.&rdquo; <em>Journal of Sound and Vibration</em>, 259(5), 2003.</li>
  <li>Bergant, A., Simpson, A.R. &amp; Tijsseling, A.S. &ldquo;Water hammer with column separation: a historical review.&rdquo; <em>Journal of Fluids and Structures</em>, 22(2), 2006.</li>
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005.</li>
  <li>SurgeSpace manual: elements (reservoirs, tanks, standpipes) and the daily run, <a href="https://surgespace.engspace.app/">surgespace.engspace.app</a>.</li>
  <li>Bentley Systems. <em>OpenFlows HAMMER</em> documentation: reservoirs, tanks and boundary conditions in transient analysis.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#BoundaryConditions #Reservoir #Tank #Demand #SurgeTank #ColumnSeparation #PumpTrip #SurgeAnalysis #WaterHammer #MethodOfCharacteristics #SurgeSpace #BentleyHAMMER #TransmissionMain</div>
"""

import json, os
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'surgespace', 'data', 'boundaries.json')))
CHARTS = CHARTS.replace('__DATA__', json.dumps(_D, separators=(',', ':')))

SPEC = dict(
    slug='boundary-conditions-reservoir-tank', cat='surge', mins=10, rewrite=True,
    date_iso='2026-04-01', date_mod='2026-12-11', date_human='Updated December 2026', date_ar='ديسمبر 2026',
    title='Reservoir, Tank or Demand: The Downstream End of a Surge Model',
    reg_title='Reservoir, Tank or Demand: The Downstream End of a Surge Model',
    reg_tag='Surge Analysis · Boundary Conditions',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Boundary Conditions &middot; Reservoir and Tank',
    desc='How the downstream end of a surge model changes the answer: a reservoir, tanks of three sizes, a fixed demand and an inlet above the water on the same pump stop, run in SurgeSpace and checked by a second code, with a rule for when a tank is a reservoir.',
    og_desc='The same pump stop gave 116.9 m with a reservoir at the end, 108.7 m with a 5 m tank, and vapour at the far end with a fixed demand or an inlet above the water. Five downstream ends on one main, and when a tank can be modelled as a reservoir.',
    ld_desc='Downstream boundary conditions in a surge model: reservoir, tank, fixed demand and inlet above the water, compared on one main.',
    img_alt='A wide full tank and a small drawn-down tank at the end of a water transmission main in the desert',
    en_tag='Surge Analysis &middot; Boundary Conditions',
    en_title='Reservoir, Tank or Demand: The Downstream End of a Surge Model',
    en_excerpt='The same pump stop gave <strong>116.9 m</strong> with a reservoir at the end, <strong>108.7 m</strong> with a 5 m tank, and vapour at the far end with a fixed demand or an inlet above the water. When a tank can be modelled as a reservoir.',
    en_search='boundary condition reservoir tank fixed demand pressure dependent demand tank level inlet above water top entry downstream end surge model pump trip column separation SurgeSpace HAMMER',
    ar_title='خزان ثابت أم خزان متغير المنسوب أم طلب: الطرف الأخير في نموذج الطرق المائي',
    ar_excerpt='أعطى توقف المضخة نفسه <strong>١١٦٫٩ م</strong> مع خزان ثابت المنسوب في نهاية الخط، و<strong>١٠٨٫٧ م</strong> مع خزان قطره ٥ م، وتبخراً عند نهاية الخط مع طلب ثابت أو مدخل فوق سطح الماء. متى يُنمذج الخزان كخزان ثابت المنسوب.',
    ar_search='شروط الحدود خزان ثابت المنسوب خزان طلب ثابت منسوب الخزان مدخل علوي نهاية الخط نموذج الطرق المائي توقف المضخة انفصال العمود المائي',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
