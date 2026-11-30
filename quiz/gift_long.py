#!/usr/bin/env python3
"""Peekabox Quiz — long-form "Choose your gift" (16:9), Christmas edition. Built after the breakout long-form gift videos
(3 coloured boxes per round, colours in the title, many rounds, 6–9 minutes): 30 rounds, every round three boxes
(red / green / gold), 5 seconds to pick, then each box opens with a prize and a rarity tag. Santa voice, own look.
Writes OUT.mp4, OUT.chapters.txt and OUT.thumb.jpg.
  python3 -I quiz/gift_long.py SEED OUT.mp4 [--rounds 30]"""
import sys, os, math, random, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channel2'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from boxpopmark import stamp
from bwlkit import font, emoji, ease_out_back, ease_in_out, Audio, tone, chime, tick, heartbeat, whoosh, pop

SEED, OUT = int(sys.argv[1]), sys.argv[2]
NR = int(sys.argv[sys.argv.index('--rounds') + 1]) if '--rounds' in sys.argv else 30
W, H, FPS = 1920, 1080, 30
rnd = random.Random(SEED * 977 + 3)

LEG = [('🦄', 'A REAL UNICORN'), ('💎', 'A GIANT DIAMOND'), ('💰', 'A BAG OF MONEY'), ('🏰', 'YOUR OWN CASTLE'), ('🚀', 'A ROCKET'),
       ('🐉', 'A PET DRAGON'), ('👑', 'A GOLDEN CROWN'), ('🏝️', 'A PRIVATE ISLAND'), ('🏎️', 'A RACE CAR'), ('🛥️', 'A YACHT'),
       ('🎡', 'A FERRIS WHEEL'), ('🦁', 'A PET LION'), ('🪄', 'A MAGIC WAND'), ('🏆', 'A GOLDEN TROPHY'), ('🌈', 'A RAINBOW SLIDE')]
RARE = [('🐶', 'A PUPPY'), ('🎮', 'A GAME CONSOLE'), ('📱', 'A NEW PHONE'), ('🎧', 'HEADPHONES'), ('🛷', 'A FAST SLED'), ('🐱', 'A KITTEN'),
        ('🚲', 'A NEW BIKE'), ('⛸️', 'ICE SKATES'), ('💻', 'A LAPTOP'), ('📷', 'A CAMERA'), ('🎸', 'A GUITAR'), ('🐰', 'A BUNNY'),
        ('🛹', 'A SKATEBOARD'), ('⌚', 'A SMART WATCH'), ('🐴', 'A PONY')]
COMMON = [('🧸', 'A TEDDY BEAR'), ('🍫', 'CHOCOLATE'), ('🍪', 'COOKIES'), ('🧣', 'A WARM SCARF'), ('🎈', 'A BALLOON'), ('📕', 'A STORY BOOK'),
          ('🍭', 'A LOLLIPOP'), ('🧤', 'MITTENS'), ('🧁', 'A CUPCAKE'), ('🎨', 'PAINTS'), ('⚽', 'A FOOTBALL'), ('🕯️', 'A CANDLE'),
          ('🍩', 'A DONUT'), ('🪀', 'A YO-YO'), ('🎀', 'A RIBBON')]
OOPS = [('🧦', 'OLD SOCKS'), ('🪨', 'A LUMP OF COAL'), ('🧅', 'AN ONION'), ('🥦', 'BROCCOLI'), ('📚', 'EXTRA HOMEWORK'), ('🧻', 'TOILET PAPER'),
        ('🐌', 'A SNAIL'), ('🪥', 'A TOOTHBRUSH'), ('🧹', 'A BROOM'), ('🦟', 'A MOSQUITO'), ('🧽', 'A SPONGE'), ('🥫', 'A TIN CAN'),
        ('🗑️', 'A TRASH CAN'), ('🍋', 'A SOUR LEMON'), ('🐟', 'A SMELLY FISH')]
TIERS = {'LEGENDARY': ((255, 196, 40), LEG), 'RARE': ((170, 110, 255), RARE), 'COMMON': ((70, 170, 255), COMMON), 'OOPS!': ((150, 150, 160), OOPS)}
COLORS = [('RED', (214, 40, 50), (255, 215, 80)), ('GREEN', (30, 140, 80), (240, 240, 245)), ('GOLD', (215, 160, 30), (200, 30, 40))]
used = {k: [] for k in TIERS}
def take(tier):
    pool = [p for p in TIERS[tier][1] if p not in used[tier]] or TIERS[tier][1]
    p = rnd.choice(pool); used[tier].append(p); return p
rounds = []
for r in range(NR):
    combo = rnd.choice([('LEGENDARY', 'RARE', 'OOPS!'), ('LEGENDARY', 'COMMON', 'OOPS!'), ('RARE', 'COMMON', 'OOPS!'),
                        ('LEGENDARY', 'RARE', 'COMMON'), ('RARE', 'COMMON', 'OOPS!')])
    combo = list(combo); rnd.shuffle(combo)
    rounds.append([(t, TIERS[t][0]) + take(t) for t in combo])

INTRO, RCARD, PICK, OPEN, SUM, OUTRO = 6.0, 1.2, 5.0, 1.9, 1.6, 8.0
segs, t = [('intro', 0, INTRO, None)], INTRO
for r in range(NR):
    segs.append(('card', t, t + RCARD, r)); t += RCARD
    segs.append(('pick', t, t + PICK, r)); t += PICK
    for b in range(3): segs.append(('open', t, t + OPEN, (r, b))); t += OPEN
    segs.append(('sum', t, t + SUM, r)); t += SUM
segs.append(('outro', t, t + OUTRO, None)); T = t + OUTRO

# ---------------------------------------------------------------- look
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
top, bot = np.array([12, 50, 40], np.float32), np.array([90, 16, 30], np.float32)
A = top + (bot - top) * (yy / H)[..., None]
A += np.array([255, 230, 160], np.float32) * 0.16 * np.exp(-(((xx - W / 2) / 900) ** 2 + ((yy - 560) / 500) ** 2))[..., None]
BG = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).convert('RGBA')
_d = ImageDraw.Draw(BG); _r = random.Random(5)
for _ in range(150):
    x, y, s = _r.random() * W, _r.random() * H, 1.5 + _r.random() * 3.5
    _d.ellipse([x - s, y - s, x + s, y + s], fill=(235, 240, 255, 255))
BS = 330; XS = [480, 960, 1440]; BY = 600

def box_img(ci, lid_dy=0.0, lid_rot=0.0, shake=0.0):
    _, body, ribbon = COLORS[ci]
    im = Image.new('RGBA', (BS + 120, BS + 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = 60, 150
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([ox + 10, oy + 40, ox + BS + 10, oy + BS + 25], 26, fill=140)
    im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle([ox + 12, oy + 60, ox + BS - 12, oy + BS], 22, fill=body)
    d.rectangle([ox + BS // 2 - 26, oy + 60, ox + BS // 2 + 26, oy + BS], fill=ribbon)
    lid = Image.new('RGBA', (BS + 120, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lid)
    ld.rounded_rectangle([60, 110, 60 + BS, 190], 18, fill=tuple(min(255, c + 25) for c in body))
    ld.rectangle([60 + BS // 2 - 28, 110, 60 + BS // 2 + 28, 190], fill=ribbon)
    for s in (-1, 1): ld.ellipse([60 + BS // 2 + s * 70 - 45, 52, 60 + BS // 2 + s * 70 + 45, 120], fill=ribbon)
    ld.ellipse([60 + BS // 2 - 26, 82, 60 + BS // 2 + 26, 124], fill=ribbon)
    if lid_rot: lid = lid.rotate(lid_rot, resample=Image.BICUBIC, center=(60 + BS // 2, 150))
    im.alpha_composite(lid, (0, int(oy - 110 + lid_dy)))
    if shake: im = im.rotate(shake, resample=Image.BICUBIC)
    return im
BOXES = [box_img(i) for i in range(3)]

def header(d, r):
    d.text((W // 2 + 5, 85), 'CHOOSE YOUR GIFT', font=font('Inter Black', 76), fill=(0, 0, 0), anchor='mm')
    d.text((W // 2, 80), 'CHOOSE YOUR GIFT', font=font('Inter Black', 76), fill=(255, 255, 255), anchor='mm')
    f = font('Inter Black', 34); s = f'ROUND {r + 1} OF {NR}  ·  CHRISTMAS EDITION'; w = d.textlength(s, font=f)
    d.rounded_rectangle([W // 2 - w / 2 - 28, 135, W // 2 + w / 2 + 28, 189], 27, fill=(214, 40, 50))
    d.text((W // 2, 162), s, font=f, fill=(255, 255, 255), anchor='mm')

def color_label(d, i):
    name, body, _ = COLORS[i]
    d.text((XS[i], BY + 255), name, font=font('Inter Black', 54), fill=tuple(min(255, c + 60) for c in body), anchor='mm')

_GLOW = {}
def glow(col, R):
    # small pre-blurred glow, cached per colour and radius (a full-frame blur every frame made renders crawl)
    if R < 6: return None
    key = (col, R)
    if key not in _GLOW:
        sz = 2 * R + 120; g = Image.new('RGBA', (sz, sz), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([60, 60, 60 + 2 * R, 60 + 2 * R], fill=col + (90,))
        _GLOW[key] = g.filter(ImageFilter.GaussianBlur(28))
    return _GLOW[key]

def prize(im, i, p, k):
    tier, col, em, label = p; bx = XS[i]; d = ImageDraw.Draw(im)
    gl = glow(col, int(170 * min(1, k)) // 6 * 6)
    if gl is not None: im.alpha_composite(gl, (int(bx - gl.width / 2), int(BY - 20 - gl.height / 2)))
    g = emoji(em, max(4, int(185 * k))); im.alpha_composite(g, (int(bx - g.width / 2), int(BY - 40 - g.height / 2))); d = ImageDraw.Draw(im)
    f = font('Inter Black', 34); tw = d.textlength(tier, font=f)
    d.rounded_rectangle([bx - tw / 2 - 22, BY + 85, bx + tw / 2 + 22, BY + 135], 25, fill=col)
    d.text((bx, BY + 111), tier, font=f, fill=(20, 20, 30), anchor='mm')
    d.text((bx, BY + 180), label, font=font('Inter Black', 34 if len(label) < 15 else 28), fill=(255, 255, 255), anchor='mm')

def card(lines, sub=None):
    im = BG.copy(); d = ImageDraw.Draw(im); y = 330
    for txt, size, c in lines:
        d.text((W // 2 + 5, y + 5), txt, font=font('Inter Black', size), fill=(0, 0, 0), anchor='mm')
        d.text((W // 2, y), txt, font=font('Inter Black', size), fill=c, anchor='mm'); y += int(size * 1.15)
    if sub: d.text((W // 2, y + 40), sub, font=font('Inter Display SemiBold', 46), fill=(235, 235, 245), anchor='mm')
    for i in range(3): im.alpha_composite(BOXES[i].resize((220, 260)), (W // 2 - 380 + i * 270, 760))
    return im
INTRO_IMG = card([('CHOOSE YOUR GIFT', 120, (255, 255, 255)), ('RED, GREEN OR GOLD?', 96, (255, 214, 60))],
                 f'{NR} rounds  ·  Christmas edition  ·  keep count of your LEGENDARY gifts')
OUTRO_IMG = card([('HOW MANY LEGENDARY', 100, (255, 214, 60)), ('GIFTS DID YOU GET?', 100, (255, 255, 255))],
                 f'Comment your number  ·  subscribe for Part {SEED + 1}')

INTRO_ARR, OUTRO_ARR = np.asarray(stamp(INTRO_IMG).convert('RGB')), np.asarray(stamp(OUTRO_IMG).convert('RGB'))

def frame(t):
    kind, a, b, x = next(s for s in segs if s[1] <= t < s[2] or s is segs[-1])
    if kind == 'intro': return INTRO_ARR
    if kind == 'outro': return OUTRO_ARR
    r = x if kind != 'open' else x[0]; im = BG.copy(); d = ImageDraw.Draw(im); header(d, r)
    opened = -1 if kind in ('card', 'pick') else (x[1] if kind == 'open' else 2)
    for i in range(3):
        if i < opened or kind == 'sum':
            prize(im, i, rounds[r][i], 1.0); d = ImageDraw.Draw(im); continue
        if kind == 'open' and i == x[1]:
            u = t - a
            if u < 0.55:
                bb = box_img(i, lid_dy=-600 * ease_in_out(u / 0.55), lid_rot=35 * ease_in_out(u / 0.55))
                im.alpha_composite(bb, (int(XS[i] - bb.width / 2), int(BY - bb.height / 2 - 40))); d = ImageDraw.Draw(im)
            k = ease_out_back((u - 0.2) * 3)
            if k > 0.02: prize(im, i, rounds[r][i], k); d = ImageDraw.Draw(im)
            continue
        if kind == 'card':
            k = ease_out_back((t - a - i * 0.1) * 4)
            if k <= 0.02: continue
            bb = BOXES[i].resize((max(2, int(BOXES[i].width * k)), max(2, int(BOXES[i].height * k))))
        else:
            sh = 1.5 * math.sin(t * 6 + i) if kind == 'pick' else 0
            if kind == 'open' and i == x[1] + 1 and b - t < 0.4: sh = 6 * math.sin(t * 60)
            bb = BOXES[i].rotate(sh, resample=Image.BICUBIC) if sh else BOXES[i]
        im.alpha_composite(bb, (int(XS[i] - bb.width / 2), int(BY - bb.height / 2 - 40))); d = ImageDraw.Draw(im)
        color_label(d, i)
    if kind == 'pick':
        u = (t - a) / PICK; left = max(1, math.ceil(b - t)); col = (255, 214, 60) if left > 2 else (255, 80, 90)
        cx, cy, R = W // 2, 985, 52
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(20, 15, 30))
        d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * (1 - u), fill=col, width=9)
        d.text((cx, cy + 2), str(left), font=font('Inter Black', 50), fill=col, anchor='mm')
        d.text((W // 2 - 330, 985), 'PICK ONE!', font=font('Inter Black', 54), fill=(255, 230, 90), anchor='mm')
        d.text((W // 2 + 360, 985), 'remember your colour', font=font('Inter Display SemiBold', 38), fill=(235, 235, 245), anchor='mm')
    if kind == 'sum':
        d.text((W // 2, 1000), 'WHAT DID YOU GET?', font=font('Inter Black', 50), fill=(255, 230, 90), anchor='mm')
    return np.asarray(stamp(im).convert('RGB'))

if '--preview' in sys.argv:
    for k, tt in enumerate((1.0, INTRO + 0.6, INTRO + RCARD + 2.0, INTRO + RCARD + PICK + 1.0, INTRO + RCARD + PICK + 3 * OPEN + 0.5, T - 2)):
        Image.fromarray(frame(tt)).save(f'{OUT}.p{k}.jpg', quality=80)
    print('preview', round(T, 1), 's'); sys.exit()

# ---------------------------------------------------------------- audio
au = Audio(T)
au.music_bed(T - OUTRO + 0.5, bpm=120, prog=((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)))
bell = lambda g=0.5: tone(1568, 1.2, 4, 0.16 * g) + tone(2093, 1.2, 5, 0.10 * g) + tone(3136, 1.2, 7, 0.05 * g)
au.sfx_at(0.1, bell(1.0))
au.say(0.4, f"Ho ho ho! Choose your gift! {NR} rounds. Red, green, or gold? Count how many legendary gifts you get!", voice='am_santa', speed=1.05)
for kind, a, b, x in segs:
    if kind == 'card':
        au.sfx_at(a, whoosh(0.4, 0.25))
        au.say(a + 0.15, f'Round {x + 1}!' if x % 5 else f'Round {x + 1}. Red, green, or gold?', voice='am_santa', speed=1.12)
    elif kind == 'pick':
        for s_ in range(1, int(PICK)): au.sfx_at(a + s_, heartbeat(0.4) if PICK - s_ <= 2 else tick())
    elif kind == 'open':
        r, i = x; tier, col, em, label = rounds[r][i]
        au.sfx_at(a + 0.2, chime(0.8) if tier != 'OOPS!' else tone(220, 0.5, 6, 0.25))
        au.say(a + 0.35, f"{COLORS[i][0].lower()}: {label.lower()}{'!' if tier != 'OOPS!' else '... oops!'}", voice='am_santa', speed=1.15)
    elif kind == 'outro':
        au.sfx_at(a, bell(1.0)); au.say(a + 0.3, f'How many legendary gifts did you get? Tell me in the comments, and subscribe for part {SEED + 1}!', voice='am_santa', speed=1.05)
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,lowpass=f=15000,alimiter=limit=0.5:attack=0.5:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-g', '60',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(np.ascontiguousarray(frame(n / FPS)).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
chap = [(0, 'Intro')] + [(s[1], f'Rounds {s[3] + 1}-{min(NR, s[3] + 5)}') for s in segs if s[0] == 'card' and s[3] % 5 == 0] + [(segs[-1][1], 'How many legendary gifts?')]
with open(OUT + '.chapters.txt', 'w') as f:
    for ts, nm in chap: f.write(f'{int(ts // 60)}:{int(ts % 60):02d} {nm}\n')
th = BG.copy().resize((1280, 720)); d = ImageDraw.Draw(th)
for i in range(3): th.alpha_composite(BOXES[i].resize((300, 355)), (95 + i * 380, 300))
for i, (txt, y, c, s) in enumerate((('CHOOSE YOUR GIFT', 95, (255, 255, 255), 96), ('RED, GREEN OR GOLD?', 205, (255, 214, 60), 74))):
    d.text((645, y + 5), txt, font=font('Inter Black', s), fill=(0, 0, 0), anchor='mm'); d.text((640, y), txt, font=font('Inter Black', s), fill=c, anchor='mm')
th.convert('RGB').save(OUT + '.thumb.jpg', quality=92)
print('gift_long', OUT, round(T, 1), 's', NR, 'rounds')
