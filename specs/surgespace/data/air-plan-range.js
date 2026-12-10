// The other ends of the range for the collapse-governed peaks: quasi-steady friction, and ten times the free gas.
const rows = [];
const avs = () => ss.get_model().then((m) => m.nodes.filter((n) => (n.devices ?? []).includes('airValve')).map((n) => n.id));
const variants = [['quasi-steady friction', (n) => { n.settings.unsteadyFriction = false; }], ['gas fraction 1e-6', (n) => { n.settings.gasFraction = 1e-6; }]];
for (const [vname, vf] of variants) {
  const run = async (label) => { raw(vf); const r = await ss.run_analysis({}); rows.push({ variant: vname, case: label, max_m: r.highest_pressure_m.value }); };
  await ss.load_example({ id: 'rising-bare' });
  await run('As built: one air valve at the high point');
  await ss.remove_device({ node: 'HP2600', device: 'airValve' });
  await run('No air valves');
  await ss.plan_air_valves({ apply: true });
  await run('M51 plan, double air valves');
  for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'threeStage' } });
  await run('M51 plan, three-stage anti-slam');
  for (const id of await avs()) await ss.set_device({ node: id, device: 'airValve', values: { type: 'double', outflow_mm: 25 } });
  await run('M51 plan, admit freely, release through DN25');
  for (const id of await avs()) if (id !== 'HP2600') await ss.remove_device({ node: id, device: 'airValve' });
  await run('High point only, admit freely, release through DN25');
}
table(rows);
