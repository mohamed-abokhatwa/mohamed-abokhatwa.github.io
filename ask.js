/* ask.js: one question box for the whole site. theme.js loads it on the first press of a [data-ask] button (or "/").
   Search: ask-core.js over ask-index.json. The words typed never leave the page; only the page that was opened is counted. */
(function () {
'use strict';
if (window.AskBox) return;
var here = document.querySelector('script[src*="ask.js"]'), base = here ? here.getAttribute('src').replace(/ask\.js.*$/, '') : '', AR = document.documentElement.lang === 'ar', I = null, box, inp, out, last = '', timer, wait = null;
var L = AR ? { ph: 'اكتب سؤالك أو مسألتك', c: 'احسبها', a: 'اقرأ', m: 'شاهدها بالأبعاد الثلاثة', p: 'مسألة محلولة', t: 'أدوات ودورات', best: 'أفضل إجابة', open: 'افتح الحاسبة', opens: 'تُفتح بأرقامك:', read: 'اقرأ المقال', part: 'اذهب إلى الجزء: ', none: 'لا توجد صفحة عن هذا بعد.', none2: 'جرّب كلمات أقل، أو تصفّح <a href="calculators.html">الحاسبات</a> و<a href="index-ar.html#articles">المقالات</a>.', close: 'إغلاق', ex: 'أمثلة', fail: 'تعذّر تحميل البحث. أعد المحاولة.', go: 'افتح الصفحة' }
  : { ph: 'Type a question, a topic or a problem', c: 'Calculate it', a: 'Read about it', m: 'See it in 3D', p: 'A solved problem', t: 'Tools and courses', best: 'Best answer', open: 'Open the calculator', opens: 'Opens with your numbers:', read: 'Read the article', part: 'Go to the part: ', none: 'No page covers this yet.', none2: 'Try fewer words, or browse the <a href="calculators.html">calculators</a> and the <a href="index.html#articles">articles</a>.', close: 'Close', ex: 'For example', fail: 'The search could not load. Please try again.', go: 'Open the page' };
var EX = AR ? ['حجم وعاء الضغط', 'قدرة المضخة 500 m3/h عند 60 m', 'سرعة الموجة'] : ['Pump power for 500 m³/h at 60 m head', 'Do I need a surge vessel?', 'Why does a check valve slam?', 'Head loss in DN400, 3 km, 500 m³/h'];
var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }, num = function (v) { return Number(v).toLocaleString('en-US', { maximumFractionDigits: 3 }); };
function name(h) { return AR && h.r.an ? h.r.an : h.r.n; }
function line(h) { return AR && h.r.ad ? h.r.ad : h.r.d; }
function url(h) { var u = h.r.u; if (h.fill && h.fill.length) u += '#u=si&' + h.fill.map(function (f) { return f.id + '=' + encodeURIComponent(f.v); }).join('&'); else if (h.sec) u += '#' + h.sec[1]; return base + u; }
function given(h) { return h.fill && h.fill.length ? '<span class="ask-fill">' + L.opens + ' ' + h.fill.map(function (f) { return '<b dir="ltr">' + esc(f.label.replace(/ \S{1,2}$/, '')) + ' ' + num(f.v) + ' ' + esc(f.unit) + '</b>'; }).join(' ') + '</span>' : ''; }
function row(h) { return '<a class="ask-row" href="' + esc(url(h)) + '" data-k="' + h.r.k + '"' + (AR && !h.r.an ? ' dir="auto"' : '') + '><b>' + esc(name(h)) + '</b><span>' + esc(line(h)) + '</span>' + given(h) + '</a>'; }
function show(text) {
  var q = text.trim(); if (!I) { out.innerHTML = ''; return; } if (q === last && out.innerHTML) return; last = q;
  if (q.length < 2) { out.innerHTML = '<p class="ask-h">' + L.ex + '</p><div class="ask-ex">' + EX.map(function (e) { return '<button type="button">' + esc(e) + '</button>'; }).join('') + '</div>'; return; }
  var r = I.find(text); if (!r) { out.innerHTML = '<p class="ask-none"><b>' + L.none + '</b>' + L.none2.replace(/href="/g, 'href="' + base) + '</p>'; return; }
  var ld = r.lead; if (!(ld.fill && ld.fill.length) && (ld.r.k === 'p' || ld.r.k === 'm' || r.answer)) { var alt = r.answer && r.answer.s > .62 * ld.s ? r.answer : [r.a[0], r.c[0]].filter(function (h) { return h && h.s > .6 * ld.s; })[0]; if (alt && !(ld.r.k === 'c' && alt.s < .8 * ld.s)) ld = alt; }
  var h = '<div class="ask-lead"><p class="ask-h">' + L.best + '</p><h2' + (AR && !ld.r.an ? ' dir="auto"' : '') + '>' + esc(name(ld)) + '</h2><p' + (AR && !ld.r.ad ? ' dir="auto"' : '') + '>' + esc(!AR && ld.r.s ? ld.r.s : line(ld)) + '</p>' + given(ld) + '<a class="ask-go" data-k="' + ld.r.k + '" href="' + esc(url(ld)) + '">' + (ld.r.k === 'c' ? L.open : ld.sec && !(AR && ld.r.an) ? L.part + esc(ld.sec[0]) : ld.r.k === 'a' ? L.read : L.go) + '</a></div>';
  var col = ['c', 'a', 'm', 'p', 't'].map(function (k) { var x = r[k].filter(function (y) { return y.r !== ld.r && !(ld.fill && ld.fill.length && k === 'c' && y.s < .6 * ld.s); }).slice(0, k === 'a' ? 4 : 3); return x.length ? '<div class="ask-g ask-g-' + k + '"><p class="ask-h">' + L[k] + '</p>' + x.map(row).join('') + '</div>' : ''; }).join('');
  out.innerHTML = h + (col ? '<div class="ask-rest' + (col.split('ask-h').length === 2 ? ' ask-one' : '') + '">' + col + '</div>' : ''); out.scrollTop = 0;
}
function make() {
  var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = base + 'ask.css?v=1'; document.head.appendChild(css);
  box = document.createElement('dialog'); box.className = 'ask'; box.setAttribute('aria-label', L.ph);
  box.innerHTML = '<form class="ask-top" method="dialog"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.5-4.5"/></svg><input type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="160" dir="auto" placeholder="' + L.ph + '" aria-label="' + L.ph + '"><button type="button" class="ask-x" aria-label="' + L.close + '">&times;</button></form><div class="ask-out" aria-live="polite"></div>';
  document.body.appendChild(box); inp = box.querySelector('input'); out = box.querySelector('.ask-out');
  inp.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { show(inp.value); }, 90); });
  box.querySelector('form').addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(timer); show(inp.value); var g = out.querySelector('.ask-go'); if (g) g.click(); });
  box.querySelector('.ask-x').onclick = function () { box.close(); };
  box.addEventListener('click', function (e) {
    if (e.target === box) return box.close(); var b = e.target.closest('.ask-ex button'); if (b) { inp.value = b.textContent; show(inp.value + ' '); inp.focus(); return; }
    var a = e.target.closest('a[href]'); if (!a) return; if (window.gtag) gtag('event', 'ask_open', { kind: a.dataset.k || 'link', item: a.getAttribute('href').replace(/[#?].*/, '') });
    if (!e.metaKey && !e.ctrlKey && a.pathname === location.pathname) { var same = a.hash === location.hash; box.close(); if (/=/.test(a.hash) && !same) { e.preventDefault(); location.hash = a.hash; location.reload(); } }
  });
  box.addEventListener('keydown', function (e) { if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return; var l = [].slice.call(out.querySelectorAll('a,button')), i = l.indexOf(document.activeElement); if (!l.length) return; e.preventDefault(); i += e.key === 'ArrowDown' ? 1 : -1; if (i < 0) inp.focus(); else l[Math.min(i, l.length - 1)].focus(); });
  box.addEventListener('close', function () { document.documentElement.classList.remove('ask-on'); });
}
function load() { return wait || (wait = fetch(base + 'ask-index.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) { I = AskCore.build(d); }).catch(function () { wait = null; })); }
window.AskBox = { warm: load, open: function (text) {
  if (!box) make(); if (!box.open) { box.showModal(); document.documentElement.classList.add('ask-on'); } if (text) inp.value = text; inp.focus(); inp.select();
  load().then(function () { if (!I) { out.innerHTML = '<p class="ask-none">' + L.fail + '</p>'; return; } last = ''; show(inp.value + ' '); });
} };
})();
