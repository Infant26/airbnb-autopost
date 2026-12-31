import bpy, math, random, sys, os, time
import numpy as np
from mathutils import Vector, Matrix
def reset(w=1080,h=1920,pct=67,spp=32,exposure=0.0,look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('cycles')
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=(d.type=='METAL')
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='GPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=0.04
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    try: c.denoising_use_gpu=bool(int(os.environ.get('DG','1')))
    except Exception: pass
    c.max_bounces=8; c.transmission_bounces=8; c.glossy_bounces=4; c.diffuse_bounces=2; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6
    r=s.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=pct; r.fps=30; r.use_persistent_data=bool(int(os.environ.get('PD','0')))
    r.image_settings.file_format='JPEG'; r.image_settings.quality=96
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look=look
    except Exception as e: print('look',e)
    s.view_settings.exposure=exposure
    return s
def mat(name,color=(.8,.8,.8),rough=.5,metal=0,trans=0,ior=1.45,emit=None,es=0,coat=0,bump=None,alpha=1):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Base Color'].default_value=(*color,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Coat Weight'].default_value=coat; I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=(*emit,1); I['Emission Strength'].default_value=es
    if bump:
        scale,strength,dist=bump; t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=6
        bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=strength; bu.inputs['Distance'].default_value=dist
        co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],t.inputs['Vector']); nt.links.new(t.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs['Normal'],I['Normal'])
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mesh(name,v,f,m=None,smooth=False,parent=None,loc=(0,0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(int(j) for j in x) for x in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if m: me.materials.append(m)
    o=bpy.data.objects.new(name,me); o.location=loc; bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def inst(o,loc,rot=(0,0,0),sc=1,parent=None):
    n=bpy.data.objects.new(o.name+'_i',o.data); n.location=loc; n.rotation_euler=rot; n.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc
    bpy.context.scene.collection.objects.link(n)
    if parent: n.parent=parent
    for md in o.modifiers:
        q=n.modifiers.new(md.name,md.type)
        if md.type=='BEVEL': q.width=md.width; q.segments=md.segments
    return n
def box(name,size,loc,m,bev=0.006,rot=(0,0,0),parent=None):
    x,y,z=[a/2 for a in size]; v=[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,v,f,m,parent=parent,loc=loc); o.rotation_euler=rot
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def lathe(name,prof,m,n=48,parent=None,loc=(0,0,0)):
    v=[];f=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    return mesh(name,v,f,m,True,parent,loc)
def tube(name,pts,r,m,parent=None,res=4,cyc=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=cyc; cu.bevel_depth=r; cu.bevel_resolution=res; cu.materials.append(m)
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def spline(P,n):
    P=[Vector(p) for p in P]; out=[]
    Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    for i in range(1,len(Q)-2):
        for k in range(n):
            t=k/n; a,b,c,d=Q[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[-1]); return out
def light(kind,loc,energy,color=(1,1,1),size=.1,rot=(0,0,0)):
    l=bpy.data.lights.new(kind,kind); l.energy=energy; l.color=color
    if kind=='POINT': l.shadow_soft_size=size
    elif kind=='SUN': l.angle=size
    elif kind=='AREA': l.size=size
    o=bpy.data.objects.new(kind,l); o.location=loc; o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); return o
def camera(lens=35):
    c=bpy.data.cameras.new('cam'); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens; c.clip_start=.005; c.clip_end=5000
    o=bpy.data.objects.new('cam',c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; o.rotation_mode='QUATERNION'; return o
def look(cam,pos,tgt,roll=0):
    pos=Vector(pos); cam.location=pos; q=(Vector(tgt)-pos).to_track_quat('-Z','Y')
    from mathutils import Quaternion
    cam.rotation_quaternion=q@Quaternion((0,0,1),roll)
def sm(x): x=max(0,min(1,x)); return x*x*x*(x*(6*x-15)+10)
def lerp(a,b,t): return a+(b-a)*t
def vl(a,b,t): return Vector(a).lerp(Vector(b),t)
def args():
    a=sys.argv[sys.argv.index('--')+1:]; d={}
    for x in a: k,v=x.split('='); d[k]=v
    return d
