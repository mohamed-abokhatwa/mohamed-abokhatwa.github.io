"""hammer-doctor.html and signed-check.html. Used by idea_pages.py."""

DOCTOR_CSS = """
    .hd-drop { display: block; margin-top: 38px; border: 2px dashed var(--border); border-radius: var(--radius); background: var(--sheet); padding: 34px 26px; } .hd-drop.over { border-color: var(--accent); background: var(--sheet-2); }
    .hd-drop p { margin: 0 0 18px; max-width: 62ch; } .hd-drop input { position: absolute; width: 1px; height: 1px; opacity: 0; } .hd-drop input:focus-visible + label { outline: 2px solid var(--fire); outline-offset: 2px; }
    .hd-ghost { min-height: 48px; padding: 0 20px; border: 1px solid var(--border); border-radius: var(--radius); background: transparent; color: var(--text-primary); font: 600 15px var(--font-body); cursor: pointer; } .hd-ghost:hover { border-color: var(--accent); }
    .hd-msg { min-height: 1.6em; margin: 14px 0 0 !important; font-size: 15px; } .hd-msg.bad { color: var(--danger) !important; }
    #hdOut { scroll-margin-top: 80px; } #hdOut h2 { margin-bottom: 6px; overflow-wrap: anywhere; }
    .hd-runs { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr)); gap: 10px; margin: 22px 0; } .hd-runs button { text-align: left; padding: 13px 16px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); cursor: pointer; font-family: var(--font-body); min-width: 0; } .hd-runs button[aria-pressed=true] { border-color: var(--accent); box-shadow: inset 0 0 0 1px var(--accent); }
    .hd-runs b { display: block; font-size: 15px; overflow-wrap: anywhere; } .hd-runs small { display: block; margin-top: 3px; font-size: 13px; color: var(--text-secondary); }
    .hd-count { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 0 0 24px; } .hd-count div { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 12px 16px; } .hd-count b { display: block; font-family: var(--font-display); font-weight: 500; font-size: 34px; line-height: 1.1; } .hd-count span { font-size: 14px; color: var(--text-secondary); }
    .hd-count .fix b { color: var(--danger); } .hd-count .look b { color: var(--fire); } .hd-count .ok b { color: var(--accent); }
    .hd-chart { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 14px 12px 12px; } .hd-chart svg { display: block; max-width: 100%; } .hd-chart text { font: 12px var(--font-mono); fill: var(--text-secondary); } .hd-chart path { fill: none; stroke-width: 2; stroke-linejoin: round; } .hd-chart .gr { stroke: var(--border-light); }
    .hd-chart .pi { stroke: var(--text-primary); stroke-width: 2.6; } .hd-chart .hi { stroke: var(--fire); } .hd-chart .lo { stroke: var(--accent); } .hd-chart .st { stroke: var(--text-tertiary); stroke-dasharray: 5 5; } .hd-chart path.neg { fill: var(--danger); fill-opacity: .28; stroke: none; }
    .hd-key { display: flex; flex-wrap: wrap; gap: 6px 20px; padding: 10px 4px 0; font-size: 14px; color: var(--text-secondary); } .hd-key span::before { content: ''; display: inline-block; width: 18px; height: 3px; margin-right: 7px; vertical-align: 4px; background: var(--text-primary); } .hd-key .hi::before { background: var(--fire); } .hd-key .lo::before { background: var(--accent); } .hd-key .st::before { background: var(--text-tertiary); } .hd-key .neg::before { height: 11px; vertical-align: 0; background: var(--danger); opacity: .35; } .hd-key em { font-style: normal; }
    .hd-pn { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin: 30px 0 4px; } .hd-pn select { min-height: 44px; padding: 0 12px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 500 15px var(--font-body); }
    .ip .hd-list { list-style: none; padding: 0; max-width: none; margin-top: 14px; } .ip .hd-list li { display: grid; grid-template-columns: 92px 1fr; gap: 16px; margin: 0; padding: 18px 0; border-top: 1px solid var(--border); } .hd-list h3 { margin: 0 0 4px; font-size: 18px; font-weight: 600; } .hd-list p { margin: 0; max-width: 74ch; overflow-wrap: anywhere; } .hd-list .why { margin-top: 6px; color: var(--text-tertiary); }
    .hd-tag { justify-self: start; align-self: start; padding: 3px 10px; border: 1px solid currentColor; border-radius: var(--radius); font-size: 13px; font-weight: 600; } .fix .hd-tag { color: var(--danger); } .look .hd-tag { color: var(--fire); } .ask .hd-tag { color: var(--text-secondary); } .ok .hd-tag { color: var(--accent); }
    @media (max-width: 720px) { .ip { padding-top: 110px; } .ip .hd-list li { grid-template-columns: 1fr; gap: 8px; } .hd-count { grid-template-columns: 1fr 1fr; } .hd-drop { padding: 24px 18px; } }
    @media print { nav, footer, .hd-drop, .hd-pn, .ip-act, .ip > .lead, .ip > h1, .hd-after, .hd-runs button[aria-pressed=false], [class*=dock] { display: none !important; } .ip { padding: 0; } .hd-list li { break-inside: avoid; } }
"""

def doctor(shell):
    main = """
  <h1>HAMMER Model Doctor</h1>
  <p class="lead">Give it your Bentley HAMMER model. It checks the inputs and the results the way a surge reviewer does, and tells you what to fix. The files stay on your computer.</p>
  <div class="hd-drop" id="hdDrop">
    <p><b>Choose these from your model folder.</b> The file that ends in <b>.wtg.sqlite</b> is the model. The files that end in <b>.hut</b> are the results, one for each run. You can choose them all together.</p>
    <div class="ip-act" style="margin-top:0"><input type="file" id="hdFile" multiple accept=".sqlite,.hut"><label for="hdFile" class="ip-btn">Choose files</label><button type="button" class="hd-ghost" id="hdSample">Try the sample</button></div>
    <p class="hd-msg" id="hdMsg" role="status"></p>
  </div>
  <section id="hdOut" hidden>
    <h2 id="hdTitle"></h2>
    <p id="hdFacts" style="margin:0"></p>
    <div class="hd-runs" id="hdRuns"></div>
    <div class="hd-count" id="hdCount"></div>
    <div class="hd-chart"><div id="hdChart"></div><div class="hd-key" id="hdKey"></div></div>
    <div class="hd-pn"><label for="hdPN">Pipe class</label><select id="hdPN"><option value="">Not chosen</option><option value="6">PN 6</option><option value="10">PN 10</option><option value="12.5">PN 12.5</option><option value="16">PN 16</option><option value="20">PN 20</option><option value="25">PN 25</option><option value="32">PN 32</option><option value="40">PN 40</option></select></div>
    <ul class="hd-list" id="hdList"></ul>
    <div class="ip-act"><a class="ip-btn" href="signed-check.html">Have Mohamed check this model</a><button type="button" class="hd-ghost" id="hdPrint">Print this review</button></div>
  </section>
  <div class="hd-after">
  <h2>What it checks</h2>
  <ul>
    <li><b>Inputs:</b> wave speed against the pipe material, vapour pressure against the site level, pump inertia, check valves, air valve sizes and high points without a valve.</li>
    <li><b>The run:</b> time step, very short pipes, run time and the warnings HAMMER leaves in its log.</li>
    <li><b>Results:</b> broken water column, pressure below zero, highest pressure against your pipe class, water left in the vessels and air left in the pipe.</li>
  </ul>
  <h2>What it cannot do</h2>
  <ul>
    <li>It does not run the surge again. It reads what HAMMER calculated.</li>
    <li>It cannot see what is missing from the model, such as a branch or a valve that was never drawn.</li>
    <li>It reads logs in SI units. It was tested on files from HAMMER 10. Other versions may differ.</li>
  </ul>
  <p class="ip-note" style="margin-top:34px">This is an independent tool. HAMMER is a product of Bentley Systems, which has no part in this page. The sample is a made-up main, solved with the surge calculation on this site.</p>
  </div>
  <script src="hammer-doctor-core.js?v=1"></script>
  <script src="hammer-doctor.js?v=1"></script>
"""
    return shell('hammer-doctor.html', 'HAMMER Model Doctor', 'Free check of a Bentley HAMMER surge model in your browser: wave speed, vapour pressure, pump inertia, air valves, vessels, time step and results.', DOCTOR_CSS, main)

SIGNED_CSS = """
    .sc { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 40px 56px; margin-top: 44px; align-items: start; }
    .sc form { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 26px; display: grid; gap: 18px; } .sc label { display: block; font-size: 15px; font-weight: 600; color: var(--text-primary); margin-bottom: 6px; } .sc label small { font-weight: 400; color: var(--text-secondary); font-size: 14px; }
    .sc input, .sc select, .sc textarea { width: 100%; box-sizing: border-box; min-height: 46px; padding: 10px 12px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--bg); color: var(--text-primary); font: 400 16px var(--font-body); } .sc textarea { min-height: 170px; line-height: 1.5; resize: vertical; }
    .sc h2 { margin: 0 0 16px; } .sc ol { padding-left: 22px; } .sc ol + h2 { margin-top: 40px; }
    .sc-send { display: flex; flex-wrap: wrap; gap: 12px; } .sc-alt { display: inline-flex; align-items: center; min-height: 48px; padding: 0 20px; border: 1px solid var(--border); border-radius: var(--radius); background: transparent; color: var(--text-primary); font: 600 15px var(--font-body); cursor: pointer; } .sc-alt:hover { border-color: var(--accent); }
    @media (max-width: 900px) { .sc { grid-template-columns: minmax(0, 1fr); } } @media (max-width: 720px) { .ip { padding-top: 110px; } .sc form { padding: 20px 16px; } }
"""

def signed(shell):
    main = """
  <h1>Have it checked and signed</h1>
  <p class="lead">The tools here are free. When a decision or a contract depends on the answer, I check the work myself and sign the review.</p>
  <div class="sc">
    <form id="scForm">
      <div><label for="scKind">What should I check?</label><select id="scKind"><option value="surge">A surge study or HAMMER model</option><option value="pipeline">A pipeline or pumping main</option><option value="pump">A pump or pumping station</option><option value="building">Water, fire or HVAC in a building</option><option value="report">A design report</option><option value="other">Something else</option></select></div>
      <div><label for="scText">The work <small>(numbers from the tool you used are already here)</small></label><textarea id="scText" placeholder="Flow, length, diameter, levels, and the question you need answered."></textarea></div>
      <div><label for="scWhen">When do you need it? <small>(optional)</small></label><input id="scWhen" type="text" autocomplete="off"></div>
      <div><label for="scName">Your name and company <small>(optional)</small></label><input id="scName" type="text" autocomplete="organization"></div>
      <div class="sc-send"><button type="submit" class="ip-btn">Write the email</button><button type="button" class="sc-alt" id="scWa">Use WhatsApp</button></div>
      <p class="ip-note" id="scMsg" role="status">Nothing is sent from this page. Your own email or WhatsApp opens with the message, and you send it. Attach the files there.</p>
    </form>
    <div>
      <h2>How it works</h2>
      <ol>
        <li>You send the numbers and the files.</li>
        <li>I read them and tell you the price and the time. Both depend on the task, and you decide before any work starts.</li>
        <li>I check the inputs, repeat the main calculations separately, and look for what is missing.</li>
        <li>You get a signed review: what agrees, what does not, and what to change.</li>
      </ol>
      <h2>What the signature means</h2>
      <ul>
        <li>I checked the points listed in the review, with the data you gave me.</li>
        <li>The designer stays responsible for the design.</li>
        <li>If your authority needs a licensed engineer&rsquo;s stamp, tell me first and I will say if I can give it.</li>
      </ul>
      <p class="ip-note" style="margin-top:24px"><a href="services.html">Other services</a></p>
    </div>
  </div>
"""
    js = """
(function () {
var $ = function (i) { return document.getElementById(i); }, from = '';
try { var d = JSON.parse(sessionStorage.getItem('yp-check-v1')); if (d && typeof d.text === 'string') { from = String(d.from || ''); $('scText').value = d.text.slice(0, 6000); if ($('scKind').querySelector('option[value="' + String(d.kind).replace(/[^a-z]/g, '') + '"]')) $('scKind').value = d.kind; } } catch (e) {}
function body(max) {
  var t = $('scText').value.trim(), s = 'Hello Mohamed,\\n\\nPlease check this work and send me the price and time.\\n\\nWhat: ' + $('scKind').selectedOptions[0].textContent + (from ? '\\nFrom: ' + from : '') + ($('scWhen').value ? '\\nNeeded: ' + $('scWhen').value : '') + ($('scName').value ? '\\nFrom: ' + $('scName').value : '') + '\\n\\n';
  return s + (t.length > max ? t.slice(0, max) + '\\n(more to follow)' : t);
}
function track(m) { if (window.gtag) gtag('event', 'check_request', { method: m, tool: from || 'direct' }); }
$('scForm').onsubmit = function (e) { e.preventDefault(); track('email'); location.href = 'mailto:mohamed@abokhatwa.com?subject=' + encodeURIComponent('Please check my work: ' + $('scKind').selectedOptions[0].textContent) + '&body=' + encodeURIComponent(body(1500)); $('scMsg').textContent = 'Your email should open now. If it does not, write to mohamed@abokhatwa.com.'; };
$('scWa').onclick = function () { track('whatsapp'); window.open('https://wa.me/966541706700?text=' + encodeURIComponent(body(1200)), '_blank', 'noopener'); };
})();
"""
    return shell('signed-check.html', 'Checked and Signed', 'Send a surge study, pipeline, pump or design report. Mohamed Abokhatwa checks it, tells you the price and time first, and signs the review.', SIGNED_CSS, main, js)
