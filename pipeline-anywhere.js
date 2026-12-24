/* pipeline-anywhere.js: the map, the ground levels and the results of Pipeline Anywhere.
   Needs Leaflet, yourpipe-solver.js, yourpipe-core.js and pipeline-anywhere-core.js. */
(function () {
'use strict';
var C = window.PACore, Y = window.YP, $ = function (i) { return document.getElementById(i); }, n0 = Y.n0, n1 = Y.n1, n2 = Y.n2, esc = Y.esc;
var DEM = 'https://tiles.mapterhorn.com/', DEM2 = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/', GEO = 'https://nominatim.openstreetmap.org/';
var EX = [['Jeddah', 21.55, 39.17, 'Taif', 21.27, 40.42, 1e6], ['Jubail', 27.0, 49.6, 'Riyadh', 24.71, 46.68, 3e6], ['Ndakaini Dam', -0.817, 36.85, 'Nairobi', -1.28, 36.82, 2e6], ['Lake Mead', 36.03, -114.77, 'Las Vegas', 36.17, -115.14, 1e6]];
var DRY = [[30.3, 35, 33.2, 35.9], [28.3, 26, 30.8, 29.3], [36, 46, 48, 55], [32.4, -117.2, 36.8, -115.2], [42, 87.5, 43.3, 90.5], [11.3, 39.8, 14.8, 42.6], [51.2, 3.3, 53.6, 7.3], [-29.8, 136, -27.5, 138.5], [33.8, 5.5, 34.8, 8.3]];   /* land below sea level */
var st = { pts: [], names: ['', ''], people: 1e6, lpd: 250, price: 0.08, pn: 0, dn: 0 }, prof = null, d = null, surge = [], gen = 0, view = 'run';
var dark = function () { return document.documentElement.getAttribute('data-theme') === 'dark'; };
var num = function (v) { return v.replace(/&nbsp;/g, ' ').replace(/&minus;/g, '-'); };

/* ---------------- ground levels ---------------- */
/* 512 px tiles; if the first server is slow or down, the same square is put together from four 256 px tiles of the second */
var cache = new Map(), BM = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' };
function image(u, ms, pr) { var a = new AbortController(), t = setTimeout(function () { a.abort(); }, ms); return fetch(u, { signal: a.signal, priority: pr }).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { return createImageBitmap(b, BM); }).finally(function () { clearTimeout(t); }); }
function pixels(draw) { var c = document.createElement('canvas'); c.width = c.height = 512; var g = c.getContext('2d', { willReadFrequently: true }); draw(g); return g.getImageData(0, 0, 512, 512).data; }
function four(z, x, y, pr) { return Promise.all([[0, 0], [1, 0], [0, 1], [1, 1]].map(function (o) { return image(DEM2 + (z + 1) + '/' + (2 * x + o[0]) + '/' + (2 * y + o[1]) + '.png', 30000, pr); })).then(function (im) { return pixels(function (g) { im.forEach(function (m, i) { g.drawImage(m, 256 * (i % 2), 256 * (i >> 1)); }); }); }); }
function tile(z, x, y, pr) {
  var n = Math.pow(2, z); x = ((x % n) + n) % n; var k = z + '/' + x + '/' + y;
  if (!cache.has(k)) {
    var one = image(DEM + k + '.webp', 30000, pr).then(function (b) { return pixels(function (g) { g.drawImage(b, 0, 0, 512, 512); }); });
    /* route ground: after 15 s, or on an error, the second server is asked too, and the first answer wins. Map shading waits for the first server only. */
    var p = pr === 'low' ? one : new Promise(function (ok, no) { var asked2 = false, left = 1, t, two = function () { if (asked2) return; asked2 = true; clearTimeout(t); left++; four(z, x, y, pr).then(ok, function (e) { if (!--left) no(e); }); };
      t = setTimeout(two, 15000); one.then(function (v) { clearTimeout(t); ok(v); }, function (e) { if (!asked2) two(); left--; if (!left) no(e); }); });
    p.catch(function () { cache.delete(k); });
    cache.set(k, p); if (cache.size > 150) cache.delete(cache.keys().next().value);
  }
  return cache.get(k);
}
function lvl(a, i) { return a[i] * 256 + a[i + 1] + a[i + 2] / 256 - 32768; }
var R = Math.PI / 180;
function dist(a, b) { var s = Math.sin((b[0] - a[0]) * R / 2), t = Math.sin((b[1] - a[1]) * R / 2); return 12742017.6 * Math.asin(Math.sqrt(s * s + Math.cos(a[0] * R) * Math.cos(b[0] * R) * t * t)); }
function length(p) { var L = 0; for (var i = 1; i < p.length; i++) L += dist(p[i - 1], p[i]); return L; }
function samples(p) {   /* evenly spaced points along the drawn line, with their stations */
  var L = length(p), n = Math.max(40, Math.min(1000, Math.round(L / 40))), out = [], s0 = 0, i = 1;
  for (var k = 0; k <= n; k++) { var s = L * k / n; while (i < p.length - 1 && s > s0 + dist(p[i - 1], p[i])) { s0 += dist(p[i - 1], p[i]); i++; }
    var l = dist(p[i - 1], p[i]), t = l ? Math.min(1, (s - s0) / l) : 0; out.push([p[i - 1][0] + (p[i][0] - p[i - 1][0]) * t, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * t, s]); }
  return out;
}
function ground(p, quick) {
  var pts = samples(p), step = pts[1][2], z = 12, lat = Math.abs(p[0][0]);
  while (z > 6 && 78271.5 * Math.cos(lat * R) / Math.pow(2, z) < step * 0.45) z--;
  if (quick) z = Math.max(5, z - 2);
  var n = Math.pow(2, z) * 512, xy = pts.map(function (q) { return [(q[1] + 180) / 360 * n, (1 - Math.asinh(Math.tan(q[0] * R)) / Math.PI) / 2 * n]; }), need = {};
  var at = function (x, y) { return [Math.floor(x / 512), Math.floor(y / 512)]; };
  xy.forEach(function (q) { var x = Math.floor(q[0] - 0.5), y = Math.floor(q[1] - 0.5); [[-1, -1], [2, -1], [-1, 2], [2, 2]].forEach(function (o) { var t = at(x + o[0], y + o[1]); need[t.join()] = t; }); });
  var keys = Object.keys(need), got = 0;
  return Promise.all(keys.map(function (k) { return tile(z, need[k][0], need[k][1], 'high').then(function (t) { got++; if (!quick) $('paBusy').innerHTML = (d ? 'First look ready. Reading finer ground&hellip; ' : 'Reading the ground&hellip; ') + got + ' of ' + keys.length; return t; }); })).then(function (ts) {
    var T = {}; keys.forEach(function (k, i) { T[k] = ts[i]; });
    var raw = function (x, y) { return lvl(T[at(x, y).join()], 4 * ((y & 511) * 512 + (x & 511))); }, sea = 0;
    /* some private browsers alter canvas pixels; one step of the red channel is 256 m, so a lone spike is replaced by its neighbours */
    var px = function (x, y) { var v = raw(x, y), q = [raw(x - 1, y), raw(x + 1, y), raw(x, y - 1), raw(x, y + 1)].sort(function (a, b) { return a - b; }), m = (q[1] + q[2]) / 2; return Math.abs(v - m) > 200 ? m : v; };
    var g = xy.map(function (q, i) { var x = q[0] - 0.5, y = q[1] - 0.5, i0 = Math.floor(x), j0 = Math.floor(y), u = x - i0, w = y - j0;
      var v = (px(i0, j0) * (1 - u) + px(i0 + 1, j0) * u) * (1 - w) + (px(i0, j0 + 1) * (1 - u) + px(i0 + 1, j0 + 1) * u) * w;
      if (v <= 0 && !DRY.some(function (b) { return pts[i][0] > b[0] && pts[i][1] > b[1] && pts[i][0] < b[2] && pts[i][1] < b[3]; })) { if (v < -3 || v === 0) sea += step; v = 0; } return v; });
    return { x: pts.map(function (q) { return q[2]; }), g: g, ll: pts, sea: sea, step: step };
  });
}

/* ---------------- map ---------------- */
var map = L.map('paMap', { zoomControl: false, scrollWheelZoom: false, worldCopyJump: true, minZoom: 2, maxZoom: 16 });
L.control.zoom({ position: 'topright' }).addTo(map); map.attributionControl.setPrefix('');
map.on('click', function () { map.scrollWheelZoom.enable(); }); $('paMap').addEventListener('mouseleave', function () { map.scrollWheelZoom.disable(); });
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 16, className: 'pa-osm', attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors | Ground: <a href="https://mapterhorn.com/attribution">Mapterhorn</a>' }).addTo(map);
map.createPane('relief'); map.getPane('relief').className += ' pa-relief';
var Relief = L.GridLayer.extend({ createTile: function (c, done) {
  var el = L.DomUtil.create('canvas', 'leaflet-tile'); el.width = el.height = 512; var g = el.getContext('2d');
  tile(c.z - 1, c.x, c.y, 'low').then(function (a) {
    var im = g.createImageData(512, 512), o = im.data, m = 156543 * Math.cos(map.unproject([c.x * 512 + 256, c.y * 512 + 256], c.z).lat * R) / Math.pow(2, c.z), ex = Math.min(6, Math.max(1.4, m / 60)), dk = dark();
    for (var y = 0; y < 512; y++) for (var x = 0; x < 512; x++) { var i = 4 * (y * 512 + x), h = lvl(a, i), dx = (lvl(a, x < 511 ? i + 4 : i) - lvl(a, x > 0 ? i - 4 : i)) / 2 / m * ex, dy = (lvl(a, y < 511 ? i + 2048 : i) - lvl(a, y > 0 ? i - 2048 : i)) / 2 / m * ex;
      var s = (0.55 * dx + 0.55 * dy + 0.63) / Math.sqrt(1 + dx * dx + dy * dy), v = h <= 0 ? 0 : Math.max(-1, Math.min(1, (s - 0.63) * 1.5));
      if (dk) { var b = v > 0 ? 255 : 0; o[i] = b; o[i + 1] = b; o[i + 2] = b; o[i + 3] = Math.abs(v) * (v > 0 ? 60 : 150); } else { o[i] = 20; o[i + 1] = 38; o[i + 2] = 34; o[i + 3] = v < 0 ? -v * 165 : 0; } }
    g.putImageData(im, 0, 0); done(null, el);
  }).catch(function () { done(null, el); }); return el; } });
var relief = new Relief({ pane: 'relief', tileSize: 512, minZoom: 2, maxNativeZoom: 13, maxZoom: 16, updateWhenZooming: false }), shaded = false;
function shade() { if (!shaded) { shaded = true; relief.addTo(map); } }
new MutationObserver(function () { if (shaded) relief.redraw(); draw(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
var casing = L.polyline([], { className: 'pa-case', weight: 9, interactive: false }).addTo(map), line = L.polyline([], { className: 'pa-line', weight: 4 }).addTo(map), flow = L.polyline([], { className: 'pa-flow', weight: 2, interactive: false }).addTo(map);
var hit = L.polyline([], { weight: 26, opacity: 0, className: 'pa-hit' }).addTo(map), marks = L.layerGroup().addTo(map), sts = L.layerGroup().addTo(map), cur = L.circleMarker([0, 0], { radius: 6, className: 'pa-cur', interactive: false });
var adding = null, MAXP = 200;
function pin(t, cls) { return L.divIcon({ className: 'pa-pin ' + cls, html: t ? '<b>' + t + '</b>' : '', iconSize: t ? [30, 30] : [16, 16] }); }
function redrawLine() { var p = st.pts; [casing, line, flow, hit].forEach(function (l) { l.setLatLngs(p.length > 1 ? p : []); }); }
function markers() {
  marks.clearLayers(); var shown = null, tail = map.latLngToLayerPoint(st.pts.length ? st.pts[st.pts.length - 1] : [0, 0]);
  st.pts.forEach(function (p, i) {
    var end = i === 0 ? 'A' : i === st.pts.length - 1 && !adding ? 'B' : '';
    /* many points: only those with room at this zoom; the rest appear on zooming in */
    var xy = map.latLngToLayerPoint(p); if (!end && i !== pulling && !(adding && i === st.pts.length - 1) && ((shown && xy.distanceTo(shown) < 20) || (!adding && xy.distanceTo(tail) < 20))) return; shown = xy;
    var m = L.marker(p, { draggable: true, icon: pin(end, end ? 'end' : adding && i === st.pts.length - 1 ? 'via last' : 'via'), keyboard: !!end, title: end ? (end === 'A' ? 'Source' : 'Destination') + ': drag to move' : 'Drag to bend the route, press to remove', zIndexOffset: end ? 500 : 0 }).addTo(marks);
    m.at = i;
    m.on('drag', function (e) { st.pts[i] = [e.latlng.lat, e.latlng.lng]; redrawLine(); live(); });
    m.on('dragend', function () { var q = m.getLatLng().wrap(); st.pts[i] = [q.lat, q.lng]; if (adding) { drawn(); return; } if (end) { st.names[end === 'A' ? 0 : 1] = ''; reverse(end === 'A' ? 0 : 1); } update(); });
    m.on('click', function () { if (adding) { if (i === st.pts.length - 1) finish(); return; } if (end || Date.now() - pulled < 400) return; st.pts.splice(i, 1); markers(); update(); });
  });
  redrawLine();
}
function insert(e) { var best = 1, bd = Infinity, q = map.latLngToLayerPoint(e.latlng);
  for (var i = 1; i < st.pts.length; i++) { var dd = L.LineUtil.pointToSegmentDistance(q, map.latLngToLayerPoint(st.pts[i - 1]), map.latLngToLayerPoint(st.pts[i])); if (dd < bd) { bd = dd; best = i; } }
  st.pts.splice(best, 0, [e.latlng.lat, e.latlng.lng]); return best; }
/* mouse: press the line and pull it in one movement. Touch: a tap adds a point, which can then be dragged */
var pulling = null, pulled = 0;
hit.on('mousedown', function (e) { if (adding || st.pts.length >= MAXP || (e.originalEvent && e.originalEvent.button)) return; L.DomEvent.stop(e); map.dragging.disable(); pulling = insert(e); markers(); });
map.on('mousemove', function (e) { if (pulling === null) return; st.pts[pulling] = [e.latlng.lat, e.latlng.lng]; marks.eachLayer(function (m) { if (m.at === pulling) m.setLatLng(e.latlng); }); redrawLine(); live(); });
document.addEventListener('mouseup', function () { if (pulling === null) return; pulling = null; pulled = Date.now(); map.dragging.enable(); markers(); update(); });
hit.on('click', function (e) { L.DomEvent.stop(e); if (adding) { add(e.latlng); return; } if ( st.pts.length >= MAXP || Date.now() - pulled < 400) return; insert(e); markers(); update(); });
/* ---------------- drawing a route: any number of points up to MAXP, the design follows ---------------- */
var before = null, rubber = L.polyline([], { className: 'pa-rubber', weight: 3, interactive: false }).addTo(map);
function add(ll) { var q = ll.wrap(), n = st.pts.length;
  if (n && map.latLngToLayerPoint(q).distanceTo(map.latLngToLayerPoint(L.latLng(st.pts[n - 1]))) < 6) return;   /* the second half of a double press */
  if (n >= MAXP) { hint('That is the limit of ' + MAXP + ' points. Press Finish.'); return; }
  st.pts.push([q.lat, q.lng]); if (!n) reverse(0); drawn(); }
function drawn() { var n = st.pts.length; rubber.setLatLngs([]); markers(); $('paUndo').disabled = !n; $('paDone').disabled = n < 2;
  hint(!n ? 'Press the map where the water comes from.' : n === 1 ? 'Now press along the route, point by point.' : n + ' points, ' + kmt(length(st.pts)) + ' km. Keep going, or finish at the destination.');
  if (n > 1) live(); else { gen++; d = null; prof = null; sts.clearLayers(); $('paOut').hidden = true; msg(''); } }
function draw_on() { if (adding) return; before = st.pts.length > 1 ? { pts: st.pts, names: st.names } : null; gen++; adding = true; st.pts = []; st.names = ['', '']; names(); busy(false); $('paMap').classList.add('adding'); $('paBar').classList.add('on'); map.doubleClickZoom.disable(); drawn(); }
function draw_off() { if (adding) setTimeout(function () { if (!adding) map.doubleClickZoom.enable(); }, 400); adding = null; rubber.setLatLngs([]); $('paMap').classList.remove('adding'); $('paBar').classList.remove('on'); hint(''); }
function finish() { if (!adding || st.pts.length < 2) return; draw_off(); markers(); reverse(1); update(); }
function undo() { if (adding && st.pts.length) { st.pts.pop(); drawn(); } }
function cancel() { if (!adding) return; draw_off(); if (before) { st.pts = before.pts; st.names = before.names; names(); start(false); } else { st.pts = []; markers(); } }
$('paNew').onclick = draw_on; $('paDone').onclick = finish; $('paUndo').onclick = undo; $('paCancel').onclick = cancel;
map.on('click', function (e) { if (adding) add(e.latlng); });
map.on('mousemove', function (e) { if (adding && st.pts.length) rubber.setLatLngs([st.pts[st.pts.length - 1], e.latlng]); });
map.on('zoomend', function () { if (pulling === null && !document.querySelector('.leaflet-drag-target')) markers(); });
map.on('mouseout', function () { rubber.setLatLngs([]); });
document.addEventListener('keydown', function (e) { if (!adding || /INPUT|SELECT|TEXTAREA|BUTTON/.test(e.target.tagName)) return; if (e.key === 'Enter') finish(); else if (e.key === 'Escape') cancel(); else if (e.key === 'Backspace') { e.preventDefault(); undo(); } });
function hint(t) { $('paHint').textContent = t; $('paBar').hidden = !t; }
function start(fit) { draw_off(); if (fit) fitRoute(); markers(); update(); }
function fitRoute() { var wide = $('paMap').clientWidth > 900; map.fitBounds(L.latLngBounds(st.pts).pad(0.12), { paddingTopLeft: [wide ? 370 : 30, 40], paddingBottomRight: [40, 40], maxZoom: 13 }); }

/* ---------------- place names ---------------- */
var last = 0;
var asked = {};   /* one request a second at most, each question asked once, only when the visitor searches or moves an end */
function geo(path) { if (asked[path]) return asked[path]; var w = Math.max(0, last + 1100 - Date.now()); last = Date.now() + w;
  return asked[path] = new Promise(function (r) { setTimeout(r, w); }).then(function () { return fetch(GEO + path); }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).catch(function (e) { delete asked[path]; throw e; }); }
function short(r) { var a = r.address || {}; return a.city || a.town || a.village || a.municipality || a.county || ''; }
function reverse(i) { var p = st.pts[i ? st.pts.length - 1 : 0], key = p.join(); geo('reverse?format=jsonv2&zoom=10&accept-language=en&lat=' + p[0].toFixed(4) + '&lon=' + p[1].toFixed(4)).then(function (r) { var q = st.pts[i ? st.pts.length - 1 : 0]; if (!q || q.join() !== key) return; st.names[i] = short(r); names(); result(); hash(); }).catch(function () {}); names(); }
function names() { $('paFrom').value = st.names[0]; $('paTo').value = st.names[1]; }
function nm(i) { return st.names[i] || (i ? 'point B' : 'point A'); }
$('paFind').onsubmit = function (e) { e.preventDefault(); var v = [$('paFrom').value.trim(), $('paTo').value.trim()], jobs = [];
  v.forEach(function (t, i) { if (t && t !== st.names[i]) jobs.push(geo('search?format=jsonv2&limit=1&addressdetails=1&accept-language=en&q=' + encodeURIComponent(t)).then(function (r) { if (!r.length) throw t; return [i, [+r[0].lat, +r[0].lon], t]; })); });
  if (!jobs.length) return; msg('Looking for the place&hellip;');
  Promise.all(jobs).then(function (rs) { var a = st.pts[0], b = st.pts[st.pts.length - 1]; rs.forEach(function (r) { if (r[0]) b = r[1]; else a = r[1]; st.names[r[0]] = r[2]; });
    if (!a || !b || a === b) { msg('Give both places.'); return; } st.pts = [a, b]; msg(''); names(); start(true); }).catch(function (t) { msg(typeof t === 'string' ? 'No place found for &ldquo;' + esc(t) + '&rdquo;. Try adding the country.' : 'The place search did not answer. Press the map instead.'); }); };
function msg(t) { $('paMsg').innerHTML = t; $('paMsg').hidden = !t; if ($('paAgain')) $('paAgain').onclick = function () { msg(''); run(); }; }

/* ---------------- design ---------------- */
var timer;
function update() { clearTimeout(timer); hash(); timer = setTimeout(run, 120); }
function run() {
  if (st.pts.length < 2) return; var g = ++gen, L0 = length(st.pts); busy(true);
  if (L0 < 500) return fail('The two points are less than 500 m apart. Move them further.');
  if (L0 > 1500000) return fail('This route is over 1,500 km. Choose two places closer together.');
  var pts = st.pts.slice(), b = bundled(), good = false, end = function (p) { if (g !== gen) return; prof = p; compute(); shade(); if (d && window.gtag) gtag('event', 'anywhere_design', { km: Math.round(d.L / 1000), stations: d.stations }); };
  var lost = function () { if (g !== gen) return; var t = ' <button type="button" class="yp-link" id="paAgain">Try again</button>'; if (good) { busy(false); shade(); power(g); msg('Only coarse ground levels arrived, so this is a rough first look.' + t); } else fail('The ground levels did not arrive, probably because of a slow connection.' + t); };
  if (b) { b.then(end).catch(lost); return; }
  /* a first look from a few coarse tiles, then the same route on the fine ones */
  d = null; $('paBusy').innerHTML = 'Reading the ground&hellip;';
  ground(pts, true).then(function (p) { if (g !== gen) return; prof = p; compute(true); if (d) { good = true; $('paBusy').hidden = false; $('paBusy').innerHTML = 'First look ready. Reading finer ground&hellip;'; } }).catch(function () {}).then(function () { if (g === gen) return ground(pts).then(end); }).catch(lost);
}
/* the examples carry their own ground levels, so the first design needs no download */
var ready = fetch('pipeline-anywhere-examples.json?v=1').then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; });
function key(p) { return p.map(function (q) { return q[0].toFixed(4) + ',' + q[1].toFixed(4); }).join(';'); }
function bundled() { var k = key(st.pts), pts = st.pts; if (!EX.some(function (e) { return key([[e[1], e[2]], [e[4], e[5]]]) === k; })) return null;
  return ready.then(function (o) { var g = o[k]; if (!g) return ground(pts); var ll = samples(pts); if (ll.length !== g.length) return ground(pts); return { x: ll.map(function (q) { return q[2]; }), g: g, ll: ll, sea: 0, step: ll[1][2] }; }); }
/* while the line is moving: ground, design and section follow; the power failure is worked out when it stops */
var going = false, more = false;
function live() { if (going) { more = true; return; } if (st.pts.length < 2) return; var L0 = length(st.pts); if (L0 < 500 || L0 > 1500000) return; going = true; var g = ++gen;
  ground(st.pts.slice(), true).then(function (p) { if (g === gen) { prof = p; compute(true); } }).catch(function () {}).then(function () { setTimeout(function () { going = false; if (more) { more = false; if (adding || pulling !== null || document.querySelector('.leaflet-drag-target')) live(); } }, 60); }); }
function fail(t) { busy(false); shade(); d = null; msg(t); $('paOut').hidden = true; sts.clearLayers(); }
function busy(b) { $('paOut').classList.toggle('busy', b); $('paBusy').hidden = !b; }
function compute(moving) {
  if (!prof) return; var g = moving ? gen : ++gen; d = C.design(prof, { Q: st.people * st.lpd / 86400000, pn: st.pn, dn: st.dn, price: st.price }); surge = [];
  if (!d) return fail(st.pn || st.dn ? 'No workable design with this pipe on this ground. Set the pipe to automatic, or bend the route around the steepest part.' : 'The ground is too steep for one pipeline here. Press the line and drag it around the steepest part.');
  msg(prof.sea > 1000 ? 'About ' + n0(prof.sea / 1000) + ' km of this line is below sea level, probably in the sea. A marine pipeline is a different design: drag the line onto land.' : '');
  busy(false); $('paOut').hidden = false; $('paProj').hidden = $('paSurge').hidden = !largest(); $('paSurgeNote').hidden = true; $('paStep').textContent = 'Ground read every ' + n0(prof.step) + ' m along the line.'; result(); section(); stations(); if (!moving) power(g);
}
function big(kw) { return kw >= 1000 ? n1(kw / 1000) + ' MW' : n0(kw) + ' kW'; }
function money(v) { return v >= 1e6 ? '$' + n1(v / 1e6) + ' million' : '$' + n0(Math.round(v / 1000) * 1000); }
function kmt(m) { return m < 50 ? '0' : m < 20000 ? n1(m / 1000) : n0(m / 1000); }
function people(p) { return NumberFmt(p); } function NumberFmt(v) { return new Intl.NumberFormat('en-US').format(v); }
function result() {
  if (!d) return; var bl = (d.lines > 1 ? d.lines + ' parallel pipes' : 'one pipe') + ' of DN' + d.dn;
  $('paTitle').innerHTML = esc(nm(0)) + ' to ' + esc(nm(1));
  $('paSay').innerHTML = 'Water for <b>' + people(st.people) + '</b> people over <b>' + kmt(d.L) + '&nbsp;km</b> needs <b>' + bl + '</b>' +
    (d.stations ? ', <b>' + d.stations + (d.stations > 1 ? ' pumping stations' : ' pumping station') + '</b> and <b>' + big(d.kW) + '</b> of electricity, day and night.' : ' and no pumps. It runs there by gravity.');
  var hiMid = d.hi.g - Math.max(prof.g[0], prof.g[prof.g.length - 1]);
  $('paWhy').innerHTML = hiMid > 20 ? 'The ground peaks at ' + n0(d.hi.g) + ' m, ' + n0(hiMid) + ' m above the higher end, at ' + Y.sta(d.hi.x) + '. The water has to be lifted over it. Bend the line around the high ground and watch the pumping change.' :
    d.spareKW > 50 ? 'Falling ground gives back some head: turbines could recover about ' + big(d.spareKW) + '.' : '';
  if (hiMid > 20 && d.spareKW > 50) $('paWhy').innerHTML += ' On the way down, turbines could recover about ' + big(d.spareKW) + '.';
  var c = [[kmt(d.L) + ' km', 'length'], ['DN' + d.dn + ' PN' + d.pn, (d.steel ? 'steel' : 'ductile iron') + (d.lines > 1 ? ', ' + d.lines + ' pipes' : '')], [n0(d.Q * 86400) + ' m&sup3;/day', n2(d.v) + ' m/s in the pipe'],
    [n0(d.H) + ' m', 'total pumping head'], [n2(d.perM3) + ' kWh/m&sup3;', 'to move the water'], [money(d.costYear), 'electricity a year at $' + st.price + '/kWh']];
  $('paChips').innerHTML = c.map(function (r) { return '<div><b>' + r[0] + '</b><span>' + r[1] + '</span></div>'; }).join('');
  document.title = num(esc(nm(0)) + ' to ' + esc(nm(1))) + ': Pipeline Anywhere | Mohamed Abokhatwa';
}

/* ---------------- long section ---------------- */
var geom = null;
function heads(r) { return [r.W0 + r.H, r.pumped ? r.W1 : r.W0 - d.S * r.L]; }
function section() { draw(); }
function draw() {
  if (!d) return; var el = $('paSec'), W = Math.max(320, el.clientWidth), H = W < 600 ? 300 : 380, ml = W < 600 ? 44 : 58, mr = 16, mt = 26, mb = 42, i, s = [];
  var y1 = -Infinity, y0 = Infinity; prof.g.forEach(function (g) { y0 = Math.min(y0, g); y1 = Math.max(y1, g); }); d.reaches.forEach(function (r) { y1 = Math.max(y1, heads(r)[0]); });
  if (view === 'trip') surge.forEach(function (t) { if (t.r) t.r.pmax.forEach(function (p, j) { y1 = Math.max(y1, t.z0 + t.r.z[j] + Math.min(p, d.allow * 1.3)); }); });
  var pad = Math.max(8, (y1 - y0) * 0.06); y1 += pad; y0 -= pad;
  var X = function (v) { return ml + (W - ml - mr) * v / d.L; }, Yy = function (v) { return mt + (H - mt - mb) * (1 - (v - y0) / (y1 - y0)); }, f = function (v) { return v.toFixed(1); };
  var step = function (r, n) { var q = r / n, m = Math.pow(10, Math.floor(Math.log10(q))), k = q / m; return (k < 1.5 ? 1 : k < 3.5 ? 2 : k < 7.5 ? 5 : 10) * m; };
  var dy = step(y1 - y0, 5), dx = step(d.L / 1000, W < 600 ? 4 : 8);
  for (i = Math.ceil(y0 / dy) * dy; i <= y1; i += dy) s.push('<line class="yc-grid" x1="' + ml + '" x2="' + (W - mr) + '" y1="' + f(Yy(i)) + '" y2="' + f(Yy(i)) + '"/><text class="yc-tick" x="' + (ml - 7) + '" y="' + f(Yy(i) + 3.5) + '" text-anchor="end">' + num(n0(i)) + '</text>');
  for (i = 0; i <= d.L / 1000 + 1e-9; i += dx) s.push('<text class="yc-tick" x="' + f(X(i * 1000)) + '" y="' + (H - mb + 17) + '" text-anchor="middle">' + Math.round(i * 100) / 100 + '</text>');
  s.push('<text class="yc-lab" x="' + (ml + W - mr) / 2 + '" y="' + (H - 6) + '" text-anchor="middle">Distance, km</text><text class="yc-lab" x="' + (ml - 40 > 4 ? ml - 40 : 4) + '" y="14">Level, m</text>');
  var gp = prof.x.map(function (x, k) { return f(X(x)) + ',' + f(Yy(prof.g[k])); }).join(' ');
  s.push('<polygon class="pa-ground" points="' + f(X(0)) + ',' + (H - mb) + ' ' + gp + ' ' + f(X(d.L)) + ',' + (H - mb) + '"/><polyline class="yc-pipe" points="' + gp + '"/>');
  if (view === 'trip') surge.forEach(function (t) { if (!t.r) return; var up = [], lo = [], cv = '';
    t.r.x.forEach(function (x, j) { var z = t.z0 + t.r.z[j], px = X(t.reach.x0 + x); up.push(f(px) + ',' + f(Yy(Math.min(y1, z + t.r.pmax[j])))); lo.push(f(px) + ',' + f(Yy(Math.max(y0, z + Math.max(Y.HV, t.r.pmin[j]))))); });
    s.push('<polygon class="pa-band" points="' + up.join(' ') + ' ' + lo.slice().reverse().join(' ') + '"/><polyline class="yc-max" points="' + up.join(' ') + '"/><polyline class="yc-min" points="' + lo.join(' ') + '"/>' + cv); });
  d.reaches.forEach(function (r, k) { var h = heads(r), xa = X(r.x0), xb = X(r.x1), g0 = prof.g[r.a];
    s.push('<line class="pa-hgl' + (view === 'trip' ? ' dim' : '') + '" x1="' + f(xa) + '" x2="' + f(xb) + '" y1="' + f(Yy(h[0])) + '" y2="' + f(Yy(h[1])) + '"/>');
    if (r.pumped) s.push('<line class="pa-lift" x1="' + f(xa) + '" x2="' + f(xa) + '" y1="' + f(Yy(g0)) + '" y2="' + f(Yy(h[0])) + '"/>');
    s.push(r.pumped ? '<g class="pa-ps"><circle cx="' + f(xa) + '" cy="' + f(Yy(g0)) + '" r="8"/><path d="M' + f(xa - 3) + ' ' + f(Yy(g0) - 4) + 'l7 4l-7 4z"/></g>' : k ? '<rect class="pa-tk" x="' + f(xa - 5) + '" y="' + f(Yy(g0) - 9) + '" width="10" height="9"/>' : ''); });
  s.push('<rect class="pa-tk" x="' + f(X(d.L) - 9) + '" y="' + f(Yy(prof.g[prof.g.length - 1]) - 9) + '" width="10" height="9"/><g id="paCross" style="display:none"><line class="yc-play" y1="' + mt + '" y2="' + (H - mb) + '"/><circle r="4.5" class="yc-dot"/></g>');
  el.setAttribute('viewBox', '0 0 ' + W + ' ' + H); el.setAttribute('height', H); el.innerHTML = s.join(''); geom = { X: X, Y: Yy, W: W, ml: ml, mr: mr };
  $('paLeg').innerHTML = view === 'trip' ? '<span><i class="lg-max"></i>highest head after the power fails</span><span><i class="lg-min"></i>lowest head</span><span><i class="lg-dash"></i>head while running</span>' : '<span><i class="lg-pipe"></i>ground</span><span><i class="lg-hgl"></i>head while running</span><span><i class="lg-ps"></i>pumping station</span><span><i class="lg-tk"></i>tank</span>';
}
function probe(ev) {
  if (!d || !geom) return; var b = $('paSec').getBoundingClientRect(), x = ((ev.clientX - b.left) * geom.W / b.width - geom.ml) / (geom.W - geom.ml - geom.mr) * d.L; x = Math.max(0, Math.min(d.L, x));
  var i = Math.min(prof.x.length - 1, Math.round(x / prof.step)), p = prof.ll[i], r = d.reaches.filter(function (q) { return x >= q.x0 && x <= q.x1; })[0], h = heads(r), hh = h[0] + (h[1] - h[0]) * (prof.x[i] - r.x0) / r.L, c = $('paCross');
  c.style.display = ''; c.firstChild.setAttribute('x1', geom.X(prof.x[i])); c.firstChild.setAttribute('x2', geom.X(prof.x[i])); c.lastChild.setAttribute('cx', geom.X(prof.x[i])); c.lastChild.setAttribute('cy', geom.Y(prof.g[i]));
  $('paRead').innerHTML = Y.sta(prof.x[i]) + ' &middot; ground ' + n0(prof.g[i]) + ' m &middot; pressure while running ' + n0(Math.max(0, hh - prof.g[i] + C.A.cover)) + ' m (' + n1(Math.max(0, hh - prof.g[i] + C.A.cover) * C.BAR) + ' bar)';
  cur.setLatLng([p[0], p[1]]).addTo(map);
}
$('paSec').addEventListener('pointermove', probe); $('paSec').addEventListener('pointerdown', probe);
$('paSec').addEventListener('pointerleave', function () { var c = $('paCross'); if (c) c.style.display = 'none'; cur.remove(); $('paRead').textContent = 'Move along the section to read any point and see it on the map.'; });

/* ---------------- stations and the power failure ---------------- */
function stations() {
  sts.clearLayers(); var n = 0;
  d.reaches.forEach(function (r) { var p = prof.ll[r.a]; if (r.pumped) { n++; r.no = n; L.marker([p[0], p[1]], { icon: L.divIcon({ className: 'pa-st', html: n, iconSize: [22, 22] }), interactive: false, keyboard: false, zIndexOffset: 200 }).addTo(sts); } });
  table();
}
/* one vessel up to 200 m3, then two or three equal ones; above that the total is given and the levels have to be surveyed */
function vessels(v) { var each = d.lines > 1 ? ' on each pipe' : '', n = Math.ceil(v.V / 200 - 1e-9), one, s;
  if (v.V && n <= 3) { one = v.V / n; s = one < 10 ? 0.5 : one < 50 ? 1 : 5; one = Math.ceil(one / s - 1e-9) * s; return (n > 1 ? n + ' vessels of ' : '1 vessel of ') + (one % 1 ? n1(one) : n0(one)) + ' m&sup3;' + each; }
  return (v.V ? 'about ' + n0(v.V) + ' m&sup3; in total' : v.error ? 'not sized' : 'more than 1,000 m&sup3; in total') + each + ': accurate levels need to be considered'; }
function table() {
  var h = '<thead><tr><th>From</th><th>Reach</th><th>Lift</th><th>Power</th><th>If the power fails</th><th>Surge vessel</th></tr></thead><tbody>';
  d.reaches.forEach(function (r) { var t = surge.filter(function (q) { return q.reach === r; })[0], a = '<td data-l="If the power fails">', b = '<td data-l="Surge vessel">';
    if (!r.pumped) { a += 'flows by gravity'; b += '&ndash;'; }
    else if (!t || !t.r) { a += t && t.err ? 'not solved' : '<i class="pa-w">calculating</i>'; b += t && t.err ? '&ndash;' : '<i class="pa-w">waiting</i>'; }
    else { var over = t.r.max > d.allow + 0.5, cav = t.r.min <= Y.HV + 0.05;
      a += cav || over ? '<b class="bad">' + (cav ? 'the water column separates' : '') + (cav && over ? ', ' : '') + (over ? n0(t.r.max - d.allow) + ' m above the pipe rating' : '') + '</b>' : t.r.min < 3 ? 'falls to ' + n1(t.r.min) + ' m' : '<b class="ok">stays within limits</b>';
      b += !t.v ? '<i class="pa-w">sizing</i>' : t.v.none ? 'not needed' : vessels(t.v); }
    h += '<tr><td data-l="From">' + (r.pumped ? '<em>' + r.no + '</em> Pumps' : r.a ? 'Tank' : 'Source') + ' at ' + kmt(r.x0) + ' km</td><td data-l="Reach">' + kmt(r.L) + ' km</td><td data-l="Lift">' + (r.pumped ? n0(r.H) + ' m' : '&ndash;') + '</td><td data-l="Power">' + (r.pumped ? big(r.kW) : '&ndash;') + '</td>' + a + '</td>' + b + '</td></tr>'; });
  $('paTable').innerHTML = h + '</tbody>';
  var done = surge.filter(function (t) { return t.r; }), bad = done.filter(function (t) { return t.r.min <= Y.HV + 0.05 || t.r.max > d.allow + 0.5; }).length;
  $('paTrip').innerHTML = !d.stations ? 'No pumps, so no pump trip. Closing a valve too fast is the event to check on a gravity main.' : done.length < d.stations ? 'Failing the power at every station, one after the other&hellip;' :
    bad ? 'With no protection, ' + (bad === d.stations ? (bad === 1 ? 'the pumped section' : 'every pumped section') : bad + ' of the ' + d.stations + ' pumped sections') + ' would break the limits when the power fails. This is why surge protection belongs in the first cost estimate.' : 'Every pumped section stays within the pipe rating when the power fails.';
}
var vw = null;
function power(g) {
  if (vw) { vw.terminate(); vw = null; }
  var list = d.reaches.filter(function (r) { return r.pumped; }), k = 0, dd = d, pp = prof;
  var next = function () { if (g !== gen || k >= list.length) return; var r = list[k++], z0 = pp.g[r.a] - C.A.cover, m = C.main(pp, dd, r, z0), P = Y.toP(m), t = { reach: r, z0: z0, m: m }; surge.push(t);
    Y.job(P, { T: Math.min(1200, Math.max(60, 14 * P.L / P.a)), watch: [0] }).then(function (o) { if (g !== gen) return; t.r = o; table(); if (view === 'trip') draw(); next();
      if (o.min >= 3 && o.max <= m.allow) { t.v = { none: true }; table(); return; }
      if (!vw) { vw = new Worker('vessel-worker.js?v=3'); vw.onmessage = function (e) { if (g !== gen) return; var q = surge[e.data.id]; if (q) { q.v = e.data.r; table(); } }; }
      vw.postMessage({ id: surge.indexOf(t), i: { P: P, pmin: 3, pmax: m.allow, tmax: P.L > 60000 ? 3600 : 0 } });
    }).catch(function () { if (g !== gen) return; t.err = true; table(); next(); }); };
  next();
}
[['run', 'paRun'], ['trip', 'paFail']].forEach(function (v) { $(v[1]).onclick = function () { view = v[0]; $('paRun').setAttribute('aria-pressed', view === 'run'); $('paFail').setAttribute('aria-pressed', view === 'trip'); draw(); }; });

/* ---------------- controls ---------------- */
function r2(v) { var m = Math.pow(10, Math.floor(Math.log10(v)) - 1); return Math.round(v / m) * m; }
function flowText() { $('paPeople').textContent = people(st.people); $('paFlow').innerHTML = n0(st.people * st.lpd / 1000) + ' m&sup3;/day'; $('paSl').value = Math.log10(st.people); $('paSl').setAttribute('aria-valuetext', people(st.people) + ' people'); }
$('paSl').oninput = function () { st.people = r2(Math.pow(10, +this.value)); flowText(); hash(); clearTimeout(timer); timer = setTimeout(function () { if (prof) compute(); }, 60); };
function opt(id, key, lo, hi) { $(id).onchange = function () { var v = +this.value; if (this.tagName !== 'SELECT' && !(v >= lo && v <= hi)) { this.value = st[key]; return; } st[key] = v; flowText(); hash(); if (prof) compute(); }; }
opt('paLpd', 'lpd', 10, 2000); opt('paPrice', 'price', 0.001, 2); opt('paPn', 'pn'); opt('paDn', 'dn');
$('paDn').innerHTML = '<option value="0">Automatic</option>' + C.DNS.map(function (v) { return '<option value="' + v + '">DN' + v + '</option>'; }).join('');
$('paPn').innerHTML = '<option value="0">Automatic</option>' + C.CLASSES.map(function (v) { return '<option value="' + v + '">PN' + v + '</option>'; }).join('');
$('paEx').innerHTML = EX.map(function (e, i) { return '<button type="button" data-i="' + i + '">' + e[0] + ' to ' + e[3] + '</button>'; }).join('');
$('paEx').onclick = function (e) { var x = EX[e.target.getAttribute('data-i')]; if (x) example(x); };
function example(x) { st.pts = [[x[1], x[2]], [x[4], x[5]]]; st.names = [x[0], x[3]]; st.people = x[6]; flowText(); names(); start(true); }

/* ---------------- share, save, hand over ---------------- */
function link() { var q = ['r=' + st.pts.map(function (p) { return p[0].toFixed(4) + ',' + p[1].toFixed(4); }).join(';'), 'p=' + st.people, 'n=' + st.names.map(encodeURIComponent).join('|')]; if (st.lpd !== 250) q.push('l=' + st.lpd); if (st.price !== 0.08) q.push('e=' + st.price); if (st.pn) q.push('pn=' + st.pn); if (st.dn) q.push('dn=' + st.dn); return '#' + q.join('&'); }
function hash() { if (st.pts.length > 1) try { history.replaceState(null, '', link()); } catch (e) {} }
function parse() { var o = {}; location.hash.slice(1).split('&').forEach(function (p) { var i = p.indexOf('='); if (i > 0) o[p.slice(0, i)] = p.slice(i + 1); }); if (!o.r) return false;
  var pts = o.r.split(';').slice(0, MAXP).map(function (s) { return s.split(',').map(Number); }).filter(function (p) { return p.length === 2 && Math.abs(p[0]) <= 84 && Math.abs(p[1]) <= 180; }); if (pts.length < 2) return false;
  var n = function (v, lo, hi, z) { v = +v; return v >= lo && v <= hi ? v : z; }, dec = function (s) { try { return decodeURIComponent(s || '').slice(0, 60); } catch (e) { return ''; } }, nn = (o.n || '').split('|');
  st.pts = pts; st.names = [dec(nn[0]), dec(nn[1])]; st.people = n(o.p, 1000, 1e7, 1e6); st.lpd = n(o.l, 10, 2000, 250); st.price = n(o.e, 0.001, 2, 0.08); st.pn = C.CLASSES.indexOf(+o.pn) >= 0 ? +o.pn : 0; st.dn = C.DNS.indexOf(+o.dn) >= 0 ? +o.dn : 0; return true; }
function said(b, t) { var o = b.textContent; b.textContent = t; setTimeout(function () { b.textContent = o; }, 1800); }
$('paShare').onclick = function () { var b = this; hash(); if (navigator.share && matchMedia('(pointer:coarse)').matches) navigator.share({ title: document.title, url: location.href }).catch(function () {}); else navigator.clipboard.writeText(location.href).then(function () { said(b, 'Link copied'); }, function () { window.prompt('Copy this link', location.href); }); };
function file(name, blob) { var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000); }
function slug() { return (nm(0) + ' to ' + nm(1)).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'pipeline'; }
$('paCheck').onclick = function () { if (!d) return; hash(); var t = function (i) { return $(i).textContent.replace(/\s+/g, ' ').trim(); }; try { sessionStorage.setItem('yp-check-v1', JSON.stringify({ kind: 'pipeline', from: 'Pipeline Anywhere', text: t('paTitle') + '\n' + t('paSay') + '\n' + Array.prototype.map.call($('paChips').children, function (c) { return '- ' + c.lastChild.textContent + ': ' + c.firstChild.textContent; }).join('\n') + '\n' + location.href })); } catch (e) {} };
$('paPic').onclick = function () { if (!d) return; var c = document.createElement('canvas'), W = c.width = 1200, H = c.height = 630, g = c.getContext('2d'), k, F = "'IBM Plex Sans',sans-serif";
  g.fillStyle = '#edf0ef'; g.fillRect(0, 0, W, H); g.fillStyle = '#0c1513'; g.font = "700 50px Archivo," + F; var t = nm(0) + ' to ' + nm(1); while (g.measureText(t).width > W - 120 && t.length > 10) t = t.slice(0, -2).trim() + '\u2026'; g.fillText(t, 60, 92);
  g.font = '24px ' + F; g.fillStyle = '#495652'; g.fillText('A first pipeline design: water for ' + people(st.people) + ' people', 60, 132);
  var y0 = Math.min.apply(null, prof.g), y1 = Math.max.apply(null, prof.g.concat(d.reaches.map(function (r) { return heads(r)[0]; }))), X = function (x) { return 60 + 1080 * x / d.L; }, Yy = function (y) { return 440 - 260 * (y - y0) / Math.max(20, y1 - y0); };
  g.beginPath(); g.moveTo(X(0), 462); prof.x.forEach(function (x, i) { g.lineTo(X(x), Yy(prof.g[i])); }); g.lineTo(X(d.L), 462); g.closePath(); g.fillStyle = '#cfd8d5'; g.fill();
  g.beginPath(); prof.x.forEach(function (x, i) { g[i ? 'lineTo' : 'moveTo'](X(x), Yy(prof.g[i])); }); g.lineWidth = 3; g.strokeStyle = '#0c1513'; g.stroke();
  d.reaches.forEach(function (r) { var h = heads(r); g.beginPath(); if (r.pumped) { g.moveTo(X(r.x0), Yy(prof.g[r.a])); g.lineTo(X(r.x0), Yy(h[0])); } else g.moveTo(X(r.x0), Yy(h[0])); g.lineTo(X(r.x1), Yy(h[1])); g.lineWidth = 3; g.strokeStyle = '#085f53'; g.stroke(); });
  d.reaches.forEach(function (r) { if (!r.pumped) return; g.beginPath(); g.arc(X(r.x0), Yy(prof.g[r.a]), 9, 0, 7); g.fillStyle = '#964904'; g.fill(); });
  var ch = [[kmt(d.L) + ' km', 'length'], ['DN' + d.dn + (d.lines > 1 ? ' x ' + d.lines : ''), d.steel ? 'steel' : 'ductile iron'], [String(d.stations), d.stations === 1 ? 'pumping station' : 'pumping stations'], [big(d.kW), 'day and night'], [num(n2(d.perM3)) + ' kWh', 'per m\u00b3 of water']];
  for (k = 0; k < 5; k++) { g.fillStyle = '#0c1513'; g.font = "600 32px 'IBM Plex Mono',monospace"; g.fillText(num(ch[k][0]), 60 + k * 222, 526); g.fillStyle = '#495652'; g.font = '19px ' + F; g.fillText(ch[k][1], 60 + k * 222, 554); }
  g.font = '18px ' + F; g.fillStyle = '#566360'; g.fillText('abokhatwa.com/pipeline-anywhere.html   |   Mohamed Abokhatwa   |   first estimate only, ground from open data', 60, 602);
  c.toBlob(function (b) { file(slug() + '.png', b); }); };
$('paCsv').onclick = function () { if (!d) return; file(slug() + '-levels.csv', new Blob(['station_m,ground_m,pipe_m,latitude,longitude\n' + prof.x.map(function (x, i) { return Math.round(x) + ',' + prof.g[i].toFixed(1) + ',' + (prof.g[i] - C.A.cover).toFixed(1) + ',' + prof.ll[i][0].toFixed(5) + ',' + prof.ll[i][1].toFixed(5); }).join('\n') + '\n'], { type: 'text/csv' })); };
function largest() { return d.reaches.filter(function (r) { return r.pumped && r.L >= 300 && r.L <= 60000; }).sort(function (a, b) { return b.kW - a.kW; })[0]; }
$('paSurge').onclick = function () { var b = this, r = d && largest(); if (!r) return; var m = C.main(prof, d, r, 0), t = m.prof.map(function (p) { return p[0] + '\t' + p[1] + '\t' + m.dn; }).join('\n');
  $('paSurgeNote').innerHTML = 'Station ' + r.no + ' is copied, ' + m.prof.length + ' points over ' + kmt(r.L) + ' km. In <a href="https://surgespace.engspace.app" target="_blank" rel="noopener">SurgeSpace</a> open Import, choose Long-section profile, clear the box and paste. Then enter: pump station upstream, flow ' + n0(m.q) + ' L/s, sump level ' + n1(m.sump) + ' m, delivery level ' + n1(m.res) + ' m, wave speed ' + n0(m.a) + ' m/s, roughness ' + m.eps + ' mm, pipe class ' + n0(m.allow) + ' m.';
  $('paSurgeNote').hidden = false; navigator.clipboard.writeText(t).then(function () { said(b, 'Copied'); }, function () { window.prompt('Copy these rows', t); }); };
$('paProj').onclick = function () { if (!d) return; var p = largest(); if (!p) return;
  var get = function (k, z) { try { return JSON.parse(localStorage.getItem(k)) || z; } catch (e) { return z; } }, put = function (k, v) { localStorage.setItem(k, JSON.stringify(v)); }, all = get('yp-projects-v1', {}), old = get('yp-main-v1', null), info = get('yp-project-v1', null), now = Date.now().toString(36), day = new Date().toISOString().slice(0, 10);
  try { if (old && JSON.stringify(old) !== JSON.stringify(Y.DEF)) { info = info || { id: 'q' + now, rev: 'A', date: day }; all[info.id] = { name: old.name || 'Untitled pipeline', main: old, info: info, calcs: get('yp-calcs-v1', []), at: new Date().toISOString() }; put('yp-projects-v1', all); }   /* keep the project that was open */
    var m = C.main(prof, d, p, 0); m.name = (nm(0) + ' to ' + nm(1) + ', station ' + p.no).slice(0, 60); put('yp-main-v1', m); put('yp-project-v1', { id: 'p' + now, rev: 'A', date: day }); put('yp-calcs-v1', []); location.href = 'my-project.html'; } catch (e) { msg('This browser did not let the page save the project.'); } };

var rs; window.addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(draw, 150); });
if (parse()) { flowText(); names(); $('paLpd').value = st.lpd; $('paPrice').value = st.price; $('paPn').value = st.pn; $('paDn').value = st.dn; start(true); } else example(EX[0]);
window.addEventListener('hashchange', function () { if (location.hash !== link() && parse()) { flowText(); names(); start(true); } });
window.PA = { state: st, get design() { return d; }, get profile() { return prof; }, get surge() { return surge; }, ground: ground, key: key, examples: EX };
})();
