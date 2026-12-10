#!/usr/bin/env python3
"""Nebulull channel art: logo 800x800 and banner 2560x1440 (text inside the 1546x423 safe area).
Usage: python3 -I channel4/brand.py OUTDIR"""
import os, sys, math, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)


@functools.lru_cache(None)
def F(style, s):
    return ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', f'Inter Display:style={style}'], capture_output=True, text=True).stdout, s)


def noise(w, h, seed, scales=(0.35, 0.15, 0.06)):
    rng = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32)
    for k, sc in enumerate(scales):
        sw, sh = max(2, int(w * sc / 10)), max(2, int(h * sc / 10))
        small = Image.fromarray((rng.random((sh, sw)) * 255).astype(np.uint8))
        acc += np.asarray(small.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(w * 0.004)), np.float32) / 255 * (0.6 ** k)
    acc -= acc.min(); return acc / acc.max()


def nebula(w, h, seed, cx, cy, r):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - cx) / r, (yy - cy) / (r * 0.75))
    base = np.array([8, 6, 30], np.float32) + np.array([30, 16, 70], np.float32) * np.clip(1 - d * 0.6, 0, 1)[..., None]
    n1, n2 = noise(w, h, seed), noise(w, h, seed + 1)
    falloff = np.clip(1.25 - d, 0, 1) ** 1.6
    purple = np.array([150, 70, 230], np.float32); teal = np.array([40, 190, 230], np.float32); pink = np.array([240, 90, 190], np.float32)
    a = (np.clip(n1 - 0.35, 0, 1) * 1.6 * falloff)[..., None]
    b = (np.clip(n2 - 0.45, 0, 1) * 1.8 * falloff)[..., None]
    c = (np.clip(n1 * n2 - 0.3, 0, 1) * 2.0 * falloff)[..., None]
    img = base + purple * a + teal * b * 0.8 + pink * c * 0.7
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def stars(im, n, seed, box=None):
    rnd = random.Random(seed); d = ImageDraw.Draw(im); w, h = im.size; box = box or (0, 0, w, h)
    for _ in range(n):
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3]); r = rnd.choice([0.6, 0.8, 1, 1.3, 1.8])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(90, 230)))
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    for _ in range(n // 25):
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3]); r = rnd.uniform(2.5, 4)
        dg.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255))
        dg.line([(x - r * 4, y), (x + r * 4, y)], fill=(255, 255, 255, 120), width=1); dg.line([(x, y - r * 4), (x, y + r * 4)], fill=(255, 255, 255, 120), width=1)
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(1.2))); im.alpha_composite(glow)


def moon(S):
    """Glowing crescent moon (RGBA, S x S)."""
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    d.ellipse([S * 0.18, S * 0.18, S * 0.82, S * 0.82], fill=255)
    d.ellipse([S * 0.36, S * 0.10, S * 0.96, S * 0.70], fill=0)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    shade = np.clip(1 - np.hypot(xx - S * 0.3, yy - S * 0.6) / (S * 0.6), 0, 1)
    col = np.stack([255 - 20 * (1 - shade), 236 - 30 * (1 - shade), 200 - 50 * (1 - shade)], -1)
    body = Image.fromarray(col.astype(np.uint8)).convert('RGBA'); body.putalpha(m)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    for blur, a in ((S * 0.08, 150), (S * 0.03, 200)):
        g = Image.new('RGBA', (S, S), (255, 214, 150, 0)); g.putalpha(m.point(lambda v: v * a // 255)); out.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
    out.alpha_composite(body)
    return out


def spaced(d, xy, txt, font, fill, spacing, anchor_center=True):
    widths = [font.getlength(ch) for ch in txt]; total = sum(widths) + spacing * (len(txt) - 1)
    x = xy[0] - total / 2 if anchor_center else xy[0]
    for ch, w in zip(txt, widths):
        d.text((x, xy[1]), ch, font=font, fill=fill, anchor='lm'); x += w + spacing
    return total


# logo
L = 800
lg = nebula(L, L, 11, L * 0.45, L * 0.5, L * 0.55)
stars(lg, 260, 4)
mo = moon(520); lg.alpha_composite(mo, (110, 60))
d = ImageDraw.Draw(lg)
t = Image.new('RGBA', (L, L), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
spaced(dt, (L / 2, 640), 'NEBULULL', F('Light', 76), (255, 255, 255, 255), 10)
lg.alpha_composite(t.filter(ImageFilter.GaussianBlur(6))); lg.alpha_composite(t)
lg.convert('RGB').save(os.path.join(OUT, 'nebulull-logo.png'))

# banner: safe area x 507..2053, y 508..931
BW, BH = 2560, 1440
bn = nebula(BW, BH, 21, BW * 0.5, BH * 0.5, BW * 0.42)
stars(bn, 1400, 9)
mo = moon(360); bn.alpha_composite(mo, (560, 540))
t = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
spaced(dt, (970, 668), 'NEBULULL', F('Light', 150), (255, 255, 255, 255), 22, anchor_center=False)
spaced(dt, (976, 800), 'SLEEP FREQUENCIES  ·  ZODIAC  ·  DEEP RELAXATION', F('Regular', 33), (205, 190, 255, 255), 4, anchor_center=False)
dt.line([(976, 748), (1560, 748)], fill=(255, 214, 150, 160), width=2)
bn.alpha_composite(t.filter(ImageFilter.GaussianBlur(8))); bn.alpha_composite(t)
bn.convert('RGB').save(os.path.join(OUT, 'nebulull-banner.png'))
print('ok')
