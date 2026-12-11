// PE article: 2 km of PE100 OD 500 SDR17 (bore 441.2 mm, wall 29.4 mm, PN10 = 100 m) from a reservoir at 60 m to a
// throttling valve that discharges into a tank at 50 m. The valve closes in 1 s (2L/a is about 13 s).
await ss.new_model({ name: 'PE gravity main' });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 0, y: 0, elevation_m: 0, water_level_m: 60 });
await ss.add_node({ id: 'MID', kind: 'junction', x: 1000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'VU', kind: 'junction', x: 2000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 2005, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 2010, y: 0, elevation_m: 0, water_level_m: 50 });
const P = (id, f, t, L) => ss.add_pipe({ id, from: f, to: t, diameter_mm: 441.2, length_m: L, wavespeed_mps: 300, roughness: 0.007, pressure_class_m: 100 });
await P('P1', 'RES', 'MID', 1000); await P('P2', 'MID', 'VU', 1000); await P('T', 'VD', 'OUT', 5);
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 441.2 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 50, characteristic: 'area' } });
await ss.set_properties({ type: 'pipe', ids: ['P1', 'P2'], values: { wall_mm: 29.4 } });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 0, max_pressure_m: 100 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, duration_s: 1, exponent: 1 }] });
const rows = [];
const run = async (label, a, ve, uf) => {
  await ss.set_properties({ type: 'pipe', ids: ['P1', 'P2'], values: { wavespeed_mps: a, viscoelastic: ve } });
  await ss.set_run_settings({ unsteady_friction: uf });
  const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value }); };
await run('Elastic, a = 300 m/s', 300, '', false);
await run('Elastic, a = 228 m/s (long-term modulus)', 228, '', false);
await run('Elastic, a = 300 m/s, unsteady friction', 300, '', true);
await run('Viscoelastic, a = 300 m/s', 300, '0.05/0.05, 0.1/0.5, 0.15/5', false);
await run('Viscoelastic, creep doubled', 300, '0.1/0.05, 0.2/0.5, 0.3/5', false);
table(rows);
