// Column separation on the reference main: cavity-model and time-step sensitivity, straight from the engine.
// usage: npx tsx .article-check/colsep.ts > out.json
import { execute, localContext } from '../src/app/commands';
import { solveSteady } from '../src/engine/steady';
import { runTransient } from '../src/engine/transient';
import { defaultSettings, type Network } from '../src/engine/types';
const empty = (): Network => ({ name: 'Untitled', description: '', nodes: [], pipes: [], pumps: [], valves: [], event: { kind: 'none', targets: [], start: 1 }, settings: { ...defaultSettings(), duration: 60 } } as Network);
const ctx = localContext(empty());
const ss = async (c: string, a: unknown) => { const r = await execute(ctx, c, a); if (!r.ok) throw new Error(c + JSON.stringify(r.output)); return r.output as any; };
await ss('new_model', { name: 'Reference main' });
await ss('add_node', { id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss('add_node', { id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss('build_line', { points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss('add_pump_station', { suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss('add_link', { kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss('set_properties', { type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss('set_run_settings', { duration_s: 150, min_pressure_m: 3, max_pressure_m: 136 });
await ss('set_operations', { operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
const r2 = (x: number) => Math.round(x * 100) / 100;
const net = ctx.getNet();
const run = (label: string, set: (n: Network) => void, opt: Record<string, unknown> = {}, hist = false) => {
  const n: Network = structuredClone(net); n.settings.unsteadyFriction = true; n.settings.gasFraction = 1e-7; set(n);
  const steady = solveSteady(n); const R: any = runTransient(n, { steady, frames: 1500, ...opt });
  const e = R.envelopes.find((q: any) => q.id === 'P-1');
  let lmax = -1e9, lmin = 1e9, imax = 0, cav = 0; for (let i = 0; i < e.s.length; i++) { const p = e.hMax[i] - e.z[i], q = e.hMin[i] - e.z[i]; if (p > lmax) { lmax = p; imax = i; } if (q < lmin) lmin = q; cav = Math.max(cav, e.cavMax[i]); }
  let cavTot = 0; for (let i = 0; i < e.s.length; i++) cavTot += e.cavMax[i];
  const o: any = { label, dt: r2(R.dt * 1000) / 1000, reaches: R.reaches, max_m: r2(lmax), at_m: Math.round(e.s[imax]), t_max: r2(e.tMax[imax]), min_m: r2(lmin), cav_max_point_L: Math.round(cav * 1000), cav_sum_L: Math.round(cavTot * 1000) };
  if (hist) { const T = R.times, h = R.nodeHead['M0']; const t: number[] = [], H: number[] = []; let nx = -1; for (let k = 0; k < T.length; k++) if (T[k] >= nx) { t.push(r2(T[k])); H.push(r2(h[k])); nx = T[k] + 0.2; } o.hist = { t, h: H };
    o.profile = { s: Array.from(e.s, (x: number) => Math.round(x)), hmax: Array.from(e.hMax, r2), hmin: Array.from(e.hMin, r2), cav_L: Array.from(e.cavMax, (x: number) => Math.round(x * 1000)), tmax: Array.from(e.tMax, r2) }; }
  return o;
};
const out: any = { runs: [] };
out.runs.push(run('default', () => {}, {}, true));
out.runs.push(run('quasi-steady friction', (n) => { n.settings.unsteadyFriction = false; }));
for (const g of [1e-8, 1e-6, 1e-5, 1e-4]) out.runs.push(run('gas ' + g, (n) => { n.settings.gasFraction = g; }, {}, g === 1e-5));
out.runs.push(run('no column separation', () => {}, { noCavitation: true }, true));
for (const dt of [0.4, 0.2, 0.1, 0.05, 0.025]) out.runs.push(run('fixed dt ' + dt, () => {}, { fixedDt: dt }));
for (const dt of [0.4, 0.2, 0.1, 0.05, 0.025]) out.runs.push(run('fixed dt ' + dt + ' qs', (n) => { n.settings.unsteadyFriction = false; }, { fixedDt: dt }));
console.log(JSON.stringify(out));
