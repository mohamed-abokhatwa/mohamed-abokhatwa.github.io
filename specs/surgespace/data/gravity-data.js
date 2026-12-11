// Gravity main for the valve-closure article: reservoir at 80 m, 8 km of DN700 ductile iron falling from 75 m to 30 m,
// a line valve at the end into a tank at 50 m. Closure time and valve type sweep, and a two-stage stroke curve.
await ss.new_model({ name: 'Gravity main' });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 0, y: 0, elevation_m: 75, water_level_m: 80 });
const pts = [['J1', 2000, 60], ['J2', 4000, 45], ['J3', 6000, 38], ['VU', 8000, 30]];
for (const [id, x, z] of pts) await ss.add_node({ id, kind: 'junction', x, y: 0, elevation_m: z });
await ss.add_node({ id: 'VD', kind: 'junction', x: 8010, y: 0, elevation_m: 30 });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 8040, y: 0, elevation_m: 30, water_level_m: 50 });
let prev = 'RES'; let k = 1;
for (const [id] of pts) { await ss.add_pipe({ id: 'P' + k++, from: prev, to: id, diameter_mm: 700, length_m: 2000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 160 }); prev = id; }
await ss.add_pipe({ id: 'TAIL', from: 'VD', to: 'OUT', diameter_mm: 700, length_m: 20, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 160 });
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 700 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 300, min_pressure_m: 3, max_pressure_m: 160 });
const rows = [];
const one = async (label, law, op, hist) => {
  await ss.set_properties({ type: 'valve', ids: [v.id], values: { characteristic: law } });
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, ...op }] });
  if (hist) { const c = await capture(label, { nodes: ['VU', 'J2'], pipes: ['P4'], every: 0.5 }); rows.push({ case: label, max_m: c.summary.max.value, min_m: c.summary.min.value }); return; }
  const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value });
};
const r0 = await ss.run_analysis({}); const p = (await ss.get_results({ what: 'pipes' })).find((q) => q.id === 'P4');
log('steady', JSON.stringify({ q_lps: p.steady_flow_lps, v_mps: p.velocity_mps }));
for (const law of ['gate', 'butterfly', 'globe'])
  for (const T of [5, 10, 20, 40, 60, 120, 240]) await one(`${law} ${T}`, law, { duration_s: T, exponent: 1 }, (T === 60 || T === 120) && law !== 'globe');
await one('butterfly two-stage 120', 'butterfly', { curve: [[0, 1], [10, 0.3], [120, 0]] }, true);
await one('butterfly two-stage 60', 'butterfly', { curve: [[0, 1], [10, 0.3], [60, 0]] }, true);
await one('gate two-stage 120', 'gate', { curve: [[0, 1], [10, 0.3], [120, 0]] }, false);
for (const [law, bs] of [['butterfly', [0.5, 0.4, 0.3, 0.2]], ['gate', [0.3, 0.1, 0.05]], ['globe', [0.3, 0.1, 0.05]]])
  for (const b of bs) await one(`${law === 'butterfly' ? 'bfly' : law} break ${b}`, law, { curve: [[0, 1], [10, b], [120, 0]] }, false);
table(rows);
