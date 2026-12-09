#!/usr/bin/env python3
"""Post for sea3d.py renders: underwater light (surface glow, god rays, drifting particles, vignette), creature labels
from labels.json, title/outro text, ambient music + reveal sounds, encode to 1920x1080 MP4.
Usage: python3 -I channel3/sea/post.py RENDER_DIR OUT.mp4   (or --still FRAME OUT.jpg)"""
import os, sys, json, math, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'channel2'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import bwlkit as K

RD, OUT = sys.argv[1], sys.argv[-1]
STILL = int(sys.argv[sys.argv.index('--still') + 1]) if '--still' in sys.argv else None
META = json.load(open(os.path.join(RD, 'labels.json')))
FPS, END, REV, FINAL = META['fps'], META['end'], META['reveal'], META['final']
CR = META['creatures']
W, H = 1920, 1080
F = lambda s, w='ExtraBold': K.font(f'Inter:style={w}', s)
WHITE, CYAN, DIM = (255, 255, 255), (120, 230, 255), (190, 220, 235)

# static light layers
yy = np.linspace(0, 1, H)[:, None]
GLOW = (np.clip(1 - yy / 0.55, 0, 1) ** 2)[..., None] * np.array([0.10, 0.32, 0.40])   # bright surface at the top
xx = np.linspace(-1, 1, W)[None, :]
VIG = (1 - 0.45 * np.clip((xx ** 2) * 0.6 + ((yy * 2 - 1) ** 2) * 0.8, 0, 1))[..., None]
rng = np.random.default_rng(3)
PART = rng.uniform(0, 1, (160, 4))     # x, y, size, speed
def rays(t):
    im = Image.new('L', (W // 4, H // 4), 0); d = ImageDraw.Draw(im)
    for k in range(7):
        x = (k * 83 + 40 * math.sin(t * 0.25 + k)) % (W // 4)
        w = 10 + 8 * math.sin(k * 1.7 + t * 0.4)
        d.polygon([(x - w, 0), (x + w, 0), (x + w * 3 + 60, H // 4), (x - w + 60, H // 4)], fill=int(26 + 12 * math.sin(t * 0.5 + k)))
    im = im.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    return (np.asarray(im, np.float32) / 255.0 * np.clip(1 - yy / 0.9, 0, 1))[..., None] * np.array([0.6, 0.9, 1.0])

def water(im, t):
    a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255.0
    a = a + GLOW + rays(t)
    a = a * VIG
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(out, 'RGBA')
    for x, y, s, v in PART:
        px = (x * W + 18 * math.sin(t * 0.3 + y * 9)) % W; py = (y * H - t * (8 + 14 * v)) % H
        r = 1 + s * 2.2; d.ellipse([px - r, py - r, px + r, py + r], fill=(220, 240, 255, int(60 + 90 * s)))
    return out

def label(d, cx, cy, c, scale, alpha):
    if alpha <= 0.02: return
    n, sub = c['name'], c['sub']
    f1, f2 = F(int(46 * scale)), F(int(28 * scale), 'SemiBold')
    w = max(d.textlength(n, font=f1), d.textlength(sub, font=f2)) + 48 * scale; h = 112 * scale
    cx = min(max(cx, w / 2 + 24), W - w / 2 - 24); cy = max(cy, h + 60 * scale)
    x0, y0 = cx - w / 2, cy - h - 26 * scale
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=18 * scale, fill=(6, 24, 38, int(200 * alpha)), outline=(120, 230, 255, int(255 * alpha)), width=max(2, int(3 * scale)))
    d.polygon([(cx - 14 * scale, y0 + h), (cx + 14 * scale, y0 + h), (cx, y0 + h + 22 * scale)], fill=(120, 230, 255, int(255 * alpha)))
    d.text((cx, y0 + 40 * scale), n, font=f1, fill=WHITE + (int(255 * alpha),), anchor='mm')
    d.text((cx, y0 + 84 * scale), sub, font=f2, fill=CYAN + (int(255 * alpha),), anchor='mm')

def overlay(im, fr):
    t = fr / FPS; d = ImageDraw.Draw(im, 'RGBA'); L = META['labels'][fr - 1]
    if fr < 3.2 * FPS:
        a = min(1, fr / 12) * min(1, (3.2 * FPS - fr) / 10)
        d.text((W / 2, 150), 'SEA MONSTERS', font=F(110), fill=WHITE + (int(255 * a),), anchor='mm', stroke_width=6, stroke_fill=(4, 20, 32, int(200 * a)))
        d.text((W / 2, 245), 'SIZE COMPARISON  ·  3D', font=F(46, 'Bold'), fill=CYAN + (int(255 * a),), anchor='mm')
        return
    final = fr >= FINAL - 10
    for i, c in enumerate(CR):
        if fr < REV[i]: continue
        sx, sy, z, span = L[i]
        if z <= 0 or not (-0.1 < sx < 1.1): continue
        a = min(1, (fr - REV[i]) / 10)
        newest = i == max(j for j in range(len(CR)) if fr >= REV[j])
        if final: show, sc = i in (0, len(CR) - 1, 4), 0.75
        else: show, sc = newest or (i == max(0, sum(fr >= r for r in REV) - 2)), (1.0 if newest else 0.7)
        if not show: continue
        if not newest and not final: a *= 0.8
        label(d, sx * W, sy * H, c, sc, a)
    if fr >= FINAL + 1.5 * FPS:
        a = min(1, (fr - FINAL - 1.5 * FPS) / 12)
        d.text((W / 2, 120), 'WHICH ONE SURPRISED YOU?', font=F(78), fill=WHITE + (int(255 * a),), anchor='mm', stroke_width=6, stroke_fill=(4, 20, 32, int(200 * a)))
        d.text((W / 2, 200), 'Tell us in the comments  ·  Subscribe for part 2: the DEEP SEA', font=F(36, 'Bold'), fill=CYAN + (int(255 * a),), anchor='mm')

def frame(fr):
    im = Image.open(os.path.join(RD, f'f_{fr:04d}.png')).convert('RGB')
    im = water(im, fr / FPS); overlay(im, fr)
    if fr > END - 12: im = Image.blend(im, Image.new('RGB', (W, H)), (fr - (END - 12)) / 12)
    return im

if STILL:
    frame(STILL).save(OUT, quality=88); sys.exit()

T = END / FPS
au = K.Audio(T)
# slow ambient pads (minor), soft low pulse
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = ((45, 52, 57, 60), (41, 48, 53, 57), (43, 50, 55, 59), (40, 47, 52, 55))
for k in range(int(T / 4) + 1):
    for m in chords[k % 4]:
        au._put(au.music, k * 4.0, K.note(mf(m), 6.0, 'pad', 0.05))
    au._put(au.music, k * 4.0, K.note(mf(chords[k % 4][0] - 12), 3.5, 'bass', 0.14))
for i, r in enumerate(REV[1:], 1):
    au.sfx_at(r / FPS - 0.6, K.whoosh(1.0, 0.22))
    au.sfx_at(r / FPS, K.tone(55 - i * 3, 1.6, 2.2, 0.35 + 0.05 * i))
au.sfx_at(FINAL / FPS - 2.5, K.whoosh(1.6, 0.25)); au.sfx_at(FINAL / FPS, K.chime(0.8))
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', wav, '-af', 'loudnorm=I=-15:TP=-2:LRA=9,aresample=48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for fr in range(1, END + 1):
    enc.stdin.write(frame(fr).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav); print('wrote', OUT, f'{T:.1f}s')
