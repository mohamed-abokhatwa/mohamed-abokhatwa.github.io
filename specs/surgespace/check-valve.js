// Three pumps of 233.3 L/s in parallel, each with a DN400 discharge and a check valve, on the 12 km DN800 reference main.
await ss.new_model({ name: 'Three-pump station, check valve slam' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
// A 30 m header pipe is split off the main so the time step can follow a reversal that comes 0.3 s after a trip.
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'H30', chainage_m: 30, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 3, duty_flow_lps: 233.3, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
// A 0.1 s stroke on the open station valve moves nothing but makes SurgeSpace take 5 ms steps.
const fine = { kind: 'valve_open', targets: [dv.id], start_s: 0.5, duration_s: 0.1 };
const rows = [];
const go = async (label, tripped, T) => {
  await ss.set_run_settings({ duration_s: T, min_pressure_m: 3, max_pressure_m: 136 });
  await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: tripped, start_s: 1 }, fine] });
  const r = await ss.run_analysis({});
  rows.push({ event: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, slams: r.slams.length, time_step_s: r.run.time_step_s });
};
await go('One pump trips, two run on', [ps.pumps[0]], 30);
await go('Power failure, no protection', ps.pumps, 150);
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
await go('Power failure with the vessel', ps.pumps, 60);
table(rows);
// The swing valve of the article can be given to all three pumps with
//   await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_dynamic: '0.5:0.15, 1:0.25, 2:0.45, 5:0.9, 10:1.5, 20:2.4' } });
// The article's runs also take the valve bore as 400 mm; a pump's check valve bore cannot be set here yet
// (it defaults to 300 mm on this layout), so the slam figures from the console differ from the article's.
