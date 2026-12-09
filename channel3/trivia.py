#!/usr/bin/env python3
"""General-knowledge trivia (TV quiz look), 1920x1080, no voice. Usage: python3 -I channel3/trivia.py OUT.mp4 [--stills DIR]"""
import os, sys, math, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channel2'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import bwlkit as K

OUT = sys.argv[1]; W, H, FPS, SR = 1920, 1080, 30, K.SR
F = lambda s, w='ExtraBold': K.font(f'Inter:style={w}', s)
NAVY, NAVY2, ORANGE, WHITE, DIM = (14, 20, 58), (32, 26, 92), (255, 158, 40), (255, 255, 255), (180, 190, 230)
GREEN, RED, CARD = (60, 205, 110), (235, 70, 80), (38, 46, 110)

Q = [  # (level, question, options, correct index, fact) — every answer checked
 ('EASY', 'What is the largest ocean on Earth?', ['Atlantic', 'Indian', 'Pacific', 'Arctic'], 2, 'It covers about a third of the planet.'),
 ('EASY', 'How many continents are there?', ['5', '6', '7', '8'], 2, 'Asia is the biggest, Australia the smallest.'),
 ('EASY', 'Which planet is called the Red Planet?', ['Venus', 'Mars', 'Jupiter', 'Mercury'], 1, 'Its red colour comes from rusty iron in the soil.'),
 ('EASY', 'Which gas do plants take in from the air?', ['Oxygen', 'Nitrogen', 'Carbon dioxide', 'Helium'], 2, 'They use it to make sugar and give out oxygen.'),
 ('MEDIUM', 'What is the capital of Australia?', ['Sydney', 'Melbourne', 'Canberra', 'Perth'], 2, 'It was built as a compromise between Sydney and Melbourne.'),
 ('MEDIUM', 'How many bones are in the adult human body?', ['186', '206', '226', '256'], 1, 'Babies are born with around 300. Many fuse as we grow.'),
 ('MEDIUM', 'Who painted the Mona Lisa?', ['Michelangelo', 'Leonardo da Vinci', 'Raphael', 'Van Gogh'], 1, 'It hangs in the Louvre in Paris.'),
 ('HARD', 'Which country has the most time zones?', ['Russia', 'USA', 'China', 'France'], 3, 'Thanks to its overseas territories: 12 time zones!'),
 ('HARD', 'What is the smallest country in the world?', ['Monaco', 'Vatican City', 'San Marino', 'Malta'], 1, 'It is smaller than half a square kilometre.'),
 ('HARD', 'How many hearts does an octopus have?', ['1', '2', '3', '4'], 2, 'Two pump blood to the gills, one to the rest of the body.'),
]
LVL_COL = {'EASY': GREEN, 'MEDIUM': ORANGE, 'HARD': RED}

# timeline
INTRO, CARD_T, QIN, THINK, REVEAL, OUTRO = 4.5, 2.2, 1.2, 7.0, 3.4, 9.0
EV, t = [], INTRO
for i, q in enumerate(Q):
    if i == 0 or Q[i - 1][0] != q[0]: EV.append(('card', t, q[0])); t += CARD_T
    EV.append(('q', t, i)); t += QIN + THINK + REVEAL
EV.append(('outro', t, None)); T = t + OUTRO

# background: navy gradient + soft moving spotlights (precomputed base)
yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
BASE = (np.array(NAVY, np.float32) + (np.array(NAVY2, np.float32) - np.array(NAVY, np.float32)) * (1 - yy / (H // 4))[..., None])
def background(tt):
    a = BASE.copy()
    for k, (cx, sp) in enumerate(((0.25, 0.3), (0.75, -0.25))):
        x = (cx + 0.08 * math.sin(tt * sp + k)) * W / 4
        g = np.exp(-(((xx - x) / 120) ** 2 + ((yy - 30) / 160) ** 2))
        a += g[..., None] * np.array([40, 30, 90], np.float32)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(14):     # floating dots
        x = (k * 157 + tt * (10 + k)) % W; y = (k * 271 + 40 * math.sin(tt * 0.5 + k)) % H
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, 28))
    return im

def ctext(d, xy, s, size, fill=WHITE, w='ExtraBold', anchor='mm'):
    d.text(xy, s, font=F(size, w), fill=fill, anchor=anchor)
def fit(d, s, size, maxw, w='ExtraBold'):
    while d.textlength(s, font=F(size, w)) > maxw and size > 20: size -= 2
    return size
def pop(tt, at, dur=0.4): return K.ease_out_back((tt - at) / dur) if tt >= at else 0.0

def header(d, i, q):
    col = LVL_COL[q[0]]
    d.rounded_rectangle([60, 40, 330, 104], radius=32, fill=col)
    ctext(d, (195, 72), q[0], 34, NAVY)
    ctext(d, (W - 200, 72), f'QUESTION {i + 1}/{len(Q)}', 34, DIM, 'Bold')

def draw_q(im, tt, at, i):
    lvl, text, opts, ok, fact = Q[i]; d = ImageDraw.Draw(im, 'RGBA'); header(d, i, Q[i])
    s = pop(tt, at, 0.5)
    if s > 0.02:
        w, h = 1500 * s, 210 * s
        d.rounded_rectangle([W / 2 - w / 2, 250 - h / 2, W / 2 + w / 2, 250 + h / 2], radius=40, fill=(255, 255, 255, 255))
        if s > 0.8: ctext(d, (W / 2, 250), text, fit(d, text, 64, 1400), NAVY)
    rv = at + QIN + THINK
    for k, o in enumerate(opts):
        sk = pop(tt, at + 0.5 + k * 0.15)
        if sk <= 0.02: continue
        cx = W / 2 + (-1 if k % 2 == 0 else 1) * 400; cy = 520 + (k // 2) * 175
        w, h = 740 * sk, 140 * sk
        fill, ink, lab = CARD, WHITE, ORANGE
        if tt >= rv:
            if k == ok:
                fill, lab = GREEN, WHITE
                pulse = 1 + 0.04 * math.sin((tt - rv) * 9) * max(0, 1 - (tt - rv) / 1.5); w *= pulse; h *= pulse
            else: fill, ink, lab = (30, 34, 70), (120, 125, 160), (120, 125, 160)
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=30, fill=fill, outline=(255, 255, 255, 40), width=3)
        if sk > 0.8:
            d.ellipse([cx - w / 2 + 22, cy - 42, cx - w / 2 + 106, cy + 42], fill=lab)
            ctext(d, (cx - w / 2 + 64, cy), 'ABCD'[k], 44, NAVY if lab != (120, 125, 160) else (40, 44, 80))
            ctext(d, (cx + 40, cy), o, fit(d, o, 52, 560), ink)
            if tt >= rv and k == ok:
                e = K.emoji('✅', 70); im.paste(e, (int(cx + w / 2 - 100), int(cy - 35)), e)
    # timer bar
    if at + QIN <= tt < rv:
        u = (tt - at - QIN) / THINK; left = math.ceil(THINK * (1 - u))
        d.rounded_rectangle([360, 890, W - 360, 926], radius=18, fill=(255, 255, 255, 30))
        col = GREEN if u < 0.5 else ORANGE if u < 0.8 else RED
        d.rounded_rectangle([360, 890, 360 + (W - 720) * (1 - u), 926], radius=18, fill=col)
        d.ellipse([W / 2 - 46, 950, W / 2 + 46, 1042], fill=col); ctext(d, (W / 2, 996), str(left), 50, NAVY)
    if tt >= rv + 0.4:
        a = min(1, (tt - rv - 0.4) / 0.3)
        d.rounded_rectangle([300, 920, W - 300, 1020], radius=26, fill=(255, 158, 40, int(240 * a)))
        e = K.emoji('💡', 54); im.paste(e, (330, 943), e)
        ctext(d, (W / 2 + 30, 970), fact, fit(d, fact, 40, 1150, 'Bold'), NAVY, 'Bold')

def draw_card(im, tt, at, lvl):
    d = ImageDraw.Draw(im, 'RGBA'); s = pop(tt, at, 0.5); col = LVL_COL[lvl]
    n = sum(1 for q in Q if q[0] == lvl)
    if s > 0.02:
        w, h = 900 * s, 300 * s
        d.rounded_rectangle([W / 2 - w / 2, H / 2 - h / 2 - 40, W / 2 + w / 2, H / 2 + h / 2 - 40], radius=50, fill=col)
        if s > 0.8:
            ctext(d, (W / 2, H / 2 - 80), f'{lvl} ROUND', 110, NAVY)
            ctext(d, (W / 2, H / 2 + 30), f'{n} questions  ·  7 seconds each', 40, NAVY, 'Bold')

def draw_intro(im, tt):
    d = ImageDraw.Draw(im, 'RGBA')
    s = pop(tt, 0.2, 0.6)
    if s > 0.02:
        ctext(d, (W / 2, 300), 'GENERAL KNOWLEDGE QUIZ', int(104 * s))
    if tt > 0.9: ctext(d, (W / 2, 420), f'{len(Q)} QUESTIONS  ·  EASY → HARD', 54, ORANGE)
    if tt > 1.6:
        for k, e in enumerate(('🌍', '🧪', '🏛️', '🐙')):
            sk = pop(tt, 1.6 + k * 0.15); em = K.emoji(e, int(130 * sk))
            if sk > 0.05: im.paste(em, (int(W / 2 + (k - 1.5) * 220 - em.width / 2), 520), em)
    if tt > 2.6:
        d.rounded_rectangle([W / 2 - 520, 760, W / 2 + 520, 860], radius=50, fill=(255, 255, 255, 235))
        ctext(d, (W / 2, 810), 'Keep score: 1 point for every right answer!', 40, NAVY, 'Bold')

def draw_outro(im, tt, at):
    d = ImageDraw.Draw(im, 'RGBA'); ctext(d, (W / 2, 150), 'WHAT WAS YOUR SCORE?', 96)
    tiers = [('0 – 3', 'Beginner', (120, 125, 160)), ('4 – 6', 'Smart', GREEN), ('7 – 9', 'Genius', ORANGE), ('10', 'LEGEND', RED)]
    for k, (rng_, name, col) in enumerate(tiers):
        s = pop(tt, at + 0.4 + k * 0.35)
        if s <= 0.02: continue
        cy = 330 + k * 130; w = 900 * s
        d.rounded_rectangle([W / 2 - w / 2, cy - 52, W / 2 + w / 2, cy + 52], radius=30, fill=col)
        if s > 0.8: ctext(d, (W / 2 - 250, cy), rng_, 50, NAVY); ctext(d, (W / 2 + 120, cy), name, 54, NAVY)
    if tt > at + 2.4:
        ctext(d, (W / 2, 890), 'Comment your score  👇'.replace('  👇', ''), 50, WHITE, 'Bold')
        s = pop(tt, at + 3.0)
        if s > 0.05:
            d.rounded_rectangle([W / 2 - 230 * s, 950, W / 2 + 230 * s, 1040], radius=45, fill=(230, 40, 50))
            if s > 0.8: ctext(d, (W / 2, 995), 'SUBSCRIBE', 46)

def frame(tt):
    im = background(tt)
    if tt < INTRO: draw_intro(im, tt)
    else:
        cur = None
        for e in EV:
            if tt >= e[1]: cur = e
        kind, at, x = cur
        if kind == 'card': draw_card(im, tt, at, x)
        elif kind == 'q': draw_q(im, tt, at, x)
        else: draw_outro(im, tt, at)
        if tt - at < 0.2: im = Image.blend(background(tt), im, (tt - at) / 0.2)
    if tt > T - 0.6: im = Image.blend(im, Image.new('RGB', (W, H)), (tt - (T - 0.6)) / 0.6)
    return im

if '--stills' in sys.argv:
    D = sys.argv[sys.argv.index('--stills') + 1]; os.makedirs(D, exist_ok=True)
    for k, tt in enumerate([3.5, EV[0][1] + 1.5, EV[1][1] + 4, EV[1][1] + QIN + THINK + 1.5, EV[8][1] + 4, T - 2]):
        frame(tt).save(f'{D}/t{k}.jpg', quality=85)
    sys.exit()

au = K.Audio(T)
au.music_bed(T - 2.5, bpm=118, prog=((60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)))
au.music *= 0.8
for kind, at, x in EV:
    au.sfx_at(at, K.whoosh(0.4, 0.2))
    if kind == 'q':
        for k in range(4): au.sfx_at(at + 0.5 + k * 0.15, K.pop(0.16))
        for s_ in range(int(THINK)): au.sfx_at(at + QIN + s_, K.tick())
        au.sfx_at(at + QIN + THINK, K.chime(1.0))
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21',
                        '-tune', 'animation', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT],
                       stdin=subprocess.PIPE)
for n in range(int(T * FPS)): enc.stdin.write(frame(n / FPS).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav); print('wrote', OUT, f'{T:.1f}s')
