#!/usr/bin/env python3
"""Money channel sample: "3 friends, same $200/month, different start age" compound-interest explainer, 1920x1080.
All numbers are computed here (8%/yr, monthly compounding, deposits at month end, to age 65), so the voice script in
cs_lines.py must match them. Voice: local Kokoro (free). No Brain Warp Lab watermark: this is a separate channel.
Usage: python3 -I channel3/compound.py OUT.mp4 [--preview]"""
import os, sys, math, functools, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channel2'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import bwlkit as K
from cs_lines import LINES

OUT = sys.argv[1]; PREVIEW = '--preview' in sys.argv
W, H, FPS, SR = 1920, 1080, 30, K.SR
MONTHLY, RATE = 200, 0.08
r = RATE / 12
def bal(start, age):
    n = max(0, round((age - start) * 12)); return MONTHLY * ((1 + r) ** n - 1) / r
def money(v): return '$' + f'{int(round(v)):,}'

FR = [dict(name='ALEX', start=20, col=(70, 225, 140), face='🧑'),
      dict(name='BEN', start=30, col=(255, 196, 60), face='👨'),
      dict(name='CHRIS', start=40, col=(255, 105, 140), face='🧔')]
for f in FR:
    f['end'] = bal(f['start'], 65); f['paid'] = MONTHLY * 12 * (65 - f['start'])
NEED = FR[0]['end'] / FR[2]['end'] * MONTHLY
assert round(FR[0]['end']) == 1054908 and round(FR[1]['end']) == 458776 and round(FR[2]["end"]) == 190205, 'script numbers changed'

F = lambda s, w='ExtraBold': K.font(f'Inter:style={w}', s)
GOLD, WHITE, DIM, INK = (255, 210, 80), (245, 248, 255), (150, 165, 190), (10, 18, 34)

# ------------------------------------------------------------------ voice + timeline
k = K.kokoro(threads=4)
voice = []
for ln in LINES:
    s, sr = k.create(ln, voice='am_michael', speed=1.0, lang='en-us')
    s = np.interp(np.arange(int(len(s) * SR / sr)) * sr / SR, np.arange(len(s)), s).astype(np.float32)
    voice.append(s)
GAP = {0: 0.35, 1: 0.5, 2: 0.6, 5: 0.5, 6: 0.4, 7: 0.3, 8: 0.5, 9: 0.5, 10: 0.4, 11: 0.9, 12: 0.7, 13: 0.7, 14: 1.0, 15: 0.7, 16: 0.8, 17: 0.6, 18: 0.6}
T0, t, ST, EN = 0.6, 0.6, [], []
for i, s in enumerate(voice):
    ST.append(t); t += len(s) / SR; EN.append(t); t += GAP.get(i, 0.4)
T = t + 3.0
if PREVIEW: T = min(T, 40)
print(f'duration {T:.1f}s')

# chart cursor (age) by time: 20 until line 8, then 30/40/50 at lines 8/9/10, 65 during line 11
def age_at(tt):
    keys = [(ST[7], 20), (ST[8] + 0.6, 30), (ST[9] + 0.6, 40), (ST[10] + 0.6, 50), (ST[11] + 0.2, 50), (EN[11] + 0.6, 65)]
    if tt <= keys[0][0]: return 20
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if tt <= b: return x + (y - x) * K.ease_in_out((tt - a) / (b - a))
    return 65

# ------------------------------------------------------------------ drawing helpers
_bg = None
def background(tt):
    global _bg
    if _bg is None:
        yy = np.linspace(0, 1, H)[:, None, None]
        g = np.array([8, 16, 30]) + (np.array([10, 38, 46]) - np.array([8, 16, 30])) * yy
        _bg = np.repeat(g, W, 1).astype(np.uint8)
    im = Image.fromarray(_bg.copy()); d = ImageDraw.Draw(im, 'RGBA')
    off = (tt * 12) % 80
    for x in np.arange(-80, W + 80, 80): d.line([(x + off, 0), (x + off, H)], fill=(255, 255, 255, 9))
    for y in np.arange(-80, H + 80, 80): d.line([(0, y + off * 0.5), (W, y + off * 0.5)], fill=(255, 255, 255, 9))
    return im

def ctext(d, xy, s, size, fill=WHITE, w='ExtraBold', anchor='mm', stroke=0):
    d.text(xy, s, font=F(size, w), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)

def pop_in(tt, at, dur=0.45): return K.ease_out_back((tt - at) / dur) if tt >= at else 0.0

def avatar(im, f, cx, cy, R, scale=1.0, age=None):
    if scale <= 0.02: return
    R2 = int(R * scale); d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([cx - R2 - 8, cy - R2 - 8, cx + R2 + 8, cy + R2 + 8], fill=f['col'] + (255,))
    d.ellipse([cx - R2, cy - R2, cx + R2, cy + R2], fill=(24, 36, 60, 255))
    e = K.emoji(f['face'], int(R2 * 1.25)); im.paste(e, mask=e, box=(cx - e.width // 2, cy - e.height // 2))
    if scale > 0.6:
        ctext(d, (cx, cy + R2 + 46), f['name'], int(44 * scale), f['col'])
        if age is not None: pill(d, (cx, cy - R2 - 40), f'STARTS AT {age}', int(30 * scale), f['col'])

def pill(d, c, s, size, col, ink=INK):
    fnt = F(size); w = d.textlength(s, font=fnt) + size * 1.2; h = size * 1.6
    d.rounded_rectangle([c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2], radius=h / 2, fill=col + (255,))
    d.text(c, s, font=fnt, fill=ink, anchor='mm')

def counter(v_end, tt, at, dur=1.4): return v_end * K.ease_in_out((tt - at) / dur) if tt >= at else 0

DISCLAIMER = 'Illustration: $200/month, 8% average yearly return, compounded monthly. Real returns vary. Not financial advice.'

# ------------------------------------------------------------------ scenes
def scene_hook(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    ctext(d, (W / 2, 150), 'SAME $200 A MONTH', 86, GOLD, stroke=0)
    for i, f in enumerate(FR):
        cx = W / 2 + (i - 1) * 520
        avatar(im, f, int(cx), 470, 130, pop_in(tt, ST[0] + 0.2 + i * 0.25))
    if tt >= ST[1]:
        for i, at in ((0, ST[1] + 0.3), (2, ST[1] + 2.2)):
            cx = W / 2 + (i - 1) * 520; f = FR[i]
            v = counter(f['end'], tt, at, 1.2)
            if tt >= at: ctext(d, (cx, 760), money(v), 70, f['col'])
            if tt >= at + 1.2: ctext(d, (cx, 830), 'AT 65', 34, DIM, 'Bold')
        if tt >= ST[1] + 4.0 or tt >= ST[2]:
            ctext(d, (W / 2, 760), '?', 70, FR[1]['col'])
    if tt >= ST[2]:
        a = min(1, (tt - ST[2]) / 0.4)
        d.rounded_rectangle([W / 2 - 560, 905, W / 2 + 560, 1010], radius=30, fill=(255, 210, 80, int(235 * a)))
        ctext(d, (W / 2, 958), 'THE ONLY DIFFERENCE: WHEN THEY STARTED', 44, INK)

def scene_intro(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    ctext(d, (W / 2, 140), 'MEET THE THREE FRIENDS', 72, WHITE)
    for i, f in enumerate(FR):
        cx = W / 2 + (i - 1) * 540
        avatar(im, f, int(cx), 520, 150, pop_in(tt, ST[3 + i] + 0.1), age=f['start'])

def scene_rules(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    ctext(d, (W / 2, 150), 'THE RULES', 72, WHITE)
    items = [('💵', '$200', 'every month'), ('📈', 'INDEX FUND', 'the same one'), ('📊', '8%', 'average per year')]
    for i, (e, big, small) in enumerate(items):
        s = pop_in(tt, ST[6] + 0.3 + i * 1.3)
        if s <= 0.02: continue
        cx = W / 2 + (i - 1) * 560; w, h = 460 * s, 420 * s
        d.rounded_rectangle([cx - w / 2, 540 - h / 2, cx + w / 2, 540 + h / 2], radius=40, fill=(22, 40, 66, 255), outline=GOLD + (255,), width=4)
        if s > 0.7:
            em = K.emoji(e, 120); im.paste(em, mask=em, box=(int(cx - 60), 380))
            ctext(d, (cx, 590), big, 64, GOLD); ctext(d, (cx, 660), small, 36, DIM, 'Bold')
    ctext(d, (W / 2, 950), 'Started at 20, 30 and 40.  Everyone keeps going until 65.', 36, DIM, 'SemiBold')

X0, X1, Y0, Y1 = 230, 1560, 900, 190
_ymax = [60000.0]
def scene_chart(im, tt):
    d = ImageDraw.Draw(im, 'RGBA'); age = age_at(tt)
    target = max(40000, max(bal(f['start'], age) for f in FR) * 1.25)
    ym = target
    ctext(d, (W / 2, 95), f'AGE {int(age)}', 78, WHITE)
    # grid
    step = 10 ** int(math.log10(ym / 3)); step *= 5 if ym / step > 15 else (2 if ym / step > 7 else 1)
    v = 0
    while v <= ym:
        y = Y0 - (Y0 - Y1) * v / ym
        d.line([(X0, y), (X1, y)], fill=(255, 255, 255, 26), width=2)
        lab = f'${v / 1e6:.1f}M' if v >= 1e6 else f'${int(v / 1000)}K' if v else '$0'
        d.text((X0 - 18, y), lab, font=F(28, 'Bold'), fill=DIM, anchor='rm'); v += step
    for a in range(20, 66, 5):
        x = X0 + (X1 - X0) * (a - 20) / 45
        d.text((x, Y0 + 36), str(a), font=F(28, 'Bold'), fill=DIM, anchor='mm')
    d.line([(X0, Y0), (X1, Y0)], fill=(255, 255, 255, 90), width=3)
    # lines
    heads = []
    for f in FR:
        if age <= f['start']: continue
        ages = np.linspace(f['start'], age, max(2, int((age - f['start']) * 6)))
        pts = [(X0 + (X1 - X0) * (a - 20) / 45, Y0 - (Y0 - Y1) * min(bal(f['start'], a), ym * 1.05) / ym) for a in ages]
        d.polygon(pts + [(pts[-1][0], Y0), (pts[0][0], Y0)], fill=f['col'] + (38,))
        d.line(pts, fill=f['col'] + (255,), width=7, joint='curve')
        heads.append((f, pts[-1]))
    for f in FR:          # waiting friends sit on the axis at their start age
        if age <= f['start']:
            x = X0 + (X1 - X0) * (f['start'] - 20) / 45
            d.line([(x, Y0), (x, Y1 + 40)], fill=f['col'] + (60,), width=3)
            d.text((x, Y1 + 20), f"{f['name']} STARTS", font=F(26), fill=f['col'], anchor='mm')
    # head labels, pushed apart vertically
    heads.sort(key=lambda h: h[1][1]); last = -1e9
    for f, (x, y) in heads:
        ly = max(y, last + 70); last = ly
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=f['col'] + (255,), outline=WHITE + (255,), width=3)
        e = K.emoji(f['face'], 54); im.paste(e, mask=e, box=(int(x + 24), int(ly - 27)))
        d.text((x + 88, ly), money(bal(f['start'], age)), font=F(40), fill=f['col'], anchor='lm', stroke_width=4, stroke_fill=INK)
    d.text((W / 2, H - 34), DISCLAIMER, font=F(22, 'Medium'), fill=DIM, anchor='mm')

def scene_bars(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    ctext(d, (W / 2, 95), 'AT AGE 65', 72, WHITE)
    order = [(2, ST[12]), (1, ST[13]), (0, ST[14])]
    top = FR[0]['end'] * 1.12; BY0, BY1 = 800, 230
    for slot, (i, at) in enumerate(order):
        f = FR[i]; cx = W / 2 + (slot - 1) * 500
        avatar(im, f, int(cx), 880, 52, 1.0 if tt >= at else 0.5)
        if tt < at: continue
        u = K.ease_in_out((tt - at) / 2.2)
        h_paid = (BY0 - BY1) * f['paid'] / top * min(1, u * 3)
        h_all = (BY0 - BY1) * f['end'] / top * u
        d.rounded_rectangle([cx - 130, BY0 - max(h_all, h_paid), cx + 130, BY0], radius=18, fill=f['col'] + (255,))
        d.rounded_rectangle([cx - 130, BY0 - h_paid, cx + 130, BY0], radius=18, fill=(120, 135, 160, 255))
        d.text((cx, BY0 - h_all - 90), money(counter(f['end'], tt, at + 0.4, 1.8)), font=F(56), fill=f['col'], anchor='mm',
               stroke_width=5, stroke_fill=INK)
        d.text((cx, BY0 - h_all - 38), f"put in {money(f['paid'])}", font=F(30, 'Bold'), fill=DIM, anchor='mm')
    if tt >= ST[14] + 2.6:
        s = pop_in(tt, ST[14] + 2.6); e = K.emoji('🎉', int(110 * s))
        im.paste(e, mask=e, box=(int(W / 2 + 500 + 150), 130))
    d.text((W / 2, H - 34), DISCLAIMER, font=F(22, 'Medium'), fill=DIM, anchor='mm')

def scene_compare(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    if tt < ST[16]:
        a, c = FR[0], FR[2]
        ctext(d, (W / 2, 150), 'ALEX vs CHRIS', 76, WHITE)
        for side, f in ((-1, a), (1, c)):
            cx = W / 2 + side * 420
            avatar(im, f, int(cx), 420, 110, 1.0)
            ctext(d, (cx, 640), f"invested {money(f['paid'])}", 44, DIM, 'Bold')
            ctext(d, (cx, 720), money(f['end']), 72, f['col'])
        s = pop_in(tt, ST[15] + 2.4)
        if s > 0.05:
            d.rounded_rectangle([W / 2 - 420 * s, 840, W / 2 + 420 * s, 960], radius=30, fill=GOLD + (255,))
            if s > 0.7: ctext(d, (W / 2, 900), f"+{money(a['paid'] - c['paid'])} in  →  {a['end'] / c['end']:.1f}× more", 50, INK)
    else:
        f = FR[2]
        ctext(d, (W / 2, 150), 'FOR CHRIS TO CATCH UP…', 72, WHITE)
        avatar(im, f, W // 2, 420, 120, 1.0)
        ctext(d, (W / 2 - 330, 700), '$200', 90, DIM); ctext(d, (W / 2 - 330, 780), 'a month', 36, DIM, 'Bold')
        ctext(d, (W / 2, 700), '→', 90, WHITE)
        v = counter(NEED, tt, ST[16] + 1.0, 1.6)
        ctext(d, (W / 2 + 360, 700), money(max(200, v)), 100, f['col']); ctext(d, (W / 2 + 360, 785), 'a month', 36, f['col'], 'Bold')
        ctext(d, (W / 2, 930), 'from age 40 to 65', 40, DIM, 'SemiBold')

def scene_snowball(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    if tt < ST[18]:
        ctext(d, (W / 2, 160), 'COMPOUND INTEREST', 84, GOLD)
        steps = [('💵', 'your money'), ('➡️', ''), ('💵💵', 'earns money'), ('➡️', ''), ('💵💵💵💵', 'that money earns too')]
        x = 260
        for j, (e, lab) in enumerate(steps):
            s = pop_in(tt, ST[17] + 0.3 + j * 0.7)
            parts = K.split_emoji(e); sz = int(110 * s)
            if s > 0.05:
                for q, p in enumerate(parts):
                    em = K.emoji(p, sz); im.paste(em, mask=em, box=(int(x + q * 70), 470))
                if lab and s > 0.7: ctext(d, (x + 35 * len(parts) + 20, 640), lab, 38, WHITE, 'Bold')
            x += 120 + 70 * len(parts) + (60 if lab else 0)
    else:
        a = min(1, (tt - ST[18]) / 0.5)
        ctext(d, (W / 2, 420), 'The best time to start was yesterday.', 66, WHITE)
        if tt >= ST[18] + 2.2: ctext(d, (W / 2, 560), 'The second best time is TODAY.', 74, GOLD)

def scene_end(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    ctext(d, (W / 2, 140), 'WHICH FRIEND ARE YOU?', 86, WHITE)
    for i, f in enumerate(FR):
        cx = W / 2 + (i - 1) * 500
        avatar(im, f, int(cx), 450, 115, pop_in(tt, ST[19] + 0.2 + i * 0.2), age=f['start'])
    ctext(d, (W / 2, 760), 'Tell me in the comments', 48, DIM, 'Bold')
    s = pop_in(tt, ST[19] + 2.5)
    if s > 0.05:
        d.rounded_rectangle([W / 2 - 230 * s, 850, W / 2 + 230 * s, 960], radius=55, fill=(230, 40, 50, 255))
        if s > 0.7: ctext(d, (W / 2, 905), 'SUBSCRIBE', 52, WHITE)

SCENES = [(0, scene_hook), (3, scene_intro), (6, scene_rules), (7, scene_chart), (12, scene_bars), (15, scene_compare),
          (17, scene_snowball), (19, scene_end)]
def scene_for(tt):
    cur = SCENES[0]
    for li, fn in SCENES:
        if tt >= ST[li] - 0.25: cur = (li, fn)
    return cur

def frame(tt):
    li, fn = scene_for(tt)
    im = background(tt); fn(im, tt)
    a = (tt - (ST[li] - 0.25)) / 0.25          # quick fade-in on scene change
    if li and a < 1:
        im = Image.blend(background(tt), im, max(0, a))
    if tt > T - 0.6: im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), min(1, (tt - (T - 0.6)) / 0.6))
    return im.convert('RGB')

if '--stills' in sys.argv:
    os.makedirs(OUT, exist_ok=True)
    for li in range(len(LINES)):
        frame(EN[li] - 0.05).save(f'{OUT}/s{li:02d}.jpg', quality=85)
    sys.exit()

# ------------------------------------------------------------------ audio
au = K.Audio(T)
for s, at in zip(voice, ST): au._put(au.voice, at, s)
au.music_bed(T - 2.5, bpm=92, prog=((57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)))
au.music *= 0.7
for i, f in enumerate(FR): au.sfx_at(ST[0] + 0.2 + i * 0.25, K.pop(0.2))
for li in (3, 4, 5): au.sfx_at(ST[li] + 0.1, K.pop(0.22))
for li, *_ in SCENES[1:]: au.sfx_at(ST[li] - 0.25, K.whoosh(0.4, 0.18))
for li in (12, 13, 14): au.sfx_at(ST[li], K.whoosh(0.5, 0.2))
au.sfx_at(ST[14] + 2.6, K.chime(1.2))
for q in range(12): au.sfx_at(ST[11] + 0.2 + q * 0.12, K.tick())

wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000', '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', '22', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                        '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print('wrote', OUT, f'{T:.1f}s')
