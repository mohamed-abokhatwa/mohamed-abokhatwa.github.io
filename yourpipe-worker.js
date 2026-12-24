/* runs the reader's pipeline off the main thread */
importScripts('yourpipe-solver.js?v=3');
self.onmessage = function (e) {
  var m = e.data;
  try { self.postMessage({ id: m.id, r: self.YPSolver.run(m.P, m.c) }); }
  catch (err) { self.postMessage({ id: m.id, err: String(err && err.message || err) }); }
};
