"""Day 3 of 8: weekly earnings tracker. 1080x1920, 30 fps. Cream paper house style + trailer motion (whip-in, tilt, push-in, glare, letter reveals)."""
import json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
ROBO = '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
SERIF = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
INTER = '/usr/share/fonts/opentype/inter/'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
MONOB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
DJ = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def cond(size, wght=900, wdth=75):
    f = ImageFont.truetype(ROBO, size); f.set_variation_by_axes([wght, wdth]); return f
def serif(size, w=700):
    f = ImageFont.truetype(SERIF, size); f.set_variation_by_axes([w]); return f
def inter(size, w='Black'): return ImageFont.truetype(f'{INTER}InterDisplay-{w}.otf', size)
def mono(size, b=True): return ImageFont.truetype(MONOB if b else MONO, size)

CREAM = (244, 236, 224); INK = (23, 19, 15); RED = (226, 72, 56); BRASS = (200, 155, 74); GREEN = (46, 170, 80); PAPER = (250, 246, 238)
def clamp(x): return max(0.0, min(1.0, x))
def ease(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return t * t * (3 - 2 * t)
def back(t):
    t = clamp(t); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

VO = json.load(open(f'{ROOT}/vo/words.json'))
WORDS = VO['words']; TOTAL = VO['total']
def wt(word, line):
    for w, t, l in WORDS:
        if l == line and w.startswith(word): return t
    raise KeyError(word)

# ---------------- background: cream paper, dot grid, a few red x marks
def make_bg():
    bg = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(bg)
    for y in range(20, H, 44):
        for x in range(20, W, 44): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(214, 202, 186))
    r = random.Random(4)
    for x, y in [(1010, 330), (40, 560), (1030, 1060), (36, 1300), (520, 1600), (980, 1700), (90, 1780)]:
        s = 9
        d.line((x - s, y - s, x + s, y + s), fill=(226, 72, 56, 255), width=4); d.line((x - s, y + s, x + s, y - s), fill=(226, 72, 56, 255), width=4)
    vig = Image.new('L', (W, H), 0); ImageDraw.Draw(vig).ellipse((-400, -300, W + 400, H + 300), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(200))
    bg = Image.composite(bg, Image.new('RGBA', (W, H), (226, 214, 196, 255)), vig)
    return bg
BG = make_bg()
GRAINS = []
for k in range(4):
    n = Image.effect_noise((W // 2, H // 2), 30).resize((W, H)).convert('L')
    GRAINS.append(Image.merge('RGBA', (n, n, n, Image.new('L', (W, H), 9))))

# ---------------- helpers
def alpha_mul(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im
def txt_layer(text, font, fill, pad=14):
    bb = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textbbox((0, 0), text, font=font)
    L = Image.new('RGBA', (bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((pad - bb[0], pad - bb[1]), text, font=font, fill=fill); return L
def sticker(w, h, fill, r=26, outline=INK, ow=6, sh=12):
    s = Image.new('RGBA', (w + sh + ow, h + sh + ow), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((sh, sh, w + sh - 1, h + sh - 1), r, fill=INK)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=outline, width=ow); return s
def rotate(im, deg): return im.rotate(deg, expand=True, resample=Image.BICUBIC)
def paste_c(img, im, cx, cy): img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def _persp_coeffs(src, dst):
    A = []; B = []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B += [X, Y]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

_cache = {}
def clip_frame(mode, ct):
    n = len(os.listdir(f'{ROOT}/clips/{mode}'))
    i = max(0, min(n - 1, int(round(ct * 30))))
    key = (mode, i)
    if key not in _cache:
        if len(_cache) > 40: _cache.clear()
        _cache[key] = Image.open(f'{ROOT}/clips/{mode}/{i:03d}.jpg').convert('RGBA')
    return _cache[key]

def screen_card(src, y_css, W_=860, H_=820, tilt=0.0, zoom=1.0, pan=0.0, glare_t=None, outline=True):
    """Real recording, cropped (css px * 2.5), inside a black-outlined sticker frame; tilt = rotateY-like perspective."""
    sw = src.width / zoom; shh = sw * H_ / W_
    x0 = (src.width - sw) * (0.5 + pan * 0.5); y0 = y_css * 2.5 + (src.width * H_ / W_ - shh) * 0.5
    y0 = max(0, min(src.height - shh, y0))
    view = src.crop((int(x0), int(y0), int(x0 + sw), int(y0 + shh))).resize((W_, H_), Image.LANCZOS)
    m = Image.new('L', (W_, H_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W_ - 1, H_ - 1), 34, fill=255)
    card = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); card.paste(view, (0, 0), m)
    if glare_t is not None:
        g = Image.new('L', (W_, H_), 0); gd = ImageDraw.Draw(g); gx = int((glare_t * 0.8 - 0.2) * W_ * 1.8)
        gd.polygon([(gx, 0), (gx + 130, 0), (gx - 90, H_), (gx - 220, H_)], fill=60)
        g = g.filter(ImageFilter.GaussianBlur(34)); wl = Image.new('RGBA', (W_, H_), (255, 255, 255, 0))
        wl.putalpha(Image.composite(g, Image.new('L', (W_, H_), 0), m)); card.alpha_composite(wl)
    if outline: ImageDraw.Draw(card).rounded_rectangle((0, 0, W_ - 1, H_ - 1), 34, outline=INK, width=7)
    if abs(tilt) > 0.001:
        d = tilt * H_ * 0.16; pad = int(abs(d)) + 2
        big = Image.new('RGBA', (W_, H_ + pad * 2), (0, 0, 0, 0)); big.alpha_composite(card, (0, pad))
        dst = [(0, d if tilt > 0 else 0), (W_, 0 if tilt > 0 else -d), (W_, H_ if tilt > 0 else H_ + d), (0, H_ - d if tilt > 0 else H_)]
        dst = [(x, y + pad) for x, y in dst]; srcp = [(0, pad), (W_, pad), (W_, H_ + pad), (0, H_ + pad)]
        card = big.transform(big.size, Image.PERSPECTIVE, _persp_coeffs(srcp, dst), Image.BICUBIC)
    return card

def place_card(img, card, cx, cy, blur=0.0, alpha=1.0, rot=0.0, hard=16):
    """Hard offset shadow (sticker look) + optional motion blur."""
    sh = Image.new('RGBA', (card.width + 60, card.height + 60), (0, 0, 0, 0))
    a = card.getchannel('A'); shadow = Image.new('RGBA', card.size, INK + (255,)); shadow.putalpha(a)
    sh.alpha_composite(shadow, (30 + hard, 30 + hard)); sh.alpha_composite(card, (30, 30))
    if rot: sh = rotate(sh, rot)
    if blur > 0.8: sh = sh.filter(ImageFilter.BoxBlur(min(blur, 40)))
    sh = alpha_mul(sh, alpha); paste_c(img, sh, cx, cy)

def whip(lt, dur=0.36):
    """x offset, blur, tilt for a whip-in from the right."""
    e = ease((lt + 0.06) / dur); e2 = ease((lt + 0.06 + 1 / FPS) / dur)
    return (1 - e) * 760, abs(e2 - e) * 700, (1 - e) * 0.9

def reveal_text(img, text, font, fill, x, y_base, t0, t, stagger=0.03, rise=60, dur=0.3):
    """Letters rise from a mask one after another, blur-to-sharp (trailer technique)."""
    d = ImageDraw.Draw(img); cx = x
    for i, ch in enumerate(text):
        w = d.textlength(ch, font=font); k = ease((t - (t0 + i * stagger)) / dur)
        if k > 0 and ch != ' ':
            hh = int(font.size * 1.5); L = Image.new('RGBA', (int(w) + 40, hh), (0, 0, 0, 0))
            ImageDraw.Draw(L).text((20, int(font.size * 1.15)), ch, font=font, fill=fill, anchor='ls')
            clip = Image.new('RGBA', L.size, (0, 0, 0, 0)); clip.alpha_composite(L, (0, int((1 - k) * rise)))
            if k < 0.9: clip = clip.filter(ImageFilter.GaussianBlur((1 - k) * 6))
            img.alpha_composite(alpha_mul(clip, min(1, k * 1.4)), (int(cx - 20), int(y_base - font.size * 1.15)))
        cx += w
    return cx

def words_up(img, items, t, x=60, y=200, lh=None, maxw=960):
    """Word-by-word caption, top-left. items: (word, t0, font, color). Words fade/slide up in sync with the VO."""
    d = ImageDraw.Draw(img); cx, cy = x, y
    for w, t0, f, col in items:
        if w == '\n': cx = x; cy += lh; continue
        ww = d.textlength(w + ' ', font=f)
        if cx + d.textlength(w, font=f) > x + maxw: cx = x; cy += lh
        k = ease((t - t0) / 0.2)
        if k > 0:
            L = txt_layer(w, f, col, pad=20)
            img.alpha_composite(alpha_mul(L, k), (int(cx - 20), int(cy - 20 + (1 - k) * 26)))
        cx += ww

def label(img, text, t, x=60, y=96):
    """Mono label, typed on."""
    n = int(len(text) * clamp(t / 0.35)) if t < 0.35 else len(text)
    if n <= 0: return
    d = ImageDraw.Draw(img); s = text[:n]
    d.text((x, y), s, font=mono(30), fill=(120, 108, 94), anchor='lm')
    d.rounded_rectangle((W - 60 - 220, y - 26, W - 60, y + 26), 26, fill=INK)
    d.text((W - 60 - 110, y), 'DAY 3 OF 8', font=mono(26), fill=CREAM, anchor='mm')

TAGS = ['GUESSING', 'ONE MESSAGE', 'TAP A CUT', 'TIPS', 'REAL WEEK']
def tags(img, cur, t):
    d = ImageDraw.Draw(img); f = mono(24); x = 60; y = 1500
    for i, tg in enumerate(TAGS):
        w = d.textlength(tg, font=f) + 36
        if x + w > W - 40: break
        on = i == cur
        d.rounded_rectangle((x, y, x + w, y + 46), 23, fill=(RED if on else PAPER), outline=INK, width=3)
        d.text((x + w / 2, y + 23), tg, font=f, fill=(PAPER if on else INK), anchor='mm'); x += w + 12

def chip(text, fill=RED, fg=PAPER, f=None, padx=30, h=78):
    f = f or inter(40); w = int(ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(text, font=f)) + padx * 2
    s = sticker(w, h, fill, r=h // 2, ow=5, sh=8); ImageDraw.Draw(s).text((w / 2, h / 2), text, font=f, fill=fg, anchor='mm'); return s

def pop_in(img, im, cx, cy, t0, t, rot=0.0, dur=0.32):
    k = back((t - t0) / dur)
    if t < t0: return
    s = max(0.05, k); im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: im2 = rotate(im2, rot)
    paste_c(img, alpha_mul(im2, clamp((t - t0) / 0.08)), cx, cy)

def stamp_slam(img, text, cx, cy, t0, t, rot=-8, size=120, col=RED):
    """Rubber stamp: comes down big and blurred, lands with a thud."""
    if t < t0: return
    k = clamp((t - t0) / 0.16); s = 1.9 - 0.9 * eio(k)
    f = cond(size); tw = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(text, font=f)
    L = Image.new('RGBA', (int(tw) + 70, int(size * 1.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((6, 6, L.width - 6, L.height - 6), 18, outline=col, width=10)
    d.text((L.width / 2, L.height / 2), text, font=f, fill=col, anchor='mm')
    # ink texture
    nz = Image.effect_noise(L.size, 70).point(lambda v: 255 if v > 70 else 120)
    L.putalpha(Image.composite(L.getchannel('A'), Image.new('L', L.size, 0), nz).point(lambda v: v))
    L = L.resize((int(L.width * s), int(L.height * s)), Image.LANCZOS); L = rotate(L, rot)
    if k < 1: L = L.filter(ImageFilter.GaussianBlur((1 - k) * 5))
    paste_c(img, alpha_mul(L, min(1, k * 2)), cx, cy)

# ---------------- barber touches
def draw_pole(img, t, x, y0, h=380, w=54, alpha=0.8):
    stripes = Image.new('RGBA', (w * 3, h * 2), (240, 232, 220, 255)); sd = ImageDraw.Draw(stripes)
    cols = [(200, 50, 45), (245, 240, 230), (40, 80, 160), (245, 240, 230)]
    for i in range(-10, 60):
        yy = i * 20 + (t * 80) % 80
        sd.polygon([(0, yy), (w * 3, yy - w * 1.2), (w * 3, yy - w * 1.2 + 20), (0, yy + 20)], fill=cols[i % 4])
    stripes = stripes.crop((w, 200, 2 * w, 200 + h))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), w // 2, fill=255)
    pole = Image.new('RGBA', (w + 30, h + 60), (0, 0, 0, 0)); pole.paste(stripes, (15, 30), m)
    pd = ImageDraw.Draw(pole); pd.rounded_rectangle((15, 30, 15 + w - 1, 30 + h - 1), w // 2, outline=INK, width=5)
    pd.rounded_rectangle((0, 0, w + 29, 34), 12, fill=INK); pd.rounded_rectangle((0, h + 26, w + 29, h + 59), 12, fill=INK)
    img.alpha_composite(alpha_mul(pole, alpha), (int(x), int(y0)))

def draw_scissors(img, t, cx, cy, size=120, rot=20, alpha=1.0, col=INK):
    L = Image.new('RGBA', (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = size
    oa = 14 + 12 * math.sin(t * 9)
    for sgn in (1, -1):
        a = math.radians(sgn * oa); tip = (c + math.cos(a) * size * 0.95, c - math.sin(a) * size * 0.95)
        n = (-math.sin(a), -math.cos(a)); d.polygon([(c + n[0] * 10, c + n[1] * 10), tip, (c - n[0] * 10, c - n[1] * 10)], fill=col)
        hx = c - math.cos(a) * size * 0.45; hy = c + math.sin(a) * size * 0.45
        d.line([(c, c), (hx, hy)], fill=col, width=11); d.ellipse((hx - 32, hy - 24, hx + 32, hy + 24), outline=col, width=9)
    d.ellipse((c - 8, c - 8, c + 8, c + 8), fill=RED)
    img.alpha_composite(alpha_mul(rotate(L, rot), alpha), (int(cx - size), int(cy - size)))

def wtn(word, line, n=0):
    k = 0
    for w, t, l in WORDS:
        if l == line and w.startswith(word):
            if k == n: return t
            k += 1
    raise KeyError(word)

def finger(img, bx, by, lt, T, frm=(150, 140)):
    """White finger cursor gliding in + press + red ripple (trailer technique) on composed objects."""
    if not (T - 0.45 < lt < T + 0.6): return
    tk = ease((lt - (T - 0.45)) / 0.45); dd = ImageDraw.Draw(img)
    fx, fy = bx + (1 - tk) * frm[0], by + (1 - tk) * frm[1]; r = 34 * (0.8 if T < lt < T + 0.1 else 1)
    a = 1 - clamp((lt - T - 0.4) / 0.2)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(255, 255, 255, int(235 * a)), outline=INK + (int(255 * a),), width=4)
    rk = (lt - T) / 0.45
    if 0 < rk < 1:
        rr = 40 + rk * 110; od.ellipse((bx - rr, by - rr, bx + rr, by + rr), outline=RED + (int(230 * (1 - rk)),), width=7)
    img.alpha_composite(ov)


# ---------------- crumpled receipt balls (drawn objects for the hook + pain beat)
def make_ball(seed, size=170):
    """A paper receipt strip with torn zigzag edges (instantly reads as 'receipt')."""
    r = random.Random(seed); w, h = 200, 300; S = 340; L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, y0 = (S - w) / 2, (S - h) / 2; z = 12
    top = [(x0 + i * w / 10, y0 + (z if i % 2 else 0)) for i in range(11)]
    bot = [(x0 + w - i * w / 10, y0 + h - (z if i % 2 else 0)) for i in range(11)]
    poly = top + bot
    d.polygon([(x + 10, y + 10) for x, y in poly], fill=INK)
    d.polygon(poly, fill=(253, 251, 246)); d.line(poly + [poly[0]], fill=INK, width=5)
    d.text((S / 2, y0 + 40), 'BLADE & BRUSH', font=mono(17), fill=INK, anchor='mm')
    items = r.sample([('SKIN FADE', 35), ('TAPER', 30), ('BEARD', 20), ('CUT+BEARD', 45), ('KIDS CUT', 20), ('TIP', 10)], 3)
    for k, (n, v) in enumerate(items):
        y = y0 + 80 + k * 34
        d.text((x0 + 18, y), n, font=mono(17, False), fill=(90, 80, 70), anchor='lm'); d.text((x0 + w - 18, y), f'{v}.00', font=mono(17, False), fill=(90, 80, 70), anchor='rm')
    y = y0 + 190
    for xx in range(int(x0 + 16), int(x0 + w - 16), 14): d.line((xx, y, xx + 7, y), fill=(150, 140, 128), width=3)
    d.text((x0 + 18, y + 38), 'TOTAL', font=mono(22), fill=INK, anchor='lm'); d.text((x0 + w - 18, y + 38), '$' + str(sum(v for _, v in items)), font=mono(22), fill=RED, anchor='rm')
    for k in range(2):  # crumple creases
        yy = y0 + r.uniform(60, 250); d.line((x0 + 4, yy, x0 + w * 0.5, yy + r.uniform(-14, 14), x0 + w - 4, yy + r.uniform(-8, 8)), fill=(215, 207, 194), width=3)
    return L
BALLS = [make_ball(s) for s in range(6)]

def ball(img, i, cx, cy, sc=1.0, rot=0.0, alpha=1.0):
    b = BALLS[i % len(BALLS)]
    if sc != 1.0: b = b.resize((max(4, int(b.width * sc)), max(4, int(b.height * sc))), Image.LANCZOS)
    if rot: b = rotate(b, rot)
    paste_c(img, alpha_mul(b, alpha), cx, cy)

def speaker(img, who, t0, t, x=60, y=150):
    """Small speaker chip above the caption: 'you' (barber) or Claude."""
    k = ease((t - t0) / 0.2)
    if k <= 0: return
    if who == 'claude':
        s = sticker(250, 64, (36, 31, 27), r=32, ow=4, sh=6); d = ImageDraw.Draw(s)
        d.ellipse((12, 12, 52, 52), fill=(217, 119, 87)); d.text((32, 32), '✳', font=ImageFont.truetype(DJ, 26), fill='white', anchor='mm')
        d.text((66, 32), 'Claude', font=inter(32, 'Bold'), fill=PAPER, anchor='lm')
    else:
        s = sticker(250, 64, PAPER, r=32, ow=4, sh=6); d = ImageDraw.Draw(s)
        d.ellipse((12, 12, 52, 52), fill=INK); d.text((32, 32), 'you', font=inter(18, 'Bold'), fill=PAPER, anchor='mm')
        d.text((66, 32), 'the barber', font=inter(30, 'Bold'), fill=INK, anchor='lm')
    img.alpha_composite(alpha_mul(s, k), (int(x - (1 - k) * 40), int(y)))

def poof(img, cx, cy, lt, t0, col=GREEN):
    k = (lt - t0) / 0.4
    if not 0 < k < 1: return
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for j in range(8):
        a = j / 8 * 2 * math.pi; r1 = 30 + 90 * ease(k); r2 = r1 + 26 * (1 - k)
        od.line((cx + math.cos(a) * r1, cy + math.sin(a) * r1, cx + math.cos(a) * r2, cy + math.sin(a) * r2), fill=col + (int(255 * (1 - k)),), width=8)
    img.alpha_composite(ov)

# ---------------- scenes
B = [0.0, 2.9, 5.65, 9.1, 12.15, 15.75, 20.78, TOTAL]
SERIF_RED = serif(104); BIG = inter(100); MID = inter(80)

HOOK_BALLS = [(0, 150, 640, 0.80), (1, 950, 760, 0.92), (2, 110, 1380, 0.70), (3, 975, 1320, 1.02)]   # i, x0, y0, arrival time
def s1_hook(img, t):
    label(img, '// MONEY TRACKER', t + 0.35)
    src = clip_frame('hook', t)
    tk = clamp((t - 0.32) / 0.18); shake = math.sin(tk * math.pi * 3) * 10 * (1 - tk) if 0 < tk < 1 else 0
    lk = clamp((t - 1.15) / 0.22); shake += math.sin(lk * math.pi * 3) * 9 * (1 - lk) if 0 < lk < 1 else 0
    sc = 1.0 + 0.05 * eio(t / 3.0)
    card = screen_card(src, 0, W_=int(900 * sc), H_=int(1060 * sc), tilt=-0.2 + 0.16 * eio(t / 3.0), glare_t=t / 2.4)
    ccx, ccy = W / 2 + 8 + shake, 1010 + 40 * (1 - ease(t / 0.9)) + math.sin(t * 2) * 5
    place_card(img, card, ccx, ccy)
    # crumpled receipts get sucked into the tool (already mid-flight on frame 0)
    for i, x0, y0, ta in HOOK_BALLS:
        if t < ta:
            k = eio(t / ta) ** 1.6; x = x0 + (ccx - x0) * k; y = y0 + (ccy - 230 - y0) * k
            ball(img, i, x, y, sc=1.0 - 0.8 * k, rot=t * 260 * (1 if i % 2 else -1) + i * 40)
        poof(img, ccx, ccy - 230, t, ta)
    stamp_slam(img, 'COUNTED', W / 2 + 200, 1320, 1.18, t, rot=-8, size=110, col=GREEN)
    # claim, word by word
    words_up(img, [('Barbers:', -1.0, SERIF_RED, RED), ('\n', 0, None, None),
                   ('what', wt('what', 'L1') - 0.05, BIG, INK), ('did', wt('did', 'L1') - 0.05, BIG, INK), ('you', wt('you', 'L1') - 0.05, BIG, INK), ('make', wt('make', 'L1') - 0.05, BIG, INK)],
             t, y=140, lh=112, maxw=1000)
    t0 = wt('this', 'L1') - 0.08
    if t > t0:
        reveal_text(img, 'this week?', serif(112), RED, 60, 140 + 112 * 2 + 96, t0, t, stagger=0.025)
        uk = ease((t - t0 - 0.25) / 0.35); d = ImageDraw.Draw(img); d.line((62, 140 + 224 + 118, 62 + 500 * uk, 140 + 224 + 112), fill=RED, width=8)

def draw_jar(img, cx, cy, lt, alpha=1.0):
    w, h = 470, 560; L = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((18, 78, w + 18, h + 18), 70, fill=INK)                                  # hard shadow
    d.rounded_rectangle((0, 60, w, h), 70, fill=(232, 240, 238), outline=INK, width=7)           # glass
    inner = Image.new('RGBA', L.size, (0, 0, 0, 0))
    for j, (bx, by) in enumerate([(120, 420), (250, 440), (370, 410), (180, 320), (310, 330), (240, 230), (130, 200), (360, 220)]):
        bb = BALLS[j % 6].resize((190, 190), Image.LANCZOS); bb = rotate(bb, j * 47 + math.sin(lt * 9 + j) * 8)
        inner.alpha_composite(bb, (int(bx - bb.width / 2), int(by - bb.height / 2 + math.sin(lt * 14 + j) * 5)))
    m = Image.new('L', L.size, 0); ImageDraw.Draw(m).rounded_rectangle((8, 68, w - 8, h - 8), 64, fill=255)
    L.paste(inner, (0, 0), Image.composite(inner.getchannel('A'), Image.new('L', L.size, 0), m))
    d = ImageDraw.Draw(L)
    d.line((60, 120, 60, 420), fill=(255, 255, 255, 170), width=18)                             # glass shine
    d.rounded_rectangle((40, 0, w - 40, 76), 20, fill=BRASS, outline=INK, width=7)               # lid
    d.rounded_rectangle((110, 250, w - 110, 340), 14, fill=PAPER, outline=INK, width=5)
    d.text((w / 2, 295), 'RECEIPTS', font=cond(54), fill=INK, anchor='mm')
    rot_ = math.sin(lt * 22) * 4 * (1 - clamp(lt / 2.5)) + math.sin(lt * 5) * 1.5
    L = L.resize((int(L.width * 1.3), int(L.height * 1.3)), Image.LANCZOS)
    paste_c(img, alpha_mul(rotate(L, rot_), alpha), cx, cy)

def s2_pain(img, lt):
    t = B[1] + lt
    label(img, '// THE PROBLEM', lt)
    words_up(img, [('I', wt('I', 'L2') - 0.06 - 0.3, BIG, INK), ('just', wt('I', 'L2') - 0.3, BIG, INK), ('\n', 0, None, None),
                   ('guessed.', wt('guessed', 'L2') - 0.08, SERIF_RED, RED)], t, y=170, lh=124)
    xo, bl, _ = whip(lt, 0.36)
    draw_jar(img, W / 2 - 90 + xo, 1020, lt)
    # receipts burst out of the jar, one after another
    for j, (t0, dx, dy) in enumerate([(0.1, -300, -250), (0.35, 330, -230), (0.7, -360, -220), (1.05, 360, -150), (1.4, -220, -260)]):
        k = (lt - t0) / 0.9
        if 0 < k < 1.6:
            kk = ease(min(1, k)); x = W / 2 - 90 + dx * kk; y = 760 + dy * kk + 520 * max(0, k - 0.6) ** 2
            ball(img, j + 2, x, y, sc=0.8, rot=lt * 300 + j * 60, alpha=1 - clamp((k - 1.3) / 0.3))
    # the guess: a scribbled note slams on "nine hundred"
    gt = wt('nine', 'L2') - 0.12 - B[1]
    if lt > gt:
        k = back((lt - gt) / 0.3)
        note = sticker(440, 300, (255, 236, 140), r=10, ow=6, sh=14); d = ImageDraw.Draw(note)
        d.text((30, 30), 'MY GUESS', font=mono(32), fill=(120, 100, 40))
        d.text((220, 170), '$900?', font=cond(170), fill=RED, anchor='mm')
        s = (0.6 + 0.4 * k) * 1.15; nn = rotate(note.resize((int(note.width * s), int(note.height * s)), Image.LANCZOS), 7)
        paste_c(img, alpha_mul(nn, clamp((lt - gt) / 0.08)), 760, 1270)
    tags(img, 0, lt)

PROMPT = "Track my money: every cut and every tip, cash or card. Show me what I really made this week."
def s3_ask(img, lt):
    t = B[2] + lt
    label(img, '// ONE MESSAGE', lt)
    words_up(img, [('So', wt('So', 'L3') - 0.06, BIG, INK), ('I', wt('I', 'L3') - 0.06, BIG, INK), ('asked', wt('asked', 'L3') - 0.06, BIG, INK),
                   ('\n', 0, None, None), ('Claude:', wt('Claude', 'L3') - 0.08, SERIF_RED, RED)], t, y=170, lh=120)
    xo, bl, tl = whip(lt)
    bw, bh = 900, 520
    box = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), 34, fill=(36, 31, 27), outline=INK, width=6)
    d.ellipse((34, 32, 74, 72), fill=(217, 119, 87)); d.text((54, 52), '✳', font=ImageFont.truetype(DJ, 26), fill='white', anchor='mm')
    d.text((92, 52), 'Claude', font=inter(34, 'Bold'), fill=(240, 232, 220), anchor='lm')
    d.text((bw - 36, 52), 'one message', font=mono(24, False), fill=(150, 140, 128), anchor='rm')
    ty0 = 0.2; n = int(len(PROMPT) * clamp((lt - ty0) / 1.8))
    s = PROMPT[:n]; f = inter(44, 'Bold'); lines = []; line = ''
    for w_ in s.split(' '):
        tr = (line + ' ' + w_).strip()
        if d.textlength(tr, font=f) > bw - 90: lines.append(line); line = w_
        else: line = tr
    lines.append(line)
    for i, ln in enumerate(lines): d.text((44, 112 + i * 60), ln, font=f, fill=(245, 240, 232))
    if n < len(PROMPT) and int(lt * 6) % 2 == 0:
        cx_ = 44 + d.textlength(lines[-1], font=f) + 6; d.rectangle((cx_, 120 + (len(lines) - 1) * 60, cx_ + 5, 162 + (len(lines) - 1) * 60), fill=(217, 119, 87))
    send_t = ty0 + 2.05; sent = lt > send_t
    d.ellipse((bw - 120, bh - 120, bw - 36, bh - 36), fill=((217, 119, 87) if n >= len(PROMPT) else (90, 80, 72)))
    d.text((bw - 78, bh - 78), '↑', font=ImageFont.truetype(DJ, 44), fill='white', anchor='mm')
    if sent:
        k = ease((lt - send_t) / 0.35)
        d.rounded_rectangle((44, bh - 112, 44 + 330 * k, bh - 50), 31, fill=GREEN)
        if k > 0.6: d.text((70, bh - 81), 'Building it…', font=inter(32, 'Bold'), fill='white', anchor='lm')
    rot_ = -2.5 + tl * 6; cy0 = 1000
    place_card(img, box, W / 2 + 10 + xo, cy0, blur=bl, rot=rot_)
    ox, oy = bw / 2 - 78, bh / 2 - 78; ra = math.radians(rot_)
    bx = W / 2 + 10 + xo + ox * math.cos(ra) + oy * math.sin(ra); by = cy0 - ox * math.sin(ra) + oy * math.cos(ra)
    finger(img, bx, by, lt, send_t)
    draw_scissors(img, lt, 930, 1400, size=90, rot=-30, alpha=0.9)
    tags(img, 1, lt)

def clip_scene(img, lt, mode, ct, y_css, dur, tag_i, lbl, extra=None, tilt_dir=1, cy=1040, cw=900, chh=860):
    label(img, lbl, lt)
    xo, bl, tl = whip(lt)
    out = ease((lt - (dur - 0.2)) / 0.2)
    sc = 1.0 + 0.05 * (lt / dur)
    card = screen_card(clip_frame(mode, ct), y_css, W_=int(cw * sc), H_=int(chh * sc), tilt=tilt_dir * (tl + 0.10 * math.sin(lt * 1.3)), glare_t=lt / dur)
    place_card(img, card, W / 2 + 5 + xo - out * 200, cy + math.sin(lt * 2) * 6, blur=bl + out * 8, alpha=1 - out * 0.6)
    if extra: extra(img, lt)
    tags(img, tag_i, lt)

def s4_tap(img, lt):
    t = B[3] + lt
    def cap(img_, lt_):
        speaker(img_, 'claude', 0.0, lt_)
        words_up(img_, [('Done.', wt('Done', 'G1') - 0.06, BIG, INK), ('\n', 0, None, None),
                        ('Tap', wt('Tap', 'G1') - 0.06, BIG, INK), ('the', wt('the', 'G1') - 0.06, BIG, INK), ('cut.', wt('cut', 'G1') - 0.06, BIG, INK), ('\n', 0, None, None),
                        ("It's", wt("it's", 'G1') - 0.06, BIG, INK), ('counted.', wt('counted', 'G1') - 0.08, SERIF_RED, GREEN)], t, y=240, lh=112)
    clip_scene(img, lt, 'tap', lt, 84, B[4] - B[3], 2, '// TAP A CUT', extra=cap, cy=1075, chh=780)

def s5_tips(img, lt):
    t = B[4] + lt
    sw = wt('Cash', 'G2') - 0.12 - B[4]
    def cap(img_, lt_):
        a = 1 - clamp((lt_ - sw) / 0.18)
        if a > 0:
            L = Image.new('RGBA', img_.size, (0, 0, 0, 0))
            speaker(L, 'you', -0.2, lt_)
            words_up(L, [('Wait…', wt('Wait', 'L4') - 0.06, BIG, INK), ('\n', 0, None, None),
                         ('tips', wt('tips', 'L4') - 0.06, SERIF_RED, RED), ('too?', wt('too', 'L4') - 0.06, SERIF_RED, RED)], t, y=240, lh=118)
            img_.alpha_composite(alpha_mul(L, a))
        if lt_ > sw:
            speaker(img_, 'claude', sw, lt_)
            words_up(img_, [('Cash,', wt('Cash', 'G2') - 0.06, BIG, INK), ('card,', wt('card', 'G2') - 0.06, BIG, INK), ('\n', 0, None, None),
                            ('tips.', wt('tips', 'G2') - 0.08, SERIF_RED, GREEN)], t, y=240, lh=118)
    clip_scene(img, lt, 'tips', max(0, lt - 0.5), 84, B[5] - B[4], 3, '// EVERY TIP', extra=cap, tilt_dir=-1, cy=1075, chh=780)

def s6_week(img, lt):
    t = B[5] + lt
    sw = wt('Three', 'G2') - 0.15 - B[5]
    def cap(img_, lt_):
        speaker(img_, 'claude', 0.0, lt_)
        a = 1 - clamp((lt_ - sw) / 0.18)
        if a > 0:
            L = Image.new('RGBA', img_.size, (0, 0, 0, 0))
            words_up(L, [('Your', wt('Your', 'G2') - 0.06, BIG, INK), ('real', wt('real', 'G2') - 0.06, BIG, INK), ('week?', wt('week', 'G2') - 0.08, SERIF_RED, RED)], t, y=240, lh=112)
            img_.alpha_composite(alpha_mul(L, a))
        if lt_ > sw:
            words_up(img_, [('+$340', wt('Three', 'G2') - 0.06, SERIF_RED, GREEN), ('more', wt('more', 'G2') - 0.06, BIG, INK), ('\n', 0, None, None),
                            ('than', wt('than', 'G2') - 0.06, MID, INK), ('you', wt('you', 'G2') - 0.06, MID, INK), ('guessed.', wt('guessed', 'G2') - 0.06, MID, RED)], t, y=240, lh=106)
        stamp_slam(img_, 'NOT A GUESS', 700, 1420, wt('guessed', 'G2') + 0.25 - B[5], lt_, rot=-7, size=92, col=GREEN)
    clip_scene(img, lt, 'week', lt, 0, B[6] - B[5], 4, '// YOUR WEEK', extra=cap, cy=975, cw=860, chh=1000)

CTA_BUILD = None
def s7_cta(img, lt):
    global CTA_BUILD
    t = B[6] + lt
    label(img, '// YOUR TURN', lt)
    draw_pole(img, lt, 930, 620, h=420, alpha=0.95)
    draw_scissors(img, lt, 880, 330, size=110, rot=-25)
    reveal_text(img, 'Comment', serif(150), RED, 56, 470, -0.05, lt, stagger=0.03)
    if CTA_BUILD is None:
        f = cond(270); w = int(ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength('BUILD', font=f)) + 90
        CTA_BUILD = sticker(w, 300, BRASS, r=30, ow=7, sh=16); ImageDraw.Draw(CTA_BUILD).text((w / 2, 150), 'BUILD', font=f, fill=INK, anchor='mm')
    bt = wt('BUILD', 'L5') - 0.1 - B[6]
    if lt > bt + 0.35:
        pk = 1 + 0.03 * math.sin((lt - bt) * 5.5); bb = CTA_BUILD.resize((int(CTA_BUILD.width * pk), int(CTA_BUILD.height * pk)), Image.LANCZOS)
        paste_c(img, rotate(bb, -3), 56 + CTA_BUILD.width / 2, 680)
    else: pop_in(img, CTA_BUILD, 56 + CTA_BUILD.width / 2, 680, bt, lt, rot=-3)
    words_up(img, [('+', wt('plus', 'L5') - 0.06, MID, INK), ('what', wt('what', 'L5') - 0.06, MID, INK), ('I', wt('I', 'L5') - 0.06, MID, INK),
                   ('should', wt('should', 'L5') - 0.06, MID, INK), ('build', wt('build', 'L5') - 0.06, MID, INK), ('next.', wt('next', 'L5') - 0.06, MID, RED)], t, y=880, lh=96, maxw=820)
    ck = ease((lt - 0.9) / 0.35)
    msg = 'BUILD gift cards for my shop'
    if ck > 0 and lt <= 2.75:
        box = sticker(960, 110, PAPER, r=55, ow=5, sh=9); bd = ImageDraw.Draw(box)
        bd.ellipse((20, 20, 90, 90), fill=INK); bd.text((55, 55), 'you', font=inter(24, 'Bold'), fill=PAPER, anchor='mm')
        n = int(len(msg) * ease((lt - 1.2) / 1.3))
        bd.text((112, 55), (msg[:n] + ('|' if int(lt * 4) % 2 == 0 else '')) if n else 'Add a comment…', font=inter(38, 'Bold'), fill=(INK if n else (150, 140, 128)), anchor='lm')
        bd.ellipse((960 - 110, 18, 960 - 36, 92), fill=(RED if n else (200, 190, 175))); bd.text((960 - 73, 55), '↑', font=ImageFont.truetype(DJ, 38), fill='white', anchor='mm')
        img.alpha_composite(alpha_mul(box, ck), (60, int(1110 + (1 - ck) * 50)))
        finger(img, 60 + 960 - 73, 1165, lt, 2.65, frm=(120, 110))
    if lt > 2.75:
        bub = sticker(960, 110, RED, r=55, ow=5, sh=9); bd2 = ImageDraw.Draw(bub)
        bd2.ellipse((20, 20, 90, 90), fill=PAPER); bd2.text((55, 55), 'you', font=inter(24, 'Bold'), fill=RED, anchor='mm')
        bd2.text((112, 55), msg, font=inter(40), fill=PAPER, anchor='lm')
        bd2.text((930, 55), '♥ 1', font=ImageFont.truetype(DJ, 34), fill=PAPER, anchor='rm')
        k = back((lt - 2.75) / 0.28); sc = 0.9 + 0.1 * k
        bb = bub.resize((int(bub.width * sc), int(bub.height * sc)), Image.LANCZOS)
        paste_c(img, bb, 60 + bub.width / 2, 1110 + bub.height / 2)
        finger(img, 60 + 960 - 73, 1165, lt, 2.65, frm=(120, 110))
    tt = 1.9
    if lt > tt:
        tm = sticker(960, 190, INK, r=28, ow=6, sh=12); d = ImageDraw.Draw(tm)
        d.text((40, 50), 'TOMORROW · DAY 4', font=mono(30), fill=(200, 190, 175), anchor='lm')
        d.text((40, 120), 'The cut they really want', font=inter(52), fill=PAPER, anchor='lm')
        fx = 560
        for i, lb in enumerate(['FADE', 'TAPER', 'CROP']):
            k = back((lt - tt - 0.3 - i * 0.12) / 0.3)
            fw = d.textlength(lb, font=mono(26)) + 30
            if lt > tt + 0.3 + i * 0.12:
                yy = 28 + (1 - min(1, k)) * 30
                d.rounded_rectangle((fx, yy, fx + fw, yy + 44), 22, fill=(BRASS if i == 0 else (60, 52, 44)))
                d.text((fx + fw / 2, yy + 22), lb, font=mono(26), fill=(INK if i == 0 else CREAM), anchor='mm')
            fx += fw + 10
        k = ease((lt - tt) / 0.35); img.alpha_composite(alpha_mul(tm, k), (int(60 - (1 - k) * 80), 1280))
    stamp_slam(img, 'DAY 3 DONE', 640, 1030, 3.05, lt, rot=-7, size=72, col=GREEN)
    tags(img, -1, lt)

SCENES = [s1_hook, s2_pain, s3_ask, s4_tap, s5_tips, s6_week, s7_cta]
NS = len(SCENES)
def base_frame(t):
    img = BG.copy()
    for i in range(NS):
        if B[i] <= t < B[i + 1] or i == NS - 1:
            if i == 0: SCENES[0](img, t)
            else: SCENES[i](img, t - B[i])
            break
    return img
XF = 0.2
def frame(t):
    img = None
    for b in B[1:-1]:
        if b - XF / 2 <= t < b + XF / 2:
            k = eio((t - (b - XF / 2)) / XF)
            img = Image.blend(base_frame(min(t, b - 1 / FPS)), base_frame(max(t, b)), k); break
    if img is None: img = base_frame(t)
    img.alpha_composite(GRAINS[int(t * FPS) % 4])
    return img

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for tt in sys.argv[2:]: frame(float(tt)).convert('RGB').save(f'{ROOT}/out/still_{tt}.jpg', quality=85)
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'part':
        i0, i1, fn = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', fn], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); sys.exit()
