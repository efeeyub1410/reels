# Day 3: conversation (Liam barber <-> George as Claude). Cut lines with ~60 ms pre-roll (checked vs energy onset), lay out. Writes vo/voice.wav + vo/words.json
import json, numpy as np, soundfile as sf
SR=44100
A={'L':sf.read('vo/liam.wav')[0],'G':sf.read('vo/george.wav')[0]}
RAW=json.load(open('vo/raw_words.json'))
WORDS={k:[(w['text'],w['start']) for w in v if not w['text'].startswith('[') and not w['text'].endswith(']')] for k,v in RAW.items()}
LINES=[('L1','L',[(0.04,0.88),(0.99,2.12)]),
 ('L2','L',[(2.80,3.40),(3.80,6.50)]),
 ('L3','L',[(7.36,10.56)]),
 ('G1','G',[(0.02,2.88)]),
 ('L4','L',[(11.18,12.58)]),
 ('G2','G',[(4.15,10.98)]),
 ('L5','L',[(13.28,15.72)])]
GAP=0.2; t=0.05; out=np.zeros(int(30*SR)); words=[]; lines={}
for name,v,pieces in LINES:
    t0=t; src=A[v]
    for a,b in pieces:
        seg=src[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        i=int(t*SR); out[i:i+len(seg)]+=seg
        for w,ws in WORDS[v]:
            if a<=ws+0.06<b: words.append((w,round(t+max(0,ws-a),3),name))
        t+=b-a
    lines[name]=(round(t0,3),round(t,3)); t+=GAP
    if name=='L1': t=max(t,2.25)
TOTAL=24.5
out=out[:int(TOTAL*SR)]
sf.write('vo/voice.wav',out,SR)
json.dump({'words':words,'lines':lines,'total':TOTAL},open('vo/words.json','w'),indent=0)
for k,v in lines.items(): print(k,v)
print('TOTAL',TOTAL); print(words)
# onset check: first energy per piece vs cut point
for name,v,pieces in LINES:
    for a,b in pieces:
        s=A[v][int(a*SR):int(b*SR)]; e=np.array([np.sqrt(np.mean(s[i:i+220]**2)) for i in range(0,len(s)-220,220)])
        on=np.argmax(e>0.01)*220/SR; end=(len(e)-np.argmax(e[::-1]>0.01))*220/SR
        print(f'{name} piece {a}-{b}: onset +{on*1000:.0f} ms, energy ends {b-a-end:.2f}s before cut, edge rms {e[0]:.4f}/{e[-1]:.4f}')
