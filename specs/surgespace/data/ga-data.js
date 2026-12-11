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
const one = async (label) => {
  const c = await capture(label, { nodes: ['M0', 'HP1', 'HP2'], devices: true, every: 2, profile: 'M0' });
  const s = await ss.get_results({ what: 'summary' }); const v = s.vessels?.[0];
  rows.push({ case: label, max_m: c.summary.max.value, min_m: c.summary.min.value, min_at: c.summary.min.pipe + '@' + c.summary.min.chainage_m,
    cavity_l: c.summary.cavity === 'none' || !c.summary.cavity ? 0 : (c.summary.cavity.litres ?? 0), gas_max: v ? v.gas_max_m3 : null, emptied: v ? v.emptied : null });
};
await one('none');
const opt = await ss.optimise_protection({ candidates: [{ node: 'M0', kind: 'vessel', options: [0, 10, 20, 30, 40, 60, 80] }, { node: 'HP1', kind: 'airValve', options: [0, 0.05, 0.1, 0.15, 0.2] }, { node: 'HP2', kind: 'airValve', options: [0, 0.05, 0.1, 0.15, 0.2] }] });
log('ga', JSON.stringify(opt));
await one('ga design');
await ss.remove_device({ node: 'HP1', device: 'airValve' });
await one('ga vessel alone');
await ss.remove_device({ node: 'M0', device: 'vessel' });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 50, gas_volume_m3: 20, connection_mm: 400, k_in: 10, k_out: 2 } });
await one('engineer 50/20');
for (const [V, g] of [[40, 16], [60, 20], [40, 12], [30, 10]]) { await ss.set_device({ node: 'M0', device: 'vessel', values: { volume_m3: V, gas_volume_m3: g } }); await one(`engineer ${V}/${g}`); }
await ss.set_device({ node: 'M0', device: 'vessel', values: { volume_m3: 50, gas_volume_m3: 20, k_in: 2.5, k_out: 0.5, connection_mm: 450 } });
await one('50/20 symmetric connection');
await ss.set_device({ node: 'M0', device: 'vessel', values: { volume_m3: 50, gas_volume_m3: 25, k_in: 10, k_out: 2, connection_mm: 400 } });
await one('engineer 50/25');
await ss.set_device({ node: 'M0', device: 'vessel', values: { volume_m3: 40, gas_volume_m3: 16 } });
await ss.add_device({ node: 'HP1', device: 'airValve', values: {} }); await ss.add_device({ node: 'HP2', device: 'airValve', values: {} });
await one('engineer 40/16 with air valves');
table(rows);
