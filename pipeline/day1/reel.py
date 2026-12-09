"""Day 1 of 8: digital loyalty card. 1080x1920, 30 fps. Cream paper house style + trailer motion (whip-in, tilt, push-in, glare, letter reveals)."""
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
    d.text((W - 60 - 110, y), 'DAY 1 OF 8', font=mono(26), fill=CREAM, anchor='mm')

TAGS = ['PAPER CARD', 'ONE MESSAGE', 'TAP TO STAMP', 'HOME SCREEN', 'FREE CUT']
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

# ---------------- paper stamp card (drawn object for the pain beat)
def make_paper():
    w, h = 820, 500
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=(247, 240, 222), outline=INK, width=6)
    # coffee ring + creases
    ring = Image.new('RGBA', (w, h), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
    rd.ellipse((560, 260, 760, 460), outline=(170, 120, 70, 90), width=14); ring = ring.filter(ImageFilter.GaussianBlur(3)); c.alpha_composite(ring)
    d.line((300, 0, 340, h), fill=(225, 214, 192), width=3); d.line((0, 200, w, 230), fill=(225, 214, 192), width=3)
    d.text((40, 56), 'BLADE & BRUSH', font=inter(44), fill=INK, anchor='lm')
    d.text((40, 108), 'loyalty card · 10th cut free', font=serif(34, 600), fill=(120, 100, 80), anchor='lm')
    for i in range(10):
        x, y = 70 + (i % 5) * 145, 200 + (i // 5) * 140
        d.ellipse((x, y, x + 100, y + 100), outline=INK, width=4)
        if i < 7:
            st = Image.new('RGBA', (100, 100), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.ellipse((8, 8, 92, 92), outline=(200, 50, 40, 230), width=7); sd.text((50, 52), '✂', font=ImageFont.truetype(DJ, 46), fill=(200, 50, 40, 230), anchor='mm')
            st = st.rotate(random.Random(i).randint(-30, 30), resample=Image.BICUBIC); c.alpha_composite(st, (x, y))
    return c
PAPERCARD = make_paper()
def torn_halves():
    w, h = PAPERCARD.size; r = random.Random(11)
    pts = [(w * 0.52 + r.randint(-26, 26), y) for y in range(0, h + 1, 25)]
    left = Image.new('L', (w, h), 0); ImageDraw.Draw(left).polygon([(0, 0)] + pts + [(0, h)], fill=255)
    right = Image.new('L', (w, h), 0); ImageDraw.Draw(right).polygon([(w, 0)] + pts + [(w, h)], fill=255)
    L = PAPERCARD.copy(); L.putalpha(Image.composite(PAPERCARD.getchannel('A'), Image.new('L', (w, h), 0), left))
    R = PAPERCARD.copy(); R.putalpha(Image.composite(PAPERCARD.getchannel('A'), Image.new('L', (w, h), 0), right))
    # torn white fibre edge
    for im, sgn in ((L, 1), (R, -1)):
        d = ImageDraw.Draw(im); d.line(pts, fill=(255, 255, 250), width=7)
    return L, R
HALF_L, HALF_R = torn_halves()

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

# ---------------- scenes
B = [0.0, 3.45, 7.05, 10.30, 14.35, 16.95, 19.75, TOTAL]
SERIF_RED = serif(104); BIG = inter(100); MID = inter(78)

def s1_hook(img, t):
    label(img, '// LOYALTY CARD', t + 0.35)
    # paper card sneaks in from the left at the end (the pain beat follows)
    # real tool, already moving on frame 0: push-in + gentle float, tap lands at 0.45 s
    ct = t; src = clip_frame('hook', ct)
    tap_k = clamp((t - 0.45) / 0.18); shake = math.sin(tap_k * math.pi * 3) * 10 * (1 - tap_k) if 0 < tap_k < 1 else 0
    zoom = 1.06 + 0.10 * eio(t / 3.4)
    card = screen_card(src, 112, W_=900, H_=880, tilt=-0.16 + 0.12 * eio(t / 3.4), zoom=zoom, pan=0.0, glare_t=t / 2.2)
    place_card(img, card, W / 2 + 10 + shake, 1030 + math.sin(t * 2) * 6 - 20 * eio(t / 3.4) + shake * 0.5)
    # "+1 stamp" chip pops when the stamp lands
    if t > 0.62:
        pop_in(img, chip('+1 STAMP', fill=GREEN, f=inter(44)), 250, 600 - 10 * eio((t - 0.62) / 2), 0.62, t, rot=-6)
    pk = ease((t - 2.55) / 0.55)
    if pk > 0:
        pc = PAPERCARD.resize((500, 305), Image.LANCZOS)
        place_card(img, pc, -260 + pk * 470, 1330 - pk * 40, rot=16 - 8 * pk, hard=10)
    # claim, word by word
    words_up(img, [('Barbers:', -1.0, SERIF_RED, RED), ('\n', 0, None, None),
                   ('Your', wt('your', 'L1') - 0.05, BIG, INK), ('stamp', wt('stamp', 'L1') - 0.05, BIG, INK), ('card', wt('card', 'L1') - 0.05, BIG, INK), ('\n', 0, None, None),
                   ('now', wt('now', 'L1') - 0.05, BIG, INK), ('on', wt('on', 'L1') - 0.05, BIG, INK), ('their', wt('their', 'L1') - 0.05, BIG, INK)],
             t, y=150, lh=116)
    # accent word "phone." in red italic serif with a self-drawing underline
    t0 = wt('phone', 'L1') - 0.08
    if t > t0:
        d = ImageDraw.Draw(img); x0 = 60 + d.textlength('now on their ', font=BIG)
        reveal_text(img, 'phone.', serif(112), RED, x0, 150 + 116 * 2 + 92, t0, t, stagger=0.025)
        uk = ease((t - t0 - 0.2) / 0.35); d.line((x0, 150 + 116 * 2 + 112, x0 + 300 * uk, 150 + 116 * 2 + 106), fill=RED, width=8)
    tags(img, 2, t)

def s2_pain(img, lt):
    t = B[1] + lt
    label(img, '// THE PROBLEM', lt)
    words_up(img, [('Paper', wt('paper', 'L2') - 0.06, BIG, INK), ('cards?', wt('cards', 'L2') - 0.06, SERIF_RED, RED)], t, y=170, lh=116)
    # the paper card: slides to centre, wobbles, then rips in half on "cards?"
    rip = wt('cards', 'L2') + 0.25 - B[1]
    cx, cy = W / 2, 930
    if lt < rip:
        k = ease((lt + 0.15) / 0.45)
        wob = math.sin(lt * 14) * 3 * (lt / rip)
        x = -120 + (cx + 120) * k; rot = 8 * (1 - k) + wob
        place_card(img, PAPERCARD, x, cy, rot=rot, hard=14)
    else:
        rk = lt - rip; e = ease(rk / 0.5)
        fall = 0.5 * 1100 * max(0, rk - 0.7) ** 2
        for half, sgn in ((HALF_L, -1), (HALF_R, 1)):
            place_card(img, half, cx + sgn * (40 + 160 * e), cy + fall * (1 if sgn < 0 else 0.8) + 20 * e, rot=-sgn * (6 + 18 * e + 14 * max(0, rk - 0.5)), hard=14)
        # paper bits
        r = random.Random(5)
        for i in range(14):
            a = r.uniform(-1.2, 1.2) - math.pi / 2; v = r.uniform(200, 520)
            px = cx + math.cos(a) * v * e + r.uniform(-20, 20); py = cy + math.sin(a) * v * e + 900 * rk * rk
            if rk < 1.3:
                ImageDraw.Draw(img).polygon([(px, py), (px + 16, py + 4), (px + 6, py + 18)], fill=(247, 240, 222), outline=INK)
    # three verdict stamps, synced to the words
    stamp_slam(img, 'LOST', 300, 640, wt('Lost', 'L2') - 0.03 - B[1], lt, rot=-9)
    stamp_slam(img, 'WASHED', 700, 1180, wt('Washed', 'L2') - 0.03 - B[1], lt, rot=7)
    stamp_slam(img, 'FORGOTTEN', W / 2, 1380, wt('Forgotten', 'L2') - 0.03 - B[1], lt, rot=-4, size=110)
    tags(img, 0, lt)

PROMPT = "Make my barbershop stamp card digital. Tap to stamp, every 10th cut free, saves to their home screen."
def s3_ask(img, lt):
    t = B[2] + lt
    label(img, '// ONE MESSAGE', lt)
    words_up(img, [('So', wt('So', 'L3') - 0.06, BIG, INK), ('I', wt('I', 'L3') - 0.06, BIG, INK), ('asked', wt('asked', 'L3') - 0.06, BIG, INK),
                   ('\n', 0, None, None), ('Claude:', wt('Claude', 'L3') - 0.08, SERIF_RED, RED)], t, y=170, lh=120)
    # Claude prompt box whips in, the message types itself, then a tap on send
    xo, bl, tl = whip(lt)
    bw, bh = 900, 450
    box = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), 34, fill=(36, 31, 27), outline=INK, width=6)
    d.ellipse((34, 32, 74, 72), fill=(217, 119, 87)); d.text((54, 52), '✳', font=ImageFont.truetype(DJ, 26), fill='white', anchor='mm')
    d.text((92, 52), 'Claude', font=inter(34, 'Bold'), fill=(240, 232, 220), anchor='lm')
    d.text((bw - 36, 52), 'one message', font=mono(24, False), fill=(150, 140, 128), anchor='rm')
    ty0 = 0.35; n = int(len(PROMPT) * clamp((lt - ty0) / 2.3))
    s = PROMPT[:n]; f = inter(44, 'Bold'); lines = []; line = ''
    for w_ in s.split(' '):
        tr = (line + ' ' + w_).strip()
        if d.textlength(tr, font=f) > bw - 90: lines.append(line); line = w_
        else: line = tr
    lines.append(line)
    for i, ln in enumerate(lines): d.text((44, 120 + i * 62), ln, font=f, fill=(245, 240, 232))
    if n < len(PROMPT) and int(lt * 4) % 2 == 0:
        cx_ = 44 + d.textlength(lines[-1], font=f) + 6; d.rectangle((cx_, 128 + (len(lines) - 1) * 62, cx_ + 5, 172 + (len(lines) - 1) * 62), fill=(217, 119, 87))
    send_t = ty0 + 2.45; sent = lt > send_t
    d.ellipse((bw - 120, bh - 120, bw - 36, bh - 36), fill=((217, 119, 87) if n >= len(PROMPT) else (90, 80, 72)))
    d.text((bw - 78, bh - 78), '↑', font=ImageFont.truetype(DJ, 44), fill='white', anchor='mm')
    if sent:
        k = ease((lt - send_t) / 0.4)
        d.rounded_rectangle((44, bh - 112, 44 + 330 * k, bh - 50), 31, fill=(46, 170, 80))
        if k > 0.6: d.text((70, bh - 81), 'Building it…', font=inter(32, 'Bold'), fill='white', anchor='lm')
    rot_ = -2.5 + tl * 6
    place_card(img, box, W / 2 + 10 + xo, 960, blur=bl, rot=rot_)
    # finger tap on send
    if send_t - 0.45 < lt < send_t + 0.6:
        ox, oy = bw / 2 - 78, bh / 2 - 78; ra = math.radians(rot_)
        bx = W / 2 + 10 + xo + ox * math.cos(ra) + oy * math.sin(ra); by = 960 - ox * math.sin(ra) + oy * math.cos(ra)
        tk = ease((lt - (send_t - 0.45)) / 0.45); dd = ImageDraw.Draw(img)
        fx, fy = bx + (1 - tk) * 150, by + (1 - tk) * 140; pr = 0.8 if send_t < lt < send_t + 0.1 else 1
        r = 34 * pr; dd.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(255, 255, 255, 230), outline=INK, width=4)
        rk = (lt - send_t) / 0.45
        if 0 < rk < 1:
            rr = 40 + rk * 110; ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).ellipse((bx - rr, by - rr, bx + rr, by + rr), outline=RED + (int(230 * (1 - rk)),), width=7); img.alpha_composite(ov)
    draw_scissors(img, lt, 930, 1420, size=90, rot=-30, alpha=0.9)
    tags(img, 1, lt)

def clip_scene(img, lt, mode, ct, y_css, dur, caption, accent, tag_i, lbl, extra=None, tilt_dir=1):
    label(img, lbl, lt)
    xo, bl, tl = whip(lt)
    out = ease((lt - (dur - 0.2)) / 0.2)
    zoom = 1.0 + 0.08 * (lt / dur); pan = -0.12 + 0.24 * (lt / dur)
    card = screen_card(clip_frame(mode, ct), y_css, W_=900, H_=860, tilt=tilt_dir * (tl + 0.10 * math.sin(lt * 1.3)), zoom=zoom, pan=pan, glare_t=lt / dur)
    place_card(img, card, W / 2 + 5 + xo - out * 200, 1010 + math.sin(lt * 2) * 6, blur=bl + out * 8, alpha=1 - out * 0.6)
    if extra: extra(img, lt)
    tags(img, tag_i, lt)

def s4_built(img, lt):
    t = B[3] + lt
    def cap(img_, lt_):
        words_up(img_, [('Done.', wt('Done', 'G1') - 0.06, SERIF_RED, RED), ('\n', 0, None, None),
                        ('Tap', wt('Tap', 'G1') - 0.06, BIG, INK), ('to', wt('to', 'G1') - 0.06, BIG, INK), ('stamp.', wt('stamp', 'G1') - 0.06, BIG, INK)], t, y=170, lh=124)
        if t > wt('Every', 'G1') - 0.1:
            pop_in(img_, chip('EVERY 10TH CUT FREE', fill=RED, f=inter(42)), W / 2 + 60, 1420, wt('Every', 'G1') - 0.1 - B[3], lt, rot=-3)
    clip_scene(img, lt, 'stamp', lt + 0.0, 150, B[4] - B[3], None, None, 2, '// CLAUDE BUILT IT', extra=cap)

def s5_home(img, lt):
    t = B[4] + lt
    def cap(img_, lt_):
        # viewer doubt as a "you" bubble
        k = back((lt_ - 0.05) / 0.3)
        if k > 0:
            bub = sticker(760, 120, PAPER, r=60, ow=5, sh=9); bd = ImageDraw.Draw(bub)
            bd.text((40, 60), 'you:', font=mono(30), fill=(140, 128, 112), anchor='lm')
            bd.text((140, 60), 'Wait…', font=serif(62), fill=RED, anchor='lm')
            pop_in(img_, bub, 60 + 385, 220, 0.05, lt_)
        words_up(img_, [('Saves', wt('saves', 'L4') - 0.06, BIG, INK), ('to', wt('to', 'L4') - 0.06, BIG, INK), ('their', wt('their', 'L4') - 0.06, BIG, INK), ('home', wt('home', 'L4') - 0.06, BIG, INK),
                        ('screen?', wt('screen', 'L4') - 0.06, BIG, INK)], t, y=330, lh=116)
    clip_scene(img, lt, 'home', lt + 0.05, 440 - 440 * eio((lt - 0.95) / 0.45), B[5] - B[4], None, None, 3, '// NO APP STORE', extra=cap, tilt_dir=-1)

def s6_free(img, lt):
    t = B[5] + lt
    def cap(img_, lt_):
        words_up(img_, [('Like', wt('Like', 'G2') - 0.06, BIG, INK), ('an', wt('an', 'G2') - 0.06, BIG, INK), ('app.', wt('app', 'G2') - 0.08, SERIF_RED, RED)], t, y=170, lh=116)
        pop_in(img_, chip('NO DOWNLOAD', fill=INK, f=inter(42)), 300, 360, wt('No', 'G2') - 0.08 - B[5], lt_, rot=-4)
        pop_in(img_, chip('10 / 10 · FREE CUT', fill=GREEN, f=inter(42)), 700, 1440, 0.9, lt_, rot=3)
    clip_scene(img, lt, 'free', lt, 150, B[6] - B[5], None, None, 4, '// THE 10TH CUT', extra=cap)

CTA_BUILD = None
def s7_cta(img, lt):
    global CTA_BUILD
    t = B[6] + lt
    label(img, '// YOUR TURN', lt)
    draw_pole(img, lt, 930, 620, h=420, alpha=0.95)
    draw_scissors(img, lt, 880, 330, size=110, rot=-25)
    t0 = -0.05
    reveal_text(img, 'Comment', serif(150), RED, 56, 470, t0, lt, stagger=0.03)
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
    # tomorrow tease
    tt = wt('Tomorrow', 'L5') - 0.1 - B[6]
    if lt > tt:
        tm = sticker(900, 150, INK, r=28, ow=6, sh=12); d = ImageDraw.Draw(tm)
        d.text((40, 48), 'TOMORROW · DAY 2', font=mono(30), fill=(200, 190, 175), anchor='lm')
        d.text((40, 104), 'The no-show fixer', font=inter(52), fill=PAPER, anchor='lm')
        k = ease((lt - tt) / 0.35); img.alpha_composite(alpha_mul(tm, k), (int(60 - (1 - k) * 80), 1110))
    # comment box typing
    ck = ease((lt - 0.9) / 0.35)
    if ck > 0:
        box = sticker(960, 110, PAPER, r=55, ow=5, sh=9); bd = ImageDraw.Draw(box)
        bd.ellipse((20, 20, 90, 90), fill=INK); bd.text((55, 55), 'you', font=inter(24, 'Bold'), fill=PAPER, anchor='mm')
        msg = 'BUILD a waitlist for my shop'; n = int(len(msg) * ease((lt - 1.3) / 1.4))
        if lt > 2.95: n = 0
        bd.text((112, 55), (msg[:n] + ('|' if int(lt * 4) % 2 == 0 else '')) if n else 'Add a comment…', font=inter(38, 'Bold'), fill=(INK if n else (150, 140, 128)), anchor='lm')
        bd.ellipse((960 - 110, 18, 960 - 36, 92), fill=(RED if n else (200, 190, 175))); bd.text((960 - 73, 55), '↑', font=ImageFont.truetype(DJ, 38), fill='white', anchor='mm')
        img.alpha_composite(alpha_mul(box, ck), (60, int(1310 + (1 - ck) * 50)))
        send = 2.85
        if send - 0.45 < lt < send + 0.6:
            dd = ImageDraw.Draw(img); bx, by = 60 + 960 - 70, 1365; tk = ease((lt - (send - 0.45)) / 0.45)
            fx, fy = bx + (1 - tk) * 120, by + (1 - tk) * 110; r = 32 * (0.8 if send < lt < send + 0.1 else 1)
            dd.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(255, 255, 255, 235), outline=INK, width=4)
            rk = (lt - send) / 0.45
            if 0 < rk < 1:
                rr = 36 + rk * 100; ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
                ImageDraw.Draw(ov).ellipse((bx - rr, by - rr, bx + rr, by + rr), outline=RED + (int(230 * (1 - rk)),), width=7); img.alpha_composite(ov)
    if lt > 2.95:
        bub = sticker(960, 110, RED, r=55, ow=5, sh=9); bd2 = ImageDraw.Draw(bub)
        bd2.ellipse((20, 20, 90, 90), fill=PAPER); bd2.text((55, 55), 'you', font=inter(24, 'Bold'), fill=RED, anchor='mm')
        bd2.text((112, 55), 'BUILD a waitlist for my shop', font=inter(40), fill=PAPER, anchor='lm')
        bd2.text((930, 55), '♥ 1', font=ImageFont.truetype(DJ, 34), fill=PAPER, anchor='rm')
        pop_in(img, bub, 60 + bub.width / 2, 1310 + bub.height / 2, 2.95, lt, dur=0.3)
    if lt > 3.0:
        stamp_slam(img, 'DAY 1 DONE', 640, 1010, 3.3, lt, rot=-7, size=72, col=GREEN)
    tags(img, -1, lt)

SCENES = [s1_hook, s2_pain, s3_ask, s4_built, s5_home, s6_free, s7_cta]
def base_frame(t):
    img = BG.copy()
    for i in range(7):
        if B[i] <= t < B[i + 1] or i == 6:
            if i == 0: SCENES[0](img, t)
            else: SCENES[i](img, t - B[i])
            break
    return img
SCN_T0 = 0
XF = 0.2
def frame(t):
    img = None
    for b in B[1:-1]:
        if b - XF / 2 <= t < b + XF / 2:
            k = eio((t - (b - XF / 2)) / XF)
            img = Image.blend(base_frame(min(t, b - 1 / FPS)), base_frame(max(t, b)), k); break
    if img is None: img = base_frame(t)
    # fade out the last 0.35 s to the hook-like cream (loops cleanly)
    img.alpha_composite(GRAINS[int(t * FPS) % 4])
    return img

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for tt in sys.argv[2:]: frame(float(tt)).convert('RGB').save(f'{ROOT}/out/still_{tt}.jpg', quality=85)
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'part':   # render a frame range: part i0 i1 file
        i0, i1, fn = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', fn], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
        p.stdin.close(); p.wait(); sys.exit()
