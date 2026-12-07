#!/usr/bin/env python3
"""Brain Warp Lab "pro" thumbnails for long videos (1280x720 JPEG, < 2 MB), in the style of the big quiz channels:
bright background with light rays, huge outlined text, big real puzzle cards, colour difficulty pills and one emotion emoji.
  python3 -I channel2/thumbs_pro.py            # renders every thumbnail in JOBS into channel2/thumbs_pro/
"""
import sys, os, math, random, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bwlkit import font, emoji, logo
from PIL import Image, ImageDraw, ImageFilter

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'thumbs_pro')
INK = (14, 8, 30)
WHITE, YEL, RED, GREEN, AMBER, CYAN = (255, 255, 255), (255, 222, 40), (255, 50, 80), (60, 210, 110), (255, 170, 30), (40, 220, 255)
BLACK = font('Inter Black', 10).path


def F(s): return font('Inter Black', s)


def rays_bg(c_in, c_out, center=(0.70, 0.45), n=18, ray_alpha=34, seed=1):
    """Radial gradient (bright centre -> dark edges) with soft light rays, like a game-show backdrop."""
    import numpy as np
    cx, cy = center[0] * W, center[1] * H; R = math.hypot(W, H) * 0.62
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip(np.hypot(xx - cx, yy - cy) / R, 0, 1) ** 1.15
    a, b = np.array(c_in, np.float32), np.array(c_out, np.float32)
    im = Image.fromarray((a * (1 - t[..., None]) + b * t[..., None]).astype(np.uint8), 'RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = a0 + math.pi / n * 0.55
        d.polygon([(cx, cy), (cx + 2000 * math.cos(a0), cy + 2000 * math.sin(a0)), (cx + 2000 * math.cos(a1), cy + 2000 * math.sin(a1))],
                  fill=(255, 255, 255, ray_alpha))
    ov = ov.filter(ImageFilter.GaussianBlur(3))
    out = im.convert('RGBA'); out.alpha_composite(ov); return out


def text(d, xy, s, size, fill, stroke=None, anchor='lm', sw=None):
    f = F(size); sw = sw if sw is not None else max(6, size // 11)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke or INK)


def fit_size(s, max_w, start):
    size = start
    while size > 20 and F(size).getlength(s) > max_w: size -= 4
    return size


def shadowed(base, layer, xy, blur=16, off=(10, 14), alpha=170):
    pad = blur * 3; m = layer.split()[3].point(lambda v: alpha if v > 10 else 0)
    big = Image.new('L', (layer.width + 2 * pad, layer.height + 2 * pad), 0); big.paste(m, (pad, pad))
    sh = Image.new('RGBA', big.size, (0, 0, 0, 0)); sh.putalpha(big.filter(ImageFilter.GaussianBlur(blur)))
    tmp = Image.new('RGBA', base.size, (0, 0, 0, 0)); tmp.paste(sh, (xy[0] + off[0] - pad, xy[1] + off[1] - pad))
    base.alpha_composite(tmp); base.alpha_composite(layer, xy)


def pill(d, cx, cy, s, fill, size=34, ink=WHITE, padx=26, h=62):
    w = F(size).getlength(s) + 2 * padx
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h // 2, fill=fill, outline=INK, width=5)
    d.text((cx, cy + 1), s, font=F(size), fill=ink, anchor='mm', stroke_width=3 if ink == WHITE else 0, stroke_fill=INK)
    return w


def pills_row(d, x, cy, items, size=32, gap=14):
    for s, col in items:
        ink = INK if col in (YEL, AMBER) else WHITE
        w = F(size).getlength(s) + 52
        pill(d, x + w / 2, cy, s, col, size, ink); x += w + gap


def starburst(size, fill, n=16, inner=0.80):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size / 2
    pts = []
    for i in range(2 * n):
        r = c * (1 if i % 2 == 0 else inner); a = math.pi * i / n
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=6)
    return im


def badge(lines, size=230, fill=RED, rot=-10):
    b = starburst(size, fill); d = ImageDraw.Draw(b)
    sizes = [int(size * 0.30), int(size * 0.15)] if len(lines) == 2 else [int(size * 0.22)]
    ys = [size * 0.43, size * 0.66] if len(lines) == 2 else [size * 0.5]
    for s, fs, y in zip(lines, sizes, ys):
        d.text((size / 2, y), s, font=F(fs), fill=WHITE, anchor='mm', stroke_width=max(3, fs // 10), stroke_fill=INK)
    return b.rotate(rot, expand=True, resample=Image.BICUBIC)


def emoji_grid_card(a, b, cols, rows, cell, odd, pad=26, radius=34, fill=(255, 255, 255)):
    w, h = cols * cell + 2 * pad, rows * cell + 2 * pad
    card = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=fill, outline=INK, width=7)
    s = int(cell * 0.86); ga, gb = emoji(a, s), emoji(b, s)
    for r in range(rows):
        for c in range(cols):
            g = gb if (r, c) == odd else ga
            card.alpha_composite(g, (int(pad + c * cell + (cell - s) / 2), int(pad + r * cell + (cell - s) / 2)))
    return card


def framed(im, size, border=10, radius=26, rot=0):
    im = im.resize(size, Image.LANCZOS).convert('RGBA')
    w, h = size[0] + 2 * border, size[1] + 2 * border
    card = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=WHITE)
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius - 8, fill=255)
    card.paste(im, (border, border), m)
    ImageDraw.Draw(card).rounded_rectangle([0, 0, w - 1, h - 1], radius, outline=INK, width=6)
    return card.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else card


def grab(video, t, box):
    tmp = tempfile.mktemp(suffix='.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', video, '-frames:v', '1', tmp], check=True)
    im = Image.open(tmp).convert('RGB').crop(box); os.remove(tmp); return im


def snow(img, n=90, seed=3):
    rnd = random.Random(seed); d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rnd.uniform(120, 230))))


def corner_logo(img):
    img.alpha_composite(logo(84), (W - 84 - 22, H - 84 - 20))


# ---------- template 1: find the odd one out ----------
def odd_thumb(out, a, b, top, mid, bot, levels, pills, bg=((70, 200, 255), (20, 30, 120)), xmas=False, face='😱', odd=(2, 3)):
    img = rays_bg(*bg, center=(0.30, 0.5))
    if xmas: snow(img)
    card = emoji_grid_card(a, b, 5, 5, 104, odd)
    shadowed(img, card.rotate(-3, expand=True, resample=Image.BICUBIC), (34, 60))
    mg = emoji('🔍', 150).rotate(18, expand=True, resample=Image.BICUBIC)
    shadowed(img, mg, (430, 450))
    d = ImageDraw.Draw(img)
    x = 660
    text(d, (x, 98), top, fit_size(top, 580, 92), WHITE)
    text(d, (x, 214), mid, fit_size(mid, 590, 128), YEL)
    text(d, (x, 340), bot, fit_size(bot, 590, 128), YEL)
    pills_row(d, x, 470, pills, 30)
    bd = badge([str(levels), 'LEVELS'], 236, RED, -12)
    shadowed(img, bd, (W - bd.width - 6, 470), blur=10)
    fe = emoji(face, 120); shadowed(img, fe, (x + 30, 548), blur=10)
    img.convert('RGB').save(out, quality=92); print('thumb', out)


# ---------- template 2: brain test compilations (real puzzle cards) ----------
CARD_BOX = (696, 254, 1224, 786)   # the puzzle card inside the 1920x1080 episode frame


def test_thumb(out, video, times, line1, line2, ribbon, pills, face='🧠', bg=((255, 70, 190), (40, 10, 90)), l1col=WHITE, l2col=YEL):
    img = rays_bg(*bg, center=(0.74, 0.46))
    spots = [((700, 34), -6), ((968, 70), 6), ((728, 352), 5), ((990, 384), -5)]
    for t, ((x, y), ang) in zip(times, spots):
        c = framed(grab(video, t, CARD_BOX), (262, 262), rot=ang)
        shadowed(img, c, (x, y), blur=12)
    d = ImageDraw.Draw(img)
    # red ribbon with the hook
    rw = F(40).getlength(ribbon) + 60
    d.rounded_rectangle([36, 40, 36 + rw, 112], 18, fill=RED, outline=INK, width=6)
    d.text((36 + rw / 2, 77), ribbon, font=F(40), fill=WHITE, anchor='mm', stroke_width=4, stroke_fill=INK)
    text(d, (36, 230), line1, fit_size(line1, 640, 150), l1col)
    text(d, (36, 380), line2, fit_size(line2, 640, 150), l2col)
    pills_row(d, 40, 506, pills, 30)
    fe = emoji(face, 170).rotate(-8, expand=True, resample=Image.BICUBIC); shadowed(img, fe, (470, 540), blur=12)
    d.line([(660, 640), (760, 560)], fill=YEL, width=0)
    img.convert('RGB').save(out, quality=92); print('thumb', out)


EP = lambda n: os.path.join(HERE, 'episodes', f'brainwarplab-ep{n:02d}.mp4')
T = [15, 170, 330, 580]   # unrevealed puzzle frames: odd one out, colour, letters, emoji math
DIFF = [('EASY', GREEN), ('MEDIUM', AMBER), ('HARD', RED)]
JOBS = {
    'ep01': lambda o: test_thumb(o, EP(1), T, 'BRAIN', 'TEST', 'CAN YOU PASS?', [('30 PUZZLES', CYAN), ('EASY → GENIUS', RED)], '🧠'),
    'ep02': lambda o: test_thumb(o, EP(2), T, 'ONLY 1%', 'SOLVE ALL', '30 PUZZLES', [('EYES', GREEN), ('LOGIC', AMBER), ('MATH', RED)], '😱',
                                 bg=((60, 210, 255), (10, 30, 110))),
    'ep03': lambda o: test_thumb(o, EP(3), T, 'EYE', 'TEST', 'HOW SHARP ARE YOU?', [('30 PUZZLES', CYAN), ('EASY → GENIUS', RED)], '👀',
                                 bg=((255, 190, 40), (150, 30, 20))),
    'ep04': lambda o: test_thumb(o, EP(4), T, 'IQ TEST', '30 PUZZLES', "WHAT'S YOUR SCORE?", [('EASY', GREEN), ('HARD', AMBER), ('GENIUS', RED)], '🤯',
                                 bg=((120, 255, 170), (10, 70, 60))),
    'ep05': lambda o: test_thumb(o, EP(5), T, 'GENIUS', 'ONLY', '31 PUZZLES · 6 ROUNDS', [('CAN YOU', CYAN), ('FINISH?', RED)], '🧠',
                                 bg=((180, 110, 255), (30, 10, 80))),
    'ep06': lambda o: test_thumb(o, EP(6), T, 'YOUR EYES', 'WILL FAIL', '31 PUZZLES', [('ODD ONE OUT', GREEN), ('ILLUSIONS', RED)], '👀',
                                 bg=((255, 120, 60), (90, 10, 60))),
    'odd50': lambda o: odd_thumb(o, '😂', '🤣', 'FIND THE', 'ODD ONE', 'OUT', 50, DIFF, face='😱'),
    'odd50b': lambda o: odd_thumb(o, '🍅', '🍎', 'ONLY 1% CAN', 'FIND THE', 'ODD ONE', 50, DIFF, face='👀',
                                  bg=((255, 200, 60), (170, 40, 20)), odd=(3, 1)),
    'xmas40': lambda o: odd_thumb(o, '🎄', '🌲', 'CHRISTMAS', 'ODD ONE', 'OUT', 40, DIFF, face='🎅',
                                  bg=((60, 200, 110), (120, 10, 30)), xmas=True, odd=(1, 3)),
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in (sys.argv[1:] or JOBS):
        JOBS[k](os.path.join(OUT, f'{k}.jpg'))
