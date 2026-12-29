# full sound bed: party noise that sinks underwater and dies, real-sounding sea, then small sounds on each visible event
import numpy as np,wave,json
SR=44100; T=22.5; N=int(SR*T); L=np.zeros(N); Rr=np.zeros(N); rs=np.random.RandomState(4); t=np.arange(N)/SR
sm=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
def put(x,t0,g=1,pan=0):
    i=int(t0*SR); x=x[:max(0,N-i)]; L[i:i+len(x)]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; Rr[i:i+len(x)]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
def filt(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(1/(1+(f/hi)**4))*(1-1/(1+(f/max(lo,1))**4)),len(x))
nz=lambda s:rs.normal(size=int(s*SR))
# party, crossfading through ever darker low-pass copies
p=np.load('assets/bgm/party.npy'); M=len(p); q=np.arange(M)/SR; c=[p]+[filt(p,20,h) for h in (3200,1100,380,150)]; k=np.interp(q,[3.7,4.4,5.1,5.9,6.8],[0,1,2,3,4]); out=np.zeros(M)
for i,x in enumerate(c): out+=x*np.clip(1-abs(k-i),0,1)
g=1-sm((q-3.8)/3.2)*1.0; put(out*g,0,.62,-.05); d=int(.011*SR); Rr[d:M]+=(out*g)[:M-d]*.10; L[2*d:M]+=(out*g)[:M-2*d]*.08
# glitch ticks on the torn frames
B=np.load('blender/beat.npy')
for f in range(0,112):
    if B[f]>.9 and rs.rand()<.5: x=np.sign(np.sin(2*np.pi*rs.choice([220,880,1760])*np.arange(int(.03*SR))/SR)); put(x*np.hanning(len(x)),f/30,.035,rs.uniform(-.6,.6))
# sea: each swell is a wash that builds, breaks and drains (matches the 4 s swell in the water)
def wash(d,br): q=np.arange(int(d*SR))/SR; u=q/d; e=np.where(u<br,(u/br)**2.4,np.exp(-(u-br)*4.2)); return filt(nz(d),90,1500)*e*.9+filt(nz(d),1500,8000)*np.where(u<br,(u/br)**5,np.exp(-(u-br)*6))*.55
sea=np.zeros((2,N))
def ps(x,t0,g,pan):
    i=int(t0*SR); x=x[:max(0,N-i)]; sea[0,i:i+len(x)]+=x*g*(1-pan*.5); sea[1,i:i+len(x)]+=x*g*(1+pan*.5)
for i,(a,g_,pn) in enumerate(((5.6,.10,-.3),(7.2,.17,.3),(9.0,.22,-.4),(10.7,.26,.3),(12.4,.16,0),(14.6,.08,-.3),(16.6,.07,.4),(18.6,.08,-.3),(20.4,.07,.2))): ps(wash(4.6,.42),a,g_,pn)
bed=filt(nz(T),60,700)*.05*sm((t-5)/3)*(1-.6*sm((t-12.6)/1)); L+=sea[0]+bed; Rr+=sea[1]+np.roll(bed,900)
def tone(f,d,a=.004): q=np.arange(int(d*4*SR))/SR; return sum(np.sin(2*np.pi*f*k*q)*np.exp(-q/(d/(1+.6*i)))*w for i,(k,w) in enumerate(((1,1),(2.0,.4),(3.01,.16))))*np.minimum(1,q/a)
# the line goes still (one low glass note), the sun lifts (warm swell)
put(tone(220,1.6,.05),6.75,.07); put(tone(329.6,1.6,.05),6.85,.05); u=np.arange(int(3*SR))/SR; put(sum(np.sin(2*np.pi*f*u) for f in (110,164.8,220,277.2))*np.sin(np.pi*u/3)**2,7.5,.028)
# ripples between pictures
for a in (12.72,14.95,16.35):
    n=filt(nz(.9),250,2600)*np.hanning(int(.9*SR))**1.5; put(n,a-.05,.16); 
    for j,fr in enumerate((620,840,1100)): q=np.arange(int(.16*SR))/SR; put(np.sin(2*np.pi*(fr*q+fr*1.6*q*q))*np.exp(-q*26)*np.minimum(1,q*300),a+.05+.07*j,.05,(-.3,.3,0)[j])
# coffee drop, steel touch, morning birds
q=np.arange(int(.2*SR))/SR; put(np.sin(2*np.pi*(760*q+1500*q*q))*np.exp(-q*22)*np.minimum(1,q*400),16.5,.14); put(tone(2350,.10),17.35,.022,.2); put(tone(3510,.07),17.36,.012,.2)
for a,b,pn in ((10.2,3600,-.7),(11.6,4100,.6),(13.4,3900,-.5),(15.5,4300,.7),(17.0,3700,-.6),(18.2,4200,.5),(19.7,3800,-.7),(21.0,4100,.6)):
    for j in range(rs.randint(2,5)): d_=.07+.05*rs.rand(); q=np.arange(int(d_*SR))/SR; f_=b*(1+rs.uniform(-.08,.12)); put(np.sin(2*np.pi*(f_*q+rs.choice([-1,1])*4500*q*q))*np.hanning(len(q)),a+j*.13,.012,pn)
m=np.stack([L,Rr],1); m=np.tanh(m*1.0); m*=np.minimum(1,(T-t)/.9)[:,None]; w=wave.open('assets/sfx/events.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*31000).astype('<i2').tobytes()); w.close()
r=lambda a,b:round(20*np.log10(np.sqrt((m[int(a*SR):int(b*SR)]**2).mean())+1e-9),1); print('noise',r(0,3.5),'settling',r(5,6.5),'sea',r(9,12),'end',r(19,22))
