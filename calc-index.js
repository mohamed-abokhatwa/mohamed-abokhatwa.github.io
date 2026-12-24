/* calc-index.js: the calculators page as an index of small drawings; one calculator opens at a time. Every tile is a real link to the calculator's own page. */
(function () {
'use strict';
var root = document.documentElement, page = document.querySelector('.calc-page');
function build() {
  if (!window.CalcLive) throw new Error('drawings not loaded');
  var cats = [], by = {}, list = [], kept = 0;
  [].forEach.call(document.querySelectorAll('.calc-category'), function (h) { var g = h.nextElementSibling; while (g && !g.classList.contains('calc-grid')) g = g.nextElementSibling; if (!g) return; var c = { name: h.querySelector('h3').textContent.trim(), cards: [].slice.call(g.querySelectorAll('.calc-card')), grid: g }; cats.push(c); });
  var old = document.querySelector('.calc-toolbar'); if (old) old.remove();
  var ix = document.createElement('div'); ix.className = 'ci-index';
  ix.innerHTML = '<div class="ci-bar"><div class="ci-in"><label class="ci-find"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4-4"/></svg><input type="search" id="calcSearch" placeholder="What do you need to work out?" aria-label="Search the calculators" autocomplete="off"></label><span class="ci-count" aria-live="polite"></span></div></div><div class="ci-in ci-list"></div>';
  var box = ix.querySelector('.ci-list'), out = '';
  cats.forEach(function (c, i) {
    out += '<section data-c="' + i + '"><h2>' + c.name.replace('&', '&amp;') + '</h2><div class="ci-tiles">';
    c.cards.forEach(function (k) { var h = k.querySelector('h2').textContent.trim(), d = k.querySelector('.card-header-text p').textContent.trim(), a = k.querySelector('.calc-own'); by[k.id] = { el: k, cat: c, name: h }; list.push(k.id); out += '<a class="ci-tile dw" href="' + (a ? a.getAttribute('href') : '#' + k.id) + '" data-id="' + k.id + '" data-q="' + (h + ' ' + d + ' ' + c.name).toLowerCase().replace(/"/g, '') + '"><svg viewBox="0 0 480 300" aria-hidden="true"></svg><b>' + h.replace(/&/g, '&amp;') + '</b></a>'; });
    out += '</div></section>';
  });
  box.innerHTML = out + '<p class="ci-none" hidden>Nothing matches. Try a shorter word, such as pump, surge or tank.</p>';
  root.classList.add('ci'); page.parentNode.insertBefore(ix, page);
  var tiles = [].slice.call(box.querySelectorAll('.ci-tile')), count = ix.querySelector('.ci-count'), find = ix.querySelector('input');
  var see = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.querySelector('svg').innerHTML = CalcLive.svg(e.target.dataset.id.replace('calc-', '')); see.unobserve(e.target); } }); }, { rootMargin: '400px' });
  tiles.forEach(function (x) { see.observe(x); });
  function filter() { var q = find.value.trim().toLowerCase().split(/\s+/), n = 0; tiles.forEach(function (x) { var y = q.every(function (w) { return x.dataset.q.indexOf(w) >= 0; }); x.hidden = !y; if (y) n++; }); [].forEach.call(box.querySelectorAll('section'), function (s) { s.hidden = !s.querySelector('.ci-tile:not([hidden])'); }); box.querySelector('.ci-none').hidden = n > 0; count.textContent = n + (n === 1 ? ' calculator' : ' calculators'); }
  find.addEventListener('input', filter); filter();
  var top = document.createElement('div'); top.className = 'ci-top ci-in'; page.insertBefore(top, page.firstChild);
  function open(id, fresh) {
    var c = by[id]; if (!c) return; if (!root.classList.contains('ci-open')) kept = scrollY;
    list.forEach(function (k) { by[k].el.classList.toggle('ci-on', k === id); }); cats.forEach(function (k) { k.grid.classList.toggle('ci-on', k === c.cat); });
    CalcLive.mount(c.el);
    top.innerHTML = '<button type="button" class="ci-back">\u2190 All calculators</button><nav aria-label="' + c.cat.name.replace('&', 'and') + '">' + c.cat.cards.map(function (k) { return '<a href="#' + k.id + '"' + (k.id === id ? ' aria-current="true"' : '') + '>' + by[k.id].name.replace(/&/g, '&amp;') + '</a>'; }).join('') + '</nav>';
    top.querySelector('.ci-back').onclick = function () { if (history.state && history.state.ci) history.back(); else { history.replaceState(null, '', location.pathname); route(); } };
    root.classList.add('ci-open'); if (fresh) scrollTo(0, 0);
    c.el.dispatchEvent(new Event('ci-open')); c.el.querySelectorAll('input').length && c.el.querySelector('input').dispatchEvent(new Event('change', { bubbles: true }));
  }
  function route() {
    var h = location.hash.replace(/^#/, ''), id = by[h] ? h : null;
    if (!id && h.indexOf('=') > 0) h.split('&').some(function (kv) { var e = document.getElementById(decodeURIComponent(kv.split('=')[0])), c = e && e.closest('.calc-card'); if (c) id = c.id; return !!c; });
    if (id) open(id, true); else if (root.classList.contains('ci-open')) { root.classList.remove('ci-open'); scrollTo(0, kept); tiles.forEach(function (x) { if (x.firstChild.innerHTML) x.firstChild.innerHTML = CalcLive.svg(x.dataset.id.replace('calc-', '')); }); }
  }
  box.addEventListener('click', function (e) { var a = e.target.closest('.ci-tile'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); history.pushState({ ci: 1 }, '', '#' + a.dataset.id); route(); });
  addEventListener('hashchange', route); addEventListener('popstate', route); route();
}
function safe() { try { build(); } catch (x) { root.classList.remove('ci', 'ci-open'); var x2 = document.querySelector('.ci-index'); if (x2) x2.remove(); if (window.console) console.error(x); } }
if (document.readyState === 'loading') addEventListener('DOMContentLoaded', function () { setTimeout(safe, 0); }); else safe();
})();
