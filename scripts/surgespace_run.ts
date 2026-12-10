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
  const t0 = Date.now();
  let error: string | null = null;
  try {
    const fn = new Function('ss', 'log', 'table', `return (async () => {\n${code}\n})();`);
    const v = await fn(ss, log, table);
    if (v !== undefined) log(v);
  } catch (e) { error = (e as Error).message; }
  const m = ctx.getNet();
  const res = { script: basename(f), model: { nodes: m.nodes.length, pipes: m.pipes.length, pumps: m.pumps.length, valves: m.valves.length }, error, seconds: +((Date.now() - t0) / 1000).toFixed(1), output: lines, tables: rows, calls };
  console.log(`== ${basename(f)} (${res.seconds} s)${error ? ' ERROR ' + error : ''}\n${lines.join('\n')}`);
  if (out) writeFileSync(`${out}/${basename(f).replace(/\.js$/, '')}.json`, JSON.stringify(res, null, 1));
}
