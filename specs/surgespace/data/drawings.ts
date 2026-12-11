// Drawings-to-model article: SurgeSpace's document intake (app/intake.ts) run headless on my own generic document pack:
// a long-section table, a pump data sheet table and the design notes. Then the reading errors an engineer (or an AI)
// can make, each built, verified by SurgeSpace's own checks, run as a two-pump trip, and its vessel tested on the true line.
// usage: npx tsx .article-check/drawings.ts > drawings.json   (copy of specs/surgespace/data/drawings.ts)
import { sheetEvidence, findGaps, buildBasis, buildFromBasis, verifyModel, type Evidence, type IntakeDoc } from '../src/app/intake';
import { solveSteady } from '../src/engine/steady';
import { runTransient } from '../src/engine/transient';
import { sizeVessel } from '../src/engine/analysis';
import type { Network } from '../src/engine/types';

const LS: [number, number, number][] = [ // chainage m, ground level m, pipe invert m
  [0, 11.5, 9.0], [500, 18.2, 16.5], [750, 23.0, 21.4], [1000, 31.6, 30.0], [1250, 35.1, 33.6], [1500, 39.4, 38.0],
  [1750, 37.2, 35.8], [2000, 34.5, 33.0], [2250, 37.9, 36.4], [2500, 43.2, 41.8], [2750, 49.0, 47.6], [3000, 53.8, 52.3], [3250, 57.5, 56.1],
  [3500, 61.4, 60.0], [3650, 64.2, 62.8], [3800, 65.4, 64.0], [3950, 64.0, 62.6], [4100, 60.5, 59.1], [4300, 56.6, 55.2], [4550, 55.9, 54.5],
  [4800, 58.4, 57.0], [5100, 62.1, 60.7], [5400, 65.9, 64.5], [5700, 69.3, 67.9], [6000, 72.6, 71.2], [6200, 73.4, 72.0]];
const PC: [number, number][] = [[0, 112], [50, 108], [100, 100], [150, 88], [175, 80], [200, 70]]; // per pump, L/s and m
const sheetDoc = (ls: [number, number, number][], pc: [number, number][], qUnit = 'Flow (L/s)'): IntakeDoc => ({
  id: 'D1', name: 'long-section.xlsx', kind: 'sheet' as never, pages: [], sheets: [
    { name: 'Long section', rows: [['Chainage (m)', 'Ground level (m)', 'Invert level (m)'], ...ls.map((r) => [...r])] },
    { name: 'Pump curve', rows: [[qUnit, 'Head (m)'], ...pc.map((r) => [...r])] }] });
let k = 0;
const note = (type: Evidence['type'], values: Record<string, number | string>): Evidence => ({ id: `n${k++}`, type, values, source: { doc: 'D2', how: 'user' }, confidence: 1, status: 'accepted' });
const NOTES = () => [
  note('design', { design_flow_lps: 300 }), note('pipe', { diameter_mm: 504, material: 'Ductile iron K9, cement lined', class_bar: 16 }),
  note('pump', { count: 2, speed_rpm: 1480, inertia_kgm2: 11, duty_flow_lps: 150, duty_head_m: 88 }),
  note('reservoir', { level_m: 12, chainage_m: 0 }), note('tank', { level_m: 78, chainage_m: 6200 }),
  note('airValve', { chainage_m: 1500, diameter_mm: 100 }), note('airValve', { chainage_m: 3800, diameter_mm: 150 })];

const r2 = (x: number) => Math.round(x * 100) / 100;
function trip(net: Network, dur = 200) {
  const n: Network = structuredClone(net);
  n.event = { kind: 'pumpTrip', targets: n.pumps.map((p) => p.id), start: 1 } as never; n.settings = { ...n.settings, duration: dur };
  const st = solveSteady(n); const R: any = runTransient(n, { steady: st, envelopeOnly: true });
  let mx = -1e9, mn = 1e9, cav = 0, mnAt = 0, tMn = 0; const ch: number[] = [], lo: number[] = [], hi: number[] = [], z: number[] = [];
  // chainage along the line: pipes in order from PS-D
  const order: any[] = []; let at = 'PS-D'; const used = new Set();
  for (;;) { const p = n.pipes.find((q) => q.from === at && !used.has(q.id)); if (!p) break; used.add(p.id); order.push(p); at = p.to; }
  let c0 = 0;
  for (const p of order) { const e = R.envelopes.find((x: any) => x.id === p.id);
    for (let i = 0; i < e.s.length; i++) { const a = e.hMax[i] - e.z[i], b = e.hMin[i] - e.z[i]; ch.push(r2(c0 + e.s[i])); hi.push(r2(e.hMax[i])); lo.push(r2(e.hMin[i])); z.push(r2(e.z[i]));
      if (a > mx) mx = a; if (b < mn - 1e-6) { mn = b; mnAt = c0 + e.s[i]; tMn = e.tMin?.[i] ?? 0; } cav = Math.max(cav, e.cavMax?.[i] ?? 0); }
    c0 += p.length; }
  const q = n.pumps.reduce((a, p) => a + (st.flows.get(p.id) ?? 0), 0) * 1000;
  return { q: r2(q), max: r2(mx), min: r2(mn), minAt: Math.round(mnAt), tMin: r2(tMn), cav_l: r2(cav * 1000), env: { ch, lo, hi, z } };
}
function withVessel(net: Network, v: { volume: number; gasVolume: number; connDiameter: number }) {
  const n: Network = structuredClone(net); const d: any = n.nodes.find((x) => x.id === 'PS-D');
  d.vessel = { n: 1.2, kIn: 2.5, kOut: 0.5, gasInput: 'volume', volume: v.volume, gasVolume: v.gasVolume, connDiameter: v.connDiameter }; return n;
}
async function build(ls: [number, number, number][], pc: [number, number][], notes: Evidence[], qUnit?: string) {
  const doc = sheetDoc(ls, pc, qUnit); const ev = [...sheetEvidence(doc).map((e) => ({ ...e, status: 'accepted' as const })), ...notes];
  const gaps = findGaps(ev); const b = buildBasis(ev, gaps, [{ id: 'D1', name: 'long-section.xlsx' }, { id: 'D2', name: 'drawing notes' }]);
  const { net, notes: bn } = await buildFromBasis(b, 'Rising main from the documents');
  const ver = await verifyModel(net, b);
  return { ev, gaps: gaps.filter((g) => g.status === 'open').map((g) => g.id), basis: { trace: b.trace, curve: b.curve, classM: b.classM, diameterMm: b.diameterMm, n: b.profile.length }, net, notes: bn, ver };
}
const out: any = { LS, PC, cases: [] };
const T = await build(LS, PC, NOTES());
out.trace = T.basis.trace; out.verify = T.ver; out.buildNotes = T.notes; out.gaps = T.gaps;
out.netSummary = { pipes: T.net.pipes.length, nodes: T.net.nodes.length, a: T.net.pipes[0].wavespeed, eps: T.net.pipes[0].roughness, avs: T.net.nodes.filter((n: any) => n.airValve).map((n) => n.id), pump: T.net.pumps[0] };
const trueNet: Network = T.net;
const variants: [string, () => Promise<any>][] = [
  ['As read', async () => T],
  ['High point level misread, 64.0 read as 54.0', async () => build(LS.map((r) => (r[0] === 3800 ? [r[0], r[1], 54.0] : r)) as any, PC, NOTES())],
  ['Long section read at 1,000 m intervals only', async () => build(LS.filter((r) => r[0] % 1000 === 0 || r[0] === 6200), PC, NOTES())],
  ['Pump curve in m3/h read as L/s', async () => build(LS, PC.map(([q, h]) => [q * 3.6, h]), NOTES().map((e) => (e.type === 'pump' ? note('pump', { count: 2, speed_rpm: 1480, inertia_kgm2: 11 }) : e)), 'Flow (L/s)')],
  ['Inertia not on the data sheet (Thorley estimate)', async () => build(LS, PC, NOTES().map((e) => (e.type === 'pump' ? note('pump', { count: 2, speed_rpm: 1480, duty_flow_lps: 150, duty_head_m: 88 }) : e)))],
  ['Tank bottom 72.5 m read as the water level', async () => build(LS, PC, NOTES().map((e) => (e.type === 'tank' ? note('tank', { level_m: 72.5, chainage_m: 6200 }) : e)))],
  ['Nominal DN500 used as the bore', async () => build(LS, PC, NOTES().map((e) => (e.type === 'pipe' ? note('pipe', { diameter_mm: 500, material: 'Ductile iron', class_bar: 16 }) : e)))],
  ['Material read as PE100', async () => build(LS, PC, NOTES().map((e) => (e.type === 'pipe' ? note('pipe', { diameter_mm: 504, material: 'PE100', class_bar: 16 }) : e)))],
];
for (const [label, mk] of variants) {
  const B = await mk(); const tr = trip(B.net);
  const wizDur = B.net.settings.duration;
  const v0 = sizeVessel(B.net, 'PS-D');                      // on the run length the build sets (8L/a)
  const own0 = v0.ok ? trip(withVessel(B.net, v0)) : null;
  const long: Network = structuredClone(B.net); long.settings = { ...long.settings, duration: 200 };
  const v = sizeVessel(long, 'PS-D');
  const onTrue = v.ok ? trip(withVessel(trueNet, v)) : null;
  const own = v.ok ? trip(withVessel(B.net, v)) : null;
  out.cases.push({ label, flags: B.ver.filter((x: any) => !x.ok).map((x: any) => `${x.what}: ${x.detail}`), ver: B.ver, gaps: B.gaps, q: tr.q, max: tr.max, min: tr.min, minAt: tr.minAt, cav_l: tr.cav_l,
    wizDur, vessel0: { ok: v0.ok, volume: r2(v0.volume), gas: r2(v0.gasVolume) }, own0: own0 && { min: own0.min, minAt: own0.minAt, tMin: own0.tMin, cav_l: own0.cav_l },
    vessel: { ok: v.ok, volume: r2(v.volume), gas: r2(v.gasVolume), conn: v.connDiameter }, own: own && { min: own.min, max: own.max, cav_l: own.cav_l, tMin: own.tMin, env: label === 'As read' ? own.env : undefined }, own0env: label === 'As read' && own0 ? trip(withVessel(B.net, v0)).env : undefined, inertia: B.net.pumps[0].inertia,
    onTrue: onTrue && { min: onTrue.min, minAt: onTrue.minAt, tMin: onTrue.tMin, max: onTrue.max, cav_l: onTrue.cav_l }, env: label === 'As read' ? tr.env : undefined,
    envTrue: label === 'Long section read at 1,000 m intervals only' && onTrue ? onTrue.env : undefined, a: B.net.pipes[0].wavespeed, curve: B.basis.curve, classM: B.basis.classM });
  console.error(label, '| q', tr.q, 'min', tr.min, 'max', tr.max, '| wiz', wizDur, v0.volume, own0?.min, own0?.tMin, '| long', v.volume, own?.min, '| onTrue', onTrue?.min, onTrue?.minAt, onTrue?.cav_l);
}
const noAV = (net: Network) => { const n: Network = structuredClone(net); n.nodes.forEach((x: any) => { x.airValve = undefined; }); return n; };
out.noAV = Object.fromEntries([[11.5, 5.75], [9, 3.15], [5.5, 1.92]].map(([V, g]) => { const r = trip(withVessel(noAV(trueNet), { volume: V, gasVolume: g, connDiameter: 0.35 })); return [String(V), { min: r.min, minAt: r.minAt, max: r.max, cav_l: r.cav_l }]; }));
console.error(out.noAV);
console.log(JSON.stringify(out));
