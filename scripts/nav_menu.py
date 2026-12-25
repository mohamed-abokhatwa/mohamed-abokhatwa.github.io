#!/usr/bin/env python3
"""The "Live tools" list in the top menu, from one place. Add a tool to TOOLS and run it.

  python3 scripts/nav_menu.py          write the list into every page, both languages, and the templates
  python3 scripts/nav_menu.py --check  report only (pre-commit)"""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = [
  ('Tools for your work', 'أدوات لعملك', [
    ('hammer-doctor.html', 'HAMMER Model Doctor', 'Drop in a surge model, see what to fix', 'افحص نموذج HAMMER واعرف ما يحتاج إلى تصحيح'),
    ('surge-benchmark.html', 'The Open Surge Benchmark', 'Test any surge program on 24 problems', 'اختبر أي برنامج للطرق المائي على 24 مسألة محلولة'),
    ('pipeline-anywhere.html', 'Pipeline Anywhere', 'Draw a route on the map, get a first design', 'ارسم المسار على الخريطة واحصل على تصميم أولي'),
    ('my-project.html', 'My Project', 'Your pumped main in one calculation report', 'خط الضخ الخاص بك في تقرير حسابي واحد'),
    ('pump-nameplate.html', 'The Living Nameplate', 'A QR sticker that tells you if a pump is wearing', 'ملصق يخبرك إن كانت المضخة تفقد أداءها'),
    ('ai-calculators.html', 'Calculators for ChatGPT and Claude', 'And a second engineer that checks your report', 'حاسبات داخل المساعد الذكي، ومراجعة لتقرير التصميم'),
    ('excel-functions.html', 'Calculators in Excel', '47 functions in one workbook, no macros', '47 دالة هندسية في ملف واحد بدون وحدات ماكرو'),
    ('signed-check.html', 'Checked and Signed', 'Have Mohamed check your work', 'اطلب من محمد مراجعة عملك وتوقيعها'),
  ]),
  ('Explore', 'استكشف', [
    ('pump-station-walk.html', 'Walk Through a Pump Station', 'In 3D, then cut the power and see what happens', 'جولة ثلاثية الأبعاد، ثم اقطع الكهرباء وشاهد ما يحدث'),
    ('water-atlas.html', 'The Saudi Water Atlas', 'Long pipelines on one scale, with references', 'خطوط المياه الطويلة على مقياس واحد مع المراجع'),
    ('famous-towers.html', 'Famous Towers, Cut Open', 'The hidden floors of eleven towers', 'الطوابق المخفية في أحد عشر برجاً'),
    ('one-tower.html', 'One Tower', 'Every system of a 1,006 m tower, coupled', 'كل أنظمة برج بارتفاع 1,006 م في نموذج واحد'),
    ('never-sleeps.html', 'The Pipeline That Never Sleeps', 'A new fault every three hours: can you find it?', 'عطل جديد كل ثلاث ساعات: هل تستطيع اكتشافه؟'),
    ('ai-exam.html', 'The Engineering Exam for AI', '100 questions, and every answer it gave', '100 سؤال هندسي وكل إجابات الذكاء الاصطناعي'),
    ('break-the-tower.html', 'Break My Tower', 'Find a mistake, get your name on the wall', 'اكتشف خطأ في نموذج البرج وضع اسمك على الجدار'),
  ]),
]
OLD = re.compile(r'\n[ \t]*<li class="nav-sub">.*?</details></li>', re.S)
UL = re.compile(r'<ul class="nav-links" id="navLinks">.*?</ul>', re.S)
CALC = re.compile(r'\n([ \t]*)<li><a href="(?:\.\./)?calculators\.html"[^>]*>[^<]*</a></li>')


ASK = re.compile(r'[ \t]*<button class="ask-open".*?</button>\n', re.S)
BTN = re.compile(r'^([ \t]*)<button id="theme-toggle"', re.M)
def ask(m, ar): return '%s<button class="ask-open" type="button" data-ask aria-label="%s" title="%s"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.5-4.5"/></svg><span>%s</span></button>\n%s' % (m.group(1), *(('ابحث في الموقع كله', 'ابحث في الموقع كله', 'ابحث') if ar else ('Ask the whole site', 'Ask the whole site ( / )', 'Ask')), m.group(0))


def item(ind, up, ar, here):
    row = lambda u, n, e, a: '<a href="%s%s"%s%s><b>%s</b><small%s>%s</small></a>' % (
        up, u, ' class="active"' if u == here else '', ' hreflang="en"' if ar else '', n, '' if not ar else ' lang="ar"', a if ar else e)
    rows = ''.join('<div><em>%s</em>%s</div>' % (ga if ar else ge, ''.join(row(*t) for t in ts)) for ge, ga, ts in TOOLS)
    return '\n%s<li class="nav-sub"><details><summary>%s</summary><div class="nav-pop">%s</div></details></li>' % (ind, 'أدوات حية' if ar else 'Live tools', rows)


def build(s, name):
    def ul(m):
        t = OLD.sub('', m.group(0)); c = CALC.search(t)
        if not c:
            raise SystemExit('nav_menu: no Calculators link in the menu of ' + name)
        return t[:c.end()] + item(c.group(1), '../' if '"../calculators.html"' in t else '', 'الحاسبات' in t, os.path.basename(name)) + t[c.end():]
    ar = '<html lang="ar"' in s or name.endswith('build_ar.py')
    return BTN.sub(lambda m: ask(m, ar), ASK.sub('', UL.sub(ul, s)))


def main():
    files = glob.glob(ROOT + '/*.html') + glob.glob(ROOT + '/mep-course/*.html') + [ROOT + '/scripts/_tmpl_NAV.html', ROOT + '/scripts/build_ar.py']
    n = 0
    for f in files:
        s = open(f, encoding='utf-8').read(); t = build(s, f)
        if t != s:
            n += 1
            if '--check' not in sys.argv:
                open(f, 'w', encoding='utf-8').write(t)
    if '--check' in sys.argv and n:
        raise SystemExit('nav_menu: %d files differ, run python3 scripts/nav_menu.py' % n)
    print('nav_menu: %s' % ('up to date' if '--check' in sys.argv else 'wrote %d files' % n))


if __name__ == '__main__': main()
