"""Reel 1 restyled after the user's example: cream paper, hard-shadow sticker cards,
word-by-word captions with a red italic accent word, mono labels, keyword chips."""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = sys.argv[1]
ONLY = sys.argv[2:]
W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/inter/'
def F(size, w='Bold'): return ImageFont.truetype(f'{FD}InterDisplay-{w}.otf', size)
SERIF = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
MONOB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
CODE = [l.rstrip('\n') for l in open(f'{ROOT}/site/index.html', encoding='utf-8')]
N_LINES = len(CODE)

CREAM = (239, 232, 220); INK = (20, 20, 22); RED = (226, 72, 56); GREEN = (46, 170, 80)
YEL = (255, 206, 60); GREY = (150, 140, 130); WHITE = (255, 255, 255)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# ---- paper background with dot grid and scattered x marks
def make_bg():
    bg = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(bg)
    for y in range(0, H, 36):
        for x in range(0, W, 36): d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(214, 205, 192))
    rng = random.Random(4)
    for _ in range(26):
        x, y = rng.randint(40, W - 40), rng.randint(500, H - 300)
        d.line((x - 7, y - 7, x + 7, y + 7), fill=(226, 140, 120), width=3)
        d.line((x - 7, y + 7, x + 7, y - 7), fill=(226, 140, 120), width=3)
    return bg
BG = make_bg()

def sticker(img, box, fill=WHITE, r=26, sh=12, outline=6):
    d = ImageDraw.Draw(img); x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 + sh, y0 + sh, x1 + sh, y1 + sh), r, fill=INK)
    d.rounded_rectangle(box, r, fill=fill, outline=INK, width=outline)

def paste_round(img, im, xy, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
    img.paste(im, xy, m)

def labels(img, left, right):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(MONO, 28)
    d.text((56, 200), left, font=f, fill=GREY); d.text((W - 56, 200), right, font=f, fill=GREY, anchor='ra')

def caption(img, words, t0, t, y=250, size=78, gap=0.14):
    """Left-aligned words appearing one by one; words starting with * are red italic serif."""
    d = ImageDraw.Draw(img); x, yy = 56, y
    fs, fa = F(size), ImageFont.truetype(SERIF, int(size * 1.12)); fa.set_variation_by_axes([600])
    for i, w in enumerate(words):
        acc = w.startswith('*'); w = w.lstrip('*'); f = fa if acc else fs
        wl = d.textlength(w + ' ', font=f)
        if x + d.textlength(w, font=f) > W - 56: x, yy = 56, yy + int(size * 1.18)
        ti = t0 + i * gap
        if t >= ti:
            a = int(255 * ease((t - ti) / 0.18))
            layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
            ld.text((x, yy + (1 - ease((t - ti) / 0.18)) * 18), w, font=f, fill=(RED if acc else INK) + (a,))
            img.alpha_composite(layer)
        x += wl

def chip(img, text, cx, cy, t_in, t, bg=GREEN, fg=WHITE, size=44, rot=0, pad=(28, 14)):
    if t < t_in: return
    k = back((t - t_in) / 0.28); f = F(size, 'Black')
    tmp = ImageDraw.Draw(img); bb = tmp.textbbox((0, 0), text, font=f)
    bw, bh = bb[2] - bb[0] + pad[0] * 2, bb[3] - bb[1] + pad[1] * 2
    L = Image.new('RGBA', (bw + 14, bh + 14), (0, 0, 0, 0))
    sticker(L, (0, 0, bw - 1, bh - 1), fill=bg, r=bh // 2, sh=7, outline=5)
    ImageDraw.Draw(L).text((pad[0] - bb[0], pad[1] - bb[1]), text, font=f, fill=fg)
    if rot: L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    sc = max(0.02, k); L = L.resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))), Image.LANCZOS)
    img.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def tags(img, items, active):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(MONOB, 24); x = 56
    for i, s in enumerate(items):
        tw = d.textlength(s, font=f); box = (x, 1480, x + tw + 30, 1524)
        d.rounded_rectangle(box, 8, fill=(RED if i == active else WHITE), outline=INK, width=3)
        d.text((x + 15, 1502), s, font=f, fill=(WHITE if i == active else INK), anchor='lm'); x += tw + 46

def game_card(img, folder, i, t_in, t, y=520):
    k = back((t - t_in) / 0.35) if t_in is not None else 1
    cw, ch = 960, 860
    y0 = int(y + (1 - k) * 260)
    fr = Image.open(f'{ROOT}/{folder}/{i:04d}.jpg').convert('RGBA').crop((0, 0, 960, 860))
    sticker(img, (60 - 6, y0 - 6, 60 + cw + 6, y0 + ch + 6), r=40, sh=16, outline=8)
    paste_round(img, fr, (60, y0), 34)
    return y0

TAGS = ['ONE MSG', 'CLAUDE', 'WEBSITE', 'CODE', 'BOOKING', 'BUILD']

# ---------------- scenes ----------------
def s1(t):
    img = BG.copy(); labels(img, '// build 001', 'BARBER SITE')
    if t < 2.5: caption(img, ['I', 'asked', 'Claude', 'for', 'a', '*barber', 'website…'], 0.0, t, gap=0.11)
    else: caption(img, ['One', 'message.', '*This', 'came', 'back.'], 2.5, t, gap=0.13)
    game_card(img, 'rec_hook', min(119, int(t * FPS)), None, t)
    chip(img, 'ONE MESSAGE', 760, 1400, 2.6, t, bg=YEL, fg=INK, size=52, rot=6)
    tags(img, TAGS, 0)
    return img

PROMPT = 'make me a website for a barber shop with prices and online booking'
def wrap(d, text, f, width):
    out, cur = [], ''
    for w in text.split():
        tr = (cur + ' ' + w).strip()
        if d.textlength(tr, font=f) > width and cur: out.append(cur); cur = w
        else: cur = tr
    return out + [cur]

def s2(t):
    img = BG.copy(); labels(img, '// build 001', 'THE PROMPT'); d = ImageDraw.Draw(img)
    caption(img, ['The', '*whole', 'message:'], 0.0, t, gap=0.12)
    f = F(48); lines = wrap(d, PROMPT, f, 820)
    n = int(len(PROMPT) * ease(t / 1.5)); left = n
    by, bh = 420, 50 + 62 * len(lines)
    sticker(img, (60, by, W - 60, by + bh), fill=(255, 250, 240))
    for k, ln in enumerate(lines):
        s = ln[:max(0, left)]; left -= len(ln) + 1
        d.text((96, by + 26 + k * 62), s, font=f, fill=INK)
    if t >= 1.7:
        k = ease((t - 1.7) / 0.3); py = int(by + bh + 50 + (1 - k) * 120)
        ph = 1440 - py
        sticker(img, (60, py, W - 60, py + ph), fill=WHITE)
        d.ellipse((96, py + 30, 136, py + 70), fill=(217, 119, 87))
        d.text((152, py + 50), 'Claude', font=F(44), fill=INK, anchor='lm')
        done = int(N_LINES * ease((t - 2.0) / 2.6))
        d.text((W - 96, py + 50), f'{done} lines', font=ImageFont.truetype(MONOB, 34), fill=RED, anchor='rm')
        d.line((84, py + 94, W - 84, py + 94), fill=INK, width=3)
        mf = ImageFont.truetype(MONO, 24); rows = (ph - 130) // 28
        for j, ln in enumerate(CODE[max(0, done - rows):done]):
            d.text((96, py + 112 + j * 28), ''.join(c for c in ln if ord(c) < 128)[:60], font=mf, fill=(80, 80, 90))
    chip(img, f'{N_LINES} LINES OF CODE', 720, 1380, 4.4, t, bg=GREEN, size=48, rot=-5)
    tags(img, TAGS, 3 if t > 1.7 else 1)
    return img

def s3(t):
    img = BG.copy(); labels(img, '// build 001', 'TEST DRIVE')
    caps = [(0.0, ['Real', 'services', 'and', '*prices.']), (2.1, ['Online', 'booking', 'that', '*works.']), (6.4, ['Zero', 'coding', 'from', '*me.'])]
    st, ws = [c for c in caps if t >= c[0]][-1]
    caption(img, ws, st, t, gap=0.13)
    game_card(img, 'rec_play', min(299, int(t * FPS)), 0.0, t)
    chip(img, 'PRICES ✓', 180, 1430, 1.5, t, size=40)
    chip(img, 'BOOKING ✓', 460, 1430, 3.0, t, size=40)
    chip(img, 'NO WAITING ✓', 830, 1430, 7.2, t, size=40)
    if t >= 5.9: chip(img, 'BOOKED IN 1 TAP', 600, 560, 5.9, t, bg=YEL, fg=INK, size=50, rot=-6)
    tags(img, TAGS, 4)
    return img

def s4(t):
    img = BG.copy(); labels(img, '// build 002', 'YOUR TURN'); d = ImageDraw.Draw(img)
    caption(img, ['Your', 'idea', 'is', '*next.'], 0.0, t, size=96, gap=0.14)
    if t >= 0.6:
        k = back((t - 0.6) / 0.35); y0 = int(560 + (1 - k) * 260)
        sticker(img, (90, y0, W - 90, y0 + 640), fill=WHITE, r=40, sh=16, outline=8)
        d.text((W / 2, y0 + 130), 'Comment', font=F(90), fill=INK, anchor='mm')
        chip(img, 'BUILD', W / 2, y0 + 300, 0.9, t, bg=RED, size=130, pad=(60, 24))
        d.text((W / 2, y0 + 470), '+ what I should build', font=F(52), fill=INK, anchor='mm')
        fa = ImageFont.truetype(SERIF, 54); fa.set_variation_by_axes([600])
        if t >= 1.8: d.text((W / 2, y0 + 560), 'tomorrow’s reel is your comment', font=fa, fill=RED, anchor='mm')
    tags(img, TAGS, 5)
    return img

SCENES = [('s1', s1, 4.9), ('s2', s2, 6.2), ('s3', s3, 9.6), ('s4', s4, 6.0)]

def render(name, fn, dur):
    os.makedirs(f'{ROOT}/out', exist_ok=True)
    out, tmp = f'{ROOT}/out/{name}.mp4', f'{ROOT}/out/{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))): p.stdin.write(fn(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == '__main__':
    if ONLY and ONLY[0].startswith('still'):
        os.makedirs(f'{ROOT}/stills2', exist_ok=True)
        fns = {n: f for n, f, _ in SCENES}
        for spec in ONLY:
            _, nm, tt = spec.split(':'); fns[nm](float(tt)).convert('RGB').save(f'{ROOT}/stills2/{nm}_{tt}.jpg', quality=85)
    else:
        for n, fn, dur in SCENES:
            if not ONLY or n in ONLY: render(n, fn, dur)
