/* model3d.js: the 3D engine of abokhatwa.com. WebGL 2, no library.
   M3 has the small maths, the solid shapes, and M3.stage(canvas, labels): soft shadows, contact shading, studio reflections,
   procedural materials (concrete, cast iron, machined metal, water, glass) and a section cut whose cut faces are hatched. */
(function (root) {
'use strict';
var PI = Math.PI, sin = Math.sin, cos = Math.cos;
function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; } function add(a, b, k) { k = k === undefined ? 1 : k; return [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]; }
function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; } function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function len(a) { return Math.hypot(a[0], a[1], a[2]); } function norm(a) { var l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
function mul(a, b) { var o = new Array(16), i, j; for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) o[j * 4 + i] = a[i] * b[j * 4] + a[i + 4] * b[j * 4 + 1] + a[i + 8] * b[j * 4 + 2] + a[i + 12] * b[j * 4 + 3]; return o; }
function T(x, y, z) { return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]; } function S(x, y, z) { if (y === undefined) y = z = x; return [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1]; }
function RX(a) { var c = cos(a), s = sin(a); return [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]; } function RY(a) { var c = cos(a), s = sin(a); return [c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]; } function RZ(a) { var c = cos(a), s = sin(a); return [c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; }
function M() { var m = arguments[0]; for (var i = 1; i < arguments.length; i++) m = mul(m, arguments[i]); return m; }
function det(m) { return m[0] * (m[5] * m[10] - m[9] * m[6]) - m[4] * (m[1] * m[10] - m[9] * m[2]) + m[8] * (m[1] * m[6] - m[5] * m[2]); }
function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); } function lerp(a, b, k) { return a + (b - a) * k; } function rnd(i) { return Math.abs(sin(i * 12.9898 + 4.1) * 43758.5453) % 1; }
var ID = T(0, 0, 0);
/* a colour with its material: metal 0..1, rough 0..1, kind (0 plain, 1 concrete, 2 painted casting, 4 machined, 5 earth, 6 water, 7 cut face, 11 water surface) */
function hex(h, a) { return [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255, a === undefined ? 1 : a]; }
function mat(h, metal, rough, kind, a) { var c = hex(h, a); c.push(metal || 0, rough === undefined ? .5 : rough, kind || 0); return c; }
var K = { steel: mat('#aab6b8', .55, .42, 2), pipe: mat('#8fa7ac', .25, .4, 2), cut: mat('#d9704a', 0, .6, 7), flange: mat('#8b9a9d', .6, .42, 2), bolt: mat('#c3cbcc', .95, .3, 4), conc: mat('#c9c6bb', 0, .9, 1), body: mat('#1f6f63', .05, .38, 2), motor: mat('#3f6488', .05, .4, 2), dark: mat('#333f42', .2, .5, 2), brass: mat('#d2a24c', .95, .28, 4), disc: mat('#d8a63f', .85, .3, 4), white: mat('#f4f6f5', 0, .5), ink: mat('#1d2a2c', 0, .6), imp: mat('#d6a452', .9, .3, 4), vessel: mat('#e6eae8', .05, .32, 2), shaft: mat('#d5dcdd', .95, .22, 4), rubber: mat('#2b2f30', 0, .75), red: mat('#c2410c', 0, .4, 2), earth: mat('#8c7355', 0, .95, 5), sand: mat('#cdb68a', 0, .95, 5), grass: mat('#7d9468', 0, .95, 5), blue: mat('#2f7fb5', 0, .4, 2), yellow: mat('#e4b22f', 0, .42, 2), skin: mat('#d9b08c', 0, .6), wall: mat('#dfe4e1', 0, .85, 1), foil: mat('#d4d9da', .9, .35, 4), copper: mat('#c77a4a', .9, .32, 4) };
var WATER = [.10, .42, .66, .78, 0, .06, 6], SURF = [.16, .52, .72, .86, 0, .05, 11];

/* ---------- meshes: flat arrays of position, normal, colour, material ---------- */
function Mesh() { this.p = []; this.n = []; this.c = []; this.m = []; }
Mesh.prototype.tri = function (a, b, c, na, nb, nc, col) {   /* the corners always turn so that the outside is the front */
  var g = cross(sub(b, a), sub(c, a)), s = g[0] * (na[0] + nb[0] + nc[0]) + g[1] * (na[1] + nb[1] + nc[1]) + g[2] * (na[2] + nb[2] + nc[2]), t; if (s < 0 && !this.raw) { t = b; b = c; c = t; t = nb; nb = nc; nc = t; }
  this.p.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]); this.n.push(na[0], na[1], na[2], nb[0], nb[1], nb[2], nc[0], nc[1], nc[2]); for (t = 0; t < 3; t++) { this.c.push(col[0], col[1], col[2], col[3]); this.m.push(col[4] || 0, col[5] === undefined ? .55 : col[5], col[6] || 0); } };
Mesh.prototype.quad = function (a, b, c, d, na, nb, nc, nd, col) { this.tri(a, b, c, na, nb, nc, col); this.tri(a, c, d, na, nc, nd, col); };
Mesh.prototype.flat = function (a, b, c, d, col) { var n = norm(cross(sub(b, a), sub(c, a))); if (d) this.quad(a, b, c, d, n, n, n, n, col); else this.tri(a, b, c, n, n, n, col); };
Mesh.prototype.add = function (o, t) {
  t = t || ID; var P = this.p, N = this.n, i, k, fl = det(t) < 0, idx = fl ? [0, 2, 1] : [0, 1, 2], sx = t[0] * t[0] + t[1] * t[1] + t[2] * t[2], sy = t[4] * t[4] + t[5] * t[5] + t[6] * t[6], sz = t[8] * t[8] + t[9] * t[9] + t[10] * t[10];
  for (i = 0; i < o.p.length / 3; i += 3) for (k = 0; k < 3; k++) { var q = (i + idx[k]) * 3, x = o.p[q], y = o.p[q + 1], z = o.p[q + 2], a = o.n[q] / sx, b = o.n[q + 1] / sy, c = o.n[q + 2] / sz, e = t[0] * a + t[4] * b + t[8] * c, f = t[1] * a + t[5] * b + t[9] * c, g = t[2] * a + t[6] * b + t[10] * c, l = Math.sqrt(e * e + f * f + g * g) || 1, r = (i + idx[k]);
    P.push(t[0] * x + t[4] * y + t[8] * z + t[12], t[1] * x + t[5] * y + t[9] * z + t[13], t[2] * x + t[6] * y + t[10] * z + t[14]); N.push(e / l, f / l, g / l); this.c.push(o.c[r * 4], o.c[r * 4 + 1], o.c[r * 4 + 2], o.c[r * 4 + 3]); this.m.push(o.m[q], o.m[q + 1], o.m[q + 2]); }
  return this; };
Mesh.prototype.bounds = function () { var a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (var i = 0; i < this.p.length; i += 3) for (var k = 0; k < 3; k++) { a[k] = Math.min(a[k], this.p[i + k]); b[k] = Math.max(b[k], this.p[i + k]); } return [a, b]; };
/* a box with softened edges: light catches them, as on real objects */
function box(w, h, d, col, b) {
  var m = new Mesh(), H = [w / 2, h / 2, d / 2], i, s, t; b = b === undefined ? Math.min(.02, w * .12, h * .12, d * .12) : b;
  function v(ax, sx, sy, sz) { var sg = [sx, sy, sz]; return [0, 1, 2].map(function (k) { return sg[k] * (k === ax ? H[k] : H[k] - b); }); }
  for (i = 0; i < 3; i++) [-1, 1].forEach(function (e) { var u = (i + 1) % 3, w2 = (i + 2) % 3, n = [0, 0, 0]; n[i] = e; var c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(function (q) { var g = [0, 0, 0]; g[i] = e; g[u] = q[0]; g[w2] = q[1]; return v(i, g[0], g[1], g[2]); }); m.quad(c[0], c[1], c[2], c[3], n, n, n, n, col); });
  if (b > 1e-4) { for (i = 0; i < 3; i++) for (s = -1; s < 2; s += 2) for (t = -1; t < 2; t += 2) { var u = (i + 1) % 3, w3 = (i + 2) % 3, g1 = [0, 0, 0], g2 = [0, 0, 0]; g1[i] = -1; g2[i] = 1; g1[u] = g2[u] = s; g1[w3] = g2[w3] = t; var n = [0, 0, 0]; n[u] = s; n[w3] = t; n = norm(n); m.quad(v(u, g1[0], g1[1], g1[2]), v(u, g2[0], g2[1], g2[2]), v(w3, g2[0], g2[1], g2[2]), v(w3, g1[0], g1[1], g1[2]), n, n, n, n, col); }
    for (i = 0; i < 8; i++) { var q = [i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1], nn = norm(q); m.tri(v(0, q[0], q[1], q[2]), v(1, q[0], q[1], q[2]), v(2, q[0], q[1], q[2]), nn, nn, nn, col); } }
  return m;
}
/* a closed outline [radius, height, colour] turned about the y axis from angle a0 to a1; the two end faces are painted in the cut colour */
function lathe(out, a0, a1, seg, col, cutcol) {
  if (a0 === undefined) { a0 = 0; a1 = 2 * PI; } seg = seg || 56;
  var m = new Mesh(), n = out.length, full = Math.abs(a1 - a0 - 2 * PI) < 1e-6, i, j; function P(q, a) { return [q[0] * sin(a), q[1], q[0] * cos(a)]; }
  var ar = 0; for (i = 0; i < n; i++) { var u = out[i], w = out[(i + 1) % n]; ar += u[0] * w[1] - w[0] * u[1]; } if (ar < 0) out = out.slice().reverse().map(function (q, i, A) { return [q[0], q[1], A[(i + 1) % n][2]]; });
  var nr = out.map(function (q, i) { var r = out[(i + 1) % n], e = [r[0] - q[0], r[1] - q[1]], l = Math.hypot(e[0], e[1]) || 1; return [e[1] / l, -e[0] / l]; });
  function N(k, near, a) { var o = nr[near], v = nr[k]; var d = [v[0], v[1]]; if (o[0] * v[0] + o[1] * v[1] > .8) d = [v[0] + o[0], v[1] + o[1]]; return norm([d[0] * sin(a), d[1], d[0] * cos(a)]); }
  for (j = 0; j < seg; j++) { var a = a0 + (a1 - a0) * j / seg, b = a0 + (a1 - a0) * (j + 1) / seg; for (i = 0; i < n; i++) { var q = out[i], r = out[(i + 1) % n], p = (i + n - 1) % n, s = (i + 1) % n, cc = q[2] || col; if (q[0] < 1e-5 && r[0] < 1e-5) continue; var A = P(q, a), B = P(q, b), C = P(r, b), D = P(r, a), na = N(i, p, a), nb = N(i, p, b), nc = N(i, s, b), nd = N(i, s, a); if (q[0] > 1e-5) m.tri(A, B, C, na, nb, nc, cc); if (r[0] > 1e-5) m.tri(A, C, D, na, nc, nd, cc); } }
  if (!full && cutcol) { var tr = ears(out); [[a0, -1], [a1, 1]].forEach(function (e) { var nn = [cos(e[0]) * e[1], 0, -sin(e[0]) * e[1]]; tr.forEach(function (t) { m.tri(P(out[t[0]], e[0]), P(out[t[1]], e[0]), P(out[t[2]], e[0]), nn, nn, nn, cutcol); }); }); }
  return m;
}
function ears(p) {   /* cuts a simple polygon into triangles */
  var ar = 0, i0; for (i0 = 0; i0 < p.length; i0++) { var u = p[i0], w = p[(i0 + 1) % p.length]; ar += u[0] * w[1] - w[0] * u[1]; } var id = p.map(function (_, i) { return i; }), out = [], g = 0; if (ar < 0) id.reverse(); function A(a, b, c) { return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); }
  while (id.length > 3 && g++ < 2000) { var hit = false; for (var i = 0; i < id.length; i++) { var a = id[(i + id.length - 1) % id.length], b = id[i], c = id[(i + 1) % id.length]; if (A(p[a], p[b], p[c]) <= 1e-9) continue; if (id.some(function (k) { return k !== a && k !== b && k !== c && A(p[a], p[b], p[k]) >= 0 && A(p[b], p[c], p[k]) >= 0 && A(p[c], p[a], p[k]) >= 0; })) continue; out.push([a, b, c]); id.splice(i, 1); hit = true; break; } if (!hit) { id.splice(0, 1); } }
  if (id.length === 3) out.push(id); return out;
}
function cyl(r, h, col, seg) { var b = Math.min(.018, r * .15, h * .2); return lathe([[0, 0], [r - b, 0], [r, b], [r, h - b], [r - b, h], [0, h]], 0, 2 * PI, seg || (r > .3 ? 56 : r > .08 ? 32 : 14), col); }
function ring(r0, r1, h, col, a0, a1) { var b = Math.min(.014, (r1 - r0) * .2, h * .2); return lathe([[r0, 0], [r1 - b, 0], [r1, b], [r1, h - b], [r1 - b, h], [r0, h]], a0 || 0, a1 === undefined ? 2 * PI : a1, r1 > .25 ? 60 : 32, col, K.cut); }
function sphere(r, col, seg) { var o = [], k, n = Math.max(6, (seg || 28) >> 1); for (k = 0; k <= n; k++) o.push([r * sin(k / n * PI), -r * cos(k / n * PI)]); return lathe(o, 0, 2 * PI, seg || 28, col); }
function prism(n, r, h, col) { var m = new Mesh(), k, b = h * .12; for (k = 0; k < n; k++) { var a = (k - .5) * 2 * PI / n, c = (k + .5) * 2 * PI / n, P = function (q, y, w) { return [q * sin(w), y, q * cos(w)]; }; m.flat(P(r, 0, a), P(r, 0, c), P(r, h - b, c), P(r, h - b, a), col); m.flat(P(r, h - b, a), P(r, h - b, c), P(r * .88, h, c), P(r * .88, h, a), col); m.flat([0, h, 0], P(r * .88, h, a), P(r * .88, h, c), null, col); m.flat([0, 0, 0], P(r, 0, c), P(r, 0, a), null, col); } return m; }
/* hexagon bolt with washer, axis y, head at the top of a joint of thickness h */
var BOLT = {}; function bolt(r, h) { var k = r.toFixed(3) + '/' + h.toFixed(3); if (BOLT[k]) return BOLT[k]; var m = new Mesh(); m.add(cyl(r, h + r * 1.6, K.bolt, 10), T(0, -r * .8, 0)); [[h, 1], [0, -1]].forEach(function (e) { m.add(cyl(r * 2, r * .25, K.bolt, 16), M(T(0, e[0], 0), S(1, e[1], 1))); m.add(prism(6, r * 1.75, r * 1.2, K.bolt), M(T(0, e[0] + e[1] * r * .25, 0), S(1, e[1], 1))); }); return (BOLT[k] = m); }
function extrude(poly, h, col) { var m = new Mesh(), t = ears(poly), n = poly.length, i; t.forEach(function (q) { [1, -1].forEach(function (e) { var nn = [0, 0, e], P = function (k) { return [poly[k][0], poly[k][1], e * h / 2]; }; m.tri(P(q[0]), P(q[1]), P(q[2]), nn, nn, nn, col); }); }); var ar = 0; for (i = 0; i < n; i++) { var u = poly[i], w = poly[(i + 1) % n]; ar += u[0] * w[1] - w[0] * u[1]; } var sg = ar < 0 ? -1 : 1, en = poly.map(function (a, i) { var b = poly[(i + 1) % n]; return norm([(b[1] - a[1]) * sg, -(b[0] - a[0]) * sg, 0]); });
  for (i = 0; i < n; i++) { var a = poly[i], b = poly[(i + 1) % n], N = en[i], p = en[(i + n - 1) % n], q = en[(i + 1) % n], na = dot(N, p) > .8 ? norm(add(N, p)) : N, nb = dot(N, q) > .8 ? norm(add(N, q)) : N; m.quad([a[0], a[1], -h / 2], [b[0], b[1], -h / 2], [b[0], b[1], h / 2], [a[0], a[1], h / 2], na, nb, nb, na, col); } return m; }
/* ---------- pipes along a path ---------- */
function round(pts, r, step) {   /* softens the corners, returns frames {p, t, n, b, u} with their share of the length */
  var o = [pts[0]], i, k; for (i = 1; i < pts.length - 1; i++) { var a = pts[i - 1], b = pts[i], c = pts[i + 1], u = norm(sub(a, b)), v = norm(sub(c, b)), d = Math.min(r, .45 * len(sub(a, b)), .45 * len(sub(c, b))), p = add(b, u, d), q = add(b, v, d); for (k = 0; k <= 10; k++) { var t = k / 10; o.push(add(add([b[0] * 2 * t * (1 - t), b[1] * 2 * t * (1 - t), b[2] * 2 * t * (1 - t)], p, (1 - t) * (1 - t)), q, t * t)); } } o.push(pts[pts.length - 1]);
  var f = [o[0]]; for (i = 1; i < o.length; i++) { var L = len(sub(o[i], o[i - 1])); if (L < 1e-7) continue; var n = Math.max(1, Math.round(L / step)); for (k = 1; k <= n; k++) f.push(add(o[i - 1], sub(o[i], o[i - 1]), k / n)); }
  return frames(f);
}
function frames(f) {
  var s = [0], i; for (i = 1; i < f.length; i++) s.push(s[i - 1] + len(sub(f[i], f[i - 1]))); var ts = f.map(function (p, i) { return norm(sub(f[Math.min(i + 1, f.length - 1)], f[Math.max(i - 1, 0)])); }), bs = ts.map(function (t) { return Math.abs(t[1]) > .97 ? null : norm(cross(t, [0, 1, 0])); }), first = bs.filter(Boolean)[0] || [1, 0, 0];
  return f.map(function (p, i) { if (!bs[i]) bs[i] = i ? bs[i - 1] : first; var t = ts[i], b = norm(add(bs[i], t, -dot(bs[i], t))); return { p: p, t: t, n: cross(b, t), b: b, u: s[i] / (s[s.length - 1] || 1), s: s[i] }; });
}
function around(f, r, a) { return add(add(f.p, f.n, r * cos(a)), f.b, r * sin(a)); }
function radial(f, a, s) { return [s * (f.n[0] * cos(a) + f.b[0] * sin(a)), s * (f.n[1] * cos(a) + f.b[1] * sin(a)), s * (f.n[2] * cos(a) + f.b[2] * sin(a))]; }
/* a pipe with a real wall, a closed solid. r may be a function of the frame. a0..a1 leaves the wall open between a1 and a0 */
function tube(path, r, wall, col, seg, a0, a1) {
  var m = new Mesh(), i, j, full = a0 === undefined, R = typeof r === 'function' ? r : function () { return r; }; seg = seg || (R(path[0]) > .2 ? 40 : 18); if (full) { a0 = 0; a1 = 2 * PI; }
  for (i = 0; i < path.length - 1; i++) { var f = path[i], g = path[i + 1], rf = R(f, i), rg = R(g, i + 1); for (j = 0; j < seg; j++) { var a = a0 + (a1 - a0) * j / seg, b = a0 + (a1 - a0) * (j + 1) / seg; m.quad(around(f, rf, a), around(g, rg, a), around(g, rg, b), around(f, rf, b), radial(f, a, 1), radial(g, a, 1), radial(g, b, 1), radial(f, b, 1), col); if (wall && wall < rf) m.quad(around(f, rf - wall, a), around(g, rg - wall, a), around(g, rg - wall, b), around(f, rf - wall, b), radial(f, a, -1), radial(g, a, -1), radial(g, b, -1), radial(f, b, -1), col); }
    if (!full) [[a0, -1], [a1, 1]].forEach(function (e) { var A = around(f, rf - wall, e[0]), B = around(g, rg - wall, e[0]), C = around(g, rg, e[0]), D = around(f, rf, e[0]), nn = norm(sub(radial(f, e[0] + PI / 2 * e[1], 1), [0, 0, 0])); m.quad(A, B, C, D, nn, nn, nn, nn, K.cut); }); }
  [[path[0], -1, R(path[0], 0)], [path[path.length - 1], 1, R(path[path.length - 1], path.length - 1)]].forEach(function (e) { var nn = [e[0].t[0] * e[1], e[0].t[1] * e[1], e[0].t[2] * e[1]]; for (j = 0; j < seg; j++) { var a = a0 + (a1 - a0) * j / seg, b = a0 + (a1 - a0) * (j + 1) / seg; if (wall && wall < e[2]) m.quad(around(e[0], e[2] - wall, a), around(e[0], e[2], a), around(e[0], e[2], b), around(e[0], e[2] - wall, b), nn, nn, nn, nn, col); else m.tri(e[0].p, around(e[0], e[2], a), around(e[0], e[2], b), nn, nn, nn, col); } });
  return m;
}
function pipe(pts, r, col, bend, wall) { return tube(round(pts, bend === undefined ? r * 2.6 : bend, Math.max(.06, r * .5)), r, wall === undefined ? Math.max(.012, r * .12) : wall, col || K.pipe); }
function rod(a, b, r, col) { var d = sub(b, a), L = len(d), t = norm(d), u = norm(Math.abs(t[1]) > .95 ? cross(t, [1, 0, 0]) : cross(t, [0, 1, 0])), v = cross(u, t); return new Mesh().add(cyl(r, L, col), [u[0], u[1], u[2], 0, t[0], t[1], t[2], 0, v[0], v[1], v[2], 0, a[0], a[1], a[2], 1]); }
function capsule(a, b, r0, r1, col) { var m = new Mesh(), d = sub(b, a), L = len(d), t = norm(d), u = norm(Math.abs(t[1]) > .95 ? cross(t, [1, 0, 0]) : cross(t, [0, 1, 0])), v = cross(u, t), o = [], k; for (k = 0; k <= 7; k++) o.push([r0 * sin(k / 7 * PI / 2), -r0 * cos(k / 7 * PI / 2)]); for (k = 0; k <= 7; k++) o.push([r1 * cos(k / 7 * PI / 2), L + r1 * sin(k / 7 * PI / 2)]); return m.add(lathe(o, 0, 2 * PI, 22, col), [u[0], u[1], u[2], 0, t[0], t[1], t[2], 0, v[0], v[1], v[2], 0, a[0], a[1], a[2], 1]); }
function spring(r, h, turns, w, col) { var f = [], n = Math.round(turns * 18), k; for (k = 0; k <= n; k++) { var a = k / 18 * 2 * PI; f.push([r * cos(a), h * k / n, r * sin(a)]); } var s = frames(f); return tube(s, w, 0, col, 8); }
function frame(f) { return [f.b[0], f.b[1], f.b[2], 0, f.t[0], f.t[1], f.t[2], 0, f.n[0], f.n[1], f.n[2], 0, f.p[0], f.p[1], f.p[2], 1]; }   /* y along the pipe, z up */
/* a pair of flanges with their bolts, axis y, middle at 0, for a pipe of outer radius r */
function flange(r, w, n, col, inner) { w = w || r * .22; n = n || (r > .35 ? 16 : r > .16 ? 12 : 8); var m = new Mesh(), R = r * 1.42 + .03, g = w * .06, k, b = Math.max(.012, r * .055), i = inner === undefined ? r * .88 : inner; [[-1], [1]].forEach(function (e) { m.add(lathe([[i, g], [R - .01, g], [R, g + .01], [R, w / 2 - .008], [R - .01, w / 2], [r * 1.1, w / 2], [r * 1.0, w * .95], [i, w * .95]], 0, 2 * PI, 60, col || K.flange), S(1, e[0], 1)); }); m.add(ring(i, r * 1.12, 2 * g, K.rubber), T(0, -g, 0)); for (k = 0; k < n; k++) { var a = (k + .5) * 2 * PI / n; m.add(bolt(b, w), T(r * 1.24 * sin(a), -w / 2, r * 1.24 * cos(a))); } return m; }

/* ---------- the stage ---------- */
var HEAD = '#version 300 es\nprecision highp float;precision highp int;\n';
var CLIP = 'uniform vec4 ca,cb;uniform float cm;uniform float cy;bool gone(vec3 p){if(p.y>cy)return true;if(cm<.5)return false;float a=dot(ca.xyz,p)-ca.w;if(cm<1.5)return a>0.;return a>0.&&dot(cb.xyz,p)-cb.w>0.;}\n';
var VS = HEAD + 'in vec3 p,n;in vec4 c;in vec3 m;uniform mat4 V,O,Z;out vec3 vp,vn,vo;out vec4 vc,vs;flat out vec3 vm;void main(){vec4 w=O*vec4(p,1.);vp=w.xyz;vo=p;mat3 R=mat3(O);vec3 s=vec3(dot(R[0],R[0]),dot(R[1],R[1]),dot(R[2],R[2]));vn=R*(n/s);vc=c;vm=m;vs=Z*w;gl_Position=V*w;}';
var FS = HEAD + CLIP + `in vec3 vp,vn,vo;in vec4 vc,vs;flat in vec3 vm;out vec4 o;
uniform vec3 E,L;uniform vec4 U;uniform float A,tm,dk,ao,fx;uniform vec2 rs;uniform highp sampler2DShadow sh;uniform sampler2D at;uniform vec4 tint;uniform vec2 sq;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .5*vn3(p)+.25*vn3(p*2.1+3.)+.125*vn3(p*4.3+7.)+.0625*vn3(p*8.7);}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 env(vec3 d,float r){float w=mix(.03,.6,r);vec3 top=mix(vec3(.86,.93,.98),vec3(.34,.41,.45),dk),hor=mix(vec3(.80,.84,.83),vec3(.20,.245,.25),dk),gr=mix(vec3(.50,.53,.50),vec3(.075,.09,.09),dk);
vec3 c=mix(hor,top,smoothstep(-w,.9+w,d.y));c=mix(gr,c,smoothstep(-w-.02,w+.02,d.y));float q=1./(1.+2.2*r);
float a=smoothstep(.80-w,.86+w*.7,dot(d,normalize(vec3(-.55,.78,.45))));c+=mix(1.7,2.5,dk)*q*a;
float b=smoothstep(.90-w,.93+w*.6,dot(d,normalize(vec3(.92,.30,.18))));c+=vec3(.92,1.,1.05)*mix(.8,1.5,dk)*q*b;
float s=smoothstep(.13+w*.6,.05,abs(atan(d.x,d.z)+1.35))*smoothstep(-.25-w,.05,d.y)*smoothstep(.95+w,.6,d.y);c+=vec3(1.,.97,.92)*mix(.7,1.3,dk)*q*s;return c;}
vec3 neutral(vec3 c){float s=.76,x=min(c.r,min(c.g,c.b)),f=x<.08?x-6.25*x*x:.04;c-=f;float k=max(c.r,max(c.g,c.b));if(k<s)return c;float d=1.-s,n=1.-d*d/(k+d-s);c*=n/k;return mix(c,vec3(n),1.-1./(.15*(k-n)+1.));}
float shade(vec3 n){vec3 q=vs.xyz/vs.w*.5+.5;if(q.x<.0||q.x>1.||q.y<0.||q.y>1.||q.z>1.)return 1.;float nl=max(dot(n,L),0.),b=.0006+.0022*(1.-nl),r=fx/2048.,t=h3(vec3(gl_FragCoord.xy,3.))*6.283,s=0.;for(int i=0;i<14;i++){float k=sqrt((float(i)+.5)/14.)*r,a=float(i)*2.39996+t;s+=texture(sh,vec3(q.xy+k*vec2(cos(a),sin(a)),q.z-b));}return s/14.;}
void main(){
if(gone(vp)||vc.a*A<.004)discard;
if(U.w>0.){o=vec4(U.rgb,U.w);return;}if(U.w<0.){o=vec4(vc.rgb,vc.a*A);return;}
float kd=vm.z,ro=vm.y,me=vm.x;vec3 e=normalize(E-vp),n=normalize(vn),al=lin(mix(vc.rgb,tint.rgb,tint.a));float alpha=vc.a*A;vec3 P=vp;bool cap=false;
if(!gl_FrontFacing){if(cm>.5&&kd!=6.&&kd<11.){cap=true;vec3 d=-e;float ta=-(dot(ca.xyz,E)-ca.w)/dot(ca.xyz,d),da=dot(ca.xyz,d);vec3 cn=ca.xyz;float t=da<0.?ta:1e9;if(cm>1.5){float db=dot(cb.xyz,d),tb=-(dot(cb.xyz,E)-cb.w)/db;if(db<0.&&tb<t){t=tb;cn=cb.xyz;}}n=cn;P=E+d*t;kd=7.;al=lin(vec3(.86,.43,.28));ro=.6;me=0.;}else n=-n;}
float occ=1.;
if(kd==1.){float f=fbm(vo*3.1),g=vn3(vo*38.),h=f*.05+g*.004;al*=.88+.18*f+.05*g;al*=mix(1.,.90,smoothstep(.80,.86,vn3(vo*21.)));vec3 dx=dFdx(vp),dy=dFdy(vp);vec3 r1=cross(dy,n),r2=cross(n,dx);float dt=dot(dx,r1);n=normalize(abs(dt)*n-sign(dt)*(dFdx(h)*r1+dFdy(h)*r2)*.5);}
else if(kd==2.){float g=vn3(vo*26.);ro=clamp(ro+.10*(vn3(vo*5.)-.5),.05,1.);vec3 q=vec3(vn3(vo*31.),vn3(vo*31.+9.),vn3(vo*31.+19.))-.5;float far=clamp(1.6-length(E-vp)*.11,0.,1.);n=normalize(n+q*.045*far);al*=.97+.06*g;}
else if(kd==4.){ro=clamp(ro+.12*(vn3(vec3(vo.x*9.,vo.y*90.,vo.z*9.))-.5),.05,1.);}
else if(kd==5.){float f=fbm(vo*2.3),g=vn3(vo*16.),s=smoothstep(.70,.78,vn3(vo*9.));al*=.62+.62*f+.22*g;al=mix(al,lin(vec3(.70,.66,.58)),s*.45);}
else if(kd==7.){vec3 a=abs(n);vec2 q=a.y>.7?P.xz:a.x>a.z?P.zy:P.xy;float v=(q.x+q.y)*sq.x,w=fwidth(v),l=1.-smoothstep(.10-w,.10+w,abs(fract(v)-.5));l*=clamp(1.4-w*2.2,0.,1.);al=mix(al,al*.42,l*.75);}
else if(kd==6.){float cz=vn3(vec3(P.xz*3.2+tm*.22,tm*.35))*vn3(vec3(P.zy*3.4-tm*.2,tm*.3+5.));al*=.82+1.1*cz;}
else if(kd==11.){vec2 q=P.xz;float a=sin(q.x*5.2+tm*1.7)+sin(q.y*6.1-tm*1.3)+sin((q.x+q.y)*8.3+tm*2.1)*.6;float b=cos(q.x*4.7-tm*1.1)+cos(q.y*5.4+tm*1.9)+cos((q.x-q.y)*7.7+tm*1.6)*.6;n=normalize(n+vec3(a,0.,b)*.022);}
if(dot(n,e)<0.&&!cap)n=normalize(n+e*(-dot(n,e)+.02));
float nv=clamp(dot(n,e),.02,1.),sd=cap?1.:shade(n),ac=ao>.5?texture(at,gl_FragCoord.xy/rs).r:1.;if(A<.999||kd==6.||kd==11.)ac=1.;
vec3 F0=mix(vec3(.04),al,me),df=al*(1.-me);float nl=max(dot(n,L),0.);vec3 h=normalize(L+e);float nh=max(dot(n,h),0.),vh=max(dot(e,h),0.),a2=max(ro*ro,.012);a2*=a2;
float D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.)),k=pow(ro+1.,2.)/8.,G=1./((nl*(1.-k)+k)*(nv*(1.-k)+k)*4.);vec3 Fr=F0+(1.-F0)*pow(1.-vh,5.);
vec3 key=vec3(1.,.965,.91)*mix(2.35,2.1,dk);vec3 c=(df/3.14159*(1.-Fr)+min(D*G,14.)*Fr)*nl*key*sd*1.15;
vec3 am=mix(mix(vec3(.40,.43,.41),vec3(.10,.125,.125),dk),mix(vec3(.80,.88,.94),vec3(.31,.37,.40),dk),n.y*.5+.5);am+=mix(.05,.10,dk)*vec3(.8,.95,1.)*max(dot(n,normalize(vec3(.9,.25,.2))),0.);c+=df*am*ac;
vec4 r4=ro*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a4=min(r4.x*r4.x,exp2(-9.28*nv))*r4.x+r4.y;vec2 ab=vec2(-1.04,1.04)*a4+r4.zw;vec3 sp=env(reflect(-e,n),ro)*(F0*ab.x+ab.y)*mix(ac,1.,.35)*mix(.55+.45*sd,1.,.4);c+=sp;
if(kd==6.||kd==11.){float f=pow(1.-nv,4.);alpha=clamp(alpha+f*.35,0.,1.);}
if(vm.z==8.){float f=pow(1.-nv,3.);alpha=clamp(vc.a*A+f*.75+max(sp.r,max(sp.g,sp.b))*.35,0.,1.);}
c=pow(neutral(c),vec3(1./2.2));c+=(h3(vec3(gl_FragCoord.xy,1.))-.5)/255.;o=vec4(c,alpha);}`;
var VD = HEAD + 'in vec3 p;uniform mat4 V,O;out vec3 vp;void main(){vec4 w=O*vec4(p,1.);vp=w.xyz;gl_Position=V*w;}', FD = HEAD + CLIP + 'in vec3 vp;out vec4 o;void main(){if(gone(vp))discard;o=vec4(1.);}';
var VQ = HEAD + 'in vec2 q;out vec2 uv;void main(){uv=q*.5+.5;gl_Position=vec4(q,0.,1.);}';
/* contact shading: how much of the space in front of a point is closed */
var FA = HEAD + `in vec2 uv;out vec4 o;uniform sampler2D d;uniform vec4 pj;uniform vec2 px;uniform float R;
float zl(vec2 u){float z=texture(d,u).r*2.-1.;return pj.w/(z+pj.z);}
vec3 at(vec2 u){float z=zl(u);return vec3((u*2.-1.)*pj.xy*z,-z);}
float h(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){float r=texture(d,uv).r;if(r>.99999){o=vec4(1.);return;}vec3 p=at(uv);vec3 a=at(uv+vec2(px.x,0.))-p,b=p-at(uv-vec2(px.x,0.)),c=at(uv+vec2(0.,px.y))-p,e=p-at(uv-vec2(0.,px.y));vec3 x=abs(a.z)<abs(b.z)?a:b,y=abs(c.z)<abs(e.z)?c:e,n=normalize(cross(x,y));
float s=0.,t=h(gl_FragCoord.xy)*6.2832,k=min(R/(-p.z)/pj.y*.5,.22);for(int i=0;i<16;i++){float q=(float(i)+.5)/16.,g=t+q*6.2832*5.;vec2 u=uv+vec2(cos(g)*px.x/px.y,sin(g))*q*k;vec3 v=at(u)-p;float vv=dot(v,v),vn=dot(v,n);s+=max(0.,vn-.004*(-p.z))/(vv+.02*R*R)*smoothstep(R*R*2.,R*R*.2,vv);}
o=vec4(vec3(clamp(1.-s*R*.17,0.,1.)),1.);}`;
var FB = HEAD + 'in vec2 uv;out vec4 o;uniform sampler2D d,s;uniform vec2 px;uniform vec4 pj;float zl(vec2 u){float z=texture(d,u).r*2.-1.;return pj.w/(z+pj.z);}void main(){float z=zl(uv),w=0.,t=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){vec2 u=uv+vec2(float(i),float(j))*px;float k=1./(1e-3+abs(zl(u)-z)/z*60.+.15);t+=texture(s,u).r*k;w+=k;}o=vec4(vec3(t/w),1.);}';
/* the ground: it takes the shadow and fades into the page */
var FG = HEAD + 'in vec3 vp;in vec4 vs;out vec4 o;uniform vec3 E,ctr;uniform vec4 f0,g0,bg;uniform highp sampler2DShadow sh;uniform sampler2D at;uniform vec2 rs;uniform float dk,R,cell,fx,ao;float h(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}void main(){vec2 q=vp.xz-ctr.xz;float d=length(q)/R;float a=smoothstep(1.,.25,d);if(a<.003)discard;vec3 s=vs.xyz/vs.w*.5+.5;float l=0.,t=h(gl_FragCoord.xy)*6.283;for(int i=0;i<20;i++){float k=sqrt((float(i)+.5)/20.)*fx*2.2/2048.,b=float(i)*2.39996+t;l+=texture(sh,vec3(s.xy+k*vec2(cos(b),sin(b)),s.z-.0012));}l/=20.;if(s.x<0.||s.x>1.||s.y<0.||s.y>1.)l=1.;vec2 g=abs(fract(q/cell-.5)-.5)/fwidth(q/cell);float ln=1.-min(min(g.x,g.y),1.);vec3 c=mix(f0.rgb,g0.rgb,ln*.6*smoothstep(1.,.2,d));float ac=ao>.5?texture(at,gl_FragCoord.xy/rs).r:1.;c*=mix(mix(.62,.42,dk),1.,l)*mix(.45,1.,ac);float gl=exp(-dot(q,q)/(R*R*.10));c+=gl*mix(.0,.035,dk);c+=(h(gl_FragCoord.xy+7.)-.5)/255.;o=vec4(c,a);}';

function stage(cv, box_, opt) {
  opt = opt || {}; var gl = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: false, powerPreference: 'high-performance' }); if (!gl) return { ok: false };
  function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
  function prog(v, f) { var p = gl.createProgram(), a = sh(gl.VERTEX_SHADER, v), b = sh(gl.FRAGMENT_SHADER, f), i, n, u = {}; gl.attachShader(p, a); gl.attachShader(p, b); ['p', 'n', 'c', 'm'].forEach(function (k, i) { gl.bindAttribLocation(p, i, k); }); gl.bindAttribLocation(p, 0, v === VQ ? 'q' : 'p'); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) + gl.getShaderInfoLog(a) + gl.getShaderInfoLog(b)); n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (i = 0; i < n; i++) { var q = gl.getActiveUniform(p, i).name; u[q] = gl.getUniformLocation(p, q); } return { p: p, u: u }; }
  var PM = prog(VS, FS), PD = prog(VD, FD), PG = prog(VS, FG), PA = prog(VQ, FA), PB = prog(VQ, FB);
  var small = Math.min(root.innerWidth || 1e4, root.innerHeight || 1e4) < 600, SZ = small ? 1536 : 2048, low = 0;
  function tex(w, h, fi, f, t, lin) { var x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, fi, w, h, 0, f, t, null); var m = lin ? gl.LINEAR : gl.NEAREST; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, m); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, m); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return x; }
  function fbo(c, d) { var f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); if (c) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, c, 0); else { gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); } if (d) gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, d, 0); return f; }
  var st = tex(SZ, SZ, gl.DEPTH_COMPONENT24, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, true); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); var sf = fbo(null, st), aw = 0, ah = 0, dt, a1, a2, df, f1, f2;
  function sized(w, h) { if (w === aw && h === ah) return; [dt, a1, a2].forEach(function (x) { if (x) gl.deleteTexture(x); }); [df, f1, f2].forEach(function (x) { if (x) gl.deleteFramebuffer(x); }); aw = w; ah = h; dt = tex(w, h, gl.DEPTH_COMPONENT24, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT); a1 = tex(w, h, gl.R8, gl.RED, gl.UNSIGNED_BYTE, true); a2 = tex(w, h, gl.R8, gl.RED, gl.UNSIGNED_BYTE, true); df = fbo(null, dt); f1 = fbo(a1); f2 = fbo(a2); }
  var qb = gl.createBuffer(), qv = gl.createVertexArray(); gl.bindVertexArray(qv); gl.bindBuffer(gl.ARRAY_BUFFER, qb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
  var AT = [['p', 3], ['n', 3], ['c', 4], ['m', 3]], bufs = [];
  function up(m, dyn) { var o = { count: m.p.length / 3, m: dyn ? m : null, b: {}, v: gl.createVertexArray() }; gl.bindVertexArray(o.v); if (!m.m || m.m.length !== m.p.length) { m.m = new Float32Array(m.p.length); } AT.forEach(function (k, i) { var b = o.b[k[0]] = gl.createBuffer(), d = m[k[0]] instanceof Float32Array ? m[k[0]] : new Float32Array(m[k[0]]); if (dyn) m[k[0]] = d; gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, dyn ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, k[1], gl.FLOAT, false, 0, 0); }); gl.bindVertexArray(null); bufs.push(o); return o; }
  function drop(o) { AT.forEach(function (k) { gl.deleteBuffer(o.b[k[0]]); }); gl.deleteVertexArray(o.v); var i = bufs.indexOf(o); if (i >= 0) bufs.splice(i, 1); }
  function re(o, k) { gl.bindBuffer(gl.ARRAY_BUFFER, o.b[k]); gl.bufferSubData(gl.ARRAY_BUFFER, 0, o.m[k]); }
  var gq = (function () { var m = new Mesh(), n = [0, 1, 0]; m.quad([-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1], n, n, n, n, [1, 1, 1, 1]); return up(m); })(); bufs = [];
  var self = { ok: true, gl: gl, U: up, re: re, drop: drop, cam: { yaw: -.32, pitch: .36, d: 25, c: [0, 2.2, 0] }, W: 1, H: 1, dark: false, eye: [0, 0, 0], VP: ID, ground: { y: 0, r: 19, cell: 2, c: [0, 0, 0] }, light: { c: [0, 2, 0], r: 14 }, clip: null, hatch: 13, soft: 2.6, aoR: .7, time: 0, labs: [], far: 200, lens: 1, min: 1.5, max: 60 };
  self.free = function () { bufs.slice().forEach(drop); self.labs = []; if (box_) box_.innerHTML = ''; };
  var qu = [], ID32 = new Float32Array(ID);
  /* everything asked for in one frame is kept, then drawn once per pass */
  self.draw = function (o, t, p) { if (o && o.count) qu.push({ o: o, t: t ? new Float32Array(t) : ID32, p: p || {} }); };
  function clipU(u, p) { var c = p.whole ? null : (p.cut || self.clip); gl.uniform1f(u.cm, c ? (c.b ? 2 : 1) : 0); if (c) { gl.uniform4fv(u.ca, c.a); if (c.b) gl.uniform4fv(u.cb, c.b); } gl.uniform1f(u.cy, p.clip === undefined ? 1e6 : p.clip); }
  function solid(q) { return !q.p.flat && !q.p.t && (q.p.alpha === undefined || q.p.alpha > .98); }
  self.matrices = function () {
    var c = self.cam, asp = self.W / self.H, n = Math.max(.05, c.d * .02), F = self.far, fov = c.fov || .62, q = self.lens / Math.tan(fov / 2), d = c.d * self.lens * (self.fit ? self.fit(asp) : 1), e = self.eye = [c.c[0] + d * cos(c.pitch) * sin(c.yaw), c.c[1] + d * sin(c.pitch), c.c[2] + d * cos(c.pitch) * cos(c.yaw)];
    var z = norm(sub(e, c.c)), x = norm(cross([0, 1, 0], z)), y = cross(z, x), v = [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]; self.pj = [asp / q, 1 / q, (F + n) / (n - F), 2 * F * n / (n - F)]; self.axes = [x, y, z]; return (self.VP = mul([q / asp, 0, 0, 0, 0, q, 0, 0, 0, 0, self.pj[2], -1, 0, 0, self.pj[3], 0], v));
  };
  self.flush = function () {
    var VP = new Float32Array(self.matrices()), L = norm(opt.light || [-.42, .86, .55]), c = self.light.c, r = self.light.r, z = L, x = norm(cross([0, 1, 0], z)), y = cross(z, x), LV = new Float32Array(mul([1 / r, 0, 0, 0, 0, 1 / r, 0, 0, 0, 0, -1 / (2 * r), 0, 0, 0, 0, 1], [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, c), -dot(y, c), -dot(z, c), 1])), w = cv.width, h = cv.height, i, q, u, on = low < 2;
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(true); gl.disable(gl.CULL_FACE);
    /* 1 the shadow map */
    gl.useProgram(PD.p); u = PD.u; gl.bindFramebuffer(gl.FRAMEBUFFER, sf); gl.viewport(0, 0, SZ, SZ); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(u.V, false, LV); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 3); qu.forEach(function (q) { if (!solid(q) || q.p.nosh) return; clipU(u, q.p); gl.uniformMatrix4fv(u.O, false, q.t); gl.bindVertexArray(q.o.v); gl.drawArrays(gl.TRIANGLES, 0, q.o.count); }); gl.disable(gl.POLYGON_OFFSET_FILL);
    /* 2 depth from the eye and contact shading, at half size */
    if (on) { sized(Math.max(2, w >> 1), Math.max(2, h >> 1)); gl.bindFramebuffer(gl.FRAMEBUFFER, df); gl.viewport(0, 0, aw, ah); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniformMatrix4fv(u.V, false, VP); qu.forEach(function (q) { if (!solid(q)) return; clipU(u, q.p); gl.uniformMatrix4fv(u.O, false, q.t); gl.bindVertexArray(q.o.v); gl.drawArrays(gl.TRIANGLES, 0, q.o.count); });
      if (self.ground) { var g = self.ground; clipU(u, { whole: 1 }); gl.uniformMatrix4fv(u.O, false, new Float32Array(M(T(g.c[0], g.y, g.c[2]), S(g.r, 1, g.r)))); gl.bindVertexArray(gq.v); gl.drawArrays(gl.TRIANGLES, 0, 6); }
      gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(qv); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, dt); gl.useProgram(PA.p); gl.bindFramebuffer(gl.FRAMEBUFFER, f1); gl.uniform1i(PA.u.d, 0); gl.uniform4fv(PA.u.pj, self.pj); gl.uniform2f(PA.u.px, 1 / aw, 1 / ah); gl.uniform1f(PA.u.R, self.aoR); gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.useProgram(PB.p); gl.bindFramebuffer(gl.FRAMEBUFFER, f2); gl.uniform1i(PB.u.d, 0); gl.uniform1i(PB.u.s, 1); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, a1); gl.uniform2f(PB.u.px, 1 / aw, 1 / ah); gl.uniform4fv(PB.u.pj, self.pj); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.enable(gl.DEPTH_TEST); }
    /* 3 the picture */
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); var bg = self.dark ? [.078, .11, .11] : [.969, .976, .973]; gl.clearColor(bg[0], bg[1], bg[2], 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, on ? a2 : null); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, st);
    if (self.ground) { var g = self.ground; gl.useProgram(PG.p); u = PG.u; gl.uniformMatrix4fv(u.V, false, VP); gl.uniformMatrix4fv(u.Z, false, LV); gl.uniformMatrix4fv(u.O, false, new Float32Array(M(T(g.c[0], g.y, g.c[2]), S(g.r, 1, g.r)))); gl.uniform1i(u.sh, 0); gl.uniform1i(u.at, 1); gl.uniform2f(u.rs, w, h); gl.uniform3fv(u.ctr, g.c); gl.uniform4fv(u.f0, self.dark ? [.125, .168, .168, 1] : [.875, .905, .892, 1]); gl.uniform4fv(u.g0, self.dark ? [.22, .29, .275, 1] : [.70, .765, .745, 1]); gl.uniform1f(u.dk, self.dark ? 1 : 0); gl.uniform1f(u.R, g.r); gl.uniform1f(u.cell, g.cell); gl.uniform1f(u.fx, self.soft); gl.uniform1f(u.ao, on ? 1 : 0); gl.depthMask(false); if (self.eye[1] > g.y) { gl.bindVertexArray(gq.v); gl.drawArrays(gl.TRIANGLES, 0, 6); } gl.depthMask(true); }
    gl.useProgram(PM.p); u = PM.u; gl.uniformMatrix4fv(u.V, false, VP); gl.uniformMatrix4fv(u.Z, false, LV); gl.uniform3fv(u.E, self.eye); gl.uniform3fv(u.L, L); gl.uniform1f(u.tm, self.time % 1000); gl.uniform1f(u.dk, self.dark ? 1 : 0); gl.uniform1f(u.ao, on ? 1 : 0); gl.uniform1f(u.fx, self.soft); gl.uniform2f(u.rs, w, h); gl.uniform1i(u.sh, 0); gl.uniform1i(u.at, 1); gl.uniform2f(u.sq, self.hatch, 0);
    qu.forEach(function (q) { var p = q.p; clipU(u, p); gl.uniformMatrix4fv(u.O, false, q.t); gl.uniform4fv(u.U, p.flat || [0, 0, 0, 0]); gl.uniform4fv(u.tint, p.tint || [0, 0, 0, 0]); gl.uniform1f(u.A, p.alpha === undefined ? 1 : p.alpha); if (p.t || p.nw) gl.depthMask(false); if (p.over) gl.disable(gl.DEPTH_TEST); if (det(q.t) < 0) gl.frontFace(gl.CW); gl.bindVertexArray(q.o.v); if (p.back) { gl.enable(gl.CULL_FACE); gl.cullFace(gl.FRONT); gl.drawArrays(gl.TRIANGLES, 0, q.o.count); gl.cullFace(gl.BACK); gl.drawArrays(gl.TRIANGLES, 0, q.o.count); gl.disable(gl.CULL_FACE); } else { if (p.cull) { gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK); } gl.drawArrays(gl.TRIANGLES, 0, q.o.count); if (p.cull) gl.disable(gl.CULL_FACE); } gl.frontFace(gl.CCW); if (p.over) gl.enable(gl.DEPTH_TEST); gl.depthMask(true); });
    gl.bindVertexArray(null); qu = [];
  };
  self.project = function (p) { var V = self.VP, c = [0, 1, 3].map(function (r) { return V[r] * p[0] + V[r + 4] * p[1] + V[r + 8] * p[2] + V[r + 12]; }); return [(c[0] / c[2] * .5 + .5) * self.W, (.5 - c[1] / c[2] * .5) * self.H, c[2]]; };
  /* labels: important ones first; one that finds no room is hidden. keep = boxes [x, y, w, h] that stay free */
  self.label = function (t, p, cls, first) { if (!t || !box_) return null; var e = document.createElement('span'); e.className = 'o3-l' + (cls ? ' ' + cls : ''); e.textContent = t; box_.appendChild(e); var l = { e: e, p: p, g: !!first, on: true }; self.labs.push(l); return l; };
  self.place = function (keep) {
    var put = (keep || []).map(function (k) { return [k[0], k[1], k[2], k[3], k[4] === 2 ? 0 : 1]; }), W = self.W, H = self.H; self.labs.filter(function (l) { return l.g; }).concat(self.labs.filter(function (l) { return !l.g; })).forEach(function (l) {
      var s = self.project(l.p), X = s[0], Y = s[1], k; if (!l.on || !(s[2] > 0 && X > 10 && X < W - 10 && Y > 8 && Y < H - 8)) { l.e.style.visibility = 'hidden'; return; } if (!l.w || l.n !== l.e.textContent.length) { l.w = l.e.offsetWidth; l.hh = l.e.offsetHeight; l.n = l.e.textContent.length; } X = clamp(X, l.w / 2 + 4, W - l.w / 2 - 4);
      for (k = 0; k < 6; k++) { var hit = put.filter(function (q) { return !(q[4] && l.g) && Math.abs(q[0] - X) < (q[2] + l.w) / 2 + 3 && Math.abs(q[1] - Y) < (q[3] + l.hh) / 2 + 3; })[0]; if (!hit) break; Y = Y < hit[1] ? hit[1] - (hit[3] + l.hh) / 2 - 4 : hit[1] + (hit[3] + l.hh) / 2 + 4; } if (k === 6 && !l.g) { l.e.style.visibility = 'hidden'; return; } put.push([X, Y, l.w, l.hh]); l.e.style.visibility = 'visible'; l.e.style.transform = 'translate(-50%,-50%) translate(' + X.toFixed(1) + 'px,' + Y.toFixed(1) + 'px)'; }); };
  self.resize = function () { var r = cv.getBoundingClientRect(), k = Math.min(low ? 1.25 : 2, root.devicePixelRatio || 1), w, h; self.W = Math.max(1, r.width); self.H = Math.max(1, r.height); w = Math.round(self.W * k); h = Math.round(self.H * k); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } self.dirty = true; };
  /* a slow machine gets fewer pixels first, then no contact shading */
  var slow = 0, seen = 0; self.pace = function (ms) { if (opt.fixed) return; seen++; if (seen < 12) return; slow = ms > 42 ? slow + 1 : Math.max(0, slow - .5); if (slow > 14 && low < 2) { low++; slow = 0; self.resize(); } }; self.quality = function (v) { if (v !== undefined) { low = v; self.resize(); } return low; };
  /* turning with one finger or the mouse, zoom with two fingers or the buttons; the wheel keeps scrolling the page */
  var goal = null, vel = [0, 0], pt = {}, two = 0, calm = root.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, moved = 0; self.calm = calm; self.lo = -.05; self.hi = 1.45;
  function turn(dx, dy) { var c = self.cam; c.yaw -= dx; c.pitch = clamp(c.pitch + dy, self.lo, self.hi); self.dirty = true; }
  cv.addEventListener('pointerdown', function (e) { pt[e.pointerId] = [e.clientX, e.clientY]; try { cv.setPointerCapture(e.pointerId); } catch (x) {} goal = null; two = 0; vel = [0, 0]; moved = 0; });
  cv.addEventListener('pointermove', function (e) { if (!pt[e.pointerId]) return; var id = Object.keys(pt), o = pt[e.pointerId], dx = e.clientX - o[0], dy = e.clientY - o[1]; moved += Math.abs(dx) + Math.abs(dy); pt[e.pointerId] = [e.clientX, e.clientY]; if (id.length === 1) { vel = [dx * .007, dy * .006]; turn(vel[0], vel[1]); } else { var a = pt[id[0]], b = pt[id[1]], l = Math.hypot(a[0] - b[0], a[1] - b[1]); if (two) self.zoom(two / l); two = l; } });
  ['pointerup', 'pointercancel'].forEach(function (n) { cv.addEventListener(n, function (e) { var had = pt[e.pointerId]; delete pt[e.pointerId]; two = 0; if (had && n === 'pointerup' && moved < 6 && self.onpick) { var r = cv.getBoundingClientRect(); self.onpick(self.ray(e.clientX - r.left, e.clientY - r.top)); } }); });
  self.ray = function (x, y) { var c = self.pj, a = self.axes, u = (x / self.W * 2 - 1) * c[0], v = (1 - y / self.H * 2) * c[1]; return { o: self.eye, d: norm([a[0][0] * u + a[1][0] * v - a[2][0], a[0][1] * u + a[1][1] * v - a[2][1], a[0][2] * u + a[1][2] * v - a[2][2]]) }; };
  self.zoom = function (k) { goal = null; self.cam.d = clamp(self.cam.d * k, self.min, self.max); self.dirty = true; };
  cv.addEventListener('keydown', function (e) { var k = { ArrowLeft: [.12, 0], ArrowRight: [-.12, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1] }[e.key]; if (k) { turn(k[0], k[1]); e.preventDefault(); } if (e.key === '+' || e.key === '=') self.zoom(.85); if (e.key === '-') self.zoom(1.18); });
  self.fly = function (v) { goal = v; self.dirty = true; }; self.jump = function (v) { goal = null; self.cam = { yaw: v.yaw, pitch: v.pitch, d: v.d, c: v.c.slice(), fov: v.fov }; self.dirty = true; };
  self.move = function (dt) { var c = self.cam, k, i, b = false; if (goal) { k = calm ? 1 : 1 - Math.exp(-dt * 4.2); var dy = goal.yaw - c.yaw; dy -= Math.round(dy / (2 * PI)) * 2 * PI; c.yaw += dy * k; c.pitch += (goal.pitch - c.pitch) * k; c.d += (goal.d - c.d) * k; for (i = 0; i < 3; i++) c.c[i] += (goal.c[i] - c.c[i]) * k; b = true; if (Math.abs(goal.d - c.d) / goal.d + Math.abs(dy) + len(sub(goal.c, c.c)) / goal.d < .002) goal = null; } else if (!Object.keys(pt).length && Math.abs(vel[0]) + Math.abs(vel[1]) > .0004) { if (!calm) turn(vel[0], vel[1]); k = Math.exp(-dt * 6); vel = [vel[0] * k, vel[1] * k]; b = true; } return b; };
  self.busy = function () { return !!goal || Object.keys(pt).length > 0; };
  return self;
}
root.M3 = { sub: sub, add: add, cross: cross, dot: dot, len: len, norm: norm, mul: mul, T: T, S: S, RX: RX, RY: RY, RZ: RZ, M: M, ID: ID, clamp: clamp, lerp: lerp, rnd: rnd, hex: hex, mat: mat, K: K, WATER: WATER, SURF: SURF, RAW: [0, 0, 0, -1], Mesh: Mesh, box: box, lathe: lathe, ears: ears, cyl: cyl, ring: ring, sphere: sphere, prism: prism, bolt: bolt, extrude: extrude, round: round, frames: frames, around: around, radial: radial, tube: tube, pipe: pipe, rod: rod, capsule: capsule, spring: spring, frame: frame, flange: flange, stage: stage };
})(typeof window !== 'undefined' ? window : this);
