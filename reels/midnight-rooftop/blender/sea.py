import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
A=args(); s=reset(pct=int(A.get('pct',67)),spp=int(A.get('spp',32)),exposure=float(A.get('ev',0.6)))
rnd=random.Random(5); rs=np.random.RandomState(5); F0=210
T0=[7.55,8.2,8.85,9.5,10.15]; TB=[8.2,8.85,9.5,10.15,10.85]; TY=10.85; TD=11.45; TR=12.15; TF=12.55
def cy(t):
    if t<10.6: return 3.0*(t-7)
    q=t-10.6; return 10.8+3*.45*(1-math.exp(-q/.45))+.16*q
YR=cy(12)+7.0; DY=[cy(a+.32)+5.9 for a in T0]
# ---- sky + moon (same moon the rooftop shot ends on)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
co=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Generated'],sx.inputs[0]); cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(.030,.036,.062,1); e[1].position=.55; e[1].color=(.0022,.0045,.014,1); q=e.new(.12); q.color=(.011,.017,.040,1); nt.links.new(sx.outputs[2],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
# what the chrome sees behind the camera: a lit seafront glow, brighter at the horizon, broken into soft bands (reflections only)
def N(t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def M(op,a,b=None):
    n=N('ShaderNodeMath',operation=op)
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: nt.links.new(x,n.inputs[i])
    return n.outputs[0]
back=M('GREATER_THAN',M('MULTIPLY',sx.outputs[1],-1),.15); lp=N('ShaderNodeLightPath'); el=N('ShaderNodeValToRGB'); q=el.color_ramp.elements; q[0].position=0; q[0].color=(.02,.025,.04,1); q[1].position=1; q[1].color=(.03,.05,.11,1)
for a,c in ((.495,(.03,.03,.04)),(.505,(1.5,.95,.50)),(.55,(.95,.80,.70)),(.66,(.42,.52,.74)),(.80,(.12,.18,.34))): z=q.new(a); z.color=(*c,1)
nt.links.new(M('ADD',M('MULTIPLY',sx.outputs[2],.5),.5),el.inputs[0]); nzz=N('ShaderNodeTexNoise'); nzz.inputs['Scale'].default_value=5; nt.links.new(co.outputs['Generated'],nzz.inputs['Vector']); band=M('ADD',M('MULTIPLY',nzz.outputs[0],1.7),-.25)
gl=M('MULTIPLY',M('MULTIPLY',back,lp.outputs['Is Glossy Ray']),band); mxw=N('ShaderNodeMix',data_type='RGBA',clamp_factor=True); nt.links.new(gl,mxw.inputs[0]); nt.links.new(cr.outputs[0],mxw.inputs[6]); nt.links.new(el.outputs[0],mxw.inputs[7]); nt.links.new(mxw.outputs[2],bg.inputs[0])
v=[];f=[]
for i in range(700):
    a=rnd.uniform(0,6.283); el=rnd.uniform(.10,1.5); d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))*2500; r=.8+1.6*rnd.random()**4; u=d.orthogonal().normalized()*r; t=d.normalized().cross(u); b=len(v); v+=[d+u,d+t,d-u,d-t]; f.append((b,b+1,b+2,b+3))
st=mesh('stars',v,f,mat('star',(0,0,0),1,emit=(.8,.88,1),es=3.5)); st.visible_diffuse=False; st.visible_glossy=False
MD=Vector((-.10,1,.62)).normalized(); MOON=MD*2000
mm=mat('moon',(0,0,0),1,emit=(1,.93,.80),es=1.6); nt=mm.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.022; n.inputs['Detail'].default_value=9; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.40; cr.color_ramp.elements[0].color=(.42,.38,.33,1); cr.color_ramp.elements[1].position=.58; cr.color_ramp.elements[1].color=(1,.94,.82,1); co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bsdf(mm).inputs['Emission Color'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=37.5,location=MOON); mo=bpy.context.object; mo.data.materials.append(mm); mo.data.polygons.foreach_set('use_smooth',[True]*len(mo.data.polygons)); mo.visible_diffuse=False
sun=light('SUN',(0,0,50),.9,(.72,.82,1),.05,(-Vector((-.10,1,.34))).to_track_quat('-Z','Y').to_euler())
# ---- FFT ocean (Phillips spectrum)
NN=512; LL=42.0
kx=np.fft.fftfreq(NN,LL/NN)*2*np.pi; KX,KY=np.meshgrid(kx,kx,indexing='ij'); K=np.hypot(KX,KY); K[0,0]=1e-6; W_=5.2; Lw=W_**2/9.8
def phil(kx_,ky_): c=(kx_*.35+ky_*-.94)/K; return np.exp(-1/(K*Lw)**2)/K**4*(.25+.75*c*c)*np.exp(-(K*.035)**2)
H0=(rs.normal(size=K.shape)+1j*rs.normal(size=K.shape))*np.sqrt(phil(KX,KY)/2); H0[0,0]=0; H0c=np.conj(np.roll(np.flip(H0,(0,1)),1,(0,1))); OM=np.sqrt(9.8*K)
def field(t):
    h=H0*np.exp(1j*OM*t)+H0c*np.exp(-1j*OM*t); return [np.real(np.fft.ifft2(x)) for x in (h,-1j*KX/K*h,-1j*KY/K*h)]
SCL=.085/np.std(field(0)[0])
def samp(F,x,y):
    u=(x/LL*NN)%NN; v=(y/LL*NN)%NN; i=u.astype(int)%NN; j=v.astype(int)%NN; a=u-np.floor(u); b=v-np.floor(v); i1=(i+1)%NN; j1=(j+1)%NN
    return F[i,j]*(1-a)*(1-b)+F[i1,j]*a*(1-b)+F[i,j1]*(1-a)*b+F[i1,j1]*a*b
NR,NC=760,440; dep=np.concatenate([[-6,-4,-2.5,-1.2],.0+.25*np.power(3000/.25,np.linspace(0,1,NR-4)**.92)]); U=np.linspace(-1,1,NC); U=np.sign(U)*np.abs(U)**1.25
ii=np.arange(NR*NC).reshape(NR,NC); quads=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4)
wm=bpy.data.materials.new('wat'); wm.use_nodes=True; nt=wm.node_tree; b=bsdf(wm); b.inputs['Base Color'].default_value=(.004,.013,.019,1); b.inputs['Roughness'].default_value=.05; b.inputs['IOR'].default_value=1.34
at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='foam'; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=8; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.30; rp.color_ramp.elements[1].position=.62
nt.links.new(nz.outputs[0],mu.inputs[0]); nt.links.new(at.outputs['Fac'],mu.inputs[1]); nt.links.new(mu.outputs[0],rp.inputs[0])
mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.004,.013,.019,1); mx.inputs[7].default_value=(.62,.68,.70,1); nt.links.new(rp.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.05; mr.inputs['To Max'].default_value=.7; nt.links.new(rp.outputs[0],mr.inputs['Value']); nt.links.new(mr.outputs[0],b.inputs['Roughness'])
co=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); nt.links.new(co.outputs['Object'],mp.inputs[0]); n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=5.5; n2.inputs['Detail'].default_value=3; nt.links.new(mp.outputs[0],n2.inputs['Vector']); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.02; nt.links.new(n2.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
wme=bpy.data.meshes.new('sea'); wme.from_pydata(np.zeros((NR*NC,3)).tolist(),[],quads.tolist()); wme.polygons.foreach_set('use_smooth',np.ones(len(quads),bool)); wme.materials.append(wm); fa=wme.attributes.new('foam','FLOAT','POINT'); sea=bpy.data.objects.new('sea',wme); s.collection.objects.link(sea)
# splashes: (x,y,t0,strength,halfwidth)
SP=[(0,DY[k],T0[k]+.03,1.,.55) for k in range(5)]+[(0,DY[k],TB[k]+.02,.7,.5) for k in range(5)]+[(x,YR,TY+.05+.05*i,.9,.4) for i,x in enumerate((-1.47,-.49,.49,1.47))]
def height(x,y,t,F,d):
    fall=1/(1+(d/160)**2); z=samp(F[0],x,y)*SCL*fall; fo=np.zeros_like(z)
    for X,Y,t0,a,hw in SP:
        q=t-t0
        if 0<q<3:
            m=(np.abs(y-Y)<14)&(np.abs(x-X)<14); r=np.hypot(np.maximum(np.abs(x[m]-X)-hw,0),y[m]-Y); fr=2.6*q; en=a*math.exp(-q*1.1)
            z[m]+=en*.055*np.exp(-((r-fr)/.42)**2)*np.cos((r-fr)*9)-en*.03*np.exp(-(r/.5)**2)*math.cos(q*9); fo[m]=np.maximum(fo[m],min(1,q*8)*math.exp(-q*.85)*np.clip(1.25-np.abs(r-fr*.45)/(.25+q*.55),0,1.2)*a)
    return z,fo
def sea_at(t,camy):
    F=field(t); d=np.repeat(np.maximum(dep,0.),NC); y=camy+np.repeat(dep,NC); x=np.tile(U,NR)*(d*.95+5.5); z,fo=height(x,y,t,F,d); fall=1/(1+(d/160)**2)
    X=x+samp(F[1],x,y)*SCL*1.05*fall; Y=y+samp(F[2],x,y)*SCL*1.05*fall
    wme.attributes['position'].data.foreach_set('vector',np.stack([X,Y,z],1).astype(np.float32).ravel()); fa_=wme.attributes['foam']; fa_.data.foreach_set('value',fo.astype(np.float32)); wme.update(); mp.inputs['Location'].default_value=(t*.12,t*.3,t*.35); return F
# ---- chrome numbers with a burn-away dissolve
def chrome(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=bsdf(m); I=b.inputs; I['Base Color'].default_value=(.86,.87,.90,1); I['Metallic'].default_value=1; I['Roughness'].default_value=.045; I['Coat Weight'].default_value=.6; I['Coat Roughness'].default_value=.02
    # beads of water on the metal
    vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=26; vo.inputs['Randomness'].default_value=1; co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],vo.inputs['Vector']); rr=nt.nodes.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value=.0; rr.inputs['From Max'].default_value=.26; rr.inputs['To Min'].default_value=1; rr.inputs['To Max'].default_value=0; nt.links.new(vo.outputs['Distance'],rr.inputs['Value']); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.45; bu.inputs['Distance'].default_value=.006; nt.links.new(rr.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],I['Coat Normal'])
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.4; n.inputs['Detail'].default_value=7; nt.links.new(co.outputs['Object'],n.inputs['Vector'])
    th=nt.nodes.new('ShaderNodeValue'); th.name='TH'; th.outputs[0].default_value=0; sb=nt.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; nt.links.new(n.outputs[0],sb.inputs[0]); nt.links.new(th.outputs[0],sb.inputs[1])
    gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0; nt.links.new(sb.outputs[0],gt.inputs[0]); ed=nt.nodes.new('ShaderNodeMapRange'); ed.inputs['From Min'].default_value=0; ed.inputs['From Max'].default_value=.045; ed.inputs['To Min'].default_value=1; ed.inputs['To Max'].default_value=0; nt.links.new(sb.outputs[0],ed.inputs['Value'])
    ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=5; nt.links.new(ed.outputs[0],ml.inputs[0]); I['Emission Color'].default_value=(1,.36,.06,1); nt.links.new(ml.outputs[0],I['Emission Strength']); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ms=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(gt.outputs[0],ms.inputs[0]); nt.links.new(tr.outputs[0],ms.inputs[1]); nt.links.new(b.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL').inputs[0]); return m,th
FONT=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf')
def digit(ch,h,m,depth=.17):
    cu=bpy.data.curves.new('d'+ch,'FONT'); cu.body=ch; cu.font=FONT; cu.align_x='CENTER'; cu.size=1; cu.extrude=depth/h*1.0; cu.offset=.012; cu.bevel_depth=.030; cu.bevel_resolution=6; cu.resolution_u=24; cu.materials.append(m)
    o=bpy.data.objects.new('t',cu); s.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); y0,y1=c[:,1].min(),c[:,1].max(); k=h/(y1-y0); cx=(c[:,0].min()+c[:,0].max())/2; c=np.stack([(c[:,0]-cx)*k,-c[:,2]*k*-1,(c[:,1]-y0)*k],1); me.vertices.foreach_set('co',c.ravel()); me.flip_normals() if False else None
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.update()
    try: me.set_sharp_from_angle(angle=math.radians(35))
    except Exception: pass
    if not me.materials: me.materials.append(m)
    o=bpy.data.objects.new('D'+ch,me); s.collection.objects.link(o); return o
cm,_=chrome('c0'); C26,TH26=chrome('c26'); C27,TH27=chrome('c27')
CD=[digit(c,2.75,cm,.24) for c in '54321']; HY=1.86; XS=(-1.47,-.49,.49,1.47)
Y26=[digit(c,HY,C26,.17) for c in '2026']; Y27=[digit(c,HY,C27,.17) for c in '2027']
def outl(x,c=1.5): x=max(0,min(1,x)); return 1+(c+1)*(x-1)**3+c*(x-1)**2
def dig_pose(k,t):
    a=outl((t-T0[k])/.42); b=sm((t-TB[k]+.10)/.30); return -3.1+3.0*a-3.4*b, .55*(1-outl((t-T0[k])/.6,.8))*(1 if k%2 else -1)
def y26z(i,t): a=outl((t-TY-.05*i)/.45); return -2.4+2.42*a
# ---- string lights running out over the water
bm=mat('bm',(1,.7,.4),.2,emit=(1,.46,.13),es=9); hm=mat('hold',(.02,.018,.016),.4); wire=mat('wire',(.012,.011,.01),.5)
Bs=lathe('bs',[(.0001,-.115)]+[(.052*math.sin(a),-.063-.052*math.cos(a)) for a in [math.radians(x) for x in range(12,165,17)]]+[(.02,.0)],bm,20); Hs=lathe('hs',[(.022,-.005),(.022,.06),(.008,.075)],hm,14); Bs.location=Hs.location=(0,0,-90)
STR=[]
for sx_,z0 in ((-1,3.7),(1,3.7)):
    X=2.15
    for k in range(13):
        y0,y1=-4+k*4.6,-4+(k+1)*4.6; g=lambda q:Vector((sx_*(X+.10*math.sin(k*2+z0)),y0+(y1-y0)*q,z0-.62*4*q*(1-q)*.95+.15*math.sin(k*1.7+sx_)*0)); e=bpy.data.objects.new('S',None); s.collection.objects.link(e); e.location=(0,0,0)
        tube('w',[g(q/24) for q in range(25)],.007,wire,e,2)
        for q in range(5):
            p=g((q+.5)/5); inst(Bs,p,parent=e).visible_shadow=False; inst(Hs,p,parent=e)
            if q%2==0: l=light('POINT',p+Vector((0,0,-.07)),16 if y0<30 else 8,(1,.58,.25),.06); l.visible_camera=False; l.visible_glossy=False; l.parent=e
        STR.append((e,rnd.random()*6))
for x,c,e_,sz in ((-6,(.55,.70,1),120,4),(6,(1,.72,.45),110,4)): 
    a=light('AREA',(x,8,4.5),e_,c,sz); a.name='soft'; a.visible_camera=False
SOFT=[o for o in s.objects if o.name.startswith('soft')]
# ---- moving droplets, sparks, fireworks: one mesh per kind, rebuilt each frame
OV=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); ic=bpy.context.object; iv=np.array([v.co[:] for v in ic.data.vertices]); if_=np.array([p.vertices[:] for p in ic.data.polygons]); bpy.data.objects.remove(ic)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); ic=bpy.context.object; jv=np.array([v.co[:] for v in ic.data.vertices]); jf=np.array([p.vertices[:] for p in ic.data.polygons]); bpy.data.objects.remove(ic)
jv=OV; jf=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
class Cloud:
    def __init__(o,name,n,m,hi=True,col=False):
        o.n=n; o.v=iv if hi else jv; o.f=if_ if hi else jf; F=(o.f[None]+np.arange(n)[:,None,None]*len(o.v)).reshape(-1,3); o.me=bpy.data.meshes.new(name); o.me.from_pydata(np.zeros((n*len(o.v),3)).tolist(),[],F.tolist()); o.me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o.me.materials.append(m); o.ob=bpy.data.objects.new(name,o.me); s.collection.objects.link(o.ob); o.col=o.me.attributes.new('col','FLOAT_COLOR','POINT') if col else None
    def set(o,p,vel,r,st,col=None):
        sp=np.linalg.norm(vel,axis=1,keepdims=True)+1e-9; d=vel/sp; L=r+st*sp[:,0]; a=np.where(np.abs(d[:,2:3])<.9,[[0,0,1.]],[[1.,0,0]]); u=np.cross(d,a); u/=np.linalg.norm(u,axis=1,keepdims=True); w=np.cross(d,u)
        V=p[:,None]+o.v[None,:,0:1]*(r[:,None]*u)[:,None]+o.v[None,:,1:2]*(r[:,None]*w)[:,None]+o.v[None,:,2:3]*(L[:,None]*d)[:,None]; o.me.attributes['position'].data.foreach_set('vector',V.astype(np.float32).ravel())
        if col is not None: o.me.attributes['col'].data.foreach_set('color',np.repeat(np.concatenate([col,np.ones((o.n,1))],1),len(o.v),0).astype(np.float32).ravel())
        o.me.update(); o.ob.hide_render=bool(r.max()<=1e-6)
wd=mat('drop',(.95,.98,1),.0,trans=1,ior=1.33)
def emis(name,k):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; nt.links.new(a.outputs['Color'],e.inputs[0]); e.inputs[1].default_value=k; nt.links.new(e.outputs[0],o.inputs[0])
    try: m.cycles.emission_sampling='NONE'
    except Exception: pass
    return m
# splash crowns + drips
ND=420; DR=[]
for X,Y,t0,a,hw in SP:
    n=ND; sd=np.where(rs.rand(n)<.5,-1,1); px=X+rs.uniform(-hw,hw,n); py=Y+sd*rs.uniform(.15,.35,n); vz=rs.gamma(2.2,1.0,n)*.95*a+.5; DR.append((np.stack([px,py,np.zeros(n)],1),np.stack([(px-X)*rs.uniform(.6,2.6,n),sd*rs.uniform(.15,1.5,n),vz],1),t0+rs.uniform(0,.22,n),rs.gamma(2,.0062,n).clip(.003,.040)))
DP,DV,DT,DRr=[np.concatenate(x) for x in zip(*DR)]
def surf(o,n,rs):
    me=o.data; me.calc_loop_triangles(); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); tr=np.array([t.vertices[:] for t in me.loop_triangles]); a,b,c=V[tr[:,0]],V[tr[:,1]],V[tr[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1); i=rs.choice(len(tr),n,p=ar/ar.sum()); u,v=rs.rand(n),rs.rand(n); q=u+v>1; u[q]=1-u[q]; v[q]=1-v[q]; return a[i]+(b[i]-a[i])*u[:,None]+(c[i]-a[i])*v[:,None]
NP_=130; DIP=[surf(o,NP_,rs) for o in CD]+[surf(o,NP_,rs) for o in Y26]; DIPT=rs.uniform(.16,1.0,(9,NP_)); DIPR=rs.uniform(.006,.019,(9,NP_))
drops=Cloud('drops',len(DP)+9*NP_,wd,True)
NS=3000; P6=np.concatenate([surf(o,NS,rs)+[x,YR,0] for o,x in zip(Y26,XS)]); P7=np.concatenate([surf(o,NS,rs)+[x,YR,0] for o,x in zip(Y27,XS)]); P6[:,2]+=.02; P7[:,2]+=.02
NQ=len(P6); ph=rs.rand(NQ)*6.283; dl=(P6[:,0]+2.2)/4.4*.30+rs.rand(NQ)*.22; dr2=(P6[:,0]+2.2)/4.4*.22+rs.rand(NQ)*.25; rad=rs.uniform(.25,1.15,NQ); hgt=rs.normal(0,.45,NQ); siz=rs.gamma(2.4,.00135,NQ).clip(.0018,.014)
sparks=Cloud('sparks',NQ,emis('spk',2.6),False,True)
def spark(t):
    a=np.clip((t-TD-dl)/.95,0,1); a=a*a*(3-2*a); b=np.clip((t-TR-dr2+.05)/.80,0,1); b=b*b*b*(b*(6*b-15)+10)
    an=ph+(t-TD)*(3.2+1.4/rad); R=1.0+rad*1.25; ring=np.stack([R*np.cos(an)*1.35,YR+R*np.sin(an)*.8,1.25+hgt+.55*np.sin(an*1.0+rad*3)],1)
    p=P6*(1-a[:,None])+ring*a[:,None]; return p*(1-b[:,None])+P7*b[:,None]
# fireworks
FW=[(-13,92,47,TF-.12,(1,.50,.12),19),(17,104,58,TF+.16,(1,.64,.30),21),(2,112,74,TF+.42,(1,.42,.10),26),(-22,108,68,TF+.72,(1,.16,.20),20),(20,98,40,TF+.95,(1,.55,.14),18),(-4,100,56,TF+1.2,(.45,.62,1),23),(13,106,72,TF+1.45,(1,.48,.12),22),(-18,96,42,TF+1.62,(1,.60,.25),18)]
NF=230; TRL=12; fd=rs.normal(size=(len(FW),NF,3)); fd/=np.linalg.norm(fd,axis=2,keepdims=True); fsz=rs.uniform(.86,1.08,(len(FW),NF)); fw=Cloud('fw',len(FW)*NF*TRL,emis('fwm',4.2),False,True); FL=[light('POINT',(x,y,z),0,c,3) for x,y,z,_,c,_ in FW]
def fwpos(k,q):
    x,y,z,t0,c,R=FW[k]; q=max(q,0); e=1-math.exp(-q*2.1); return np.array([x,y,z])+fd[k]*fsz[k][:,None]*R*e+np.array([0,0,-1.9*q*q])
cam=camera(27); cam.data.dof.use_dof=True
def pose(t):
    y=cy(t); a=sm((t-7.0)/.85); pos=Vector((.16*math.sin(t*.9),y,lerp(3.4,1.05,a))); 
    e=sm((t-10.6)/.9); pos.z=lerp(pos.z,.95,e); fwd=pos+Vector((-.6*(1-a),6,lerp(.35*6,.42,a))); b=sm((t-TF+.1)/1.2); fwd.z+=1.35*b+.45*e
    return pos,fwd
def pre(t):
    pos,g=pose(t); return pos,g
for f in range(F0-1,F0+232):
    t=f/30; p,g=pose(t); look(cam,p,g,.022*math.sin(t*1.1)); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f)
    k=max([i for i in range(5) if t>=T0[i]-.02] or [0]); d=(DY[k] if t<TY else YR)-p.y; cam.data.dof.focus_distance=max(1,d-.2) if t>7.5 else 40; cam.data.dof.aperture_fstop=lerp(2.2,4.5,sm((t-10.6)/.6)); cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
    for i,o in enumerate(CD):
        z,ro=dig_pose(i,t); o.location=(0,DY[i],z); o.rotation_euler=(0,0,ro); o.hide_render=not(T0[i]-.03<=t<=TB[i]+.3); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f); o.keyframe_insert('hide_render',frame=f)
    for i,o in enumerate(Y26): o.location=(XS[i],YR,y26z(i,t)); o.hide_render=not(TY-.05<=t<=TD+1.1); o.keyframe_insert('location',frame=f); o.keyframe_insert('hide_render',frame=f)
    for e,phs in STR: 
        if f%5==0: e.rotation_euler=(0,.012*math.sin(t*1.3+phs),0); e.keyframe_insert('rotation_euler',frame=f)
for i,o in enumerate(Y27): o.location=(XS[i],YR,.02)
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45
for o in (sea,drops.ob,sparks.ob,fw.ob):
    try: o.cycles.use_motion_blur=False
    except Exception: pass
OUT=A['out']; fr=[int(x) for x in A['f'].split(',')] if '-' not in A['f'] else list(range(int(A['f'].split('-')[0]),int(A['f'].split('-')[1])+1))
for f in fr:
    fn=f'{OUT}/s{f:04d}.jpg'
    if os.path.exists(fn): continue
    tt=time.time(); t=f/30; s.frame_set(f); y=cam.location.y; sea_at(t,y)
    for o in SOFT: o.location.y=y+4; o.rotation_euler=(Vector((0,y+6.5,1.3))-o.location).to_track_quat('-Z','Y').to_euler()
    q=t-DT; ok=(q>0); P=DP+DV*q[:,None]+np.array([0,0,-4.9])*(q**2)[:,None]; ok&=P[:,2]>-.15; r=np.where(ok,DRr,0); P=np.where(ok[:,None],P,[0,0,-80]); Ve=DV+np.array([0,0,-9.8])*q[:,None]
    PP=[P];VV=[Ve];RR=[r]
    for i in range(9):
        born=(T0[i]+DIPT[i]*.55) if i<5 else TY+.05*(i-5)+DIPT[i]*.7; q=t-born; zz=np.array([dig_pose(i,b)[0] if i<5 else y26z(i-5,b) for b in (born if hasattr(born,'__len__') else [born])]); off=np.array([0,DY[i],0]) if i<5 else np.array([XS[i-5],YR,0]); p0=DIP[i]+off+np.stack([zz*0,zz*0-.0,zz],1); p=p0+np.array([0,0,-4.9])*(q**2)[:,None]; ok=(q>0)&(p[:,2]>-.1)&(p0[:,2]>.1); PP.append(np.where(ok[:,None],p,[0,0,-80])); VV.append(np.stack([q*0,q*0,-9.8*q-.01],1)); RR.append(np.where(ok,DIPR[i],0))
    drops.set(np.concatenate(PP),np.concatenate(VV),np.concatenate(RR),.011)
    p=spark(t); ve=(spark(t+.008)-spark(t-.008))/.016; on=np.clip((t-TD-dl*.9+.06)/.10,0,1)*np.clip(1-(t-TR-dr2-.72)/.5,0,1); tw=.65+.35*np.sin(t*23+ph*7); hot=np.clip(np.linalg.norm(ve,axis=1)/6,0,1)[:,None]; sparks.set(p,ve,siz*on,.0032,(np.array([1,.30,.045])*(1-hot)+np.array([1,.46,.13])*hot)*(tw*on)[:,None])
    TH26.outputs[0].default_value=lerp(0,1,max(0,min(1,(t-TD)/.75))) if t>TD else -.2
    u=max(0,min(1,(t-TR-.42)/.75)); TH27.outputs[0].default_value=lerp(1,-.2,u)
    for o in Y27: o.hide_render=u<=0
    PP=[];VV=[];RR=[];CC=[]
    for k,(x,yy,z,t0,c,R) in enumerate(FW):
        qq=t-t0; life=max(0,1-qq/1.75) if qq>0 else 0; FL[k].data.energy=26000*math.exp(-qq*3.5) if qq>0 else 0
        for j in range(TRL):
            q0=qq-j*.045; a=fwpos(k,q0); b=fwpos(k,q0-.045); PP.append((a+b)/2); VV.append(a-b); fl=(.55+.45*np.sin(t*31+np.arange(NF)*2.3+k)) if qq>.8 else 1; h=(1-j/TRL)**1.6*life**.7; RR.append(np.full(NF,(.105*(1-.6*j/TRL)) if q0>0 and life>0 else 0)); w_=.6*math.exp(-qq*9); CC.append((np.array(c)*(1-w_)+np.array([1,.95,.85])*w_)[None]*(h*fl*np.ones(NF))[:,None])
    fw.set(np.concatenate(PP),np.concatenate(VV),np.concatenate(RR),.5,np.concatenate(CC))
    s.render.filepath=fn; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-tt,1),flush=True)
