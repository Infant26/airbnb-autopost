# filter coffee on the terrace bench at sunrise. macro on the coffee, rises back to the terrace. f 0-200 (t from 0)
import sys; D_=__file__.rsplit('/',1)[0]; sys.path.insert(0,D_)
from common import *
A=args(); R_=open(D_+'/../../midnight-rooftop/blender/roof.py').read()
pct=int(A.get('pct',75)); spp=int(A.get('spp',36)); s=reset(pct=pct,spp=spp,exposure=float(A.get('ev',0.05)))
rnd=random.Random(7)
# the real-terrace model from the last reel: everything up to the night sky
exec(R_[R_.index('# ---- materials'):R_.index('# ---- sky, stars, moon')])
for m in W: next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=0; bsdf(m).inputs['Base Color'].default_value=(.02,.025,.03,1)
for o in s.objects:
    if o.location.y>12: o.visible_shadow=False
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
SUN=Vector((-.70,1,.50)).normalized()
co=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Generated'],sx.inputs[0]); cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=0; e[0].color=(1.0,.50,.24,1); e[1].position=1; e[1].color=(.10,.20,.42,1)
for p,c in ((.12,(.95,.56,.36)),(.30,(.52,.46,.50)),(.55,(.22,.32,.52))): q=e.new(p); q.color=(*c,1)
nt.links.new(sx.outputs[2],cr.inputs[0]); dp=nt.nodes.new('ShaderNodeVectorMath'); dp.operation='DOT_PRODUCT'; dp.inputs[1].default_value=SUN; nt.links.new(co.outputs['Generated'],dp.inputs[0]); pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=60; mxm=nt.nodes.new('ShaderNodeMath'); mxm.operation='MAXIMUM'; mxm.inputs[1].default_value=0; nt.links.new(dp.outputs['Value'],mxm.inputs[0]); nt.links.new(mxm.outputs[0],pw.inputs[0]); ad=nt.nodes.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[7].default_value=(2.4,1.2,.42,1); nt.links.new(pw.outputs[0],ad.inputs[0]); nt.links.new(cr.outputs[0],ad.inputs[6]); nt.links.new(ad.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.0
light('SUN',(0,0,50),3.7,(1,.68,.40),.012,(-SUN).to_track_quat('-Z','Y').to_euler())
# ---- steel tumbler and dabarah on the bench (bench top z=.483, centre -.1,4.9)
C=Vector((-.18,4.86,.484)); K=1.0
steel=mat('steel',(.78,.77,.75),.16,1); nt=steel.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,3,900); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.2; nz.inputs['Detail'].default_value=3; nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],nz.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.09; mr.inputs['To Max'].default_value=.30; nt.links.new(nz.outputs[0],mr.inputs['Value']); nt.links.new(mr.outputs[0],bsdf(steel).inputs['Roughness'])
def prof(P,th): return P+[(max(1e-4,r-th),z+(th if i==0 else 0)) for i,(r,z) in reversed(list(enumerate(P)))]
def smooth(P,n=6): return [(max(1e-4,q.x),q.y) for q in [Vector((a.x,a.y)) for a in spline([(r,z,0) for r,z in P],n)]]
dab=lathe('dab',prof([(1e-4,0),(.030,0),(.0345,.0015)]+smooth([(.036,.004),(.0415,.016),(.0435,.030),(.0440,.036)])+[(.0465,.0372),(.0500,.0378),(.0506,.0386),(.0500,.0394),(.0465,.0388)],.0009),steel,96,loc=C)
T0=C+Vector((0,0,.0012)); HT=.088
tum=lathe('tum',prof([(1e-4,0),(.0225,0),(.0240,.0012)]+smooth([(.0244,.003),(.0262,.030),(.0285,.060),(.0304,.0835)])+[(.0322,.0858),(.0344,.0872),(.0350,.0882),(.0343,.0891),(.0322,.0884),(.0308,.0872)],.0009),steel,96,loc=T0)
# coffee surface with froth, ripples from one drop
cof=mat('cof',(.16,.055,.018),.10,coat=.6); nt=cof.node_tree; b=bsdf(cof); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='fr'; tc=nt.nodes.new('ShaderNodeTexCoord'); vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=1700; nt.links.new(tc.outputs['Object'],vo.inputs['Vector']); n1=nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=75; n1.inputs['Detail'].default_value=8; n1.inputs['Distortion'].default_value=1.4; nt.links.new(tc.outputs['Object'],n1.inputs['Vector']); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[0].color=(.27,.142,.072,1); r.color_ramp.elements[1].position=.66; r.color_ramp.elements[1].color=(.43,.265,.155,1); nt.links.new(n1.outputs[0],r.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[7].default_value=(.78,.58,.38,1); nt.links.new(at.outputs['Fac'],mx.inputs[0]); nt.links.new(r.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.00035; nt.links.new(vo.outputs[0],bu.inputs['Height']); nt.links.new(at.outputs['Fac'],bu.inputs['Strength']); nt.links.new(bu.outputs[0],b.inputs['Normal']); rr=nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=.05; rr.inputs['To Max'].default_value=.42; nt.links.new(at.outputs['Fac'],rr.inputs['Value']); nt.links.new(rr.outputs[0],b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=0
RC=.0297; ZC=.0800; nr,na=90,160; rr_=np.linspace(1e-5,RC,nr); aa=np.arange(na)*2*np.pi/na; GX=(rr_[:,None]*np.cos(aa)).ravel(); GY=(rr_[:,None]*np.sin(aa)).ravel(); GR=np.repeat(rr_,na); FF=[(j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i) for j in range(nr-1) for i in range(na)]
cs=mesh('coffee',np.stack([GX,GY,GX*0],1).tolist(),FF,cof,True,loc=T0+Vector((0,0,ZC))); fa=cs.data.attributes.new('fr','FLOAT','POINT'); an=np.arctan2(GY,GX); lim=RC-(.0032+.0016*np.sin(an*3+1)+.0010*np.sin(an*7+2)+.0006*np.sin(an*17)); fa.data.foreach_set('value',np.clip((GR-lim)/.0012,0,1).astype(np.float32))
bub=mat('bub',(.74,.52,.32),.12,coat=.5)
for i in range(260):
    a=rnd.random()*6.283; q=RC-abs(rnd.gauss(0,.0010))-.0004; rb=rnd.uniform(.00015,.00042); bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=8,radius=rb,location=T0+Vector((q*math.cos(a),q*math.sin(a),ZC-.0002))) if i==0 else None
    if i==0: B0=bpy.context.object; B0.data.materials.append(bub); B0.data.polygons.foreach_set('use_smooth',[True]*len(B0.data.polygons)); r0=rb
    else: inst(B0,T0+Vector((q*math.cos(a),q*math.sin(a),ZC-rb*.45)),(0,0,0),rb/r0)
def coffee(t):
    z=np.zeros_like(GR)
    for t0,x,y,a in ((-.12,0,0,1.),(1.25,.006,-.004,.25)):
        q=t-t0
        if q<=0: continue
        d=np.hypot(GX-x,GY-y); fr=.034*q; z+=a*.00036*math.exp(-q*1.35)*np.cos((d-fr)*1150)*np.exp(-((d-fr)/(.006+.006*q))**2)*np.clip((RC-GR)/.004,0,1)
    v=np.stack([GX,GY,z],1); cs.data.attributes['position'].data.foreach_set('vector',v.astype(np.float32).ravel()); cs.data.update()
# a few fallen bougainvillea bracts beside it, like the plant on the house front
br=leafm('brc',(.55,.02,.20)); 
def bract(x,y,ro,sc):
    v=[];f=[]
    for k in range(9): u=k/8; w_=.0115*math.sin(math.pi*min(1,u*.86+.07))**.8; z=.004*math.sin(u*2.6)+.0012; v+=[(u*.034-.017,-w_,z+w_*.35),(u*.034-.017,0,z),(u*.034-.017,w_,z+w_*.3)]
    for k in range(8): a=k*3; f+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    o=mesh('br',v,f,br,True,loc=C+Vector((x,y,.001))); o.rotation_euler=(rnd.uniform(-.15,.15),rnd.uniform(-.1,.1),ro); o.scale=(sc,)*3
for x,y,ro,sc in ((.085,-.055,.6,1),(.105,-.030,2.3,.9),(.078,-.022,4.0,.85),(-.095,-.075,1.2,.95),(.16,.02,.2,1)): bract(x,y,ro,sc)
cam=camera(50); cam.data.dof.use_dof=True; cam.data.dof.aperture_blades=0
TOP=T0+Vector((0,0,ZC))
def pose(t):
    u=sm((t+.35)/3.1); e=max(0,t-2.2)*.006
    p=TOP+vl((.012,-.062,.100),(.150,-.37,.070),u)+Vector((e,-e*1.2,e*.4)); p.z+=.030*math.sin(math.pi*u); g=TOP+vl((0,.001,0),(-.030,.10,.118),u); v=sm((t-3.2)/1.5)
    fd=(TOP+Vector((0,-.018,0))-p).length; fd=lerp(fd,1.9,v); return p,g,fd,lerp(5.6,4.0,u),.02*math.sin(t*.8)
for f in range(-1,220):
    p,g,fd,fs,ro=pose(max(0,f)/30); look(cam,p,g,ro); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f); cam.data.dof.focus_distance=fd; cam.data.dof.aperture_fstop=fs; cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
for f in range(-1,220): cam.data.lens=lerp(50,31,sm((f/30+.35)/3.1)); cam.data.keyframe_insert('lens',frame=f)
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.4
from bpy_extras.object_utils import world_to_camera_view as wv
import json
trk={}
for f in range(0,220): s.frame_set(f); a=[wv(s,cam,TOP+Vector(q)) for q in ((0,0,0),(RC,0,0),(0,0,.1))]; trk[f]=[[q.x*1080,(1-q.y)*1920] for q in a]
json.dump(trk,open(A['out']+'/track.json','w'))
OUT=A['out']; fr=[int(x) for x in A['f'].split(',')] if '-' not in A['f'] else list(range(int(A['f'].split('-')[0]),int(A['f'].split('-')[1])+1,int(A.get('step',1))))
for f in fr:
    fn=f'{OUT}/c{f:04d}.jpg'
    if os.path.exists(fn): continue
    tt=time.time(); s.frame_set(f); coffee(f/30); s.render.filepath=fn; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-tt,1),flush=True)
