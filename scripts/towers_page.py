"""famous-towers.html: known towers to one scale with the mechanical floors Wikipedia lists for them. Used by idea_pages.py. python3 scripts/towers_page.py prints the gaps."""
import html, json, re
W = 'https://en.wikipedia.org/wiki/'; BAR = 998.2 * 9.80665 / 1e5
# key, name, city, height, top floor height, number of that floor, year, page, mechanical floors as listed, silhouette [(share of height, half width)], one line
T = [
 ('burj', 'Burj Khalifa', 'Dubai', 828, 585.4, 154, 2009, 'Burj_Khalifa', '17-18 40-42 73-75 109-111 136-138 155 160-168', [(0, 1), (.13, .95), (.13, .84), (.27, .8), (.27, .68), (.42, .64), (.42, .52), (.55, .48), (.55, .36), (.67, .3), (.67, .2), (.78, .15), (.78, .07), (.9, .05), (1, .01)], 'Groups of plant floors about 20 to 35 floors apart. Each one feeds the homes, offices and hotel around it.'),
 ('shanghai', 'Shanghai Tower', 'Shanghai', 632, 583.5, 127, 2014, 'Shanghai_Tower', '6-7 20-21 35-36 50-51 66-67 82-83 99-100 116-117 122-124 128', [(0, 1), (.3, .88), (.6, .74), (.86, .62), (.97, .54), (1, .3)], 'One pair of plant floors about every 15 floors, like nine buildings standing on each other.'),
 ('lotte', 'Lotte World Tower', 'Seoul', 555, 486, 123, 2016, 'Lotte_World_Tower', '3-4 13 21-23 39-41 59 60 72-75 83 84 102-106 115 116', [(0, 1), (.3, .93), (.6, .75), (.85, .5), (1, .2)], 'Shops, offices, homes and a hotel share this tower, and each use gets its own plant floors.'),
 ('wtc', 'One World Trade Center', 'New York', 541.3, 386.5, 104, 2014, 'One_World_Trade_Center', '2-19 92-99 103-104', [(0, 1), (.13, 1), (.45, .86), (.77, .7), (.77, .06), (1, .02)], 'Almost all of the plant is at the two ends. The offices in between are not interrupted.'),
 ('taipei', 'Taipei 101', 'Taipei', 508.2, 438, 101, 2004, 'Taipei_101', '7-8 17-18 25-26 34 42 50 58 66 74 82 87 90 92-100', [(0, 1), (.22, .74), (.22, .72), (.29, .84), (.29, .72), (.36, .84), (.36, .72), (.43, .84), (.43, .72), (.5, .84), (.5, .72), (.57, .84), (.57, .72), (.64, .84), (.64, .72), (.71, .84), (.71, .72), (.78, .84), (.78, .45), (.87, .4), (.87, .1), (1, .02)], 'The shape tells you where to look: one plant floor in every block of eight.'),
 ('swfc', 'Shanghai World Financial Center', 'Shanghai', 492, 474, 101, 2008, 'Shanghai_World_Financial_Center', '6 18 30 42 54 66 78 89 90', [(0, 1), (.5, .9), (1, .62)], 'The most regular tower here: one plant floor every 12 floors, all the way up.'),
 ('petronas', 'Petronas Towers', 'Kuala Lumpur', 451.9, 375, 88, 1996, 'Petronas_Towers', '6-7 38-40 43 84 87-88', [(0, 1), (.6, 1), (.6, .86), (.73, .86), (.73, .7), (.8, .68), (.8, .5), (.85, .42), (.89, .14), (1, .02)], 'The plant is around the sky bridge, where people also change lifts.'),
 ('willis', 'Willis Tower', 'Chicago', 442, 413, 110, 1974, 'Willis_Tower', '29-32 64-65 88-89 104-108 109 110', [(0, 1), (.45, 1), (.45, .82), (.6, .82), (.6, .62), (.81, .62), (.81, .42), (1, .42)], 'The dark bands on the outside are the plant floors. You can count them from the street.'),
 ('jinmao', 'Jin Mao Tower', 'Shanghai', 420.5, 375, 93, 1999, 'Jin_Mao_Tower', '51-52 89-93', [(0, 1), (.3, 1), (.3, .94), (.55, .94), (.55, .87), (.72, .87), (.72, .78), (.82, .7), (.88, .5), (.92, .14), (1, .02)], 'Offices below and a hotel above. The main plant floors sit exactly where one ends and the other starts.'),
 ('empire', 'Empire State Building', 'New York', 381, 373.1, 102, 1931, 'Empire_State_Building', '87-101', [(0, 1), (.06, 1), (.06, .8), (.2, .8), (.2, .66), (.26, .66), (.26, .56), (.8, .56), (.8, .46), (.85, .42), (.85, .17), (.97, .15), (1, .05)], 'Built before most offices had air conditioning. In this list all of its plant floors are in the mast at the top.'),
 ('hancock', 'John Hancock Center', 'Chicago', 344, 321, 100, 1969, 'John_Hancock_Center', '16-17 42-43 93 99-100', [(0, 1), (1, .6)], 'Shops, offices and homes in one tower, with plant floors where the use changes.'),
]
def bands(s): return [tuple(int(x) for x in (b.split('-') * 2)[:2]) if '-' not in b else tuple(map(int, b.split('-'))) for b in s.split()]
def rows():
    out = []
    for k, n, c, h, top, nf, y, page, m, sil, txt in T:
        b = bands(m); Y = lambda f: (f - 1) * top / (nf - 1); cap = h * .985; j = []
        for a, z in b:   # neighbours read as one band
            if j and a - j[-1][1] <= 1: j[-1][1] = z
            else: j.append([a, z])
        ys = [[round(min(Y(a), cap), 1), round(min(Y(z + 1), h), 1)] for a, z in j]; free = list(zip([0] + [q[1] for q in ys], [q[0] for q in ys] + [top])); u, v = max(((u, v) for u, v in free if v > u), key=lambda q: q[1] - q[0]); gap = v - u   # clear height between plant floors
        out.append(dict(k=k, n=n, c=c, h=h, y=y, p=page, m=[list(x) for x in j], b=ys, s=sil, t=txt, top=top, nf=sum(z - a + 1 for a, z in b), gap=round(gap), ga=round(u, 1), gb=round(v, 1), bar=round(gap * BAR, 1), one=round(top * BAR, 1)))
    return out
CSS = """
    .ft-draw { margin-top: 36px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 14px 10px 10px; } .ft-mode { display: flex; flex-wrap: wrap; gap: 8px; margin: 34px 0 0; } .ft-mode button { min-height: 44px; padding: 0 16px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 500 15px var(--font-body); cursor: pointer; } .ft-mode button[aria-pressed=true] { background: var(--accent); border-color: var(--accent); color: var(--on-accent); } .ft-mode + .ft-draw { margin-top: 14px; }
    .ft-draw svg { display: block; width: 100%; height: auto; } .ft-draw text, .ft-cut text { font: 13px var(--font-body); fill: var(--text-secondary); } .gr { stroke: var(--border-light); } .tw { fill: var(--sheet-2); stroke: var(--text-tertiary); stroke-width: 1; } .tg { cursor: pointer; } .tg:focus { outline: none; } .tg:hover .tw, .tg:focus-visible .tw { stroke: var(--accent); stroke-width: 2; } .tg.on .tw { stroke: var(--accent); stroke-width: 2.4; } .tg.on text { fill: var(--accent); font-weight: 600; } .mf { fill: var(--fire); } .ground { stroke: var(--text-primary); stroke-width: 2; }
    .ft-say { margin: 12px 6px 4px !important; font-size: 16px; min-height: 3.2em; } .ft-one { display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); gap: 20px 44px; margin-top: 44px; align-items: start; scroll-margin-top: 90px; } .ft-cut { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 16px 12px; } .ft-cut svg { display: block; width: 100%; height: auto; } .ft-cut text.f { font: 500 13px var(--font-mono); fill: var(--text-primary); } .ft-cut .gapl { stroke: var(--danger); stroke-width: 2; }  .ft-cut text.g { fill: var(--danger); font-weight: 600; }
    .ft-one h2 { margin: 0 0 4px; font-size: 38px; } .ft-one dl { margin: 22px 0 0; } .ft-one dl div { display: flex; justify-content: space-between; gap: 20px; padding: 11px 0; border-top: 1px solid var(--border); } .ft-one dt { color: var(--text-secondary); } .ft-one dd { margin: 0; font: 500 15px/1.5 var(--font-mono); text-align: right; white-space: nowrap; }
    .ft-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 26px 40px; } .ft-grid h3 { margin: 0 0 6px; font-size: 19px; font-weight: 600; } .ft-grid p { margin: 0; } .ip td.n { white-space: nowrap; font-family: var(--font-mono); font-size: 14px; }
    @media (max-width: 860px) { .ft-one { grid-template-columns: minmax(0, 1fr); } .ft-cut { order: 2; } } @media (max-width: 720px) { .ip { padding-top: 110px; } .ft-say { min-height: 0; } }
"""
JS = r"""
(function () {
var D = __D__, $ = function (i) { return document.getElementById(i); }, cur = 'taipei', mode = 'floors', BAR = __BAR__;
var n0 = function (x) { return Math.round(x).toLocaleString('en-GB'); }, SHORT = { burj: 'Burj Khalifa', shanghai: 'Shanghai Tower', lotte: 'Lotte World', wtc: 'One WTC', taipei: 'Taipei 101', swfc: 'Shanghai WFC', petronas: 'Petronas', willis: 'Willis', jinmao: 'Jin Mao', empire: 'Empire State', hancock: 'Hancock' };
var SAY = { floors: 'The coloured bands are the mechanical floors: pumps, tanks, fans, chillers, transformers and lift machines. Choose a tower to cut it open.', one: 'If one water pipe ran from the top floor to the street, this is the pressure inside it. At the bottom of Burj Khalifa it would be about 57 bar. A tap wants 2 to 5.', cut: 'The solid bands are the mechanical floors. Now the pipe stops at every one of them and starts again in a tank. The pressure starts from zero each time. This is one of the main reasons these floors exist.' };
function shape(d, cx, w, Y) { var a = d.s.map(function (p) { return (cx + p[1] * w).toFixed(1) + ' ' + Y(p[0] * d.h).toFixed(1); }), b = d.s.slice().reverse().map(function (p) { return (cx - p[1] * w).toFixed(1) + ' ' + Y(p[0] * d.h).toFixed(1); }); return 'M' + a.concat(b).join('L') + 'Z'; }
/* pressure colour, 0 to 57 bar on one scale: the accent, then fire, then danger */
function zones(d) { return mode === 'one' ? [[0, d.top]] : (function () { var o = [], u = 0; d.b.concat([[d.top, d.top]]).forEach(function (b) { if (b[0] > u) o.push([u, b[0]]); u = b[1]; }); return o; })(); }
function paint(d, cx, w, Y, id) {
  var s = '<clipPath id="c' + id + '"><path d="' + shape(d, cx, w, Y) + '"/></clipPath><path class="tw" d="' + shape(d, cx, w, Y) + '"/><g clip-path="url(#c' + id + ')">', x = cx - w, k;
  if (mode === 'floors') d.b.forEach(function (b) { var h = Math.max(1.8, Y(b[0]) - Y(b[1])); s += '<rect class="mf" x="' + x + '" width="' + 2 * w + '" y="' + (Y(b[0]) - h) + '" height="' + h + '"/>'; });
  else zones(d).forEach(function (z) { var n = Math.max(1, Math.ceil((z[1] - z[0]) / 10)); for (k = 0; k < n; k++) { var lo = z[0] + (z[1] - z[0]) * k / n, hi = z[0] + (z[1] - z[0]) * (k + 1) / n, p = (z[1] - (lo + hi) / 2) * BAR, t = Math.min(1, p / 57), c = t < .4 ? 'color-mix(in srgb, var(--fire) ' + Math.round(t / .4 * 100) + '%, var(--accent))' : 'color-mix(in srgb, var(--danger) ' + Math.round((t - .4) / .6 * 100) + '%, var(--fire))'; s += '<rect style="fill:' + c + ';fill-opacity:' + (.12 + .88 * Math.min(1, p / 26)).toFixed(2) + '" x="' + x + '" width="' + 2 * w + '" y="' + Y(hi) + '" height="' + (Y(lo) - Y(hi) + .5) + '"/>'; } });
  if (mode === 'cut') d.b.forEach(function (b) { var h = Math.max(1.8, Y(b[0]) - Y(b[1])); s += '<rect style="fill:var(--text-primary)" x="' + x + '" width="' + 2 * w + '" y="' + (Y(b[0]) - h) + '" height="' + h + '"/>'; });
  return s + '</g>';
}
function draw() {
  var W = Math.max(300, $('ftDraw').clientWidth), small = W < 700, H = small ? 420 : 620, l = small ? 34 : 46, b = small ? 14 : 62, t = 12, M = 860, Y = function (y) { return t + (H - t - b) * (1 - y / M); }, step = (W - l - 6) / D.length, w = Math.min(step * .4, 34), s = '', v;
  for (v = 0; v <= 800; v += 200) s += '<line class="' + (v ? 'gr' : 'ground') + '" x1="' + l + '" x2="' + W + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/><text x="' + (l - 7) + '" y="' + (Y(v) + 4) + '" text-anchor="end">' + v + '</text>';
  D.forEach(function (d, i) { var cx = l + step * (i + .5), nm = SHORT[d.k].split(' '); s += '<g class="tg' + (d.k === cur ? ' on' : '') + '" data-k="' + d.k + '" tabindex="0" role="button" aria-label="' + d.n + ', ' + n0(d.h) + ' metres"><rect x="' + (cx - step / 2) + '" width="' + step + '" y="' + t + '" height="' + (H - t) + '" fill="transparent"/>' + paint(d, cx, w, Y, 'a' + i) + (small ? '' : '<text x="' + cx + '" y="' + (H - b + 21) + '" text-anchor="middle">' + nm[0] + '</text><text x="' + cx + '" y="' + (H - b + 38) + '" text-anchor="middle">' + nm.slice(1).join(' ') + '</text>') + '</g>'; });
  $('ftDraw').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="group" aria-label="Eleven towers to one height scale">' + s + '</svg>'; $('ftSay').textContent = SAY[mode];
}
function one() {
  var d = D.filter(function (x) { return x.k === cur; })[0], H = 640, Y = function (y) { return 14 + (H - 34) * (1 - y / d.h); }, keep = mode, s, last = 1e9; mode = 'floors'; s = '<line class="ground" x1="10" x2="300" y1="' + Y(0) + '" y2="' + Y(0) + '"/>' + paint(d, 112, 62, Y, 'z'); mode = keep;
  d.b.forEach(function (b, i) { var m = d.m[i], y = (Y(b[0]) + Y(b[1])) / 2, ty = Math.min(y, last - 16); last = ty; s += '<path d="M' + 178 + ' ' + y + 'L196 ' + ty + '" class="gr" style="stroke:var(--text-tertiary);fill:none"/><text class="f" x="201" y="' + (ty + 4) + '">' + (m[0] === m[1] ? m[0] : m[0] + ' to ' + m[1]) + '</text>'; });
  s += '<path class="gapl" fill="none" d="M34 ' + Y(d.ga) + 'H26V' + Y(d.gb) + 'H34"/><text class="g" transform="translate(17 ' + (Y(d.ga) + Y(d.gb)) / 2 + ') rotate(-90)" text-anchor="middle">' + d.gap + ' m</text>';
  $('ftCut').innerHTML = '<svg viewBox="0 0 300 ' + H + '" role="img" aria-label="' + d.n + ' with its mechanical floors numbered">' + s + '</svg>';
  $('ftCard').innerHTML = '<h2>' + d.n + '</h2><p>' + d.c + ', ' + d.y + '</p><p style="margin-top:14px;font-size:18px">' + d.t + '</p><dl>' + [['Height', d.h.toLocaleString('en-GB') + ' m'], ['Mechanical floors in the list', d.nf], ['Longest stretch without one', 'about ' + d.gap + ' m'], ['Water pressure over that stretch', 'about ' + n0(d.bar) + ' bar'], ['With one pipe from the top floor', 'about ' + n0(d.one) + ' bar']].map(function (r) { return '<div><dt>' + r[0] + '</dt><dd>' + r[1] + '</dd></div>'; }).join('') + '</dl><p class="ip-note" style="margin-top:16px">The red mark shows the longest stretch.' + (d.bar > 16 ? ' A stretch this long needs stronger pipes, pressure valves, or small plant rooms that the list does not show.' : '') + ' <a href="https://en.wikipedia.org/wiki/' + d.p + '" rel="noopener" target="_blank">Height and floors</a></p>';
}
function pick(k, go) { cur = k; draw(); one(); if (go && innerWidth < 860) $('ftOne').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
$('ftDraw').onclick = function (e) { var g = e.target.closest('.tg'); if (g) pick(g.dataset.k, true); }; $('ftDraw').onkeydown = function (e) { var g = e.target.closest('.tg'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); var k = g.dataset.k; pick(k, true); $('ftDraw').querySelector('[data-k="' + k + '"]').focus(); } };
$('ftMode').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; mode = b.dataset.m; this.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); draw(); };
pick(cur); var tm; window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(draw, 150); });
})();
"""
def page(shell):
    D = rows(); E = lambda s: html.escape(str(s), quote=True)
    tab = ''.join('<tr><td>%s</td><td class="n">%s m</td><td>%s</td></tr>' % (E(n), format(h, ',g'), E(re.sub(r'(\d+)-(\d+)', r'\1 to \2', m).replace(' to ', '\x00').replace(' ', ', ').replace('\x00', ' to '))) for k, n, c, h, top, nf, y, p, m, s, t in T)
    main = """
  <h1>Famous Towers, Cut Open</h1>
  <p class="lead">Every tall tower hides floors with no offices, no homes and no button in the lift. Here is where they are in eleven famous towers, and why.</p>
  <div class="ft-mode" id="ftMode"><button type="button" data-m="floors" aria-pressed="true">Mechanical floors</button><button type="button" data-m="one" aria-pressed="false">Pressure in one long pipe</button><button type="button" data-m="cut" aria-pressed="false">Pressure when each floor breaks it</button></div>
  <div class="ft-draw"><div id="ftDraw"></div><p class="ft-say" id="ftSay" aria-live="polite"></p></div>
  <div class="ft-one" id="ftOne"><div class="ft-cut" id="ftCut"></div><div id="ftCard" aria-live="polite"></div></div>
  <h2>What is a mechanical floor?</h2>
  <p style="max-width:68ch">A mechanical floor is a floor of a building kept for equipment: water tanks, pumps, air handling units, chillers, heat exchangers, transformers and lift machines. People do not live or work there. A tall tower needs one about every 10 to 30 floors.</p>
  <h2>Why they are there</h2>
  <div class="ft-grid">
    <div><h3>Water is heavy</h3><p>Every 10 m of height adds about 1 bar. A mechanical floor holds a tank that breaks the pressure, and the next pumps start from there.</p></div>
    <div><h3>Fire cannot wait</h3><p>Fire pumps and tanks sit high in the tower, so there is water near the fire even when the street supply fails.</p></div>
    <div><h3>Air needs short ducts</h3><p>Fresh air for 30 floors needs a very large duct. Fans in the middle feed up and down, so the ducts take less space from every floor.</p></div>
    <div><h3>The structure wants them too</h3><p>Large steel trusses often tie the core to the outer columns against the wind. Nobody rents a floor full of diagonals, so the plant goes there.</p></div>
  </div>
  <div class="ip-act"><a class="ip-btn" href="mechanical-floors-tall-buildings.html">How to decide where they go</a><a href="one-tower.html">Move the floors of a 1,006 m tower yourself</a></div>
  <h2>The list</h2>
  <div class="ip-scroll"><table><thead><tr><th>Tower</th><th>Height</th><th>Mechanical floors</th></tr></thead><tbody>""" + tab + """</tbody></table></div>
  <h2>What is exact and what is not</h2>
  <ul>
    <li>The floor numbers are from <a href="https://en.wikipedia.org/wiki/Mechanical_floor" rel="noopener" target="_blank">Wikipedia&rsquo;s list of mechanical floors</a>, and the heights from its page on each tower, read in December 2026. The list can miss small plant rooms.</li>
    <li>Heights are to one scale. Outlines are simplified, and the widths are not to scale.</li>
    <li>I placed each floor by its number, as if all floors were equally high. The real position can be several metres different.</li>
    <li>The pressure is the weight of the water only. It is my picture of the idea. The real pipes of these towers are not published.</li>
  </ul>
"""
    return shell('famous-towers.html', 'Famous Towers, Cut Open', 'Where the mechanical floors are in Burj Khalifa, Taipei 101, Shanghai Tower and eight more, drawn to one scale, and why tall buildings need them.', CSS, main, JS.replace('__D__', json.dumps(D, ensure_ascii=False, separators=(',', ':'))).replace('__BAR__', '%.6f' % BAR))
if __name__ == '__main__':
    for d in rows(): print('%-32s h %.1f floors %d gap %d m (%.0f to %.0f) %.1f bar, one pipe %.1f bar' % (d['n'], d['h'], d['nf'], d['gap'], d['ga'], d['gb'], d['bar'], d['one']), d['m'])
