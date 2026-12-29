"""surge-benchmark.html: The Open Surge Benchmark. The numbers in the text come from benchmark/problems.py and benchmark/data. Used by idea_pages.py."""
import html, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'benchmark'))
from problems import P
E = html.escape
D = {k: json.load(open(os.path.join(ROOT, 'benchmark', 'data', 'osb-%02d.json' % k), encoding='utf-8')) for k in P}
LEVEL = [('Waves in pipes', range(1, 7)), ('Devices, vapour and air', range(7, 12)), ('Full system', (12,)), ('Critical events: what really breaks pipes, pumps and stations', range(13, 25))]
DOI = 'https://doi.org/' + next(l.split('\t')[1] for l in open(os.path.join(ROOT, 'specs', 'dois.tsv'), encoding='utf-8') if l.startswith('surge-benchmark.html'))
LD = json.dumps({'@context': 'https://schema.org', '@type': 'Dataset', 'name': 'The Open Surge Benchmark', 'description': '24 water hammer problems with checked reference solutions, for testing any surge analysis program or spreadsheet.', 'url': 'https://abokhatwa.com/surge-benchmark.html', 'identifier': DOI, 'sameAs': DOI, 'version': '1.0', 'license': 'https://creativecommons.org/licenses/by/4.0/', 'isAccessibleForFree': True, 'creator': {'@type': 'Person', 'name': 'Mohamed Abokhatwa', 'url': 'https://abokhatwa.com/about.html'}, 'keywords': ['water hammer', 'surge analysis', 'hydraulic transients', 'benchmark']}, ensure_ascii=False)
START = 14   # the problem shown first
# what happens, what it tests, the trap; {hi} {hit} {lo} {lot} are filled from the answers
TXT = {
 1: ('A reservoir feeds a level pipe. The valve at the far end shuts at once. There is no friction.', 'The size of the first jump, the wave speed and the travel time.', 'Every jump must be exactly 101.94 m on each side of the reservoir level, with square corners. Round corners mean the time step is too long or does not fit the pipe.'),
 2: ('The same pipe, but the open area of the valve falls to zero in a straight line over 6 s. The valve discharges to the open air, so its flow is Q0 x opening x &radic;(H / 100).', 'A valve as a moving boundary, where flow and pressure depend on each other.', 'The highest head comes at {hit} s, long before the valve is shut. A program that lowers the <b>flow</b> in a straight line gives another answer.'),
 3: ('A 15 km line with friction. The valve at the end shuts at once.', 'Line packing: friction keeps feeding water into the pipe behind the wave.', 'The first jump only reaches 222.7 m. The head then climbs for 30 s to {hi} m. The hand formula misses the last 48 m.'),
 4: ('Two pipes of different size, joined end to end. The valve at the end of the small one shuts at once. There is no friction.', 'What a change of diameter sends back and lets through.', 'The first jump reaches 247.3 m. The highest, {hi} m, comes later, when reflections add up.'),
 5: ('A main with a side branch that is closed at its end. The valve on the main shuts at once. There is no friction.', 'Three pipes meeting at one point, and a closed end.', 'No water was flowing in the branch, yet its closed end reaches 295.8 m. Branches left out of a model hide this.'),
 6: ('The main splits into two ways round and joins again. One way is 400 m, the other 600 m. The valve at the end shuts at once. There is no friction.', 'Networks: waves that take two ways and meet again.', 'The highest head in the first 20 s is {hi} m, far above the first jump of 267.3 m, and it comes near the very end. A short run misses it.'),
 7: ('A low reservoir and a fast flow. After the valve shuts, the head at the valve falls to vapour pressure and a pocket of vapour opens there. Then it closes.', 'Column separation with one cavity, at the valve.', 'The second blow is higher than the first: {hi} m against 162.7 m. Without a cavity model the head falls to values that cannot exist.'),
 8: ('A turbine at the end of a 5 km tunnel stops at once. The water has nowhere to go but up a surge tank.', 'Slow swings of a whole water column, over 25 minutes.', 'The answer hardly depends on the wave speed. It depends on the friction and the width of the tank. A radius typed as a diameter is the usual slip.'),
 9: ('The pump stops dead at time zero and its check valve is shut. The air vessel alone feeds the 3 km main, then takes the water back.', 'The gas law, and the vessel as a boundary.', 'The gas law needs absolute pressure. With gauge pressure the highest head comes out 3 m too low. The gas grows to {vmax} m&sup3;, so the shell must be larger than that.'),
 10: ('The power fails. The pump slows down by its own inertia. The check valve shuts, without slam, when the flow reaches zero.', 'Pump run-down and the check valve.', 'Some catalogues give GD&sup2;, which is four times the inertia. With that mistake the lowest head at the pump comes out at 32 m, not 12 m.'),
 11: ('A pipe full of still water, with 2 m&sup3; of air trapped at its closed end, at atmospheric pressure. The valve at the reservoir opens at once.', 'Rapid filling against trapped air.', 'A reservoir of only 30 m gives {hi} m. That is more than five times the reservoir level.'),
 12: ('A complete pumping main with a hill: pump, check valve, air vessel, friction and ground levels. The power fails.', 'All the parts working together, and where to look for the lowest pressure.', 'The pump end looks safe. The hill at 2,700 m does not: the head there falls to 28.45 m while the pipe is at 36 m. That is 7.6 m below atmospheric.'),
 13: ('The pump stops and the water slows down. At 4.27 s it turns and runs back. The check valve is slow and shuts only at 4.75 s.', 'Check valve slam: the price of a late valve.', 'A valve that shuts just as the water turns gives 129.8 m. This one is half a second late and gives {hi} m. Programs with a perfect check valve never show it.'),
 14: ('A pump lifts water over a hill only 300 m away. The power fails, the head on the hill falls to vapour pressure, and the water column breaks.', 'Column separation at a high point, far from any valve.', 'The pocket on the hill grows to 1,990 litres and stays for half a minute. Then it closes and the head jumps to {hi} m, almost three times the steady head. A run of 30 s sees nothing wrong.'),
 15: ('The same pump, pipe and hill as problem 14. A small tank now stands on the hill, behind a check valve, so it can only give water.', 'A one-way tank, and how little water is needed.', 'The tank gives 4.5 m&sup3; and the column never breaks. The highest head on the hill is {hi} m, not 180.95 m. A program that lets water flow back into the tank gives another answer.'),
 16: ('A booster pump in the middle of a line loses its power. The head rises on its suction side and falls on its delivery side, both at once.', 'A pump between two pipes.', 'The suction pipe climbs from 32.2 m to {hi} m. It is often the weaker pipe, and many studies only look at the delivery side. When the suction head is the higher one, water keeps passing through the idle pump.'),
 17: ('Two equal pumps run side by side. One loses its power. The other keeps running at full speed.', 'Pumps in parallel, and the danger to the healthy one.', 'The pressure looks harmless. But the pump that stays is pushed to {q2} % of its rated flow, which can overload the motor and damage the impeller.'),
 18: ('The flow at the end of the line is stopped in 3 s. A relief valve beside it opens and lets water out.', 'A relief valve that opens with pressure.', 'Without the relief valve the head reaches 230.8 m. With it, {hi} m. The answer depends on how the valve opens between 100 m and 130 m, so model that, not an instant opening.'),
 19: ('A 4 km main is running. At time zero a hole bursts open in the middle.', 'A burst, and what it does far away.', 'Look away from the hole. At 3,880 m, close to the other reservoir, the head dips to 15.7 m while the pipe is at 20 m. There the pipe can suck in dirty water. The hole ends up losing {out} m&sup3;/s, over three times the normal flow.'),
 20: ('The valve never closes. Its open area only swings 25 % up and 25 % down, once every 4 s. That is exactly the natural beat of this pipe, 4L/a. There is no friction.', 'Resonance: a small push at the right moment.', 'The head builds up to swings between {lo} m and {hi} m. The same valve swinging once every 8 s stays between 78.5 m and 125.6 m.'),
 21: ('An emergency valve in the middle of a line slams shut. The head jumps before it. After it, the water runs away and leaves a pocket of vapour.', 'Both sides of a valve in mid-line.', 'The side after the valve looks safe. Its head drops, and an 823 litre pocket opens. The pocket closes at 16 s and the head jumps from 20 m to {hi} m. The steady head was only 43.3 m.'),
 22: ('A hydropower plant: a 4 km tunnel, a surge tank and a steep steel pipe down to the turbine. The grid fails and the turbine gate closes in 10 s, softly at both ends.', 'A fast wave and a slow swing in one system.', 'There are two peaks. The turbine sees {hi} m at {hit} s. The surge tank reaches its top, 217.0 m, only at 90 s. A short run misses the second. A stiff water model misses the first.'),
 23: ('The pump stops, and an automatic restart brings it back at 4.75 s, while the waves are still running.', 'The timing of a restart.', 'In the middle of the pipe the head reaches {hi} m. If the restart waits until 8 s, it reaches 85.0 m there. The best waiting time depends on the pipe, so a fixed timer is a guess.'),
 24: ('A pressure-reducing valve holds 40 m in a short pipe with a closed end. No water is flowing. The valve fails and opens at once, with 160 m behind it. There is no friction.', 'A control valve that fails, and a dead end behind it.', 'The closed end reaches {hi} m, nearly seven times its normal head and far above the 160 m of the reservoir. A steady calculation says 160 m.'),
}
GN = {1: dict(V='At the valve', M='Middle'), 2: dict(V='At the valve', M='Middle'), 3: dict(V='At the valve', M='Middle'), 4: dict(V='At the valve', J='At the joint'), 5: dict(V='At the valve', E='Closed end', J='At the branch'), 6: dict(V='At the valve', B='Joining point B', C='Point C'), 7: dict(V='At the valve', M='Middle'), 8: dict(S='In the surge tank'), 9: dict(A='At the vessel', M='Middle'), 10: dict(P='At the pump', M='Middle'), 11: dict(E='At the air pocket', M='Middle'), 12: dict(P='At the pump', H='On the hill'),
 13: dict(P='At the check valve', M='Middle'), 14: dict(J='On the hill', P='At the pump'), 15: dict(J='On the hill', P='At the pump'), 16: dict(S='Suction side', D='Delivery side'), 17: dict(P='After the pumps', M='Middle'), 18: dict(V='At the relief valve', M='Middle'), 19: dict(J='At the burst', M='Halfway to the burst'), 20: dict(V='At the valve', M='Middle'), 21: dict(D='After the valve', S='Before the valve'), 22: dict(V='At the turbine', S='In the surge tank'), 23: dict(M='Middle', P='At the pump'), 24: dict(E='Closed end', D='After the valve')}
def n(v, k=3):
    if v < 0: return '&minus;' + n(-v, k)
    s = ('%.*f' % (k, v)).rstrip('0').rstrip('.') if '.' in '%.*f' % (k, v) else '%d' % v
    a, _, b = s.partition('.'); a = '{:,}'.format(int(a)) if a not in ('-0', '-') else a; return a + ('.' + b if b else '')
def f2(v): return ('%.2f' % v).replace('-', '&minus;')
def fill(k, t):
    g = D[k]['gauges'][0]; v = dict(hi='%.2f' % g['hi'][0], hit=n(g['hi'][1], 1) if k != 2 else '2.0', lo='%.2f' % g['lo'][0], lot=n(g['lo'][1], 1), vmax=n(D[k].get('volmax', [0])[0], 2), q2='%.0f' % (D[k].get('q2max', 0) / .25 * 100), out='%.2f' % D[k].get('outmax', 0))
    for a, b in v.items(): t = t.replace('{%s}' % a, b)
    return t
def data_rows(k):
    p, d = P[k], D[k]; r = []; many = len(p['pipes']) > 1
    pt = '<div class="ip-scroll"><table class="ob-t"><thead><tr><th scope="col">Pipe</th><th scope="col">Length, m</th><th scope="col">Inside diameter, m</th><th scope="col">Wave speed, m/s</th><th scope="col">Friction factor (Darcy)</th></tr></thead><tbody>'
    name = lambda c: NODE.get(k, {}).get(c) or {'R': 'reservoir', 'V': 'valve', 'S': 'surge tank', 'P': 'pump', 'A': 'A' if k == 6 else 'vessel', 'E': 'closed end', 'J': 'joint' if k == 4 else 'branch point'}.get(c, c)
    for i, q in enumerate(p['pipes']): pt += '<tr><th scope="row">%s</th><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (E(('%d: ' % (i + 1) if many else '') + name(q['a'])[:1].upper() + name(q['a'])[1:] + ' to ' + name(q['b'])), n(q['L']), n(q['D']), n(q['c']), n(q['f']) if q['f'] else '0 (none)')
    pt += '</tbody></table></div>'
    A = lambda a, b: r.append('<tr><th scope="row">%s</th><td>%s</td></tr>' % (a, b))
    if k > 12: event_rows(k, p, d, A); return pt + '<table class="ob-t ob-k"><tbody>' + ''.join(r) + '</tbody></table>'
    A('Reservoir level', n(list(p['res'].values())[0]) + ' m')
    if k == 11: A('Before the start', 'Still water at 0 m head. The valve at the reservoir is shut.')
    else: A('Steady flow', n(d['Q0'], 5) + ' m&sup3;/s' + (', from the pump curve and friction' if 'pump' in p else ''))
    if 'split' in p: A('Split of the flow', '%s m&sup3;/s the short way, %s m&sup3;/s the long way' % (n(p['split'][1]), n(p['split'][2])))
    if k == 2: A('Valve', 'Open area falls in a straight line from full to zero in 6 s. Full open, it passes the steady flow at 100 m')
    if k == 7: A('Levels', 'Pipe at 0 m at the reservoir, 3 m at the valve'); A('Vapour pressure', '&minus;10.0 m gauge, so the head at the valve cannot fall below &minus;7.0 m')
    if k == 8: A('Surge tank', '10 m inside diameter, no loss at its foot'); A('Tunnel levels', '85 m at the reservoir, 80 m at the tank. They do not change the answer')
    if 'vessel' in p:
        v = p['vessel']; A('Gas at the start', n(v['V0']) + ' m&sup3;' + (' at atmospheric pressure' if k == 11 else ' at the steady pressure')); A('Gas law', 'Absolute pressure x volume<sup>1.2</sup> stays constant. Atmosphere = 10.33 m')
        if k != 11: A('Connection of the vessel', 'Loses 40 Q&sup2; metres, both ways (Q in m&sup3;/s)' if v['k'] else 'No loss')
        if k != 11: A('Water depth in the vessel', 'Ignored')
    if 'profile' in p: A('Pipe levels', '; '.join('%s m at %s m' % (n(z), n(x)) for x, z in p['profile']))
    if 'pump' in p:
        u = p['pump']; A('Pump, rated point', '%s m&sup3;/s, %s m, efficiency %s %%, %s rpm' % (n(u['Qr']), n(u['Hr']), n(u['eta'] * 100), n(u['rpm']))); A('Inertia, pump and motor', n(u['I']) + ' kg m&sup2; (GD&sup2; would be %s)' % n(4 * u['I']))
        A('Pump curve', 'H = %s N&sup2; &minus; %s Q&sup2;, with N the speed over rated speed' % (n(1.25 * u['Hr']), n(.25 * u['Hr'] / u['Qr'] ** 2))); A('Pump torque', 'T / rated T = N (0.45 N + 0.55 Q / %s)' % n(u['Qr'])); A('Suction level', '0 m, no suction pipe'); A('Check valve', 'Shuts at once when the flow reaches zero, and stays shut')
    rough = [x for x in d['rough'] if x]
    if rough: A('If your program needs a roughness', '%s mm gives this friction at the steady flow (water at 20 &deg;C)' % n(rough[0], 2))
    A('Run time', n(p['T']) + ' s')
    return pt + '<table class="ob-t ob-k"><tbody>' + ''.join(r) + '</tbody></table>'
NODE = {13: dict(P='check valve'), 14: dict(J='hill'), 15: dict(J='hill'), 16: dict(R='first reservoir', S='pump suction', D='pump delivery', E='second reservoir'), 17: dict(P='pumps'), 18: dict(V='relief valve'), 19: dict(R='first reservoir', J='burst', E='second reservoir'), 21: dict(R='first reservoir', S='valve', D='valve', E='second reservoir'), 22: dict(S='surge tank', V='turbine'), 24: dict(S='reducing valve', D='reducing valve', E='closed end')}
def event_rows(k, p, d, A):
    R = p['res']; z = p.get('z', {}); lk = p.get('link', [{}]); u = lk[0]; name = lambda c: NODE.get(k, {}).get(c) or {'R': 'reservoir', 'P': 'pump', 'V': 'valve'}[c]
    A('Reservoir level' if 'E' not in R else 'Reservoir levels', n(R['R']) + ' m' + (' and %s m' % n(R['E']) if 'E' in R else ''))
    if 'W' in R: A('Suction level', n(R['W']) + ' m, no suction pipe')
    if k == 24: A('Before the start', 'Still water: 160 m before the valve, 40 m after it')
    else: A('Steady flow', n(d['Q0'], 5) + ' m&sup3;/s' + (', from the pump curve%s and friction' % ('s' if k == 17 else '') if k in (14, 15, 16, 17, 23) else ', from the levels and friction' if k == 19 else ''))
    if z and k != 24: A('Pipe levels', ', '.join('%s m at the %s' % (n(z[c]), name(c)) for c in z if c not in ('D', 'E') or c == 'E') + '. Straight in between')
    if 'Qr' in u:
        A('Pump, rated point' if k != 17 else 'Each pump, rated point', '%s m&sup3;/s, %s m' % (n(u['Qr']), n(u['Hr'])) + (', efficiency %s %%, %s rpm' % (n(u['eta'] * 100), n(u['rpm'])) if 'eta' in u else ''))
        if 'I' in u: A('Inertia, pump and motor', n(u['I']) + ' kg m&sup2; (GD&sup2; would be %s)' % n(4 * u['I']))
        A('Pump curve', 'H = %s N&sup2; &minus; %s Q&sup2;, with N the speed over rated speed' % (n(1.25 * u['Hr']), n(.25 * u['Hr'] / u['Qr'] ** 2)))
        if 'I' in u: A('Pump torque', 'T / rated T = N (0.45 N + 0.55 Q / %s)' % n(u['Qr']))
        if k == 23: A('Speed', 'Falls in a straight line from full to zero in 3 s. From 4.75 s it rises in a straight line to full in 1 s'); A('Check valve', 'Lets no water back. It opens again when the pump is strong enough')
        else: A('Check valve', 'Shuts at once when the flow of the pump that tripped reaches zero, and stays shut' if k == 17 else 'Shuts at once when the flow reaches zero, and stays shut')
        if k == 17: A('Second pump', 'Stays at full speed')
    if k == 13: A('Pump', 'Gives %s m at the start. This falls in a straight line to zero in 1 s, whatever the flow' % n(d['gauges'][0]['start'] - R['W'], 3)); A('Check valve', 'Stays open until 4.75 s, then shuts at once. No loss')
    if 'cav' in d: A('Vapour pressure', '&minus;10.0 m gauge, so the head %s cannot fall below %s m' % ('on the hill' if k == 14 else 'after the valve', n(z['J' if k == 14 else 'D'] - 10))); A('Vapour pocket', 'One pocket at that point. It holds the difference between the flows on its two sides')
    if k == 15: A('One-way tank', '2.5 m inside diameter, water at 49 m. The pipe to the main loses 20 Q&sup2; metres. Water can only leave the tank')
    if k == 18: A('Flow at the end', 'Falls in a straight line from the steady flow to zero in 3 s'); A('Relief valve', 'Shut below 100 m, full open from 130 m, in proportion between them'); A('Relief flow', 'Q = 0.02 x opening x &radic;H, with H the head in the pipe')
    if k == 19: A('The hole', 'Q = 0.04 x &radic;(2g (H &minus; 20)). The 0.04 m&sup2; already includes the discharge coefficient')
    if k == 20: A('Valve', 'Q = Q0 x &radic;(H / 100) x (1 + 0.25 sin(2&pi;t / 4))')
    if k == 21: A('Valve', 'Shuts completely at time zero')
    if k == 22: A('Surge tank', '10 m inside diameter, no loss at its foot'); A('Turbine gate', 'Q = Q0 x opening x &radic;(H / %s). The opening is cos<sup>4</sup>(&pi;t / 20), and zero after 10 s' % n(d['gauges'][0]['start'], 3)); A('Speed of the turbine', 'Has no effect on the flow here')
    if k == 24: A('Reducing valve', 'Fully open from time zero, with no loss')
    rough = ['%s mm' % n(x, 2) for x in d['rough'] if x]
    if rough: A('If your program needs a roughness', '%s gives this friction at the steady flow (water at 20 &deg;C)' % ' and '.join(dict.fromkeys(rough)))
    A('Run time', n(p['T']) + ' s')
def answers(k):
    d = D[k]; r = ''.join('<tr><th scope="row">%s</th><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (GN[k][g['n']], f2(g['hi'][0]), n(g['hi'][1], 2), f2(g['lo'][0]), n(g['lo'][1], 2)) for g in d['gauges'])
    t = '<div class="ip-scroll"><table class="ob-t"><thead><tr><th scope="col">Place</th><th scope="col">Highest head, m</th><th scope="col">at, s</th><th scope="col">Lowest head, m</th><th scope="col">at, s</th></tr></thead><tbody>%s</tbody></table></div>' % r
    x = []
    if 'cav' in d: x.append('Largest vapour pocket: <b>%.0f litres</b>.' % max(d['cav']))
    if k in (9, 12): x.append('Gas volume: from <b>%.2f</b> to <b>%.2f m&sup3;</b>.' % (d['volmin'][0], d['volmax'][0]))
    if k == 11: x.append('Smallest air volume: <b>%.3f m&sup3;</b>.' % d['volmin'][0])
    if k == 13: x.append('The water turns back at <b>4.27 s</b>. It runs back at up to <b>%.2f m&sup3;/s</b> before the valve shuts.' % -d['q1min'])
    if k in (15, 22): x.append('Level in the tank: from <b>%.2f</b> to <b>%.2f m</b>.' % (d['levlo'], d['levhi']))
    if k == 17: x.append('Highest flow of the pump that stays: <b>%.3f m&sup3;/s</b>.' % d['q2max'])
    if k in (18, 19): x.append('Highest flow out of the %s: <b>%.3f m&sup3;/s</b>.' % ('valve' if k == 18 else 'hole', d['outmax']))
    if d.get('shut') and k != 13: x.append('The check valve shuts at <b>%.2f s</b>.' % d['shut'])
    c = d['check']
    if c[0] == 'exact': s = '<b>Exact.</b> There is no friction, so the waves can be followed one by one with plain mathematics. The program and the mathematics agree to better than a millionth of a metre.'
    else:
        s = '<b>Calculated twice</b> by two programs that share no code and use different methods. Typical difference %s m. The highest and lowest heads are good to about %s m.' % ('under 0.01' if c[1] < .01 else '%.2f' % c[1], '%.2f' % d['pm'])
        if k == 3: s += ' The second program rounds the sharp wave front a little, so near the front it differs more.'
        if d['peakdiff'] >= .1 and k != 3: s += ' The highest or lowest head is one sharp point, which the second program reads %.2f m differently.' % d['peakdiff']
        if len(c) > 3: s += ' A simple hand model, with stiff water and no waves, gives %.2f m and %.2f m.' % tuple(c[3])
    return t + ('<p>' + ' '.join(x) + '</p>' if x else '') + '<p class="ob-sure">' + s + '</p>'

CSS = """
    .ip.ob { max-width: 1320px; }
    .ob-pick { margin-top: 40px; display: grid; grid-template-columns: 6fr 5fr 1.35fr; gap: 0 18px; } .ob-pick fieldset { border: 0; margin: 0; padding: 0; min-width: 0; } .ob-pick legend { padding: 0 0 8px; font-size: 14px; font-weight: 600; color: var(--text-primary); } .ob-pick div { display: flex; gap: 6px; } .ob-pick .wide { grid-column: 1 / -1; margin-top: 18px; }
    .ob-pick button { flex: 1 1 0; min-width: 0; min-height: 106px; padding: 9px 9px 8px; text-align: left; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-secondary); font: 500 13px/1.25 var(--font-body); cursor: pointer; display: flex; flex-direction: column; gap: 4px; position: relative; }
    .ob-pick button b { font: 600 18px/1 var(--font-display); color: var(--text-primary); } .ob-pick button:hover { border-color: var(--accent); } .ob-pick button[aria-pressed=true] { background: var(--accent); border-color: var(--accent); color: var(--on-accent); } .ob-pick button[aria-pressed=true] b { color: var(--on-accent); }
    .ob-pick button i { position: absolute; right: 8px; top: 9px; font: 600 12px var(--font-body); }
    .ob-stage { scroll-margin-top: 72px; margin-top: 16px; border: 1px solid var(--border-light); border-radius: var(--radius); background: var(--sheet); overflow: hidden; }
    .ob-view { position: relative; height: clamp(380px, 58vh, 640px); overflow: hidden; background: var(--sheet); } .ob-view canvas { position: absolute; inset: 0; width: 100%; height: 100%; touch-action: pan-y; cursor: grab; } .ob-view canvas:active { cursor: grabbing; } .ob-view canvas:focus-visible { outline: 2px solid var(--fire); outline-offset: -3px; }
    .ob-labs { position: absolute; inset: 0; pointer-events: none; } .o3-l { position: absolute; left: 0; top: 0; white-space: nowrap; font: 600 13px/1 var(--font-body); color: var(--text-primary); background: var(--sheet); border: 1px solid var(--border); border-radius: var(--radius); padding: 5px 8px; } .o3-g { font: 500 13px/1 var(--font-mono); font-variant-numeric: tabular-nums; } .o3-g i { font: 600 12px/1 var(--font-body); color: var(--accent); margin-left: 7px; }
    .ob-tools { position: absolute; right: 12px; top: 12px; display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; } .ob-tools span { display: flex; gap: 6px; } .ob-tools button, .ob-bar button, .ob-bar select { min-height: 44px; min-width: 44px; padding: 0 14px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 600 14px var(--font-body); cursor: pointer; } .ob-tools button[aria-pressed=true] { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); } .ob-tools button:hover, .ob-bar button:hover { border-color: var(--accent); }
    .ob-slow { display: flex; align-items: center; justify-content: space-between; gap: 10px 16px; padding: 10px 14px; border-top: 1px solid var(--border); } .ob-slow[hidden] { display: none; } .ob-slow p { margin: 0; font-size: 16px; line-height: 1.45; color: var(--text-primary); } .ob-slow b { display: inline-block; margin-right: 10px; padding: 3px 8px; border-radius: var(--radius); background: var(--accent); color: var(--on-accent); font: 600 13px/1.3 var(--font-body); } .ob-slow b[hidden] { display: none; } .ob-slow button { flex: none; }
    .ob-ramp { position: absolute; left: 10px; bottom: 10px; padding: 6px 9px; white-space: nowrap; background: var(--sheet); border-radius: var(--radius); display: flex; align-items: center; gap: 8px; font: 500 12px var(--font-mono); color: var(--text-secondary); } .ob-ramp i { width: 120px; height: 8px; border-radius: 2px; background: linear-gradient(90deg, #27408b, #2b83ba 28%, #3fb6a8 50%, #f2b84b 72%, #d1431f); }
    .ob-ramp u { width: 16px; height: 8px; margin-left: 10px; border-radius: 2px; background: #8a4fbf; }
    .ob-bar { display: flex; align-items: center; gap: 12px; padding: 12px 14px; border-top: 1px solid var(--border); } .ob-bar input { flex: 1; min-width: 80px; accent-color: var(--accent); height: 30px; } .ob-bar output { font: 500 15px var(--font-mono); font-variant-numeric: tabular-nums; min-width: 7.5em; text-align: right; color: var(--text-primary); } .ob-bar #obPlay { background: var(--accent); border-color: var(--accent); color: var(--on-accent); min-width: 84px; }
    .ob-chart { border-top: 1px solid var(--border); padding: 12px 12px 8px; } .ob-chart svg { display: block; width: 100%; touch-action: pan-y; cursor: crosshair; } .ob-chart text { font: 12px var(--font-mono); fill: var(--text-secondary); } .ob-chart .g { stroke: var(--border); stroke-width: 1; } .ob-chart path { fill: none; stroke-width: 1.8; stroke-linejoin: round; } .ob-chart .c0 { stroke: var(--accent); stroke-width: 2.4; } .ob-chart .c1 { stroke: var(--fire); } .ob-chart .c2 { stroke: var(--text-tertiary); } .ob-chart .me { stroke: var(--text-primary); stroke-width: 1.6; stroke-dasharray: 6 4; } .ob-chart .now { stroke: var(--text-primary); stroke-width: 1; }
    .ob-key { display: flex; flex-wrap: wrap; gap: 4px 20px; padding: 6px 6px 4px; font-size: 14px; color: var(--text-secondary); } .ob-key span::before { content: ''; display: inline-block; width: 18px; border-top: 3px solid var(--accent); margin-right: 7px; vertical-align: 4px; } .ob-key .u { margin-left: auto; } .ob-key .u::before { display: none; } .ob-key .c1::before { border-color: var(--fire); } .ob-key .c2::before { border-color: var(--text-tertiary); } .ob-key .me::before { border-top: 3px dashed var(--text-primary); }
    .ip .ob-note { font-size: 14px; margin: 12px 0 0; max-width: none; }
    .ob-tabs { display: flex; gap: 4px; margin-top: 34px; border-bottom: 1px solid var(--border); overflow-x: auto; } .ob-tabs button { min-height: 48px; padding: 0 18px; border: 0; border-bottom: 3px solid transparent; background: none; color: var(--text-secondary); font: 600 16px var(--font-body); cursor: pointer; white-space: nowrap; } .ob-tabs button[aria-selected=true] { color: var(--text-primary); border-color: var(--accent); } .ob-tabs button:focus-visible { outline-offset: -3px; }
    .ob-pane { padding-top: 26px; } .ob-pane > p { max-width: 70ch; } .ob-two { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.5fr); gap: 30px 56px; align-items: start; } .ob-two h2 { margin: 0 0 12px; } .ob-two p { margin: 0 0 16px; } .ob-two h3 { font: 600 16px var(--font-body); margin: 22px 0 4px; color: var(--text-primary); }
    .ip .ob-t th { font: 500 15px/1.45 var(--font-body); letter-spacing: 0; text-transform: none; color: var(--text-primary); } .ip .ob-t thead th { font-size: 13px; font-weight: 600; color: var(--text-secondary); } .ob-t td { font-variant-numeric: tabular-nums; } .ip .ob-t tbody tr:last-child > * { border-bottom: 0; } .ip .ob-t { margin: 0; } .ob-all td:first-child, .ob-all td:last-child { white-space: nowrap; } .ip .ob-t.ob-k { margin-top: 20px; } .ip .ob-k th { width: 34%; }
    .ip .ob-sure { border-top: 1px solid var(--border); padding-top: 16px; margin-top: 20px; }
    .ob-get { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; } .ob-ghost { display: inline-flex; align-items: center; min-height: 46px; padding: 0 18px; border: 1px solid var(--border); border-radius: var(--radius); background: transparent; color: var(--text-primary) !important; font: 600 15px var(--font-body); cursor: pointer; text-decoration: none; } .ob-ghost:hover { border-color: var(--accent); }
    .ob-form { display: grid; gap: 14px; } .ob-form textarea { width: 100%; box-sizing: border-box; min-height: 168px; padding: 12px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 400 16px/1.5 var(--font-mono); } .ob-form textarea.over { border-color: var(--accent); border-style: dashed; } .ob-form label { font-size: 14px; font-weight: 600; color: var(--text-primary); display: block; margin-bottom: 5px; }
    .ob-form select, .ob-form input:not([type=file]) { min-height: 46px; width: 100%; box-sizing: border-box; padding: 0 12px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 500 16px var(--font-body); } .ob-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 12px; } .ob-form input[type=file] { position: absolute; opacity: 0; width: 1px; height: 1px; } .ob-form input[type=file]:focus-visible + label { outline: 2px solid var(--fire); outline-offset: 2px; } .ob-form .ob-get { margin: 0; } .ob-form .ob-get label { margin: 0; display: inline-flex; }
    .ob-res { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 22px 22px 20px; } .ob-res > strong { display: block; font: 500 30px/1.15 var(--font-display); letter-spacing: -.02em; } .ob-res.ok > strong { color: var(--accent); } .ob-res.near > strong { color: var(--fire); } .ob-res.off > strong { color: var(--danger); } .ob-res p { margin: 10px 0 0; } .ob-res table { margin-top: 14px; } .ob-res .why { margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--border); } .ob-res .why b { display: block; font-size: 18px; margin-bottom: 4px; }
    .ob-card { display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; margin-top: 16px; } .ob-card span { border: 1px solid var(--border); border-radius: var(--radius); padding: 9px 10px; font-size: 13px; color: var(--text-secondary); background: var(--sheet); } .ob-card b { display: block; font: 600 16px var(--font-display); } .ob-card .ok { border-color: var(--accent); } .ob-card .ok em { color: var(--accent); } .ob-card .near em { color: var(--fire); } .ob-card .off em { color: var(--danger); } .ob-card em { font-style: normal; font-weight: 600; }
    .ob-all td:nth-child(n+3), .ob-all thead th:nth-child(n+3) { text-align: right; padding-right: 18px; } .ip .ob-all a { font-weight: 600; }
    .ip .ob-cite { margin-top: 16px; font: 400 15px/1.6 var(--font-mono); padding: 16px 18px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); overflow-wrap: anywhere; max-width: 80ch; }
    @media (max-width: 1000px) { .ob-pick { display: block; } .ob-pick fieldset { margin-bottom: 14px; } .ob-pick div { display: grid; grid-template-columns: repeat(auto-fill, minmax(104px, 1fr)); } .ob-two { grid-template-columns: minmax(0, 1fr); } }
    @media (max-width: 720px) { .ob-slow { flex-direction: column; align-items: stretch; } .ob-slow p { min-height: 4.4em; } .ob-slow button { justify-content: center; } .ip { padding-top: 110px; } .ob-pick div { grid-template-columns: repeat(6, 1fr); } .ob-pick button { min-height: 46px; align-items: center; justify-content: center; padding: 6px 2px; } .ob-pick button span { display: none; } .ob-pick button i { right: 3px; top: 3px; font-size: 11px; } .ob-pick fieldset:nth-child(3) div { grid-template-columns: repeat(6, 1fr); } .ob-view { height: 430px; } .ob-ramp { gap: 6px; font-size: 11px; } .ob-ramp i { width: 56px; } .ob-ramp u { margin-left: 4px; } .ob-bar { flex-wrap: wrap; gap: 10px; } .ob-bar input { order: 5; flex-basis: 100%; } .ob-bar output { flex: 1; } .ob-tabs button { padding: 0 12px; font-size: 15px; } .ob-card { grid-template-columns: repeat(3, 1fr); } .o3-l { font-size: 12px; padding: 4px 6px; } .ob-tools button { padding: 0 11px; } .ob-res { padding: 18px 16px; } }
"""
# how each problem is drawn: plan of every pipe [x, z], reservoirs, devices
LOOK = """{
 1: { path: [[[-7, 0], [6.5, 0]]], res: [{ n: 'R', h: 100, t: 'Reservoir' }], valve: 'V', tau: shut },
 2: { path: [[[-7, 0], [6.5, 0]]], res: [{ n: 'R', h: 100, t: 'Reservoir' }], valve: 'V', tau: function (t) { return Math.max(0, 1 - t / 6); } },
 3: { path: [[[-8, -3], [-4.5, -3], [-3, 1.6], [2, 1.6], [3.5, -1.2], [7.5, -1.2]]], res: [{ n: 'R', h: 150, t: 'Reservoir' }], valve: 'V', tau: shut, flow: .3 },
 4: { path: [[[-7.5, 0], [-.3, 0]], [[-.3, 0], [6.8, 0]]], res: [{ n: 'R', h: 150, t: 'Reservoir' }], valve: 'V', joint: ['J'], tau: shut },
 5: { path: [[[-7.5, -1], [-2, -1]], [[-2, -1], [6.8, -1]], [[-2, -1], [-2, 4]]], res: [{ n: 'R', h: 150, t: 'Reservoir' }], valve: 'V', dead: ['E'], tau: shut, yaw: -.42 },
 6: { path: [[[-8, 0], [-4, 0]], [[-4, 0], [-3, -2.8], [2, -2.8], [3, 0]], [[-4, 0], [-3.4, 2.9], [-.5, 2.9]], [[-.5, 2.9], [2.4, 2.9], [3, 0]], [[3, 0], [7, 0]]], res: [{ n: 'R', h: 170, t: 'Reservoir' }], valve: 'V', tau: shut, pitch: .5 },
 7: { path: [[[-7, 0], [6.5, 0]]], z: { R: 0, V: 3 }, res: [{ n: 'R', h: 20, t: 'Reservoir' }], valve: 'V', tau: shut },
 8: { path: [[[-7, 0], [6.5, 0]]], z: { R: 85, S: 80 }, res: [{ n: 'R', h: 100, t: 'Reservoir' }], tank: 'S', gx: { S: 2 }, flow: 4 },
 9: { path: [[[-5, 0], [7, 0]]], res: [{ n: 'R', h: 50, t: 'Reservoir' }], vessel: 'A', check: 'A', pump: 'A', gx: { A: 5 }, open: function () { return 0; }, flow: .9 },
 10: { path: [[[-5, 0], [7, 0]]], res: [{ n: 'R', h: 60, t: 'Reservoir' }], check: 'P', pump: 'P', gx: { P: 4 }, open: gate, flow: .2 },
 11: { path: [[[-7, 0], [7, 0]]], res: [{ n: 'R', h: 30, t: 'Reservoir' }], dead: ['E'], pocket: true, flow: 1.5 },
 12: { path: [[[-5, 0], [7, 0]]], prof: %s, res: [{ n: 'R', h: 48, t: 'Reservoir' }], vessel: 'P', check: 'P', pump: 'P', gx: { P: 5 }, open: gate, flow: .9 },
 13: { path: [[[-3.6, 0], [7.2, 0]]], res: [{ n: 'R', h: 85, t: 'Reservoir' }], check: 'P', pump: 'P', gx: { P: 4 }, open: function (t, D) { return t < D.shut ? Math.max(.5, 1 - t / D.shut * .6) : 0; }, al: function (t) { return Math.max(0, 1 - t); }, why: function (t, g) { return g === 'P' && t >= 1 && t < 4.75 ? 'suction level' : ''; }, flow: .3 },
 14: { path: [[[-3.2, 0], [1.1, 0]], [[1.1, 0], [8, 0]]], z: { P: 0, J: 46, R: 35 }, res: [{ n: 'R', h: 55, t: 'Reservoir' }], check: 'P', pump: 'P', cav: 'J', gx: { P: 4 }, open: run, flow: .5 },
 15: { path: [[[-3.2, 0], [1.1, 0]], [[1.1, 0], [8, 0]]], z: { P: 0, J: 46, R: 35 }, res: [{ n: 'R', h: 55, t: 'Reservoir' }], check: 'P', pump: 'P', oneway: 'J', gx: { P: 4 }, open: run, flow: .5 },
 16: { path: [[[-8.4, 0], [-3.2, 0]], [[2.3, 0], [8, 0]]], res: [{ n: 'R', h: 40, t: 'Reservoir' }, { n: 'E', h: 90, t: 'Reservoir' }], check: 'D', pump: 'D', pumpt: 'Booster pump', suction: 'S', gx: { D: 4, S: 2 }, open: run, flow: .4 },
 17: { path: [[[-2.2, 0], [7.4, 0]]], res: [{ n: 'R', h: 50, t: 'Reservoir' }], check: 'P', pump: 'P', twin: ['Pump 1, trips', 'Pump 2, keeps running'], gx: { P: 4 }, open: run, flow: .4, pitch: .5, far: 22 },
 18: { path: [[[-7, 0], [6.5, 0]]], res: [{ n: 'R', h: 80, t: 'Reservoir' }], valve: 'V', relief: 'V', gx: { V: 15 }, tau: function (t) { return Math.max(0, 1 - t / 3); }, flow: .3 },
 19: { path: [[[-7.6, 0], [0, 0]], [[0, 0], [7.6, 0]]], z: { R: 20, J: 20, E: 20 }, res: [{ n: 'R', h: 100, t: 'Reservoir' }, { n: 'E', h: 80, t: 'Reservoir' }], burst: 'J', gx: { J: 4 }, flow: .4 },
 20: { path: [[[-7, 0], [6.5, 0]]], res: [{ n: 'R', h: 100, t: 'Reservoir' }], valve: 'V', tau: function (t) { return .55 + .35 * Math.sin(Math.PI * t / 2); }, flow: .3 },
 21: { path: [[[-7.6, 0], [-.35, 0]], [[.35, 0], [7.6, 0]]], z: { R: 0, S: 30, D: 30, E: 0 }, res: [{ n: 'R', h: 130, t: 'Reservoir' }, { n: 'E', h: 40, t: 'Reservoir' }], mid: ['S', 'D'], midt: 'Emergency valve', cav: 'D', gx: { S: 2, D: 4 }, tau: shut, flow: .3 },
 22: { path: [[[-8, 0], [-.6, 0]], [[-.6, 0], [4.6, 0]]], z: { R: 170, S: 160, V: 0 }, res: [{ n: 'R', h: 200, t: 'Reservoir' }], tank: 'S', turbine: 'V', gx: { S: 2, V: 1 }, tau: function (t) { return t < 10 ? Math.pow(Math.cos(Math.PI * t / 20), 4) : 0; }, al: function (t) { return Math.max(0, 1 - t / 40); }, flow: 3 },
 23: { path: [[[-3.6, 0], [7.2, 0]]], res: [{ n: 'R', h: 50, t: 'Reservoir' }], check: 'P', pump: 'P', gx: { P: 4 }, open: run, flow: .3 },
 24: { path: [[[-7, 0], [-.35, 0]], [[.35, 0], [6.8, 0]]], res: [{ n: 'R', h: 160, t: 'Reservoir' }], mid: ['S', 'D'], prv: true, midt: 'Pressure-reducing valve', dead: ['E'], gx: { D: 6 }, tau: function (t) { return t > 0 ? 1 : .12; }, flow: 12 }
}""" % json.dumps(P[12]['profile'])
def page(shell):
    pick = ''; k = 0
    for name, ids in LEVEL: pick += '<fieldset%s><legend>%s</legend><div>%s</div></fieldset>' % (' class="wide"' if len(ids) > 6 else '', name, ''.join('<button type="button" data-p="%d" aria-pressed="%s" aria-label="Problem %d: %s"><b>%d</b><span>%s</span></button>' % (i, 'true' if i == START else 'false', i, E(P[i]['name']), i, E(P[i]['name'])) for i in ids))
    prob = ''.join('<article data-prob="%d"%s><div class="ob-two"><div><h2>%d. %s</h2><p>%s</p><h3>What it tests</h3><p>%s</p><h3>Where people go wrong</h3><p>%s</p></div><div>%s</div></div></article>' % (i, '' if i == START else ' hidden', i, E(P[i]['name']), fill(i, TXT[i][0]), fill(i, TXT[i][1]), fill(i, TXT[i][2]), data_rows(i)) for i in P)
    ans = ''.join('<article data-prob="%d"%s>%s<div class="ob-get"><button type="button" class="ob-ghost" data-csv="%d">Download the curves (CSV)</button><a class="ob-ghost" href="benchmark/data/osb-%02d.json" download>Everything (JSON)</a></div></article>' % (i, '' if i == START else ' hidden', answers(i), i, i) for i in P)
    allr = ''.join('<tr><td><a href="#osb-%02d">OSB-%02d</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (i, i, E(P[i]['name']), f2(D[i]['gauges'][0]['hi'][0]), f2(D[i]['gauges'][0]['lo'][0]), 'Exact' if D[i]['check'][0] == 'exact' else '&plusmn; %.2f' % D[i]['pm']) for i in P)
    main = f"""
  <h1>The Open Surge Benchmark</h1>
  <p class="lead">Twenty-four water hammer problems with checked answers, from a single wave to a burst main. Solve them in any program or spreadsheet, drop in your result, and see how close it is and what went wrong.</p>
  <div class="ob-pick" id="obPick">{pick}</div>
  <div class="ob-stage">
    <div class="ob-view" id="obView"><canvas id="obCv" tabindex="0" role="img" aria-label="Cut-open 3D model of the problem. Use the arrow keys to turn it, plus and minus to zoom."></canvas><div class="ob-labs" id="obLabs" aria-hidden="true"></div>
      <div class="ob-tools"><button type="button" id="obNear" aria-pressed="false">Close up</button><button type="button" id="obPump" aria-pressed="false" hidden>Pump</button><button type="button" id="obHead" aria-pressed="true">Pressure line</button><span><button type="button" id="obIn" aria-label="Zoom in">+</button><button type="button" id="obOut" aria-label="Zoom out">&minus;</button></span></div>
      <div class="ob-ramp"><span id="obLo"></span><i></i><span id="obHi"></span><u></u><span>below atmospheric</span></div></div>
    <div class="ob-slow" id="obSlow" hidden><p><b id="obSlowTag" hidden>Slow motion</b><span id="obSay" aria-live="polite"></span></p><button type="button" class="ob-ghost" id="obGoSlow">See the columns meet</button></div>
    <div class="ob-bar"><button type="button" id="obPlay">Play</button><input type="range" id="obT" min="0" max="1000" value="0" aria-label="Time"><output id="obNow" for="obT"></output></div>
    <div class="ob-chart"><svg id="obSvg" height="260" role="img" aria-label="Head against time"></svg><div class="ob-key" id="obKey"></div></div>
  </div>
  <p class="ob-note">Drag to turn, pinch or use the buttons to zoom. The coloured line above the pipe is the head at this moment. The thin lines are the highest and lowest of the whole run. When a gauge stands still, it says why: <b>vapour</b> means a pocket of vapour holds the pressure there, <b>steady</b> means the waves have died out. Heads and water levels are to scale. Pipe lengths, diameters and equipment sizes are not.</p>
  <div class="ob-tabs" role="tablist" id="obTabs"><button type="button" role="tab" aria-selected="true" aria-controls="obP0" id="obT0">The problem</button><button type="button" role="tab" aria-selected="false" tabindex="-1" aria-controls="obP1" id="obT1">The answer</button><button type="button" role="tab" aria-selected="false" tabindex="-1" aria-controls="obP2" id="obT2">Check yours</button></div>
  <div class="ob-pane" id="obP0" role="tabpanel" aria-labelledby="obT0">{prob}</div>
  <div class="ob-pane" id="obP1" role="tabpanel" aria-labelledby="obT1" hidden>{ans}</div>
  <div class="ob-pane" id="obP2" role="tabpanel" aria-labelledby="obT2" hidden><div class="ob-two">
    <div class="ob-form">
      <div><label for="obTxt">Your result: time in seconds, then pressure</label><textarea id="obTxt" spellcheck="false" placeholder="Paste two columns here, or drop a CSV file&#10;0.00, 100.0&#10;0.05, 201.9&#10;0.10, 201.9"></textarea></div>
      <div class="ob-row"><div><label for="obG">Place</label><select id="obG"></select></div><div><label for="obU">Unit</label><select id="obU"><option value="m">m of water</option><option>bar</option><option>kPa</option><option>MPa</option><option>psi</option><option value="ft">ft of water</option></select></div><div id="obColW" hidden><label for="obCol">Column</label><select id="obCol"></select></div></div>
      <div class="ob-get"><button type="button" class="ip-btn" id="obGo">Check it</button><input type="file" id="obFile" accept=".csv,.txt,.tsv,text/plain,text/csv"><label for="obFile" class="ob-ghost">Open a file</label><button type="button" class="ob-ghost" id="obTry">Try a wrong one</button></div>
      <div class="ob-row" style="margin-top:14px;border-top:1px solid var(--border);padding-top:18px"><div><label for="obA">Or only your highest</label><input id="obA" inputmode="decimal" autocomplete="off"></div><div><label for="obB">and your lowest</label><input id="obB" inputmode="decimal" autocomplete="off"></div><div style="align-self:end"><button type="button" class="ob-ghost" id="obGo2">Check these two</button></div></div>
      <p class="ip-note">Your numbers stay in this browser.</p>
    </div>
    <div><div class="ob-res" id="obRes" role="status"><p style="margin:0">Your verdict will appear here, and your curve will be drawn over the reference above.</p></div>
      <h3>Your score card</h3><div class="ob-card" id="obCard"></div><div class="ob-get"><button type="button" class="ob-ghost" id="obCopy">Copy the score card</button><button type="button" class="ob-ghost" id="obClear">Clear it</button></div></div>
  </div></div>

  <h2>All 24 answers</h2>
  <p>Heads in metres at the first gauge of each problem: the place where the trouble starts.</p>
  <div class="ip-scroll"><table class="ob-t ob-all"><thead><tr><th scope="col">Number</th><th scope="col">Problem</th><th scope="col">Highest</th><th scope="col">Lowest</th><th scope="col">How sure</th></tr></thead><tbody>{allr}</tbody></table></div>

  <h2>The rules are the same for all</h2>
  <ul>
    <li>Heads are gauge heads in metres of water. Gravity is 9.81 m/s&sup2;, density 1,000 kg/m&sup3;.</li>
    <li>The wave speed and the Darcy friction factor stay constant. Friction follows the flow of the moment. There is no unsteady friction.</li>
    <li>In every problem the water stays above vapour pressure everywhere, except in the pockets that are part of the problem.</li>
    <li>Every event starts at time zero. If yours starts later, the checker moves it and tells you.</li>
    <li><b>Agrees</b> means the highest and lowest are within 1 % of the full swing. <b>Close</b> means within 5 %.</li>
  </ul>

  <h2>How the answers were made</h2>
  <ul>
    <li>Problems 1, 2, 4 to 7, 20 and 24 have no friction. Their waves were followed exactly, back in time. The idea comes from A. S. Tijsseling and A. Bergant, &ldquo;Meshless computation of water hammer&rdquo;, 2007.</li>
    <li>All 24 were solved with the method of characteristics on a very fine grid. Problems 2, 3 and 8 to 24 were solved again with a finite volume method, in a separate program.</li>
    <li>All of it is open: <a href="benchmark/problems.py">the problems</a>, first solver (<a href="benchmark/solver_a.py">1 to 12</a>, <a href="benchmark/events_a.py">13 to 24</a>), second solver (<a href="benchmark/solver_b.py">1 to 12</a>, <a href="benchmark/events_b.py">13 to 24</a>), <a href="benchmark/exact.py">exact waves</a>, <a href="benchmark/build.py">the checks between them</a>.</li>
  </ul>

  <h2>What it does not cover</h2>
  <ul>
    <li>No air valves. There is no single agreed model for them, so there is no single right answer.</li>
    <li>No unsteady friction, no pipe that stretches slowly like polyethylene, and no pump running backwards.</li>
    <li>These are test problems. A program that passes can still be fed wrong data on a real project.</li>
  </ul>

  <h2>Use it and cite it</h2>
  <p>The problems, answers, curves and programs are free to use, copy and change, also in paid software and courses. You only have to name the source. The licence is <a href="https://creativecommons.org/licenses/by/4.0/" rel="license noopener">Creative Commons Attribution 4.0</a>. It covers this benchmark only, not the rest of the website.</p>
  <p class="ob-cite" id="obCite">Abokhatwa, M. (2026). The Open Surge Benchmark: 24 water hammer problems with reference solutions. Version 1.0. {DOI}</p>
  <div class="ob-get"><button type="button" class="ob-ghost" id="obCiteB">Copy the citation</button><a class="ob-ghost" href="{DOI}" rel="noopener">Everything in one file (Zenodo)</a></div>
  <script type="application/ld+json">{LD}</script>
  <script src="surge-benchmark-core.js?v=1"></script>
  <script src="model3d.js?v=3"></script>
  <script src="model3d-parts.js?v=3"></script>
  <script src="surge-benchmark-3d.js?v=5"></script>
  <script>
  function shut(t) {{ return t > 0 ? 0 : 1; }} function gate(t, D) {{ return t < D.shut ? Math.max(.12, 1 - t / D.shut) : 0; }}
  var OSB_LOOK = {LOOK}, OSB_GN = {json.dumps(GN)}, OSB_NAME = {json.dumps({i: P[i]['name'] for i in P})}, OSB_START = {START};
  function run(t, D) {{ var A = D.q1, x = Math.min(A.length - 1, Math.round(t / D.T * (A.length - 1))), q = A[x] / D.Q0; return q > .001 ? Math.max(.15, Math.min(1, q)) : q < -.001 ? .5 : 0; }}
  </script>
  <script src="surge-benchmark.js?v=3"></script>
"""
    return shell('surge-benchmark.html', 'The Open Surge Benchmark', '24 water hammer problems with checked reference answers, live 3D models and a checker that tells you why your surge program differs.', CSS, main).replace('<main class="ip">', '<main class="ip ob">')
