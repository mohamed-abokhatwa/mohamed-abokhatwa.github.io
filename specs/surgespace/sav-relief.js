// High-lift main for the SAV against relief article: 3 km of level DN500 ductile iron into a reservoir 125 m above
// the pumps (the short climb at the far end is left out, so the line stays out of vapour and only the upsurge is compared). The station stops at once (pump and outlet valve). Relief valves and SAVs at the pump end.
await ss.new_model({ name: 'High-lift main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'K', chainage_m: 1500, elevation_m: 0 }, { id: 'END', chainage_m: 3000, elevation_m: 0 }],
  diameter_mm: 500, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 200, end_water_level_m: 125, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 200, duty_head_m: 125, shutoff_head_m: 150, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 3, max_pressure_m: 200 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
const rows = [];
const run = async (label) => { const r = await ss.run_analysis({}); const n = (await ss.get_results({ what: 'nodes', ids: ['M0'] }))[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, pump_m: n.max_pressure_m, min_m: r.lowest_pressure_m.value }); };
await run('No protection');
await ss.add_device({ node: 'M0', device: 'relief', values: { set_head_m: 150, diameter_mm: 150 } });
await run('Relief valve DN150 set at 150 m');
await ss.remove_device({ node: 'M0', device: 'relief' });
// SAV: opens below 100 m, 2 s to open, held 10 s, closes in 30 s
await ss.add_device({ node: 'M0', device: 'anticipator', values: { low_set_m: 100, diameter_mm: 100, open_s: 2, hold_s: 10, close_s: 30 } });
for (const dn of [100, 150, 200]) { await ss.set_device({ node: 'M0', device: 'anticipator', values: { diameter_mm: dn } }); await run(`SAV DN${dn}, closing in 30 s`); }
await ss.set_device({ node: 'M0', device: 'anticipator', values: { diameter_mm: 150, close_s: 60 } });
await run('SAV DN150, closing in 60 s');
table(rows);
