# -*- coding: utf-8 -*-
"""Prints the field guide to pipeline-checklist.pdf (A4) with headless Chrome, from the body that build.py wrote
(specs/fieldguide/body_print.html). Run build.py first, then this, then build.py again so the page shows the new size.
  python3 specs/fieldguide/build.py && python3 specs/fieldguide/print_pdf.py && python3 specs/fieldguide/build.py
"""
import io, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import build as B
import svgplot as P

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
TITLE = 'Ten Costly Mistakes in Pressure Pipeline Design'
SUB = 'A Field Guide, Worked on One Pipeline'

CSS = r"""
@page { size: A4; margin: 20mm 18mm 20mm 20mm;
  @bottom-left { content: "Ten Costly Mistakes in Pressure Pipeline Design  \00B7  abokhatwa.com"; font: 8pt 'IBM Plex Sans', sans-serif; color: #566360; }
  @bottom-right { content: counter(page); font: 600 8.5pt 'IBM Plex Mono', monospace; color: #0c1513; } }
@page cover { margin: 0; @bottom-left { content: none; } @bottom-right { content: none; } }
:root { --bg:#ffffff; --sheet:#ffffff; --bg-2:#f4f6f5; --text-primary:#0c1513; --text-secondary:#3c4845; --text-tertiary:#566360;
  --border:#d2dad7; --border-light:#bcc7c3; --water:#085f53; --air:#2a5975; --fire:#964904; --danger:#a13326; --success:#236331; --warning:#7a5806;
  --accent:#085f53; --on-accent:#fff; }
* { box-sizing: border-box; }
html, body { margin: 0; background: #fff; color: var(--text-primary); }
body { font: 10pt/1.55 'IBM Plex Sans', system-ui, sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
a { color: var(--water); text-decoration: none; }
h2, h3, .cover h1 { font-family: 'Archivo', 'IBM Plex Sans', sans-serif; letter-spacing: -0.01em; }
h2 { font-size: 17pt; line-height: 1.2; margin: 0 0 10pt; break-before: page; break-after: avoid; text-wrap: balance; }
h2 .no { display: block; font: 600 8.5pt 'IBM Plex Mono', monospace; letter-spacing: .12em; color: var(--water); margin-bottom: 6pt; }
h3 { font-size: 12pt; margin: 14pt 0 6pt; break-after: avoid; }
p { margin: 0 0 7pt; orphans: 3; widows: 3; }
p.lead { font-size: 11.5pt; line-height: 1.5; }
.fg-fig { break-inside: avoid; margin: 10pt 0 12pt; padding: 8pt 8pt 4pt; border: 0.6pt solid var(--border); }
.fig-head .ftitle { font-weight: 600; font-size: 9.5pt; }
.fig-head .fsub { font-size: 8.5pt; color: var(--text-tertiary); margin-bottom: 4pt; }
.tbl-wrap { break-inside: avoid; margin: 8pt 0 12pt; }
table { width: 100%; border-collapse: collapse; font-size: 8.6pt; font-variant-numeric: tabular-nums; }
caption { text-align: left; font-weight: 600; font-size: 9pt; padding-bottom: 4pt; caption-side: top; }
th { text-align: left; font-weight: 600; background: var(--bg-2); border-bottom: 0.8pt solid var(--text-primary); padding: 4pt 5pt; vertical-align: bottom; }
td { border-bottom: 0.5pt solid var(--border); padding: 3.5pt 5pt; vertical-align: top; }
.fg-dim { color: var(--text-tertiary); }
.callout { break-inside: avoid; margin: 10pt 0; padding: 7pt 10pt; background: var(--bg-2); border-left: 2.5pt solid var(--air); }
.callout .lbl { display: block; font: 600 7.5pt 'IBM Plex Mono', monospace; letter-spacing: .12em; text-transform: uppercase; color: var(--air); margin-bottom: 3pt; }
.callout p { margin: 0; font-size: 9.2pt; }
ol.refs { font-size: 8.8pt; padding-left: 14pt; } ol.refs li { margin-bottom: 4pt; }
ol.fg-list { padding-left: 16pt; } ol.fg-list li { margin-bottom: 5pt; }
sub, sup { font-size: 70%; }
/* cover */
.cover { page: cover; height: 297mm; width: 210mm; position: relative; padding: 24mm 20mm 0 22mm; background: #fff; overflow: hidden; }
.cover .eyebrow { font: 600 9pt 'IBM Plex Mono', monospace; letter-spacing: .16em; color: var(--water); text-transform: uppercase; }
.cover h1 { font-size: 34pt; line-height: 1.04; margin: 10mm 0 5mm; max-width: 150mm; text-wrap: balance; }
.cover .sub { font: 400 15pt 'Archivo', sans-serif; color: var(--text-secondary); margin: 0 0 9mm; }
.cover .line { font: 500 10.5pt 'IBM Plex Sans', sans-serif; color: var(--text-primary); border-top: 1.2pt solid var(--text-primary); padding-top: 3mm; max-width: 150mm; }
.cover .draw { position: absolute; left: 14mm; right: 14mm; top: 128mm; }
.cover .tb { position: absolute; right: 14mm; bottom: 14mm; width: 108mm; border: 1pt solid var(--text-primary); font-size: 8pt; display: grid; grid-template-columns: 1fr 1fr; }
.cover .tb div { padding: 2.2mm 3mm; border-top: 0.6pt solid var(--text-primary); }
.cover .tb div:nth-child(even) { border-right: 0.6pt solid var(--text-primary); }
.cover .tb .wide { border-top: 0; }
.cover .tb b { display: block; font: 600 6.5pt 'IBM Plex Mono', monospace; letter-spacing: .1em; text-transform: uppercase; color: var(--text-tertiary); margin-bottom: 1mm; }
.cover .tb .wide { grid-column: 1 / 3; border-right: 0 !important; font: 600 11pt 'Archivo', sans-serif; }
.cover .grid { position: absolute; inset: 0; background-image: linear-gradient(rgba(12,21,19,.045) 1px, transparent 1px), linear-gradient(90deg, rgba(12,21,19,.045) 1px, transparent 1px); background-size: 10mm 10mm; }
.cover > *:not(.grid) { position: relative; }
.cover .draw, .cover .tb { position: absolute; }
/* contents */
.toc h2 { break-before: auto; }
.toc ol { list-style: none; padding: 0; margin: 0; counter-reset: none; }
.toc li { display: flex; gap: 8pt; padding: 5pt 0; border-bottom: 0.5pt solid var(--border); font-size: 10.5pt; }
.toc li span { font: 600 9pt 'IBM Plex Mono', monospace; color: var(--water); width: 18pt; }
.toc .how { margin-top: 14pt; font-size: 9.5pt; color: var(--text-secondary); }
.back { break-before: page; }
"""


def main():
    body = io.open(os.path.join(HERE, 'body_print.html'), encoding='utf-8').read()
    # number the ten headings for print
    body = re.sub(r'<h2 id="m(\d+)">\d+ &middot; ', lambda m: '<h2 id="m%s"><span class="no">MISTAKE %s OF 10</span>' % (m.group(1), m.group(1)), body)
    body = body.replace('<h2 id="pipeline">', '<h2 id="pipeline"><span class="no">THE PIPELINE</span>')
    heads = re.findall(r'<h2 id="m(\d+)"><span class="no">[^<]*</span>(.*?)</h2>', body)
    lead_end = body.index('</p>') + 4
    lead, rest = body[:lead_end], body[lead_end:]
    toc = ('<section class="toc"><h2 style="break-before:auto">Contents</h2>' + lead + '<ol>'
           + '<li><span>&middot;</span>The one pipeline, and how the numbers were made</li>'
           + ''.join('<li><span>%s</span>%s</li>' % (k, re.sub('<[^>]+>', '', h)) for k, h in heads)
           + '<li><span>&middot;</span>The ten, as a checklist; references</li></ol>'
           + '<p class="how">Free to share unchanged. The scripts behind every number are published with the site source; the guide is also free to read online at abokhatwa.com/pipeline-checklist.html.</p></section>')
    cover = ('<section class="cover"><div class="grid"></div>'
             '<div class="eyebrow">Field guide &middot; Pressure pipelines &middot; Surge</div>'
             '<h1>%s</h1><p class="sub">%s</p>'
             '<p class="line">Every number reproducible. Every result checked twice.</p>'
             '<div class="draw">%s</div>'
             '<div class="tb"><div class="wide">Ten Costly Mistakes &middot; Field Guide</div>'
             '<div><b>Author</b>Mohamed Abokhatwa</div><div><b>Edition</b>First, December 2026</div>'
             '<div><b>Pipeline</b>12 km DN800 ductile iron</div><div><b>Web</b>abokhatwa.com</div></div>'
             '</section>') % (TITLE, SUB, B.ch_profile())
    back = ('<section class="back"><h2 style="break-before:auto">About this guide</h2>'
            '<p>Mohamed Abokhatwa is a mechanical engineer working on water transmission, pumping and building services. '
            'The articles, calculators and the surge course behind this guide are free at <a href="https://abokhatwa.com">abokhatwa.com</a>.</p>'
            '<p>Every case in this guide can be run in <a href="https://surgespace.engspace.app">SurgeSpace</a>, the surge analysis program used for it. '
            'The independent check and the hand calculations are Python scripts in the site source.</p>'
            '<p>Corrections are welcome. Where a result here differs from yours, compare the steady state first, then the settings listed in each section.</p></section>')
    doc = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>%s</title>'
           '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;700&family=IBM+Plex+Mono:wght@500;600&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">'
           '<style>%s</style></head><body>%s%s%s%s</body></html>') % (TITLE, CSS, cover, toc, rest, back)
    # links inside the site become absolute
    doc = re.sub(r'href="(?!https?:|#|mailto:)([^"]+)"', r'href="https://abokhatwa.com/\1"', doc)
    out_html = os.path.join(tempfile.gettempdir(), 'fieldguide-print.html')
    io.open(out_html, 'w', encoding='utf-8').write(doc)
    pdf = os.path.join(ROOT, 'pipeline-checklist.pdf')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=15000',
                    '--print-to-pdf=' + pdf, 'file://' + out_html], check=True, capture_output=True)
    # set the document title and author in the PDF
    import fitz
    d = fitz.open(pdf)
    d.set_metadata({'title': '%s: %s' % (TITLE, SUB), 'author': 'Mohamed Abokhatwa', 'subject': 'Pressure pipeline design and surge, worked on one pipeline',
                    'keywords': 'water hammer, surge, pressure pipeline, air valves, surge vessel, thrust block, hydrotest', 'creator': 'abokhatwa.com', 'producer': 'abokhatwa.com'})
    d.save(pdf + '.tmp', garbage=4, deflate=True); d.close(); os.replace(pdf + '.tmp', pdf)
    print(pdf, os.path.getsize(pdf) // 1024, 'KB', fitz.open(pdf).page_count, 'pages')


if __name__ == '__main__':
    main()
