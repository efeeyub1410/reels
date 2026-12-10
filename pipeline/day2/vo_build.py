# Day 2: Liam narrator. Cut lines (60 ms pre-roll, checked vs energy onset), lay out on timeline. Writes vo/voice.wav + vo/words.json
import json, numpy as np, soundfile as sf
SR=44100
L,_=sf.read('vo/liam.wav')
raw=json.load(open('vo/raw_words.json'))
LW=[(w['text'],w['start']) for w in raw if not w['text'].startswith('[') and not w['text'].endswith(']')]
LINES=[('L1',[(0.08,3.54)],0.05),
 ('L2',[(4.26,6.66),(6.88,7.84)],3.62),
 ('L3',[(8.38,10.86)],7.12),
 ('L4',[(11.44,15.74)],9.72),
 ('L5',[(16.12,19.58)],14.12),
 ('L6',[(20.06,25.16)],17.74)]
TOTAL=23.5
out=np.zeros(int(TOTAL*SR)); words=[]; lines={}
for name,pieces,t0 in LINES:
    t=t0
    for a,b in pieces:
        seg=L[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        i=int(t*SR); out[i:i+len(seg)]+=seg
        for w,ws in LW:
            if a<=ws<b: words.append((w,round(t+ws-a,3),name))
        t+=b-a
    lines[name]=(t0,round(t,3))
sf.write('vo/voice.wav',out,SR)
json.dump({'words':words,'lines':lines,'total':TOTAL},open('vo/words.json','w'),indent=0)
for k,v in lines.items(): print(k,v)
print(words)
