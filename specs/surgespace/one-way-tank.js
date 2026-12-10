// The one-way tank article's main: it climbs 30 m in the first 300 m (the knee), then runs level for 11.7 km.
await ss.new_model({ name: 'Knee main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'KNEE', chainage_m: 300, elevation_m: 30 },
                               { id: 'END', chainage_m: 12000, elevation_m: 30 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1,
  duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 3, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 },
  { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });     // the station stops at once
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

const knee = async (label) => {
  const r = await run(label);
  const n = (await ss.get_results({ what: 'nodes', ids: ['KNEE'] }))[0];
  return { ...r, knee_min_m: n.min_pressure_m };
};
rows.push(await knee('No protection'));
// One-way tank at the knee: 14 m across, water 9 m above the pipe (SurgeSpace's default feed tank level).
await ss.add_device({ node: 'KNEE', device: 'feedTank', values: { diameter_m: 14, bottom_m: 34, top_m: 40, connection_mm: 400 } });
rows.push(await knee('One-way tank at the knee'));
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 37.8, gas_volume_m3: 15.9, connection_mm: 400, k_out: 2, k_in: 10 } });
rows.push(await knee('Tank + vessel 15.9 m³ gas'));
await ss.remove_device({ node: 'KNEE', device: 'feedTank' });
rows.push(await knee('Same vessel, no tank'));
table(rows);
