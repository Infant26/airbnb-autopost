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
def emis(name,k):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; nt.links.new(a.outputs['Color'],e.inputs[0]); e.inputs[1].default_value=k; nt.links.new(e.outputs[0],o.inputs[0])
    try: m.cycles.emission_sampling='NONE'
    except Exception: pass
    return m
