#!/usr/bin/env python3
"""Brain Warp Lab long-form (16:9): "20 Math Problems That Split the Internet — A or B?". Each problem shows two
answers (the right one and the trap), an 8-second timer, then the trap is crossed out, the solution is worked one
step at a time and the right answer lights up. Built to make people argue in the comments. Voice: ElevenLabs Ethan
(lines in channel2/mathviral_data.py). Writes OUT.mp4, OUT.chapters.txt, OUT.thumb.jpg.
  python3 -I channel2/mathviral_long.py OUT.mp4 [--preview]"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import bwlkit
from bwlkit import font, logo, ease_out_back, Audio, tone, tick, heartbeat, whoosh, pop, chime, SR
from mathtest_data import num_txt, tokenize
from mathkit_long import BG, shadow, pill, draw_expr, fit, card, timer, INK, W, H
import mathviral_data as MV

OUT = sys.argv[1]; PREVIEW = '--preview' in sys.argv
FPS, TIMER = 30, 8.0
N = len(MV.QUESTIONS)
A_COL, B_COL, RIGHT, WRONG = (70, 150, 255), (235, 80, 200), (40, 185, 100), (230, 60, 80)

def vlen(txt):
    s = bwlkit.el_line(txt, 'am_michael')
    if s is None: raise SystemExit(f'voice line missing: {txt!r}')
    return len(s) / SR

def heat(n):  # green -> amber -> red along the 20 problems
    u = (n - 1) / (N - 1)
    a, b = ((88, 220, 130), (255, 190, 50)) if u < 0.5 else ((255, 190, 50), (255, 70, 80))
    v = u * 2 if u < 0.5 else (u - 0.5) * 2
    return tuple(int(a[i] + (b[i] - a[i]) * v) for i in range(3))

# ---------------------------------------------------------------- timeline
plan, t = [], 0.0
def add(kind, dur, **kw):
    global t; plan.append(dict(kind=kind, a=t, b=t + dur, **kw)); t += dur
add('title', 0.5 + vlen(MV.INTRO[0]) + 0.6)
add('howto', 0.3 + vlen(MV.INTRO[1]) + 0.8)
chapters = [(0.0, 'Intro')]
for q in MV.QUESTIONS:
    n = q['n']
    if n == 11: add('half', 0.3 + vlen(MV.HALF) + 0.8); chapters.append((t, 'Problems 11-20: the hard ones'))
    if n == 1: chapters.append((t, 'Problems 1-10'))
    if n == 20: chapters.append((t, 'The most famous one: 6 ÷ 2(1 + 2)'))
    steps = q['steps']; step = min(1.35, 6.0 / len(steps))
    dq, dt, da = vlen(MV.qline(n)), vlen(MV.trapline(q['trap'])), vlen(MV.aline(q['ans']))
    ts = 0.25 + dq + 0.2; te = ts + TIMER; r = te + 0.35
    st0 = r + 0.3; last = st0 + (len(steps) - 1) * step + 0.55
    at = max(last + 0.35, r + dt + 0.3)
    end = at + da + (1.3 if n != N else 0.5)
    qq = dict(q, step=step, ts=ts, te=te, r=r, st0=st0, at=at)
    if n == N: qq['deb'] = end; end += vlen(MV.DEBATE) + 1.6
    add('q', end, **qq)
chapters.append((t, 'Your score'))
add('outro', 0.4 + vlen(MV.OUTRO) + 4.0)
T = t
print(f'total {T:.1f}s ({T / 60:.1f} min)')

# ---------------------------------------------------------------- drawing
def chrome(im, n=None):
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(64), (40, 26)); d.text((118, 58), 'BRAIN WARP LAB', font=font('Inter Black', 30), fill=(235, 230, 255), anchor='lm')
    if n is not None:
        pill(d, 'MATH FIGHT · A OR B?', W // 2, 58, heat(n), size=30)
        d.text((W - 48, 58), f'PROBLEM {n} / {N}', font=font('Inter Black', 32), fill=(255, 255, 255), anchor='rm')
    x0, x1, y = 160, W - 160, 1050; sw = (x1 - x0) / N
    for k in range(1, N + 1):
        cur = n == k; c = heat(k) if (n is not None and k <= n) else (70, 60, 110)
        d.rounded_rectangle([x0 + (k - 1) * sw + 4, y - (9 if cur else 5), x0 + k * sw - 4, y + (9 if cur else 5)], 5, fill=c)
    return d

def button(im, cx, cy, letter, val, col, state, e=1.0, shake=0.0):
    """state: 'idle' | 'right' | 'wrong'"""
    if e <= 0.02: return
    d = ImageDraw.Draw(im); w, h = 250 * e, 62 * e; cx += shake
    fill = {'idle': (255, 255, 255), 'right': (215, 247, 225), 'wrong': (255, 222, 226)}[state]
    edge = {'idle': col, 'right': RIGHT, 'wrong': WRONG}[state]
    d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], int(h), fill=fill, outline=edge, width=max(1, int(8 * e)))
    d.ellipse([cx - w + 14 * e, cy - h + 12 * e, cx - w + 14 * e + 2 * (h - 12 * e), cy + h - 12 * e], fill=edge)
    d.text((cx - w + 14 * e + (h - 12 * e), cy + 2), letter, font=font('Inter Black', max(8, int(52 * e))), fill=(255, 255, 255), anchor='mm')
    d.text((cx + 34 * e, cy + 3), num_txt(val), font=font('Inter Black', max(8, int(72 * e))), fill=INK if state == 'idle' else edge, anchor='mm')
    if state == 'wrong':
        d.line([cx - w + 40, cy + 4, cx + w - 30, cy - 4], fill=WRONG + (255,), width=10)
    if state in ('right', 'wrong'):
        mk = '✓' if state == 'right' else '✗'
        d.ellipse([cx + w - 40, cy - h - 30, cx + w + 30, cy - h + 40], fill=edge)
        d.text((cx + w - 5, cy - h + 5), mk, font=font('DejaVu Sans:bold', 46), fill=(255, 255, 255), anchor='mm')

BOX = (150, 130, 1770, 830)
def q_frame(q, tt):
    im = BG.copy(); chrome(im, q['n'])
    k = ease_out_back(tt * 3.2); bx = BOX
    if k < 1:
        cy = (BOX[1] + BOX[3]) / 2; hh = (BOX[3] - BOX[1]) / 2 * k; bx = (BOX[0], cy - hh, BOX[2], cy + hh)
    card(im, bx); d = ImageDraw.Draw(im)
    if k < 0.6: return im
    steps = q['steps']; toks0 = steps[0][0]
    revealed = tt >= q['r']
    # buttons
    for j, (letter, cx, col) in enumerate((('A', 590, A_COL), ('B', 1330, B_COL))):
        val = q['opts'][j]; e = ease_out_back((tt - 0.5 - j * 0.15) * 4)
        state, shake = 'idle', 0.0
        if revealed and val == q['trap']:
            state = 'wrong'; u = tt - q['r']; shake = 14 * math.sin(u * 40) * max(0, 1 - u * 2.5)
        if tt >= q['at'] and val == q['ans']: state = 'right'
        button(im, cx, 940, letter, val, col, state, e, shake)
    d = ImageDraw.Draw(im)
    if not revealed:
        size = fit(toks0, 150, 1440)
        draw_expr(d, toks0, 960, 430, size)
        d.text((960, 640), '= ?', font=font('Inter Black', 120), fill=(225, 45, 80), anchor='mm')
        if q['ts'] <= tt < q['te']: timer(d, (tt - q['ts']) / TIMER, max(1, math.ceil(q['te'] - tt)), cy=940)
        elif tt < q['ts']: timer(d, 0, int(TIMER), cy=940)
        else: pill(d, "TIME'S UP", 960, 940, (255, 80, 90), size=30)
        return im
    rows = [toks0] + [s[2] for s in steps]
    nrow = len(rows); top, bottom = 200, 680
    gapy = min(140, (bottom - top) / max(1, nrow - 1))
    size = min(fit(toks0, 120, 1400), int(gapy * 0.74))
    y0 = (top + bottom) / 2 - (nrow - 1) * gapy / 2; STEP = q['step']
    for j, toks in enumerate(rows):
        y = y0 + j * gapy
        show_t = q['r'] if j == 0 else q['st0'] + (j - 1) * STEP + 0.55
        if tt < show_t: break
        u = min(1, (tt - show_t) / 0.25)
        nxt = j < nrow - 1 and tt >= q['st0'] + j * STEP + 0.55
        hl = steps[j][1] if (j < nrow - 1 and tt >= q['st0'] + j * STEP and not nxt) else None
        col = (150, 140, 175) if nxt else INK
        new_idx = steps[j - 1][1][0] if j > 0 and not nxt else None
        if j == nrow - 1 and tt >= q['at']:
            e = ease_out_back((tt - q['at']) * 4); sz = int(size * (1 + 0.25 * e))
            f = font('Inter Black', sz); s = '= ' + num_txt(q['ans']); w = f.getlength(s)
            d.rounded_rectangle([960 - w / 2 - 40, y - sz * 0.7, 960 + w / 2 + 40, y + sz * 0.7], int(sz * 0.4), fill=(215, 247, 225))
            d.text((960, y), s, font=f, fill=RIGHT, anchor='mm')
        else:
            draw_expr(d, toks, 960, y, size, col=col, hl=hl, prefix='= ' if j else '', new_idx=new_idx, alpha=int(255 * u))
    e = ease_out_back((tt - q['r'] - 0.2) * 4)
    if e > 0.05: pill(d, q['why'], 960, 778, (255, 214, 60), size=max(8, int(32 * e)))
    if 'deb' in q and tt >= q['deb']:
        e = ease_out_back((tt - q['deb']) * 4)
        pill(d, 'SOME CALCULATORS SAY 1 · WHICH DID YOU GET?', 960, 1010 - 0, (255, 255, 255), size=max(8, int(28 * e)))
    return im

def intro_frame(p, tt):
    im = BG.copy(); d = chrome(im)
    if p['kind'] == 'title':
        k = ease_out_back(tt * 2.5)
        shadow(d, (960, 280), '20 MATH PROBLEMS', font('Inter Black', max(8, int(120 * k))), (255, 255, 255), 7)
        shadow(d, (960, 420), 'THAT SPLIT THE INTERNET', font('Inter Black', max(8, int(104 * k))), (255, 214, 60), 7)
        e = ease_out_back((tt - 1.2) * 3)
        if e > 0.05:
            button(im, 640, 680, 'A', 1, A_COL, 'idle', e); button(im, 1280, 680, 'B', 9, B_COL, 'idle', e)
            d = ImageDraw.Draw(im); d.text((960, 680), 'or', font=font('Inter Black', 60), fill=(255, 255, 255), anchor='mm')
    else:
        shadow(d, (960, 250), 'HOW TO PLAY', font('Inter Black', 96), (255, 255, 255), 6)
        for j, (txt, col) in enumerate((('PICK A OR B', A_COL), ('BEFORE THE TIMER ENDS', (255, 214, 60)), ('KEEP SCORE', B_COL))):
            e = ease_out_back((tt - 0.4 - j * 0.7) * 3)
            if e > 0.05: pill(d, txt, 960, 430 + j * 160, col, size=max(8, int(64 * e)), ink=(20, 12, 40))
    return im

def half_frame(p, tt):
    im = BG.copy(); d = chrome(im)
    k = ease_out_back(tt * 2.6)
    shadow(d, (960, 420), 'HALFWAY!', font('Inter Black', max(8, int(170 * k))), (255, 214, 60), 8)
    shadow(d, (960, 600), 'The next 10 are much harder', font('Inter Black', max(8, int(64 * k))), (255, 255, 255), 5)
    return im

RANKS = [('18 – 20', 'GENIUS', (220, 150, 0)), ('13 – 17', 'GREAT', (40, 185, 100)), ('7 – 12', 'GOOD', (70, 150, 255)), ('0 – 6', 'FELL FOR THE TRAPS', (235, 80, 200))]
def outro_frame(p, tt):
    im = BG.copy(); d = chrome(im)
    shadow(d, (960, 170), "WHAT'S YOUR SCORE?", font('Inter Black', 96), (255, 255, 255), 6)
    for j, (rng, name, col) in enumerate(RANKS):
        e = ease_out_back((tt - 0.5 - j * 0.35) * 3)
        if e <= 0.05: continue
        y = 330 + j * 125
        d.rounded_rectangle([470, y - 52, 1450, y + 52], 28, fill=(255, 255, 255, 235))
        d.text((530, y + 2), rng, font=font('Inter Black', 50), fill=INK, anchor='lm')
        d.text((1410, y + 2), name, font=font('Inter Black', 50), fill=col, anchor='rm')
    e = ease_out_back((tt - 2.4) * 3)
    if e > 0.05:
        pill(d, 'COMMENT YOUR SCORE', 700, 900, (255, 214, 60), size=max(8, int(44 * e)))
        pill(d, 'SUBSCRIBE', 1260, 900, (255, 70, 80), size=max(8, int(44 * e)), ink=(255, 255, 255))
    return im

def frame(t):
    p = next((x for x in plan if x['a'] <= t < x['b']), plan[-1]); tt = t - p['a']
    if p['kind'] in ('title', 'howto'): return intro_frame(p, tt)
    if p['kind'] == 'half': return half_frame(p, tt)
    if p['kind'] == 'outro': return outro_frame(p, tt)
    return q_frame(p, tt)

with open(OUT + '.chapters.txt', 'w') as f:
    for ts, name in chapters: f.write(f'{int(ts // 60)}:{int(ts % 60):02d} {name}\n')

th = BG.copy(); d = ImageDraw.Draw(th)
shadow(d, (960, 140), 'WHICH IS RIGHT?', font('Inter Black', 140), (255, 214, 60), 9)
d.rounded_rectangle([170, 270, 1750, 640], 50, fill=(250, 248, 255, 255))
draw_expr(d, tokenize('6 ÷ 2(1 + 2)'), 820, 455, 180)
d.text((1560, 455), '= ?', font=font('Inter Black', 180), fill=(225, 45, 80), anchor='mm')
button(th, 560, 850, 'A', 1, A_COL, 'idle', 1.45); button(th, 1360, 850, 'B', 9, B_COL, 'idle', 1.45)
th.convert('RGB').resize((1280, 720), Image.LANCZOS).save(OUT + '.thumb.jpg', quality=92)

if PREVIEW:
    probes = [2.0, plan[1]['a'] + 3]
    for qn in (1, 9, 13, 17, 20):
        q = next(x for x in plan if x.get('n') == qn)
        probes += [q['a'] + 3.5, q['a'] + q['st0'] + q['step'] * 1.3, q['a'] + q['at'] + 0.6]
    probes += [plan[-1]['a'] + 4]
    for j, pt in enumerate(probes): frame(pt).convert('RGB').resize((960, 540)).save(f'{OUT}.p{j:02d}.jpg', quality=82)
    print('preview', len(probes)); sys.exit()

au = Audio(T)
au.music_bed(T - 1.0, bpm=100, prog=((57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)))
au.music *= 0.45
for p in plan:
    a = p['a']
    if p['kind'] == 'title': au.sfx_at(a + 0.05, whoosh(0.5, 0.3)); au.say(a + 0.5, MV.INTRO[0])
    elif p['kind'] == 'howto': au.sfx_at(a, pop(0.3)); au.say(a + 0.3, MV.INTRO[1])
    elif p['kind'] == 'half': au.sfx_at(a, chime(0.8)); au.say(a + 0.3, MV.HALF)
    elif p['kind'] == 'outro': au.sfx_at(a, chime(0.9)); au.say(a + 0.4, MV.OUTRO)
    else:
        au.sfx_at(a, whoosh(0.4, 0.25)); au.say(a + 0.25, MV.qline(p['n']))
        for s_ in range(1, int(TIMER)): au.sfx_at(a + p['ts'] + s_, heartbeat(0.4) if TIMER - s_ <= 2 else tick())
        au.sfx_at(a + p['te'], tone(660, 0.35, 5, 0.18))
        au.sfx_at(a + p['r'], tone(180, 0.25, 9, 0.25)); au.say(a + p['r'] + 0.05, MV.trapline(p['trap']))
        for j in range(len(p['steps'])): au.sfx_at(a + p['st0'] + j * p['step'] + 0.55, pop(0.16))
        au.sfx_at(a + p['at'], chime(0.9)); au.say(a + p['at'] + 0.1, MV.aline(p['ans']))
        if 'deb' in p: au.say(a + p['deb'], MV.DEBATE)
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                        '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,alimiter=limit=0.6:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-tune', 'animation', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for k in range(int(T * FPS)):
    enc.stdin.write(frame(k / FPS).convert('RGB').tobytes())
    if k % 1800 == 0: print(f'  {k / FPS / 60:.1f} min', flush=True)
enc.stdin.close(); enc.wait(); os.remove(wav)
print('mathviral_long', OUT, f'{T:.1f}s')
