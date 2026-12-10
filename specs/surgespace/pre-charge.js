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
// Chainage of each pipe's start, walking out from the first node of the line (M0).
const chain = async () => { const m = await ss.get_model(); const d = { M0: 0 }; let more = true;
  while (more) { more = false; for (const p of m.pipes) if (d[p.from] !== undefined && d[p.to] === undefined) { d[p.to] = d[p.from] + p.length_m; more = true; } }
  return Object.fromEntries(m.pipes.map((p) => [p.id, d[p.from] ?? 0])); };
const run = async (label) => {
  const r = await ss.run_analysis({}); const off = await chain();
  return { case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value,
    at_km: +(((off[r.lowest_pressure_m.pipe] ?? 0) + r.lowest_pressure_m.chainage_m) / 1000).toFixed(2), cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres };
};
const rows = [];

// Worked example A: bladder vessel, fixed 25 m³ shell, free DN400 connection (K 0.5 both ways).
// Pre-charge = f x the absolute design minimum (3.0 m + 10.33 m = 13.33 m abs); isothermal charging to the steady head.
const Hb = 10.33, Hs = 85.0 + Hb, Pmin = 3.0 + Hb;
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 25, gas_volume_m3: 3.5, connection_mm: 400, k_out: 0.5, k_in: 0.5, bladder: true } });
for (const f of [0.7, 0.775, 0.9, 1.0, 1.5, 2.0, 2.5]) {
  const gas = 25 * f * Pmin / Hs;
  await ss.set_device({ node: 'M0', device: 'vessel', values: { gas_volume_m3: +gas.toFixed(3) } });
  const r = await run(`f = ${f}`);
  const v = (await ss.get_results({ what: 'summary' })).vessels[0];
  rows.push({ ...r, pre_charge_bar_g: +((f * Pmin - Hb) / 10.21).toFixed(2), gas_in_service_m3: +gas.toFixed(2), emptied: v.emptied });
}
table(rows);
