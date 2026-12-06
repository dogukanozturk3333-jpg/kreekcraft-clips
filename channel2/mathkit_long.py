"""Shared 16:9 drawing helpers for the Brain Warp Lab long-form math videos (mathtest_long, mathviral_long)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from bwlkit import font, logo
from mathtest_data import num_txt
W, H = 1920, 1080
INK, CARD = (24, 18, 48), (250, 248, 255)
# ---------------------------------------------------------------- background
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = np.array([16, 10, 42], np.float32) + np.array([26, 8, 40], np.float32) * (yy / H)[..., None]
for cx, cy, r, col in ((0.12, 0.15, 0.5, (110, 50, 210)), (0.9, 0.85, 0.55, (20, 130, 160)), (0.55, -0.1, 0.35, (200, 50, 160))):
    g += np.array(col, np.float32) * 0.33 * np.exp(-(((xx / W - cx) * W / H) ** 2 + (yy / H - cy) ** 2) / r ** 2)[..., None]
BG = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA'); del yy, xx, g

def shadow(d, xy, s, f, col, off=5, anchor='mm'):
    d.text((xy[0] + off, xy[1] + off), s, font=f, fill=(0, 0, 0), anchor=anchor); d.text(xy, s, font=f, fill=col, anchor=anchor)

def pill(d, text, cx, cy, fill, size=40, ink=(20, 12, 40), pad=34):
    f = font('Inter Black', size); w = f.getlength(text)
    d.rounded_rectangle([cx - w / 2 - pad, cy - size * 0.85, cx + w / 2 + pad, cy + size * 0.85], int(size * 0.85), fill=fill)
    d.text((cx, cy + 2), text, font=f, fill=ink, anchor='mm')

# ---------------------------------------------------------------- expression layout
def segments(toks, size):
    """-> [(text, x, width, token_index, is_sup)], total width. Operators get spacing; 2(…) keeps no space."""
    f, fs = font('Inter Black', size), font('Inter Black', int(size * 0.58)); gap = size * 0.30
    out, x = [], 0.0
    for i, (k, v) in enumerate(toks):
        if k == 'n': s, ff, sup = num_txt(v), f, False
        elif k == '^': s, ff, sup = str(v), fs, True
        else: s, ff, sup = k, f, False
        pre = post = 0.0
        if k in '+−×÷': pre = post = gap
        w = ff.getlength(s)
        x += pre; out.append((s, x, w, i, sup)); x += w + post
        if sup: x += size * 0.04
    return out, x

def draw_expr(d, toks, cx, cy, size, col=INK, hl=None, hl_col=(255, 214, 60), new_idx=None, prefix='', alpha=255):
    segs, w = segments(toks, size)
    f = font('Inter Black', size); fs = font('Inter Black', int(size * 0.58))
    pw = f.getlength(prefix) if prefix else 0
    x0 = cx - (w + pw) / 2 + pw
    if prefix: d.text((x0 - pw, cy), prefix, font=f, fill=col + (alpha,), anchor='lm')
    if hl:
        a = [s for s in segs if hl[0] <= s[3] < hl[1]]
        xa, xb = x0 + a[0][1] - size * 0.14, x0 + a[-1][1] + a[-1][2] + size * 0.14
        d.rounded_rectangle([xa, cy - size * 0.62, xb, cy + size * 0.62], int(size * 0.22), fill=hl_col + (alpha,))
    for s, x, sw, i, sup in segs:
        c = (220, 40, 150) if i == new_idx else col
        if sup: d.text((x0 + x, cy - size * 0.36), s, font=fs, fill=c + (alpha,), anchor='lm')
        else: d.text((x0 + x, cy), s, font=f, fill=c + (alpha,), anchor='lm')
    return w + pw

def fit(toks, start, maxw):
    s = start
    while segments(toks, s)[1] > maxw and s > 40: s -= 4
    return s


def card(im, box=(150, 140, 1770, 900)):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([box[0] + 10, box[1] + 14, box[2] + 10, box[3] + 14], 46, fill=(0, 0, 0, 90))
    im.alpha_composite(sh); ImageDraw.Draw(im).rounded_rectangle(box, 46, fill=CARD + (255,))

def timer(d, u, left, cx=960, cy=968, R=56):
    col = (255, 214, 60) if left > 2 else (255, 80, 90)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(20, 15, 35)); d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * (1 - u), fill=col, width=11)
    d.text((cx, cy + 2), str(left), font=font('Inter Black', 58), fill=col, anchor='mm')
