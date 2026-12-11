#!/usr/bin/env python3
"""Placeholder hero, OG card and thumbnail for a new article until its photograph arrives.
A drawing-sheet long section: faint grid, ground line, steady grade and a max/min envelope that differ per slug.
usage: python3 scripts/placeholder_hero.py <slug> [<slug>...]   (writes <slug>.webp, og-<slug>.jpg, thumbs/<slug>.webp)"""
import sys, math, hashlib, os
from PIL import Image, ImageDraw, ImageFilter

def curve(seed, n, amp, base, W, H, phase=0.0):
    pts = []
    for i in range(n + 1):
        x = i / n
        y = base + amp * (math.sin(2 * math.pi * (x * (1.5 + seed % 3 * 0.5)) + phase) * math.exp(-1.6 * x)
                          + 0.25 * math.sin(2 * math.pi * x * (5 + seed % 4) + phase * 2))
        pts.append((x * W, y * H))
    return pts

def draw(slug):
    h = int(hashlib.md5(slug.encode()).hexdigest(), 16)
    W, H = 2752, 1536
    im = Image.new('RGB', (W, H), (16, 22, 26))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 64): d.line([(x, 0), (x, H)], fill=(24, 32, 37) if x % 320 else (32, 43, 49), width=2)
    for y in range(0, H, 64): d.line([(0, y), (W, y)], fill=(24, 32, 37) if y % 320 else (32, 43, 49), width=2)
    g = [(i / 40 * W, H * (0.80 - 0.12 * math.sin(i / 40 * math.pi * (1 + h % 2)) * ((h >> 3) % 5) / 4)) for i in range(41)]
    d.polygon(g + [(W, H), (0, H)], fill=(22, 29, 33)); d.line(g, fill=(90, 104, 110), width=5)
    d.line([(0, H * 0.34), (W, H * 0.52)], fill=(120, 136, 142), width=4)
    ph = (h % 628) / 100
    hi = curve(h, 300, 0.10, 0.30, W, H, ph); lo = curve(h >> 5, 300, 0.10, 0.56, W, H, ph + 1.1)
    d.polygon(hi + lo[::-1], fill=(18, 52, 52))
    d.line(hi, fill=(212, 120, 70), width=7); d.line(lo, fill=(45, 180, 165), width=7)
    for k in range(6):
        x = (0.12 + 0.15 * k) * W; d.line([(x, H * 0.86), (x, H * 0.9)], fill=(90, 104, 110), width=4)
    im = im.filter(ImageFilter.GaussianBlur(1.2)).resize((1376, 768), Image.LANCZOS)
    im.save(f'{slug}.webp', 'WEBP', quality=78)
    og = im.resize((1376, int(1376 * 630 / 1200)), Image.LANCZOS)
    top = (og.height - 768) // 2 if og.height > 768 else 0
    og = im.crop((0, (768 - 717) // 2, 1376, (768 - 717) // 2 + 717)).resize((1200, 630), Image.LANCZOS)
    og.save(f'og-{slug}.jpg', 'JPEG', quality=82)
    th = im.crop((int((1376 - 768 * 1.6) / 2), 0, int((1376 - 768 * 1.6) / 2 + 768 * 1.6), 768)).resize((320, 200), Image.LANCZOS)
    th.save(f'thumbs/{slug}.webp', 'WEBP', quality=78)
    print(slug, os.path.getsize(f'{slug}.webp') // 1024, 'KB')

if __name__ == '__main__':
    for s in sys.argv[1:]: draw(s)
