/* ask-core.js: the search behind the question box. No server, no AI: it ranks what is in ask-index.json and reads numbers with units.
   Ask.build(records) -> { find(text) -> { lead, answer, c, a, m, p, t, vals } }. Tested by scripts/test_ask.js */
(function (root) {
'use strict';
var STOP = new Set('a an the of for to in on at by with and or is are was be do does did i my me we our you your it its this that these those how what which when where why who can could should would will need needed want find get give much many from into as if than then there not no yes about any some have has please tell show vs versus per use using used calculate calculator calculation compute best good right between during after before under over up out so more most make help explain mean means'.split(' '));
'في من على الى عن ما ماذا كيف هل هو هي كم متى لماذا اين او و ثم مع هذا هذه التي الذي احسب حساب اريد كيفيه لا ان انا بين عند كل'.split(' ').forEach(function (w) { STOP.add(w); });
var PHR = [
  [/(pressure|head) (rise|spike|jump|peak)|valve clos(es|ure|ing)/g, function (m) { return m + ' surge'; }],
  [/water[\s-]*hammer/g, 'surge hammer'], [/hydro-?pneumatic (tank|vessel)|air (vessel|chamber)|surge (tank|vessel)/g, function (m) { return m + ' surge vessel'; }], [/power (cut|failure|outage|loss|fails)|pumps? (stops?|stopped|fails?)|loss of power/g, 'pump trip'],
  [/how (big|large|wide)|what (size|diameter)|which (size|diameter)|dimension(s|ing)?/g, 'size'], [/head ?loss|friction loss|pressure (loss|drop)/g, 'head loss friction'], [/pre-?charge/g, 'precharge pre-charge'], [/\bprvs?\b/g, 'prv pressure reducing valve'],
  [/\bnrw\b/g, 'nonrevenue'], [/\bchw\b/g, 'chilled water'], [/\bnpsh\w*/g, 'npsh cavitation suction'], [/\bvfds?\b|\bvsds?\b|variable speed/g, 'vfd speed affinity'], [/electricity|power bill|running cost/g, 'energy cost'],
  [/sky ?scrapers?|high[\s-]?rise|megatall|supertall/g, 'tall building'], [/stand[\s-]?pipe|sprinklers?/g, 'fire sprinkler'], [/vacuum|vapou?r pressure|sub-?atmospheric/g, 'column separation negative pressure'], [/trash|garbage|rubbish/g, 'refuse chute'], [/elevators?/g, 'lift'],
  [/burst(s|ing)?/g, 'burst'], [/cheap(est)?|econom\w*/g, 'economic cost'], [/float(s|ing)?|buoyan\w*|uplift/g, 'flotation'], [/how fast/g, 'velocity'], [/joukowski|joukowsky/g, 'joukowsky surge'],
  [/size (of )?(the |a |my )?pipes?(line)?\b|\bpipe siz(e|ing)/g, 'economic pipe diameter'],
  /* Arabic words, put into English: every record also holds its English text */
  [/(ال)?طرق (ال)?مائي|(ال)?مطرقه (ال)?مائيه|(ال)?ضغوط (ال)?عابره/g, 'surge hammer'], [/(وعاء|خزان) (ال)?(ضغط|تموج|هواء|صدمات|اندفاع|طرق)/g, 'surge vessel'], [/(ال)?(مضخه|مضخات|ضخ)/g, 'pump'], [/سرعه (ال)?موجه/g, 'wave speed'], [/(ال)?مياه (ال)?مثلجه/g, 'chilled water'], [/خط(وط)? (ال)?(انابيب|نقل)/g, 'pipeline'], [/محطه|محطات/g, 'station'],
  [/(ال)?(قطر|حجم|مقاس)/g, 'size'], [/(ال)?(انابيب|انبوب|ماسوره|مواسير)/g, 'pipe'], [/(ال)?(فقد|احتكاك)/g, 'friction'], [/(ال)?(قدره|كهرباء)/g, 'power'], [/(ال)?طاقه/g, 'energy'], [/(ال)?خزان(ات)?/g, 'tank'], [/(ال)?(صمامات|صمام|محابس|محبس)/g, 'valve'], [/(ال)?(حريق|اطفاء)/g, 'fire'], [/(ال)?(تكييف|تبريد)/g, 'cooling'], [/(ال)?تكهف/g, 'cavitation'], [/(ال)?صرف/g, 'drainage wastewater'], [/(ال)?كلور/g, 'chlorine'], [/(ال)?(ابراج|برج)/g, 'tower'], [/(ال)?(دوره|دورات|كورس)/g, 'course'], [/(ال)?(سكان|استهلاك)/g, 'demand'], [/(ال)?تسرب/g, 'leakage'], [/(ال)?ضغط/g, 'pressure'], [/(ال)?هواء/g, 'air']
];
var SYN = { fire: ['firefighting'], surge: ['hammer', 'transient'], transient: ['surge', 'hammer'], hammer: ['surge'], sewage: ['wastewater'], sewer: ['gravity', 'drainage'], tower: ['tall'], skyscraper: ['tall'], line: ['pipeline', 'main'], main: ['pipeline'], pipeline: ['main', 'transmission'], tank: ['reservoir', 'vessel'], reservoir: ['tank', 'storage'], leak: ['leakage', 'nonrevenue'], leakage: ['nonrevenue'], nonrevenue: ['leakage'], bladder: ['precharge'], class: ['pn', 'pressure'], rate: ['flow'], discharge: ['flow'], speed: ['velocity'], train: ['course'], learn: ['course'], pdf: ['download', 'checklist'], price: ['cost'], slam: ['check'], drain: ['drainage'], people: ['population'], population: ['demand'], air: ['aeration'], thickness: ['wall'], disinfect: ['chlorine'], stop: ['trip'], roughness: ['friction'], hazen: ['friction', 'head'], darcy: ['friction', 'head'], colebrook: ['friction'], manning: ['channel', 'gravity'] };
function norm(s) {
  return String(s).toLowerCase().replace(/[\u064b-\u0652\u0640]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/[٠-٩]/g, function (d) { return d.charCodeAt(0) - 1632; }).replace(/\u066b/g, '.')
    .replace(/²/g, '2').replace(/³/g, '3').replace(/[₀-₉]/g, function (d) { return d.charCodeAt(0) - 8320; }).replace(/[’']/g, '').replace(/[‑–—]/g, '-').replace(/pre[-\s]?charg/g, 'precharg').replace(/non[-\s]revenue/g, 'nonrevenue');
}
function stem(w) {
  if (/[\u0600-\u06ff]/.test(w)) return w.replace(/^(وال|بال|لل|ال)(?=...)/, '');
  if (w.length > 4 && /ies$/.test(w)) return w.slice(0, -3) + 'y';
  if (w.length > 5 && /ing$/.test(w)) w = w.slice(0, -3); else if (w.length > 5 && /ed$/.test(w)) w = w.slice(0, -2); else if (w.length > 4 && /(sses|shes|ches|xes)$/.test(w)) w = w.slice(0, -2); else if (w.length > 3 && /[^su]s$/.test(w)) w = w.slice(0, -1);
  if (w.length > 3 && /e$/.test(w)) w = w.slice(0, -1);
  if (w.length > 4 && /([bdgmnprt])\1$/.test(w)) w = w.slice(0, -1);
  return w;
}
function words(s) { return (norm(s).match(/[a-z\u0600-\u06ff][a-z0-9\u0600-\u06ff]*/g) || []); }
function toks(s) { return words(s).filter(function (w) { return w.length > 1 && !STOP.has(w); }).map(stem); }
function near(a, b, k) { /* edit distance with a swap, at most k */
  if (Math.abs(a.length - b.length) > k) return false; var p, q = null, r = [], i, j; for (j = 0; j <= b.length; j++) r[j] = j;
  for (i = 1; i <= a.length; i++) { p = q; q = r; r = [i]; var m = i; for (j = 1; j <= b.length; j++) { r[j] = Math.min(q[j] + 1, r[j - 1] + 1, q[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); if (p && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) r[j] = Math.min(r[j], p[j - 2] + 1); if (r[j] < m) m = r[j]; } if (m > k) return false; }
  return r[b.length] <= k;
}
/* ---- numbers with units ---- */
var N = '(\\d[\\d,]*(?:\\.\\d+)?)\\s*', UNITS = [
  ['m3\\s*\\/\\s*h(?:r|our)?|m3h|cmh|cum\\/h', 'Q', 1], ['m3\\s*\\/\\s*s(?:ec)?', 'Q', 3600], ['m3\\s*\\/\\s*d(?:ay)?', 'Q', 1 / 24], ['l\\s*\\/\\s*s(?:ec)?|lps', 'Q', 3.6], ['ml\\s*\\/?\\s*d|mld', 'Q', 1000 / 24], ['gpm', 'Q', .2271247], ['mgd', 'Q', 157.7255],
  ['m\\s*\\/\\s*s(?:ec)?', 'V', 1], ['ft\\s*\\/\\s*s', 'V', .3048], ['mg\\s*\\/\\s*l|ppm', 'ppm', 1], ['l\\s*\\/\\s*(?:c(?:ap(?:ita)?)?|person)(?:[\\s.\\/·]*d(?:ay)?)?', 'lcd', 1], ['mm', 'D', 1], ['cm', 'D', 10], ['inch(?:es)?|in(?=[^a-z]|$)(?= (?:pipe|dia|main))|"', 'D', 25.4], ['km', 'L', 1000], ['bar(?:\\s*g|\\(g\\))?', 'P', 1], ['kpa', 'P', .01], ['mpa', 'P', 10], ['psi', 'P', .0689476],
  ['kwh?', 'W', 1], ['mw', 'W', 1000], ['hp', 'W', .7457], ['rpm', 'rpm', 1], ['tr', 'TR', 1], ['m3', 'vol', 1], ['m2|sqm', 'area', 1], ['met(?:er|re)s?|m', 'L', 1], ['f(?:oo|ee)?t', 'L', .3048], ['people|persons?|inhabitants|capita|occupants|population', 'cap', 1], ['hours?|hrs?|h', 'h', 1], ['min(?:utes?)?', 'min', 1], ['sec(?:onds?)?|s', 's', 1], ['years?', 'yr', 1], ['°\\s*c|deg\\s*c|c', 'T', 1], ['%|percent', 'pct', 1]
].map(function (u) { return [new RegExp('^' + N + '(?:' + u[0] + ')(?![a-z0-9])'), u[1], u[2]]; });
var CLASS = [['len', /^(long|length|distance|run|route|away)$/], ['head', /^(head|lift|high|height|static|elevation|above|rise|tdh)$/], ['depth', /^(deep|depth|level)$/], ['wid', /^(wide|width)$/], ['wave', /^(wave|celerity)$/], ['dia', /^(diameter|dia|bore|dn|pipe|suction)$/]];
function cls(ws) { for (var i = 0; i < CLASS.length; i++) for (var j = 0; j < ws.length; j++) if (CLASS[i][1].test(ws[j])) return CLASS[i][0]; return ''; }
function numbers(text) {
  var s = norm(text), out = [], rest = '', i = 0, m, u, k; s = s.replace(/\bdn\s*(\d+)/g, '$1 mm dn');
  while (i < s.length) {
    if (/\d/.test(s[i]) && (i === 0 || !/[a-z0-9.,]/.test(s[i - 1]))) { var tail = s.slice(i), hit = null; for (k = 0; k < UNITS.length && !hit; k++) if ((m = UNITS[k][0].exec(tail))) hit = UNITS[k]; if (hit) { out.push({ v: parseFloat(m[1].replace(/,/g, '')) * hit[2], d: hit[1], km: /km$/.test(m[0]), at: rest.length }); rest += ' # '; i += m[0].length; continue; } }
    rest += s[i++];
  }
  out.forEach(function (o, n) { var a = n ? out[n - 1].at + 2 : 0, b = n + 1 < out.length ? out[n + 1].at : rest.length; o.before = words(rest.slice(a, o.at).split(/[,;]/).pop()).slice(-3); o.after = words(rest.slice(o.at + 2, b).split(/[,;]| and | at | with | through /)[0]).slice(0, 2); o.c = o.km ? 'len' : cls(o.after) || cls(o.before.slice(-2).reverse()); });
  return { vals: out, rest: rest.replace(/#/g, ' ') };
}
var IN = { 'm³/h': ['Q', 1], 'L/s': ['Q', 3.6], 'm³/s': ['Q', 3600], 'm³/d': ['Q', 1 / 24], 'm³/day': ['Q', 1 / 24], m: ['L', 1], mm: ['D', 1], 'm/s': ['V', 1], bar: ['P', 1], 'bar(g)': ['P', 1], kW: ['W', 1], rpm: ['rpm', 1], TR: ['TR', 1], cap: ['cap', 1], 'm³': ['vol', 1], 'm²': ['area', 1], 'mg/L': ['ppm', 1], 'L/cap·d': ['lcd', 1], h: ['h', 1], hours: ['h', 1], min: ['min', 1], s: ['s', 1], years: ['yr', 1], '°C': ['T', 1], '%': ['pct', 1] };
function fill(inputs, vals) { /* only when there is one sensible place for the number */
  var used = {}, out = [];
  vals.forEach(function (v) {
    var ctx = v.before.concat(v.after).filter(function (w) { return !STOP.has(w); }).map(stem), c = inputs.filter(function (i) { var u = IN[i[2]]; if (!u || used[i[0]]) return false; var lw = words(i[1]), lc = cls(lw); if (/own|custom/.test(i[1])) return false;
      if (v.d === 'D' && u[0] === 'D') return lc === 'dia' || /diameter/i.test(i[1]); if (u[0] !== v.d) return false; if (v.d === 'V' && v.v > 200) return lc === 'wave'; if (v.d === 'V' && lc === 'wave') return false; return v.d !== 'L' || !(v.c && v.c !== 'dia' && lc && lc !== 'dia' && lc !== v.c) && !(v.c === 'len' && !lc) && !(v.c === 'len' && lc === 'dia' && !/length/i.test(i[1])); });
    if (v.d === 'pct' || c.length > 1) { var best = 0, sc = c.map(function (i) { var t = toks(i[1]), n = ctx.filter(function (w) { return t.indexOf(w) >= 0; }).length + (v.c && cls(words(i[1])) === v.c ? .5 : 0) + (v.c === 'len' && /length/i.test(i[1]) ? .25 : 0); best = Math.max(best, n); return n; }); c = best ? c.filter(function (i, k) { return sc[k] === best; }) : []; }
    if (c.length !== 1) return; var i = c[0], x = v.v / IN[i[2]][1]; used[i[0]] = 1; out.push({ id: i[0], label: i[1], unit: i[2], v: +x.toPrecision(5) });
  });
  return out;
}
/* ---- ranking ---- */
var W = { n: 5, an: 5, u: 4.5, q: 4, h: 2.4, w: 2, ad: 2, d: 1.6, s: 1.2 };
function build(rec) {
  var df = {}, R = rec.map(function (r) { var f = {}, all = {}; Object.keys(W).forEach(function (k) { if (!r[k]) return; var t = toks(k === 'h' ? r.h.map(function (x) { return x[0]; }).join(' ') : k === 'u' ? r.u.replace(/#.*|\.html/g, '').replace(/-/g, ' ') : r[k]), w = (r.k === 'c' && k === 'd' ? 3 : W[k]) / (1 + .12 * Math.log(1 + Math.max(0, t.length - 6))); t.forEach(function (x) { if (!(f[x] > w)) f[x] = w; all[x] = 1; }); }); Object.keys(all).forEach(function (x) { df[x] = (df[x] || 0) + 1; }); return { r: r, f: f, name: ' ' + toks(r.n + ' . ' + r.u.replace(/#.*|\.html/g, '').replace(/-/g, ' ')).join(' ') + ' ' }; });
  var vocab = Object.keys(df), idf = function (t) { return Math.log(1 + rec.length / (df[t] || .5)); };
  function expand(t, last) { /* [[word, weight]...] for one word of the question */
    var o = [[t, 1]], known = df[t]; (SYN[t] || []).concat(Object.keys(SYN).filter(function (k) { return stem(k) === t && k !== t; }).reduce(function (a, k) { return a.concat(SYN[k]); }, [])).forEach(function (x) { o.push([stem(x), x === 'firefighting' ? .95 : .55]); });
    if (t.length > 2 && (last || t.length > 3)) vocab.forEach(function (v) { if (v !== t && v.length <= t.length + 5 && v.indexOf(t) === 0) o.push([v, last && !known ? .8 : .5]); });
    if (!known && o.length < 2 && t.length > 3) { var k = t.length > 7 ? 2 : 1; vocab.forEach(function (v) { if (v[0] === t[0] && df[v] > 0 && near(t, v, k)) o.push([v, .7]); }); }
    return o;
  }
  function find(text) {
    var nu = numbers(text), q = norm(nu.rest); PHR.forEach(function (p) { q = q.replace(p[0], p[1]); });
    var list = [], raw = toks(q); raw.forEach(function (t) { if (list.indexOf(t) < 0) list.push(t); }); list = list.slice(0, 14); if (!list.length) return null;
    var open = !/\s$/.test(text), Q = list.map(function (t, i) { var e = expand(t, open && i === list.length - 1), w = 0; e.forEach(function (x) { if (df[x[0]]) w = Math.max(w, idf(x[0]) * x[1]); }); return { e: e, w: (df[t] ? idf(t) : w || 2.2) * (t === 'siz' ? .4 : t === 'pressur' || t === 'cost' ? .7 : 1) }; }), tot = Q.reduce(function (a, x) { return a + x.w; }, 0);
    var hits = R.map(function (o) {
      var s = 0, got = 0; Q.forEach(function (x) { var b = 0, g = 0; x.e.forEach(function (e) { var v = o.f[e[0]]; if (v && v * e[1] > b) { b = v * e[1]; g = e[1]; } }); s += b * x.w; got += x.w * Math.min(1, g + .15) * (b ? 1 : 0); });
      if (!s) return null; for (var i = 0; i + 1 < list.length; i++) if (o.name.indexOf(' ' + list[i] + ' ' + list[i + 1] + ' ') >= 0) s += 2.5 * (Q[i].w + Q[i + 1].w) / 2; var inName = Q.reduce(function (a, x, i) { return a + (o.name.indexOf(' ' + list[i] + ' ') >= 0 ? x.w : 0); }, 0) / tot; s *= Math.pow(got / tot, 1.3) / tot * (1 + .35 * inName);
      var h = { r: o.r, s: s, cover: got / tot }; if (o.r.k === 'c') { h.fill = fill(o.r.i, nu.vals); h.s *= 1 + .12 * h.fill.length; if (nu.vals.length || /\bsize?\b|\bsiz\b/.test(list.join(' '))) h.s *= 1.15; }
      if (o.r.h) { var bs = 0; o.r.h.forEach(function (x) { if (!x[1]) return; var t = toks(x[0]), n = 0; Q.forEach(function (y) { if (t.indexOf(y.e[0][0]) >= 0) n += y.w; }); if (n > bs) { bs = n; h.sec = x; } }); if (bs < tot * .5) h.sec = null; } return h;
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }); if (!hits.length || hits[0].cover < .3) return null;
    var top = hits[0].s, pick = function (k, n, m) { return hits.filter(function (h) { return h.r.k === k && h.s >= top * m && h.cover >= .34; }).slice(0, n); }, o = { vals: nu.vals, c: pick('c', 3, .36), a: pick('a', 5, .38), m: pick('m', 2, .3), p: pick('p', 2, .3), t: pick('t', 2, .45) };
    var ans = o.a.filter(function (h) { return h.r.s && h.s >= .8 * o.a[0].s; })[0]; o.answer = ans || null; o.lead = nu.vals.length && o.c[0] && o.c[0].fill.length ? o.c[0] : hits[0]; return o;
  }
  return { find: find };
}
var api = { build: build, numbers: numbers, toks: toks, fill: fill };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.AskCore = api;
})(typeof window !== 'undefined' ? window : this);
