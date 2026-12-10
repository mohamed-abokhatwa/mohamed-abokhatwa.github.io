// Reference main of the abokhatwa.com surge series: 12 km of DN800 ductile iron, 700 L/s, one pump.
await ss.new_model({ name: 'Reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'CH600', chainage_m: 600, elevation_m: 4 },
    { id: 'HP2500', chainage_m: 2500, elevation_m: 10 }, { id: 'LP4500', chainage_m: 4500, elevation_m: 3 },
    { id: 'HP7200', chainage_m: 7200, elevation_m: 12 }, { id: 'LP9000', chainage_m: 9000, elevation_m: 6 },
    { id: 'CH10800', chainage_m: 10800, elevation_m: 9 }, { id: 'END', chainage_m: 12000, elevation_m: 5 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1,
  duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });   // station outlet valve
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 3, max_pressure_m: 136 });
// Two load cases. INSTANT: the station stops at once and nothing passes it (the series' design case).
// TRIP: a real power failure; the pump runs down on its inertia and the flooded sump can feed the line through it.
const INSTANT = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }];
const TRIP = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }];
await ss.set_operations({ operations: INSTANT });

// Joukowsky for a column stopped by a closing air valve at the end of a fill, a = 1,050 m/s:
log('Fill at 0.3 m/s:', +(1050 * 0.3 / 9.81).toFixed(1), 'm; at 2.0 m/s:', +(1050 * 2 / 9.81).toFixed(1), 'm');
const rows = [];
const go = async (label) => {
  const r = await ss.run_analysis({});
  const slam = r.slams.filter((s) => s.kind === 'airValve').sort((a, b) => b.surge_m - a.surge_m)[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, air_valve_slams: r.slams.filter((s) => s.kind === 'airValve').length,
    worst_slam_m: slam ? slam.surge_m : 0, air_in_litres: r.air_valves.reduce((t, a) => t + a.max_air_litres, 0) });
};
await go('No air valves');
for (const n of ['HP2500', 'HP7200']) await ss.add_device({ node: n, device: 'airValve', values: { type: 'double', inflow_mm: 200, outflow_mm: 200 } });
await go('Double air valves, DN200 out');
for (const n of ['HP2500', 'HP7200']) await ss.set_device({ node: n, device: 'airValve', values: { type: 'threeStage' } });
await go('Three-stage anti-slam air valves');
table(rows);
