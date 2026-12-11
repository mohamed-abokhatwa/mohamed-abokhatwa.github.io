// The article's gravity main: reservoir at 80 m, 8 km of DN700 ductile iron falling from 75 m to 30 m (a = 1,100 m/s),
// a DN700 butterfly valve at the end into a tank at 50 m. About 740 L/s; 2L/a = 14.5 s; class 160 m.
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
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 0.2, characteristic: 'butterfly' } });
await ss.set_run_settings({ duration_s: 300, min_pressure_m: 3, max_pressure_m: 160 });
const rows = [];
const close = async (label, op) => {
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, ...op }] });
  const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres });
};

for (const T of [60, 120, 240]) await close(`Butterfly, linear stroke in ${T} s`, { duration_s: T, exponent: 1 });
// Two stages: 70 % of the stroke in 10 s, where the flow hardly changes, then the last 30 % slowly.
await close('Two stages, 10 s + 50 s', { curve: [[0, 1], [10, 0.3], [60, 0]] });
await close('Two stages, 10 s + 110 s', { curve: [[0, 1], [10, 0.3], [120, 0]] });
table(rows);
