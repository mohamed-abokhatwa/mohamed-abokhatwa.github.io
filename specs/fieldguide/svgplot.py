"""Static SVG line charts for the field guide (web page and PDF share them).
Colours come from the site tokens (var(--water) and so on), so the charts follow the theme on the site
and the print stylesheet sets the same variables for the PDF. No JavaScript, no external library."""
import math

FONT = "'IBM Plex Sans', system-ui, sans-serif"
MONO = "'IBM Plex Mono', ui-monospace, monospace"
COL = dict(water='var(--water)', air='var(--air)', fire='var(--fire)', ink='var(--text-primary)', grey='var(--text-tertiary)',
           danger='var(--danger)', ok='var(--success)', warn='var(--warning)')


def nice_ticks(lo, hi, n=6):
    span = hi - lo
    raw = span / max(1, n)
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=10 * mag)
    first = math.ceil(lo / step - 1e-9) * step
    out, v = [], first
    while v <= hi + 1e-9:
        out.append(round(v, 10)); v += step
    return out


def fmt(v):
    if abs(v - round(v)) < 1e-9:
        s = '{:,}'.format(int(round(v)))
    else:
        s = ('%.2f' % v).rstrip('0').rstrip('.')
    return s.replace('-', '−')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def chart(series, xlim, ylim, xlabel, ylabel, w=720, h=330, xticks=None, yticks=None, hlines=(), vlines=(), notes=(),
          bands=(), legend=True, title=None, xfmt=fmt):
    """series: dicts with x, y, label, color (key of COL), dash, width, fill_to (a y value or a list, for a shaded area).
    bands: dicts with x, ylo, yhi, color, opacity (filled region). hlines/vlines: (value, label, color, dash).
    notes: (x, y, text, anchor, color)."""
    ml, mr, mt, mb = 76, 16, 14, 48
    if legend:
        mb += 22 * math.ceil(len([s for s in series if s.get('label')]) / 2)
    pw, ph = w - ml - mr, h - mt - mb
    x0, x1 = xlim; y0, y1 = ylim
    X = lambda v: ml + (v - x0) / (x1 - x0) * pw
    Y = lambda v: mt + (1 - (v - y0) / (y1 - y0)) * ph
    o = [f'<svg class="fg-chart" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title or ylabel)}" xmlns="http://www.w3.org/2000/svg" '
         f'style="font-family:{FONT};font-size:13.5px;width:100%;height:auto;display:block">']
    o.append(f'<defs><clipPath id="c{id(series)}"><rect x="{ml}" y="{mt}" width="{pw}" height="{ph}"/></clipPath></defs>')
    clip = f'clip-path="url(#c{id(series)})"'
    for t in (yticks or nice_ticks(y0, y1)):
        if y0 - 1e-9 <= t <= y1 + 1e-9:
            o.append(f'<line x1="{ml}" x2="{ml+pw}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="var(--border)" stroke-width="1"/>')
            o.append(f'<text x="{ml-8}" y="{Y(t)+4:.1f}" text-anchor="end" fill="var(--text-tertiary)" style="font-family:{MONO};font-size:12.5px">{fmt(t)}</text>')
    for t in (xticks or nice_ticks(x0, x1, 8)):
        if x0 - 1e-9 <= t <= x1 + 1e-9:
            o.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{mt}" y2="{mt+ph}" stroke="var(--border)" stroke-width="1" stroke-opacity=".55"/>')
            o.append(f'<text x="{X(t):.1f}" y="{mt+ph+16}" text-anchor="middle" fill="var(--text-tertiary)" style="font-family:{MONO};font-size:11px">{xfmt(t)}</text>')
    o.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="var(--border-light)"/>')
    o.append(f'<text x="{ml+pw/2}" y="{mt+ph+36}" text-anchor="middle" fill="var(--text-secondary)" style="font-weight:600">{esc(xlabel)}</text>')
    o.append(f'<text transform="translate(15,{mt+ph/2}) rotate(-90)" text-anchor="middle" fill="var(--text-secondary)" style="font-weight:600">{esc(ylabel)}</text>')
    for b in bands:
        pts = [(X(a), Y(c)) for a, c in zip(b['x'], b['yhi'])] + [(X(a), Y(c)) for a, c in reversed(list(zip(b['x'], b['ylo'])))]
        o.append(f'<polygon {clip} points="{" ".join("%.1f,%.1f" % p for p in pts)}" fill="{COL[b.get("color","danger")]}" fill-opacity="{b.get("opacity",0.14)}" stroke="none"/>')
    for s in series:
        if s.get('fill_to') is not None:
            base = s['fill_to'] if isinstance(s['fill_to'], list) else [s['fill_to']] * len(s['x'])
            pts = [(X(a), Y(c)) for a, c in zip(s['x'], s['y'])] + [(X(a), Y(c)) for a, c in reversed(list(zip(s['x'], base)))]
            o.append(f'<polygon {clip} points="{" ".join("%.1f,%.1f" % p for p in pts)}" fill="{COL[s.get("color","ink")]}" fill-opacity="{s.get("fill_opacity",0.12)}" stroke="none"/>')
    for v, lab, c, dash in hlines:
        o.append(f'<line x1="{ml}" x2="{ml+pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{COL[c]}" stroke-width="1.3" stroke-dasharray="{dash}"/>')
        if lab:
            o.append(f'<text x="{ml+pw-6}" y="{Y(v)-5:.1f}" text-anchor="end" fill="{COL[c]}" style="font-size:12.5px;font-weight:600">{esc(lab)}</text>')
    for v, lab, c, dash in vlines:
        o.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{mt}" y2="{mt+ph}" stroke="{COL[c]}" stroke-width="1.2" stroke-dasharray="{dash}"/>')
        if lab:
            o.append(f'<text x="{X(v)+5:.1f}" y="{mt+13}" fill="{COL[c]}" style="font-size:12.5px;font-weight:600">{esc(lab)}</text>')
    for s in series:
        pts = ' '.join('%.1f,%.1f' % (X(a), Y(c)) for a, c in zip(s['x'], s['y']) if c is not None)
        dash = f' stroke-dasharray="{s["dash"]}"' if s.get('dash') else ''
        if s.get('marker'):
            for a, c in zip(s['x'], s['y']):
                o.append(f'<circle {clip} cx="{X(a):.1f}" cy="{Y(c):.1f}" r="3.6" fill="var(--sheet)" stroke="{COL[s.get("color","ink")]}" stroke-width="1.8"/>')
        if s.get('noline'):
            continue
        o.append(f'<polyline {clip} points="{pts}" fill="none" stroke="{COL[s.get("color","ink")]}" stroke-width="{s.get("width",2)}" stroke-linejoin="round"{dash}/>')
    for x, y, text, anchor, c in notes:
        o.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" text-anchor="{anchor}" fill="{COL[c]}" style="font-size:12.5px;font-weight:600">{esc(text)}</text>')
    if legend:
        items = [s for s in series if s.get('label')]
        cw = pw / 2
        for i, s in enumerate(items):
            lx = ml + (i % 2) * cw; ly = mt + ph + 56 + 20 * (i // 2)
            dash = f' stroke-dasharray="{s["dash"]}"' if s.get('dash') else ''
            o.append(f'<line x1="{lx:.1f}" x2="{lx+22:.1f}" y1="{ly-4}" y2="{ly-4}" stroke="{COL[s.get("color","ink")]}" stroke-width="{max(2, s.get("width",2))}"{dash}/>')
            o.append(f'<text x="{lx+28:.1f}" y="{ly}" fill="var(--text-secondary)">{esc(s["label"])}</text>')
    o.append('</svg>')
    return ''.join(o)
