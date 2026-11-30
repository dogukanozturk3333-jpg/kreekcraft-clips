#!/usr/bin/env python3
"""Guess Quest — "Choose your gift" Short (Christmas edition). Four wrapped boxes, 5 seconds to pick one, then every box
opens and shows a prize with a rarity tag (LEGENDARY / RARE / COMMON / OOPS). Ends on "What did you get?" so viewers
comment their number. Own look (green/red Christmas, no Brain Warp Lab branding) and its own voice (Kokoro am_santa).
  python3 -I quiz/gift.py SEED OUT.mp4"""
import sys, os, math, random, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channel2'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bwlkit import font, emoji, ease_out_back, ease_in_out, Audio, tone, chime, tick, heartbeat, whoosh, pop, SR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boxpopmark import stamp

SEED, OUT = int(sys.argv[1]), sys.argv[2]
W, H, FPS = 1080, 1920, 30
rnd = random.Random(SEED * 101 + 9)

LEGENDARY = [('🦄', 'A REAL UNICORN'), ('💎', 'A GIANT DIAMOND'), ('💰', 'A BAG OF MONEY'), ('🏰', 'YOUR OWN CASTLE'),
             ('🚀', 'A ROCKET TO SPACE'), ('🐉', 'A PET DRAGON'), ('👑', 'A GOLDEN CROWN'), ('🏝️', 'A PRIVATE ISLAND')]
RARE = [('🐶', 'A PUPPY'), ('🎮', 'A GAME CONSOLE'), ('📱', 'A NEW PHONE'), ('🎧', 'NEW HEADPHONES'), ('🛷', 'A FAST SLED'),
        ('🐱', 'A KITTEN'), ('🚲', 'A NEW BIKE'), ('⛸️', 'ICE SKATES')]
COMMON = [('🧸', 'A TEDDY BEAR'), ('🍫', 'CHOCOLATE'), ('🍪', 'COOKIES'), ('🧣', 'A WARM SCARF'), ('🎈', 'A BALLOON'),
          ('📕', 'A STORY BOOK'), ('🍭', 'A BIG LOLLIPOP'), ('🧤', 'MITTENS')]
OOPS = [('🧦', 'OLD SOCKS'), ('🪨', 'A LUMP OF COAL'), ('🧅', 'AN ONION'), ('🥦', 'BROCCOLI'), ('📚', 'EXTRA HOMEWORK'),
        ('🧻', 'TOILET PAPER'), ('🐌', 'A SNAIL'), ('🪥', 'A TOOTHBRUSH')]
TIERS = [('LEGENDARY', (255, 196, 40), LEGENDARY), ('RARE', (170, 110, 255), RARE), ('COMMON', (70, 170, 255), COMMON),
         ('OOPS!', (150, 150, 160), OOPS)]
prizes = [(name, col) + rnd.choice(pool) for name, col, pool in TIERS]
rnd.shuffle(prizes)                                           # which box holds which tier changes every video
WRAPS = [((214, 40, 50), (255, 215, 80)), ((30, 140, 80), (240, 240, 245)), ((40, 90, 200), (255, 200, 60)),
         ((230, 120, 30), (200, 30, 40))]
rnd.shuffle(WRAPS)
BOX = [(300, 830), (780, 830), (300, 1330), (780, 1330)]; BS = 330

PICK, OPEN_EACH, END = 5.0, 2.3, 2.6
T0 = 0.6                                                      # title pop-in
t_pick = T0; t_open = [T0 + PICK + i * OPEN_EACH for i in range(4)]; t_end = t_open[-1] + OPEN_EACH; T = t_end + END

# ---------------------------------------------------------------- static layers
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
top, bot = np.array([12, 50, 40], np.float32), np.array([90, 16, 30], np.float32)
BGA = top + (bot - top) * (yy / H)[..., None]
BGA += np.array([255, 230, 160], np.float32) * 0.18 * np.exp(-(((xx - W / 2) / 600) ** 2 + ((yy - 1050) / 700) ** 2))[..., None]
BG = Image.fromarray(np.clip(BGA, 0, 255).astype(np.uint8)).convert('RGBA')
FLAKES = [(random.Random(300 + k).random(), random.Random(700 + k).random(), 1 + k % 2, 2 + k % 4) for k in range(70)]

def snow(d, t):
    for x0, y0, laps, r in FLAKES:
        y = (y0 * H + t / T * laps * H) % H; x = x0 * W + 15 * math.sin(t * 1.2 + x0 * 30)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 244, 255))

def box_img(i, lid_dy=0.0, lid_rot=0.0, shake=0.0):
    body, ribbon = WRAPS[i]
    im = Image.new('RGBA', (BS + 120, BS + 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = 60, 150
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([ox + 10, oy + 40, ox + BS + 10, oy + BS + 25], 26, fill=140)
    im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle([ox + 12, oy + 60, ox + BS - 12, oy + BS], 22, fill=body)                        # body
    d.rectangle([ox + BS // 2 - 26, oy + 60, ox + BS // 2 + 26, oy + BS], fill=ribbon)                    # ribbon
    lid = Image.new('RGBA', (BS + 120, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lid)
    ld.rounded_rectangle([60, 110, 60 + BS, 190], 18, fill=tuple(min(255, c + 25) for c in body))
    ld.rectangle([60 + BS // 2 - 28, 110, 60 + BS // 2 + 28, 190], fill=ribbon)
    for s in (-1, 1):                                                                                  # bow
        ld.ellipse([60 + BS // 2 + s * 70 - 45, 52, 60 + BS // 2 + s * 70 + 45, 120], fill=ribbon)
    ld.ellipse([60 + BS // 2 - 26, 82, 60 + BS // 2 + 26, 124], fill=ribbon)
    if lid_rot: lid = lid.rotate(lid_rot, resample=Image.BICUBIC, center=(60 + BS // 2, 150))
    im.alpha_composite(lid, (0, int(oy - 110 + lid_dy)))
    if shake: im = im.rotate(shake, resample=Image.BICUBIC)
    return im

def number_badge(d, cx, cy, n, k=1.0):
    r = 50 * k
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(20, 30, 30), width=5)
    d.text((cx, cy + 2), str(n), font=font('Inter Black', max(10, int(64 * k))), fill=(20, 30, 30), anchor='mm')

def title(d, t):
    k = ease_out_back(t * 2.5)
    d.text((W // 2 + 5, 245), 'CHOOSE YOUR GIFT', font=font('Inter Black', max(10, int(92 * k))), fill=(0, 0, 0), anchor='mm')
    d.text((W // 2, 240), 'CHOOSE YOUR GIFT', font=font('Inter Black', max(10, int(92 * k))), fill=(255, 255, 255), anchor='mm')
    f = font('Inter Black', 40); s = 'CHRISTMAS EDITION'; w = d.textlength(s, font=f)
    d.rounded_rectangle([W // 2 - w / 2 - 30, 310, W // 2 + w / 2 + 30, 372], 31, fill=(214, 40, 50))
    d.text((W // 2, 341), s, font=f, fill=(255, 255, 255), anchor='mm')

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im); snow(d, t); title(d, t)
    for i, (bx, by) in enumerate(BOX):
        name, col, em, label = prizes[i]
        if t < t_open[i]:
            pk = ease_out_back((t - 0.1 - i * 0.12) * 3.5)
            if pk <= 0.02: continue
            shake = 0.0
            if t_open[i] - 0.45 <= t < t_open[i]: shake = 6 * math.sin((t - t_open[i]) * 60)
            elif t_pick <= t < t_pick + PICK: shake = 1.5 * math.sin(t * 6 + i)
            b = box_img(i, shake=shake)
            if pk != 1: b = b.resize((max(2, int(b.width * pk)), max(2, int(b.height * pk))), Image.LANCZOS)
            im.alpha_composite(b, (int(bx - b.width / 2), int(by - b.height / 2 - 40 * pk))); d = ImageDraw.Draw(im)
            number_badge(d, bx, by + 40, i + 1, min(1, pk))
        else:
            u = t - t_open[i]
            if u < 0.6:                                                                     # lid flies off
                b = box_img(i, lid_dy=-600 * ease_in_out(u / 0.6), lid_rot=40 * ease_in_out(u / 0.6))
                im.alpha_composite(b, (int(bx - b.width / 2), int(by - b.height / 2 - 40))); d = ImageDraw.Draw(im)
            # glow + prize
            k = ease_out_back((u - 0.25) * 3)
            if k > 0.02:
                gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl); R = 175 * min(1, k)
                gd.ellipse([bx - R, by - R - 30, bx + R, by + R - 30], fill=col + (90,))
                im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30))); d = ImageDraw.Draw(im)
                g = emoji(em, max(4, int(190 * k))); im.alpha_composite(g, (int(bx - g.width / 2), int(by - 60 - g.height / 2))); d = ImageDraw.Draw(im)
                f = font('Inter Black', 34); tw = d.textlength(name, font=f)
                d.rounded_rectangle([bx - tw / 2 - 22, by + 70, bx + tw / 2 + 22, by + 120], 25, fill=col)
                d.text((bx, by + 96), name, font=f, fill=(20, 20, 30), anchor='mm')
                lf = font('Inter Black', 30 if len(label) < 16 else 25)
                d.text((bx, by + 160), label, font=lf, fill=(255, 255, 255), anchor='mm')
                number_badge(d, bx - 150, by - 175, i + 1, 0.7)
    if t_pick <= t < t_pick + PICK:                                                        # pick timer
        u = (t - t_pick) / PICK; left = max(1, math.ceil(t_pick + PICK - t)); col = (255, 214, 60) if left > 2 else (255, 80, 90)
        cx, cy, r = W // 2, 1080, 62
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 15, 30))
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (1 - u), fill=col, width=10)
        d.text((cx, cy + 2), str(left), font=font('Inter Black', 58), fill=col, anchor='mm')
        d.text((W // 2, 1660), 'PICK 1, 2, 3 OR 4', font=font('Inter Black', 64), fill=(255, 230, 90), anchor='mm')
        d.text((W // 2, 1740), 'and remember your number!', font=font('Inter Display SemiBold', 42), fill=(235, 235, 245), anchor='mm')
    if t >= t_end:
        k = ease_out_back((t - t_end) * 3)
        d.text((W // 2, 1690), 'WHAT DID YOU GET?', font=font('Inter Black', max(10, int(70 * k))), fill=(255, 230, 90), anchor='mm')
        d.text((W // 2, 1770), 'comment your gift below', font=font('Inter Display SemiBold', 44), fill=(235, 235, 245), anchor='mm')
    return stamp(im)

# ---------------------------------------------------------------- audio
au = Audio(T)
au.music_bed(T, intense_from=t_pick + PICK - 2, bpm=120, prog=((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)))
bell = lambda g=0.5: tone(1568, 1.2, 4, 0.16 * g) + tone(2093, 1.2, 5, 0.10 * g) + tone(3136, 1.2, 7, 0.05 * g)
au.sfx_at(0.05, bell(1.0)); au.say(0.1, 'Ho ho ho! Choose your gift! One, two, three, or four?', voice='am_santa', speed=1.05)
for i in range(4): au.sfx_at(0.1 + i * 0.12, pop(0.18))
for s_ in range(1, int(PICK)): au.sfx_at(t_pick + s_, heartbeat(0.45) if PICK - s_ <= 2 else tick())
for i in range(4):
    name, col, em, label = prizes[i]
    au.sfx_at(t_open[i] - 0.45, whoosh(0.4, 0.25)); au.sfx_at(t_open[i] + 0.25, chime(0.9) if name != 'OOPS!' else tone(220, 0.5, 6, 0.25))
    au.say(t_open[i] + 0.45, f"Gift {i + 1}: {label.lower()}{'!' if name != 'OOPS!' else '... oops!'}", voice='am_santa', speed=1.1)
au.say(t_end + 0.15, 'What did you get? Tell me in the comments!', voice='am_santa', speed=1.08)

wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,lowpass=f=15000,alimiter=limit=0.55:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print('gift', OUT, round(T, 1), 's', [(i + 1, p[0], p[3]) for i, p in enumerate(prizes)])
