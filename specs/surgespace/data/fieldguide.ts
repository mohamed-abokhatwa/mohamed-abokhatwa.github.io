// Field guide "Ten Costly Mistakes in Pressure Pipeline Design": the one pipeline (12 km DN800 DI, 700 L/s, high points at
// 3 km and 8 km) through the transient mistakes. usage: npx tsx .article-check/fieldguide.ts > fieldguide.json
import { execute, localContext } from '../src/app/commands';
import { solveSteady } from '../src/engine/steady';
import { runTransient } from '../src/engine/transient';
import { defaultSettings, type Network } from '../src/engine/types';
const empty = (): Network => ({ name: 'Untitled', description: '', nodes: [], pipes: [], pumps: [], valves: [], event: { kind: 'none', targets: [], start: 1 }, settings: { ...defaultSettings(), duration: 60 } } as Network);
const ctx = localContext(empty());
const ss = async (c: string, a: unknown) => { const r = await execute(ctx, c, a); if (!r.ok) throw new Error(c + JSON.stringify(r.output)); return r.output as any; };
await ss('new_model', { name: 'Field guide main' });
await ss('add_node', { id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss('add_node', { id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss('build_line', { points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'HP1', chainage_m: 3000, elevation_m: 30 }, { id: 'LP1', chainage_m: 5500, elevation_m: 12 },
    { id: 'HP2', chainage_m: 8000, elevation_m: 38 }, { id: 'VE', chainage_m: 12000, elevation_m: 25 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss('add_node', { id: 'RES', kind: 'reservoir', x: 12100, y: 0, elevation_m: 25, water_level_m: 44.8 });
const ev = await ss('add_link', { kind: 'lineValve', from: 'VE', to: 'RES', diameter_mm: 800 });
const ps = await ss('add_pump_station', { suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss('add_link', { kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss('set_properties', { type: 'valve', ids: [dv.id, ev.id], values: { k_open: 0.2 } });
await ss('set_run_settings', { duration_s: 300, min_pressure_m: 3, max_pressure_m: 136 });
const base: any = structuredClone(ctx.getNet());
const PUMP = base.pumps[0].id, EV = ev.id;
const OFF: Record<string, number> = { 'P-1': 0, 'P-2': 3000, 'P-3': 5500, 'P-4': 8000 };
const r2 = (x: number) => Math.round(x * 100) / 100;
const TRIP = { kind: 'pumpTrip', pumpMode: 'trip', targets: [PUMP], start: 1 };
const node = (n: any, id: string) => n.nodes.find((q: any) => q.id === id);
const run = (label: string, set: (n: any) => void, opt: Record<string, unknown> = {}, keep = false) => {
  const n: any = structuredClone(base); n.settings.unsteadyFriction = !process.env.QS; n.settings.gasFraction = 1e-7; n.event = structuredClone(TRIP); set(n);
  const steady = solveSteady(n); const R: any = runTransient(n, { steady, frames: 1500, ...opt });
  const s: number[] = [], z: number[] = [], h0: number[] = [], hx: number[] = [], hn: number[] = [], cv: number[] = [];
  for (const id of ['P-1', 'P-2', 'P-3', 'P-4']) { const e = R.envelopes.find((q: any) => q.id === id);
    for (let i = (id === 'P-1' ? 0 : 1); i < e.s.length; i++) { s.push(OFF[id] + e.s[i]); z.push(e.z[i]); h0.push(e.hSteady[i]); hx.push(e.hMax[i]); hn.push(e.hMin[i]); cv.push(e.cavMax[i]); } }
  let pmax = -1e9, pmin = 1e9, smax = 0, smin = 0, cav = 0, scav = 0;
  for (let i = 0; i < s.length; i++) { const a = hx[i] - z[i], b = hn[i] - z[i]; if (a > pmax) { pmax = a; smax = s[i]; } if (b < pmin) { pmin = b; smin = s[i]; } if (cv[i] > cav) { cav = cv[i]; scav = s[i]; } }
  const o: any = { label, q0_lps: r2((steady.flows as any).get('P-1') * 1000), max_m: r2(pmax), max_at_m: Math.round(smax), min_m: r2(pmin), min_at_m: Math.round(smin),
    cav_L: Math.round(cav * 1000), cav_at_m: Math.round(scav), cav_sum_L: Math.round(cv.reduce((a, b) => a + b, 0) * 1000), dt: R.dt, reaches: R.reaches,
    slams: (R.slams ?? []).filter((q: any) => q.joukowsky >= 0.5).map((q: any) => ({ id: q.id, kind: q.kind, t: r2(q.t), surge: r2(q.joukowsky), peak: r2(q.peakPressure) })).slice(0, 6),
    vessel: Object.fromEntries(Object.entries(R.vessels).map(([k, v]: any) => [k, { minGas: r2(v.minGas), maxGas: r2(v.maxGas), volume: v.volume, emptied: v.emptied, gas0: r2(v.gas?.[0] ?? NaN) }])),
    air: Object.fromEntries(Object.entries(R.airValves).map(([k, v]: any) => [k, r2(v.maxAir * 1000)])) };
  if (keep) { const step = Math.max(1, Math.floor(s.length / 240)); const idx = s.map((_, i) => i).filter((i) => i % step === 0 || i === s.length - 1);
    o.profile = { s: idx.map((i) => Math.round(s[i])), z: idx.map((i) => r2(z[i])), h0: idx.map((i) => r2(h0[i])), hmax: idx.map((i) => r2(hx[i])), hmin: idx.map((i) => r2(hn[i])), cav_L: idx.map((i) => Math.round(cv[i] * 1000)) };
    const T = R.times; const t: number[] = []; const H: Record<string, number[]> = { M0: [], HP1: [], HP2: [], VE: [] }; let nx = -1;
    for (let k = 0; k < T.length; k++) if (T[k] >= nx) { t.push(r2(T[k])); for (const id of Object.keys(H)) H[id].push(r2(R.nodeHead[id][k] - node(n, id).elev)); nx = T[k] + 0.5; }
    o.hist = { t, ...H }; }
  return o;
};
const out: any = { pump: base.pumps[0], runs: [] };
const P = (o: any) => out.runs.push(o);
// M2/M3: unprotected pump trip; elastic answer without column separation; the series' instant stop for comparison
P(run('Trip, unprotected', () => {}, {}, true));
P(run('Trip, unprotected, no column separation', () => {}, { noCavitation: true }, true));
P(run('Trip, unprotected, quasi-steady friction', (n) => { n.settings.unsteadyFriction = false; }));
for (const g of [1e-6, 1e-5]) P(run('Trip, unprotected, gas ' + g, (n) => { n.settings.gasFraction = g; }));
P(run('Trip, unprotected, 600 s', (n) => { n.settings.duration = 600; }));
// M4: air valves at both high points
const AV = (type: string, din: number, dout: number, small?: number) => (n: any) => { for (const id of ['HP1', 'HP2']) node(n, id).airValve = { type, inDiameter: din / 1000, outDiameter: dout / 1000, ...(small ? { smallDiameter: small / 1000 } : {}) }; };
P(run('Air valves DN200, double, 200/200', AV('double', 200, 200), {}, true));
P(run('Air valves DN200, double, 200/50', AV('double', 200, 50), {}, true));
P(run('Air valves DN200, three-stage', AV('threeStage', 200, 200), {}, true));
P(run('Air valves DN200, double, 200/200, 600 s', (n) => { AV('double', 200, 200)(n); n.settings.duration = 600; }));
// M5: vessel at the pump discharge, sized with a sound pre-charge, then the pre-charge wrong
const VSEL = Number(process.env.VSEL ?? 100);
const VES = (V: number, pre: number) => (n: any) => { node(n, 'M0').vessel = { volume: V, gasVolume: V / 2, gasInput: 'precharge', prechargeHead: pre, connDiameter: 0.4, kIn: 2.5, kOut: 0.5, n: 1.2, bladder: true }; };
for (const pre of [15, 20, 25]) for (const V of [50, 75, 100, 125, 150, 200]) P(run(`Vessel ${V} m3, pre-charge ${pre} m`, VES(V, pre)));
for (const pre of [10, 15, 20, 25, 35, 50, 65, 80, 90]) P(run(`Vessel VSEL m3, pre-charge ${pre} m`, VES(VSEL, pre), {}, [20, 50, 80].includes(pre)));
for (const pre of [20]) P(run(`Vessel VSEL m3, pre-charge ${pre} m, 600 s`, (n) => { VES(VSEL, pre)(n); n.settings.duration = 600; }));
// M6: closing the delivery valve with the pump running
for (const law of ['gate', 'butterfly']) for (const T of [10, 23, 60, 120, 240]) P(run(`Valve ${law}, ${T} s`, (n) => { n.valves.find((v: any) => v.id === EV).law = law; n.event = { kind: 'valveClose', targets: [EV], start: 1, duration: T }; n.settings.duration = Math.max(300, T + 200); }, {}, T === 23 && law === 'butterfly'));
// M7: controlled stops and starts
for (const T of [30, 60, 120, 240]) P(run(`Stop ramp ${T} s`, (n) => { n.event = { kind: 'pumpTrip', pumpMode: 'ramp', targets: [PUMP], start: 1, duration: T }; n.settings.duration = Math.max(300, T + 200); }));
P(run('Valve butterfly, two-stage 30 s to 15 %, then 210 s', (n) => { n.valves.find((v: any) => v.id === EV).law = 'butterfly'; n.event = { kind: 'valveClose', targets: [EV], start: 1, duration: 240, curve: [[0, 1], [30, 0.15], [240, 0]] }; n.settings.duration = 500; }, {}, true));
P(run('Valve butterfly, curve check = linear 240 s', (n) => { n.valves.find((v: any) => v.id === EV).law = 'butterfly'; n.event = { kind: 'valveClose', targets: [EV], start: 1, duration: 240, curve: [[0, 1], [240, 0]] }; n.settings.duration = 500; }));
for (const T of [600]) P(run(`Valve butterfly, ${T} s`, (n) => { n.valves.find((v: any) => v.id === EV).law = 'butterfly'; n.event = { kind: 'valveClose', targets: [EV], start: 1, duration: T }; n.settings.duration = T + 200; }));
for (const T of [5, 60]) P(run(`Start ramp ${T} s`, (n) => { n.event = { kind: 'pumpTrip', pumpMode: 'start', targets: [PUMP], start: 1, duration: T }; }));
console.log(JSON.stringify(out));
