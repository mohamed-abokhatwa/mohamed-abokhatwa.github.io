// SWRO train, permeate side (my own generic train): 116 L/s of permeate leaves the rack at 2 m and rises through 250 m
// of DN400 GRP (a = 450 m/s, class 100 m) to a product tank at 14 m with 4 m of water. When the HP pump trips the
// membranes stop producing within about 1 s (the feed pressure falls through the osmotic pressure); that is modelled as
// the permeate source closing linearly over 1 s.
await ss.new_model({ name: 'SWRO train, permeate line' });
await ss.add_node({ id: 'MEM', kind: 'reservoir', x: -30, y: 0, elevation_m: 2, water_level_m: 300 });
await ss.add_node({ id: 'PP', kind: 'junction', x: 0, y: 0, elevation_m: 2 });
await ss.add_node({ id: 'PO', kind: 'junction', x: 5, y: 0, elevation_m: 2 });
await ss.add_node({ id: 'PT', kind: 'reservoir', x: 255, y: 0, elevation_m: 14, water_level_m: 18 });
const src = await ss.add_link({ kind: 'lineValve', from: 'MEM', to: 'PP', diameter_mm: 300 });
await ss.set_properties({ type: 'valve', ids: [src.id], values: { k_open: 2060, characteristic: 'area' } });
const pc = await ss.add_link({ kind: 'lineValve', from: 'PP', to: 'PO', diameter_mm: 400 });
await ss.set_properties({ type: 'valve', ids: [pc.id], values: { k_open: 0.5 } });
await ss.add_pipe({ id: 'PERM', from: 'PO', to: 'PT', length_m: 250, diameter_mm: 400, wavespeed_mps: 450, roughness: 0.02, pressure_class_m: 100 });
await ss.set_run_settings({ duration_s: 30, min_pressure_m: -5, max_pressure_m: 100 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [src.id], start_s: 1, duration_s: 1 }] });
const rows = [];
const go = async (label) => { const k = await capture(label, { nodes: ['PP', 'PO'], every: 0.01, devices: true });
  rows.push({ case: label, pp_0: k.nodes.PP[0], pp_max: Math.max(...k.nodes.PP), pp_min: Math.min(...k.nodes.PP), pp_end: k.nodes.PP[k.nodes.PP.length - 1], po_max: Math.max(...k.nodes.PO),
    line_max: k.summary.max.value, line_min: k.summary.min.value, cavity: JSON.stringify(k.summary.cavity ?? null) }); };
await go('No protection');
await ss.set_properties({ type: 'valve', ids: [pc.id], values: { check_valve: true } });
await go('Permeate check valve');
await ss.add_device({ node: 'PP', device: 'airValve', values: { type: 'vacuumBreaker', inflow_mm: 50 } });
await go('Permeate check valve and vacuum breaker at the rack');
await ss.set_properties({ type: 'valve', ids: [pc.id], values: { check_valve: false } });
await go('Vacuum breaker at the rack, no check valve');
table(rows);
