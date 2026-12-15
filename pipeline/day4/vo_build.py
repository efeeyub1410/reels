"""Day 4: single narrator (Liam). Cut lines ~60 ms before the first word, lay them out on the timeline. -> vo/voice.wav + vo/words.json"""
import json, numpy as np, soundfile as sf
SR=44100; x,_=sf.read('vo/liam.wav'); TOTAL=13.2
# name, cut start, cut end, start on timeline, words with source times
LINES=[('L1',0.0,2.80,0.02,'This .08 app .40 shows .64 you .88 the 1.04 haircut 1.24 before 1.60 you 2.08 get 2.32 it. 2.48'),
 ('L2',3.73,5.26,2.88,'I 3.80 typed 4.12 one 4.48 message. 4.72'),
 ('L3',6.23,8.18,5.05,'Tap 6.32 a 6.56 style, 6.64 and 7.20 its 7.40 on 7.60 your 7.72 head. 7.84'),
 ('L4',8.97,11.70,7.42,'Then 9.12 your 9.40 barber 9.60 gets 9.92 the 10.24 exact 10.40 numbers. 11.12'),
 ('L5',12.39,14.86,10.36,'Comment 12.48 BUILD, 12.96 and 13.44 tell 13.68 me 13.84 what 13.96 to 14.04 make 14.16 next. 14.40')]
out=np.zeros(int(TOTAL*SR)); W={}
for n,a,b,t,ws in LINES:
    s=x[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    i=int(t*SR); out[i:i+len(s)]+=s
    q=ws.split(); W[n]={q[k].strip('.,'):round(t+float(q[k+1])-a,3) for k in range(0,len(q),2)}
    e=np.array([np.sqrt(np.mean(s[j:j+220]**2)) for j in range(0,len(s)-220,220)]); print(n,'onset +%d ms'%(np.argmax(e>.01)*5),'line ends %.2f'%(t+b-a),'edge rms %.4f %.4f'%(e[0],e[-1]))
sf.write('vo/voice.wav',out,SR); json.dump(W,open('vo/words.json','w'),indent=1); print(W)
