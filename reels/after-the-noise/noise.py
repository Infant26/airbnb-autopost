# party noise: festival music + layered crowd voices + horns. also drives the bars (bands.npy, beat.npy)
import numpy as np,subprocess,glob
SR=44100; T=8.0; N=int(SR*T); rs=np.random.RandomState(2)
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def fit(x): return np.pad(x,(0,max(0,N-len(x))))[:N]
def filt(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(1/(1+(f/hi)**4))*(1-1/(1+(f/max(lo,1))**4)),len(x))
m=rd('assets/bgm/party_raw.wav'); r=np.sqrt(np.convolve(m**2,np.ones(4410)/4410,'same')); st=int(np.argmax(r>.6*r.max())); m=fit(m[st:]); m/=abs(m).max(); print('music starts',st/SR,len(m)/SR)
c=np.zeros(N)
for p in sorted(glob.glob('assets/crowd/c*.wav')):
    v=rd(p); v/=abs(v).max()+1e-9
    for _ in range(5):
        k=rs.uniform(.86,1.16); w=np.interp(np.arange(0,len(v),k),np.arange(len(v)),v); w=np.roll(np.tile(w,4),rs.randint(len(w)))[:N]; c+=fit(filt(w,220,3800))*rs.uniform(.4,1)
c/=abs(c).max(); t=np.arange(N)/SR
def horn(t0,d,f0): q=t-t0; e=np.clip(q/.02,0,1)*np.clip((d-q)/.06,0,1); ph=2*np.pi*f0*q; return filt(sum(np.sign(np.sin(ph*k))*a for k,a in ((1,1),(1.26,.8),(1.5,.6))),250,4200)*e
h=horn(.55,.30,415)+horn(.95,.55,415)+horn(2.55,.22,349)+horn(2.85,.22,349)+horn(3.15,.6,349)
mix=.62*m+.50*c+.10*h; mix/=abs(mix).max(); np.save('assets/bgm/party.npy',mix)
# analyser, one frame per video frame
nf=240; W=4096; fr=np.fft.rfftfreq(W,1/SR); ed=np.geomspace(45,11000,41); B=np.zeros((nf,40)); win=np.hanning(W); X=np.pad(mix,(W//2,W))
for i in range(nf): S=abs(np.fft.rfft(X[int(i/30*SR):][:W]*win)); B[i]=[S[(fr>=a)&(fr<max(b,a+12))].mean() if ((fr>=a)&(fr<max(b,a+12))).any() else 0 for a,b in zip(ed,ed[1:])]
B=np.log1p(B/np.median(B)*1.4); lo=np.percentile(B[:120],12,axis=0); hi=np.percentile(B[:120],97,axis=0); B=np.clip((B-lo)/(hi-lo+1e-6),0,1.15)**1.5
for i in range(1,nf): B[i]=np.maximum(B[i],B[i-1]*.78)
np.save('blender/bands.npy',B); lowm=filt(mix,40,150); e=np.array([np.sqrt((lowm[int(i/30*SR):int((i+1)/30*SR)]**2).mean()) for i in range(nf)]); e=np.clip((e-np.percentile(e[:120],20))/(np.percentile(e[:120],96)-np.percentile(e[:120],20)+1e-9),0,1); np.save('blender/beat.npy',e); print('beat',e[:60].round(1).tolist(),'band mean',B[:110].mean().round(2))
