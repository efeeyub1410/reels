import numpy as np, soundfile as sf, subprocess, sys
SR=44100; total=4.9+6.2+9.6+6.0
starts={'s1':0.05,'s2':4.9+0.15,'s3':11.1+0.15,'s4':20.7+0.15}
# regenerate music at the new length
subprocess.run(['python3','/home/claude/reels/pipeline/music.py','vo/music_long.wav'],check=True)
m,_=sf.read('vo/music_long.wav'); n=int(total*SR); m=np.pad(m,(0,max(0,n-len(m))))[:n]
# whoosh positions in music.py assume old cuts; fine as rhythm bed
vo=np.zeros(n)
from scipy.signal import resample_poly
for k,s in starts.items():
    a,sr=sf.read(f'vo/{k}.wav'); a=resample_poly(a,SR,sr); i=int(s*SR); j=min(n,i+len(a)); vo[i:j]+=a[:j-i]
env=np.convolve((np.abs(vo)>0.01).astype(float),np.ones(int(.25*SR))/int(.25*SR),'same')
duck=1-0.65*np.clip(env*3,0,1)
mix=m*0.55*duck+vo*1.6
fade=int(.6*SR); mix[-fade:]*=np.linspace(1,0,fade)
mix=mix/np.max(np.abs(mix))*0.95
sf.write('vo/mix.wav',mix,SR)
