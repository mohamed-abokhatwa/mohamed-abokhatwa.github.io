# -*- coding: utf-8 -*-
# Surge anticipating valve against relief valve on a high-lift main. December 2026.
# Data: SurgeSpace engine (specs/surgespace/data/sav-data.js -> sav.json) and the clean-room MOC check
# (specs/surge_data/sav_check.py -> sav_check.json).
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'sav.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'sav_check.json')))
R = {r['case']: r for r in _S['rows']}
CAP = _S['caps']
V0 = 0.2002 / (math.pi * 0.25 ** 2); JOU = 1100 * V0 / 9.81; T2 = 2 * 3000 / 1100
P0 = CAP['none']['m0'][0]
SIZES = (50, 80, 100, 125, 150, 200, 250, 300)
sv = CAP['sav 150']; t = sv['t']; q = sv['sav']['flow']
SAVVOL = sum((q[i] + q[i + 1]) / 2 * (t[i + 1] - t[i]) for i in range(len(t) - 1)) / 1000
op = sv['sav']['opening']
opens = [t[i] for i in range(1, len(t)) if op[i] > 0 and op[i - 1] == 0]
CYC = (opens[-1] - opens[0]) / (len(opens) - 1) if len(opens) > 1 else 0

BODY = r"""
<p class="lead">On a high-lift main the danger of a pump stop is the return: the column falls back towards the pumps and, with the check valve shut, the head at the pump end rises far above the running pressure. On the 3&nbsp;km example of this article it reaches <strong>__N0__&nbsp;m</strong> against a 200&nbsp;m class. A relief valve at the pump end clips the pump end to about its set head and leaves <strong>192&ndash;201&nbsp;m</strong> further along the line. A surge anticipating valve, which opens on the downsurge before the column returns, brings the whole line to <strong>__S100__&nbsp;m</strong>, but only at the right size and closing time: at two and a half times the diameter, or with a closure three times faster, it makes the surge worse than no protection at all.</p>

<h2 id="main">1 &middot; The main and the unprotected stop</h2>
<p>Pumps lift 200&nbsp;L/s through 3&nbsp;km of level DN500 ductile iron (a = 1,100&nbsp;m/s) into a reservoir 125&nbsp;m above them. The climb at the far end is short and is left out of the model, so the line stays out of vapour and the comparison is about the upsurge alone. The station stops at once: pump and outlet valve together.</p>
<div class="tbl-wrap"><table>
  <caption>Hand numbers and the unprotected stop</caption>
  <thead><tr><th>Number</th><th>Value</th><th>What it says</th></tr></thead>
  <tbody>
    <tr><td>Velocity</td><td>__V0__&nbsp;m/s</td><td>An ordinary rising-main velocity.</td></tr>
    <tr><td>Joukowsky head a&middot;v/g</td><td>__JOU__&nbsp;m</td><td>The head falls from __P0__ to about 125 &minus; __JOU__ = __DN__&nbsp;m, and later rises to about 125 + __JOU__ = __UP__&nbsp;m.</td></tr>
    <tr><td>2L/a</td><td>__T2__&nbsp;s</td><td>The time between the downsurge and the return of the column at the pump end.</td></tr>
    <tr><td>SurgeSpace, no protection</td><td>__N0__ / __NMIN__&nbsp;m</td><td>Highest and lowest; the clean-room code gives __C0__ / __CMIN__&nbsp;m.</td></tr>
  </tbody>
</table></div>
<p>The downsurge is acceptable here. The upsurge is not, and it is the job of the two valves of this article [1][2].</p>

<h2 id="how">2 &middot; How the two valves work</h2>
<div class="tbl-wrap"><table>
  <caption>Relief valve and surge anticipating valve</caption>
  <thead><tr><th></th><th>Relief valve</th><th>Surge anticipating valve (SAV)</th></tr></thead>
  <tbody>
    <tr><td>Opens</td><td>When the pressure exceeds its set head</td><td>When the pressure falls below its low set (the downsurge), so it is open before the column returns</td></tr>
    <tr><td>Closes</td><td>When the pressure falls back below the set head</td><td>On a timer: held open, then closed slowly by its pilot or actuator</td></tr>
    <tr><td>Protects</td><td>Its own node: the pressure there stays near the set head</td><td>The whole line, by letting the returning column out before it is stopped</td></tr>
    <tr><td>Main risks</td><td>Too slow for a steep wave front; the line beyond it is not protected</td><td>Wrong size or closing time; deepens the downsurge; discharges a large volume</td></tr>
  </tbody>
</table></div>

<h2 id="results">3 &middot; At the pump end and along the line</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Pressure head at the pump end after the stop</div>
    <div class="fsub">SurgeSpace. No protection, a DN150 relief valve set at 150&nbsp;m, and a DN150 SAV (low set 100&nbsp;m, 2&nbsp;s to open, held 10&nbsp;s, closing in 30&nbsp;s). Shaded: the SAV&rsquo;s opening, right axis.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="hChart"></canvas></div>
</div>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">Highest and lowest pressure head along the main</div>
    <div class="fsub">SurgeSpace, the same three cases. Solid: highest; dashed: lowest.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="pChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The relief valve holds the pump end at __RP__&nbsp;m</strong>, discharging __RQ__&nbsp;L/s at most and __RV__&nbsp;m&sup3; in all. Away from the pump the line still reaches __RL__&nbsp;m in SurgeSpace (__RLC__&nbsp;m in the clean-room code), about the class: the valve limits the head at its own node, and the rest of the line is only partly relieved by what it lets out.</li>
  <li><strong>The SAV lowers the whole envelope</strong>, because the column that returns is let out instead of being stopped. The price is the downsurge: the valve opens while the head is falling, and the lowest head on the line drops from __NMIN__ to __SMIN__&nbsp;m.</li>
  <li><strong>The SAV&rsquo;s own closure makes its peak.</strong> It closes on a reverse flow of about 450&nbsp;L/s from the reservoir; stopping that flow raises the head to __S150__&nbsp;m, and the rebound falls below the 100&nbsp;m low set, so the valve opens again. It cycles every __CYC__&nbsp;s and lets out __SV__&nbsp;m&sup3; in two minutes, as the pilot of a real valve would if set this way.</li>
</ul>
<p>Changing the relief valve does not change the line: from DN100 to DN300 the pump end moves from __R100__ to __R300__&nbsp;m and the line stays at __RLR__&nbsp;m; a set head of 140, 160 or 175&nbsp;m moves the pump end with it (__RS140__, __RS160__, __RS175__&nbsp;m) and the line hardly at all.</p>

<h2 id="size">4 &middot; Sizing and timing the SAV</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">SAV size against the highest and lowest head</div>
    <div class="fsub">Low set 100&nbsp;m, 2&nbsp;s to open, held 10&nbsp;s, closing in 30&nbsp;s. Lines: SurgeSpace. Points: the clean-room code.</div>
  </div>
  <div class="chart-box" style="height:320px;"><canvas id="sChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>Too small</strong> (DN50): it lets out too little of the returning column, __SZ50__&nbsp;m.</li>
  <li><strong>Right</strong> (DN100): __S100__&nbsp;m, the lowest peak of all the sizes, with the lowest head at __S100MIN__&nbsp;m.</li>
  <li><strong>Too big</strong> (DN200 and up): it drains the line during the downsurge and closes on a large reverse flow: __S200__&nbsp;m at DN200, __S250__&nbsp;m with vapour at DN250, __S300__&nbsp;m at DN300.</li>
</ul>
<div class="tbl-wrap"><table>
  <caption>DN150 SAV, by opening and closing schedule (SurgeSpace; clean-room code in brackets)</caption>
  <thead><tr><th>Schedule</th><th>Highest (m)</th><th>Lowest (m)</th></tr></thead>
  <tbody>
    <tr><td>Held 0, 5 or 10&nbsp;s, closing in 30&nbsp;s</td><td>__S150__ (__C150__)</td><td>__SMIN__</td></tr>
    <tr><td>Held 10&nbsp;s, closing in 10&nbsp;s</td><td>__SC10__ (__CC10__)</td><td>__SC10MIN__</td></tr>
    <tr><td>Held 10&nbsp;s, closing in 60&nbsp;s</td><td>__SC60__ (__CC60__)</td><td>__SC60MIN__</td></tr>
    <tr><td>Low set 60&nbsp;m or 120&nbsp;m in place of 100&nbsp;m</td><td>__SL60__ and __SL120__</td><td>&nbsp;</td></tr>
  </tbody>
</table></div>
<p>The closing time is the setting that matters most: it must be long against the time the reverse flow takes to die away, here a minute or more. The hold time hardly matters on this main, and neither does the low set, because the downsurge passes any value between 60 and 120&nbsp;m. The two codes agree within 0.8&nbsp;m on every SAV case.</p>

<h2 id="choose">5 &middot; Choosing between them</h2>
<ol>
  <li><strong>If the downsurge reaches vapour, neither valve is the answer.</strong> Both act on the upsurge; a vessel, a feed tank or more inertia comes first (see <a href="choosing-surge-protection.html">choosing surge protection</a>).</li>
  <li><strong>A relief valve suits a short line or a local peak</strong>, where the node it sits on is the node at risk, and as a back-up to other protection.</li>
  <li><strong>An SAV suits a high-lift main with a modest downsurge</strong>, where the return of the column is the governing event. Size it and set its closing time by surge runs over a range of sizes, not by a rule of thumb, and check the downsurge it adds.</li>
  <li><strong>Either way, the discharge goes somewhere:</strong> here 0.9&nbsp;m&sup3; from the relief valve and __SV__&nbsp;m&sup3; from the cycling SAV. Size the drain or the return to the wet well for it.</li>
  <li><strong>Test the pilot.</strong> An SAV that opens late, or closes fast because a needle valve was turned, is worse than none.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="surge-relief-valve-sizing.html">Surge relief valve sizing</a>: the relief valve on the reference main.</li>
    <li><a href="choosing-surge-protection.html">Choosing surge protection</a>: vessel, flywheel, relief and air valves side by side.</li>
    <li><a href="check-valve-hammer.html">Check valve slam</a>: the other way a returning column hurts the pump station.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
  <li>Boulos, P.F., Karney, B.W., Wood, D.J. &amp; Lingireddy, S. &ldquo;Hydraulic transient guidelines for protecting water distribution systems.&rdquo; <em>Journal AWWA</em>, 97(5), 2005.</li>
  <li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeAnticipatingValve #ReliefValve #SurgeProtection #WaterHammer #PumpTrip #HighLift #RisingMain #SurgeSpace #HAMMER</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const C=D.caps, XY=(t,h)=>t.map((x,i)=>({x:+(x-1).toFixed(2),y:h[i]}));
new Chart(document.getElementById('hChart'),{type:'line',plugins:[hl([[200,'#b91c1c','Class 200 m']])],
  data:{datasets:[
    {label:'No protection',data:XY(C.none.t,C.none.m0),borderColor:'#94a3b8',borderWidth:1.5,pointRadius:0,yAxisID:'y'},
    {label:'Relief DN150 at 150 m',data:XY(C.rel.t,C.rel.m0),borderColor:'#c2410c',borderWidth:1.8,pointRadius:0,yAxisID:'y'},
    {label:'SAV DN150',data:XY(C.sav.t,C.sav.m0),borderColor:'#0f766e',borderWidth:2,pointRadius:0,yAxisID:'y'},
    {label:'SAV opening',data:XY(C.sav.t,C.sav.op),borderWidth:0,backgroundColor:'rgba(15,118,110,0.12)',fill:'origin',pointRadius:0,yAxisID:'y2'}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:118,title:{display:true,text:'Time after the stop, s',font:TTL}},
      y:{...AX,min:-20,max:260,title:{display:true,text:'Pressure head at the pump end, m',font:TTL}},
      y2:{position:'right',min:0,max:1.3,grid:{display:false},ticks:{font:{family:FF,size:11},callback:v=>v<=1?Math.round(v*100)+' %':null},title:{display:true,text:'SAV opening',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>i.dataset.yAxisID==='y2'?`SAV opening ${Math.round(i.parsed.y*100)} %`:`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at ${i.parsed.x.toFixed(1)} s`}}}}});
const P=(k)=>D.prof[k];
new Chart(document.getElementById('pChart'),{type:'line',plugins:[hl([[200,'#b91c1c','Class 200 m'],[3,'#1d4ed8','3 m']])],
  data:{datasets:[['none','No protection','#94a3b8'],['rel','Relief DN150 at 150 m','#c2410c'],['sav','SAV DN150','#0f766e']].flatMap(([k,l,c])=>[
    {label:l+', highest',data:P(k).s.map((s,i)=>({x:s/1000,y:P(k).hmax[i]})),borderColor:c,borderWidth:2,pointRadius:0},
    {label:l+', lowest',data:P(k).s.map((s,i)=>({x:s/1000,y:P(k).hmin[i]})),borderColor:c,borderDash:[5,4],borderWidth:1.3,pointRadius:0}])},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,interaction:{mode:'nearest',axis:'x',intersect:false},
    scales:{x:{...AX,type:'linear',min:0,max:3,title:{display:true,text:'Chainage, km',font:TTL}},y:{...AX,min:-20,max:260,title:{display:true,text:'Pressure head, m',font:TTL}}},
    plugins:{legend:{...LEG,labels:{...LEG.labels,filter:(i)=>!i.text.endsWith('lowest')}},tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m at ${i.parsed.x.toFixed(2)} km`}}}}});
new Chart(document.getElementById('sChart'),{type:'line',plugins:[hl([[200,'#b91c1c','Class 200 m'],[3,'#1d4ed8','3 m'],[-10.1,'#64748b','Vapour']])],
  data:{datasets:[
    {label:'Highest, SurgeSpace',data:D.size.map(r=>({x:r[0],y:r[1]})),borderColor:'#c2410c',backgroundColor:'#c2410c',borderWidth:2,pointRadius:2},
    {label:'Highest, clean-room',data:D.size.map(r=>({x:r[0],y:r[3]})),showLine:false,borderColor:'#c2410c',backgroundColor:'#fff',pointRadius:5},
    {label:'Lowest, SurgeSpace',data:D.size.map(r=>({x:r[0],y:r[2]})),borderColor:'#0f766e',backgroundColor:'#0f766e',borderWidth:2,pointRadius:2},
    {label:'Lowest, clean-room',data:D.size.map(r=>({x:r[0],y:r[4]})),showLine:false,borderColor:'#0f766e',backgroundColor:'#fff',pointRadius:5}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,parsing:false,
    scales:{x:{...AX,type:'linear',min:40,max:310,title:{display:true,text:'SAV diameter, mm',font:TTL},ticks:{...AX.ticks,callback:v=>[50,100,150,200,250,300].includes(v)?'DN'+v:null}},
      y:{...AX,min:-20,max:320,title:{display:true,text:'Pressure head, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>`${i.dataset.label}: ${i.parsed.y.toFixed(1)} m, DN${i.parsed.x}`}}}}});
"""

r1 = lambda x: '%.1f' % x
neg = lambda x: r1(x).replace('-', '&minus;')
REPL = {
    '__N0__': r1(R['none']['max_m']), '__NMIN__': neg(R['none']['min_m']), '__C0__': r1(_C['none']['max']), '__CMIN__': neg(_C['none']['min']),
    '__S100__': r1(R['sav 100']['max_m']), '__S100MIN__': neg(R['sav 100']['min_m']), '__S150__': r1(R['sav 150']['max_m']), '__SMIN__': neg(R['sav 150']['min_m']),
    '__V0__': '%.2f' % V0, '__JOU__': r1(JOU), '__P0__': r1(P0), '__DN__': '%.0f' % (125 - JOU), '__UP__': '%.0f' % (125 + JOU), '__T2__': '%.2f' % T2,
    '__RP__': r1(R['relief 150 set 150']['m0_max']), '__RQ__': '%.0f' % (CAP['relief 150 set 150']['relief']['maxFlow'] * 1000), '__RV__': '%.1f' % CAP['relief 150 set 150']['relief']['volume'],
    '__RL__': r1(R['relief 150 set 150']['max_m']), '__RLC__': r1(_C['relief 150 set 150']['max']),
    '__CYC__': '%.0f' % CYC, '__SV__': '%.1f' % SAVVOL,
    '__R100__': r1(R['relief 100 set 150']['m0_max']), '__R300__': r1(R['relief 300 set 150']['m0_max']),
    '__RLR__': '%.0f&ndash;%.0f' % (min(R['relief %d set 150' % d]['max_m'] for d in (100, 150, 200, 300)), max(R['relief %d set 150' % d]['max_m'] for d in (100, 150, 200, 300))),
    '__RS140__': r1(R['relief 150 set 140']['m0_max']), '__RS160__': r1(R['relief 150 set 160']['m0_max']), '__RS175__': r1(R['relief 150 set 175']['m0_max']),
    '__SZ50__': r1(R['sav 50']['max_m']), '__S200__': r1(R['sav 200']['max_m']), '__S250__': r1(R['sav 250']['max_m']), '__S300__': r1(R['sav 300']['max_m']),
    '__C150__': r1(_C['sav 150']['max']), '__SC10__': r1(R['sav 150 hold 10 close 10']['max_m']), '__CC10__': r1(_C['sav 150 hold 10 close 10']['max']),
    '__SC10MIN__': neg(R['sav 150 hold 10 close 10']['min_m']), '__SC60__': r1(R['sav 150 hold 10 close 60']['max_m']), '__CC60__': r1(_C['sav 150 hold 10 close 60']['max']),
    '__SC60MIN__': neg(R['sav 150 hold 10 close 60']['min_m']), '__SL60__': r1(R['sav 150 low 60']['max_m']), '__SL120__': r1(R['sav 150 low 120']['max_m']),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
st = lambda a: a[::2]
DATA = dict(
    caps=dict(none=dict(t=st(CAP['none']['t']), m0=st(CAP['none']['m0'])), rel=dict(t=st(CAP['relief 150 set 150']['t']), m0=st(CAP['relief 150 set 150']['m0'])),
              sav=dict(t=st(sv['t']), m0=st(sv['m0']), op=st(op))),
    prof=dict(none=CAP['none']['prof'], rel=CAP['relief 150 set 150']['prof'], sav=CAP['sav 150']['prof']),
    size=[[d, R['sav %d' % d]['max_m'], R['sav %d' % d]['min_m'], _C['sav %d' % d]['max'], _C['sav %d' % d]['min']] for d in SIZES],
)
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':')))

SPEC = dict(
    slug='surge-anticipating-valve-vs-relief', cat='surge', mins=11,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Surge Anticipating Valve or Relief Valve: Size, Timing and Where Each One Protects',
    reg_title='Surge Anticipating Valve or Relief Valve: Size, Timing and Where Each One Protects',
    reg_tag='Surge Protection · SAV · Relief Valve',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Protection &middot; Anticipating Valve &middot; Relief Valve',
    desc='A surge anticipating valve against a relief valve on a 3 km high-lift main: the relief valve clips its own node and leaves 200 m along the line; the SAV protects the whole line but only at the right size and closing time. SurgeSpace runs checked with a clean-room code.',
    og_desc='A station stop on a 3 km high-lift main reaches 234 m against a 200 m class. A relief valve holds the pump end at 153 m and leaves 200 m along the line; a DN100 SAV brings the whole line to 138 m, but a DN250 one or a 10 s closure makes it worse than nothing.',
    ld_desc='Surge anticipating valve and relief valve compared on a high-lift water main: upsurge control, SAV sizing and closing time, downsurge, cycling and discharge volume.',
    img_alt='A surge anticipating valve with its pilot system on a pump station header beside a relief valve discharging to a drain',
    en_tag='Surge Protection &middot; SAV &middot; Relief Valve',
    en_title='Surge Anticipating Valve or Relief Valve: Size, Timing and Where Each One Protects',
    en_excerpt='On a 3 km high-lift main a relief valve holds the pump end at 153 m and leaves <strong>200 m</strong> along the line. A DN100 surge anticipating valve brings the whole line to <strong>138 m</strong>; a DN250 one, or a 10 s closure, makes it worse than no protection.',
    en_search='surge anticipating valve SAV relief valve surge protection high lift rising main pump trip upsurge column return sizing closing time pilot valve',
    ar_title='صمام استباق الطرق أم صمام التنفيس: الحجم والتوقيت وأين يحمي كل منهما',
    ar_excerpt='في خط ضخ عالي الرفع بطول ٣ كم يثبت صمام التنفيس الضغط عند المضخة على ١٥٣ م ويترك <strong>٢٠٠ م</strong> على طول الخط، بينما يخفض صمام استباق بقطر ١٠٠ مم الخط كله إلى <strong>١٣٨ م</strong>.',
    ar_search='صمام استباق الطرق صمام التنفيس حماية الطرق المائي خط ضخ عالي الرفع توقف المضخات',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
