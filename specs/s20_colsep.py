# -*- coding: utf-8 -*-
# Column separation and cavity collapse on the reference main. December 2026.
# Data: SurgeSpace engine runs (specs/surgespace/data/colsep.ts -> colsep.json) and the clean-room DVCM/DGCM check
# (specs/surge_data/colsep_check.py -> colsep_check.json). Two-way and one-way collapse: specs/surge_data/collapse_wave.py -> collapse_wave.json.
import json, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'colsep.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'colsep_check.json')))
R = {r['label']: r for r in _S['runs']}
_W = json.load(open(os.path.join(_H, 'surge_data', 'collapse_wave.json')))
WH, WP = _W['hill'], _W['pump']
D0, NC, G5 = R['default'], R['no column separation'], R['gas 0.00001']

BODY = r"""
<p class="lead">Stop the pumps of the series reference main at once and the head at the pump tries to fall by a&middot;v/g = <strong>149.1&nbsp;m</strong>, from 85.0&nbsp;m to &minus;64&nbsp;m. Water cannot hold that: at about &minus;10&nbsp;m it boils, and the column leaves a cavity behind it. The cavity grows for close to a minute, closes, and the collapse sends the highest head of the whole event along the main: <strong>__P0__&nbsp;m</strong> in SurgeSpace, <strong>__DV__&nbsp;m</strong> with a vapour cavity model, against a 136&nbsp;m pipe class. That spread is the subject of this article: where it comes from, and why a design should not depend on which end of it is right.</p>

<h2 id="timeline">1 &middot; What the line does after the stop</h2>
<p>The load case is the one of the series: the pump stops and the station outlet valve closes in 0.5&nbsp;s, so nothing passes the station. The chart follows the pressure head at the pump end.</p>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Pressure head at the pump end after the station stops</div>
    <div class="fsub">SurgeSpace (gas cavity model, free gas 1e-7, unsteady friction), the same run with free gas 1e-5, the same run with column separation turned off, and the clean-room vapour cavity model of the series (quasi-steady friction). Time from the stop.</div>
  </div>
  <div class="chart-box" style="height:360px;"><canvas id="hChart"></canvas></div>
</div>
<ol>
  <li><strong>Within a second</strong> the head reaches vapour pressure (&minus;10.1&nbsp;m) and the water separates from the closed valve.</li>
  <li><strong>For about 50 seconds</strong> the column keeps moving away from the pump, slowed by friction and the 44.8&nbsp;m delivery level, and the cavity grows to <strong>__CAV__&nbsp;m&sup3;</strong> (__CAVI__&nbsp;m&sup3; in the clean-room model).</li>
  <li><strong>The column comes back</strong> and the cavity closes about __TC__&nbsp;s after the stop (__TCI__&nbsp;s in the clean-room model).</li>
  <li><strong>One wave return later</strong> (2L/a = 22.9&nbsp;s) the highest head arrives: __P0__&nbsp;m at __TP__&nbsp;s. A second, smaller cavity follows.</li>
</ol>
<p>The dashed line is what a model without column separation says: a minimum of <strong>__NCMIN__&nbsp;m</strong>, which water cannot carry, and a maximum of __NCMAX__&nbsp;m half a minute earlier. The clean-room code gives __LMIN__ and __LMAX__&nbsp;m for the same case. A model with no cavity model can be useful as a check of the grid and the boundaries, but none of its numbers below vapour, and none after the first one, describe the pipe.</p>

<h2 id="drawing">2 &middot; Reading cavities on the drawing</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Along the main: envelopes and the largest cavity at each point</div>
    <div class="fsub">SurgeSpace, default settings. Pressure heads (the main is level at 0&nbsp;m). Bars, right axis (log scale): the largest gas or vapour pocket seen at each computing point during the run.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="pChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The minimum line sits on vapour</strong> for __NVAP__ of the __NPTS__ computing points: the downsurge reaches every part of the main except the last __XV__&nbsp;m at the reservoir.</li>
  <li><strong>The large cavity is at the pump</strong> (__CAV__&nbsp;m&sup3;). Pockets of 10&nbsp;litres or more form in the first __X10__&nbsp;km, and smaller ones along almost the whole line. On the SurgeSpace drawing they are the bubbles that appear during <strong>Play</strong>.</li>
  <li><strong>The maximum line is above the 136&nbsp;m class for the first __XCL__&nbsp;km.</strong> The collapse peak is a line-wide event, not a local one at the pump.</li>
</ul>
<p>A cavity at a high point or a knee is the usual case in practice; on this level main it is the pump end, where the downsurge starts. The reading is the same in both: where the minimum line meets vapour, a cavity forms, and its collapse decides the maximum line. What changes is the way the wave leaves.</p>

<h3 id="two-ways">Two ways from a hill, one way from the pump</h3>
<ul class="clean">
  <li><strong>On a hill</strong> there is water on both sides of the cavity. When the two columns meet, the head jumps by <strong>a&middot;&Delta;v/2g</strong>, where &Delta;v is the speed at which they meet. The jump leaves both ways at the wave speed. The head line takes the shape of an upside-down U with steep sides, and it gets 2.1&nbsp;km wider every second.</li>
  <li><strong>At a closed pump or valve</strong> there is water on one side only. The jump is the full <strong>a&middot;&Delta;v/g</strong>, and the wave can only leave one way.</li>
</ul>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">The head line just after the cavity closes</div>
    <div class="fsub">Vapour cavity model, quasi-steady friction, wave speed 1,050&nbsp;m/s. First chart: the same main with a 42&nbsp;m hill at half way, after a power failure, with the flooded sump still feeding the line. Second chart: the level main of this article after the station stop.</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:26px 20px;padding-top:14px;">
    <div><div style="font-weight:600;font-size:15px;line-height:1.35;margin:0;padding:0 22px;">Cavity on a hill: both ways</div><div class="chart-box" style="height:300px;"><canvas id="whChart"></canvas></div></div>
    <div><div style="font-weight:600;font-size:15px;line-height:1.35;margin:0;padding:0 22px;">Cavity at the pump: one way</div><div class="chart-box" style="height:300px;"><canvas id="wpChart"></canvas></div></div>
  </div>
</div>
<p>In the hill case the columns meet at __WDV__&nbsp;m/s and the head jumps __WJ__&nbsp;m. At the pump the column returns at __WPDV__&nbsp;m/s and the head jumps __WPJ__&nbsp;m, more than twice as much for almost the same speed.</p>
<div class="callout warn">
  <span class="lbl">Check the ends of the line too</span>
  <p>After the collapse the pressure head on the hill is only __WA__&nbsp;m, which looks harmless. The wave reaches the pump 5.7&nbsp;s later, meets the closed check valve and doubles: the pressure head there goes from __WB__ to __WC__&nbsp;m. As more waves add up it reaches <strong>__WPK__&nbsp;m</strong>, above the 136&nbsp;m class. To watch the same thing in slow motion, open problem 14 of the <a href="surge-benchmark.html#osb-14">Open Surge Benchmark</a>.</p>
</div>

<h2 id="range">3 &middot; Why the collapse peak is a range</h2>
<p>Before the collapse, every model agrees closely: the time the head reaches vapour, the length of the vapour line, the size of the cavity within about 12&nbsp;%. The peak after the collapse depends on three choices that are modelling assumptions, not data [1][2][3]:</p>
<div class="tbl-wrap"><table>
  <caption>Highest pressure head on the main after the station stops, by model</caption>
  <thead><tr><th>Model</th><th>Cavity</th><th>Friction</th><th>Highest (m)</th></tr></thead>
  <tbody>
    <tr><td>SurgeSpace, default</td><td>Gas, free gas 1e-7</td><td>Unsteady</td><td>__P0__</td></tr>
    <tr><td>SurgeSpace, time step 0.025&ndash;0.4&nbsp;s</td><td>Gas, 1e-7</td><td>Unsteady</td><td>__PUF__</td></tr>
    <tr><td>SurgeSpace, time step 0.025&ndash;0.4&nbsp;s</td><td>Gas, 1e-7</td><td>Quasi-steady</td><td>__PQS__</td></tr>
    <tr><td>SurgeSpace, free gas 1e-8 to 1e-4</td><td>Gas</td><td>Unsteady</td><td>__PGAS__</td></tr>
    <tr><td>Clean-room code, 30&ndash;480 reaches</td><td>Gas, 1e-7</td><td>Quasi-steady</td><td>__PDG__</td></tr>
    <tr><td>Clean-room code, 30&ndash;480 reaches</td><td>Vapour</td><td>Quasi-steady</td><td>__PDV__</td></tr>
    <tr><td>No column separation (for reference)</td><td>None</td><td>Unsteady</td><td>__NCMAX__ (minimum __NCMIN__)</td></tr>
  </tbody>
</table></div>
<ul class="clean">
  <li><strong>The cavity model.</strong> A vapour cavity model holds all the vapour in one pocket per computing point and closes it in one instant; the head rise at that instant is large. A gas cavity model keeps a trace of free gas in every pocket, so the closure is cushioned, and the peak is lower. Here that is the difference between about 190&nbsp;m and 154&ndash;168&nbsp;m.</li>
  <li><strong>Friction during the transient.</strong> Unsteady friction takes more energy out of the fast waves that follow a collapse than steady friction does. SurgeSpace&rsquo;s default puts the peak about 9&nbsp;m lower than the same run with quasi-steady friction.</li>
  <li><strong>Gas fraction and time step.</strong> More free gas, or a coarser grid, shifts the timing of the pockets that close together, and the peak moves by several metres in no fixed direction.</li>
</ul>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">The collapse peak against the time step</div>
    <div class="fsub">Highest pressure head on the main. SurgeSpace with a fixed time step (unsteady and quasi-steady friction), and the clean-room code with 30 to 480 reaches (gas and vapour cavity models, quasi-steady friction).</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="dtChart"></canvas></div>
</div>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">The collapse peak against the free gas fraction</div>
    <div class="fsub">Volume of free gas per volume of liquid at atmospheric pressure. SurgeSpace (unsteady friction) and the clean-room gas cavity model (quasi-steady friction, 120 reaches).</div>
  </div>
  <div class="chart-box" style="height:300px;"><canvas id="gChart"></canvas></div>
</div>
<p>The vapour cavity model is the one the series quoted since its first article (165&ndash;190&nbsp;m with the gas model beside it), and SurgeSpace sits at the lower end. Neither is wrong: laboratory tests show collapse peaks that both families of models can match with a suitable choice of gas content and friction, and neither predicts the timing of later pulses well [1][4]. For design, that is a reason to quote a range and not to choose a model.</p>

<h2 id="design">4 &middot; What to do with the range</h2>
<ol>
  <li><strong>Quote the peak as a range</strong> whenever the line reaches vapour: here 154&ndash;190&nbsp;m. Report the minimum and the cavity size beside it.</li>
  <li><strong>Do not use the low end to pass the pipe class.</strong> If the design passes only with one cavity model, it fails.</li>
  <li><strong>Prefer protection that prevents the cavity.</strong> With the series vessel the minimum is +4.9&nbsp;m and the maximum 116.9&nbsp;m; with no cavity, the cavity model and the gas fraction no longer matter. In SurgeSpace the vessel case gives 116.8&ndash;117.0&nbsp;m over the friction and gas settings above, and the series code 119.1&nbsp;m: a spread of about 2&nbsp;m in place of 36&nbsp;m.</li>
  <li><strong>If a cavity is accepted</strong> (a small one at a high point, behind an air valve), show that the peak with the vapour cavity model and quasi-steady friction is below the class, and that the pipe and joints can take the sub-atmospheric pressure.</li>
</ol>

<h2 id="programs">5 &middot; When two programs disagree</h2>
<p>When SurgeSpace, HAMMER or any other program give different collapse peaks for the same model, compare these settings first: the cavity model (vapour or gas, and the gas fraction), the transient friction model (steady, quasi-steady or unsteady), the time step and how the pipes were rounded to it, and the vapour pressure with the site elevation. In SurgeSpace the gas fraction and friction are in <strong>Analysis &rarr; Run Setup</strong>; in HAMMER the friction method is in the transient calculation options. Agreement before the collapse and disagreement after it is the expected pattern, not a sign that one model is broken (see <a href="hammer-transient-tips.html">HAMMER transient tips</a> and <a href="surge-model-time-step-convergence.html">time step and convergence</a>).</p>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="surge-sensitivity-uncertainty.html">Sensitivity and uncertainty</a>: bounding a surge result.</li>
    <li><a href="surge-vessel.html">Sizing the surge vessel</a>: the vessel that keeps this main out of vapour.</li>
    <li><a href="air-admission-networks.html">Air valves on a rising main</a>: admitting air instead of vapour, and its own slam.</li>
    <li><a href="surge-envelope-pipe-pressure-limits.html">Pressure limits</a>: what to compare the envelope with.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Bergant, A., Simpson, A.R. &amp; Tijsseling, A.S. &ldquo;Water hammer with column separation: a historical review.&rdquo; <em>Journal of Fluids and Structures</em>, 22(2), 2006.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
  <li>Wylie, E.B. &ldquo;Simulation of vaporous and gaseous cavitation.&rdquo; <em>Journal of Fluids Engineering</em>, 106(3), 1984.</li>
  <li>Simpson, A.R. &amp; Bergant, A. &ldquo;Numerical comparison of pipe-column-separation models.&rdquo; <em>Journal of Hydraulic Engineering</em>, 120(3), 1994.</li>
  <li>Brunone, B., Golia, U.M. &amp; Greco, M. &ldquo;Some remarks on the momentum equation for fast transients.&rdquo; <em>Proc. International Meeting on Hydraulic Transients with Column Separation</em>, IAHR, Valencia, 1991.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#ColumnSeparation #CavityCollapse #WaterHammer #VapourCavity #DGCM #DVCM #UnsteadyFriction #SurgeAnalysis #SurgeSpace #HAMMER #TransmissionMain</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.right-ctx.measureText(l).width-4,py-4);});ctx.restore();}});
const XY=(t,h,t0)=>t.map((x,i)=>({x:+(x-t0).toFixed(2),y:h[i]}));
new Chart(document.getElementById('hChart'),{type:'line',plugins:[hl([[136,'#b91c1c','Class 136 m'],[-10.1,'#64748b','Vapour']])],
  data:{datasets:[
    {label:'SurgeSpace, default',data:XY(D.h.t,D.h.d,1),borderColor:'#0f766e',borderWidth:2,pointRadius:0},
    {label:'SurgeSpace, free gas 1e-5',data:XY(D.h.t,D.h.g5,1),borderColor:'#5eead4',borderWidth:1.3,pointRadius:0},
    {label:'Clean-room, vapour cavity',data:D.h.dv.map((y,i)=>({x:+(i*D.h.dvdt).toFixed(2),y})),borderColor:'#c2410c',borderWidth:1.3,pointRadius:0},
    {label:'No column separation',data:XY(D.h.t,D.h.nc,1),borderColor:'#94a3b8',borderDash:[5,4],borderWidth:1.3,pointRadius:0}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:148,title:{display:true,text:'Time after the stop, s',font:TTL}},y:{...AX,min:-110,max:200,title:{display:true,text:'Pressure head at the pump, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at ${i.parsed.x.toFixed(1)} s`}}}}});
const P=D.p;
new Chart(document.getElementById('pChart'),{plugins:[hl([[136,'#b91c1c','Class 136 m'],[-10.1,'#64748b','Vapour']])],
  data:{labels:P.s.map(s=>(s/1000).toFixed(2)),datasets:[
    {type:'line',label:'Highest',data:P.hmax,borderColor:'#c2410c',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {type:'line',label:'Steady',data:P.s.map(s=>+(85-(85-44.8)*s/12000).toFixed(2)),borderColor:'#64748b',borderWidth:1,pointRadius:0,yAxisID:'y'},
    {type:'line',label:'Lowest',data:P.hmin,borderColor:'#0f766e',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {type:'bar',label:'Largest cavity, L',data:P.cav.map(v=>v>0?v:null),backgroundColor:'rgba(29,78,216,0.45)',barPercentage:1,categoryPercentage:1,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    scales:{x:{...AX,ticks:{...AX.ticks,maxTicksLimit:13,callback:function(v){const s=P.s[v];return s%1000<27?Math.round(s/1000):null;}},title:{display:true,text:'Station, km',font:TTL}},
      y:{...AX,min:-20,max:180,title:{display:true,text:'Pressure head, m',font:TTL}},
      y2:{type:'logarithmic',position:'right',min:1,max:10000,grid:{display:false},ticks:{font:{family:FF,size:11},callback:v=>[1,10,100,1000,10000].includes(v)?v:null},title:{display:true,text:'Cavity, L',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{title:(it)=>`${it[0].label} km`,label:(i)=>i.raw==null?null:`${i.dataset.label}: ${i.raw}`+(i.dataset.yAxisID==='y'?' m':'')}}}}});
/* the head line just before the cavity closes and 1, 2 and 4 s after: the widest is drawn first, so all three stay visible */
const wave=(id,w,at,both)=>{const X=w.x.map(v=>v/1000),line=(k)=>X.map((x,i)=>({x,y:w.h[k][i]}));
  const mk=(k,l,c)=>({label:l,data:line(k),borderColor:c,backgroundColor:'transparent',borderWidth:2,pointRadius:0,tension:0,fill:false});
  /* the water lifted by this wave: between its fronts, from the line before to the line after */
  const lift={id:'lift',beforeDatasetsDraw(ch){const {ctx,scales:{x,y}}=ch;ctx.save();ctx.globalAlpha=0.16;[[3,4],[2,2],[1,1]].forEach(([k,s])=>{const d=1.05*s,i=X.map((v,j)=>j).filter(j=>X[j]<=at+d+0.01&&X[j]>=(both?at-d-0.01:0));ctx.fillStyle=ch.data.datasets[k-1].borderColor;ctx.beginPath();i.forEach((j,n)=>ctx[n?'lineTo':'moveTo'](x.getPixelForValue(X[j]),y.getPixelForValue(w.h[k][j])));i.slice().reverse().forEach(j=>ctx.lineTo(x.getPixelForValue(X[j]),y.getPixelForValue(w.h[0][j])));ctx.fill();});ctx.restore();}};
  const arrows={id:'arrows',afterDatasetsDraw(ch){const {ctx,scales:{x,y}}=ch,py=y.getPixelForValue(both?112:124),p=x.getPixelForValue(at),col=getComputedStyle(document.documentElement).getPropertyValue('--text-primary').trim()||'#1e293b';ctx.save();ctx.strokeStyle=ctx.fillStyle=col;ctx.lineWidth=1.6;
    (both?[-1,1]:[1]).forEach(s=>{const a=p+s*10,b=p+s*Math.min(70,(x.right-x.left)*.2);ctx.beginPath();ctx.moveTo(a,py);ctx.lineTo(b,py);ctx.stroke();ctx.beginPath();ctx.moveTo(b+s*7,py);ctx.lineTo(b,py-4.5);ctx.lineTo(b,py+4.5);ctx.fill();});
    ctx.font='600 12px '+FF;ctx.textAlign=both?'center':'left';ctx.fillText(both?'1,050 m/s each way':'1,050 m/s',both?p:p+10,py-10);ctx.restore();}};
  new Chart(document.getElementById(id),{type:'line',plugins:[lift,arrows],
    data:{datasets:[mk(1,'1 s after','#c2410c'),mk(2,'2 s after','#0f766e'),mk(3,'4 s after','#1b4f72'),
      {label:'Just before',data:line(0),borderColor:'#64748b',borderDash:[5,4],borderWidth:1.5,pointRadius:0,fill:false},
      {label:'Pipe level',data:X.map((x,i)=>({x,y:w.z[i]})),borderColor:'#94a3b8',borderWidth:3,pointRadius:0,fill:false}]},
    options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'index',intersect:false},
      scales:{x:{...AX,type:'linear',min:0,max:12,ticks:{...AX.ticks,stepSize:3},title:{display:true,text:'Station, km',font:TTL}},y:{...AX,min:-20,max:140,ticks:{...AX.ticks,stepSize:20},title:{display:true,text:'Head, m',font:TTL}}},
      plugins:{legend:LEG,tooltip:{callbacks:{title:(it)=>`Station ${it[0].parsed.x.toFixed(1)} km`,label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m`}}}}});};
wave('whChart',D.wh,6,true);wave('wpChart',D.wp,0,false);
const dsDt=[['SurgeSpace, unsteady friction',D.dt.uf,'#0f766e',[]],['SurgeSpace, quasi-steady friction',D.dt.qs,'#5eead4',[]],['Clean-room, gas cavity',D.dt.dg,'#64748b',[4,3]],['Clean-room, vapour cavity',D.dt.dv,'#c2410c',[4,3]]];
new Chart(document.getElementById('dtChart'),{type:'line',
  data:{datasets:dsDt.map(([l,d,c,b])=>({label:l,data:d.map(([x,y])=>({x,y})),borderColor:c,backgroundColor:c,borderDash:b,borderWidth:2,pointRadius:3.5}))},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{...AX,type:'logarithmic',min:0.02,max:0.5,title:{display:true,text:'Time step, s (log scale)',font:TTL},ticks:{...AX.ticks,callback:v=>[0.025,0.05,0.1,0.2,0.4].some(q=>Math.abs(q-v)<1e-9)?v:null}},
      y:{...AX,min:140,max:200,title:{display:true,text:'Highest pressure head, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at ${i.parsed.x} s`}}}}});
new Chart(document.getElementById('gChart'),{type:'line',
  data:{datasets:[['SurgeSpace, unsteady friction',D.gas.ss,'#0f766e',[]],['Clean-room, gas cavity, quasi-steady',D.gas.dg,'#64748b',[4,3]]].map(([l,d,c,b])=>({label:l,data:d.map(([x,y])=>({x,y})),borderColor:c,backgroundColor:c,borderDash:b,borderWidth:2,pointRadius:3.5}))},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{...AX,type:'logarithmic',min:5e-9,max:2e-4,title:{display:true,text:'Free gas fraction (log scale)',font:TTL},ticks:{...AX.ticks,callback:v=>[1e-8,1e-7,1e-6,1e-5,1e-4].some(q=>Math.abs(q-v)/q<1e-6)?v.toExponential(0):null}},
      y:{...AX,min:140,max:180,title:{display:true,text:'Highest pressure head, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m`}}}}});
"""

# ---- numbers, all read from the two data files ----
r1 = lambda x: '%.1f' % x
def rng(vals): lo, hi = min(vals), max(vals); return '%.1f&ndash;%.1f' % (lo, hi)
h = D0['hist']; t, hh = h['t'], h['h']
def spans(t, H, thr=-9.5):
    out, s = [], None
    for ti, v in zip(t, H):
        if v < thr and s is None: s = ti
        if v >= thr and s is not None: out.append((s, ti)); s = None
    return out
sp = spans(t, hh)
tc = sp[0][1] - 1.0                                     # cavity closes (trip at t = 1 s)
dvh = _C['hist']['dvcm']; dvdt = dvh['dt'] * 8
dvt = [i * dvdt for i in range(len(dvh['p0']))]
tci = spans(dvt, dvh['p0'])[0][1]
prof = D0['profile']
nvap = sum(1 for v in prof['hmin'] if v < -9.5)
x10 = max(s for s, c in zip(prof['s'], prof['cav_L']) if c >= 10) / 1000
xcl = next(s for s, v in zip(prof['s'], prof['hmax']) if v < 136) / 1000
uf = [R['fixed dt %s' % d] for d in ('0.4', '0.2', '0.1', '0.05', '0.025')]
qs = [R['fixed dt %s qs' % d] for d in ('0.4', '0.2', '0.1', '0.05', '0.025')]
gas = [R['gas 1e-8'], D0, R['gas 0.000001'], G5, R['gas 0.0001']]
REPL = {
    '__P0__': r1(D0['max_m']), '__DV__': '%.0f' % max(g['dvcm_max'] for g in _C['grid']),
    '__CAV__': '%.1f' % (D0['cav_max_point_L'] / 1000), '__CAVI__': '%.1f' % (_C['grid'][2]['cav_total_L'] / 1000),
    '__TC__': '%.0f' % tc, '__TCI__': '%.0f' % tci, '__TP__': '%.0f' % (D0['t_max'] - 1.0),
    '__NCMIN__': r1(NC['min_m']).replace('-', '&minus;'), '__NCMAX__': r1(NC['max_m']),
    '__LMIN__': r1(_C['linear']['min']).replace('-', '&minus;'), '__LMAX__': r1(_C['linear']['max']),
    '__XV__': '%.0f' % (12000 - next(s for s, v in zip(prof['s'], prof['hmin']) if v > -9.5)), '__NVAP__': str(nvap), '__NPTS__': str(len(prof['s'])), '__X10__': '%.1f' % x10, '__XCL__': '%.1f' % xcl,
    '__PUF__': rng([r['max_m'] for r in uf]), '__PQS__': rng([r['max_m'] for r in qs]), '__PGAS__': rng([r['max_m'] for r in gas]),
    '__PDG__': rng([g['dgcm_max'] for g in _C['grid']]), '__PDV__': rng([g['dvcm_max'] for g in _C['grid']]),
}
REPL.update({'__WDV__': '%.2f' % WH['dv'], '__WJ__': r1(WH['jump']), '__WPDV__': '%.2f' % WP['dv'], '__WPJ__': r1(WP['jump']), '__WA__': '%.0f' % WH['after'], '__WB__': '%.0f' % (WH['pump_before'] - .01), '__WC__': '%.0f' % WH['pump_after'], '__WPK__': '%.0f' % WH['peak']})
for k, v in REPL.items(): BODY = BODY.replace(k, v)
step = lambda a, k: a[::k]
DATA = dict(
    h=dict(t=step(t, 2), d=step(hh, 2), g5=step(G5['hist']['h'], 2), nc=step(NC['hist']['h'], 2), dv=dvh['p0'], dvdt=round(dvdt, 4)),
    p=dict(s=prof['s'], hmax=prof['hmax'], hmin=prof['hmin'], cav=prof['cav_L']),
    dt=dict(uf=[[r['dt'], r['max_m']] for r in uf], qs=[[r['dt'], r['max_m']] for r in qs],
            dg=[[g['dt'], g['dgcm_max']] for g in _C['grid']], dv=[[g['dt'], g['dvcm_max']] for g in _C['grid']]),
    wh={k: WH[k] for k in 'xzh'}, wp={k: WP[k] for k in 'xzh'},
    gas=dict(ss=[[a, r['max_m']] for a, r in zip((1e-8, 1e-7, 1e-6, 1e-5, 1e-4), gas)], dg=[[g['alpha'], g['dgcm_max']] for g in _C['gas']]),
)
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='column-separation-cavity-collapse', cat='surge', mins=11,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Column Separation and Cavity Collapse: Why the Surge Peak Is a Range',
    reg_title='Column Separation and Cavity Collapse: Why the Surge Peak Is a Range',
    reg_tag='Surge Analysis · Column Separation',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Analysis &middot; Column Separation &middot; Cavity Models',
    desc='Column separation on a 12 km DN800 main: how the cavity forms and collapses, how to read it on the drawing, and why the collapse peak ranges from 154 to 190 m between gas and vapour cavity models, friction models, gas fractions and time steps.',
    og_desc='Stop a 12 km DN800 main at once and the pump end boils: a 6.4 m3 cavity forms, closes after about 50 s, and sends a peak of 154-190 m along the line, depending on the cavity model. Where the spread comes from, and how to design around it.',
    ld_desc='Column separation and cavity collapse in a water transmission main: timeline, cavities along the line, and the sensitivity of the collapse peak to the cavity model, friction, gas fraction and time step.',
    img_alt='A cutaway of a large flanged steel water pipe showing a vapour pocket above the water at its crown',
    en_tag='Surge Analysis &middot; Column Separation',
    en_title='Column Separation and Cavity Collapse: Why the Surge Peak Is a Range',
    en_excerpt='Stop a 12 km DN800 main at once and the pump end boils: a <strong>6.4 m&sup3;</strong> cavity forms and closes after about 50 s, and the collapse peak is <strong>154&ndash;190 m</strong> depending on the cavity model. Where the spread comes from, and how to design around it.',
    en_search='column separation cavity collapse vapour cavity water hammer DVCM DGCM gas fraction unsteady friction collapse peak transient pump trip vapour pressure SurgeSpace HAMMER',
    ar_title='انفصال العمود المائي وانهيار التجويف: لماذا تكون ذروة الطرق المائي مدى',
    ar_excerpt='أوقف خطًا بطول ١٢ كم وقطر ٨٠٠ مم فجأة فيغلي الماء عند المضخة: يتكون تجويف حجمه <strong>٦٫٤ م³</strong> وينغلق بعد نحو ٥٠ ثانية، وتبلغ ذروة الانهيار <strong>١٥٤–١٩٠ م</strong> حسب نموذج التجويف.',
    ar_search='انفصال العمود المائي انهيار التجويف الطرق المائي ضغط البخار نموذج التجويف الاحتكاك غير المستقر',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
