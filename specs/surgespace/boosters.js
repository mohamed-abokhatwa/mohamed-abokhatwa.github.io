// Station 1 pumps 8 km into the suction of an in-line booster, which lifts the flow 10 km to a reservoir.
await ss.new_model({ name: 'Booster in series' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.build_line({ points: [{ id: 'A0', chainage_m: 0, elevation_m: 0 }, { id: 'S', chainage_m: 8000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss.build_line({ points: [{ id: 'B0', chainage_m: 0, elevation_m: 0 }, { id: 'R', chainage_m: 10000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 45.0, x0: 8100, y0: 0 });
const st1 = await ss.add_pump_station({ suction: 'SUMP', discharge: 'A0', count: 1, duty_flow_lps: 700, duty_head_m: 55, shutoff_head_m: 70, efficiency_pct: 80 });
const st2 = await ss.add_pump_station({ suction: 'S', discharge: 'B0', count: 1, duty_flow_lps: 700, duty_head_m: 45.3, shutoff_head_m: 60, efficiency_pct: 80 });
log('Inertia estimates, kg·m²:', st1.inertia_kgm2_each, st2.inertia_kgm2_each);
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 3, max_pressure_m: 136 });
const rows = [];
const go = async (label, targets) => {
  await ss.set_operations({ operations: [{ kind: 'pump_trip', targets, start_s: 1 }] });
  await ss.run_analysis({});
  const p = await ss.get_results({ what: 'pipes', ids: ['P-1', 'P-2'] });
  const s = (await ss.get_results({ what: 'nodes', ids: ['S'] }))[0];
  rows.push({ case: label, main1_min_m: p[0].min_pressure_m, main1_max_m: p[0].max_pressure_m, suction_min_m: s.min_pressure_m,
    suction_max_m: s.max_pressure_m, main2_min_m: p[1].min_pressure_m });
};
await go('Booster trips, station 1 runs on', st2.pumps);
await go('Station 1 trips, booster runs on', st1.pumps);
await go('Power failure at both', [...st1.pumps, ...st2.pumps]);
table(rows);
