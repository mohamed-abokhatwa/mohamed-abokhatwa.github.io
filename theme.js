/* theme.js — Dark / Light Mode
   Included at the bottom of every page.
   The critical flash-prevention snippet is inlined in <head>:
     (function(){var t=localStorage.getItem('site-theme')||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t);})();
*/

(function () {
  'use strict';

  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    localStorage.setItem('site-theme', t);
    var btn = document.getElementById('theme-toggle');
    if (btn) {
      btn.setAttribute('aria-label', t === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
      btn.setAttribute('title',       t === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
    }
  }

  window.toggleTheme = function () {
    var current = document.documentElement.getAttribute('data-theme') || 'light';
    applyTheme(current === 'dark' ? 'light' : 'dark');
  };

  /* Set initial aria-label once DOM is ready */
  document.addEventListener('DOMContentLoaded', function () {
    var t   = document.documentElement.getAttribute('data-theme') || 'light';
    var btn = document.getElementById('theme-toggle');
    if (btn) {
      btn.setAttribute('aria-label', t === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
      btn.setAttribute('title',       t === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
    }
  });
})();

/* Analytics: the actions that matter, tracked once for the whole site.
   Events: app_click, software_click, whatsapp_click, consultation_click,
   email_click, linkedin_click, share, sign_up, chart_interaction (calculator_use
   is sent from calculators.html). Mark the important ones as key events in GA4. */
(function () {
  'use strict';
  function ev(name, params) { if (window.gtag) window.gtag('event', name, params); }
  function source(el) {
    var s = el.closest('[data-track-src]');
    if (s) return s.getAttribute('data-track-src');
    if (el.closest('.poe-strip')) return 'article_strip';
    if (el.closest('.fab-glass, .fab-consult')) return 'fab';
    if (el.closest('nav')) return 'nav';
    if (el.closest('footer')) return 'footer';
    if (el.closest('.app-panel')) return 'home_app_section';
    return 'page';
  }
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var p = { page_path: location.pathname };
    if (t.closest('.fab-consult')) { p.source = 'fab'; ev('consultation_click', p); return; }
    var a = t.closest('a[href]');
    if (!a) return;
    var h = a.href || '';
    p.source = source(a);
    if (/apps\.apple\.com/.test(h)) { p.store = 'app_store'; p.app = 'planet_of_engineers'; ev('app_click', p); }
    else if (/play\.google\.com/.test(h)) { p.store = 'google_play'; p.app = 'planet_of_engineers'; ev('app_click', p); }
    else if (/apps\.microsoft\.com/.test(h)) { p.store = 'microsoft_store'; p.app = 'surgespace'; ev('app_click', p); }
    else if (/surgespace\.engspace\.app/.test(h)) { p.product = 'surgespace'; ev('software_click', p); }
    else if (/engspace\.app/.test(h)) { p.product = 'engineering_workspace'; ev('software_click', p); }
    else if (/wa\.me\/|api\.whatsapp\.com/.test(h)) { ev('whatsapp_click', p); }
    else if (/calendly\.com/.test(h)) { ev('consultation_click', p); }
    else if (/^mailto:/.test(h)) { ev('email_click', p); }
    else if (/linkedin\.com\/(sharing|shareArticle)/.test(h)) { if (!a.classList.contains('share-btn-li')) ev('share', { method: 'linkedin', content_type: 'page', item_id: location.pathname }); }
    else if (/linkedin\.com\/in\//.test(h)) { ev('linkedin_click', p); }
  }, true);
  var chartUsed = false;
  function onChart(e) {
    var t = e.target;
    if (chartUsed || !t || !t.closest || t.closest('.calc-card') || !t.closest('.article-body')) return;
    chartUsed = true;
    ev('chart_interaction', { page_path: location.pathname });
  }
  document.addEventListener('input', onChart, true);
  document.addEventListener('change', onChart, true);
  document.addEventListener('submit', function (e) {
    var f = e.target, em = f && f.querySelector && f.querySelector('input[type=email]');
    if (!em) return;
    if (/^[^@\s]{2,}@[^@\s.]{2,}\.[^@\s]{2,}$/.test(em.value.trim()))
      ev('sign_up', { method: 'newsletter', source: f.getAttribute('data-track-src') || f.id || 'form', page_path: location.pathname });
  }, true);
})();
/* The Live tools list closes on a press outside it or on Escape. */
(function () {
  function shut(e) { var d = document.querySelector('.nav-sub details[open]'); if (!d) return;
    if (e.type === 'keydown') { if (e.key === 'Escape') { d.open = false; d.querySelector('summary').focus(); } }
    else if (!d.contains(e.target)) d.open = false; }
  document.addEventListener('click', shut); document.addEventListener('keydown', shut);
})();
/* The question box: loaded on the first press of an Ask button, or with the "/" key. */
(function () {
  var me = document.currentScript, base = me ? me.getAttribute('src').replace(/theme\.js.*$/, '') : '', job = null;
  function add(src) { return new Promise(function (ok, no) { var s = document.createElement('script'); s.src = base + src; s.onload = ok; s.onerror = no; document.head.appendChild(s); }); }
  function load() { return job || (job = add('ask-core.js?v=1').then(function () { return add('ask.js?v=1'); }).then(function () { window.AskBox.warm(); }, function (e) { job = null; throw e; })); }
  function warm(e) { if (e.target.closest && e.target.closest('[data-ask]')) load().catch(function () {}); }
  document.addEventListener('pointerover', warm, { passive: true }); document.addEventListener('focusin', warm);
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-ask]'); if (!b || e.metaKey || e.ctrlKey) return; e.preventDefault(); load().then(function () { window.AskBox.open(b.getAttribute('data-ask')); }, function () { if (b.href) location.href = b.href; }); });
  document.addEventListener('keydown', function (e) { if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey || document.querySelector('dialog[open]') || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable) return; e.preventDefault(); load().then(function () { window.AskBox.open(''); }, function () {}); });
})();
/* WhatsApp and Book a consultation share one bar across the foot of the screen (style.css, .dock-bar). */
document.addEventListener('DOMContentLoaded', function () {
  var wa = document.querySelector('.fab-wa'), book = document.querySelector('.fab-consult');
  if (!book || document.querySelector('.dock-bar')) return;
  var bar = document.createElement('div'); bar.className = 'dock-bar';
  book.parentNode.insertBefore(bar, book);
  if (wa) bar.appendChild(wa);
  bar.appendChild(book);
});
