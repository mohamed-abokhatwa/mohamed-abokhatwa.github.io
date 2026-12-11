// Reference main of the abokhatwa.com surge series: 12 km of DN800 ductile iron, 700 L/s, one pump.
await ss.new_model({ name: 'Reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1,
  duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });   // station outlet valve
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 3, max_pressure_m: 136 });
// Two load cases. INSTANT: the station stops at once and nothing passes it (the series' design case).
// TRIP: a real power failure; the pump runs down on its inertia and the flooded sump can feed the line through it.
const INSTANT = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }];
const TRIP = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }];
await ss.set_operations({ operations: INSTANT });

const mid = await ss.insert_on_pipe({ pipe: 'P-1', kind: 'junction', fraction: 0.5 });
await ss.set_operations({ operations: TRIP });
const rows = [];
for (const g of [3.5, 4.5, 3.0, 2.5, 1.75]) {
  await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: g, connection_mm: 400, k_out: 2, k_in: 10 } });
  const k = await capture(`Vessel air ${g} m³`, { nodes: ['M0', mid.id, 'END'], every: g === 3.5 ? 0.02 : 0.25, devices: true });
  rows.push({ case: k.label, max_m: k.summary.max.value, min_m: k.summary.min.value, at: k.summary.min.pipe + '@' + k.summary.min.chainage_m,
    m0_max: Math.max(...k.nodes.M0), m0_min: Math.min(...k.nodes.M0), mid_max: Math.max(...k.nodes[mid.id]), mid_min: Math.min(...k.nodes[mid.id]),
    gas_max: k.vessels.M0.maxGas, level0: k.vessels.M0.level ? k.vessels.M0.level[0] : null, cav: k.summary.cavity });
  await ss.remove_device({ node: 'M0', device: 'vessel' });
}
await ss.set_operations({ operations: INSTANT });
for (const g of [3.5, 2.5, 1.75]) {
  await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: g, connection_mm: 400, k_out: 2, k_in: 10 } });
  const r = await ss.run_analysis({});
  rows.push({ case: `Station stops at once, vessel air ${g} m³`, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value });
  await ss.remove_device({ node: 'M0', device: 'vessel' });
}
// unprotected stop, 60 s, for the sampling comparison (fine frames)
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 3, max_pressure_m: 136 });
const u = await capture('Unprotected, station stops at once', { nodes: ['M0', mid.id, 'END'], every: 0.04 });
rows.push({ case: u.label, max_m: u.summary.max.value, min_m: u.summary.min.value, at: u.summary.max.pipe + '@' + u.summary.max.chainage_m, m0_max: Math.max(...u.nodes.M0), mid_max: Math.max(...u.nodes[mid.id]), dt: u.summary.dt });
log('MID', mid.id);
table(rows);
