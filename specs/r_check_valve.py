# -*- coding: utf-8 -*-
# Rewrite of check-valve-hammer.html (April 2026 post), December 2026.
# Data: specs/surgespace/data/check-valve.json (SurgeSpace runs, extract.py) and specs/surge_data/check_valve_ode.py.
BODY = r"""
<p class="lead">A check valve slams when the flow through it reverses before the disc reaches its seat: the disc meets a reverse current and stops it at once. How fast that reverse current builds up is set by the system, through the deceleration of the flow; how much of it the valve lets through is set by the valve, through its <strong>dynamic characteristic</strong>. On a station of three pumps feeding the 12&nbsp;km reference main, one pump tripping while the other two run reverses its flow <strong>0.33&nbsp;s</strong> after the trip. A swing check valve then closes against <strong>1.03&nbsp;m/s</strong> of reverse flow, a nozzle check valve against <strong>0.10&nbsp;m/s</strong>: a spike of about 105&nbsp;m against 10&nbsp;m in the pump&rsquo;s own discharge pipe. Add the surge vessel that protects the main and the reversal comes faster still. This article shows how to read the characteristic, where the deceleration comes from, and what to write in the data sheet.</p>

<h2 id="slam">1 &middot; What a slam is</h2>
<p>A pump&rsquo;s non-return valve should close as the forward flow stops. A real disc has mass and travel and is pushed shut by the reversing flow itself, so it lags. While it travels, the flow reverses and accelerates backwards through the closing valve. When the disc lands it stops that reverse velocity \(V_R\) in an instant, and the pipe on its downstream side sees a Joukowsky rise [1][2]:</p>
<div class="eq">\[ \Delta H_{spool} \approx \frac{a\,V_R}{g}, \qquad \Delta H_{header} = \frac{Q_R}{Y_{header}}, \qquad Q_R = V_R\,A_{valve} \]</div>
<p>The first is the spike in the short discharge pipe between the valve and the header, lasting the time a wave takes to cross that pipe and back. It is what bangs the valve, the bolting and the supports. The second is what the header and the main see: the reverse flow \(Q_R\) stopped against the admittance of everything connected to the header, the main (\(gA/a\)) and the pumps still running (the slope of their curves). Both grow with \(V_R\), and \(V_R\) is the number the surge model has to produce.</p>

<h2 id="characteristic">2 &middot; The dynamic characteristic</h2>
<p>Thorley and Provoost showed that for a given valve the reverse velocity at closure depends almost only on how fast the forward flow was decelerating when it passed through zero [1][3]. Manufacturers who test their valves publish this as a curve of \(V_R\) against the deceleration \(dV/dt\), measured in the valve bore. A quick valve (a short stroke, a light disc, a spring, as in a nozzle or axial-flow check valve) has a low curve; a swing check valve with a heavy disc and a long arc of travel has a high one; tilting-disc valves sit between [3][4].</p>
<p>The curves below are illustrative, of the shape and order published for each type. For design, use the curve of the valve being bought, measured in the size being bought.</p>

<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Reverse velocity at closure against deceleration</div>
    <div class="fsub">Illustrative dynamic characteristics of a swing, a tilting-disc and a nozzle check valve (log scales). The bands mark the decelerations computed for the three events of section 3 on the same station. Readouts for the deceleration chosen: \(V_R\), the spike \(aV_R/g\) in the pump&rsquo;s DN400 discharge pipe (\(a\) = 1,000&nbsp;m/s) and the jump at this station&rsquo;s header (9.4&nbsp;m per m/s stopped).</div>
  </div>
  <div class="chart-box"><canvas id="dynChart"></canvas></div>
  <div class="controls">
    <div class="ctrl">
      <label>Deceleration at reversal <span id="vDec">6.0 m/s&sup2;</span></label>
      <input type="range" id="sDec" min="-0.3" max="1.3" value="0.778" step="0.01">
      <div class="hint">0.5 to 20&nbsp;m/s&sup2;, in the valve bore.</div>
    </div>
  </div>
  <div class="readout">
    <div class="cell"><div class="k">Swing: V<sub>R</sub> / spike / header</div><div class="v" id="rSw" style="font-size:16px;">&ndash;</div></div>
    <div class="cell"><div class="k">Tilting disc</div><div class="v" id="rTd" style="font-size:16px;">&ndash;</div></div>
    <div class="cell"><div class="k">Nozzle</div><div class="v" id="rNz" style="font-size:16px;">&ndash;</div></div>
  </div>
</div>
<p class="fig-note">The spike is an upper bound for a discharge pipe long enough to carry it; on a very short spool it is cut by the reflection from the header. The header jump uses this station&rsquo;s admittance: the DN800 main plus two pumps still running.</p>

<h2 id="decel">3 &middot; The deceleration comes from the system</h2>
<p>The same valve slams hard on one event and not at all on another, because the deceleration is a property of the event. Take a station of three equal pumps, each 233&nbsp;L/s at 80&nbsp;m (100&nbsp;m shut-off), each with a DN400 discharge and its own check valve, feeding the reference main: 12&nbsp;km of DN800, \(a\) = 1,050&nbsp;m/s, 44.8&nbsp;m at the far reservoir [5]. Three events, each computed in SurgeSpace with the check valve modelled by its dynamic characteristic:</p>
<ul class="clean">
  <li><strong>One pump trips, two run on.</strong> The header is held up by the running pumps, so the tripped pump, losing speed, soon cannot deliver against it. Its flow reverses <strong>0.33&nbsp;s</strong> after the trip at a deceleration of about <strong>5 to 6.5&nbsp;m/s&sup2;</strong>. This is the classic slam case of parallel pumps.</li>
  <li><strong>Power failure, all three trip, no protection.</strong> The pumps and the column slow down together; the main drains towards the reservoir and the flow at the pump reverses only after <strong>24&nbsp;s</strong>, at about <strong>1.2&nbsp;m/s&sup2;</strong>. Every valve type closes gently.</li>
  <li><strong>Power failure with the series surge vessel</strong> (20&nbsp;m&sup3;, 3.5&nbsp;m&sup3; of gas) at the header. The vessel holds the header near its steady head while the pumps run down, so they lose the ability to deliver within a fraction of a second: reversal <strong>0.22&nbsp;s</strong> after the trip at <strong>8 to 12&nbsp;m/s&sup2;</strong>. The device that protects the main makes the check valves work hardest [2][6].</li>
</ul>

<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Flow through the tripped pump&rsquo;s check valve, and the header head</div>
    <div class="fsub">SurgeSpace, 5&nbsp;ms time step, frames every 0.02&ndash;0.04&nbsp;s. Velocity in the DN400 valve bore (left axis, negative = reverse) and pressure head at the header (right axis). The trip is at 1&nbsp;s.</div>
  </div>
  <div class="chart-box"><canvas id="hisChart"></canvas></div>
  <div class="controls">
    <div class="ctrl">
      <label>Event</label>
      <select id="sEv">
        <option value="one" selected>One pump of three trips</option>
        <option value="all">Power failure, no protection</option>
        <option value="vessel">Power failure with the vessel</option>
      </select>
    </div>
    <div class="ctrl">
      <label>Check valve</label>
      <select id="sVa">
        <option value="ideal">Ideal (closes at zero flow)</option>
        <option value="swing" selected>Swing</option>
        <option value="tilting">Tilting disc</option>
        <option value="nozzle">Nozzle</option>
      </select>
    </div>
  </div>
  <div class="readout">
    <div class="cell"><div class="k">Flow reverses</div><div class="v" id="rRev">&ndash;</div></div>
    <div class="cell"><div class="k">V<sub>R</sub> at closure</div><div class="v" id="rVr">&ndash;</div></div>
    <div class="cell"><div class="k">Spike aV<sub>R</sub>/g</div><div class="v" id="rSp">&ndash;</div></div>
    <div class="cell"><div class="k">Lowest head on the line</div><div class="v" id="rLm">&ndash;</div></div>
  </div>
</div>
<p class="fig-note">One pump of three: swing 1.03&nbsp;m/s, tilting disc 0.53&nbsp;m/s, nozzle 0.10&nbsp;m/s. Power failure without protection: 0.15, 0.07 and 0.01&nbsp;m/s. With the vessel: 1.62, 0.84 and 0.22&nbsp;m/s. With the vessel the header jump stays under 5&nbsp;m because the vessel beside it absorbs it, but the swing valve&rsquo;s reverse flow drains the vessel enough to take the line minimum to +2.3&nbsp;m, below the +3.0&nbsp;m criterion that the ideal valve meets with +5.0&nbsp;m.</p>

<p>Two things follow. First, the slam study is about the events with a <em>fast</em> reversal, which are often not the power failure that governs the rest of the surge study: a single pump tripping, and any trip with a vessel at the station. Second, the reverse flow a slow valve lets through is water taken from the main or the vessel; it lowers the minimum as well as producing the spike.</p>

<h2 id="check">4 &middot; Checking the model</h2>
<p>The parallel-pump trip can be checked by hand. Until the first reflection returns from the reservoir (2L/a = 22.9&nbsp;s) the main acts on the header as a fixed impedance \(B = a/gA\) = 212.8&nbsp;s/m&sup2;. With the two running pumps on their curves, the tripped pump running down with a radial-pump torque (45&nbsp;% of the duty power at zero flow) and \(I\) = 9.62&nbsp;kg&middot;m&sup2; each (SurgeSpace&rsquo;s estimate for a 228&nbsp;kW, 1,480&nbsp;rpm set), a small ODE gives the reversal; the header admittance gives the jump [1][7].</p>
<div class="tbl-wrap"><table>
  <caption>One pump of three trips: SurgeSpace against the hand model</caption>
  <thead><tr><th>Quantity</th><th>SurgeSpace</th><th>Hand model (ODE + admittance)</th></tr></thead>
  <tbody>
    <tr><td>Flow reverses, after the trip</td><td>0.33&nbsp;s</td><td>0.34&nbsp;s</td></tr>
    <tr><td>Header head at reversal</td><td>69.1&nbsp;m</td><td>69.1&nbsp;m (the two-pump operating point)</td></tr>
    <tr><td>Deceleration at reversal, DN400 bore</td><td>5.0&ndash;6.5&nbsp;m/s&sup2;</td><td>4.9&nbsp;m/s&sup2;</td></tr>
    <tr><td>Header jump, swing valve (V<sub>R</sub> = 1.03&nbsp;m/s)</td><td>9.5&nbsp;m</td><td>9.7&nbsp;m</td></tr>
  </tbody>
</table></div>
<p>The reversal time and the jump agree. The deceleration differs by up to a quarter because the two models describe the pump&rsquo;s torque near zero flow differently, and that difference moves \(V_R\) by about 0.1&nbsp;m/s on the swing valve. That is the honest uncertainty of a slam prediction made with generic pump data; a four-quadrant curve of the actual pump narrows it.</p>

<h2 id="datasheet">5 &middot; From the model to the data sheet</h2>
<p>The April version of this article argued that a check-valve setting in the model is a procurement decision. The dynamic characteristic is how to make that decision with numbers:</p>
<ol>
  <li><strong>Find the governing deceleration</strong> from the surge model: run every event with a fast reversal (one pump tripping with the others running, the power failure with the vessel, a pump stopping against a closed-loop header) and read the deceleration at reversal at each pump.</li>
  <li><strong>Set the allowable reverse velocity</strong> from what the discharge pipe and the header can take: the spike \(aV_R/g\) against the pipe class and the jump against the header&rsquo;s limits.</li>
  <li><strong>Ask for the curve.</strong> The data sheet asks for the manufacturer&rsquo;s tested dynamic characteristic (\(V_R\) against \(dV/dt\)) for the size offered, and states that \(V_R\) at the design deceleration shall not exceed the allowable.</li>
  <li><strong>Choose the type to suit.</strong> At 6&nbsp;m/s&sup2; and an allowable of, say, 0.3&nbsp;m/s, only the nozzle valve passes. Swing valves with lever and weight or with a spring close faster than plain ones; a dashpot that slows the last part of the stroke reduces the slam only if it acts after the flow has nearly stopped [3][4].</li>
  <li><strong>Re-run with the chosen valve&rsquo;s curve.</strong> The reverse flow it lets through changes the minimum (section 3), so the protection check is repeated with the real valve.</li>
</ol>
<p>Cracking pressure, head loss and closing time still belong in the data sheet; they set energy use and how the valve behaves at low flow, but they do not predict a slam. Where a model accepts only a closing delay, the curve can be turned into one for the design event: the reverse velocity builds at roughly the same deceleration, so a delay of \(V_R/(dV/dt)\) reproduces it, 0.17&nbsp;s for the swing valve at 6&nbsp;m/s&sup2;.</p>

<h2 id="software">6 &middot; Modelling it in SurgeSpace and in Bentley HAMMER</h2>
<p><strong>SurgeSpace.</strong> Select the pump (or the valve, or the pipe carrying the check valve), open <strong>Properties</strong>, set the non-return valve to <em>dynamic</em> and paste the curve as pairs of deceleration and reverse velocity. <em>Delay</em> and <em>reverse velocity</em> modes cover valves with no curve. Every slam is listed in the run&rsquo;s design checks with its time and the reverse velocity stopped. Mind the time step: SurgeSpace chooses it from the pipes and the valve strokes, at most 0.05&nbsp;s, which is coarse for a reversal 0.3&nbsp;s after a trip. A short pipe at the header, or any valve operation with a short stroke, brings it down; this study used 5&nbsp;ms and checked that halving it changed \(V_R\) by less than 0.01&nbsp;m/s.</p>
<p><strong>Bentley HAMMER.</strong> Each pump carries a check valve, and a separate check valve element can be placed on the discharge. Enter the valve&rsquo;s closing behaviour as the program asks for it (a closing time and, where offered, a delay or a reverse-velocity setting), converting the manufacturer&rsquo;s curve at the design deceleration as above. Run the single-pump trip as its own scenario, with the other pumps running [8].</p>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="pump-trip-data-inertia-specific-speed.html">Pump data for a pump trip: inertia and four-quadrant curves</a>: why the torque near zero flow matters.</li>
    <li><a href="surge-vessel.html">Surge vessel design</a>: the vessel that speeds up the reversal.</li>
    <li><a href="booster-stations-series-surge.html">Booster stations in series</a>: another case where a pump stops against a held head.</li>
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
const LBL={size:10,family:FF};
const CV={swing:[[0.5,0.15],[1,0.25],[2,0.45],[5,0.9],[10,1.5],[20,2.4]],tilting:[[0.5,0.07],[1,0.12],[2,0.22],[5,0.45],[10,0.75],[20,1.2]],nozzle:[[0.5,0.01],[1,0.02],[2,0.04],[5,0.08],[10,0.14],[20,0.25]]};
const COL={swing:'#c2410c',tilting:'#7c3aed',nozzle:'#0f766e',ideal:'#64748b'};
const NAME={swing:'Swing',tilting:'Tilting disc',nozzle:'Nozzle',ideal:'Ideal'};
const interp=(c,x)=>{if(x<=c[0][0])return c[0][1];for(let i=1;i<c.length;i++)if(x<=c[i][0])return c[i-1][1]+(c[i][1]-c[i-1][1])*(x-c[i-1][0])/(c[i][0]-c[i-1][0]);return c[c.length-1][1];};
const JPM=D.ode.jump_per_mps;
/* ---------- chart 1: dynamic characteristics ---------- */
const band=(lo,hi,txt,col)=>({type:'box',xMin:lo,xMax:hi,backgroundColor:col,borderWidth:0,label:{display:true,content:txt,position:{x:'center',y:'start'},font:LBL,color:'#334155'}});
const dyn=new Chart(document.getElementById('dynChart'),{type:'line',
  data:{datasets:Object.keys(CV).map(k=>({label:NAME[k],data:CV[k].map(p=>({x:p[0],y:p[1]})),borderColor:COL[k],backgroundColor:COL[k],borderWidth:2,pointRadius:3,tension:0}))},
  options:{responsive:true,maintainAspectRatio:false,animation:false,
    scales:{x:{type:'logarithmic',min:0.5,max:20,...AX,title:{display:true,text:'Deceleration at reversal, m/s²',font:TTL},ticks:{...AX.ticks,callback:v=>[0.5,1,2,5,10,20].includes(+v)?v:''}},
            y:{type:'logarithmic',min:0.01,max:3,...AX,title:{display:true,text:'Reverse velocity at closure V_R, m/s',font:TTL},ticks:{...AX.ticks,callback:v=>[0.01,0.02,0.05,0.1,0.2,0.5,1,2].includes(+v)?v:''}}},
    plugins:{legend:{labels:{font:LEGF}},annotation:{annotations:{
      b1:band(1.1,1.3,'power failure','rgba(100,116,139,0.10)'),
      b2:band(4.9,6.5,'one pump of three','rgba(194,65,12,0.10)'),
      b3:band(7.7,11.7,'with vessel','rgba(15,118,110,0.10)'),
      cur:{type:'line',xMin:6,xMax:6,borderColor:'#0f172a',borderWidth:1.4,borderDash:[5,4]}}}}}});
const sDec=document.getElementById('sDec');
function upd1(){const d=Math.pow(10,+sDec.value);document.getElementById('vDec').textContent=d.toFixed(d<2?2:1)+' m/s²';
  dyn.options.plugins.annotation.annotations.cur.xMin=d;dyn.options.plugins.annotation.annotations.cur.xMax=d;dyn.update('none');
  const cell=k=>{const v=interp(CV[k],d);return v.toFixed(2)+' <small>m/s</small> &middot; '+(1000*v/9.81).toFixed(0)+' <small>m</small> &middot; '+(v*JPM).toFixed(1)+' <small>m</small>';};
  document.getElementById('rSw').innerHTML=cell('swing');document.getElementById('rTd').innerHTML=cell('tilting');document.getElementById('rNz').innerHTML=cell('nozzle');}
sDec.addEventListener('input',upd1);upd1();
/* ---------- chart 2: histories ---------- */
const his=new Chart(document.getElementById('hisChart'),{type:'line',
  data:{datasets:[{label:'Velocity in the valve bore',data:[],borderColor:'#1d4ed8',borderWidth:2,pointRadius:0,yAxisID:'y'},
                  {label:'Header pressure head',data:[],borderColor:'#c2410c',borderWidth:1.8,pointRadius:0,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{type:'linear',...AX,title:{display:true,text:'Time, s',font:TTL}},
            y:{...AX,position:'left',title:{display:true,text:'Velocity, m/s',font:TTL}},
            y2:{...AX,position:'right',grid:{drawOnChartArea:false},title:{display:true,text:'Pressure head, m',font:TTL}}},
    plugins:{legend:{labels:{font:LEGF}},annotation:{annotations:{z:{type:'line',yMin:0,yMax:0,yScaleID:'y',borderColor:'#94a3b8',borderWidth:1}}}}}});
const sEv=document.getElementById('sEv'), sVa=document.getElementById('sVa');
function upd2(){const c=D.cases[sEv.value+':'+sVa.value];
  his.data.datasets[0].data=c.t.map((t,k)=>({x:t,y:c.v[k]}));his.data.datasets[1].data=c.t.map((t,k)=>({x:t,y:c.ps[k]}));
  his.options.scales.x.min=sEv.value==='all'?0:0.5;his.options.scales.x.max=sEv.value==='all'?40:2.5;his.update('none');
  document.getElementById('rRev').innerHTML=(c.t_rev-1).toFixed(2)+' <small>s after the trip</small>';
  document.getElementById('rVr').innerHTML=sVa.value==='ideal'?'0 <small>(ideal)</small>':c.vr.toFixed(2)+' <small>m/s</small>';
  document.getElementById('rSp').innerHTML=(1000*c.vr/9.81).toFixed(0)+' <small>m</small>';
  document.getElementById('rLm').innerHTML=(c.line_min<0?'−':'+')+Math.abs(c.line_min).toFixed(1)+' <small>m</small>';}
[sEv,sVa].forEach(s=>s.addEventListener('input',upd2));upd2();
window.addEventListener('load',function(){try{[dyn,his].forEach(c=>c.resize());}catch(e){}});
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004: check valve behaviour, reverse velocity and slam.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993: pump and check valve boundary conditions.</li>
  <li>Provoost, G.A. &ldquo;A critical analysis to determine dynamic characteristics of non-return valves.&rdquo; <em>4th International Conference on Pressure Surges</em>, BHRA, 1983.</li>
  <li>Ballun, J.V. &ldquo;A methodology for predicting check valve slam.&rdquo; <em>Journal AWWA</em>, 99(3), 2007.</li>
  <li>Abokhatwa, M. <em>Surge protection design series</em>, abokhatwa.com, 2026: the reference main and its verified solvers.</li>
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005.</li>
  <li>Karassik, I.J., Messina, J.P., Cooper, P. &amp; Heald, C.C. <em>Pump Handbook</em>, 4th ed. McGraw-Hill, 2008: torque and power of radial pumps at part flow.</li>
  <li>Bentley Systems. <em>OpenFlows HAMMER</em> documentation: pumps, check valves and transient scenarios.</li>
  <li>AWWA C508. <em>Swing-Check Valves for Waterworks Service</em>; and EN 16767, <em>Industrial valves: steel and cast iron check valves</em>.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#CheckValve #CheckValveSlam #NonReturnValve #DynamicCharacteristic #ReverseVelocity #PumpTrip #ParallelPumps #SurgeVessel #SurgeAnalysis #WaterHammer #SurgeSpace #BentleyHAMMER #Procurement #PumpStation</div>
"""

import json, os
_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'surgespace', 'data', 'check-valve.json')))
CHARTS = CHARTS.replace('__DATA__', json.dumps(_D, separators=(',', ':')))

SPEC = dict(
    slug='check-valve-hammer', cat='surge', mins=12, rewrite=True,
    date_iso='2026-04-01', date_mod='2026-12-10', date_human='Updated December 2026', date_ar='ديسمبر 2026',
    title='Check Valve Slam: The Dynamic Characteristic, from the Surge Model to the Data Sheet',
    reg_title='Check Valve Slam: The Dynamic Characteristic, from the Surge Model to the Data Sheet',
    reg_tag='Surge Analysis · Check Valve · Procurement',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Check Valve &middot; Procurement',
    desc='How to predict check valve slam: the dynamic characteristic (reverse velocity against deceleration), why the deceleration comes from the event and not the valve, worked on a three-pump station with SurgeSpace and a hand check, and what to write in the data sheet.',
    og_desc='One pump of three trips: the flow reverses 0.33 s later. A swing check valve closes against 1.03 m/s of reverse flow, a nozzle valve against 0.10 m/s. With a surge vessel the reversal is faster still. Reading the dynamic characteristic, and what to put in the data sheet.',
    ld_desc='Check valve slam predicted from the dynamic characteristic, on a three-pump station feeding a 12 km main, with SurgeSpace runs, a hand check and data-sheet requirements.',
    img_alt='A large check valve on a pump discharge header in a pump station, with its disc visible through a cut-away',
    en_tag='Surge Analysis &middot; Check Valve &middot; Procurement',
    en_title='Check Valve Slam: The Dynamic Characteristic, from the Surge Model to the Data Sheet',
    en_excerpt='One pump of three trips and its flow reverses <strong>0.33 s</strong> later. A swing check valve then closes against <strong>1.03 m/s</strong> of reverse flow, a nozzle valve against 0.10 m/s. How to read the dynamic characteristic, why a surge vessel makes it worse, and what to write in the data sheet.',
    en_search='check valve slam non-return valve dynamic characteristic reverse velocity deceleration swing check tilting disc nozzle check parallel pumps pump trip surge vessel data sheet procurement SurgeSpace HAMMER',
    ar_title='انغلاق صمام عدم الرجوع بعنف: الخاصية الديناميكية من نموذج الطرق المائي إلى ورقة المواصفات',
    ar_excerpt='عند توقف مضخة واحدة من ثلاث ينعكس التدفق خلالها بعد <strong>٠٫٣٣ ثانية</strong>. يغلق الصمام المتأرجح على سرعة عكسية قدرها <strong>١٫٠٣ م/ث</strong> والصمام الفوهي على ٠٫١٠ م/ث. كيف تقرأ الخاصية الديناميكية، ولماذا يزيد وعاء التضاغط الأمر سوءاً، وما الذي يُكتب في ورقة المواصفات.',
    ar_search='صمام عدم الرجوع انغلاق عنيف الخاصية الديناميكية السرعة العكسية التباطؤ صمام متأرجح صمام فوهي مضخات على التوازي توقف المضخة وعاء التضاغط المواصفات check valve slam',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
