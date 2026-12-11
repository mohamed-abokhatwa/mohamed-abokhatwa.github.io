// SurgeSpace against HAMMER article: SurgeSpace's built-in rising main (two pumps, 500 L/s, 5 km DN600 DI over a high
// point, 30 m3 vessel, air valve at the high point), the pump trip, and the modelling choices that may differ between
// programs, each changed on its own.
await ss.load_example({ id: 'rising' });
const S = (f) => raw((n) => f(n));
const rows = [];
const go = async (label, dur = 400, cap = false) => {
  await ss.set_run_settings({ duration_s: dur });
  const k = cap ? await capture(label, { nodes: ['PS-D', 'HP2600', 'CH1200', 'CH3800'], every: 0.5, devices: true }) : null;
  await ss.run_analysis({});
  const s = await ss.get_results({ what: 'summary' });
  const n = Object.fromEntries((await ss.get_results({ what: 'nodes', ids: ['PS-D', 'HP2600', 'CH1200'] })).map((q) => [q.id, q]));
  rows.push({ case: label, psd_max: n['PS-D'].max_pressure_m, psd_min: n['PS-D'].min_pressure_m, hp_min: n.HP2600.min_pressure_m, ch1200_min: n.CH1200.min_pressure_m,
    line_max: s.highest_pressure_m.value, max_at: `${s.highest_pressure_m.pipe}@${s.highest_pressure_m.chainage_m} t${s.highest_pressure_m.time_s}`,
    line_min: s.lowest_pressure_m.value, min_at: `${s.lowest_pressure_m.pipe}@${s.lowest_pressure_m.chainage_m} t${s.lowest_pressure_m.time_s}`, cavity: JSON.stringify(s.vapour_cavity) });
};
const model = await ss.get_model({});
log(JSON.stringify({ pumps: model.pumps ?? null }).slice(0, 600));
await go('Base: vessel 30 m3, 400 s', 400, true);
await go('Run of 60 s (the example default)', 60);
await go('Run of 200 s', 200);
await go('Run of 600 s', 600);
await ss.set_run_settings({ unsteady_friction: false }); await go('Quasi-steady friction'); await ss.set_run_settings({ unsteady_friction: true });
S((n) => { n.pumps.forEach((p) => { p.fourQuadrant = 'generic'; }); }); await go('Four-quadrant pump data (generic)'); S((n) => { n.pumps.forEach((p) => { p.fourQuadrant = undefined; }); });
for (const nn of [1.0, 1.4]) { S((n) => { n.nodes.find((x) => x.id === 'PS-D').vessel.n = nn; }); await go(`Gas law exponent ${nn}`); }
S((n) => { n.nodes.find((x) => x.id === 'PS-D').vessel.n = 1.2; });
S((n) => { const v = n.nodes.find((x) => x.id === 'PS-D').vessel; v.kIn = 1.0; v.kOut = 1.0; }); await go('Vessel losses equal both ways (k 1.0 / 1.0)');
S((n) => { const v = n.nodes.find((x) => x.id === 'PS-D').vessel; v.kIn = 2.5; v.kOut = 0.5; });
S((n) => { n.settings.maxAdjust = 0.05; }); await go('Wave speed adjustment up to 5 %'); S((n) => { n.settings.maxAdjust = 0.005; });
S((n) => { n.settings.maxReaches = 400; }); await go('Coarse grid (about 400 reaches)'); S((n) => { n.settings.maxReaches = 60000; });
S((n) => { n.pumps.forEach((p) => { p.inertia = p.inertia * 0.5; }); }); await go('Inertia halved'); S((n) => { n.pumps.forEach((p) => { p.inertia = p.inertia * 2; }); });
S((n) => { n.nodes.find((x) => x.id === 'PS-D').vessel = undefined; }); await go('No vessel (air valve only)', 400, true);
S((n) => { n.nodes.find((x) => x.id === 'PS-D').vessel = { volume: 30, gasVolume: 15, n: 1.2, connDiameter: 0.4, kIn: 2.5, kOut: 0.5 }; n.pumps.forEach((p) => { p.inertia = 0.05; }); });
await ss.set_run_settings({ unsteady_friction: false });
await go('Check twin: pumps stop at once, quasi-steady friction', 400, true);
table(rows);
