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
