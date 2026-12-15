"""python3 render.py stills 0 0.5 ... | python3 render.py part i0 i1 out.mp4 [subframes]"""
import sys,subprocess,io,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
FPS=30; URL='http://localhost:8765/reel.html'
# fast moves: average 4 sub-frames over a 180-degree shutter (real motion blur)
BLUR=[(0,.5),(.44,1.0),(.92,1.5),(1.46,2.05),(2.75,3.3),(4.65,5.15),(5.45,6.1),(6.15,6.75),(7.4,7.85),(9.7,10.65),(10.8,11.3),(11.4,12.0),(12.0,12.6),(12.8,13.2)]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.on('pageerror',lambda e:print('ERR',e)); pg.goto(URL); pg.wait_for_load_state('networkidle'); pg.evaluate('ready'); pg.wait_for_timeout(400)
    def shot(t):
        pg.evaluate(f'frameAt({t})'); return np.asarray(Image.open(io.BytesIO(pg.screenshot(type='jpeg',quality=95))).convert('RGB'))
    def fr(t,blur=True):
        if blur and any(a<=t<c for a,c in BLUR): return (sum(shot(t+j/8*.5/FPS).astype(np.float32) for j in range(8))/8).round().astype(np.uint8)
        return shot(t)
    if sys.argv[1]=='stills':
        for t in sys.argv[2:]: Image.fromarray(fr(float(t))).resize((540,960)).save(f'out/s_{float(t):05.2f}.jpg',quality=88)
    else:
        i0,i1,fn=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
        for i in range(i0,i1): q.stdin.write(fr(i/FPS).tobytes())
        q.stdin.close(); q.wait()
    b.close()
