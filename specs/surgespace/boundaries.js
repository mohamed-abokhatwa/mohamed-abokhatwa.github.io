// Reference main of the abokhatwa.com surge series: 12 km of DN800 ductile iron, 700 L/s, one pump.
await ss.new_model({ name: 'Reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],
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
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });

// The station stops with the series vessel at the pump; only the downstream end changes.
const rows = [];
const go = async (label) => { const r = await ss.run_analysis({}); const e = (await ss.get_results({ what: 'nodes', ids: ['END'] }))[0];
  rows.push({ downstream_end: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, end_min_m: e.min_pressure_m }); };
await go('Reservoir at 44.8 m');
// The end as a junction drawing a fixed 700 L/s: the town keeps drawing whatever the pressure.
await ss.set_properties({ type: 'node', ids: ['END'], values: { kind: 'junction' } });
await ss.set_properties({ type: 'node', ids: ['END'], values: { demand_lps: 700 } });
await go('Junction drawing a fixed 700 L/s');
// A tank whose level moves: an open standpipe at the end, with the 700 L/s drawn from it.
for (const d of [30, 5]) {
  await ss.add_device({ node: 'END', device: 'standpipe', values: { diameter_m: d, bottom_m: 30, top_m: 60, connection_mm: 800 } });
  await go(`Tank ${d} m diameter`);
  await ss.remove_device({ node: 'END', device: 'standpipe' });
}
// An inlet above the water: a non-return valve into a reservoir at the inlet level.
await ss.set_properties({ type: 'node', ids: ['END'], values: { demand_lps: 0 } });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 12040, y: 0, elevation_m: 0, water_level_m: 44.8 });
await ss.add_link({ kind: 'nrv', from: 'END', to: 'OUT', diameter_mm: 800 });
await go('Inlet above the water');
table(rows);
