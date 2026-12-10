// Reference main with three duty pumps of 233.3 L/s in parallel.
await ss.new_model({ name: 'Reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'H30', chainage_m: 30, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 3,
  duty_flow_lps: 233.3, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });   // station outlet valve
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 3, max_pressure_m: 136 });
// Two load cases. INSTANT: the station stops at once and nothing passes it (the series' design case).
// TRIP: a real power failure; the pump runs down on its inertia and the flooded sump can feed the line through it.
const INSTANT = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }];
const TRIP = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }];
await ss.set_operations({ operations: INSTANT });

const CURVES = {
  swing:  [[0.5, 0.15], [1, 0.25], [2, 0.45], [5, 0.9], [10, 1.5], [20, 2.4]],
  tilting:[[0.5, 0.07], [1, 0.12], [2, 0.22], [5, 0.45], [10, 0.75], [20, 1.2]],
  nozzle: [[0.5, 0.01], [1, 0.02], [2, 0.04], [5, 0.08], [10, 0.14], [20, 0.25]],
};
const setCv = (ids, spec) => raw((n) => { n.pumps.forEach((p) => { if (ids.includes(p.id)) p.checkSpec = spec; }); });
const out = [];
for (const load of ['one', 'all', 'vessel']) {
  if (load === 'vessel') await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
  const tgt = load === 'one' ? [ps.pumps[0]] : ps.pumps;
  await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: tgt, start_s: 1 }, { kind: 'valve_open', targets: [dv.id], start_s: 0.5, duration_s: 0.1 }] });
  await ss.set_run_settings({ duration_s: load === 'one' ? 30 : load === 'vessel' ? 60 : 150 });
  for (const [name, spec] of [['ideal', { mode: 'ideal' }], ...Object.entries(CURVES).map(([k, c]) => [k, { mode: 'dynamic', dynamic: c, diameter: 0.4 }])]) {
    setCv(ps.pumps, spec);
    const c = await capture(load + ':' + name, { nodes: ['PS', 'M0'], every: load === 'all' ? 0.25 : 0.02, devices: true });
    const cv = c.checkValves[ps.pumps[0]] ?? {};
    out.push({ load, valve: name, max_m: c.summary.max.value, min_m: c.summary.min.value, slams: (c.summary.slams ?? []).length,
      vr_close: cv.reverseVelocityAtClosure, vr_max: cv.maxReverseVelocity, slam_surge_m: (c.summary.slams ?? [])[0]?.surge_m ?? 0, ps_max: Math.max(...c.nodes.PS) });
    const f = c.pumps[ps.pumps[0]].flow, T = c.t; const k = f.findIndex((q, i) => i > 0 && q <= 0);
    out[out.length - 1].t_rev = k > 0 ? T[k] : null; out[out.length - 1].decel = k > 2 ? +(((f[k - 3] - f[k]) / 1000 / (Math.PI * 0.4 ** 2 / 4)) / (T[k] - T[k - 3])).toFixed(2) : null;
    if (name === 'swing') { const i0 = Math.max(0, k - 5); if (load === 'one') log(load, 'dt', c.summary.dt, 'PS around reversal', JSON.stringify(c.nodes.PS.slice(i0, i0 + 60))); }
  }
}
table(out);
