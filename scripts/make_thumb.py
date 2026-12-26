#!/usr/bin/env python3
"""Card pictures: the whole top picture of an article, nothing trimmed, 640x360, toned like the drawing sheets.

  python3 scripts/make_thumb.py <slug> [<slug>...]    writes thumbs/<slug>.webp from <slug>.webp
  python3 scripts/make_thumb.py --all                 every picture that has a card
A picture that is not 16:9 keeps its full width and height; the space beside it is a soft copy of the picture itself."""
import os, sys
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade_photos import plate          # also moves to the site folder
W, H = 640, 360
SOURCE = {'water-hammer-control-valve': 'water_hammer_control_valve_v2', 'pre-charge-pressure': 'IMG_4656'}


def whole(im):
    im = im.convert('RGB')
    if abs(im.width / im.height - W / H) < .02:          # 1376x768 and the like: a hair off 16:9
        return im.resize((W, H), Image.LANCZOS)
    k = max(W / im.width, H / im.height)
    back = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (back.width - W) // 2, (back.height - H) // 2
    back = back.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(22))
    k = min(W / im.width, H / im.height)
    front = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    back.paste(front, ((W - front.width) // 2, (H - front.height) // 2))
    return back


def make(slug):
    src = SOURCE.get(slug, slug) + '.webp'
    if not os.path.exists(src):
        return print('no large picture for', slug)
    plate(whole(Image.open(src))).save('thumbs/%s.webp' % slug, 'WEBP', quality=72, method=6)


if __name__ == '__main__':
    a = sys.argv[1:] or sys.exit(__doc__)
    for s in (sorted(f[:-5] for f in os.listdir('thumbs') if f.endswith('.webp')) if a == ['--all'] else a):
        make(s)
