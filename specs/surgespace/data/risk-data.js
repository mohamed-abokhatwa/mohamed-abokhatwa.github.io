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

const V = [['default', (n) => { n.settings.unsteadyFriction = true; n.settings.gasFraction = 1e-7; }],
           ['quasi-steady friction', (n) => { n.settings.unsteadyFriction = false; n.settings.gasFraction = 1e-7; }],
           ['gas fraction 1e-6', (n) => { n.settings.unsteadyFriction = true; n.settings.gasFraction = 1e-6; }]];
const rows = [];
const one = async (label, vf) => { raw(vf); const r = await ss.run_analysis({}); const p = (await ss.get_results({ what: 'pipes' }))[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, cav: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres, q_lps: p.steady_flow_lps, v_mps: p.velocity_mps }); };
for (const dn of [800, 900]) {
  await ss.set_properties({ type: 'pipe', ids: ['P-1'], values: { diameter_mm: dn } });
  await ss.set_operations({ operations: INSTANT });
  for (const [vn, f] of V) await one(`DN${dn} station stops at once, unprotected | ${vn}`, f);
  raw(V[0][1]);
  await ss.set_operations({ operations: TRIP });
  for (const [vn, f] of V) await one(`DN${dn} real pump trip, unprotected | ${vn}`, f);
  raw(V[0][1]);
  await ss.set_operations({ operations: INSTANT });
  for (const g of [3.5, 2.0]) {
    await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: g, connection_mm: 400, k_out: 2, k_in: 10 } });
    await one(`DN${dn} station stop, vessel 20 m³ with ${g} m³ air | default`, V[0][1]);
    await ss.remove_device({ node: 'M0', device: 'vessel' });
  }
}
table(rows);
