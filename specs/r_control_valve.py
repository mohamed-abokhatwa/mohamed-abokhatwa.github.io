# -*- coding: utf-8 -*-
# Rewrite of control-valve-transients-hammer.html (April 2026 post), December 2026.
# Data: specs/surgespace/data/control-valves.json (SurgeSpace runs fcv-data.js and prv-data.js, extract.py control_valves);
# independent checks: specs/surge_data/fcv_check.py (net_moc) and prv_check.py (series MOC).
BODY = r"""
<p class="lead">A steady model treats a flow control valve (FCV) or a pressure reducing valve (PRV) as a set point. A surge model has to say what the valve does once the flow changes: stays where it was, keeps chasing its set point through a pilot with a lag, or is told to close. On the two cases below the choice moves the answer by more than any other input. An FCV that keeps controlling raises the return peak on a rising main by 11&nbsp;m. A PRV feeding a low-pressure zone lets <strong>233&ndash;268&nbsp;m</strong> into a 100&nbsp;m class zone when the zone valve closes in 5 to 60&nbsp;s, whether the PRV is locked or acting. A two-stage closure of the zone valve with an acting PRV holds the zone to <strong>57&nbsp;m</strong>, and so does a 150&nbsp;mm relief valve at the zone valve (73&nbsp;m). The locked and scheduled cases were checked with a separate method of characteristics code.</p>

<h2 id="modes">1 &middot; Three ways a control valve can behave in a transient</h2>
<div class="tbl-wrap"><table>
  <caption>Control valve behaviour during a transient, and how to model it</caption>
  <thead><tr><th>Behaviour</th><th>What it means</th><th>When it is right</th></tr></thead>
  <tbody>
    <tr><td><strong>Locked</strong></td><td>The valve keeps its steady opening; it acts as a fixed orifice for the whole event.</td><td>Pilot valves with a slow response compared with the surge, and electrically actuated valves that hold position on power failure.</td></tr>
    <tr><td><strong>Acting</strong></td><td>The opening moves toward the one that meets the set point, with a response time (pilot lag) and a limit on stroke speed.</td><td>Fast pilot valves, and any valve whose response is quick compared with the event (seconds against minutes).</td></tr>
    <tr><td><strong>Closing (or opening) on a schedule</strong></td><td>The opening follows a time curve: a power-failure action, an interlock or an operator command.</td><td>Actuated valves with a defined fail position; this is the throttle control valve (TCV) approach of the April article.</td></tr>
  </tbody>
</table></div>
<p>The first two are bounds on a pilot valve: real pilots have a dead time of 1 to 3&nbsp;s before the main valve moves and then follow with a time constant of a few seconds. The manufacturer can state both; ask for them, with the flow coefficient against opening (Cv or Kv, with Cv = 1.156&nbsp;Kv) [1][2].</p>

<h2 id="fcv">2 &middot; An FCV at the end of a rising main</h2>
<p>The series reference main: 12&nbsp;km of DN800 (a = 1,050&nbsp;m/s) from a pump station to a reservoir at 44.8&nbsp;m, with an FCV at the reservoir inlet holding 600&nbsp;L/s (1.19&nbsp;m/s). At that flow the pump delivers 90.3&nbsp;m, the head at the end of the main is 60.6&nbsp;m and the FCV takes the difference, 15.8&nbsp;m, at 4&nbsp;% of its opening. A 20&nbsp;m&sup3; vessel with 3.5&nbsp;m&sup3; of air protects the pump end. The pumps trip, and the FCV is modelled in each of the three ways.</p>

<div class="fig">
  <div class="fig-head">
    <div class="ftitle">FCV at the end of the main: pump trip</div>
    <div class="fsub">Pressure head at the pump end (vessel) and at the end of the main upstream of the FCV, and the flow through the FCV (SurgeSpace, 150&nbsp;s).</div>
  </div>
  <div class="chart-box"><canvas id="fcvChart"></canvas></div>
  <div class="controls"><div class="ctrl"><label>The FCV during the transient</label><select id="sFcv"></select></div></div>
  <div class="readout">
    <div class="cell"><div class="k">Highest head</div><div class="v" id="fMax">&ndash;</div></div>
    <div class="cell"><div class="k">Lowest on the main</div><div class="v" id="fMin">&ndash;</div></div>
    <div class="cell"><div class="k">Lowest at the FCV</div><div class="v" id="fEnd">&ndash;</div></div>
    <div class="cell"><div class="k">Vessel air, largest</div><div class="v" id="fGas">&ndash;</div></div>
  </div>
</div>

<div class="tbl-wrap"><table>
  <caption>FCV at the end of the main, pump trip (pipe class 136&nbsp;m)</caption>
  <thead><tr><th>The FCV during the transient</th><th>Highest (m)</th><th>Lowest on the main (m)</th><th>Lowest at the FCV (m)</th><th>Vessel air, largest (m&sup3;)</th></tr></thead>
  <tbody id="fcvTbl"></tbody>
</table></div>
<p><strong>Locked</strong>, the FCV is a 4&nbsp;% orifice. The flow at the reservoir reverses 37.9&nbsp;s after the trip and the orifice throttles the return to 316&nbsp;L/s, so the vessel refills gently and the peak, 91.8&nbsp;m, is only 1.5&nbsp;m above the steady head at the pump.</p>
<p><strong>Acting</strong>, the FCV sees the flow fall below 600&nbsp;L/s and opens to restore it. By the time the flow reverses it is fully open at a 3&nbsp;s or a 1&nbsp;s response, and the reservoir drives up to 347&nbsp;L/s back into the main with no throttle. The vessel takes more air out (13.72 against 13.32&nbsp;m&sup3;) and the return peak rises to 102.9&ndash;103.0&nbsp;m. The response time hardly matters once it is short compared with the 38&nbsp;s to reversal. Many FCVs do this in practice: a flow controller opens its valve on low flow, which is the wrong direction for the return wave.</p>
<p><strong>Closing on power failure</strong> is the common interlock that stops the reservoir draining back. Closed over 60&nbsp;s it shuts the main off while the column is still running back toward the vessel; the far end of the main falls to vapour (&minus;10.1&nbsp;m) 59.5&nbsp;s after the trip. Over 120&nbsp;s the valve is still at 68&nbsp;% of its steady opening when the flow reverses, the reverse flow builds more slowly and the far end stays at 27.6&nbsp;m or more.</p>
<p><strong>Checked by a second method.</strong> The same main in the series network code (method of characteristics, discrete vapour cavity, its own vessel and valve models) gives 92.7&nbsp;m and 10.3&nbsp;m with the FCV locked (SurgeSpace 91.8 and 10.7), vapour at the far end with a 60&nbsp;s closure, and 28.5&nbsp;m at the far end with a 120&nbsp;s closure (SurgeSpace 27.6) [3].</p>

<h2 id="prv">3 &middot; A PRV feeding a low-pressure zone</h2>
<p>A reservoir at 150&nbsp;m feeds 5&nbsp;km of DN600 to a PRV set at 50&nbsp;m, which supplies a zone of 2&nbsp;km of DN500 (class 100&nbsp;m) ending in a reservoir at 43&nbsp;m; a = 1,100&nbsp;m/s. The steady flow is 295&nbsp;L/s (1.04&nbsp;m/s in the main, 1.50&nbsp;m/s in the zone). The PRV takes 93.1&nbsp;m of the 107&nbsp;m available, at 2&nbsp;% of its opening. Then the zone valve at the reservoir closes, linear in area (the most favourable characteristic), in 5, 30 or 60&nbsp;s.</p>

<div class="fig">
  <div class="fig-head">
    <div class="ftitle">PRV zone: the zone valve closes</div>
    <div class="fsub">Pressure head upstream of the PRV, downstream of it and at the zone valve; PRV and zone valve openings (SurgeSpace). The dotted line is the zone&rsquo;s 100&nbsp;m class.</div>
  </div>
  <div class="chart-box"><canvas id="prvChart"></canvas></div>
  <div class="controls"><div class="ctrl"><label>Case</label><select id="sPrv"></select></div></div>
  <div class="readout">
    <div class="cell"><div class="k">Main, highest</div><div class="v" id="pU">&ndash;</div></div>
    <div class="cell"><div class="k">Zone, highest</div><div class="v" id="pZ">&ndash;</div></div>
    <div class="cell"><div class="k">Zone class</div><div class="v" id="pOk">&ndash;</div></div>
  </div>
</div>

<div class="tbl-wrap"><table>
  <caption>PRV zone, the zone valve closes (main class 250&nbsp;m, zone class 100&nbsp;m)</caption>
  <thead><tr><th>Case</th><th>Main, highest (m)</th><th>Zone, highest (m)</th></tr></thead>
  <tbody id="prvTbl"></tbody>
</table></div>

<p><strong>Why a 60&nbsp;s closure acts like a 1&nbsp;s closure.</strong> A valve throttles only when its own loss is comparable with the head across the rest of the system. With the PRV locked, the zone valve has to add three times the 107&nbsp;m available (321&nbsp;m, a loss coefficient of 2,800 at 1.50&nbsp;m/s) before the flow falls by half; against its open coefficient of 0.2 that is 0.85&nbsp;% of its area, the last 0.5&nbsp;s of a 60&nbsp;s closure. With the PRV holding 50&nbsp;m, the zone valve has only 7&nbsp;m to work against and the flow halves at 3.3&nbsp;% of its area, the last 2.0&nbsp;s. Both are shorter than the 12.7&nbsp;s that a wave takes to travel to the source and back (2L/a over the 7&nbsp;km path), so the flow stops suddenly and Joukowsky applies: a &times; 1.04 / g = 117&nbsp;m on the main, 143.1 + 116.9 = 260&nbsp;m at the PRV against 258&ndash;266&nbsp;m in the runs. The closure time of any valve downstream of a throttle has to be judged on its effective part, not on the stroke [4][5].</p>
<p><strong>The PRV does not protect its zone.</strong> Once the flow has stopped, a locked PRV has no loss across it and the main&rsquo;s surge passes straight into the zone: 267&ndash;268&nbsp;m against a 100&nbsp;m class. An acting PRV closes when the zone pressure rises above its set point with no flow, but by then the surge is already in the zone. With a 60&nbsp;s closure the zone peaks at 259&nbsp;m with a 10&nbsp;s pilot response, 252&nbsp;m with 3&nbsp;s and 233&nbsp;m with 1&nbsp;s. The fastest pilot also shuts the main&rsquo;s surge in on the main side: 275&nbsp;m just upstream of the PRV and 284&nbsp;m further up the main, against its 250&nbsp;m class.</p>
<p><strong>What works.</strong> A two-stage closure (30&nbsp;s to 5&nbsp;% of the area, then 270&nbsp;s to shut) brings the zone down to 162&nbsp;m with the PRV locked, still above its class. With the PRV acting (3&nbsp;s response) the same closure holds the zone to 57&nbsp;m and the main to 168&ndash;169&nbsp;m: the slow last stage lets the PRV follow the flow down and close without trapping a surge. A relief valve at the zone valve, set at 70&nbsp;m, holds the zone to 72&ndash;77&nbsp;m with DN100 and 71&ndash;73&nbsp;m with DN150, while the main rises to 222&ndash;226&nbsp;m, inside its class. The relief valve has to be where the flow stops, at the zone valve.</p>
<p><strong>Checked by a second method.</strong> A series method of characteristics code (main, locked PRV orifice, zone, closing valve) gives 267.6&nbsp;m in the zone for the 5&nbsp;s closure (SurgeSpace 267.9), 265.0&nbsp;m for 60&nbsp;s (266.7) and 154.5&nbsp;m for the two-stage closure (161.6) [3].</p>

<h2 id="practice">4 &middot; In a surge study</h2>
<ol>
  <li><strong>State each control valve&rsquo;s transient behaviour</strong> in the model input: locked, acting (with dead time, response and stroke time from the manufacturer) or scheduled (its fail position and stroke time on power failure).</li>
  <li><strong>Run the bounds.</strong> Locked and acting can each be the worse case: acting was worse for the FCV&rsquo;s return wave; for the PRV both were unacceptable.</li>
  <li><strong>Find every valve that can stop the flow downstream of a throttle</strong> (zone isolating valves, altitude valves, customer valves) and judge its closure on the effective closure time, worked out as above.</li>
  <li><strong>Protect low-pressure zones at the point of closure</strong>: a slow final stage on the zone valve so the PRV can follow it, or a relief valve or a pressure sustaining valve to a drain, set above the PRV set point and below the zone class.</li>
  <li><strong>Check the power-failure action against the flow reversal time.</strong> An end valve that closes before or close to the reversal separates the column at the far end (reversal 38&nbsp;s after the trip here).</li>
  <li><strong>Use the valve&rsquo;s own characteristic.</strong> A globe-pattern control valve takes most of its loss in the last 20&nbsp;% of travel; with a manufacturer&rsquo;s Cv curve, the effective closure can be read off directly [2].</li>
</ol>

<h2 id="software">5 &middot; In SurgeSpace and in Bentley HAMMER</h2>
<p><strong>SurgeSpace.</strong> A prv, psv or fcv link carries its set point; in Properties, <em>During the transient</em> is <em>Locked at its steady opening</em> or <em>Keeps controlling</em>, with a response time and a full stroke time. A scheduled closure is a <em>valve_close</em> operation with a duration or a stroke curve [6].</p>
<p><strong>Bentley HAMMER.</strong> Model the valve as a throttle control valve whose discharge coefficient follows a time curve built from the expected response (the TCV approach), or use the control valve elements with their transient settings; in either case run the locked and the acting bounds, and the scheduled closure where there is one [7].</p>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="water-hammer-control-valve.html">Control valve closure time and water hammer</a>: Joukowsky, 2L/a and slow closure.</li>
    <li><a href="surge-relief-valve-sizing.html">Surge relief valve sizing</a>: sizing the relief valve.</li>
    <li><a href="michaud-slow-closure-surge-calculator.html">Slow closure calculator</a>: Michaud&rsquo;s estimate for a closure longer than 2L/a.</li>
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
const FN={'FCV locked at its steady opening':'Locked at its steady opening','FCV acting, 10 s response':'Acting, 10 s response','FCV acting, 3 s response':'Acting, 3 s response',
 'FCV acting, 1 s response':'Acting, 1 s response','FCV acting, 1 s response, 5 s stroke':'Acting, 1 s response, 5 s full stroke',
 'FCV closes over 60 s on power failure':'Closes over 60 s on power failure','FCV closes over 120 s on power failure':'Closes over 120 s on power failure'};
document.getElementById('fcvTbl').innerHTML=D.all.map(r=>`<tr><td>${FN[r.case]}</td><td>${r.max_m.toFixed(1)}</td><td>${sg(r.min_m)}</td><td>${sg(r.e12_min)}</td><td>${r.gas_max.toFixed(2)}</td></tr>`).join('');
const sF=document.getElementById('sFcv');
sF.innerHTML=D.fcv.map((c,k)=>`<option value="${k}">${FN[c.label]}</option>`).join('');
const fc=new Chart(document.getElementById('fcvChart'),{type:'line',
  data:{datasets:[{label:'Pump end (vessel)',data:[],borderColor:'#c2410c',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
                  {label:'End of the main, at the FCV',data:[],borderColor:'#1d4ed8',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
                  {label:'Flow through the FCV, L/s',data:[],borderColor:'#0f766e',borderDash:[4,3],borderWidth:1.6,pointRadius:0,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',min:0,max:150,...AX,title:{display:true,text:'Time, s (pumps trip at 1 s)',font:TTL}},
            y:{...AX,min:-20,max:110,title:{display:true,text:'Pressure head, m',font:TTL}},
            y2:{...AX,position:'right',min:-400,max:700,grid:{drawOnChartArea:false},title:{display:true,text:'Flow, L/s',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}}}}});
function updF(){const c=D.fcv[+sF.value];
  fc.data.datasets[0].data=c.t.map((t,k)=>({x:t,y:c.m0[k]}));fc.data.datasets[1].data=c.t.map((t,k)=>({x:t,y:c.e12[k]}));
  fc.data.datasets[2].data=c.t.map((t,k)=>({x:t,y:c.q[k]}));fc.update('none');
  document.getElementById('fMax').innerHTML=c.max.toFixed(1)+' <small>m</small>';
  document.getElementById('fMin').innerHTML=sg(c.min)+' <small>m</small>';
  document.getElementById('fEnd').innerHTML=sg(c.e12_min)+' <small>m</small>';
  document.getElementById('fGas').innerHTML=c.gas_max.toFixed(2)+' <small>m³</small>';}
sF.addEventListener('input',updF);updF();

const PN={'5 s closure, PRV locked at its steady opening':'Zone valve closes in 5 s, PRV locked','60 s closure, PRV locked':'Zone valve closes in 60 s, PRV locked',
 '60 s closure, PRV acting, 1 s response':'Zone valve closes in 60 s, PRV acting (1 s response)','Two-stage 30 s to 5 %, then 270 s, PRV locked':'Two-stage closure (30 s to 5 %, then 270 s), PRV locked','Two-stage 30 s to 5 %, then 270 s, PRV acting, 3 s':'Two-stage closure, PRV acting (3 s response)',
 '60 s closure, PRV acting 3 s, relief valve DN150 at the zone valve, 70 m':'Zone valve closes in 60 s, PRV acting (3 s), DN150 relief valve at 70 m'};
const ROWS=[['5 s closure, PRV locked at its steady opening','Zone valve 5 s, PRV locked'],['5 s closure, PRV acting, 3 s response','Zone valve 5 s, PRV acting, 3 s response'],
 ['30 s closure, PRV locked','Zone valve 30 s, PRV locked'],['30 s closure, PRV acting, 1 s response','Zone valve 30 s, PRV acting, 1 s response'],
 ['60 s closure, PRV locked','Zone valve 60 s, PRV locked'],['60 s closure, PRV acting, 10 s response','Zone valve 60 s, PRV acting, 10 s response'],
 ['60 s closure, PRV acting, 3 s response','Zone valve 60 s, PRV acting, 3 s response'],['60 s closure, PRV acting, 1 s response','Zone valve 60 s, PRV acting, 1 s response'],
 ['Two-stage 30 s to 5 %, then 270 s, PRV locked','Two-stage, 30 s to 5 % then 270 s, PRV locked'],['Two-stage 30 s to 5 %, then 270 s, PRV acting, 3 s','Two-stage, 30 s to 5 % then 270 s, PRV acting, 3 s response'],
 ['60 s closure, PRV acting 3 s, relief valve DN100 at the zone valve, 70 m','Zone valve 60 s, PRV acting 3 s, DN100 relief valve at 70 m'],
 ['60 s closure, PRV acting 3 s, relief valve DN150 at the zone valve, 70 m','Zone valve 60 s, PRV acting 3 s, DN150 relief valve at 70 m']];
const PR={};D.prv.forEach(r=>PR[r.case]=r);
const zmax=r=>Math.max(r.d_max,r.z_max);
document.getElementById('prvTbl').innerHTML=ROWS.map(([k,n])=>{const r=PR[k];const z=zmax(r);return `<tr><td>${n}</td><td>${r.u_max.toFixed(1)}</td><td${z>100?' style="color:#b91c1c;font-weight:600"':''}>${z.toFixed(1)}</td></tr>`;}).join('');
const sP=document.getElementById('sPrv');
sP.innerHTML=D.prvh.map((c,k)=>`<option value="${k}">${PN[c.label]}</option>`).join('');
const pc=new Chart(document.getElementById('prvChart'),{type:'line',
  data:{datasets:[{label:'Upstream of the PRV',data:[],borderColor:'#c2410c',borderWidth:1.6,pointRadius:0,yAxisID:'y'},
                  {label:'Downstream of the PRV',data:[],borderColor:'#7c3aed',borderWidth:1.6,pointRadius:0,yAxisID:'y'},
                  {label:'At the zone valve',data:[],borderColor:'#1d4ed8',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
                  {label:'Zone class',data:[],borderColor:'#b91c1c',borderDash:[2,3],borderWidth:1.2,pointRadius:0,yAxisID:'y'},
                  {label:'PRV opening, %',data:[],borderColor:'#0f766e',borderDash:[5,3],borderWidth:1.4,pointRadius:0,yAxisID:'y2'},
                  {label:'Zone valve opening, %',data:[],borderColor:'#64748b',borderDash:[5,3],borderWidth:1.4,pointRadius:0,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',min:0,max:150,...AX,title:{display:true,text:'Time, s (zone valve starts to close at 1 s)',font:TTL}},
            y:{...AX,min:0,max:300,title:{display:true,text:'Pressure head, m',font:TTL}},
            y2:{...AX,position:'right',min:0,max:100,grid:{drawOnChartArea:false},title:{display:true,text:'Opening, %',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}}}}});
function updP(){const c=D.prvh[+sP.value];const T=c.label.startsWith('Two-stage')?400:150;
  const f=(a)=>c.t.map((t,k)=>({x:t,y:a[k]})).filter(p=>p.x<=T);
  pc.data.datasets[0].data=f(c.U);pc.data.datasets[1].data=f(c.D);pc.data.datasets[2].data=f(c.Z);
  pc.data.datasets[3].data=[{x:0,y:100},{x:T,y:100}];
  pc.data.datasets[4].data=f(c.prv.map(v=>v*100));pc.data.datasets[5].data=f(c.zv.map(v=>v*100));
  pc.options.scales.x.max=T;pc.update('none');
  document.getElementById('pU').innerHTML=c.u_max.toFixed(1)+' <small>m</small>';
  document.getElementById('pZ').innerHTML=c.z_max.toFixed(1)+' <small>m</small>';
  document.getElementById('pOk').innerHTML=c.z_max>100?'<span style="color:#b91c1c">exceeded</span>':'<span style="color:#15803d">within</span>';}
sP.addEventListener('input',updP);updP();
window.addEventListener('load',function(){try{[fc,pc].forEach(c=>c.resize());}catch(e){}});
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>AWWA. <em>Manual M44: Distribution Valves: Selection, Installation, Field Testing, and Maintenance</em>. American Water Works Association.</li>
  <li>ISA-75.01.01 / IEC 60534-2-1. <em>Flow equations for sizing control valves</em>: Cv, Kv and inherent characteristics.</li>
  <li>Abokhatwa, M. <em>Surge protection design series</em>, abokhatwa.com, 2026: the series network code (net_moc) used for the checks.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993: valve closure and effective closure time.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004: control valves in transients.</li>
  <li>SurgeSpace manual: elements (control valves) and operations, <a href="https://surgespace.engspace.app/">surgespace.engspace.app</a>.</li>
  <li>Bentley Systems. <em>OpenFlows HAMMER</em> documentation: control valves and throttle control valves in transient analysis.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#ControlValve #FCV #PRV #PressureReducingValve #FlowControlValve #PilotValve #EffectiveClosure #ReliefValve #PumpTrip #SurgeAnalysis #WaterHammer #SurgeSpace #BentleyHAMMER #TransmissionMain</div>
"""

import json, os
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'surgespace', 'data', 'control-valves.json')))
CHARTS = CHARTS.replace('__DATA__', json.dumps(_D, separators=(',', ':')))

SPEC = dict(
    slug='control-valve-transients-hammer', cat='surge', mins=12, rewrite=True,
    date_iso='2026-04-01', date_mod='2026-12-10', date_human='Updated December 2026', date_ar='ديسمبر 2026',
    title='FCVs and PRVs in a Surge Run: Locked, Acting or Closing',
    reg_title='FCVs and PRVs in a Surge Run: Locked, Acting or Closing',
    reg_tag='Surge Analysis · Control Valves · FCV and PRV',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Control Valves &middot; FCV and PRV',
    desc='How to model a flow control valve and a pressure reducing valve in a surge study: locked, acting with pilot lag, or closing on power failure. Two worked cases in SurgeSpace, checked by a second method of characteristics code.',
    og_desc='An acting FCV raised the return peak on a rising main by 11 m. A PRV let 233-268 m into a 100 m class zone when the zone valve closed in 5 to 60 s, locked or acting; a two-stage closure with an acting PRV held it to 57 m. Why a 60 s closure behind a throttle acts like a 1 s closure.',
    ld_desc='FCVs and PRVs in a surge study: locked, acting and closing behaviour, effective closure time behind a throttle, and protecting a PRV zone.',
    img_alt='A large pilot-operated control valve between two butterfly valves in a concrete chamber on a water transmission main',
    en_tag='Surge Analysis &middot; Control Valves &middot; FCV and PRV',
    en_title='FCVs and PRVs in a Surge Run: Locked, Acting or Closing',
    en_excerpt='An acting FCV raised the return peak on a rising main by 11 m. A PRV let <strong>233&ndash;268 m</strong> into a 100 m class zone when the zone valve closed in 5 to 60 s, locked or acting; a two-stage closure with an acting PRV held it to <strong>57 m</strong>.',
    en_search='control valve FCV PRV flow control valve pressure reducing valve pilot lag response time locked acting power failure closure effective closure time zone valve relief valve TCV surge SurgeSpace HAMMER',
    ar_title='صمامات التحكم في التدفق وخفض الضغط في تحليل الطرق المائي: مثبتة أم فاعلة أم مغلقة',
    ar_excerpt='رفع صمام التحكم في التدفق الفاعل ذروة الموجة الراجعة على خط صاعد بمقدار ١٠ م. وأدخل صمام خفض الضغط <strong>٢٥٨–٢٦٨ م</strong> إلى منطقة فئتها ١٠٠ م عند إغلاق صمام المنطقة في ٥ إلى ٦٠ ث، مثبتاً كان أم فاعلاً، وحدّها صمام تنفيس DN150 عند صمام المنطقة بـ <strong>٧٩ م</strong>.',
    ar_search='صمام تحكم في التدفق صمام خفض الضغط زمن الاستجابة تأخر الدليل إغلاق عند انقطاع الكهرباء زمن الإغلاق الفعلي صمام تنفيس الطرق المائي FCV PRV',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
