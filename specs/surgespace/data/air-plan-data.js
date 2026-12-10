// Air valve plan for SurgeSpace's rising main (5 km DN600, 500 L/s, high point at 2.6 km), tested in surge runs.
const rows = [];
const PROF = 'PS-D';
const go = async (label) => {
  const c = await capture(label, { nodes: ['PS-D', 'CH1200', 'HP2600', 'CH3800'], profile: PROF, every: 0.1, devices: true });
  const av = c.airValves; const air = Object.values(av).reduce((t, a) => t + a.maxAir, 0);
  const sl = (c.summary.slams ?? []).filter((s) => s.kind === 'airValve');
  rows.push({ case: label, max_m: c.summary.max.value, max_at: c.summary.max.pipe + '@' + c.summary.max.chainage_m, min_m: c.summary.min.value,
    cavity_l: c.summary.cavity === 'none' ? 0 : c.summary.cavity.litres, valves: Object.keys(av).length, air_m3: +air.toFixed(3),
    av_slams: sl.length, worst_slam_m: sl.length ? Math.max(...sl.map((s) => s.surge_m)) : 0 });
  return c;
};
await ss.load_example({ id: 'rising-bare' });
await go('As built: one air valve at the high point');
await ss.remove_device({ node: 'HP2600', device: 'airValve' });
await go('No air valves');
const plan = await ss.plan_air_valves({ apply: true });
log('PLAN', JSON.stringify(plan.valves ?? plan));
const avs = () => ss.get_model().then((m) => m.nodes.filter((n) => (n.devices ?? []).includes('airValve')).map((n) => n.id));
await go('M51 plan, double air valves');
for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'threeStage' } });
await go('M51 plan, three-stage anti-slam');
for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'double', outflow_mm: 25 } });
await go('M51 plan, admit freely, release through DN25');
// Only the high point, admit freely and release slowly
for (const id of await avs()) if (id !== 'HP2600') await ss.remove_device({ node: id, device: 'airValve' });
await go('High point only, admit freely, release through DN25');
await ss.load_example({ id: 'rising-bare' });
const t = await ss.plan_air_valves({ test: true });
log('TEST', JSON.stringify(t.surge_test ?? t));
await ss.load_example({ id: 'rising-bare' }); await ss.remove_device({ node: 'HP2600', device: 'airValve' }); await ss.plan_air_valves({ apply: true });
for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'threeStage' } });
await ss.remove_device({ node: 'PS-D', device: 'airValve' });
await go('M51 plan without the pump-discharge valve, three-stage');
await ss.add_device({ node: 'PS-D', device: 'vessel', values: { volume_m3: 30, gas_volume_m3: 15, connection_mm: 400, k_in: 2.5, k_out: 0.5 } });
await go('Vessel 30 m³ at the pump with the M51 valves, three-stage');
// unsteady friction: the other end of the range for collapse-governed peaks
await ss.set_run_settings({ unsteady_friction: true });
await ss.remove_device({ node: 'PS-D', device: 'vessel' });
await go('UF: M51 plan without the pump-discharge valve, three-stage');
await ss.load_example({ id: 'rising-bare' }); await ss.set_run_settings({ unsteady_friction: true });
await go('UF: As built: one air valve at the high point');
await ss.remove_device({ node: 'HP2600', device: 'airValve' });
await go('UF: No air valves');
await ss.plan_air_valves({ apply: true });
await go('UF: M51 plan, double air valves');
for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'threeStage' } });
await go('UF: M51 plan, three-stage anti-slam');
await ss.load_example({ id: 'rising' });
await go('Vessel 30 m³ at the pump, the one high-point valve');
await ss.remove_device({ node: 'HP2600', device: 'airValve' });
await go('Vessel 30 m³ at the pump, no air valves');
table(rows);
