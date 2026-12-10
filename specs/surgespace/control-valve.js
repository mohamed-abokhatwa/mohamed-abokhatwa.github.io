// SurgeSpace's built-in gravity example: a reservoir feeds 1.24 km of DN600 through a line valve to a tank.
await ss.load_example({ id: 'gravity' });
const rows = [];
for (const law of ['area', 'gate', 'butterfly', 'globe']) for (const tc of [10, 30]) {
  await ss.set_properties({ type: 'valve', ids: ['LV'], values: { characteristic: law } });
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: ['LV'], start_s: 1, duration_s: tc }] });
  const r = await ss.run_analysis({});
  rows.push({ characteristic: law, closure_s: tc, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value });
}
table(rows);
