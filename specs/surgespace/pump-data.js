// A 4 km main from the reference station: 700 L/s, HGL 85.0 m at the pump and 71.6 m at the end.
await ss.new_model({ name: '4 km main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.build_line({ points: [{ id: 'PS', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 4000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 71.6, x0: 0, y0: 0 });
// Leave the inertia out and SurgeSpace estimates it from the duty (Thorley): the first line of output.
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
log('Estimated inertia, kg·m²:', ps.inertia_kgm2_each);
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 3, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
const rows = [];
for (const quad of ['off', 'generic']) for (const I of [25, 44, 88]) {
  await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: I, four_quadrant: quad } });
  const r = await ss.run_analysis({});
  rows.push({ inertia_kgm2: I, four_quadrant: quad, min_m: r.lowest_pressure_m.value, at_km: +(r.lowest_pressure_m.chainage_m / 1000).toFixed(2),
    max_m: r.highest_pressure_m.value, reverse_flow: r.pumps[0].reverse_flow });
}
table(rows);
