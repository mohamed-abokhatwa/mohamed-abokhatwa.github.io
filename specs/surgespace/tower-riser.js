// Tower article: one transfer stage of the 1,006 m tower. Two duty pumps in the basement lift 30 L/s each from a
// tank (level 2 m) through 50 m of horizontal header and a 250 m vertical riser of DN200 steel (a = 1,300 m/s,
// PN40 = 408 m) into a transfer tank whose water level is 252 m. Power fails: both pumps run down on their inertia
// behind their check valves.
await ss.new_model({ name: 'Tower transfer riser' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 2 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -20, y: 0, elevation_m: 0 });
const pts = [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'B50', chainage_m: 50, elevation_m: 0 }];
for (const h of [50, 100, 150, 200, 225, 240]) pts.push({ id: 'R' + h, chainage_m: 50 + h, elevation_m: h });
pts.push({ id: 'TOP', chainage_m: 300, elevation_m: 250 });
await ss.build_line({ points: pts, diameter_mm: 200, wavespeed_mps: 1300, roughness: 0.05, pressure_class_m: 408, end_water_level_m: 252, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 2, duty_flow_lps: 30, duty_head_m: 256, shutoff_head_m: 300, efficiency_pct: 75 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 200 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 3, max_pressure_m: 408 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
const rows = [];
const run = async (label) => { const r = await ss.run_analysis({}); const n = Object.fromEntries((await ss.get_results({ what: 'nodes' })).map((q) => [q.id, q]));
  rows.push({ case: label, max_m: n.M0.max_pressure_m, min_m: n.M0.min_pressure_m, top_min: n.R225.min_pressure_m }); };
await run('Power failure, ideal check valves');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'velocity', check_valve_reverse_velocity_mps: 0.5 } });
await run('Power failure, check valves closing at 0.5 m/s reverse');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'ideal' } });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 1, gas_volume_m3: 0.5, connection_mm: 150, k_in: 2.5, k_out: 0.5 } });
await run('Power failure, 1 m³ vessel');
await ss.remove_device({ node: 'M0', device: 'vessel' });
await ss.set_operations({ operations: [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: 30 }] });
await run('Normal stop, VFD ramp over 30 s');
table(rows);
