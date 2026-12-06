#!/usr/bin/env python3
"""Brain Warp Lab long-form (16:9): "Can You Pass This Math Test?" — 30 order-of-operations questions in 5 levels
(Easy → Genius). Each question: voiced number, 7-second timer, then the worked solution one step at a time (the part
being calculated is highlighted, the rule is named on screen and said aloud) and the answer. Voice: ElevenLabs Ethan
(voices/ethan, lines from channel2/mathtest_lines.py). Writes OUT.mp4, OUT.chapters.txt, OUT.thumb.jpg.
  python3 -I channel2/mathtest_long.py OUT.mp4 [--preview]"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import bwlkit
from bwlkit import font, logo, ease_out_back, Audio, tone, tick, heartbeat, whoosh, pop, chime, SR
from mathtest_data import QUESTIONS, LEVELS, RULE_SHORT, solve, num_txt
import mathtest_lines as ML

OUT = sys.argv[1]; PREVIEW = '--preview' in sys.argv
W, H, FPS = 1920, 1080, 30
TIMER, STEP = 7.0, 1.45
INK, CARD = (24, 18, 48), (250, 248, 255)
VOICE = 'am_michael'

def vlen(txt):
    s = bwlkit.el_line(txt, VOICE)
    if s is None: raise SystemExit(f'voice line missing: {txt!r}')
    return len(s) / SR

# ---------------------------------------------------------------- background
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = np.array([16, 10, 42], np.float32) + np.array([26, 8, 40], np.float32) * (yy / H)[..., None]
for cx, cy, r, col in ((0.12, 0.15, 0.5, (110, 50, 210)), (0.9, 0.85, 0.55, (20, 130, 160)), (0.55, -0.1, 0.35, (200, 50, 160))):
    g += np.array(col, np.float32) * 0.33 * np.exp(-(((xx / W - cx) * W / H) ** 2 + (yy / H - cy) ** 2) / r ** 2)[..., None]
BG = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA'); del yy, xx, g

def shadow(d, xy, s, f, col, off=5, anchor='mm'):
    d.text((xy[0] + off, xy[1] + off), s, font=f, fill=(0, 0, 0), anchor=anchor); d.text(xy, s, font=f, fill=col, anchor=anchor)

def pill(d, text, cx, cy, fill, size=40, ink=(20, 12, 40), pad=34):
    f = font('Inter Black', size); w = f.getlength(text)
    d.rounded_rectangle([cx - w / 2 - pad, cy - size * 0.85, cx + w / 2 + pad, cy + size * 0.85], int(size * 0.85), fill=fill)
    d.text((cx, cy + 2), text, font=f, fill=ink, anchor='mm')

# ---------------------------------------------------------------- expression layout
def segments(toks, size):
    """-> [(text, x, width, token_index, is_sup)], total width. Operators get spacing; 2(…) keeps no space."""
    f, fs = font('Inter Black', size), font('Inter Black', int(size * 0.58)); gap = size * 0.30
    out, x = [], 0.0
    for i, (k, v) in enumerate(toks):
        if k == 'n': s, ff, sup = num_txt(v), f, False
        elif k == '^': s, ff, sup = str(v), fs, True
        else: s, ff, sup = k, f, False
        pre = post = 0.0
        if k in '+−×÷': pre = post = gap
        w = ff.getlength(s)
        x += pre; out.append((s, x, w, i, sup)); x += w + post
        if sup: x += size * 0.04
    return out, x

def draw_expr(d, toks, cx, cy, size, col=INK, hl=None, hl_col=(255, 214, 60), new_idx=None, prefix='', alpha=255):
    segs, w = segments(toks, size)
    f = font('Inter Black', size); fs = font('Inter Black', int(size * 0.58))
    pw = f.getlength(prefix) if prefix else 0
    x0 = cx - (w + pw) / 2 + pw
    if prefix: d.text((x0 - pw, cy), prefix, font=f, fill=col + (alpha,), anchor='lm')
    if hl:
        a = [s for s in segs if hl[0] <= s[3] < hl[1]]
        xa, xb = x0 + a[0][1] - size * 0.14, x0 + a[-1][1] + a[-1][2] + size * 0.14
        d.rounded_rectangle([xa, cy - size * 0.62, xb, cy + size * 0.62], int(size * 0.22), fill=hl_col + (alpha,))
    for s, x, sw, i, sup in segs:
        c = (220, 40, 150) if i == new_idx else col
        if sup: d.text((x0 + x, cy - size * 0.36), s, font=fs, fill=c + (alpha,), anchor='lm')
        else: d.text((x0 + x, cy), s, font=f, fill=c + (alpha,), anchor='lm')
    return w + pw

def fit(toks, start, maxw):
    s = start
    while segments(toks, s)[1] > maxw and s > 40: s -= 4
    return s

# ---------------------------------------------------------------- timeline (driven by real voice lengths)
au = None
plan, t = [], 0.0
def add(kind, dur, **kw):
    global t; plan.append(dict(kind=kind, a=t, b=t + dur, **kw)); t += dur

d1, d2, d3 = (vlen(x) for x in ML.INTRO)
add('title', 0.5 + d1 + 0.6)
add('rules', 0.3 + d2 + 0.8)
add('go', 0.2 + d3 + 0.7)
chapters = [(0.0, 'Intro & the order of operations')]
n = 0
for li, (lv, col, qs) in enumerate(LEVELS):
    if li == 3: add('half', 0.3 + vlen(ML.HALF) + 0.8)
    chapters.append((t, f'Level {li + 1}: {lv.title()} (questions {n + 1}-{n + len(qs)})' if li < 4 else f'Level 5: Genius (questions {n + 1}-{n + len(qs)})'))
    add('level', max(3.2, 0.4 + vlen(ML.LEVEL[li]) + 1.0), li=li)
    for e, say in qs:
        n += 1
        if n == 30: chapters.append((t, 'Final question: the one that broke the internet'))
        steps = solve(e); ans = steps[-1][2][0][1]
        dq, dr, da = vlen(ML.qline(n)), vlen(say), vlen(ML.aline(ans))
        ts = max(1.0, 0.25 + dq + 0.2); te = ts + TIMER; r = te + 0.35
        st0 = r + 0.15; last = st0 + (len(steps) - 1) * STEP + 0.6
        at = max(last + 0.35, r + dr + 0.3)
        end = at + da + (1.4 if n != 30 else 0.6)
        q = dict(n=n, li=li, lv=lv, col=col, e=e, say=say, steps=steps, ans=ans, ts=ts, te=te, r=r, st0=st0, at=at)
        if n == 30:
            q['deb'] = end; end += vlen(ML.DEBATE) + 1.6
        add('q', end, **q)
chapters.append((t, 'Your score'))
add('outro', 0.4 + vlen(ML.OUTRO) + 4.0)
T = t
print(f'total {T:.1f}s  ({T / 60:.1f} min)')

# ---------------------------------------------------------------- drawing
def header(d, q=None, level=None):
    lg = logo(70); return lg

def chrome(im, li=None, n=None, t=0):
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(64), (40, 26)); d.text((118, 58), 'BRAIN WARP LAB', font=font('Inter Black', 30), fill=(235, 230, 255), anchor='lm')
    if li is not None:
        lv, col, _ = LEVELS[li]; pill(d, f'LEVEL {li + 1} · {lv}', W // 2, 58, col, size=30)
    if n is not None:
        d.text((W - 48, 58), f'QUESTION {n} / 30', font=font('Inter Black', 32), fill=(255, 255, 255), anchor='rm')
    # progress: 30 segments coloured by level
    x0, x1, y = 160, W - 160, 1046; sw = (x1 - x0) / 30
    k = 0
    for lj, (_, col, qs) in enumerate(LEVELS):
        for _ in qs:
            k += 1; done = n is not None and k < n; cur = n == k
            c = col if (done or cur) else (70, 60, 110)
            d.rounded_rectangle([x0 + (k - 1) * sw + 3, y - (9 if cur else 5), x0 + k * sw - 3, y + (9 if cur else 5)], 5, fill=c)
    return d

def card(im, box=(150, 140, 1770, 900)):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([box[0] + 10, box[1] + 14, box[2] + 10, box[3] + 14], 46, fill=(0, 0, 0, 90))
    im.alpha_composite(sh); ImageDraw.Draw(im).rounded_rectangle(box, 46, fill=CARD + (255,))

def timer(d, u, left, cx=960, cy=968, R=56):
    col = (255, 214, 60) if left > 2 else (255, 80, 90)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(20, 15, 35)); d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * (1 - u), fill=col, width=11)
    d.text((cx, cy + 2), str(left), font=font('Inter Black', 58), fill=col, anchor='mm')

def q_frame(q, tt):
    im = BG.copy(); d = chrome(im, q['li'], q['n'])
    k = ease_out_back(tt * 3.2); bx = (150, 140, 1770, 900)
    if k < 1:
        cy = 520; hh = 380 * k; bx = (150, cy - hh, 1770, cy + hh)
    card(im, bx); d = ImageDraw.Draw(im)
    if k < 0.6: return im
    steps = q['steps']; toks0 = steps[0][0]
    if tt < q['r']:
        size = fit(toks0, 150, 1440)
        draw_expr(d, toks0, 960, 430, size)
        d.text((960, 640), '= ?', font=font('Inter Black', 120), fill=(225, 45, 80), anchor='mm')
        if q['n'] == 30: d.text((960, 800), 'the one that broke the internet', font=font('Inter Display SemiBold', 44), fill=(120, 110, 150), anchor='mm')
        if q['ts'] <= tt < q['te']:
            u = (tt - q['ts']) / TIMER; timer(d, u, max(1, math.ceil(q['te'] - tt)))
        elif tt < q['ts']:
            timer(d, 0, int(TIMER))
        else:
            pill(d, "TIME'S UP", 960, 968, (255, 80, 90), size=36)
        return im
    # ---- worked solution
    rows = [steps[0][0]] + [s[2] for s in steps]
    nrow = len(rows); top, bottom = 210, 740
    gapy = min(150, (bottom - top) / max(1, nrow - 1))
    size = min(fit(toks0, 124, 1400), int(gapy * 0.74))
    y0 = (top + bottom) / 2 - (nrow - 1) * gapy / 2
    for j, toks in enumerate(rows):
        y = y0 + j * gapy
        if j == 0: show_t = q['r']
        else: show_t = q['st0'] + (j - 1) * STEP + 0.6
        if tt < show_t: break
        u = min(1, (tt - show_t) / 0.25)
        hl = None
        if j < nrow - 1:
            hs = q['st0'] + j * STEP
            if tt >= hs: hl = steps[j][1]
        is_last = j == nrow - 1
        nxt_shown = j < nrow - 1 and tt >= q['st0'] + j * STEP + 0.6
        col = (150, 140, 175) if nxt_shown else INK
        new_idx = None
        if j > 0:
            new_idx = steps[j - 1][1][0]  # the number that replaced the highlighted part
        if is_last:
            fin = tt >= q['at']; e = ease_out_back((tt - q['at']) * 4) if fin else 0
            c = (30, 170, 90) if fin else INK
            sz = int(size * (1 + 0.25 * e))
            if fin:
                f = font('Inter Black', sz); s = '= ' + num_txt(q['ans']); w = f.getlength(s)
                d.rounded_rectangle([960 - w / 2 - 40, y - sz * 0.7, 960 + w / 2 + 40, y + sz * 0.7], int(sz * 0.4), fill=(215, 247, 225))
                d.text((960, y), s, font=f, fill=c, anchor='mm')
            else:
                draw_expr(d, toks, 960, y, size, col=INK, prefix='= ', new_idx=new_idx, alpha=int(255 * u))
        else:
            draw_expr(d, toks, 960, y, size, col=col, hl=None if nxt_shown else hl, prefix='= ' if j else '', new_idx=new_idx if not nxt_shown else None, alpha=int(255 * u))
    # rule chip
    e = ease_out_back((tt - q['r']) * 4)
    if e > 0.05: pill(d, RULE_SHORT[q['say']], 960, 858, (255, 214, 60), size=max(8, int(38 * e)))
    if 'deb' in q and tt >= q['deb']:
        e = ease_out_back((tt - q['deb']) * 4)
        d.text((960, 968), 'Some calculators say 1  ·  standard rules (left to right) give 9', font=font('Inter Display SemiBold', max(8, int(40 * e))), fill=(255, 255, 255), anchor='mm')
    return im

ORDER = [('1', 'BRACKETS', '( )'), ('2', 'POWERS', 'x²'), ('3', 'MULTIPLY & DIVIDE', '× ÷  left → right'), ('4', 'ADD & SUBTRACT', '+ −  left → right')]

def intro_frame(p, tt):
    im = BG.copy(); d = chrome(im)
    if p['kind'] == 'title':
        k = ease_out_back(tt * 2.5)
        shadow(d, (960, 360), 'CAN YOU PASS', font('Inter Black', max(8, int(130 * k))), (255, 255, 255), 7)
        shadow(d, (960, 510), 'THIS MATH TEST?', font('Inter Black', max(8, int(130 * k))), (255, 214, 60), 7)
        for j, (txt, col) in enumerate((('30 QUESTIONS', (88, 220, 130)), ('EASY → GENIUS', (255, 80, 100)), ('7 SECONDS EACH', (46, 230, 214)))):
            e = ease_out_back((tt - 1.0 - j * 0.5) * 3)
            if e > 0.05: pill(d, txt, 560 + j * 400, 720, col, size=max(8, int(40 * e)))
    elif p['kind'] == 'rules':
        shadow(d, (960, 190), 'THE ORDER OF OPERATIONS', font('Inter Black', 84), (255, 255, 255), 6)
        dur = p['b'] - p['a']
        for j, (num, name, sym) in enumerate(ORDER):
            e = ease_out_back((tt - 0.6 - j * (dur - 2.5) / 4) * 3)
            if e <= 0.05: continue
            y = 330 + j * 150; col = [(88, 220, 130), (70, 170, 255), (255, 176, 40), (235, 80, 200)][j]
            d.rounded_rectangle([360, y - 60, 1560, y + 60], 30, fill=(255, 255, 255, int(235 * min(1, e))))
            d.ellipse([380, y - 46, 472, y + 46], fill=col); d.text((426, y + 2), num, font=font('Inter Black', 56), fill=(20, 12, 40), anchor='mm')
            d.text((510, y + 2), name, font=font('Inter Black', int(54 * min(1, e))), fill=INK, anchor='lm')
            d.text((1520, y + 2), sym, font=font('Inter Black', int(50 * min(1, e))), fill=col, anchor='rm')
    else:  # go
        k = ease_out_back(tt * 3)
        shadow(d, (960, 430), 'KEEP SCORE', font('Inter Black', max(8, int(150 * k))), (255, 214, 60), 7)
        shadow(d, (960, 600), "LET'S GO!", font('Inter Black', max(8, int(110 * k))), (255, 255, 255), 6)
    return im

def level_frame(p, tt):
    li = p['li']; lv, col, qs = LEVELS[li]
    im = BG.copy(); d = chrome(im, li)
    k = ease_out_back(tt * 2.6)
    shadow(d, (960, 400), f'LEVEL {li + 1}', font('Inter Black', max(8, int(190 * k))), (255, 255, 255), 8)
    shadow(d, (960, 580), lv, font('Inter Black', max(8, int(120 * k))), col, 7)
    for j in range(6):
        e = ease_out_back((tt - 0.6 - j * 0.12) * 4)
        if e > 0.05:
            cx = 960 + (j - 2.5) * 90; r = 26 * e; d.ellipse([cx - r, 760 - r, cx + r, 760 + r], fill=col)
    return im

def half_frame(p, tt):
    im = BG.copy(); d = chrome(im)
    k = ease_out_back(tt * 2.6)
    shadow(d, (960, 420), 'HALFWAY!', font('Inter Black', max(8, int(170 * k))), (255, 214, 60), 8)
    shadow(d, (960, 600), '15+ so far?  You are doing great.', font('Inter Black', max(8, int(64 * k))), (255, 255, 255), 5)
    return im

RANKS = [('28 – 30', 'GENIUS', (255, 214, 60)), ('21 – 27', 'GREAT', (88, 220, 130)), ('11 – 20', 'GOOD', (70, 170, 255)), ('0 – 10', 'KEEP PRACTICING', (235, 80, 200))]
def outro_frame(p, tt):
    im = BG.copy(); d = chrome(im)
    shadow(d, (960, 170), "WHAT'S YOUR SCORE?", font('Inter Black', 96), (255, 255, 255), 6)
    for j, (rng, name, col) in enumerate(RANKS):
        e = ease_out_back((tt - 0.5 - j * 0.35) * 3)
        if e <= 0.05: continue
        y = 330 + j * 125
        d.rounded_rectangle([470, y - 52, 1450, y + 52], 28, fill=(255, 255, 255, 235))
        d.text((530, y + 2), rng, font=font('Inter Black', 50), fill=INK, anchor='lm')
        d.text((1410, y + 2), name, font=font('Inter Black', 50), fill=col if j else (220, 150, 0), anchor='rm')
    e = ease_out_back((tt - 2.4) * 3)
    if e > 0.05:
        pill(d, 'COMMENT YOUR SCORE', 700, 900, (255, 214, 60), size=max(8, int(44 * e)))
        pill(d, 'SUBSCRIBE', 1260, 900, (255, 70, 80), size=max(8, int(44 * e)), ink=(255, 255, 255))
    return im

def frame(t):
    p = next(x for x in plan if x['a'] <= t < x['b']) if t < T else plan[-1]
    tt = t - p['a']
    if p['kind'] in ('title', 'rules', 'go'): return intro_frame(p, tt)
    if p['kind'] == 'level': return level_frame(p, tt)
    if p['kind'] == 'half': return half_frame(p, tt)
    if p['kind'] == 'outro': return outro_frame(p, tt)
    return q_frame(p, tt)

# ---------------------------------------------------------------- chapters + thumbnail
with open(OUT + '.chapters.txt', 'w') as f:
    for ts, name in chapters: f.write(f'{int(ts // 60)}:{int(ts % 60):02d} {name}\n')

th = BG.copy(); d = ImageDraw.Draw(th)
shadow(d, (960, 150), 'CAN YOU PASS?', font('Inter Black', 150), (255, 214, 60), 9)
d.rounded_rectangle([170, 300, 1750, 740], 50, fill=CARD + (255,))
from mathtest_data import tokenize
draw_expr(d, tokenize('6 ÷ 2(1 + 2)'), 820, 520, 190)
d.text((1560, 520), '= ?', font=font('Inter Black', 190), fill=(225, 45, 80), anchor='mm')
pill(d, '30 QUESTIONS', 600, 880, (88, 220, 130), size=64)
pill(d, 'EASY → GENIUS', 1320, 880, (255, 80, 100), size=64, ink=(255, 255, 255))
th.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT + '.thumb.jpg', quality=92)

if PREVIEW:
    probes = [1.5, plan[1]['a'] + 4, plan[3]['a'] + 1.5]
    for qn in (7, 14, 22, 25, 30):
        q = next(x for x in plan if x.get('n') == qn)
        probes += [q['a'] + 3, q['a'] + q['st0'] + STEP * 1.2, q['a'] + q['at'] + 0.6]
    probes += [plan[-1]['a'] + 4]
    for j, pt in enumerate(probes): frame(pt).convert('RGB').resize((960, 540)).save(f'{OUT}.p{j:02d}.jpg', quality=82)
    print('preview', len(probes)); sys.exit()

# ---------------------------------------------------------------- audio
au = Audio(T)
au.music_bed(T - 1.0, bpm=96, prog=((57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)))
au.music *= 0.45
for p in plan:
    a = p['a']
    if p['kind'] == 'title': au.sfx_at(a + 0.05, whoosh(0.5, 0.3)); au.say(a + 0.5, ML.INTRO[0])
    elif p['kind'] == 'rules': au.say(a + 0.3, ML.INTRO[1])
    elif p['kind'] == 'go': au.sfx_at(a, pop(0.3)); au.say(a + 0.2, ML.INTRO[2])
    elif p['kind'] == 'half': au.sfx_at(a, chime(0.8)); au.say(a + 0.3, ML.HALF)
    elif p['kind'] == 'level': au.sfx_at(a, whoosh(0.5, 0.35)); au.sfx_at(a + 0.25, chime(0.7)); au.say(a + 0.4, ML.LEVEL[p['li']])
    elif p['kind'] == 'outro': au.sfx_at(a, chime(0.9)); au.say(a + 0.4, ML.OUTRO)
    else:
        au.sfx_at(a, whoosh(0.4, 0.25)); au.say(a + 0.25, ML.qline(p['n']))
        for s_ in range(1, int(TIMER)): au.sfx_at(a + p['ts'] + s_, heartbeat(0.4) if TIMER - s_ <= 2 else tick())
        au.sfx_at(a + p['te'], tone(660, 0.35, 5, 0.18))
        au.say(a + p['r'], p['say'])
        for j in range(len(p['steps'])): au.sfx_at(a + p['st0'] + j * STEP + 0.6, pop(0.18))
        au.sfx_at(a + p['at'], chime(0.9)); au.say(a + p['at'] + 0.1, ML.aline(p['ans']))
        if 'deb' in p: au.say(a + p['deb'], ML.DEBATE)
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                        '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,alimiter=limit=0.6:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-tune', 'animation', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for k in range(int(T * FPS)):
    enc.stdin.write(frame(k / FPS).convert('RGB').tobytes())
    if k % 1800 == 0: print(f'  {k / FPS / 60:.1f} min', flush=True)
enc.stdin.close(); enc.wait(); os.remove(wav)
print('mathtest_long', OUT, f'{T:.1f}s')
