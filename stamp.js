/* stamp.js: the QR stamp on a printed calculation, and the check shown when somebody scans it.
   YPStamp.svg(text) draws a QR code (byte mode, level M, versions 1 to 25). Nothing is sent anywhere: the values travel in the link. */
(function (root) {
'use strict';
/* level M: error words per block, number of blocks, for versions 1 to 25 */
var ECW = [0,10,16,26,18,24,16,18,22,22,26,30,22,22,24,24,28,28,26,26,26,26,28,28,28,28], BLK = [0,1,1,1,2,2,4,4,4,5,5,5,8,9,9,10,10,11,13,14,16,17,17,18,20,21];
var EXP = [], LOG = [], i, x = 1;
for (i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 256) x ^= 285; }
function mul(a, b) { return a && b ? EXP[(LOG[a] + LOG[b]) % 255] : 0; }
function raw(v) { var r = (16 * v + 128) * v + 64; if (v >= 2) { var n = Math.floor(v / 7) + 2; r -= (25 * n - 10) * n - 55; if (v >= 7) r -= 36; } return Math.floor(r / 8); }
function gen(n) { var g = [1]; for (var k = 0; k < n; k++) { var h = g.concat(0); for (var j = 0; j < g.length; j++) h[j + 1] ^= mul(g[j], EXP[k]); g = h; } return g; }
function rem(d, g) { var r = d.concat(new Array(g.length - 1).fill(0)); for (var k = 0; k < d.length; k++) { var f = r[k]; if (f) for (var j = 0; j < g.length; j++) r[k + j] ^= mul(g[j], f); } return r.slice(d.length); }
function matrix(text) {
  var b = [], u = unescape(encodeURIComponent(text)), k, j, v = 1;
  for (k = 0; k < u.length; k++) b.push(u.charCodeAt(k));
  while (v <= 25 && raw(v) - ECW[v] * BLK[v] < b.length + (v < 10 ? 2 : 3)) v++;
  if (v > 25) return null;
  var total = raw(v), data = total - ECW[v] * BLK[v], bits = [], put = function (val, n) { for (var q = n - 1; q >= 0; q--) bits.push(val >> q & 1); };
  put(4, 4); put(b.length, v < 10 ? 8 : 16); b.forEach(function (c) { put(c, 8); });
  put(0, Math.min(4, data * 8 - bits.length)); while (bits.length % 8) bits.push(0);
  var w = []; for (k = 0; k < bits.length; k += 8) w.push(parseInt(bits.slice(k, k + 8).join(''), 2));
  for (k = 0; w.length < data; k++) w.push(k % 2 ? 17 : 236);
  var nb = BLK[v], short = Math.floor(data / nb), longFrom = nb - data % nb, g = gen(ECW[v]), D = [], E = [], at = 0, out = [];
  for (k = 0; k < nb; k++) { var len = short + (k >= longFrom ? 1 : 0); D.push(w.slice(at, at + len)); at += len; E.push(rem(D[k], g)); }
  for (j = 0; j <= short; j++) for (k = 0; k < nb; k++) if (j < D[k].length) out.push(D[k][j]);
  for (j = 0; j < ECW[v]; j++) for (k = 0; k < nb; k++) out.push(E[k][j]);
  var n = 17 + 4 * v, M = [], F = []; for (k = 0; k < n; k++) { M.push(new Array(n).fill(0)); F.push(new Array(n).fill(0)); }
  var set = function (r, c, d) { M[r][c] = d ? 1 : 0; F[r][c] = 1; };
  for (k = 0; k < n; k++) { set(6, k, k % 2 === 0); set(k, 6, k % 2 === 0); }
  [[3, 3], [3, n - 4], [n - 4, 3]].forEach(function (p) { for (var r = -4; r <= 4; r++) for (var c = -4; c <= 4; c++) { var y = p[0] + r, z = p[1] + c, m = Math.max(Math.abs(r), Math.abs(c)); if (y >= 0 && z >= 0 && y < n && z < n) set(y, z, m !== 2 && m !== 4); } });
  if (v > 1) { var na = Math.floor(v / 7) + 2, step = Math.ceil((v * 4 + 4) / (na * 2 - 2)) * 2, pos = [6]; for (k = 0; k < na - 1; k++) pos.splice(1, 0, n - 7 - k * step);
    pos.forEach(function (r, a) { pos.forEach(function (c, e) { if ((a === 0 && e === 0) || (a === 0 && e === na - 1) || (a === na - 1 && e === 0)) return; for (var y = -2; y <= 2; y++) for (var z = -2; z <= 2; z++) set(r + y, c + z, Math.max(Math.abs(y), Math.abs(z)) !== 1); }); }); }
  if (v >= 7) { var q = v; for (k = 0; k < 12; k++) q = q << 1 ^ (q >> 11) * 7973; q = v << 12 | q; for (k = 0; k < 18; k++) { var bit = q >> k & 1, a1 = n - 11 + k % 3, b1 = Math.floor(k / 3); set(a1, b1, bit); set(b1, a1, bit); } }
  var format = function (mask) { var d = mask, r = d; for (var t = 0; t < 10; t++) r = r << 1 ^ (r >> 9) * 1335; var f = (d << 10 | r) ^ 21522, at2 = function (t) { return f >> t & 1; };   /* level M is 00 */
    for (t = 0; t <= 5; t++) set(t, 8, at2(t)); set(7, 8, at2(6)); set(8, 8, at2(7)); set(8, 7, at2(8)); for (t = 9; t < 15; t++) set(8, 14 - t, at2(t));
    for (t = 0; t < 8; t++) set(8, n - 1 - t, at2(t)); for (t = 8; t < 15; t++) set(n - 15 + t, 8, at2(t)); set(n - 8, 8, 1); };
  format(0);
  var idx = 0; for (var right = n - 1; right >= 1; right -= 2) { if (right === 6) right = 5; for (var vert = 0; vert < n; vert++) for (j = 0; j < 2; j++) { var c2 = right - j, r2 = (right + 1 & 2) === 0 ? n - 1 - vert : vert; if (!F[r2][c2]) { M[r2][c2] = idx < out.length * 8 ? out[idx >> 3] >> 7 - (idx & 7) & 1 : 0; idx++; } } }
  var MASK = [function (r, c) { return (r + c) % 2; }, function (r) { return r % 2; }, function (r, c) { return c % 3; }, function (r, c) { return (r + c) % 3; }, function (r, c) { return (Math.floor(r / 2) + Math.floor(c / 3)) % 2; }, function (r, c) { return r * c % 2 + r * c % 3; }, function (r, c) { return (r * c % 2 + r * c % 3) % 2; }, function (r, c) { return ((r + c) % 2 + r * c % 3) % 2; }];
  var flip = function (m) { for (var r = 0; r < n; r++) for (var c = 0; c < n; c++) if (!F[r][c] && !MASK[m](r, c)) M[r][c] ^= 1; };
  var cost = function () { var s = 0, dark = 0, r, c; for (var t = 0; t < 2; t++) for (r = 0; r < n; r++) { var run = 0, last = -1, line = ''; for (c = 0; c < n; c++) { var d = t ? M[c][r] : M[r][c]; line += d; if (!t) dark += d; if (d === last) { run++; if (run === 5) s += 3; else if (run > 5) s++; } else { run = 1; last = d; } } for (var h = -1; (h = line.indexOf('1011101', h + 1)) >= 0;) if (/^0000/.test(line.slice(h + 7) + '0000') || /0000$/.test('0000' + line.slice(0, h))) s += 40; }
    for (r = 0; r < n - 1; r++) for (c = 0; c < n - 1; c++) if (M[r][c] === M[r][c + 1] && M[r][c] === M[r + 1][c] && M[r][c] === M[r + 1][c + 1]) s += 3; return s + Math.floor(Math.abs(dark * 20 / (n * n) - 10)) * 10; };
  var best = 0, low = Infinity; for (k = 0; k < 8; k++) { flip(k); format(k); var s1 = cost(); if (s1 < low) { low = s1; best = k; } flip(k); }
  flip(best); format(best); return M;
}
function svg(text, title) {
  var m = matrix(text); if (!m) return ''; var n = m.length + 8, d = '';
  m.forEach(function (row, r) { for (var c = 0; c < row.length; c++) if (row[c]) { var e = c; while (row[e + 1]) e++; d += 'M' + (c + 4) + ' ' + (r + 4) + 'h' + (e - c + 1) + 'v1H' + (c + 4) + 'z'; c = e; } });
  return '<svg class="stamp-qr" viewBox="0 0 ' + n + ' ' + n + '" shape-rendering="crispEdges" role="img" aria-label="' + (title || 'QR code that opens this calculation') + '"><path fill="#fff" d="M0 0h' + n + 'v' + n + 'H0z"/><path fill="#000" d="' + d + '"/></svg>';
}
root.YPStamp = { matrix: matrix, svg: svg };
if (typeof module !== 'undefined' && module.exports) module.exports = root.YPStamp;
})(typeof window !== 'undefined' ? window : globalThis);
