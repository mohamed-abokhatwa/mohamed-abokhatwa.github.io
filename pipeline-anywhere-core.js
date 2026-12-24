/* pipeline-anywhere-core.js: from a ground profile and a flow to a first pipeline design.
   Pure calculation, no page and no network: runs in the page and in Node (scripts/test_anywhere.py).
   design({x:[m], g:[m]}, {Q m3/s, pn, dn, price}) splits the route into pumped and gravity reaches by dynamic programming. */
(function (root) {
'use strict';
var G = 9.80665, RHO = 998.2, NU = 1.004e-6, BAR = RHO * G / 1e5;
var DNS = [100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1400, 1600, 1800, 2000, 2200, 2400];
var CLASSES = [16, 25, 40, 63];
/* pipe cost per metre = k x DN(mm) x (1 + PN/100); a station counts as stationKm of pipe plus perKW, a tank as tankKm.
   wall: DN x PN limit, a steel wall of about 24 mm at 250 MPa. Calibrated on Ras Al Khair to Riyadh and Disi to Amman, see scripts/test_anywhere.py */
var A = { cover: 1.5, tank: 3, tower: 25, pmin: 10, pstart: 5, pgrav: 3, eps: 0.0005, eta: 0.8, motor: 0.95, use: 0.8, reachMax: 160000, vmax: 2.5, vmin: 0.5, wall: 120000,
  k: 1.7, i: 0.08, years: 30, price: 0.08, stationKm: 30, tankKm: 2, perKW: 1500, perPN: 0.01, minStatic: 10, unitKW: 5000 };

function slope(q, D) {
  var a = Math.PI * D * D / 4, v = q / a, re = Math.max(v * D / NU, 4000), l = Math.log10(A.eps / (3.7 * D) + 5.74 / Math.pow(re, 0.9));
  return 0.25 / (l * l) / D * v * v / (2 * G);
}
function crf() { var p = Math.pow(1 + A.i, A.years); return A.i * p / (p - 1); }
/* electric kW to lift q by H */
function power(q, H) { return RHO * G * q * H / (A.eta * A.motor) / 1000; }

/* cheapest chain of reaches for one diameter and one pressure class; null if there is none */
function chain(x, g, q, D, pn, price) {
  var n = x.length, S = slope(q, D), Pmax = pn / BAR * A.use, best = new Float64Array(n).fill(Infinity), from = new Int32Array(n).fill(-1), info = new Array(n);
  var perM = crf() * A.k * D * 1000 * (1 + A.perPN * pn), perW = 8760 * price + crf() * A.perKW, station = perM * A.stationKm * 1000, tank = perM * A.tankKm * 1000;
  best[0] = 0;
  for (var a = 0; a < n - 1; a++) {
    if (!isFinite(best[a])) continue;
    var W0 = g[a] + A.tank, need = -Infinity, needG = -Infinity, low = Infinity, zmax = -Infinity, zmin = Infinity;
    for (var b = a + 1; b < n; b++) {
      var L = x[b] - x[a]; if (L > A.reachMax && b > a + 1) break;
      /* interior points are the ones before b; the end itself is a tank */
      if (b - 1 > a) { var d = x[b - 1] - x[a], z = g[b - 1] - A.cover, pm = d < 1000 ? A.pstart : A.pmin;
        need = Math.max(need, z + pm + S * d); needG = Math.max(needG, z + A.pgrav + S * d); zmax = Math.max(zmax, z); low = Math.min(low, z + S * d); zmin = Math.min(zmin, z); }
      var zb = g[b] - A.cover, za = g[a] - A.cover, lowB = Math.min(low, za, zb + S * L), minB = Math.min(zmin, za, zb), r = null;
      /* by gravity, if the tank at the start stands high enough; the spare head is lost in the inlet valve or turned into power */
      var Wg = g[b] + A.tank;
      if (Math.max(needG, Wg + S * L) <= W0) { if (W0 - minB <= Pmax) r = { H: 0, W0: W0, W1: Wg, spare: W0 - S * L - Wg }; }
      else {
        var W1 = Math.max(Wg, zmax + A.minStatic, need - S * L);
        if (W1 - g[b] <= A.tower) { var Hs = W1 + S * L, H = Hs - W0;
          if (H > 0 && Hs - lowB <= Pmax) r = { H: H, W0: W0, W1: W1, spare: 0 }; }
      }
      if (!r) continue;
      var c = best[a] + (r.H > 0 ? station : tank) + perM * L + power(q, r.H) * perW;
      if (c < best[b]) { best[b] = c; from[b] = a; info[b] = r; }
    }
  }
  if (!isFinite(best[n - 1])) return null;
  var out = [], e = n - 1;
  while (e > 0) { var s = from[e], t = info[e]; out.unshift({ a: s, b: e, x0: x[s], x1: x[e], L: x[e] - x[s], H: t.H, W0: t.W0, W1: t.W1, spare: t.spare, pumped: t.H > 0 }); e = s; }
  return { cost: best[n - 1], S: S, reaches: out };
}

function design(prof, o) {
  o = o || {};
  var x = prof.x, g = prof.g, L = x[x.length - 1], price = o.price > 0 ? o.price : A.price, pick = null, k;
  (o.pn ? [o.pn] : CLASSES).forEach(function (pn) {   /* every class, every diameter it can be made in, the fewest pipes that carry the flow */
    var can = DNS.filter(function (d) { return d * pn <= A.wall && (!o.dn || d === o.dn); }); if (!can.length) return;
    var n = Math.max(1, Math.ceil(o.Q / (A.vmax * Math.PI * Math.pow(can[can.length - 1] / 1000, 2) / 4) - 1e-9));
    [n, n + 1].forEach(function (n) { var q = o.Q / n, dns = can.filter(function (d) { var v = q / (Math.PI * d * d / 4e6); return v <= A.vmax + 1e-9 && (v >= A.vmin || o.dn); }); if (!dns.length && (n === 1 || o.dn)) dns = [can[0]];
    dns.forEach(function (dn) { var c = chain(x, g, q, dn / 1000, pn, price); if (c && (!pick || c.cost * n < pick.total)) { pick = c; pick.total = c.cost * n; pick.dn = dn; pick.pn = pn; pick.lines = n; } }); });
  });
  if (!pick || pick.lines > 6) return null;   /* a chosen pipe far too small for the flow */
  var lines = pick.lines, q = o.Q / lines; pick.stations = pick.reaches.filter(function (r) { return r.pumped; }).length;
  var D = pick.dn / 1000, v = q / (Math.PI * D * D / 4), up = 0, down = 0, hi = 0;
  for (k = 1; k < g.length; k++) { var dz = g[k] - g[k - 1]; if (dz > 0) up += dz; else down -= dz; if (g[k] > g[hi]) hi = k; }
  var H = 0, spareKW = 0; pick.reaches.forEach(function (r) { H += r.H; if (r.spare > 30) spareKW += RHO * G * o.Q * r.spare * 0.75 / 1000; r.kW = power(o.Q, r.H); });
  var kW = power(o.Q, H), steel = pick.dn > 800 || pick.pn > 25;
  return { L: L, Q: o.Q, q: q, lines: lines, dn: pick.dn, pn: pick.pn, v: v, S: pick.S, reaches: pick.reaches, stations: pick.stations, tanks: pick.reaches.length - 1,
    H: H, kW: kW, kWh: kW * 8760, perM3: kW / (o.Q * 3600), costYear: kW * 8760 * price, price: price, spareKW: spareKW, hi: { x: x[hi], g: g[hi] }, up: up, down: down,
    steel: steel, a: steel ? 1100 : 1050, allow: pick.pn / BAR };
}

/* one pumped reach as the pipeline the surge engine and My Project understand; levels from the pump, so large altitudes do not matter */
function thin(pts, tol) {   /* Douglas-Peucker on the pipe level */
  var keep = [0, pts.length - 1], st = [[0, pts.length - 1]];
  while (st.length) { var s = st.pop(), a = pts[s[0]], b = pts[s[1]], m = 0, mi = -1;
    for (var i = s[0] + 1; i < s[1]; i++) { var d = Math.abs(pts[i][1] - (a[1] + (b[1] - a[1]) * (pts[i][0] - a[0]) / (b[0] - a[0]))); if (d > m) { m = d; mi = i; } }
    if (m > tol) { keep.push(mi); st.push([s[0], mi], [mi, s[1]]); } }
  return keep.sort(function (p, q) { return p - q; }).map(function (i) { return pts[i]; });
}
function main(prof, d, r, datum) {
  datum = datum || 0; var pts = [], k;
  for (k = r.a; k <= r.b; k++) pts.push([Math.round(prof.x[k] - r.x0), Math.round((prof.g[k] - A.cover - datum) * 10) / 10]);
  pts = thin(pts, 1); var v2 = d.v * d.v / (2 * G), hd = r.W1 - r.W0 + d.S * r.L + 0.4 * v2;
  /* at least two duty pumps, none above 5 MW; the station's inertia is the sum over its pumps */
  var kW = RHO * G * d.q * hd / A.eta / 1000, units = Math.max(2, Math.ceil(kW / A.unitKW)), qu = d.q / units, rpm = qu > 2.5 ? 740 : qu > 1 ? 990 : 1480, nn = rpm / 1000, one = kW / units;
  var inertia = units * (0.03768 * Math.pow(one / (nn * nn * nn), 0.9556) + 0.0043 * Math.pow(one / nn, 1.48));
  return { prof: pts, dn: d.dn, mat: d.steel ? 'steel' : 'di', a: d.a, eps: A.eps * 1000, q: d.q * 1000, hd: Math.round(hd * 10) / 10,
    sump: Math.round((r.W0 - datum) * 10) / 10, res: Math.round((r.W1 - datum) * 10) / 10, rpm: rpm, units: units, eff: A.eta * 100, inertia: Math.round(inertia * 100) / 100, inertiaAuto: false, allow: Math.round(d.allow) };
}
var api = { design: design, main: main, thin: thin, slope: slope, power: power, chain: chain, A: A, DNS: DNS, CLASSES: CLASSES, BAR: BAR, G: G, RHO: RHO };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.PACore = api;
})(typeof window !== 'undefined' ? window : (typeof self !== 'undefined' ? self : this));
