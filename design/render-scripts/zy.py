import bpy,math,os,random
from mathutils import Vector,Matrix,Euler
from labels import LAB
R=os.path.dirname(os.path.abspath(__file__));S=os.path.dirname(R)
D=bpy.data;C=bpy.context
def lin(h):
    h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles
    c.device='CPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_adaptive_sampling=True;c.adaptive_threshold=.02
    c.max_bounces=10;c.diffuse_bounces=4;c.glossy_bounces=4;c.transmission_bounces=10;c.transparent_max_bounces=24
    c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e:print(e)
    s.world=D.worlds.new('w');s.world.use_nodes=True
    _c.clear();return s
_c={}
def flat(look='None'):
    v=bpy.context.scene.view_settings;v.view_transform='Standard';v.look=look
def world(col='#dfe8ee',st=.6):
    b=bpy.context.scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=lin(col);b.inputs[1].default_value=st
def mat(name,col,rough=.4,trans=0,metal=0,coat=0,sss=0,ior=1.45,shadow=None,vol=None,bump=0):
    if name in _c:return _c[name]
    m=D.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
    p.inputs['Base Color'].default_value=lin(col);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    p.inputs['Transmission Weight'].default_value=trans;p.inputs['IOR'].default_value=ior;p.inputs['Coat Weight'].default_value=coat
    if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(.01,.01,.008)
    o=n['Material Output']
    if shadow:
        t=n.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=lin(shadow);lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader')
        l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);l.new(p.outputs[0],mx.inputs[1]);l.new(t.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0])
    if vol:
        a=n.new('ShaderNodeVolumeAbsorption');a.inputs[0].default_value=lin(vol[0]);a.inputs[1].default_value=vol[1];l.new(a.outputs[0],o.inputs['Volume'])
    if bump:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bump;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.15;b.inputs['Distance'].default_value=.002
        g=n.new('ShaderNodeTexCoord');l.new(g.outputs['Object'],t.inputs['Vector']);l.new(t.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    _c[name]=m;return m
def tex(name,scale=1.,rot=0,tint=None,mix=0,rough=None,bump=.6,bright=1.,sat=1.,coat=0):
    """Box-projected CC0 texture; scale = metres per tile."""
    k=('t',name,scale,rot,tint,mix,rough,bright,sat)
    if k in _c:return _c[k]
    m=D.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/scale,)*3;mp.inputs['Rotation'].default_value=(0,0,rot) if not isinstance(rot,tuple) else rot
    l.new(tc.outputs['Object'],mp.inputs[0])
    def im(s,cs):
        f=f'{S}/assets/t/{name}_{s}.jpg'
        if not os.path.exists(f):return None
        t=n.new('ShaderNodeTexImage');t.image=D.images.load(f,check_existing=True);t.image.colorspace_settings.name=cs;t.projection='BOX';t.projection_blend=.1;l.new(mp.outputs[0],t.inputs[0]);return t
    d=im('Diffuse','sRGB');h=n.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=bright;l.new(d.outputs[0],h.inputs['Color']);out=h.outputs[0]
    if tint:
        x=n.new('ShaderNodeMixRGB');x.inputs[0].default_value=mix;x.inputs[2].default_value=lin(tint);l.new(out,x.inputs[1]);out=x.outputs[0]
    l.new(out,p.inputs['Base Color'])
    r=im('Rough','Non-Color')
    if rough is not None:p.inputs['Roughness'].default_value=rough
    elif r:l.new(r.outputs[0],p.inputs['Roughness'])
    g=im('nor_gl','Non-Color')
    if g:
        # box projection has no consistent tangents, so derive relief from the green channel as height
        b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12*bump;b.inputs['Distance'].default_value=.002;l.new(d.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    p.inputs['Coat Weight'].default_value=coat
    _c[k]=m;return m
def mesh(name,v,f,m=None,smooth=True,uv=None):
    me=D.meshes.new(name);me.from_pydata(v,[],f)
    if uv:
        u=me.uv_layers.new()
        for lp in me.loops:u.data[lp.index].uv=uv[lp.vertex_index]
    me.validate();me.update()
    o=D.objects.new(name,me);bpy.context.collection.objects.link(o)
    if m:me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def chaikin(p,n=3):
    for _ in range(n):
        q=[p[0]]
        for a,b in zip(p,p[1:]):
            q+=[tuple(x*.75+y*.25 for x,y in zip(a,b)),tuple(x*.25+y*.75 for x,y in zip(a,b))]
        p=q+[p[-1]]
    return p
def se(a,b,n,t):
    c,s=math.cos(t),math.sin(t);return a*math.copysign(abs(c)**(2/n),c),b*math.copysign(abs(s)**(2/n),s)
def loft(name,rings,m,seg=72,sm=3,flat=True):
    """rings: (x,z,tilt,a,b,n) in the XZ plane; tilt 0 = pointing up. a=in-plane half width, b = depth half width"""
    r=chaikin(rings,sm) if sm else rings;v=[];f=[]
    for x,z,t,a,b,n in r:
        for i in range(seg):
            u,w=se(a,b,n,2*math.pi*i/seg);v.append((x+u*math.cos(t),w,z-u*math.sin(t)))
    for j in range(len(r)-1):
        for i in range(seg):
            k=(i+1)%seg;f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    f.append(tuple(reversed(range(seg))));f.append(tuple((len(r)-1)*seg+i for i in range(seg)))
    return mesh(name,v,f,m)
def lathe(name,prof,m,seg=96,sm=0):
    return loft(name,[(0,z,0,max(r,1e-5),max(r,1e-5),2) for r,z in prof],m,seg,sm)
def box(name,dim,loc,m,bev=.003,rot=(0,0,0),seg=3):
    x,y,z=(d/2 for d in dim)
    v=[(i*x,j*y,k*z) for k in(-1,1) for j in(-1,1) for i in(-1,1)]
    o=mesh(name,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,False)
    o.location=loc;o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='NONE'
        o.data.polygons.foreach_set('use_smooth',[True]*6);w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def tube(name,pts,r,m,res=24):
    c=D.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=8;c.use_fill_caps=True
    s=c.splines.new('POLY');p=chaikin([tuple(q) for q in pts],4);s.points.add(len(p)-1)
    for a,b in zip(s.points,p):a.co=(*b,1)
    s.use_smooth=True
    o=D.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def group(objs,loc=(0,0,0),rot=0,scale=1):
    e=D.objects.new('g',None);bpy.context.collection.objects.link(e)
    for o in objs:o.parent=e
    e.location=loc;e.rotation_euler=(0,0,rot) if not isinstance(rot,tuple) else rot;e.scale=(scale,)*3;return e
def lab(k,body,z0,z1,width,img=None,off=.00035):
    """Conform a label to the bottle front. body: dense rings."""
    rs=[(z,a,b,n,x) for x,z,t,a,b,n in body]
    def at(z):
        for p,q in zip(rs,rs[1:]):
            if p[0]<=z<=q[0] and q[0]>p[0]:
                f=(z-p[0])/(q[0]-p[0]);return [p[i]*(1-f)+q[i]*f for i in range(5)]
        return rs[-1]
    N,M=60,36;v=[];uv=[];f=[]
    _,a,b,n,_x=at((z0+z1)/2);T=[math.pi+math.pi*i/2000 for i in range(2001)];pts=[se(a,b,n,t) for t in T]
    L=[0]
    for p,q in zip(pts,pts[1:]):L.append(L[-1]+math.dist(p,q))
    mid=L[-1]/2;th=[];j=0
    for i in range(N+1):
        s=mid-width/2+width*i/N
        while L[j+1]<s:j+=1
        th.append(T[j]+(T[j+1]-T[j])*(s-L[j])/(L[j+1]-L[j]))
    cr=.004
    for r in range(M+1):
        z=z0+(z1-z0)*r/M;_,a,b,n,x=at(z)
        for i,t in enumerate(th):
            px,py=se(a,b,n,t);e=1e-3;p1=se(a,b,n,t-e);p2=se(a,b,n,t+e);nx,ny=(p2[1]-p1[1]),-(p2[0]-p1[0]);l=math.hypot(nx,ny) or 1
            v.append((px+x+nx/l*off,py+ny/l*off,z));uv.append((i/N,r/M))
    f=[(r*(N+1)+i,r*(N+1)+i+1,(r+1)*(N+1)+i+1,(r+1)*(N+1)+i) for r in range(M) for i in range(N)]
    nm='label_'+(img or k)
    if nm not in _c:
        m=D.materials.new(nm);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=D.images.load(f'{R}/labels/{img or k}.png');m.node_tree.links.new(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.42;_c[nm]=m
    return mesh(nm,v,f,_c[nm],True,uv)
def cap(x,z,r,h,m,ribs=48):
    """ribbed screw cap"""
    v=[];f=[];seg=ribs*4;pr=[(r*.97,0),(r,.0008),(r,h-.003),(r*.985,h-.0012),(r*.95,h-.0002),(r*.9,h)]
    for j,(q,y) in enumerate(pr):
        for i in range(seg):
            g=q-(.0005 if (i%4)<2 and j in(1,2) else 0);t=2*math.pi*i/seg;v.append((x+g*math.cos(t),g*math.sin(t),z+y))
    for j in range(len(pr)-1):
        for i in range(seg):
            k=(i+1)%seg;f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    f.append(tuple((len(pr)-1)*seg+i for i in range(seg)));return mesh('cap',v,f,m)
def V(z,a,b,n=2,x=0,t=0):return(x,z,t,a,b,n)
def bottle(k,loc=(0,0,0),rot=0,scale=1,label=None):
    white=mat('hdpe','#f1efe6',.32,sss=.15,coat=.15);capw=mat('capw','#f5f3ea',.3,coat=.2);forest=mat('capf','#141c33',.34,coat=.2)
    w,h=LAB[k];o=[]
    if k=='floor':
        p=[V(0,.036,.024,3.2),V(0,.041,.029,3.6),V(.004,.046,.033,3.8),V(.02,.047,.034,3.8),V(.15,.047,.034,3.8),V(.172,.046,.033,3.6),V(.196,.034,.027,2.6),V(.207,.018,.018,2),V(.212,.0155,.0155,2),V(.222,.0155,.0155,2)]
        o=[loft('b',p,mat('b_floor','#ff6a3d',.3,sss=.06,coat=.25)),cap(0,.216,.0185,.03,forest)];b=chaikin(p);o.append(lab(k,b,.026,.026+h,w,label))
    if k=='toilet':
        p=[V(0,.032,.024,2.8),V(0,.037,.028,3),V(.004,.04,.031,3.2),V(.02,.041,.032,3.2),V(.135,.041,.032,3.2),V(.152,.04,.0315,3),(.004,.172,.12,.033,.027,2.5),(.012,.192,.42,.022,.021,2.1),(.023,.21,.72,.0155,.0155,2),(.0345,.222,.85,.0135,.0135,2),(.043,.2295,.85,.0132,.0132,2)]
        t=.85;d=(math.sin(t),math.cos(t));c0=(.040,.2265);q=lambda s,r:(c0[0]+d[0]*s,c0[1]+d[1]*s,t,r,r,2)
        o=[loft('b',p,mat('b_toilet','#3046d9',.28,coat=.3)),loft('c',[q(0,.0155),q(0,.0165),q(.002,.0168),q(.018,.0166),q(.021,.015),q(.023,.0085),q(.036,.0062),q(.04,.0055),q(.0415,.003)],forest,48,2)]
        o.append(lab(k,chaikin(p),.024,.024+h,w,label))
    if k=='dish':
        p=[V(0,.028,.02,2.5),V(0,.034,.025,2.6),V(.004,.0375,.0285,2.7),V(.02,.039,.0295,2.7),V(.07,.0365,.0285,2.7),V(.12,.0375,.029,2.6),V(.145,.036,.0275,2.5),V(.168,.024,.021,2.2),V(.18,.0145,.0145,2),V(.19,.0135,.0135,2),V(.2,.0135,.0135,2)]
        o=[loft('b',p,mat('b_dish','#b7e02c',.28,sss=.06,coat=.3)),
           loft('c',[V(.19,.0165,.0165),V(.19,.0172,.0172),V(.192,.0175,.0175),V(.208,.0172,.0172),V(.211,.0165,.0165),V(.213,.013,.013),V(.2135,.008,.008),V(.222,.0055,.0055),V(.224,.0045,.0045),V(.2245,.001,.001)],forest,64,2)]
        o.append(lab(k,chaikin(p),.022,.022+h,w,label))
    if k=='glass':
        p=[V(0,.028,.026,2.1),V(0,.033,.0305,2.2),V(.004,.0355,.0335,2.2),V(.02,.036,.034,2.2),V(.125,.036,.034,2.2),V(.15,.0335,.032,2.1),V(.172,.02,.02,2),V(.184,.0135,.0135),V(.2,.013,.013)]
        o=[loft('b',p,mat('b_glass','#62bdf0',.28,sss=.06,coat=.3)),cap(0,.188,.0165,.018,forest,36)]
        H=math.pi/2
        # trigger head: nozzle points to -X
        o.append(loft('h1',[V(.205,.0115,.0105,2.4),V(.214,.012,.0105,2.6),V(.226,.0135,.0105,2.8)],forest,48,1))
        hd=[(.027,.232,-H,.006,.0075,2.6),(.026,.232,-H,.009,.0098,2.8),(.015,.2345,-H,.0125,.0112,3),(0,.2365,-H,.0135,.0115,3.2),(-.025,.2385,-H,.0115,.0108,3.2),(-.042,.239,-H,.0098,.0098,3),(-.043,.239,-H,.009,.009,3)]
        o.append(loft('h2',hd,forest,56,2))
        o.append(loft('nz',[(-.042,.239,-H,.0085,.0085,4),(-.043,.239,-H,.0092,.0092,4),(-.054,.239,-H,.0092,.0092,4),(-.0555,.239,-H,.0082,.0082,4)],capw,48,1))
        o.append(loft('tr',[(-.016,.229,math.pi,.0045,.0075,2.6),(-.021,.215,math.pi+.35,.0042,.0078,2.6),(-.027,.2,math.pi+.25,.0038,.0078,2.6),(-.0285,.186,math.pi-.1,.0034,.0074,2.6),(-.031,.178,math.pi+.5,.002,.006,2.4)],forest,40,3))
        o.append(tube('dip',[(0,0,.2),(.001,0,.1),(.006,0,.006)],.0022,mat('dip','#f4f8f6',.2)))
        o.append(lab(k,chaikin(p),.024,.024+h,w,label))
    if k=='hand':
        p=[V(0,.031,.031),V(0,.0365,.0365),V(.003,.039,.039),V(.012,.0395,.0395),V(.118,.0395,.0395),V(.132,.0385,.0385),V(.143,.028,.028),V(.147,.016,.016),V(.156,.0145,.0145)]
        o=[loft('b',p,mat('b_hand','#f286a6',.32,sss=.08,coat=.2)),cap(0,.149,.0172,.017,forest,40)]
        o+=[loft('st',[V(.166,.0085,.0085),V(.17,.0085,.0085),V(.1705,.0045,.0045),V(.196,.0045,.0045)],forest,40,1)]
        H=math.pi/2
        o.append(loft('ph',[(.016,.1995,-H,.0025,.006,2.4),(.0155,.1995,-H,.005,.0105,2.6),(.006,.2,-H,.0062,.0125,2.6),(-.008,.2005,-H,.006,.0115,2.6),(-.026,.2,-H,.0048,.0065,2.4),(-.04,.1985,-H-.25,.0043,.0052,2.2),(-.0475,.193,-H-1.0,.0038,.0046,2.1),(-.049,.1865,-math.pi,.0034,.004,2)],forest,48,3))
        o.append(lab(k,chaikin(p),.022,.022+h,w,label))
    return group(o,loc,rot,scale)
_lib={}
def asset(name,loc,scale=1,rot=0,pick=None,drop=True):
    """Append a Poly Haven (CC0) model; pick = index/name fragment of one variant."""
    if name not in _lib or _lib[name][1]!=len(D.scenes) :
        with D.libraries.load(f'{S}/assets/m/{name}/{name}.blend',link=False) as (a,b):b.objects=[x for x in a.objects]
        obs=[o for o in b.objects if o and o.type=='MESH'];_lib[name]=(obs,len(D.scenes))
    obs=_lib[name][0]
    if pick is not None:
        obs=[o for o in obs if isinstance(pick,str) and pick in o.name] if isinstance(pick,str) else [sorted(obs,key=lambda o:o.name)[pick]]
    new=[]
    for o in obs:
        n=o.copy();n.parent=None
        if pick is not None:n.matrix_world=Matrix.Diagonal((*o.scale,1))
        else:n.matrix_world=o.matrix_world.copy()
        bpy.context.collection.objects.link(n);new.append(n)
    return group(new,loc,rot,scale)
def look(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,t,size,e,col='#ffffff',sy=None,cam=False):
    l=D.lights.new('a','AREA');l.energy=e;l.color=lin(col)[:3];l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=D.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;look(o,t);o.visible_camera=cam;return o
def sun(d,e,col='#ffe9c9',ang=1.):
    l=D.lights.new('s','SUN');l.energy=e;l.color=lin(col)[:3];l.angle=math.radians(ang);o=D.objects.new('s',l);bpy.context.collection.objects.link(o);o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();return o
def camera(loc,t,f=70,fs=None,focus=None,shift=(0,0)):
    c=D.cameras.new('c');c.lens=f;o=D.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=loc;look(o,t);bpy.context.scene.camera=o;c.shift_x,c.shift_y=shift;c.clip_start=.005
    if fs:c.dof.use_dof=True;c.dof.aperture_fstop=fs;c.dof.focus_distance=(Vector(focus or t)-Vector(loc)).length
    return o
def render(name,w,h,spp,q=1.,exp=0):
    s=bpy.context.scene;s.render.resolution_x=int(w*q);s.render.resolution_y=int(h*q);s.cycles.samples=spp;s.view_settings.exposure=exp
    s.render.image_settings.file_format='PNG';s.render.filepath=f'{S}/out/{name}.png'
    import time;t=time.time();bpy.ops.render.render(write_still=True);print('RENDERED',name,round(time.time()-t),'s',flush=True)
