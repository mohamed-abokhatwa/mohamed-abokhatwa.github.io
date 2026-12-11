# Writes the SurgeSpace Script console exercises for the surge articles (specs/surgespace/*.js).
# Each script is self-contained: it builds its model with the documented ss.* commands, runs, and ends with table().
import io, os
HERE = os.path.dirname(os.path.abspath(__file__))

REF = """// Reference main of the abokhatwa.com surge series: 12 km of DN800 ductile iron, 700 L/s, one pump.
await ss.new_model({ name: 'Reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1,
  duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });   // station outlet valve
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 3, max_pressure_m: 136 });
// Two load cases. INSTANT: the station stops at once and nothing passes it (the series' design case).
// TRIP: a real power failure; the pump runs down on its inertia and the flooded sump can feed the line through it.
const INSTANT = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }];
const TRIP = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }];
await ss.set_operations({ operations: INSTANT });
"""

RUN = """// Chainage of each pipe's start, walking out from the first node of the line (M0).
const chain = async () => { const m = await ss.get_model(); const d = { M0: 0 }; let more = true;
  while (more) { more = false; for (const p of m.pipes) if (d[p.from] !== undefined && d[p.to] === undefined) { d[p.to] = d[p.from] + p.length_m; more = true; } }
  return Object.fromEntries(m.pipes.map((p) => [p.id, d[p.from] ?? 0])); };
const run = async (label) => {
  const r = await ss.run_analysis({}); const off = await chain();
  return { case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value,
    at_km: +(((off[r.lowest_pressure_m.pipe] ?? 0) + r.lowest_pressure_m.chainage_m) / 1000).toFixed(2), cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres };
};
const rows = [];
"""

S = {}

S['ref-main'] = REF + RUN + """
rows.push(await run('Station stops at once'));
await ss.set_operations({ operations: TRIP });
rows.push(await run('Pump trip, 44 kg·m² rundown'));
table(rows);
"""

S['choosing-protection'] = REF + RUN + """
rows.push(await run('No protection'));
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
rows.push(await run('Vessel 20 m³, 3.5 m³ gas, K 2 out / 10 in'));
await ss.remove_device({ node: 'M0', device: 'vessel' });
await ss.add_device({ node: 'M0', device: 'relief', values: { set_head_m: 95, diameter_mm: 250 } });
rows.push(await run('Relief valve DN250 set at 95 m'));
await ss.remove_device({ node: 'M0', device: 'relief' });
// A flywheel only works through the pump's rundown, so it is tested with the real trip.
await ss.set_operations({ operations: TRIP });
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: 400 } });
rows.push(await run('Flywheel, 400 kg·m² in total (real trip)'));
table(rows);
"""

S['vessel-connection'] = REF + RUN + """
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400 } });
for (const [kOut, kIn, label] of [[0.5, 0.5, 'Free both ways'], [25, 25, 'Symmetric orifice'], [2, 5, 'Differential 1:2.5'],
                                  [2, 10, 'Differential 1:5'], [2, 20, 'Differential 1:10'], [2, 80, 'Over-throttled 1:40']]) {
  await ss.set_device({ node: 'M0', device: 'vessel', values: { k_out: kOut, k_in: kIn } });
  const r = await run(label);
  const v = (await ss.get_results({ what: 'summary' })).vessels[0];
  rows.push({ ...r, gas_max_m3: v.gas_max_m3 });
}
table(rows);
"""

S['vessel-types'] = REF + RUN + """
const pushV = async (label) => { const r = await run(label); const v = (await ss.get_results({ what: 'summary' })).vessels[0];
  rows.push({ ...r, gas_max_m3: v.gas_max_m3, emptied: v.emptied }); };
// The article's duty: 3.08 m³ of gas at the steady head. Air-over-water carries it in a 19.1 m³ shell.
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 19.1, gas_volume_m3: 3.08, connection_mm: 400, k_out: 2, k_in: 10 } });
await pushV('Air-over-water, 19.1 m³');
// Bladder: the empty shell is pre-charged, then squeezed to the steady head (isothermal, absolute heads).
const Hb = 10.33, Hs = 85.0 + Hb;
for (const [shell, pre] of [[28.4, 0], [23.2, 2.33], [23.2, 20]]) {
  const gas = shell * (pre + Hb) / Hs;
  await ss.set_device({ node: 'M0', device: 'vessel', values: { volume_m3: shell, gas_volume_m3: +gas.toFixed(2), bladder: true } });
  await pushV(`Bladder ${shell} m³, pre-charge ${pre} m`);
}
table(rows);
"""

S['one-way-tank'] = """// The one-way tank article's main: it climbs 30 m in the first 300 m (the knee), then runs level for 11.7 km.
await ss.new_model({ name: 'Knee main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'KNEE', chainage_m: 300, elevation_m: 30 },
                               { id: 'END', chainage_m: 12000, elevation_m: 30 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1,
  duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 3, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 },
  { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });     // the station stops at once
""" + RUN + """
const knee = async (label) => {
  const r = await run(label);
  const n = (await ss.get_results({ what: 'nodes', ids: ['KNEE'] }))[0];
  return { ...r, knee_min_m: n.min_pressure_m };
};
rows.push(await knee('No protection'));
// One-way tank at the knee: 14 m across, water 9 m above the pipe (SurgeSpace's default feed tank level).
await ss.add_device({ node: 'KNEE', device: 'feedTank', values: { diameter_m: 14, bottom_m: 34, top_m: 40, connection_mm: 400 } });
rows.push(await knee('One-way tank at the knee'));
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 37.8, gas_volume_m3: 15.9, connection_mm: 400, k_out: 2, k_in: 10 } });
rows.push(await knee('Tank + vessel 15.9 m³ gas'));
await ss.remove_device({ node: 'KNEE', device: 'feedTank' });
rows.push(await knee('Same vessel, no tank'));
table(rows);
"""

S['relief-valve'] = REF + RUN + """
const withEnd = async (label) => { const r = await run(label);
  const end = (await ss.get_results({ what: 'nodes', ids: ['M0'] }))[0];
  rows.push({ ...r, pump_end_max_m: end.max_pressure_m }); };
await withEnd('No protection');
await ss.add_device({ node: 'M0', device: 'relief', values: { set_head_m: 95, diameter_mm: 100 } });
for (const dn of [100, 150, 250]) {
  await ss.set_device({ node: 'M0', device: 'relief', values: { diameter_mm: dn } });
  await withEnd(`Relief DN${dn} set at 95 m`);
}
table(rows);
"""

S['flywheel'] = REF + RUN + """
await ss.set_operations({ operations: TRIP });               // the flywheel acts through the real rundown
for (const I of [25, 44, 100, 200, 300, 400]) {
  await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: I } });
  const r = await run(`${I} kg·m²`);
  const s = await ss.get_results({ what: 'summary' });
  rows.push({ ...r, pump_speed_low_pct: s.pumps[0].lowest_speed_pct });
}
table(rows);
"""

S['wave-speed'] = REF + RUN + """
const v0 = 0.70 / (Math.PI * 0.8 * 0.8 / 4);                      // 1.39 m/s
for (const a of [700, 850, 1050, 1200]) {
  await ss.set_properties({ type: 'pipe', ids: ['P-1'], values: { wavespeed_mps: a } });
  const r = await run(`a = ${a} m/s`);
  rows.push({ ...r, joukowsky_m: +(a * v0 / 9.81).toFixed(1), two_L_over_a_s: +(2 * 12000 / a).toFixed(1) });
}
table(rows);
"""

S['surge-vessel'] = REF + RUN + """
rows.push({ ...(await run('No protection')), gas_max_m3: '-', emptied: '-' });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
for (const gas of [2.0, 3.0, 3.5, 5.0]) {
  await ss.set_device({ node: 'M0', device: 'vessel', values: { gas_volume_m3: gas } });
  const r = await run(`20 m³ vessel, ${gas.toFixed(1)} m³ gas`);
  const v = (await ss.get_results({ what: 'summary' })).vessels[0];
  rows.push({ ...r, gas_max_m3: v.gas_max_m3, emptied: v.emptied });
}
table(rows);
// With the 14-day evaluation or a licence, let SurgeSpace find the smallest vessel itself:
// log(await ss.size_air_vessel({ node: 'M0' }));
"""

S['pre-charge'] = REF + RUN + """
// Worked example A: bladder vessel, fixed 25 m³ shell, free DN400 connection (K 0.5 both ways).
// Pre-charge = f x the absolute design minimum (3.0 m + 10.33 m = 13.33 m abs); isothermal charging to the steady head.
const Hb = 10.33, Hs = 85.0 + Hb, Pmin = 3.0 + Hb;
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 25, gas_volume_m3: 3.5, connection_mm: 400, k_out: 0.5, k_in: 0.5, bladder: true } });
for (const f of [0.7, 0.775, 0.9, 1.0, 1.5, 2.0, 2.5]) {
  const gas = 25 * f * Pmin / Hs;
  await ss.set_device({ node: 'M0', device: 'vessel', values: { gas_volume_m3: +gas.toFixed(3) } });
  const r = await run(`f = ${f}`);
  const v = (await ss.get_results({ what: 'summary' })).vessels[0];
  rows.push({ ...r, pre_charge_bar_g: +((f * Pmin - Hb) / 10.21).toFixed(2), gas_in_service_m3: +gas.toFixed(2), emptied: v.emptied });
}
table(rows);
"""

# ---------------- practice series s08-s19 ----------------
VESSEL = "await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });\n"

S['model-check'] = """// The reference main as it arrives from a GIS import: five short station pipes, a washout spool, a road crossing...
await ss.new_model({ name: 'Reference main, as imported' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
const L = [6.5, 11, 18.4, 2.4, 27.7, 486, 1212.5, 834.6, 3.2, 1560.2, 41, 922.8, 1407.3, 5.6, 2015, 1175.9, 2269.9];
const steel = [0, 1, 2, 3, 4, 10];                        // station pipework and the road crossing: a = 1,150 m/s
let s = 0; const pts = [{ id: 'M0', chainage_m: 0, elevation_m: 0 }];
L.forEach((l, k) => { s += l; pts.push({ chainage_m: s, elevation_m: 0 }); });
pts[pts.length - 1].id = 'END';
const line = await ss.build_line({ points: pts, diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
await ss.set_properties({ type: 'pipe', ids: steel.map((k) => line.pipes[k]), values: { wavespeed_mps: 1150 } });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
""" + VESSEL + """const rows = [];
for (const T of [90, 150]) {
  await ss.set_run_settings({ duration_s: T, min_pressure_m: 3, max_pressure_m: 136 });
  const r = await ss.run_analysis({});
  const geo = r.checks.find((c) => /geometry|adjust/i.test(c.title)) ?? { detail: 'exact' };
  rows.push({ run_s: T, time_step_s: r.run.time_step_s, max_m: r.highest_pressure_m.value, max_at_s: r.highest_pressure_m.time_s,
    min_m: r.lowest_pressure_m.value, geometry: geo.detail });
}
table(rows);
"""

S['pump-data'] = """// A 4 km main from the reference station: 700 L/s, HGL 85.0 m at the pump and 71.6 m at the end.
await ss.new_model({ name: '4 km main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.build_line({ points: [{ id: 'PS', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 4000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 71.6, x0: 0, y0: 0 });
// Leave the inertia out and SurgeSpace estimates it from the duty (Thorley): the first line of output.
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
log('Estimated inertia, kg·m²:', ps.inertia_kgm2_each);
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 3, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
const rows = [];
for (const quad of ['off', 'generic']) for (const I of [25, 44, 88]) {
  await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: I, four_quadrant: quad } });
  const r = await ss.run_analysis({});
  rows.push({ inertia_kgm2: I, four_quadrant: quad, min_m: r.lowest_pressure_m.value, at_km: +(r.lowest_pressure_m.chainage_m / 1000).toFixed(2),
    max_m: r.highest_pressure_m.value, reverse_flow: r.pumps[0].reverse_flow });
}
table(rows);
"""

S['pressure-limits'] = REF + """
// EN 805: PFA = the rating (PN16 -> 16 bar), EN 545 PN16 flanged parts: PMA = 20 bar in a surge, and no point below -0.8 bar.
const bar = (m) => +(m * 998.2 * 9.80665 / 1e5).toFixed(2);
const rows = [];
const judge = async (label) => {
  const r = await ss.run_analysis({});
  const hi = bar(r.highest_pressure_m.value), lo = bar(r.lowest_pressure_m.value);
  rows.push({ case: label, max_m: r.highest_pressure_m.value, max_bar: hi, vs_PFA_16: hi <= 16 ? 'within' : 'above',
    vs_PMA_20: hi <= 20 ? 'within' : 'above', min_m: r.lowest_pressure_m.value, min_bar: lo, vs_minus_0_8: lo >= -0.8 ? 'within' : 'beyond' });
};
await judge('No protection');
""" + VESSEL + """await judge('Vessel 20 m³, 3.5 m³ gas');
table(rows);
"""

S['report-profile'] = REF.replace("""await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],""",
"""// This article's profile: two high points, at 2.5 km and 7.2 km.
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'CH600', chainage_m: 600, elevation_m: 4 },
    { id: 'HP2500', chainage_m: 2500, elevation_m: 10 }, { id: 'LP4500', chainage_m: 4500, elevation_m: 3 },
    { id: 'HP7200', chainage_m: 7200, elevation_m: 12 }, { id: 'LP9000', chainage_m: 9000, elevation_m: 6 },
    { id: 'CH10800', chainage_m: 10800, elevation_m: 9 }, { id: 'END', chainage_m: 12000, elevation_m: 5 }],""").replace("end_water_level_m: 44.8","end_water_level_m: 44.8") + RUN + VESSEL + """
const at = async (label) => { const r = await run(label); const n = (await ss.get_results({ what: 'nodes', ids: ['M0'] }))[0];
  const hp = await ss.get_results({ what: 'nodes', ids: ['HP2500', 'HP7200'] });
  rows.push({ case: label, pump_end_min_m: n.min_pressure_m, line_min_m: r.min_m, at_km: r.at_km, hp2500_min_m: hp[0].min_pressure_m, hp7200_min_m: hp[1].min_pressure_m, max_m: r.max_m }); };
await at('Flat-line vessel: 3.5 m³ gas, 20 m³ shell');
await ss.set_device({ node: 'M0', device: 'vessel', values: { volume_m3: 30, gas_volume_m3: 7.0 } });
await at('Design vessel: 7.0 m³ gas, 30 m³ shell');
table(rows);
"""

S['field-test'] = """// The test main: 4 km of DN800, a = 1,000 m/s, one pump with 50 kg·m², a real trip. Loggers at the pump and at 2 km.
await ss.new_model({ name: 'Field test main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.build_line({ points: [{ id: 'PS', chainage_m: 0, elevation_m: 0 }, { id: 'MID', chainage_m: 2000, elevation_m: 0 }, { id: 'END', chainage_m: 4000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1000, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 71.6, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80, inertia_kgm2: 50 });
await ss.set_run_settings({ duration_s: 40, min_pressure_m: 3, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
// Calibration grid: the two inputs a test pins down, wave speed and inertia.
const rows = [];
for (const a of [950, 1000, 1050]) for (const I of [44, 50, 55]) {
  await ss.set_properties({ type: 'pipe', ids: ['P-1', 'P-2'], values: { wavespeed_mps: a } });
  await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: I } });
  const r = await ss.run_analysis({});
  const n = await ss.get_results({ what: 'nodes', ids: ['PS', 'MID'] });
  rows.push({ wave_speed: a, inertia: I, pump_min_m: n[0].min_pressure_m, mid_min_m: n[1].min_pressure_m, line_min_m: r.lowest_pressure_m.value,
    line_max_m: r.highest_pressure_m.value, four_L_over_a_s: +(16000 / a).toFixed(1) });
}
table(rows);
"""

S['sensitivity'] = REF + VESSEL + RUN + """
rows.push(await run('Base case'));
const one = async (label, apply, undo) => { await apply(); rows.push(await run(label)); await undo(); };
const pipe = (v) => ss.set_properties({ type: 'pipe', ids: ['P-1'], values: v });
const ves = (v) => ss.set_device({ node: 'M0', device: 'vessel', values: v });
await one('Wave speed 945 m/s (-10 %)', () => pipe({ wavespeed_mps: 945 }), () => pipe({ wavespeed_mps: 1050 }));
await one('Wave speed 1,155 m/s (+10 %)', () => pipe({ wavespeed_mps: 1155 }), () => pipe({ wavespeed_mps: 1050 }));
await one('Gas 3.15 m³ (-10 %)', () => ves({ gas_volume_m3: 3.15 }), () => ves({ gas_volume_m3: 3.5 }));
await one('Gas 3.85 m³ (+10 %)', () => ves({ gas_volume_m3: 3.85 }), () => ves({ gas_volume_m3: 3.5 }));
await one('Gas law n = 1.0', () => ves({ polytropic_n: 1.0 }), () => ves({ polytropic_n: 1.2 }));
await one('Gas law n = 1.4', () => ves({ polytropic_n: 1.4 }), () => ves({ polytropic_n: 1.2 }));
await one('Roughness 1.6 mm (less friction)', () => pipe({ roughness: 1.6 }), () => pipe({ roughness: 2.7 }));
await one('Roughness 4.2 mm (more friction)', () => pipe({ roughness: 4.2 }), () => pipe({ roughness: 2.7 }));
table(rows);
// With the evaluation or a licence: Analysis -> Uncertainty (worst case) runs wave speed +-10 %, stroke +-20 % and inertia +-15 % together.
"""

S['forces'] = """// Unbalanced axial force on short legs at each end of the reference main.
const legsAt = (L, at) => at.map((s) => ({ chainage_m: s, elevation_m: 0 }));
await ss.new_model({ name: 'Forces' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
const pts = legsAt(12000, [0, 50, 100, 200, 11800, 11900, 11950, 12000]);
pts[0].id = 'M0'; pts[pts.length - 1].id = 'VU';
const line = await ss.build_line({ points: pts, diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 12010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'END', kind: 'reservoir', x: 12060, y: 0, elevation_m: 0, water_level_m: 43.8 });
const end = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [end.id], values: { k_open: 10.1 } });          // 1.0 m loss at 1.39 m/s
await ss.add_pipe({ id: 'OUT', from: 'VD', to: 'END', diameter_mm: 800, length_m: 20, wavespeed_mps: 1050, roughness: 2.7 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 3, max_pressure_m: 136 });
const legs = { [line.pipes[0]]: '50 m leg at the pump', [line.pipes[line.pipes.length - 1]]: '50 m leg at the valve' };
// SurgeSpace takes forces from the saved animation frames, so keep each run just long enough for the front to cross the
// leg: the frames are then milliseconds apart and catch a pulse that lasts 48 ms.
const rows = [];
const forces = async (label, leg) => {
  await ss.run_analysis({});
  const f = (await ss.get_results({ what: 'forces', ids: [leg] }))[0];
  rows.push({ case: label, leg: legs[leg], max_force_kn: f.max_force_kn, at_s: f.at_s, surge_part_kn: f.surge_part_kn });
};
const atValve = line.pipes[line.pipes.length - 1], atPump = line.pipes[0];
await ss.set_run_settings({ duration_s: 2 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [end.id], start_s: 1, duration_s: 0.05 }] });
await forces('Far-end valve shut in 0.05 s', atValve);
await ss.set_run_settings({ duration_s: 7 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [end.id], start_s: 1, duration_s: 5 }] });
await forces('Far-end valve shut in 5 s', atValve);
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
await ss.set_run_settings({ duration_s: 4 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
await forces('Station stop with the vessel', atPump);
table(rows);
"""

S['boosters'] = """// Station 1 pumps 8 km into the suction of an in-line booster, which lifts the flow 10 km to a reservoir.
await ss.new_model({ name: 'Booster in series' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.build_line({ points: [{ id: 'A0', chainage_m: 0, elevation_m: 0 }, { id: 'S', chainage_m: 8000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss.build_line({ points: [{ id: 'B0', chainage_m: 0, elevation_m: 0 }, { id: 'R', chainage_m: 10000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 45.0, x0: 8100, y0: 0 });
const st1 = await ss.add_pump_station({ suction: 'SUMP', discharge: 'A0', count: 1, duty_flow_lps: 700, duty_head_m: 55, shutoff_head_m: 70, efficiency_pct: 80 });
const st2 = await ss.add_pump_station({ suction: 'S', discharge: 'B0', count: 1, duty_flow_lps: 700, duty_head_m: 45.3, shutoff_head_m: 60, efficiency_pct: 80 });
log('Inertia estimates, kg·m²:', st1.inertia_kgm2_each, st2.inertia_kgm2_each);
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 3, max_pressure_m: 136 });
const rows = [];
const go = async (label, targets) => {
  await ss.set_operations({ operations: [{ kind: 'pump_trip', targets, start_s: 1 }] });
  await ss.run_analysis({});
  const p = await ss.get_results({ what: 'pipes', ids: ['P-1', 'P-2'] });
  const s = (await ss.get_results({ what: 'nodes', ids: ['S'] }))[0];
  rows.push({ case: label, main1_min_m: p[0].min_pressure_m, main1_max_m: p[0].max_pressure_m, suction_min_m: s.min_pressure_m,
    suction_max_m: s.max_pressure_m, main2_min_m: p[1].min_pressure_m });
};
await go('Booster trips, station 1 runs on', st2.pumps);
await go('Station 1 trips, booster runs on', st1.pumps);
await go('Power failure at both', [...st1.pumps, ...st2.pumps]);
table(rows);
"""

S['network-detail'] = REF + VESSEL + RUN + """
rows.push(await run('Offtake left out'));
// The offtake at 6 km: split the main there and take 150 L/s as a fixed demand.
const mid = await ss.insert_on_pipe({ pipe: 'P-1', kind: 'junction', fraction: 0.5 });
await ss.set_properties({ type: 'node', ids: [mid.id], values: { demand_lps: 150 } });
rows.push(await run('Offtake as a fixed demand, 150 L/s'));
// The same offtake drawn as a 2 km DN400 branch to a tank.
await ss.set_properties({ type: 'node', ids: [mid.id], values: { demand_lps: 0 } });
await ss.add_node({ id: 'TANK', kind: 'reservoir', x: 6000, y: -2000, elevation_m: 0, water_level_m: 52.3 });
await ss.add_pipe({ id: 'BR', from: mid.id, to: 'TANK', diameter_mm: 400, length_m: 2000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 136 });
const br = await run('Offtake as a 2 km DN400 branch to a tank');
const q = (await ss.get_results({ what: 'pipes', ids: ['BR'] }))[0];
rows.push({ ...br, case: br.case + ` (${Math.round(q.steady_flow_lps ?? q.flow_lps ?? 0)} L/s)` });
await ss.delete_elements({ refs: [{ type: 'node', id: 'TANK' }] });
// No offtake, but a closed 1.5 km DN300 branch teed in at 3 km.
const tee = await ss.insert_on_pipe({ pipe: 'P-1', kind: 'junction', fraction: 0.5 });
await ss.add_node({ id: 'DEAD', kind: 'junction', x: 3000, y: -1500, elevation_m: 0 });
await ss.add_pipe({ id: 'DE', from: tee.id, to: 'DEAD', diameter_mm: 300, length_m: 1500, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 136 });
const de = await run('Closed 1.5 km DN300 branch at 3 km');
const d = (await ss.get_results({ what: 'nodes', ids: ['DEAD'] }))[0];
rows.push({ ...de, at_km: de.min_m === d.min_pressure_m ? 'branch end' : de.at_km, case: de.case + ` (dead end ${d.min_pressure_m} to ${d.max_pressure_m} m)` });
table(rows);
"""

S['air-valve-slam'] = REF.replace("""await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],""",
"""await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'CH600', chainage_m: 600, elevation_m: 4 },
    { id: 'HP2500', chainage_m: 2500, elevation_m: 10 }, { id: 'LP4500', chainage_m: 4500, elevation_m: 3 },
    { id: 'HP7200', chainage_m: 7200, elevation_m: 12 }, { id: 'LP9000', chainage_m: 9000, elevation_m: 6 },
    { id: 'CH10800', chainage_m: 10800, elevation_m: 9 }, { id: 'END', chainage_m: 12000, elevation_m: 5 }],""").replace("end_water_level_m: 44.8","end_water_level_m: 44.8") + """
// Joukowsky for a column stopped by a closing air valve at the end of a fill, a = 1,050 m/s:
log('Fill at 0.3 m/s:', +(1050 * 0.3 / 9.81).toFixed(1), 'm; at 2.0 m/s:', +(1050 * 2 / 9.81).toFixed(1), 'm');
const rows = [];
const go = async (label) => {
  const r = await ss.run_analysis({});
  const slam = r.slams.filter((s) => s.kind === 'airValve').sort((a, b) => b.surge_m - a.surge_m)[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, air_valve_slams: r.slams.filter((s) => s.kind === 'airValve').length,
    worst_slam_m: slam ? slam.surge_m : 0, air_in_litres: r.air_valves.reduce((t, a) => t + a.max_air_litres, 0) });
};
await go('No air valves');
for (const n of ['HP2500', 'HP7200']) await ss.add_device({ node: n, device: 'airValve', values: { type: 'double', inflow_mm: 200, outflow_mm: 200 } });
await go('Double air valves, DN200 out');
for (const n of ['HP2500', 'HP7200']) await ss.set_device({ node: n, device: 'airValve', values: { type: 'threeStage' } });
await go('Three-stage anti-slam air valves');
table(rows);
"""

S['start-stop'] = REF + """
// No protection. Controlled stops: the drive takes the pump to zero speed over a ramp; the station valve stays open.
const rows = [];
for (const T of [10, 20, 25, 30, 35, 40]) {
  await ss.set_operations({ operations: [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: T }] });
  const r = await ss.run_analysis({});
  rows.push({ case: `Stop, ${T} s ramp`, ramp_over_2L_a: +(T / (2 * 12000 / 1050)).toFixed(2), max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value,
    at_km: +(r.lowest_pressure_m.chainage_m / 1000).toFixed(2) });
}
for (const T of [5, 60]) {
  await ss.set_operations({ operations: [{ kind: 'pump_start', targets: ps.pumps, start_s: 1, duration_s: T }] });
  const r = await ss.run_analysis({});
  rows.push({ case: `Start, ${T} s ramp`, ramp_over_2L_a: +(T / (2 * 12000 / 1050)).toFixed(2), max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value,
    at_km: +(r.lowest_pressure_m.chainage_m / 1000).toFixed(2) });
}
table(rows);
"""

S['force-main'] = """// The article's force main: 3 km of PE100 SDR17 DN400 (353 mm bore), a = 270 m/s, 180 L/s to a manhole at 17.0 m.
await ss.new_model({ name: 'Wastewater force main' });
await ss.add_node({ id: 'WETWELL', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 2 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'CH300', chainage_m: 300, elevation_m: 6 },
    { id: 'HP1800', chainage_m: 1800, elevation_m: 12 }, { id: 'LP2400', chainage_m: 2400, elevation_m: 9 }, { id: 'MH', chainage_m: 3000, elevation_m: 16 }],
  diameter_mm: 353, wavespeed_mps: 270, roughness: 0.067, pressure_class_m: 102, material: 'PE100 SDR17', end_water_level_m: 17.0, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'WETWELL', discharge: 'PS', count: 1, duty_flow_lps: 180, duty_head_m: 36.98, efficiency_pct: 70, inertia_kgm2: 2.9 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 353 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 0, max_pressure_m: 102 });
const rows = [];
const off = { 'P-1': 0, 'P-2': 300, 'P-3': 1800, 'P-4': 2400 };      // where each pipe of the line starts, m
const run = async (label) => { const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value,
    at_km: +(((off[r.lowest_pressure_m.pipe] ?? 0) + r.lowest_pressure_m.chainage_m) / 1000).toFixed(2), cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres }); };
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
await run('Pump stops at once');
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
await run('Real rundown, 2.9 kg·m²');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: 29 } });
await run('Rundown with 29 kg·m²');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { inertia_kgm2: 2.9 } });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 12, gas_volume_m3: 4.26, connection_mm: 200, k_out: 0.5, k_in: 0.5 } });
await run('Vessel 12 m³, 4.26 m³ of gas');
table(rows);
"""

# ---------------- HAMMER articles and the April posts ----------------
S['workflow'] = REF + """
// 1 · Check the model before running: SurgeSpace's Model Health Check.
log((await ss.health_check({})).map((i) => i.level + ': ' + i.title).join('; '));
// 2 · Run long enough: at least 2L/a times a few round trips, and past the last peak.
const tla = 2 * 12000 / 1050;
log('2L/a =', tla.toFixed(1), 's; run 150 s =', (150 / tla).toFixed(1), 'times 2L/a');
""" + RUN + """
rows.push(await run('Base: station stops at once, no protection'));
""" + VESSEL + """rows.push(await run('Protected: vessel 20 m³, 3.5 m³ gas'));
// 3 · Keep the protected model as a case, so the base stays available to compare.
await ss.create_case({ name: 'Vessel 20 m3', notes: 'Pump trip with the series vessel' });
table(rows);
"""

S['scenarios'] = """// The article's 5 km DN800 main: 500 L/s, static lift 70 m, TDH 84 m, crossing a ridge at 2 km.
await ss.new_model({ name: '5 km pumping main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 0 });
await ss.build_line({ points: [{ id: 'PS', chainage_m: 0, elevation_m: 0 }, { id: 'RIDGE', chainage_m: 2000, elevation_m: 58 },
    { id: 'CH3500', chainage_m: 3500, elevation_m: 50 }, { id: 'RES', chainage_m: 5000, elevation_m: 66 }],
  diameter_mm: 800, wavespeed_mps: 1000, roughness: 12.5, pressure_class_m: 163, end_water_level_m: 70, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 500, duty_head_m: 84, efficiency_pct: 80 });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 0, max_pressure_m: 163 });
const rows = [];
const go = async (label, ops) => { await ss.set_operations({ operations: ops }); const r = await ss.run_analysis({});
  const ridge = (await ss.get_results({ what: 'nodes', ids: ['RIDGE'] }))[0];
  rows.push({ scenario: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, ridge_min_m: ridge.min_pressure_m,
    cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres }); };
await go('Power failure (pump trip)', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }]);
await go('Controlled stop, 30 s ramp', [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: 30 }]);
await go('Pump start, 10 s ramp', [{ kind: 'pump_start', targets: ps.pumps, start_s: 1, duration_s: 10 }]);
const ref = await ss.add_device({ node: 'PS', device: 'vessel', values: { volume_m3: 30, gas_volume_m3: 8, connection_mm: 400, k_out: 1, k_in: 5 } });
await go('Power failure with a 30 m³ vessel', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }]);
await ss.add_device({ node: 'RIDGE', device: 'airValve', values: { type: 'threeStage', inflow_mm: 200, outflow_mm: 200 } });
await go('Vessel + anti-slam air valve at the ridge', [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }]);
table(rows);
"""

S['valve-closure'] = """// The article's example: 2 km of DN900 steel, a = 1,000 m/s, 1.5 m/s, 8 bar at the valve; 2L/a = 4 s.
await ss.new_model({ name: 'Valve closure, 2 km DN900' });
await ss.add_node({ id: 'R1', kind: 'reservoir', x: 0, y: 0, elevation_m: 0, water_level_m: 85 });
await ss.add_node({ id: 'VU', kind: 'junction', x: 2000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 2010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'R2', kind: 'reservoir', x: 2030, y: 0, elevation_m: 0, water_level_m: 81.8 });
await ss.add_pipe({ id: 'MAIN', from: 'R1', to: 'VU', diameter_mm: 900, length_m: 2000, wavespeed_mps: 1000, roughness: 0.05, pressure_class_m: 163 });
await ss.add_pipe({ id: 'OUT', from: 'VD', to: 'R2', diameter_mm: 900, length_m: 20, wavespeed_mps: 1000, roughness: 0.05, pressure_class_m: 163 });
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 900 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 0.2, characteristic: 'butterfly' } });
await ss.set_run_settings({ duration_s: 250, min_pressure_m: 0, max_pressure_m: 163 });
const rows = [];
const go = async (label, op) => {
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, ...op }] });
  const r = await ss.run_analysis({});
  const n = (await ss.get_results({ what: 'nodes', ids: ['VU'] }))[0];
  const p = (await ss.get_results({ what: 'pipes', ids: ['MAIN'] }))[0];
  rows.push({ closure: label, velocity_mps: p.velocity_mps, steady_bar: +(n.steady_pressure_m * 0.0979).toFixed(2),
    max_bar: +(n.max_pressure_m * 0.0979).toFixed(2), line_min_m: r.lowest_pressure_m.value });
};
// A butterfly valve closed at a constant stroke rate: it hardly throttles until the last part of its travel.
for (const tc of [4, 20, 40, 80]) await go(`Butterfly, steady stroke, ${tc} s`, { duration_s: tc });
// Two-stage closure: 80 % of the stroke in 10 s, then the last 20 % over 70 s.
await go('Butterfly, two-stage, 10 s + 70 s', { curve: [[0, 1], [10, 0.2], [80, 0]] });
await go('Butterfly, two-stage, 5 s + 115 s', { curve: [[0, 1], [5, 0.2], [120, 0]] });
table(rows);
"""

S['control-valve'] = """// SurgeSpace's built-in gravity example: a reservoir feeds 1.24 km of DN600 through a line valve to a tank.
await ss.load_example({ id: 'gravity' });
const rows = [];
for (const law of ['area', 'gate', 'butterfly', 'globe']) for (const tc of [10, 30]) {
  await ss.set_properties({ type: 'valve', ids: ['LV'], values: { characteristic: law } });
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: ['LV'], start_s: 1, duration_s: tc }] });
  const r = await ss.run_analysis({});
  rows.push({ characteristic: law, closure_s: tc, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value });
}
table(rows);
"""

S['boundaries'] = REF + VESSEL + """
// The station stops with the series vessel at the pump; only the downstream end changes.
const rows = [];
const go = async (label) => { const r = await ss.run_analysis({}); const e = (await ss.get_results({ what: 'nodes', ids: ['END'] }))[0];
  rows.push({ downstream_end: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, end_min_m: e.min_pressure_m }); };
await go('Reservoir at 44.8 m');
// The end as a junction drawing a fixed 700 L/s: the town keeps drawing whatever the pressure.
await ss.set_properties({ type: 'node', ids: ['END'], values: { kind: 'junction' } });
await ss.set_properties({ type: 'node', ids: ['END'], values: { demand_lps: 700 } });
await go('Junction drawing a fixed 700 L/s');
// A tank whose level moves: an open standpipe at the end, with the 700 L/s drawn from it.
for (const d of [30, 5]) {
  await ss.add_device({ node: 'END', device: 'standpipe', values: { diameter_m: d, bottom_m: 30, top_m: 60, connection_mm: 800 } });
  await go(`Tank ${d} m diameter`);
  await ss.remove_device({ node: 'END', device: 'standpipe' });
}
// An inlet above the water: a non-return valve into a reservoir at the inlet level.
await ss.set_properties({ type: 'node', ids: ['END'], values: { demand_lps: 0 } });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 12040, y: 0, elevation_m: 0, water_level_m: 44.8 });
await ss.add_link({ kind: 'nrv', from: 'END', to: 'OUT', diameter_mm: 800 });
await go('Inlet above the water');
table(rows);
"""

S['field-data'] = """// SurgeSpace's built-in rising main (with its vessel and air valve): the numbers a SCADA alarm list is built from.
await ss.load_example({ id: 'rising' });
const r = await ss.run_analysis({});
log('Highest', r.highest_pressure_m.value, 'm; lowest', r.lowest_pressure_m.value, 'm; vessel gas',
  r.vessels.map((v) => v.gas_min_m3 + '–' + v.gas_max_m3 + ' m³').join(', '));
const n = await ss.get_results({ what: 'nodes' });
table(n.filter((x) => !['SUMP', 'TANK'].includes(x.id)).map((x) => ({ node: x.id, steady_m: x.steady_pressure_m,
  max_m: x.max_pressure_m, min_m: x.min_pressure_m, high_alarm_m: +(x.max_pressure_m * 1.05).toFixed(1), low_alarm_m: +Math.min(x.steady_pressure_m, x.min_pressure_m + 2).toFixed(1) })));
"""

S['air-plan'] = """// SurgeSpace's built-in rising main without protection: 5 km DN600, 500 L/s, a high point at 2.6 km, pumps trip.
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
"""

S['check-valve'] = """// Three pumps of 233.3 L/s in parallel, each with a DN400 discharge and a check valve, on the 12 km DN800 reference main.
await ss.new_model({ name: 'Three-pump station, check valve slam' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
// A 30 m header pipe is split off the main so the time step can follow a reversal that comes 0.3 s after a trip.
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'H30', chainage_m: 30, elevation_m: 0 }, { id: 'END', chainage_m: 12000, elevation_m: 0 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 3, duty_flow_lps: 233.3, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
// A 0.1 s stroke on the open station valve moves nothing but makes SurgeSpace take 5 ms steps.
const fine = { kind: 'valve_open', targets: [dv.id], start_s: 0.5, duration_s: 0.1 };
const rows = [];
const go = async (label, tripped, T) => {
  await ss.set_run_settings({ duration_s: T, min_pressure_m: 3, max_pressure_m: 136 });
  await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: tripped, start_s: 1 }, fine] });
  const r = await ss.run_analysis({});
  rows.push({ event: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, slams: r.slams.length, time_step_s: r.run.time_step_s });
};
await go('One pump trips, two run on', [ps.pumps[0]], 30);
await go('Power failure, no protection', ps.pumps, 150);
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: 3.5, connection_mm: 400, k_out: 2, k_in: 10 } });
await go('Power failure with the vessel', ps.pumps, 60);
table(rows);
// The swing valve of the article can be given to all three pumps with
//   await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_dynamic: '0.5:0.15, 1:0.25, 2:0.45, 5:0.9, 10:1.5, 20:2.4' } });
// The article's runs also take the valve bore as 400 mm; a pump's check valve bore cannot be set here yet
// (it defaults to 300 mm on this layout), so the slam figures from the console differ from the article's.
"""

S['risk'] = REF + """
// Concept-stage screening: the four numbers that put surge on the risk register before a model exists.
const A = Math.PI * 0.8 ** 2 / 4, v = 0.7 / A, a = 1050, L = 12000;
log('v =', v.toFixed(2), 'm/s; Joukowsky a·v/g =', (a * v / 9.81).toFixed(1), 'm; 2L/a =', (2 * L / a).toFixed(1), 's; steady head at the pump 85.0 m');
""" + RUN + """
rows.push(await run('Station stops at once, no protection'));
await ss.set_operations({ operations: TRIP });
rows.push(await run('Real pump trip, no protection'));
await ss.set_operations({ operations: INSTANT });
""" + VESSEL + """rows.push(await run('Station stop with the series vessel'));
table(rows);
"""

S['prv-zone'] = """// A PRV feeding a low-pressure zone: reservoir 150 m, 5 km DN600 main, PRV set at 50 m, 2 km DN500 zone (class 100 m),
// zone valve into a 43 m reservoir. The zone valve closes and the PRV keeps controlling (SurgeSpace's default: 3 s response).
await ss.new_model({ name: 'PRV zone' });
await ss.add_node({ id: 'R1', kind: 'reservoir', x: 0, y: 0, elevation_m: 0, water_level_m: 150 });
await ss.add_node({ id: 'U', kind: 'junction', x: 5000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'D', kind: 'junction', x: 5010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'Z', kind: 'junction', x: 7010, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'Z2', kind: 'junction', x: 7020, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'R2', kind: 'reservoir', x: 7040, y: 0, elevation_m: 0, water_level_m: 43 });
await ss.add_pipe({ id: 'MAIN', from: 'R1', to: 'U', diameter_mm: 600, length_m: 5000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 250 });
await ss.add_pipe({ id: 'ZONE', from: 'D', to: 'Z', diameter_mm: 500, length_m: 2000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 100 });
await ss.add_pipe({ id: 'TAIL', from: 'Z2', to: 'R2', diameter_mm: 500, length_m: 20, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 100 });
const prv = await ss.add_link({ kind: 'prv', from: 'U', to: 'D', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [prv.id], values: { set_point: 50 } });
const zv = await ss.add_link({ kind: 'lineValve', from: 'Z', to: 'Z2', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [zv.id], values: { k_open: 0.2, characteristic: 'area' } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: 0, max_pressure_m: 100 });
const rows = [];
const go = async (label, closure_s) => {
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [zv.id], start_s: 1, duration_s: closure_s }] });
  await ss.run_analysis({});
  const n = await ss.get_results({ what: 'nodes', ids: ['U', 'D', 'Z'] });
  const h = Object.fromEntries(n.map((x) => [x.id, x.max_pressure_m]));
  rows.push({ case: label, main_max_m: h.U, zone_max_m: Math.max(h.D, h.Z) });
};
await go('Zone valve closes in 5 s', 5);
await go('Zone valve closes in 60 s', 60);
// A relief valve where the flow stops, set above the PRV set point and below the zone class
for (const dn of [100, 150]) {
  await ss.add_device({ node: 'Z', device: 'relief', values: { set_head_m: 70, diameter_mm: dn } });
  await go(`60 s, relief valve DN${dn} at the zone valve, 70 m`, 60);
  await ss.remove_device({ node: 'Z', device: 'relief' });
}
table(rows);
"""

S['scada-air'] = REF + """
// A real power failure with the series vessel at the pump, for five air charges: the alarm band SCADA needs.
await ss.set_operations({ operations: TRIP });
const rows = [];
for (const g of [4.5, 3.5, 3.0, 2.5, 1.75]) {
  await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 20, gas_volume_m3: g, connection_mm: 400, k_out: 2, k_in: 10 } });
  const r = await ss.run_analysis({});
  rows.push({ air_m3: g, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value });
  await ss.remove_device({ node: 'M0', device: 'vessel' });
}
table(rows);
"""

S['colsep'] = REF + RUN + """
// Column separation: the station stops at once and the head at the pump falls to vapour. The collapse peak depends on the
// cavity model; here, on the friction model (Run Setup also holds the free gas fraction, 1e-7 by default).
rows.push(await run('Unsteady friction (default)'));
await ss.set_run_settings({ unsteady_friction: false });
rows.push(await run('Quasi-steady friction'));
await ss.set_run_settings({ unsteady_friction: true });
""" + VESSEL + """rows.push(await run('With the series vessel: no cavity'));
table(rows);
"""

GRAV = """// The article's gravity main: reservoir at 80 m, 8 km of DN700 ductile iron falling from 75 m to 30 m (a = 1,100 m/s),
// a DN700 butterfly valve at the end into a tank at 50 m. About 740 L/s; 2L/a = 14.5 s; class 160 m.
await ss.new_model({ name: 'Gravity main' });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 0, y: 0, elevation_m: 75, water_level_m: 80 });
const pts = [['J1', 2000, 60], ['J2', 4000, 45], ['J3', 6000, 38], ['VU', 8000, 30]];
for (const [id, x, z] of pts) await ss.add_node({ id, kind: 'junction', x, y: 0, elevation_m: z });
await ss.add_node({ id: 'VD', kind: 'junction', x: 8010, y: 0, elevation_m: 30 });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 8040, y: 0, elevation_m: 30, water_level_m: 50 });
let prev = 'RES'; let k = 1;
for (const [id] of pts) { await ss.add_pipe({ id: 'P' + k++, from: prev, to: id, diameter_mm: 700, length_m: 2000, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 160 }); prev = id; }
await ss.add_pipe({ id: 'TAIL', from: 'VD', to: 'OUT', diameter_mm: 700, length_m: 20, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 160 });
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 700 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 0.2, characteristic: 'butterfly' } });
await ss.set_run_settings({ duration_s: 300, min_pressure_m: 3, max_pressure_m: 160 });
const rows = [];
const close = async (label, op) => {
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, ...op }] });
  const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, cavity_l: r.vapour_cavity === 'none' ? 0 : r.vapour_cavity.litres });
};
"""

S['valve-gravity'] = GRAV + """
for (const T of [60, 120, 240]) await close(`Butterfly, linear stroke in ${T} s`, { duration_s: T, exponent: 1 });
// Two stages: 70 % of the stroke in 10 s, where the flow hardly changes, then the last 30 % slowly.
await close('Two stages, 10 s + 50 s', { curve: [[0, 1], [10, 0.3], [60, 0]] });
await close('Two stages, 10 s + 110 s', { curve: [[0, 1], [10, 0.3], [120, 0]] });
table(rows);
"""

SAVM = """// High-lift main for the SAV against relief article: 3 km of level DN500 ductile iron into a reservoir 125 m above
// the pumps (the short climb at the far end is left out, so the line stays out of vapour and only the upsurge is compared). The station stops at once (pump and outlet valve). Relief valves and SAVs at the pump end.
await ss.new_model({ name: 'High-lift main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'K', chainage_m: 1500, elevation_m: 0 }, { id: 'END', chainage_m: 3000, elevation_m: 0 }],
  diameter_mm: 500, wavespeed_mps: 1100, roughness: 0.1, pressure_class_m: 200, end_water_level_m: 125, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 200, duty_head_m: 125, shutoff_head_m: 150, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 500 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 3, max_pressure_m: 200 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
"""

S['sav-relief'] = SAVM + """const rows = [];
const run = async (label) => { const r = await ss.run_analysis({}); const n = (await ss.get_results({ what: 'nodes', ids: ['M0'] }))[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, pump_m: n.max_pressure_m, min_m: r.lowest_pressure_m.value }); };
await run('No protection');
await ss.add_device({ node: 'M0', device: 'relief', values: { set_head_m: 150, diameter_mm: 150 } });
await run('Relief valve DN150 set at 150 m');
await ss.remove_device({ node: 'M0', device: 'relief' });
// SAV: opens below 100 m, 2 s to open, held 10 s, closes in 30 s
await ss.add_device({ node: 'M0', device: 'anticipator', values: { low_set_m: 100, diameter_mm: 100, open_s: 2, hold_s: 10, close_s: 30 } });
for (const dn of [100, 150, 200]) { await ss.set_device({ node: 'M0', device: 'anticipator', values: { diameter_mm: dn } }); await run(`SAV DN${dn}, closing in 30 s`); }
await ss.set_device({ node: 'M0', device: 'anticipator', values: { diameter_mm: 150, close_s: 60 } });
await run('SAV DN150, closing in 60 s');
table(rows);
"""

TANKM = """// Surge tank article: a reservoir at 100 m feeds 4 km of DN1000 to a surge tank site (ground 60 m), then 500 m of
// DN1000 down to a throttling valve (ground 20 m) that burns most of the head, like a turbine, into a tank at 30 m.
// The valve closes in 10 s; flow falls about in step with its opening.
await ss.new_model({ name: 'Surge tank main' });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 0, y: 0, elevation_m: 95, water_level_m: 100 });
await ss.add_node({ id: 'T1', kind: 'junction', x: 2000, y: 0, elevation_m: 75 });
await ss.add_node({ id: 'ST', kind: 'junction', x: 4000, y: 0, elevation_m: 60 });
await ss.add_node({ id: 'VU', kind: 'junction', x: 4500, y: 0, elevation_m: 20 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 4510, y: 0, elevation_m: 20 });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 4530, y: 0, elevation_m: 20, water_level_m: 30 });
const P = (id, f, t, L) => ss.add_pipe({ id, from: f, to: t, diameter_mm: 1000, length_m: L, wavespeed_mps: 1000, roughness: 0.5, pressure_class_m: 160 });
await P('U1', 'RES', 'T1', 2000); await P('U2', 'T1', 'ST', 2000); await P('PEN', 'ST', 'VU', 500); await P('TAIL', 'VD', 'OUT', 20);
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 1000 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 280, characteristic: 'area' } });
await ss.set_run_settings({ duration_s: 1200, min_pressure_m: 3, max_pressure_m: 160 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, duration_s: 10, exponent: 1 }] });
"""

S['surge-tank'] = TANKM + """const rows = [];
const run = async (label) => { const r = await ss.run_analysis({});
  const ck = r.checks.find((c) => c.title.startsWith('Standpipe')); const lv = ck ? ck.detail.match(/([\\d.]+)\\D+([\\d.]+) m/) : null;
  const n = (await ss.get_results({ what: 'nodes', ids: ['VU'] }))[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, level_m: lv ? +lv[2] : '' }); };
await run('No surge tank');
await ss.add_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, bottom_m: 60, top_m: 115, connection_mm: 1000 } });
await run('Plain tank, 4 m diameter');
await ss.set_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 6 } });
await run('Plain tank, 6 m diameter');
await ss.set_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, riser_diameter_m: 1.2, port_area_m2: 0.1, riser_top_m: 115 } });
await run('Differential tank, 4 m, riser 1.2 m');
await ss.remove_device({ node: 'ST', device: 'standpipe' });
await ss.add_device({ node: 'ST', device: 'standpipe', values: { diameter_m: 4, bottom_m: 60, top_m: 115, connection_mm: 1000 } });
await ss.set_run_settings({ engine: 'rigid' });
await run('Plain tank, 4 m, rigid-column engine');
table(rows);
"""

PEM = """// PE article: 2 km of PE100 OD 500 SDR17 (bore 441.2 mm, wall 29.4 mm, PN10 = 100 m) from a reservoir at 60 m to a
// throttling valve that discharges into a tank at 50 m. The valve closes in 1 s (2L/a is about 13 s).
await ss.new_model({ name: 'PE gravity main' });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 0, y: 0, elevation_m: 0, water_level_m: 60 });
await ss.add_node({ id: 'MID', kind: 'junction', x: 1000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'VU', kind: 'junction', x: 2000, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'VD', kind: 'junction', x: 2005, y: 0, elevation_m: 0 });
await ss.add_node({ id: 'OUT', kind: 'reservoir', x: 2010, y: 0, elevation_m: 0, water_level_m: 50 });
const P = (id, f, t, L) => ss.add_pipe({ id, from: f, to: t, diameter_mm: 441.2, length_m: L, wavespeed_mps: 300, roughness: 0.007, pressure_class_m: 100 });
await P('P1', 'RES', 'MID', 1000); await P('P2', 'MID', 'VU', 1000); await P('T', 'VD', 'OUT', 5);
const v = await ss.add_link({ kind: 'lineValve', from: 'VU', to: 'VD', diameter_mm: 441.2 });
await ss.set_properties({ type: 'valve', ids: [v.id], values: { k_open: 50, characteristic: 'area' } });
await ss.set_properties({ type: 'pipe', ids: ['P1', 'P2'], values: { wall_mm: 29.4 } });
await ss.set_run_settings({ duration_s: 120, min_pressure_m: 0, max_pressure_m: 100 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [v.id], start_s: 1, duration_s: 1, exponent: 1 }] });
"""

S['pe-viscoelastic'] = PEM + """const rows = [];
const run = async (label, a, ve, uf) => {
  await ss.set_properties({ type: 'pipe', ids: ['P1', 'P2'], values: { wavespeed_mps: a, viscoelastic: ve } });
  await ss.set_run_settings({ unsteady_friction: uf });
  const r = await ss.run_analysis({});
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value }); };
await run('Elastic, a = 300 m/s', 300, '', false);
await run('Elastic, a = 228 m/s (long-term modulus)', 228, '', false);
await run('Elastic, a = 300 m/s, unsteady friction', 300, '', true);
await run('Viscoelastic, a = 300 m/s', 300, '0.05/0.05, 0.1/0.5, 0.15/5', false);
await run('Viscoelastic, creep doubled', 300, '0.1/0.05, 0.2/0.5, 0.3/5', false);
table(rows);
"""

GAM = """// Least-cost protection article: the reference main (12 km DN800 DI, 700 L/s, one pump, class 136 m) laid over a
// hilly profile with high points at 3 km and 8 km. The station stops at once (the series' design case).
await ss.new_model({ name: 'Hilly reference main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'HP1', chainage_m: 3000, elevation_m: 30 }, { id: 'LP1', chainage_m: 5500, elevation_m: 12 },
    { id: 'HP2', chainage_m: 8000, elevation_m: 38 }, { id: 'END', chainage_m: 12000, elevation_m: 25 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, end_water_level_m: 44.8, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 150, min_pressure_m: -5, max_pressure_m: 136 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }, { kind: 'valve_close', targets: [dv.id], start_s: 1, duration_s: 0.5 }] });
"""

S['least-cost-ga'] = GAM + """const rows = [];
const run = async (label) => { const r = await ss.run_analysis({}); const v = (await ss.get_results({ what: 'summary' })).vessels?.[0];
  rows.push({ case: label, max_m: r.highest_pressure_m.value, min_m: r.lowest_pressure_m.value, gas_m3: v ? v.gas_max_m3 : '' }); };
await run('No protection');
log(await ss.optimise_protection({ candidates: [{ node: 'M0', kind: 'vessel', options: [0, 10, 20, 30, 40, 60, 80] }, { node: 'HP1', kind: 'airValve', options: [0, 0.05, 0.1, 0.15, 0.2] }, { node: 'HP2', kind: 'airValve', options: [0, 0.05, 0.1, 0.15, 0.2] }] }));
await run('Genetic algorithm: 80 m³ vessel, 40 m³ gas, DN50 air valve at HP1');
await ss.remove_device({ node: 'HP1', device: 'airValve' });
await run('The same vessel without the air valve');
await ss.remove_device({ node: 'M0', device: 'vessel' });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 50, gas_volume_m3: 20, connection_mm: 400, k_in: 10, k_out: 2 } });
await run('Engineer: 50 m³ vessel, 20 m³ gas');
await ss.set_device({ node: 'M0', device: 'vessel', values: { gas_volume_m3: 25 } });
await run('50 m³ vessel, 25 m³ gas (half full, as the algorithm charges it)');
table(rows);
"""

RISERM = """// Tower article: one transfer stage of the 1,006 m tower. Two duty pumps in the basement lift 30 L/s each from a
// tank (level 2 m) through 50 m of horizontal header and a 250 m vertical riser of DN200 steel (a = 1,300 m/s,
// PN40 = 408 m) into a transfer tank whose water level is 252 m. Power fails: both pumps run down on their inertia
// behind their check valves.
await ss.new_model({ name: 'Tower transfer riser' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 0, water_level_m: 2 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -20, y: 0, elevation_m: 0 });
const pts = [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'B50', chainage_m: 50, elevation_m: 0 }];
for (const h of [50, 100, 150, 200, 225, 240]) pts.push({ id: 'R' + h, chainage_m: 50 + h, elevation_m: h });
pts.push({ id: 'TOP', chainage_m: 300, elevation_m: 250 });
await ss.build_line({ points: pts, diameter_mm: 200, wavespeed_mps: 1300, roughness: 0.05, pressure_class_m: 408, end_water_level_m: 252, x0: 0, y0: 0 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 2, duty_flow_lps: 30, duty_head_m: 256, shutoff_head_m: 300, efficiency_pct: 75 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 200 });
await ss.set_properties({ type: 'valve', ids: [dv.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 3, max_pressure_m: 408 });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }] });
"""

S['tower-riser'] = RISERM + """const rows = [];
const run = async (label) => { const r = await ss.run_analysis({}); const n = Object.fromEntries((await ss.get_results({ what: 'nodes' })).map((q) => [q.id, q]));
  rows.push({ case: label, max_m: n.M0.max_pressure_m, min_m: n.M0.min_pressure_m, top_min: n.R225.min_pressure_m }); };
await run('Power failure, ideal check valves');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'velocity', check_valve_reverse_velocity_mps: 0.5 } });
await run('Power failure, check valves closing at 0.5 m/s reverse');
await ss.set_properties({ type: 'pump', ids: ps.pumps, values: { check_valve_mode: 'ideal' } });
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 1, gas_volume_m3: 0.5, connection_mm: 150, k_in: 2.5, k_out: 0.5 } });
await run('Power failure, 1 m³ vessel');
await ss.remove_device({ node: 'M0', device: 'vessel' });
await ss.set_operations({ operations: [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: 30 }] });
await run('Normal stop, VFD ramp over 30 s');
table(rows);
"""

S['daily'] = """// The built-in town supply: works, two pumps, 3 km DN300 rising main with a 6 m3 vessel, 1,500 m3 elevated tank, a small town.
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
"""

LOOPM = """// Looped distribution network with a PRV into a low zone (my own layout). High zone: service reservoir at 125 m,
// 2.2 km DN300 ductile iron trunk to a PVC DN200 loop (ground 60-68 m). PRV (DN150, set 55 m) into a low zone:
// PVC DN150 loop on ground 20-25 m, a DN100 dead end to J (18 m). Class PN10 PVC = 100 m. A hydrant at H or J
// (20 L/s) closes; the PRV locked or acting; demands fixed or following pressure.
await ss.new_model({ name: 'Hillside town, PRV into the low zone' });
const N = (id, x, y, z) => ss.add_node({ id, kind: 'junction', x, y, elevation_m: z });
await ss.add_node({ id: 'R1', kind: 'reservoir', x: 0, y: 0, elevation_m: 120, water_level_m: 125 });
await N('A', 2200, 0, 65); await N('B', 3040, 0, 68); await N('C', 3040, -840, 62); await N('D', 2200, -840, 60);
await N('E', 2200, -850, 30); await N('F', 2200, -1270, 25); await N('G', 2830, -1270, 22); await N('H', 2830, -1900, 20); await N('I', 2200, -1900, 24);
await N('J', 3250, -1900, 18);
const P = (id, from, to, L, d, a, cls) => ss.add_pipe({ id, from, to, length_m: L, diameter_mm: d, wavespeed_mps: a, roughness: a > 500 ? 0.1 : 0.01, pressure_class_m: cls });
await P('TRUNK', 'R1', 'A', 2200, 300, 1100, 160);
await P('AB', 'A', 'B', 840, 200, 420, 100); await P('BC', 'B', 'C', 840, 200, 420, 100); await P('CD', 'C', 'D', 840, 200, 420, 100); await P('DA', 'D', 'A', 840, 200, 420, 100);
await P('EF', 'E', 'F', 420, 200, 420, 100);
await P('FG', 'F', 'G', 630, 150, 420, 100); await P('GH', 'G', 'H', 630, 150, 420, 100); await P('HI', 'H', 'I', 630, 150, 420, 100); await P('IF', 'I', 'F', 630, 150, 420, 100);
await P('HJ', 'H', 'J', 420, 100, 420, 100);
for (const [id, q] of [['A', 6], ['B', 8], ['C', 8], ['D', 6], ['F', 4], ['G', 5], ['H', 5], ['I', 4], ['J', 3]]) await ss.set_properties({ type: 'node', ids: [id], values: { demand_lps: q } });
const prv = await ss.add_link({ kind: 'prv', from: 'D', to: 'E', diameter_mm: 150 });
await ss.set_properties({ type: 'valve', ids: [prv.id], values: { set_point: 55 } });
// hydrants: a valve to the atmosphere (a reservoir at ground level), 20 L/s when open
const hyd = {};
for (const [at, z, x, y] of [['H', 20, 2900, -1950], ['J', 18, 3300, -1950], ['B', 68, 3100, 50]]) {
  await ss.add_node({ id: 'HY' + at, kind: 'reservoir', x, y, elevation_m: z, water_level_m: z });
  const v = await ss.add_link({ kind: 'lineValve', from: at, to: 'HY' + at, diameter_mm: 100 }); hyd[at] = v.id;
  await ss.set_properties({ type: 'valve', ids: [v.id], values: { characteristic: 'area', k_open: 1 } });
}
"""

S['loop'] = LOOPM + """// A new PRV keeps controlling during the transient (3 s response). One hydrant open at a time, closing linearly.
const open = async (at) => { for (const [k, v] of Object.entries(hyd)) await ss.set_properties({ type: 'valve', ids: [v], values: { opening: k === at ? 1 : 0, k_open: 150 } }); };
await ss.set_run_settings({ duration_s: 60, min_pressure_m: 0, max_pressure_m: 100 });
const rows = [];
const go = async (label, at, T) => { await open(at);
  await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [hyd[at]], start_s: 1, duration_s: T }] });
  await ss.run_analysis({}); const n = Object.fromEntries((await ss.get_results({ what: 'nodes' })).map((q) => [q.id, q]));
  rows.push({ case: label, low_max: Math.max(...'EFGHIJ'.split('').map((i) => n[i].max_pressure_m)), high_max: Math.max(...'ABCD'.split('').map((i) => n[i].max_pressure_m)) }); };
await go('Hydrant at H on the low-zone loop closes in 2 s', 'H', 2);
await go('Hydrant at the dead end J closes in 2 s', 'J', 2);
await go('Hydrant at J closes in 10 s', 'J', 10);
await go('Hydrant at B in the high zone closes in 2 s', 'B', 2);
table(rows);
"""

PERMM = """// SWRO train, permeate side (my own generic train): 116 L/s of permeate leaves the rack at 2 m and rises through 250 m
// of DN400 GRP (a = 450 m/s, class 100 m) to a product tank at 14 m with 4 m of water. When the HP pump trips the
// membranes stop producing within about 1 s (the feed pressure falls through the osmotic pressure); that is modelled as
// the permeate source closing linearly over 1 s.
await ss.new_model({ name: 'SWRO train, permeate line' });
await ss.add_node({ id: 'MEM', kind: 'reservoir', x: -30, y: 0, elevation_m: 2, water_level_m: 300 });
await ss.add_node({ id: 'PP', kind: 'junction', x: 0, y: 0, elevation_m: 2 });
await ss.add_node({ id: 'PO', kind: 'junction', x: 5, y: 0, elevation_m: 2 });
await ss.add_node({ id: 'PT', kind: 'reservoir', x: 255, y: 0, elevation_m: 14, water_level_m: 18 });
const src = await ss.add_link({ kind: 'lineValve', from: 'MEM', to: 'PP', diameter_mm: 300 });
await ss.set_properties({ type: 'valve', ids: [src.id], values: { k_open: 2060, characteristic: 'area' } });
const pc = await ss.add_link({ kind: 'lineValve', from: 'PP', to: 'PO', diameter_mm: 400 });
await ss.set_properties({ type: 'valve', ids: [pc.id], values: { k_open: 0.5 } });
await ss.add_pipe({ id: 'PERM', from: 'PO', to: 'PT', length_m: 250, diameter_mm: 400, wavespeed_mps: 450, roughness: 0.02, pressure_class_m: 100 });
await ss.set_run_settings({ duration_s: 30, min_pressure_m: -5, max_pressure_m: 100 });
await ss.set_operations({ operations: [{ kind: 'valve_close', targets: [src.id], start_s: 1, duration_s: 1 }] });
"""

S['swro'] = PERMM + """const rows = [];
const go = async (label) => { await ss.run_analysis({}); const n = Object.fromEntries((await ss.get_results({ what: 'nodes', ids: ['PP', 'PO'] })).map((q) => [q.id, q]));
  rows.push({ case: label, rack_max_bar: n.PP.max_pressure_m * 0.0979, rack_min_bar: n.PP.min_pressure_m * 0.0979, tank_side_max_bar: n.PO.max_pressure_m * 0.0979 }); };
await go('No protection');
await ss.set_properties({ type: 'valve', ids: [pc.id], values: { check_valve: true } });
await go('Check valve at the rack outlet');
await ss.add_device({ node: 'PP', device: 'airValve', values: { type: 'vacuumBreaker', inflow_mm: 50 } });
await go('Check valve and vacuum breaker on the rack side');
await ss.set_properties({ type: 'valve', ids: [pc.id], values: { check_valve: false } });
await go('Vacuum breaker alone');
table(rows);
"""

S['hydro'] = """// Hydropower load rejection on the built-in example: the wicket gates close in 5, 10, 20 and 40 s.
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
"""


S['drawings'] = """// Rising main built from its documents: the long section (chainage, pipe level) and the pump curve as read.
const LS = [[0,9],[500,16.5],[750,21.4],[1000,30],[1250,33.6],[1500,38],[1750,35.8],[2000,33],[2250,36.4],[2500,41.8],[2750,47.6],[3000,52.3],[3250,56.1],[3500,60],[3650,62.8],[3800,64],[3950,62.6],[4100,59.1],[4300,55.2],[4550,54.5],[4800,57],[5100,60.7],[5400,64.5],[5700,67.9],[6000,71.2],[6200,72]];
await ss.new_model({ name: 'Rising main from the documents' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -60, y: 0, elevation_m: 9, water_level_m: 12 });
await ss.build_line({ points: LS.map(([c, z], k) => ({ id: k === 0 ? 'PS-D' : k === LS.length - 1 ? 'TANK' : `CH${c}`, chainage_m: c, elevation_m: z })),
  diameter_mm: 504, wavespeed_mps: 1128, roughness: 0.1, pressure_class_m: 163, material: 'Ductile iron', end_water_level_m: 78, x0: 0, y0: 0 });
await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS-D', count: 2, duty_flow_lps: 150, duty_head_m: 88, curve: '0:111.8, 150:87.62, 200:70.44', inertia_kgm2: 11 });
await ss.add_device({ node: 'CH1500', device: 'airValve', values: { inflow_mm: 100 } });
await ss.add_device({ node: 'CH3800', device: 'airValve', values: { inflow_mm: 150 } });
await ss.set_operations({ operations: [{ kind: 'pump_trip', targets: ['PU-1', 'PU-2'], start_s: 1 }] });
const rows = [];
for (const dur of [50, 200]) {
  await ss.set_run_settings({ duration_s: dur, friction: 'DW' });
  const v = await ss.size_air_vessel({ node: 'PS-D' });
  await ss.add_device({ node: 'PS-D', device: 'vessel', values: { volume_m3: v.volume_m3, gas_volume_m3: v.gas_volume_m3, connection_mm: v.connection_mm } });
  await ss.set_run_settings({ duration_s: 200 });
  await ss.run_analysis({});
  const s = await ss.get_results({ what: 'summary' });
  rows.push({ case: `Vessel sized on a ${dur} s run`, volume_m3: v.volume_m3, lowest_over_200_s_m: s.lowest_pressure_m.value, at: s.lowest_pressure_m.pipe, cavity_l: s.vapour_cavity === 'none' ? 0 : s.vapour_cavity.litres });
  await ss.remove_device({ node: 'PS-D', device: 'vessel' });
}
table(rows);
"""

S['hammer'] = """// The pump trip on SurgeSpace's built-in rising main, for comparison with the same study in HAMMER.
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
"""

S['fieldguide'] = """// Field guide, Ten Costly Mistakes: the one pipeline (12 km DN800 ductile iron, 700 L/s, high points at 3 km and 8 km,
// an end valve before the delivery reservoir) through the transient mistakes. One pump with its check valve.
await ss.new_model({ name: 'Field guide main' });
await ss.add_node({ id: 'SUMP', kind: 'reservoir', x: -80, y: 0, elevation_m: 0, water_level_m: 5 });
await ss.add_node({ id: 'PS', kind: 'junction', x: -40, y: 0, elevation_m: 0 });
await ss.build_line({ points: [{ id: 'M0', chainage_m: 0, elevation_m: 0 }, { id: 'HP1', chainage_m: 3000, elevation_m: 30 }, { id: 'LP1', chainage_m: 5500, elevation_m: 12 },
    { id: 'HP2', chainage_m: 8000, elevation_m: 38 }, { id: 'VE', chainage_m: 12000, elevation_m: 25 }],
  diameter_mm: 800, wavespeed_mps: 1050, roughness: 2.7, pressure_class_m: 136, x0: 0, y0: 0 });
await ss.add_node({ id: 'RES', kind: 'reservoir', x: 12100, y: 0, elevation_m: 25, water_level_m: 44.8 });
const ev = await ss.add_link({ kind: 'lineValve', from: 'VE', to: 'RES', diameter_mm: 800 });
const ps = await ss.add_pump_station({ suction: 'SUMP', discharge: 'PS', count: 1, duty_flow_lps: 700, duty_head_m: 80, shutoff_head_m: 100, efficiency_pct: 80 });
const dv = await ss.add_link({ kind: 'lineValve', from: 'PS', to: 'M0', diameter_mm: 800 });
await ss.set_properties({ type: 'valve', ids: [dv.id, ev.id], values: { k_open: 0.2 } });
await ss.set_run_settings({ duration_s: 300, min_pressure_m: 3, max_pressure_m: 136 });
const TRIP = [{ kind: 'pump_trip', targets: ps.pumps, start_s: 1 }];
""" + RUN + """
const go = async (label, ops, dur = 300) => { await ss.set_operations({ operations: ops }); await ss.set_run_settings({ duration_s: dur }); rows.push(await run(label)); };
await go('Pump trip, unprotected', TRIP);
for (const n of ['HP1', 'HP2']) await ss.add_device({ node: n, device: 'airValve', values: { type: 'double', inflow_mm: 200, outflow_mm: 200 } });
await go('Air valves at both summits, DN200 in, DN200 out', TRIP);
for (const n of ['HP1', 'HP2']) await ss.set_device({ node: n, device: 'airValve', values: { outflow_mm: 50 } });
await go('Air valves at both summits, DN200 in, DN50 out', TRIP);
for (const n of ['HP1', 'HP2']) await ss.remove_device({ node: n, device: 'airValve' });
// Bladder vessel of 100 m3. The gas volumes are the ones each pre-charge gives at the running pressure
// (in the app, enter the pre-charge itself in the vessel editor).
await ss.add_device({ node: 'M0', device: 'vessel', values: { volume_m3: 100, gas_volume_m3: 49.62, connection_mm: 400, k_out: 0.5, k_in: 2.5, bladder: true } });
for (const [pre, gas] of [[20, 33.67], [35, 49.62], [50, 65.15], [80, 95.09]]) {
  await ss.set_device({ node: 'M0', device: 'vessel', values: { gas_volume_m3: gas } });
  await go(`Vessel 100 m3, pre-charge ${pre} m (gas ${gas} m3)`, TRIP);
}
await ss.remove_device({ node: 'M0', device: 'vessel' });
// Closing the end valve with the pump running: butterfly valve, 240 s stroke, then in two stages
await ss.set_properties({ type: 'valve', ids: [ev.id], values: { characteristic: 'butterfly' } });
await go('End valve, butterfly, 240 s', [{ kind: 'valve_close', targets: [ev.id], start_s: 1, duration_s: 240 }], 500);
await go('End valve, butterfly, 30 s to 15 %, then 210 s', [{ kind: 'valve_close', targets: [ev.id], start_s: 1, duration_s: 240, curve: [[0, 1], [30, 0.15], [240, 0]] }], 500);
// Controlled stops on the drive
for (const T of [30, 120]) await go(`Drive stop, ${T} s ramp`, [{ kind: 'pump_stop_ramp', targets: ps.pumps, start_s: 1, duration_s: T }]);
table(rows);
"""

if __name__ == '__main__':
    import sys
    only = sys.argv[1:]
    for k, v in S.items():
        if only and k not in only: continue
        io.open(os.path.join(HERE, k + '.js'), 'w', encoding='utf-8').write(v.strip() + '\n')
    print('wrote', len(only or S), 'scripts')
