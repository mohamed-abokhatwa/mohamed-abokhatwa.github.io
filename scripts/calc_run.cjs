/* Runs the calculators in calculators.html without a browser.
   stdin: {"file": "...", "cases": [{"fn": "calcDW", "set": {"dw-Q": 500}, "us": false}]}
   stdout: one {id: text} map per case (the text of every element the calculator wrote).
   Used by scripts/test_calcs.py. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const req = JSON.parse(fs.readFileSync(0, 'utf8'));
const file = req.file || path.join(__dirname, '..', 'calculators.html');
const html = fs.readFileSync(file, 'utf8');
const dec = s => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').replace(/&middot;/g, '·');
const attr = (t, n) => { const m = t.match(new RegExp('\\s' + n + '="([^"]*)"')); return m ? m[1] : null; };
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const main = scripts.find(s => s.includes('const RHO'));
if (!main) throw new Error('calculator script not found');
const root = path.join(__dirname, '..');
const extra = ['yourpipe-solver.js', 'surge-vessel-tool.js'].map(f => path.join(root, f)).filter(f => fs.existsSync(f)).map(f => fs.readFileSync(f, 'utf8'));

function page() {
  const els = {}, inputs = [], qty = [];
  const mk = (id, o) => Object.assign({ id, dataset: {}, style: {}, textContent: '', _html: '', value: '', className: '',
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, addEventListener() {}, setAttribute() {}, getAttribute() { return null; },
    querySelector() { return null; }, querySelectorAll() { return []; }, closest() { return null; },
    get innerHTML() { return this._html; }, set innerHTML(v) { this._html = v; this.textContent = dec(v); } }, o || {});
  for (const m of html.matchAll(/<input\b[^>]*>/g)) {
    const t = m[0], id = attr(t, 'id'), e = mk(id, { value: attr(t, 'value') || '' });
    if (attr(t, 'data-conv')) e.dataset.conv = attr(t, 'data-conv');
    if (/ml-qty/.test(attr(t, 'class') || '')) { e.dataset.k = attr(t, 'data-k'); qty.push(e); }
    const rest = html.slice(m.index + t.length, m.index + t.length + 400).split(/<\/div>|<input/)[0], u = rest.match(/<span class="unit"[^>]*>([\s\S]*?)<\/span>/);
    const span = u ? mk(null, { textContent: dec(u[1]) }) : null;
    e.parentElement = { querySelector: () => span };
    if (id) els[id] = e;
    if (/type="number"/.test(t)) inputs.push(e);
  }
  for (const m of html.matchAll(/<select\b([^>]*)>([\s\S]*?)<\/select>/g)) {
    const id = attr(' ' + m[1], 'id'); if (!id) continue;
    const opts = [...m[2].matchAll(/<option\b([^>]*)>([\s\S]*?)<\/option>/g)].map(o => ({ value: attr(o[1], 'value'), text: dec(o[2]), sel: /\bselected\b/.test(o[1]), getAttribute: n => attr(o[1], n) }));
    const e = mk(id, { options: opts, selectedIndex: Math.max(0, opts.findIndex(o => o.sel)) });
    e.value = opts.length ? opts[e.selectedIndex].value : ''; els[id] = e;
  }
  const written = {};
  const doc = { getElementById: id => els[id] || (new RegExp('id="' + id + '"').test(html) ? (els[id] = mk(id), written[id] = els[id]) : null),
    querySelectorAll: s => s === '.ml-qty' ? qty : /input\[type=number\]/.test(s) ? inputs : [], querySelector: () => null, addEventListener() {}, body: mk('body'), documentElement: mk('html'), createTextNode: () => ({}) };
  const win = { document: doc, localStorage: { getItem: () => null, setItem() {} }, location: { hash: '' }, console, addEventListener() {}, setTimeout: f => f(), clearTimeout() {} };
  win.window = win; win.self = win;
  const ctx = vm.createContext(win);
  extra.forEach(s => vm.runInContext(s, ctx)); vm.runInContext(main, ctx);
  return { ctx, els, written };
}
const out = req.cases.map(c => {
  const p = page();
  vm.runInContext('discoverUnits()', p.ctx);
  Object.entries(c.set || {}).forEach(([k, v]) => {
    const e = p.els[k]; if (!e) throw new Error('no input ' + k + ' for ' + c.fn);
    e.value = String(v); if (e.dataset.si !== undefined) e.dataset.si = String(v);
    if (e.options) { const i = e.options.findIndex(o => o.value === String(v)); if (i < 0) throw new Error('no option ' + v + ' in ' + k); e.selectedIndex = i; }
  });
  if (c.us) vm.runInContext("applyUnits('us')", p.ctx);
  vm.runInContext(c.fn + '()', p.ctx);
  const r = {}; Object.entries(p.written).forEach(([k, e]) => { r[k] = e.textContent; });
  return r;
});
process.stdout.write(JSON.stringify(out));
