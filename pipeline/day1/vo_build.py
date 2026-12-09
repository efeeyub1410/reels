# Cut VO lines (60 ms pre-roll, verified against energy onset), compress inner pauses, lay out on timeline. Writes vo/voice.wav + vo/words.json
import json, numpy as np, soundfile as sf
SR=44100
L,_=sf.read('vo/liam.wav'); G,_=sf.read('vo/george.wav')
# (src, [(cut_start,cut_end), ...pieces], words with src times)
LW=[('Barbers:',0.08),('your',0.96),('stamp',1.28),('card',1.52),('now',1.92),('lives',2.16),('on',2.36),('their',2.48),('phone.',2.72),
 ('Because',4.114),('paper',4.32),('cards?',4.72),('Lost.',5.52),('Washed.',6.32),('Forgotten.',7.04),
 ('So',8.6),('I',8.8),('asked',8.88),('Claude:',9.2),('make',10.0),('my',10.24),('stamp',10.44),('card',10.68),('digital.',11.0),
 ('Wait...',12.08),('it',12.8),('saves',12.96),('to',13.28),('their',13.48),('home',13.72),('screen?',13.92),
 ('Comment',15.04),('BUILD,',15.6),('plus',16.16),('what',16.48),('I',16.64),('should',16.72),('build',16.88),('next.',17.12),('Tomorrow:',18.28),('no-shows.',18.8)]
GW=[('Done.',0.24),('Tap',0.96),('to',1.2),('stamp.',1.36),('Every',2.08),('tenth',2.48),('cut',2.8),('is',3.12),('free.',3.48),('Like',4.88),('an',5.2),('app.',5.36),('No',6.0),('download',6.24),('needed.',6.72)]
LINES=[ # name, voice, pieces (src start,end), timeline start
 ('L1','L',[(0.02,3.20)],0.05),
 ('L2','L',[(3.95,5.36),(5.40,5.86),(6.20,6.70),(7.00,7.70)],3.50),
 ('L3','L',[(8.32,11.22)],7.15),
 ('G1','G',[(0.0,3.80)],10.40),
 ('L4','L',[(11.96,14.40)],14.45),
 ('G2','G',[(4.70,7.30)],17.05),
 ('L5','L',[(14.98,17.40),(17.84,19.50)],19.85),
]
TOTAL=24.6
out=np.zeros(int(TOTAL*SR)); words=[]; lines={}
for name,v,pieces,t0 in LINES:
    src=L if v=='L' else G; W=LW if v=='L' else GW
    t=t0
    for a,b in pieces:
        seg=src[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        i=int(t*SR); out[i:i+len(seg)]+=seg
        for w,ws in W:
            if a<=ws<b: words.append((w,round(t+ws-a,3),name))
        t+=b-a
    lines[name]=(t0,round(t,3))
sf.write('vo/voice.wav',out,SR)
json.dump({'words':words,'lines':lines,'total':TOTAL},open('vo/words.json','w'),indent=0)
for k,v in lines.items(): print(k,v)
print(words)
