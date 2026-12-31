# a New Year kolam at the doorstep: three brass lamps light 3-2-1, the kolam pours itself, 2026 lifts off as gold powder and settles as 2027
# shot A: f 0-196 (t=f/30). shot B (greeting): f 300-450 (t = f/30, 10-15 s)
import sys; D_=__file__.rsplit('/',1)[0]; sys.path.insert(0,D_)
from common import *
A=args(); s=reset(pct=int(A.get('pct',75)),spp=int(A.get('spp',32)),exposure=float(A.get('ev',1.15)))
rnd=random.Random(11); rs=np.random.RandomState(11); PI=math.pi
def link(nt,a,b): nt.links.new(a,b)
# ---- freshly washed dark stone floor
fl=mat('floor',(.03,.03,.033),.3); nt=fl.node_tree; b=bsdf(fl); tc=nt.nodes.new('ShaderNodeTexCoord')
def tx(sc,de,ro=.55): n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=de; n.inputs['Roughness'].default_value=ro; link(nt,tc.outputs['Object'],n.inputs['Vector']); return n
a1=tx(2.2,9); a2=tx(130,6,.7); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(.013,.012,.013,1); r.color_ramp.elements[1].position=.74; r.color_ramp.elements[1].color=(.060,.050,.044,1); link(nt,a1.outputs[0],r.inputs[0])
br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=.5
for k,v in (('Color1',(1,1,1,1)),('Color2',(.72,.72,.72,1)),('Mortar',(.12,.11,.10,1)),('Scale',1),('Mortar Size',.004),('Brick Width',1.15),('Row Height',.62)): br.inputs[k].default_value=v
link(nt,tc.outputs['Object'],br.inputs['Vector']); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; link(nt,r.outputs[0],mx.inputs[6]); link(nt,br.outputs['Color'],mx.inputs[7]); link(nt,mx.outputs[2],b.inputs['Base Color'])
mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.36; mr.inputs['From Max'].default_value=.62; mr.inputs['To Min'].default_value=.10; mr.inputs['To Max'].default_value=.50; link(nt,a1.outputs[0],mr.inputs['Value']); link(nt,mr.outputs[0],b.inputs['Roughness'])
bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.0016; link(nt,a2.outputs[0],bu.inputs['Height']); bu2=nt.nodes.new('ShaderNodeBump'); bu2.invert=True; bu2.inputs['Distance'].default_value=.004; link(nt,br.outputs[1],bu2.inputs['Height']); link(nt,bu.outputs[0],bu2.inputs['Normal']); link(nt,bu2.outputs[0],b.inputs['Normal'])
box('floor',(14,14,.1),(0,0,-.05),fl,0)
# ---- powder grains. each kind is one mesh, moved every frame
exec(open(D_+'/cloud.py').read())
OCT=OV; OF=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
class Grains:
    def __init__(o,name,n,m):
        o.n=n; F=(OF[None]+np.arange(n)[:,None,None]*6).reshape(-1,3); me=bpy.data.meshes.new(name); me.vertices.add(n*6); me.loops.add(len(F)*3); me.polygons.add(len(F)); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32)); me.update(calc_edges=True); me.materials.append(m); me.attributes.new('col','FLOAT_COLOR','POINT'); o.me=me; o.ob=bpy.data.objects.new(name,me); s.collection.objects.link(o.ob)
        q=rs.normal(size=(n,4)); q/=np.linalg.norm(q,axis=1,keepdims=True); w,x,y,z=q.T; R=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],1).reshape(n,3,3); o.V=np.einsum('nij,kj->nki',R,OCT*np.array([1,.8,.62])).astype(np.float32)
    def set(o,p,r,glow=None):
        o.me.attributes['position'].data.foreach_set('vector',(p[:,None].astype(np.float32)+o.V*r[:,None,None].astype(np.float32)).ravel())
        if glow is not None: c=np.ones((o.n,4),np.float32); c[:,:3]=glow[:,None]; o.me.attributes['col'].data.foreach_set('color',np.repeat(c,6,0).ravel())
        o.me.update()
# kolam lines, in the order a hand would pour them
LN=[]   # (points, half width, start, end)
def curve(f,n,hw,t0,t1): u=np.linspace(0,1,n); LN.append((np.stack(f(u),1),hw,t0,t1))
pol=lambda r,a:(r*np.cos(a),r*np.sin(a)); W0=.0080; TK=2.75
for r_ in (.405,.428): curve(lambda u,r_=r_:pol(r_+0*u,PI/2-u*2*PI),900,W0,TK,TK+.55)
NK=10
for q in (0,1):                              # two strands knotted round the dots
    for h in range(2): curve(lambda u,q=q,h=h:pol(.505+.052*np.cos(NK*(PI*(u+h))+q*PI),PI/2-(u+h)*PI),1100,W0,TK+.25,TK+.90)
for k in range(NK):                          # lotus petals, each with an inner petal
    a0=PI/2+2*PI*(k+.5)/NK
    for L_,w_,b_,ts in ((.235,.165,.578,.55),(.150,.088,.592,.72)):
        curve(lambda u,a0=a0,L_=L_,w_=w_,b_=b_:(lambda rr,tt:(rr*np.cos(a0)-tt*np.sin(a0),rr*np.sin(a0)+tt*np.cos(a0)))(b_+L_*np.sin(PI*u)**.82,w_*np.sin(2*PI*u)*(1-.38*np.sin(PI*u)**3)*-1),420,W0*(1 if L_>.2 else .75),TK+ts+.02*k,TK+ts+.38+.02*k)
    a1_=PI/2+2*PI*k/NK
    curve(lambda u,a1_=a1_:(lambda rr,tt:(rr*np.cos(a1_)-tt*np.sin(a1_),rr*np.sin(a1_)+tt*np.cos(a1_)))(.735+.085*np.sin(PI*u),.105*(2*u-1)*(1-.0*u)),260,W0*.85,TK+.85+.02*k,TK+1.2+.02*k)
for sy in (-1,1):                            # small flowers above and below
    for k in range(8):
        a0=2*PI*k/8+PI/8; curve(lambda u,a0=a0,sy=sy:(lambda rr,tt:(rr*np.cos(a0)-tt*np.sin(a0),1.36*sy+rr*np.sin(a0)+tt*np.cos(a0)))(.045+.165*np.sin(PI*u)**.8,.062*np.sin(2*PI*u)),240,W0*.8,TK+.95+.02*k,TK+1.3+.02*k)
P=[];G0=[]
for pts,hw,t0,t1 in LN:
    seg=np.linalg.norm(np.diff(pts,axis=0),axis=1); cum=np.concatenate([[0],np.cumsum(seg)]); n=int(cum[-1]*6900*(hw/W0)**.7); u=rs.rand(n)*cum[-1]; i=np.clip(np.searchsorted(cum,u)-1,0,len(seg)-1); f=((u-cum[i])/seg[i])[:,None]; p=pts[i]*(1-f)+pts[i+1]*f; d=(pts[i+1]-pts[i])/seg[i][:,None]; off=rs.normal(0,.44,n); st=rs.rand(n)<.045; off[st]*=rs.uniform(1.5,3.4,st.sum()); wob=1+.16*np.sin(u*37)+.1*np.sin(u*91+2); q=off*hw*wob
    P.append(np.stack([p[:,0]-d[:,1]*q,p[:,1]+d[:,0]*q,.0006+np.clip(1-abs(off),0,1)*hw*.42*rs.rand(n)],1)); G0.append(t0+(t1-t0)*u/cum[-1]+rs.uniform(0,.05,n))
def dot(x,y,r_,t):
    n=int(1500*(r_/.011)**2); rr=r_*np.sqrt(rs.rand(n))*rs.uniform(.8,1.12,n); a=rs.rand(n)*2*PI; P.append(np.stack([x+rr*np.cos(a),y+rr*np.sin(a),.0006+np.clip(1-rr/r_,0,1)*r_*.5*rs.rand(n)],1)); G0.append(t+rs.uniform(0,.10,n))
for k in range(NK*2): a=PI/2+PI*(k+.5)/NK; dot(*[float(v) for v in pol(.505,a)],.0105,TK+.35+.03*k)
for k in range(NK): a=PI/2+2*PI*(k+.5)/NK; dot(*[float(v) for v in pol(.665,a)],.013,TK+.9+.02*k); a=PI/2+2*PI*k/NK; dot(*[float(v) for v in pol(.775,a)],.011,TK+1.05+.02*k); dot(*[float(v) for v in pol(.655,a)],.009,TK+1.0+.02*k)
for sy in (-1,1): dot(0,1.36*sy,.018,TK+1.2)
P=np.concatenate(P); GT=np.concatenate(G0); GR=rs.gamma(6,.00026,len(P)).clip(.0007,.0031); print('kolam grains',len(P))
pw=mat('powder',(.86,.83,.77),.95); wh=Grains('kolam',len(P),pw)
# ---- the year, in gold powder

Z_=np.load(D_+'/year.npz'); Y6,Y7=Z_['a'],Z_['b']; NG=len(Y6); TL,TS=4.05,4.85
gp=mat('gold',(1.,.50,.10),.42,.75); nt=gp.node_tree; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; bsdf(gp).inputs['Emission Color'].default_value=(1,.42,.08,1); link(nt,at.outputs['Fac'],bsdf(gp).inputs['Emission Strength']); gd=Grains('year',NG,gp)
gz=rs.rand(NG)*.0045+.0007; gr=rs.gamma(6,.00021,NG).clip(.0006,.0027); gt=TK+.05+.75*np.linspace(0,1,NG)+rs.uniform(0,.1,NG); lift=TL+.42*(Y6[:,0]/.665+.5)+rs.uniform(0,.22,NG); land=TS+.62*(Y7[:,0]/.665+.5)+rs.uniform(0,.30,NG); hh=rs.gamma(3,.085,NG).clip(.06,.8); sw=rs.uniform(.6,1.5,NG); ph=rs.rand(NG)*2*PI
def year(t):
    u=np.clip((t-lift)/(land-lift),0,1); e=u*u*(3-2*u); arc=np.sin(PI*u)**1.1; b0=np.concatenate([Y6,gz[:,None]],1); b1=np.concatenate([Y7,gz[:,None]],1); p=b0*(1-e[:,None])+b1*e[:,None]; an=ph+u*sw*5.2; rad=arc*(.05+.24*hh); p[:,0]+=rad*np.cos(an); p[:,1]+=rad*np.sin(an)*.9; p[:,2]+=arc*hh
    q=np.clip((t-gt)/.16,0,1); p[:,2]+=(1-q)*.05; vis=(t>gt); air=np.clip(arc*3,0,1); tw=.55+.45*np.sin(t*26+ph*9); return p,np.where(vis,gr*(1+.35*air),0),air*tw*2.4+.30
# ---- brass lamps
def tex_brass():
    m=mat('brass',(.80,.47,.15),.22,1); nt=m.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; n.inputs['Detail'].default_value=8; link(nt,tc.outputs['Object'],n.inputs['Vector']); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=.12; r.inputs['To Max'].default_value=.42; link(nt,n.outputs[0],r.inputs['Value']); link(nt,r.outputs[0],bsdf(m).inputs['Roughness']); cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[0].color=(.42,.20,.06,1); cr.color_ramp.elements[1].position=.55; cr.color_ramp.elements[1].color=(.86,.52,.18,1); link(nt,n.outputs[0],cr.inputs[0]); link(nt,cr.outputs[0],bsdf(m).inputs['Base Color']); return m
brass=tex_brass(); oilm=mat('oil',(.55,.30,.05),.03,trans=.6,ior=1.47); wick=mat('wick',(.75,.68,.55),.95); burnt=mat('burnt',(.01,.008,.007),1,emit=(1,.12,.01),es=0)
pr=[(1e-4,0),(.017,0),(.0185,.0015),(.017,.004),(.0115,.0065),(.0115,.0085)]+[(.0125+.0215*math.sin(k/9*PI/2)**.8,.0095+.0145*(k/9)**1.6) for k in range(10)]+[(.0352,.0250),(.0350,.0262),(.0336,.0262)]+[(.0112+.0215*math.sin(k/9*PI/2)**.8,.0112+.0140*(k/9)**1.6) for k in range(9,-1,-1)]+[(1e-4,.0112)]
LB=lathe('lamp',pr,brass,80,loc=(0,0,-9)); 
for v in LB.data.vertices:                    # draw the rim out into a spout towards -y
    a=math.atan2(v.co.x,-v.co.y); rr=math.hypot(v.co.x,v.co.y); k=math.exp(-(a/.42)**2)*max(0,(rr-.012)/.0225)**1.5*min(1,max(0,(v.co.z-.009)/.008)); v.co.y-=.0165*k; v.co.z+=.0022*k; v.co.x*=1-.25*k
OL=lathe('oil',[(1e-4,.0214),(.0300,.0214),(.0312,.0219)],oilm,48,loc=(0,0,-9)); WK=tube('wick',spline([(0,.008,.0222),(0,-.012,.0232),(0,-.032,.0262),(0,-.0425,.0292)],8),.0021,wick,res=4); WK.location=(0,0,-9); WT=lathe('tip',[(1e-4,.0055),(.0017,.0042),(.0023,.001),(.0021,-.001)],burnt,12,loc=(0,0,-9))
fm=bpy.data.materials.new('flame'); fm.use_nodes=True; nt=fm.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ms=nt.nodes.new('ShaderNodeMixShader'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt,tc.outputs['Object'],sp.inputs[0]); mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Max'].default_value=.034; link(nt,sp.outputs[2],mp.inputs['Value']); cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(.10,.13,.55,1); e[1].position=1; e[1].color=(1,.20,.015,1)
for p_,c in ((.13,(.75,.28,.08)),(.30,(1,.62,.22)),(.62,(1,.52,.14))): q=e.new(p_); q.color=(*c,1)
link(nt,mp.outputs[0],cr.inputs[0]); link(nt,cr.outputs[0],em.inputs[0]); em.inputs[1].default_value=3.9; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=.15; mr.inputs['From Max'].default_value=.80; mr.inputs['To Min'].default_value=.95; mr.inputs['To Max'].default_value=0; link(nt,lw.outputs['Facing'],mr.inputs['Value']); link(nt,mr.outputs[0],ms.inputs[0]); link(nt,tr.outputs[0],ms.inputs[1]); link(nt,em.outputs[0],ms.inputs[2]); link(nt,ms.outputs[0],out.inputs[0])
FL=lathe('flame',[(max(1e-5,.0062*math.sin(PI*u**.62)**.9*(1-.25*u)),.036*u-.002) for u in [k/22 for k in range(23)]],fm,24,loc=(0,0,-9)); FL.visible_shadow=False
LAMP=[]
def lamp(x,y,ang,t0,sc=1.,E=1.):
    h=bpy.data.objects.new('L',None); s.collection.objects.link(h); h.location=(x,y,0); h.rotation_euler=(0,0,ang); h.scale=(sc,)*3
    for o in (LB,OL,WK): inst(o,(0,0,0),parent=h)
    inst(WT,(0,-.0425,.0292),parent=h); f=inst(FL,(0,-.0425,.0330),parent=h); f.visible_shadow=False; f.visible_diffuse=False; l=light('POINT',(0,-.0425,.052),0,(1,.50,.17),.006); l.parent=h; l.visible_camera=False; l.visible_glossy=False; LAMP.append((f,l.data,t0,rnd.random()*6.28,E))
HX=(-.088,0.,.088); HY=-1.115                    # countdown lamps: front edge of the kolam
for i,x in enumerate(HX): lamp(x,HY+(.0 if i==1 else .018),(-.18,.0,.18)[i],(.12,1.02,1.92)[i],1.,1.)
NL=10; TA=2.62
for k in range(NL):
    a=PI/2+2*PI*(k+.5)/NL
    if abs(math.sin(a)+1)<.02: continue
    lamp(.945*math.cos(a),.945*math.sin(a),a+PI/2,TA+.10*min(abs(((a+PI/2)/(2*PI))%1),1-((a+PI/2)/(2*PI))%1)*NL,1.12,1.25)
for x in (-.40,.40): lamp(x,1.38,PI,TA+.62,1.1,1.2); lamp(x,-1.40,0,TA+.1,1.1,1.0)
def flame(t,t0,ph_):
    q=t-t0
    if q<=0: return 0
    return min(1,q/.10)*(1+.55*math.exp(-q*7)*math.sin(q*22+.6))*(1+.05*math.sin(t*13+ph_)+.035*math.sin(t*23.7+ph_*2)+.025*math.sin(t*37+ph_))
# ---- marigolds and loose petals
def petm(n,c): 
    m=mat(n,c,.6); nt=m.node_tree; b=bsdf(m); tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(*c,1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); link(nt,b.outputs[0],mx.inputs[1]); link(nt,tr.outputs[0],mx.inputs[2]); link(nt,mx.outputs[0],o.inputs[0]); return m
MO=petm('mo',(.95,.24,.01)); MY=petm('my',(.98,.52,.02)); 
def petal(M,L,W,cur,v,f):
    b=len(v)
    for i in range(5):
        u=i/4; w=W*math.sin(PI*min(1,u*.80+.12))**.8; z=cur*u*u*L
        for j,q in enumerate((-1,0,1)): v.append(M@Vector((q*w*(1+.10*math.sin(i*5+j)),L*u,z+abs(q)*W*.28+(.12*W*math.sin(j*3+i*2) if i==4 else 0))))
    for i in range(4):
        for j in range(2): a=b+i*3+j; f.append((a,a+1,a+4,a+3))
def marigold(m,sd):
    r=random.Random(sd); v=[];f=[]
    for k in range(190): u=k/190; a=k*2.39996; tilt=math.radians(88-80*u**.75+r.uniform(-9,9)); R=.021*u**.6; M=Matrix.Translation((R*.62*math.cos(a),R*.62*math.sin(a),.006+.019*(1-u**1.7)))@Matrix.Rotation(a-PI/2,4,'Z')@Matrix.Rotation(tilt,4,'X'); petal(M,.0105+.0062*u+r.uniform(-.001,.001),.0048+.0014*u,-.18-.35*u,v,f)
    o=mesh('mari',v,f,m,True,loc=(0,0,-9)); return o
MG=[marigold(MO,1),marigold(MY,2),marigold(MO,3)]
def mg(x,y,sc,k): inst(MG[k%3],(x,y,.001),(rnd.uniform(-.12,.12),rnd.uniform(-.12,.12),rnd.random()*6),sc)
for k in range(NK): a=PI/2+2*PI*k/NK; mg(.945*math.cos(a),.945*math.sin(a),1.45 if k%2 else 1.65,k) if abs(math.sin(a)+1)>.02 else None
for i,(x,y) in enumerate(((-.205,-1.10),(.212,-1.09),(-.262,-1.17),(.275,-1.175),(-.62,1.30),(.62,1.30),(-.66,-1.30),(.66,-1.30),(-.70,1.22),(.71,1.21),(-.74,-1.24),(.75,-1.23))): mg(x,y,rnd.uniform(1.2,1.7),i)
v=[];f=[]; petal(Matrix.Identity(4),.016,.0062,-.3,v,f); LP=[mesh('pt',v,f,m,True,loc=(0,0,-9)) for m in (MO,MY)]
for i in range(230):
    a=rnd.random()*6.283; R=rnd.gauss(1.02,.13) if i<150 else rnd.uniform(1.0,1.7); x,y=R*math.cos(a),R*math.sin(a)
    if R<.90 or (abs(x)<.16 and -1.2<y<-1.0): continue
    inst(LP[i%2],(x,y,.0035),(rnd.uniform(-.25,.25),rnd.uniform(-.25,.25),rnd.random()*6.3),rnd.uniform(.8,1.35))
# ---- the doorstep behind: compound wall with terracotta jali, black grill gate, warm string lights out of focus
wal=mat('wall',(.36,.29,.22),.9,bump=(8,.35,.01)); terra=mat('ter',(.42,.13,.055),.8,bump=(40,.3,.003)); iron=mat('iron',(.018,.018,.02),.35,.6); stp=mat('stp',(.32,.30,.27),.7,bump=(30,.4,.003))
box('w1',(2.6,.16,.42),(-2.05,2.75,.21),wal); box('w2',(2.6,.16,.10),(-2.05,2.75,.75),wal); box('w3',(2.6,.16,.42),(2.35,2.75,.21),wal); box('w4',(2.6,.16,.10),(2.35,2.75,.75),wal)
for sx in (-2.05,2.35):
    for k in range(9): box('pier',(.07,.14,.30),(sx-1.24+k*.31,2.75,.56),wal,.004)
    for k in range(8):
        for q in range(3): 
            for z in (.48,.56,.64): box('ja',(.055,.05,.05),(sx-1.085+k*.31+(q-1)*.075,2.75,z),terra,.012,rot=(0,PI/4,0))
box('step',(1.5,.5,.12),(.15,2.45,.06),stp,.01); box('back',(9,.2,4.4),(0,5.2,2.2),wal)
for k in range(13): tube('bar',[(-.62+k*.128,2.75,.12),(-.62+k*.128,2.75,1.75)],.008,iron)
for z in (.18,.72,1.25,1.74): box('rail',(1.6,.03,.035),(.15,2.75,z),iron,.003)
bm=mat('bulb',(0,0,0),1,emit=(1,.50,.16),es=3.6); bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.021,location=(0,0,-9)); BB=bpy.context.object; BB.data.materials.append(bm); BB.visible_diffuse=False
for (x0,z0),(x1,z1),sg,y in (((-2.4,2.25),(.1,2.0),.32,2.9),((.1,2.0),(2.6,2.35),.30,2.9),((-2.6,2.75),(.7,2.55),.34,4.2),((.7,2.55),(3.0,2.95),.3,4.2)):
    for k in range(13): u=(k+.5)/13; inst(BB,(x0+(x1-x0)*u,y,z0+(z1-z0)*u-sg*4*u*(1-u))).visible_diffuse=False
for x,z in ((-1.5,2.1),(.1,1.9),(1.7,2.1)): l=light('POINT',(x,3.3,z),6.5,(1,.55,.24),.15); l.visible_camera=False; l.visible_glossy=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.10,.15,.32,1); bg.inputs[1].default_value=.05
mo=light('AREA',(-2.5,-1.5,4.5),26,(.50,.64,1),2.2,(Vector((0,0,0))-Vector((-2.5,-1.5,4.5))).to_track_quat('-Z','Y').to_euler()); mo.visible_glossy=False
wa=light('AREA',(.6,.5,4.2),17,(1,.62,.34),1.6); wa.visible_glossy=False; wa.visible_camera=False; mo.visible_camera=False
# ---- camera
cam=camera(45); cam.data.dof.use_dof=True
def pose(t):
    if t<9.5:
        u=sm((t-2.25)/1.75); p0=Vector((-.055+.040*t,-1.74+.035*t,.115+.012*t)); g0=Vector((-.02+.012*t,-1.10,.040)); v=sm((t-3.9)/2.4); top=Vector((0,-.02,3.62-.75*v)); p=p0.lerp(top,u); p.y-=.55*math.sin(PI*u); p.z+=.25*math.sin(PI*u); g=g0.lerp(Vector((0,.0,0)),sm((t-2.25)/1.5)); return p,g,lerp(46,33,u),lerp((Vector((0,-1.13,.03))-p0).length,p.z-.0,sm((t-2.2)/.8)),lerp(4.0,5.6,u),-.42*(1-sm((t-2.5)/3.2))*u
    q=(t-10)/5; e=q*.85+.15*q*q; p=Vector((.06-.10*e,-2.62+.34*e,.80-.05*e)); g=Vector((0,.55,.40+.02*e)); return p,g,30,(Vector((0,-.45,0))-p).length,.55,0.
def main():
    DONE=[False,False]
    for f in list(range(-1,200))+list(range(299,452)):
        p,g,le,fd,fs,ro=pose(max(0,f)/30); look(cam,p,g,ro) if (Vector(g)-Vector(p)).xy.length>.03 else look(cam,p,g+Vector((0,.0001,0)),ro)
        if f<200:                             # keep "up" pointing away from the viewer as the camera goes overhead
            d=(Vector(g)-Vector(p)).normalized(); up=Vector((0,1,0)) if abs(d.z)>.6 else Vector((0,0,1)); k=sm((abs(d.z)-.35)/.5); up=(Vector((0,0,1))*(1-k)+Vector((0,1,0))*k); r=d.cross(up).normalized(); u_=r.cross(d); from mathutils import Quaternion; M=Matrix((r,u_,-d)).transposed(); cam.rotation_quaternion=M.to_quaternion()@Quaternion((0,0,1),ro)
        for pth in ('location','rotation_quaternion'): cam.keyframe_insert(pth,frame=f)
        cam.data.lens=le; cam.data.keyframe_insert('lens',frame=f); cam.data.dof.focus_distance=fd; cam.data.dof.aperture_fstop=fs; cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=.4
    for o in (wh.ob,gd.ob): o.cycles.use_motion_blur=False
    OUT=A['out']; fr=[int(x) for x in A['f'].split(',')] if '-' not in A['f'] else list(range(int(A['f'].split('-')[0]),int(A['f'].split('-')[1])+1))
    for f in fr:
        fn=f'{OUT}/k{f:04d}.jpg'
        if os.path.exists(fn): continue
        tt=time.time(); t=f/30; s.frame_set(f); q=np.clip((t-GT)/.12,0,1); p=P.copy(); p[:,2]+=(1-q)*.045; 
        wh.ob.hide_render=gd.ob.hide_render=t<TK
        if t>=TK and not (DONE[0] and t>5.1): wh.set(p,np.where(t>GT,GR,0)); DONE[0]=t>5.1
        if t>=TK and not DONE[1]: yp,yr,gl=year(t); gd.set(yp,yr,gl); DONE[1]=t>6.2
        for fl_,l,t0,ph_,E in LAMP: a=flame(t,t0,ph_); fl_.scale=(max(1e-4,a**.5),max(1e-4,a**.5),max(1e-4,a)); fl_.rotation_euler=(.07*math.sin(t*5.1+ph_),.07*math.sin(t*4.3+ph_*2),0); fl_.hide_render=a<=0; l.energy=.62*a*E
        s.render.filepath=fn; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-tt,1),flush=True)
main()
