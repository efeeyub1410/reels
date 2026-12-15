import json, numpy as np, soundfile as sf, subprocess
SR=44100; W=json.load(open('vo/words.json')); TOTAL=13.2; n=int(TOTAL*SR)
rng=np.random.default_rng(3); out=np.zeros(n); sfx=np.zeros(n)
def add(buf,sig,start,g=1.0):
    i=int(start*SR); j=min(n,i+len(sig))
    if 0<=i<n: buf[i:j]+=sig[:j-i]*g
def tt(d): return np.arange(int(d*SR))/SR
def kick(): t=tt(.35); f=50+110*np.exp(-t*28); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*0.9
def hat(): t=tt(.06); return rng.standard_normal(len(t))*np.exp(-t*70)*0.12
def clap(): t=tt(.2); return rng.standard_normal(len(t))*np.exp(-t*25)*0.3
def bass(f,d): t=tt(d); s=np.sign(np.sin(2*np.pi*f*t))*0.5+np.sin(2*np.pi*f*t)*0.5; return s*np.minimum(1,t*80)*np.exp(-t*3)*0.22
def keys(f,d): t=tt(d); return sum(np.sin(2*np.pi*f*m*t)/m for m in (1,2,3))*np.exp(-t*4)*0.08*np.minimum(1,t*200)
def whoosh(d=.45): t=tt(d); nz=rng.standard_normal(len(t)); env=np.sin(np.pi*t/d)**2; return np.convolve(nz,np.ones(25)/25,'same')*env*0.9
def thud(): t=tt(.3); f=90+160*np.exp(-t*30); return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)+rng.standard_normal(len(t))*np.exp(-t*60)*0.4)*0.9
def rip(): t=tt(.35); nz=rng.standard_normal(len(t)); g=(np.sin(2*np.pi*38*t)>0.2).astype(float); return np.convolve(nz,np.ones(4)/4,'same')*g*np.exp(-t*6)*0.5
def paper(): t=tt(.18); nz=rng.standard_normal(len(t)); return np.convolve(nz,np.ones(6)/6,'same')*np.exp(-t*22)*0.5
def tick(): t=tt(.05); return np.sin(2*np.pi*1800*t)*np.exp(-t*90)*0.35
def chime(): t=tt(1.0); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*3) for f in (1046,1318,1568))*0.12
def ching():
    t=tt(1.2); bell=sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in ((2093,4),(2637,5),(3136,6)))*0.13
    t2=tt(.08); clk=rng.standard_normal(len(t2))*np.exp(-t2*80)*0.5; o=bell.copy(); o[:len(clk)]+=clk; return o
BPM=124; beat=60/BPM; notes=[55,55,65.4,49]; chords=[220,220,261.6,196]
b=0;i=0
while b<TOTAL:
    bar=int(i/4)%4; add(out,kick(),b); add(out,hat(),b+beat/2)
    if i%2==1: add(out,clap(),b)
    add(out,bass(notes[bar],beat*.9),b)
    if i%4==0: add(out,keys(chords[bar],beat*3.5),b)
    b+=beat;i+=1
out=out/np.max(np.abs(out))
def snip():
    t=tt(.09); n_=rng.standard_normal(len(t)); n_=n_-np.convolve(n_,np.ones(6)/6,'same'); a=n_*np.exp(-t*60)*0.6; return np.concatenate([a,np.zeros(int(.03*SR)),a*0.8])
def pop(f0=420): t=tt(.14); f=f0+500*t/.14; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*22)*0.6
def slam(T,g=1.0): add(sfx,tick(),T,0.5*g); add(sfx,whoosh(.4),T-.03,0.45*g); add(sfx,snip(),T+.02,0.7*g); add(sfx,thud(),T+.21,0.75*g); add(sfx,pop(),T+.21,0.3*g)
# haircuts: tap -> old hair whooshes off (snip) -> new one lands
add(sfx,whoosh(.4),0,0.5); add(sfx,snip(),0,0.6); add(sfx,thud(),0,0.6)
for T in (.5,.92,1.46): slam(T)
add(sfx,thud(),1.86+.12,1.0); add(sfx,chime(),2.0,0.7)                  # THAT ONE stamp
add(sfx,whoosh(),2.78,0.5)
for k in range(24): add(sfx,tick(),3.0+k*.048,0.2)                      # typing
add(sfx,pop(600),4.5,0.6); add(sfx,whoosh(.5),4.68,0.6); add(sfx,thud(),5.03,0.6)
slam(4.95+.5,.8); slam(4.95+1.2,.8); add(sfx,pop(700),4.95+1.87,0.6); add(sfx,chime(),4.95+1.9,0.3)
add(sfx,pop(500),7.45,0.5); add(sfx,whoosh(.5),7.5,0.5)                 # sheet slides up
add(sfx,pop(380),7.8,0.6)                                               # "just a little off"
for r in (7.76,8.21,8.66): add(sfx,thud(),r+.06,0.5); add(sfx,tick(),r+.05,0.5)
add(sfx,rip(),W['L4']['exact'],0.45); add(sfx,chime(),9.22,0.5)
add(sfx,whoosh(.35),9.7,0.3); add(sfx,whoosh(),10.1,0.5); add(sfx,thud(),W['L5']['BUILD']+.04,0.9)
for k in range(16): add(sfx,tick(),11.4+k*.053,0.18)
for T in (10.8,11.4,12.0): slam(T,.35)
add(sfx,pop(700),12.42,0.6); add(sfx,whoosh(.4),12.82,0.6)
vo,_=sf.read('vo/voice.wav'); vo=np.pad(vo,(0,max(0,n-len(vo))))[:n]
env=np.convolve((np.abs(vo)>0.01).astype(float),np.ones(int(.3*SR))/int(.3*SR),'same')
duck=1-0.6*np.clip(env*3,0,1)
mix=out*0.16*duck+sfx*0.42+vo*1.0
fi=int(.004*SR); mix[:fi]*=np.linspace(0,1,fi); fo=int(.06*SR); mix[-fo:]*=np.linspace(1,0,fo)
sf.write('vo/mix_raw.wav',mix,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','vo/mix_raw.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','vo/mix.wav'],check=True)
