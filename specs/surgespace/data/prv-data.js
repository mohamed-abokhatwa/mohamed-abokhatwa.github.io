// PRV feeding a zone from a gravity main; the zone is isolated by a valve closing in 5 s.
await ss.new_model({ name: 'PRV station on a gravity main' });
await ss.add_node({ id: 'R1', kind: 'reservoir', x: 0, y: 0, elevation_m: 0, water_level_m: 150 });
await ss.add_node({ id: 'U', kind: 'junction', x: 5000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'D', kind: 'junction', x: 5010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'Z', kind: 'junction', x: 7010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'Z2', kind: 'junction', x: 7020, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'R2', kind: 'reservoir', x: 7040, y: 0, elevation_m: 0, water_level_m: 43 });
await ss.add_pipe({ id: 'MAIN', from: 'R1', to: 'U', diameter_mm: 600, length_m: 5000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 250 });
await ss.add_pipe({ id: 'ZONE', from: 'D', to: 'Z', diameter_mm: 500, length_m: 2000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 100 });
await ss.add_pipe({ id: 'TAIL', from: 'Z2', to: 'R2', diameter_mm: 500, length_m: 20, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 100 });
const prv = await ss.add_link({ kind: 'prv', from: 'U', to: 'D', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [prv.id], values: { set_point: 50 } });
const iso = await ss.add_link({ kind: 'lineValve', from: 'Z', to: 'Z2', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [iso.id], values: { k_open: 0.2, characteristic: 'area' } });
await ss.set_run_settings({ duration_s: 700, min_pressure_m: 0, max_pressure_m: 160 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [iso.id], start_s: 1, duration_s: 5 }] });
const setC = (c) => raw((n) => { const v = n.valves.find((x) => x.id === prv.id); v.control = { ...v.control, ...c }; });
const rows = [];
const go = async (label, c, T = 5, op = null) => { setC(c);
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [iso.id], start_s: 1, ...(op || { duration_s: T }) }] });
  const k = await capture(label, { nodes: ['U', 'D', 'Z'], every: 0.25, devices: true });
  const v = k.valves[prv.id];
  rows.push({ case: label, u_max: Math.max(...k.nodes.U), d_max: Math.max(...k.nodes.D), z_max: Math.max(...k.nodes.Z), u_min: Math.min(...k.nodes.U), prv_open_min: Math.min(...v.opening), line_max: k.summary.max.value, at: k.summary.max.pipe }); };
await go('5 s closure, PRV locked at its steady opening', { active: false });
await go('5 s closure, PRV acting, 10 s response', { active: true, responseTime: 10, strokeTime: 20 });
await go('5 s closure, PRV acting, 3 s response', { active: true, responseTime: 3, strokeTime: 20 });
await go('5 s closure, PRV acting, 1 s response', { active: true, responseTime: 1, strokeTime: 20 });
// await go('x', { active: true, responseTime: 1, strokeTime: 5 });
for (const T of [30, 60]) {
  await go(`${T} s closure, PRV locked`, { active: false }, T);
  await go(`${T} s closure, PRV acting, 10 s response`, { active: true, responseTime: 10, strokeTime: 20 }, T);
  await go(`${T} s closure, PRV acting, 3 s response`, { active: true, responseTime: 3, strokeTime: 20 }, T);
  await go(`${T} s closure, PRV acting, 1 s response`, { active: true, responseTime: 1, strokeTime: 20 }, T);
}
// the remedies: a two-stage closure (fast to 5 %, then the last 5 % slowly) and a relief valve on the zone
await go('Two-stage 30 s to 5 %, then 270 s, PRV locked', { active: false }, 0, { curve: [[0, 1], [30, 0.05], [300, 0]] });
await go('Two-stage 30 s to 5 %, then 270 s, PRV acting, 3 s', { active: true, responseTime: 3, strokeTime: 20 }, 0, { curve: [[0, 1], [30, 0.05], [300, 0]] });
const n = await ss.get_results({ what: 'nodes' }); log('NODES', JSON.stringify(n.map((x) => [x.id, x.steady_pressure_m])));
const p = await ss.get_results({ what: 'pipes' }); log('PIPES', JSON.stringify(p.map((x) => [x.id, x.steady_flow_lps, x.velocity_mps])));
await go('Two-stage 30 s to 5 %, then 570 s, PRV acting, 3 s', { active: true, responseTime: 3, strokeTime: 20 }, 0, { curve: [[0, 1], [30, 0.05], [600, 0]] });
for (const dn of [100, 150]) {
  await ss.add_device({ node: 'Z', device: 'relief', values: { set_head_m: 70, diameter_mm: dn } });
  await go(`60 s closure, PRV acting 3 s, relief valve DN${dn} at the zone valve, 70 m`, { active: true, responseTime: 3, strokeTime: 20 }, 60);
  await ss.remove_device({ node: 'Z', device: 'relief' });
}
table(rows);
