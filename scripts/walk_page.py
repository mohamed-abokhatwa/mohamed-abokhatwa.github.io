#!/usr/bin/env python3
"""Writes pump-station-walk.html. The curves after the power failure are those of surge-vessel.html (its const D), so both pages show the same numbers.
  python3 scripts/walk_page.py [--check]"""
import html, io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE]
import idea_pages as ip
NAME = 'pump-station-walk.html'; V3 = '3'; V = '1'

# name, text, where the visitor stands, the point looked at, opened or not, links
STOPS = [
 ('At the door', 'This station lifts 2,520 m³/h to a tank 12 km away. Three pumps work and the fourth one waits.', [-12.4, 5.0], [-1, 1.5, -1.5], 0, [('potable-pump-station-anatomy.html', 'The parts of a pump station')]),
 ('The water comes in', 'The tank behind this wall stands full, 5 m above the pumps, so they never run dry. The pipe here is wide and the water is slow, about 1 m/s.', [-12.95, -8.05], [-6.9, 2.05, -7.75], 0, [('reading-pump-curves.html', 'NPSH and the rest of a pump curve')]),
 ('Inside a running pump', 'Water enters at the middle of the wheel and is thrown outwards into the casing. Each pump lifts 840 m³/h by 80 m and takes 229 kW.', [-1.75, .55], [-4.5, 1.12, -.35], 1, [('system-head-curve-operating-point.html', 'Where a pump really operates'), ('pump-power-calculator.html', 'Find the power of your pump')]),
 ('The check valve', 'The flow holds this flap open. When the pump stops, the flap has to be shut before the water turns back, or it slams.', [-2.35, -1.1], [-5.17, 1.95, -1.75], 1, [('check-valve-hammer.html', 'Why check valves slam')]),
 ('The header and the meter', 'All the pumps push into one pipe. The gauge shows 85 m: half of the lift of the pumps goes into height, the other half into friction along 12 km.', [7.7, -1.0], [7.65, 2.25, -4.6], 0, [('darcy-weisbach-calculator.html', 'Find the head loss in your pipe')]),
 ('The surge vessel', 'It holds 20 m³: water below, 3.5 m³ of compressed air above. It does nothing at all until the day the power fails.', [10.3, 2.4], [12.3, 3.75, -4.6], 1, [('surge-vessel.html', 'How to size a surge vessel'), ('surge-vessel-sizing-calculator.html', 'Size one for your main')]),
 ('Switchgear and the red button', 'Each pump has its own panel, so one fault does not stop the others. The red button stops everything at once.', [-1.5, 3.5], [1.9, 1.35, 6.2], 0, [('pump-start-stop-vfd-ramp-surge.html', 'Starting and stopping pumps gently')]),
 ('The power fails', 'Press “Cut the power”. All pumps stop at once, and the vessel is the only thing that still pushes.', [8.4, 2.5], [11.1, 3.4, -4.6], 1, [('your-pipeline-pump-trip.html', 'The same event on your own pipeline')]),
]
E = html.escape
CSS = """
    .ip.wkp { padding-top: 128px; max-width: 1360px; } .wkp h1 { margin-bottom: 14px; } .wkp .lead { margin-bottom: 26px; }
    #walk { margin: 0; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); overflow: hidden; scroll-margin-top: 80px; }
    #wk-stage { position: relative; height: min(64vh, 700px); min-height: 440px; background: var(--sheet-2); overflow: hidden; } #wk-cv { position: absolute; inset: 0; width: 100%; height: 100%; display: block; touch-action: none; cursor: grab; outline-offset: -3px; transition: filter 1s; } #wk-cv:active { cursor: grabbing; } #walk.dim #wk-cv { filter: brightness(.66) saturate(.92); }
    .wk-ph { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; } .wk-ph.d { display: none; } [data-theme="dark"] .wk-ph.d { display: block; } [data-theme="dark"] .wk-ph.l { display: none; } #walk.on .wk-ph { display: none; }
    #wk-labs { position: absolute; inset: 0; pointer-events: none; overflow: hidden; } #wk-labs .o3-l { position: absolute; left: 0; top: 0; white-space: nowrap; font: 600 13px/1 var(--font-body); color: var(--text-primary); background: var(--sheet); border: 1px solid var(--border); border-radius: 3px; padding: 5px 8px; visibility: hidden; } #wk-labs .o3-g { font: 500 13.5px/1 var(--font-mono); font-variant-numeric: tabular-nums; }
    .wkp button { font: 600 14px/1.2 var(--font-body); min-height: 40px; padding: 0 14px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); cursor: pointer; } .wkp button:hover { border-color: var(--accent); } .wkp button[aria-pressed="true"] { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
    .wkp button.go { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
    #wk-tools { position: absolute; right: 12px; top: 12px; display: flex; flex-wrap: wrap; gap: 6px; justify-content: flex-end; }
    #wk-plan { position: absolute; right: 12px; bottom: 12px; width: 268px; background: var(--sheet); border: 1px solid var(--border); border-radius: 3px; padding: 6px; cursor: pointer; line-height: 0; } #wk-plan svg { width: 100%; height: auto; } #wk-plan .r { fill: var(--sheet-2); stroke: var(--text-secondary); stroke-width: .12; } #wk-plan .m { fill: var(--text-secondary); opacity: .32; } #wk-plan .s { fill: var(--sheet); stroke: var(--accent); stroke-width: .14; } #wk-plan text { font: 600 1.1px var(--font-body); fill: var(--text-primary); text-anchor: middle; } #wk-plan .v { fill: var(--fire); opacity: .3; } #wk-me circle { fill: var(--fire); }
    #wk-hint { position: absolute; left: 12px; bottom: 12px; font: 500 13px/1.35 var(--font-body); color: var(--text-secondary); background: var(--sheet); border: 1px solid var(--border); border-radius: 3px; padding: 7px 10px; pointer-events: none; transition: opacity .6s; } #wk-hint.gone { opacity: 0; }
    .wk-side { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 18px 34px; padding: 18px 20px 20px; border-top: 1px solid var(--border); align-items: start; }
    #wk-steps { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 16px; } .wkp #wk-steps button { min-width: 40px; padding: 0; } #wk-steps button[aria-current="step"] { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
    .wkp #wk-t { font: 600 22px/1.25 var(--font-body); color: var(--text-primary); letter-spacing: -.01em; margin: 0 0 6px; } #wk-x { font-size: 16.5px; line-height: 1.55; margin: 0 0 16px; max-width: 60ch; min-height: 3.1em; }
    #wk-n { display: grid; grid-template-columns: 1fr 1fr; gap: 1px; background: var(--border); border: 1px solid var(--border); margin: 0; } #wk-n div { background: var(--sheet); padding: 10px 13px; font: 500 13px/1.3 var(--font-body); color: var(--text-secondary); } #wk-n b { display: block; font: 500 19px/1.25 var(--font-mono); font-variant-numeric: tabular-nums; color: var(--text-primary); white-space: nowrap; } #wk-n.hot div:first-child b { color: var(--fire); }
    #wk-ev { grid-column: 1 / -1; order: -1; border-bottom: 1px solid var(--border); padding-bottom: 16px; } #wk-ev[hidden] { display: none; } .wk-row { display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; } .wk-row input { flex: 1 1 180px; accent-color: var(--accent); min-height: 32px; } #wk-clock { font: 500 13.5px var(--font-mono); color: var(--text-secondary); min-width: 96px; text-align: right; }
    #wk-chart { margin-top: 12px; } #wk-chart svg { display: block; width: 100%; height: 106px; } #wk-chart text { font: 500 11.5px var(--font-mono); fill: var(--text-secondary); } .wk-key { display: flex; flex-wrap: wrap; gap: 4px 18px; font: 500 13px/1.4 var(--font-body); color: var(--text-secondary); margin-top: 6px; } .wk-key i { display: inline-block; width: 16px; height: 3px; vertical-align: middle; margin-right: 6px; } .wk-key i.dash { height: 0; border-top: 2px dashed var(--fire); }
    #walk.off #wk-tools, #walk.off #wk-plan, #walk.off #wk-hint, #walk.off .wk-side, #walk:not(.on) #wk-plan, #walk:not(.on) #wk-hint { display: none; }
    #walk:fullscreen { display: flex; flex-direction: column; border: 0; } #walk:fullscreen #wk-stage { flex: 1; height: auto; min-height: 0; } #walk:fullscreen #wk-x { min-height: 0; } #walk:fullscreen .wk-side { padding: 12px 18px; }
    .wk-list { list-style: none; padding: 0 !important; max-width: none !important; display: grid; grid-template-columns: 1fr 1fr; gap: 0 44px; counter-reset: s; } .wk-list li { counter-increment: s; border-top: 1px solid var(--border); padding: 16px 0 18px 40px; margin: 0 !important; position: relative; } .wk-list li::before { content: counter(s); position: absolute; left: 0; top: 16px; font: 500 17px/1.5 var(--font-mono); color: var(--accent); } .wk-list b { display: block; } .wk-list a { display: inline-block; margin: 6px 16px 0 0; }
    @media (max-width: 860px) { .ip.wkp { padding: 108px 14px 60px; } #wk-stage { height: 56vh; min-height: 380px; } #wk-plan { width: 148px; right: 8px; bottom: 8px; padding: 3px; } #wk-tools { left: 8px; right: 8px; top: 8px; justify-content: flex-start; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; } .wkp #wk-tools button { flex: none; padding: 0 11px; font-size: 13px; } #wk-hint { left: 8px; bottom: 8px; max-width: calc(100% - 190px); font-size: 12px; } .wk-side { grid-template-columns: 1fr; padding: 14px; } .wkp #wk-steps { flex-wrap: nowrap; gap: 4px; } .wkp #wk-steps button { flex: 1; min-width: 0; } .wk-list { grid-template-columns: 1fr; } #wk-n b { font-size: 17px; } }
    @media print { #walk { display: none; } }
"""
def data():
    s = io.open(os.path.join(ROOT, 'surge-vessel.html'), encoding='utf-8').read(); d = json.loads(re.search(r'const D=(\{.*?\});', s, re.S).group(1)); r = d['runs']['3.5']
    assert abs(r['max'] - 119.15) < .01 and abs(r['min'] - 4.33) < .01 and abs(r['vg'] - 16.17) < .01, 'the article has new numbers: change the texts here and in m3d-walk.js'
    assert '165 to 190 m' in s and 'limit' in s
    Q, H = .7, 80.0; kw = 1000 * 9.81 * Q / 3 * H / .8 / 1000   # the numbers in the texts: 840 m3/h each, 229 kW, half lift and half friction, about 1 m/s in DN900
    assert round(Q * 3600) == 2520 and round(kw) == 229 and abs((44.8 - 5) / H - .5) < .01 and .9 < Q / (3.1416 * .89 ** 2 / 4) < 1.2
    return dict(t=[0] + d['t'], h=[85.0] + r['h'], vg=[3.5] + d['vg'], ut=[0] + d['ut'], uh=[85.0] + d['uh'])
def page():
    stops = [dict(t=t, x=x, at=at, see=see, open=o, **({'ev': 1} if i == len(STOPS) - 1 else {})) for i, (t, x, at, see, o, _l) in enumerate(STOPS)]
    J = lambda q: json.dumps(q, ensure_ascii=False, separators=(',', ':'))
    lis = ''.join('<li><b>%s</b>%s<br>%s</li>' % (E(t), E(x if i < len(STOPS) - 1 else 'All pumps stop at once. With the vessel the pressure on the line stays between 4.3 m and 119 m. Without it the water column breaks and the peaks reach 165 to 190 m.'), ''.join('<a href="%s">%s</a>' % (h, E(n)) for h, n in l)) for i, (t, x, _a, _s, _o, l) in enumerate(STOPS))
    pic = ''.join('<img class="wk-ph %s" src="images/m3/walk-%s.webp" width="1280" height="700" alt="%s">' % (t, t, 'The hall of a pump station seen from the door: four pumps, two large pipes and a tall surge vessel' if t == 'l' else '') for t in 'ld')
    main = """
<h1>Walk through a pump station</h1>
<p class="lead">Look round at eye height, open a running pump, then cut the power and watch what saves the pipeline.</p>
<div id="walk">
  <div id="wk-stage">%s<canvas id="wk-cv" tabindex="0" role="img" aria-label="Pump station in 3D, seen by a visitor. Turn with the left and right arrow keys, walk with up and down."></canvas><div id="wk-labs"></div>
    <div id="wk-tools" class="wk-over"><button type="button" id="wk-in" aria-pressed="false">Look inside</button><button type="button" id="wk-snd" aria-pressed="false">Sound</button><button type="button" id="wk-full">Full screen</button></div>
    <div id="wk-plan" class="wk-over"></div><div id="wk-hint" class="wk-over">Drag to look round. Tap the floor to walk there.</div></div>
  <div class="wk-side">
    <div><div id="wk-steps" role="group" aria-label="Stops of the tour">%s</div><div aria-live="polite"><h2 id="wk-t">%s</h2><p id="wk-x">%s</p></div><button type="button" class="go" id="wk-next">Next</button></div>
    <div id="wk-n"><div><b>85 m</b>Pressure at the station</div><div><b>2,520 m³/h</b>Flow in the main</div><div><b>3.5 m³</b>Air in the vessel</div><div><b>3 of 4</b>Pumps running</div></div>
    <div id="wk-ev" hidden><div class="wk-row"><button type="button" class="go" id="wk-play">Cut the power</button><button type="button" id="wk-on">Power on again</button><button type="button" data-ves="1" aria-pressed="true">With the vessel</button><button type="button" data-ves="0" aria-pressed="false">Without it</button><input type="range" id="wk-bar" min="0" max="1000" value="0" aria-label="Time after the power failure"><span id="wk-clock">0 s of 150</span></div>
      <div id="wk-chart"></div><div class="wk-key"><span><i style="background:var(--accent)"></i>Pressure at the station with the vessel, m</span><span><i style="background:var(--fire)"></i>Without it</span><span><i class="dash"></i>Limit of the pipe, 136 m</span></div></div>
  </div>
</div>
<h2>What you see on the way</h2>
<ol class="wk-list">%s</ol>
<h2>Where the numbers come from</h2>
<p>The station feeds the 12 km DN800 main of the <a href="surge-vessel.html">surge vessel article</a>. The curves after the power failure are the results of that article, shown six times faster. In that study the pumps stop at once and the line is flat. The machines are general ones and belong to no maker. The hall is a teaching model, so do not build from it.</p>
""" % (pic, ''.join('<button type="button" aria-label="Stop %d: %s"%s>%d</button>' % (i + 1, E(q[0]), ' aria-current="step"' if not i else '', i + 1) for i, q in enumerate(STOPS)), E(STOPS[0][0]), E(STOPS[0][1]), lis)
    s = ip.shell(NAME, 'Walk Through a Pump Station', 'Walk through a full pump station in 3D: look inside a running pump, read the gauges, then cut the power and see how the surge vessel protects 12 km of pipe.', CSS, main).replace('<main class="ip">', '<main class="ip wkp">')
    s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', r'\1https://abokhatwa.com/images/m3/walk-og.jpg', s)
    js = '<script>window.WALKSTOPS=%s;window.WALK=%s;</script>\n' % (J(stops), J(data())) + ''.join('<script src="%s?v=%s" defer></script>\n' % (f, v) for f, v in (('model3d.js', V3), ('model3d-parts.js', V3), ('m3d-plant.js', V3), ('m3d-walk.js', V)))
    return s.replace('</body>', js + '</body>')
if __name__ == '__main__':
    f = os.path.join(ROOT, NAME); old = io.open(f, encoding='utf-8').read() if os.path.exists(f) else ''; new = page()
    N = lambda s: re.sub(r'<ul class="nav-links"[\s\S]*?</ul>\s*(?=<)|"date(?:Published|Modified)": ?"[^"]*"|<meta property="article:[^>]*>', '', s)
    if '--check' in sys.argv:
        if N(old) != N(new): raise SystemExit('walk_page: %s differs, run python3 scripts/walk_page.py' % NAME)
        print('walk_page: up to date')
    else: io.open(f, 'w', encoding='utf-8').write(new); print('walk_page: written')
