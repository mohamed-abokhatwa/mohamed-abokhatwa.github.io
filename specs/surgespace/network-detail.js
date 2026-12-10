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

rows.push(await run('Offtake left out'));
// The offtake at 6 km: split the main there and take 150 L/s as a fixed demand.
const mid = await ss.insert_on_pipe({ pipe: 'P-1', kind: 'junction', fraction: 0.5 });
await ss.set_properties({ type: 'node', ids: [mid.id], values: { demand_lps: 150 } });
rows.push(await run('Offtake as a fixed demand, 150 L/s'));
// The same offtake drawn as a 2 km DN400 branch to a tank.
await ss.set_properties({ type: 'node', ids: [mid.id], values: { demand_lps: 0 } });
await ss.add_node({ id: 'TANK', kind: 'reservoir', x: 6000, y: -2000, elevation_m: 0, water_level_m: 52.3 });
await ss.add_pipe({ id: 'BR', from: mid.id, to: 'TANK', diameter_mm: 400, length_m: 2000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 136 });
const br = await run('Offtake as a 2 km DN400 branch to a tank');
const q = (await ss.get_results({ what: 'pipes', ids: ['BR'] }))[0];
rows.push({ ...br, case: br.case + ` (${Math.round(q.steady_flow_lps ?? q.flow_lps ?? 0)} L/s)` });
await ss.delete_elements({ refs: [{ type: 'node', id: 'TANK' }] });
// No offtake, but a closed 1.5 km DN300 branch teed in at 3 km.
const tee = await ss.insert_on_pipe({ pipe: 'P-1', kind: 'junction', fraction: 0.5 });
await ss.add_node({ id: 'DEAD', kind: 'junction', x: 3000, y: -1500, elevation_m: 0 });
await ss.add_pipe({ id: 'DE', from: tee.id, to: 'DEAD', diameter_mm: 300, length_m: 1500, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 136 });
const de = await run('Closed 1.5 km DN300 branch at 3 km');
const d = (await ss.get_results({ what: 'nodes', ids: ['DEAD'] }))[0];
rows.push({ ...de, at_km: de.min_m === d.min_pressure_m ? 'branch end' : de.at_km, case: de.case + ` (dead end ${d.min_pressure_m} to ${d.max_pressure_m} m)` });
table(rows);
