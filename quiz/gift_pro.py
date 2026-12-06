#!/usr/bin/env python3
"""Box Pop Quiz — premium "Choose your gift" Short with AI-rendered 3D assets (quiz/assets/): a festive stage background,
four 3D gift boxes and twelve 3D prizes (sliced from sprite sheets by their transparent gaps). Shorter than gift.py
(13 s): 4 s to pick, boxes burst open one by one, rarity tag + name, ends on "What did you get?". @boxpopquiz watermark.
  python3 -I quiz/gift_pro.py SEED OUT.mp4 [--preview]"""
import sys, os, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'channel2')); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bwlkit import font, ease_out_back, ease_in_out, Audio, tone, chime, tick, heartbeat, whoosh, pop
from boxpopmark import stamp

SEED, OUT = int(sys.argv[1]), sys.argv[2]
W, H, FPS = 1080, 1920, 30
rnd = random.Random(SEED * 131 + 17)
AS = os.path.join(HERE, 'assets')

def segments(alpha, axis, min_gap=6, min_len=30):
    prof = (alpha > 40).sum(axis=axis) > 0
    segs, start, gap = [], None, 0
    for i, v in enumerate(prof):
        if v:
            if start is None: start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                if i - gap - start + 1 >= min_len: segs.append((start, i - gap + 1))
                start, gap = None, 0
    if start is not None and len(prof) - start >= min_len: segs.append((start, len(prof)))
    return segs

def crop_alpha(im):
    a = np.asarray(im)[..., 3]; ys, xs = np.where(a > 40)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

def slice_row(im, n):
    a = np.asarray(im)[..., 3]
    cols = sorted(segments(a, 0), key=lambda s: s[1] - s[0], reverse=True)[:n]
    return [crop_alpha(im.crop((c0, 0, c1, im.height))) for c0, c1 in sorted(cols)]

def slice_grid(im, rows, cols):
    a = np.asarray(im)[..., 3]
    rs = sorted(sorted(segments(a, 1), key=lambda s: s[1] - s[0], reverse=True)[:rows])
    return [slice_row(im.crop((0, r0, im.width, r1)), cols) for r0, r1 in rs]

def quarter_boxes(im):   # boxes sit in four equal columns; their soft glow is trimmed by a high alpha threshold
    out = []
    for q in range(4):
        part = im.crop((q * im.width // 4, 0, (q + 1) * im.width // 4, im.height)); a = np.asarray(part)[..., 3]
        ys, xs = np.where(a > 200); part = part.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        pa = np.asarray(part).copy(); pa[..., 3] = np.where(pa[..., 3] > 200, 255, pa[..., 3] // 3); out.append(Image.fromarray(pa))
    return out
BOXES = quarter_boxes(Image.open(os.path.join(AS, 'boxes.png')).convert('RGBA'))
def grid_cells(im, rows, cols):   # the prize sheet is a clean 3x4 grid; crop each cell to its opaque bbox
    out = []
    for r in range(rows):
        row = []
        for c in range(cols):
            cell = im.crop((c * im.width // cols, r * im.height // rows, (c + 1) * im.width // cols, (r + 1) * im.height // rows))
            a = np.asarray(cell)[..., 3]; ys, xs = np.where(a > 60); row.append(cell.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)))
        out.append(row)
    return out
GRID = grid_cells(Image.open(os.path.join(AS, 'items.png')).convert('RGBA'), 3, 4)
NAMES = [[('LEGENDARY', 'A GOLDEN CROWN'), ('LEGENDARY', 'A GIANT DIAMOND'), ('LEGENDARY', 'A BAG OF GOLD'), ('LEGENDARY', 'A UNICORN')],
         [('RARE', 'A GAME CONSOLE'), ('RARE', 'A NEW PHONE'), ('RARE', 'A PUPPY'), ('RARE', 'HEADPHONES')],
         [('COMMON', 'A TEDDY BEAR'), ('COMMON', 'CHOCOLATE'), ('OOPS!', 'A LUMP OF COAL'), ('OOPS!', 'AN OLD SOCK')]]
TCOL = {'LEGENDARY': (255, 196, 40), 'RARE': (170, 110, 255), 'COMMON': (70, 170, 255), 'OOPS!': (150, 150, 160)}
pool = {t: [] for t in TCOL}
for r, row in enumerate(GRID):
    for c, img in enumerate(row): pool[NAMES[r][c][0]].append((img, NAMES[r][c][1]))
prizes = [(t,) + rnd.choice(pool[t]) for t in ('LEGENDARY', 'RARE', 'COMMON', 'OOPS!')]
rnd.shuffle(prizes)
order = list(range(4)); rnd.shuffle(order)          # which wrapped box sits where
POS = [(300, 860), (780, 860), (300, 1340), (780, 1340)]
BOXW = 330

def fit(img, w):
    r = w / max(img.width, img.height); return img.resize((max(2, int(img.width * r)), max(2, int(img.height * r))), Image.LANCZOS)
BOXS = [fit(BOXES[i], BOXW) for i in order]
PRIZE = [(t, fit(img, 250), name) for t, img, name in prizes]

bg = Image.open(os.path.join(AS, 'bg.jpg')).convert('RGB')
r = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * r + 1), int(bg.height * r + 1)), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
BG = Image.blend(bg, Image.new('RGB', (W, H), (10, 8, 20)), 0.25).convert('RGBA')
FLAKES = [(random.Random(300 + k).random(), random.Random(700 + k).random(), 1 + k % 2, 2 + k % 3) for k in range(45)]

T0, PICK, OPEN_EACH, END = 1.5, 4.0, 1.8, 2.2
t_pick = T0; t_open = [T0 + PICK + i * OPEN_EACH for i in range(4)]; t_end = t_open[-1] + OPEN_EACH; T = t_end + END

def st(d, xy, s, f, c):
    d.text((xy[0] + 4, xy[1] + 4), s, font=f, fill=(0, 0, 0), anchor='mm'); d.text(xy, s, font=f, fill=c, anchor='mm')

def badge(d, cx, cy, n, k=1.0):
    rr = 44 * k; d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 255, 255), outline=(20, 20, 30), width=5)
    d.text((cx, cy + 2), str(n), font=font('Inter Black', max(10, int(56 * k))), fill=(20, 20, 30), anchor='mm')

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    for x0, y0, laps, rr in FLAKES:
        y = (y0 * H + t / T * laps * H) % H; x = x0 * W + 12 * math.sin(t * 1.1 + x0 * 30)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(245, 248, 255))
    k = ease_out_back(t * 3.5) if t < 0.6 else 1.0
    st(d, (W // 2, 230), 'CHOOSE YOUR GIFT', font('Inter Black', max(10, int(96 * k))), (255, 255, 255))
    st(d, (W // 2, 335), '1, 2, 3 or 4?', font('Inter Black', max(10, int(60 * k))), (255, 214, 60))
    for i, (bx, by) in enumerate(POS):
        tier, pimg, name = PRIZE[i]; u = t - t_open[i]
        if u < 0.35:
            a = ease_out_back((t - 0.1 - i * 0.1) * 3.5)
            if a <= 0.02: continue
            b = BOXS[i]
            if u >= 0:                                           # burst: grow + fade
                g = 1 + 0.5 * ease_in_out(u / 0.35); al = 1 - u / 0.35
                b = b.resize((int(b.width * g), int(b.height * g))); bb = b.copy(); bb.putalpha(Image.fromarray((np.asarray(b)[..., 3] * al).astype(np.uint8))); b = bb
            elif t_open[i] - t < 0.45: b = b.rotate(7 * math.sin(t * 55), resample=Image.BICUBIC, expand=True)
            elif t_pick <= t < t_pick + PICK: b = b.rotate(1.5 * math.sin(t * 5 + i), resample=Image.BICUBIC, expand=True)
            if a != 1: b = b.resize((max(2, int(b.width * a)), max(2, int(b.height * a))))
            im.alpha_composite(b, (int(bx - b.width / 2), int(by - b.height / 2))); d = ImageDraw.Draw(im)
            if u < 0: badge(d, bx, by + BOXW // 2 - 10, i + 1, min(1, a))
        if u > 0.15:
            col = TCOL[tier]; k2 = ease_out_back((u - 0.15) * 3.5)
            if k2 > 0.02:
                gl = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([60, 60, 360, 360], fill=col + (120,))
                im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)), (bx - 210, by - 240))
                p = pimg.resize((max(2, int(pimg.width * k2)), max(2, int(pimg.height * k2))))
                im.alpha_composite(p, (int(bx - p.width / 2), int(by - 40 - p.height / 2))); d = ImageDraw.Draw(im)
                f = font('Inter Black', 30); tw = d.textlength(tier, font=f)
                d.rounded_rectangle([bx - tw / 2 - 20, by + 105, bx + tw / 2 + 20, by + 150], 22, fill=col)
                d.text((bx, by + 128), tier, font=f, fill=(20, 20, 30), anchor='mm')
                st(d, (bx, by + 185), name, font('Inter Black', 30 if len(name) < 15 else 26), (255, 255, 255))
                badge(d, bx - 140, by - 190, i + 1, 0.6)
    if t_pick <= t < t_pick + PICK:
        left = max(1, math.ceil(t_pick + PICK - t)); col = (255, 214, 60) if left > 2 else (255, 80, 90)
        st(d, (W // 2, 1660), f'PICK ONE · {left}', font('Inter Black', 70), col)
        st(d, (W // 2, 1745), 'remember your number!', font('Inter Display SemiBold', 42), (235, 235, 245))
    if t >= t_end:
        e = ease_out_back((t - t_end) * 3)
        st(d, (W // 2, 1680), 'WHAT DID YOU GET?', font('Inter Black', max(10, int(76 * e))), (255, 214, 60))
        st(d, (W // 2, 1765), 'comment your gift + tag a friend', font('Inter Display SemiBold', 42), (235, 235, 245))
    return stamp(im)

if '--preview' in sys.argv:
    for j, tt in enumerate((1.5, t_open[1] + 0.5, T - 0.4)): frame(tt).convert('RGB').save(f'{OUT}.p{j}.jpg', quality=85)
    print('preview', round(T, 1), [(p[0], p[2]) for p in PRIZE]); sys.exit()

au = Audio(T)
au.music_bed(T, intense_from=t_pick + PICK - 2, bpm=122, prog=((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)))
bell = lambda g=0.5: tone(1568, 1.2, 4, 0.16 * g) + tone(2093, 1.2, 5, 0.10 * g) + tone(3136, 1.2, 7, 0.05 * g)
au.sfx_at(0.05, bell(1.0)); au.say(0.1, 'Ho ho ho! Choose your gift! One, two, three, or four?', voice='am_santa', speed=1.12)
for i in range(4): au.sfx_at(0.1 + i * 0.1, pop(0.18))
for s_ in range(1, int(PICK)): au.sfx_at(t_pick + s_, heartbeat(0.45) if PICK - s_ <= 2 else tick())
for i, (tier, _, name) in enumerate(PRIZE):
    au.sfx_at(t_open[i], whoosh(0.35, 0.22)); au.sfx_at(t_open[i] + 0.15, chime(0.9) if tier != 'OOPS!' else tone(220, 0.5, 6, 0.25))
    if tier == 'LEGENDARY': au.sfx_at(t_open[i] + 0.2, bell(0.7))
    au.say(t_open[i] + 0.25, f"{name.capitalize()}{'!' if tier != 'OOPS!' else '... oops!'}", voice='am_santa', speed=1.2)
au.say(t_end + 0.1, 'What did you get? Tell me in the comments!', voice='am_santa', speed=1.12)
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,lowpass=f=15000,alimiter=limit=0.55:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print('gift_pro', OUT, round(T, 1), [(i + 1, p[0], p[2]) for i, p in enumerate(PRIZE)])
