"""pump-nameplate.html. Used by idea_pages.py."""
CSS = """
    .np-ex { border: 1px solid var(--border); background: transparent; color: var(--text-primary); min-height: 48px; padding: 0 20px; border-radius: var(--radius); font: 600 15px var(--font-body); cursor: pointer; } .np-ex:hover { border-color: var(--accent); }
    #npView { scroll-margin-top: 90px; margin-top: 48px; } .np-top { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.25fr); gap: 20px; align-items: stretch; }
    .np-plate { position: relative; border: 1px solid var(--border); border-radius: var(--radius); background: linear-gradient(100deg, var(--sheet-2), var(--sheet) 38%, var(--sheet-2) 74%, var(--sheet)); padding: 36px 34px 30px; } .np-plate::before, .np-plate::after { content: ''; position: absolute; left: 13px; right: 13px; height: 9px; background: radial-gradient(circle at 4.5px 4.5px, var(--border) 4px, transparent 4.5px) left/9px 9px no-repeat, radial-gradient(circle at 4.5px 4.5px, var(--border) 4px, transparent 4.5px) right/9px 9px no-repeat; } .np-plate::before { top: 13px; } .np-plate::after { bottom: 13px; }
    .np-tag b { display: block; font-family: var(--font-display); font-weight: 500; font-size: clamp(34px, 5vw, 52px); line-height: 1.05; letter-spacing: -.02em; overflow-wrap: anywhere; } .np-tag span { display: block; margin-top: 6px; color: var(--text-secondary); overflow-wrap: anywhere; }
    .np-plate dl, .np-res dl { margin: 22px 0 0; } .np-plate dl div, .np-res dl div { display: flex; justify-content: space-between; gap: 16px; padding: 9px 0; border-top: 1px solid var(--border); } .np-plate dt, .np-res dt { color: var(--text-secondary); font-size: 15px; } .np-plate dd, .np-res dd { margin: 0; font: 500 15px var(--font-mono); text-align: right; overflow-wrap: anywhere; }
    .np-chart, .np-trend { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 14px 12px; min-width: 0; } .np-chart p { font-size: 14px; margin: 6px 4px 0; } .ip svg.stamp-qr { display: block; width: 100%; height: auto; }
    .np-chart text, .np-trend text { font: 12px var(--font-mono); fill: var(--text-secondary); } .np-chart .lab { font: 600 14px var(--font-body); fill: var(--text-primary); } .np-chart .lab.dim { font-weight: 400; fill: var(--text-secondary); } .gr { stroke: var(--border-light); } .cv { fill: none; stroke: var(--accent); stroke-width: 2.4; } .duty { fill: var(--sheet); stroke: var(--text-secondary); stroke-width: 2; } .new { fill: var(--sheet); stroke: var(--accent); stroke-width: 2; } .now.ok { fill: var(--accent); } .now.look { fill: var(--fire); } .now.fix { fill: var(--danger); } .now.ask { fill: var(--text-secondary); } .gap { stroke-width: 3; stroke: var(--text-secondary); } .gap.look { stroke: var(--fire); } .gap.fix { stroke: var(--danger); } .l3 { stroke: var(--fire); stroke-dasharray: 5 4; } .l10 { stroke: var(--danger); stroke-dasharray: 5 4; }
    .np-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr)); gap: 18px 20px; align-items: end; } #npRows td { white-space: nowrap; } .np-form label { display: block; font-size: 15px; font-weight: 600; margin-bottom: 6px; } .np-form label small { font-weight: 400; font-size: 14px; color: var(--text-secondary); } .np-form input:not([type=checkbox]), .np-form select { width: 100%; box-sizing: border-box; min-height: 46px; padding: 8px 12px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 500 16px var(--font-mono); } .np-form input:disabled { opacity: .45; }
    .np-form .wide { grid-column: 1 / -1; } .np-check { display: flex !important; gap: 10px; align-items: flex-start; font-weight: 500 !important; } .np-check input { width: 20px; height: 20px; margin: 2px 0 0; accent-color: var(--accent); flex: none; } .np-two { display: grid; grid-template-columns: 1fr 104px; gap: 8px; } .np-msg { min-height: 1.5em; margin: 10px 0 0 !important; color: var(--danger) !important; }
    .np-res { margin-top: 26px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 24px 26px; } .np-res h3 { margin: 0 0 8px; font-family: var(--font-display); font-weight: 500; font-size: 32px; letter-spacing: -.02em; } .np-res p { margin: 0; max-width: 66ch; } .np-res.ok h3 { color: var(--accent); } .np-res.look h3 { color: var(--fire); } .np-res.fix h3 { color: var(--danger); } .np-res dl { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 270px), 1fr)); gap: 0 34px; } .np-res .ip-act { margin-top: 24px; }
    .np-stick { display: grid; grid-template-columns: 168px 1fr; gap: 20px; align-items: center; width: min(100%, 440px); box-sizing: border-box; border: 1px solid #1c2725; border-radius: var(--radius); background: #fff; color: #101817; padding: 14px 18px 14px 14px; } .ip .np-st b { display: block; color: #101817; font: 600 28px/1.1 var(--font-display); overflow-wrap: anywhere; } .np-st span, .np-st i, .np-st em { display: block; font: 400 14px/1.45 var(--font-body); overflow-wrap: anywhere; } .np-st i { font-family: var(--font-mono); font-size: 13px; } .np-st span { margin-bottom: 8px; } .np-st em { margin-top: 8px; font-weight: 600; }
    #npForm { margin-top: 56px; scroll-margin-top: 90px; border-top: 1px solid var(--border); } #npForm summary { cursor: pointer; padding: 22px 0; font-family: var(--font-display); font-weight: 500; font-size: 28px; letter-spacing: -.02em; } .np-more { margin-top: 26px; } .np-more h3 { font-size: 17px; margin: 0 0 4px; } .np-more > p { margin: 0 0 14px; font-size: 15px; }
    #npHist button[data-i] { border: 0; background: none; color: var(--accent-light); text-decoration: underline; cursor: pointer; font: 500 14px var(--font-body); padding: 6px 0; } body.scanned .np-intro { display: none; } body.scanned #npView { margin-top: 0; } #npExNote { margin: 0 0 14px; }
    @media (max-width: 860px) { .np-top { grid-template-columns: minmax(0, 1fr); } } @media (max-width: 720px) { .ip { padding-top: 110px; } .np-plate { padding: 32px 24px 28px; } .np-res { padding: 20px 18px; } .np-stick { grid-template-columns: 128px 1fr; gap: 14px; } .ip .np-st b { font-size: 22px; } }
    @media print { body * { visibility: hidden; } .np-stick, .np-stick * { visibility: visible; } .np-stick { position: fixed; left: 10mm; top: 10mm; width: 90mm; grid-template-columns: 34mm 1fr; } }
"""
def page(shell):
    fld = lambda i, l, small='', extra='': '<div><label for="%s">%s%s</label><input id="%s" inputmode="decimal" autocomplete="off"%s></div>' % (i, l, ' <small>%s</small>' % small if small else '', i, extra)
    txt = lambda i, l, small='', n=40: '<div><label for="%s">%s%s</label><input id="%s" type="text" maxlength="%d" autocomplete="off"></div>' % (i, l, ' <small>%s</small>' % small if small else '', i, n)
    main = """
  <div class="np-intro">
  <h1>The Living Nameplate</h1>
  <p class="lead">Make a QR sticker for a real pump. Anyone who scans it sees what the pump should do, types the two gauges, and learns if it is wearing out. No app and no account.</p>
  <div class="ip-act"><a class="ip-btn" href="#npForm" id="npGo">Make a sticker</a><button type="button" class="np-ex" id="npEx">See an example</button></div>
  </div>
  <section id="npView" hidden aria-label="The pump">
    <p id="npExNote" class="ip-note" hidden>This is a made-up pump with made-up readings.</p>
    <div class="np-top"><div class="np-plate" id="npPlate"></div><div class="np-chart" id="npChart"></div></div>
    <h2>Today&rsquo;s reading</h2>
    <form id="npRead" class="np-form">
      """ + fld('npPs', 'Suction gauge', 'bar') + fld('npPd', 'Discharge gauge', 'bar') + fld('npQ', 'Flow', '<span id="npQU">L/s</span>') + fld('npKw', 'Power at the motor', 'kW, optional') + fld('npN', 'Speed', 'rpm, if it has a drive') + fld('npHrs', 'Hours a year', 'optional') + fld('npPr', 'Price of a kWh', 'optional') + """
      <div class="wide"><label class="np-check"><input type="checkbox" id="npClosed"><span>No flow meter: I closed the discharge valve for this reading</span></label>
      <p class="ip-note" id="npWarn" hidden style="margin-top:10px">Only for a centrifugal pump with radial flow, and only if the maker allows it. Read the gauges within 30 seconds and open the valve again. A pump with no flow heats up fast.</p></div>
      <div class="wide"><button class="ip-btn" type="submit">Check the pump</button><p class="np-msg" id="npRMsg" role="alert"></p></div>
    </form>
    <div id="npRes" class="np-res" role="status" hidden></div>
    <div id="npHist" hidden><h2>Head lost over time</h2><div class="np-trend" id="npTrend"></div><div class="ip-scroll"><table><thead><tr><th>Date</th><th>Flow</th><th>Head</th><th>Lost</th><th></th></tr></thead><tbody id="npRows"></tbody></table></div><div class="ip-act"><button type="button" class="np-ex" id="npCsv">Download the readings</button><p class="ip-note">They are saved on this device only. Another phone will not see them.</p></div></div>
    <h2>The sticker</h2>
    <div class="np-stick" id="npStick"></div>
    <div class="ip-act"><button type="button" class="ip-btn" id="npPrint">Print it</button><button type="button" class="np-ex" id="npCopy">Copy the link</button><button type="button" class="np-ex" id="npEdit">Change the plate</button></div>
  </section>
  <details id="npForm" open><summary>The plate of your pump</summary>
    <form id="npMake">
      <div class="np-form">
      """ + txt('nfTag', 'Tag', '', 24) + txt('nfPlace', 'Place', 'optional') + """
      <div><label for="nfQ">Duty flow</label><div class="np-two"><input id="nfQ" inputmode="decimal" autocomplete="off"><select id="nfU" aria-label="Unit of flow"><option value="ls">L/s</option><option value="m3h">m&sup3;/h</option></select></div></div>
      """ + fld('nfH', 'Duty head', 'm') + fld('nfN', 'Speed', 'rpm') + fld('nfHs', 'Head at zero flow', 'm, from the curve') + fld('nfE', 'Pump efficiency', '%') + """
      </div>
      <div class="np-more"><h3>For a better answer</h3><p>You can leave these empty.</p><div class="np-form">
      """ + fld('nfEm', 'Motor efficiency', '%') + fld('nfDs', 'Pipe at suction gauge', 'mm') + fld('nfDd', 'Pipe at discharge gauge', 'mm') + fld('nfDz', 'Discharge gauge higher by', 'm') + txt('nfMaker', 'Maker') + txt('nfSn', 'Serial number') + """
      </div></div>
      <p class="np-msg" id="nfMsg" role="alert"></p>
      <button class="ip-btn" type="submit" style="margin-top:8px">Make the sticker</button>
    </form>
  </details>
  <h2>How it decides</h2>
  <ul>
    <li>It turns the two gauges into head, and compares it with the head of the new pump at the same flow and speed.</li>
    <li>Up to 3 % lost is healthy. From 3 to 10 % is worth watching. Above 10 % it asks for a service. These are my limits for site gauges. They are not from a standard.</li>
    <li>With the power it also works out the efficiency, and the energy you pay for because of wear.</li>
    <li>A worn gauge looks the same as a worn pump, so check the gauge first.</li>
    <li>The plate is written inside the QR code. Nothing is stored on this site, and the sticker cannot be changed after printing.</li>
  </ul>
  <script src="stamp.js?v=1"></script>
  <script src="pump-nameplate-core.js?v=1"></script>
  <script src="pump-nameplate.js?v=1"></script>
"""
    return shell('pump-nameplate.html', 'The Living Nameplate', 'Make a free QR sticker for a pump. Scan it, type the two gauges, and see if the pump is losing head, how much efficiency is gone and what it costs.', CSS, main)
