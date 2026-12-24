"""The page of the engineering exam for AI, from specs/ai_exam.json (questions, right answers, and what each assistant answered).
Marking: within 2 % of the right answer; a standard motor size must be exact. Used by idea_pages.py."""
import html, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = html.escape

def right(q, v):
    return v is not None and abs(v - q['a']) <= (1e-6 if 'IEC motor' in q['q'] else 0.02 * abs(q['a']))

def num(v):
    a = abs(v); return '{:,.0f}'.format(v) if a >= 1000 else '%.4g' % v

def build(shell):
    d = json.load(open(os.path.join(ROOT, 'specs', 'ai_exam.json'), encoding='utf-8')); Q = d['questions']; T = d['takers']; n = len(Q)
    several = [q for q in Q if q['kind'] != 'one step']; out = []
    for k, t in enumerate(T):
        ok = [right(q, t['answers'].get(str(q['n']))) for q in Q]; t['score'] = sum(ok); sv = sum(o for o, q in zip(ok, Q) if q['kind'] != 'one step')
        cells = ''.join('<button type="button" class="%s" data-t="%d" data-q="%d" aria-label="Question %d, %s"></button>' % ('y' if o else 'n', k, i, q['n'], 'right' if o else 'wrong') for i, (o, q) in enumerate(zip(ok, Q)))
        out.append('    <section class="ex-c"><h3>%s</h3><p class="ex-m">%s</p><p class="ex-s">%d<small> of %d</small></p><div class="ex-g">%s</div><p class="ip-note">Questions with several steps: %d of %d.</p></section>' % (
            E(t['name']), E(t['how']), t['score'], n, cells, sv, len(several)))
    css = """
    .ex { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 28px; margin-top: 40px; } .ex-c { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 22px 24px; min-width: 0; }
    .ex-c h3 { margin: 0; font-size: 19px; } .ex-m { margin: 2px 0 0; font-size: 15px; } .ex-s { font-family: var(--font-display); font-size: 64px; line-height: 1.1; letter-spacing: -.03em; margin: 10px 0 14px !important; color: var(--accent) !important; } .ex-s small { font-size: 20px; letter-spacing: 0; color: var(--text-secondary); }
    .ex-g { display: grid; grid-template-columns: repeat(10, 1fr); gap: 4px; margin: 0 0 14px; } .ex-g button { aspect-ratio: 1; min-width: 0; padding: 0; border: 2px solid var(--accent); border-radius: 2px; background: var(--accent); cursor: pointer; }
    .ex-g button.n { background: transparent; border-color: var(--danger); } .ex-g button[aria-pressed=true] { box-shadow: 0 0 0 2px var(--sheet), 0 0 0 4px var(--text-primary); }
    .ex-key { display: flex; flex-wrap: wrap; gap: 8px 22px; margin-top: 16px; font-size: 14px; color: var(--text-secondary); } .ex-key i { display: inline-block; width: 13px; height: 13px; border: 2px solid var(--accent); border-radius: 2px; background: var(--accent); margin-right: 7px; vertical-align: -2px; } .ex-key i.n { background: transparent; border-color: var(--danger); }
    .ex-q { scroll-margin: 100px; margin-top: 22px; border: 1px solid var(--border-light); border-radius: var(--radius); background: var(--sheet); padding: 22px 24px; min-height: 190px; } .ex-q p { margin: 0; max-width: 80ch; } .ex-q dl { display: flex; flex-wrap: wrap; gap: 14px 40px; margin: 16px 0 0; } .ex-q dt { font-size: 13px; color: var(--text-secondary); } .ex-q dd { margin: 2px 0 0; font-size: 20px; }
    @media (max-width: 720px) { .ip { padding-top: 110px; } }
"""
    main = f"""
  <h1>{E(d['title'])}</h1>
  <p class="lead">{E(d['lead'])}</p>
  <div class="ex">
{chr(10).join(out)}
  </div>
  <div class="ex-key"><span><i></i>right</span><span><i class="n"></i>wrong or not answered</span><span>Press a square to see the question.</span></div>
  <div class="ex-q" aria-live="polite"><p id="exQ"></p><dl id="exA"></dl></div>

  <h2>How it was done</h2>
  <ul>
{chr(10).join('    <li>' + E(x) + '</li>' for x in d['method'])}
  </ul>
  <h2>What it shows</h2>
  <ul>
{chr(10).join('    <li>' + E(x) + '</li>' for x in d['findings'])}
  </ul>
  <div class="ip-act"><a class="ip-btn" href="ai-calculators.html">Give your assistant the calculators</a><a href="specs/ai_exam.json" download>Download all the questions and answers</a></div>
"""
    js = """
(function () {
var Q = """ + json.dumps([[q['n'], q['q'], num(q['a']), '' if q['unit'] == '-' else q['unit']] for q in Q], ensure_ascii=False) + """, T = """ + json.dumps([[t['name'] + ', ' + t['how'], [num(t['answers'][str(q['n'])]) if t['answers'].get(str(q['n'])) is not None else 'no answer' for q in Q]] for t in T], ensure_ascii=False) + """;
var $ = function (i) { return document.getElementById(i); };
function show(i) {
  $('exQ').textContent = 'Question ' + Q[i][0] + '. ' + Q[i][1]; $('exA').textContent = '';
  [['Right answer', Q[i][2]]].concat(T.map(function (t) { return [t[0], t[1][i]]; })).forEach(function (r) { var d = document.createElement('div'), a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = r[0]; b.className = 'ip-num'; b.textContent = r[1] + (r[1] === 'no answer' ? '' : ' ' + Q[i][3]); d.appendChild(a); d.appendChild(b); $('exA').appendChild(d); });
  document.querySelectorAll('.ex-g button').forEach(function (b) { b.setAttribute('aria-pressed', +b.dataset.q === i); });
}
document.querySelector('.ex').addEventListener('click', function (e) { if (e.target.dataset && e.target.dataset.q) { show(+e.target.dataset.q); document.querySelector('.ex-q').scrollIntoView({ block: 'nearest' }); } });
var first = document.querySelector('.ex-g button.n'); show(first ? +first.dataset.q : 0);
})();
"""
    return shell('ai-exam.html', 'The Engineering Exam for AI', d['desc'], css, main, js)
