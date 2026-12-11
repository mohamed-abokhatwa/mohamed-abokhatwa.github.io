// Hydropower load rejection on SurgeSpace's built-in example: 3 km headrace tunnel (DN1600 concrete), an open surge shaft
// (8 m diameter), 1.2 km steel penstock (DN1200) to an 8.4 MW unit (6 m3/s, 160 m, 600 rpm, 60,000 kg m2), 40 m draft tube.
await ss.load_example({ id: 'hydro' });
const T = (f) => raw((n) => { const v = n.valves.find((x) => x.id === 'TU-1'); f(v.turbine, v, n); });
const rows = [];
const go = async (label, ops, dur, every = 0.1) => {
  await ss.set_run_settings({ duration_s: dur });
  await ss.set_operations({ operations: ops });
  const k = await capture(label, { nodes: ['INLET', 'BEND', 'SHAFT'], every, devices: true });
  const r = await ss.get_results({ what: 'summary' });
  const tu = (r.turbines ?? [])[0] ?? {};
  const tk = k.tanks?.SHAFT ?? {};
  rows.push({ case: label, inlet_0: k.nodes.INLET[0], inlet_max: Math.max(...k.nodes.INLET), inlet_min: Math.min(...k.nodes.INLET), bend_min: Math.min(...k.nodes.BEND),
    shaft_max_level: tk.level ? Math.max(...tk.level) : null, shaft_min_level: tk.level ? Math.min(...tk.level) : null, line_max: k.summary.max.value, at: k.summary.max.pipe, turbine: JSON.stringify(tu) }); };
for (const c of [5, 10, 20, 40]) await go(`Load rejection, gates close in ${c} s`, [{ kind: 'turbine_rejection', targets: ['TU-1'], start_s: 1, duration_s: c }], 120, 0.05);
await go('Load rejection, 10 s, shaft over 900 s', [{ kind: 'turbine_rejection', targets: ['TU-1'], start_s: 1, duration_s: 10 }], 900, 1);
T((t) => { t.characteristic = { kind: 'francisHigh' }; });
await go('Load rejection, 10 s, Francis runner characteristic', [{ kind: 'turbine_rejection', targets: ['TU-1'], start_s: 1, duration_s: 10 }], 120, 0.05);
T((t) => { t.characteristic = undefined; t.governor = { closeTime: 10 }; });
await go('Load rejection, PI governor, fastest closure 10 s', [{ kind: 'turbine_rejection', targets: ['TU-1'], start_s: 1, duration_s: 10 }], 120, 0.05);
T((t) => { t.governor = undefined; });
raw((n) => { const s = n.nodes.find((x) => x.id === 'SHAFT'); s.tank = undefined; });
await go('Load rejection, 10 s, no surge shaft', [{ kind: 'turbine_rejection', targets: ['TU-1'], start_s: 1, duration_s: 10 }], 120, 0.05);
raw((n) => { const s = n.nodes.find((x) => x.id === 'SHAFT'); s.tank = { diameter: 8, bottomElev: 375, topElev: 420, connDiameter: 1.6, kIn: 0.5, kOut: 0.5 }; });
await ss.set_run_settings({ unsteady_friction: false });
for (const c of [5, 10, 20, 40]) await go(`QS friction, gates close in ${c} s`, [{ kind: 'turbine_rejection', targets: ['TU-1'], start_s: 1, duration_s: c }], 120, 0.05);
await ss.set_run_settings({ unsteady_friction: true });
table(rows);
