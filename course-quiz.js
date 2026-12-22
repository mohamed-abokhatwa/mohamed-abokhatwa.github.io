/* Module checks for the courses. Results stay in this browser (course-quiz-v1). */
(function () {
'use strict';
var KEY = 'course-quiz-v1', PASS = 4, Q = window.COURSE_QUIZ;
var MEP = ['module-0-fundamentals', 'module-1-hvac', 'module-2-plumbing', 'module-3-fire', 'module-4-electrical', 'module-5-fa-elv', 'module-6-vertical-transport'];
function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
function save(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); return true; } catch (e) { return false; } }
function el(t, c, h) { var e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; }
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
function shuffle(n) { var a = []; for (var i = 0; i < n; i++) a.push(i); for (i = n - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function passed(c) { var d = load()[c] || {}; return Q[c].modules.map(function (m, k) { return d[k] && d[k].best >= PASS; }); }
var root = /\/mep-course\//.test(location.pathname) ? '../' : '';
function again(c, k, s) {   /* where to read the point again */
  if (c === 'surge') return '<a href="' + root + s + '.html">Read the article</a>';
  var hs = document.querySelectorAll('h2'); for (var i = 0; i < hs.length; i++) if (hs[i].textContent.trim().indexOf(s + ' ') === 0) { if (!hs[i].id) hs[i].id = 's' + s.replace('.', '-'); return '<a href="#' + hs[i].id + '">Read section ' + s + '</a>'; }
  return '';
}
function mount(box) {
  var c = box.getAttribute('data-quiz'), k = +box.getAttribute('data-module'), M = Q[c].modules[k], d = el('details', 'cq'), sum = el('summary'), st = el('span', 'cq-state'), body = el('form', 'cq-in');
  sum.appendChild(document.createTextNode('Check what you learned: ' + M[0])); sum.appendChild(st); d.appendChild(sum); d.appendChild(body); box.appendChild(d);
  function state() { var r = (load()[c] || {})[k]; st.textContent = r ? (r.best >= PASS ? 'Passed, ' : 'Best so far: ') + r.best + ' of 5' : '5 questions'; st.className = 'cq-state' + (r && r.best >= PASS ? ' ok' : ''); }
  function draw() {
    body.innerHTML = '';
    shuffle(M[1].length).forEach(function (qi, n) { var q = M[1][qi], f = el('fieldset'); f.setAttribute('data-q', qi); f.appendChild(el('legend', '', (n + 1) + '. ' + esc(q.q)));
      shuffle(4).forEach(function (o) { var l = el('label', '', '<input type="radio" name="q' + qi + '" value="' + o + '"><span>' + esc(q.o[o]) + '</span>'); f.appendChild(l); }); body.appendChild(f); });
    var a = el('div', 'cq-act', '<button type="submit" class="cq-btn">Check my answers</button><p class="cq-out" role="status"></p>'); body.appendChild(a);
  }
  body.addEventListener('submit', function (e) {
    e.preventDefault(); var out = body.querySelector('.cq-out'), left = M[1].filter(function (q, i) { return !body.querySelector('[name=q' + i + ']:checked'); }).length;
    if (left) { out.textContent = left === 1 ? 'One question is still open.' : left + ' questions are still open.'; return; }
    var right = 0; body.querySelectorAll('fieldset').forEach(function (f) { var qi = +f.getAttribute('data-q'), pick = f.querySelector(':checked');
      f.querySelectorAll('input').forEach(function (i) { i.disabled = true; if (i.value === '0') i.parentNode.classList.add('right'); });
      var ok = pick.value === '0'; if (ok) right++; else pick.parentNode.classList.add('wrong');
      f.appendChild(el('p', 'cq-why', esc(M[1][qi].w) + (ok ? '' : ' ' + again(c, k, M[1][qi].s)))); });
    var all = load(), r = all[c] = all[c] || {}, best = Math.max(right, (r[k] && r[k].best) || 0); r[k] = { best: best, at: new Date().toISOString().slice(0, 10) }; var kept = save(all); state(); progress();
    var done = passed(c).every(Boolean); if (window.gtag) gtag('event', 'course_quiz', { course: c, module_no: k + 1, score: right });
    out.innerHTML = '<b>' + right + ' of 5.</b> ' + (right >= PASS ? 'Module passed.' : 'Four are needed to pass. Read the points above and try again.') + (kept ? '' : ' This browser is not saving data, so the result will be lost when you leave.') + (done ? ' All seven modules are passed. <a href="' + root + 'certificate.html?course=' + c + '">Get your certificate</a>' : '');
    var b = body.querySelector('button'); b.textContent = 'Try again'; b.type = 'button'; b.className = 'cq-btn ghost'; b.onclick = function () { draw(); body.querySelector('input').focus(); };
  });
  draw(); state();
}
function progress() {
  document.querySelectorAll('[data-progress]').forEach(function (p) { var c = p.getAttribute('data-progress'), a = passed(c), n = a.filter(Boolean).length; p.className = 'cq-prog';
    p.innerHTML = '<span><b>' + n + ' of 7</b> module checks passed</span><span class="cq-dots" aria-hidden="true">' + a.map(function (x) { return '<i' + (x ? ' class="on"' : '') + '></i>'; }).join('') + '</span><a href="' + root + 'certificate.html?course=' + c + '">' + (n === 7 ? 'Get your certificate' : 'About the certificate') + '</a>'; });
}
window.CourseQuiz = { passed: passed, load: load, Q: Q, MEP: MEP };
document.querySelectorAll('[data-quiz]').forEach(mount); progress();
})();
