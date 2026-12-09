#!/usr/bin/env python3
"""Trivizard channel art: logo (800x800) and banner (2560x1440, text inside the 1546x423 safe area).
Usage: python3 -I channel3/brand.py OUTDIR"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channel2'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import bwlkit as K

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
F = lambda s, w='Black': K.font(f'Inter:style={w}', s)
NAVY, NAVY2, ORANGE, GOLD, PURPLE, PURPLE2, WHITE = (14, 20, 58), (40, 30, 110), (255, 158, 40), (255, 214, 90), (112, 60, 220), (70, 34, 160), (255, 255, 255)


def gradient(w, h, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1)[..., None]
    a = np.array(NAVY2, np.float32) * (1 - d) + np.array(NAVY, np.float32) * d
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


def star(d, cx, cy, R, col, n=5, k=0.45, rot=-90):
    pts = []
    for i in range(n * 2):
        r = R if i % 2 == 0 else R * k
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=col)


def sparkles(im, n, seed, box):
    rnd = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])
        star(d, x, y, rnd.uniform(3, 9), (255, 255, 255, rnd.randint(60, 170)), n=4, k=0.3)


def mark(S):
    """Wizard hat sitting on a big glowing question mark, drawn at size S (RGBA)."""
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    # question mark with glow
    q = Image.new('RGBA', (S, S), (0, 0, 0, 0)); dq = ImageDraw.Draw(q)
    dq.text((S * 0.5, S * 0.66), '?', font=F(int(S * 0.62)), fill=ORANGE, anchor='mm')
    glow = q.filter(ImageFilter.GaussianBlur(S * 0.035))
    im.alpha_composite(glow); im.alpha_composite(glow); im.alpha_composite(q)
    # hat
    h = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(h)
    tip, bl, br = (S * 0.62, S * 0.02), (S * 0.30, S * 0.36), (S * 0.70, S * 0.36)
    d.polygon([tip, (S * 0.56, S * 0.14), bl, br], fill=PURPLE)
    d.polygon([tip, (S * 0.56, S * 0.14), (S * 0.46, S * 0.36), bl], fill=PURPLE2)            # shaded side
    d.polygon([(S * 0.335, S * 0.30), (S * 0.665, S * 0.30), (S * 0.68, S * 0.34), (S * 0.32, S * 0.34)], fill=GOLD)  # band
    d.ellipse([S * 0.16, S * 0.33, S * 0.84, S * 0.42], fill=PURPLE2)                       # brim
    d.ellipse([S * 0.18, S * 0.33, S * 0.82, S * 0.40], fill=PURPLE)
    star(d, S * 0.55, S * 0.22, S * 0.045, GOLD); star(d, S * 0.44, S * 0.27, S * 0.022, WHITE)
    star(d, S * 0.60, S * 0.10, S * 0.018, WHITE)
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sh.paste((0, 0, 0, 120), mask=h.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * 0.02)), (0, int(S * 0.015)))
    im.alpha_composite(h)
    return im


# logo 800x800 (YouTube crops to a circle)
L = 800
lg = gradient(L, L, L / 2, L * 0.45, L * 0.62)
sparkles(lg, 26, 3, (40, 40, L - 40, L - 40))
ImageDraw.Draw(lg).ellipse([14, 14, L - 14, L - 14], outline=ORANGE, width=10)
lg.alpha_composite(mark(620), (90, 92))
lg.convert('RGB').save(os.path.join(OUT, 'trivizard-logo.png'))

# banner 2560x1440; everything important inside x 507..2053, y 508..931
BW, BH = 2560, 1440
bn = gradient(BW, BH, BW / 2, BH / 2, BW * 0.55)
sparkles(bn, 160, 7, (0, 0, BW, BH))
d = ImageDraw.Draw(bn)
for i, (x, y, r) in enumerate([(380, 420, 70), (2180, 1010, 80), (300, 1060, 40), (2290, 400, 45)]):  # decorative orbs outside safe area
    d.ellipse([x - r, y - r, x + r, y + r], outline=(*ORANGE, 90), width=6)
m = mark(400); bn.alpha_composite(m, (560, 520))
d.text((990, 640), 'TRIVIZARD', font=F(170), fill=WHITE, anchor='lm')
d.text((996, 790), 'TRIVIA QUIZZES  •  TEST YOUR BRAIN', font=F(52, 'Bold'), fill=GOLD, anchor='lm')
d.rounded_rectangle([996, 840, 1556, 912], radius=36, fill=ORANGE)
d.text((1276, 876), 'NEW QUIZ EVERY WEEK', font=F(36, 'ExtraBold'), fill=NAVY, anchor='mm')
bn.convert('RGB').save(os.path.join(OUT, 'trivizard-banner.png'))
print('ok')
