// Reference main of the abokhatwa.com surge series: 12 km of DN800 ductile iron, 700 L/s, one pump.
await ss.new_model({ name: 'Reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'E12', chainage_m: 12000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 12040, y: 0, elevation_m: 0, water_level_m: 44.8 });
const fcv = await ss.add_link({ kind: 'fcv', from: 'E12', to: 'OUT', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [fcv.id], values: { set_point: 600 } });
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
const setC = (c) => raw((n) => { const v = n.valves.find((x) => x.id === fcv.id); v.control = { ...v.control, ...c }; });
const rows = [];
const go = async (label, c) => { setC(c);
  const k = await capture(label, { nodes: ['M0', 'E12'], profile: 'M0', every: 0.25, devices: true, pipes: [] });
  const fl = k.valves[fcv.id]; rows.push({ case: label, max_m: k.summary.max.value, min_m: k.summary.min.value, at: k.summary.min.pipe + '@' + k.summary.min.chainage_m,
    gas_max: k.vessels.M0.maxGas, e12_min: Math.min(...k.nodes.E12), q_fcv_max: fl ? Math.max(...fl.flow) : null, open_max: fl ? Math.max(...fl.opening) : null }); };
const st = await ss.get_results({ what: 'nodes', ids: ['M0', 'E12'] }).catch(() => null);
await go('FCV locked at its steady opening', { active: false });
await go('FCV acting, 10 s response', { active: true, responseTime: 10, strokeTime: 20 });
await go('FCV acting, 3 s response', { active: true, responseTime: 3, strokeTime: 20 });
await go('FCV acting, 1 s response', { active: true, responseTime: 1, strokeTime: 20 });
await go('FCV acting, 1 s response, 5 s stroke', { active: true, responseTime: 1, strokeTime: 5 });
// the FCV told to close on power failure (locked control, closing from the trip)
await setC({ active: false });
for (const T of [60, 120]) {
  await ss.set_operations({ operations: [...INSTANT, { kind: 'valve_close', targets: [fcv.id], start_s: 1, duration_s: T }] });
  const k = await capture(`FCV closes over ${T} s on power failure`, { nodes: ['M0', 'E12'], profile: 'M0', every: 0.25, devices: true });
  const fl = k.valves[fcv.id]; rows.push({ case: k.label, max_m: k.summary.max.value, min_m: k.summary.min.value, at: k.summary.min.pipe + '@' + k.summary.min.chainage_m,
    gas_max: k.vessels.M0.maxGas, e12_min: Math.min(...k.nodes.E12), q_fcv_max: Math.max(...fl.flow), open_max: Math.max(...fl.opening) });
}
table(rows);
const s = await ss.get_results({ what: 'pipes' }); log('STEADY', JSON.stringify(s.map((p) => [p.id, p.steady_flow_lps])));
const n = await ss.get_results({ what: 'nodes', ids: ['M0', 'E12'] }); log('NODES', JSON.stringify(n));
