// The article's force main: 3 km of PE100 SDR17 DN400 (353 mm bore), a = 270 m/s, 180 L/s to a manhole at 17.0 m.
await ss.new_model({ name: 'Wastewater force main' });
await ss.add_node({ id: 'WETWELL', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 2 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'CH300', chainage_m: 300, elevation_m: 6 },
    { id: 'HP1800', chainage_m: 1800, elevation_m: 12 }, { id: 'LP2400', chainage_m: 2400, elevation_m: 9 }, { id: 'MH', chainage_m: 3000, elevation_m: 16 }],
  diameter_mm: 353, wavespeed_mps: 270, roughness: 0.067, pressure_class_m: 102, material: 'PE100 SDR17', end_water_level_m: 17.0, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'WETWELL', discharge: 'PS', count: 1, duty_flow_lps: 180, duty_head_m: 36.98, efficiency_pct: 70, inertia_kgm2: 2.9 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 353 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 0, max_pressure_m: 102 });
const rows = [];
const off = { 'P-1': 0, 'P-2': 300, 'P-3': 1800, 'P-4': 2400 };      // where each pipe of the line starts, m
const run = async (label) => { const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value,
    at_km: +(((off[r.lowest_pressure_m.pipe] ?? 0) + r.lowest_pressure_m.chainage_m) / 1000).toFixed(2), cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres }); };
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
await run('Pump stops at once');
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
await run('Real rundown, 2.9 kg·m²');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: 29 } });
await run('Rundown with 29 kg·m²');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: 2.9 } });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 12, gas_volume_m3: 4.26, connection_mm: 200, k_out: 0.5, k_in: 0.5 } });
await run('Vessel 12 m³, 4.26 m³ of gas');
table(rows);
