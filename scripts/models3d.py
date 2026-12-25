#!/usr/bin/env python3
"""
models3d.py: puts the 3D models (figure.m3) in the articles and tool pages.

One table, one place for the captions. Each figure sits between <!--m3:key--> and <!--/m3--> so a second run
replaces it. Calculator pages are generated, so gen_calc_pages.py asks figure() for theirs.
Run: python3 scripts/models3d.py [--check]
Pictures: images/m3/<picture>-l.webp and -d.webp, shown until the model starts and wherever WebGL 2 is missing.
"""
import html, io, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = '3'
GEN = 'A general model, not one maker&rsquo;s product.'

# page: [(key, text that the figure goes in front of, scene, data attributes, picture, alt, caption)]
VES = 'A surge vessel cut open beside a person, with its gas, water, connection and the main below'
PAGES = {
 'surge-vessel': [('vessel', '<!--tm-fig-->', 'vessel', {'link': 'diff'}, 'vessel', VES,
   'The vessel of this article after a pump trip. Press Play: the gas pushes water into the main, then the returning flow squeezes it again. It starts with 3.5 m&sup3; of gas and the differential connection, the final design of the article. Then change them. The pressures come from the same method of characteristics. ' + GEN)],
 'pre-charge-pressure': [('vessel', '<h2 id="physics">', 'vessel', {'type': 'bag'}, 'vessel-bag', 'A bladder surge vessel cut open, with the rubber bag that holds the gas',
   'Where the gas sits. A bladder keeps it apart from the water; in an air-over-water vessel they touch. Press Play to see the gas grow and shrink after a pump trip. ' + GEN)],
 'surge-vessel-differential-orifice': [('vessel', '<h2 id="equations">', 'vessel', {'link': 'diff'}, 'vessel-link', 'The connection between a surge vessel and the main, cut open to show the differential orifice',
   'Choose the view called Connection, press Play and watch the flap: water leaves the vessel freely, then has to come back through the small hole. Compare it with a free connection and with a plain plate. ' + GEN)],
 'surge-vessel-type-selection': [('vessel', '<h2 id="precharge-penalty">', 'vessel', {'type': 'bag'}, 'vessel-bag', 'A surge vessel cut open, shown with a bladder or with air over water',
   'Switch between the bladder and air over water, and turn the vessel to see what each one needs around it. ' + GEN)],
 'mechanical-floors-tall-buildings': [('floor', '<h2 id="economics">', 'floor', {}, 'floor', 'A mechanical floor of a tall building with the ceiling off: chillers, heat exchangers, tanks, pumps, air handling units and electrical rooms',
   'A mechanical floor with the ceiling taken off. Show one system at a time, press any machine to read what it does, and choose &ldquo;Space to keep free&rdquo; to see the replacement route and the pull spaces. A typical floor drawn for this article, not a real building.')],
 'check-valve-hammer': [('valve', '<h2 id="decel">', 'valve', {'valve': 'check'}, 'valve-check', 'A check valve cut open while the flow slows down and turns back',
   'Press Play. The flow slows, turns back, and the disc is still on its way: that late flow is what slams. Make the flow slow down faster, then change to a nozzle valve. The closing speeds follow the curves above; they are illustrative, so use the maker&rsquo;s curve in a design.')],
 'combination-air-valves': [('valve', '<h2>2. Hydraulic Sizing', 'valve', {'valve': 'air'}, 'valve-air', 'A combination air valve cut open, with its large float, small float and two outlets',
   'One valve, three jobs: it lets the air out while the pipe fills, lets small bubbles go while it runs, and lets air in when the pipe empties. Press Play. ' + GEN)],
 'air-valves-pipeline-safety': [('valve', '<h2>3. Technical Features', 'valve', {'valve': 'air'}, 'valve-air', 'A combination air valve cut open on a pipeline that is filling with water',
   'Fill the pipe slowly, then fast, and read the knock when the last air leaves. At 0.3 m/s it stays small. The knock is a &times; V / g with a wave speed of 1,000 m/s. ' + GEN)],
 'prv-altitude-valve-fcv': [('valve', '<h2>2. Altitude Valve', 'valve', {'valve': 'prv'}, 'valve-prv', 'A pilot-operated pressure reducing valve cut open, with its diaphragm and plug',
   'Change the pressure before the valve or the flow, and see the disc move to hold the pressure after it. The model uses a flow coefficient Kv of 1,200 m&sup3;/h when fully open. ' + GEN)],
 'surge-relief-valve-sizing': [('valve', '<h2 id="int-pump">', 'valve', {'valve': 'relief', 'dn': '250'}, 'valve-relief', 'A spring-loaded surge relief valve cut open while it discharges',
   'The valve stays shut until the pressure reaches its set point, then lifts and lets water out. Change the set point and the size. It is a simpler picture of one wave at the pump; the results of the worked example are in the charts. ' + GEN)],
 'surge-anticipating-valve-vs-relief': [('valve', '<h2 id="results">', 'valve', {'valve': 'relief'}, 'valve-relief', 'A spring-loaded surge relief valve cut open while it discharges',
   'The relief valve waits for the high pressure. Play it and note when it starts to open; an anticipating valve would already be open by then. ' + GEN)],
 'water-hammer-control-valve': [('valve', '<!--tm-fig-->', 'valve', {'valve': 'butterfly', 'len': '2'}, 'valve-butterfly', 'A butterfly valve cut open while it closes on a flowing main',
   'A butterfly valve closing on a 2 km main. Look at the flow in the readings: most of it stops in the last part of the movement, so the time that matters is shorter than the closing time. ' + GEN)],
 'valve-closure-gravity-main': [('valve', '<h2 id="time">', 'valve', {'valve': 'butterfly'}, 'valve-butterfly', 'A butterfly valve cut open while it closes on a flowing main',
   'Move the closing time and the length of the main, then press Play: the disc turns at a steady speed but the flow does not stop at a steady speed. A smaller, separate example from the main in this article. ' + GEN)],
 'cavitation-prvs-fcvs': [('valve', '<h2>3. Design Example', 'valve', {'valve': 'prv', 'p1': '14', 'set': '2'}, 'valve-cav', 'A pressure reducing valve cut open with bubbles forming at the seat',
   'The example above. Its 15 and 3 bar are absolute pressures; a gauge reads about 1 bar less, so the gauges here show 14 and 2. The bubbles form at the narrow gap and break against the metal after it. Lower the pressure before the valve and see when they stop. ' + GEN)],
 'control-valve-transients-hammer': [('valve', '<h2 id="practice">', 'valve', {'valve': 'prv'}, 'valve-prv', 'A pilot-operated pressure reducing valve cut open, with its diaphragm and plug',
   'What the word &ldquo;opening&rdquo; means in the table above: the pilot changes the pressure over the diaphragm, and the disc needs time to follow. This model shows steady positions only. ' + GEN)],
 'potable-pump-station-anatomy': [('station', '<h2 id="duty">', 'station', {}, 'station', 'A pumping station with the roof off: tank, suction header, four pumps, discharge header, flow meter, surge vessel and switchgear',
   'The station of this article with the roof off: three duty pumps and one standby, 260 m&sup3;/h each. Ask for more flow, take pumps out of service, or lower the water level and read the suction head. The layout is general, not a real station. To go inside one, <a href="pump-station-walk.html">walk through a full station</a>.')],
 'wastewater-pump-station-design': [('well', '<h2 id="int-ww">', 'station', {'mode': 'sewage'}, 'well-sewage', 'A round sewage wet well cut open, with two submersible pumps, sloping floor, start and stop levels',
   'The worked example above, running: 60 L/s pumps and 5.4 m&sup3; between start and stop. The two pumps take turns. Make the volume smaller and the starts go over the limit. General layout, 24 times faster than real time.')],
 'wet-well-vortex-design': [('well', '<h2>3. Advanced Solutions', 'station', {'mode': 'wet'}, 'well', 'A wet well cut open, with the suction bell of a vertical pump and a vortex on the water surface',
   'The table above as a wet well. Lower the water or raise the flow until the submergence is less than S = D(1 + 2.3 Fr), and a vortex carries air into the pump. The shape of the vortex is drawn to explain, not calculated.')],
 'parallel-series-pump-operation': [('station', '<!--tm-fig-->', 'station', {}, 'station', 'Four pumps in parallel between a suction header and a discharge header',
   'Pumps in parallel: one suction header, one discharge header, a check valve on every pump. Raise the flow and the next pump joins. Each pump is counted at its duty flow here; the fall in flow per pump is in the model below.')],
 'one-tower': [
  ('tower', '  <!-- ================= SYSTEM CARDS', 'tower', {}, 'tower', 'The tower with one corner open, showing its floors, core, risers and mechanical floors',
   'The same tower in three dimensions. It follows the settings at the top of the page. Press a mechanical floor to go to it. Shapes are simple; the heights and the breaks are those of the model.'),
  ('floor', '  <!-- ================= SYSTEM CARDS', 'floor', {'zone': '112'}, 'floor', 'A mechanical floor of a tall building with the ceiling off',
   'Inside one of the mechanical floors. Show one system at a time, or press a machine to read what it does. A typical floor, not a real building.')],
 'pipeline-anywhere': [('route', '  <section class="pa-st-sec">', 'route', {}, 'route', 'The chosen pipeline as a long 3D model of the ground, with its pumping stations and the pressure line above it',
   'Your route as a model you can turn. The blue sheet is the pressure in the pipe, darker where it is higher. Heights are drawn larger than lengths, by the number shown; stations, tanks and vessels are symbols, not to scale.')],
}
SZ = ' in its real size beside a person'
CALC = {
 'tank-sizing-calculator': ('tank', 'The calculated water tank' + SZ, 'Your answer in its real size, with the three parts of the volume. It changes with the inputs above. The water depth is a choice for the picture, so check it against your site.'),
 'storage-reservoir-volume-calculator': ('reservoir', 'The calculated reservoir' + SZ, 'Your answer in its real size, with the balancing, emergency and fire volumes. The 5 m water depth is a choice for the picture, so check it against your site.'),
 'fire-pump-storage-calculator': ('fire', 'The calculated fire water tank' + SZ, 'Your fire water in its real size. The 3 m water depth is a choice for the picture, so check it against your site.'),
 'hot-water-storage-calculator': ('hot', 'The calculated hot water vessels' + SZ, 'Your storage in its real size, in vessels of up to 5 m&sup3;. Hot water stays at the top, cold water enters at the bottom.'),
 'surge-vessel-sizing-calculator': ('vessel', 'The calculated surge vessel' + SZ, 'Your vessel in its real size, cut open, with the gas and water of normal running. Above 200 m&sup3; it is shared between two or three vessels. The shape is general: the maker decides the real one.'),
 'thrust-block-calculator': ('thrust', 'The calculated thrust block' + SZ, 'Your block in its real size, against the soil that has to hold it. The area on the soil and the force come from the calculator; the depth of the block is drawn, not designed.'),
 'pipe-flotation-buoyancy-calculator': ('float', 'The pipe in its trench with ground water' + SZ, 'Your pipe in its trench. When the safety factor falls below 1.0 the pipe comes up. Lower the cover to try it.'),
 'pipe-deflection-iowa-calculator': ('deflect', 'A flexible pipe that gets flatter under the soil' + SZ, 'The calculated change of shape on a pipe of 1 m, drawn 5 times larger so it can be seen. Choose True shape for the real one.'),
}

# models that others may put in their own pages: picture name -> (address in embed.html, height of the frame)
EMBED = {'vessel': 'vessel', 'vessel-bag': 'bladder-vessel', 'vessel-link': 'vessel', 'floor': 'mechanical-floor', 'valve-check': 'check-valve', 'valve-air': 'air-valve', 'valve-prv': 'pressure-reducing-valve', 'valve-cav': 'pressure-reducing-valve', 'valve-relief': 'relief-valve', 'valve-butterfly': 'butterfly-valve', 'station': 'pump-station', 'well-sewage': 'wastewater-station', 'well': 'wet-well'}
NAMES = {'vessel': 'Surge vessel, cut open', 'bladder-vessel': 'Bladder surge vessel, cut open', 'mechanical-floor': 'Mechanical floor of a tall building', 'check-valve': 'Check valve, cut open', 'air-valve': 'Combination air valve, cut open', 'pressure-reducing-valve': 'Pressure reducing valve, cut open', 'relief-valve': 'Surge relief valve, cut open', 'butterfly-valve': 'Butterfly valve closing on a main', 'pump-station': 'Pump station with four pumps', 'wastewater-station': 'Wastewater pump station', 'wet-well': 'Wet well and the vortex'}

def figure(key, scene, data, pic, alt, cap, ind=''):
    at = ''.join(' data-%s="%s"' % (k, html.escape(v)) for k, v in data.items()) + (' data-embed="%s"' % EMBED[pic] if pic in EMBED else '')
    im = ''.join('<img class="m3-ph %s" src="images/m3/%s-%s.webp" width="900" height="480" loading="lazy" decoding="async" alt="%s">' % (t, pic, t, html.escape(alt) if t == 'l' else '') for t in 'ld')
    return ('%s<!--m3:%s--><link rel="stylesheet" href="m3d.css?v=%s"><figure class="m3" id="m3-%s" data-m3="%s"%s data-alt="%s"><div class="m3-stage">%s</div><figcaption>%s</figcaption></figure><script src="m3-load.js?v=%s" defer></script><!--/m3-->\n'
            % (ind, key, V, key, scene, at, html.escape(alt), im, cap, V))

def calc(slug):
    if slug not in CALC: return ''
    s, alt, cap = CALC[slug]
    return figure('size', 'size', {'size': s}, 'size-' + s, alt, cap)

def build(page, src):
    src = re.sub(r'[ \t]*<!--m3:.*?<!--/m3-->\n', '', src, flags=re.S)
    for key, before, scene, data, pic, alt, cap in PAGES[page]:
        assert src.count(before) == 1, (page, before, src.count(before))
        src = src.replace(before, figure(key, scene, data, pic, alt, cap) + before)
    return src

def embed():
    first = {}
    for p, fs in PAGES.items():
        for key, _b, scene, data, pic, alt, _c in fs:
            if pic in EMBED and EMBED[pic] not in first and p != 'one-tower': first[EMBED[pic]] = dict(m3=scene, data=data, alt=alt, page=p + '.html', name=NAMES[EMBED[pic]])
    assert set(first) == set(NAMES), set(NAMES) ^ set(first)
    return io.open(os.path.join(ROOT, 'scripts/_tmpl_embed.html'), encoding='utf-8').read().replace('{MODELS}', json.dumps(first, ensure_ascii=False, separators=(',', ':'))).replace('{V}', V)

def main(check):
    stale = []; f = os.path.join(ROOT, 'embed.html'); n = embed()
    if not os.path.exists(f) or io.open(f, encoding='utf-8').read() != n:
        stale.append('embed')
        if not check: io.open(f, 'w', encoding='utf-8').write(n)
    for p in PAGES:
        f = os.path.join(ROOT, p + '.html'); s = io.open(f, encoding='utf-8').read(); n = build(p, s)
        if n != s:
            stale.append(p)
            if not check: io.open(f, 'w', encoding='utf-8').write(n)
    miss = sorted({q for fs in PAGES.values() for *_, q, _a, _c in fs} | {'size-' + c[0] for c in CALC.values()})
    miss = [m + t for m in miss for t in ('-l', '-d') if not os.path.exists(os.path.join(ROOT, 'images/m3', m + t + '.webp'))]
    if check and (stale or miss): sys.exit('3D models: run python3 scripts/models3d.py; stale %s, pictures missing %s' % (stale[:4], miss[:4]))
    print('3D models %s (%d pages, %d calculators)%s' % ('up to date' if check else 'placed', len(PAGES), len(CALC), '; pictures missing: %d' % len(miss) if miss else ''))

if __name__ == '__main__': main('--check' in sys.argv)
