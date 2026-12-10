// The reference main as it arrives from a GIS import: five short station pipes, a washout spool, a road crossing...
await ss.new_model({ name: 'Reference main, as imported' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
const L = [6.5, 11, 18.4, 2.4, 27.7, 486, 1212.5, 834.6, 3.2, 1560.2, 41, 922.8, 1407.3, 5.6, 2015, 1175.9, 2269.9];
const steel = [0, 1, 2, 3, 4, 10];                        // station pipework and the road crossing: a = 1,150 m/s
let s = 0; const pts = [{ id: 'M0', chainage_m: 0, elevation_m: 0 }];
L.forEach((l, k) => { s += l; pts.push({ chainage_m: s, elevation_m: 0 }); });
pts[pts.length - 1].id = 'END';
const line = await ss.build_line({ points: pts, diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
await ss.set_properties({ type: 'pipe', ids: steel.map((k) => line.pipes[k]), values: { wavespeed_mps: 1150 } });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
const rows = [];
for (const T of [90, 150]) {
  await ss.set_run_settings({ duration_s: T, min_pressure_m: 3, max_pressure_m: 136 });
  const r = await ss.run_analysis({});
  const geo = r.checks.find((c) => /geometry|adjust/i.test(c.title)) ?? { detail: 'exact' };
  rows.push({ run_s: T, time_step_s: r.run.time_step_s, max_m: r.highest_pressure_m.value, max_at_s: r.highest_pressure_m.time_s,
    min_m: r.lowest_pressure_m.value, geometry: geo.detail });
}
table(rows);
