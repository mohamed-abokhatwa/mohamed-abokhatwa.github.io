/* sizes a surge vessel off the main thread */
importScripts('yourpipe-solver.js?v=3', 'surge-vessel-tool.js?v=3');
self.onmessage = function (e) {
  try { self.postMessage({ id: e.data.id, r: self.YPVessel.size(e.data.i) }); }
  catch (err) { self.postMessage({ id: e.data.id, r: { error: 'The simulation stopped: ' + (err && err.message || err) } }); }
};
