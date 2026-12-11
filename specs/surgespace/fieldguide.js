// Field guide, Ten Costly Mistakes: the one pipeline (12 km DN800 ductile iron, 700 L/s, high points at 3 km and 8 km,
// an end valve before the delivery reservoir) through the transient mistakes. One pump with its check valve.
await ss.new_model({ name: 'Field guide main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'HP1', chainage_m: 3000, elevation_m: 30 }, { id: 'LP1', chainage_m: 5500, elevation_m: 12 },
    { id: 'HP2', chainage_m: 8000, elevation_m: 38 }, { id: 'VE', chainage_m: 12000, elevation_m: 25 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 12100, y: 0, elevation_m: 25, water_level_m: 44.8 });
const ev = await ss.add_link({ kind: 'lineValve', from: 'VE', to: 'RES', diameter_mm: 800 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id, ev.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 300, min_pressure_m: 3, max_pressure_m: 136 });
const TRIP = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }];
// Chainage of each pipe's start, walking out from the first node of the line (M0).
const chain = async () => { const m = await ss.get_model(); const d = { M0: 0 }; let more = true;
  while (more) { more = false; for (const p of m.pipes) if (d[p.from] !== undefined && d[p.to] === undefined) { d[p.to] = d[p.from] + p.length_m; more = true; } }
  return Object.fromEntries(m.pipes.map((p) => [p.id, d[p.from] ?? 0])); };
const run = async (label) => {
  const r = await ss.run_analysis({}); const off = await chain();
  return { case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value,
    at_km: +(((off[r.lowest_pressure_m.pipe] ?? 0) + r.lowest_pressure_m.chainage_m) / 1000).toFixed(2), cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres };
};
const rows = [];

const go = async (label, ops, dur = 300) => { await ss.set_operations({ operations: ops }); await ss.set_run_settings({ duration_s: dur }); rows.push(await run(label)); };
await go('Pump trip, unprotected', TRIP);
for (const n of ['HP1', 'HP2']) await ss.add_device({ node: n, device: 'airValve', values: { type: 'double', inflow_mm: 200, outflow_mm: 200 } });
await go('Air valves at both summits, DN200 in, DN200 out', TRIP);
for (const n of ['HP1', 'HP2']) await ss.set_device({ node: n, device: 'airValve', values: { outflow_mm: 50 } });
await go('Air valves at both summits, DN200 in, DN50 out', TRIP);
for (const n of ['HP1', 'HP2']) await ss.remove_device({ node: n, device: 'airValve' });
// Bladder vessel of 100 m3. The gas volumes are the ones each pre-charge gives at the running pressure
// (in the app, enter the pre-charge itself in the vessel editor).
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 100, gas_volume_m3: 49.62, connection_mm: 400, k_out: 0.5, k_in: 2.5, bladder: true } });
for (const [pre, gas] of [[20, 33.67], [35, 49.62], [50, 65.15], [80, 95.09]]) {
  await ss.set_device({ node: 'M0', device: 'vessel', values: { gas_volume_m3: gas } });
  await go(`Vessel 100 m3, pre-charge ${pre} m (gas ${gas} m3)`, TRIP);
}
await ss.remove_device({ node: 'M0', device: 'vessel' });
// Closing the end valve with the pump running: butterfly valve, 240 s stroke, then in two stages
await ss.set_properties({ type: 'valve', ids: [ev.id], values: { characteristic: 'butterfly' } });
await go('End valve, butterfly, 240 s', [{ kind: 'valve_close', targets: [ev.id], start_s: 1, duration_s: 240 }], 500);
await go('End valve, butterfly, 30 s to 15 %, then 210 s', [{ kind: 'valve_close', targets: [ev.id], start_s: 1, duration_s: 240, curve: [[0, 1], [30, 0.15], [240, 0]] }], 500);
// Controlled stops on the drive
for (const T of [30, 120]) await go(`Drive stop, ${T} s ramp`, [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: T }]);
table(rows);
