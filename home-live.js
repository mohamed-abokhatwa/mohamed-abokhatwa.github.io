/* home-live.js: one line at the top of the home page, read from the clock of The Pipeline That Never Sleeps (never-sleeps-core.js) */
(function () {
'use strict';
var a = document.getElementById('homeLive'), N = window.NS; if (!a || !N) return;
a.innerHTML = '<span class="hl-tag"><i></i>Running now</span><span class="hl-say"></span><span class="hl-time"></span>';
var say = a.querySelector('.hl-say'), time = a.querySelector('.hl-time'), last = '';
function tick() {
  var t = Date.now() / 1000, n = N.number(t), c = N.caseOf(n), left = Math.max(0, Math.round((c.close - t) / 60)), h = Math.floor(left / 60);
  var s = t < c.start ? '<b>Case ' + n + ' has just opened on the 42 km main.</b>' : t < c.end ? '<b>Something is wrong on the 42 km main.</b> Can you find it?' : '<b>Case ' + n + ' is closing.</b> A new fault starts soon.';
  if (s !== last) say.innerHTML = last = s;
  time.textContent = (h ? h + ' h ' : '') + (left % 60) + ' min left';
}
tick(); a.hidden = false; setInterval(function () { if (!document.hidden) tick(); }, 5000);
})();
