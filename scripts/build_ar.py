#!/usr/bin/env python3
"""Arabic article pages, built from the English page plus a translation file.

For every i18n/<slug>.ar.html this writes <slug>-ar.html: the English page with
its head, nav, hero, body, footer and chart strings swapped for the Arabic, so
the interactive charts and their maths stay identical to the English original.

It also keeps everything that points at the pair in step:
  - hreflang links in both pages, and the language switch in both navs
  - the AR_PAGES map in article-features.js (related cards, next in topic)
  - the Arabic home page card and Most read link
  - a generated block of Arabic URLs in sitemap.xml

Translation file sections (each starts with a marker on its own line):
  <!--@title-->  <!--@description-->  <!--@og_description-->  <!--@tag-->
  <!--@img_alt-->  <!--@hero-->  <!--@body-->
  <!--@strings-->   one "English ⟹ Arabic" pair per line, for chart labels and
                    other strings inside the page's scripts (each must match)
  <!--@source-->    fingerprint of the English article body it was made from
                    (write "pending" in a new file; the first build fills it in)

    python3 scripts/build_ar.py           # write
    python3 scripts/build_ar.py --check   # fail if a page is stale; warn if an
                                          # English source changed after translation
"""
import glob, hashlib, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo_build import with_breadcrumb  # noqa: E402
import nav_menu, page_dates  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://abokhatwa.com/'
ARROW = ' ⟹ '


def read(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def block(s, start):
    """(i, j, k): s[i:j] is the opening tag, s[j:k] the inner HTML of the div
    that opens at `start`, with s[k:] starting at its closing </div>."""
    i = s.index(start)
    j = i + len(start)
    depth, pos = 1, j
    for m in re.compile(r'<div\b|</div>').finditer(s, j):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return i, j, m.start()
    raise ValueError('unbalanced div after ' + start)


def fingerprint(en):
    _, j, k = block(en, '<div class="article-body">')
    return hashlib.sha1(en[j:k].encode('utf-8')).hexdigest()[:12]


def parse(path):
    txt = open(path, encoding='utf-8').read()
    parts = re.split(r'^<!--@([a-z_]+)-->[ \t]*\n?', txt, flags=re.M)
    sec = {}
    for k in range(1, len(parts), 2):
        sec[parts[k]] = parts[k + 1].strip('\n')
    for need in ('title', 'description', 'og_description', 'tag', 'hero', 'body', 'source'):
        if need not in sec:
            sys.exit('build_ar: %s has no <!--@%s--> section' % (os.path.basename(path), need))
    pairs = []
    for line in sec.get('strings', '').splitlines():
        if line.strip():
            en, ar = line.split(ARROW, 1)
            pairs.append((en, ar))
    sec['pairs'] = pairs
    return sec


NAV_AR = '''    <a href="index-ar.html" class="nav-logo" style="font-family:'Cairo',sans-serif;">محمد أبوخطوة</a>
    <ul class="nav-links" id="navLinks">
      <li><a href="index-ar.html">المقالات</a></li>
      <li><a href="calculators.html">الحاسبات</a></li>
      <li class="nav-sub"><details><summary>أدوات حية</summary><div class="nav-pop"><div><em>أدوات لعملك</em><a href="hammer-doctor.html" hreflang="en"><b>HAMMER Model Doctor</b><small lang="ar">افحص نموذج HAMMER واعرف ما يحتاج إلى تصحيح</small></a><a href="surge-benchmark.html" hreflang="en"><b>The Open Surge Benchmark</b><small lang="ar">اختبر أي برنامج للطرق المائي على 24 مسألة محلولة</small></a><a href="pipeline-anywhere.html" hreflang="en"><b>Pipeline Anywhere</b><small lang="ar">ارسم المسار على الخريطة واحصل على تصميم أولي</small></a><a href="my-project.html" hreflang="en"><b>My Project</b><small lang="ar">خط الضخ الخاص بك في تقرير حسابي واحد</small></a><a href="pump-nameplate.html" hreflang="en"><b>The Living Nameplate</b><small lang="ar">ملصق يخبرك إن كانت المضخة تفقد أداءها</small></a><a href="ai-calculators.html" hreflang="en"><b>Calculators for ChatGPT and Claude</b><small lang="ar">حاسبات داخل المساعد الذكي، ومراجعة لتقرير التصميم</small></a><a href="excel-functions.html" hreflang="en"><b>Calculators in Excel</b><small lang="ar">47 دالة هندسية في ملف واحد بدون وحدات ماكرو</small></a><a href="signed-check.html" hreflang="en"><b>Checked and Signed</b><small lang="ar">اطلب من محمد مراجعة عملك وتوقيعها</small></a></div><div><em>استكشف</em><a href="pump-station-walk.html" hreflang="en"><b>Walk Through a Pump Station</b><small lang="ar">جولة ثلاثية الأبعاد، ثم اقطع الكهرباء وشاهد ما يحدث</small></a><a href="water-atlas.html" hreflang="en"><b>The Saudi Water Atlas</b><small lang="ar">خطوط المياه الطويلة على مقياس واحد مع المراجع</small></a><a href="famous-towers.html" hreflang="en"><b>Famous Towers, Cut Open</b><small lang="ar">الطوابق المخفية في أحد عشر برجاً</small></a><a href="one-tower.html" hreflang="en"><b>One Tower</b><small lang="ar">كل أنظمة برج بارتفاع 1,006 م في نموذج واحد</small></a><a href="never-sleeps.html" hreflang="en"><b>The Pipeline That Never Sleeps</b><small lang="ar">عطل جديد كل ثلاث ساعات: هل تستطيع اكتشافه؟</small></a><a href="ai-exam.html" hreflang="en"><b>The Engineering Exam for AI</b><small lang="ar">100 سؤال هندسي وكل إجابات الذكاء الاصطناعي</small></a><a href="break-the-tower.html" hreflang="en"><b>Break My Tower</b><small lang="ar">اكتشف خطأ في نموذج البرج وضع اسمك على الجدار</small></a></div></div></details></li>
      <li><a href="courses.html">الدورات</a></li>
      <li><a href="/index-ar.html#software" title="Engineering Workspace وSurgeSpace وكوكب المهندسين">البرامج</a></li>
      <li><a href="services-ar.html">الخدمات</a></li>
      <li><a href="about-ar.html">نبذة</a></li>
      <li><a href="%s" class="lang-switch" hreflang="en" lang="en">English</a></li>
    </ul>'''

# strings shared by every article page (newsletter, footer, buttons); applied when present
COMMON = [
    ("font-family:var(--font-display); font-size:clamp(28px,4vw,40px); font-weight:700; letter-spacing:-0.035em;",
     "font-family:'Cairo',var(--font-display); font-size:clamp(28px,4vw,40px); font-weight:700; letter-spacing:0;"),
    ('>Engineering Insights</h2>', '>رؤى هندسية</h2>'),
    ('Get expert articles on water, infrastructure and MEP engineering, delivered to your inbox.',
     'مقالات متخصصة في هندسة المياه والبنية التحتية والأنظمة الكهروميكانيكية، تصلك على بريدك.'),
    ('aria-label="Email address" placeholder="Your email address"', 'aria-label="البريد الإلكتروني" placeholder="بريدك الإلكتروني"'),
    ('>Subscribe</button>', '>اشترك</button>'),
    ('No spam. Unsubscribe anytime.', 'بلا رسائل مزعجة، ويمكنك إلغاء الاشتراك في أي وقت.'),
    ("Please enter a valid email address (e.g. name@domain.com)", "أدخل بريدًا إلكترونيًا صحيحًا (مثل name@domain.com)"),
    ("'Subscribing...'", "'جارٍ الاشتراك...'"),
    ("Thank you! Please check your email to confirm your subscription.", "شكرًا لك. تحقّق من بريدك لتأكيد الاشتراك."),
    ('&copy; 2026 Mohamed Abokhatwa', '&copy; 2026 محمد أبوخطوة'),
    ('<span>Riyadh, Saudi Arabia</span>', '<span>الرياض، المملكة العربية السعودية</span>'),
    ('<a href="/">All articles</a>', '<a href="index-ar.html">كل المقالات</a>'),
    ('<a href="readership.html">Readership</a>', '<a href="readership.html">القرّاء</a>'),
    ('>Book a Consultation</span>', '>احجز استشارة</span>'),
    ('aria-label="Chat on WhatsApp"', 'aria-label="تواصل عبر واتساب"'),
    ('>WhatsApp</span>', '>واتساب</span>'),
    ("family:'IBM Plex Sans'", "family:\"'IBM Plex Sans',Cairo,sans-serif\""),
]
CHART_RTL = ('<script>if(window.Chart){Chart.defaults.plugins.legend.rtl=true;'
             'Chart.defaults.plugins.tooltip.rtl=true;}</script>\n')


def hreflang(en_name, ar_name):
    return ('  <link rel="alternate" hreflang="en" href="%s%s" data-gen="hreflang">\n'
            '  <link rel="alternate" hreflang="ar" href="%s%s" data-gen="hreflang">\n'
            '  <link rel="alternate" hreflang="x-default" href="%s%s" data-gen="hreflang">'
            % (BASE, en_name, BASE, ar_name, BASE, en_name))


def put_hreflang(s, en_name, ar_name):
    s = re.sub(r'\n[ \t]*<link rel="alternate" hreflang="[^"]+" href="[^"]+" data-gen="hreflang">', '', s)
    m = re.search(r'<link rel="canonical" href="[^"]+">', s)
    return s[:m.end()] + '\n' + hreflang(en_name, ar_name) + s[m.end():]


def esc_attr(t):
    return html.escape(t, quote=True)


def build_ar(en_name, en, sec):
    ar_name = en_name[:-5] + '-ar.html'
    url, ar_url = BASE + en_name, BASE + ar_name
    s = en
    s = re.sub(r'\n? *<!-- scholar -->.*?<!-- /scholar -->', '', s, count=1, flags=re.S)  # Scholar tags stay on the English page
    s = s.replace('<html lang="en">', '<html lang="ar" dir="rtl" data-translation-of="%s">' % en_name, 1)
    t = sec['title']
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s | محمد أبوخطوة</title>' % html.escape(t, quote=False), s, count=1, flags=re.S)
    d, od = esc_attr(sec['description']), esc_attr(sec['og_description'])
    s = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="%s">' % d, s, count=1)
    for prop in ('og:title', 'twitter:title'):
        key = 'property' if prop.startswith('og') else 'name'
        s = re.sub(r'<meta %s="%s" content="[^"]*">' % (key, prop),
                   lambda m: '<meta %s="%s" content="%s | محمد أبوخطوة">' % (key, prop, esc_attr(t)), s, count=1)
    for prop in ('og:description', 'twitter:description'):
        key = 'property' if prop.startswith('og') else 'name'
        s = re.sub(r'<meta %s="%s" content="[^"]*">' % (key, prop),
                   lambda m: '<meta %s="%s" content="%s">' % (key, prop, od), s, count=1)
    s = s.replace('<meta property="og:url" content="%s">' % url,
                  '<meta property="og:url" content="%s">\n  <meta property="og:locale" content="ar_SA">' % ar_url, 1)
    if sec.get('img_alt'):
        s = re.sub(r'<meta property="og:image:alt" content="[^"]*">',
                   lambda m: '<meta property="og:image:alt" content="%s">' % esc_attr(sec['img_alt']), s, count=1)
    s = s.replace('<link rel="canonical" href="%s">' % url, '<link rel="canonical" href="%s">' % ar_url, 1)
    s = put_hreflang(s, en_name, ar_name)
    # JSON-LD article: Arabic headline, description, address and language
    s = re.sub(r'"headline": "[^"]*"', lambda m: '"headline": ' + json.dumps(t, ensure_ascii=False), s, count=1)
    s = re.sub(r'("@type": "TechArticle",\s*"headline": "[^"]*",\s*)"description": "[^"]*"',
               lambda m: m.group(1) + '"description": ' + json.dumps(sec['description'], ensure_ascii=False), s, count=1)
    s = s.replace('"@id": "%s"' % url, '"@id": "%s"' % ar_url, 1)
    s = s.replace('"@type": "TechArticle",', '"@type": "TechArticle",\n  "inLanguage": "ar",', 1)
    s = re.sub(r'\n?\s*<script type="application/ld\+json" data-gen="breadcrumb">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'(<link rel="stylesheet" href="style\.css\?v=\d+">)', r'\1\n  <link rel="stylesheet" href="article-ar.css?v=2">', s, count=1)
    # nav
    i = s.index('<a href="/" class="nav-logo">')
    k = s.index('</ul>', i) + len('</ul>')
    s = s[:i] + NAV_AR.lstrip() % en_name + s[k:]
    # hero, hero image, body
    i, j, k = block(s, '<div class="article-hero">')
    s = s[:j] + '\n' + sec['hero'] + '\n' + s[k:]
    if sec.get('img_alt'):
        s = re.sub(r'(<div class="hero-img-wrap">\s*<img [^>]*?alt=")[^"]*"',
                   lambda m: m.group(1) + esc_attr(sec['img_alt']) + '"', s, count=1)
    i, j, k = block(s, '<div class="article-body">')
    head, tail = s[:j] + '\n' + sec['body'] + '\n', s[k:]
    for en_s, ar_s in COMMON:
        tail = tail.replace(en_s, ar_s)
    for en_s, ar_s in sec['pairs']:
        if en_s not in tail:
            sys.exit('build_ar: %s: string not found in the English page scripts: %r' % (ar_name, en_s))
        tail = tail.replace(en_s, ar_s)
    page = head + tail
    # Chart.js legends and tooltips read right to left, wherever the page loads Chart.js
    m = re.search(r'<script src="[^"]*chart(?:\.umd)?(?:\.min)?\.js"></script>', page)
    if m:
        page = page[:m.end()] + '\n' + CHART_RTL.rstrip('\n') + page[m.end():]
    return ar_name, nav_menu.build(with_breadcrumb(ar_name, page), ar_name)


def en_side(en, en_name, ar_name):
    s = put_hreflang(en, en_name, ar_name)
    return re.sub(r'<a href="[^"]*" class="lang-switch"[^>]*>العربية</a>',
                  '<a href="%s" class="lang-switch" hreflang="ar" lang="ar">العربية</a>' % ar_name, s, count=1)


def ar_titles(idx):
    """Arabic titles of every article, as the Arabic home page shows them."""
    out = {}
    for href, t in re.findall(r'<a href="([^"]+\.html)" class="article-card[^"]*"[^>]*>.*?'
                              r'<div class="article-card-title">(.*?)</div>', idx, re.S):
        out[re.sub(r'-ar\.html$', '.html', href)] = html.unescape(t).strip()
    return dict(sorted(out.items()))


def ar_pages_js(af, entries, titles):
    blob = json.dumps(entries, ensure_ascii=False, indent=None, separators=(', ', ': '))
    tblob = json.dumps(titles, ensure_ascii=False, indent=None, separators=(',', ':')).replace('","', '",\n    "')
    new = ('/* AR_PAGES:START */\n  /* Arabic translations (url, title, tag), and the Arabic title of every article\n'
           '     for related cards on Arabic pages. Written by scripts/build_ar.py. */\n'
           '  var AR_PAGES = %s;\n  var AR_TITLES = %s;\n  /* AR_PAGES:END */' % (blob, tblob))
    if '/* AR_PAGES:START */' in af:
        return re.sub(r'/\* AR_PAGES:START \*/.*?/\* AR_PAGES:END \*/', lambda m: new, af, count=1, flags=re.S)
    return af.replace('/* CALC_PAGES:START */', new + '\n\n  /* CALC_PAGES:START */', 1)


def index_ar(s, en_name, ar_name, sec):
    s = s.replace('<a href="%s" class="article-card' % en_name, '<a href="%s" class="article-card' % ar_name)
    s = re.sub(r'(<li><a href=")%s("><span class="mr-n">)' % re.escape(en_name), r'\g<1>%s\2' % ar_name, s)
    # the card's tag line and thumbnail alt in Arabic
    m = re.search(r'<a href="%s" class="article-card.*?</a>' % re.escape(ar_name), s, re.S)
    if m:
        card = m.group(0)
        card2 = re.sub(r'<span class="article-card-tag">[^<]*</span>',
                       lambda _: '<span class="article-card-tag">%s</span>' % html.escape(sec['tag'], quote=False), card, count=1)
        card2 = re.sub(r'(<div class="card-thumb"><img [^>]*?alt=")[^"]*"',
                       lambda x: x.group(1) + esc_attr(sec['title']) + '"', card2, count=1)
        s = s.replace(card, card2)
    return s


def sitemap(s, names):
    """Arabic URLs sit just before the calculator block that gen_calc_pages.py keeps last."""
    blk = '  <!-- Arabic articles (generated) -->\n' + ''.join(
        '  <url>\n    <loc>%s%s</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n'
        % (BASE, n) for n in names) + '  <!-- /Arabic articles -->\n'
    s = re.sub(r'\n*  <!-- Arabic articles \(generated\) -->.*?<!-- /Arabic articles -->\n*', '\n', s, flags=re.S)
    i = s.find('  <!-- Calculator pages (generated) -->')
    if i == -1:
        i = s.rindex('</urlset>')
    return s[:i].rstrip('\n') + '\n' + blk + '\n' + s[i:]


def main(check=False):
    files = sorted(glob.glob(os.path.join(ROOT, 'i18n', '*.ar.html')))
    out, warn, entries, names = {}, [], {}, []
    idx = read('index-ar.html')
    for f in files:
        slug = os.path.basename(f)[:-len('.ar.html')]
        en_name = slug + '.html'
        en = read(en_name)
        sec = parse(f)
        if sec['source'].strip() == 'pending' and not check:
            # a new translation: record which English body it was made from
            txt = open(f, encoding='utf-8').read()
            open(f, 'w', encoding='utf-8').write(re.sub(r'(<!--@source-->\n)pending', r'\g<1>' + fingerprint(en), txt))
            sec['source'] = fingerprint(en)
        if sec['source'].strip() != fingerprint(en):
            warn.append(en_name)
        ar_name, ar = build_ar(en_name, en, sec)
        en2 = en_side(en, en_name, ar_name)
        for n, c in ((ar_name, ar), (en_name, en2)):
            if not os.path.exists(os.path.join(ROOT, n)) or read(n) != c:
                out[n] = c
        entries[en_name] = {'url': ar_name, 'title': sec['title'], 'tag': sec['tag']}
        names.append(ar_name)
        idx = index_ar(idx, en_name, ar_name, sec)
    af = ar_pages_js(read('article-features.js'), entries, ar_titles(idx))
    for n, c in (('article-features.js', af), ('index-ar.html', idx), ('sitemap.xml', page_dates.stamp(sitemap(read('sitemap.xml'), names)))):
        if read(n) != c:
            out[n] = c
    for w in warn:
        print('build_ar: note: %s changed since its Arabic translation; review i18n/%s.ar.html '
              'and update its <!--@source--> to %s' % (w, w[:-5], fingerprint(read(w))))
    if check:
        if out:
            sys.exit('build_ar: stale %s. Run python3 scripts/build_ar.py' % ', '.join(sorted(out)))
        print('build_ar: up to date (%d Arabic articles)' % len(files))
        return
    for n, c in out.items():
        open(os.path.join(ROOT, n), 'w', encoding='utf-8').write(c)
    print('build_ar: wrote %d files (%d Arabic articles)' % (len(out), len(files)))
    import seo_build   # llms.txt lists the Arabic articles too
    seo_build.main()


if __name__ == '__main__':
    main(check='--check' in sys.argv)
