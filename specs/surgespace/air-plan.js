// SurgeSpace's built-in rising main without protection: 5 km DN600, 500 L/s, a high point at 2.6 km, pumps trip.
await ss.load_example({ id: 'rising-bare' });
const rows = [];
const avs = () => ss.get_model().then((m) => m.nodes.filter((n) => (n.devices ?? []).includes('airValve')).map((n) => n.id));
const go = async (label) => { const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres,
    air_valves: r.air_valves.length, air_in_litres: +r.air_valves.reduce((t, a) => t + a.max_air_litres, 0).toFixed(0) }); };
await go('As built: one valve at the high point, DN100 in, DN25 out');
await ss.remove_device({ node: 'HP2600', device: 'airValve' });
await go('No air valves');
const plan = await ss.plan_air_valves({ apply: true });                 // AWWA M51 placement and sizing (free plan)
table(plan.valves);
await go('M51 plan, double air valves');
for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'threeStage' } });
await go('M51 plan, three-stage anti-slam');
for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'double', outflow_mm: 25 } });
await go('M51 plan, every valve releasing through DN25');
for (const id of await avs()) if (id !== 'HP2600') await ss.remove_device({ node: id, device: 'airValve' });
await go('High point only, DN150 in, DN25 out');
await ss.load_example({ id: 'rising' });                                // the same main with a 30 m3 vessel at the pump
await go('Vessel 30 m³ at the pump, the high-point valve');
table(rows);
