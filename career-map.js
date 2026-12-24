/* career-map.js: the projects listed on this page, placed on a map in the order they were worked on. Outlines: Natural Earth, public domain. Places are approximate. */
(function () {
'use strict';
var box = document.getElementById('careerMap'); if (!box) return; box.closest('.career').hidden = false;
var SA = [42.78,16.35,42.65,16.77,42.35,17.08,42.27,17.47,41.75,17.83,41.22,18.67,40.94,19.49,40.25,20.17,39.8,20.34,39.14,21.29,39.02,21.99,39.07,22.58,38.49,23.69,38.02,24.08,37.48,24.29,37.15,24.86,37.21,25.08,36.93,25.6,36.64,25.83,36.25,26.57,35.64,27.38,35.13,28.06,34.63,28.06,34.79,28.61,34.83,28.96,34.96,29.36,36.07,29.2,36.5,29.51,36.74,29.87,37.5,30,37.67,30.34,38,30.51,37,31.51,39,32.01,39.2,32.16,40.4,31.89,41.89,31.19,44.71,29.18,46.57,29.1,47.46,29,47.71,28.53,48.42,28.55,48.81,27.69,49.3,27.46,49.47,27.11,50.15,26.69,50.21,26.28,50.11,25.94,50.24,25.61,50.53,25.33,50.66,25,50.81,24.75,51.11,24.56,51.39,24.63,51.58,24.25,51.62,24.01,52,23,55.01,22.5,55.21,22.71,55.67,22,55,20,52,19,49.12,18.62,48.18,18.17,47.47,17.12,47,16.95,46.75,17.28,46.37,17.23,45.4,17.33,45.22,17.43,44.06,17.41,43.79,17.32,43.38,17.58,43.12,17.09,43.22,16.67];
var EG = [34.92,29.5,34.64,29.1,34.43,28.34,34.15,27.82,33.92,27.65,33.59,27.97,33.14,28.42,32.42,29.85,32.32,29.76,32.73,28.71,33.35,27.7,34.1,26.14,34.47,25.6,34.8,25.03,35.69,23.93,35.49,23.75,35.53,23.1,36.69,22.2,36.87,22,32.9,22,29.02,22,26.6,22,26.6,31.58,27.46,31.32,28.45,31.03,28.91,30.87,29.68,31.19,30.1,31.47,30.98,31.56,31.69,31.43,31.96,30.93,32.19,31.26,32.99,31.02,33.77,30.97,34.27,31.22];
/* name, years, what, size line, kind, places */
var P = [
 ['Alexandria', '2004 to 2006', 'Two sewage treatment plants', '20,000 and 10,000 m³ a day', 'plant', [[29.92, 31.2]], 30, 'Mechanical Engineer'],
 ['Nubaria, Egypt', '2006 to 2010', 'Combined cycle power station', '750 MW', 'power', [[30.07, 30.67]], 0, 'Senior Mechanical Engineer'],
 ['Buraydah', '2010 to 2017, 2021 to 2022', 'Reverse osmosis plants, a sewage plant and a ceramic membrane plant', 'up to 200,000 m³ a day', 'plant', [[43.97, 26.33]], 200, 'Senior Mechanical Design Engineer to Engineering Manager'],
 ['Al-Baha', '2014 to 2017', 'Membrane sewage treatment plant', '12,500 m³ a day', 'plant', [[41.47, 20.01]], 12.5, 'Design Project Manager'],
 ['Waad Alshamal', '2018 to 2021', 'Water transmission and pump stations', '400+ km of pipe', 'pipe', [[38.9, 31.62]], 400, 'Technical Support Team Manager'],
 ['NEOM', '2018 to 2021', 'Water transmission and storage', '80 km of pipe, 145,000 m³ of tanks', 'pipe', [[35.45, 28.05]], 80, 'Technical Support Team Manager'],
 ['Dammam and Jubail', '2022 to 2023', 'Strategic water networks', '100+ km of pipe, reservoirs to 44,000 m³', 'pipe', [[50.1, 26.43], [49.66, 27.01]], 100, 'Technical Manager'],
 ['Diriyah', '2024 to 2026', 'Sewage treatment plant', '42,000 m³ a day', 'plant', [[46.57, 24.73]], 42, 'Technical Manager'],
 ['Jeddah Tower', '2026 to now', 'Mechanical and MEP systems', 'one of the world’s tallest buildings', 'tower', [[39.08, 21.73]], 0, 'Mechanical Manager']
];
var X = function (l) { return (l - 26.6) * 32.2; }, Y = function (l) { return (32.9 - l) * 35.2; };
function land(a) { var s = 'M'; for (var i = 0; i < a.length; i += 2) s += (i ? 'L' : '') + X(a[i]).toFixed(1) + ' ' + Y(a[i + 1]).toFixed(1); return s + 'Z'; }
var LB = { 0: [0, -20, 'middle'], 1: [16, 22, 'start'], 2: [0, -30, 'middle'], 3: [14, 5, 'start'], 4: [0, -26, 'middle'], 5: [-4, 30, 'start'], 6: [10, 34, 'end'], 7: [18, 5, 'start'], 8: [-16, 5, 'end'] };
function mark(p, i) {
  return '<g class="cm-p" data-i="' + i + '">' + p[5].map(function (c) { var x = X(c[0]), y = Y(c[1]), q;
    if (p[4] === 'plant') { q = 5 + Math.sqrt(p[6]) * 1.25; return '<circle cx="' + x + '" cy="' + y + '" r="' + q.toFixed(1) + '" class="f-w w2"/><circle cx="' + x + '" cy="' + y + '" r="' + q.toFixed(1) + '" class="sl l-w"/>'; }
    if (p[4] === 'pipe') { q = 9 + p[6] * .1; return '<path class="sl l-a" style="stroke-width:5" d="M' + (x - q) + ' ' + (y + 5) + 'L' + (x - q * .3) + ' ' + (y - 4) + 'L' + (x + q * .4) + ' ' + (y + 3) + 'L' + (x + q) + ' ' + (y - 6) + '"/>'; }
    if (p[4] === 'power') return '<path class="sl l-f" style="fill:var(--sheet)" d="M' + (x + 3) + ' ' + (y - 11) + 'L' + (x - 6) + ' ' + (y + 2) + 'H' + x + 'L' + (x - 3) + ' ' + (y + 11) + 'L' + (x + 6) + ' ' + (y - 2) + 'H' + x + 'Z"/>';
    return '<path class="f-f" d="M' + (x - 7) + ' ' + (y + 4) + 'L' + x + ' ' + (y - 34) + 'L' + (x + 7) + ' ' + (y + 4) + 'Z"/>'; }).join('') + (LB[i] ? '<text x="' + (X(p[5][0][0]) + LB[i][0]).toFixed(1) + '" y="' + (Y(p[5][0][1]) + LB[i][1]).toFixed(1) + '" text-anchor="' + LB[i][2] + '" class="tk">' + p[0].replace(', Egypt', '') + '</text>' : '') + '</g>';
}
box.innerHTML = '<div class="cm-map dw"><svg viewBox="0 -26 960 620" role="img" aria-label="Map of the projects in Egypt and Saudi Arabia">' + '<path class="cm-land" d="' + land(EG) + '"/><path class="cm-land" d="' + land(SA) + '"/><path class="cm-way" d=""/><text x="' + X(35.95) + '" y="' + Y(25.1) + '" class="cm-sea" transform="rotate(58 ' + X(35.95) + ' ' + Y(25.1) + ')">Red Sea</text>' + P.map(mark).join('') + '</svg><p class="cm-key"><span><i class="k1"></i>treatment plant, larger circle for more water</span><span><i class="k2"></i>pipeline, longer line for more kilometres</span></p></div><ol class="cm-list">' + P.map(function (p, i) { return '<li><button type="button" data-i="' + i + '"><small>' + p[1] + '</small><b>' + p[0] + '</b><span class="cm-more">' + p[2] + '<em>' + p[3] + '</em>' + p[7] + '</span></button></li>'; }).join('') + '</ol>';
var bs = box.querySelectorAll('button'), ms = box.querySelectorAll('.cm-p'), way = box.querySelector('.cm-way');
function pick(i) { [].forEach.call(bs, function (b, k) { b.setAttribute('aria-expanded', k === i); }); [].forEach.call(ms, function (m, k) { m.classList.toggle('on', k === i); m.classList.toggle('past', k < i); }); way.setAttribute('d', 'M' + P.slice(0, i + 1).map(function (p) { return X(p[5][0][0]).toFixed(1) + ' ' + Y(p[5][0][1]).toFixed(1); }).join('L')); }
box.addEventListener('click', function (e) { var g = e.target.closest('[data-i]'); if (g) pick(+g.dataset.i); });
pick(P.length - 1);
})();
