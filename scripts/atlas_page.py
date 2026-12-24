"""water-atlas.html: published figures of the Kingdom's long water pipelines, with my own ground lines and energy estimates. Used by idea_pages.py.
Every published figure carries its source. No station positions and no surveyed routes. python3 scripts/atlas_page.py prints the table."""
import html, json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G, RHO, NU = 9.80665, 998.2, 1.004e-6; WIRE = 0.8 * 0.95; DESAL = 3.5
LIMAK = ('Limak', 'https://limak.com.tr/sectors/construction/projects/projects-completed/pipe-lines/ras-al-khair-riyadh-water-supply-line-system-saudi-arabia'); MEED = ('MEED, 2009', 'https://www.meed.com/al-rashid-bids-low-for-ras-al-zour-pipeline/')
WP = ('Wikipedia', 'https://en.wikipedia.org/wiki/Water_supply_and_sanitation_in_Saudi_Arabia'); SWM = ('Smart Water Magazine', 'https://smartwatermagazine.com/news/saudi-water-partnership-company/jubail-buraydah-water-project-reaches-23-billion-financial')
SGP = ('Saudi Gulf Projects', 'https://www.saudigulfprojects.com/2026/12/rayis-rabigh-iwtp-640-million-water-transmission-pipeline-operation-saudi-arabia/'); SP = ('Saudipedia', 'https://saudipedia.com/en/article/2806/government-and-politics/water-and-agriculture/shuqaiq-water-desalination-plant')
AFRY = ('AFRY', 'https://afry.com/en/project/shuqaiq-phase-3-water-transmission-system-saudi-arabia'); BV = ('Black & Veatch', 'https://www.bv.com/projects/shoaibah-to-jeddah-water-transfer-project-fulfills-critical-need-to-improve')
AN = ('Arab News, 2017', 'https://www.arabnews.com/saudi-arabia/turkeys-mapa-wins-prestigious-order-for-arafat-taif-water-transmission-system-1184781'); ZW = ('Zawya', 'https://www.zawya.com/en/projects/utilities/saudis-wtco-likely-to-award-epc-contract-for-ras-mohaisen-baha-makkah-iwts-project-in-q2-2026-p3587mhm')
# key, name, from, to, km, m3/day, (diameter m, lines), end level if published, facts [(label, value, source)], one line about it
P = [
 ('ras', 'Ras Al-Khair to Riyadh', 'Ras Al-Khair', 'Riyadh', 481, 900000, (1.829, 2), None, [('Length', '268 km, then 213 km more to Riyadh', MEED), ('Flow', '900,000 m³ a day', LIMAK), ('Pipe', 'Two steel lines, 72 inch', LIMAK), ('Pumping stations', '3, at bid stage', MEED)], 'Friction costs more here than the climb. The city is only about 620 m above the sea, but the water has to travel 481 km.'),
 ('jubail', 'The Gulf to Riyadh', 'Jubail', 'Riyadh', 467, None, None, None, [('Distance pumped', '467 km', WP)], 'The older supply of Riyadh. I found no flow or diameter for the pipes themselves, so only the climb is counted.'),
 ('qassim', 'Jubail to Buraydah', 'Jubail', 'Buraydah', 587, 650000, None, None, [('Length', '587 km', SWM), ('Flow', '650,000 m³ a day', SWM), ('Storage', '1,634,500 m³', SWM), ('Start of operation', 'First quarter of 2029', SWM)], 'The longest line in this atlas. Its storage holds two and a half days of its flow.'),
 ('rayis', 'Rayis to Rabigh', 'Ar Rayis', 'Rabigh', 151, 500000, None, None, [('Length', '151 km', SGP), ('Flow', '500,000 m³ a day', SGP), ('Storage', '340,000 m³', SGP), ('In operation', 'December 2026', SGP)], 'It follows the coast, so there is almost nothing to climb. All of the energy goes into friction.'),
 ('shoaibah', 'Shoaibah to Jeddah', 'Shoaibah', 'Jeddah', 122, 120000, (1.524, 1), None, [('Length', '30 km and 92 km', BV), ('Flow', '120,000 m³ a day', BV), ('Pipe', 'Steel, 1,524 mm', BV), ('New booster stations', '2', BV)], 'A large pipe with a small flow: the water moves slowly and loses little.'),
 ('taif', 'Arafat to Taif', 'Arafat', 'Taif', 45, None, None, None, [('Length', '45 km', AN), ('Tunnels', '12.5 km', AN)], 'The shortest line here, and one of the hardest: it goes up the wall of mountains behind Makkah. Tunnels save it from climbing over the top.'),
 ('abha', 'Shuqaiq to Abha', 'Shuqaiq', 'Abha', 129, 500000, None, 2200, [('Distance', 'About 129 km', SP), ('Flow', '500,000 m³ a day to Asir', SP), ('Reservoirs at Abha', '2,200 m above the sea', SP), ('Climb', 'More than 2,000 m, with tunnels', AFRY)], 'The great climb. Lifting this water takes far more energy than making it from the sea.'),
]
def slope(q, D):
    v = q / (math.pi * D * D / 4); l = math.log10(0.0005 / (3.7 * D) + 5.74 / max(v * D / NU, 4000) ** 0.9); return 0.25 / (l * l) / D * v * v / (2 * G)
def pipe(q):   # my choice when no diameter is published: the biggest flow of about 1.8 m/s, one line up to 2.4 m
    n = max(1, math.ceil(q / (1.8 * math.pi * 2.4 ** 2 / 4))); d = math.sqrt(4 * q / n / math.pi / 1.8); return math.ceil(d * 10 - 1e-9) / 10, n
def rows():
    gr = json.load(open(os.path.join(ROOT, 'specs', 'atlas_ground.json')))['lines']; out = []
    for k, name, a, b, km, cap, dia, lev, facts, txt in P:
        g = gr[k]; z = [max(0, v) for v in g['z']]; up = max(0, (lev or z[-1]) - z[0]); e = lambda h: RHO * G * h / 3.6e6 / WIRE; fr = None; d = dia
        if cap: q = cap / 86400; d = dia or pipe(q); fr = slope(q / d[1], d[0]) * km * 1000
        out.append(dict(k=k, n=name, a=a, b=b, km=km, cap=cap, up=round(up), fr=None if fr is None else round(fr), el=round(e(up), 2), ef=None if fr is None else round(e(fr), 2), dia=None if not d else [round(d[0], 3), d[1], bool(dia)], z=z, p=[g['a'], g['b']], t=txt, f=[[l, v, s[0], s[1]] for l, v, s in facts], kw=None if fr is None else round(e(up + fr) * cap / 24 / 1000)))
    return out
E = lambda s: html.escape(str(s), quote=True)
CSS = """
    .wa-climb { margin-top: 40px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 16px 14px 12px; } .wa-climb svg { display: block; width: 100%; height: auto; } .wa text, .wa-climb text { font: 13px var(--font-body); fill: var(--text-secondary); } .wa-climb .gr { stroke: var(--border-light); } .wa-climb .ln { fill: none; stroke: var(--text-tertiary); stroke-width: 1.6; cursor: pointer; } .wa-climb .hit { fill: none; stroke: transparent; stroke-width: 20; cursor: pointer; } .wa-climb .ar { fill: var(--accent); fill-opacity: .14; } .wa-climb .on { stroke: var(--accent); stroke-width: 3.4; } .wa-climb text { paint-order: stroke; stroke: var(--sheet); stroke-width: 4px; } .wa-climb text.on { fill: var(--accent); font-weight: 600; stroke: var(--sheet); stroke-width: 4px; } .wa-climb p { margin: 8px 4px 0; font-size: 14px; }
    .wa-pick { display: flex; flex-wrap: wrap; gap: 8px; margin: 18px 0 26px; } .wa-pick button { min-height: 42px; padding: 0 15px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 500 15px var(--font-body); cursor: pointer; } .wa-pick button[aria-pressed=true] { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
    .wa-one { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr); gap: 20px; } .wa-card, #waMap { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); } .wa-card { padding: 26px 28px; } .wa-card h2 { margin: 0 0 8px; } .wa-card > p { margin: 0; } #waMap { min-height: 400px; z-index: 0; } [data-theme=dark] .wa-osm { filter: invert(1) hue-rotate(180deg) brightness(.85) contrast(.9) saturate(.5); } #waMap .leaflet-control-attribution a { color: #0b5c50; }
    .wa-card dl { margin: 18px 0 0; } .wa-card dl div { padding: 10px 0; border-top: 1px solid var(--border); display: grid; grid-template-columns: 130px 1fr; gap: 4px 14px; } .wa-card dt { color: var(--text-secondary); font-size: 15px; } .wa-card dd { margin: 0; font-weight: 600; color: var(--text-primary); } .wa-card dd a { font-weight: 400; font-size: 14px; white-space: nowrap; } .wa-est { margin-top: 16px !important; padding-top: 14px; border-top: 1px solid var(--border); }
    .wa-bars { display: grid; gap: 14px; margin-top: 24px; } .wa-bar { display: grid; grid-template-columns: 190px 1fr 74px; gap: 14px; align-items: center; } .wa-bar span { font-size: 15px; } .wa-bar b { font: 500 15px var(--font-mono); text-align: right; } .wa-bar i { display: flex; height: 22px; } .wa-bar i u { display: block; height: 100%; text-decoration: none; } .wa-up { background: var(--fire); } .wa-fr { background: var(--accent); } .wa-ds { background: var(--text-tertiary); }
    .wa-key { display: flex; flex-wrap: wrap; gap: 8px 22px; margin: 18px 0 0; font-size: 14px; color: var(--text-secondary); } .wa-key span::before { content: ''; display: inline-block; width: 14px; height: 14px; margin-right: 7px; vertical-align: -2px; background: var(--c); }
    @media (max-width: 860px) { .wa-one { grid-template-columns: minmax(0, 1fr); } #waMap { min-height: 320px; } } @media (max-width: 720px) { .ip { padding-top: 110px; } .wa-card { padding: 22px 18px; } .wa-card dl div { grid-template-columns: 1fr; } .wa-bar { grid-template-columns: 1fr 74px; gap: 4px 10px; } .wa-bar span { grid-column: 1 / -1; } }
"""
JS = r"""
(function () {
var D = __D__, $ = function (i) { return document.getElementById(i); }, cur = 'abha', W, H, map, group;
var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }, n0 = function (x) { return Math.round(x).toLocaleString('en-GB'); }, tot = function (d) { return d.el + (d.ef || 0); };
function climb() {
  W = Math.max(300, $('waClimb').clientWidth); H = W < 600 ? 330 : 440; var l = 46, r = W < 600 ? 14 : 96, t = 18, b = 34, KM = 600, Z = 2700, X = function (k) { return l + (W - l - r) * k / KM; }, Y = function (z) { return t + (H - t - b) * (1 - z / Z); }, s = '', v;
  for (v = 0; v <= 2500; v += 500) s += '<line class="gr" x1="' + l + '" x2="' + (W - r) + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/><text x="' + (l - 8) + '" y="' + (Y(v) + 4) + '" text-anchor="end">' + n0(v) + '</text>'; for (v = 0; v <= KM; v += W < 600 ? 200 : 100) s += '<text x="' + X(v) + '" y="' + (H - 10) + '" text-anchor="' + (v === KM && W < 600 ? 'end' : v ? 'middle' : 'start') + '">' + v + ' km</text>';
  var pts = function (d) { return d.z.map(function (z, i) { return X(d.km * i / 160).toFixed(1) + ' ' + Y(z).toFixed(1); }); }, o = D.slice().sort(function (a, b) { return (a.k === cur) - (b.k === cur); });
  var OFF = { ras: [8, -10], jubail: [-6, -26], qassim: [8, 4], rayis: [8, 2], shoaibah: [8, -8], taif: [10, 2], abha: [10, 2] };
  o.forEach(function (d) { var p = pts(d), on = d.k === cur, e = OFF[d.k]; if (on) s += '<path class="ar" d="M' + X(0) + ' ' + Y(0) + 'L' + p.join('L') + 'L' + X(d.km) + ' ' + Y(0) + 'Z"/>'; s += '<path class="ln' + (on ? ' on' : '') + '" d="M' + p.join('L') + '"/><path class="hit" data-k="' + d.k + '" d="M' + p.join('L') + '"/>'; if (W >= 600 && !(d.k === 'shoaibah' && !on) && !(d.k === 'rayis' && cur === 'shoaibah') || on) { var x = X(d.km) + e[0], end = W < 600 && x > W * 0.6; s += '<text class="' + (on ? 'on' : '') + '" x="' + (end ? W - 8 : x) + '" y="' + (Y(d.z[160]) + (end ? -14 : e[1])) + '" text-anchor="' + (end || e[0] < 0 && d.k === 'jubail' ? 'end' : 'start') + '">' + (d.k === 'jubail' ? 'Riyadh, older' : d.k === 'rayis' && !on ? 'Jeddah and Rabigh' : d.b) + '</text>'; } });
  $('waClimb').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Ground level from the sea to each city, on one scale">' + s + '</svg>';
}
function card() {
  var d = D.filter(function (x) { return x.k === cur; })[0]; document.querySelectorAll('#waPick button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.k === cur); });
  $('waCard').innerHTML = '<h2>' + esc(d.n) + '</h2><p>' + esc(d.t) + '</p><dl>' + d.f.map(function (f) { return '<div><dt>' + esc(f[0]) + '</dt><dd>' + esc(f[1]) + ' <a href="' + esc(f[3]) + '" rel="noopener" target="_blank">' + esc(f[2]) + '</a></dd></div>'; }).join('') + '</dl><p class="wa-est"><b>My estimate:</b> ' + (d.ef == null ? 'at least ' : 'about ') + tot(d).toFixed(1) + ' kWh for each m³. The climb is ' + n0(d.up) + ' m' + (d.ef == null ? '.' : ' and friction adds ' + n0(d.fr) + ' m' + (d.dia[2] ? '' : ', with ' + (d.dia[1] > 1 ? d.dia[1] + ' pipes' : 'a pipe') + ' of ' + d.dia[0].toFixed(1) + ' m that I assumed') + '. At full flow that is about ' + n0(d.kw) + ' MW.') + '</p><div class="ip-act" style="margin-top:20px"><a class="ip-btn" href="pipeline-anywhere.html#r=' + d.p.map(function (q) { return q[0].toFixed(4) + ',' + q[1].toFixed(4); }).join(';') + '&p=' + (d.cap ? Math.min(1e7, Math.round(d.cap * 4)) : 1000000) + '&n=' + encodeURIComponent(d.a) + '|' + encodeURIComponent(d.b) + '">Design it yourself</a></div>';
  if (map) { group.clearLayers(); D.forEach(function (x) { var on = x.k === cur; L.polyline(x.p, { color: on ? '#c2560a' : '#085f53', weight: on ? 5 : 3, opacity: on ? 1 : .55, dashArray: '9 8' }).addTo(group).on('click', function () { pick(x.k); }); }); d.p.forEach(function (q, i) { L.circleMarker(q, { radius: 6, color: '#c2560a', weight: 3, fillColor: '#fff', fillOpacity: 1 }).bindTooltip(i ? d.b : d.a, { permanent: true, direction: (i ? d.p[1][1] < d.p[0][1] : d.p[0][1] < d.p[1][1]) ? "left" : "right", offset: [0, 0] }).addTo(group); }); map.invalidateSize(); map.fitBounds(d.p, { padding: [70, 70], maxZoom: 8, animate: !matchMedia('(prefers-reduced-motion: reduce)').matches }); }
}
function pick(k) { cur = k; climb(); card(); }
$('waPick').onclick = function (e) { var b = e.target.closest('button'); if (b) pick(b.dataset.k); }; $('waClimb').onclick = function (e) { var k = e.target.dataset && e.target.dataset.k; if (k) pick(k); };
if (window.L) { map = L.map('waMap', { scrollWheelZoom: false, minZoom: 4, maxZoom: 9 }); map.attributionControl.setPrefix(''); L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 9, className: 'wa-osm', attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(map); group = L.layerGroup().addTo(map); }
pick(cur); var tm; window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(climb, 150); });
})();
"""
def page(shell):
    D = rows(); top = max(d['el'] + (d['ef'] or 0) for d in D); w = lambda x: '%.2f%%' % (100 * x / top)
    bars = ''.join('<div class="wa-bar"><span>%s</span><i><u class="wa-up" style="width:%s"></u><u class="wa-fr" style="width:%s"></u></i><b>%s%.1f</b></div>' % (E(d['n']), w(d['el']), w(d['ef'] or 0), '&ge; ' if d['ef'] is None else '', d['el'] + (d['ef'] or 0)) for d in sorted(D, key=lambda d: -(d['el'] + (d['ef'] or 0))))
    bars += '<div class="wa-bar"><span>Making the water from the sea</span><i><u class="wa-ds" style="width:%s"></u></i><b>%.1f</b></div>' % (w(DESAL), DESAL)
    main = """
  <h1>The Saudi Water Atlas</h1>
  <p class="lead">Many Saudi cities are far from the sea or high above it, so their water is pumped across the desert and up the mountains. Here are seven of those lines on one scale.</p>
  <div class="wa-climb"><div id="waClimb"></div><p>Ground level in metres along each line, from its start to its city. Choose a line.</p></div>
  <div class="wa-pick" id="waPick">""" + ''.join('<button type="button" data-k="%s">%s</button>' % (d['k'], E(d['n'])) for d in D) + """</div>
  <div class="wa-one"><div class="wa-card" id="waCard" aria-live="polite"></div><div id="waMap" aria-label="Map of the lines"></div></div>
  <h2>Energy to move one cubic metre, in kWh</h2>
  <div class="wa-bars">""" + bars + """</div>
  <div class="wa-key"><span style="--c:var(--fire)">Climb</span><span style="--c:var(--accent)">Friction</span><span style="--c:var(--text-tertiary)">Desalination, a modern reverse osmosis plant</span></div>
  <p class="ip-note" style="margin-top:16px">&ge; means the flow is not published in the sources I read, so friction is missing and the real number is higher.</p>
  <h2>And one more on the way</h2>
  <p style="max-width:68ch">A 325 km system from Ras Mohaisen to Baha and Makkah was at tender stage in the source I read (<a href=\"""" + ZW[1] + """\" rel="noopener" target="_blank">Zawya</a>). It is not drawn here, because its flow and route are not published there.</p>
  <h2>How to read this atlas</h2>
  <ul>
    <li><b>Published figures</b> have their source beside them. Nothing comes from a client or from project files.</li>
    <li><b>The lines are straight.</b> They join two places on the map. They are not the real routes, and I show no station positions on purpose. The ground under a straight line is often rougher than under the real pipe.</li>
    <li><b>The energy is my estimate:</b> the climb from start to end plus friction over the published length, with pumps at 80 % and motors at 95 %. Where no diameter is published I assumed a pipe for about 1.8 m/s. Hills in between are left out, and so is energy recovered on the way down.</li>
    <li>Ground levels come from open elevation data. If you know a better public source for any figure, <a href="mailto:mohamed@abokhatwa.com?subject=Water%20Atlas">write to me</a>.</li>
  </ul>
  <link rel="stylesheet" href="vendor/leaflet-1.9.4.min.css">
  <script src="vendor/leaflet-1.9.4.min.js"></script>
"""
    return shell('water-atlas.html', 'The Saudi Water Atlas', 'Seven long water pipelines of Saudi Arabia on one scale: length, flow, climb and energy per cubic metre, with a public source for every figure.', CSS, main, JS.replace('__D__', json.dumps(D, ensure_ascii=False, separators=(',', ':'))))
if __name__ == '__main__':
    for d in rows(): print(d['k'], d['km'], d['cap'], 'climb', d['up'], 'friction', d['fr'], 'kWh/m3', d['el'], d['ef'], d['dia'], 'MW', d['kw'])
