"""Shared art for the Box Pop football pack videos (quiz/packs.py Shorts, quiz/packs_long.py long video).
Our own card design: name, nation flag, position, OUR rating and six stats, a cartoon avatar in national-team colours.
No photos, no club badges, no game/brand art. Ratings are ours (an opinion), not any game's."""
import os, sys, math, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'channel2'))
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from bwlkit import font, emoji

# name, flag, position, our rating
DB = [
    # goalkeepers
    ('ALISSON', '🇧🇷', 'GK', 89), ('COURTOIS', '🇧🇪', 'GK', 89), ('DONNARUMMA', '🇮🇹', 'GK', 89), ('MAIGNAN', '🇫🇷', 'GK', 87),
    ('OBLAK', '🇸🇮', 'GK', 87), ('EDERSON', '🇧🇷', 'GK', 86), ('TER STEGEN', '🇩🇪', 'GK', 86), ('MAMARDASHVILI', '🇬🇪', 'GK', 84),
    ('UĞURCAN ÇAKIR', '🇹🇷', 'GK', 82), ('DIOGO COSTA', '🇵🇹', 'GK', 85),
    # full backs
    ('HAKIMI', '🇲🇦', 'RB', 87), ('ALEXANDER-ARNOLD', '🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f', 'RB', 86),
    ('KOUNDÉ', '🇫🇷', 'RB', 85), ('FRIMPONG', '🇳🇱', 'RB', 84), ('THEO', '🇫🇷', 'LB', 85), ('NUNO MENDES', '🇵🇹', 'LB', 86),
    ('DAVIES', '🇨🇦', 'LB', 84), ('CUCURELLA', '🇪🇸', 'LB', 84), ('FERDİ KADIOĞLU', '🇹🇷', 'LB', 82), ('GRIMALDO', '🇪🇸', 'LB', 84),
    # centre backs
    ('VAN DIJK', '🇳🇱', 'CB', 89), ('SALIBA', '🇫🇷', 'CB', 88), ('RÚBEN DIAS', '🇵🇹', 'CB', 88), ('RÜDIGER', '🇩🇪', 'CB', 87),
    ('MARQUINHOS', '🇧🇷', 'CB', 86), ('BASTONI', '🇮🇹', 'CB', 87), ('GVARDIOL', '🇭🇷', 'CB', 86), ('KIM MIN-JAE', '🇰🇷', 'CB', 85),
    ('ARAÚJO', '🇺🇾', 'CB', 85), ('MERİH DEMİRAL', '🇹🇷', 'CB', 82),
    # midfield
    ('RODRI', '🇪🇸', 'CM', 91), ('PEDRI', '🇪🇸', 'CM', 88), ('VALVERDE', '🇺🇾', 'CM', 88), ('DE BRUYNE', '🇧🇪', 'CM', 87),
    ('KIMMICH', '🇩🇪', 'CM', 87), ('BARELLA', '🇮🇹', 'CM', 86), ('MODRIĆ', '🇭🇷', 'CM', 84), ('ÇALHANOĞLU', '🇹🇷', 'CM', 85),
    ('BRUNO FERNANDES', '🇵🇹', 'CM', 87), ('VITINHA', '🇵🇹', 'CM', 88),
    ('BELLINGHAM', '🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f', 'CAM', 90), ('MUSIALA', '🇩🇪', 'CAM', 88),
    ('WIRTZ', '🇩🇪', 'CAM', 88), ('ØDEGAARD', '🇳🇴', 'CAM', 87), ('ARDA GÜLER', '🇹🇷', 'CAM', 86), ('OLMO', '🇪🇸', 'CAM', 85),
    # wingers
    ('YAMAL', '🇪🇸', 'RW', 95), ('SALAH', '🇪🇬', 'RW', 94), ('MESSI', '🇦🇷', 'RW', 90), ('SAKA', '🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f', 'RW', 88),
    ('DEMBÉLÉ', '🇫🇷', 'RW', 91), ('KUBO', '🇯🇵', 'RW', 84), ('VINÍCIUS JR', '🇧🇷', 'LW', 94), ('KVARATSKHELIA', '🇬🇪', 'LW', 87),
    ('LEÃO', '🇵🇹', 'LW', 86), ('SON', '🇰🇷', 'LW', 85), ('NICO WILLIAMS', '🇪🇸', 'LW', 86), ('KENAN YILDIZ', '🇹🇷', 'LW', 85),
    ('RAPHINHA', '🇧🇷', 'LW', 90), ('DOKU', '🇧🇪', 'LW', 84),
    # strikers
    ('MBAPPÉ', '🇫🇷', 'ST', 96), ('HAALAND', '🇳🇴', 'ST', 95), ('KANE', '🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f', 'ST', 92),
    ('LEWANDOWSKI', '🇵🇱', 'ST', 86), ('LAUTARO', '🇦🇷', 'ST', 89), ('OSIMHEN', '🇳🇬', 'ST', 87), ('ISAK', '🇸🇪', 'ST', 88),
    ('GYÖKERES', '🇸🇪', 'ST', 87), ('RONALDO', '🇵🇹', 'ST', 85),
]
ENG = '🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f'
KITS = {'🇫🇷': ((20, 40, 120), (255, 255, 255)), '🇳🇴': ((200, 20, 45), (255, 255, 255)), '🇪🇸': ((200, 15, 35), (255, 200, 0)),
        '🇧🇷': ((255, 220, 0), (0, 140, 60)), '🇪🇬': ((200, 20, 40), (255, 255, 255)), '🇹🇷': ((220, 15, 30), (255, 255, 255)),
        '🇯🇵': ((20, 45, 140), (255, 255, 255)), '🇰🇷': ((215, 20, 40), (20, 20, 30)), '🇩🇪': ((245, 245, 245), (20, 20, 20)),
        '🇳🇱': ((255, 110, 0), (20, 20, 30)), '🇵🇱': ((245, 245, 245), (210, 20, 50)), '🇭🇷': ((220, 30, 40), (255, 255, 255)),
        '🇬🇪': ((245, 245, 245), (215, 20, 40)), '🇧🇪': ((200, 20, 30), (255, 210, 0)), '🇮🇹': ((20, 80, 180), (255, 255, 255)),
        '🇵🇹': ((190, 15, 40), (0, 110, 50)), '🇦🇷': ((120, 180, 230), (255, 255, 255)), '🇺🇾': ((110, 170, 225), (20, 20, 30)),
        '🇲🇦': ((190, 20, 40), (0, 110, 60)), '🇨🇦': ((215, 20, 40), (255, 255, 255)), '🇸🇪': ((255, 210, 0), (0, 80, 160)),
        '🇳🇬': ((0, 135, 80), (255, 255, 255)), '🇸🇮': ((245, 245, 245), (0, 120, 70)), ENG: ((245, 245, 245), (20, 30, 90))}
SKINS = [(255, 219, 172), (241, 194, 125), (224, 172, 105), (198, 134, 66), (141, 85, 36), (110, 66, 30)]
HAIRS = [(30, 22, 18), (60, 40, 25), (110, 70, 35), (200, 160, 90), (20, 20, 20)]
NUM = {'GK': 1, 'RB': 2, 'LB': 3, 'CB': 4, 'CM': 8, 'CAM': 10, 'RW': 7, 'LW': 11, 'ST': 9}


def player(name, flag, pos, r, rnd):
    return dict(name=name, flag=flag, pos=pos, r=r, hero=r >= 90,
                stats=[max(40, min(99, r + rnd.randint(-14, 6))) for _ in range(6)])


def text(d, xy, s, size, fill, anchor='mm', sw=None, stroke=(10, 10, 30)):
    d.text(xy, s, font=font('Inter Black', size), fill=fill, anchor=anchor, stroke_width=sw if sw is not None else max(3, size // 14), stroke_fill=stroke)


def fit(s, maxw, size):
    while size > 20 and ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=font('Inter Black', size)) > maxw: size -= 2
    return size


def vgrad(w, h, top, bot):
    a = np.linspace(0, 1, h)[:, None, None]
    g = np.array(top, np.float32) * (1 - a) + np.array(bot, np.float32) * a
    return Image.fromarray(np.repeat(g, w, 1).astype(np.uint8)).convert('RGBA')


def stadium_bg(W, H, pitch_from=0.80):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array([8, 14, 34], np.float32)
    g = np.exp(-(((xx - W / 2) / (0.65 * W)) ** 2 + ((yy - H * 0.45) / (0.47 * H)) ** 2))[..., None]
    img += np.array([30, 90, 70], np.float32) * g
    for cx, a0 in ((-0.1 * W, 1.1 if H > W else 0.6), (1.1 * W, 2.04 if H > W else 2.54)):
        ang = np.arctan2(yy + 0.1 * H, xx - cx)
        img += 60 * (np.exp(-((ang - a0) / 0.09) ** 2) * np.clip(1 - yy / H, 0, 1))[..., None]
    pitch = (yy > H * pitch_from)[..., None]
    img = np.where(pitch, np.array([22, 92, 48], np.float32) + 18 * ((xx // 90) % 2)[..., None], img)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    ImageDraw.Draw(im).line([(0, int(H * pitch_from)), (W, int(H * pitch_from))], fill=(230, 255, 235, 255), width=6)
    return im


PACK_COL = [((255, 205, 70), (190, 110, 20)), ((90, 200, 255), (20, 70, 190)), ((255, 90, 170), (110, 20, 160))]


def pack_img(i, w=280, h=430):
    top, bot = PACK_COL[i]
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 30, fill=255); im.paste(vgrad(w, h, top, bot), (0, 0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 30, outline=(255, 255, 255, 230), width=6)
    for k in range(0, w, 22):
        d.line([(k, 0), (k - 10, 18)], fill=(255, 255, 255, 120), width=3); d.line([(k, h - 1), (k - 10, h - 19)], fill=(255, 255, 255, 120), width=3)
    im.alpha_composite(emoji('⚽', int(w * 0.43)), ((w - int(w * 0.43)) // 2, int(h * 0.16)))
    text(d, (w // 2, int(h * 0.63)), str(i + 1), int(w * 0.43), (255, 255, 255), sw=8)
    text(d, (w // 2, int(h * 0.865)), 'PACK', int(w * 0.165), (255, 255, 255), sw=5)
    return im


def shine(im, u):
    w, h = im.size; g = Image.new('L', (w, h), 0); d = ImageDraw.Draw(g)
    x = -w + u * 3 * w; d.polygon([(x, 0), (x + 60, 0), (x + 60 - h * 0.5, h), (x - h * 0.5, h)], fill=110)
    g = Image.composite(g, Image.new('L', (w, h), 0), im.split()[3])
    out = im.copy(); out.alpha_composite(Image.merge('RGBA', (Image.new('L', (w, h), 255),) * 3 + (g,))); return out


def avatar(p, w=360, h=380):
    hsh = int(hashlib.md5(p['name'].encode()).hexdigest(), 16)
    skin, hair, style = SKINS[hsh % 6], HAIRS[(hsh // 7) % 5], (hsh // 11) % 4
    kit, trim = KITS.get(p['flag'], ((40, 40, 160), (255, 255, 255)))
    if p['pos'] == 'GK': kit, trim = (40, 200, 120), (20, 20, 30)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w // 2; dark = tuple(max(0, c - 40) for c in skin)
    d.rounded_rectangle([cx - 165, 255, cx + 165, h + 60], 70, fill=kit + (255,), outline=(0, 0, 0, 60), width=4)
    d.polygon([(cx - 48, 255), (cx + 48, 255), (cx, 312)], fill=trim + (255,))
    d.polygon([(cx - 30, 255), (cx + 30, 255), (cx, 292)], fill=skin + (255,))
    d.line([(cx - 165, 330), (cx - 120, 300)], fill=trim + (255,), width=10); d.line([(cx + 165, 330), (cx + 120, 300)], fill=trim + (255,), width=10)
    d.text((cx + 90, 330), str(NUM.get(p['pos'], 5)), font=font('Inter Black', 44), fill=trim + (255,), anchor='mm')
    d.rectangle([cx - 28, 205, cx + 28, 262], fill=dark + (255,))
    d.ellipse([cx - 100, 108, cx - 70, 158], fill=skin + (255,)); d.ellipse([cx + 70, 108, cx + 100, 158], fill=skin + (255,))
    d.ellipse([cx - 82, 40, cx + 82, 232], fill=skin + (255,))
    if style == 0:   d.chord([cx - 86, 30, cx + 86, 150], 180, 360, fill=hair + (255,))
    elif style == 1: d.chord([cx - 84, 34, cx + 84, 130], 180, 360, fill=hair + (255,))
    elif style == 2:
        for k in range(9): d.ellipse([cx - 92 + k * 20, 18 + (k % 2) * 10, cx - 52 + k * 20, 70 + (k % 2) * 10], fill=hair + (255,))
        d.chord([cx - 86, 34, cx + 86, 140], 180, 360, fill=hair + (255,))
    else:
        d.chord([cx - 86, 30, cx + 86, 150], 180, 360, fill=hair + (255,)); d.ellipse([cx - 40, 8, cx + 70, 70], fill=hair + (255,))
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
    m = Image.new('L', (CW, CH), 0)
    ImageDraw.Draw(m).polygon([(70, 0), (CW - 70, 0), (CW, 70), (CW, CH - 150), (CW // 2, CH), (0, CH - 150), (0, 70)], fill=255)
    im.paste(vgrad(CW, CH, top, bot), (0, 0), m)
    d = ImageDraw.Draw(im)
    d.polygon([(70, 12), (CW - 70, 12), (CW - 12, 70), (CW - 12, CH - 156), (CW // 2, CH - 14), (12, CH - 156), (12, 70)], outline=(255, 255, 255, 200), width=5)
    av = avatar(p); m2 = Image.new('L', av.size, 0); ImageDraw.Draw(m2).rectangle([0, 0, av.width, 378], fill=255)
    im.alpha_composite(Image.composite(av, Image.new('RGBA', av.size, (0, 0, 0, 0)), m2), (CW // 2 - av.width // 2 + 40, 100))
    d.text((70, 110), str(p['r']), font=font('Inter Black', 110), fill=ink, anchor='lm')
    d.text((74, 200), p['pos'], font=font('Inter Black', 56), fill=ink, anchor='lm')
    im.alpha_composite(emoji(p['flag'], 84), (70, 245))
    d.line([(60, 485), (CW - 60, 485)], fill=ink, width=3)
    d.text((CW // 2, 535), p['name'], font=font('Inter Black', fit(p['name'], CW - 90, 66)), fill=ink, anchor='mm')
    d.line([(60, 585), (CW - 60, 585)], fill=ink, width=3)
    labels = ['DIV', 'HAN', 'KIC', 'REF', 'SPD', 'POS'] if p['pos'] == 'GK' else ['SPD', 'SHT', 'PAS', 'DRB', 'DEF', 'PHY']
    for k, (lab, v) in enumerate(zip(labels, p['stats'])):
        x = 110 + (k // 3) * 220; y = 625 + (k % 3) * 52
        d.text((x, y), str(v), font=font('Inter Black', 40), fill=ink, anchor='lm')
        d.text((x + 70, y), lab, font=font('Inter Black', 34), fill=ink, anchor='lm')
    if p['hero']: d.text((CW - 70, 110), '★', font=font('Inter Black', 70), fill=acc, anchor='mm')
    return im


def shadowed(base, layer, xy, blur=18, off=(10, 16), alpha=160):
    pad = blur * 3; a = layer.split()[3].point(lambda v: alpha if v > 10 else 0)
    big = Image.new('L', (layer.width + 2 * pad, layer.height + 2 * pad), 0); big.paste(a, (pad, pad))
    sh = Image.new('RGBA', big.size, (0, 0, 0, 0)); sh.putalpha(big.filter(ImageFilter.GaussianBlur(blur)))
    base.alpha_composite(sh, (int(xy[0] + off[0] - pad), int(xy[1] + off[1] - pad))); base.alpha_composite(layer, (int(xy[0]), int(xy[1])))


def scaled(im, s, rot=0):
    s = max(0.02, s); out = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.LANCZOS)
    return out.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else out
