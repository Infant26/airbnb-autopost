import numpy as np,wave
SR=44100; T=16.; N=int(SR*T); L=np.zeros(N); Rr=np.zeros(N); rs=np.random.RandomState(6); tt=np.arange(N)/SR
def put(x,t0,g=1,pan=0): i=int(t0*SR); x=x[:max(0,N-i)]; L[i:i+len(x)]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; Rr[i:i+len(x)]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
def filt(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(1/(1+(f/hi)**4))*(1-1/(1+(f/max(lo,1))**4)),len(x))
nz=lambda s:rs.normal(size=int(s*SR))
def bell(f,d): q=np.arange(int(d*3*SR))/SR; return sum(np.sin(2*np.pi*f*k*q+i)*np.exp(-q/(d/(1+.7*i)))*a for i,(k,a) in enumerate(((1,1),(2.0,.55),(2.74,.4),(4.07,.22),(5.4,.14))))*np.minimum(1,q/.002)
def light(): q=np.arange(int(.55*SR))/SR; return filt(nz(.55),180,1900)*np.minimum(1,q/.03)*np.exp(-q*8)
for a,f,p in ((.12,523.25,-.35),(1.02,659.25,0),(1.92,783.99,.35)): put(light(),a-.03,.5,p); put(bell(f,.75),a,.13,p)
for k in range(9): put(light(),2.65+.09*k,.13,rs.uniform(-.8,.8)); put(bell(1046.5*2**([0,2,4,7,9][k%5]/12),.25),2.65+.09*k,.02,rs.uniform(-.8,.8))
# powder pouring onto stone, fine and dry
q=np.arange(int(1.7*SR))/SR; put(filt(nz(1.7)*(rs.rand(len(q))>.55),2600,9500)*(.55+.45*np.sin(2*np.pi*5.2*q))*np.minimum(1,q/.15)*np.clip((1.7-q)/.3,0,1),2.75,.055)
q=np.arange(int(1.2*SR))/SR; put(filt(nz(1.2),500,5000)*np.sin(np.pi*q/1.2)**2,4.05,.14)
for k in range(60): put(bell(1568*2**(rs.choice([0,2,4,7,9,12])/12),.12),4.1+1.5*rs.beta(2,2),.010,rs.uniform(-1,1))
put(filt(nz(.6)*(rs.rand(int(.6*SR))>.7),1800,8000)*np.hanning(int(.6*SR)),5.2,.06); put(bell(523.25,1.1),5.62,.10); put(bell(783.99,1.1),5.64,.07)
for a in (6.15,7.35,8.5,9.65,11.9): put(filt(nz(.7),250,2200)*np.hanning(int(.7*SR))**1.5,a-.1,.085,rs.uniform(-.3,.3))
put(bell(523.25,1.6),12.2,.11,-.2); put(bell(659.25,1.6),12.26,.08,.2); put(bell(1046.5,1.4),12.34,.05); put(bell(783.99,1.),13.2,.05)
bed=filt(nz(T)*(rs.rand(N)>.9985)*6,900,6000)*.10+filt(nz(T),60,400)*.010; L+=bed; Rr+=np.roll(bed,1300)
m=np.tanh(np.stack([L,Rr],1)); m*=np.minimum(1,(T-tt)/.7)[:,None]; w=wave.open('assets/sfx/events.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*31000).astype('<i2').tobytes()); w.close(); print(abs(m).max())
