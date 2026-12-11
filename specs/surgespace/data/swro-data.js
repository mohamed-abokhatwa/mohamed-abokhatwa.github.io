// SWRO train, feed side (my own generic train, 10,000 m3/d of permeate): cartridge filter outlet at 3 bar, one HP pump
// carrying the full feed (260 L/s, 620 m duty), 80 m of DN350 super duplex (a = 1,300 m/s, class 850 m) to the membrane
// rack. The rack is represented by two outlets: the concentrate control valve to the brine outfall chamber (144 L/s)
// and the membranes' permeate flow as a one-way orifice to a head equal to the osmotic offset (116 L/s; it stops when
// the feed pressure falls below the osmotic pressure). A simplification: membranes pass flow in proportion to the net
// driving pressure, an orifice in proportion to its square root.
await ss.new_model({ name: 'SWRO train, HP pump' });
await ss.add_node({ id: 'CF', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 30 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -20, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'HP0', kind: 'junction', x: 0, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'MR', kind: 'junction', x: 80, y: 0, elevation_m: 2 });
await ss.add_pipe({ id: 'HPL', from: 'HP0', to: 'MR', length_m: 80, diameter_mm: 350, wavespeed_mps: 1300, roughness: 0.05, pressure_class_m: 850 });
await ss.set_run_settings({ liquid: 'Sea water 20 °C' });
const ps = await ss.add_pump_station({ suction: 'CF', discharge: 'PS', count: 1, duty_flow_lps: 260, duty_head_m: 620, shutoff_head_m: 700, efficiency_pct: 85 });
const iso = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'HP0', diameter_mm: 350 });
await ss.set_properties({ type: 'valve', ids: [iso.id], values: { k_open: 0.2 } });
await ss.add_node({ id: 'BR', kind: 'reservoir', x: 140, y: -40, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'OSM', kind: 'reservoir', x: 140, y: 40, elevation_m: 0, water_level_m: 400 });
const cv = await ss.add_link({ kind: 'lineValve', from: 'MR', to: 'BR', diameter_mm: 200 });
const mem = await ss.add_link({ kind: 'lineValve', from: 'MR', to: 'OSM', diameter_mm: 300 });
await ss.set_properties({ type: 'valve', ids: [cv.id], values: { k_open: 599 } });
await ss.set_properties({ type: 'valve', ids: [mem.id], values: { k_open: 1799, check_valve: true } });
const rows = [];
const rate = (t, p, w) => { let up = 0, dn = 0; for (let i = 0, j = 0; i < t.length; i++) { while (t[i] - t[j] > w) j++; if (t[i] - t[j] >= w * 0.999) { const r = (p[i] - p[j]) / (t[i] - t[j]) * 0.0981; up = Math.max(up, r); dn = Math.min(dn, r); } } return [up, dn]; };
const go = async (label, ops, T, every = 0.02) => {
  await ss.set_run_settings({ duration_s: T, min_pressure_m: 0, max_pressure_m: 850 });
  await ss.set_operations({ operations: ops });
  const k = await capture(label, { nodes: ['MR', 'HP0'], every, devices: true });
  const t = k.t, p = k.nodes.MR; const [up, dn] = rate(t, p, 1.0);
  const below = t.find((x, i) => x > 1 && p[i] < 398 - 2);
  rows.push({ case: label, mr_0: p[0], mr_max: Math.max(...p), mr_min: Math.min(...p), hp_max: Math.max(...k.nodes.HP0), hp_min: Math.min(...k.nodes.HP0), line_max: k.summary.max.value, line_min: k.summary.min.value,
    rise_bar_s: up, fall_bar_s: dn, t_perm_stops: below ? below - 1 : null, slams: k.summary.slams ?? null }); };
await go('Power failure, HP pump trips', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }], 15);
await go('Normal stop, VFD ramp 30 s', [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: 30 }], 45);
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'velocity', check_valve_reverse_velocity_mps: 0.5 } });
await go('Power failure, check valve closes at 0.5 m/s reverse', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }], 15);
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'ideal' } });
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { running: false } });
for (const T of [5, 30, 60, 120, 180]) await go(`Start, VFD ramp ${T} s`, [{ kind: 'pump_start', targets: ps.pumps, start_s: 1, duration_s: T }], T + 30, T > 60 ? 0.1 : 0.02);
table(rows);
