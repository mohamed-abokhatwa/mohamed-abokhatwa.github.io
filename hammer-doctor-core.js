/* hammer-doctor-core.js: reads a Bentley HAMMER model (.wtg.sqlite) and its output log (.hut), and checks them.
   Pure calculation, no page and no network: runs in the page and in Node (scripts/test_doctor.js).
   HAMMER keeps feet, cubic feet a second and lb.ft2 in the model file; everything here is in SI. */
(function (root) {
'use strict';
var FT = 0.3048, CFS = 0.028316846592, LBFT2 = 0.0421401101, G = 9.80665;

/* ---------------- a small reader for SQLite files ---------------- */
function DB(buf) {
  var u = new Uint8Array(buf), v = new DataView(buf), dec;
  if (u.length < 512 || String.fromCharCode.apply(null, u.subarray(0, 15)) !== 'SQLite format 3') throw new Error('This is not a HAMMER model file. Choose the file that ends in .wtg.sqlite.');
  var ps = v.getUint16(16); if (ps === 1) ps = 65536; var use = ps - u[20], enc = v.getUint32(56);
  dec = new TextDecoder(enc === 2 ? 'utf-16le' : enc === 3 ? 'utf-16be' : 'utf-8');
  var pos = 0;
  function vi() { var r = 0; for (var i = 0; i < 8; i++) { var b = u[pos++]; r = r * 128 + (b & 127); if (b < 128) return r; } return r * 256 + u[pos++]; }
  function payload(P, X) {   /* the bytes of one row, following overflow pages */
    if (P <= X) return u.subarray(pos, pos + P);
    var M = ((use - 12) * 32 / 255 | 0) - 23, K = M + (P - M) % (use - 4), n = K <= X ? K : M, out = new Uint8Array(P), at = n, next = v.getUint32(pos + n); out.set(u.subarray(pos, pos + n));
    while (next && at < P) { var o = (next - 1) * ps, t = Math.min(use - 4, P - at); if (o + 4 + t > u.length) throw new Error('The model file is cut short.'); out.set(u.subarray(o + 4, o + 4 + t), at); at += t; next = v.getUint32(o); }
    return out;
  }
  function record(b, id) {
    var p = 0, d = new DataView(b.buffer, b.byteOffset, b.length), rv = function () { var r = 0, c; do { c = b[p++]; r = r * 128 + (c & 127); } while (c > 127); return r; }, h = rv(), T = [], out = [];
    while (p < h) T.push(rv()); p = h;
    T.forEach(function (t) { var n, x = null;
      if (t >= 12) { n = (t - (t % 2 ? 13 : 12)) / 2; x = b.subarray(p, p + n); if (t % 2) x = dec.decode(x); p += n; }
      else if (t === 7) { x = d.getFloat64(p); p += 8; } else if (t === 8) x = 0; else if (t === 9) x = 1;
      else if (t) { n = [0, 1, 2, 3, 4, 6, 8][t]; x = d.getInt8(p); for (var i = 1; i < n; i++) x = x * 256 + b[p + i]; p += n; }
      out.push(x); });
    return out;
  }
  function walk(page, f) {
    var o = (page - 1) * ps, h = o + (page === 1 ? 100 : 0), k = u[h], n = v.getUint16(h + 3), i;
    if (k === 5) { for (i = 0; i < n; i++) walk(v.getUint32(o + v.getUint16(h + 12 + 2 * i)), f); walk(v.getUint32(h + 8), f); }
    else if (k === 13) for (i = 0; i < n; i++) { pos = o + v.getUint16(h + 8 + 2 * i); var P = vi(), id = vi(); f(record(payload(P, use - 35)), id); }
    else throw new Error('The model file has a part that cannot be read.');
  }
  var S = {};
  walk(1, function (r) { if (r[0] === 'table') S[r[1]] = { page: r[3], sql: r[4] }; });
  function columns(sql) {
    var s = sql.slice(sql.indexOf('(') + 1, sql.lastIndexOf(')')), d = 0, a = 0, out = [], q = '';
    for (var i = 0; i <= s.length; i++) { var c = s[i];
      if (q) { if (c === q) q = ''; continue; } if (c === "'" || c === '"' || c === '`') { q = c; continue; }
      if (c === '(') d++; else if (c === ')') d--; else if ((c === ',' && !d) || i === s.length) { out.push(s.slice(a, i).trim()); a = i + 1; } }
    return out.filter(function (x) { return x && !/^(CONSTRAINT|PRIMARY|FOREIGN|UNIQUE|CHECK)\b/i.test(x); }).map(function (x) { var m = x.match(/^(?:[`"\[]([^`"\]]+)[`"\]]|(\S+))\s*([\s\S]*)$/); return { n: m[1] || m[2], id: /^INTEGER\s+(NOT NULL\s+)?PRIMARY\s+KEY/i.test(m[3]) }; });
  }
  return { has: function (t) { return !!S[t]; }, rows: function (t) { if (!S[t]) return []; var C = columns(S[t].sql), out = []; walk(S[t].page, function (r, id) { var o = {}; C.forEach(function (c, i) { o[c.n] = c.id && r[i] == null ? id : r[i]; }); out.push(o); }); return out; } };
}

/* ---------------- the model file ---------------- */
function openModel(buf) {
  var db = DB(buf);
  if (!db.has('IdahoPipe_Hammer_Data') || !db.has('HMIScenario')) throw new Error('This file opens, but it holds no HAMMER data. Choose the .wtg.sqlite file of a HAMMER model.');
  var by = function (t, k) { var m = {}; db.rows(t).forEach(function (r) { m[r[k]] = r; }); return m; };
  var label = {}; db.rows('HMIModelingElement').forEach(function (r) { label[r.ElementID] = r.Label; });
  var scen = by('HMIScenario', 'ScenarioID'), alt = by('HMIAlternative', 'AlternativeID'), SA = {}, SO = {}, eng = by('HammerNumericalEngine', 'CalculationOptionsID');
  db.rows('HMIScenarioAlternative').forEach(function (r) { SA[r.ScenarioID + ':' + r.AlternativeTypeID] = r; });
  db.rows('HMIScenarioCalculationOptions').forEach(function (r) { if (eng[r.CalculationOptionsID]) SO[r.ScenarioID] = r; });
  var tables = {}, tab = function (t) { if (!tables[t]) { var m = {}; db.rows(t).forEach(function (r) { (m[r.DomainElementID] = m[r.DomainElementID] || {})[r.AlternativeID] = r; }); tables[t] = m; } return tables[t]; };
  var pdef = by('IdahoPumpDefinition', 'SupportElementID'), els = db.rows('HMIDomainElement').filter(function (r) { return !r.IsDeleted && !r.IsPrototype; });
  var list = Object.keys(scen).filter(function (k) { return !scen[k].IsDeleted; }).map(function (k) { return { id: +k, name: String(label[k] || k) }; });

  function scenario(id) {
    var up = function (M, key) { var s = scen[id], g = 0; while (s && g++ < 50) { var r = M[key(s.ScenarioID)]; if (r && (r.IsLocal || s.ParentID == null)) return r; s = scen[s.ParentID]; } return null; };
    var chain = function (type) { var r = up(SA, function (s) { return s + ':' + type; }), a = r && alt[r.AlternativeID], out = [], g = 0; while (a && g++ < 50) { out.push(a.AlternativeID); a = alt[a.ParentID]; } return out; };
    var A = { topo: chain(2), geo: chain(1), act: chain(3), phy: chain(4), tr: chain(50) };
    var get = function (t, el, k) { var m = tab(t)[el], c = A[k]; if (m) for (var i = 0; i < c.length; i++) if (m[c[i]]) return m[c[i]]; return null; };
    var o = up(SO, function (s) { return s; }), e = o ? eng[o.CalculationOptionsID] : {}, P = 'HammerNumericalEngine_';
    var M = { name: String(label[id] || ''), source: 'model', dt: e[P + 'IsUserDefinedTimeStep'] ? e[P + 'TimeStepInterval'] : null, time: e.RunDurationType === 1 ? e[P + 'RunDurationTime'] : null, vapour: e[P + 'VaporPressure'] ? e[P + 'VaporPressure'] * 0.70307 : null, pipes: [], nodes: {}, valves: [], vessels: [], pumps: [] };
    var on = function (r) { return !r || r.HMIActiveTopologyIsActive !== 0; }, pipes = [];
    els.forEach(function (r) {
      var i = r.DomainElementID, L = String(label[i] || i), link = tab('BaseLink_HMIDataSetTopology_Data')[i];
      if (link) {
        if (!on(get('BaseLink_HMIActiveTopology_Data', i, 'act'))) return;
        var t = get('BaseLink_HMIDataSetTopology_Data', i, 'topo'), p = get('IdahoPipe_Physical_Data', i, 'phy'), h = get('IdahoPipe_Hammer_Data', i, 'tr'), u = get('BaseLink_Physical_Data', i, 'phy') || {}, g = get('BaseLink_HmiDataSetGeometry_Data', i, 'geo') || {};
        if (!p || !h || !t) return;
        pipes.push({ label: L, a: t.HMITopologyStartNodeID, b: t.HMITopologyStopNodeID, L: (u.Physical_IsUserDefinedLength ? u.Physical_UserDefinedLength : g.HMIGeometryScaledLength) * FT, D: p.Physical_PipeDiameter * FT, c: h.Hammer_WaveSpeed * FT, mat: p.Physical_PipeMaterial || '', cv: !!p.Physical_HasCheckValve }); return;
      }
      var z = get('BaseIdahoNode_Physical_Data', i, 'phy') || get('BaseDirectedNode_Physical_Data', i, 'phy'); if (!z || !on(get('BaseIdahoNode_HMIActiveTopology_Data', i, 'act') || get('BaseDirectedNode_HMIActiveTopology_Data', i, 'act'))) return;
      var n = M.nodes[L] = { z: z.Physical_NodeElevation * FT, id: i, type: 'junction' }, av = tab('AirValve_Hammer_Data')[i] && get('AirValve_Hammer_Data', i, 'tr'), ht = tab('HydropneumaticTank_Hammer_Data')[i] && get('HydropneumaticTank_Hammer_Data', i, 'tr'), pu = tab('BasePump_Hammer_Data')[i] && get('BasePump_Hammer_Data', i, 'tr');
      if (av) { n.type = 'air valve'; M.valves.push({ label: L, inn: av.Hammer_AirInflowOrificeDiameter * FT, out: av.Hammer_AirOutflowOrificeDiameter * FT, small: av.Hammer_SmallAirOutflowOrificeDiameter * FT, large: av.Hammer_LargeAirOutflowDiameter * FT, kind: av.AirValveType }); }
      else if (ht) { n.type = 'vessel'; var hp = get('HydropneumaticTank_Physical_Data', i, 'phy') || {}; M.vessels.push({ label: L, vol: (hp.Physical_HydropneumaticTankVolume || 0) * FT * FT * FT, gas: (ht.Hammer_InitialVolumeOfGas || 0) * FT * FT * FT, n: ht.Hammer_GasLawExponent, throat: ht.Hammer_TankInletOrificeDiameter * FT }); }
      else if (pu) { n.type = 'pump'; var sp = get('StandardPump_Physical_Data', i, 'phy') || {}, d = pdef[sp.Physical_PumpDefinitionID] || {};
        M.pumps.push({ label: L, I: (d.IdahoPumpDefinition_PumpAndMotorInertia || 0) * LBFT2, rpm: d.IdahoPumpDefinition_FullSpeed || 0, Q: (d.DesignDischarge || 0) * CFS, H: (d.DesignHead || 0) * FT, delay: pu.ShutDownType_TimeDelayUntilShutdown, close: pu.ShutDownType_TimeForCheckValveToClose }); }
      else if (tab('IdahoReservoir_Physical_Data')[i]) n.type = 'reservoir';
    });
    var name = {}; Object.keys(M.nodes).forEach(function (k) { name[M.nodes[k].id] = k; });
    pipes.forEach(function (p) { p.from = name[p.a]; p.to = name[p.b]; if (p.from && p.to) M.pipes.push(p); });
    return M;
  }
  return { scenarios: list, scenario: scenario };
}

/* ---------------- the output log ---------------- */
function readLog(text) {
  if (!/Hammer Engine|HAMMER Engine/.test(text)) throw new Error('This is not a HAMMER output log. Choose the file that ends in .hut.');
  var L = text.split(/\r?\n/), find = function (re, a) { for (var i = a || 0; i < L.length; i++) if (re.test(L[i])) return i; return -1; };
  var cells = function (l) { return l.split('|').slice(1, -1).map(function (x) { return x.trim(); }); }, num = function (x) { return parseFloat(x); };
  var item = function (k) { var i = find(new RegExp('\\|\\s*' + k)); return i < 0 ? '' : cells(L[i])[1]; };
  var us = /cfs|gpm|mgd|ft/i.test(item('Units')), fl = us ? FT : 1, fd = us ? 0.0254 : 0.001;
  if (us && !/ft/i.test(item('Units'))) throw new Error('The units of this log are not known here. Set HAMMER to SI units and run it again.');
  function table(re, n, a) { var i = find(re, a), out = [], bars = 0; if (i < 0) return out; for (var k = i + 1; k < L.length; k++) { if (/\*\*\*/.test(L[k])) break; if (/^\s*-{20,}\s*$/.test(L[k])) { if (++bars === 3) break; continue; } if (bars < 2) continue; var c = cells(L[k]); if (c.length === n && c[0]) out.push(c); } return out; }
  var M = { source: 'log', nodes: {}, pipes: [], valves: [], vessels: [], pumps: [], warnings: [], steady: {}, results: null };
  var s = find(/SUMMARY FOR/); M.name = s < 0 ? '' : L[s].replace(/.*SUMMARY FOR\s*/, '').replace(/\s*\*\*\*\s*$/, '').replace(/^Default Project-/, '').trim();
  M.dt = num(item('User-Selected')) || null; M.auto = num(item('Automatic')) || null; M.time = num(item('Total Simulation Time')) || null; M.vapour = num(item('Vapour Pressure')) * fl || null;
  table(/NODE INFORMATION/, 7).forEach(function (c) { M.nodes[c[0]] = { z: num(c[3]) * fl, type: /pump/i.test(c[1]) ? 'pump' : /reservoir/i.test(c[1]) ? 'reservoir' : /air valve/i.test(c[2]) ? 'air valve' : /gas vessel/i.test(c[2]) ? 'vessel' : 'junction' }; });
  /* the data of pumps, valves and vessels, one "name: value" to a line */
  var i = find(/NODE DATA/), e = find(/CONNECTIVITY/), cur = null, D = {};
  for (var k = i + 1; k < e; k++) { var c = cells(L[k]); if (c.length !== 2) continue; if (c[0] && !/LABEL/.test(c[0])) cur = D[c[0]] = {}; var m = c[1].match(/^(.*?):\s*(\S.*)$/); if (cur && m) cur[m[1]] = m[2]; }
  var IN = us ? LBFT2 : 1 / G;   /* the SI log gives inertia in N.m2 */
  Object.keys(D).forEach(function (n) { var d = D[n], z = M.nodes[n]; if (!z) return;
    if (z.type === 'pump') M.pumps.push({ label: n, I: num(d['Inertia of Pump and Motor']) * IN || 0, rpm: num(d['Rotational Speed']) || 0, close: /\*/.test(d['Closure Time of Valve'] || '') ? 1e9 : num(d['Closure Time of Valve']), delay: num(d['Time Delay']) });
    if (z.type === 'air valve') M.valves.push({ label: n, inn: num(d['Inflow Diameter']) * fd || 0, out: num(d['Outfl. Diam. (< TV or > TP)']) * fd || 0, big: num(d['Outfl. Diam. (> TV or < TP)']) * fd || 0 });
    if (z.type === 'vessel') M.vessels.push({ label: n, vol: num(d['Tank Volume']) * fl * fl * fl || 0, gas: num(d['Initial Volume of Gas']) * fl * fl * fl || 0, n: num(d['Exponent in Gas Law']), throat: num(d['Diameter of Throat']) * fd || 0 }); });
  var ends = table(/CONNECTIVITY/, 3);   /* same order as the pipe table; labels can repeat */
  table(/PIPE INFORMATION/, 6).forEach(function (c, i) { var t = ends[i] && ends[i][0] === c[0] ? ends[i] : ends.filter(function (e) { return e[0] === c[0]; })[0]; if (t) M.pipes.push({ label: c[0], from: t[1], to: t[2], L: num(c[1]) * fl, D: num(c[2]) * fd, c: num(c[3]) * fl, mat: '', cv: !!c[5] }); });
  table(/INITIAL PIPE CONDITIONS/, 6).forEach(function (c, i) { M.steady[c[0]] = num(c[1]) * fl; M.steady[c[2]] = num(c[3]) * fl; if (M.pipes[i] && M.pipes[i].from === c[0] && M.pipes[i].to === c[2]) M.pipes[i].v = Math.abs(num(c[5])) * fl; });
  L.forEach(function (l, i) { if (/WARNING:/.test(l)) M.warnings.push((l.replace(/.*WARNING:\s*/, '') + ' ' + (/^\s{10,}\S/.test(L[i + 1] || '') ? L[i + 1].trim() : '')).trim()); });
  M.warnings = M.warnings.filter(function (x, i, a) { return a.indexOf(x) === i; }).slice(0, 5);
  L.forEach(function (l, i) { var m = l.match(/GAS IN THE TANK AT NODE "([^"]+)"/); if (!m) return; var t = L.slice(i, i + 12).join(' '), x = M.vessels.filter(function (v) { return v.label === m[1].trim(); })[0], a = t.match(/MAXIMUM VOLUME OF GAS =\s*([\d.]+)/), b = t.match(/MINIMUM VOLUME OF GAS =\s*([\d.]+)/); if (x && a && !us) { x.most = num(a[1]); x.least = num(b[1]); } });
  var sum = table(/SUMMARY FOR/, 5); if (sum.length) M.results = { points: sum.map(function (c) { var j = c[0].lastIndexOf(':'); return { pipe: c[0].slice(0, j), at: c[0].slice(j + 1), pmax: num(c[1]) * fl, pmin: num(c[2]) * fl, hmax: num(c[3]) * fl, hmin: num(c[4]) * fl }; }), pockets: table(/SORTED VAPOUR AND AIR/, 5).map(function (c) { return { at: c[0], kind: /vap/i.test(c[1]) ? 'vapour' : 'air', most: num(c[2]) * fl * fl * fl, end: num(c[3]) * fl * fl * fl }; }) };
  if (!M.pipes.length) throw new Error('The log has no pipe table. Run the scenario again with text reports switched on.');
  return M;
}

/* ---------------- the network ---------------- */
function graph(M) { var g = {}; M.pipes.forEach(function (p) { (g[p.from] = g[p.from] || []).push([p.to, p]); (g[p.to] = g[p.to] || []).push([p.from, p]); }); return g; }
function reach(M, start) {   /* shortest way along the pipes from the start to every node */
  var g = graph(M), d = {}, prev = {}, open = [start]; d[start] = 0;
  while (open.length) { var b = 0; for (var i = 1; i < open.length; i++) if (d[open[i]] < d[open[b]]) b = i; var n = open.splice(b, 1)[0];
    (g[n] || []).forEach(function (e) { var x = d[n] + e[1].L; if (!(e[0] in d)) open.push(e[0]); else if (x >= d[e[0]] - 1e-9) return; d[e[0]] = x; prev[e[0]] = [n, e[1]]; }); }
  return { d: d, prev: prev };
}
function source(M) { var k = Object.keys(M.nodes), pick = function (t) { return k.filter(function (n) { return M.nodes[n].type === t; }); }; return pick('pump')[0] || pick('reservoir')[0] || k[0]; }
function profile(M, end) {   /* the line from the source to the farthest node: distance, level, highest and lowest head */
  var s = source(M), R = reach(M, s), far = end || Object.keys(R.d).reduce(function (a, b) { return R.d[b] > R.d[a] ? b : a; }, s), P = {}, out = [], n = far, way = [];
  if (M.results) M.results.points.forEach(function (p) { P[p.pipe + ':' + p.at] = p; });
  while (n && n !== s) { way.push([n, R.prev[n][1], R.prev[n][0]]); n = R.prev[n][0]; }
  way.reverse(); var x = 0, wave = 0;
  way.forEach(function (w, i) { var p = w[1], a = P[p.label + ':' + w[2]], b = P[p.label + ':' + w[0]]; if (!i && a) out.push({ x: 0, z: M.nodes[w[2]].z, hi: a.hmax, lo: a.hmin, st: M.steady && M.steady[w[2]], n: w[2] }); if (!i && !a) out.push({ x: 0, z: M.nodes[w[2]].z, n: w[2] });
    x += p.L; wave += p.L / p.c; out.push({ x: x, z: M.nodes[w[0]].z, hi: b && b.hmax, lo: b && b.hmin, st: M.steady && M.steady[w[0]], n: w[0] }); });
  return { pts: out, L: x, T: 2 * wave, from: s, to: far };
}

/* ---------------- the checks ---------------- */
var MAT = [[/hdpe|polyeth|\bpe\b|pe100|pe80/i, 'polyethylene', 180, 500], [/pvc/i, 'PVC', 250, 600], [/glass|grp|frp|gre\b/i, 'glass-fibre pipe', 350, 800], [/ductile/i, 'ductile iron', 850, 1400], [/cast/i, 'cast iron', 950, 1450], [/steel/i, 'steel', 700, 1450], [/asbestos/i, 'asbestos cement', 800, 1250], [/concrete|pccp|cylinder/i, 'concrete', 750, 1350]];
var n1 = function (x) { return (Math.round(x * 10) / 10).toLocaleString('en-GB'); }, n0 = function (x) { return Math.round(x).toLocaleString('en-GB'); }, pct = function (x) { return n0(100 * x) + ' %'; };
var names = function (a, k) { k = k || 6; return a.slice(0, k).join(', ') + (a.length > k ? ' and ' + (a.length - k) + ' more' : ''); }, many = function (n, a, b) { return n0(n) + ' ' + (n === 1 ? a : b); };
function atmosphere(z) { return 10.33 * Math.pow(1 - 2.25577e-5 * z, 5.2559); }
function inertia(kW, rpm) { var N = rpm / 1000; return 0.03768 * Math.pow(kW / (N * N * N), 0.9556) + 0.0043 * Math.pow(kW / N, 1.48); }   /* Thorley: pump with its water, and motor; kg.m2 */

function check(M, opt) {
  opt = opt || {}; var out = [], add = function (level, title, found, why, link) { out.push({ level: level, title: title, found: found, why: why, link: link }); };
  var P = M.pipes, total = P.reduce(function (s, p) { return s + p.L; }, 0), R = M.results, pr = profile(M), g = graph(M), Z = Object.keys(M.nodes).map(function (k) { return M.nodes[k].z; });
  (M.warnings || []).forEach(function (w) { add('look', 'HAMMER gave a warning', '“' + w + '”', 'Warnings stay in the log and are easy to miss. Clear it, or write in the report why it does not matter.'); });
  var seen = {}, twice = []; P.forEach(function (p) { if (seen[p.label] === 1) twice.push(p.label); seen[p.label] = (seen[p.label] || 0) + 1; });
  if (twice.length) add('look', 'Pipes that share a label', names(twice) + '.', 'Two pipes with one name make every table hard to read, and a value can be taken from the wrong pipe.');
  /* wave speed */
  var odd = [], same = {}, high = [];
  P.forEach(function (p) { if (p.c > 1480 || !(p.c > 0)) { high.push(p.label); return; } MAT.some(function (m) { if (!m[0].test(p.mat)) return false; same[m[1]] = same[m[1]] || {}; same[m[1]][n0(p.c)] = (same[m[1]][n0(p.c)] || 0) + 1; if (p.c < m[2] || p.c > m[3]) odd.push(p.label + ' (' + m[1] + ', ' + n0(p.c) + ' m/s)'); return true; }); });
  if (high.length) add('fix', 'Wave speed above that of water', many(high.length, 'pipe has', 'pipes have') + ' no wave speed, or one above 1,480 m/s: ' + names(high) + '.', 'A wave in a pipe is always slower than in open water, about 1,480 m/s.', 'wave-speed-calculator.html');
  if (odd.length) add('look', 'Wave speed does not fit the material', names(odd, 4) + '.', 'The wave speed sets the height of the surge. Work it out from the diameter, wall and material of each pipe.', 'wave-speed-calculator.html');
  Object.keys(same).forEach(function (m) { var k = same[m]['1,000']; if (k > 1) add('look', 'Wave speed left at a round 1,000 m/s', many(k, 'pipe', 'pipes') + ' of ' + m + '.', 'It looks like a value nobody worked out. Real pipes of different diameter and wall do not all land on the same round number.', 'wave-speed-calculator.html'); });
  var u = {}; P.forEach(function (p) { u[n0(p.c)] = 1; }); var ds = {}; P.forEach(function (p) { ds[n0(p.D * 1000)] = 1; });
  if (P.length > 5 && Object.keys(u).length === 1 && Object.keys(ds).length > 2) add('look', 'One wave speed for every pipe', 'All ' + n0(P.length) + ' pipes use ' + Object.keys(u)[0] + ' m/s, in ' + Object.keys(ds).length + ' diameters.', 'Wave speed changes with diameter, wall and material.', 'wave-speed-calculator.html');
  if (!high.length && !odd.length && P.length) add('ok', 'Wave speeds are possible', 'From ' + n0(Math.min.apply(null, P.map(function (p) { return p.c; }))) + ' to ' + n0(Math.max.apply(null, P.map(function (p) { return p.c; }))) + ' m/s' + (P.some(function (p) { return p.mat; }) ? ', and each fits its material.' : '.'), '');
  /* time step */
  if (M.dt) { var bad = P.map(function (p) { var q = p.L / (p.c * M.dt), n = Math.max(1, Math.round(q)); return { p: p, e: Math.abs(n / q - 1) }; }).filter(function (x) { return x.e > 0.1; }).sort(function (a, b) { return b.e - a.e; }), len = bad.reduce(function (s, x) { return s + x.p.L; }, 0);
    if (bad.length) add(bad.length > P.length * 0.1 || len > total * 0.02 ? 'look' : 'ok', 'Time step and short pipes', many(bad.length, 'pipe is', 'pipes are') + ' too short for the ' + M.dt + ' s time step, so HAMMER changes the length or wave speed by more than 10 %: ' + names(bad.map(function (x) { return x.p.label + ' (' + n1(x.p.L) + ' m)'; }), 4) + '. ' + (bad.length === 1 ? 'It is ' : 'Together they are ') + n1(len) + ' m of ' + n0(total) + ' m.', 'Merge very short pipes, or use a smaller time step. If the pipes sit next to a pump or valve, the peak there can be wrong.');
    else add('ok', 'Time step fits the pipes', M.dt + ' s, with every pipe changed by less than 10 %.', ''); }
  /* run time */
  if (M.time && pr.T > 0) { var k = M.time / pr.T; if (k < 5) add('fix', 'The run stops too early', n0(M.time) + ' s is only ' + n1(k) + ' wave trips along the longest line (' + n0(pr.L) + ' m, ' + n1(pr.T) + ' s there and back).', 'The highest pressure often comes late, when a cavity closes or a vessel swings back. Run at least 10 trips.'); else add('ok', 'The run is long enough for the waves', n0(M.time) + ' s is ' + n0(k) + ' wave trips along the longest line of ' + n0(pr.L) + ' m.', ''); }
  /* vapour pressure */
  if (M.vapour && Z.length) { var zs = Z.slice().sort(function (a, b) { return a - b; }), zm = zs[zs.length >> 1], want = -(atmosphere(zm) - 0.24), d = M.vapour - want;
    if (Math.abs(d) > 0.3) add(d < -1 ? 'fix' : 'look', 'Vapour pressure does not fit the site level', 'The model uses ' + n1(M.vapour) + ' m. At ' + n0(zm) + ' m above the sea it is about ' + n1(want) + ' m.', d < 0 ? 'The air is thinner at height, so the water boils earlier than the model thinks. It hides cavities.' : 'The model makes cavities a little too early. That is on the safe side, but it is not the real value.', 'column-separation-cavity-collapse.html');
    else add('ok', 'Vapour pressure fits the site level', n1(M.vapour) + ' m at ' + n0(zm) + ' m above the sea.', ''); }
  /* pumps */
  M.pumps.forEach(function (p) {
    if (!(p.I > 0)) add('fix', 'Pump ' + p.label + ' has no inertia', 'The inertia is zero or empty.', 'Without it the pump stops at once and the surge is too high, or HAMMER uses its own value. Ask the maker for pump, coupling and motor.', 'pump-inertia-flywheel-surge.html');
    else if (p.Q > 0 && p.H > 0 && p.rpm > 0) { var kW = 9.81 * p.Q * p.H / 0.8, I = inertia(kW, p.rpm), r = p.I / I; add(r > 2 || r < 0.5 ? 'look' : 'ok', 'Inertia of pump ' + p.label, n1(p.I) + ' kg·m² in the model. The usual formula gives about ' + n1(I) + ' kg·m² for ' + n0(kW) + ' kW at ' + n0(p.rpm) + ' rpm.', r > 2 ? 'Too much inertia makes the surge look mild. Check the units and the maker’s value.' : r < 0.5 ? 'Too little inertia makes the surge look worse than it is. Check the units and the maker’s value.' : '', 'pump-inertia-flywheel-surge.html'); }
    else add('ask', 'Inertia of pump ' + p.label, n1(p.I) + ' kg·m² at ' + n0(p.rpm) + ' rpm.', 'Add the model file and I can compare it with the size of the pump.', 'pump-inertia-flywheel-surge.html');
    var near = (g[p.label] || []).some(function (e) { return e[1].cv || (g[e[0]] || []).some(function (f) { return f[1].cv; }); });
    if (p.close > 1e6 && !near) add('fix', 'No check valve at pump ' + p.label, 'The valve at the pump never closes, and the pipes beside it have no check valve.', 'Water runs back through the pump after a trip. Add the check valve that will really be there.', 'check-valve-hammer.html');
  });
  /* air valves */
  var full = M.valves.filter(function (v) { var o = Math.max(v.out || 0, v.big || 0, v.large || 0); return v.inn >= 0.05 && (v.big != null ? v.out : (v.small || v.out)) >= v.inn * 0.99 && o >= v.inn * 0.99; });
  if (full.length) add('look', 'Air valves let air out as fast as they let it in', many(full.length, 'valve has', 'valves have') + ' the same size for both: ' + names(full.map(function (v) { return v.label + ' (' + n0(v.inn * 1000) + ' mm)'; })) + '.', 'When the air is gone the water columns meet at speed and make a new surge. A small or slow outlet cushions it. Check that the valve you will buy is the one in the model.', 'combination-air-valves.html');
  var tops = Object.keys(M.nodes).filter(function (n) { var e = g[n] || [], z = M.nodes[n].z; if (e.length < 2 || M.nodes[n].type !== 'junction') return false; if (Math.max.apply(null, e.map(function (x) { return x[1].D; })) < 0.15) return false; return e.every(function (x) { return M.nodes[x[0]].type !== 'air valve' && M.nodes[x[0]].z < z - 1; }); }).sort(function (a, b) { return M.nodes[b].z - M.nodes[a].z; });
  if (tops.length) add('look', 'High points without an air valve', many(tops.length, 'point is', 'points are') + ' higher than every pipe around ' + (tops.length === 1 ? 'it' : 'them') + ' and ' + (tops.length === 1 ? 'has' : 'have') + ' no air valve: ' + names(tops.map(function (n) { return n + ' (' + n1(M.nodes[n].z) + ' m)'; })) + '.', 'Air collects there when the pipe fills, and the pressure falls there first when a pump trips.', 'air-valves-pipeline-safety.html');
  else if (P.length > 3) add('ok', 'High points', 'No high point without an air valve.', '');
  /* vessels */
  M.vessels.forEach(function (v) {
    if (v.vol && v.gas > v.vol) add('fix', 'Vessel ' + v.label + ' holds more gas than its volume', n1(v.gas) + ' m³ of gas in a vessel of ' + n1(v.vol) + ' m³.', 'One of the two numbers is wrong.', 'surge-vessel.html');
    if (v.most && v.vol) { var f = v.most / v.vol; add(f > 0.95 ? 'fix' : f > 0.8 ? 'look' : 'ok', 'Water left in vessel ' + v.label, 'At its emptiest it is ' + pct(Math.min(1, 1 - f)) + ' water: ' + n1(v.most) + ' m³ of gas in ' + n1(v.vol) + ' m³.', f > 0.8 ? 'A vessel that runs empty sends gas into the pipe. Keep at least 10 to 20 % water.' : '', 'surge-vessel.html'); }
    if (v.n && (v.n < 1 || v.n > 1.4)) add('fix', 'Gas law of vessel ' + v.label, 'The exponent is ' + v.n + '.', 'It must be between 1.0 and 1.4. Most studies use 1.2.', 'surge-vessel.html');
  });
  /* results */
  if (R) {
    var vap = M.vapour || -10, pts = R.points, low = pts.filter(function (p) { return p.pmin <= vap + 0.3; }), neg = pts.filter(function (p) { return p.pmin < 0; }), uniq = function (a) { var s = {}; a.forEach(function (p) { s[p.pipe] = 1; }); return Object.keys(s); }, share = function (a) { var s = {}, L = 0; a.forEach(function (p) { s[p.pipe + ':' + (/%$/.test(p.at) ? '%' : p.at)] = 1; }); P.forEach(function (p) { if (s[p.label + ':' + p.from] || s[p.label + ':' + p.to] || s[p.label + ':%']) L += p.L; }); return L / total; };
    var worst = pts.reduce(function (a, p) { return p.pmin < a.pmin ? p : a; }, pts[0]), top = pts.reduce(function (a, p) { return p.pmax > a.pmax ? p : a; }, pts[0]);
    if (low.length) add('fix', 'The water column breaks', many(uniq(low).length, 'pipe reaches', 'pipes reach') + ' vapour pressure (' + pct(share(low)) + ' of the length). First ones: ' + names(uniq(low), 5) + '.', 'The water boils, a cavity opens, and its closing can give a higher peak than the first one. Protect the line, then run it again.', 'column-separation-cavity-collapse.html');
    else if (neg.length) add('look', 'Pressure below the atmosphere', many(uniq(neg).length, 'pipe goes', 'pipes go') + ' below zero, down to ' + n1(worst.pmin) + ' m at ' + worst.pipe + ', ' + worst.at + '.', 'It can draw dirty water in through leaks and joints, and thin pipe can buckle. For drinking water keep it above zero.', 'choosing-surge-protection.html');
    else add('ok', 'Lowest pressure', 'It never falls below zero. The lowest is ' + n1(worst.pmin) + ' m at ' + worst.pipe + ', ' + worst.at + '.', '');
    var pn = opt.pn, bar = top.pmax * 0.0980665; if (pn) { var over = pts.filter(function (p) { return p.pmax * 0.0980665 > pn; }); add(over.length ? 'fix' : 'ok', 'Highest pressure against PN ' + pn, (over.length ? many(uniq(over).length, 'pipe goes', 'pipes go') + ' above ' + pn + ' bar. ' : '') + 'The highest is ' + n1(top.pmax) + ' m (' + n1(bar) + ' bar) at ' + top.pipe + ', ' + top.at + '.', over.length ? 'Some standards allow a little more than the class for a short surge. Check yours before you use it.' : ''); }
    else add('ask', 'Highest pressure', n1(top.pmax) + ' m (' + n1(bar) + ' bar) at ' + top.pipe + ', ' + top.at + '.', 'Choose your pipe class above and I will compare every pipe with it.');
    var rise = pts.filter(function (p) { return M.steady[p.at] != null; }).map(function (p) { return { p: p, r: p.hmax - M.steady[p.at] }; }).sort(function (a, b) { return b.r - a.r; })[0]; if (rise && rise.r > 1) add('ok', 'Largest rise above the running pressure', n1(rise.r) + ' m (' + n1(rise.r * 0.0980665) + ' bar) at ' + rise.p.pipe + ', ' + rise.p.at + '.', '');
    var air = R.pockets.filter(function (p) { return p.kind === 'air' && p.end > 0.01; }), vp = R.pockets.filter(function (p) { return p.kind === 'vapour' && p.end > 0.001; });
    if (air.length) add('look', 'Air is still in the pipe when the run ends', names(air.map(function (p) { return p.at + ' (' + n1(p.end) + ' m³)'; }), 4) + '.', 'The surge from its closing is not in your results. Run longer, or plan how the air will leave before the pumps start again.', 'combination-air-valves.html');
    if (vp.length) add('fix', 'Vapour cavities are still open when the run ends', names(vp.map(function (p) { return p.at; }), 4) + '.', 'Their closing gives a peak that your results do not show. Run longer.', 'column-separation-cavity-collapse.html');
    if (!M.valves.length && !M.vessels.length && (low.length || neg.length)) add('look', 'No protection in this run', 'There is no air valve and no vessel in it.', 'Good as the first run. The report also needs the run with protection.', 'choosing-surge-protection.html');
  } else add('ask', 'No results yet', 'This is the model only.', 'Add the .hut files from the same folder and I will check the pressures, the vessels and the air as well.');
  var fast = P.filter(function (p) { return p.v > 3; }); if (fast.length) add('look', 'High running velocity', many(fast.length, 'pipe runs', 'pipes run') + ' above 3 m/s: ' + names(fast.map(function (p) { return p.label + ' (' + n1(p.v) + ' m/s)'; }), 5) + '.', 'The surge grows with the velocity.', 'pipe-velocity-calculator.html');
  var order = { fix: 0, look: 1, ask: 2, ok: 3 }; out.sort(function (a, b) { return order[a.level] - order[b.level]; });
  return { items: out, count: ['fix', 'look', 'ask', 'ok'].map(function (l) { return out.filter(function (x) { return x.level === l; }).length; }), profile: pr, total: total };
}
/* a log knows the results; the model file knows the materials and the pump duty */
function join(log, model) { if (!model) return log; var by = {}, pu = {}; var key = function (p) { return p.label + '|' + p.from + '|' + p.to; }; model.pipes.forEach(function (p) { by[key(p)] = p; }); model.pumps.forEach(function (p) { pu[p.label] = p; }); log.pipes.forEach(function (p) { var m = by[key(p)]; if (m) p.mat = m.mat; }); log.pumps.forEach(function (p) { var m = pu[p.label]; if (m) { p.Q = m.Q; p.H = m.H; } }); log.joined = true; return log; }
var api = { DB: DB, openModel: openModel, readLog: readLog, check: check, join: join, profile: profile, inertia: inertia, atmosphere: atmosphere };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.HDoctor = api;
})(this);
