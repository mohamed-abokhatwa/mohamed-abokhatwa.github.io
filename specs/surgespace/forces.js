// Unbalanced axial force on short legs at each end of the reference main.
const legsAt = (L, at) => at.map((s) => ({ chainage_m: s, elevation_m: 0 }));
await ss.new_model({ name: 'Forces' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
const pts = legsAt(12000, [0, 50, 100, 200, 11800, 11900, 11950, 12000]);
pts[0].id = 'M0'; pts[pts.length - 1].id = 'VU';
const line = await ss.build_line({ points: pts, diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 12010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'END', kind: 'reservoir', x: 12060, y: 0, elevation_m: 0, water_level_m: 43.8 });
const end = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [end.id], values: { k_open: 10.1 } });          // 1.0 m loss at 1.39 m/s
await ss.add_pipe({ id: 'OUT', from: 'VD', to: 'END', diameter_mm: 800, length_m: 20, wavespeed_mps: 1050, roughness: 2.7 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 3, max_pressure_m: 136 });
const legs = { [line.pipes[0]]: '50 m leg at the pump', [line.pipes[line.pipes.length - 1]]: '50 m leg at the valve' };
// SurgeSpace takes forces from the saved animation frames, so keep each run just long enough for the front to cross the
// leg: the frames are then milliseconds apart and catch a pulse that lasts 48 ms.
const rows = [];
const forces = async (label, leg) => {
  await ss.run_analysis({});
  const f = (await ss.get_results({ what: 'forces', ids: [leg] }))[0];
  rows.push({ case: label, leg: legs[leg], max_force_kn: f.max_force_kn, at_s: f.at_s, surge_part_kn: f.surge_part_kn });
};
const atValve = line.pipes[line.pipes.length - 1], atPump = line.pipes[0];
await ss.set_run_settings({ duration_s: 2 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [end.id], start_s: 1, duration_s: 0.05 }] });
await forces('Far-end valve shut in 0.05 s', atValve);
await ss.set_run_settings({ duration_s: 7 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [end.id], start_s: 1, duration_s: 5 }] });
await forces('Far-end valve shut in 5 s', atValve);
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
await ss.set_run_settings({ duration_s: 4 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
await forces('Station stop with the vessel', atPump);
table(rows);
