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
const TRIP = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }];
const rows = [];
const one = async (label, hist) => {
  const c = await capture(label, { nodes: ['M0', 'R150', 'R225'], devices: true, every: hist ? 0.05 : 1, profile: 'M0' });
  const s = await ss.get_results({ what: 'summary' }); const sl = s.slams?.[0];
  const n = Object.fromEntries((await ss.get_results({ what: 'nodes' })).map((q) => [q.id, q]));
  rows.push({ case: label, max_m: c.summary.max.value, min_m: c.summary.min.value, pump_max: n.M0.max_pressure_m, pump_min: n.M0.min_pressure_m, r225_min: n.R225.min_pressure_m,
    cav_l: !c.summary.cavity || c.summary.cavity === 'none' ? 0 : (c.summary.cavity.litres ?? 0), slam_v: sl ? sl.velocity : 0, gas_max: s.vessels?.[0]?.gas_max_m3 ?? null });
  if (!hist) c.drop = true;
};
await ss.run_analysis({}); const pp = (await ss.get_results({ what: 'pipes' }))[0]; log('steady', JSON.stringify({ q_lps: pp.steady_flow_lps, v: pp.velocity_mps }));
raw((n) => { log('pumps', JSON.stringify(n.pumps.map((p) => ({ inertia: p.inertia, speed: p.speed })))); });
await one('trip ideal check', true);
for (const vr of [0.25, 0.5, 1.0]) { await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'velocity', check_valve_reverse_velocity_mps: vr } }); await one(`trip check closes at ${vr} m/s`, vr === 0.5); }
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'ideal' } });
for (const [V, g] of [[0.5, 0.25], [1, 0.5], [2, 1]]) {
  if (V === 0.5) await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: V, gas_volume_m3: g, connection_mm: 150, k_in: 2.5, k_out: 0.5 } });
  else await ss.set_device({ node: 'M0', device: 'vessel', values: { volume_m3: V, gas_volume_m3: g } });
  await one(`vessel ${V} m3 gas ${g}`, V === 1);
}
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'velocity', check_valve_reverse_velocity_mps: 0.5 } });
await one('vessel 2 m3 + check at 0.5', false);
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'ideal' } });
await ss.remove_device({ node: 'M0', device: 'vessel' });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: [ps.pumps[0]], start_s: 1 }] });
await one('one of two pumps trips', false);
for (const T of [10, 30]) { await ss.set_operations({ operations: [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: T }] }); await one(`VFD ramp stop ${T} s`, T === 10); }
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.05 }] });
await one('instant stop', true);
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 1, gas_volume_m3: 0.5, connection_mm: 150, k_in: 2.5, k_out: 0.5 } });
raw((n) => { const s = n.valves[0]; log('valve', JSON.stringify(s)); });
await one('instant stop vessel 1 m3', false);
table(rows);
