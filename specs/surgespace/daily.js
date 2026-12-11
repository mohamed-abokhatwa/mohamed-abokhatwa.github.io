// The built-in town supply: works, two pumps, 3 km DN300 rising main with a 6 m3 vessel, 1,500 m3 elevated tank, a small town.
await ss.load_example({ id: 'town' });
await ss.set_eps({ duration_h: 48, quality: 'none' });
const eps = await ss.run_eps({});
log('Daily operation, 48 h:', JSON.stringify({ tanks: eps.tanks, pumps: eps.pumps }));
// The example's surge run lasts 40 s; the vessel's swing back up peaks about 72 s after the trip, so run 150 s.
await ss.set_run_settings({ duration_s: 150 });
const rows = [];
const go = async (label) => { const r = await ss.run_analysis({}); const n = Object.fromEntries((await ss.get_results({ what: 'nodes' })).map((q) => [q.id, q]));
  rows.push({ case: label, pumps_max: n['PS-D'].max_pressure_m, hp_min: n.HP.min_pressure_m, line_max: r.highest_pressure_m.value }); };
await go('Both pumps trip, tank at 4 m (the model as loaded)');
await ss.remove_device({ node: 'PS-D', device: 'vessel' });
await go('The same without the vessel');
table(rows);
// For any other hour: Results dock -> Daily operation -> move the slider -> Surge run from ... (a new case with that hour's
// tank level, demands and pumps). The article's sweep does this every 15 minutes over 48 h.
