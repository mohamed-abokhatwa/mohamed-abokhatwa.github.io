#!/usr/bin/env python3
"""Writes excel-functions.html and break-the-tower.html, and ai-exam.html once there are results.
The functions come from build_excel.py, the tower numbers from specs/one_tower_check.py, the exam from specs/ai_exam.json. --check reports only (pre-commit)."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(ROOT, 'specs')]
import build_excel as bx, one_tower_check as ot
E = html.escape
CSS = """
    .ip { max-width: var(--max-w); margin: 0 auto; padding: 150px 24px 80px; }
    .ip h1 { font-family: var(--font-display); font-weight: 400; letter-spacing: -.03em; font-size: clamp(36px, 6vw, 68px); line-height: 1.03; margin: 0 0 22px; text-wrap: balance; }
    .ip .lead { font-size: 19px; line-height: 1.6; color: var(--text-secondary); max-width: 60ch; margin: 0; }
    .ip h2 { font-family: var(--font-display); font-weight: 500; letter-spacing: -.02em; font-size: 28px; line-height: 1.2; margin: 64px 0 18px; }
    .ip p, .ip li { line-height: 1.65; color: var(--text-secondary); } .ip b { color: var(--text-primary); font-weight: 600; } .ip a:not(.ip-btn) { color: var(--accent-light); }
    .ip ul, .ip ol { padding-left: 20px; margin: 0; max-width: 68ch; } .ip li { margin: 0 0 8px; }
    .ip-btn { display: inline-flex; align-items: center; justify-content: center; min-height: 48px; padding: 0 22px; border: 0; border-radius: var(--radius); background: var(--accent); color: var(--on-accent); font: 600 15px var(--font-body); cursor: pointer; text-decoration: none; }
    .ip-btn:focus-visible, .ip button:focus-visible, .ip input:focus-visible, .ip textarea:focus-visible { outline: 2px solid var(--fire); outline-offset: 2px; }
    .ip-act { display: flex; flex-wrap: wrap; gap: 12px 20px; align-items: center; margin-top: 30px; } .ip-note { font-size: 14px; margin: 0; }
    .ip-num { font-family: var(--font-mono); font-variant-numeric: tabular-nums; color: var(--text-primary); }
    .ip-scroll { overflow-x: auto; } .ip table { width: 100%; border-collapse: collapse; } .ip th, .ip td { text-align: left; padding: 11px 14px 11px 0; border-bottom: 1px solid var(--border); font-size: 15px; vertical-align: top; } .ip th { font-size: 13px; font-weight: 600; color: var(--text-secondary); }
"""
def shell(name, title, desc, css, main, js=''):
    s = open(os.path.join(ROOT, 'readership.html'), encoding='utf-8').read()
    s = s.replace('<a href="%s"><b>' % name, '<a href="%s" class="active"><b>' % name)   # its own line in the Live tools menu, as nav_menu.py writes it
    s = s.replace('Readership | Mohamed Abokhatwa', title + ' | Mohamed Abokhatwa', 3)
    s = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + E(desc), s)
    s = s.replace('https://abokhatwa.com/readership.html', 'https://abokhatwa.com/' + name).replace('  <link rel="preconnect" href="https://raw.githubusercontent.com" crossorigin>\n', '')
    s = re.sub(r'  <style>[\s\S]*?</style>', lambda m: '  <style>' + CSS + css + '  </style>', s, count=1)
    s = s[:s.index('<main')] + '<main class="ip">\n' + main.strip() + '\n</main>\n' + s[s.index('</main>') + 8:]
    i = s.index('<script src="theme.js'); j = s.index('</script>', i) + 9
    return s[:j] + ('\n<script>\n' + js.strip() + '\n</script>' if js else '') + '\n</body>\n</html>\n'

# ---------------------------------------------------------------- Excel
def excel():
    fs = []; rows = []; g = None
    J = lambda e: re.sub(r'\b(PI|SQRT|EXP|LOG10|SIN|MIN|MAX)\(', r'M.\1(', e).replace('^', '**')
    def iff(e):   # IF(c,a,b) at any depth to (c?a:b)
        while 'IF(' in e:
            i = e.rindex('IF('); d = 0; cut = []; k = i + 3
            while True:
                c = e[k]
                if c == '(': d += 1
                elif c == ')':
                    if d == 0: break
                    d -= 1
                elif c == ',' and d == 0: cut.append(k)
                k += 1
            e = e[:i] + '((' + e[i + 3:cut[0]] + ')?(' + e[cut[0] + 1:cut[1]] + '):(' + e[cut[1] + 1:k] + '))' + e[k + 1:]
        return e
    for f in bx.F:
        a = [x[0] for x in f[4]]
        body = 'var need=shaft_kW*1.1,k=[%s];for(var i=0;i<k.length;i++)if(k[i]>=need)return k[i];return NaN' % bx.KW.strip('{}') if f[1] == 'MOTOR_SIZE' else ''.join('var %s=%s;' % (n, J(iff(e))) for n, e in f[5]) + 'return ' + J(iff(f[6]))
        fs.append('%s:{u:%s,w:%s,a:%s,f:function(%s){%s}}' % (f[1], json.dumps(f[3], ensure_ascii=False), json.dumps(f[2], ensure_ascii=False), json.dumps([[x[1], x[2]] for x in f[4]], ensure_ascii=False), ','.join(a), body))
        if f[0] != g: g = f[0]; rows.append('<tr class="g"><th colspan="3" scope="colgroup">%s</th></tr>' % E(g))
        rows.append('<tr><td><button type="button" data-f="%s">%s</button></td><td>%s%s</td><td>%s</td></tr>' % (f[1], f[1], E(f[2]), ', ' + E(f[3]) if f[3] else '', '; '.join(E(x[1]) for x in f[4])))
    css = """
    .xl { margin-top: 36px; border: 1px solid var(--border-light); border-radius: var(--radius); background: var(--sheet); overflow: hidden; }
    .xl-bar { display: grid; grid-template-columns: 52px 1fr; border-bottom: 1px solid var(--border); } .xl-bar label { display: grid; place-items: center; border-right: 1px solid var(--border); font: italic 600 17px var(--font-body); color: var(--text-secondary); }
    .xl-bar input { width: 100%; min-width: 0; border: 0; background: transparent; color: var(--text-primary); font: 500 clamp(16px, 2.2vw, 22px) var(--font-mono); padding: 18px 16px; }
    .xl-bar input:focus-visible { outline-offset: -3px; }
    .xl-out { padding: 22px 20px 24px; min-height: 172px; } .xl-out output { display: block; font-family: var(--font-display); font-size: clamp(38px, 6vw, 60px); line-height: 1.1; letter-spacing: -.02em; color: var(--accent); overflow-wrap: anywhere; } .xl-out output small { font-size: .42em; letter-spacing: 0; color: var(--text-secondary); margin-left: .3em; }
    .xl-out.bad output { font-size: 20px; font-family: var(--font-body); letter-spacing: 0; color: var(--danger); }
    .xl-out p { margin: 8px 0 0; font-size: 15px; } .xl-args { display: flex; flex-wrap: wrap; gap: 6px 18px; margin-top: 12px; font-size: 14px; color: var(--text-secondary); }
    .ip td button { min-height: 32px; padding: 4px 0; border: 0; background: none; color: var(--accent-light); font: 500 14px var(--font-mono); cursor: pointer; text-align: left; text-decoration: underline; text-underline-offset: 3px; } .ip tr.g th { padding-top: 26px; font-size: 16px; color: var(--text-primary); }
    @media (max-width: 720px) { .ip { padding-top: 110px; } .ip td:nth-child(3), .ip thead th:nth-child(3) { display: none; } }
"""
    main = f"""
  <h1>Engineering functions inside your own Excel</h1>
  <p class="lead">One workbook with {len(bx.F)} functions for pipes, pumps, surge, channels, storage and buildings. No macros. Every one gives the same answer as the calculator on this site.</p>
  <div class="xl">
    <div class="xl-bar"><label for="xlIn">fx</label><input id="xlIn" type="text" value="=HEADLOSS(500, 400, 1000, 140)" spellcheck="false" autocomplete="off" autocapitalize="characters" aria-describedby="xlSay"></div>
    <div class="xl-out" id="xlBox"><output id="xlOut" for="xlIn"></output><p id="xlSay"></p><div class="xl-args" id="xlArgs"></div></div>
  </div>
  <div class="ip-act"><a class="ip-btn" href="engineering-functions.xlsx" download id="xlGet">Download the workbook</a><p class="ip-note">20 KB. Needs Excel 2024 or Microsoft 365.</p></div>

  <h2>Use them in your own file</h2>
  <ol>
    <li>Open the workbook and allow editing.</li>
    <li>Right-click the <b>My calculations</b> tab, choose <b>Move or Copy</b>, pick your own workbook and tick <b>Create a copy</b>. The functions go with it.</li>
    <li>Type <b>=</b> and the name of a function in any cell. Excel shows what each value is.</li>
  </ol>

  <h2>All {len(bx.F)} functions</h2>
  <p class="ip-note">Press a name to try it above. All units are metric.</p>
  <div class="ip-scroll"><table><thead><tr><th scope="col">Function</th><th scope="col">Gives</th><th scope="col">Values, in order</th></tr></thead><tbody>
{chr(10).join(rows)}
  </tbody></table></div>

  <h2>Good to know</h2>
  <ul>
    <li>The surge vessel calculator simulates a pump trip, so it stays <a href="surge-vessel-sizing-calculator.html">on the site</a>.</li>
    <li>Older Excel versions show #NAME? because they do not have the feature these functions use.</li>
    <li>Results are indicative. A qualified engineer must check them against the specification, the codes and the manufacturers&rsquo; data.</li>
  </ul>
"""
    js = """
(function () {
var M = { PI: function () { return Math.PI; }, SQRT: Math.sqrt, EXP: Math.exp, LOG10: Math.log10, SIN: Math.sin, MIN: Math.min, MAX: Math.max };
var F = {
""" + ',\n'.join(fs) + """
};
var $ = function (i) { return document.getElementById(i); }, last;
/* a small reader for formulas: numbers, + - * / ^, brackets and the functions above */
function read(t) {
  var p = 0; last = null;
  var ws = function () { while (/\\s/.test(t[p] || '')) p++; }, eat = function (c) { ws(); if (t[p] === c) { p++; return true; } return false; };
  var fail = function (m) { throw new Error(m); };
  function sum() { var v = mul(); for (;;) { if (eat('+')) v += mul(); else if (eat('-')) v -= mul(); else return v; } }
  function mul() { var v = pow(); for (;;) { if (eat('*')) v *= pow(); else if (eat('/')) v /= pow(); else return v; } }
  function pow() { var v = one(); while (eat('^')) v = Math.pow(v, one()); return v; }
  function one() {
    ws(); if (eat('-')) return -one(); if (eat('(')) { var v = sum(); if (!eat(')')) fail('A bracket is not closed.'); return v; }
    var n = /^\\d*\\.?\\d+(?:e[+-]?\\d+)?/i.exec(t.slice(p)); if (n) { p += n[0].length; return +n[0]; }
    var w = /^[A-Za-z_][A-Za-z0-9_]*/.exec(t.slice(p)); if (!w) fail(p >= t.length ? 'The formula is not finished.' : 'I cannot read "' + t.slice(p, p + 12) + '".');
    var k = w[0].toUpperCase(); p += w[0].length; if (!Object.prototype.hasOwnProperty.call(F, k)) fail('There is no function called ' + w[0] + '. Pick one from the list below.');
    if (!eat('(')) fail(k + ' needs its values in brackets.');
    var a = []; if (!eat(')')) { do a.push(sum()); while (eat(',') || eat(';')); if (!eat(')')) fail('A bracket is not closed.'); }
    last = { k: k, a: a }; if (a.length !== F[k].a.length) fail(k + ' needs ' + F[k].a.length + ' value' + (F[k].a.length > 1 ? 's' : '') + ': ' + F[k].a.map(function (x) { return x[0]; }).join('; ') + '.');
    return F[k].f.apply(null, a);
  }
  var v = sum(); ws(); if (p < t.length) fail('I cannot read "' + t.slice(p, p + 12) + '".'); return v;
}
var show = function (v) { var a = Math.abs(v); return v.toLocaleString('en-US', a >= 1000 ? { maximumFractionDigits: 1 } : { maximumSignificantDigits: a >= 100 ? 5 : 4 }); };
function go() {
  var t = $('xlIn').value.trim().replace(/^=/, ''), o = $('xlOut'), v, bad = ''; try { v = read(t); if (!isFinite(v)) bad = 'No result for these values.'; } catch (e) { bad = e.message; }
  $('xlBox').classList.toggle('bad', !!bad); o.textContent = bad || show(v); $('xlSay').textContent = ''; $('xlArgs').textContent = '';
  if (!bad && last && t.toUpperCase().indexOf(last.k) === 0) { var f = F[last.k]; var u = document.createElement('small'); u.textContent = f.u; o.appendChild(u); $('xlSay').textContent = f.w;
    f.a.forEach(function (x, i) { var s = document.createElement('span'); s.textContent = x[0] + ' = ' + last.a[i]; $('xlArgs').appendChild(s); }); }
}
$('xlIn').addEventListener('input', go);
document.querySelector('.ip table').addEventListener('click', function (e) { var k = e.target.getAttribute && e.target.getAttribute('data-f'); if (!k) return; $('xlIn').value = '=' + k + '(' + F[k].a.map(function (x) { return x[1]; }).join(', ') + ')'; go(); $('xlIn').focus({ preventScroll: true }); window.scrollTo({ top: $('xlIn').getBoundingClientRect().top + window.pageYOffset - 110 }); });
$('xlGet').addEventListener('click', function () { if (window.gtag) gtag('event', 'excel_download'); });
window.XLF = F; window.XLR = read; go();
})();
"""
    return shell('excel-functions.html', 'Engineering Functions for Excel', '%d engineering functions in one Excel workbook: head loss, pump power, surge, channels and storage. No macros, and the same answers as the calculators.' % len(bx.F), css, main, js)

# ---------------------------------------------------------------- the tower
def tower():
    r = ot.model(**ot.PRE['tower']); p = ot.PRE['tower']; n = lambda v, d=0: '{:,.{}f}'.format(v, d)
    C = [('Floor area', n(r['gfa']), 'm²', '%d square floors of 4.0 m. The side goes from 56 m at the ground to %s m at the top. The area is the sum of all floors.' % (r['floors'], n(r['top'], 2))),
      ('People inside', n(r['occ']), 'people', '75 %% of the floor area, at 18 m² a person: %s × 0.75 / 18.' % n(r['gfa'])),
      ('Zones up the tower', n(r['mechN']), 'zones', 'The fire standpipe limit of 12 bar allows 12 / 0.0981 = %s m. 1,006 / %s = %s, so nine zones of %s m.' % (n(r['Zf'], 1), n(r['Zf'], 1), n(1006 / r['Zf'], 2), n(r['Hz'], 1))),
      ('Stack pressure in summer', n(r['dpS']), 'Pa', '3460 × (1/297.15 − 1/319.15) × 1,006, for 24 °C inside and 46 °C outside over one open shaft.'),
      ('Force to open a door, one open shaft', n(r['doorOne']), 'N', '60 N for the closer, plus half the stack pressure on a 0.91 × 2.13 m door with the handle 76 mm from the edge.'),
      ('Outdoor air', n(r['qoa'], 1), 'm³/s', '10 L/s for each person.'),
      ('Cooling plant', n(r['coolMW'], 1), 'MW', 'Façade %s MW and internal gain %s MW, both after a diversity of %s, plus %s MW for the outdoor air.' % (n(r['envMW'], 1), n(r['intMW'], 1), n(r['div'], 2), n(r['oaMW'], 1))),
      ('Chilled water flow', n(r['chwQ']), 'L/s', '%s MW / (4.187 × 8 K).' % n(r['coolMW'], 1)),
      ('Water used by the cooling towers', n(r['mkY']), 'm³ a year', 'Heat rejected is 1.25 × %s = %s MW. 2.0 m³ of water for each MWh, for 4,000 full-load hours.' % (n(r['coolMW'], 1), n(r['rejMW'], 1))),
      ('Energy to lift water to the roof', n(r['eTop'], 2), 'kWh/m³', '1,006 / (367 × 0.70), with a pump and motor efficiency of 70 % together.'),
      ('Lifts', n(r['lifts']), 'lifts', 'One lift for each 400 people.'),
      ('Energy in a year', n(r['totalGWh'], 1), 'GWh', 'Chillers %s, fans %s, lights and equipment %s, water %s and lifts %s.' % tuple(n(r[k], 1) for k in ('chillerGWh', 'fanGWh', 'plugGWh', 'domGWh', 'liftGWh')))]
    vals = [r['gfa'], r['occ'], r['mechN'], r['dpS'], r['doorOne'], r['qoa'], r['coolMW'], r['chwQ'], r['mkY'], r['eTop'], r['lifts'], r['totalGWh']]
    items = '\n'.join('    <label class="bt-i"><input type="radio" name="bt" value="%d"%s><span class="bt-t">%s</span><span class="bt-v ip-num">%s <small>%s</small></span></label>' % (i, ' checked' if i == 3 else '', E(a), b, E(u)) for i, (a, b, u, w) in enumerate(C))
    css = """
    .bt { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); gap: 28px; margin-top: 40px; align-items: start; }
    .bt-l { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); } .bt-i { display: flex; justify-content: space-between; align-items: baseline; gap: 14px; padding: 13px 18px; min-height: 48px; border-top: 1px solid var(--border); cursor: pointer; } .bt-i:first-child { border-top: 0; }
    .bt-i input { position: absolute; opacity: 0; width: 1px; height: 1px; } .bt-i:hover { background: var(--bg-2); } .bt-i:has(input:checked) { background: var(--water-w); } .bt-i:has(input:focus-visible) { outline: 2px solid var(--fire); outline-offset: -3px; }
    .bt-t { color: var(--text-primary); } .bt-v { font-size: 17px; white-space: nowrap; } .bt-v small { font-size: 12px; color: var(--text-secondary); }
    .bt-r { position: sticky; top: 84px; border: 1px solid var(--border-light); border-radius: var(--radius); background: var(--sheet); padding: 22px 24px 26px; } .bt-r h3 { margin: 0 0 10px; font-size: 19px; } .bt-r p { margin: 0 0 14px; }
    .bt-r .big { font-family: var(--font-display); font-size: clamp(36px, 5vw, 52px); line-height: 1.1; letter-spacing: -.02em; color: var(--accent); margin: 0 0 10px; } .bt-r .big small { font-size: .38em; letter-spacing: 0; color: var(--text-secondary); }
    .bt-r label.f { display: block; font-size: 14px; font-weight: 600; margin: 14px 0 6px; color: var(--text-primary); } .bt-r input[type=text], .bt-r textarea { width: 100%; border: 1px solid var(--border-light); border-radius: var(--radius); background: var(--bg-2); color: var(--text-primary); font: 16px var(--font-body); padding: 12px; } .bt-r textarea { min-height: 96px; resize: vertical; }
    .bt-d { font-size: 15px; margin: 10px 0 0; min-height: 1.6em; color: var(--text-primary); } .bt-r .ip-btn { margin-top: 14px; width: 100%; }
    .wall { border: 1px dashed var(--border-light); border-radius: var(--radius); padding: 34px 24px; text-align: center; } .wall p { margin: 0 auto; max-width: 50ch; } .wall b { display: block; font-family: var(--font-display); font-weight: 500; font-size: 24px; margin-bottom: 6px; }
    @media (max-width: 860px) { .ip { padding-top: 110px; } .bt { grid-template-columns: minmax(0, 1fr); } .bt-r { position: static; } }
"""
    main = f"""
  <h1>Break my tower</h1>
  <p class="lead">My <a href="one-tower.html">1,006 m tower</a> is one model with water, fire, air, cooling, lifts and energy tied together. Find a real mistake in it and your name goes on the wall below, next to the correction.</p>
  <div class="bt">
    <fieldset class="bt-l" style="margin:0;padding:0;min-width:0"><legend class="sr-only" style="position:absolute;width:1px;height:1px;overflow:hidden">Choose a number to attack</legend>
{items}
    </fieldset>
    <div class="bt-r" aria-live="polite">
      <h3 id="btT"></h3><p class="big" id="btV"></p><p id="btW"></p>
      <label class="f" for="btN">Your number</label><input type="text" id="btN" inputmode="decimal" autocomplete="off">
      <p class="bt-d" id="btD"></p>
      <label class="f" for="btM">Where is the mistake?</label><textarea id="btM" maxlength="1200"></textarea>
      <button type="button" class="ip-btn" id="btS">Write the email</button>
      <p class="ip-note" style="margin:10px 0 0">Opens your own email with this filled in. Nothing is sent from this page.</p>
    </div>
  </div>

  <h2>What counts as a mistake</h2>
  <ul>
    <li>A wrong formula, unit or constant.</li>
    <li>A result that does not follow from the assumptions written on the page.</li>
    <li>Two pages of this site that give different numbers for the same thing.</li>
    <li>A source that does not say what I say it does.</li>
  </ul>
  <p style="margin-top:14px">Rounding, spelling and a different design choice do not count, but tell me anyway.</p>

  <h2>Take the whole model</h2>
  <p>The model is open. <a href="specs/one_tower_check.py" download>Download it in Python</a>, change anything, and compare it with the <a href="one-tower.html">live page</a>. The first of two people to report the same mistake gets the credit.</p>

  <h2>The wall</h2>
  <div class="wall"><p><b>No name here yet</b>The challenge opened in December 2026. Be the first.</p></div>
"""
    js = """
(function () {
var C = """ + json.dumps([[a, b, u, w, v] for (a, b, u, w), v in zip(C, vals)], ensure_ascii=False) + """, $ = function (i) { return document.getElementById(i); }, k = 3;
var mine = function () { var t = $('btN').value.replace(/[,\\s]/g, ''), v = Number(t); return t !== '' && isFinite(v) ? v : null; };
function diff() { var v = mine(), d = $('btD'); if (v === null) { d.textContent = $('btN').value.trim() ? 'Type a plain number.' : ''; return; } var e = (v / C[k][4] - 1) * 100, a = Math.abs(e); d.textContent = a < 0.5 ? 'That agrees with mine.' : 'Yours is ' + (a >= 1000 ? 'more than ten times' : a.toFixed(a < 10 ? 1 : 0) + ' %') + (e > 0 ? ' higher.' : ' lower.') + (a < 2 ? ' That may be rounding.' : ' Tell me why.'); }
function show() { $('btT').textContent = C[k][0]; $('btV').textContent = C[k][1] + ' '; var s = document.createElement('small'); s.textContent = C[k][2]; $('btV').appendChild(s); $('btW').textContent = C[k][3]; diff(); }
document.querySelectorAll('input[name=bt]').forEach(function (r) { if (r.checked) k = +r.value; r.addEventListener('change', function () { k = +r.value; $('btN').value = ''; show(); if (window.matchMedia('(max-width:860px)').matches) $('btT').scrollIntoView({ block: 'center' }); }); });
$('btN').addEventListener('input', diff);
$('btS').addEventListener('click', function () {
  var b = 'Number: ' + C[k][0] + '\\nYours: ' + C[k][1] + ' ' + C[k][2] + '\\nMine: ' + ($('btN').value.trim() || '') + '\\n\\nThe mistake:\\n' + $('btM').value.trim() + '\\n\\nThe name to put on the wall:\\n';
  if (window.gtag) gtag('event', 'tower_challenge', { item: C[k][0] });
  location.href = 'mailto:mohamed@abokhatwa.com?subject=' + encodeURIComponent('Break my tower: ' + C[k][0]) + '&body=' + encodeURIComponent(b);
});
show();
})();
"""
    return shell('break-the-tower.html', 'Break My Tower', 'Find a real mistake in the 1,006 m tower model and your name goes on the wall. Every number is shown with its working, and the model is open.', css, main, js)

def pages():
    P = {'excel-functions.html': excel(), 'break-the-tower.html': tower()}
    if os.path.exists(os.path.join(ROOT, 'specs', 'ai_exam.json')):
        import exam_page; P['ai-exam.html'] = exam_page.build(shell)
    import doctor_page; P['hammer-doctor.html'] = doctor_page.doctor(shell); P['signed-check.html'] = doctor_page.signed(shell)
    import plate_page; P['pump-nameplate.html'] = plate_page.page(shell)
    import benchmark_page; P['surge-benchmark.html'] = benchmark_page.page(shell)
    import atlas_page, towers_page; P['water-atlas.html'] = atlas_page.page(shell); P['famous-towers.html'] = towers_page.page(shell)
    return P
if __name__ == '__main__':
    old = []
    for name, t in pages().items():
        f = os.path.join(ROOT, name); cur = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
        strip = lambda s: re.sub(r'\s*<meta property="article:modified_time"[^>]*>|"dateModified": *"[^"]*"', '', s)
        if strip(cur) != strip(t):
            old.append(name)
            if '--check' not in sys.argv: open(f, 'w', encoding='utf-8').write(t)
    if '--check' in sys.argv and old: sys.exit('idea_pages: out of date, run python3 scripts/idea_pages.py: ' + ', '.join(old))
    print('idea pages:', ', '.join(old) + ' written' if old else 'up to date')
