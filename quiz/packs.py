#!/usr/bin/env python3
"""Box Pop — "Pick a pack" football card Short (prototype). Three packs, the viewer picks one in their head, each pack
opens with a flag -> position -> rating -> card reveal; one of them is a walkout. Ends on "Which pack did you pick?".
Cards are our own design (no photos, no club or brand art): name, nation flag, position, our rating and six stats.
  python3 -I quiz/packs.py SEED OUT.mp4 [--preview]"""
import sys, os, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'channel2')); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bwlkit import font, emoji, ease_out_back, ease_in_out, Audio, tone, chime, tick, heartbeat, whoosh, pop, SR
from boxpopmark import stamp

SEED, OUT = int(sys.argv[1]), sys.argv[2]
W, H, FPS = 1080, 1920, 30
rnd = random.Random(SEED * 977 + 3)

HEROES = [('MBAPPÉ', '🇫🇷', 'ST', 96), ('HAALAND', '🇳🇴', 'ST', 95), ('YAMAL', '🇪🇸', 'RW', 95), ('VINÍCIUS JR', '🇧🇷', 'LW', 94),
          ('SALAH', '🇪🇬', 'RW', 94)]
GOLDS = [('ARDA GÜLER', '🇹🇷', 'CAM', 86), ('KUBO', '🇯🇵', 'RW', 84), ('SON', '🇰🇷', 'LW', 85), ('MUSIALA', '🇩🇪', 'CAM', 88),
         ('PEDRI', '🇪🇸', 'CM', 88), ('VAN DIJK', '🇳🇱', 'CB', 88), ('LEWANDOWSKI', '🇵🇱', 'ST', 86), ('MODRIĆ', '🇭🇷', 'CM', 84),
         ('KVARATSKHELIA', '🇬🇪', 'LW', 87), ('ØDEGAARD', '🇳🇴', 'CAM', 87), ('KENAN YILDIZ', '🇹🇷', 'LW', 85), ('DE BRUYNE', '🇧🇪', 'CM', 87)]
import packcards as PC
HEROES = [x for x in PC.DB if x[3] >= 90]; GOLDS = [x for x in PC.DB if 84 <= x[3] < 90]
picks = rnd.sample(GOLDS, 2); picks.insert(rnd.choice([1, 2]), rnd.choice(HEROES))   # the walkout is never pack 1
PLAYERS = []
for name, flag, pos, r in picks:
    hero = r >= 90
    sts = [max(40, min(99, r + rnd.randint(-14, 6))) for _ in range(6)]
    PLAYERS.append(dict(name=name, flag=flag, pos=pos, r=r, hero=hero, stats=sts))
PACK_COL = [((255, 205, 70), (190, 110, 20)), ((90, 200, 255), (20, 70, 190)), ((255, 90, 170), (110, 20, 160))]

# ---------------------------------------------------------------- timeline
INTRO, OUTRO = 3.6, 4.6
DUR = [8.0 if p['hero'] else 5.6 for p in PLAYERS]
START = [INTRO + sum(DUR[:i]) for i in range(3)]
END3 = INTRO + sum(DUR)
T = END3 + OUTRO

# ---------------------------------------------------------------- art
def vgrad(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    g = np.array(top, np.float32) * (1 - a) + np.array(bot, np.float32) * a
    return Image.fromarray(np.repeat(g, w, 1).astype(np.uint8)).convert('RGBA')

def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array([8, 14, 34], np.float32)
    g = np.exp(-(((xx - W / 2) / 700) ** 2 + ((yy - H * 0.45) / 900) ** 2))[..., None]
    img += np.array([30, 90, 70], np.float32) * g
    # stadium light beams
    for cx in (-100, W + 100):
        ang = np.arctan2(yy - (-200), xx - cx)
        beam = np.exp(-((ang - (1.1 if cx < 0 else 2.04)) / 0.09) ** 2) * np.clip(1 - yy / H, 0, 1)
        img += 60 * beam[..., None]
    # pitch at the bottom
    pitch = (yy > H * 0.80)[..., None]
    img = np.where(pitch, np.array([22, 92, 48], np.float32) + 18 * (((xx // 90) % 2))[..., None], img)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im); d.line([(0, int(H * 0.80)), (W, int(H * 0.80))], fill=(230, 255, 235, 255), width=6)
    return im
BG = make_bg()

def text(d, xy, s, size, fill, anchor='mm', sw=None, stroke=(10, 10, 30)):
    d.text(xy, s, font=font('Inter Black', size), fill=fill, anchor=anchor, stroke_width=sw if sw is not None else max(3, size // 14), stroke_fill=stroke)

def fit(s, maxw, size):
    while size > 20 and ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=font('Inter Black', size)) > maxw: size -= 2
    return size

def pack_img(i, w=280, h=430):
    top, bot = PACK_COL[i]
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    body = vgrad(w, h, top, bot); m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=255); im.paste(body, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=(255, 255, 255, 230), width=6)
    for k in range(0, w, 22): d.line([(k, 0), (k - 10, 18)], fill=(255, 255, 255, 120), width=3)   # crimped top
    for k in range(0, w, 22): d.line([(k, h - 1), (k - 10, h - 19)], fill=(255, 255, 255, 120), width=3)
    ball = emoji('⚽', 120); im.alpha_composite(ball, ((w - 120) // 2, 70))
    text(d, (w // 2, 270), str(i + 1), 120, (255, 255, 255), sw=8)
    text(d, (w // 2, 372), 'PACK', 46, (255, 255, 255), sw=5)
    return im
PACKS = [pack_img(i) for i in range(3)]

def shine(im, u):
    """diagonal foil glint across a pack, u in 0..1"""
    w, h = im.size; g = Image.new('L', (w, h), 0); d = ImageDraw.Draw(g)
    x = -w + u * 3 * w; d.polygon([(x, 0), (x + 60, 0), (x + 60 - h * 0.5, h), (x - h * 0.5, h)], fill=110)
    g = Image.composite(g, Image.new('L', (w, h), 0), im.split()[3])
    out = im.copy(); out.alpha_composite(Image.merge('RGBA', (Image.new('L', (w, h), 255),) * 3 + (g,))); return out


KITS = {'🇫🇷': ((20, 40, 120), (255, 255, 255)), '🇳🇴': ((200, 20, 45), (255, 255, 255)), '🇪🇸': ((200, 15, 35), (255, 200, 0)),
        '🇧🇷': ((255, 220, 0), (0, 140, 60)), '🇪🇬': ((200, 20, 40), (255, 255, 255)), '🇹🇷': ((220, 15, 30), (255, 255, 255)),
        '🇯🇵': ((20, 45, 140), (255, 255, 255)), '🇰🇷': ((215, 20, 40), (20, 20, 30)), '🇩🇪': ((245, 245, 245), (20, 20, 20)),
        '🇳🇱': ((255, 110, 0), (20, 20, 30)), '🇵🇱': ((245, 245, 245), (210, 20, 50)), '🇭🇷': ((220, 30, 40), (255, 255, 255)),
        '🇬🇪': ((245, 245, 245), (215, 20, 40)), '🇧🇪': ((200, 20, 30), (255, 210, 0))}
SKINS = [(255, 219, 172), (241, 194, 125), (224, 172, 105), (198, 134, 66), (141, 85, 36), (110, 66, 30)]
HAIRS = [(30, 22, 18), (60, 40, 25), (110, 70, 35), (200, 160, 90), (20, 20, 20)]

def avatar(p, w=360, h=380):
    import hashlib
    hsh = int(hashlib.md5(p['name'].encode()).hexdigest(), 16)
    skin, hair, style = SKINS[hsh % 6], HAIRS[(hsh // 7) % 5], (hsh // 11) % 4
    kit, trim = KITS.get(p['flag'], ((40, 40, 160), (255, 255, 255)))
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w // 2; dark = tuple(max(0, c - 40) for c in skin)
    # jersey
    d.rounded_rectangle([cx - 165, 255, cx + 165, h + 60], 70, fill=kit + (255,), outline=(0, 0, 0, 60), width=4)
    d.polygon([(cx - 48, 255), (cx + 48, 255), (cx, 312)], fill=trim + (255,))
    d.polygon([(cx - 30, 255), (cx + 30, 255), (cx, 292)], fill=skin + (255,))
    d.line([(cx - 165, 330), (cx - 120, 300)], fill=trim + (255,), width=10); d.line([(cx + 165, 330), (cx + 120, 300)], fill=trim + (255,), width=10)
    num = str(9 if p['pos'] == 'ST' else 10 if p['pos'] in ('CAM', 'CM') else 7 if p['pos'] in ('RW', 'LW') else 4)
    d.text((cx + 90, 330), num, font=font('Inter Black', 44), fill=trim + (255,), anchor='mm')
    # neck + head
    d.rectangle([cx - 28, 205, cx + 28, 262], fill=dark + (255,))
    d.ellipse([cx - 100, 108, cx - 70, 158], fill=skin + (255,)); d.ellipse([cx + 70, 108, cx + 100, 158], fill=skin + (255,))
    d.ellipse([cx - 82, 40, cx + 82, 232], fill=skin + (255,))
    # hair
    if style == 0:   d.chord([cx - 86, 30, cx + 86, 150], 180, 360, fill=hair + (255,))                       # short
    elif style == 1: d.chord([cx - 84, 34, cx + 84, 130], 180, 360, fill=hair + (255,))                       # buzz
    elif style == 2:                                                                                           # curly
        for k in range(9): d.ellipse([cx - 92 + k * 20, 18 + (k % 2) * 10, cx - 52 + k * 20, 70 + (k % 2) * 10], fill=hair + (255,))
        d.chord([cx - 86, 34, cx + 86, 140], 180, 360, fill=hair + (255,))
    else:                                                                                                      # quiff
        d.chord([cx - 86, 30, cx + 86, 150], 180, 360, fill=hair + (255,)); d.ellipse([cx - 40, 8, cx + 70, 70], fill=hair + (255,))
    # face
    for ex in (cx - 32, cx + 32):
        d.ellipse([ex - 12, 128, ex + 12, 152], fill=(255, 255, 255, 255)); d.ellipse([ex - 7, 133, ex + 7, 149], fill=(40, 30, 30, 255))
        d.line([(ex - 18, 116), (ex + 16, 112)], fill=hair + (255,), width=7)
    d.arc([cx - 34, 160, cx + 34, 205], 15, 165, fill=(120, 40, 40, 255), width=6)
    d.line([(cx, 150), (cx - 6, 176)], fill=dark + (255,), width=4)
    return im

CW, CH = 560, 820
def card_img(p):
    if p['hero']: top, bot, ink, acc = (255, 110, 210), (70, 20, 170), (255, 255, 255), (255, 230, 90)
    else:         top, bot, ink, acc = (255, 228, 140), (196, 140, 30), (50, 32, 0), (120, 60, 0)
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    m = Image.new('L', (CW, CH), 0); md = ImageDraw.Draw(m)
    md.polygon([(70, 0), (CW - 70, 0), (CW, 70), (CW, CH - 150), (CW // 2, CH), (0, CH - 150), (0, 70)], fill=255)
    im.paste(vgrad(CW, CH, top, bot), (0, 0), m)
    d = ImageDraw.Draw(im)
    d.polygon([(70, 12), (CW - 70, 12), (CW - 12, 70), (CW - 12, CH - 156), (CW // 2, CH - 14), (12, CH - 156), (12, 70)],
              outline=(255, 255, 255, 200), width=5)
    av = avatar(p); m2 = Image.new('L', av.size, 0); ImageDraw.Draw(m2).rectangle([0, 0, av.width, 478 - 100], fill=255)
    im.alpha_composite(Image.composite(av, Image.new('RGBA', av.size, (0, 0, 0, 0)), m2), (CW // 2 - av.width // 2 + 40, 100))
    d.text((70, 110), str(p['r']), font=font('Inter Black', 110), fill=ink, anchor='lm')
    d.text((74, 200), p['pos'], font=font('Inter Black', 56), fill=ink, anchor='lm')
    im.alpha_composite(emoji(p['flag'], 84), (70, 245))
    d.line([(60, 485), (CW - 60, 485)], fill=ink, width=3)
    d.text((CW // 2, 535), p['name'], font=font('Inter Black', fit(p['name'], CW - 90, 66)), fill=ink, anchor='mm')
    d.line([(60, 585), (CW - 60, 585)], fill=ink, width=3)
    labels = ['SPD', 'SHT', 'PAS', 'DRB', 'DEF', 'PHY']
    for k, (lab, v) in enumerate(zip(labels, p['stats'])):
        x = 110 + (k // 3) * 220; y = 625 + (k % 3) * 52
        d.text((x, y), str(v), font=font('Inter Black', 40), fill=ink, anchor='lm')
        d.text((x + 70, y), lab, font=font('Inter Black', 34), fill=ink, anchor='lm')
    if p['hero']:
        d.text((CW - 70, 110), '★', font=font('Inter Black', 70), fill=acc, anchor='mm')
    return im
CARDS = [PC.card_img(p) for p in PLAYERS]

def shadowed(base, layer, xy, blur=18, off=(10, 16), alpha=160):
    pad = blur * 3; a = layer.split()[3].point(lambda v: alpha if v > 10 else 0)
    big = Image.new('L', (layer.width + 2 * pad, layer.height + 2 * pad), 0); big.paste(a, (pad, pad))
    sh = Image.new('RGBA', big.size, (0, 0, 0, 0)); sh.putalpha(big.filter(ImageFilter.GaussianBlur(blur)))
    base.alpha_composite(sh, (int(xy[0] + off[0] - pad), int(xy[1] + off[1] - pad))); base.alpha_composite(layer, (int(xy[0]), int(xy[1])))

def scaled(im, s, rot=0):
    s = max(0.02, s); out = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.LANCZOS)
    return out.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else out

def rays(c, u, cx=W // 2, cy=880):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(18):
        a0 = k * 2 * math.pi / 18 + u * 0.6
        d.polygon([(cx, cy), (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)), (cx + 1600 * math.cos(a0 + 0.12), cy + 1600 * math.sin(a0 + 0.12))],
                  fill=c + (70,))
    return im.filter(ImageFilter.GaussianBlur(6))

CONF = [(rnd.random() * W, -rnd.random() * 600, rnd.uniform(-60, 60), rnd.uniform(500, 900), rnd.choice([(255, 220, 60), (255, 90, 170), (90, 200, 255), (255, 255, 255)]))
        for _ in range(90)]
def confetti(d, u):
    for x, y, vx, vy, c in CONF:
        X, Y = x + vx * u, y + vy * u + 300 * u * u
        if 0 <= Y <= H: d.rectangle([X, Y, X + 14, Y + 22], fill=c + (255,))

PACK_X = [80, 400, 720]; PACK_Y = 840

def title_bar(d, s, col=(255, 255, 255), y=230, size=104):
    text(d, (W // 2, y), s, fit(s, W - 80, size), col, sw=8)

# ---------------------------------------------------------------- frames
def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    if t < INTRO:
        title_bar(d, 'PICK A PACK!', (255, 230, 80))
        text(d, (W // 2, 340), 'Remember your number 👇'.replace(' 👇', ''), 54, (255, 255, 255), sw=5)
        for i in range(3):
            bob = math.sin(t * 3 + i * 1.3) * 18; u = min(1, max(0, (t - i * 0.15) / 0.5))
            pk = scaled(shine(PACKS[i], (t * 0.5 + i * 0.3) % 1), 0.2 + 0.8 * ease_out_back(u))
            shadowed(im, pk, (PACK_X[i] + (280 - pk.width) / 2, PACK_Y + bob + (430 - pk.height) / 2))
        n = 3 - int((t - 0.6) / 1.0) if t > 0.6 else 3
        d = ImageDraw.Draw(im)
        if t > 0.6: text(d, (W // 2, 1440), str(max(1, n)), 150, (255, 255, 255), sw=10)
        return stamp(im)
    if t >= END3:
        u = t - END3
        title_bar(d, 'WHICH PACK', (255, 255, 255), y=200)
        title_bar(d, 'DID YOU PICK?', (255, 230, 80), y=310)
        for i in range(3):
            k = min(1, max(0, (u - i * 0.12) / 0.45)); c = scaled(CARDS[i], 0.58 * ease_out_back(k) + 0.01)
            x = 30 + i * 345 + (CW * 0.58 - c.width) / 2; y = 760 + (CH * 0.58 - c.height) / 2
            shadowed(im, c, (x, y), blur=12)
            d = ImageDraw.Draw(im)
            text(d, (30 + i * 345 + CW * 0.29, 700), str(i + 1), 80, (255, 255, 255), sw=7)
        d = ImageDraw.Draw(im)
        text(d, (W // 2, 1400), 'Comment 1, 2 or 3', 70, (255, 255, 255), sw=6)
        if u > 1.2:
            d.rounded_rectangle([90, 1450, W - 90, 1550], 40, fill=(230, 40, 70, 255), outline=(10, 10, 30, 255), width=5)
            text(d, (W // 2, 1500), 'FULL DREAM TEAM VIDEO ON OUR CHANNEL', fit('FULL DREAM TEAM VIDEO ON OUR CHANNEL', W - 240, 46), (255, 255, 255), sw=4)
        return stamp(im)
    i = max(k for k in range(3) if t >= START[k]); u = t - START[i]; p = PLAYERS[i]
    title_bar(d, f'PACK {i + 1}', (255, 255, 255), y=230)
    col = (255, 120, 220) if p['hero'] else (255, 210, 90)
    if u < 1.4:   # pack flies to centre and shakes
        k = ease_in_out(min(1, u / 0.6)); sh = (u - 0.6) / 0.8 if u > 0.6 else 0
        x0 = PACK_X[i] + 140; cx = x0 + (W / 2 - x0) * k
        jit = math.sin(u * 70) * 16 * sh
        pk = scaled(shine(PACKS[i], u / 1.4), 1 + 0.5 * k, rot=jit * 0.4)
        shadowed(im, pk, (cx - pk.width / 2 + jit, 880 - pk.height / 2))
        return stamp(im)
    v = u - 1.4
    im.alpha_composite(rays(col, u))
    d = ImageDraw.Draw(im)
    if v < 0.25:   # flash
        fl = Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - v / 0.25)))); im.alpha_composite(fl); return stamp(im)
    steps = (1.1, 1.0, 1.1) if p['hero'] else (0.55, 0.55, 0.55)
    s1, s2, s3 = 0.25 + steps[0], 0.25 + steps[0] + steps[1], 0.25 + sum(steps)
    if v < s1:
        k = min(1, (v - 0.25) / 0.3); f = scaled(emoji(p['flag'], 300), ease_out_back(k)); im.alpha_composite(f, (int(W / 2 - f.width / 2), int(880 - f.height / 2)))
        return stamp(im)
    if v < s2:
        k = min(1, (v - s1) / 0.3); text(d, (W // 2, 880), p['pos'], int(80 + 160 * ease_out_back(k)), (255, 255, 255), sw=12)
        return stamp(im)
    if v < s3:
        k = min(1, (v - s2) / 0.3); text(d, (W // 2, 880), str(p['r']), int(80 + 240 * ease_out_back(k)), col, sw=14)
        if p['hero']: text(d, (W // 2, 1180), 'WALKOUT!', 90, (255, 255, 255), sw=8)
        return stamp(im)
    k = min(1, (v - s3) / 0.45)
    if p['hero']: confetti(d, v - s3)
    c = scaled(CARDS[i], 0.3 + 0.82 * ease_out_back(k))
    shadowed(im, c, (W / 2 - c.width / 2, 900 - c.height / 2))
    return stamp(im)

if '--preview' in sys.argv:
    for tt in (1.5, INTRO + 1.0, INTRO + 2.2, INTRO + 3.0, INTRO + 6.0, START[2] + 5, T - 1):
        frame(tt).convert('RGB').save(f'{OUT}.{tt:.1f}.jpg', quality=85)
    print(PLAYERS); sys.exit()

# ---------------------------------------------------------------- audio
def crowd(dur, g=0.5):
    n = int(dur * SR); x = np.cumsum(np.random.default_rng(5).normal(0, 1, n)); x -= np.convolve(x, np.ones(400) / 400, 'same')
    env = np.minimum(1, np.arange(n) / (0.4 * SR)) * np.minimum(1, (n - np.arange(n)) / (1.2 * SR))
    return (g * x / np.abs(x).max() * env).astype(np.float32)

au = Audio(T)
au.music_bed(T - 1.0, intense_from=INTRO, bpm=118)
au.say(0.2, 'Pick a pack! One, two, or three?')
for i, p in enumerate(PLAYERS):
    a = START[i]
    au.say(a + 0.1, ['Pack one.', 'Pack two.', 'Pack three.'][i])
    for k in range(8): au.sfx_at(a + 0.6 + k * 0.1, tick())
    au.sfx_at(a + 1.4, whoosh(0.5, 0.5)); au.sfx_at(a + 1.4, chime(0.8))
    steps = (1.1, 1.0, 1.1) if p['hero'] else (0.55, 0.55, 0.55)
    b = a + 1.4 + 0.25
    for st in steps: au.sfx_at(b, heartbeat(0.6) if p['hero'] else pop(0.3)); b += st
    au.sfx_at(b, chime(1.2))
    if p['hero']:
        au.sfx_at(a + 1.6, crowd(DUR[i] - 1.8, 0.35)); au.say(b - steps[2] + 0.2, "It's a walkout!")
au.say(END3 + 0.3, 'Which pack did you pick? Comment one, two, or three!')

wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,alimiter=limit=0.6:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print('packs', OUT, round(T, 1), 's', [(p['name'], p['r']) for p in PLAYERS])
