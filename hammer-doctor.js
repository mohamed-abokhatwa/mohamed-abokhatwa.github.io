/* hammer-doctor.js: the page of the HAMMER Model Doctor. Needs hammer-doctor-core.js. Files are read in the browser and go nowhere. */
(function () {
'use strict';
var H = window.HDoctor, $ = function (i) { return document.getElementById(i); }, model = null, runs = [], cur = 0, fileName = '', sample = false;
var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
var n1 = function (x) { return (Math.round(x * 10) / 10).toLocaleString('en-GB'); }, n0 = function (x) { return (Math.round(x) || 0).toLocaleString('en-GB'); };
var NAME = { fix: 'Fix', look: 'Look at', ask: 'Question', ok: 'Fine' }, HEAD = { fix: 'to fix', look: 'to look at', ask: 'to answer', ok: 'fine' };
var say = function (t, bad) { $('hdMsg').textContent = t || ''; $('hdMsg').className = 'hd-msg' + (bad ? ' bad' : ''); };

function read(files) {
  files = Array.prototype.slice.call(files); if (!files.length) return; say('Reading…');
  var mod = files.filter(function (f) { return /\.sqlite$/i.test(f.name); }), logs = files.filter(function (f) { return /\.hut$/i.test(f.name); }), other = files.length - mod.length - logs.length;
  if (!mod.length && !logs.length) return say('Choose the .wtg.sqlite file of the model, or its .hut logs. ' + (files.some(function (f) { return /\.wtg$/i.test(f.name); }) ? 'The .wtg file itself holds only the drawing.' : ''), true);
  if (mod.length > 1) return say('Choose one model at a time.', true);
  var err = [];
  Promise.all([mod[0] ? mod[0].arrayBuffer() : null].concat(logs.map(function (f) { return f.arrayBuffer(); }))).then(function (b) {
    try {
      if (b[0]) { var m = H.openModel(b[0]); model = m; runs = []; }
      else if (sample) { model = null; runs = []; }
      logs.forEach(function (f, i) { try { var r = H.readLog(new TextDecoder('windows-1252').decode(b[i + 1])), id = (f.name.match(/_(\d+)\.hut$/i) || [])[1]; r.id = id ? +id : 0; r.file = f.name; runs = runs.filter(function (x) { return x.source !== 'model' && x.file !== f.name; }); runs.push(r); } catch (e) { err.push(f.name + ': ' + e.message); } });
      runs = runs.filter(function (r) { return r.source === 'log'; });
      if (model) {
        runs.forEach(function (r) { var s = model.scenarios.filter(function (x) { return x.id === r.id; })[0]; if (s) { H.join(r, model.scenario(s.id)); r.name = s.name; } });
        if (!runs.length) model.scenarios.forEach(function (s) { var x = model.scenario(s.id); if (x.pipes.length) { x.id = s.id; runs.push(x); } });
      }
      sample = false; fileName = mod[0] ? mod[0].name.replace(/\.wtg\.sqlite$/i, '') : fileName;
      if (!runs.length) return say(err[0] || 'There is no pipe in this model.', true);
      cur = runs.length - 1; say(err.length ? err.join(' ') : other ? other + ' other file' + (other > 1 ? 's were' : ' was') + ' left out.' : '', !!err.length); show(true);
      if (window.gtag) gtag('event', 'doctor_use', { logs: logs.length, model: mod.length });
    } catch (e) { say(e.message, true); }
  }).catch(function () { say('The browser could not read that file.', true); });
}

function chart(p, vap) {
  var W = Math.max(300, $('hdChart').clientWidth), Ht = W < 600 ? 260 : 360, l = 48, r = 10, t = 14, b = 34, q = p.pts; if (q.length < 3) { $('hdChart').innerHTML = ''; return; }
  var has = q.some(function (a) { return a.hi != null; }), ys = []; q.forEach(function (a) { ys.push(a.z); if (a.hi != null) ys.push(a.hi, a.lo); if (a.st != null) ys.push(a.st); });
  var lo = Math.min.apply(null, ys), hi = Math.max.apply(null, ys), d = (hi - lo || 10) * 0.08; lo -= d; hi += d;
  var X = function (x) { return l + (W - l - r) * x / p.L; }, Y = function (y) { return t + (Ht - t - b) * (hi - y) / (hi - lo); }, line = function (k) { var o = '', up = true; q.forEach(function (a) { if (a[k] == null) { up = true; return; } o += (up ? 'M' : 'L') + X(a.x).toFixed(1) + ' ' + Y(a[k]).toFixed(1); up = false; }); return o; };
  var step = function (s) { var m = Math.pow(10, Math.floor(Math.log10(s))), f = s / m; return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * m; }, sy = step((hi - lo) / 5), sx = step(p.L / (W < 600 ? 3 : 6)), g = '', v;
  for (v = Math.ceil(lo / sy) * sy; v < hi; v += sy) g += '<line x1="' + l + '" x2="' + (W - r) + '" y1="' + Y(v) + '" y2="' + Y(v) + '" class="gr"/><text x="' + (l - 7) + '" y="' + (Y(v) + 4) + '" text-anchor="end">' + n0(v) + '</text>';
  for (v = 0; v <= p.L * 1.001; v += sx) g += '<text x="' + X(v) + '" y="' + (Ht - 12) + '" text-anchor="' + (v ? 'middle' : 'start') + '">' + (p.L > 3000 ? n1(v / 1000) : n0(v)) + '</text>';
  var red = ''; if (has) q.forEach(function (a, i) { var c = q[i + 1]; if (!c || a.lo == null || c.lo == null) return; var u = a.z - a.lo, w = c.z - c.lo; if (u <= 0 && w <= 0) return; if (u < 0 || w < 0) { var k = u / (u - w), m = { x: a.x + (c.x - a.x) * k, z: a.z + (c.z - a.z) * k }; m.lo = m.z; if (u < 0) a = m; else c = m; }   /* stop where the two lines cross */
    red += '<path class="neg" d="M' + [[a.x, a.z], [c.x, c.z], [c.x, c.lo], [a.x, a.lo]].map(function (k) { return X(k[0]).toFixed(1) + ' ' + Y(k[1]).toFixed(1); }).join('L') + 'Z"/>'; });
  $('hdChart').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + Ht + '" width="' + W + '" height="' + Ht + '" role="img" aria-label="Pipe level with the highest and lowest pressure lines">' + g + red + '<path class="st" d="' + line('st') + '"/><path class="hi" d="' + line('hi') + '"/><path class="lo" d="' + line('lo') + '"/><path class="pi" d="' + line('z') + '"/></svg>';
  $('hdKey').innerHTML = '<span class="pi">Pipe</span>' + (has ? '<span class="hi">Highest</span><span class="lo">Lowest</span>' + (q.some(function (a) { return a.st != null; }) ? '<span class="st">Running</span>' : '') + '<span class="neg">Below the atmosphere</span>' : '') + '<em>From ' + esc(p.from) + ' to ' + esc(p.to) + '. Distance in ' + (p.L > 3000 ? 'km' : 'm') + ', level in m.</em>';
}
function pn() { return +$('hdPN').value || 0; }
function show(jump) {
  var M = runs[cur], R = H.check(M, { pn: pn() }), low = function (m) { return Math.min.apply(null, m.results.points.map(function (p) { return p.pmin; })); }, top = function (m) { return Math.max.apply(null, m.results.points.map(function (p) { return p.pmax; })); };
  $('hdOut').hidden = false; $('hdTitle').textContent = sample ? 'The sample model, made up' : fileName || 'Your model';
  $('hdRuns').innerHTML = runs.map(function (r, i) { return '<button type="button" data-i="' + i + '" aria-pressed="' + (i === cur) + '"><b>' + esc(r.name || 'Run ' + (i + 1)) + '</b><small>' + (r.results ? 'lowest ' + n1(low(r)) + ' m, highest ' + n1(top(r)) + ' m' : 'model only, no results') + '</small></button>'; }).join('');
  $('hdFacts').textContent = n0(M.pipes.length) + ' pipes, ' + n1(R.total / 1000) + ' km. ' + M.pumps.length + ' pump' + (M.pumps.length === 1 ? '' : 's') + ', ' + M.valves.length + ' air valve' + (M.valves.length === 1 ? '' : 's') + ', ' + M.vessels.length + ' vessel' + (M.vessels.length === 1 ? '' : 's') + '.';
  $('hdCount').innerHTML = ['fix', 'look', 'ask', 'ok'].map(function (l, i) { return '<div class="' + l + '"><b>' + R.count[i] + '</b><span>' + HEAD[l] + '</span></div>'; }).join('');
  $('hdList').innerHTML = R.items.map(function (x) { return '<li class="' + x.level + '"><span class="hd-tag">' + NAME[x.level] + '</span><div><h3>' + esc(x.title) + '</h3><p>' + esc(x.found) + '</p>' + (x.why ? '<p class="why">' + esc(x.why) + (x.link ? ' <a href="' + x.link + '">Read more</a>' : '') + '</p>' : '') + '</div></li>'; }).join('');
  chart(R.profile);
  try { sessionStorage.setItem('yp-check-v1', JSON.stringify({ kind: 'surge', from: 'HAMMER Model Doctor', text: (sample ? 'Sample model' : 'HAMMER model') + ', ' + $('hdFacts').textContent + '\nRun: ' + (M.name || '') + '\n' + R.items.filter(function (x) { return x.level !== 'ok'; }).map(function (x) { return '- ' + x.title + ': ' + x.found; }).join('\n') })); } catch (e) {}
  if (jump) $('hdOut').scrollIntoView({ block: 'start' });
}
$('hdFile').onchange = function () { read(this.files); this.value = ''; };
var D = $('hdDrop'); ['dragenter', 'dragover'].forEach(function (e) { D.addEventListener(e, function (v) { v.preventDefault(); D.classList.add('over'); }); }); ['dragleave', 'drop'].forEach(function (e) { D.addEventListener(e, function (v) { v.preventDefault(); D.classList.remove('over'); }); });
D.addEventListener('drop', function (e) { read(e.dataTransfer.files); });
$('hdSample').onclick = function () { say('Reading…'); fetch('hammer-doctor-sample.json?v=1').then(function (r) { return r.json(); }).then(function (a) { sample = true; model = null; runs = a; cur = 0; say(''); show(true); }).catch(function () { say('The sample did not load. Try again.', true); }); };
$('hdRuns').onclick = function (e) { var b = e.target.closest('button'); if (b) { cur = +b.dataset.i; show(); } };
$('hdPN').onchange = function () { if (runs.length) show(); };
$('hdPrint').onclick = function () { window.print(); };
var tm; window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(function () { if (runs.length) chart(H.check(runs[cur], { pn: pn() }).profile); }, 150); });
window.hdRead = read;
})();
