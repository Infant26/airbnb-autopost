# neon sound wave at eye level -> goes quiet -> flat line is the horizon -> sunrise over Rock Beach. one unbroken shot, f 0-395
import sys; D_=__file__.rsplit('/',1)[0]; sys.path.insert(0,D_)
from common import *
A=args(); s=reset(pct=int(A.get('pct',75)),spp=int(A.get('spp',36)),exposure=float(A.get('ev',0.3)))
rnd=random.Random(5); rs=np.random.RandomState(5); BD=np.load(D_+'/bands.npy'); BEAT=np.load(D_+'/beat.npy'); BD[:12]=np.maximum(BD[:12],BD[13]*.9)
def dawn(t): return sm((t-6.7)/3.0)
def amp(t): 
    if t<3.75: return 1.
    q=(t-3.75)/3.3; return max(0,1-sm(q))**1.35
# ---- sky: near-black room that turns into a sunrise
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); L=nt.links.new
def N(t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def M(op,a,b=None,c=None):
    n=N('ShaderNodeMath',operation=op)
    for i,x in enumerate((a,b,c)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L(x,n.inputs[i])
    return n.outputs[0]
def V(name): n=N('ShaderNodeValue'); n.name=name; return n
def ramp(x,st):
    n=N('ShaderNodeValToRGB'); e=n.color_ramp.elements; e[0].position,e[0].color=st[0][0],(*st[0][1],1); e[1].position,e[1].color=st[-1][0],(*st[-1][1],1)
    for p,c in st[1:-1]: q=e.new(p); q.color=(*c,1)
    L(x,n.inputs[0]); return n.outputs[0]
def mixc(f,a,b,mode='MIX'):
    n=N('ShaderNodeMix',data_type='RGBA',blend_type=mode,clamp_factor=True)
    if isinstance(f,(int,float)): n.inputs[0].default_value=f
    else: L(f,n.inputs[0])
    for i,x in ((6,a),(7,b)):
        if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
        else: L(x,n.inputs[i])
    return n.outputs[2]
co=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); L(co.outputs['Generated'],sx.inputs[0]); Z=sx.outputs[2]; DW=V('DW'); SV=N('ShaderNodeCombineXYZ'); SV.name='SV'
dp=N('ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(co.outputs['Generated'],dp.inputs[0]); L(SV.outputs[0],dp.inputs[1]); ang=M('SUBTRACT',1,dp.outputs['Value'])
zp=M('MAXIMUM',Z,0.)
sky=ramp(zp,[(0,(.80,.24,.075)),(.035,(.84,.30,.11)),(.10,(.62,.29,.19)),(.22,(.27,.22,.30)),(.42,(.085,.135,.27)),(1,(.022,.05,.14))])
halo=M('POWER',2.718,M('MULTIPLY',ang,-26.)); hal2=M('POWER',2.718,M('MULTIPLY',ang,-420.))
sky=mixc(1.,sky,mixc(halo,(0.,0.,0.),(.85,.30,.06)),'ADD'); sky=mixc(1.,sky,mixc(hal2,(0.,0.,0.),(1.7,.78,.22)),'ADD')
# thin high cloud streaks, lit from below
pz=M('ADD',zp,.10); cx=M('DIVIDE',sx.outputs[0],pz); cyy=M('DIVIDE',sx.outputs[1],pz); cv=N('ShaderNodeCombineXYZ'); L(M('MULTIPLY',cx,.55),cv.inputs[0]); L(M('MULTIPLY',cyy,1.5),cv.inputs[1]); CT=V('CT'); L(CT.outputs[0],cv.inputs[2])
n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.15; n1.inputs['Detail'].default_value=11; n1.inputs['Roughness'].default_value=.60; n1.inputs['Distortion'].default_value=.5; L(cv.outputs[0],n1.inputs['Vector'])
cl=N('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); cl.inputs['From Min'].default_value=.50; cl.inputs['From Max'].default_value=.74; L(n1.outputs[0],cl.inputs['Value']); fade=N('ShaderNodeMapRange'); fade.inputs['From Min'].default_value=.03; fade.inputs['From Max'].default_value=.16; L(zp,fade.inputs['Value'])
ccol=ramp(zp,[(0,(1.,.36,.12)),(.18,(1.05,.40,.20)),(.40,(.80,.34,.27)),(1,(.36,.27,.36))]); sky=mixc(M('MULTIPLY',M('MULTIPLY',cl.outputs[0],fade.outputs[0]),.78),sky,ccol)
night=ramp(zp,[(0,(.0016,.0018,.004)),(.25,(.0028,.0016,.006)),(1,(.0008,.0008,.002))])
L(mixc(DW.outputs[0],night,sky),bg.inputs[0]); bg.inputs[1].default_value=1
SAZ=math.radians(2.2)
def sundir(t): e=math.radians(lerp(-1.7,3.3,max(0,min(1,(t-7.5)/5.6))**.85)); return Vector((math.sin(SAZ)*math.cos(e),math.cos(SAZ)*math.cos(e),math.sin(e)))
sunm=mat('sun',(0,0,0),1,emit=(1,.50,.15),es=8); bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=2600*math.tan(math.radians(1.0))); SD=bpy.context.object; SD.data.materials.append(sunm); SD.visible_diffuse=False; SD.visible_shadow=False
SL=light('SUN',(0,0,50),0,(1,.60,.32),.035); SL.visible_glossy=False
exec(open(D_+'/ocean.py').read())
nt=wm.node_tree
def nn(t,**k):
    n=nt.nodes.new(t)
    for a,b_ in k.items(): n.inputs[a].default_value=b_
    return n
dn=nn('ShaderNodeTexNoise',Scale=2.6,Detail=5); nt.links.new(mp.outputs[0],dn.inputs['Vector']); mxv=nt.nodes.new('ShaderNodeVectorMath'); mxv.operation='MULTIPLY_ADD'; mxv.inputs[1].default_value=(.95,.95,.95); nt.links.new(dn.outputs[1],mxv.inputs[0]); nt.links.new(co.outputs['Object'],mxv.inputs[2])
def lace(sc,w0):
    v=nn('ShaderNodeTexVoronoi',Scale=sc); v.feature='DISTANCE_TO_EDGE'; nt.links.new(mxv.outputs[0],v.inputs['Vector']); m=nt.nodes.new('ShaderNodeMapRange'); m.inputs['From Max'].default_value=w0; m.inputs['To Min'].default_value=1; m.inputs['To Max'].default_value=0; nt.links.new(v.outputs[0],m.inputs['Value']); return m.outputs[0]
def mm_(op,a,b_):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=op=='ADD'
    for i,x in enumerate((a,b_)):
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: nt.links.new(x,n.inputs[i])
    return n.outputs[0]
fn_=nn('ShaderNodeTexNoise',Scale=22,Detail=9,Roughness=.7); nt.links.new(co.outputs['Object'],fn_.inputs['Vector'])
pat=mm_('ADD',mm_('MULTIPLY',lace(3.4,.17),.52),mm_('ADD',mm_('MULTIPLY',lace(10,.22),.34),mm_('MULTIPLY',fn_.outputs[0],.30)))
fr_=nt.nodes.new('ShaderNodeMapRange'); fr_.interpolation_type='SMOOTHSTEP'; fr_.inputs['From Min'].default_value=.94; fr_.inputs['From Max'].default_value=1.38; nt.links.new(mm_('ADD',at.outputs['Fac'],0),fr_.inputs['Value'])
su_=nt.nodes.new('ShaderNodeMath'); su_.operation='ADD'; nt.links.new(at.outputs['Fac'],su_.inputs[0]); nt.links.new(pat,su_.inputs[1]); nt.links.new(su_.outputs[0],fr_.inputs['Value']); FO=mm_('MULTIPLY',fr_.outputs[0],mm_('GREATER_THAN',at.outputs['Fac'],.02))
nt.links.new(FO,mx.inputs[0]); nt.links.new(FO,mr.inputs['Value']); mx.inputs[7].default_value=(.55,.56,.58,1)
# ---- wet granite boulders of Rock Beach
rk=mat('rock',(.030,.027,.025),.5); nt=rk.node_tree; b=bsdf(rk); I=b.inputs; tc=nt.nodes.new('ShaderNodeTexCoord'); 
def tn(sc,de,ro=.6): n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=de; n.inputs['Roughness'].default_value=ro; nt.links.new(tc.outputs['Object'],n.inputs['Vector']); return n
g=tn(3.2,12); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.006,.006,.007,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(.050,.046,.045,1); nt.links.new(g.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],I['Base Color'])
ge=nt.nodes.new('ShaderNodeNewGeometry'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs['Position'],sp.inputs[0]); wt=nt.nodes.new('ShaderNodeMapRange'); wt.inputs['From Min'].default_value=.25; wt.inputs['From Max'].default_value=1.0; wt.inputs['To Min'].default_value=.10; wt.inputs['To Max'].default_value=.46; nt.links.new(sp.outputs[2],wt.inputs['Value']); nt.links.new(wt.outputs[0],I['Roughness'])
f1=tn(9,14,.7); f2=tn(60,4); ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.12; nt.links.new(f2.outputs[0],ad.inputs[0]); nt.links.new(f1.outputs[0],ad.inputs[2]); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.11; nt.links.new(ad.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],I['Normal'])
from mathutils import noise as mn
def rock(x,y,z,r,sd):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1); o=bpy.context.object; off=Vector((sd*7.3,sd*3.1,sd*1.7)); sq=Vector((rnd.uniform(.85,1.35),rnd.uniform(.8,1.2),rnd.uniform(.55,.85)))
    # chop with random planes so they read as quarried blocks, then roughen
    PL=[(Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).normalized(),rnd.uniform(.60,.80)) for _ in range(13)]
    for v in o.data.vertices:
        p=v.co.copy()
        for n_,d_ in PL:
            e=p.dot(n_)-d_
            if e>0: p-=n_*e*.985
        p+=v.co*(mn.fractal(p*1.6+off,.9,2.1,6)*.050+mn.noise(p*.9+off)*.07-abs(mn.noise(p*2.7+off))*.07+mn.fractal(p*7+off,.8,2.2,4)*.012); v.co=Vector((p.x*sq.x,p.y*sq.y,p.z*sq.z))*r
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.location=(x,y,z); o.rotation_euler=(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),rnd.random()*6.3); o.data.materials.append(rk); return (x,y,r*1.05)
RK=[]
for x,y,z,r in ((-2.35,-5.6,.28,1.15),(2.5,-5.9,.25,1.10),(-1.05,-6.9,.10,.62),(.95,-7.2,.04,.52),(-3.4,-3.9,.12,1.05),(3.6,-4.0,.10,1.0),(-1.9,-4.0,-.06,.62),(2.2,-4.0,-.10,.60),(-.1,-7.35,-.10,.46),(1.65,-6.8,.15,.6),(-1.75,-7.4,.18,.62),(-4.6,-2.2,-.05,.9),(4.9,-2.4,-.05,.95),(-2.9,-2.3,-.22,.6),(3.2,-1.9,-.25,.6),(1.25,-5.2,-.2,.45),(-.95,-5.3,-.24,.42),(-3.3,-6.9,.5,1.1),(3.3,-7.3,.45,1.1)): RK.append(rock(x,y,z,r,len(RK)+1))
def height(x,y,t,F,d):
    fall=1/(1+(d/220)**2); q=.42+.58*sm((t-6.5)/3); z=samp(F[0],x,y)*SCL*fall*q; fo=np.zeros_like(z); k=sm((t-7)/2.5)
    # bass shivers on the still water while the noise is on
    a=amp(t); be=BEAT[min(len(BEAT)-1,int(t*30))] if a>0 else 0; m=d<16; z[m]+=.016*a*(.3+be)*np.sin((y[m]-4)*7-t*22)*np.exp(-((y[m]-4)/5)**2)
    # long low swell walking in to the rocks
    m=(y>-12)&(y<60); X,Y=x[m],y[m]; wob=1.5*np.sin(X*.23+1.1)+.6*np.sin(X*.71+.4); ph=(Y+wob)*.92+t*1.55; near=np.exp(-np.maximum(Y+3,0)/16); sw=np.sin(ph); cr=(np.maximum(sw,0)**3); z[m]+=k*near*(.16*cr-.05)
    lace=.5+.5*np.sin(X*3.1+np.sin(Y*2.3)*1.7); fo[m]=np.maximum(fo[m],k*np.clip((sw-.72)/.28,0,1)*np.exp(-np.abs(Y+2.2)/2.8)*(.55+.5*lace)); trail=np.clip(np.sin(ph+.9),0,1)**2*np.exp(-np.abs(Y+4)/2.6); fo[m]=np.maximum(fo[m],k*trail*.34)
    for X0,Y0,R in RK:
        m=(np.abs(y-Y0)<R+2)&(np.abs(x-X0)<R+2); r=np.hypot(x[m]-X0,y[m]-Y0)-R; su=.5+.5*math.sin((Y0)*.92+t*1.55-.5); fo[m]=np.maximum(fo[m],k*np.exp(-(np.maximum(r,0)/(.10+.30*su))**2)*(.45+.6*su)); z[m]+=k*.05*su*np.exp(-(r/.4)**2)
    return z,fo
def sea_at(t,camy):
    F=field(t); d=np.repeat(np.maximum(dep,0.),NC); y=camy+np.repeat(dep,NC); x=np.tile(U,NR)*(d*1.6+9); z,fo=height(x,y,t,F,d); fall=1/(1+(d/220)**2)*(.42+.58*sm((t-6.5)/3))
    X=x+samp(F[1],x,y)*SCL*1.05*fall; Y=y+samp(F[2],x,y)*SCL*1.05*fall
    wme.attributes['position'].data.foreach_set('vector',np.stack([X,Y,z],1).astype(np.float32).ravel()); wme.attributes['foam'].data.foreach_set('value',fo.astype(np.float32)); wme.update(); mp.inputs['Location'].default_value=(t*.12,t*.3,t*.35)
exec(open(D_+'/cloud.py').read())
# ---- neon tubes: glowing core inside a clear glass capsule. three rows, all centred on the camera's eye height
ROW=[(4.0,.150,1.0),(5.5,.19,.85),(7.4,.24,.8)]; BX=[];BY=[];BR=[];BS=[]
for k,(yy,dx,sc) in enumerate(ROW):
    n=int(26/dx); xs=(np.arange(n)-n/2)*dx; BX.append(xs); BY.append(np.full(n,yy)); BR.append(np.full(n,k)); BS.append(np.full(n,sc))
BX,BY,BR,BS=[np.concatenate(q) for q in (BX,BY,BR,BS)]; NB=len(BX); JR=rs.uniform(.45,1.15,NB); JP=rs.rand(NB)*6.28
class Tubes:
    def __init__(o,name,m,n=14,rings=4):
        o.name=name; c=[(0,1.)]+[(math.sin(a),math.cos(a)) for a in np.linspace(.35,math.pi/2,rings)]; pr=[(r,1,z) for r,z in c]+[(r,-1,-z) for r,z in reversed(c)]; o.pr=pr; a=np.arange(n)*2*np.pi/n
        o.cx=np.array([[r*np.cos(q) for q in a] for r,_,_ in pr]).ravel(); o.cy=np.array([[r*np.sin(q) for q in a] for r,_,_ in pr]).ravel(); o.sg=np.repeat([p[1] for p in pr],n); o.cz=np.repeat([p[2] for p in pr],n); f=[]
        for j in range(len(pr)-1):
            for i in range(n): k=(i+1)%n; f.append(((j+1)*n+i,(j+1)*n+k,j*n+k,j*n+i))
        nv=len(o.cx); F=(np.array(f)[None]+np.arange(NB)[:,None,None]*nv).reshape(-1,4); o.nv=nv; o.me=bpy.data.meshes.new(name); o.me.from_pydata(np.zeros((NB*nv,3)).tolist(),[],F.tolist()); o.me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o.me.materials.append(m); o.ob=bpy.data.objects.new(name,o.me); s.collection.objects.link(o.ob); o.me.attributes.new('col','FLOAT_COLOR','POINT')
    def set(o,x,y,z0,h,r,col):
        X=x[:,None]+o.cx*r[:,None]; Y=y[:,None]+o.cy*r[:,None]; Zz=np.reshape(z0,(-1,1))+o.sg*h[:,None]+o.cz*r[:,None]; o.me.attributes['position'].data.foreach_set('vector',np.stack([X,Y,Zz],-1).astype(np.float32).ravel())
        o.me.attributes['col'].data.foreach_set('color',np.repeat(np.concatenate([col,np.ones((NB,1))],1),o.nv,0).astype(np.float32).ravel()); o.me.update()
nm=emis('neon',1.0); HOT=1; q=nm.node_tree; em_=next(n for n in q.nodes if n.type=='EMISSION'); at_=next(n for n in q.nodes if n.type=='ATTRIBUTE'); lw=q.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mr_=q.nodes.new('ShaderNodeMapRange'); mr_.interpolation_type='SMOOTHSTEP'; mr_.inputs['From Min'].default_value=.0; mr_.inputs['From Max'].default_value=.42; mr_.inputs['To Min'].default_value=1.5; mr_.inputs['To Max'].default_value=.8; q.links.new(lw.outputs['Facing'],mr_.inputs['Value']); q.links.new(mr_.outputs[0],em_.inputs[1]); hw=q.nodes.new('ShaderNodeMapRange'); hw.interpolation_type='SMOOTHSTEP'; hw.inputs['From Max'].default_value=.20; hw.inputs['To Min'].default_value=.42; hw.inputs['To Max'].default_value=0; q.links.new(lw.outputs['Facing'],hw.inputs['Value']); mw=q.nodes.new('ShaderNodeMix'); mw.data_type='RGBA'; q.links.new(hw.outputs[0],mw.inputs[0]); q.links.new(at_.outputs['Color'],mw.inputs[6]); sc_=q.nodes.new('ShaderNodeVectorMath'); sc_.operation='LENGTH'; q.links.new(at_.outputs['Color'],sc_.inputs[0]); q.links.new(sc_.outputs['Value'],mw.inputs[7]); q.links.new(mw.outputs[2],em_.inputs[0])
core=Tubes('core',nm); gm=mat('gl',(1,1,1),.0,trans=1,ior=1.12); capm=mat('cap',(.55,.55,.58),.22,1); caps=[Tubes('cap',capm,14) for _ in (0,1)]; shell=Tubes('shell',gm,18); shell.ob.visible_shadow=False; shell.ob.visible_diffuse=False
wireM=bpy.data.materials.new('wl'); wireM.use_nodes=True; q=wireM.node_tree; q.nodes.clear(); wo=q.nodes.new('ShaderNodeOutputMaterial'); WE=q.nodes.new('ShaderNodeEmission'); wa=q.nodes.new('ShaderNodeAddShader'); wt_=q.nodes.new('ShaderNodeBsdfTransparent'); q.links.new(WE.outputs[0],wa.inputs[0]); q.links.new(wt_.outputs[0],wa.inputs[1]); q.links.new(wa.outputs[0],wo.inputs[0])
WI=tube('line',[(-1,0,0),(1,0,0)],1,wireM,res=6); WI.data.use_fill_caps=False
def hsv(h,sat,v): import colorsys; return np.array(colorsys.hsv_to_rgb(h%1,sat,v))
PAL=np.array([(1.,.02,.26),(1.,.13,.01),(1.,.02,.26),(.62,.02,1.),(.03,.22,1.),(.0,.80,.95),(.03,.22,1.),(.62,.02,1.),(1.,.02,.26)])
def neon(u): u=(u%1)*8; i=np.floor(u).astype(int); f=(u-i)[:,None]; return PAL[i]*(1-f)+PAL[np.minimum(i+1,8)]*f
def bars(t,eye):
    f=min(len(BD)-1,int(t*30)); a=amp(t); B=BD[f]; nb=len(B); idx=(np.abs(BX*5.2+BR*13+3*np.sin(BX*.8))%(2*nb-2)); idx=np.where(idx>nb-1,2*nb-2-idx,idx).astype(int); wob=.75+.35*np.sin(t*17+JP)
    h=(.05+2.25*B[idx]*JR*wob)*BS*a; go=sm((t-6.4)/.8); r=.040*(.45+.55*a)*(1-go)+1e-5
    vivid=min(1,a*1.25)**.8; c=neon(BX*.055+BR*.31+t*.11); soft=np.array([.10,.36,.95]); c=c*vivid+soft*(1-vivid); lv=(.55+.6*np.clip(h/1.6,0,1))*(BR*-.22+1); c=c*(lv*(.35+.65*vivid)*(1-go))[:,None]
    core.set(BX,BY,eye,h,np.full(NB,r*.40),c); [cp_.set(BX,BY,eye+sg_*h,np.full(NB,.030*a),np.full(NB,r*1.12*min(1,a*4)),c*0) for cp_,sg_ in zip(caps,(1,-1))]; shell.set(BX,BY,eye,h,np.full(NB,r),c*0); caps[0].ob.hide_render=caps[1].ob.hide_render=a<.04; core.ob.hide_render=shell.ob.hide_render=go>=1; return h
# sparks thrown off the peaks on every beat
bt=[i for i in range(2,112) if BEAT[i]>.55 and BEAT[i]>=BEAT[max(0,i-3):i+4].max()]; print('beats',bt)
NPB=170; SPp=[];SPv=[];SPt=[];SPc=[]
for b_ in bt:
    i=rs.randint(0,NB,NPB); h=.05+1.9*JR[i]*BS[i]*.8; sg=np.where(rs.rand(NPB)<.86,1,-1); SPp.append(np.stack([BX[i],BY[i],sg*h],1)); SPv.append(np.stack([rs.normal(0,.9,NPB),rs.normal(0,.7,NPB),sg*rs.gamma(3,.85,NPB)+.6],1)); SPt.append(np.full(NPB,b_/30)+rs.uniform(0,.08,NPB)); SPc.append(neon(BX[i]*.055+BR[i]*.31+b_/30*.11)*.6+np.array([1,.55,.25])*.4)
SPp,SPv,SPt,SPc=[np.concatenate(q) for q in (SPp,SPv,SPt,SPc)]; SPr=rs.gamma(2.4,.0032,len(SPt)).clip(.003,.02); sparks=Cloud('spk',len(SPt),emis('spkm',2.6),False,True)
cam=camera(27); cam.data.dof.use_dof=True
def eye(t): return lerp(1.25,1.72,sm((t-7.3)/3.6))
def pose(t):
    # run low along the tubes, swing square-on as it goes quiet, then ease back over the rocks and tilt down
    u=sm((t-3.5)/3.2); p0=Vector((-5.0+1.55*t,1.55+.16*math.sin(t*1.7),0)); p=p0.lerp(Vector((0,0.2,0)),u); yaw=lerp(-.72+.10*math.sin(t*1.3),-SAZ*.5,u); b=sm((t-6.9)/5.4); p.y=lerp(p.y,-10.2,b); p.x+=.12*math.sin(t*.5)*b
    pit=-math.radians(6.4)*sm((t-7.6)/3.6); be=BEAT[min(len(BEAT)-1,int(t*30))]*amp(t); p.z=eye(t); 
    ro=.035*math.sin(t*2.1)*(1-u)+.012*be*math.sin(t*40); d=Vector((-math.sin(yaw)*math.cos(pit),math.cos(yaw)*math.cos(pit),math.sin(pit))); p=p+d*(.10*be); return p,p+d,ro,yaw,pit
def main():
    for f in range(-1,402):
        t=max(0,f)/30; p,g,ro,yaw,pit=pose(t); look(cam,p,g,ro); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f)
        fd=lerp(2.9,4.0,sm((t-3.5)/2)); fd=lerp(fd,60,sm((t-6.8)/1.6)); fd=lerp(fd,9.,sm((t-9.5)/2)); cam.data.dof.focus_distance=fd; cam.data.dof.aperture_fstop=lerp(1.6,5.6,sm((t-6)/2)); cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=.4
    for o in (sea,caps[0].ob,caps[1].ob,core.ob,shell.ob,sparks.ob,SD,WI):
        try: o.cycles.use_motion_blur=False
        except Exception: pass
    OUT=A['out']; fr=[int(x) for x in A['f'].split(',')] if '-' not in A['f'] else list(range(int(A['f'].split('-')[0]),int(A['f'].split('-')[1])+1))
    for f in fr:
        fn=f'{OUT}/w{f:04d}.jpg'
        if os.path.exists(fn): continue
        tt=time.time(); t=f/30; s.frame_set(f); cp=cam.location.copy(); e=cp.z; sea_at(t,cp.y); bars(t,e); dw=dawn(t)
        w.node_tree.nodes['DW'].outputs[0].default_value=dw; w.node_tree.nodes['CT'].outputs[0].default_value=t*.012; sd=sundir(t)
        for i in range(3): w.node_tree.nodes['SV'].inputs[i].default_value=sd[i]
        SD.location=cp+sd*2600; SD.hide_render=sd.z<-.022; SL.data.energy=2.6*sm((t-8.0)/2.4); SL.rotation_euler=(-Vector((sd.x,sd.y,max(sd.z,.012)+.03))).to_track_quat('-Z','Y').to_euler()
        # the quiet line: slides out to the real horizon while it warms from blue to gold
        on=sm((t-4.4)/2.2); far=4*math.exp(5.6*sm((t-6.75)/1.9)); th=lerp(.0050,.0016,sm((t-6.7)/1.7)); g_=sm((t-7.0)/1.3); c=vl((.10,.42,1.),(1.,.46,.14),g_); k=on*(1-sm((t-8.5)/1.3)); WI.scale=(far*4,far*th*.5,far*th*.5); WI.location=(0,far if far>4.01 else 4,e); WE.inputs[0].default_value=(*c,1); WE.inputs[1].default_value=lerp(3.2,5,g_)*k; WI.hide_render=k<.01
        q=t-SPt; ok=(q>0)&(q<1.5); P=SPp+SPv*q[:,None]+np.array([0,0,-1.9])*(q**2)[:,None]+np.array([0,0,e]); ok&=P[:,2]>0; li=np.clip(1-q/1.5,0,1); fl=.6+.4*np.sin(t*37+np.arange(len(q))*2.1); sparks.set(np.where(ok[:,None],P,[0,0,-80]),SPv+np.array([0,0,-3.8])*q[:,None],np.where(ok,SPr*li**.5,0),.016,SPc*(li**1.3*fl)[:,None])
        std=A.get('vt')=='std'; s.view_settings.view_transform='Standard' if std else 'AgX'; s.view_settings.look='None' if std else 'AgX - Medium High Contrast'; s.view_settings.exposure=0 if std else .3; s.render.filepath=fn; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-tt,1),flush=True)
main()
