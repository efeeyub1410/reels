import sys, os, math
from playwright.sync_api import sync_playwright
site, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width':960,'height':860})
    pg.goto('file://'+site); pg.wait_for_timeout(200)
    top_svc = pg.evaluate("document.getElementById('services').offsetTop - 90")
    top_book = pg.evaluate("document.getElementById('book').offsetTop - 90")
    maxy = pg.evaluate("document.body.scrollHeight - innerHeight")
    def setanim(t):
        pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause(); a.currentTime={t*1000}}})")
    def click(sel_text):
        pg.evaluate(f"""[...document.querySelectorAll('.pill,#confirm')].find(e=>e.textContent.startsWith({sel_text!r})).click()""")
    if mode == 'hook':
        N = 120; keys = [(0, 0), (40, 0), (75, top_svc), (110, top_book), (120, top_book)]
        events = {}
    else:
        N = 300; keys = [(0, 0), (12, 0), (50, top_svc), (80, top_svc), (105, top_book), (300, top_book)]
        events = {118: 'Skin fade', 138: 'Fri 12', 158: '14:30', 176: 'Confirm'}
    for i in range(N):
        for (a, ya), (bb, yb) in zip(keys, keys[1:]):
            if a <= i <= bb: y = ya + (yb - ya) * ease((i - a) / max(1, bb - a)); break
        if mode == 'hook': setanim(0.35 + i / 30)
        else: setanim(2 + i / 30)
        if i in events: click(events[i])
        pg.evaluate(f"window.scrollTo(0,{min(y, maxy)})")
        pg.screenshot(path=f"{out}/{i:04d}.jpg", quality=92, type='jpeg')
    b.close()
