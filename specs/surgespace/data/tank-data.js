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
const one = async (label, hist) => {
  const c = await capture(label, { nodes: ['VU', 'ST', 'T1'], devices: true, every: 1, pipes: ['U2'], profile: 'RES' });
  const tk = c.tanks?.ST; rows.push({ case: label, max_m: c.summary.max.value, at: c.summary.max.pipe + '@' + c.summary.max.chainage_m, min_m: c.summary.min.value,
    lvl_max: tk ? tk.maxLevel : null, lvl_min: tk ? tk.minLevel : null, spilled: tk ? tk.spilled : null });
  if (!hist) c.drop = true;
};
await ss.run_analysis({}); const pp = (await ss.get_results({ what: 'pipes' })).find((q) => q.id === 'U2'); log('steady', JSON.stringify({ q_lps: pp.steady_flow_lps, v: pp.velocity_mps }));
await one('no tank', true);
await ss.add_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, bottom_m: 60, top_m: 115, connection_mm: 1000 } });
await one('plain 4 m', true);
for (const d of [3, 6, 8]) { await ss.set_device({ node: 'ST', device: 'standpipe', values: { diameter_m: d } }); await one(`plain ${d} m`, false); }
await ss.set_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4 } });
for (const c of [600, 400]) { await ss.set_device({ node: 'ST', device: 'standpipe', values: { connection_mm: c } }); await one(`throttled 4 m DN${c}`, c === 400); }
await ss.set_device({ node: 'ST', device: 'standpipe', values: { connection_mm: 1000, riser_diameter_m: 1.2, port_area_m2: 0.1, riser_top_m: 115 } });
await one('differential 4 m riser 1.2 ports 0.1', true);
for (const pa of [0.05, 0.2]) { await ss.set_device({ node: 'ST', device: 'standpipe', values: { port_area_m2: pa } }); await one(`differential ports ${pa}`, false); }
await ss.remove_device({ node: 'ST', device: 'standpipe' });
await ss.add_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, bottom_m: 60, top_m: 115, connection_mm: 1000 } });
raw((n) => { n.settings.engine = 'rigid'; });
await one('plain 4 m rigid', true);
raw((n) => { n.settings.engine = 'wave'; });
await ss.set_operations({ operations: [{ kind: 'valve_open', targets: [v.id], start_s: 1, duration_s: 10, final_opening: 1 }] });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { opening: 0.3 } });
await one('plain 4 m opening 30 to 100', true);
table(rows);
