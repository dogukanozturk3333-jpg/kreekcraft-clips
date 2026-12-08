#!/usr/bin/env python3
"""Box Pop — "Build Your Dream Team" long video (16:9): 11 rounds, one per position, 3 packs per round. The viewer picks a
pack before the reveal (5-second countdown), that player joins their team; at the end they add up the 11 ratings and
comment their total. Same card art as the Shorts (quiz/packcards.py).
  python3 -I quiz/packs_long.py SEED OUT.mp4 [--preview]"""
import sys, os, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'channel2')); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bwlkit import font, emoji, ease_out_back, ease_in_out, Audio, tone, chime, tick, heartbeat, whoosh, pop, SR
from boxpopmark import stamp
import packcards as P

SEED, OUT = int(sys.argv[1]), sys.argv[2]
W, H, FPS = 1920, 1080, 30
rnd = random.Random(SEED * 4241 + 9)

ROUNDS = ['GK', 'LB', 'CB', 'CB', 'RB', 'CM', 'CM', 'CAM', 'LW', 'RW', 'ST']
POSNAME = {'GK': 'GOALKEEPER', 'LB': 'LEFT BACK', 'CB': 'CENTRE BACK', 'RB': 'RIGHT BACK', 'CM': 'MIDFIELDER',
           'CAM': 'ATTACKING MID', 'LW': 'LEFT WINGER', 'RW': 'RIGHT WINGER', 'ST': 'STRIKER'}
SAY = {'GK': 'Goalkeeper.', 'LB': 'Left back.', 'CB': 'Centre back.', 'RB': 'Right back.', 'CM': 'Midfielder.',
       'CAM': 'Attacking midfielder.', 'LW': 'Left winger.', 'RW': 'Right winger.', 'ST': 'Striker.'}
used = set(); RP = []
for pos in ROUNDS:
    pool = [x for x in P.DB if x[2] == pos and x[0] not in used]
    three = rnd.sample(pool, 3); used.update(x[0] for x in three)
    RP.append([P.player(*x, rnd) for x in three])
CARDS = [[P.card_img(p) for p in r] for r in RP]

# ---------------------------------------------------------------- timeline
INTRO, OUTRO = 9.0, 16.0
TITLE_T, PICK_T, REV_T, HERO_X, HOLD_T = 1.8, 5.0, 3.2, 2.2, 3.2
RSTART, RLEN = [], []
t = INTRO
for r in RP:
    L = TITLE_T + PICK_T + 3 * REV_T + HERO_X * sum(p['hero'] for p in r) + HOLD_T
    RSTART.append(t); RLEN.append(L); t += L
END = t; T = END + OUTRO

def reveal_times(k):
    a = RSTART[k] + TITLE_T + PICK_T; out = []
    for p in RP[k]:
        out.append(a); a += REV_T + (HERO_X if p['hero'] else 0)
    return out, a

# score tiers for the outro
mx = sum(max(p['r'] for p in r) for r in RP); mean = sum(sum(p['r'] for p in r) / 3 for r in RP)
TIERS = [(mx - 6, "BALLON D'OR TEAM", (255, 120, 220)), (round(mean + 5), 'CHAMPIONS LEAGUE', (255, 215, 80)),
         (round(mean - 3), 'TOP LEAGUE', (110, 220, 255)), (0, 'SUNDAY LEAGUE', (200, 200, 200))]

# ---------------------------------------------------------------- art
BG = P.stadium_bg(W, H, pitch_from=0.86)
PACKS = [P.pack_img(i, 240, 368) for i in range(3)]
SLOT_X = [W // 2 - 520, W // 2, W // 2 + 520]; SLOT_Y = 600
CS = 0.66   # card scale in a slot

def rays(c, u, cx, cy, n=16, R=900, a=60):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(n):
        a0 = k * 2 * math.pi / n + u * 0.6
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a0 + 0.13), cy + R * math.sin(a0 + 0.13))], fill=c + (a,))
    return im.filter(ImageFilter.GaussianBlur(5))

CONF = [(rnd.random() * W, -rnd.random() * 500, rnd.uniform(-80, 80), rnd.uniform(300, 600), rnd.choice([(255, 220, 60), (255, 90, 170), (90, 200, 255), (255, 255, 255)]))
        for _ in range(110)]

def header(d, k):
    P.text(d, (W // 2, 70), POSNAME[ROUNDS[k]], 84, (255, 230, 80), sw=7)
    P.text(d, (W // 2, 140), f'ROUND {k + 1} / 11', 40, (255, 255, 255), sw=4)
    # mini progress dots
    for j in range(11):
        x = W - 90 - (10 - j) * 34; c = (255, 230, 80) if j < k else (255, 255, 255) if j == k else (80, 90, 120)
        d.ellipse([x - 11, 59, x + 11, 81], fill=c + (255,))

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    if t < INTRO:
        u = t
        P.text(d, (W // 2, 200), 'BUILD YOUR', 110, (255, 255, 255), sw=9)
        P.text(d, (W // 2, 330), 'DREAM TEAM', 150, (255, 230, 80), sw=11)
        P.text(d, (W // 2, 455), '11 ROUNDS  ·  3 PACKS EACH  ·  PICK ONE', 52, (110, 220, 255), sw=5)
        for i in range(3):
            k = min(1, max(0, (u - 0.6 - i * 0.2) / 0.5)); bob = math.sin(u * 3 + i) * 12
            pk = P.scaled(P.shine(PACKS[i], (u * 0.5 + i * 0.3) % 1), 0.05 + 0.95 * ease_out_back(k))
            P.shadowed(im, pk, (SLOT_X[i] - pk.width / 2, 700 + bob - pk.height / 2))
        d = ImageDraw.Draw(im)
        if u > 4.5: P.text(d, (W // 2, 990), 'Keep track of your ratings!', 54, (255, 255, 255), sw=5)
        return stamp(im)
    if t >= END:
        u = t - END
        P.text(d, (W // 2, 120), 'ADD UP YOUR 11 RATINGS', 92, (255, 255, 255), sw=8)
        for j, (th, name, col) in enumerate(TIERS):
            k = min(1, max(0, (u - 0.8 - j * 0.6) / 0.4)); y = 300 + j * 150
            if k <= 0: continue
            lab = f'{th}+' if th else f'UNDER {TIERS[j - 1][0]}'
            x0 = W // 2 - 620 + (1 - ease_out_back(k)) * -400
            d.rounded_rectangle([x0, y - 58, x0 + 1240, y + 58], 30, fill=(15, 20, 45, 220), outline=col + (255,), width=5)
            P.text(d, (x0 + 60, y), lab, 64, col, anchor='lm', sw=5)
            P.text(d, (x0 + 1180, y), name, 64, (255, 255, 255), anchor='rm', sw=5)
        if u > 4.0: P.text(d, (W // 2, 960), 'Comment your total 👇'.replace(' 👇', '') + '  ·  subscribe for more packs', 52, (110, 220, 255), sw=5)
        return stamp(im)
    k = max(j for j in range(11) if t >= RSTART[j]); u = t - RSTART[k]
    header(d, k)
    revs, hold_from = reveal_times(k)
    if u < TITLE_T + PICK_T:
        for i in range(3):
            q = min(1, max(0, (u - i * 0.15) / 0.45)); bob = math.sin(t * 3 + i * 1.3) * 10
            pk = P.scaled(P.shine(PACKS[i], (t * 0.5 + i * 0.3) % 1), 0.05 + 0.95 * ease_out_back(q))
            P.shadowed(im, pk, (SLOT_X[i] - pk.width / 2, SLOT_Y + bob - pk.height / 2))
        d = ImageDraw.Draw(im)
        if u >= TITLE_T:
            left = PICK_T - (u - TITLE_T); n = int(math.ceil(left))
            P.text(d, (W // 2, 905), f'PICK YOUR PACK  ·  {n}', 64, (255, 255, 255), sw=6)
            fr = left / PICK_T; d.rounded_rectangle([W // 2 - 400, 960, W // 2 - 400 + 800 * fr, 978], 9, fill=(255, 230, 80, 255))
        return stamp(im)
    # reveal phase
    for i, p in enumerate(RP[k]):
        a = revs[i]; v = t - a; cx = SLOT_X[i]
        if v < 0:
            pk = P.shine(PACKS[i], (t * 0.5 + i * 0.3) % 1); P.shadowed(im, pk, (cx - pk.width / 2, SLOT_Y - pk.height / 2)); continue
        if v < 0.8:
            jit = math.sin(v * 70) * 14 * v / 0.8
            pk = P.scaled(PACKS[i], 1 + 0.12 * v / 0.8, rot=jit * 0.4); P.shadowed(im, pk, (cx - pk.width / 2 + jit, SLOT_Y - pk.height / 2)); continue
        if p['hero']:
            if v < 0.8 + HERO_X + 0.6:
                im.alpha_composite(rays((255, 120, 220), t, cx, SLOT_Y)); d = ImageDraw.Draw(im)
                for x, y, vx, vy, c in CONF:
                    X, Y = x + vx * (v - 0.8), y + vy * (v - 0.8) + 200 * (v - 0.8) ** 2
                    if 0 <= Y <= H: d.rectangle([X, Y, X + 12, Y + 18], fill=c + (255,))
            s = CS * (1.18 if v < 0.8 + HERO_X else 1.0)
        else: s = CS
        q = min(1, (v - 0.8) / 0.4); c = P.scaled(CARDS[k][i], s * (0.3 + 0.7 * ease_out_back(q)))
        P.shadowed(im, c, (cx - c.width / 2, SLOT_Y - c.height / 2 + 10), blur=12)
        if v < 1.0:
            fl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(fl).ellipse([cx - 260, SLOT_Y - 260, cx + 260, SLOT_Y + 260], fill=(255, 255, 255, int(220 * (1 - (v - 0.8) / 0.2))))
            im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(40)))
        if p['hero'] and v < 0.8 + HERO_X:
            d = ImageDraw.Draw(im); P.text(d, (cx, 1000), 'WALKOUT!', 70, (255, 255, 255), sw=7)
    d = ImageDraw.Draw(im)
    for i in range(3):
        P.text(d, (SLOT_X[i], 230), f'PACK {i + 1}', 46, (255, 255, 255), sw=5)
    if t >= hold_from:
        P.text(d, (W // 2, 1010), 'Write down your player!', 54, (110, 220, 255), sw=5)
    return stamp(im)

if '--preview' in sys.argv:
    tt = [4.0, RSTART[0] + 3, RSTART[0] + TITLE_T + PICK_T + 1.5, reveal_times(8)[1] + 1, T - 3]
    for x in tt: frame(x).convert('RGB').save(f'{OUT}.{x:.1f}.jpg', quality=85)
    print(round(T, 1), [[(p['name'], p['r']) for p in r] for r in RP], TIERS); sys.exit()

# ---------------------------------------------------------------- audio
def crowd(dur, g=0.5):
    n = int(dur * SR); x = np.cumsum(np.random.default_rng(5).normal(0, 1, n)); x -= np.convolve(x, np.ones(400) / 400, 'same')
    env = np.minimum(1, np.arange(n) / (0.4 * SR)) * np.minimum(1, (n - np.arange(n)) / (1.0 * SR))
    return (g * x / np.abs(x).max() * env).astype(np.float32)

au = Audio(T)
au.music_bed(T - 1.5, intense_from=None, bpm=110)
au.say(0.4, 'Build your dream team! Eleven rounds, three packs each round. Pick a pack, and that player joins your team. Keep track of your ratings!')
for k, pos in enumerate(ROUNDS):
    a = RSTART[k]
    au.sfx_at(a, whoosh(0.5, 0.35)); au.say(a + 0.25, SAY[pos])
    for s_ in range(int(PICK_T)): au.sfx_at(a + TITLE_T + s_, tick() if s_ < PICK_T - 2 else heartbeat(0.45))
    revs, _ = reveal_times(k)
    for i, p in enumerate(RP[k]):
        for q in range(6): au.sfx_at(revs[i] + q * 0.12, tick())
        au.sfx_at(revs[i] + 0.8, chime(0.9 if not p['hero'] else 1.3))
        if p['hero']: au.sfx_at(revs[i] + 0.8, crowd(HERO_X + 0.8, 0.35)); au.say(revs[i] + 1.0, "It's a walkout!")
au.say(END + 0.4, "Add up your eleven ratings. What's your team total? Comment your score, and subscribe for a new pack opening every day!")

wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,alimiter=limit=0.6:attack=0.5:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-g', '60',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
with open(OUT + '.chapters.txt', 'w') as f:
    f.write('0:00 Intro\n')
    for k, pos in enumerate(ROUNDS): f.write(f'{int(RSTART[k] // 60)}:{int(RSTART[k] % 60):02d} Round {k + 1} – {POSNAME[pos].title()}\n')
    f.write(f'{int(END // 60)}:{int(END % 60):02d} Your team rating\n')
print('packs_long', OUT, round(T, 1), 's')
