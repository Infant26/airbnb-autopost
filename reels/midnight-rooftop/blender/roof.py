import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
A=args(); pct=int(A.get('pct',67)); spp=int(A.get('spp',32)); s=reset(pct=pct,spp=spp,exposure=float(A.get('ev',0.6)))
rnd=random.Random(7); N=220; T=lambda f:f/30
# ---- materials
cream=mat('cream',(.74,.62,.46),.85,bump=(9,.35,.01)); white=mat('white',(.70,.68,.63),.85,bump=(6,.4,.01)); yellow=mat('yel',(.62,.36,.055),.55,bump=(30,.12,.003))
hyel=mat('hyel',(.72,.40,.06),.85,bump=(7,.3,.01)); conc=mat('conc',(.40,.39,.36),.9,bump=(22,.5,.008)); brick=mat('brk',(.36,.13,.06),.9,bump=(35,.7,.01)); terra=mat('ter',(.44,.17,.075),.75,bump=(28,.3,.004)); redj=mat('red',(.30,.05,.035),.7)
soil=mat('soil',(.05,.03,.018),1,bump=(60,1,.02)); wire=mat('wire',(.012,.011,.010),.5); black=mat('blk',(.02,.018,.016),.38,bump=(80,.12,.001)); brass=mat('brass',(.75,.47,.17),.24,1)
solar=mat('sol',(.012,.018,.05),.12,.0,coat=1); alu=mat('alu',(.7,.7,.7),.35,1)
def leafm(n,c):
    m=mat(n,c,.42); nt=m.node_tree; b=bsdf(m); b.inputs['Subsurface Weight'].default_value=.0
    tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value=(c[0]*1.6,c[1]*1.6,c[2],1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.3
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); return m
L1=leafm('l1',(.05,.15,.03)); L2=leafm('l2',(.09,.20,.035)); bark=mat('bark',(.12,.08,.05),.9)
def tile(name,c1,c2,mort,w,h,rough,ms=.006,off=.5):
    m=mat(name,c1,rough); nt=m.node_tree; b=bsdf(m); t=nt.nodes.new('ShaderNodeTexBrick'); t.inputs['Color1'].default_value=(*c1,1); t.inputs['Color2'].default_value=(*c2,1); t.inputs['Mortar'].default_value=(*mort,1)
    t.inputs['Scale'].default_value=1; t.inputs['Mortar Size'].default_value=ms; t.inputs['Brick Width'].default_value=w; t.inputs['Row Height'].default_value=h; t.offset=off
    co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],t.inputs['Vector']); nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.004; bu.invert=True; nt.links.new(t.outputs[1],bu.inputs['Height'])
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=8; nt.links.new(co.outputs['Object'],n.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough-.12; mr.inputs['To Max'].default_value=rough+.2; nt.links.new(n.outputs[0],mr.inputs['Value']); nt.links.new(mr.outputs[0],b.inputs['Roughness'])
    nt.links.new(bu.outputs[0],b.inputs['Normal']); return m
floorM=tile('floor',(.60,.50,.37),(.52,.43,.31),(.24,.18,.12),.62,.40,.34)
mosaic=mat('mos',(.7,.62,.5),.3); nt=mosaic.node_tree; v=nt.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=20; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.03; cr.color_ramp.elements[0].color=(.16,.08,.04,1); cr.color_ramp.elements[1].position=.07; cr.color_ramp.elements[1].color=(.72,.64,.52,1); co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],v.inputs['Vector']); nt.links.new(v.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bsdf(mosaic).inputs['Base Color'])
# ---- terrace shell
box('floor',(10.4,15,.1),(0,4,-.05),floorM,0)
box('back',(10.4,.16,.95),(0,10.5,.475),cream); box('backcap',(10.5,.24,.07),(0,10.5,1.36),cream)
for i in range(16):
    x=-5+i*.66; box('bp',(.10,.14,.38),(x,10.5,1.14),cream)
    if i%2: box('rj',(.52,.05,.34),(x+.33,10.52,1.14),redj)
box('left',(.18,11.5,1.0),(-4.4,4.9,.5),cream); box('leftcap',(.28,11.5,.07),(-4.4,4.9,1.03),cream)
mesh('slope',[(4.5,-3,0),(4.5,10.5,0),(4.5,10.5,1.35),(4.5,6.2,1.5),(4.5,1.2,3.0),(4.5,-3,3.0),(4.75,-3,0),(4.75,10.5,0),(4.75,10.5,1.35),(4.75,6.2,1.5),(4.75,1.2,3.0),(4.75,-3,3.0)],[(0,1,2,3,4,5),(11,10,9,8,7,6),(5,4,10,11),(4,3,9,10),(3,2,8,9)],cream)
# ---- pergola
P=[(-1.9,4.0),(1.7,4.0),(-1.9,7.6),(1.7,7.6),(-1.9,5.8),(1.7,5.8)]
rz=lambda x,y:2.72+(.055*(x+1.9))+(-.05)*(y-4)
for x,y in P:
    box('pl',(.30,.30,.52),(x,y,.26),conc,.012); h=rz(x,y)-.52; box('post',(.095,.095,h),(x,y,.52+h/2),yellow,.008)
def beam(a,b,w=.09,h=.13):
    a,b=Vector(a),Vector(b); d=b-a; o=box('beam',(d.length,w,h),(a+b)/2,yellow,.006); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('X','Z')
for y in (4.0,5.8,7.6): beam((-3.1,y,rz(-3.1,y)),(2.9,y,rz(2.9,y)))
for x in (-3,-1.55,-.1,1.35,2.8): beam((x,3.1,rz(x,3.1)+.12),(x,8.5,rz(x,8.5)+.12),.06,.09)
for i in range(6):
    for j in range(3):
        x0,x1=-3.1+i*1.0+.012,-3.1+(i+1)*1.0-.012; y0,y1=3.0+j*1.87+.012,3.0+(j+1)*1.87-.012; q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        mesh('sol',[(a,b,rz(a,b)+.18) for a,b in q]+[(a,b,rz(a,b)+.21) for a,b in q],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],solar)
        for k in range(1,6): xx=x0+(x1-x0)*k/6; tube('ln',[(xx,y0,rz(xx,y0)+.177),(xx,y1,rz(xx,y1)+.177)],.0022,alu,res=1)
        for k in range(0,11): yy=y0+(y1-y0)*k/10; tube('ln',[(x0,yy,rz(x0,yy)+.177),(x1,yy,rz(x1,yy)+.177)],.0022 if k%10 else .012,alu,res=1)
def bench(x,y,L,rot=0):
    e=bpy.data.objects.new('e',None); s.collection.objects.link(e); e.location=(x,y,0); e.rotation_euler=(0,0,rot)
    box('slab',(L,.46,.06),(0,0,.44),conc,.012,parent=e); box('top',(L-.01,.45,.014),(0,0,.476),mosaic,.004,parent=e)
    for q in(-1,1): 
        for k in range(5): box('bk',(.23,.36,.075),(q*(L/2-.25)+rnd.uniform(-.004,.004),0,.045+k*.082),brick,.006,parent=e)
bench(-.1,4.9,2.3); bench(-1.15,6.4,1.9,math.pi/2); bench(1.05,6.4,1.9,math.pi/2); bench(-3.6,6.2,2.6,math.pi/2); bench(3.7,6.0,2.4,math.pi/2)
# ---- plants
def pot(x,y,r=.2,h=.32,m=terra):
    lathe('pot',[(.001,0),(r*.68,0),(r*.72,.02),(r*.95,h*.82),(r*1.08,h*.83),(r*1.1,h),(r*.98,h),(r*.93,h*.85),(.001,h*.84)],m,40,loc=(x,y,0)); return h*.84
def frond(name,L,nl,ll,lw,m,droop=.6):
    v=[];f=[]
    pts=[Vector((L*t*math.cos(.9*(1-t*.9)),0,L*(t*math.sin(1.15)-droop*t*t))) for t in [k/24 for k in range(25)]]
    for k in range(24):
        a=pts[k]; w=.005*(1-k/26); b=len(v); c=pts[k+1]; v+=[a+Vector((0,-w,0)),a+Vector((0,w,0)),c+Vector((0,w,0)),c+Vector((0,-w,0))]; f.append((b,b+1,b+2,b+3))
    for i in range(nl):
        t=.16+.84*i/(nl-1); k=min(23,int(t*24)); a=pts[k].lerp(pts[k+1],t*24-k); d=(pts[k+1]-pts[k]).normalized(); l=ll*math.sin(math.pi*min(1,.18+t*.82))**.6*(.9+.2*rnd.random())+.02
        for q in(-1,1):
            dr=(d*.75+Vector((0,q,.12))).normalized(); up=dr.cross(d).normalized(); side=dr.cross(up).normalized(); b=len(v)
            M=a+dr*l*.45; E=a+dr*l+Vector((0,0,-l*.38)); v+=[a,M+side*lw,M+Vector((0,0,-lw*.6)),M-side*lw,E]; f+=[(b,b+1,b+2),(b,b+2,b+3),(b+1,b+4,b+2),(b+2,b+4,b+3)]
    o=mesh(name,v,f,m); o.location=(0,0,-50); return o
F1=[frond('fr%d'%i,1.05,26,.30,.013,[L1,L2][i%2],.5+.12*i) for i in range(3)]; F2=[frond('ff%d'%i,.62,30,.13,.011,[L2,L1][i%2],.7+.15*i) for i in range(3)]
def palm(x,y,sc=1,m=terra,F=F1,n=15):
    z=pot(x,y,.21*sc**.6,.34*sc**.5,m)
    for i in range(n): inst(F[i%3],(x,y,z),(rnd.uniform(-.1,.1),rnd.uniform(-.55,.25),i*2.399+rnd.random()*.3),sc*rnd.uniform(.75,1.1))
def leafcard():
    v=[];f=[]
    for k in range(7): t=k/6; w=.028*math.sin(math.pi*min(1,t*.93+.04)); z=-.05*t*t; v+=[(t*.11,-w,z+w*.35),(t*.11,0,z),(t*.11,w,z+w*.35)]
    for k in range(6): a=k*3; f+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    o=mesh('leaf',v,f,L2,True); o.location=(0,0,-50); return o
LF=leafcard(); LFb=leafcard(); LFb.data.materials[0]=L1
def bush(x,y,h,r,n,m=terra):
    z=pot(x,y,.22,.36,m); V=[];
    for i in range(7): a=i*2.4; e=Vector((x+math.cos(a)*r*.7*rnd.random(),y+math.sin(a)*r*.7*rnd.random(),z+h*(.6+.4*rnd.random()))); tube('st',spline([(x,y,z-.02),(x+rnd.uniform(-.03,.03),y,z+h*.3),e],5),.009,bark,res=2)
    v=[];f=[]
    for i in range(n):
        d=Vector((rnd.gauss(0,1),rnd.gauss(0,1),rnd.gauss(0,1))).normalized()*(rnd.random()**.45); p=Vector((x+d.x*r,y+d.y*r,z+h*.68+d.z*h*.42)); inst([LF,LFb][i%2],p,(rnd.uniform(-1,1),rnd.uniform(-.7,.9),rnd.random()*6.3),rnd.uniform(.7,1.25))
wpot=mat('wp',(.62,.60,.56),.6,bump=(20,.3,.004))
palm(-2.55,2.5,1.15); palm(-3.4,3.7,.75,wpot,F2); palm(3.3,3.6,1.1,wpot); palm(2.55,1.15,.8,terra,F2,18); palm(-1.75,1.0,.62,terra,F2,16); bush(2.5,7.9,1.25,.48,420); bush(.95,3.35,.75,.24,130,wpot); palm(-2.9,8.7,.7,terra,F2); palm(.2,9.6,.7,terra,F2); palm(-1.2,9.7,.6,terra,F2); palm(3.6,8.6,.8,terra)
for i in range(6): 
    e=palm(-4.4,5.3+i*.62,.42,terra,F2,9)
for o in list(s.objects):   # the row of little pots stands on the wall
    if abs(o.location.x+4.4)<.01 and o.location.y>5.2 and o.name.startswith(('pot','ff')): o.location.z+=1.06
# ---- town
def winm(n,c,e): return mat(n,c,.5,emit=c,es=e)
W=[winm('w1',(1,.62,.25),2.2),winm('w2',(1,.75,.45),1.2),winm('w3',(.55,.75,1),.9)]; dark=mat('dk',(.01,.012,.016),.15)
def bldg(x,y,w,d,z0,h,m,rows,cols,p=.4,trim=white):
    box('b',(w,d,h),(x,y,z0+h/2),m,.03); 
    for k in range(rows+1): box('tr',(w+.16,d+.16,.10),(x,y,z0+h*(k/rows)-.05),trim,.01)
    for r in range(rows):
        for c in range(cols):
            wx=x-w/2+w*(c+.5)/cols; wz=z0+h*(r+.52)/rows; mm=rnd.choice(W) if rnd.random()<p else dark
            box('fr',(w/cols*.5,.06,h/rows*.56),(wx,y-d/2-.02,wz),trim,.01); box('wn',(w/cols*.40,.05,h/rows*.47),(wx,y-d/2-.045,wz),mm,0)
bldg(-7.8,15,6,6,-6,8.9,hyel,3,4,.35); bldg(5.8,17,5.5,6,-6,11.5,white,4,4,.4); bldg(.2,22,4.4,5,-6,9.0,white,3,4,.3); bldg(-3.6,30,6,6,-6,9.2,cream,3,5,.45); bldg(9,28,7,7,-6,13,white,5,5,.3); bldg(-13,30,8,7,-6,11,white,4,5,.35); bldg(3.4,34,5,6,-6,10,hyel,4,4,.4)
tree=mat('tree',(.018,.035,.014),1,bump=(3,1,.4))
for i in range(26):
    a=rnd.uniform(-20,18); me=[]; o=lathe('t',[(.01,-1),(1,-.6),(1.35,0),(1.05,.6),(.01,1)],tree,14,loc=(a,rnd.uniform(24,45),rnd.uniform(-1.5,1.2))); o.scale=(rnd.uniform(1,2),1,rnd.uniform(.8,1.5))
# ---- sky, stars, moon
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
co=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Generated'],sx.inputs[0]); cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(.020,.024,.045,1); e[1].position=.55; e[1].color=(.0022,.0045,.014,1); q=e.new(.12); q.color=(.009,.014,.034,1); nt.links.new(sx.outputs[2],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1
starM=mat('star',(0,0,0),1,emit=(.8,.88,1),es=3.5); v=[];f=[]
for i in range(700):
    a=rnd.uniform(0,6.283); el=rnd.uniform(.12,1.5); d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))*900; r=.28+.55*rnd.random()**4; u=d.orthogonal().normalized()*r; t=d.normalized().cross(u); b=len(v); v+=[d+u,d+t,d-u,d-t]; f.append((b,b+1,b+2,b+3))
st=mesh('stars',v,f,starM); st.visible_shadow=False; st.visible_diffuse=False
MOON=Vector((-.10,1,.62)).normalized()*800
mm=mat('moon',(0,0,0),1,emit=(1,.93,.80),es=1.6); nt=mm.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.055; n.inputs['Detail'].default_value=9; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.40; cr.color_ramp.elements[0].color=(.42,.38,.33,1); cr.color_ramp.elements[1].position=.58; cr.color_ramp.elements[1].color=(1,.94,.82,1); co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bsdf(mm).inputs['Emission Color'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=15,location=MOON); mo=bpy.context.object; mo.data.materials.append(mm); mo.data.polygons.foreach_set('use_smooth',[True]*len(mo.data.polygons)); mo.visible_diffuse=False
light('SUN',(0,0,50),.035,(.6,.72,1),.02,(-MOON).to_track_quat('-Z','Y').to_euler())
# ---- the bulb: clear globe, coiled filament on a glass stem, ribbed holder
glassM=mat('glass',(1,1,1),.0,trans=1,ior=1.45); fil=bpy.data.materials.new('fil'); fil.use_nodes=True; nt=fil.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); oi=nt.nodes.new('ShaderNodeObjectInfo'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=420; em.inputs[0].default_value=(1,.44,.12,1)
sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(oi.outputs['Color'],sp.inputs[0]); nt.links.new(sp.outputs[0],mu.inputs[0]); ad=nt.nodes.new('ShaderNodeMath'); ad.inputs[1].default_value=.004; nt.links.new(mu.outputs[0],ad.inputs[0]); nt.links.new(ad.outputs[0],em.inputs[1]); nt.links.new(em.outputs[0],out.inputs[0])
R=.034; prof=[(.0125,0),(.0128,-.010),(.017,-.019),(.026,-.029)]+[(R*math.sin(a),-.053-R*math.cos(math.pi-a)*-1 if False else -.053+R*math.cos(a)) for a in [math.radians(x) for x in range(48,181,7)]]
prof=[p for p in prof if p[0]>1e-5]+[(1e-4,-.053-R)]
inner=[(max(1e-5,r-.0008),z+(.0008 if z<-.06 else 0)) for r,z in reversed(prof)]
Gl=lathe('glass',prof+inner,glassM,56); Gl.visible_shadow=False
coil=[]; 
for i in range(361):
    t=i/360; a=t*math.pi*2*26; u=t*math.pi*4; cx=(-.016+.032*t); cz=-.056+.011*math.cos(u); coil.append((cx+.0011*math.cos(a),.0011*math.sin(a),cz+.0011*math.cos(a)*.4))
Fi=tube('fila',coil,.00026,fil,res=2); Fi.visible_shadow=False
for mm_ in (Gl,Fi): mm_.location=(0,0,-60)
Me=[tube('sup',spline([(-.003,0,-.012),(-.006,0,-.03),(-.016,0,-.0445)],6),.0003,alu,res=2),tube('sup2',spline([(.003,0,-.012),(.006,0,-.03),(.016,0,-.0445)],6),.0003,alu,res=2),lathe('stem',[(.0001,-.034),(.0022,-.033),(.0026,-.02),(.006,-.008),(.011,-.001)],glassM,20)]
So=lathe('sock',[(.0001,.047),(.007,.047),(.0085,.044),(.0085,.038),(.0145,.034)]+sum([[(.0170,.030-k*.006),(.0170,.027-k*.006),(.0156,.0262-k*.006),(.0156,.0248-k*.006)] for k in range(5)],[])+[(.0172,-.001),(.0172,-.006),(.0130,-.006),(.0130,.0)],black,48); Br=lathe('brs',[(.0129,.002),(.0135,-.001),(.0129,-.004),(.0135,-.007),(.0128,-.010)],brass,40)
cor=fil.copy(); cor.name='core'; next(n for n in cor.node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY').inputs[1].default_value=9; Co=lathe('core',[(1e-4,-.079),(.010,-.076),(.0165,-.066),(.0175,-.055),(.013,-.043),(.006,-.034),(1e-4,-.032)],cor,20)
for o in Me+[So,Br,Co]: o.location=(0,0,-60)
Me[2].visible_shadow=False
BUL=[]
def bulb(p,par,t0,hero=False,sc=1.0,E=1.0):
    h=bpy.data.objects.new('bulb',None); s.collection.objects.link(h); h.parent=par; h.location=p; h.scale=(sc,)*3
    zz=(0,0,-.047)
    for o in [Gl,So,Br]+(Me if hero else []): 
        n=inst(o,zz,parent=h); n.visible_shadow=o.visible_shadow and not (o is Gl)
    if not hero: g_=inst(Co,zz,parent=h); g_.visible_shadow=False; g_.visible_diffuse=False
    else: g_=None
    f=inst(Fi,zz,parent=h); f.visible_shadow=False; f.color=(0,0,0,1)
    l=light('POINT',(0,0,-.10),1,(1,.60,.27),.028); l.parent=h; l.visible_camera=False; l.visible_transmission=False; l.visible_glossy=False
    BUL.append(dict(g=g_,h=h,f=f,l=l.data,t0=t0,ph=rnd.random()*6.28,E=E)); return h
def strand(a,b,sag,ts,sc=1.0,n=None,r=.0032,E=1.0,hero=()):
    a,b=Vector(a),Vector(b); par=bpy.data.objects.new('S',None); s.collection.objects.link(par); par.location=a; d=b-a
    f=lambda t:d*t+Vector((0,0,-sag*4*t*(1-t)))
    p1=[f(k/90)+Vector((0,math.sin(k*1.7)*.0024,math.cos(k*1.7)*.0024)) for k in range(91)]; p2=[f(k/90)-Vector((0,math.sin(k*1.7)*.0024,math.cos(k*1.7)*.0024)) for k in range(91)]
    tube('wa',spline(p1[::1],2),r*.8,wire,par,2); tube('wb',spline(p2,2),r*.8,wire,par,2)
    for i,t0 in enumerate(ts): bulb(f((i+.5)/len(ts)),par,t0,i in hero,sc,E)
    par['ax']=(d.x,d.y,d.z); par['ph']=rnd.random()*6; return par
ST=[]
# hero strand: from above the camera to the pergola corner. its 4th bulb is the opening shot
ha,hb=(2.35,-1.9,3.30),(.55,3.05,2.72); nh=9; HI=3
ST.append(strand(ha,hb,.30,[2.35,2.2,2.05,.5,2.25,2.6,2.95,3.2,3.45],1.25,hero=(2,3,4)))
ST.append(strand((-1.3,-1.5,3.35),(-1.95,3.05,2.70),.30,[3.0+.12*i for i in range(8)],1.15))
def edge(a,b,n,t,E=.55): ST.append(strand(a,b,.10,[t+.045*i for i in range(n)],.85,E=E))
for k,x in enumerate((-2.9,-.9,.95)): edge((x+1.9,3.05,rz(x+1.9,3.05)-.02),(x,3.05,rz(x,3.05)-.02),6,3.55+.27*(2-k))
edge((2.75,3.1,rz(2.75,3.1)-.02),(2.75,8.4,rz(2.75,8.4)-.02),11,3.6); edge((-2.95,3.1,rz(-2.95,3.1)-.02),(-2.95,8.4,rz(-2.95,8.4)-.02),11,4.05); edge((2.7,8.45,rz(2.7,8.45)-.02),(-2.9,8.45,rz(-2.9,8.45)-.02),12,4.1); edge((-.1,3.1,rz(-.1,3.1)-.04),(-.1,8.4,rz(-.1,8.4)-.04),10,3.9)
def on(t,t0):
    d=t-t0
    if d<0: return 0
    for a,b in((.05,.9),(.10,.12),(.17,.75),(.22,.25)):
        if d<a: return b
    return 1+.35*math.exp(-(d-.22)*6)
# hero position
A_,B_=Vector(ha),Vector(hb); th=(HI+.5)/nh; HB=A_+(B_-A_)*th+Vector((0,0,-.30*4*th*(1-th))); FC=HB+Vector((0,0,-.047*1.25-.056*1.25))
cam=camera(27); cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=2.0
WIDE=Vector((.80,-2.35,1.60)); LOOKW=Vector((-.08,6,2.18))
def campos(t):
    # macro drift, a long glide back and down, then up and over the parapet to the moon
    a=FC+Vector((-.05,-.215,.012)); a2=FC+Vector((.035,-.205,-.012)); p=vl(a,a2,sm(t/2.7)); tg=FC+Vector((0,0,.012+.006))
    u=sm((t-2.15)/3.1); u=u**1.25
    pos=p.lerp(WIDE,u); pos.z+=.10*math.sin(math.pi*u); tgt=tg.lerp(LOOKW,sm((t-2.3)/2.5)**.9)
    # keep looking along a fixed distance so the turn stays gentle
    v=sm((t-5.35)/1.65); md=pos+MOON.normalized()*8; tgt=tgt.lerp(md,v); w_=sm((t-5.2)/2.1); pos=pos+Vector((-.3,3.6,3.3))*(w_**2)
    fd=lerp((FC-pos).length,6.6,sm((t-2.4)/1.9)); fs=lerp(1.1,4.0,sm((t-2.2)/2.2)); fd=lerp(fd,60,sm((t-5.4)/1.2))
    return pos,tgt,fd,fs,.03*math.sin(t*.9)*(1-u)
for f in range(N+2):
    t=T(f); p,g,fd,fs,ro=campos(t); look(cam,p,g,ro); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f); cam.data.dof.focus_distance=fd; cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.aperture_fstop=fs; cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
    for b in BUL:
        e=on(t,b['t0'])*(1+.03*math.sin(t*11+b['ph'])); b['f'].color=(e,e,e,1); b['f'].keyframe_insert('color',frame=f)
        if b['g']: b['g'].color=(e,e,e,1); b['g'].keyframe_insert('color',frame=f)
        b['h'].name=b['h'].name; b['l'].energy=5.2*e*b['E']; b['l'].keyframe_insert('energy',frame=f)
        if f%4==0: b['h'].rotation_euler=(.05*math.sin(t*1.9+b['ph']),.06*math.sin(t*1.5+b['ph']*2),b['ph']); b['h'].keyframe_insert('rotation_euler',frame=f)
    if f%4==0:
        for q in ST: ax=Vector(q['ax']).normalized(); q.rotation_mode='QUATERNION'; from mathutils import Quaternion; q.rotation_quaternion=Quaternion(ax,.045*math.sin(t*1.25+q['ph'])) if q is not ST[0] else Quaternion(ax,.012*math.sin(t*1.25)); q.keyframe_insert('rotation_quaternion',frame=f)
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45
OUT=A['out']; fr=[int(x) for x in A['f'].split(',')] if ',' in A['f'] or '-' not in A['f'] else list(range(int(A['f'].split('-')[0]),int(A['f'].split('-')[1])+1))
for f in fr:
    fn=f'{OUT}/r{f:04d}.jpg'
    if os.path.exists(fn): continue
    t0=time.time(); s.frame_set(f); s.render.filepath=fn; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t0,1),flush=True)
