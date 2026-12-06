#!/usr/bin/env python3
"""Box Pop Quiz long-form (16:9): "Guess the Christmas Song by Emoji" — 40 songs, Easy → Medium → Hard. Each song: emoji
clue card, 7-second timer, then the title pops up and Santa (ElevenLabs, voices/santa) says it. Falling snow, level
cards, score ranks at the end, @boxpopquiz watermark. Writes OUT.mp4, OUT.chapters.txt, OUT.thumb.jpg.
  python3 -I quiz/xmas_songs_long.py OUT.mp4 [--preview]"""
import sys, os, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'channel2')); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw
import bwlkit
from bwlkit import font, emoji, ease_out_back, Audio, tone, tick, heartbeat, whoosh, pop, chime, SR
from boxpopmark import stamp
import xmas_songs_data as D

OUT = sys.argv[1]; PREVIEW = '--preview' in sys.argv
W, H, FPS, TIMER = 1920, 1080, 30, 8.0
N = len(D.SONGS)
INK = (40, 16, 24)
LOGO = Image.open(os.path.join(HERE, 'brand', 'boxpopquiz-logo.png')).convert('RGBA').resize((70, 70), Image.LANCZOS)
_m = Image.new('L', (70, 70), 0); ImageDraw.Draw(_m).ellipse([0, 0, 69, 69], fill=255); LOGO.putalpha(_m)

def vlen(txt):
    s = bwlkit.el_line(txt, 'am_santa')
    if s is None: raise SystemExit(f'voice line missing: {txt!r}')
    return len(s) / SR

# ---------------------------------------------------------------- background: deep red → pine green, warm glows
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = np.array([70, 10, 22], np.float32) * (1 - xx / W)[..., None] + np.array([8, 52, 36], np.float32) * (xx / W)[..., None]
g *= (0.75 + 0.35 * (1 - yy / H))[..., None]
for cx, cy, r, col in ((0.18, 0.1, 0.45, (255, 120, 60)), (0.85, 0.9, 0.5, (40, 200, 120)), (0.5, -0.15, 0.35, (255, 220, 140))):
    g += np.array(col, np.float32) * 0.22 * np.exp(-(((xx / W - cx) * W / H) ** 2 + (yy / H - cy) ** 2) / r ** 2)[..., None]
BG = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA'); del yy, xx, g
rs = random.Random(7)
FLAKES = [(rs.uniform(0, W), rs.uniform(0, H), rs.uniform(2, 6), rs.uniform(25, 70), rs.uniform(0, 6.28)) for _ in range(110)]

def snow(im, t):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, v, ph in FLAKES:
        yy = (y + v * t) % (H + 20) - 10; xx = x + 18 * math.sin(t * 0.8 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 150))
    im.alpha_composite(lay)

def shadow(d, xy, s, f, col, off=6):
    d.text((xy[0] + off, xy[1] + off), s, font=f, fill=(0, 0, 0), anchor='mm'); d.text(xy, s, font=f, fill=col, anchor='mm')

def pill(d, text, cx, cy, fill, size=40, ink=(30, 10, 20), pad=34):
    f = font('Inter Black', size); w = f.getlength(text)
    d.rounded_rectangle([cx - w / 2 - pad, cy - size * 0.85, cx + w / 2 + pad, cy + size * 0.85], int(size * 0.85), fill=fill)
    d.text((cx, cy + 2), text, font=f, fill=ink, anchor='mm')

def fit_font(text, start, maxw):
    s = start
    while font('Inter Black', s).getlength(text) > maxw and s > 30: s -= 4
    return font('Inter Black', s)

# ---------------------------------------------------------------- timeline
plan, t = [], 0.0
def add(kind, dur, **kw):
    global t; plan.append(dict(kind=kind, a=t, b=t + dur, **kw)); t += dur
add('intro', 0.5 + vlen(D.INTRO) + 0.8)
chapters = [(0.0, 'Intro')]
n = 0
for li, (lv, col, items) in enumerate(D.LEVELS):
    chapters.append((t, f'Level {li + 1}: {lv.title()} (songs {n + 1}-{n + len(items)})'))
    add('level', max(3.0, 0.4 + vlen(D.LEVEL_LINES[li]) + 0.9), li=li)
    for clue, title in items:
        n += 1; dv = vlen(D.say_title(title))
        r = 0.5 + TIMER + 0.25
        add('song', r + max(dv + 1.1, 2.4), n=n, li=li, clue=clue, title=title, ts=0.5, te=0.5 + TIMER, r=r)
chapters.append((t, 'Your score'))
add('outro', 0.4 + vlen(D.OUTRO) + 3.5)
T = t
print(f'total {T:.1f}s ({T / 60:.1f} min)')

# ---------------------------------------------------------------- frames
def chrome(im, li=None, n=None):
    d = ImageDraw.Draw(im)
    if li is not None:
        lv, col, _ = D.LEVELS[li]; pill(d, f'LEVEL {li + 1} · {lv}', W // 2, 57, col, size=30)
    if n is not None: d.text((W - 44, 57), f'SONG {n} / {N}', font=font('Inter Black', 34), fill=(255, 255, 255), anchor='rm')
    x0, x1, y = 140, W - 140, 1048; sw = (x1 - x0) / N; k = 0
    for lj, (_, col, items) in enumerate(D.LEVELS):
        for _ in items:
            k += 1; cur = n == k; c = col if (n is not None and k <= n) else (90, 60, 70)
            d.rounded_rectangle([x0 + (k - 1) * sw + 3, y - (9 if cur else 5), x0 + k * sw - 3, y + (9 if cur else 5)], 5, fill=c)
    return d

def clue_card(im, clue, k, cy=440, big=True):
    if k <= 0.02: return
    bw, bh = 1300 * k, 460 * k; x0, y0 = W / 2 - bw / 2, cy - bh / 2
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x0 + 10, y0 + 14, x0 + bw + 10, y0 + bh + 14], 50, fill=(0, 0, 0, 90))
    im.alpha_composite(sh); ImageDraw.Draw(im).rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 50, fill=(255, 250, 244, 255))
    n = len(clue); size = int(min(250, 1100 / n - 40) * k); gap = int(size * 0.18)
    tot = n * size + (n - 1) * gap; x = W / 2 - tot / 2
    for e in clue:
        g = emoji(e, max(2, size)); im.alpha_composite(g, (int(x), int(cy - size / 2))); x += size + gap

def timer(d, u, left, cx=960, cy=840, R=62):
    col = (255, 214, 60) if left > 2 else (255, 80, 90)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(30, 12, 18)); d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * (1 - u), fill=col, width=12)
    d.text((cx, cy + 2), str(left), font=font('Inter Black', 64), fill=col, anchor='mm')

def song_frame(p, tt):
    im = BG.copy(); snow(im, p['a'] + tt); d = chrome(im, p['li'], p['n'])
    k = ease_out_back(tt * 3.2)
    bounce = 1 + 0.06 * math.sin(min(1, max(0, tt - p['r']) * 3) * math.pi) if tt >= p['r'] else 1
    clue_card(im, p['clue'], k * bounce); d = ImageDraw.Draw(im)
    if tt < p['r']:
        shadow(d, (960, 735), 'GUESS THE SONG!', font('Inter Black', 50), (255, 255, 255), 4)
        if tt >= p['ts']: timer(d, min(1, (tt - p['ts']) / TIMER), max(1, math.ceil(p['te'] - tt)), cy=870)
        else: timer(d, 0, int(TIMER), cy=870)
    else:
        e = ease_out_back((tt - p['r']) * 3.5)
        f = fit_font(p['title'].upper(), 84, 1560); w = f.getlength(p['title'].upper()) * e
        hgt = 70 * e
        if e > 0.05:
            d.rounded_rectangle([960 - w / 2 - 50, 820 - hgt, 960 + w / 2 + 50, 820 + hgt], int(hgt), fill=(255, 214, 60))
            f2 = fit_font(p['title'].upper(), max(10, int(84 * e)), 1560 * e)
            d.text((960, 822), p['title'].upper(), font=f2, fill=INK, anchor='mm')
    return stamp(im)

def intro_frame(p, tt):
    im = BG.copy(); snow(im, tt); d = chrome(im)
    k = ease_out_back(tt * 2.5)
    shadow(d, (960, 230), 'GUESS THE', font('Inter Black', max(8, int(120 * k))), (255, 255, 255), 7)
    shadow(d, (960, 370), 'CHRISTMAS SONG', font('Inter Black', max(8, int(140 * k))), (255, 214, 60), 8)
    e = ease_out_back((tt - 1.0) * 3)
    if e > 0.05:
        for j, em in enumerate(['🎄', '🎶', '🎅', '🔔', '⛄']):
            s = int(150 * e); im.alpha_composite(emoji(em, max(2, s)), (int(960 + (j - 2) * 220 - s / 2), 520))
        d = ImageDraw.Draw(im)
    for j, (txt, col) in enumerate((('40 SONGS', (88, 220, 130)), ('EASY → HARD', (255, 80, 100)), ('8 SECONDS EACH', (255, 214, 60)))):
        e = ease_out_back((tt - 2.0 - j * 0.5) * 3)
        if e > 0.05: pill(d, txt, 560 + j * 400, 820, col, size=max(8, int(42 * e)))
    return stamp(im)

def level_frame(p, tt):
    li = p['li']; lv, col, items = D.LEVELS[li]
    im = BG.copy(); snow(im, p['a'] + tt); d = chrome(im, li)
    k = ease_out_back(tt * 2.6)
    shadow(d, (960, 400), f'LEVEL {li + 1}', font('Inter Black', max(8, int(190 * k))), (255, 255, 255), 8)
    shadow(d, (960, 580), lv, font('Inter Black', max(8, int(120 * k))), col, 7)
    e = ease_out_back((tt - 0.7) * 3)
    if e > 0.05: pill(d, f'{len(items)} SONGS', 960, 760, col, size=max(8, int(44 * e)))
    return stamp(im)

RANKS = [('35 – 40', 'CHRISTMAS EXPERT 🎅'), ('25 – 34', 'SANTA\'S HELPER'), ('15 – 24', 'SNOWMAN'), ('0 – 14', 'ELF IN TRAINING')]
RCOL = [(220, 150, 0), (40, 170, 90), (60, 140, 230), (200, 60, 90)]
def outro_frame(p, tt):
    im = BG.copy(); snow(im, p['a'] + tt); d = chrome(im)
    shadow(d, (960, 170), 'HOW MANY DID YOU GET?', font('Inter Black', 92), (255, 255, 255), 6)
    for j, (rng, name) in enumerate(RANKS):
        e = ease_out_back((tt - 0.5 - j * 0.35) * 3)
        if e <= 0.05: continue
        y = 330 + j * 125; name = name.replace(' 🎅', '')
        d.rounded_rectangle([470, y - 52, 1450, y + 52], 28, fill=(255, 250, 244, 240))
        d.text((530, y + 2), rng, font=font('Inter Black', 50), fill=INK, anchor='lm')
        d.text((1410, y + 2), name, font=font('Inter Black', 50), fill=RCOL[j], anchor='rm')
    e = ease_out_back((tt - 2.4) * 3)
    if e > 0.05:
        pill(d, 'COMMENT YOUR SCORE', 700, 900, (255, 214, 60), size=max(8, int(44 * e)))
        pill(d, 'SUBSCRIBE', 1260, 900, (255, 70, 80), size=max(8, int(44 * e)), ink=(255, 255, 255))
    return stamp(im)

def frame(t):
    p = next((x for x in plan if x['a'] <= t < x['b']), plan[-1]); tt = t - p['a']
    return {'intro': intro_frame, 'level': level_frame, 'outro': outro_frame, 'song': song_frame}[p['kind']](p, tt)

with open(OUT + '.chapters.txt', 'w') as f:
    for ts, name in chapters: f.write(f'{int(ts // 60)}:{int(ts % 60):02d} {name}\n')

th = BG.copy(); snow(th, 3.0); d = ImageDraw.Draw(th)
shadow(d, (960, 120), 'GUESS THE', font('Inter Black', 120), (255, 255, 255), 8)
shadow(d, (960, 250), 'CHRISTMAS SONG', font('Inter Black', 150), (255, 214, 60), 9)
clue_card(th, ['🔴', '👃', '🦌'], 1.0, cy=600)
d = ImageDraw.Draw(th); pill(d, '40 SONGS · EASY → HARD', 960, 940, (255, 80, 100), size=64, ink=(255, 255, 255))
th.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT + '.thumb.jpg', quality=92)

if PREVIEW:
    probes = [3.0, plan[1]['a'] + 1.5]
    for sn in (1, 14, 27, 40):
        p = next(x for x in plan if x.get('n') == sn); probes += [p['a'] + 3, p['a'] + p['r'] + 0.8]
    probes.append(plan[-1]['a'] + 4)
    for j, pt in enumerate(probes): frame(pt).convert('RGB').resize((960, 540)).save(f'{OUT}.p{j:02d}.jpg', quality=82)
    print('preview', len(probes)); sys.exit()

au = Audio(T)
au.music_bed(T - 1.0, bpm=118, prog=((60, 64, 67), (65, 69, 72), (62, 65, 69), (67, 71, 74)))
au.music *= 0.42
for p in plan:
    a = p['a']
    if p['kind'] == 'intro': au.sfx_at(a + 0.05, whoosh(0.5, 0.3)); au.say(a + 0.5, D.INTRO, voice='am_santa')
    elif p['kind'] == 'level': au.sfx_at(a, whoosh(0.5, 0.35)); au.sfx_at(a + 0.25, chime(0.7)); au.say(a + 0.4, D.LEVEL_LINES[p['li']], voice='am_santa')
    elif p['kind'] == 'outro': au.sfx_at(a, chime(0.9)); au.say(a + 0.4, D.OUTRO, voice='am_santa')
    else:
        au.sfx_at(a, pop(0.25))
        for s_ in range(1, int(TIMER)): au.sfx_at(a + p['ts'] + s_, heartbeat(0.4) if TIMER - s_ <= 2 else tick())
        au.sfx_at(a + p['r'], chime(1.0)); au.say(a + p['r'] + 0.1, D.say_title(p['title']), voice='am_santa')
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                        '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,alimiter=limit=0.6:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for k in range(int(T * FPS)):
    enc.stdin.write(frame(k / FPS).convert('RGB').tobytes())
    if k % 1800 == 0: print(f'  {k / FPS / 60:.1f} min', flush=True)
enc.stdin.close(); enc.wait(); os.remove(wav)
print('xmas_songs_long', OUT, f'{T:.1f}s')
