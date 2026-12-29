/* home-live.js: one line at the top of the home page, read from the clock of The Pipeline That Never Sleeps (never-sleeps-core.js) */
(function () {
'use strict';
var a = document.getElementById('homeLive'), N = window.NS; if (!a || !N) return;
a.innerHTML = '<span class="hl-tag"><i></i>Running now</span><span class="hl-say"></span><span class="hl-time"></span>';
var say = a.querySelector('.hl-say'), time = a.querySelector('.hl-time'), last = '';
function tick() {
  var t = Date.now() / 1000, n = N.number(t), c = N.caseOf(n), left = Math.max(0, Math.round((c.close - t) / 60)), h = Math.floor(left / 60);
  var s = t < c.start ? '<b>Live puzzle: case ' + n + ' has just opened</b> on a 42 km water main.' : t < c.end ? '<b>Live puzzle: find the hidden fault</b> in a 42 km water main.' : '<b>Live puzzle: case ' + n + ' is closing.</b> A new case opens soon.';
  if (s !== last) say.innerHTML = last = s;
  time.textContent = (h ? h + ' h ' : '') + (left % 60) + ' min left';
}
tick(); a.hidden = false; setInterval(function () { if (!document.hidden) tick(); }, 5000);
})();
