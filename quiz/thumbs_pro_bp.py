#!/usr/bin/env python3
"""Box Pop Quiz "pro" thumbnails for long videos (same bold style as the BWL pro thumbnails, Box Pop colours, no BWL logo).
  python3 -I quiz/thumbs_pro_bp.py      -> quiz/thumbs_pro/*.jpg"""
import sys, os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'channel2'))
from thumbs_pro import rays_bg, text, fit_size, shadowed, pills_row, badge, snow, F, W, H, INK, WHITE, YEL, RED, GREEN, AMBER, CYAN
from bwlkit import emoji
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(HERE, 'thumbs_pro')


def frame(video, t):
    tmp = tempfile.mktemp(suffix='.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', video, '-frames:v', '1', tmp], check=True)
    im = Image.open(tmp).convert('RGB'); os.remove(tmp); return im


def cutout(im, box, bg_tol=60):
    """Box graphic on the dark gradient -> RGBA with the background made transparent (by brightness/saturation)."""
    c = im.crop(box).convert('RGBA'); px = c.load()
    for y in range(c.height):
        for x in range(c.width):
            r, g, b, _ = px[x, y]
            if max(r, g, b) < 120 and max(r, g, b) - min(r, g, b) < bg_tol: px[x, y] = (0, 0, 0, 0)
            elif max(r, g, b) > 230 and min(r, g, b) > 230 and (x < 20 or y < 20): px[x, y] = (0, 0, 0, 0)
    a = c.split()[3].filter(ImageFilter.MinFilter(3)); c.putalpha(a); return c


def gift_thumb(out, video, l1, l2, prizes, ribbon, rounds=30):
    img = rays_bg((255, 90, 80), (70, 0, 20), center=(0.66, 0.62)); snow(img, 110)
    fr = frame(video, 10)
    boxes = [cutout(fr, (x - 185, 360, x + 185, 790)) for x in (480, 960, 1440)]
    d = ImageDraw.Draw(img)
    rw = F(36).getlength(ribbon) + 56
    d.rounded_rectangle([36, 28, 36 + rw, 92], 18, fill=GREEN, outline=INK, width=6)
    d.text((36 + rw / 2, 60), ribbon, font=F(36), fill=WHITE, anchor='mm', stroke_width=4, stroke_fill=INK)
    text(d, (36, 160), l1, fit_size(l1, 800, 104), WHITE)
    text(d, (36, 268), l2, fit_size(l2, 800, 104), YEL)
    for i, (b, (pe, ang)) in enumerate(zip(boxes, prizes)):
        bx = b.resize((250, int(250 * b.height / b.width)), Image.LANCZOS)
        x = 50 + i * 275; y = H - bx.height - 14
        shadowed(img, bx, (x, y), blur=12)
        q = Image.new('RGBA', (124, 124), (0, 0, 0, 0)); qd = ImageDraw.Draw(q)
        qd.ellipse([4, 4, 120, 120], fill=WHITE, outline=INK, width=6)
        q.alpha_composite(emoji(pe, 84), (20, 20))
        q = q.rotate(ang, expand=True, resample=Image.BICUBIC)
        shadowed(img, q, (x + 150, y - 70), blur=8)
    bd = badge([str(rounds), 'ROUNDS'], 250, RED, -12); shadowed(img, bd, (W - bd.width - 16, 150), blur=10)
    d = ImageDraw.Draw(img)
    text(d, (1100, 560), 'WHICH', 64, WHITE, anchor='mm')
    text(d, (1100, 640), 'ONE?', 84, YEL, anchor='mm')
    img.convert('RGB').save(out, quality=92); print('thumb', out)


def song_thumb(out, clue, l1, l2, l3, n):
    img = rays_bg((60, 200, 110), (120, 10, 30), center=(0.32, 0.55)); snow(img, 110)
    cw, ch = 560, 250
    card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([0, 0, cw - 1, ch - 1], 40, fill=WHITE, outline=INK, width=8)
    s = 150; gap = (cw - len(clue) * s) / (len(clue) + 1)
    for i, e in enumerate(clue): card.alpha_composite(emoji(e, s), (int(gap + i * (s + gap)), (ch - s) // 2))
    shadowed(img, card.rotate(-4, expand=True, resample=Image.BICUBIC), (40, 250))
    q = Image.new('RGBA', (170, 170), (0, 0, 0, 0)); qd = ImageDraw.Draw(q)
    qd.ellipse([4, 4, 166, 166], fill=RED, outline=INK, width=8)
    qd.text((85, 88), '?', font=F(120), fill=WHITE, anchor='mm', stroke_width=6, stroke_fill=INK)
    shadowed(img, q.rotate(12, expand=True, resample=Image.BICUBIC), (520, 150), blur=8)
    d = ImageDraw.Draw(img); x = 690
    text(d, (x, 96), l1, fit_size(l1, 560, 96), WHITE)
    text(d, (x, 212), l2, fit_size(l2, 570, 118), YEL)
    text(d, (x, 330), l3, fit_size(l3, 570, 118), YEL)
    pills_row(d, x, 460, [('EASY', GREEN), ('MEDIUM', AMBER), ('HARD', RED)], 30)
    bd = badge([str(n), 'SONGS'], 236, RED, -12); shadowed(img, bd, (W - bd.width - 10, 470), blur=10)
    shadowed(img, emoji('🎅', 130), (x + 30, 540), blur=10)
    img.convert('RGB').save(out, quality=92); print('thumb', out)


JOBS = {
    'gift01': lambda o: gift_thumb(o, os.path.join(HERE, 'long', 'gift-long-01.mp4'), 'CHOOSE YOUR', 'CHRISTMAS GIFT', [('🦄', -8), ('🧦', 6), ('💎', -6)], 'LEGENDARY OR OOPS?'),
    'gift02': lambda o: gift_thumb(o, os.path.join(HERE, 'long', 'gift-long-02.mp4'), 'PICK ONE', 'CHRISTMAS BOX', [('💰', 6), ('🐶', -6), ('🪨', 8)], 'UNICORN OR COAL?'),
    'xs001': lambda o: song_thumb(o, ['🔴', '👃', '🦌'], 'GUESS THE', 'CHRISTMAS', 'SONG', 40),
}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in (sys.argv[1:] or JOBS): JOBS[k](os.path.join(OUT, f'{k}.jpg'))
