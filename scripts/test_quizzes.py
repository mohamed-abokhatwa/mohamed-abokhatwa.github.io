#!/usr/bin/env python3
"""Checks the course quizzes: every calculation gives the option marked right and no other, and every reference exists."""
import json, math, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
q = json.loads(subprocess.run(['node', '-e', "global.window={};require('./course-quiz-data.js');console.log(JSON.stringify(window.COURSE_QUIZ))"], capture_output=True, text=True, check=True).stdout)
MEP = ['0-fundamentals', '1-hvac', '2-plumbing', '3-fire', '4-electrical', '5-fa-elv', '6-vertical-transport']
bad = []; n = calc = 0
num = lambda t: float(re.search(r'[−-]?\d[\d,]*\.?\d*', t).group().replace(',', '').replace('−', '-'))
for cid, c in q.items():
    if len(c['modules']) != 7: bad.append(cid + ': seven modules expected')
    for k, (name, qs) in enumerate(c['modules']):
        if len(qs) != 5: bad.append(f'{cid} {name}: five questions expected')
        for x in qs:
            n += 1; tag = f"{cid} {k + 1}: {x['q'][:60]}"
            if len(x['o']) != 4 or len(set(x['o'])) != 4: bad.append(tag + ': four different options expected')
            if '—' in json.dumps(x, ensure_ascii=False): bad.append(tag + ': em dash')
            if 'c' in x:
                calc += 1; v = eval(x['c'], {'__builtins__': {}}); a = num(x['o'][0])
                if abs(v - a) > 0.025 * abs(v): bad.append(f'{tag}: works out as {v:.4g}, option says {a:g}')
                for o in x['o'][1:]:
                    if re.search(r'\d', o) and abs(num(o) - v) < 0.06 * abs(v): bad.append(f'{tag}: option "{o}" is also close to {v:.4g}')
            if cid == 'surge':
                if not os.path.exists(x['s'] + '.html'): bad.append(tag + ': no article ' + x['s'])
            elif not re.search(r'<h2[^>]*>\s*(?:<[^>]+>\s*)*' + re.escape(x['s']) + r'\s', open(f'mep-course/module-{MEP[k]}.html', encoding='utf-8').read()): bad.append(tag + ': no section ' + x['s'])
if bad: print('\n'.join(bad)); sys.exit(1)
print(f'quizzes OK: {n} questions, {calc} calculations checked')
