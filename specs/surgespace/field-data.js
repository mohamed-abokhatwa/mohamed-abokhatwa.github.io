// SurgeSpace's built-in rising main (with its vessel and air valve): the numbers a SCADA alarm list is built from.
await ss.load_example({ id: 'rising' });
const r = await ss.run_analysis({});
log('Highest', r.highest_pressure_m.value, 'm; lowest', r.lowest_pressure_m.value, 'm; vessel gas',
  r.vessels.map((v) => v.gas_min_m3 + '–' + v.gas_max_m3 + ' m³').join(', '));
const n = await ss.get_results({ what: 'nodes' });
table(n.filter((x) => !['SUMP', 'TANK'].includes(x.id)).map((x) => ({ node: x.id, steady_m: x.steady_pressure_m,
  max_m: x.max_pressure_m, min_m: x.min_pressure_m, high_alarm_m: +(x.max_pressure_m * 1.05).toFixed(1), low_alarm_m: +Math.min(x.steady_pressure_m, x.min_pressure_m + 2).toFixed(1) })));
