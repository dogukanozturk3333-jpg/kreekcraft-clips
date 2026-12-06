#!/usr/bin/env python3
"""Brain Warp Lab — premium "Spot the 3 differences" Short. Takes one high-detail scene image (AI art), makes three
differences BY CODE (so the answer is known exactly): colour change, mirrored patch, cloned-away patch. Stacks original
(top) and changed (bottom), 9 s search with timer, then circles reveal every difference. ~14 s.
  python3 -I channel2/spotdiff_pro.py SCENE.png SEED OUT.mp4 [--preview]"""
import sys, os, math, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from bwlkit import font, ease_out_back, Audio, tone, tick, heartbeat, chime, pop

SCENE, SEED, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
W, H, FPS = 1080, 1920, 30
PW, PH = 1040, 700                      # each panel
TOPY, BOTY = 300, 300 + PH + 24
T_SEARCH, DUR, REVEAL, END = 1.2, 9.0, 2.4, 1.6
T = T_SEARCH + DUR + REVEAL + END
rnd = random.Random(SEED * 7 + 1)

src = Image.open(SCENE).convert('RGB')
r = max(PW / src.width, PH / src.height)
src = src.resize((int(src.width * r + 1), int(src.height * r + 1)), Image.LANCZOS)
ox, oy = (src.width - PW) // 2, (src.height - PH) // 2
A = src.crop((ox, oy, ox + PW, oy + PH))
arr = np.asarray(A).astype(np.float32)

def busy(x, y, s):  # local detail = std of luminance; we want differences on objects, not on flat wall
    p = arr[y:y + s, x:x + s].mean(axis=2); return p.std()

def pick_regions(n=3, s=96):
    out, tries = [], 0
    while len(out) < n and tries < 4000:
        tries += 1
        x, y = rnd.randint(40, PW - s - 40), rnd.randint(40, PH - s - 40)
        if busy(x, y, s) < 38: continue
        if any(abs(x - a) < s * 2 and abs(y - b) < s * 2 for a, b, _ in out): continue
        out.append((x, y, s))
    return out

HSV = np.asarray(A.convert('HSV')).astype(np.float32)
HH, SS, VV = HSV[..., 0], HSV[..., 1], HSV[..., 2]
REDMASK = (((HH < 10) | (HH > 245)) & (SS > 140) & (VV > 70)).astype(np.float32)      # clearly red pixels (gifts, bows, coats)
def colourful(x, y, s): return REDMASK[y:y + s, x:x + s].mean()

def pick_colour_region(taken, s=96):
    best = None
    for _ in range(3000):
        x, y = rnd.randint(40, PW - s - 40), rnd.randint(40, PH - s - 40)
        if any(abs(x - a) < s * 2 and abs(y - b) < s * 2 for a, b, _ in taken): continue
        sc = colourful(x, y, s)
        if best is None or sc > best[0]: best = (sc, x, y)
    return (best[1], best[2], s)

regions = pick_regions(2)
regions.append(pick_colour_region(regions))
B = A.copy()
mask_round = Image.new('L', (96, 96), 0); ImageDraw.Draw(mask_round).ellipse([6, 6, 90, 90], fill=255)
mask_round = mask_round.filter(ImageFilter.GaussianBlur(5))
kinds = ['mirror', 'clone'] if rnd.random() < 0.5 else ['clone', 'mirror']; kinds.append('colour')
for (x, y, s), kind in zip(regions, kinds):
    patch = B.crop((x, y, x + s, y + s))
    if kind == 'colour':
        hsv = np.asarray(patch.convert('HSV')).copy(); hsv[..., 0] = 85                    # red -> Christmas green
        shifted = Image.fromarray(hsv, 'HSV').convert('RGB')
        objm = REDMASK[y:y + s, x:x + s] * (np.asarray(mask_round).astype(np.float32) / 255)   # only the red object pixels
        B.paste(shifted, (x, y), Image.fromarray((objm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
        continue
    elif kind == 'mirror':
        patch = patch.transpose(Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_TOP_BOTTOM)
    else:                                                                               # replace by a calm nearby patch
        best = None
        for dx, dy in ((s + 20, 0), (-s - 20, 0), (0, s + 20), (0, -s - 20)):
            nx, ny = x + dx, y + dy
            if 0 <= nx <= PW - s and 0 <= ny <= PH - s:
                b = busy(nx, ny, s)
                if best is None or b < best[0]: best = (b, nx, ny)
        patch = A.crop((best[1], best[2], best[1] + s, best[2] + s))
    B.paste(patch, (x, y), mask_round)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
top, bot = np.array([16, 14, 52], np.float32), np.array([64, 18, 80], np.float32)
BG = Image.fromarray(np.clip(top + (bot - top) * (yy / H)[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
def panel(img):
    m = Image.new('L', (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, PW - 1, PH - 1], 28, fill=255)
    p = img.convert('RGBA'); p.putalpha(m); return p
PA, PB = panel(A), panel(B)
BASE = BG.copy(); BASE.alpha_composite(PA, (20, TOPY)); BASE.alpha_composite(PB, (20, BOTY))
def st(d, xy, s, f, c):
    d.text((xy[0] + 4, xy[1] + 4), s, font=f, fill=(0, 0, 0), anchor='mm'); d.text(xy, s, font=f, fill=c, anchor='mm')

def frame(t):
    im = BASE.copy(); d = ImageDraw.Draw(im)
    k = ease_out_back(t * 4) if t < 0.5 else 1.0
    st(d, (W // 2, 120), 'ONLY 1% FIND ALL 3', font('Inter Black', max(10, int(80 * k))), (255, 214, 60))
    st(d, (W // 2, 210), 'spot the differences', font('Inter Display SemiBold', 48), (230, 232, 245))
    if T_SEARCH <= t < T_SEARCH + DUR:
        u = (t - T_SEARCH) / DUR; left = max(1, math.ceil(T_SEARCH + DUR - t)); col = (255, 214, 60) if left > 3 else (255, 80, 90)
        cx, cy, r = W // 2, 1790, 70
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 15, 35))
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (1 - u), fill=col, width=12)
        d.text((cx, cy + 3), str(left), font=font('Inter Black', 66), fill=col, anchor='mm')
    t0 = T_SEARCH + DUR
    for i, (x, y, s) in enumerate(regions):
        a = (t - t0 - i * 0.6) * 4
        if a <= 0: continue
        rr = s * 0.75 * min(1, ease_out_back(min(a, 1.2)))
        for py in (TOPY, BOTY):
            cx, cy = 20 + x + s / 2, py + y + s / 2
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 60, 80), width=9)
    if t >= t0 + REVEAL:
        e = ease_out_back((t - t0 - REVEAL) * 4)
        st(d, (W // 2, 1790), 'HOW MANY DID YOU FIND?', font('Inter Black', max(10, int(60 * e))), (255, 255, 255))
    d.text((W - 40, TOPY + PH - 30), '@brainwarplab', font=font('Inter Black', 28), fill=(255, 255, 255), anchor='rm')
    return im

if '--preview' in sys.argv:
    for j, tt in enumerate((0.8, 5.0, T - 0.5)): frame(tt).convert('RGB').save(f'{OUT}.p{j}.jpg', quality=82)
    print('preview', regions, kinds); sys.exit()

au = Audio(T)
au.music_bed(T, intense_from=T_SEARCH + DUR - 3, bpm=112, prog=((57, 60, 64), (53, 57, 60), (55, 59, 62), (57, 60, 64)))
au.sfx_at(0.05, pop(0.3)); au.say(0.1, 'Only one percent find all three differences!', voice='am_michael', speed=1.1)
for s_ in range(1, int(DUR)): au.sfx_at(T_SEARCH + s_, heartbeat(0.45) if DUR - s_ <= 3 else tick())
for i in range(3): au.sfx_at(T_SEARCH + DUR + i * 0.6, chime(0.7))
au.say(T_SEARCH + DUR + REVEAL + 0.1, 'How many did you find?', voice='am_michael', speed=1.1)
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,lowpass=f=15000,alimiter=limit=0.55:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print('spotdiff_pro', OUT, regions, kinds)
