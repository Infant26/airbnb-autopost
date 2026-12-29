# grade, bloom, glitch, fog, steam, parallax photos and ripples. final frames 0-674 (22.5 s)
import sys,os,cv2,numpy as np,math,json
D_=os.path.dirname(os.path.abspath(__file__)); S='/private/tmp/claude-501/s/168181582650/scratchpad/an'; W,H=1080,1920; END=675
RP=D_+'/../../..'
BEAT=np.load(D_+'/beat.npy'); T1,T2,T3=12.72,14.95,16.35; RL=.72
sm=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0,min(1,x)))
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def load(p):
    a=cv2.imread(p)[:,:,::-1].astype(np.float32)/255
    if a.shape[1]!=W: a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.45,0,1)
    return a
def grade(im,bl=1.,th=.35,vig=.30,tint=(1.03,.95,.84)):
    l=np.clip(im,0,1)**2.2; m=l.max(2,keepdims=True); b=l*np.clip((m-th)/.5,0,1); s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); o=0
    for sg,w in ((2.5,.30),(8,.22),(26,.20),(70,.14)): o=o+cv2.GaussianBlur(s,(0,0),sg)*w*bl
    l=l+cv2.resize(o,(W,H))*np.array(tint); v=1-vig*(((gx/W-.5)*1.25)**2+((gy/H-.5)*1.05)**2)[...,None]*1.6; return np.clip(l*v,0,None).astype(np.float32)
def fin(l,f):
    l=np.where(l<.7,l,.7+.3*(1-np.exp(-(l-.7)/.3))); o=np.clip(l,0,1)**(1/2.2); g=np.random.RandomState(f).normal(0,1,(H//2,W//2)).astype(np.float32); o=o+cv2.resize(g,(W,H))[...,None]*.012; return (np.clip(o,0,1)*255+.5).astype(np.uint8)
def warp(im,dx,dy): return cv2.remap(im.astype(np.float32),gx+dx,gy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
# ---- the noise: colour split and torn slices on the beat, gone by the time it settles
def glitch(im,f):
    t=f/30; k=1-sm((t-3.6)/1.5)
    if k<=0: return im
    b=float(BEAT[min(f,len(BEAT)-1)]); rs=np.random.RandomState(f//2); r=((gx-W/2)/W,(gy-H/2)/H); a=(3+15*b)*k; o=np.stack([warp(im[...,0],-a*r[0]-a*.5,-a*r[1]),im[...,1],warp(im[...,2],a*r[0]+a*.5,a*r[1])],2)
    if b>.62 or f<3:
        for _ in range(rs.randint(3,8)):
            y=rs.randint(0,H-60); h=int(rs.randint(8,110)); d=int(rs.normal(0,70)*k); o[y:y+h]=np.roll(o[y:y+h],d,1); 
            if rs.rand()<.35: o[y:y+h]=o[y:y+h][:,:,[2,0,1]]
        o=o*(1-.10*k*((gy.astype(int)//3)%2)[...,None])
    return o
# ---- morning haze lying on the horizon
FN=cv2.GaussianBlur(np.random.RandomState(8).rand(256,2048).astype(np.float32),(0,0),18); FN=(FN-FN.min())/(FN.max()-FN.min())
def fog(l,t):
    k=sm((t-8.1)/2.2)*.34
    if k<=0: return l
    pit=math.radians(6.4)*sm((t-7.6)/3.6); hy=H/2-math.tan(pit)*27/36*H; o=l
    for sp,yo,sg,a in ((26,-12,58,1.),(-15,26,95,.6)):
        n=cv2.remap(FN,(gx*.55+t*sp+400)%2047,np.clip((gy-hy)*.22+128,0,255),cv2.INTER_LINEAR); m=np.exp(-((gy-hy-yo)/sg)**2)*(.25+1.1*n)*k*a; m=np.clip(m,0,.8)[...,None]; o=o*(1-m)+np.array([.86,.50,.32],np.float32)*m
    return o
# ---- steam: buoyant noise curling off the coffee, brightest against the shade
TR=json.load(open(S+'/cup/track.json')) if os.path.exists(S+'/cup/track.json') else None
def wn(i,s): X=np.fft.fft2(np.random.RandomState(20+i).normal(size=(1024,1024))); k=np.fft.fftfreq(1024)*2*np.pi; n=np.real(np.fft.ifft2(X*np.exp(-(k[:,None]**2+k**2)*s*s/2))); return np.pad(n/n.std(),((0,1),(0,1)),'wrap').astype(np.float32)
SN=[wn(i,s) for i,s in enumerate((46,22,10))]
def steam(l,c):
    f=int(min(c,219)); (cx,cy),(ex,ey),(ux,uy)=TR[str(f)]; R=abs(ex-cx)+1; up=max(cy-uy,R*.6); t=c/30; v=(cy-gy)/up; u=(gx-cx)/R; z=np.clip(v,0,None); wr=lambda n,x,y: cv2.remap(n,(x%1024).astype(np.float32),(y%1024).astype(np.float32),cv2.INTER_LINEAR)
    X=u*70; Y=v*210+t*95; d1=wr(SN[0],X*.8+t*7,Y*.8)*26*np.clip(z*1.6,.1,1.6); d2=wr(SN[1],X+300,Y+200)*12*np.clip(z*2,.1,1.4); n=wr(SN[1],X+d1+d2,Y*.62+d1*.5)+.6*wr(SN[2],(X+d1)*1.1,Y*.62+d2+500); rd=np.clip(1-abs(n)*1.25,0,1)**2.2; md=np.clip(wr(SN[1],X*.7+600,Y*.5+90)*.5+.72,0,1); dens=rd*md*1.0+np.clip(n*.3+.05,0,1)*.28
    sp=.42+.34*z; env=np.exp(-((u-wr(SN[0],Y*.35,Y*0+77)*.22*z)/sp)**4)*np.clip((v+.06)/.22,0,1)*np.clip((2.1-v)/1.5,0,1); a=np.clip(dens*env*.55*(R/250)**.12,0,.7)*sm((t+.2)/1.2)*(1-.35*sm((t-2.7)/1)); a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.6+2.2*sm(t/1.5)*0+1.0)[...,None]; return l*(1-a*.55)+np.array([1.,.88,.74],np.float32)*a*.50
# ---- photos with painted depth
def ext(p): im=cv2.imread(p)[:,:,::-1].astype(np.float32)/255; im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); return np.clip(im+(im-cv2.GaussianBlur(im,(0,0),2.0))*.5,0,1).astype(np.float32)
IM={'front':ext(RP+'/reels/ocean-rise/assets/img/outside.jpg'),'tub':ext(RP+'/reels/ocean-rise/assets/img/tub.jpg')}
def dep(k,polys,bl):
    h,w=IM[k].shape[:2]; d=np.zeros((h,w),np.float32); Y,X=np.mgrid[0:h,0:w].astype(np.float32); Y/=h; X/=w
    for p,v in polys: m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[(np.array(p)*[w,h]).astype(np.int32)],1); d[m>0]=v(X,Y)[m>0] if callable(v) else v
    return cv2.GaussianBlur(d,(0,0),bl)
gr=lambda h,g:(lambda X,Y:np.clip((Y-h)/(1-h),0,1)*g)
DP={'front':dep('front',[([(0,.33),(.16,.38),(.16,.75),(0,.8)],.18),([(.16,.2),(.52,0),(.76,0),(.80,.86),(.14,.80)],.40),([(.50,.0),(.78,.0),(.80,.35),(.80,.86),(.52,.84)],.50),([(.80,.2),(1,0),(1,.85),(.88,.72)],.5),([(.0,.77),(.15,.80),(1,.86),(1,1),(0,1)],lambda X,Y:np.clip(.42+(Y-.78)*2.4,0,1)),([(.13,.65),(.52,.65),(.52,.85),(.13,.81)],.47),([(.73,.85),(.97,.84),(.98,.98),(.75,.98)],.72)],14),
    'tub':dep('tub',[([(0,0),(1,0),(1,1),(0,1)],lambda X,Y:np.clip(.15+abs(X-.36)*.55,0,1)),([(.0,.75),(.36,.7),(.82,1),(0,1)],lambda X,Y:np.clip(.2+(Y-.72)*2,0,1)),([(.06,.67),(.2,.55),(.36,.54),(.5,.60),(.53,.68),(.50,.9),(.36,.97),(.15,.97),(.07,.87)],.62),([(.75,.64),(1,.62),(1,1),(.8,1)],.8)],14)}
def photo(k,u):
    im,D=IM[k],DP[k]; h,w=im.shape[:2]; e=u*.75+.25*(u*u*(3-2*u))
    if k=='front': cx=.405+.045*e; cy=.50; ch=.985-.075*e; px,pz=-46*(e-.5),.06*(e-.5)
    else: cx=.300+.030*e; cy=.52+.02*e; ch=.955-.08*e; px,pz=52*(e-.5),.07*(e-.5)
    kk=ch*h/H; sx=cx*w+(gx-W/2)*kk; sy=cy*h+(gy-H/2)*kk; x,y=sx.copy(),sy.copy()
    for _ in range(5): d=cv2.remap(D,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); x=sx+px*d*2-(sx-cx*w)*pz*d; y=sy-(sy-.5*h)*pz*d
    o=cv2.remap(im,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); o=np.clip(o,0,1)
    if k=='front': o=o*np.array([1.05,.985,.90],np.float32); q=.5+.5*math.tanh((e-.35)*3); o=o*(1+.07*np.exp(-((gx-W*(1.2-1.1*q))/420)**2)[...,None])
    return np.clip(o,0,1)
def cup(c):
    c=max(0,min(c,184)); a=S+f'/cup/c{int(c):04d}.jpg'
    if os.path.exists(a): im=load(a)
    else: p=int(c)-1; n=int(c)+1; im=(load(S+f'/cup/c{p:04d}.jpg')+load(S+f'/cup/c{n:04d}.jpg'))/2
    return steam(grade(im,.75,.55,.24),c)
def wave(f):
    t=f/30; f=min(f,401); A=None
    if f<=190: A=grade(glitch(load(S+f'/nz/w{f:04d}.jpg'),f)*(1-sm((t-5.0)/.9)*np.array([.55,.24,.0],np.float32)),1.15,.12,.22,(1,1,1))
    if f>=176:
        B=load(S+f'/wave/w{f:04d}.jpg'); kb=1-sm((t-6.75)/1.0); B=B*(1-kb*np.array([.62,.30,.0],np.float32)); B=grade(B,.8+.6*(1-sm((t-6)/3)),.45,.26); B=fog(B,t); m=sm((f-176)/14); A=B if A is None else A*(1-m)+B*m
    return A
def ripple(A,C,q,X0,Y0,t,hl=(1,.86,.66)):
    dx,dy=gx-X0,gy-Y0; r=np.hypot(dx,dy)+1e-3; F=q**1.1*2050-120; z=(r-F)/210; env=np.exp(-z*z); am=30*env*np.sin((r-F)*.028)*(1-q*.5); ux,uy=dx/r*am,dy/r*am; A=warp(A,ux,uy); C=warp(C,ux,uy); m=1/(1+np.exp(np.clip((r-F)/34,-30,30))); g=(env*np.clip(np.cos((r-F)*.028),0,1)**4*.12*(1-q))[...,None]*np.array(hl); O=A*(1-m[...,None])+C*m[...,None]; return O+g*np.clip(O.max(2,keepdims=True)*3,0,1)
def scene(i,t):
    if i==0: return wave(int(round(t*30)))
    if i==1: return grade(photo('front',(t-T1)/(T2+RL-T1)),.35,.7,.22)
    if i==2: return grade(photo('tub',(t-T2)/(T3+RL-T2)),.9,.6,.26)
    return cup(round((t-T3)*30))
def frame(f):
    t=f/30; TT=(T1,T2,T3); i=sum(t>=x for x in TT)
    l=scene(i,t)
    if i and t<TT[i-1]+RL: q=(t-TT[i-1])/RL; l=ripple(scene(i-1,t),l,q,*((W/2,1330),(W*.42,1150),(W*.40,1290))[i-1],t)
    e=sm((t-18.95)/.8)
    if e>0: l=cv2.GaussianBlur(l.astype(np.float32),(0,0),.1+13*e)*(1-.66*e)
    return fin(l,f)
if __name__=='__main__':
    out=sys.argv[2] if len(sys.argv)>2 else S+'/out'; os.makedirs(out,exist_ok=True); a=sys.argv[1]; fr=[int(x) for x in a.split(',')] if '-' not in a else range(*[int(v)+i for i,v in enumerate(a.split('-'))])
    for f in fr: cv2.imwrite(f'{out}/f{f:04d}.jpg',frame(f)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
