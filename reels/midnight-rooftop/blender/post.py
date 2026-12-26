# grade + bloom for the Blender frames, the parallax photo shot, and the ripple between them
import sys,os,cv2,numpy as np,math,subprocess
S='/private/tmp/claude-501/s/168181582650/scratchpad/ny'; W,H=1080,1920
PH=cv2.imread('/Users/infantarun/instagram skill/airbnb-autopost/media/site/Terrace.jpg')[:,:,::-1].astype(np.float32)/255
PAD=260; h0,w0=PH.shape[:2]
top=PH[:12].mean((0,1)); noise=np.random.RandomState(1).normal(0,.004,(PAD,w0,1)).astype(np.float32); g=np.linspace(.72,1,PAD)[:,None,None]
EX=np.concatenate([np.clip(cv2.GaussianBlur(np.repeat(PH[:1],PAD,0),(0,0),30)*g+noise,0,1),PH],0).astype(np.float32); hh=EX.shape[0]
UP=2; EX=cv2.resize(EX,None,fx=UP,fy=UP,interpolation=cv2.INTER_CUBIC); EX=np.clip(EX+(EX-cv2.GaussianBlur(EX,(0,0),2.2))*.55,0,1)
# inverse depth, painted from the photo's own ground plane (horizon y=430)
D=np.zeros((h0,w0),np.float32); yy,xx=np.mgrid[0:h0,0:w0].astype(np.float32)
def poly(p,v):
    m=np.zeros((h0,w0),np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],1); D[m>0]=(v if np.isscalar(v) else v[m>0])
gd=np.clip((yy-430)/466,0,1)
poly([(0,370),(200,370),(200,430),(560,350),(560,470),(880,470),(880,240),(1100,240),(1100,470),(0,520)],.05)
poly([(0,540),(440,470),(900,447),(1040,480),(1195,300),(1195,896),(0,896)],gd); poly([(440,447),(930,447),(930,530),(440,520)],.17); poly([(1035,500),(1195,310),(1195,700),(1035,640)],.36)
poly([(0,545),(400,480),(400,560),(0,650)],.30); poly([(192,274),(885,256),(885,385),(590,345),(192,290)],np.clip(.50-abs(xx-620)/1000,.2,.5)); poly([(487,350),(502,350),(502,530),(487,530)],.24); poly([(576,370),(588,370),(588,540),(576,540)],.22); poly([(748,380),(762,380),(762,560),(748,560)],.27); poly([(698,360),(713,360),(713,560),(698,560)],.30)
poly([(735,420),(790,395),(845,420),(845,490),(815,585),(765,585),(735,480)],.33); poly([(415,555),(545,525),(552,560),(680,595),(675,640),(430,635)],.42); poly([(690,575),(790,555),(795,600),(750,670),(690,640)],.44)
poly([(317,300),(333,300),(333,560),(352,565),(352,637),(301,637),(301,565),(317,560)],.44); poly([(587,305),(607,305),(607,618),(630,625),(628,718),(566,715),(566,625),(587,618)],.60); poly([(655,640),(675,380),(700,380),(722,640),(715,715),(660,715)],.58)
poly([(20,440),(200,430),(205,520),(160,600),(150,655),(90,655),(20,540)],.42); poly([(915,540),(1000,500),(1055,560),(1000,650),(940,610)],.42); poly([(960,690),(1195,570),(1195,896),(1010,896)],.8); poly([(1145,130),(1195,130),(1195,190),(1145,190)],.85); poly([(925,220),(952,220),(952,265),(925,265)],.5)
D=np.concatenate([np.zeros((PAD,w0),np.float32),D],0); D=cv2.resize(cv2.GaussianBlur(D,(0,0),5),(w0*UP,hh*UP))
lum=cv2.GaussianBlur(EX.max(2),(0,0),3); yE=np.mgrid[0:hh*UP,0:w0*UP][0]/UP-PAD; SKY=np.clip((.20-lum)/.06,0,1)*np.clip((455-yE)/25,0,1)*(cv2.GaussianBlur(D,(0,0),4)<.12); SKY=cv2.GaussianBlur(SKY.astype(np.float32),(0,0),1.5)
sm=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0,min(1,x)))
rs=np.random.RandomState(3); FW=[(14.0,700,50,(1,.55,.20),150),(14.9,540,-10,(1,.42,.40),120),(15.7,560,-60,(1,.75,.42),175),(16.6,380,70,(.60,.74,1),120),(17.3,680,-20,(1,.60,.20),165),(18.3,480,-40,(1,.70,.35),150),(19.2,650,-90,(1,.48,.42),150),(20.2,520,-70,(1,.66,.28),170)]
DIR=rs.normal(size=(len(FW),150,3)); DIR/=np.linalg.norm(DIR,axis=2,keepdims=True)
def fire(t):
    a=np.zeros((hh*UP//2,w0*UP//2,3),np.float32); glow=np.zeros(3)
    for k,(t0,x,y,c,R) in enumerate(FW):
        q=t-t0
        if not 0<q<2.1: continue
        life=max(0,1-q/2.1); c=np.array(c)
        for j in range(9):
            q1,q2=max(0,q-j*.045),max(0,q-(j+1)*.045); f=lambda u:(np.array([x,y+PAD])+DIR[k][:,:2]*R*(1-math.exp(-2.1*u))+np.array([0,17*u*u]))*UP/2
            A,B=f(q1),f(q2); br=(.45+.55*min(1,q/.45))*(1-j/9)**1.5*life**.8*(.6+.4*np.sin(t*30+np.arange(150)*2.1) if q>.9 else 1)*np.ones(150)
            for p,r,b in zip(A,B,br): cv2.line(a,tuple(int(v*16) for v in p),tuple(int(v*16) for v in r),tuple((c*b*1.05).tolist()),2,cv2.LINE_AA,4)
        glow+=c*math.exp(-q*2.6)*min(1,q*12)
    a=np.minimum(a,1.1); a=a+cv2.GaussianBlur(a,(0,0),5)*1.2+cv2.GaussianBlur(a,(0,0),26)*2.2
    return cv2.resize(a,(w0*UP,hh*UP)),glow
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); BU=[(930,240,1),(815,290,2),(735,313,3),(687,327,4),(650,333,5),(318,322,6),(372,345,7),(408,352,8),(512,350,9),(742,350,10)]
def photo(t):
    u=(t-13.9)/8.1; e=u*u*(3-2*u)*.6+u*.4; cxx=720+(560-720)*e; ch=1050-120*e; cyy=355-10*e+30*math.sin(u*1.5); k=ch/H
    fx,gl=fire(t); im=EX*(1+.0)+0; im=1-(1-im)*(1-np.clip(fx,0,1)*SKY[...,None]); lit=np.clip(D*2.2,0,1)[...,None]; im=im*(1+gl[None,None]*.30*lit)+gl[None,None]*.035*lit
    tw=np.zeros(im.shape[:2],np.float32)
    sx=cxx+(gx-W/2)*k; sy=cyy+(gy-H/2)*k; par=(e-.5)*-58; pz=(e-.5)*.05; x,y=sx.copy(),sy.copy()
    for _ in range(6):
        d=cv2.remap(D,x*UP,(y+PAD)*UP,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); x=sx+par*d-(sx-cxx)*pz*d; y=sy-(sy-430)*pz*d*1.2
    o=cv2.remap(im,x*UP,(y+PAD)*UP,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    for bx,by,p in BU:
        q=(x-bx)**2+(y-by)**2; a=.10*(1+.35*math.sin(t*5.1+p*1.9)); o=o+(np.exp(-q/160)*a*1.6+np.exp(-q/2200)*a*.55)[...,None]*np.array([1,.66,.30])
    return np.clip(o,0,1).astype(np.float32)
def grade(im):
    l=np.clip(im,0,1)**2.2; m=l.max(2,keepdims=True); b=l*np.clip((m-.35)/.5,0,1); s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); o=0
    for sg,w in ((2.5,.30),(8,.22),(26,.20),(70,.14)): o=o+cv2.GaussianBlur(s,(0,0),sg)*w
    l=l+cv2.resize(o,(W,H))*np.array([1.05,.92,.78]); v=1-.30*(((gx/W-.5)*1.25)**2+((gy/H-.5)*1.05)**2)[...,None]*1.6; return np.clip(l*v,0,None)
def fin(l,f):
    l=np.where(l<.7,l,.7+.3*(1-np.exp(-(l-.7)/.3))); o=np.clip(l,0,1)**(1/2.2); g=np.random.RandomState(f).normal(0,1,(H//2,W//2)).astype(np.float32); o=o+cv2.resize(g,(W,H))[...,None]*.013; return (np.clip(o,0,1)*255+.5).astype(np.uint8)
def load(p):
    a=cv2.imread(p)[:,:,::-1].astype(np.float32)/255
    if a.shape[1]!=W: a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); a=np.clip(a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.45,0,1)
    return a
def moon(im):
    g=(im[:1100].min(2)>.5).astype(np.uint8); n,l,st,c=cv2.connectedComponentsWithStats(g); i=1+np.argmax([st[k,4] if st[k,2]<120 and abs(st[k,2]-st[k,3])<14 else 0 for k in range(1,n)]); print('moon',c[i].round(),st[i,4]); return c[i]
TX=(13.95,14.65)
def warp(im,dx,dy): return cv2.remap(im,gx+dx,gy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def frame(f):
    t=f/30
    if t<TX[1]+.04:
        A=None
        if f<=218: A=grade(load(f'{S}/roof/r{f:04d}.jpg'))
        if f>=210: B=grade(load(f'{S}/sea/s{min(f,441):04d}.jpg')); m=sm((f-210)/8)
        if f>=210 and A is not None: a_,b_=moon(A),moon(B); A=warp(A.astype(np.float32),float(a_[0]-b_[0]),float(a_[1]-b_[1]))
        if f>=210: A=B if A is None else A*(1-m)+B*m
        if t<=TX[0]: return fin(A,f)
        # a ripple spreads from 2027 and carries the photo in behind its front
        q=(t-TX[0])/(TX[1]-TX[0]); C=grade(photo(t)); X0,Y0=W/2,1330; dx,dy=gx-X0,gy-Y0; r=np.hypot(dx,dy)+1e-3; F=q**1.15*1750; z=(r-F)/170; env=np.exp(-z*z); am=62*env*np.sin((r-F)*.034)*(1-q*.55); ux,uy=dx/r*am,dy/r*am
        A=warp(A.astype(np.float32),ux,uy); C=warp(C.astype(np.float32),ux,uy); m=1/(1+np.exp(np.clip((r-F)/22,-30,30))); hl=(env*np.clip(np.cos((r-F)*.034),0,1)**4*.20*(1-q))[...,None]*np.array([1,.8,.55]); O=A*(1-m[...,None])+C*m[...,None]; return fin(O+hl*np.clip(O.max(2,keepdims=True)*3,0,1),f)
    l=grade(photo(t)); e=sm((t-18.6)/.7)
    if e>0: l=l*(1-.72*e)+cv2.GaussianBlur(l.astype(np.float32),(0,0),14)*.0
    if e>0: b=cv2.GaussianBlur(l.astype(np.float32),(0,0),1+11*e); l=b
    return fin(l,f)
if __name__=='__main__':
    os.makedirs(f'{S}/out',exist_ok=True); a=sys.argv[1]; fr=[int(x) for x in a.split(',')] if '-' not in a else range(*[int(v)+i for i,v in enumerate(a.split('-'))])
    for f in fr: cv2.imwrite(f'{S}/out/f{f:04d}.jpg',frame(f)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,96])
