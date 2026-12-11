// Rising main built from its documents: the long section (chainage, pipe level) and the pump curve as read.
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
