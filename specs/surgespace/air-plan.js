// SurgeSpace's rising main without protection: plan the air valves by AWWA M51 practice, then test with a surge run.
await ss.load_example({ id: 'rising-bare' });
const rows = [];
const go = async (label) => { const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres,
    air_valves: r.air_valves.length, air_in_litres: +r.air_valves.reduce((t, a) => t + a.max_air_litres, 0).toFixed(1) }); };
await go('As built, no air valves');
const plan = await ss.plan_air_valves({ apply: true });                 // free plan: placement and sizing
table(plan.valves);
await go('With the planned air valves (double)');
// Make every air valve a three-stage (anti-slam) valve and run again.
const avs = (await ss.get_model()).nodes.filter((n) => (n.devices ?? []).includes('airValve')).map((n) => n.id);
for (const id of avs) await ss.set_device({ node: id, device: 'airValve', values: { type: 'threeStage' } });
await go('The same valves, three-stage anti-slam');
// SurgeSpace's protected version of the same main: a 30 m³ vessel at the pump and the one air valve.
await ss.load_example({ id: 'rising' });
await go('Vessel 30 m³ at the pump, one air valve');
table(rows);
