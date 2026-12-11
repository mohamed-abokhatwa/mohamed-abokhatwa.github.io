// The pump trip on SurgeSpace's built-in rising main, for comparison with the same study in HAMMER.
await ss.load_example({ id: 'rising' });
const rows = [];
const go = async (label, dur) => {
  await ss.set_run_settings({ duration_s: dur });
  await ss.run_analysis({});
  const s = await ss.get_results({ what: 'summary' });
  const n = Object.fromEntries((await ss.get_results({ what: 'nodes', ids: ['PS-D', 'HP2600'] })).map((q) => [q.id, q]));
  rows.push({ case: label, pump_min_m: n['PS-D'].min_pressure_m, high_point_min_m: n.HP2600.min_pressure_m, line_min_m: s.lowest_pressure_m.value, at_s: s.lowest_pressure_m.time_s, line_max_m: s.highest_pressure_m.value });
};
await go('Vessel 30 m3, run 60 s', 60);
await go('Vessel 30 m3, run 200 s', 200);
await go('Vessel 30 m3, run 400 s', 400);
await ss.set_device({ node: 'PS-D', device: 'vessel', values: { polytropic_n: 1.0 } });
await go('Vessel, gas law exponent 1.0, 400 s', 400);
await ss.set_device({ node: 'PS-D', device: 'vessel', values: { polytropic_n: 1.2 } });
await ss.remove_device({ node: 'PS-D', device: 'vessel' });
await go('No vessel, air valve only, 400 s', 400);
table(rows);
