// A PRV feeding a low-pressure zone: reservoir 150 m, 5 km DN600 main, PRV set at 50 m, 2 km DN500 zone (class 100 m),
// zone valve into a 43 m reservoir. The zone valve closes and the PRV keeps controlling (SurgeSpace's default: 3 s response).
await ss.new_model({ name: 'PRV zone' });
await ss.add_node({ id: 'R1', kind: 'reservoir', x: 0, y: 0, elevation_m: 0, water_level_m: 150 });
await ss.add_node({ id: 'U', kind: 'junction', x: 5000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'D', kind: 'junction', x: 5010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'Z', kind: 'junction', x: 7010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'Z2', kind: 'junction', x: 7020, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'R2', kind: 'reservoir', x: 7040, y: 0, elevation_m: 0, water_level_m: 43 });
await ss.add_pipe({ id: 'MAIN', from: 'R1', to: 'U', diameter_mm: 600, length_m: 5000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 250 });
await ss.add_pipe({ id: 'ZONE', from: 'D', to: 'Z', diameter_mm: 500, length_m: 2000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 100 });
await ss.add_pipe({ id: 'TAIL', from: 'Z2', to: 'R2', diameter_mm: 500, length_m: 20, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 100 });
const prv = await ss.add_link({ kind: 'prv', from: 'U', to: 'D', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [prv.id], values: { set_point: 50 } });
const zv = await ss.add_link({ kind: 'lineValve', from: 'Z', to: 'Z2', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [zv.id], values: { k_open: 0.2, characteristic: 'area' } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 0, max_pressure_m: 100 });
const rows = [];
const go = async (label, closure_s) => {
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [zv.id], start_s: 1, duration_s: closure_s }] });
  await ss.run_analysis({});
  const n = await ss.get_results({ what: 'nodes', ids: ['U', 'D', 'Z'] });
  const h = Object.fromEntries(n.map((x) => [x.id, x.max_pressure_m]));
  rows.push({ case: label, main_max_m: h.U, zone_max_m: Math.max(h.D, h.Z) });
};
await go('Zone valve closes in 5 s', 5);
await go('Zone valve closes in 60 s', 60);
// A relief valve where the flow stops, set above the PRV set point and below the zone class
for (const dn of [100, 150]) {
  await ss.add_device({ node: 'Z', device: 'relief', values: { set_head_m: 70, diameter_mm: dn } });
  await go(`60 s, relief valve DN${dn} at the zone valve, 70 m`, 60);
  await ss.remove_device({ node: 'Z', device: 'relief' });
}
table(rows);
