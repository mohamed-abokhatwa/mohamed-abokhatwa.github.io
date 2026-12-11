// Daily operation article: the town supply example, 48 h extended period, then a pump-trip surge run from every hour.
// usage: npx tsx .article-check/daily.ts > out.json
import { execute, localContext } from '../src/app/commands';
import { solveSteady } from '../src/engine/steady';
import { runTransient } from '../src/engine/transient';
import { runEPS, networkAt } from '../src/engine/eps';
import { defaultSettings, type Network } from '../src/engine/types';
const empty = (): Network => ({ name: 'Untitled', description: '', nodes: [], pipes: [], pumps: [], valves: [], event: { kind: 'none', targets: [], start: 1 }, settings: { ...defaultSettings(), duration: 60 } } as any);
const ctx = localContext(empty());
const ss = async (c: string, a: unknown) => { const r = await execute(ctx, c, a); if (!r.ok) throw new Error(c + JSON.stringify(r.output)); return r.output as any; };
await ss('load_example', { id: 'town' });
const net = structuredClone(ctx.getNet());
if (process.env.NOVES) (net.nodes.find((n) => n.id === 'PS-D') as any).vessel = undefined;
const r2 = (x: number) => Math.round(x * 100) / 100;
const eps = runEPS({ ...net, eps: { ...net.eps!, quality: 'none', reportStep: 900 } } as any);
const T = eps.times, every = Math.round(3600 / (T[1] - T[0]));
const hourly = T.map((t, i) => ({ h: t / 3600, level: r2(eps.level.TANK[i]), pu1: eps.status.PU1[i], pu2: eps.status.PU2[i], q_lps: r2(eps.flow.RM1[i] * 1000),
  p_psd: r2(eps.pressure['PS-D'][i]), p_t3: r2(eps.pressure.T3[i]), p_t1: r2(eps.pressure.T1[i]) }));
const runs: any[] = [];
const forced = (h: number, level: number, both: boolean) => { const a = networkAt(net, h * 3600); a.pumps.forEach((p, i) => { p.on = both || i === 0; });
  const tk: any = a.nodes.find((n) => n.id === 'TANK'); tk.head = tk.elev + level; tk.storage.initLevel = level; return a; };
const cases: [string, number, number, boolean][] = [['one pump, tank 2.0 m', 9, 2.0, false], ['one pump, tank 5.5 m', 9, 5.5, false], ['two pumps, tank 1.2 m', 9, 1.2, true], ['two pumps, tank 4.5 m', 9, 4.5, true], ['two pumps, tank 0.5 m', 9, 0.5, true]];
for (let ci = -1; ci < 192 + cases.length; ci++) {
  const h = ci < 192 ? Math.max(ci, 0) * 0.25 : 9; if (ci === -1) continue;
  const at = ci < 192 ? networkAt(net, h * 3600) : forced(...(cases[ci - 192].slice(1) as [number, number, boolean]));
  at.settings = { ...at.settings, duration: 150 };
  const on = at.pumps.filter((p) => p.on).map((p) => p.id);
  if (!on.length) { runs.push({ h, on: 0 }); continue; }
  at.event = { kind: 'pumpTrip', targets: on, start: 1 } as any; at.extraEvents = undefined;
  const steady = solveSteady(at); const R: any = runTransient(at, { steady, frames: 600 });
  const env = (ids: string[], k: 'hMax' | 'hMin', f: (a: number, b: number) => number) => ids.map((id) => { const e = R.envelopes.find((q: any) => q.id === id); return Array.from(e[k] as ArrayLike<number>, (x: number, i: number) => x - e.z[i]).reduce((a, b) => f(a, b)); }).reduce((a, b) => f(a, b));
  const lv = at.nodes.find((n) => n.id === 'TANK')!;
  runs.push({ h, case: ci >= 192 ? cases[ci - 192][0] : undefined, on: on.length, level: r2((lv as any).storage.initLevel), q_lps: r2(steady.flows.get('RM1')! * 1000),
    rm_max: r2(env(['RM1', 'RM2'], 'hMax', Math.max)), rm_min: r2(env(['RM1', 'RM2'], 'hMin', Math.min)), dist_max: r2(env(['D1', 'D2', 'D3', 'D4', 'D5'], 'hMax', Math.max)),
    psd_max: r2(Math.max(...R.nodeHead['PS-D']) - 100), t_psd_max: r2(R.times[Array.from(R.nodeHead['PS-D'] as ArrayLike<number>).indexOf(Math.max(...R.nodeHead['PS-D']))]), psd_min: r2(Math.min(...R.nodeHead['PS-D']) - 100), hp_min: r2(Math.min(...R.nodeHead['HP']) - 128), cav_l: r2(Math.max(0, ...R.envelopes.flatMap((e: any) => Array.from(e.cavMax as ArrayLike<number>))) * 1000), gas_max: r2(R.vessels?.['PS-D']?.maxGas ?? NaN) });
  console.error(JSON.stringify(runs[runs.length - 1]));
}
console.log(JSON.stringify({ every, hourly, runs, energy: eps.energy, log: eps.log.slice(0, 40) }));
