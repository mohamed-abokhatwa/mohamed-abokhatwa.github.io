/* pump-nameplate-core.js: a pump's plate in a link, and what today's gauges say about the pump. No page and no network.
   Units inside: flow m3/s, head m, pressure bar, power kW, diameters m. */
(function (root) {
'use strict';
var G = 9.80665, RHO = 998.2, KEYS = ['tag', 'place', 'q', 'h', 'n', 'eff', 'hs', 'em', 'ds', 'dd', 'dz', 'u', 'maker', 'sn'], TEXT = { tag: 1, place: 1, u: 1, maker: 1, sn: 1 };
function pack(p) { return '#p1=' + KEYS.map(function (k) { return p[k] == null || p[k] === '' || p[k] !== p[k] ? '' : encodeURIComponent(String(p[k])).replace(/~/g, '%7E'); }).join('~'); }
function unpack(hash) {
  var m = /^#p1=(.+)$/.exec(hash || ''); if (!m) return null; var a = m[1].split('~'), p = {};
  try { KEYS.forEach(function (k, i) { var v = a[i] ? decodeURIComponent(a[i]) : ''; p[k] = TEXT[k] ? v.slice(0, 60) : v === '' ? null : +v; }); } catch (e) { return null; }
  if (p.u !== 'm3h') p.u = 'ls'; return problem(p) ? null : p;
}
function problem(p) {   /* the first thing wrong with a plate, in words */
  if (!p.tag) return 'Give the pump a tag, for example P-101.'; var ok = function (v, a, b) { return typeof v === 'number' && isFinite(v) && v >= a && v <= b; };
  if (!ok(p.q, 1e-5, 60)) return 'Enter the duty flow.'; if (!ok(p.h, 0.5, 5000)) return 'Enter the duty head in metres.'; if (!ok(p.n, 100, 12000)) return 'Enter the speed in rpm.';
  if (p.hs != null && !(ok(p.hs, p.h, p.h * 3))) return 'The head at zero flow must be higher than the duty head.';
  if (p.eff != null && !ok(p.eff, 5, 95)) return 'Pump efficiency must be between 5 and 95 %.'; if (p.em != null && !ok(p.em, 30, 99.5)) return 'Motor efficiency must be between 30 and 99.5 %.';
  if ((p.ds != null && !ok(p.ds, 0.01, 4)) || (p.dd != null && !ok(p.dd, 0.01, 4))) return 'Check the pipe diameters at the gauges, in millimetres.'; if (p.dz != null && !ok(p.dz, -50, 50)) return 'Check the height between the gauges.';
  return '';
}
function shut(p) { return p.hs || 1.2 * p.h; }
function curve(p, q, r) { r = r || 1; return r * r * shut(p) - (shut(p) - p.h) * q * q / (p.q * p.q); }                 /* head at a flow and a speed ratio */
function eff(p, q, r) { var x = q / (p.q * (r || 1)); return p.eff ? Math.max(0, p.eff * x * (2 - x)) / 100 : null; }          /* parabola through the duty point */
function head(p, m) { var v = function (d) { return d && m.q ? m.q / (Math.PI * d * d / 4) : 0; }, a = v(p.ds), b = v(p.dd), vel = p.ds && p.dd ? (b * b - a * a) / (2 * G) : 0; return (m.pd - m.ps) * 1e5 / (RHO * G) + (p.dz || 0) + vel; }
/* m: ps, pd bar; q m3/s, or 0 with the valve closed, or null when not measured; kw at the motor; n rpm; hours a year; price a kWh */
function judge(p, m) {
  var r = (m.n || p.n) / p.n, H = head(p, m), o = { H: H, r: r, q: m.q }; o.shutTest = m.q === 0;
  if (!(H > 0)) { o.level = 'ask'; o.title = 'The gauges do not make sense'; o.text = 'The discharge must be higher than the suction. Check which gauge is which.'; return o; }
  if (m.q == null) {
    var top = r * r * shut(p), k = (shut(p) - p.h) / (p.q * p.q); o.qNew = H < top ? Math.sqrt((top - H) / k) : 0; o.level = 'ask'; o.title = 'Head alone cannot show wear';
    o.text = 'A new pump would give this head too, at a different flow. Add the flow. If there is no flow meter, use the closed valve test.'; return o;
  }
  if (o.shutTest && !p.hs) { o.level = 'ask'; o.title = 'The plate has no head at zero flow'; o.text = 'The closed valve test needs that number from the maker’s curve. Add it to the plate.'; return o; }
  o.want = curve(p, m.q, r); if (!(o.want > 0.2 * p.h)) { o.level = 'ask'; o.title = 'This flow is off the curve'; o.text = 'The pump could not give this flow even when new. Check the flow meter and its unit.'; return o; }
  o.loss = 100 * (1 - H / o.want);
  if (m.kw > 0 && m.q > 0) {
    o.now = RHO * G * m.q * H / 1000 / m.kw / ((p.em || 95) / 100); var e = eff(p, m.q, r);
    if (o.now > 0.95) o.badPower = true; else if (e > 0.05) { o.neu = e; o.extra = m.kw * (1 - o.now / e); if (o.extra > 0) { o.kwh = o.extra * (m.hours || 0); o.cost = o.kwh * (m.price || 0); } }
  }
  if (o.loss < -5) { o.level = 'ask'; o.title = 'Better than new, so check a gauge'; o.text = 'A pump does not gain head with age. Look at the gauge zero, the flow meter and the speed.'; }
  else if (o.loss <= 3) { o.level = 'ok'; o.title = 'Healthy'; o.text = 'The head is where a new pump would be. Read it again in three months.'; }
  else if (o.loss <= 10) { o.level = 'look'; o.title = 'Losing head: watch it'; o.text = 'Check the gauges first, then the strainer. If the loss grows, plan to look at the wear rings.'; }
  else { o.level = 'fix'; o.title = 'Plan a service'; o.text = 'Check the gauges, the direction of rotation and the strainer. If they are right, open the pump and measure the wear rings and impeller.'; }
  if (o.badPower) o.note = 'The power is too low for this flow and head. Check the power reading.';
  return o;
}
var api = { KEYS: KEYS, pack: pack, unpack: unpack, problem: problem, shut: shut, curve: curve, eff: eff, head: head, judge: judge };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Plate = api;
})(typeof window !== 'undefined' ? window : globalThis);
