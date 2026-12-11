// Hydropower load rejection on the built-in example: the wicket gates close in 5, 10, 20 and 40 s.
await ss.load_example({ id: 'hydro' });
await ss.set_run_settings({ duration_s: 120 });
const rows = [];
for (const c of [5, 10, 20, 40]) {
  await ss.set_operations({ operations: [{ kind: 'turbine_rejection', targets: ['TU-1'], start_s: 1, duration_s: c }] });
  await ss.run_analysis({});
  const s = await ss.get_results({ what: 'summary' });
  const n = Object.fromEntries((await ss.get_results({ what: 'nodes', ids: ['INLET', 'BEND'] })).map((q) => [q.id, q]));
  rows.push({ case: `Gates close in ${c} s`, penstock_max_m: s.highest_pressure_m.value, bend_min_m: n.BEND.min_pressure_m, speed_pct: (s.turbines ?? [])[0]?.max_speed_pct });
}
table(rows);
