import json, numpy as np, soundfile as sf, subprocess
SR=44100; V=json.load(open('vo/words.json')); TOTAL=V['total']; n=int(TOTAL*SR)
rng=np.random.default_rng(1); out=np.zeros(n); sfx=np.zeros(n)
def add(buf,sig,start,g=1.0):
    i=int(start*SR); j=min(n,i+len(sig));
    if i<n: buf[i:j]+=sig[:j-i]*g
def tt(d): return np.arange(int(d*SR))/SR
def kick(): t=tt(.35); f=50+110*np.exp(-t*28); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*0.9
def hat(): t=tt(.06); return rng.standard_normal(len(t))*np.exp(-t*70)*0.12
def clap(): t=tt(.2); return rng.standard_normal(len(t))*np.exp(-t*25)*0.3
def bass(f,d): t=tt(d); s=np.sign(np.sin(2*np.pi*f*t))*0.5+np.sin(2*np.pi*f*t)*0.5; return s*np.minimum(1,t*80)*np.exp(-t*3)*0.22
def keys(f,d): t=tt(d); return sum(np.sin(2*np.pi*f*m*t)/m for m in (1,2,3))*np.exp(-t*4)*0.08*np.minimum(1,t*200)
def whoosh(d=.45): t=tt(d); nz=rng.standard_normal(len(t)); env=np.sin(np.pi*t/d)**2; return np.convolve(nz,np.ones(25)/25,'same')*env*0.9
def thud(): t=tt(.3); f=90+160*np.exp(-t*30); return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)+rng.standard_normal(len(t))*np.exp(-t*60)*0.4)*0.9
def rip(): t=tt(.55); nz=rng.standard_normal(len(t)); g=(np.sin(2*np.pi*38*t)>0.2).astype(float); return np.convolve(nz,np.ones(4)/4,'same')*g*np.exp(-t*3)*0.6
def tick(): t=tt(.05); return np.sin(2*np.pi*1800*t)*np.exp(-t*90)*0.35
def chime(): t=tt(1.0); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*3) for f in (1046,1318,1568))*0.12
BPM=124; beat=60/BPM; notes=[55,55,65.4,49]; chords=[220,220,261.6,196]
b=0;i=0
while b<TOTAL:
    bar=int(i/4)%4; add(out,kick(),b); add(out,hat(),b+beat/2)
    if i%2==1: add(out,clap(),b)
    add(out,bass(notes[bar],beat*.9),b)
    if i%4==0: add(out,keys(chords[bar],beat*3.5),b)
    b+=beat;i+=1
out=out/np.max(np.abs(out))
W={(w,l):t for w,t,l in V['words']}
for s in [3.45,7.05,10.30,14.35,16.95,19.75]: add(sfx,whoosh(),s-0.25,0.35)
add(sfx,whoosh(.35),0.0,0.25)
add(sfx,thud(),0.45,0.8)          # hook stamp lands
add(sfx,rip(),W[('cards?','L2')]+0.25,0.8)
for w in ('Lost.','Washed.','Forgotten.'): add(sfx,thud(),W[(w,'L2')]-0.03+0.12,0.7)
for k in range(30): add(sfx,tick(),8.38+k*0.05,0.25)   # typing
add(sfx,thud(),10.03,0.5)          # send
add(sfx,thud(),10.30+1.0,0.6)      # tap to stamp
add(sfx,tick(),14.35+0.8,0.6); add(sfx,chime(),14.35+1.4,0.6)
add(sfx,thud(),16.95+0.55,0.6); add(sfx,chime(),16.95+0.75,0.8)
add(sfx,thud(),W[('BUILD,','L5')]+0.05,0.7); add(sfx,thud(),19.75+2.85,0.5); add(sfx,thud(),19.75+3.3,0.7)
vo,_=sf.read('vo/voice.wav'); vo=np.pad(vo,(0,max(0,n-len(vo))))[:n]
env=np.convolve((np.abs(vo)>0.01).astype(float),np.ones(int(.3*SR))/int(.3*SR),'same')
duck=1-0.6*np.clip(env*3,0,1)
mix=out*0.16*duck+sfx*0.5+vo*1.0
fi=int(.02*SR); mix[:fi]*=np.linspace(0,1,fi); fo=int(.5*SR); mix[-fo:]*=np.linspace(1,0,fo)
sf.write('vo/mix_raw.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','vo/mix_raw.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','vo/mix.wav'],check=True)
