// The article's example: 2 km of DN900 steel, a = 1,000 m/s, 1.5 m/s, 8 bar at the valve; 2L/a = 4 s.
await ss.new_model({ name: 'Valve closure, 2 km DN900' });
await ss.add_node({ id: 'R1', kind: 'reservoir', x: 0, y: 0, elevation_m: 0, water_level_m: 85 });
await ss.add_node({ id: 'VU', kind: 'junction', x: 2000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 2010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'R2', kind: 'reservoir', x: 2030, y: 0, elevation_m: 0, water_level_m: 81.8 });
await ss.add_pipe({ id: 'MAIN', from: 'R1', to: 'VU', diameter_mm: 900, length_m: 2000, wavespeed_mps: 1000, roughness: 0.05, pressure_class_m: 163 });
await ss.add_pipe({ id: 'OUT', from: 'VD', to: 'R2', diameter_mm: 900, length_m: 20, wavespeed_mps: 1000, roughness: 0.05, pressure_class_m: 163 });
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 900 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 0.2, characteristic: 'butterfly' } });
await ss.set_run_settings({ duration_s: 250, min_pressure_m: 0, max_pressure_m: 163 });
const rows = [];
const go = async (label, op) => {
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, ...op }] });
  const r = await ss.run_analysis({});
  const n = (await ss.get_results({ what: 'nodes', ids: ['VU'] }))[0];
  const p = (await ss.get_results({ what: 'pipes', ids: ['MAIN'] }))[0];
  rows.push({ closure: label, velocity_mps: p.velocity_mps, steady_bar: +(n.steady_pressure_m * 0.0979).toFixed(2),
    max_bar: +(n.max_pressure_m * 0.0979).toFixed(2), line_min_m: r.lowest_pressure_m.value });
};
// A butterfly valve closed at a constant stroke rate: it hardly throttles until the last part of its travel.
for (const tc of [4, 20, 40, 80]) await go(`Butterfly, steady stroke, ${tc} s`, { duration_s: tc });
// Two-stage closure: 80 % of the stroke in 10 s, then the last 20 % over 70 s.
await go('Butterfly, two-stage, 10 s + 70 s', { curve: [[0, 1], [10, 0.2], [80, 0]] });
await go('Butterfly, two-stage, 5 s + 115 s', { curve: [[0, 1], [5, 0.2], [120, 0]] });
table(rows);
