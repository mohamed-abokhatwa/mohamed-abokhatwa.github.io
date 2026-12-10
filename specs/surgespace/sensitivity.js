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

rows.push(await run('Base case'));
const one = async (label, apply, undo) => { await apply(); rows.push(await run(label)); await undo(); };
const pipe = (v) => ss.set_properties({ type: 'pipe', ids: ['P-1'], values: v });
const ves = (v) => ss.set_device({ node: 'M0', device: 'vessel', values: v });
await one('Wave speed 945 m/s (-10 %)', () => pipe({ wavespeed_mps: 945 }), () => pipe({ wavespeed_mps: 1050 }));
await one('Wave speed 1,155 m/s (+10 %)', () => pipe({ wavespeed_mps: 1155 }), () => pipe({ wavespeed_mps: 1050 }));
await one('Gas 3.15 m³ (-10 %)', () => ves({ gas_volume_m3: 3.15 }), () => ves({ gas_volume_m3: 3.5 }));
await one('Gas 3.85 m³ (+10 %)', () => ves({ gas_volume_m3: 3.85 }), () => ves({ gas_volume_m3: 3.5 }));
await one('Gas law n = 1.0', () => ves({ polytropic_n: 1.0 }), () => ves({ polytropic_n: 1.2 }));
await one('Gas law n = 1.4', () => ves({ polytropic_n: 1.4 }), () => ves({ polytropic_n: 1.2 }));
await one('Roughness 1.6 mm (less friction)', () => pipe({ roughness: 1.6 }), () => pipe({ roughness: 2.7 }));
await one('Roughness 4.2 mm (more friction)', () => pipe({ roughness: 4.2 }), () => pipe({ roughness: 2.7 }));
table(rows);
// With the evaluation or a licence: Analysis -> Uncertainty (worst case) runs wave speed +-10 %, stroke +-20 % and inertia +-15 % together.
