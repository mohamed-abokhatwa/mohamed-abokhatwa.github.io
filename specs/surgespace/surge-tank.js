// Surge tank article: a reservoir at 100 m feeds 4 km of DN1000 to a surge tank site (ground 60 m), then 500 m of
// DN1000 down to a throttling valve (ground 20 m) that burns most of the head, like a turbine, into a tank at 30 m.
// The valve closes in 10 s; flow falls about in step with its opening.
await ss.new_model({ name: 'Surge tank main' });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 0, y: 0, elevation_m: 95, water_level_m: 100 });
await ss.add_node({ id: 'T1', kind: 'junction', x: 2000, y: 0, elevation_m: 75 });
await ss.add_node({ id: 'ST', kind: 'junction', x: 4000, y: 0, elevation_m: 60 });
await ss.add_node({ id: 'VU', kind: 'junction', x: 4500, y: 0, elevation_m: 20 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 4510, y: 0, elevation_m: 20 });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 4530, y: 0, elevation_m: 20, water_level_m: 30 });
const P = (id, f, t, L) => ss.add_pipe({ id, from: f, to: t, diameter_mm: 1000, length_m: L, wavespeed_mps: 1000, roughness: 0.5, pressure_class_m: 160 });
await P('U1', 'RES', 'T1', 2000); await P('U2', 'T1', 'ST', 2000); await P('PEN', 'ST', 'VU', 500); await P('TAIL', 'VD', 'OUT', 20);
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 1000 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 280, characteristic: 'area' } });
await ss.set_run_settings({ duration_s: 1200, min_pressure_m: 3, max_pressure_m: 160 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, duration_s: 10, exponent: 1 }] });
const rows = [];
const run = async (label) => { const r = await ss.run_analysis({});
  const ck = r.checks.find((c) => c.title.startsWith('Standpipe')); const lv = ck ? ck.detail.match(/([\d.]+)\D+([\d.]+) m/) : null;
  const n = (await ss.get_results({ what: 'nodes', ids: ['VU'] }))[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, level_m: lv ? +lv[2] : '' }); };
await run('No surge tank');
await ss.add_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, bottom_m: 60, top_m: 115, connection_mm: 1000 } });
await run('Plain tank, 4 m diameter');
await ss.set_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 6 } });
await run('Plain tank, 6 m diameter');
await ss.set_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, riser_diameter_m: 1.2, port_area_m2: 0.1, riser_top_m: 115 } });
await run('Differential tank, 4 m, riser 1.2 m');
await ss.remove_device({ node: 'ST', device: 'standpipe' });
await ss.add_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, bottom_m: 60, top_m: 115, connection_mm: 1000 } });
await ss.set_run_settings({ engine: 'rigid' });
await run('Plain tank, 4 m, rigid-column engine');
table(rows);
