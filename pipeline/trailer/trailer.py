"""Series trailer: '8 things to build for your barbershop with Claude'. 1080x1920, 30 fps."""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
ROBO = '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
SERIF = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
INTER = '/usr/share/fonts/opentype/inter/'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
DJ = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def cond(size, wght=900, wdth=75):
    f = ImageFont.truetype(ROBO, size); f.set_variation_by_axes([wght, wdth]); return f
def serif(size):
    f = ImageFont.truetype(SERIF, size); f.set_variation_by_axes([600]); return f
def inter(size, w='Bold'): return ImageFont.truetype(f'{INTER}InterDisplay-{w}.otf', size)

SALMON = (240, 128, 104); RED = (226, 72, 56); WHITE = (245, 240, 232); INK = (20, 20, 22); GREEN = (46, 170, 80)
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# ---------------- background: dark barbershop mood (vignette, warm window glow, grain)
def make_bg():
    bg = Image.new('RGB', (W, H), (16, 15, 17))
    glow = Image.new('RGB', (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    g.rectangle((180, 260, 900, 980), fill=(70, 58, 50))               # window light
    for x in range(180, 900, 90): g.rectangle((x, 260, x + 8, 980), fill=(30, 27, 26))  # blinds
    for y in range(260, 980, 60): g.rectangle((180, y, 900, y + 5), fill=(40, 35, 33))
    # barber chair silhouette
    g.rounded_rectangle((380, 900, 700, 1120), 40, fill=(8, 8, 9))
    g.rounded_rectangle((420, 760, 660, 940), 50, fill=(8, 8, 9))
    g.rectangle((525, 1120, 555, 1300), fill=(8, 8, 9)); g.ellipse((430, 1280, 650, 1340), fill=(8, 8, 9))
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, glow, 0.95)
    bg = Image.eval(bg, lambda v: min(255, int(v * 1.35)))
    vig = Image.new('L', (W, H), 0); ImageDraw.Draw(vig).ellipse((-300, -200, W + 300, H + 200), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(220))
    bg = Image.composite(bg, Image.new('RGB', (W, H), (6, 6, 7)), vig)
    return bg.convert('RGBA')
BG = make_bg()
rng = random.Random(7)
GRAINS = []
for k in range(4):
    n = Image.effect_noise((W // 2, H // 2), 22).resize((W, H)).convert('L')
    GRAINS.append(Image.merge('RGBA', (n, n, n, Image.new('L', (W, H), 14))))

# ---------------- the 8 tool preview cards (mockups of what each day will build)
def card_base(title):
    c = Image.new('RGBA', (860, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 859, 419), 26, fill=(250, 246, 240))
    d.rounded_rectangle((0, 0, 859, 56), 26, fill=(232, 224, 212)); d.rectangle((0, 30, 859, 56), fill=(232, 224, 212))
    for i, col in enumerate([(236, 95, 87), (245, 190, 79), (98, 197, 84)]): d.ellipse((22 + i * 26, 20, 38 + i * 26, 36), fill=col)
    d.text((110, 28), title, font=ImageFont.truetype(MONO, 22), fill=(110, 100, 90), anchor='lm')
    d.text((836, 28), 'preview', font=ImageFont.truetype(MONO, 20), fill=(170, 160, 150), anchor='rm')
    return c, d

def c_loyalty():
    c, d = card_base('Blade & Brush · loyalty card')
    d.text((50, 110), 'Stamps', font=inter(40), fill=INK, anchor='lm'); d.text((810, 110), '7 / 10', font=inter(40), fill=RED, anchor='rm')
    for i in range(10):
        x, y = 70 + (i % 5) * 150, 190 + (i // 5) * 120
        d.ellipse((x, y, x + 96, y + 96), outline=INK, width=5, fill=(INK if i < 7 else (250, 246, 240)))
        if i < 7: d.text((x + 48, y + 48), '✂', font=ImageFont.truetype(DJ, 46), fill=(250, 246, 240), anchor='mm')
        if i == 9: d.text((x + 48, y + 48), 'FREE', font=inter(24, 'Black'), fill=RED, anchor='mm')
    return c
def c_noshow():
    c, d = card_base('Reminder · SMS')
    d.rounded_rectangle((50, 100, 640, 240), 30, fill=(229, 229, 234))
    d.text((80, 135), 'Skin fade tomorrow at 14:30.', font=inter(34), fill=INK); d.text((80, 180), 'Reply Y to confirm, N to cancel.', font=inter(30, 'Bold'), fill=(90, 90, 95))
    d.rounded_rectangle((640, 270, 810, 340), 30, fill=(52, 120, 246)); d.text((725, 305), 'Y', font=inter(38, 'Black'), fill='white', anchor='mm')
    d.rounded_rectangle((50, 300, 400, 370), 35, fill=GREEN); d.text((225, 335), 'Confirmed ✓', font=inter(32, 'Black'), fill='white', anchor='mm')
    return c
def c_picker():
    c, d = card_base('Which cut do you want?')
    for i, n in enumerate(['Skin fade', 'Taper', 'Crop', 'Buzz']):
        x = 40 + i * 200; on = i == 0
        d.rounded_rectangle((x, 100, x + 180, 330), 22, fill=(INK if on else (238, 232, 222)), outline=INK, width=4)
        d.ellipse((x + 50, 130, x + 130, 210), fill=((250, 246, 240) if on else (200, 190, 178)))
        d.pieslice((x + 45, 120, x + 135, 200), 180, 360, fill=((120, 110, 100) if on else (90, 80, 72)))
        d.text((x + 90, 270), n, font=inter(30), fill=((250, 246, 240) if on else INK), anchor='mm')
    d.text((430, 375), 'Show this to your barber →', font=inter(30), fill=RED, anchor='mm')
    return c
def c_menu():
    c, d = card_base('Price menu · scan the QR')
    for i, (n, p) in enumerate([('Classic cut', '€15'), ('Skin fade', '€18'), ('+ Beard', '€8'), ('+ Hot towel', '€5')]):
        y = 100 + i * 72; d.text((50, y + 30), n, font=inter(36), fill=INK, anchor='lm'); d.text((520, y + 30), p, font=inter(36, 'Black'), fill=RED, anchor='rm')
    q = random.Random(3)
    for yy in range(10):
        for xx in range(10):
            if q.random() > .5 or (xx < 3 and yy < 3) or (xx > 6 and yy < 3) or (xx < 3 and yy > 6):
                d.rectangle((600 + xx * 21, 110 + yy * 21, 620 + xx * 21, 130 + yy * 21), fill=INK)
    return c
def c_queue():
    c, d = card_base('Walk-in queue · live')
    d.text((60, 220), '#3', font=cond(200), fill=INK, anchor='lm'); d.text((330, 180), "You're next-ish", font=inter(36), fill=INK, anchor='lm')
    d.text((330, 240), '≈ 25 min', font=inter(52, 'Black'), fill=RED, anchor='lm')
    for i, n in enumerate(['1  Marco — in the chair', '2  Ivan', '3  You']):
        d.text((60, 330 + i * 0), '', font=inter(10))
    d.rounded_rectangle((60, 320, 800, 380), 30, fill=(238, 232, 222)); d.rounded_rectangle((60, 320, 470, 380), 30, fill=GREEN)
    return c
def c_tip():
    c, d = card_base('Tip your barber')
    for i, a in enumerate(['€2', '€5', '€10']):
        x = 60 + i * 260; on = i == 1
        d.rounded_rectangle((x, 120, x + 220, 260), 28, fill=(INK if on else (238, 232, 222)), outline=INK, width=4)
        d.text((x + 110, 190), a, font=inter(64, 'Black'), fill=((250, 246, 240) if on else INK), anchor='mm')
    d.rounded_rectangle((60, 300, 800, 380), 40, fill=GREEN); d.text((430, 340), 'Thank you! ✂', font=inter(40, 'Black'), fill='white', anchor='mm')
    return c
def c_review():
    c, d = card_base('How was your cut?')
    for i in range(5):
        x = 120 + i * 130
        pts = [(x + (58 if j % 2 == 0 else 24) * math.sin(math.pi * j / 5), 190 - (58 if j % 2 == 0 else 24) * math.cos(math.pi * j / 5)) for j in range(10)]
        d.polygon(pts, fill=(245, 190, 40))
    d.rounded_rectangle((60, 290, 800, 370), 40, fill=INK); d.text((430, 330), 'Post it on Google →', font=inter(38, 'Black'), fill='white', anchor='mm')
    return c
def c_money():
    c, d = card_base('This week · example')
    vals = [6, 9, 7, 11, 14, 12]
    for i, v in enumerate(vals):
        x = 70 + i * 90; d.rounded_rectangle((x, 370 - v * 18, x + 60, 370), 10, fill=(INK if i < 5 else RED))
        d.text((x + 30, 395), 'MTWTFS'[i], font=inter(22), fill=(120, 110, 100), anchor='mm')
    d.text((810, 140), '59 cuts', font=inter(40), fill=INK, anchor='rm'); d.text((810, 210), '€1,062', font=inter(64, 'Black'), fill=GREEN, anchor='rm')
    d.text((810, 270), 'avg €18 / cut', font=inter(28), fill=(120, 110, 100), anchor='rm')
    return c

ITEMS = [
    ('LOYALTY', 'card', 'Every 10th cut free. Lives on their phone, not in their wallet.', c_loyalty),
    ('NO-SHOW', 'fixer', 'Reminds every booking. Empty chairs get filled.', c_noshow),
    ('MONEY', 'tracker', 'Know exactly what you made this week.', c_money),
    ('CUT', 'picker', 'Clients tap the cut they want. No more guessing.', c_picker),
    ('PRICE', 'menu', 'Your prices on a QR code. Add-ons sell themselves.', c_menu),
    ('WALK-IN', 'queue', '"You\'re #3, about 25 min." Live on a screen.', c_queue),
    ('TIP', 'jar', 'A QR at the mirror. Tips without cash.', c_tip),
    ('REVIEW', 'booster', 'Happy clients go to Google. Unhappy ones talk to you.', c_review),
]
CARDS = [it[3]() for it in ITEMS]

def place_card(img, k, x, y, tilt, alpha=1.0, scale=1.0):
    c = CARDS[k]
    if scale != 1: c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    sh = Image.new('RGBA', (c.width + 80, c.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((40, 60, c.width + 40, c.height + 50), 30, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(20)); sh.alpha_composite(c, (40, 40))
    sh = sh.rotate(tilt, expand=True, resample=Image.BICUBIC)
    if alpha < 1: sh.putalpha(Image.eval(sh.getchannel('A'), lambda a: int(a * alpha)))
    img.alpha_composite(sh, (int(x - sh.width / 2), int(y - sh.height / 2)))

def header(img, t, big=False):
    d = ImageDraw.Draw(img)
    cy = 200
    d.text((W / 2, cy), '8', font=cond(150), fill=WHITE, anchor='mm')
    d.text((W / 2, cy + 105), 'things to build for your', font=serif(46), fill=(220, 210, 200), anchor='mm')
    d.text((W / 2, cy + 160), 'BARBERSHOP WITH CLAUDE', font=cond(64), fill=WHITE, anchor='mm')

def rail(img, cur):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(MONO, 26)
    for i in range(8):
        y = 560 + i * 44; on = i == cur
        d.text((W - 40, y), f'0{i + 1}', font=f, fill=(RED if on else (120, 112, 106)), anchor='rm')
        if on: d.line((W - 110, y, W - 90, y), fill=RED, width=4)

def item_text(img, k, t):
    big, sm, desc = ITEMS[k][:3]; d = ImageDraw.Draw(img)
    k1 = back(t / 0.22); x0 = 50 - (1 - k1) * 120
    d.text((x0, 1130), big, font=cond(190), fill=WHITE, anchor='ls')
    if t > 0.08: d.text((x0 + 6, 1280), sm, font=serif(150), fill=SALMON, anchor='ls')
    if t > 0.18:
        f = inter(40, 'Bold'); words = desc.split(); line, yy = '', 1340
        for w in words:
            tr = (line + ' ' + w).strip()
            if d.textlength(tr, font=f) > 940: d.text((50, yy), line, font=f, fill=(225, 218, 208)); line, yy = w, yy + 54
            else: line = tr
        d.text((50, yy), line, font=f, fill=(225, 218, 208))
        d.rounded_rectangle((50, yy + 80, 300, yy + 136), 28, fill=RED)
        d.text((175, yy + 108), f'DAY {k + 1}', font=inter(34, 'Black'), fill='white', anchor='mm')


# ---------------- hook accents: a barber pole glow + snipping scissors (subtle)
def draw_pole(img, t, x=110, y0=560, h=520, w=70, alpha=0.55):
    pole = Image.new('RGBA', (w, h), (0, 0, 0, 0)); pd = ImageDraw.Draw(pole)
    off = (t * 120) % 90
    for k in range(-2, h // 30 + 4):
        yy = k * 30 - off * 0.0
    stripes = Image.new('RGBA', (w * 3, h * 2), (240, 232, 220, 255)); sd = ImageDraw.Draw(stripes)
    cols = [(200, 50, 45), (240, 232, 220), (40, 80, 160), (240, 232, 220)]
    for i in range(-10, 60):
        yy = i * 22 + (t * 90) % 88
        sd.polygon([(0, yy), (w * 3, yy - w * 1.2), (w * 3, yy - w * 1.2 + 22), (0, yy + 22)], fill=cols[i % 4])
    stripes = stripes.crop((w, 200, 2 * w, 200 + h))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), w // 2, fill=255)
    pole.paste(stripes, (0, 0), m)
    glow = Image.new('RGBA', (w + 240, h + 240), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((120, 120, 120 + w, 120 + h // 2), w // 2, fill=(220, 60, 50, 150))
    gd.rounded_rectangle((120, 120 + h // 2, 120 + w, 120 + h), w // 2, fill=(50, 90, 200, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.alpha_composite(glow, (x - 120 - w // 2, y0 - 120))
    cap = Image.new('RGBA', (w + 20, 34), (0, 0, 0, 0)); ImageDraw.Draw(cap).rounded_rectangle((0, 0, w + 19, 33), 12, fill=(70, 66, 64, 255))
    layer.alpha_composite(pole, (x - w // 2, y0)); layer.alpha_composite(cap, (x - w // 2 - 10, y0 - 26)); layer.alpha_composite(cap, (x - w // 2 - 10, y0 + h - 8))
    layer.putalpha(Image.eval(layer.getchannel('A'), lambda a: int(a * alpha)))
    img.alpha_composite(layer)

def draw_scissors(img, t, cx=250, cy=1520, size=210, alpha=0.6, rot=25):
    L = Image.new('RGBA', (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c = size; open_a = 14 + 12 * math.sin(t * 9)   # snipping
    col = (232, 224, 212, 255)
    for sgn in (1, -1):
        a = math.radians(sgn * open_a)
        tip = (c + math.cos(a) * size * 0.95, c - math.sin(a) * size * 0.95)
        n = (-math.sin(a), -math.cos(a))
        base1 = (c + n[0] * 12, c + n[1] * 12); base2 = (c - n[0] * 12, c - n[1] * 12)
        d.polygon([base1, tip, base2], fill=col)
        hx, hy = c - math.cos(-a) * size * 0.42, c + math.sin(a) * size * 0.42 * -1
        hx = c - math.cos(a) * size * 0.45; hy = c + math.sin(a) * size * 0.45
        d.line([(c, c), (hx, hy)], fill=col, width=14)
        d.ellipse((hx - 42, hy - 32, hx + 42, hy + 32), outline=col, width=12)
    d.ellipse((c - 10, c - 10, c + 10, c + 10), fill=(120, 110, 100, 255))
    L = L.rotate(rot, resample=Image.BICUBIC)
    L.putalpha(Image.eval(L.getchannel('A'), lambda v: int(v * alpha)))
    img.alpha_composite(L, (int(cx - size), int(cy - size)))


def _txt_layer(text, font, fill, pad=10):
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1))); bb = tmp.textbbox((0, 0), text, font=font)
    L = Image.new('RGBA', (bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((pad - bb[0], pad - bb[1]), text, font=font, fill=fill); return L
CTA_COMMENT = _txt_layer('Comment', serif(150), SALMON)
_b = _txt_layer('BUILD', cond(260), INK, pad=0)
CTA_BUILD = Image.new('RGBA', (_b.width + 80, _b.height + 60), (0, 0, 0, 0))
ImageDraw.Draw(CTA_BUILD).rounded_rectangle((0, 0, CTA_BUILD.width - 1, CTA_BUILD.height - 1), 30, fill=SALMON)
CTA_BUILD.alpha_composite(_b, (40, 30))
CTA_SUB1 = _txt_layer('+ the one you want first.', inter(52), WHITE)
CTA_SUB2 = _txt_layer('Day 1 drops tomorrow. Follow so you don\'t miss one.', inter(40, 'Bold'), (210, 202, 192))


# ---------------- real screenshots of the 8 tools (built in tools/index.html)
import numpy as np
SHOTS = []
for _i in range(1, 9):
    _im = Image.open(f'{ROOT}/shots/s{_i}.png').convert('RGBA').crop((0, 0, 2200, 1140))
    SHOTS.append(_im)

def _persp_coeffs(src, dst):
    A = []; B = []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B += [X, Y]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

ORDER = [1, 2, 8, 3, 4, 5, 6, 7]   # clip folder for each list position (money tracker is #3)
def clip_frame(k, lt):
    i = max(0, min(52, int(lt * 30)))
    return Image.open(f'{ROOT}/clips/{ORDER[k]}/{i:03d}.jpg').convert('RGBA').crop((0, 0, 2200, 1140))

def shot_card(k, lt, W_=960, tilt=0.0, zoom=1.0, pan=0.0, src=None):
    """Recorded clip of tool k (a real tap) inside a rounded frame; zoom/pan move the view gently."""
    src = src if src is not None else clip_frame(k, lt); H_ = int(W_ * src.height / src.width)
    vw, vh = src.width / zoom, src.height / zoom
    x0 = (src.width - vw) * (0.5 + pan * 0.5); y0 = (src.height - vh) * 0.35
    view = src.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W_, H_), Image.LANCZOS)
    m = Image.new('L', (W_, H_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W_ - 1, H_ - 1), 26, fill=255)
    card = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); card.paste(view, (0, 0), m)
    # glare sweep
    g = Image.new('L', (W_, H_), 0); gd = ImageDraw.Draw(g); gx = int((lt * 0.9 - 0.2) * W_ * 1.6)
    gd.polygon([(gx, 0), (gx + 120, 0), (gx - 80, H_), (gx - 200, H_)], fill=38)
    g = g.filter(ImageFilter.GaussianBlur(30)); white = Image.new('RGBA', (W_, H_), (255, 255, 255, 0)); white.putalpha(Image.composite(g, Image.new('L', (W_, H_), 0), m))
    card.alpha_composite(white)
    if abs(tilt) > 0.001:   # rotateY-like perspective
        d = tilt * H_ * 0.18
        dst = [(0, d if tilt > 0 else 0), (W_, 0 if tilt > 0 else -d), (W_, H_ if tilt > 0 else H_ + d), (0, H_ - d if tilt > 0 else H_)]
        pad = int(abs(d)) + 2
        big = Image.new('RGBA', (W_, H_ + pad * 2), (0, 0, 0, 0)); big.alpha_composite(card, (0, pad))
        dst = [(x, y + pad) for x, y in dst]
        src_pts = [(0, pad), (W_, pad), (W_, H_ + pad), (0, H_ + pad)]
        card = big.transform(big.size, Image.PERSPECTIVE, _persp_coeffs(src_pts, dst), Image.BICUBIC)
    return card

def place_shot(img, card, cx, cy, blur=0.0, alpha=1.0):
    sh = Image.new('RGBA', (card.width + 160, card.height + 160), (0, 0, 0, 0))
    a = card.getchannel('A'); shadow = Image.new('RGBA', card.size, (0, 0, 0, 255)); shadow.putalpha(a.point(lambda v: int(v * 0.6)))
    sh.alpha_composite(shadow, (80, 110)); sh = sh.filter(ImageFilter.GaussianBlur(34)); sh.alpha_composite(card, (80, 80))
    if blur > 0.5: sh = sh.filter(ImageFilter.BoxBlur(blur))
    if alpha < 1: sh.putalpha(Image.eval(sh.getchannel('A'), lambda v: int(v * alpha)))
    img.alpha_composite(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)))

def reveal_text(img, text, font, fill, x, y_base, t0, t, stagger=0.035, rise=70, dur=0.32):
    """Letters rise from behind a mask line one after another, blur-to-sharp."""
    d = ImageDraw.Draw(img); asc = font.getbbox('H')[1]
    cx = x
    for i, ch in enumerate(text):
        w = d.textlength(ch, font=font); ti = t0 + i * stagger
        k = ease((t - ti) / dur)
        if k > 0:
            hh = int(font.size * 1.5); L = Image.new('RGBA', (int(w) + 40, hh), (0, 0, 0, 0))
            ImageDraw.Draw(L).text((20, int(font.size * 1.15)), ch, font=font, fill=fill, anchor='ls')
            off = int((1 - k) * rise)
            clip = Image.new('RGBA', L.size, (0, 0, 0, 0)); clip.alpha_composite(L, (0, off))
            if k < 0.9: clip = clip.filter(ImageFilter.GaussianBlur((1 - k) * 6))
            clip.putalpha(Image.eval(clip.getchannel('A'), lambda v: int(v * min(1, k * 1.4))))
            img.alpha_composite(clip, (int(cx - 20), int(y_base - font.size * 1.15)))
        cx += w

def item_cinematic(img, k, lt):
    big, sm, desc = ITEMS[k][:3]
    out = ease((lt - (PER - 0.22)) / 0.22)             # exit fade
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    reveal_text(layer, big, cond(190), WHITE, 50, 1135, 0.12, lt)
    reveal_text(layer, sm, serif(140), SALMON, 56, 1280, 0.3, lt, stagger=0.03)
    d = ImageDraw.Draw(layer)
    rk = ease((lt - 0.45) / 0.4); d.line((54, 1318, 54 + 240 * rk, 1318), fill=SALMON, width=5)
    f = inter(40, 'Bold'); words = desc.split(); line, yy, wi, xs = '', 1350, 0, 50
    lines = []
    for w_ in words:
        tr = (line + ' ' + w_).strip()
        if d.textlength(tr, font=f) > 940: lines.append(line); line = w_
        else: line = tr
    lines.append(line)
    for li, ln in enumerate(lines):
        x_ = 50
        for w_ in ln.split():
            ti = 0.5 + wi * 0.035; kk = ease((lt - ti) / 0.25)
            if kk > 0:
                ww = int(d.textlength(w_, font=f)) + 8
                L = Image.new('RGBA', (ww, 60), (0, 0, 0, 0)); ImageDraw.Draw(L).text((0, 44), w_, font=f, fill=(225, 218, 208), anchor='ls')
                L.putalpha(Image.eval(L.getchannel('A'), lambda v, kk=kk: int(v * kk)))
                layer.alpha_composite(L, (int(x_), int(1350 + li * 54 + (1 - kk) * 14)))
            x_ += d.textlength(w_ + ' ', font=f); wi += 1
    ck = ease((lt - 0.7) / 0.3)
    if ck > 0:
        chip_ = Image.new('RGBA', (250, 56), (0, 0, 0, 0)); cd = ImageDraw.Draw(chip_)
        cd.rounded_rectangle((0, 0, 249, 55), 28, fill=RED); cd.text((125, 28), f'DAY {k + 1}', font=inter(34, 'Black'), fill='white', anchor='mm')
        chip_.putalpha(Image.eval(chip_.getchannel('A'), lambda v: int(v * ck)))
        layer.alpha_composite(chip_, (int(50 - (1 - ck) * 60), 1350 + len(lines) * 54 + 30))
    if out > 0:
        layer = layer.filter(ImageFilter.GaussianBlur(out * 8)); layer.putalpha(Image.eval(layer.getchannel('A'), lambda v: int(v * (1 - out))))
    img.alpha_composite(layer)

# ---------------- timeline
HOOK = 3.4; PER = 1.75; N = 8
LIST_END = HOOK + PER * N           # 17.4
PICK = 1.4; CTA = 4.6
TOTAL = LIST_END + PICK + CTA       # 23.4

def base_frame(t):
    img = BG.copy()
    if t < HOOK:
        draw_pole(img, t)
        draw_scissors(img, t)
        # cards flash through fast while the claim builds
        segs = [(0, 1.13), (1, 1.13), (2, 1.14)]    # loyalty, no-show, money tracker
        acc = 0.0
        for k, dur in segs:
            if t < acc + dur or k == segs[-1][0]: break
            acc += dur
        st = t - acc; seg = dur
        clip_t = 0.35 + min(1, st / seg) * 1.3      # each clip sped up so its tap lands mid-segment
        hc = shot_card(k, clip_t, W_=880, src=clip_frame(k, clip_t), tilt=[-.3, .3, -.2, .25, -.3, .2, -.25, .3][k], zoom=1.04)
        place_shot(img, hc, W / 2 + 50, 1180)
        d = ImageDraw.Draw(img)
        s = back(t / 0.25)
        d.text((W / 2, 330), '8', font=cond(max(1, int(320 * s))), fill=WHITE, anchor='mm')
        words = [('Barbers:', 0.0, serif(70), SALMON), ("I'm building", 0.55, cond(96), WHITE), ('8 tools for your shop', 1.1, cond(96), WHITE)]
        for i, (w, ti, f, col) in enumerate(words):
            if t >= ti:
                kk = back((t - ti) / 0.22)
                d.text((W / 2, 560 + i * 110 + (1 - kk) * 40), w, font=f, fill=col, anchor='mm')
        if t >= 2.2:
            kk = back((t - 2.2) / 0.3); f = inter(max(1, int(52 * kk)), 'Black')
            box = Image.new('RGBA', (560, 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle((8, 8, 551, 101), 22, fill=RED); bd.text((280, 55), 'ONE A DAY', font=inter(60, 'Black'), fill='white', anchor='mm')
            box = box.rotate(-6, expand=True, resample=Image.BICUBIC); box = box.resize((max(1, int(box.width * kk)), max(1, int(box.height * kk))))
            img.alpha_composite(box, (int(W / 2 + 120 - box.width / 2), int(1520 - box.height / 2)))
    elif t < LIST_END:
        k = int((t - HOOK) / PER); lt = (t - HOOK) - k * PER
        header(img, t); rail(img, k)
        e = ease((lt + 0.08) / 0.36)                     # entry: whip in from the right with motion blur
        x_in = W / 2 + (1 - e) * 620
        speed = (1 - ease((lt + 0.08 + 1 / FPS) / 0.36)) - (1 - e)
        tilt = (1 - e) * 0.9 + 0.12 * math.sin(lt * 1.3)  # settles to a gentle float
        zoom = 1.0 + 0.05 * (lt / PER)                   # slow push-in
        pan = -0.15 + 0.3 * (lt / PER)                   # gentle drift
        out = ease((lt - (PER - 0.22)) / 0.22)
        card = shot_card(k, lt, W_=880, tilt=tilt, zoom=zoom, pan=pan)
        place_shot(img, card, x_in - 40 - out * 300, 700 + math.sin(lt * 2) * 6, blur=abs(speed) * 900 + out * 10, alpha=1 - out * 0.9)
        item_cinematic(img, k, lt)
    elif t < LIST_END + PICK:
        lt = t - LIST_END
        hdr = Image.new('RGBA', img.size, (0, 0, 0, 0)); header(hdr, t)
        hdr.putalpha(Image.eval(hdr.getchannel('A'), lambda a: int(a * (1 - ease((lt - 0.9) / 0.5)))))
        img.alpha_composite(hdr)
        d = ImageDraw.Draw(img)
        s_ = 'PICK ONE'; n = max(1, math.ceil(len(s_) * ease(lt / 0.3)))
        d.text((50, 760), s_[:n], font=cond(200), fill=WHITE, anchor='ls')
        # recap grid of all 8 tools popping in one after another
        for i, it in enumerate(ITEMS):
            ti = 0.2 + i * 0.08
            if lt < ti: continue
            k = back((lt - ti) / 0.25)
            col, row = i % 2, i // 2
            x, y = 50 + col * 500, 840 + row * 120
            label = f'0{i + 1}  {it[0].title()} {it[1]}'
            box = Image.new('RGBA', (470, 96), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle((0, 0, 469, 95), 20, fill=(34, 31, 30, 235), outline=(70, 64, 60), width=2)
            bd.text((24, 48), label, font=inter(34, 'Bold'), fill=WHITE, anchor='lm')
            bd.text((24, 48), f'0{i + 1}', font=inter(34, 'Bold'), fill=SALMON, anchor='lm')
            box.putalpha(Image.eval(box.getchannel('A'), lambda a, k=k: int(a * min(1, max(0, k)))))
            img.alpha_composite(box, (x, int(y + (1 - min(1, k)) * 40)))
    else:
        lt = t - LIST_END - PICK
        draw_pole(img, lt, x=990, y0=600, h=460, alpha=0.45)
        draw_scissors(img, lt, cx=840, cy=400, size=170, alpha=0.5, rot=-25)
        def slide(layer, x, y, t0, dist=60):
            k = ease((lt - t0) / 0.35)
            if k <= 0: return
            layer = layer.copy(); layer.putalpha(Image.eval(layer.getchannel('A'), lambda a: int(a * k)))
            img.alpha_composite(layer, (int(x), int(y + (1 - k) * dist)))
        slide(CTA_COMMENT, 50, 620, 0.0)
        if lt > 0.65:
            pk = 1 + 0.035 * math.sin((lt - 0.65) * 5.5)
            bb = CTA_BUILD.resize((int(CTA_BUILD.width * pk), int(CTA_BUILD.height * pk)), Image.LANCZOS)
            img.alpha_composite(bb, (int(50 - (bb.width - CTA_BUILD.width) / 2), int(800 - (bb.height - CTA_BUILD.height) / 2)))
        else:
            slide(CTA_BUILD, 50, 800, 0.3)
        slide(CTA_SUB1, 50, 1110, 0.8)
        slide(CTA_SUB2, 50, 1190, 1.4)
        # a comment box: you type BUILD and send it
        ck = ease((lt - 1.9) / 0.35)
        if ck > 0:
            box = Image.new('RGBA', (980, 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle((0, 0, 979, 109), 55, fill=(38, 35, 34, 240), outline=(80, 74, 70), width=2)
            bd.ellipse((22, 22, 88, 88), fill=(90, 84, 80)); bd.text((55, 55), 'you', font=inter(22, 'Bold'), fill=WHITE, anchor='mm')
            msg = 'BUILD money tracker'; n = int(len(msg) * ease((lt - 2.25) / 0.9))
            sent = lt > 3.45
            if not sent:
                txt = msg[:n] + ('|' if int(lt * 4) % 2 == 0 else '')
                bd.text((112, 55), txt if n else 'Add a comment...', font=inter(38, 'Bold'), fill=(WHITE if n else (140, 132, 125)), anchor='lm')
            else:
                bd.text((112, 55), 'Add a comment...', font=inter(38, 'Bold'), fill=(140, 132, 125), anchor='lm')
            bd.ellipse((880, 20, 950, 90), fill=SALMON); bd.text((915, 55), '↑', font=ImageFont.truetype(DJ, 40), fill=INK, anchor='mm')
            box.putalpha(Image.eval(box.getchannel('A'), lambda a: int(a * ck)))
            img.alpha_composite(box, (50, int(1290 + (1 - ck) * 50)))
            # tap on send + ripple
            if 3.1 < lt < 3.9:
                d2 = ImageDraw.Draw(img); tk = ease((lt - 3.1) / 0.3)
                fx, fy = 50 + 915 + (1 - tk) * 120, 1345 + (1 - tk) * 90
                d2.ellipse((fx - 30, fy - 30, fx + 30, fy + 30), fill=(255, 255, 255, 220), outline=INK, width=3)
                rk = (lt - 3.4) / 0.45
                if 0 < rk < 1:
                    r = 30 + rk * 80; d2.ellipse((50 + 915 - r, 1345 - r, 50 + 915 + r, 1345 + r), outline=RED + (int(255 * (1 - rk)),), width=5)
            if sent:
                bk = back((lt - 3.45) / 0.3)
                bub = Image.new('RGBA', (560, 90), (0, 0, 0, 0)); bbd = ImageDraw.Draw(bub)
                bbd.rounded_rectangle((0, 0, 559, 89), 45, fill=SALMON); bbd.text((32, 45), 'you: BUILD money tracker', font=inter(34, 'Black'), fill=INK, anchor='lm')
                bub = bub.resize((max(1, int(560 * max(.05, min(bk, 1.1)))), max(1, int(90 * max(.05, min(bk, 1.1))))))
                img.alpha_composite(bub, (50, 1420))
    return img

BOUNDS = [HOOK, LIST_END, LIST_END + PICK]
XF = 0.22   # crossfade length at scene changes
def frame(t):
    img = None
    for B in BOUNDS:
        if B - XF / 2 <= t < B + XF / 2:
            k = ease((t - (B - XF / 2)) / XF)
            a = base_frame(min(t, B - 1 / FPS)); b = base_frame(max(t, B))
            img = Image.blend(a, b, k); break
    if img is None: img = base_frame(t)
    img.alpha_composite(GRAINS[int(t * FPS) % 4])
    return img

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/out', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for tt in sys.argv[2:]: frame(float(tt)).convert('RGB').save(f'{ROOT}/out/still_{tt}.jpg', quality=85)
        sys.exit()
    tmp = f'{ROOT}/out/video.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f'{ROOT}/out/video.mp4')
