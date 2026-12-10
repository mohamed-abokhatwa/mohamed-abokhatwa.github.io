// Runs abokhatwa.com article scripts exactly as SurgeSpace's Script console does (same commands, same ss proxy),
// headlessly, and writes what each script logs. usage: npx tsx .article-check/run.ts <script.js>... [--out dir]
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { basename } from 'node:path';
import { COMMANDS, execute, localContext } from '../src/app/commands';
import { solveSteady } from '../src/engine/steady';
import { runTransient } from '../src/engine/transient';
import { designChecks } from '../src/engine/analysis';
import { defaultSettings, type Network } from '../src/engine/types';

const args = process.argv.slice(2);
const oi = args.indexOf('--out');
const out = oi >= 0 ? args[oi + 1] : null;
const files = args.filter((a, i) => !(oi >= 0 && (i === oi || i === oi + 1)));
if (out) mkdirSync(out, { recursive: true });
const empty = (): Network => ({ name: 'Untitled', description: '', nodes: [], pipes: [], pumps: [], valves: [], event: { kind: 'none', targets: [], start: 1 }, settings: { ...defaultSettings(), duration: 60 } } as Network);

for (const f of files) {
  const code = readFileSync(f, 'utf8');
  const ctx = localContext(empty());
  // same frame count as the app's surge job (src/jobs.ts), so frame-based outputs such as pipe forces match the app
  (ctx as any).run = async () => { const n = ctx.getNet(); const steady = solveSteady(n); const c2 = n.pipes.length <= 200 ? 1500 : 600; const result = runTransient(n, { steady, frames: c2 }); (ctx as any).last = { result, checks: designChecks(n, result) }; return (ctx as any).last; };
  (ctx as any).getRun = () => (ctx as any).last;
  const lines: string[] = [];
  const rows: Record<string, unknown>[][] = [];
  const calls: { cmd: string; ok: boolean; out: unknown }[] = [];
  const ss = Object.fromEntries(COMMANDS.map((c) => [c.name, async (a: unknown = {}) => {
    const r = await execute(ctx, c.name, a);
    calls.push({ cmd: c.name, ok: r.ok, out: c.name === 'get_model' ? '(model)' : r.output });
    if (!r.ok) throw new Error(`${c.name}: ${(r.output as { error: string }).error}`);
    return r.output;
  }]));
  const log = (...a: unknown[]) => lines.push(a.map((x) => (typeof x === 'string' ? x : JSON.stringify(x))).join(' '));
  const table = (r: Record<string, unknown>[]) => { rows.push(r); if (r.length) { const k = Object.keys(r[0]); lines.push([k.join('\t'), ...r.map((x) => k.map((q) => String(x[q])).join('\t'))].join('\n')); } };
  // capture(label, { nodes, profile, every, devices }) : run the analysis and keep histories for article charts
  const captures: Record<string, unknown>[] = [];
  const r2 = (x: number) => Math.round(x * 100) / 100;
  const capture = async (label: string, o: { nodes?: string[]; profile?: string[] | string; every?: number; devices?: boolean; pipes?: string[] } = {}) => {
    await ss.run_analysis({});
    const R = (ctx as any).last.result; const net = ctx.getNet();
    const T = R.times as Float64Array; const every = o.every ?? T[T.length - 1] / 300;
    const idx: number[] = []; let next = -1e9;
    for (let k = 0; k < T.length; k++) if (T[k] >= next - 1e-9) { idx.push(k); next = T[k] + every; }
    const elev = (id: string) => net.nodes.find((n) => n.id === id)?.elev ?? 0;
    const c: Record<string, unknown> = { label, t: idx.map((k) => r2(T[k])) };
    const nodes: Record<string, number[]> = {};
    for (const id of o.nodes ?? []) { const h = R.nodeHead[id]; if (h) nodes[id] = idx.map((k) => r2(h[k] - elev(id))); }
    c.nodes = nodes;
    if (o.pipes) { const fl: Record<string, number[]> = {}; for (const id of o.pipes) { const f = R.frameFlows[id]; if (f) fl[id] = idx.map((k) => r2(f[k] * 1000)); } c.flows_lps = fl; }
    if (typeof o.profile === 'string') {        // walk the line from this node
      const seq: string[] = []; let at = o.profile; const used = new Set<string>();
      for (;;) { const p = net.pipes.find((q) => q.from === at && !used.has(q.id)); if (!p) break; seq.push(p.id); used.add(p.id); at = p.to; }
      o = { ...o, profile: seq };
    }
    if (o.profile) {
      let off = 0; const s: number[] = [], z: number[] = [], h0: number[] = [], hx: number[] = [], hn: number[] = [];
      for (const id of o.profile) { const e = R.envelopes.find((q: any) => q.id === id); if (!e) continue;
        for (let i = 0; i < e.s.length; i++) { if (i === 0 && s.length) continue; s.push(r2(off + e.s[i])); z.push(r2(e.z[i])); h0.push(r2(e.hSteady[i])); hx.push(r2(e.hMax[i])); hn.push(r2(e.hMin[i])); }
        off += net.pipes.find((p) => p.id === id)!.length; }
      c.profile = { s, z, h_steady: h0, h_max: hx, h_min: hn };
    }
    if (o.devices) {
      const pick = (obj: Record<string, any>, keys: string[]) => Object.fromEntries(Object.entries(obj ?? {}).map(([id, v]) => [id, Object.fromEntries(keys.filter((k) => v[k] !== undefined).map((k) => [k, ArrayBuffer.isView(v[k]) ? idx.map((j) => r2((v[k] as any)[j] * (k === 'flow' ? 1000 : 1))) : v[k]]))]));
      c.vessels = pick(R.vessels, ['gas', 'flow', 'minGas', 'maxGas', 'emptied']);
      c.tanks = pick(R.tanks, ['level', 'flow', 'minLevel', 'maxLevel', 'spilled', 'emptied']);
      c.savs = pick(R.savs, ['opening', 'flow', 'maxFlow']);
      c.reliefs = pick(R.reliefs, ['flow', 'maxFlow', 'volume']);
      c.pumps = pick(R.pumps, ['speed', 'flow', 'reverseFlow']);
      c.airValves = pick(R.airValves, ['air', 'maxAir']);
      c.valves = pick(R.valves, ['opening', 'flow']);
      c.checkValves = pick(R.checkValves, ['flow', 'opening', 'closures', 'maxReverseVelocity', 'reverseVelocityAtClosure']);
    }
    const sum = await ss.get_results({ what: 'summary' }) as any;
    c.summary = { max: sum.highest_pressure_m, min: sum.lowest_pressure_m, cavity: sum.vapour_cavity, slams: sum.slams, dt: R.dt };
    captures.push(c); return c;
  };
  // raw(fn): data scripts only - edit the network directly (fields the Script console cannot set, e.g. checkSpec)
  const raw = (f: (n: any) => any) => { const n = structuredClone(ctx.getNet()); const m = f(n) ?? n; (ctx as any).apply ? (ctx as any).apply(m, 'raw') : (ctx as any).net = m; };
  const t0 = Date.now();
  let error: string | null = null;
  try {
    const fn = new Function('ss', 'log', 'table', 'capture', 'raw', `return (async () => {\n${code}\n})();`);
    const v = await fn(ss, log, table, capture, raw);
    if (v !== undefined) log(v);
  } catch (e) { error = (e as Error).message; }
  const m = ctx.getNet();
  const res = { script: basename(f), model: { nodes: m.nodes.length, pipes: m.pipes.length, pumps: m.pumps.length, valves: m.valves.length }, error, seconds: +((Date.now() - t0) / 1000).toFixed(1), output: lines, tables: rows, calls, captures };
  console.log(`== ${basename(f)} (${res.seconds} s)${error ? ' ERROR ' + error : ''}\n${lines.join('\n')}`);
  if (out) writeFileSync(`${out}/${basename(f).replace(/\.js$/, '')}.json`, JSON.stringify(res, null, 1));
}
