"""Box Pop Quiz watermark (anti-reupload): round logo + @boxpopquiz, plus a faint second mark inside the picture
so a crop of one edge does not remove it. Built once per frame size and alpha-composited on every frame."""
import os
from functools import lru_cache
from PIL import Image, ImageDraw
from bwlkit import font

HANDLE = '@boxpopquiz'
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brand', 'boxpopquiz-logo.png')

def _badge(h, alpha):
    lg = Image.open(LOGO).convert('RGBA').resize((h, h), Image.LANCZOS)
    m = Image.new('L', (h, h), 0); ImageDraw.Draw(m).ellipse([0, 0, h - 1, h - 1], fill=alpha); lg.putalpha(m)
    f = font('Inter Black', int(h * 0.5)); tw = int(ImageDraw.Draw(lg).textlength(HANDLE, font=f))
    im = Image.new('RGBA', (h + 14 + tw + 6, h + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    im.alpha_composite(lg, (0, 0))
    d.text((h + 16, h // 2 + 3), HANDLE, font=f, fill=(0, 0, 0, int(alpha * 0.6)), anchor='lm')
    d.text((h + 14, h // 2), HANDLE, font=f, fill=(255, 255, 255, alpha), anchor='lm')
    return im

def _faint(size, alpha):
    f = font('Inter Black', size); d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    tw = int(d.textlength(HANDLE, font=f)); im = Image.new('RGBA', (tw + 8, size + 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 4), HANDLE, font=f, fill=(255, 255, 255, alpha), anchor='la'); return im

@lru_cache(maxsize=4)
def overlay(w, h):
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if h > w:   # 9:16 Short: badge under the title, faint mark between the boxes and the bottom caption
        b = _badge(64, 215); ov.alpha_composite(b, ((w - b.width) // 2, 400))
        fm = _faint(34, 70); ov.alpha_composite(fm, ((w - fm.width) // 2, 1570))
    else:       # 16:9 long video: badge top-left, faint mark bottom-right
        b = _badge(58, 210); ov.alpha_composite(b, (36, 30))
        fm = _faint(30, 80); ov.alpha_composite(fm, (w - fm.width - 40, h - fm.height - 24))
    return ov

def stamp(im):
    """Return im (RGBA PIL image) with the watermark composited on top."""
    im.alpha_composite(overlay(im.width, im.height)); return im
