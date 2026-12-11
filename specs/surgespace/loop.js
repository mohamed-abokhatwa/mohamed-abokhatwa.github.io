// Looped distribution network with a PRV into a low zone (my own layout). High zone: service reservoir at 125 m,
// 2.2 km DN300 ductile iron trunk to a PVC DN200 loop (ground 60-68 m). PRV (DN150, set 55 m) into a low zone:
// PVC DN150 loop on ground 20-25 m, a DN100 dead end to J (18 m). Class PN10 PVC = 100 m. A hydrant at H or J
// (20 L/s) closes; the PRV locked or acting; demands fixed or following pressure.
await ss.new_model({ name: 'Hillside town, PRV into the low zone' });
const N = (id, x, y, z) => ss.add_node({ id, kind: 'junction', x, y, elevation_m: z });
await ss.add_node({ id: 'R1', kind: 'reservoir', x: 0, y: 0, elevation_m: 120, water_level_m: 125 });
await N('A', 2200, 0, 65); await N('B', 3040, 0, 68); await N('C', 3040, -840, 62); await N('D', 2200, -840, 60);
await N('E', 2200, -850, 30); await N('F', 2200, -1270, 25); await N('G', 2830, -1270, 22); await N('H', 2830, -1900, 20); await N('I', 2200, -1900, 24);
await N('J', 3250, -1900, 18);
const P = (id, from, to, L, d, a, cls) => ss.add_pipe({ id, from, to, length_m: L, diameter_mm: d, wavespeed_mps: a, roughness: a > 500 ? 0.1 : 0.01, pressure_class_m: cls });
await P('TRUNK', 'R1', 'A', 2200, 300, 1100, 160);
await P('AB', 'A', 'B', 840, 200, 420, 100); await P('BC', 'B', 'C', 840, 200, 420, 100); await P('CD', 'C', 'D', 840, 200, 420, 100); await P('DA', 'D', 'A', 840, 200, 420, 100);
await P('EF', 'E', 'F', 420, 200, 420, 100);
await P('FG', 'F', 'G', 630, 150, 420, 100); await P('GH', 'G', 'H', 630, 150, 420, 100); await P('HI', 'H', 'I', 630, 150, 420, 100); await P('IF', 'I', 'F', 630, 150, 420, 100);
await P('HJ', 'H', 'J', 420, 100, 420, 100);
for (const [id, q] of [['A', 6], ['B', 8], ['C', 8], ['D', 6], ['F', 4], ['G', 5], ['H', 5], ['I', 4], ['J', 3]]) await ss.set_properties({ type: 'node', ids: [id], values: { demand_lps: q } });
const prv = await ss.add_link({ kind: 'prv', from: 'D', to: 'E', diameter_mm: 150 });
await ss.set_properties({ type: 'valve', ids: [prv.id], values: { set_point: 55 } });
// hydrants: a valve to the atmosphere (a reservoir at ground level), 20 L/s when open
const hyd = {};
for (const [at, z, x, y] of [['H', 20, 2900, -1950], ['J', 18, 3300, -1950], ['B', 68, 3100, 50]]) {
  await ss.add_node({ id: 'HY' + at, kind: 'reservoir', x, y, elevation_m: z, water_level_m: z });
  const v = await ss.add_link({ kind: 'lineValve', from: at, to: 'HY' + at, diameter_mm: 100 }); hyd[at] = v.id;
  await ss.set_properties({ type: 'valve', ids: [v.id], values: { characteristic: 'area', k_open: 1 } });
}
// A new PRV keeps controlling during the transient (3 s response). One hydrant open at a time, closing linearly.
const open = async (at) => { for (const [k, v] of Object.entries(hyd)) await ss.set_properties({ type: 'valve', ids: [v], values: { opening: k === at ? 1 : 0, k_open: 150 } }); };
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 0, max_pressure_m: 100 });
const rows = [];
const go = async (label, at, T) => { await open(at);
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [hyd[at]], start_s: 1, duration_s: T }] });
  await ss.run_analysis({}); const n = Object.fromEntries((await ss.get_results({ what: 'nodes' })).map((q) => [q.id, q]));
  rows.push({ case: label, low_max: Math.max(...'EFGHIJ'.split('').map((i) => n[i].max_pressure_m)), high_max: Math.max(...'ABCD'.split('').map((i) => n[i].max_pressure_m)) }); };
await go('Hydrant at H on the low-zone loop closes in 2 s', 'H', 2);
await go('Hydrant at the dead end J closes in 2 s', 'J', 2);
await go('Hydrant at J closes in 10 s', 'J', 10);
await go('Hydrant at B in the high zone closes in 2 s', 'B', 2);
table(rows);
