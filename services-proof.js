/* services-proof.js: four pages of a surge report the visitor can try. Every value comes from the published worked example (scenes/main12-data.js). */
(function () {
'use strict';
var D = window.M12, box = document.getElementById('proof'); if (!D || !box) return; box.hidden = false;
var fig = box.querySelector('.pf-fig'), tabs = box.querySelectorAll('[role=tab]'), at = 0, cut = 6, W = 900, H = 400, small = false;
var line = function (p, c) { return '<path class="sl ' + c + '" d="M' + p.map(function (q) { return q[0].toFixed(1) + ' ' + q[1].toFixed(1); }).join('L') + '"/>'; };
var area = function (a, b, c) { return '<path class="' + c + '" d="M' + a.concat(b.slice().reverse()).map(function (q) { return q[0].toFixed(1) + ' ' + q[1].toFixed(1); }).join('L') + 'Z"/>'; };
var tx = function (x, y, s, c, a) { return '<text x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" class="' + (c || '') + '" text-anchor="' + (a || 'start') + '">' + s + '</text>'; };
function frame(xr, yr, xt, yt, xl, yl) {
  var x0 = 52, w = W - 68, y0 = 30, h = H - 78, P = { X: function (v) { return x0 + (v - xr[0]) / (xr[1] - xr[0]) * w; }, Y: function (v) { return y0 + h - (v - yr[0]) / (yr[1] - yr[0]) * h; }, x0: x0, w: w, y0: y0, h: h }, s = '';
  yt.forEach(function (v) { s += line([[x0, P.Y(v)], [x0 + w, P.Y(v)]], 'l-g') + tx(x0 - 8, P.Y(v) + 4, String(v).replace('-', '\u2212'), '', 'end'); }); xt.forEach(function (v) { s += tx(P.X(v), y0 + h + 19, v, '', 'middle'); });
  P.s = s + line([[x0, y0 + h], [x0 + w, y0 + h]], 'l-t thin') + tx(x0, 16, yl, 'tk') + tx(x0 + w, H - 10, xl, 'tk', 'end'); return P;
}
function limits(P) { return line([[P.x0, P.Y(136)], [P.x0 + P.w, P.Y(136)]], 'l-d thin dash') + tx(P.x0 + 8, P.Y(136) + 16, small ? 'limit 136 m' : 'highest allowed, 136 m', 'td') + line([[P.x0, P.Y(3)], [P.x0 + P.w, P.Y(3)]], 'l-d thin dash'); }
var V = [
  function () {   /* the two envelopes with a line to drag */
    var P = frame([0, 12], [-20, 200], small ? [0, 4, 8, 12] : [0, 2, 4, 6, 8, 10, 12], [0, 50, 100, 150, 200], 'Station (km)', 'Pressure head (m)'), e = D.env[Object.keys(D.env).filter(function (k) { return +k === 3.5; })[0]], pt = function (a) { return a.map(function (v, i) { return [P.X(i * .3), P.Y(v)]; }); }, c = P.X(cut);
    return P.s + '<clipPath id="pfa"><rect x="' + P.x0 + '" y="0" width="' + (c - P.x0) + '" height="' + H + '"/></clipPath><clipPath id="pfb"><rect x="' + c + '" y="0" width="' + (P.x0 + P.w - c) + '" height="' + H + '"/></clipPath><g clip-path="url(#pfa)">' + area(pt(e.max), pt(e.min), 'f-w w2') + line(pt(e.max), 'l-w') + line(pt(e.min), 'l-w') + '</g><g clip-path="url(#pfb)">' + area(pt(D.umax), pt(D.umin), 'f-d w1') + line(pt(D.umax), 'l-d') + line(pt(D.umin), 'l-d') + '</g>' + limits(P) + line(pt(D.steady), 'l-t thin dash') +
      line([[c, P.y0 - 6], [c, P.y0 + P.h]], 'l-i') + '<circle cx="' + c + '" cy="' + (P.y0 + P.h / 2) + '" r="17" class="f-i"/><path d="M' + (c - 5) + ' ' + (P.y0 + P.h / 2 - 5) + 'l-5 5l5 5M' + (c + 5) + ' ' + (P.y0 + P.h / 2 - 5) + 'l5 5l-5 5" class="sl" style="stroke:var(--sheet)"/>' + (cut > 2.6 ? tx(c - 26, P.Y(26), 'with the vessel', 'tw', 'end') : '') + (cut < 9.6 ? tx(c + 14, P.Y(176), 'no protection', 'td') : '');
  },
  function () {   /* head at the pump against time */
    var P = frame([0, 150], [-20, 200], small ? [0, 50, 100, 150] : [0, 30, 60, 90, 120, 150], [0, 50, 100, 150, 200], 'Seconds after the power fails', 'Pressure head at the pumps (m)');
    return P.s + limits(P) + line(D.u.H.map(function (h, i) { return [P.X(i * .5), P.Y(h[0])]; }), 'l-d thin') + line(D.p.H.map(function (h, i) { return [P.X(i), P.Y(h[0])]; }), 'l-w') + tx(P.X(112), P.Y(119) - 10, 'with the vessel', 'tw', 'middle') + tx(P.X(small ? 5 : 40), P.Y(160), 'no protection', 'td');
  },
  function () {   /* gas volume against the lowest pressure */
    var P = frame([1.7, 3.8], [-6, 8], [2, 2.5, 3, 3.5], [-6, -3, 0, 3, 6], 'Gas in the vessel (m³)', 'Lowest pressure head on the line (m)'), k = Object.keys(D.env).sort(function (a, b) { return a - b; }), s = P.s + '<rect x="' + P.x0 + '" y="' + P.Y(3) + '" width="' + P.w + '" height="' + (P.Y(-6) - P.Y(3)) + '" class="f-d w1"/>' + line([[P.x0, P.Y(3)], [P.x0 + P.w, P.Y(3)]], 'l-d thin dash') + tx(P.x0 + 8, P.Y(3) - 8, 'lowest allowed, +3 m', 'td') + line(k.map(function (v) { return [P.X(+v), P.Y(D.env[v].lo)]; }), 'l-t thin');
    k.forEach(function (v) { var y = D.env[v].lo, g = y >= 3; s += '<circle cx="' + P.X(+v) + '" cy="' + P.Y(y) + '" r="' + (g ? 9 : 6) + '" class="' + (g ? 'f-w' : 'f-d') + '"/>' + tx(P.X(+v), P.Y(y) + (g ? -18 : 26), (y < 0 ? '\u2212' : '+') + Math.abs(y).toFixed(1) + ' m', g ? 'tb tw' : 'td', 'middle'); }); return s;
  },
  function () {   /* the recommendation */
    var x = small ? 40 : 110, w = 130, y = 46, h = 280, l = y + h * 3.5 / 20;
    return '<clipPath id="pfv"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="54"/></clipPath><g clip-path="url(#pfv)"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" class="f-a w1"/><rect x="' + x + '" y="' + l + '" width="' + w + '" height="' + h + '" class="f-w w2"/>' + line([[x, l], [x + w, l]], 'l-w') + '</g><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="54" class="sl l-i"/>' + line([[x + w / 2, y + h], [x + w / 2, 372]], 'l-w') + line([[14, 372], [W - 14, 372]], 'l-w') + tx(x + w / 2, l - 14, '3.5 m³ gas', 'ta', 'middle') + tx(x + w / 2, l + 110, 'water', 'tw', 'middle') +
      [['Vessel', '20 m³'], ['Connection', 'DN400'], ['Lowest pressure', '+4.3 m'], ['Highest pressure', '119.2 m']].map(function (r, i) { var X = small ? 196 : 340 + (i % 2) * 260, Y = small ? 74 + i * 66 : 120 + Math.floor(i / 2) * 110; return tx(X, Y, r[0], 'tk') + tx(X, Y + 30, r[1], 'tb ' + (i > 1 ? 'tw' : '')); }).join('');
  }];
var C = ['Drag the line. Left of it the main has a surge vessel, right of it nothing. Both show the full range of pressure in the first 150 seconds.', 'The power fails at zero. Without protection the head drops to vapour, then slams back. With the vessel it swings slowly and stays inside the limits. Spikes from collapsing cavities depend on the model.', 'Four tries at the amount of gas. Three leave some part of the line below the limit, and the fourth passes.', 'What the contractor can order, and the two pressures it was checked against.'];
function draw() { small = fig.clientWidth < 600; W = small ? 380 : 900; fig.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + C[at] + '">' + V[at]() + '</svg>'; box.querySelector('.pf-cap').textContent = C[at]; box.querySelector('.pf-cut').hidden = at !== 0; fig.classList.toggle('drag', at === 0); }
function pick(i) { at = i; [].forEach.call(tabs, function (t, k) { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; }); draw(); }
[].forEach.call(tabs, function (t, i) { t.onclick = function () { pick(i); }; t.onkeydown = function (e) { var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); i = (at + d + 4) % 4; pick(i); tabs[i].focus(); } }; });
var rng = box.querySelector('.pf-cut input'), hold = false;
function set(e) { var r = fig.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * W; cut = Math.max(0, Math.min(12, (x - 52) / (W - 68) * 12)); rng.value = cut; draw(); }
rng.oninput = function () { cut = +rng.value; draw(); };
fig.addEventListener('pointerdown', function (e) { if (at) return; hold = true; fig.setPointerCapture(e.pointerId); set(e); }); fig.addEventListener('pointermove', function (e) { if (hold) set(e); }); ['pointerup', 'pointercancel'].forEach(function (n) { fig.addEventListener(n, function () { hold = false; }); });
var ww = 0; addEventListener('resize', function () { if (fig.clientWidth !== ww) { ww = fig.clientWidth; draw(); } }); pick(0);
})();
