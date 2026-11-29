#!/usr/bin/env python3
"""Peekabox Quiz logo (1024x1024, round-safe) + YouTube banner (2560x1440). A gift box with its lid lifted and two eyes
peeking out, a question mark on top. Colours: teal + gold, distinct from Brain Warp Lab's purple."""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
NAME = sys.argv[1] if len(sys.argv) > 1 else 'Box Pop Quiz'
SLUG = NAME.lower().replace(' ', '')
def font(name, s): return ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', name], capture_output=True, text=True).stdout, s)
S = 1024
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
r = np.hypot(xx - S / 2, yy - S / 2) / (S / 2)
c1, c2 = np.array([20, 190, 180], np.float32), np.array([8, 70, 90], np.float32)
bg = c1 + (c2 - c1) * np.clip(r, 0, 1)[..., None]
im = Image.fromarray(bg.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
GOLD, GOLD2, RED, WHITE, INK = (255, 196, 40), (235, 165, 20), (220, 45, 60), (255, 255, 255), (25, 30, 45)
# pop burst behind the box
for k in range(16):
    a = k / 16 * 2 * math.pi; r0, r1 = 300, 470 if k % 2 == 0 else 410
    d.line([(512 + r0 * math.cos(a), 600 + r0 * math.sin(a) * 0.9), (512 + r1 * math.cos(a), 600 + r1 * math.sin(a) * 0.9)], fill=(255, 230, 120), width=18)
# shadow
sh = Image.new('L', (S, S), 0); ImageDraw.Draw(sh).rounded_rectangle([250, 520, 790, 880], 40, fill=150)
im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(30))); d = ImageDraw.Draw(im)
# box body
d.rounded_rectangle([240, 500, 784, 860], 36, fill=GOLD)
d.rectangle([470, 500, 554, 860], fill=RED)
# dark gap under the lid with eyes peeking
d.rounded_rectangle([250, 420, 774, 520], 30, fill=INK)
for ex in (410, 614):
    d.ellipse([ex - 62, 418, ex + 62, 528], fill=WHITE)
    d.ellipse([ex - 22, 448, ex + 30, 506], fill=INK)
    d.ellipse([ex + 2, 456, ex + 18, 472], fill=WHITE)
# lid, lifted and tilted
lid = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ld = ImageDraw.Draw(lid)
ld.rounded_rectangle([210, 300, 814, 400], 30, fill=GOLD2)
ld.rectangle([466, 300, 558, 400], fill=RED)
for s_ in (-1, 1): ld.ellipse([512 + s_ * 95 - 70, 205, 512 + s_ * 95 + 70, 310], fill=RED)
ld.ellipse([480, 250, 544, 314], fill=(190, 30, 45))
lid = lid.rotate(-8, resample=Image.BICUBIC, center=(512, 380))
im.alpha_composite(lid, (0, -30)); d = ImageDraw.Draw(im)
# question mark badge
d.ellipse([700, 140, 880, 320], fill=WHITE, outline=INK, width=10)
d.text((790, 232), '?', font=font('Inter Black', 140), fill=RED, anchor='mm')
for (x, y, s) in ((180, 260, 18), (860, 470, 14), (150, 640, 12), (300, 170, 10)):
    d.polygon([(x, y - s * 2), (x + s, y), (x, y + s * 2), (x - s, y)], fill=WHITE)
im.convert('RGB').save(os.path.join(HERE, f'{SLUG}-logo.png'))
# banner 2560x1440 (safe area 1546x423 in the middle)
W, H = 2560, 1440
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
b = c2 + (c1 - c2) * np.clip(1 - np.hypot((xx - W / 2) / 1400, (yy - H / 2) / 700), 0, 1)[..., None]
ban = Image.fromarray(b.astype(np.uint8)).convert('RGBA'); bd = ImageDraw.Draw(ban)
LS = 300; lg = im.resize((LS, LS), Image.LANCZOS); m = Image.new('L', (LS, LS), 0); ImageDraw.Draw(m).ellipse([0, 0, LS - 1, LS - 1], fill=255); lg.putalpha(m)
ft, fs = font('Inter Black', 120), font('Inter Display SemiBold', 46)
t1, t2 = NAME.upper(), 'Choose your gift · Guess the emoji · Beat the quiz'
tw = max(bd.textlength(t1, font=ft), bd.textlength(t2, font=fs)); total = LS + 40 + tw
x0 = int(W / 2 - total / 2)            # whole block centred inside YouTube's 1546x423 safe area
ban.alpha_composite(lg, (x0, H // 2 - LS // 2)); tx = x0 + LS + 40
bd.text((tx, H // 2 - 45), t1, font=ft, fill=WHITE, anchor='lm')
bd.text((tx + 4, H // 2 + 65), t2, font=fs, fill=GOLD, anchor='lm')
print('banner block x', x0, '→', int(x0 + total), '(safe area 507 → 2053)')
for i, e in enumerate(('🎁', '🧩', '🌍', '❓')):
    pass
ban.convert('RGB').save(os.path.join(HERE, f'{SLUG}-banner.png'))
print('ok')
