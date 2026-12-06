#!/usr/bin/env python3
"""Brain Warp Lab — "90% get this wrong" debate-math Short (8 s). One tricky order-of-operations line, a 5-second timer,
no answer shown, ends on "COMMENT YOUR ANSWER". Built from the 12-05 research: one debatable question drives comments.
  python3 -I channel2/debate.py IDX OUT.mp4   (IDX picks the question; answers in channel2/micro/DEBATE_ANSWERS.md)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from bwlkit import font, ease_out_back, Audio, tone, tick, heartbeat, pop

QUESTIONS = [  # (text, answer) — answers checked by hand with standard order of operations
    ('6 ÷ 2(1 + 2)', '9'), ('8 ÷ 2(2 + 2)', '16'), ('1 + 1 × 0 + 1', '2'), ('3 − 3 × 6 + 2', '−13'),
    ('50 + 50 − 25 × 0 + 2 + 2', '104'), ('9 − 3 ÷ ⅓ + 1', '1'), ('5 + 5 × 5 − 5', '25'), ('10 × 10 + 10 − 10 ÷ 10', '109'),
    ('2 + 2 × 2 − 2', '4'), ('7 + 7 ÷ 7 + 7 × 7 − 7', '50'), ('4 + 4 × 4 + 4', '24'), ('100 ÷ 10 × 10', '100'),
]
IDX, OUT = int(sys.argv[1]), sys.argv[2]
Q, ANS = QUESTIONS[IDX % len(QUESTIONS)]
W, H, FPS, T = 1080, 1920, 30, 8.0
T_TIMER, DUR = 1.2, 5.0

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
top, bot = np.array([16, 14, 52], np.float32), np.array([64, 18, 80], np.float32)
A = top + (bot - top) * (yy / H)[..., None]
A += np.array([120, 160, 255], np.float32) * 0.12 * np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 900) / 520) ** 2))[..., None]
BG = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).convert('RGBA')

def shadow_text(d, xy, s, f, col):
    d.text((xy[0] + 5, xy[1] + 5), s, font=f, fill=(0, 0, 0), anchor='mm'); d.text(xy, s, font=f, fill=col, anchor='mm')

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    k = ease_out_back(t * 4) if t < 0.5 else 1.0
    shadow_text(d, (W // 2, 330), '90% GET THIS WRONG', font('Inter Black', max(10, int(82 * k))), (255, 214, 60))
    shadow_text(d, (W // 2, 430), 'can you solve it?', font('Inter Display SemiBold', 50), (230, 232, 245))
    # equation card
    q = ease_out_back((t - 0.25) * 3.5)
    if q > 0.02:
        size = 118 if len(Q) <= 14 else 96 if len(Q) <= 18 else 76
        card = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([70, 700, W - 70, 1080], 40, fill=(255, 255, 255, 235))
        f = font('Inter Black', max(10, int(size * q))); cd.text((W // 2, 845), Q, font=f, fill=(20, 20, 40), anchor='mm')
        cd.text((W // 2, 990), '= ?', font=font('Inter Black', max(10, int(100 * q))), fill=(220, 40, 70), anchor='mm')
        im.alpha_composite(card); d = ImageDraw.Draw(im)
    if T_TIMER <= t < T_TIMER + DUR:
        u = (t - T_TIMER) / DUR; left = max(1, math.ceil(T_TIMER + DUR - t)); col = (255, 214, 60) if left > 2 else (255, 80, 90)
        cx, cy, r = W // 2, 1290, 92
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 15, 35))
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (1 - u), fill=col, width=14)
        d.text((cx, cy + 3), str(left), font=font('Inter Black', 88), fill=col, anchor='mm')
    if t >= T_TIMER + DUR:
        e = ease_out_back((t - T_TIMER - DUR) * 4)
        shadow_text(d, (W // 2, 1290), 'COMMENT YOUR ANSWER', font('Inter Black', max(10, int(74 * e))), (255, 255, 255))
        shadow_text(d, (W // 2, 1390), 'send it to a friend who thinks they\'re smart', font('Inter Display SemiBold', 40), (200, 205, 230))
    d.text((W // 2 + 3, 563), '@brainwarplab', font=font('Inter Black', 40), fill=(0, 0, 0), anchor='mm')
    d.text((W // 2, 560), '@brainwarplab', font=font('Inter Black', 40), fill=(255, 255, 255), anchor='mm')
    return im

if '--preview' in sys.argv:
    for j, tt in enumerate((0.8, 3.0, 7.5)): frame(tt).convert('RGB').save(f'{OUT}.p{j}.jpg', quality=80)
    print('preview', Q, ANS); sys.exit()

au = Audio(T)
au.music_bed(T, intense_from=T_TIMER + DUR - 2, bpm=118, prog=((57, 60, 64), (53, 57, 60), (55, 59, 62), (57, 60, 64)))
au.sfx_at(0.05, pop(0.3)); au.say(0.1, 'Ninety percent get this wrong. Can you solve it?', voice='am_michael', speed=1.12)
for s_ in range(1, int(DUR)): au.sfx_at(T_TIMER + s_, heartbeat(0.45) if DUR - s_ <= 2 else tick())
au.sfx_at(T_TIMER + DUR, tone(880, 0.3, 6, 0.2)); au.say(T_TIMER + DUR + 0.1, 'Comment your answer!', voice='am_michael', speed=1.1)
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,lowpass=f=15000,alimiter=limit=0.55:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print('debate', OUT, Q, '=', ANS)
