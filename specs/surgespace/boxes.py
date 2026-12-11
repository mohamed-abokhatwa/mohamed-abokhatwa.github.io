# -*- coding: utf-8 -*-
# The words around each "Run it in SurgeSpace" box. Numbers never go here: the table is read from
# specs/surgespace/results/<script>.json, which SurgeSpace itself printed (scripts/surgespace_run.ts).
# cols: (key in the script's table, column heading, decimals).

M = 'docs/manual.html'
T = 'docs/tutorials.html'
DOC_SURGE = (M + '#4-surge-analysis', 'Surge analysis')
DOC_ELEM = (M + '#3-elements', 'Elements and protection devices')
DOC_BUILD = (M + '#2-building-a-model', 'Building a model')
DOC_LIVE = (M + '#6-live-and-field-data', 'Live and field data')
DOC_REPORT = (M + '#7-reports-and-exchange', 'Reports and exchange')
DOC_API = ('docs/api.html', 'Script commands')
TUT1 = (T + '#1-pump-trip-on-a-rising-main-and-its-protection', 'Tutorial 1: pump trip and its protection')
TUT2 = (T + '#2-valve-closure-on-a-gravity-main', 'Tutorial 2: valve closure on a gravity main')
TUT3 = (T + '#3-daily-operation-and-a-surge-run-from-the-worst-hour', 'Tutorial 3: daily operation and the worst hour')
TUT4 = (T + '#4-gis-to-report-with-the-copilot', 'Tutorial 4: GIS to report')

CASE = ('case', 'Case', 0)
MAX = ('max_m', 'Highest (m)', 1)
MIN = ('min_m', 'Lowest (m)', 1)
AT = ('at_km', 'Lowest at (km)', 2)
CAV = ('cavity_l', 'Cavity (L)', 0)

REF_LEAD = ('The script builds the reference main of this series (12 km of DN800 ductile iron, 700 L/s, '
            'HGL 85.0 m at the pump and 44.8 m at delivery, 136 m allowable) with a station outlet valve, so the '
            'load case of the articles, a station that stops at once and passes nothing, can be run beside a real pump trip.')

BOXES = {

'pipeline-checklist': dict(
    script='fieldguide',
    lead=('The script builds the one pipeline of this guide (12 km of DN800 ductile iron, one pump with its non-return valve, an end valve before the delivery reservoir) '
          'and runs the transient mistakes one after the other: the unprotected trip, the two air valve sizes, the vessel at four pre-charges, the end valve closed in one and in two stages, and two drive stop ramps.'),
    steps=['Open SurgeSpace, then <strong>Tools &rarr; Script console&hellip;</strong>, paste the script and press <strong>Run</strong>. It takes a few seconds.',
           'The last run is left on screen. Open <strong>Results &rarr; Minimum pressure</strong> to see the envelope on the long section.',
           'To see one case on its own, delete the lines after it and run again; the graphs at M0, HP1 and HP2 show the histories of the figures above.'],
    cols=[CASE, MAX, MIN, AT, CAV],
    note=('Each row matches the guide. The vessel rows enter the gas volume that each pre-charge gives at the running pressure; in the vessel editor you can enter the pre-charge itself.'),
),

'choosing-surge-protection': dict(
    script='choosing-protection',
    lead=REF_LEAD + ' It then runs the four options of this article on the same pipe, one after the other.',
    steps=['Open SurgeSpace, then <strong>Tools &rarr; Script console&hellip;</strong>, paste the script and press <strong>Run</strong>. It takes a few seconds.',
           'The last run is left on screen. Open <strong>Results &rarr; Maximum pressure</strong> and <strong>Minimum pressure</strong> to see the envelopes on the drawing, and the <strong>Checks</strong> tab for the verdict against the 136 m class and the +3.0 m minimum.',
           'To keep every option as its own case, use <strong>Model &rarr; Cases&hellip;</strong>, then <strong>Analysis &rarr; Run all cases and compare</strong>.'],
    cols=[CASE, MAX, MIN, CAV],
    note=('The vessel and flywheel rows agree with the article: 116.9 m and +4.9 m against 119.2 m and +4.3 m for the vessel, +8.8 m against +9.3 m for the flywheel. '
          'The unprotected and relief-valve peaks come from cavity collapse, and SurgeSpace puts them at 153.9 m and 124.3 m, a little below the '
          '165&ndash;190 m and 127&ndash;143 m ranges of the article&rsquo;s two cavity models. The verdict does not change: only the vessel and the flywheel keep the line out of vapour.'),
    hammer='The same four runs are four scenarios on one base model: a hydropneumatic tank, a surge valve and the pump inertia are edited in alternatives, the pump in each scenario set to <em>Pump (shut down)</em>.',
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_SURGE, DOC_ELEM, TUT1],
),

'surge-vessel-type-selection': dict(
    script='vessel-types',
    lead=REF_LEAD + ' It gives the same gas duty, 3.08 m&sup3; at the steady head, to an air-over-water vessel and to bladder vessels, and then sets one bladder with too high a pre-charge.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the vessel at M0 and read its <strong>Properties</strong>: the bladder option, the shell volume and the gas volume the script computed from the pre-charge.',
           'Open <strong>Graphs</strong> on the vessel for gas volume and water level against time; a bladder vessel that empties shows the gas reaching the shell volume.'],
    cols=[CASE, MAX, MIN, ('gas_max_m3', 'Gas at most (m&sup3;)', 2), ('emptied', 'Emptied', 0)],
    note=('The first three rows carry the same gas and give the same protection: the bladder only costs shell volume. '
          'The gas expands to 15.35&ndash;15.64 m&sup3;, against 15.30 m&sup3; in the article. The last row is pre-charged at 20 m, above the minimum pressure: '
          'the bladder reaches the shell before the pressure falls that far and the line goes to vapour.'),
    hammer='A hydropneumatic tank with <em>Has Bladder?</em> set to true and its pre-charge entered as a pressure. Check whether the field asks for absolute or gauge pressure before you type it.',
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'surge-vessel-differential-orifice': dict(
    script='vessel-connection',
    lead=REF_LEAD + ' It then puts the 20 m&sup3; vessel with 3.5 m&sup3; of gas on a DN400 connection and runs the six connections of this article.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the vessel: <strong>k_out</strong> is the loss coefficient for flow leaving the vessel, <strong>k_in</strong> for flow returning, both on the DN400 connection velocity.',
           'For a non-return valve with a small bypass instead of an orifice, set the vessel inlet to <em>check valve with bypass</em> in <strong>Properties</strong>.'],
    cols=[CASE, MAX, MIN, ('gas_max_m3', 'Gas at most (m&sup3;)', 2)],
    note=('Every row matches the article within 2.3 m. SurgeSpace keeps the same order the article draws from it: the outflow loss sets the minimum (+4.9 m for every '
          'differential case, &minus;3.3 m for the symmetric orifice) and the inflow loss sets the maximum, from 125.2 m with a free connection down to 85.0 m when over-throttled.'),
    hammer='The hydropneumatic tank&rsquo;s <em>Minor loss coefficient (inflow)</em> and <em>(outflow)</em>, with the connection diameter as the reference area.',
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing'), ('minor-losses-k-factor', 'Minor losses (K)')],
    docs=[DOC_ELEM],
),

'one-way-surge-tank-design': dict(
    script='one-way-tank',
    lead=('The script builds this article&rsquo;s main: the reference pipe, the pump at level 0, climbing 30 m in its first 300 m to the knee and then level for 11.7 km to delivery at 44.8 m. '
          'The station stops at once. It runs the line bare, with a one-way tank at the knee, with the tank and the 15.9 m&sup3; vessel, and with the vessel alone.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'SurgeSpace starts a feed tank 9 m above the pipe; the article&rsquo;s tank is at 8 m. Change <strong>Initial level</strong> in the tank&rsquo;s <strong>Properties</strong> to try other levels.',
           'Open <strong>Graphs</strong> on the tank for its outflow and level: the volume it gives up is what you size the tank for.'],
    cols=[CASE, MAX, MIN, AT, ('knee_min_m', 'Knee lowest (m)', 1)],
    note=('With the tank and vessel together the line stays at +3.2 m or above, and the knee at +8.4 m, against the article&rsquo;s +3.0 m design minimum and its 8 m tank. '
          'The tank alone holds the knee but leaves the climb from the pump at vapour, and the collapse there makes the worst peak of all, 184.6 m in SurgeSpace (161.9 m in the article&rsquo;s model). '
          'The vessel alone, at this size, loses the knee. The pair is the design.'),
    hammer='A <em>One-Way Surge Tank</em> node at the knee with its initial level and the check valve on its outlet; size the tank volume from its outflow graph.',
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_ELEM],
),

'surge-relief-valve-sizing': dict(
    script='relief-valve',
    lead=REF_LEAD + ' It then fits relief valves of three sizes at the pump end, all set at 95 m.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the relief valve at M0: <strong>set_head_m</strong> is where it starts to open, <strong>diameter_mm</strong> sets its capacity at full lift.',
           'Look at the <strong>Minimum pressure</strong> view: whatever the size, the line still reaches vapour.'],
    cols=[CASE, ('pump_end_max_m', 'Pump end highest (m)', 1), MAX, MIN],
    note=('At the pump end SurgeSpace gives 96.6 m with DN250 and 99.2 m with DN150, against 96.3 m and 98.5 m in the article. Along the line the collapse peak stays at 124.3 m whatever the size, '
          'a little below the article&rsquo;s 127&ndash;143 m range, and the whole line still reaches vapour. A relief valve caps its own node and nothing else.'),
    hammer='A <em>Surge Valve</em> (pressure relief) node with its set pressure and a flow&ndash;pressure curve from the manufacturer.',
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM],
),

'pump-inertia-flywheel-surge': dict(
    script='flywheel',
    lead=REF_LEAD + ' Here the pump really trips and runs down on its inertia; the script steps the inertia from 25 to 400 kg&middot;m&sup2;.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'The pump&rsquo;s <strong>inertia_kgm2</strong> is pump plus motor plus flywheel. SurgeSpace estimates it from the duty when you leave it out: 44 kg&middot;m&sup2; for this 685 kW pump, the same Thorley value as the pump data article.',
           'Open <strong>Graphs</strong> on the pump for its speed against time: the rundown is the protection.'],
    cols=[CASE, MAX, MIN, AT, ('pump_speed_low_pct', 'Pump speed at end (%)', 0)],
    note=('With 400 kg&middot;m&sup2; SurgeSpace keeps the line at +8.8 m, against +9.3 m in the article (+7.3 m under its least favourable torque law). '
          'At 200 kg&middot;m&sup2; it gives &minus;2.4 m, inside the article&rsquo;s &minus;1.5 to &minus;4.0 m range. The trend is the same in both: below about 300 kg&middot;m&sup2; the flywheel does not do the job.'),
    hammer='The pump&rsquo;s <em>Inertia (Pump and Motor)</em> field with the transient type <em>Pump (shut down)</em>; HAMMER needs the specific speed too.',
    calcs=[('pump-power', 'Pump power'), ('pump-specific-speed', 'Specific speed')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'wave-speed-surge-analysis': dict(
    script='wave-speed',
    lead=REF_LEAD + ' It runs the station stop at four wave speeds and prints the Joukowsky head and 2L/a beside each.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'For a wave speed from the pipe itself use <strong>Tools &rarr; Catalogues &amp; wave speed calculator&hellip;</strong>: material, wall thickness and restraint give the Korteweg value, with the thick-wall correction.',
           'The <strong>Checks</strong> tab reports how far SurgeSpace adjusted each wave speed to fit the time step; here it is exact.'],
    cols=[CASE, ('joukowsky_m', 'a&middot;v/g (m)', 1), ('two_L_over_a_s', '2L/a (s)', 1), MAX, MIN],
    note=('The Joukowsky heads are the article&rsquo;s: 99.4 m at 700 m/s, 149.1 m at 1,050 m/s. The unprotected peak falls with the wave speed in both models, '
          'to 137.8 m at 700 m/s in SurgeSpace against 140&ndash;150 m in the article. At 1,200 m/s the collapse peak reaches 202.1 m, which is why the article tests both sides of the wave speed.'),
    hammer='<em>Wave Speed</em> on every pipe, or the Wave Speed Calculator on the pipe&rsquo;s material, diameter and wall; HAMMER then adjusts it to the time step and reports the change.',
    calcs=[('wave-speed', 'Wave speed'), ('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a')],
    docs=[DOC_BUILD, DOC_SURGE],
),

'surge-vessel': dict(
    script='surge-vessel',
    lead=REF_LEAD + ' It then fits the 20 m&sup3; vessel on a DN400 connection with K 2 out and 10 in, and runs four gas volumes.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the vessel and open <strong>Graphs</strong> for its gas volume against time: the largest value is the shell you need, plus a reserve of water.',
           'With the 14-day evaluation or a licence, <strong>Analysis &rarr; Size protection (vessel, air valves)&hellip;</strong> searches for the smallest vessel that meets the limits; the last line of the script does the same from the console.'],
    cols=[CASE, MAX, MIN, ('gas_max_m3', 'Gas at most (m&sup3;)', 2), ('emptied', 'Emptied', 0)],
    note=('With 3.5 m&sup3; of gas SurgeSpace gives +4.9 m and 116.9 m, against +4.3 m and 119.2 m in this article. 3.0 m&sup3; still meets +3.0 m (+3.2 m) and 2.0 m&sup3; does not. '
          'The gas expands to 16.38 m&sup3;, inside the 20 m&sup3; shell.'),
    hammer='A <em>Hydropneumatic Tank</em> at the pump discharge with its initial gas volume, the polytropic exponent and the inflow and outflow loss coefficients.',
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM, TUT1],
),

'pre-charge-pressure': dict(
    script='pre-charge',
    lead=REF_LEAD + ' It then reproduces worked example A: a bladder vessel with a fixed 25 m&sup3; shell on a free DN400 connection, at seven pre-charges.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'The script turns each pre-charge into the gas in service with Boyle&rsquo;s law on absolute heads, as section 2 explains. In <strong>Properties</strong> you can instead enter the pre-charge head of the bladder directly.',
           'Look at <strong>Emptied</strong>: at f = 2.5 the bladder reaches the shell and the line drops to vapour.'],
    cols=[CASE, ('pre_charge_bar_g', 'Pre-charge (bar g)', 2), ('gas_in_service_m3', 'Gas in service (m&sup3;)', 2), MAX, MIN, ('emptied', 'Emptied', 0)],
    note=('The gas volumes are the article&rsquo;s. SurgeSpace gives slightly better minima for the small cushions (+2.9 m at f = 0.775 against +1.1 m) and the same verdicts: '
          'below about f = 0.8 the shell misses +3.0 m, from 0.9 to 2.0 it meets both limits, and at 2.5 it empties.'),
    hammer='A hydropneumatic tank with a bladder: HAMMER takes the pre-charge as a pressure, and whether it is gauge or absolute is the first thing to check.',
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_ELEM],
),

}

# ---------------- practice series ----------------
BOXES.update({

'surge-model-time-step-convergence': dict(
    script='model-check',
    lead=('The script builds the reference main the way it arrives from a GIS import: 17 pipes, among them a 2.4 m flowmeter spool, a 3.2 m washout spool and a 41 m steel road crossing. '
          'It puts the series vessel at the pump, stops the station at once and runs the model for 90 s and for 150 s.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it. This one takes about a minute: the short pipes force a time step near 1 ms.',
           'Open the <strong>Checks</strong> tab. <em>Exact geometry</em> reports the largest wave-speed adjustment and how many very short pipes SurgeSpace turned into rigid columns, which is how it avoids the trap of section 2.',
           'Compare the two runs: the 90 s run stops before the peak.'],
    cols=[('run_s', 'Run (s)', 0), ('time_step_s', 'Time step (s)', 5), MAX, ('max_at_s', 'Peak at (s)', 1), MIN, ('geometry', 'Geometry check', 0)],
    note=('SurgeSpace chooses its own time step and keeps the adjustment to 0.44 %, so the 0.1 s and 0.05 s traps of this article do not arise. The run duration trap does: '
          'the 150 s run peaks at 117.1 m at 103 s, and a 90 s run reports no upsurge at all. The converged answer in this article is 119.3 m and +4.3 m; SurgeSpace gives 117.1 m and +4.8 m.'),
    hammer='<em>Transient Calculation Options</em>: leave the time step to HAMMER, read the wave speed adjustment report, and set the run duration from 2L/a and the time of the last peak.',
    calcs=[('pipeline-critical-time', 'Critical time 2L/a'), ('wave-speed', 'Wave speed')],
    docs=[DOC_SURGE, DOC_BUILD],
),

'pump-trip-data-inertia-specific-speed': dict(
    script='pump-data',
    lead=('The script builds the 4 km main from this article: the reference station, 700 L/s, HGL 85.0 m at the pump and 71.6 m at the end. '
          'It lets SurgeSpace estimate the inertia from the duty, then runs the trip at 25, 44 and 88 kg&middot;m&sup2;, with and without four-quadrant pump data.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'The first line of output is SurgeSpace&rsquo;s inertia estimate for the 685 kW, 1,480 rpm set.',
           'For a published Suter characteristic, select the pump and set <strong>Four-quadrant behaviour</strong> to <em>suter</em> in <strong>Properties</strong>, then paste the curve.'],
    cols=[('inertia_kgm2', 'Inertia (kg&middot;m&sup2;)', 0), ('four_quadrant', 'Four-quadrant', 0), MIN, AT, MAX],
    note=('SurgeSpace estimates 44.02 kg&middot;m&sup2;, the 44.0 of HAMMER&rsquo;s calculator. With it the lowest head is +1.7 m without four-quadrant data and +2.5 m with them, inside the '
          '&minus;0.3 to +3.2 m spread this article found across torque characteristics. 25 kg&middot;m&sup2; fails both ways and 88 passes both, as in the article.'),
    hammer='Pump <em>Inertia (Pump and Motor)</em>, <em>Specific Speed</em> and <em>Pump (shut down)</em>; HAMMER&rsquo;s inertia calculator gives the same 44.0 kg&middot;m&sup2;.',
    calcs=[('pump-specific-speed', 'Specific speed'), ('pump-power', 'Pump power')],
    docs=[DOC_ELEM],
),

'surge-envelope-pipe-pressure-limits': dict(
    script='pressure-limits',
    lead=REF_LEAD + ' It runs the station stop without protection and with the series vessel, converts the extremes to bar and checks them against the limits of section 2.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Set your own limits in <strong>Analysis &rarr; Run Setup&hellip;</strong>: the highest allowed pressure for the design checks, and the lowest. Each pipe also carries its own pressure class.',
           'The <strong>Maximum pressure</strong> and <strong>Minimum pressure</strong> views colour the drawing against those limits; the profile shows the envelope against the pipe.'],
    cols=[CASE, MAX, ('max_bar', 'Highest (bar)', 2), ('vs_PMA_20', 'PMA 20 bar', 0), MIN, ('min_bar', 'Lowest (bar)', 2), ('vs_minus_0_8', '&minus;0.8 bar', 0)],
    note=('The unprotected peak is 15.07 bar in SurgeSpace (the article&rsquo;s cavity models give 16.1&ndash;18.6 bar). Either way it sits under the 20 bar PMA. '
          'The verdict comes from the other side, as the article argues: &minus;0.99 bar, full vacuum, beyond the &minus;0.8 bar limit. The vessel clears both.'),
    hammer='The pressure envelope against the pipe&rsquo;s <em>Pressure (Maximum Allowable)</em> and <em>Pressure (Minimum Allowable)</em> set on each pipe.',
    calcs=[('pipe-pressure-class-check', 'Pipe pressure class check'), ('barlow-formula-pipe-pressure', 'Barlow pipe pressure')],
    docs=[DOC_SURGE],
),

'surge-study-report-review-checklist': dict(
    script='report-profile',
    lead=('The script builds the reference main on this article&rsquo;s undulating profile, with high points at 2.5 km and 7.2 km, and runs the station stop with the flat-line vessel and with the design vessel.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Open the profile: the envelope along the line is what the report must show, the pump-end history is not enough.',
           '<strong>Results &rarr; Detailed report&hellip;</strong> writes the report in English or Arabic, with the model basis, the profile, the envelopes, the device settings and the checks.'],
    cols=[CASE, ('pump_end_min_m', 'Pump end lowest (m)', 1), ('hp2500_min_m', 'At 2.5 km (m)', 1), ('hp7200_min_m', 'At 7.2 km (m)', 1), MAX],
    note=('The pump end stays at +4.9 m with the flat-line vessel (the article: +4.85 m), while both high points fall below atmospheric, to &minus;4.9 and &minus;4.6 m. '
          'The article&rsquo;s model puts the worst at 7.2 km (&minus;5.8 m); SurgeSpace at 2.5 km. The design vessel holds the line at +3.4 m (the article: +3.17 m).'),
    hammer='<em>Report Builder</em> plus profile graphs of the envelopes; tabulate the device settings yourself.',
    docs=[DOC_REPORT, DOC_SURGE],
),

'surge-model-field-validation': dict(
    script='field-test',
    lead=('The script builds the 4 km test main of this article (DN800, a = 1,000 m/s, one pump of 50 kg&middot;m&sup2; that really trips) with loggers at the pump and at 2 km, '
          'and runs the calibration grid: three wave speeds by three inertias.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'To compare with a logged trip, open <strong>Analysis &rarr; Live data and field data&hellip;</strong> and load the historian CSV: SurgeSpace overlays the record on the model and reports the fit.',
           'The period of the record gives the wave speed directly: 4L/a, as the last column shows.'],
    cols=[('wave_speed', 'a (m/s)', 0), ('inertia', 'I (kg&middot;m&sup2;)', 0), ('pump_min_m', 'Pump lowest (m)', 1), ('mid_min_m', '2 km lowest (m)', 1),
          ('line_min_m', 'Line lowest (m)', 1), ('line_max_m', 'Line highest (m)', 1), ('four_L_over_a_s', '4L/a (s)', 1)],
    note=('At the test&rsquo;s true values, 1,000 m/s and 50 kg&middot;m&sup2;, SurgeSpace gives +2.5 m and 134.5 m along the line against +2.65 m and 134.2 m in the article. '
          'The grid shows why the mid-line logger matters: the pump-end minimum barely moves with inertia (3.5&ndash;3.9 m), the 2 km minimum moves 2.6 m.'),
    hammer='Import the logger record as a <em>Transient Pressure Observed</em> data set and overlay it on the node history.',
    docs=[DOC_LIVE],
),

'surge-sensitivity-uncertainty': dict(
    script='sensitivity',
    lead=REF_LEAD + ' It runs the series vessel design, then moves one input at a time: wave speed, gas volume, gas law and friction.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'With the 14-day evaluation or a licence, <strong>Analysis &rarr; Uncertainty (worst case)</strong> varies wave speed &plusmn;10 %, valve stroke &plusmn;20 % and inertia &plusmn;15 % together and draws the spread of envelopes.',
           'Keep each variation as a case (<strong>Model &rarr; Cases&hellip;</strong>) to overlay them on the profile.'],
    cols=[CASE, MAX, MIN, AT],
    note=('The ranking matches the article: the gas law moves the minimum most (+8.1 m at n = 1.0, +1.6 m at n = 1.4, against +8.45 and +0.29 m in the article), '
          'then gas volume and friction; wave speed &plusmn;10 % moves the minimum by less than 0.5 m. A design with 1.9 m of margin at the base case fails +3.0 m on the gas law alone.'),
    hammer='Copy the scenario for each input and use <em>Scenario Comparison</em>; HAMMER has no built-in uncertainty run.',
    docs=[DOC_SURGE],
),

'transient-forces-pipe-supports': dict(
    script='forces',
    lead=('The script splits the reference main into 50 m legs at both ends, puts a valve 1 m of loss at the far end, and runs a fast and a slow closure of that valve and the station stop with the vessel. '
          'For each case it reads the largest unbalanced axial force on the leg.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           '<strong>get_results({ what: &apos;forces&apos; })</strong> lists, for every pipe, the largest unbalanced axial force, when it acts and how much of it is surge. Split the pipe at each bend and support so every straight leg is its own pipe.',
           'SurgeSpace computes the force from the saved animation frames. Keep the run just long enough for the front to cross the leg, as the script does, or a 48 ms pulse can fall between two frames.'],
    cols=[CASE, ('leg', 'Leg', 0), ('max_force_kn', 'Largest force (kN)', 1), ('at_s', 'At (s)', 2)],
    note=('A valve shut in 0.05 s loads the 50 m leg with 730 kN in SurgeSpace, against 733 kN in the article: the full Joukowsky head on the bore, &rho;gA&middot;a&middot;v/g. '
          'The slow closure and the protected trip depend on the valve law and the vessel model: 147 kN and 8 kN here, 81 kN and 17 kN in the article. Both models say the same thing: the support design case is the fast closure.'),
    hammer='Export the pressure history at both ends of each leg and compute &Delta;p&middot;A yourself; HAMMER does not report pipe forces directly.',
    calcs=[('thrust-block', 'Thrust block'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_SURGE],
),

'booster-stations-series-surge': dict(
    script='boosters',
    lead=('The script builds the two-station carrier of this article: station 1 lifts 700 L/s 8 km into the suction of an in-line booster, which lifts it 10 km to a reservoir at 45.0 m. '
          'SurgeSpace estimates both inertias from the duties, then runs the three power failures.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Each operation lists the pumps it trips; one operation per station, or one for both, gives the three cases. Keep them as cases and use <strong>Analysis &rarr; Run all cases and compare</strong>.',
           'To try the break tank, replace node S with a fixed-level source at 33.2 m and run again.'],
    cols=[CASE, ('main1_min_m', 'Main 1 lowest (m)', 1), ('main1_max_m', 'Main 1 highest (m)', 1), ('suction_min_m', 'Booster suction lowest (m)', 1), ('main2_min_m', 'Main 2 lowest (m)', 1)],
    note=('SurgeSpace estimates 26.07 and 19.91 kg&middot;m&sup2;, the article&rsquo;s 26.1 and 19.9. A booster trip lifts the suction main to 76.9 m (the article: 75.7 m); a station 1 trip with the booster running '
          'drains the suction main to vapour; a failure at both separates both mains. Same three outcomes in both models.'),
    hammer='Two pumps in one model, each with its own <em>Pump (shut down)</em> in the scenario; the in-line booster as a pump between two pipes.',
    docs=[DOC_ELEM, DOC_SURGE],
),

'transient-model-demands-network-detail': dict(
    script='network-detail',
    lead=REF_LEAD + ' With the series vessel, it adds an offtake at 6 km three ways, then replaces it with a closed branch.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'For demands that follow pressure during the surge, switch on pressure-dependent demands in <strong>Analysis &rarr; Run Setup&hellip;</strong>.',
           'The dead end shows best on the profile of the branch: set the profile route from the tee to DEAD.'],
    cols=[CASE, MAX, MIN, AT],
    note=('Every way of drawing the offtake changes the answer, as the article found. As a fixed demand it costs 1.5 m of margin (+3.4 m; the article +2.11 m), as a branch to a tank it helps a little. '
          'The closed branch is the trap: its dead end falls to &minus;6.7 m in SurgeSpace (vapour in the article) while the main looks healthy.'),
    hammer='Keep branches with storage or closed ends; replace small demands by <em>Pressure Dependent Demand</em> or emitters rather than fixed demands.',
    docs=[DOC_BUILD, DOC_SURGE],
),

'pipeline-filling-draining-restart-surge': dict(
    script='air-valve-slam',
    lead=('The script prints the Joukowsky rise for a column stopped by a closing air valve at two fill velocities, then builds the reference main on the undulating profile, '
          'stops the station at once and runs it with no air valves, with double air valves and with three-stage anti-slam valves at the two high points.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'The <strong>Checks</strong> tab lists every air valve slam with its time and the velocity stopped: the same closure that ends a fast fill.',
           'For the filling plan itself, <strong>plan_air_valves</strong> sizes each valve so the outflow at 14 kPa passes the filling flow.'],
    cols=[CASE, MAX, MIN, ('air_valve_slams', 'Air valve slams', 0), ('worst_slam_m', 'Worst slam (m)', 1), ('air_in_litres', 'Air drawn in (L)', 0)],
    note=('The fill numbers are the article&rsquo;s: 32.1 m at 0.3 m/s and 214.1 m at 2.0 m/s. In the trip, the valves admit about 10 m&sup3; of air and slam ten times as the pockets close; '
          'the three-stage valves only trim the worst slam. A filling rate is the control you have; the valve type is the second line of defence.'),
    hammer='<em>Air Valve</em> nodes with <em>Treat as Triple Acting?</em> and the transition volume; the fill itself is best checked with a rigid-column calculation.',
    calcs=[('air-valve-sizing', 'Air valve sizing'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM],
),

'pump-start-stop-vfd-ramp-surge': dict(
    script='start-stop',
    lead=REF_LEAD + ' Without protection, it stops the pump on drive ramps from 10 to 40 s and starts it on a 5 s and a 60 s ramp.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'A <em>pump_stop_ramp</em> takes the speed to zero over the ramp; <em>pump_start</em> starts from rest. For a real motor start, set the pump&rsquo;s <strong>Motor starter</strong> to DOL, star&ndash;delta or soft starter.',
           'For a drive holding a pressure, set <strong>Variable-speed drive</strong> on the pump: SurgeSpace finds the steady speed and keeps the controller running in the surge run.'],
    cols=[CASE, ('ramp_over_2L_a', 'Ramp / 2L/a', 2), MAX, MIN, AT],
    note=('The same thresholds as the article: a 10 s ramp still reaches vapour, 20 s gives &minus;4.9 m (&minus;5.0 m in the article), and the +3.0 m line is crossed between 30 and 35 s, '
          'where the article finds 31.2 s, about 1.4 times 2L/a. Starts stay near 102.5 m whatever the ramp.'),
    hammer='Pump transient type <em>Variable Speed/Pump Stop</em> with a speed pattern, or <em>Pump Start</em> with its ramp time.',
    calcs=[('pipeline-critical-time', 'Critical time 2L/a')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'wastewater-force-main-surge': dict(
    script='force-main',
    lead=('The script builds this article&rsquo;s force main: 3 km of PE100 SDR17 DN400 (353 mm bore), a = 270 m/s, 180 L/s from a wet well to a manhole at 17.0 m, '
          'with the high point at 1.8 km, and runs the four cases of the article.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'For the creep of the PE wall, set <strong>Viscoelastic creep</strong> on the pipe in <strong>Properties</strong> (with the wall thickness): it damps the surge after the first wave.',
           'Sewage air valves are double or three-stage valves on the high point; try one at HP1800.'],
    cols=[CASE, MAX, MIN, AT, CAV],
    note=('As in the article: a stop at once peaks at 53.6 m (54.5 m), the real 2.9 kg&middot;m&sup2; rundown changes nothing at the high point, ten times the inertia shrinks the cavity to a few litres but '
          'does not prevent it, and a vessel with 4.26 m&sup3; of gas holds the high point at atmospheric.'),
    hammer='Pipe wave speed from the PE wave speed calculator, the <em>Pump (shut down)</em> with the low inertia, and a hydropneumatic tank at the discharge.',
    calcs=[('wave-speed', 'Wave speed'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM],
),

# ---------------- HAMMER articles ----------------
'hammer-transient-simulation-workflow': dict(
    script='workflow',
    lead=REF_LEAD + ' It then walks through this article&rsquo;s workflow in SurgeSpace: health check, run duration from 2L/a, the base run, protection, and the result kept as a case.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'The same steps by hand: <strong>Analysis &rarr; Model Health Check&hellip;</strong>, <strong>Run Setup&hellip;</strong>, <strong>Model &rarr; Operations&hellip;</strong>, <strong>Analysis &rarr; Run surge</strong>.',
           'Animate the run (<strong>Results &rarr; Surge animation</strong>) and the waterfall view to see the wave that the envelope summarises.'],
    cols=[CASE, MAX, MIN, AT, CAV],
    note='Step for step the workflow maps across: the HAMMER pump shutdown is an operation, the transient options are the run setup, and the scenario is a case.',
    hammer='This article is the HAMMER version; the table above is the same study in SurgeSpace.',
    calcs=[('pipeline-critical-time', 'Critical time 2L/a'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_SURGE, TUT1],
),

'hammer-transient-tips': dict(
    script='air-plan',
    lead=('Question 1 of this article, reproduced: the script opens SurgeSpace&rsquo;s built-in rising main without protection, lets SurgeSpace plan its air valves by AWWA M51 practice, '
          'and runs the trip before and after; then with the protected version of the same main.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it. Built-in examples run on the free plan at any size.',
           'The first table is the air valve plan: where, why and what size. The second is the surge test.',
           'With the evaluation or a licence, <strong>plan_air_valves({ test: true })</strong> runs the test for you and turns the valves that slam into anti-slam valves.'],
    cols=[CASE, MAX, MIN, CAV, ('air_valves', 'Air valves', 0)],
    note=('Exactly the surprise of question 1: eight air valves placed by the book raise the peak from 99.1 m to over 200 m, because the pockets they admit close again. '
          'Anti-slam valves barely help here. SurgeSpace&rsquo;s protected version of the same main, a 30 m&sup3; vessel at the pump with one air valve, holds 75.5 m and &minus;0.4 m.'),
    hammer='The same check in HAMMER: run with and without the air valves and compare the envelopes, then look at the air volume graph of each valve.',
    calcs=[('air-valve-sizing', 'Air valve sizing')],
    docs=[DOC_ELEM],
),

'water-hammer-control-valve': dict(
    script='valve-closure',
    lead=('The script builds the example of section 7: 2 km of DN900 steel, a = 1,000 m/s, 1.5 m/s and 8 bar at a butterfly valve, and closes the valve at a steady stroke rate over 4 to 80 s, '
          'then in two stages.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'The valve&rsquo;s <strong>Characteristic</strong> (area, gate, globe, ball, butterfly, needle) sets how flow area follows the stroke. That, more than the stroke time, sets the surge.',
           'A stroke curve <em>[[t, stroke], &hellip;]</em> in the operation gives any closure, such as the two-stage closure of an actuator with two speeds.'],
    cols=[('closure', 'Closure', 0), ('steady_bar', 'Steady (bar)', 2), ('max_bar', 'Highest at the valve (bar)', 2), ('line_min_m', 'Line lowest (m)', 1)],
    note=('This table corrects the table of section 7 for a real valve. Michaud&rsquo;s formula assumes the velocity falls in step with time; a butterfly valve closed at a steady rate hardly throttles '
          'until the last part of its travel. In SurgeSpace a 40 s steady closure still reaches 14.0 bar (the formula gives 9.5), and 20 s separates the column; at 4 s the collapse of the cavity takes the valve to 30.2 bar, above the 23.0 bar of Joukowsky. '
          'A two-stage closure, most of the stroke fast and the last 20 % slow, holds 9.25 bar.'),
    hammer='A <em>Valve (with Linear Area Change)</em> or a TCV with a closure curve for the actual valve type; check the effective closure time, not the stroke time.',
    calcs=[('michaud-slow-closure-surge', 'Michaud slow closure'), ('pipeline-critical-time', 'Critical time 2L/a'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM, TUT2],
),

'surge-scenarios-pump-stations': dict(
    script='scenarios',
    lead=('The figures in this article are schematic. Here is the worked example computed: the 5 km DN800 main at 500 L/s, static lift 70 m and TDH 84 m, crossing a ridge at 2 km, '
          'with every scenario of the catalogue that applies to it.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Keep each scenario as a case (<strong>Model &rarr; Cases&hellip;</strong>) and use <strong>Analysis &rarr; Run all cases and compare</strong>: the governing case is the envelope of all of them.',
           'The ridge is a separate problem from the pump: look at its node in every case.'],
    cols=[('scenario', 'Scenario', 0), MAX, MIN, ('ridge_min_m', 'Ridge lowest (m)', 1), CAV],
    note=('Power failure governs, as the article argues: 169.6 m with the ridge at vapour. A 30 s controlled stop, three times 2L/a, still separates the column at the ridge. '
          'The vessel removes the upsurge but not the ridge cavity, and an air valve there holds the ridge at atmospheric at the cost of a higher peak, 134.8 m. The ridge needs its own design.'),
    hammer='One scenario per event, each with its own transient pump and valve settings, compared in <em>Scenario Comparison</em>.',
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a')],
    docs=[DOC_SURGE, TUT1],
),

# ---------------- April posts ----------------
'control-valve-transients-hammer': dict(
    script='prv-zone',
    lead=('The script builds the PRV zone of section 3 (5 km of DN600 from a 150 m reservoir, a PRV set at 50 m, 2 km of DN500 to the zone valve), '
          'closes the zone valve in 5 s and in 60 s, then adds a relief valve at the zone valve.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'A new PRV keeps controlling during the transient with a 3 s response. Select it and set <strong>During the transient</strong> to <em>Locked at its steady opening</em>, or change the response time, and run again.',
           'For the FCV case of section 2, open the reference main, add an <strong>fcv</strong> link at the reservoir inlet with a 600 L/s set point and the 20 m&sup3; vessel at the pump, and trip the pumps.'],
    cols=[CASE, ('main_max_m', 'Main, highest (m)', 1), ('zone_max_m', 'Zone, highest (m)', 1)],
    note=('The 60 s closure is barely better than the 5 s one: behind the PRV&rsquo;s throttle the zone valve only cuts the flow in the last 2 s of its stroke. '
          'The relief valve at the point where the flow stops keeps the zone inside its 100 m class.'),
    hammer='A TCV with a discharge coefficient curve against time, or a PRV with its transient setting; a surge relief valve at the zone valve.',
    calcs=[('michaud-slow-closure-surge', 'Michaud slow closure'), ('pipeline-critical-time', 'Critical time 2L/a'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM],
),

'boundary-conditions-reservoir-tank': dict(
    script='boundaries',
    lead=REF_LEAD + ' It stops the station with the series vessel at the pump and changes only the downstream end: a reservoir, a fixed demand, tanks of 30 m and 5 m and an inlet above the water.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'A storage tank node is held at the level of the chosen hour in the surge run; the open standpipe device is how a tank&rsquo;s level moves during the surge.',
           'Select the end node after each case and open its graph to see the pressure, and the tank level where there is one.'],
    cols=[('downstream_end', 'Downstream end', 0), MAX, MIN, ('end_min_m', 'End lowest (m)', 1)],
    note=('The 30 m tank gives the reservoir&rsquo;s answer; the 5 m tank lowers the peak because its level falls. '
          'The fixed demand and the inlet above the water both pull the far end of the main to vapour.'),
    hammer='A reservoir, or a tank with its real cross-section; a check valve into a reservoir for an inlet above the water.',
    calcs=[('storage-reservoir-volume', 'Storage reservoir volume'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM],
),

'transient-analysis-scada': dict(
    script='scada-air',
    lead=REF_LEAD + ' It trips the pump on a real power failure with the series vessel and five air charges, from too much air to half the design charge.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the vessel after a run and open its graph: the air volume during the trip is what the high-air limit is checked against.',
           'SurgeSpace&rsquo;s live data panel can read a historian export or live tags and set levels and pump states from them before a run.'],
    cols=[('air_m3', 'Air at steady pressure (m&sup3;)', 2), MAX, MIN],
    note='The low point falls below the 3 m criterion between 3.0 and 2.5 m&sup3; of air: that is where the low-air alarm on the vessel level belongs.',
    hammer='Run the vessel&rsquo;s initial gas volume as a sensitivity case; compare recorded trips with the transient results at the logger locations.',
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_ELEM],
),

'air-admission-networks': dict(
    script='air-plan',
    lead=('The script opens SurgeSpace&rsquo;s built-in rising main without protection, has SurgeSpace draw the AWWA M51 air valve plan, '
          'and runs the pump trip with each arrangement of this article, then with the vessel.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it. Built-in examples run on the free plan at any size.',
           'The first table is the plan: where, why and what size. The second is the surge test.',
           'Select any air valve to change its type or orifices, and use the valve&rsquo;s graph to see the air it holds during the trip.'],
    cols=[CASE, MAX, MIN, CAV, ('air_valves', 'Air valves', 0), ('air_in_litres', 'Air admitted (L)', 0)],
    note=('These are the default-model values of the table above; the article quotes collapse-governed peaks as ranges over two more model variants. '
          'The ranking does not change: one high-point valve that releases slowly beats eight valves that release fast, and only the vessel keeps the line out of vapour.'),
    hammer='Air valve nodes with their orifices and the triple-acting option; compare runs with and without the valves and plot the air volume at each.',
    calcs=[('air-valve-sizing', 'Air valve sizing')],
    docs=[DOC_ELEM],
),

'check-valve-hammer': dict(
    script='check-valve',
    lead=('The script builds the station of this article: three pumps of 233.3 L/s in parallel on the 12 km DN800 reference main, with a 30 m header pipe and 5 ms steps. '
          'It runs the three events of section 3 with ideal check valves; the end of the script shows how to give the pumps the swing valve&rsquo;s dynamic characteristic.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Run the <code>set_properties</code> line at the end of the script, or select each pump, open <strong>Properties</strong> and paste the curve as its non-return valve&rsquo;s dynamic characteristic. The article&rsquo;s runs take the valve bore as 400 mm, which cannot be set yet, so the console&rsquo;s reverse velocities differ somewhat from the article&rsquo;s.',
           'Run each event again. The <strong>Checks</strong> tab lists every slam with its time and the reverse velocity stopped; the pump graphs show the flow reversing.'],
    cols=[('event', 'Event', 0), MAX, MIN, ('slams', 'Slams', 0), ('time_step_s', 'Time step (s)', 4)],
    note=('With ideal valves there is no slam. With the swing curve SurgeSpace reports V<sub>R</sub> = 1.03 m/s for one pump of three, 0.15 m/s for the power failure '
          'and 1.62 m/s with the vessel, as in the charts above; with the vessel the line minimum falls from +5.0 m to +2.3 m.'),
    hammer='Each pump&rsquo;s check valve with its closing time; convert the curve to a delay of V<sub>R</sub>/(dV/dt) at the design deceleration where only a delay can be entered.',
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM],
),

'surge-analysis-risk': dict(
    script='risk',
    lead=REF_LEAD + ' It prints the concept-stage numbers (velocity, Joukowsky head, 2L/a), then runs the unprotected stop, the real trip and the protected design.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it. The whole study takes seconds.',
           'At concept stage, the <strong>New model wizard</strong> builds the line from a long section; the <strong>Autopilot</strong> runs a full first study from a description.',
           'Keep each step as a case so the risk register can point to it.'],
    cols=[CASE, MAX, MIN, AT, CAV],
    note=('A Joukowsky head of 149.1 m on a line that runs at 85.0 m says, before any model, that the downsurge reaches vapour. That alone is enough to put surge on the risk register on day one.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a'), ('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_SURGE, DOC_BUILD],
),

'column-separation-cavity-collapse': dict(
    script='colsep',
    lead=REF_LEAD + ' It runs the station stop three times: with SurgeSpace&rsquo;s default unsteady friction, with quasi-steady friction, and with the series vessel, which keeps the line out of vapour.',
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Press <strong>Play</strong> on the first run: the cavity shows as a bubble at the pump end, grows for about 50 s and closes. <strong>Results &rarr; Minimum pressure</strong> shows the vapour line along the main.',
           'To try the gas fraction, open <strong>Analysis &rarr; Run Setup</strong>, change <strong>Free gas fraction (cavity model)</strong> from 1e-7 to 1e-5 and run again: the peak moves to about 165 m.'],
    cols=[CASE, MAX, MIN, CAV],
    note=('The two unprotected rows differ by 9 m only through the friction model. The article&rsquo;s range of 154&ndash;190 m adds the gas fraction, the time step and a vapour cavity model; the vessel row does not move with any of them, because no cavity forms.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a'), ('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_SURGE, DOC_ELEM],
),

'valve-closure-gravity-main': dict(
    script='valve-gravity',
    lead=('The script builds the article&rsquo;s gravity main (a reservoir at 80 m, 8 km of DN700 ductile iron falling from 75 m to 30 m, '
          'a DN700 butterfly valve into a tank at 50 m, about 740 L/s) and closes the valve five ways: a linear stroke in 60, 120 and 240 s, and two two-stage stroke curves.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the valve and look at its <strong>Characteristic</strong> (gate, globe, ball, butterfly, needle, or the manufacturer&rsquo;s curve). Change it to <strong>gate</strong> and run again to see how much the curve matters.',
           'In the left pane, <strong>Operations</strong>, the valve closure takes a closure time and a law: linear, an exponent, or a <strong>stroke curve</strong> of time and stroke pairs, which is how a two-stage actuator is modelled.',
           'Tutorial 2 does the same on the built-in <strong>Gravity main &middot; valve closure</strong> example, and the Script console example runs four closure times in one go.'],
    cols=[CASE, MAX, MIN, CAV],
    note=('A lowest value of 5.0 m is the reservoir end of the line: nothing else falls that low. The two-stage closures are the only ones that keep the line out of vapour and under the 160 m class '
          'in less than four minutes.'),
    calcs=[('pipeline-critical-time', 'Critical time 2L/a'), ('water-hammer-joukowsky', 'Joukowsky surge'), ('michaud-slow-closure-surge', 'Michaud slow closure')],
    docs=[TUT2, DOC_SURGE],
),

'surge-anticipating-valve-vs-relief': dict(
    script='sav-relief',
    lead=('The script builds the article&rsquo;s high-lift main (3 km of DN500 ductile iron, 200 L/s, into a reservoir 125 m above the pumps, class 200 m) and stops the station at once: '
          'first with no protection, then with a relief valve at the pump end, then with surge anticipating valves of three sizes and two closing times.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'On the drawing, select the pump-end junction and open <strong>Protection devices</strong>: the anticipator has its low set, size, and opening, hold and closing times; the relief valve its set head and size.',
           'Press <strong>Play</strong> on the last run and watch the SAV open on the downsurge and close on its timer; the graph of the junction shows the cycles described in the article.'],
    cols=[CASE, MAX, ('pump_m', 'At the pump end (m)', 1), MIN],
    note=('The relief valve holds the pump end near its set head but leaves 200 m along the line; only the SAV brings the whole line down, and only at the right size and closing time. '
          'The clean-room code agrees within 0.5 m on every SAV row.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'surge-tank-differential-surge-tank': dict(
    script='surge-tank',
    lead=('The script builds the article&rsquo;s main: a reservoir at 100 m, 4 km of DN1000 to the surge tank site, 500 m of DN1000 down to a throttling valve that burns most of the head, '
          'and a tail into a tank at 30 m. It closes the valve in 10 s, first with no surge tank, then with plain tanks of two diameters, a differential tank, and the plain tank again on the rigid-column engine.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the junction ST and open <strong>Protection devices</strong>: the standpipe has its diameter, bottom, top and connection; the differential tank adds a riser diameter and a port area.',
           'Plot the standpipe level for 20 minutes: the slow mass oscillation of about 8.5 minutes is the event the tank is sized for.'],
    cols=[CASE, MAX, MIN, ('level_m', 'Highest tank level (m)', 2)],
    note=('Without the tank the closure drives the 500 m line to 260 m against a 160 m class, with vapour; with it the line stays below 92 m and the tank level rises 3.6 m above the reservoir. '
          'An independent rigid-column code gives the same tank levels within 0.05 m.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'hdpe-pvc-viscoelastic-surge': dict(
    script='pe-viscoelastic',
    lead=('The script builds the article&rsquo;s main: 2 km of PE100 OD 500 SDR17 (bore 441.2 mm, wall 29.4 mm, PN10) from a reservoir at 60 m to a valve that discharges into a tank at 50 m, '
          'and closes the valve in 1 s. It runs the pipe as elastic at two wave speeds, with unsteady friction, and as viscoelastic with two levels of creep.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select a pipe and look at <strong>Viscoelastic creep</strong> in its properties: the creep is given as J/&tau; pairs (J in 1/GPa, &tau; in s), and it needs the wall thickness.',
           'Plot the head at VU for the elastic and the viscoelastic runs: the first peak differs by almost 7 m, the swing after two minutes by half.'],
    cols=[CASE, MAX, MIN],
    note=('The creep lowers the first peak from 100.7 to 94.0 m and halves the swing after two minutes; unsteady friction alone changes almost nothing. '
          'An independent viscoelastic MOC code agrees within 0.5 m.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'least-cost-surge-protection-ga': dict(
    script='least-cost-ga',
    lead=('The script lays the reference main (12 km of DN800 ductile iron, 700 L/s, class 136 m) over a hilly profile with high points at 3 km and 8 km, stops the station at once, '
          'and asks the genetic algorithm for the least-cost vessel and air valves. It then runs the algorithm&rsquo;s design, the same design without its air valve, and the engineer&rsquo;s vessel.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it; the optimisation takes about ten seconds.',
           'The log shows the design, its relative cost and the number of surge runs it took. The vessel it places is charged half full of gas.',
           'Select M0 and open <strong>Protection devices</strong> to compare the two vessels: the gas charge, not the shell, decides the result.'],
    cols=[CASE, MAX, MIN, ('gas_m3', 'Largest gas volume (m³)', 1)],
    note=('The algorithm meets the limits with an 80 m³ vessel; the engineer&rsquo;s 50 m³ vessel with a 40 % gas charge meets them too, at about 30 % less relative cost. '
          'Charged half full, the 50 m³ vessel empties. An independent DVCM code agrees within 0.4 m on every vessel row.'),
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'tower-pumped-riser-surge': dict(
    script='tower-riser',
    lead=('The script builds one transfer stage of the 1,006 m tower: two pumps of 30 L/s in the basement, 50 m of header and a 250 m vertical riser of DN200 steel (PN40, 408 m) into a transfer tank. '
          'It cuts the power with ideal check valves and with check valves that close late, adds a 1 m&sup3; vessel, and stops the pumps on a 30 s VFD ramp.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Open the <strong>Checks</strong> tab after the late check valve run: SurgeSpace lists every closure of the check valve, the vapour cavity high in the riser and the reverse flow through the pumps.',
           'Run <strong>Uncertainty</strong> on that case to see how far the collapse peak moves with the time step, the friction model and the free gas.'],
    cols=[CASE, ('max_m', 'At the pumps, highest (m)', 1), ('min_m', 'At the pumps, lowest (m)', 1), ('top_min', '25 m below the tank, lowest (m)', 1)],
    note=('With ideal check valves the power failure stays inside the 408 m class; check valves that let the column reverse first drive the pumps above 1,000 m with vapour in the riser. '
          'A 1 m&sup3; vessel or a soft stop keeps the stage below 300 m.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'daily-operation-governing-hour': dict(
    script='daily',
    lead=('The script opens the built-in town supply, runs 48&nbsp;h of daily operation, sets the surge run to 150&nbsp;s and trips both pumps from the state the model is drawn in, with and without the vessel.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Open the Results dock, <strong>Daily operation</strong>, and move the time slider to 09:00 or 23:00; press <strong>Surge run from&hellip;</strong> for a new case with that hour&rsquo;s tank level, demands and pumps.',
           'Run the trip in each case and compare them in the <strong>Cases</strong> tab.'],
    cols=[CASE, ('pumps_max', 'Pumps, highest (m)', 1), ('hp_min', 'High point, lowest (m)', 1), ('line_max', 'Main, highest (m)', 1)],
    note=('The two-pump state is the example&rsquo;s starting point, not a state the normal day returns to; the article&rsquo;s sweep shows when one pump governs.'),
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing'), ('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM, DOC_SURGE],
),

'looped-network-prv-transients': dict(
    script='loop',
    lead=('The script builds the hillside town of this article: a gravity high zone, a PRV set at 55&nbsp;m into a looped low zone with a DN100 dead end, and three hydrants of about 20&nbsp;L/s. '
          'It closes them one at a time with the PRV acting, SurgeSpace&rsquo;s default.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Select the PRV and set <strong>During the transient</strong> to <em>Locked at its steady opening</em>, then run the hydrant at B again: the wave now passes into the low zone.',
           'Untick <strong>Demands follow pressure during the transient</strong> in the run settings and run the hydrant at H again to see the fixed-demand bound.'],
    cols=[CASE, ('low_max', 'Low zone, highest (m)', 1), ('high_max', 'High zone, highest (m)', 1)],
    note=('The dead end J is where the class is exceeded: a 2&nbsp;s closure there gives nearly the full Joukowsky rise in DN100.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge'), ('pipeline-critical-time', 'Critical time 2L/a')],
    docs=[DOC_ELEM],
),

'swro-hp-pump-trip-surge': dict(
    script='swro',
    lead=('The script builds the permeate line of section 4: 116&nbsp;L/s leaving the rack at 2&nbsp;m through 250&nbsp;m of DN400 GRP to a product tank, with production falling to zero over 1&nbsp;s. '
          'It runs the four arrangements and prints the permeate pressures in bar.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Open the <strong>Checks</strong> tab after the first run: SurgeSpace lists the vapour cavity at the permeate port and its collapse.',
           'For the feed side, build the HP pump and rack of section 1, set the liquid to <em>Sea water 20 &deg;C</em> and add a <strong>pump_start</strong> operation with a ramp; read the pressure at the rack in the graphs.'],
    cols=[CASE, ('rack_max_bar', 'At the rack, highest (bar)', 2), ('rack_min_bar', 'At the rack, lowest (bar)', 2), ('tank_side_max_bar', 'Tank side, highest (bar)', 2)],
    note=('Only the check valve with the vacuum breaker on the rack side keeps the permeate side at or below its running pressure.'),
    calcs=[('water-hammer-joukowsky', 'Joukowsky surge')],
    docs=[DOC_ELEM],
),

'hydropower-load-rejection-surge': dict(
    script='hydro',
    lead=('The script loads SurgeSpace&rsquo;s built-in hydropower plant and runs the full load rejection with the wicket gates closing in 5, 10, 20 and 40&nbsp;s. '
          'It prints the highest penstock pressure, the lowest pressure at the bend and the highest runner speed.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'For the surge shaft, set the duration to 900&nbsp;s, run the 10&nbsp;s case and plot the level of SHAFT in the graphs.',
           'To try a runner characteristic or a PI governor, select the turbine TU-1 and set them in its properties.'],
    cols=[CASE, ('penstock_max_m', 'Penstock, highest (m)', 1), ('bend_min_m', 'At the bend, lowest (m)', 1), ('speed_pct', 'Runner speed, highest (%)', 1)],
    note=('The 5&nbsp;s row ends in a cavity collapse, so its peak moves with the friction model; quote it as the range in section 2.'),
    calcs=[('michaud-slow-closure-surge', 'Michaud slow closure')],
    docs=[DOC_ELEM],
),

'drawings-to-surge-model': dict(
    script='drawings',
    lead=('The script builds the rising main of this article from its long section and pump curve as read, with the two air valves from the drawings, '
          'then sizes the air vessel on a 50&nbsp;s run and on a 200&nbsp;s run and tests each vessel over 200&nbsp;s.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'To build the same model from the documents instead, download the CSV at the end of the article and drop it in <strong>AI &rarr; Model from documents</strong>; spreadsheets are read without AI.',
           'Try the reading errors of section 4 by editing the points in the script: drop all but every fourth point, or change the tank level to 72.5&nbsp;m.'],
    cols=[CASE, ('volume_m3', 'Vessel (m&sup3;)', 1), ('lowest_over_200_s_m', 'Lowest over 200 s (m)', 1), ('cavity_l', 'Vapour cavity (L)', 0)],
    note=('The vessel sized on the short run leaves a vapour cavity; the run length has to cover the vessel&rsquo;s own swing.'),
    calcs=[('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_SURGE],
),

'surgespace-vs-hammer-pump-trip': dict(
    script='hammer',
    lead=('The script loads the built-in rising main and runs the pump trip for 60, 200 and 400&nbsp;s, then with the gas law exponent at 1.0, then without the vessel. '
          'It prints the lowest pressure at the pump discharge, at the high point and anywhere in the line, with the time of the line minimum.'),
    steps=['Paste the script in <strong>Tools &rarr; Script console&hellip;</strong> and run it.',
           'Open the graphs for PS-D and HP2600 and add the air volume of the air valve: the late minimum follows the last of the air leaving.',
           'Build the same main in HAMMER from the table in section 1 and compare the steady state first, then the rows below.'],
    cols=[CASE, ('pump_min_m', 'Pump discharge, lowest (m)', 1), ('high_point_min_m', 'High point, lowest (m)', 1), ('line_min_m', 'Line, lowest (m)', 1), ('at_s', 'at (s)', 0)],
    note=('The 60 and 200&nbsp;s runs stop before the air valve has vented its air and miss the lowest pressure.'),
    hammer='<em>Transient Calculation Options</em>: run duration in time, at least 400&nbsp;s here; Hydropneumatic Tank and Air Valve as in section 1.',
    calcs=[('pipeline-critical-time', 'Critical time 2L/a'), ('surge-vessel-sizing', 'Surge vessel sizing')],
    docs=[DOC_SURGE],
),

})
