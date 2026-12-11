# -*- coding: utf-8 -*-
# Least-cost surge protection: the genetic algorithm of SurgeSpace against an exhaustive search and an engineer's
# vessel, on the reference main laid over a hilly profile. December 2026.
# Data: SurgeSpace (specs/surgespace/data/ga-data.js -> ga.json; ~/SurgeSpace-build/.article-check/ga.ts for the
# exhaustive grid and the seeds) and the clean-room DVCM check (specs/surge_data/ga_check.py -> ga_check.json).
import json, math, os
_H = os.path.dirname(os.path.abspath(__file__))
_S = json.load(open(os.path.join(_H, 'surgespace', 'data', 'ga.json')))
_C = json.load(open(os.path.join(_H, 'surge_data', 'ga_check.json')))
R = {r['case']: r for r in _S['rows']}
G = _S['grid']; SEEDS = _S['seeds']
cost_v = lambda V: 15 + 8 * V ** 0.8 if V > 0 else 0
FEAS = sorted([g for g in G if g['feasible']], key=lambda g: g['cost'])
V0 = 0.7 / (math.pi * 0.8 ** 2 / 4); JOU = 1050 * V0 / 9.81
CE = cost_v(50); CG = FEAS[0]['cost']
others = [s for s in SEEDS if s['seed'] != 12345]
ev = [s['evals'] for s in others]

BODY = r"""
<p class="lead">SurgeSpace can size surge protection by a genetic algorithm: it tries designs, runs a full surge analysis on each and keeps the cheapest one that meets the limits. On the hilly 12&nbsp;km main of this article it returns an <strong>80&nbsp;m&sup3; vessel</strong> after __GARUNS__ surge runs, and an exhaustive search of all __NG__ designs confirms that nothing cheaper in its menu works. An engineer&rsquo;s <strong>50&nbsp;m&sup3; vessel</strong> also meets the limits, at about <strong>__SAVE__&nbsp;% less</strong> cost. The algorithm charges every vessel half full of gas, and on this main a half-full vessel needs a far larger shell.</p>

<h2 id="main">1 &middot; The main and the limits</h2>
<p>The main is the series&rsquo; reference main (12&nbsp;km of DN800 ductile iron, a = 1,050&nbsp;m/s, 700&nbsp;L/s, class 136&nbsp;m) laid over a hilly profile: a high point of 30&nbsp;m at 3&nbsp;km, a low point of 12&nbsp;m at 5.5&nbsp;km, a second high point of 38&nbsp;m at 8&nbsp;km, and the end at 25&nbsp;m. The station stops at once. The limits are the class at the top and &minus;5&nbsp;m at the bottom, an allowance used on many ductile iron mains for a short dip below atmospheric pressure, well clear of vapour.</p>
<ul class="clean">
  <li><strong>Hand numbers:</strong> velocity __V0__&nbsp;m/s, Joukowsky head __JOU__&nbsp;m against a running head of 85&nbsp;m at the pumps. The downsurge alone reaches vapour.</li>
  <li><strong>Unprotected:</strong> vapour from the pumps to the first high point, a cavity of __CAVLO__&ndash;__CAVHI__&nbsp;litres, and a collapse peak of __PKLO__&ndash;__PKHI__&nbsp;m against the 136&nbsp;m class (the range is the spread between SurgeSpace and the clean-room code on two grids, as for every collapse peak in this series).</li>
</ul>

<h2 id="ga">2 &middot; What the algorithm is given</h2>
<div class="tbl-wrap"><table>
  <caption>The design space and the cost function</caption>
  <thead><tr><th>Variable</th><th>Choices</th><th>Relative cost (thousands)</th></tr></thead>
  <tbody>
    <tr><td>Vessel at the pump discharge</td><td>none, 10, 20, 30, 40, 60 or 80&nbsp;m&sup3;, charged half full of gas</td><td>15 + 8&middot;V<sup>0.8</sup></td></tr>
    <tr><td>Air valve at the high point at 3&nbsp;km</td><td>none, DN50, DN100, DN150, DN200</td><td>1.5 + 20&middot;d</td></tr>
    <tr><td>Air valve at the high point at 8&nbsp;km</td><td>the same</td><td>1.5 + 20&middot;d</td></tr>
  </tbody>
</table></div>
<p>That makes 7 &times; 5 &times; 5 = __NG__ designs. A design is feasible when the highest head stays within the class, the lowest within &minus;5&nbsp;m, and the vessel does not empty. The algorithm starts from ten designs, breeds six generations and finally tries one size smaller on each device of the best design [1][2].</p>

<h2 id="results">3 &middot; The algorithm and the exhaustive search</h2>
<div class="fig">
  <div class="fig-head">
    <div class="ftitle">All __NG__ designs: cost against the lowest pressure head</div>
    <div class="fsub">SurgeSpace, every design of the menu run in full. Filled: feasible. The engineer&rsquo;s vessels, outside the menu, are marked separately.</div>
  </div>
  <div class="chart-box" style="height:340px;"><canvas id="sChart"></canvas></div>
</div>
<ul class="clean">
  <li><strong>The one-click run</strong> returns the 80&nbsp;m&sup3; vessel with a DN50 air valve at the first high point, cost __C1__, after __GARUNS__ surge runs. The air valve does nothing: without it the results are identical (__GAMIN__&nbsp;m lowest) and the cost is __CG__. The final polish tries only two steps down per device, and that run stopped one step short.</li>
  <li><strong>Twenty other runs</strong> with other random seeds and two population sizes all return the 80&nbsp;m&sup3; vessel alone, after __EVMIN__&ndash;__EVMAX__ surge runs.</li>
  <li><strong>The exhaustive search</strong> finds __NF__ feasible designs out of __NG__, and every one has the 80&nbsp;m&sup3; vessel. Every smaller vessel in the menu empties; the air valves never make up for that.</li>
</ul>
<p>So the algorithm solved the problem it was given, at a fifth of the cost of trying everything. The trouble is in the problem.</p>

<h2 id="engineer">4 &middot; The engineer&rsquo;s vessel</h2>
<div class="tbl-wrap"><table>
  <caption>Vessels at the pump discharge (SurgeSpace; clean-room DVCM code in brackets)</caption>
  <thead><tr><th>Vessel</th><th>Lowest head (m)</th><th>Largest gas volume (m&sup3;)</th><th>Result</th><th>Relative cost</th></tr></thead>
  <tbody>
__VROWS__
  </tbody>
</table></div>
<p>The gas charge, not the shell, decides the downsurge: the 50 and 60&nbsp;m&sup3; shells with 20&nbsp;m&sup3; of gas give the same lowest head, and a throttled or a free connection makes no difference here (__SYM__&nbsp;m with a free one). The shell only has to hold the water the gas pushes out: 20&nbsp;m&sup3; of gas expands to __GX__&nbsp;m&sup3;, so a 50&nbsp;m&sup3; shell keeps about 4&nbsp;m&sup3; of water at the worst moment. The algorithm&rsquo;s rule of half full means that every cubic metre of gas it needs costs two cubic metres of shell, and its 80&nbsp;m&sup3; vessel ends with only __GAW__&nbsp;m&sup3; of water left too.</p>
<p>Air valves at the two high points do not help: with the 40&nbsp;m&sup3; vessel they let air in at the summits, and vapour forms instead on the descent beyond the second one (__AVMIN__&nbsp;m).</p>

<h2 id="use">5 &middot; Using an optimiser well</h2>
<ol>
  <li><strong>Give it the right variables.</strong> Here the gas charge was the variable that mattered, and it was fixed. Size the vessel by hand or with the <a href="surge-vessel-sizing-calculator.html">vessel calculator</a> first, then give the optimiser the choices that are really open.</li>
  <li><strong>Check the menu ends.</strong> When every feasible design uses the largest option, the menu is too short or the design space is wrong.</li>
  <li><strong>Polish the answer by hand.</strong> Remove each device of the returned design in turn and rerun; a device that changes nothing is a cost with no benefit.</li>
  <li><strong>Make the cost function honest.</strong> A relative cost that ignores the compressor, the foundation or the number of vessels will choose differently from the tender.</li>
  <li><strong>Small spaces can be searched in full.</strong> 175 runs of this main took four minutes; an exhaustive search is the check on the algorithm.</li>
</ol>

<div class="callout green">
  <span class="lbl">Related</span>
  <ul class="clean">
    <li><a href="surge-vessel.html">Surge vessel sizing</a>: the gas volume, the pre-charge and the connection on the reference main.</li>
    <li><a href="choosing-surge-protection.html">Choosing surge protection</a>: vessels, flywheels, feed tanks and valves side by side.</li>
    <li><a href="column-separation-cavity-collapse.html">Column separation and cavity collapse</a>: why the unprotected peak is a range.</li>
    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order.</li>
  </ul>
</div>
"""

REFS = r"""
<h2 id="refs">References &amp; standards</h2>
<ol class="refs">
  <li>Jung, B.S. &amp; Karney, B.W. &ldquo;Hydraulic optimization of transient protection devices using GA and PSO approaches.&rdquo; <em>Journal of Water Resources Planning and Management</em>, 132(1), 2006.</li>
  <li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>
</ol>
"""

TAGS = r"""
<div class="tags">#SurgeProtection #GeneticAlgorithm #Optimisation #SurgeVessel #AirValve #WaterHammer #SurgeSpace #ValueEngineering</div>
"""

CHARTS = r"""
const D=__DATA__;
const FF="'IBM Plex Sans', system-ui, sans-serif";
const AX={grid:{color:'#eef2f5'},ticks:{font:{family:FF,size:11}}};
const TTL={family:FF,size:12,weight:'600'};
const LEG={labels:{font:{family:FF,size:11.5},boxWidth:14}};
const hl=(lines)=>({id:'hl',afterDatasetsDraw(ch){const {ctx,chartArea:a,scales:{y}}=ch;ctx.save();
  lines.forEach(([v,c,l])=>{const py=y.getPixelForValue(v);if(py<a.top||py>a.bottom)return;ctx.strokeStyle=c;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(a.left,py);ctx.lineTo(a.right,py);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=c;ctx.font="11px "+FF;ctx.fillText(l,a.left+6,py-4);});ctx.restore();}});
const pt=(g)=>({x:g.cost,y:g.min_m,g});
new Chart(document.getElementById('sChart'),{type:'scatter',plugins:[hl([[-5,'#b91c1c','Limit −5 m']])],
  data:{datasets:[
    {label:'Menu design, fails',data:D.grid.filter(g=>!g.feasible).map(pt),borderColor:'#94a3b8',backgroundColor:'rgba(148,163,184,0.35)',pointRadius:4},
    {label:'Menu design, feasible',data:D.grid.filter(g=>g.feasible).map(pt),borderColor:'#c2410c',backgroundColor:'#c2410c',pointRadius:4.5},
    {label:'Engineer’s vessels',data:D.eng,borderColor:'#0f766e',backgroundColor:'#0f766e',pointStyle:'rectRot',pointRadius:7}]},
  options:{responsive:true,maintainAspectRatio:false,animation:false,
    scales:{x:{...AX,min:0,max:300,title:{display:true,text:'Relative cost, thousands',font:TTL}},y:{...AX,min:-12,max:4,title:{display:true,text:'Lowest pressure head on the main, m',font:TTL}}},
    plugins:{legend:LEG,tooltip:{callbacks:{label:(i)=>{const r=i.raw;if(r.g){const g=r.g;return `Vessel ${g.v} m³, air valves ${g.av1?'DN'+Math.round(g.av1*1000):'none'} / ${g.av2?'DN'+Math.round(g.av2*1000):'none'}: ${g.min_m.toFixed(1)} m, cost ${g.cost.toFixed(0)}${g.emptied?', vessel empties':''}`;}return `${r.label}: ${r.y.toFixed(1)} m, cost ${r.x.toFixed(0)}`;}}}}}});
"""

r1 = lambda x: ('%.1f' % x).replace('-', '&minus;')
def vrow(lab, key, ck, V, gas):
    s = R[key]; c = _C.get(ck + ' N240') if ck else None
    res = 'empties' if s['emptied'] else ('meets the limits' if s['min_m'] >= -5 else 'fails, lowest head')
    if s['emptied']: res = 'empties, vapour'
    return '    <tr><td>%s</td><td>%s%s</td><td>%s</td><td>%s</td><td>%.0f</td></tr>' % (lab, r1(s['min_m']), ' (%s)' % r1(c['min']) if c else '', '%.1f' % s['gas_max'], res, cost_v(V))
VROWS = '\n'.join([
    vrow('Algorithm: 80&nbsp;m&sup3;, 40&nbsp;m&sup3; gas', 'ga vessel alone', 'ga 80/40', 80, 40),
    vrow('Engineer: 60&nbsp;m&sup3;, 20&nbsp;m&sup3; gas', 'engineer 60/20', 'engineer 60/20', 60, 20),
    vrow('Engineer: 50&nbsp;m&sup3;, 20&nbsp;m&sup3; gas', 'engineer 50/20', 'engineer 50/20', 50, 20),
    vrow('50&nbsp;m&sup3;, 25&nbsp;m&sup3; gas (half full)', 'engineer 50/25', None, 50, 25),
    vrow('40&nbsp;m&sup3;, 16&nbsp;m&sup3; gas', 'engineer 40/16', 'engineer 40/16', 40, 16),
    vrow('40&nbsp;m&sup3;, 12&nbsp;m&sup3; gas', 'engineer 40/12', None, 40, 12),
])
cn = [_C['none N120'], _C['none N240']]
REPL = {
    '__VROWS__': VROWS, '__GARUNS__': str(_S['ga']['surge_runs']), '__NG__': str(len(G)), '__NF__': str(len(FEAS)),
    '__SAVE__': '%.0f' % (100 * (1 - CE / CG)), '__V0__': '%.2f' % V0, '__JOU__': '%.0f' % JOU,
    '__CAVLO__': '{:,}'.format(round(min(c['cav_L'] for c in cn), -2)), '__CAVHI__': '{:,}'.format(round(R['none']['cavity_l'], -2)),
    '__PKLO__': '%.0f' % min(c['max'] for c in cn), '__PKHI__': '%.0f' % max(R['none']['max_m'], *[c['max'] for c in cn]),
    '__C1__': '%.1f' % _S['ga']['relative_cost'], '__CG__': '%.1f' % CG, '__GAMIN__': '%.1f' % R['ga design']['min_m'],
    '__EVMIN__': str(min(ev)), '__EVMAX__': str(max(ev)), '__SYM__': r1(R['50/20 symmetric connection']['min_m']),
    '__GX__': '%.1f' % R['engineer 50/20']['gas_max'], '__GAW__': '%.1f' % (80 - R['ga vessel alone']['gas_max']), '__AVMIN__': r1(R['engineer 40/16 with air valves']['min_m']),
}
for k, v in REPL.items(): BODY = BODY.replace(k, v)
eng = [dict(x=round(cost_v(V), 1), y=R[k]['min_m'], label='Engineer %d m³, %d m³ gas' % (V, g)) for k, V, g in (('engineer 50/20', 50, 20), ('engineer 60/20', 60, 20), ('engineer 40/16', 40, 16))]
DATA = dict(grid=[dict(v=g['v'], av1=g['av1'], av2=g['av2'], cost=g['cost'], min_m=g['min_m'], feasible=g['feasible'], emptied=g['emptied']) for g in G], eng=eng)
CHARTS = CHARTS.replace('__DATA__', json.dumps(DATA, separators=(',', ':'), ensure_ascii=False))

SPEC = dict(
    slug='least-cost-surge-protection-ga', cat='surge', mins=9,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Least-Cost Surge Protection: the Genetic Algorithm Against the Engineer',
    reg_title='Least-Cost Surge Protection: the Genetic Algorithm Against the Engineer',
    reg_tag='Surge Protection · Optimisation · Genetic Algorithm',
    breadcrumb='Surge &amp; Transient Analysis',
    tag_line='Surge Protection &middot; Optimisation &middot; Genetic Algorithm',
    desc='The SurgeSpace genetic algorithm sizes the vessel and air valves of a hilly 12 km DN800 main: an 80 m³ vessel after 33 surge runs, confirmed by an exhaustive search of 175 designs. An engineer\'s 50 m³ vessel with a 40 % gas charge meets the same limits for about 30 % less.',
    og_desc='A genetic algorithm sizes surge protection on a hilly 12 km main and returns an 80 m³ vessel; an exhaustive search of all 175 designs agrees. An engineer\'s 50 m³ vessel does the same job for 30 % less, because the algorithm charges every vessel half full.',
    ld_desc='Least-cost surge protection by a genetic algorithm checked against an exhaustive search and an engineer\'s design: design space, gas charge, air valves and cost function.',
    img_alt='Two horizontal surge vessels of different sizes on concrete saddles beside a pump station, with a hilly pipeline route behind',
    en_tag='Surge Protection &middot; Optimisation &middot; Genetic Algorithm',
    en_title='Least-Cost Surge Protection: the Genetic Algorithm Against the Engineer',
    en_excerpt='The genetic algorithm returns an <strong>80 m³ vessel</strong> after 33 surge runs, and an exhaustive search of 175 designs agrees. An engineer\'s <strong>50 m³ vessel</strong> meets the same limits for about 30 % less.',
    en_search='least cost surge protection genetic algorithm optimisation surge vessel air valve design space gas charge exhaustive search SurgeSpace',
    ar_title='أقل تكلفة لحماية الطرق المائي: الخوارزمية الجينية في مواجهة المهندس',
    ar_excerpt='تختار الخوارزمية الجينية وعاء ضغط سعته <strong>٨٠ م³</strong> بعد ٣٣ تحليلا، بينما يحقق وعاء المهندس بسعة <strong>٥٠ م³</strong> الحدود نفسها بتكلفة أقل بنحو ٣٠٪.',
    ar_search='حماية الطرق المائي أقل تكلفة الخوارزمية الجينية وعاء الضغط صمام الهواء',
    body=BODY, charts=CHARTS,
)
SPEC['body'] = BODY + REFS + TAGS
