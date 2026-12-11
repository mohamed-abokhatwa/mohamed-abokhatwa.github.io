// Least-cost protection article: the reference main (12 km DN800 DI, 700 L/s, one pump, class 136 m) laid over a
// hilly profile with high points at 3 km and 8 km. The station stops at once (the series' design case).
await ss.new_model({ name: 'Hilly reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'HP1', chainage_m: 3000, elevation_m: 30 }, { id: 'LP1', chainage_m: 5500, elevation_m: 12 },
    { id: 'HP2', chainage_m: 8000, elevation_m: 38 }, { id: 'END', chainage_m: 12000, elevation_m: 25 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: -5, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
const rows = [];
const run = async (label) => { const r = await ss.run_analysis({}); const v = (await ss.get_results({ what: 'summary' })).vessels?.[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, gas_m3: v ? v.gas_max_m3 : '' }); };
await run('No protection');
log(await ss.optimise_protection({ candidates: [{ node: 'M0', kind: 'vessel', options: [0, 10, 20, 30, 40, 60, 80] }, { node: 'HP1', kind: 'airValve', options: [0, 0.05, 0.1, 0.15, 0.2] }, { node: 'HP2', kind: 'airValve', options: [0, 0.05, 0.1, 0.15, 0.2] }] }));
await run('Genetic algorithm: 80 m³ vessel, 40 m³ gas, DN50 air valve at HP1');
await ss.remove_device({ node: 'HP1', device: 'airValve' });
await run('The same vessel without the air valve');
await ss.remove_device({ node: 'M0', device: 'vessel' });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 50, gas_volume_m3: 20, connection_mm: 400, k_in: 10, k_out: 2 } });
await run('Engineer: 50 m³ vessel, 20 m³ gas');
await ss.set_device({ node: 'M0', device: 'vessel', values: { gas_volume_m3: 25 } });
await run('50 m³ vessel, 25 m³ gas (half full, as the algorithm charges it)');
table(rows);
