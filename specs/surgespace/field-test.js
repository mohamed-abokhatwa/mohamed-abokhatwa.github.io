// The test main: 4 km of DN800, a = 1,000 m/s, one pump with 50 kg·m², a real trip. Loggers at the pump and at 2 km.
await ss.new_model({ name: 'Field test main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.build_line({ points: [{ id: 'PS', chainage_m: 0, elevation_m: 0 }, { id: 'MID', chainage_m: 2000, elevation_m: 0 }, { id: 'END', chainage_m: 4000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1000, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 71.6, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80, inertia_kgm2: 50 });
await ss.set_run_settings({ duration_s: 40, min_pressure_m: 3, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
// Calibration grid: the two inputs a test pins down, wave speed and inertia.
const rows = [];
for (const a of [950, 1000, 1050]) for (const I of [44, 50, 55]) {
  await ss.set_properties({ type: 'pipe', ids: ['P-1', 'P-2'], values: { wavespeed_mps: a } });
  await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: I } });
  const r = await ss.run_analysis({});
  const n = await ss.get_results({ what: 'nodes', ids: ['PS', 'MID'] });
  rows.push({ wave_speed: a, inertia: I, pump_min_m: n[0].min_pressure_m, mid_min_m: n[1].min_pressure_m, line_min_m: r.lowest_pressure_m.value,
    line_max_m: r.highest_pressure_m.value, four_L_over_a_s: +(16000 / a).toFixed(1) });
}
table(rows);
