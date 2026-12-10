#!/usr/bin/env python3
"""Nebulull sleep visuals.
  loop  OUT.mp4 [seconds]  -> seamless 1920x1080 24 fps loop: drifting nebula, parallax stars that twinkle,
                              glowing crescent moon, one faint shooting star (master quality, crf 14)
  title OUT.png "LINE1" "LINE2" -> transparent 1920x1080 title card for the opening
  thumb OUT.jpg "BIG" "SMALL" "TAG" -> 1280x720 thumbnail
Usage: python3 -I channel4/sleep_video.py MODE ..."""
import os, sys, math, random, subprocess, functools
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = int(os.environ.get('NEB_W', 1920)), int(os.environ.get('NEB_H', 1080)), 24
SEED = int(os.environ.get('NEB_SEED', 31))
PAL = os.environ.get('NEB_PAL', 'violet')
MOON_LEFT = os.environ.get('NEB_MOON', 'right') == 'left'
PALS = {'violet': ((120, 58, 205), (40, 150, 205), (225, 90, 175)),
        'teal': ((40, 90, 200), (30, 185, 200), (120, 120, 235)),
        'rose': ((150, 50, 160), (90, 80, 210), (245, 110, 150)),
        'gold': ((210, 145, 45), (120, 65, 140), (255, 215, 120))}
M = 160  # margin for drift


@functools.lru_cache(None)
def F(style, s):
    return ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', f'Inter Display:style={style}'], capture_output=True, text=True).stdout, s)


def fbm(w, h, seed, base=3, octaves=8, pers=0.55):
    rng = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for k in range(octaves):
        cx = base * 2 ** k; cy = max(2, int(cx * h / w))
        g = Image.fromarray(rng.random((cy + 1, cx + 1)).astype(np.float32), 'F')
        acc += np.asarray(g.resize((w, h), Image.BICUBIC), np.float32) * amp; tot += amp; amp *= pers
    acc /= tot; acc -= acc.min(); return acc / acc.max()


def noise(w, h, seed, scales=None):
    return fbm(w, h, seed, 3, 5, 0.5)


def nebula(w, h, seed, cx, cy, r):
    from scipy.ndimage import map_coordinates
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    q, p = fbm(w, h, seed), fbm(w, h, seed + 1)
    wx = xx + (q - 0.5) * w * 0.22; wy = yy + (p - 0.5) * h * 0.22
    base_n = fbm(w, h, seed + 2, 2, 9, 0.6)
    n = map_coordinates(base_n, [np.clip(wy, 0, h - 1), np.clip(wx, 0, w - 1)], order=1)
    n = (n - n.min()) / (n.max() - n.min())
    # diagonal milky band + soft radial falloff
    ang = math.radians(-18); dist = np.abs((xx - cx) * math.sin(ang) + (yy - cy) * math.cos(ang)) / (h * 0.42)
    band = np.exp(-dist ** 2 * 1.6) * np.clip(1.25 - np.hypot((xx - cx) / (w * 0.75), (yy - cy) / (h * 0.9)), 0, 1)
    dens = np.clip((n - 0.26) / 0.7, 0, 1) ** 1.5 * band
    colf = fbm(w, h, seed + 3, 2, 5, 0.5)
    purple, teal, pink = (np.array(c, np.float32) for c in PALS[PAL]); core = np.array([255, 205, 235], np.float32)
    mixc = np.clip((colf - 0.35) * 2.2, 0, 1)[..., None]
    col = purple * (1 - mixc) + teal * mixc
    hi = np.clip((dens - 0.35) * 2.0, 0, 1)[..., None]
    col = col * (1 - hi * 0.6) + pink * hi * 0.6
    dust = np.clip((fbm(w, h, seed + 4, 4, 7, 0.55) - 0.55) * 3.0, 0, 1) * band
    base = np.array([4, 3, 16], np.float32) + np.array([18, 10, 44], np.float32) * band[..., None]
    img = base + col * dens[..., None] * 1.7 + core * (np.clip(dens - 0.6, 0, 1) ** 2)[..., None] * 1.4
    img *= (1 - 0.75 * dust)[..., None]
    img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    return Image.blend(img, img.filter(ImageFilter.GaussianBlur(3)), 0.5)


def star_layer(w, h, n, seed, rmax, amin, amax):
    rnd = random.Random(seed); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h); r = rnd.uniform(0.5, rmax)
        tint = rnd.choice([(255, 255, 255), (220, 230, 255), (255, 240, 220), (235, 220, 255)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=tint + (rnd.randint(amin, amax),))
    return im


def moon(S):
    """Crescent body + glow on a padded canvas (S + 2*PAD) so the glow never clips; paste at (x - PAD, y - PAD)."""
    P = int(S * 0.45); C = S + 2 * P
    m = Image.new('L', (C, C), 0); d = ImageDraw.Draw(m)
    d.ellipse([P + S * 0.18, P + S * 0.18, P + S * 0.82, P + S * 0.82], fill=255)
    d.ellipse([P + S * 0.36, P + S * 0.10, P + S * 0.96, P + S * 0.70], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(S * 0.004))
    yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
    shade = np.clip(1 - np.hypot(xx - P - S * 0.3, yy - P - S * 0.6) / (S * 0.6), 0, 1)
    tex = fbm(C, C, 77, 3, 5, 0.5) * 0.12
    col = np.stack([255 - 22 * (1 - shade) - 60 * tex, 238 - 32 * (1 - shade) - 60 * tex, 205 - 52 * (1 - shade) - 50 * tex], -1)
    body = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert('RGBA'); body.putalpha(m)
    glow = Image.new('RGBA', (C, C), (0, 0, 0, 0))
    for blur, a in ((S * 0.16, 120), (S * 0.07, 170), (S * 0.025, 200)):
        g = Image.new('RGBA', (C, C), (255, 210, 150, 0)); g.putalpha(m.point(lambda v: v * a // 255)); glow.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))
    return body, glow, P


def spaced(d, xy, txt, font, fill, spacing):
    widths = [font.getlength(ch) for ch in txt]; total = sum(widths) + spacing * (len(txt) - 1)
    x = xy[0] - total / 2
    for ch, w in zip(txt, widths):
        d.text((x, xy[1]), ch, font=font, fill=fill, anchor='lm'); x += w + spacing
    return total


def glow_text(base, draw_fn, blur):
    t = Image.new('RGBA', base.size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(t))
    base.alpha_composite(t.filter(ImageFilter.GaussianBlur(blur))); base.alpha_composite(t)


# ---------------- loop renderer ----------------
G = {}


def init(T):
    random.seed(3)
    CW, CH = W + 2 * M, H + 2 * M
    G['T'] = T
    G['neb'] = nebula(CW, CH, SEED, CW * (0.58 if MOON_LEFT else 0.42), CH * 0.55, max(CW, CH) * 0.45)
    G['far_a'] = star_layer(CW + 200, CH + 200, 1500, 1, 0.9, 60, 170)
    G['far_b'] = star_layer(CW + 200, CH + 200, 1500, 2, 0.9, 60, 170)
    G['near'] = star_layer(CW + 400, CH + 400, 260, 3, 1.6, 150, 255)
    G['near'] = Image.alpha_composite(G['near'].filter(ImageFilter.GaussianBlur(2)), G['near'])
    rnd = random.Random(9)
    G['bright'] = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2.0, 3.2), rnd.choice([2, 3, 4, 5, 6, 8]), rnd.random() * 6.28) for _ in range(34)]
    sp = Image.new('RGBA', (41, 41), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    d.line([(0, 20), (40, 20)], fill=(255, 255, 255, 110)); d.line([(20, 0), (20, 40)], fill=(255, 255, 255, 110))
    sp = sp.filter(ImageFilter.GaussianBlur(0.8)); d = ImageDraw.Draw(sp); d.ellipse([17, 17, 23, 23], fill=(255, 255, 255, 255))
    G['sprite'] = Image.alpha_composite(sp.filter(ImageFilter.GaussianBlur(2.5)), sp)
    G['moon'], G['mglow'], G['mpad'] = moon(330)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip((np.hypot((xx - W / 2) / (W * 0.62), (yy - H / 2) / (H * 0.62)) - 0.55) * 1.3, 0, 1) ** 1.4
    vig = Image.new('RGBA', (W, H), (0, 0, 0, 0)); vig.putalpha(Image.fromarray((v * 215).astype(np.uint8))); G['vig'] = vig
    wm = Image.new('RGBA', (W, H), (0, 0, 0, 0)); spaced(ImageDraw.Draw(wm), (W - 140, H - 52), 'NEBULULL', F('Light', 22), (255, 255, 255, 70), 6); G['wm'] = wm


def shift(im, ox, oy):
    return im.transform((W, H), Image.AFFINE, (1, 0, ox, 0, 1, oy), resample=Image.BICUBIC)


def frame(i):
    T = G['T']; t = i / FPS; ph = 2 * math.pi * t / T
    ox, oy = math.cos(ph), math.sin(ph)
    fr = shift(G['neb'], M + 110 * ox, M + 60 * oy).convert('RGBA')
    fa = 0.55 + 0.45 * math.sin(2 * math.pi * t / (T / 6))
    for lay, a in ((G['far_a'], fa), (G['far_b'], 1.05 - fa)):
        s = shift(lay, M + 100 + 70 * ox, M + 100 + 40 * oy); r, g, b, al = s.split()
        s.putalpha(al.point(lambda p, a=a: int(p * a))); fr.alpha_composite(s)
    fr.alpha_composite(shift(G['near'], M + 200 + 170 * ox, M + 200 + 95 * oy))
    for (x, y, sc, per, p0) in G['bright']:
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(2 * math.pi * t / (T / per) + p0))
        sp = G['sprite'].resize((int(41 * sc / 2.6), int(41 * sc / 2.6)), Image.BILINEAR)
        r, g, b, al = sp.split(); sp.putalpha(al.point(lambda p, a=a: int(p * a)))
        fr.alpha_composite(sp, (int((x - 130 * ox) % W) - sp.width // 2, int((y - 72 * oy) % H) - sp.height // 2))
    # shooting star, once per loop
    st = t - T * 0.62
    if 0 <= st < 1.4:
        k = st / 1.4; x0, y0 = 300 + 900 * k, 160 + 260 * k; a = math.sin(math.pi * k)
        ss = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ss)
        for j in range(18):
            q = j / 18; d.line([(x0 - 140 * q, y0 - 40 * q), (x0 - 140 * (q + 1 / 18), y0 - 40 * (q + 1 / 18))], fill=(255, 245, 230, int(200 * a * (1 - q))), width=2)
        fr.alpha_composite(ss.filter(ImageFilter.GaussianBlur(0.8)))
    # moon with breathing glow
    gb = 0.8 + 0.2 * math.sin(2 * math.pi * t / (T / 4))
    mg = G['mglow'].copy(); r, g, b, al = mg.split(); mg.putalpha(al.point(lambda p: int(p * gb)))
    mx, my = int(W * (0.08 if MOON_LEFT else 0.75)) - G['mpad'], int(H * 0.11) - G['mpad'] + int(round(6 * math.sin(ph)))
    fr.alpha_composite(mg, (mx, my)); fr.alpha_composite(G['moon'], (mx, my))
    fr.alpha_composite(G['vig']); fr.alpha_composite(G['wm'])
    return fr.convert('RGB').tobytes()


def render_loop(out, T, secs=None):
    n = int((secs or T) * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    with Pool(4, initializer=init, initargs=(T,)) as pool:
        for k, b in enumerate(pool.imap(frame, range(n), chunksize=8)):
            ff.stdin.write(b)
            if k % 1440 == 0:
                print('frame', k, '/', n, flush=True)
    ff.stdin.close(); ff.wait(); print('ok', out)


def title_card(out, l1, l2):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    def dr(d):
        spaced(d, (W / 2, H * 0.47), l1, F('Light', 120), (255, 255, 255, 255), 10)
        d.line([(W / 2 - 230, H * 0.555), (W / 2 + 230, H * 0.555)], fill=(255, 214, 150, 190), width=2)
        spaced(d, (W / 2, H * 0.61), l2, F('Regular', 34), (215, 200, 255, 255), 7)
    shade = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(shade).ellipse([W * 0.2, H * 0.3, W * 0.8, H * 0.75], fill=(4, 2, 16, 120))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(90)))
    glow_text(im, dr, 10); im.save(out); print('ok', out)


def short_card(out, l1, l2, l3):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shade = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(shade).ellipse([-W * 0.1, H * 0.22, W * 1.1, H * 0.52], fill=(4, 2, 16, 140))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(80)))
    def dr(d):
        spaced(d, (W / 2, H * 0.32), l1, F('Light', 104), (255, 255, 255, 255), 6)
        d.line([(W / 2 - 200, H * 0.365), (W / 2 + 200, H * 0.365)], fill=(255, 214, 150, 200), width=3)
        spaced(d, (W / 2, H * 0.40), l2, F('Regular', 50), (230, 215, 255, 255), 8)
        spaced(d, (W / 2, H * 0.445), l3, F('Regular', 34), (255, 222, 170, 255), 4)
    glow_text(im, dr, 10); im.save(out); print('ok', out)


def thumb(out, big, small, tag):
    TW, TH = 1280, 720
    im = nebula(TW, TH, SEED, TW * 0.4, TH * 0.55, TW * 0.5).convert('RGBA')
    im.alpha_composite(star_layer(TW, TH, 700, 5, 1.1, 90, 230))
    body, glow, P = moon(420); im.alpha_composite(glow, (820 - P, 40 - P)); im.alpha_composite(glow, (820 - P, 40 - P)); im.alpha_composite(body, (820 - P, 40 - P))
    def dr(d):
        d.text((70, 250), big, font=F('Bold', 150), fill=(255, 255, 255, 255), anchor='lm')
        d.text((76, 395), small, font=F('SemiBold', 74), fill=(255, 222, 160, 255), anchor='lm')
        x = 80
        for ch in tag:
            d.text((x, 520), ch, font=F('Medium', 46), fill=(225, 210, 255, 255), anchor='lm'); x += F('Medium', 46).getlength(ch) + 7
    sh = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 120, 760, 600], fill=(3, 2, 14, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(80)))
    glow_text(im, dr, 9)
    im.convert('RGB').save(out, quality=92); print('ok', out)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'loop':
        render_loop(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 240, float(sys.argv[4]) if len(sys.argv) > 4 else None)
    elif mode == 'title':
        title_card(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == 'short':
        short_card(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif mode == 'thumb':
        thumb(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
