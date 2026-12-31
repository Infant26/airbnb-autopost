# glow, grade, real photos with depth drift, light dissolves. 450 frames (15 s)
import sys,os,cv2,numpy as np,math
S='/private/tmp/claude-501/s/168181582650/scratchpad/ko'; D_=os.path.dirname(os.path.abspath(__file__)); M=D_+'/../../../media'; W,H=1080,1920
sm=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0,min(1,x))); gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def load(p):
    a=cv2.imread(p)[:,:,::-1].astype(np.float32)/255; a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.5,0,1); m=a.min(2); k=np.clip((m-.50)/.30,0,1); k=k*k*(3-2*k); core=np.clip(cv2.GaussianBlur(k,(0,0),9)*1.5-.62,0,1); k=(k*(1-.62*core))[...,None]   # candle-coloured flames: gold edge, pale heart
    return np.clip(a*(1-k*np.array([0,.29,.64],np.float32))*np.array([1.03,.95,.90],np.float32),0,1)
def grade(im,bl=1.,th=.35,vig=.30,gain=1.):
    l=np.clip(im,0,1)**2.2*gain; m=l.max(2,keepdims=True); b=l*np.clip((m-th)/.5,0,1); s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); o=0
    for sg,w in ((2.5,.30),(8,.24),(26,.22),(70,.16)): o=o+cv2.GaussianBlur(s,(0,0),sg)*w*bl
    l=l+cv2.resize(o,(W,H))*np.array([1.08,.88,.62]); v=1-vig*(((gx/W-.5)*1.25)**2+((gy/H-.5)*1.05)**2)[...,None]*1.6; return np.clip(l*v,0,None).astype(np.float32)
def fin(l,f):
    l=np.where(l<.7,l,.7+.3*(1-np.exp(-(l-.7)/.3))); o=np.clip(l,0,1)**(1/2.2); g=np.random.RandomState(f).normal(0,1,(H//2,W//2)).astype(np.float32); o=o+cv2.resize(g,(W,H))[...,None]*.012; return (np.clip(o,0,1)*255+.5).astype(np.uint8)
def k3(f):
    f=int(max(0,min(f,450))); a=f'{S}/a/k{f:04d}.jpg'
    if os.path.exists(a): return load(a)
    return (load(f'{S}/a/k{f-1:04d}.jpg')+load(f'{S}/a/k{f+1:04d}.jpg'))/2
# (file, centre x from-to, centre y, visible height from-to, warmth)
PH=[(M+'/2nd-floor/2nd floor hall1.jpeg',(.64,.62),.5,(.985,.90),1.0),(M+'/2nd-floor/terrace3.jpeg',(.745,.73),.5,(.985,.90),1.),(M+'/2nd-floor/2nd floor master bedroom1.jpeg',(.755,.78),.5,(.985,.90),1.),(M+'/2nd-floor/terrace5.jpeg',(.47,.51),.47,(.93,.85),1.)]
C={}
def photo(i,u):
    p,cx,cy,ch,wm=PH[i]
    if i not in C:
        a=cv2.imread(p)[:,:,::-1].astype(np.float32)/255; a=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); C[i]=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),2.0))*.45,0,1).astype(np.float32)
    a=C[i]; h,w=a.shape[:2]; e=u*.8+.2*u*u*(3-2*u); k=(ch[0]+(ch[1]-ch[0])*e)*h/H; hw=W/2*k; x0=np.clip((cx[0]+(cx[1]-cx[0])*e)*w,hw,w-hw); o=cv2.remap(a,(x0+(gx-W/2)*k).astype(np.float32),(cy*h+(gy-H/2)*k).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); return np.clip(o*np.array([1.03,.985,.92],np.float32),0,1)
T0=6.15; TP=[6.15,7.35,8.50,9.65]; TB=11.9; XF=.42     # photo starts, then the greeting shot
RS=np.random.RandomState(3); BK=[(RS.rand(),RS.rand(),RS.uniform(25,120),RS.uniform(.15,.7),RS.uniform(-30,30)) for _ in range(26)]
def leak(q,sd):                                        # candle-glow bokeh sweeping through each change
    a=math.sin(math.pi*max(0,min(1,q)))**1.4; o=np.zeros((H//4,W//4),np.float32)
    for x,y,r,b,v in BK: cv2.circle(o,(int(((x+sd*.37)%1*W+v*q*4)/4),int(((y+sd*.61)%1*H-q*160)/4)),int(r/4),float(b*.34),-1,cv2.LINE_AA)
    o=cv2.GaussianBlur(o,(0,0),2.2); return cv2.resize(o,(W,H))[...,None]*np.array([1,.56,.18],np.float32)*a+a*.05*np.array([1,.5,.16],np.float32)
def scene(i,t):
    if i==0: return grade(k3(min(round(t*30),196)),1.,.38,.26,1.5)
    if i<=4: st=TP[i-1]; en=(TP+[TB])[i]+XF; return grade(photo(i-1,(t-st)/(en-st)),.55,.6,.42)*(.80 if i in(1,3) else .92)
    return grade(k3(max(330,min(450,330+round((t-TB)*30*.97)))),1.,.38,.26,1.5)
def frame(f):
    t=f/30; TT=TP+[TB]; i=sum(t>=x for x in TT); l=scene(i,t)
    if i and t<TT[i-1]+XF: q=(t-TT[i-1])/XF; m=sm(q); l=scene(i-1,t)*(1-m)+l*m+leak(q,i)
    if i==5: e=sm((t-TB)/.9); l=l*(1-.50*e*np.clip((gy-380)/160,.25,1)*np.clip(1-(gy-930)/130,0,1))[...,None]
    return fin(l,f)
if __name__=='__main__':
    out=sys.argv[2] if len(sys.argv)>2 else S+'/out'; os.makedirs(out,exist_ok=True); a=sys.argv[1]; fr=[int(x) for x in a.split(',')] if '-' not in a else range(*[int(v)+i for i,v in enumerate(a.split('-'))])
    for f in fr: cv2.imwrite(f'{out}/f{f:04d}.jpg',frame(f)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
