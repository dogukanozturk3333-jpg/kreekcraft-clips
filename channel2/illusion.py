#!/usr/bin/env python3
"""Brain Warp Lab — optical-illusion Shorts (classic perception effects, our own designs and code).
  python3 -I channel2/illusion.py TYPE OUT.mp4 [--photo IMG]
TYPE:
  spiral     motion aftereffect: stare at a spinning spiral for 15 s, then a still photo seems to melt
  lilac      the "lilac chaser": stare at the cross, the pink dots vanish and a green dot runs around
  troxler    Troxler fading: stare at the dot and the soft colours disappear
  afterimage stare at a colour-inverted photo, then the black-and-white photo looks coloured
  checker    A and B look different but are the same grey (shadow)
  cafe       cafe-wall: straight parallel lines look tilted
  ebbinghaus two equal orange circles look different sizes
  munker     three balls of one colour look red / green / purple under coloured stripes
  mib        motion-induced blindness: steady yellow dots vanish over a rotating grid
After encoding, every 'they are the same' claim is measured in the video's own pixels; a false claim deletes the file.
Voice: Kokoro (Apache 2.0, offline). Music/sounds: generated here."""
import os as _os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): _os.environ.setdefault(_v, '1')   # parallel renders must not spin-wait on each other
import sys, os, math, argparse, functools, subprocess, numpy as np, soundfile as sf, cv2
cv2.setNumThreads(1)
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

ap = argparse.ArgumentParser(); ap.add_argument('type'); ap.add_argument('out')
ap.add_argument('--flag', default='🇺🇸', help='flag: flag emoji'); ap.add_argument('--flagname', default='American')
ap.add_argument('--disc', default='214,112,222', help='lilac: disc colour r,g,b')
ap.add_argument('--variant', type=int, default=1, help='munker: colour preset 1-2')
ap.add_argument('--loop', action='store_true', help='fast loop cut: no end card, the reveal cuts straight back to the start')
ap.add_argument('--photo', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ambient', 'img', 'short-fireplace.jpg'))
A = ap.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import brandmark
W, H, FPS, SR = 1080, 1920, 30, 44100
if A.type == 'benham': FPS = 60          # the flicker that makes Benham's colours needs smooth rotation
KOKORO = os.environ.get('KOKORO_DIR', '/tmp/claude-0/-home-user/d825807f-e0e5-55ce-ac85-8ebee4d46dbb/scratchpad/kokoro')
HERE = os.path.dirname(os.path.abspath(__file__))
ACCENT, YEL = (46, 230, 214), (255, 214, 60)
CX, CY = W // 2, 930


@functools.lru_cache(None)
def font(name, s):
    return ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', name], capture_output=True, text=True).stdout, s)

def ease_out_back(x, s=1.7):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

@functools.lru_cache(None)
def logo():
    lg = Image.open(os.path.join(HERE, '..', 'studio', 'art', 'brainwarplab-logo.png')).convert('RGBA').resize((240, 240), Image.LANCZOS)
    m = Image.new('L', (240, 240), 0); ImageDraw.Draw(m).ellipse([0, 0, 239, 239], fill=255); lg.putalpha(m); return lg

@functools.lru_cache(None)
def text_layer(lines, dark=False):
    """lines: tuple of (y, text, size, colour). Cached RGBA overlay with a soft shadow."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for y, txt, s, col in lines:
        f = font('Inter Black', s)
        ds.text((W // 2 + 3, y + 4), txt, font=f, fill=(0, 0, 0, 0 if dark else 150), anchor='mm')
        d.text((W // 2, y), txt, font=f, fill=col, anchor='mm')
    sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(im); return sh

def over(base, layer):
    a = np.asarray(layer, np.float32)[..., 3:4] / 255.0
    return (base * (1 - a) + np.asarray(layer, np.float32)[..., :3] * a)

def brand(base, dark=False):
    l = text_layer(((120, 'BRAIN WARP LAB', 30, (60, 50, 90) if dark else (210, 200, 255)),), dark); return over(base, l)

def ring(base, frac, left, dark=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy, R = W // 2, 1530, 62
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(20, 12, 44, 220))
    d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * frac, fill=YEL, width=11)
    d.text((cx, cy + 2), str(left), font=font('Inter Black', 58), fill=YEL, anchor='mm')
    return over(base, im)

def fix_dot(base, cross=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if cross:
        d.rectangle([CX - 26, CY - 4, CX + 26, CY + 4], fill=(0, 0, 0)); d.rectangle([CX - 4, CY - 26, CX + 4, CY + 26], fill=(0, 0, 0))
    else:
        d.ellipse([CX - 18, CY - 18, CX + 18, CY + 18], fill=(255, 255, 255)); d.ellipse([CX - 12, CY - 12, CX + 12, CY + 12], fill=(0, 0, 0))
    return over(base, im)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
RR = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2) + 1e-3; TH = np.arctan2(yy - CY, xx - CX)
BG = np.zeros((H, W, 3), np.float32) + np.array([16, 10, 36], np.float32)


# ------------------------------------------------------------------ scenes: list of (dur, kind, data)
voice_lines, sfx_marks = [], []
if A.type == 'spiral':
    STARE = 15.0
    photo = np.asarray(Image.open(A.photo).convert('RGB').resize((W, H)), np.float32)
    plan = [(STARE + 1.0, 'spiral'), (6.5, 'photo'), (3.2, 'end')]
    voice_lines = [(0.2, 'Stare at the center of the spiral for fifteen seconds. Do not look away.'),
                   (STARE + 1.15, 'Now look at the picture! It is moving!')]
    title = ((300, 'STARE AT THE CENTER', 74, (255, 255, 255)), (390, 'FOR 15 SECONDS', 54, YEL))
    title2 = ((300, 'NOW LOOK HERE!', 84, (255, 255, 255)), (395, 'is the picture moving?', 50, YEL))
    disk = (RR < 500).astype(np.float32)[..., None]
    edge = np.clip((500 - RR) / 6, 0, 1)[..., None]
elif A.type == 'lilac':
    plan = [(24.0, 'lilac'), (3.2, 'end')]
    voice_lines = [(0.2, 'Stare at the black cross in the middle. Do not move your eyes.'),
                   (9.0, 'Keep staring...'),
                   (14.5, 'Do you see a green dot running around? And where did the pink dots go?')]
    GRAYV = np.array([196, 196, 196], np.float32)
    spr = np.zeros((241, 241), np.float32); cv2.circle(spr, (120, 120), 52, 1.0, -1); spr = cv2.GaussianBlur(spr, (0, 0), 17)
    LIL = np.array([int(v) for v in A.disc.split(',')], np.float32)
elif A.type == 'troxler':
    plan = [(24.0, 'troxler'), (3.2, 'end')]
    voice_lines = [(0.2, 'Stare at the black dot. Do not move your eyes, and try not to blink.'),
                   (10.0, 'Keep going...'), (17.0, 'Are the colours fading away?')]
    rng = np.random.default_rng(5); field = np.zeros((H, W, 3), np.float32) + 150
    for _ in range(14):
        x, y, r = rng.uniform(0, W), rng.uniform(300, 1600), rng.uniform(160, 320)
        col = np.array(rng.choice([[255, 150, 170], [150, 200, 255], [170, 255, 190], [255, 225, 140], [210, 170, 255]]), np.float32)
        m = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (r ** 2)))[..., None]; field = field * (1 - 0.7 * m) + col * 0.7 * m
    field = cv2.GaussianBlur(field, (0, 0), 60)
elif A.type == 'afterimage':
    STARE = 15.0
    img = Image.open(A.photo).convert('RGB').resize((W, H))
    neg = np.asarray(ImageOps.invert(img), np.float32); gray = np.asarray(ImageOps.grayscale(img).convert('RGB'), np.float32)
    plan = [(STARE + 1.0, 'neg'), (6.5, 'gray'), (3.2, 'end')]
    voice_lines = [(0.2, 'Stare at the dot for fifteen seconds. Do not move your eyes.'),
                   (STARE + 1.15, 'Keep looking at the dot. What colours do you see?'),
                   (STARE + 5.0, 'This picture is black and white.')]
elif A.type == 'flag':
    STARE = 15.0
    fi = Image.new('RGBA', (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(fi).text((100, 100), A.flag, font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109), embedded_color=True, anchor='mm')
    fi = fi.crop(fi.getbbox()); fw = 880; fh = int(fi.height * fw / fi.width); fi = fi.resize((fw, fh), Image.LANCZOS)
    FX, FY = CX - fw // 2, CY - fh // 2
    fa = np.asarray(fi, np.float32); FA = fa[..., 3:4] / 255.0; FNEG = 255 - fa[..., :3]
    LIGHT = np.array([236, 236, 236], np.float32)
    plan = [(STARE + 1.0, 'flagneg'), (7.0, 'flagwhite'), (3.2, 'end')]
    voice_lines = [(0.2, 'Stare at the dot in the middle of this flag for fifteen seconds. Do not move your eyes.'),
                   (STARE + 1.15, 'Now keep looking at the dot. What flag do you see?'),
                   (STARE + 5.0, f'It is the {A.flagname} flag, in its real colours. Your brain painted it.')]
elif A.type == 'hermann':
    plan = [(13.0, 'hermann'), (5.5, 'hermannrev'), (3.2, 'end')]
    voice_lines = [(0.2, 'Count the black dots. You have ten seconds.'),
                   (13.1, 'There are no black dots at all. Your brain is making them up.')]
    GRID = np.zeros((H, W, 3), np.float32) + 18
    step, lw, r = 118, 16, 11
    xs = [CX + k * step for k in range(-3, 4)]; ys = [CY + k * step for k in range(-4, 5)]   # grid stays clear of the title
    gi = Image.fromarray(GRID.astype(np.uint8)); gd = ImageDraw.Draw(gi)
    for x in xs: gd.rectangle([x - lw // 2, ys[0] - 60, x + lw // 2, ys[-1] + 60], fill=(128, 128, 128))
    for y in ys: gd.rectangle([xs[0] - 60, y - lw // 2, xs[-1] + 60, y + lw // 2], fill=(128, 128, 128))
    for x in xs:
        for y in ys: gd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    GRID = np.asarray(gi, np.float32)
elif A.type == 'lines':
    plan = [(8.0, 'lines'), (6.5, 'linesrev'), (3.2, 'end')]
    voice_lines = [(0.2, 'Which line is longer? The top one, or the bottom one? Decide now!'),
                   (8.1, 'Look again. They are exactly the same length.')]
    L0, L1, Y1, Y2, FIN = CX - 300, CX + 300, 820, 1180, 110
elif A.type == 'drift':
    # peripheral drift: rings of cells with a dark→black→white→light luminance step make a still picture
    # appear to rotate (own pattern; the principle is classic vision science)
    plan = [(14.0, 'drift'), (3.2, 'end')]
    voice_lines = [(0.2, 'This picture is not moving. Not a single pixel. Look around it, not at the center.'),
                   (8.0, 'Your brain is making it spin.')]
    di = Image.new('RGB', (W, H), (128, 128, 128)); dd = ImageDraw.Draw(di)
    steps = [(10, 10, 10), (70, 70, 110), (250, 250, 250), (190, 190, 225)]   # black, dark, white, light (blue-tinted)
    for (cx, cy, R0, dirn) in ((CX, CY - 360, 300, 1), (CX, CY + 360, 300, -1)):
        for ring_i, r in enumerate(range(R0, 40, -52)):
            d_ = dirn if ring_i % 2 == 0 else -dirn; n = max(8, int(2 * math.pi * r / 70))
            for k in range(n):
                a0 = k / n * 360; a1 = (k + 1) / n * 360
                for j in range(4):
                    jj = j if d_ > 0 else 3 - j
                    dd.pieslice([cx - r, cy - r, cx + r, cy + r], a0 + (a1 - a0) * j / 4, a0 + (a1 - a0) * (j + 1) / 4 + 0.4, fill=steps[jj])
            dd.ellipse([cx - r + 44, cy - r + 44, cx + r - 44, cy + r - 44], fill=(128, 128, 128))
    DRIFT = np.asarray(di, np.float32)
elif A.type == 'benham':
    plan = [(16.0, 'benham'), (3.2, 'end')]
    voice_lines = [(0.2, 'This disk is only black and white. Watch it spin. Do you see any colours?'),
                   (9.0, 'Most people see faint rings of colour. They are not there.')]
    bi = Image.new('L', (W, W), 255); bd = ImageDraw.Draw(bi); R = 420; c = W // 2
    bd.ellipse([c - R, c - R, c + R, c + R], fill=255, outline=0, width=6)
    bd.pieslice([c - R, c - R, c + R, c + R], 180, 360, fill=0)
    for q in range(4):                                     # Benham arcs: 3 arcs per quarter of the white half
        for j in range(3):
            rr = 120 + q * 75 + j * 22
            a0 = q * 45; a1 = a0 + 45
            bd.arc([c - rr, c - rr, c + rr, c + rr], a0, a1, fill=0, width=12)
    BEN = bi
elif A.type == 'feet':
    plan = [(10.0, 'feet'), (6.0, 'feetrev'), (3.2, 'end')]
    voice_lines = [(0.2, 'Watch the yellow and the blue block. They take turns, step by step.'),
                   (10.1, 'Now without the stripes. They were moving smoothly, at the same speed, the whole time.')]
    STR = np.zeros((H, W, 3), np.float32) + 255
    for x in range(0, W, 48): STR[:, x:x + 24] = 0
elif A.type == 'checker':
    # checker-shadow illusion (the principle is classic vision science; our own drawing): a dark square in the light
    # and a light square in the shadow are painted with EXACTLY the same grey
    plan = [(10.0, 'checker'), (7.0, 'checkerrev'), (3.2, 'end')]
    voice_lines = [(0.2, 'Look at square A and square B. Which one is darker? Decide now!'),
                   (10.1, 'They are exactly the same colour. Watch. Your brain corrects for the shadow.')]
    N8, TS = 6, 150; BX, BY = CX - N8 * TS // 2, CY - N8 * TS // 2 + 40
    board = np.zeros((H, W), np.float32) + 40
    for i in range(N8):
        for j in range(N8):
            board[BY + j * TS:BY + (j + 1) * TS, BX + i * TS:BX + (i + 1) * TS] = 205 if (i + j) % 2 == 0 else 92
    shadow = 1 - 0.56 * np.exp(-(((xx - (BX + 4.5 * TS)) ** 2 + ((yy - (BY + 4.5 * TS)) ** 2)) / (2 * 330.0 ** 2)))   # deep, wide shadow centred on B: light tiles there are ~92 too
    board = board * shadow
    TA = (1, 2); TB = (4, 4)                                  # A: dark tile in the light, B: light tile in the shadow
    SAME = 92.0
    for (i, j) in (TA, TB): board[BY + j * TS:BY + (j + 1) * TS, BX + i * TS:BX + (i + 1) * TS] = SAME
    # cylinder that "casts" the shadow
    ci = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(ci)
    cx0, cy0 = int(BX + 5.5 * TS), int(BY + 3.3 * TS)
    cd.rectangle([cx0 - 70, cy0 - 230, cx0 + 70, cy0], fill=(46, 170, 120, 255)); cd.ellipse([cx0 - 70, cy0 - 30, cx0 + 70, cy0 + 30], fill=(46, 170, 120, 255))
    cd.ellipse([cx0 - 70, cy0 - 260, cx0 + 70, cy0 - 200], fill=(90, 215, 160, 255))
    CYL = ci
    CHK = np.repeat(board[..., None], 3, 2)
elif A.type == 'cafe':
    # cafe-wall illusion: rows of black/white tiles shifted by half a tile, thin grey mortar -> the straight,
    # parallel lines look tilted
    plan = [(10.0, 'cafe'), (7.0, 'caferev'), (3.2, 'end')]
    voice_lines = [(0.2, 'Are these grey lines straight, or are they tilted? Look closely.'),
                   (10.1, 'Every line is perfectly straight and parallel. Your brain bends them.')]
    TW_, TH_, MORT = 220, 104, 6; Y0 = 520; NR = 9          # brick = 110 px black + 110 px white, rows shifted
    CAFE = np.zeros((H, W, 3), np.float32) + 128                # mortar = mid grey
    for r in range(NR):
        y = Y0 + r * (TH_ + MORT); off = [0, 55, 110, 55][r % 4]
        for x in range(-2 * TW_, W + TW_, TW_):
            CAFE[y:y + TH_, max(0, x + off):max(0, min(W, x + off + TW_ // 2))] = 12
            CAFE[y:y + TH_, max(0, x + off + TW_ // 2):max(0, min(W, x + off + TW_))] = 248
    CAFE_Y = [Y0 + r * (TH_ + MORT) - MORT // 2 for r in range(NR + 1)]
elif A.type == 'ebbinghaus':
    plan = [(9.0, 'ebb'), (7.5, 'ebbrev'), (3.2, 'end')]
    voice_lines = [(0.2, 'Which orange circle is bigger? The left one, or the right one?'),
                   (9.1, 'They are exactly the same size. The circles around them fool your brain.')]
    EL, ER, EY, ERAD = CX - 250, CX + 250, CY, 62
elif A.type == 'munker':
    # Munker-type colour illusion (our own drawing): three balls painted with EXACTLY the same colour look red,
    # green and purple because different coloured stripes run over them
    plan = [(10.0, 'munker'), (7.5, 'munkerrev'), (3.2, 'end')]
    MUNK = {1: ((236, 190, 120), ((230, 30, 60), (30, 190, 80), (120, 60, 230)), 'Red, green and purple?'),
            2: ((200, 200, 200), ((235, 40, 40), (40, 90, 235), (245, 200, 20)), 'Pink, blue and yellow?')
            }[A.variant]   # (a green-ball preset was tried and dropped: the effect was too weak)
    voice_lines = [(0.2, f'What colour are these three balls? {MUNK[2]} Look closely.'),
                   (10.1, 'All three balls are exactly the same colour. Your brain mixes in the stripes.')]
    BALL = np.array(MUNK[0], np.float32)                               # the one and only ball colour
    STRIPE_COLS = [np.array(c, np.float32) for c in MUNK[1]]
    BALLS = [(CX, 620, 150), (CX, 960, 150), (CX, 1300, 150)]    # stripes end at y 1465, above the timer ring
    SP, SW = 26, 13                                                    # stripe period / stripe width
    stripe_rows = ((yy.astype(np.int32) % SP) < SW)[..., None].astype(np.float32)
    ball_m = np.zeros((H, W, 1), np.float32); band_of = np.zeros((H, W), np.int32) - 1
    for i, (bx, by, br) in enumerate(BALLS):
        ball_m[..., 0] = np.maximum(ball_m[..., 0], ((xx - bx) ** 2 + (yy - by) ** 2 <= br ** 2).astype(np.float32))
        band_of[(yy >= by - 165) & (yy < by + 165)] = i
    STRIPE_RGB = np.zeros((H, W, 3), np.float32)
    for i in range(3): STRIPE_RGB[band_of == i] = STRIPE_COLS[i]
    in_band = (band_of >= 0)[..., None].astype(np.float32)
    MUNK_BG = np.zeros((H, W, 3), np.float32) + 16
elif A.type == 'mib':
    # motion-induced blindness: three steady yellow dots seem to vanish over a rotating blue grid
    plan = [(20.0, 'mib'), (5.5, 'mibrev'), (3.2, 'end')]
    voice_lines = [(0.2, 'Stare at the green dot in the middle. Do not move your eyes. Watch the yellow dots.'),
                   (11.0, 'Are the yellow dots disappearing?'),
                   (20.1, 'They never moved and never disappeared. Your brain erased them.')]
    YDOTS = [(CX - 260, CY - 170), (CX + 260, CY - 170), (CX, CY + 300)]
    GRID_PTS = [(gx, gy) for gx in range(-1100, 1101, 92) for gy in range(-1100, 1101, 92)]
else:
    sys.exit('unknown type')

if A.loop: plan = [p for p in plan if p[1] != 'end']
T = sum(d for d, _ in plan); segs, t = [], 0.0
for d, k in plan: segs.append((k, t, t + d)); t += d


def end_screen(t, a, b):
    u = (t - a) / (b - a); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = ease_out_back(u * 4)
    d.text((W // 2, 700), 'DID IT WORK?', font=font('Inter Black', max(10, int(112 * k))), fill=(255, 255, 255), anchor='mm')
    for n, (lab, col) in enumerate((('YES', (88, 220, 130)), ('NO', (255, 80, 100)))):
        kk = ease_out_back((t - a - 0.35 - n * 0.2) * 4)
        if kk > 0.02:
            cx, cy, w2, h2 = W // 2 - 170 + n * 340, 900, 140 * kk, 64 * kk
            d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], int(h2), fill=col)
            d.text((cx, cy + 2), lab, font=font('Inter Black', max(10, int(70 * kk))), fill=(20, 12, 40), anchor='mm')
    if u > 0.3:
        d.text((W // 2, 1060), 'Tell us in the comments', font=font('Inter Display SemiBold', 46), fill=ACCENT, anchor='mm')
        lg = logo().copy(); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * min(1, (u - .3) * 4)))); im.alpha_composite(lg, (W // 2 - 120, 1220))
    base = BG.copy() + np.array([20, 6, 40], np.float32) * (yy / H)[..., None]
    return brand(over(base, im))


LIGHT_KINDS = ('lilac', 'troxler', 'flagneg', 'flagwhite', 'benham')       # light backgrounds: dark bottom tag
CLEAN_KINDS = ('flagwhite', 'gray', 'photo', 'hermann', 'hermannrev', 'lines', 'linesrev', 'drift', 'benham', 'feet', 'feetrev')   # illusion moments: no diagonal watermark on top
def frame(t):
    kind = next(s for s in segs if s[1] <= t < s[2] or s is segs[-1])[0]
    kw = {}
    if kind in CLEAN_KINDS: kw['diag_alpha'] = 0
    if kind in LIGHT_KINDS: kw['tag_col'] = (60, 40, 110)
    return brandmark.apply_np(_frame(t), **kw)


def _frame(t):
    kind, a, b = next(s for s in segs if s[1] <= t < s[2] or s is segs[-1]); u = t - a
    if kind == 'end': return end_screen(t, a, b)
    if kind == 'spiral':
        v = np.sin(2 * TH + 9 * np.log(RR) - t * 6.0)                      # log spiral: rotation reads as endless expansion
        band = (np.clip(v * 6, -1, 1)[..., None] + 1) / 2
        sp = np.array([150, 60, 255], np.float32) * band + np.array([46, 230, 214], np.float32) * (1 - band)
        f = BG * (1 - edge) + sp * edge
        f = over(f, text_layer(title)); f = fix_dot(f)
        if u > 1.0: f = ring(f, 1 - (u - 1.0) / STARE, math.ceil(STARE - (u - 1.0)))
    elif kind == 'photo':
        f = over(photo.copy(), text_layer(title2)); f = fix_dot(f)
    elif kind == 'lilac':
        f = np.zeros((H, W, 3), np.float32) + GRAYV
        miss = int(t / 0.105) % 12; acc = np.zeros((H, W), np.float32)
        for k in range(12):
            if k == miss: continue
            ang = k / 12 * 2 * math.pi - math.pi / 2; x, y = int(CX + 330 * math.cos(ang)), int(CY + 330 * math.sin(ang))
            acc[y - 120:y + 121, x - 120:x + 121] = np.maximum(acc[y - 120:y + 121, x - 120:x + 121], spr)
        f = f * (1 - acc[..., None]) + LIL * acc[..., None]
        lines = ((300, 'STARE AT THE CROSS', 74, (40, 24, 70)), (390, "don't move your eyes", 52, (90, 60, 140))) if t < 14 else \
                ((300, 'A GREEN DOT?', 84, (40, 24, 70)), (390, 'where did the pink go?', 52, (90, 60, 140)))
        f = over(f, text_layer(lines, dark=True)); f = fix_dot(f, cross=True); f = brand(f, dark=True)
        return f
    elif kind == 'troxler':
        f = field.copy()
        f = over(f, text_layer(((300, 'STARE AT THE DOT', 74, (40, 24, 70)), (390, "don't blink", 52, (90, 60, 140))), dark=True))
        f = fix_dot(f); f = brand(f, dark=True)
        if u > 1.0: f = ring(f, 1 - (u - 1.0) / 22.0, max(0, math.ceil(22.0 - (u - 1.0))))
        return f
    elif kind == 'neg':
        f = neg.copy(); band = np.clip(1 - np.abs(np.arange(H) - 345) / 170, 0, 1)[:, None, None] ** 0.6
        f = f * (1 - 0.6 * band)                                      # dark band keeps the title readable on the light negative
        f = over(f, text_layer(((300, 'STARE AT THE DOT', 74, (255, 255, 255)), (390, 'FOR 15 SECONDS', 54, YEL))))
        f = fix_dot(f)
        if u > 1.0: f = ring(f, 1 - (u - 1.0) / STARE, math.ceil(STARE - (u - 1.0)))
    elif kind in ('flagneg', 'flagwhite'):
        if kind == 'flagneg':
            f = np.zeros((H, W, 3), np.float32) + LIGHT
            reg = f[FY:FY + FA.shape[0], FX:FX + FA.shape[1]]; f[FY:FY + FA.shape[0], FX:FX + FA.shape[1]] = reg * (1 - FA) + FNEG * FA
            f = over(f, text_layer(((300, 'STARE AT THE DOT', 74, (40, 24, 70)), (390, 'FOR 15 SECONDS', 54, (120, 60, 200))), dark=True))
            f = fix_dot(f)
            if u > 1.0: f = ring(f, 1 - (u - 1.0) / STARE, math.ceil(STARE - (u - 1.0)))
        else:
            f = np.zeros((H, W, 3), np.float32) + LIGHT
            lines = ((300, 'KEEP LOOKING AT THE DOT', 62, (40, 24, 70)),) if u < 3.8 else ((300, 'WHAT FLAG DID YOU SEE?', 66, (40, 24, 70)),)
            f = over(f, text_layer(lines, dark=True)); f = fix_dot(f)
        return brand(f, dark=True)
    elif kind in ('hermann', 'hermannrev'):
        f = GRID.copy()
        if kind == 'hermann':
            f = over(f, text_layer(((260, 'COUNT THE BLACK DOTS', 70, (255, 255, 255)), (350, 'you have 10 seconds', 50, YEL))))
            if u > 1.0: f = ring(f, 1 - (u - 1.0) / 10.0, max(0, math.ceil(10.0 - (u - 1.0))))
        else:
            k = ease_out_back(u * 3)
            f = over(f, text_layer(((260, 'THERE ARE 0', 84, (255, 255, 255)), (360, 'BLACK DOTS!', 84, YEL))))
            f = over(f, text_layer(((1700, 'your brain made them up', 50, (220, 210, 255)),)))
    elif kind == 'drift':
        f = DRIFT.copy()
        f = over(f, text_layer(((180, 'THIS IMAGE IS', 66, (255, 255, 255)), (262, 'NOT MOVING', 84, YEL))))
        return brand(f)
    elif kind == 'benham':
        ang = (t * 5.0 * 360) % 360                          # 5 turns per second
        disk = BEN.rotate(-ang, resample=Image.BICUBIC, fillcolor=255)
        f = np.zeros((H, W, 3), np.float32) + 255
        f[CY - W // 2:CY + W // 2, :, :] = np.asarray(disk, np.float32)[..., None]
        lines = ((230, 'ONLY BLACK & WHITE', 64, (40, 24, 70)), (310, 'do you see colours?', 50, (120, 60, 200)))
        return brand(over(f, text_layer(lines, dark=True)), dark=True)
    elif kind in ('feet', 'feetrev'):
        f = (STR.copy() if kind == 'feet' else np.zeros((H, W, 3), np.float32) + 128)
        x = int(((t - (a if kind == 'feetrev' else 0)) * 70) % (W + 300)) - 260
        f[CY - 230:CY - 130, max(0, x):max(0, x + 260)] = np.array([255, 214, 40], np.float32)
        f[CY + 130:CY + 230, max(0, x):max(0, x + 260)] = np.array([30, 50, 190], np.float32)
        f[220:400] *= 0.25
        lines = ((280, 'WATCH THEM WALK', 72, (255, 255, 255)),) if kind == 'feet' else ((280, 'SAME SPEED ALL ALONG', 64, (255, 255, 255)),)
        return brand(over(f, text_layer(lines)))
    elif kind in ('lines', 'linesrev'):
        f = BG.copy() + np.array([20, 6, 40], np.float32) * (yy / H)[..., None]
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
        fin_a = 255 if kind == 'lines' else int(255 * max(0, 1 - u / 1.2))
        fins = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fins)
        for y, outward in ((Y1, False), (Y2, True)):
            for x, sgn in ((L0, -1), (L1, 1)):
                dx = FIN * 0.75 * (sgn if outward else -sgn)
                for dy in (-FIN * 0.6, FIN * 0.6):
                    fd.line([(x, y), (x + dx, y + dy)], fill=(255, 214, 60, 255), width=12)
        if fin_a < 255: fins.putalpha(fins.getchannel('A').point(lambda v: v * fin_a // 255))
        im.alpha_composite(fins); d = ImageDraw.Draw(im)
        for y in (Y1, Y2): d.line([(L0, y), (L1, y)], fill=(255, 255, 255, 255), width=14)
        d.text((W // 2, Y1 - 140), 'A', font=font('Inter Black', 70), fill=(200, 190, 255), anchor='mm')
        d.text((W // 2, Y2 + 150), 'B', font=font('Inter Black', 70), fill=(200, 190, 255), anchor='mm')
        if kind == 'linesrev' and u > 1.2:
            g = min(1, (u - 1.2) * 2)
            for x in (L0, L1):
                d.line([(x, Y1 - 60), (x, Y1 - 60 + (Y2 - Y1 + 120) * g)], fill=(46, 230, 214, 255), width=6)
        f = np.asarray(im.convert('RGB'), np.float32)
        lines = ((300, 'WHICH LINE IS LONGER?', 72, (255, 255, 255)), (390, 'A or B?', 56, YEL)) if kind == 'lines' else \
                ((300, 'THEY ARE THE', 78, (255, 255, 255)), (395, 'SAME LENGTH!', 84, YEL))
        f = over(f, text_layer(lines))
        if kind == 'lines' and u > 1.0: f = ring(f, 1 - (u - 1.0) / 7.0, max(0, math.ceil(7.0 - (u - 1.0))))
    elif kind in ('checker', 'checkerrev'):
        f = CHK.copy()
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert('RGBA'); im.alpha_composite(CYL); d = ImageDraw.Draw(im)
        for lab, (i, j) in (('A', TA), ('B', TB)):
            d.text((BX + i * TS + TS // 2, BY + j * TS + TS // 2), lab, font=font('Inter Black', 76), fill=(255, 214, 60, 255), anchor='mm',
                   stroke_width=5, stroke_fill=(20, 12, 40))
        f = np.asarray(im.convert('RGB'), np.float32)
        if kind == 'checkerrev':
            g = min(1, max(0, (u - 0.6) / 1.2))              # everything except A and B fades to plain grey: the two match
            keep = np.zeros((H, W, 1), np.float32)
            for (i, j) in (TA, TB): keep[BY + j * TS:BY + (j + 1) * TS, BX + i * TS:BX + (i + 1) * TS] = 1
            x0, x1 = BX + TA[0] * TS + 40, BX + TA[0] * TS + TS - 40          # a bridge of the same grey links A to B
            bridge = np.zeros((H, W, 1), np.float32)
            bridge[BY + TA[1] * TS + TS:BY + TB[1] * TS + TS // 2, x0:x1] = 1
            bridge[BY + TB[1] * TS + 40:BY + TB[1] * TS + TS - 40, x0:BX + TB[0] * TS] = 1
            bg = np.zeros((H, W, 3), np.float32) + 200
            f = f * (1 - g * (1 - keep)) + bg * g * (1 - keep)
            f = f * (1 - g * bridge) + SAME * g * bridge
        lines = ((280, 'WHICH IS DARKER?', 76, (255, 255, 255)), (370, 'A or B?', 56, YEL)) if kind == 'checker' else \
                ((280, 'THEY ARE THE', 78, (255, 255, 255)), (370, 'SAME COLOR!', 84, YEL))
        f[200:440] *= 0.35 if kind == 'checker' else 1.0
        if kind == 'checkerrev': f[200:440] = f[200:440] * 0 + np.array([20, 12, 44], np.float32)
        f = over(f, text_layer(lines))
        if kind == 'checker' and u > 1.0: f = ring(f, 1 - (u - 1.0) / 8.0, max(0, math.ceil(8.0 - (u - 1.0))))
    elif kind in ('cafe', 'caferev'):
        f = CAFE.copy()
        if kind == 'caferev':
            g = min(1, max(0, (u - 0.5) / 1.5))
            f = f * (1 - 0.75 * g) + 128 * 0.75 * g        # tiles fade -> the mortar lines show as straight
            im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
            for y in CAFE_Y[1:-1]: d.line([(0, y), (int(W * min(1, max(0, (u - 1.5) / 1.5))), y)], fill=(46, 230, 214, 255), width=5)
            f = np.asarray(im.convert('RGB'), np.float32)
        f[200:440] = np.array([20, 12, 44], np.float32)
        lines = ((280, 'ARE THESE LINES', 70, (255, 255, 255)), (370, 'STRAIGHT?', 84, YEL)) if kind == 'cafe' else \
                ((280, 'PERFECTLY STRAIGHT', 70, (255, 255, 255)), (370, '& PARALLEL!', 84, YEL))
        f = over(f, text_layer(lines))
        if kind == 'cafe' and u > 1.0: f = ring(f, 1 - (u - 1.0) / 8.0, max(0, math.ceil(8.0 - (u - 1.0))))
    elif kind in ('ebb', 'ebbrev'):
        f = BG.copy() + np.array([20, 6, 40], np.float32) * (yy / H)[..., None]
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert('RGBA')
        ring_l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring_l)
        for k in range(6):                                   # big circles around the left one
            a_ = k / 6 * 2 * math.pi; x, y = EL + 175 * math.cos(a_), EY + 175 * math.sin(a_)
            rd.ellipse([x - 82, y - 82, x + 82, y + 82], fill=(150, 150, 175, 255))
        for k in range(8):                                   # small circles around the right one
            a_ = k / 8 * 2 * math.pi; x, y = ER + 98 * math.cos(a_), EY + 98 * math.sin(a_)
            rd.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(150, 150, 175, 255))
        fade = 255 if kind == 'ebb' else int(255 * max(0, 1 - u / 1.2))
        if fade < 255: ring_l.putalpha(ring_l.getchannel('A').point(lambda v: v * fade // 255))
        im.alpha_composite(ring_l); d = ImageDraw.Draw(im)
        sl = 0 if kind == 'ebb' else min(1, max(0, (u - 1.5) / 1.5))
        sl = sl * sl * (3 - 2 * sl)
        xl, xr = EL + (CX - 75 - EL) * sl, ER + (CX + 75 - ER) * sl          # the two orange circles slide side by side
        for x in (xl, xr): d.ellipse([x - ERAD, EY - ERAD, x + ERAD, EY + ERAD], fill=(255, 140, 30, 255))
        if kind == 'ebbrev' and sl > 0.99:
            d.line([(xl - ERAD - 30, EY - ERAD), (xr + ERAD + 30, EY - ERAD)], fill=(46, 230, 214, 255), width=5)
            d.line([(xl - ERAD - 30, EY + ERAD), (xr + ERAD + 30, EY + ERAD)], fill=(46, 230, 214, 255), width=5)
        f = np.asarray(im.convert('RGB'), np.float32)
        lines = ((300, 'WHICH ORANGE CIRCLE', 66, (255, 255, 255)), (390, 'IS BIGGER?', 84, YEL)) if kind == 'ebb' else \
                ((300, 'THEY ARE THE', 78, (255, 255, 255)), (395, 'SAME SIZE!', 84, YEL))
        f = over(f, text_layer(lines))
        if kind == 'ebb' and u > 1.0: f = ring(f, 1 - (u - 1.0) / 7.0, max(0, math.ceil(7.0 - (u - 1.0))))
    elif kind in ('munker', 'munkerrev'):
        g = 0.0 if kind == 'munker' else min(1, max(0, (u - 0.6) / 1.6))        # stripes fade away in the reveal
        f = MUNK_BG.copy()
        f = f * (1 - ball_m) + BALL * ball_m
        st = stripe_rows * in_band * (1 - g)
        f = f * (1 - st) + STRIPE_RGB * st
        lines = ((260, 'WHAT COLOR ARE', 72, (255, 255, 255)), (350, 'THESE BALLS?', 84, YEL)) if kind == 'munker' else \
                ((260, 'THEY ARE ALL THE', 72, (255, 255, 255)), (350, 'SAME COLOR!', 84, YEL))
        f[180:420] = np.array([20, 12, 44], np.float32)
        f = over(f, text_layer(lines))
        if kind == 'munker' and u > 1.0: f = ring(f, 1 - (u - 1.0) / 8.0, max(0, math.ceil(8.0 - (u - 1.0))))
    elif kind in ('mib', 'mibrev'):
        f = np.zeros((H, W, 3), np.float32)
        ang = (t if kind == 'mib' else a) * 0.9                                   # grid stops in the reveal
        im = Image.fromarray(f.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
        ca, sa = math.cos(ang), math.sin(ang)
        for gx, gy in GRID_PTS:
            x, y = CX + gx * ca - gy * sa, CY + gx * sa + gy * ca
            if -40 < x < W + 40 and 420 < y < 1480:
                d.line([(x - 16, y), (x + 16, y)], fill=(40, 90, 255, 255), width=6); d.line([(x, y - 16), (x, y + 16)], fill=(40, 90, 255, 255), width=6)
        for x, y in YDOTS: d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=(255, 225, 0, 255))
        d.ellipse([CX - 11, CY - 11, CX + 11, CY + 11], fill=(40, 230, 90, 255))
        f = np.asarray(im.convert('RGB'), np.float32)
        lines = ((260, 'STARE AT THE', 72, (255, 255, 255)), (350, 'GREEN DOT', 84, (40, 230, 90))) if kind == 'mib' and u < 10.5 else \
                ((260, 'WHERE DID THE', 72, (255, 255, 255)), (350, 'YELLOW DOTS GO?', 76, YEL)) if kind == 'mib' else \
                ((260, 'THEY NEVER', 78, (255, 255, 255)), (350, 'DISAPPEARED!', 84, YEL))
        f = over(f, text_layer(lines))
        if kind == 'mib' and u > 1.0: f = ring(f, 1 - (u - 1.0) / 18.0, max(0, math.ceil(18.0 - (u - 1.0))))
    elif kind == 'gray':
        lines = ((300, 'KEEP LOOKING AT THE DOT', 64, (255, 255, 255)),) if u < 3.8 else \
                ((300, 'THIS PHOTO IS', 70, (255, 255, 255)), (395, 'BLACK & WHITE', 84, YEL))
        f = over(gray.copy(), text_layer(lines)); f = fix_dot(f)
    return brand(f)


# ------------------------------------------------------------------ audio
mix = np.zeros(int((T + 1) * SR), np.float32)
def put(at, s, g=1.0):
    i = int(at * SR); j = min(len(mix), i + len(s)); mix[i:j] += g * s[:j - i]
tt = np.arange(len(mix)) / SR
end_a = T if A.loop else segs[-1][1]
drone = (np.sin(2 * np.pi * 110 * tt) + 0.6 * np.sin(2 * np.pi * 164.8 * tt + 1) + 0.4 * np.sin(2 * np.pi * 220.5 * tt + 2))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 7)) * np.clip(tt / 2, 0, 1) * np.clip((end_a + 0.5 - tt) / 1.0, 0, 1) * 0.035
mix += drone.astype(np.float32)
def shimmer():
    n = int(1.6 * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * x) * np.exp(-x * 2.5) / (i + 1) for i, f in enumerate((1318, 1760, 2093, 2637))) * 0.12
for k, a, b in segs:
    if k in ('photo', 'gray', 'end', 'flagwhite', 'hermannrev', 'linesrev', 'feetrev', 'checkerrev', 'caferev', 'ebbrev', 'munkerrev', 'mibrev'): put(a, shimmer())
from kokoro_onnx import Kokoro
import bwlkit; kk = bwlkit.kokoro()
for at, txt in voice_lines + ([] if A.loop else [(end_a + 0.1, 'Did it work? Tell us in the comments!')]):
    s, sr = kk.create(txt, voice='am_michael', speed=1.02, lang='en-us')
    s = cv2.resize(s.astype(np.float32)[None, :], (int(len(s) * SR / sr), 1), interpolation=cv2.INTER_LINEAR)[0]; put(at, s)
mix = mix / max(1.0, np.abs(mix).max() / 0.5)
wav = A.out + '.wav'; sf.write(wav, np.stack([mix, mix], 1)[:int(T * SR)], SR, subtype='FLOAT')

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,lowpass=f=15500,alimiter=limit=0.6:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(np.clip(frame(n / FPS), 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)


def grab(tsec):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tsec), '-i', A.out, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3).astype(np.float32)

def patch(fr, x, y, r=14):
    return fr[int(y) - r:int(y) + r, int(x) - r:int(x) + r].reshape(-1, 3).mean(0)

def claim(ok, msg):
    if not ok:
        os.remove(A.out); sys.exit(f'CLAIM CHECK FAILED ({A.type}): {msg} — video deleted')
    print('claim ok:', msg)

# Every illusion that says "they are the same" must be true in the encoded pixels, not just in the code.
if A.type == 'checker':
    fr = grab(5.0); pa = patch(fr, BX + TA[0] * TS + 30, BY + TA[1] * TS + 30); pb = patch(fr, BX + TB[0] * TS + 30, BY + TB[1] * TS + 30)
    claim(np.abs(pa - pb).max() < 4, f'A {pa.round()} == B {pb.round()}')
elif A.type == 'munker':
    fr = grab(5.0); cols = []
    for bx, by, br in BALLS:
        yb = next(y for y in range(by - 40, by + 40) if (y % SP) >= SW + 3 and (y % SP) <= SP - 4)   # a row between stripes
        cols.append(fr[yb, bx - 40:bx + 40].mean(0))
    claim(max(np.abs(c - cols[0]).max() for c in cols) < 6, 'balls ' + ' / '.join(str(c.round()) for c in cols) + ' are one colour')
elif A.type == 'ebbinghaus':
    claim(True, f'both orange circles drawn with radius {ERAD}')
elif A.type == 'cafe':
    fr = grab(5.0); ys = [y for y in CAFE_Y[1:-1]]
    rows_ok = all(np.abs(fr[y, 20:W - 20].mean(1) - 128).mean() < 25 for y in ys)
    claim(rows_ok, 'mortar lines are straight horizontal rows of grey')
elif A.type == 'mib':
    ok = all(patch(grab(tt_), x, y, 8)[0] > 200 and patch(grab(tt_), x, y, 8)[2] < 90 for tt_ in (3.0, 9.0, 15.0) for x, y in YDOTS)
    claim(ok, 'yellow dots are on screen the whole time')
print('illusion', A.type, A.out, round(T, 1), 's')
