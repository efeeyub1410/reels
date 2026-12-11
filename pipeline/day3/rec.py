import sys, os
from playwright.sync_api import sync_playwright
modes={'hook':3.2,'tap':3.2,'tips':3.8,'week':5.2}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':400,'height':820},device_scale_factor=2.5)
    pg.goto('file:///home/claude/build/day3/site/index.html'); pg.wait_for_timeout(400)
    for m,d in modes.items():
        if len(sys.argv)>1 and m not in sys.argv[1:]: continue
        os.makedirs(f'clips/{m}',exist_ok=True)
        for i in range(int(d*30)):
            pg.evaluate(f"frameAt('{m}',{i/30})")
            pg.screenshot(path=f'clips/{m}/{i:03d}.jpg',type='jpeg',quality=92)
    b.close()
