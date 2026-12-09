#!/usr/bin/env python3
"""Brain Warp Lab long-form "levels" video (16:9): ONE puzzle type, 50 levels from Easy to Impossible.
Built after the long-form puzzle channels that grow fastest (single theme, difficulty ladder, level counter always
on screen, 10+ minutes). Full-screen landscape layout: the grid card on the left, level / difficulty / timer on the
right. Writes OUT.mp4, OUT.chapters.txt and OUT.thumb.jpg.
  python3 -I channel2/levels_long.py SEED OUT.mp4 [--xmas]"""
import sys, os, math, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import bwlkit
from bwlkit import font, emoji, split_emoji, logo, ease_out_back, ease_in_out, Audio, note, tone, chime, tick, heartbeat, whoosh, pop, SR

SEED, OUT = int(sys.argv[1]), sys.argv[2]
XMAS = '--xmas' in sys.argv
FOOD = '--food' in sys.argv
ANIM = '--animals' in sys.argv
SPORT = '--sports' in sys.argv
FACES = '--faces' in sys.argv
THEMED = FOOD or ANIM or XMAS or SPORT or FACES
W, H, FPS = 1920, 1080, 30
rnd = random.Random(SEED)

PAIRS = {
    'EASY':       ['❤️🧡', '🔵🟣', '🍊🍑', '📕📙', '⚽🏐', '🐻🐨', '🐮🐷', '🐟🐠', '🍓🍒', '🚗🚕', '🍏🍎', '🐝🐞', '🍋🍊', '🌕🌝'],
    'MEDIUM':     ['🍎🍅', '🦁🐯', '⭐🌟', '🌻🌼', '😴😪', '🐸🐢', '🍩🥯', '🐶🐕', '🌲🌳', '🙂🙃', '🐭🐹', '😆😂', '🙄😒'],
    'HARD':       ['😀😃', '😄😁', '😐😑', '🙈🙊', '😺😸', '😮😯', '😟🙁', '😊🙂', '😃😄', '🌙🌛', '😗😙', '😶😐', '😬😁'],
    'IMPOSSIBLE': ['🕐🕑', '🕒🕓', '🕔🕕', '🕖🕗', '🕘🕙', '🌒🌓', '🌔🌕', '🌖🌗', '🔉🔊', '↗️↘️', '↖️↙️', '🕛🕧', '🌘🌑'],
}
if XMAS:
    PAIRS = {
        'EASY':   ['🎅🎄', '🎁⛄', '🦌🍪', '🔔🧦', '❄️🔥', '⭐🎅', '🧤🍬', '🛷🎁', '🍪🎄', '🧣🔔', '☃️🦌', '🕯️🧦', '🍭⛄', '🎀🦌',
                   '🥛🎄', '🐧🎁', '🧸🔔', '🏂🎄', '🍾🍪', '🎶⛄'],
        'MEDIUM': ['🎅🤶', '🧦🧤', '🧣🧤', '🔔🎺', '🍬🍭', '❄️💧', '🍪🥠', '🦌🐐', '⭐✨', '🎉🎊', '🥂🍾', '🧁🍰', '🍷🥂', '⛷️🏂',
                   '🐧🦉', '🎈🎀', '🎵🎶', '❄️💠', '🛷⛸️', '🕯️🔦'],
        'HARD':   ['⛄☃️', '⭐🌟', '🔔🛎️', '🎁📦', '🍪🍘', '🎄🌳', '🤶👵', '🎅🧑', '🦌🐴', '🎆🎇', '🍰🎂', '🌨️🌩️', '💖💗', '🦃🐓',
                   '🏔️⛰️', '🌙🌛', '🎺🎷', '🎄🌲', '🌨️🌧️', '☕🍵'],
    }
if FOOD:
    PAIRS = {
        'EASY':   ['🍎🍌', '🍇🍊', '🍓🥝', '🍉🍍', '🥕🥦', '🍕🍔', '🍩🍪', '🌽🍆', '🍒🍋', '🥑🍑', '🧀🍫', '🍟🌭',
                   '🍦🍰', '🥥🍓', '🍞🍇', '🍿🍉', '🥐🥬', '🍭🥔', '🍤🍏', '🌮🫐'],
        'MEDIUM': ['🍊🍑', '🍋🍌', '🍏🍐', '🍓🍒', '🥦🥬', '🍔🥪', '🌮🌯', '🍰🎂', '🍦🍧', '🥟🥠', '🍙🍘', '🍝🍜',
                   '🥞🧇', '🥖🥐', '🥤🧋', '🍷🍸', '🍺🍻', '🥒🫑', '🧄🧅', '🍪🥠'],
        'HARD':   ['🍎🍅', '🍈🍏', '🫐🍇', '🍜🍲', '🍛🍲', '🍡🍢', '🍥🍘', '🍶🍵', '☕🍵', '🥃🥛', '🍹🍸', '🧃🥤',
                   '🍨🍧', '🥮🥧', '🍖🍗', '🥩🥓', '🌯🫔', '🥂🍷', '🌰🥔', '🥜🌰'],
    }
if ANIM:
    PAIRS = {
        'EASY':   ['🐶🐱', '🐭🐸', '🦊🐼', '🐻🐔', '🐷🐵', '🐙🦁', '🐢🐝', '🐬🦒', '🦋🐘', '🐧🦀', '🐴🐳', '🦉🐍',
                   '🐞🐟', '🦓🦜', '🐰🐙', '🦩🐊', '🐌🦈', '🦔🐠', '🐑🦖', '🐿️🦚'],
        'MEDIUM': ['🐶🐕', '🐱🐈', '🐭🐹', '🐰🐇', '🐮🐄', '🐷🐖', '🐵🙈', '🐔🐓', '🐦🐤', '🐻🐨', '🦁🐯', '🐺🦊',
                   '🐴🦄', '🐟🐠', '🐢🦎', '🐛🐜', '🦆🦢', '🐫🐪', '🐳🐋', '🐍🐉'],
        'HARD':   ['🐤🐥', '🐣🐤', '🙈🙉', '🙉🙊', '🐒🦍', '🦍🦧', '🐃🐂', '🐂🐄', '🐏🐐', '🐑🐏', '🐁🐀', '🐕🦮',
                   '🐊🦎', '🐆🐅', '🦏🦛', '🐬🐳', '🐜🪲', '🦗🦟', '🦢🕊️', '🐿️🦫'],
    }
if SPORT:
    PAIRS = {
        'EASY':   ['⚽🏆', '🏀🎾', '🏈🥊', '⚾🏓', '🎱🏹', '🥇🛹', '🏐🎳', '🎯⛳', '🏸🥋', '🛼🏅', '🏒🎣', '🤿🏀', '🥅🏉', '🏁🥌',
                   '🧢⚽', '👟🏆', '🥏🎯', '🎾🏁', '🛷🥇', '🏄⚾'],
        'MEDIUM': ['⚽⚾', '🥎🏐', '🚴🚵', '🏄🏊', '🏐🏀', '🏋️🤸', '🏂🏄', '⛸️🛼', '🤿🥽', '🥌🎳', '🥍🏑', '🛷🛶', '🎱🎳', '🎖️🏵️',
                   '🤸🤾', '🏹🎣', '🏟️🏛️', '🏋️🤼', '🎿⛷️', '⛳🏌️'],
        'HARD':   ['🥇🥉', '🥇🥈', '🥈🥉', '⚾🏐', '🏒🏑', '🏉🏈', '🏀🏉', '⚾🥎', '🎟️🎫', '⚽🏐', '🤽🏊', '🏊🚣', '🏄🚣', '⛷️🏂',
                   '🏁🚩', '🏀🏈', '🚴🏇', '🏅🎖️', '⛹️🤾', '👟🥾'],
    }
if FACES:
    PAIRS = {
        'EASY':   ['😀😡', '😂😭', '😍🤢', '😎😱', '🥶🥵', '🤡👻', '😴🤩', '🤠👽', '😇😈', '🥳😷', '🤓🤑', '😜😰', '🙂🤬', '😺🤖',
                   '🥸😵', '🤗😤', '😋💀', '🤥😳', '🤫🥴', '😏🤯'],
        'MEDIUM': ['😀😁', '😂🤣', '😍🥰', '😢😭', '😠😡', '😎🤓', '😴😪', '🤔🤨', '😱😨', '🙂😊', '😉😜', '😛😝', '🥶😰', '🤒🤕',
                   '😺😸', '😹😻', '🙄😒', '😤😠', '🤐😶', '😇🙂'],
        'HARD':   ['😀😃', '😄😁', '😐😑', '😮😯', '😟🙁', '😊🙂', '😃😄', '😗😙', '😶😐', '😬😁', '😚😙', '😞😔', '😣😖', '😓😥',
                   '😦😧', '☹️🙁', '😕😟', '😌😔', '😲😮', '😸😺'],
    }
TIERS = [('EASY', 6, 7.0, bwlkit.GREEN), ('MEDIUM', 8, 9.0, bwlkit.AMBER), ('HARD', 10, 11.0, bwlkit.RED), ('IMPOSSIBLE', 12, 13.0, (190, 90, 255))]
if THEMED: TIERS = [('EASY', 6, 7.0, bwlkit.GREEN), ('MEDIUM', 8, 9.0, bwlkit.AMBER), ('HARD', 10, 11.0, bwlkit.RED)]
INTRO, CARD_T, REVEAL, OUTRO = 7.0, 3.0, 1.8, 9.0
if THEMED: INTRO = 9.5
TITLE = 'ODD FACE OUT' if FACES else 'ODD SPORT OUT' if SPORT else 'ODD FOOD OUT' if FOOD else 'ODD ANIMAL OUT' if ANIM else 'FIND THE ODD EMOJI' if not XMAS else 'ODD XMAS OUT'

# ---------------------------------------------------------------- levels
levels = []
COUNT = {'EASY': 20, 'MEDIUM': 20, 'HARD': 20} if THEMED else {'EASY': 12, 'MEDIUM': 13, 'HARD': 13, 'IMPOSSIBLE': 12} if not XMAS else {'EASY': 10, 'MEDIUM': 10, 'HARD': 10, 'IMPOSSIBLE': 10}
for tier, n, play, col in TIERS:
    pairs = PAIRS[tier][:]; rnd.shuffle(pairs)
    for p in pairs[:COUNT[tier]]:
        a, b = split_emoji(p)
        if rnd.random() < 0.5: a, b = b, a
        levels.append(dict(tier=tier, n=n, play=play, col=col, a=a, b=b, odd=(rnd.randrange(n), rnd.randrange(n))))
NL = len(levels)

# every pair must really differ on screen (no two glyphs that render the same)
for lv in levels:
    ga, gb = (np.asarray(emoji(e, 64).convert('RGBA'), np.float32) for e in (lv['a'], lv['b']))
    assert np.abs(ga - gb).mean() > 2.0, f"pair {lv['a']}{lv['b']} renders identically"

# ---------------------------------------------------------------- static layers
CARD = (90, 70, 1030, 1010); GX0, GY0, GS = CARD[0] + 40, CARD[1] + 40, CARD[2] - CARD[0] - 80
PX = 1475                                                     # right panel centre
TCX, TCY, TR = PX, 720, 110                                   # timer

def bg_image():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top, bot = np.array([18, 10, 44], np.float32), np.array([44, 16, 78], np.float32)
    img = top + (bot - top) * (yy / H)[..., None]
    for cx, cy, r, c in ((0.15, 0.2, 0.45, (110, 50, 210)), (0.85, 0.75, 0.5, (20, 150, 170)), (0.7, 0.1, 0.35, (200, 50, 160))):
        g = np.exp(-(((xx / W - cx) / r) ** 2 + ((yy / H - cy) / (r * W / H)) ** 2))[..., None]
        img += np.array(c, np.float32) * 0.4 * g
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    if XMAS:
        d = ImageDraw.Draw(im); r_ = random.Random(7)
        for _ in range(160):
            x, y, s = r_.random() * W, r_.random() * H, 2 + r_.random() * 4
            d.ellipse([x - s, y - s, x + s, y + s], fill=(235, 240, 255, 255))
    return im
BG = bg_image()

def card_layer():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([CARD[0], CARD[1] + 18, CARD[2], CARD[3] + 18], 48, fill=150)
    im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(26)))
    ImageDraw.Draw(im).rounded_rectangle(CARD, 48, fill=bwlkit.CARD_FILL)
    return im
CARDL = card_layer()

def cell_center(n, r, c):
    cs = GS / n; return GX0 + (c + 0.5) * cs, GY0 + (r + 0.5) * cs

def pill(d, text, cx, cy, fill, size=44, ink=(20, 12, 40)):
    f = font('Inter Black', size); w = d.textlength(text, font=f)
    d.rounded_rectangle([cx - w / 2 - 34, cy - 36, cx + w / 2 + 34, cy + 36], 36, fill=fill)
    d.text((cx, cy + 1), text, font=f, fill=ink, anchor='mm')

def panel(d, i, lv):
    d.text((PX, 105), 'BRAIN WARP LAB', font=font('Inter Display SemiBold', 34), fill=(200, 190, 255), anchor='mm')
    d.text((PX, 190), TITLE, font=font('Inter Black', 58), fill=(255, 255, 255), anchor='mm')
    d.text((PX, 360), f'LEVEL {i + 1}', font=font('Inter Black', 124), fill=(255, 255, 255), anchor='mm')
    d.text((PX, 455), f'of {NL}', font=font('Inter Display SemiBold', 40), fill=(200, 190, 255), anchor='mm')
    pill(d, lv['tier'], PX, 545, lv['col'])
    # progress bar
    x0, x1, y = PX - 300, PX + 300, 930
    d.rounded_rectangle([x0, y - 9, x1, y + 9], 9, fill=(60, 40, 110))
    d.rounded_rectangle([x0, y - 9, x0 + (x1 - x0) * (i + 1) / NL, y + 9], 9, fill=lv['col'])
    d.text((PX, 985), 'keep score  ·  comment how far you got', font=font('Inter Display SemiBold', 32), fill=(200, 190, 255), anchor='mm')

def grid_layer(lv, dim=1.0, skip_odd=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); n = lv['n']; s = int(GS / n * 0.8)
    ga, gb = emoji(lv['a'], s), emoji(lv['b'], s)
    if dim < 1: ga = ga.copy(); ga.putalpha(ga.getchannel('A').point(lambda v: int(v * dim)))
    for r in range(n):
        for c in range(n):
            odd = (r, c) == lv['odd']
            if odd and skip_odd: continue
            g = gb if odd else ga; cx, cy = cell_center(n, r, c)
            im.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
    return im

def play_base(i, lv):
    im = BG.copy(); im.alpha_composite(CARDL); im.alpha_composite(grid_layer(lv)); panel(ImageDraw.Draw(im), i, lv)
    return np.asarray(im.convert('RGB')).copy()

def reveal_base(i, lv):
    im = BG.copy(); im.alpha_composite(CARDL); im.alpha_composite(grid_layer(lv, dim=0.18, skip_odd=True)); d = ImageDraw.Draw(im)
    panel(d, i, lv)
    d.text((TCX, TCY), 'FOUND IT?', font=font('Inter Black', 80), fill=lv['col'], anchor='mm')
    return np.asarray(im.convert('RGB')).copy()

def text_card(lines, sub=None, col=(255, 255, 255)):
    im = BG.copy(); d = ImageDraw.Draw(im)
    d.text((W // 2, 150), 'BRAIN WARP LAB', font=font('Inter Display SemiBold', 38), fill=(200, 190, 255), anchor='mm')
    total = sum(sz for _, sz, _ in lines) * 1.12; y = 470 - total / 2
    for k, (txt, size, c) in enumerate(lines):
        y += size * 0.56
        d.text((W // 2 + 5, y + 5), txt, font=font('Inter Black', size), fill=(0, 0, 0), anchor='mm')
        d.text((W // 2, y), txt, font=font('Inter Black', size), fill=c, anchor='mm'); y += size * 0.56
    if sub: d.text((W // 2, y + 60), sub, font=font('Inter Display SemiBold', 46), fill=bwlkit.ACCENT, anchor='mm')
    lg = logo(200); im.alpha_composite(lg, (W // 2 - 100, 830))
    return np.asarray(im.convert('RGB')).copy()

# ---------------------------------------------------------------- timeline
segs, t = [], 0.0
segs.append(('intro', t, t + INTRO, None)); t += INTRO
chapters = [(0.0, 'Intro')]
for i, lv in enumerate(levels):
    if i == 0 or lv['tier'] != levels[i - 1]['tier']:
        chapters.append((t, f"{lv['tier'].title()} (levels {i + 1}-{max(k for k in range(NL) if levels[k]['tier'] == lv['tier']) + 1})"))
        segs.append(('tier', t, t + CARD_T, i)); t += CARD_T
    segs.append(('play', t, t + lv['play'], i)); t += lv['play']
    segs.append(('reveal', t, t + REVEAL, i)); t += REVEAL
chapters.append((t, 'Your score'))
segs.append(('outro', t, t + OUTRO, None)); T = t + OUTRO

INTRO_IMG = text_card([(TITLE, 120, (255, 255, 255)), (f'{NL} LEVELS', 150, bwlkit.YEL), ('EASY  →  HARD' if THEMED else 'EASY  →  IMPOSSIBLE', 70, bwlkit.ACCENT)])
NEXT = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--next=')), None)
OUTRO_IMG = (text_card([('HOW FAR DID YOU GET?', 92, (255, 255, 255)), ('NEXT WEEK', 72, bwlkit.ACCENT), (NEXT, 130, bwlkit.YEL)],
                       sub="Comment your level  ·  subscribe so you don't miss it") if NEXT else
             text_card([('HOW FAR', 140, (255, 255, 255)), ('DID YOU GET?', 140, bwlkit.YEL)], sub='Comment your level  ·  subscribe for a new challenge every week'))
TIER_IMG = {i: text_card([(f'LEVEL {i + 1}', 90, (255, 255, 255)), (levels[i]['tier'], 190, levels[i]['col'])],
                         sub={'EASY': 'warm up your eyes', 'MEDIUM': 'it gets harder', 'HARD': 'only sharp eyes from here',
                              'IMPOSSIBLE': 'good luck…'}[levels[i]['tier']]) for k, a, b, i in segs if k == 'tier'}

_cache = {}
def base(kind, i):
    key = (kind, i)
    if key not in _cache:
        _cache.clear(); _cache[key] = play_base(i, levels[i]) if kind == 'play' else reveal_base(i, levels[i])
    return _cache[key]

def draw_timer(fr, frac, left, col, t):
    box = (TCX - 170, TCY - 170, TCX + 170, TCY + 170)
    im = Image.fromarray(fr[box[1]:box[3], box[0]:box[2]]); d = ImageDraw.Draw(im)
    pulse = 1 + (0.08 * max(0, math.sin((t % 1) * math.pi)) if left <= 3 else 0); r = TR * pulse; c = 170
    d.ellipse([c - r, c - r, c + r, c + r], fill=(24, 14, 50))
    d.arc([c - r, c - r, c + r, c + r], -90, -90 + 360 * frac, fill=col, width=16)
    d.text((c, c + 3), str(left), font=font('Inter Black', int(96 * pulse)), fill=col, anchor='mm')
    fr[box[1]:box[3], box[0]:box[2]] = np.asarray(im)

def draw_reveal(fr, lv, u):
    n = lv['n']; cx, cy = cell_center(n, *lv['odd']); cs = GS / n; R = int(cs * 0.95) + 30
    box = [int(cx - R - 20), int(cy - R - 20), int(cx + R + 20), int(cy + R + 20)]
    box = [max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3])]
    im = Image.fromarray(fr[box[1]:box[3], box[0]:box[2]]).convert('RGBA'); d = ImageDraw.Draw(im)
    lx, ly = cx - box[0], cy - box[1]
    k = 1 + 0.6 * ease_out_back(u * 3); g = emoji(lv['b'], int(cs * 0.8 * k))
    im.alpha_composite(g, (int(lx - g.width / 2), int(ly - g.height / 2)))
    rr = cs * 0.62 * k; ang = 360 * ease_in_out(u * 2.5)
    for wdt, a in ((14, 110), (7, 255)):
        d.arc([lx - rr, ly - rr, lx + rr, ly + rr], -90, -90 + ang, fill=bwlkit.MAGENTA + (a,), width=wdt)
    fr[box[1]:box[3], box[0]:box[2]] = np.asarray(im.convert('RGB'))

def frame(t):
    kind, a, b, i = next(s for s in segs if s[1] <= t < s[2] or s is segs[-1])
    if kind == 'intro': return INTRO_IMG
    if kind == 'outro': return OUTRO_IMG
    if kind == 'tier': return TIER_IMG[i]
    lv = levels[i]; fr = base(kind, i).copy(); u = (t - a) / (b - a)
    if kind == 'play':
        left = max(1, math.ceil(b - t)); draw_timer(fr, 1 - u, left, lv['col'] if left > 3 else bwlkit.RED, t)
    else:
        draw_reveal(fr, lv, u)
    return fr

if '--preview' in sys.argv:          # sample frames only (layout check), no audio/encode
    for k, tt in enumerate((1.0, segs[1][1] + 1, segs[2][1] + 3, segs[3][1] + 0.9, [s for s in segs if s[0] == 'play' and levels[s[3]]['tier'] == TIERS[-1][0]][0][1] + 5, T - 2)):
        Image.fromarray(np.asarray(frame(tt))).save(f'{OUT}.p{k}.jpg', quality=80)
    print('preview', round(T, 1), 's', NL, 'levels'); sys.exit()

# ---------------------------------------------------------------- audio
INTRO_LINE = ("Sixty levels of faces." if FACES else "Sixty levels of animals." if ANIM else "Sixty Christmas levels." if XMAS else "Sixty levels of sports." if SPORT else "Sixty levels of food.") + " One of them is different every time. Find it before the timer runs out, keep your score, and tell us how far you got!"

au = Audio(T)
au.music_bed(T - OUTRO + 0.5, intense_from=None, bpm=104)
au.say(0.3, INTRO_LINE if THEMED else f"{NL} levels. Find the odd emoji before the time runs out. Keep your score, and tell us in the comments how far you got!", speed=1.08)
for kind, a, b, i in segs:
    if kind == 'tier':
        au.sfx_at(a, whoosh(0.5, 0.35))
        au.say(a + 0.3, {'EASY': 'Easy levels. Warm up your eyes.', 'MEDIUM': f'Level {i + 1}. Medium. It gets harder.',
                         'HARD': f'Level {i + 1}. Hard. Only sharp eyes from here.', 'IMPOSSIBLE': f'Level {i + 1}. Impossible. Good luck!'}[levels[i]['tier']], speed=1.08)
    elif kind == 'play':
        au.sfx_at(a, pop(0.15))
        for s_ in range(1, int(b - a)):
            au.sfx_at(a + s_, heartbeat(0.45) if (b - a) - s_ <= 3 else tick())
    elif kind == 'reveal':
        au.sfx_at(a, chime(0.9))
    elif kind == 'outro':
        au.say(a + 0.3, 'How far did you get? Comment your level, and subscribe for a new challenge every week!', speed=1.08)

wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,lowpass=f=15500,alimiter=limit=0.6:attack=0.5:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-g', '60',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for k in range(int(T * FPS)):
    enc.stdin.write(np.ascontiguousarray(frame(k / FPS)).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)

with open(OUT + '.chapters.txt', 'w') as f:
    for ts, name in chapters: f.write(f'{int(ts // 60)}:{int(ts % 60):02d} {name}\n')

# thumbnail 1280x720: a hard grid with a "?" ring (answer not given away), big level count
th = BG.copy().resize((1280, 720)); d = ImageDraw.Draw(th)
d.rounded_rectangle([40, 40, 680, 680], 36, fill=bwlkit.CARD_FILL)
lv = next(l for l in levels if l['tier'] == 'MEDIUM'); n = 7; cs = 600 / n; s = int(cs * 0.82)
oddp = (2, 4)
for r in range(n):
    for c in range(n):
        g = emoji(lv['b'] if (r, c) == oddp else lv['a'], s); th.alpha_composite(g, (int(70 + (c + .5) * cs - s / 2), int(70 + (r + .5) * cs - s / 2)))
d = ImageDraw.Draw(th)
d.text((990, 150), 'FIND THE' if not XMAS else 'CHRISTMAS', font=font('Inter Black', 84), fill=(255, 255, 255), anchor='mm')
d.text((990, 245), 'ODD ONE' if not XMAS else 'ODD ONE OUT', font=font('Inter Black', 84 if not XMAS else 70), fill=bwlkit.YEL, anchor='mm')
d.text((990, 390), f'{NL}', font=font('Inter Black', 190), fill=(255, 255, 255), anchor='mm')
d.text((990, 505), 'LEVELS', font=font('Inter Black', 80), fill=bwlkit.ACCENT, anchor='mm')
pill(d, 'EASY → IMPOSSIBLE', 990, 625, (255, 80, 100), size=40)
th.convert('RGB').save(OUT + '.thumb.jpg', quality=92)
print('levels_long', OUT, round(T, 1), 's', NL, 'levels', [(l['tier'], l['a'], l['b'], l['odd']) for l in levels[:3]])
