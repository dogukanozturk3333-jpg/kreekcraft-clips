#!/usr/bin/env python3
"""Brain Warp Lab — "Your birth month = your 2027 brain power" New-Year Short (adapted from quiz/birthmonth.py). 12 month boxes open one by one, each shows a prize with a
rarity tag; ends on "What did you get? Comment your month!". Own art, Box Pop look, @boxpopquiz watermark.
  python3 -I quiz/birthmonth.py SEED OUT.mp4"""
import sys, os, math, random, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channel2'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bwlkit import font, emoji, ease_out_back, ease_in_out, Audio, tone, chime, whoosh, pop

SEED, OUT = int(sys.argv[1]), sys.argv[2]
W, H, FPS = 1080, 1920, 30
rnd = random.Random(SEED * 313 + 7)
MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
POOLS_OLD = {
    'LEGENDARY': [('🦄', 'A REAL UNICORN'), ('💎', 'A GIANT DIAMOND'), ('💰', 'A BAG OF MONEY'), ('🏰', 'A CASTLE'), ('🚀', 'A ROCKET'),
                  ('🐉', 'A PET DRAGON'), ('👑', 'A GOLDEN CROWN'), ('🏝️', 'AN ISLAND'), ('🏎️', 'A RACE CAR')],
    'RARE': [('🐶', 'A PUPPY'), ('🎮', 'A GAME CONSOLE'), ('📱', 'A NEW PHONE'), ('🎧', 'HEADPHONES'), ('🛷', 'A FAST SLED'), ('🐱', 'A KITTEN'),
             ('🚲', 'A NEW BIKE'), ('💻', 'A LAPTOP'), ('📷', 'A CAMERA'), ('🎸', 'A GUITAR')],
    'COMMON': [('🧸', 'A TEDDY BEAR'), ('🍫', 'CHOCOLATE'), ('🍪', 'COOKIES'), ('🧣', 'A WARM SCARF'), ('🎈', 'A BALLOON'), ('📕', 'A BOOK'),
               ('🍭', 'A LOLLIPOP'), ('🧤', 'MITTENS'), ('🧁', 'A CUPCAKE'), ('🍩', 'A DONUT')],
    'OOPS!': [('🧦', 'OLD SOCKS'), ('🪨', 'COAL'), ('🧅', 'AN ONION'), ('🥦', 'BROCCOLI'), ('📚', 'HOMEWORK'), ('🧻', 'TOILET PAPER'),
              ('🐌', 'A SNAIL'), ('🪥', 'A TOOTHBRUSH'), ('🐟', 'A SMELLY FISH')]}
POOLS = {
    'LEGENDARY': [('🧠', 'GENIUS IQ'), ('📸', 'PHOTO MEMORY'), ('⚡', 'LIGHTNING MIND'), ('🔮', 'SEES THE FUTURE'), ('♟️', 'CHESS MASTER'),
                  ('🚀', 'ROCKET BRAIN'), ('👑', 'PUZZLE KING')],
    'RARE': [('🕵️', 'DETECTIVE EYES'), ('🧮', 'HUMAN CALCULATOR'), ('📚', 'SPEED READER'), ('🎯', 'NEVER MISSES'), ('🧩', 'PUZZLE PRO'),
             ('🔢', 'NUMBER WIZARD'), ('👀', 'EAGLE EYES')],
    'COMMON': [('💡', 'GOOD IDEAS'), ('🙂', 'NORMAL BRAIN'), ('☕', 'NEEDS COFFEE'), ('📝', 'LIST MAKER'), ('🎵', 'SONG MEMORY'),
               ('🗺️', 'NEVER LOST'), ('🎨', 'CREATIVE')],
    'OOPS!': [('🐟', 'GOLDFISH MEMORY'), ('😴', 'SLEEPY BRAIN'), ('🥔', 'POTATO MODE'), ('🙈', 'FORGETS NAMES'), ('🔑', 'LOSES KEYS'),
              ('🌀', 'ALWAYS CONFUSED'), ('📱', 'PHONE ADDICT')]}
TCOL = {'LEGENDARY': (255, 196, 40), 'RARE': (170, 110, 255), 'COMMON': (70, 170, 255), 'OOPS!': (150, 150, 160)}
tiers = ['LEGENDARY'] * 2 + ['RARE'] * 3 + ['COMMON'] * 4 + ['OOPS!'] * 3; rnd.shuffle(tiers)
picks = {t: rnd.sample(POOLS[t], tiers.count(t)) for t in TCOL}
prizes = [(t,) + picks[t].pop() for t in tiers]
WRAPS = [((214, 40, 50), (255, 215, 80)), ((30, 140, 80), (240, 240, 245)), ((40, 90, 200), (255, 200, 60)), ((230, 120, 30), (200, 30, 40)),
         ((150, 50, 190), (255, 215, 80)), ((20, 150, 160), (255, 240, 240))]
CX, CY = [190, 540, 890], [650, 905, 1160, 1415]
cells = [(CX[i % 3], CY[i // 3]) for i in range(12)]

T_IN, T_OPEN0, STEP, HOLD = 0.4, 2.2, 0.55, 3.6
t_open = [T_OPEN0 + i * STEP for i in range(12)]; t_end = t_open[-1] + 0.7; T = t_end + HOLD

# ---------------------------------------------------------------- static layers
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
top, bot = np.array([18, 16, 60], np.float32), np.array([70, 20, 90], np.float32)
A = top + (bot - top) * (yy / H)[..., None]
A += np.array([255, 230, 160], np.float32) * 0.16 * np.exp(-(((xx - W / 2) / 600) ** 2 + ((yy - 1000) / 700) ** 2))[..., None]
BG = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).convert('RGBA')
pan = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pan)
for i, (cx, cy) in enumerate(cells):
    pd.rounded_rectangle([cx - 160, cy - 120, cx + 160, cy + 120], 26, fill=(255, 255, 255, 26), outline=(255, 255, 255, 60), width=2)
BG.alpha_composite(pan)
FLAKES = [(random.Random(300 + k).random(), random.Random(700 + k).random(), 1 + k % 2, 2 + k % 4) for k in range(60)]

def box(i, lid=0.0):
    body, rib = WRAPS[i % len(WRAPS)]; s = 120
    im = Image.new('RGBA', (s + 60, s + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = 30, 70
    d.rounded_rectangle([ox + 6, oy + 30, ox + s - 6, oy + s], 12, fill=body)
    d.rectangle([ox + s // 2 - 12, oy + 30, ox + s // 2 + 12, oy + s], fill=rib)
    ly = int(oy - 20 - 160 * lid); a = int(255 * (1 - lid))
    if a > 5:
        lc = tuple(min(255, c + 25) for c in body) + (a,)
        d.rounded_rectangle([ox, ly + 20, ox + s, ly + 50], 9, fill=lc)
        d.rectangle([ox + s // 2 - 13, ly + 20, ox + s // 2 + 13, ly + 50], fill=rib + (a,))
        for sg in (-1, 1): d.ellipse([ox + s // 2 + sg * 30 - 20, ly - 6, ox + s // 2 + sg * 30 + 20, ly + 26], fill=rib + (a,))
    return im
BOXES = [box(i) for i in range(12)]

def frame(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    for x0, y0, laps, r in FLAKES:
        y = (y0 * H + t / T * laps * H) % H; x = x0 * W + 15 * math.sin(t * 1.2 + x0 * 30)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(240, 244, 255))
    k = ease_out_back((t - 0.05) * 3)
    if k > 0.02:
        for txt, y, c, s in (('YOUR BIRTH MONTH', 175, (255, 255, 255), 84), ('= YOUR 2027 BRAIN POWER', 285, (120, 230, 255), 64)):
            f = font('Inter Black', max(10, int(s * k)))
            d.text((W // 2 + 5, y + 5), txt, font=f, fill=(0, 0, 0), anchor='mm'); d.text((W // 2, y), txt, font=f, fill=c, anchor='mm')
    for i, (cx, cy) in enumerate(cells):
        a = ease_out_back((t - T_IN - i * 0.06) * 4)
        if a <= 0.02: continue
        d.text((cx, cy - 92), MONTHS[i], font=font('Inter Black', 40), fill=(255, 255, 255), anchor='mm')
        u = t - t_open[i]
        if u < 0.35:
            lid = 0 if u < 0 else ease_in_out(u / 0.35); b = BOXES[i] if lid == 0 else box(i, lid)
            if u < 0 and t_open[i] - t < 0.3: b = b.rotate(6 * math.sin(t * 60), resample=Image.BICUBIC)
            if a != 1: b = b.resize((max(2, int(b.width * a)), max(2, int(b.height * a))))
            im.alpha_composite(b, (int(cx - b.width / 2), int(cy + 5 - b.height / 2))); d = ImageDraw.Draw(im)
        if u > 0.15:
            tier, em, label = prizes[i]; col = TCOL[tier]; k2 = ease_out_back((u - 0.15) * 4)
            if k2 > 0.02:
                gl = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse([40, 40, 200, 200], fill=col + (95,))
                gl = gl.filter(ImageFilter.GaussianBlur(22)); im.alpha_composite(gl, (cx - 120, cy - 135))
                g = emoji(em, max(4, int(100 * k2))); im.alpha_composite(g, (int(cx - g.width / 2), int(cy - 15 - g.height / 2))); d = ImageDraw.Draw(im)
                f = font('Inter Black', 22); tw = d.textlength(tier, font=f)
                d.rounded_rectangle([cx - tw / 2 - 14, cy + 44, cx + tw / 2 + 14, cy + 76], 16, fill=col)
                d.text((cx, cy + 61), tier, font=f, fill=(20, 20, 30), anchor='mm')
                d.text((cx, cy + 98), label, font=font('Inter Black', 23 if len(label) < 14 else 20), fill=(255, 255, 255), anchor='mm')
    if t < t_end:
        if t > 0.6: d.text((W // 2, 1690), 'FIND YOUR MONTH!', font=font('Inter Black', 64), fill=(255, 230, 90), anchor='mm')
    else:
        k3 = ease_out_back((t - t_end) * 3)
        d.text((W // 2, 1690), 'WHAT DID YOU GET?', font=font('Inter Black', max(10, int(70 * k3))), fill=(255, 230, 90), anchor='mm')
        d.text((W // 2, 1770), 'comment your month + power', font=font('Inter Display SemiBold', 44), fill=(235, 235, 245), anchor='mm')
    d = ImageDraw.Draw(im); f = font('Inter Black', 40)
    d.text((W // 2 + 3, 413), '@brainwarplab', font=f, fill=(0, 0, 0), anchor='mm'); d.text((W // 2, 410), '@brainwarplab', font=f, fill=(255, 255, 255), anchor='mm')
    d.text((W // 2, 1585), '@brainwarplab', font=font('Inter Black', 32), fill=(255, 255, 255, 90), anchor='mm')
    return im

if '--preview' in sys.argv:
    for j, tt in enumerate((1.0, t_open[5] + 0.3, T - 1)): frame(tt).convert('RGB').save(f'{OUT}.p{j}.jpg', quality=80)
    print('preview', round(T, 1), prizes); sys.exit()

au = Audio(T)
au.music_bed(T, intense_from=T_OPEN0, bpm=124, prog=((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)))
bell = lambda g=0.5: tone(1568, 1.2, 4, 0.16 * g) + tone(2093, 1.2, 5, 0.10 * g) + tone(3136, 1.2, 7, 0.05 * g)
au.sfx_at(0.05, bell(1.0)); au.say(0.15, 'New year, new brain! Your birth month is your brain power for twenty twenty-seven. Find your month!', voice='am_michael', speed=1.08)
for i in range(12): au.sfx_at(T_IN + i * 0.06, pop(0.1))
for i, (tier, em, label) in enumerate(prizes):
    au.sfx_at(t_open[i] + 0.12, chime(0.55) if tier != 'OOPS!' else tone(220, 0.35, 6, 0.18))
    if tier == 'LEGENDARY': au.sfx_at(t_open[i] + 0.15, bell(0.6))
au.say(t_end + 0.1, 'What did you get? Comment your month and your power!', voice='am_michael', speed=1.08)
wav = OUT + '.wav'; au.write(wav)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,lowpass=f=15000,alimiter=limit=0.55:attack=1:release=40:level=false',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(int(T * FPS)):
    enc.stdin.write(frame(n / FPS).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print('brainpower', OUT, round(T, 1), 's', [(MONTHS[i], p[0], p[2]) for i, p in enumerate(prizes)])
