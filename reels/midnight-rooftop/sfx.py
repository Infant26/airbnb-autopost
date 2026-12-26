# every on-screen event gets its own sound, synthesised so timing is exact
import numpy as np,wave
SR=44100; T=22.0; N=int(SR*T); L=np.zeros(N); Rr=np.zeros(N); rs=np.random.RandomState(4)
def put(x,t,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; L[i:i+len(x)]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; Rr[i:i+len(x)]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
def env(n,a,d): t=np.arange(int(n*SR))/SR; return t,np.minimum(1,t/a)*np.exp(-t/d)
def filt(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(1/(1+(f/hi)**4))*(1-1/(1+(f/max(lo,1))**4)),len(x))
nz=lambda s:rs.normal(size=int(s*SR))
def ping(fr,d=.5): t,e=env(1.6,.002,d); return sum(np.sin(2*np.pi*fr*k*t)*e**(1+.5*i)*a for i,(k,a) in enumerate(((1,1),(2.01,.35),(3.02,.18),(5.4,.07))))
def boom(f0,f1,d): t,e=env(1.8,.003,d); f=f1+(f0-f1)*np.exp(-t*14); return np.sin(2*np.pi*np.cumsum(f)/SR)*e
def splash(s): t,e=env(1.4,.012,.26); x=filt(nz(1.4),500,6500)*e; t2,e2=env(1.4,.09,.45); return (x+filt(nz(1.4),1800,9000)*e2*.35)*s
def pop(d): t,e=env(1.6,.002,.20); x=filt(nz(1.6),30,240)*e*3.2; c=nz(1.6); c=filt(c,2500,11000)*(rs.rand(len(c))>.9965)*0+filt(nz(1.6)*(rs.rand(int(1.6*SR))>.994),2000,12000)*np.exp(-((t-.65)/.35)**2)*5; return (x+c)*d
# filament strikes
t=np.arange(int(.5*SR))/SR; put(np.sin(2*np.pi*100*t)*np.sign(np.sin(2*np.pi*50*t))*np.exp(-t*6)*.12,.5); 
for d in(0,.10,.22): put(ping(2637,.05),.5+d,.10)
for i,(a,n) in enumerate(zip((2.05,2.2,2.25,2.35,2.6,2.95,3.2,3.45),(0,2,4,5,7,9,11,12))): put(ping(523.25*2**(n/12),.35),a,.085,(-1)**i*.4)
for i in range(26): put(ping(1046*2**([0,2,4,7,9,12][i%6]/12),.22),3.55+i*.045,.03,rs.uniform(-.8,.8))
# lift off the roof, sea arrives
t=np.arange(int(2.0*SR))/SR; put(filt(nz(2.0),200,2600)*np.sin(np.pi*np.minimum(1,t/2.0))**2,5.9,.16)
s=filt(nz(9.0),60,900); s2=filt(nz(9.0),1200,5000); q=np.arange(len(s))/SR; put((s*(.7+.3*np.sin(q*1.5))*.16+s2*(.5+.5*np.sin(q*1.5-.8))*.035)*np.minimum(1,q/1.0)*np.minimum(1,(9-q)/1.2),6.6)
for i,a in enumerate((7.55,8.2,8.85,9.5,10.15)): put(boom(110,44,.34),a+.05,.62); put(splash(.20),a+.03,1,(-1)**i*.25); put(ping(392*2**(i*2/12),.4),a+.06,.12); put(splash(.10),a+.62)
put(boom(120,38,.55),10.9,.8); [put(splash(.15),10.88+.05*i,1,-.6+.4*i) for i in range(4)]
t=np.arange(int(1.1*SR))/SR; put(filt(nz(1.1),900,9000)*(t/1.1)**2.5,11.45,.20)
for i in range(46): put(ping(1568*2**(rs.choice([0,2,4,7,9,12,14])/12),.12),11.5+1.15*rs.rand(),.022,rs.uniform(-1,1))
put(boom(140,34,.8),12.55,1.0)
for a,p,g in ((12.43,-.4,.5),(12.71,.5,.45),(12.97,0,.5),(13.27,-.6,.42),(13.5,.6,.42),(13.75,0,.4),(14.0,.3,.36),(14.17,-.5,.3),(14.9,.5,.26),(15.7,-.1,.28),(16.6,-.5,.2),(17.3,.3,.24),(18.3,-.3,.17),(19.2,.2,.13),(20.2,0,.12)): put(pop(g),a,1,p)
t=np.arange(int(.9*SR))/SR; put(filt(nz(.9),300,3500)*np.sin(np.pi*t/.9)**2,13.9,.13)
m=np.tanh(np.stack([L,Rr],1)*.9); fo=np.minimum(1,(T-np.arange(N)/SR)/.8)[:,None]; w=wave.open('assets/sfx/events.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*fo*32000).astype('<i2').tobytes()); w.close(); print(abs(m).max())
