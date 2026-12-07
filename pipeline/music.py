import numpy as np, wave, sys
SR=44100; DUR=27.0; BPM=124; beat=60/BPM
n=int(SR*DUR); t=np.arange(n)/SR; out=np.zeros(n)
def add(sig,start):
    i=int(start*SR); j=min(n,i+len(sig)); out[i:j]+=sig[:j-i]
def kick():
    tt=np.arange(int(.35*SR))/SR; f=50+110*np.exp(-tt*28); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)*0.9
def hat():
    tt=np.arange(int(.06*SR))/SR; return np.random.default_rng(1).standard_normal(len(tt))*np.exp(-tt*70)*0.12
def clap():
    tt=np.arange(int(.2*SR))/SR; return np.random.default_rng(2).standard_normal(len(tt))*np.exp(-tt*25)*0.3
def bass(freq,d):
    tt=np.arange(int(d*SR))/SR; s=np.sign(np.sin(2*np.pi*freq*tt))*0.5+np.sin(2*np.pi*freq*tt)*0.5
    return s*np.minimum(1,tt*80)*np.exp(-tt*3)*0.22
def whoosh(d=.5):
    tt=np.arange(int(d*SR))/SR; nz=np.random.default_rng(3).standard_normal(len(tt))
    env=np.sin(np.pi*tt/d)**2; k=np.ones(30)/30; return np.convolve(nz,k,'same')*env*0.5
def pop():
    tt=np.arange(int(.15*SR))/SR; f=400+900*np.exp(-tt*40); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*25)*0.5
notes=[55,55,65.4,49]
b=0; i=0
while b<DUR:
    bar=int(i/4)%4
    if b>=0.0: add(kick(),b)
    add(hat(),b+beat/2)
    if i%2==1: add(clap(),b)
    add(bass(notes[bar],beat*0.9),b)
    b+=beat; i+=1
for s in [3.85,9.35,19.35]: add(whoosh(),s)
add(pop(),0.9); add(pop(),20.3); add(pop(),20.7)
# landing thumps near flips in hook
out=out/np.max(np.abs(out))*0.85
fade=int(.8*SR); out[-fade:]*=np.linspace(1,0,fade)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
