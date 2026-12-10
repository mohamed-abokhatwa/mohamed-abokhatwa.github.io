// The article's 5 km DN800 main: 500 L/s, static lift 70 m, TDH 84 m, crossing a ridge at 2 km.
await ss.new_model({ name: '5 km pumping main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 0 });
await ss.build_line({ points: [{ id: 'PS', chainage_m: 0, elevation_m: 0 }, { id: 'RIDGE', chainage_m: 2000, elevation_m: 58 },
    { id: 'CH3500', chainage_m: 3500, elevation_m: 50 }, { id: 'RES', chainage_m: 5000, elevation_m: 66 }],
  diameter_mm: 800, wavespeed_mps: 1000, roughness: 12.5, pressure_class_m: 163, end_water_level_m: 70, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 500, duty_head_m: 84, efficiency_pct: 80 });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 0, max_pressure_m: 163 });
const rows = [];
const go = async (label, ops) => { await ss.set_operations({ operations: ops }); const r = await ss.run_analysis({});
  const ridge = (await ss.get_results({ what: 'nodes', ids: ['RIDGE'] }))[0];
  rows.push({ scenario: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, ridge_min_m: ridge.min_pressure_m,
    cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres }); };
await go('Power failure (pump trip)', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }]);
await go('Controlled stop, 30 s ramp', [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: 30 }]);
await go('Pump start, 10 s ramp', [{ kind: 'pump_start', targets: ps.pumps, start_s: 1, duration_s: 10 }]);
const ref = await ss.add_device({ node: 'PS', device: 'vessel', values: { volume_m3: 30, gas_volume_m3: 8, connection_mm: 400, k_out: 1, k_in: 5 } });
await go('Power failure with a 30 m³ vessel', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }]);
await ss.add_device({ node: 'RIDGE', device: 'airValve', values: { type: 'threeStage', inflow_mm: 200, outflow_mm: 200 } });
await go('Vessel + anti-slam air valve at the ridge', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }]);
table(rows);
