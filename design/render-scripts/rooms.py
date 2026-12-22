import sys
from zy import *
name=sys.argv[1];q=float(sys.argv[2]);spp=int(sys.argv[3]);s=reset();random.seed(4)
oak=lambda **k:tex('oak_veneer_01',1.5,k.pop('rot',0),'#d3b68c',.5,**k)
cer=lambda:mat('cer','#f3f1ea',.18,coat=.4);chrome=lambda:mat('chrome','#e6e6e4',.12,metal=1);brass=lambda:mat('brass','#c4a56c',.25,metal=1)
def plane(name,p,m):return mesh(name,p,[(0,1,2,3)],m,False)
def wall(y,m,x=4,z0=-2,z1=4):return plane('wall',[(-x,y,z0),(x,y,z0),(x,y,z1),(-x,y,z1)],m)
def floor(z,m,x=4,y0=-4,y1=4):return plane('floor',[(-x,y0,z),(x,y0,z),(x,y1,z),(-x,y1,z)],m)
def win(d,at,dist,w,h,nx=2,ny=3,bar=.035,e=4.5,ang=.7,col='#ffe4bd'):
    """sunlight through an (invisible) window so real pane shadows fall on the set"""
    sun(d,e,col,ang);d=Vector(d).normalized();c=Vector(at)-d*dist;rz=math.atan2(d.y,d.x)-math.pi/2;m=mat('blk','#ffffff',.9);B=6;T=.02
    o=[box('g',(B,T,B),((w+B)/2,0,0),m,0),box('g',(B,T,B),(-(w+B)/2,0,0),m,0),box('g',(w,T,B),(0,0,(h+B)/2),m,0),box('g',(w,T,B),(0,0,-(h+B)/2),m,0)]
    o+=[box('g',(bar,T,h),(-w/2+w*i/nx,0,0),m,0) for i in range(1,nx)]+[box('g',(w,T,bar),(0,0,-h/2+h*i/ny),m,0) for i in range(1,ny)]
    for x in o:
        for a in('visible_camera','visible_diffuse','visible_glossy','visible_transmission'):setattr(x,a,False)
    group(o,c,rz);return c
def hide(g):
    for x in g.children:
        for a in('visible_camera','visible_diffuse','visible_glossy','visible_transmission'):setattr(x,a,False)
def pot(loc,r,h,plant,s,rot=0,c='#e9e2d0'):
    bowl(r,h,0,mat('pot'+c,c,.7,bump=40),.005).location=loc;o=lathe('soil',[(r*.95,0),(0,.004)],mat('soil','#2b2118',.95));o.location=(loc[0],loc[1],loc[2]+h*.86);asset(plant[0],(loc[0],loc[1],loc[2]+h*.84),s,rot,plant[1])
def towels(loc,n=3,w=.2,d=.14,h=.032,cols=('#efe9db','#c9d2b8','#e3d5bb'),rot=0):
    o=[]
    for i in range(n):
        m=tex('rough_linen',.12,0,cols[i%len(cols)],.8,.95,2.5)
        for k in(0,1):
            b=box('t',(w-random.random()*.006,d,h/2-.0006),(0,0,h*i+h/4+k*h/2),m,h*.23,seg=5);o.append(b)
        o.append(loft('fold',[(0,0,0,h*.49,.0,2)]*1+[(0,0,0,h*.49,w/2-.003,30)]*1,m,8,0)) if False else None
    return group([x for x in o if x],loc,rot)
def plate(r,z=0,m=None):return lathe('pl',[(0,z+.004),(r*.55,z+.004),(r*.6,z),(r*.64,z),(r*.66,z+.004),(r*.98,z+.017),(r,z+.0185),(r*.985,z+.0195),(r*.66,z+.007),(0,z+.006)],m or cer())
def bowl(r,h,z=0,m=None,t=.004):
    out=[(r*(.42+.58*math.sin(a)**.8),z+.006+(h-.006)*(1-math.cos(a))) for a in [i*math.pi/2/18 for i in range(19)]]
    inn=[(max(x-t,0),y+t*.6) for x,y in reversed(out)]
    return lathe('bowl',[(0,z),(r*.4,z),(r*.42,z+.006)]+out+inn+[(0,z+.006+t)],m or cer())
def tap(m,loc,rot=0,h=.3,r=.011,reach=.16,wallm=False):
    if wallm:o=[tube('tp',[(0,0,0),(0,-reach,0),(0,-reach-.012,-.004),(0,-reach-.014,-.045)],r,m),]+[]
    else:
        o=[tube('tp',[(0,0,0),(0,0,h*.8),(0,-.01,h),(0,-reach*.5,h+.035),(0,-reach*.95,h),(0,-reach,h*.78)],r,m),lathe('tb',[(.021,0),(.022,.002),(.022,.03),(.019,.033),(0,.033)],m),tube('lv',[(.015,0,.02),(.045,0,.03),(.075,0,.05)],.0055,m)]
    return group(o,loc,rot)
def vase(k,loc,s=1,plant=None,ps=1,pr=0,pz=.3):
    asset(k,loc,s)
    if plant:asset(plant[0],(loc[0],loc[1],loc[2]+pz*s),ps,pr,plant[1])
def img(f,w,h,loc,rz=0):
    nm='i_'+f;m=D.materials.new(nm);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=D.images.load(f'{R}/labels/{f}.png');m.node_tree.links.new(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.5
    o=mesh(nm,[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],m,False,[(0,0),(1,0),(1,1),(0,1)]);o.location=loc;o.rotation_euler=(0,0,rz);return o
def carton(loc,rot,w,d,h,front,side,L=-1):
    g=[box('ct',(w,d,h),(0,0,h/2),mat('ctn','#fbfaf5',.5),.0012),img(front,w-.002,h-.003,(0,-d/2-.0003,.0015)),img(side,d-.002,h-.003,(L*(w/2+.0003),0,.0015),L*math.pi/2)]
    return group(g,loc,rot)
def toilet(loc):
    c=cer();g=[loft('bw',[(.2,.1,0,.07,.1,2.6),(.17,.1,0,.12,.12,2.6),(.1,.2,0,.2,.15,2.5),(.02,.31,0,.265,.18,2.4),(0,.37,0,.285,.19,2.4),(0,.385,0,.283,.188,2.4)],c),
      loft('ld',[(0,.388,0,.283,.188,2.4),(0,.39,0,.286,.19,2.4),(0,.41,0,.284,.189,2.4),(0,.415,0,.27,.178,2.4)],c),box('bk',(.1,.34,.3),(.26,0,.25),c,.02)]
    return group(g,loc,math.pi/2)
plaster=lambda c,m=.85:tex('white_plaster_02',1.6,(0,0,0),c,m,.9,1.2)
def five(pos):
    for k,(x,y,r) in pos.items():bottle(k,(x,y,0),r)

if name in('hero','hero_m','og'):
    world('#cfe0ea',.5);wall(.42,plaster('#c9d2b4'));box('con',(6,.9,.05),(0,0,-.025),oak(rot=math.pi/2,bright=1.05),.006)
    d=(.75,.95,-.62);c=win(d,(.1,.42,.3),1.7,.95,1.15,2,3,.03,6.2)
    hide(asset('pachira_aquatica_01',(c.x+.15,c.y+.3,-.75),1,.6,'_c'))
    five({'floor':(.10,.07,.06),'toilet':(.225,.1,.05),'dish':(.325,-.02,0),'glass':(.43,.07,0),'hand':(.525,-.05,-.08)})
    pot((.66,.2,0),.085,.13,('calathea_orbifolia_01','_a'),.95,2.2)
    area((-1.4,-1.2,1.1),(.4,0,.1),1.2,14,'#fff1dd');area((1.5,-1,.5),(.5,0,.1),.8,4)
    if name=='hero':camera((.03,-1.5,.27),(.03,.1,.185),44,7.1,(.32,0,.1));render(name,2400,1350,spp,q,.1)
    else:camera((.34,-1.5,.24),(.34,.1,.135),72,7.1,(.32,0,.1));render(name,1200,1050,spp,q,.1)
if name=='collection':
    world('#b9cfc0',.25);wall(.5,plaster('#153522',.96));box('ledge',(6,.7,.5),(0,.1,-.25),tex('terrazzo_tiles',.9,0,'#f3eee2',.6,.35),.008)
    d=(.6,.8,-.55);c=win(d,(0,.5,.2),1.8,1.5,.85,3,2,.03,5);hide(asset('pachira_aquatica_01',(c.x+.2,c.y+.35,-.6),1,2,'_c'))
    five({'floor':(-.3,.02,.06),'toilet':(-.15,.05,0),'dish':(0,-.02,0),'glass':(.15,.05,0),'hand':(.3,-.01,-.08)})
    area((-1.2,-1.3,1),(0,0,.1),1,34,'#fff1dd');area((1.4,-.8,.7),(0,0,.1),.7,12,'#e9f3e6')
    asset('fern_02',(-.62,.22,0),.55,.4,'_b');asset('calathea_orbifolia_01',(.6,.2,0),.75,1,'_a')
    camera((0,-1.75,.25),(0,0,.125),74,9,(0,0,.1));render(name,2000,1100,spp,q,.15)
if name=='p_floor':
    world('#dde6ea',.55);floor(0,tex('herringbone_parquet',1.9,0,bright=1.25,sat=.85,rough=.28),4,-3,2.3);wall(2.2,plaster('#e6e2d2'));box('sk',(8,.02,.12),(0,2.19,.06),mat('wh','#f6f4ee',.4),.004)
    d=(.8,.75,-.6);c=win(d,(.0,.55,0),2.4,1.5,1.5,2,3,.05,6);asset('modern_arm_chair_01',(.62,1.35,0),1,.5);asset('pachira_aquatica_01',(-.75,1.6,.22),1,0,'_c');lathe('pt',[(0,0),(.14,0),(.17,.28),(.165,.3),(.15,.29),(.14,.24),(0,.24)],mat('pot','#e8e2d3',.7,bump=40)).location=(-.75,1.6,0)
    bottle('floor',(0,0,0),.08);area((-1,-1,1.1),(0,0,.1),.7,24,'#ffeedb');area((.9,-.9,.6),(0,0,.1),.6,7);camera((.02,-1.05,.2),(0,0,.134),80,4);render(name,1200,1500,spp,q,.1)
if name=='p_toilet':
    world('#e4ebe9',.75);floor(0,tex('terrazzo_tiles',1.3,0,'#e9e6da',.3,.3));wall(1.25,tex('long_white_tiles',1.1,0,'#dfe3f2',.55,.15))
    toilet((-.33,.93,.16));box('fl',(.2,.012,.13),(-.33,1.244,.83),mat('fp','#f4f3ee',.25,coat=.3),.006);[box('fb',(w,.01,.1),(x,1.236,.83),mat('fq','#e2e2dc',.2,coat=.3),.004) for w,x in((.11,-.365),(.055,-.278))]
    lathe('tb',[(0,.405),(.235,.405),(.24,.41),(.24,.436),(.235,.441),(0,.441)],oak(rot=0,bright=1.05));bottle('toilet',(-.02,0,.441),0);pot((.5,1.0,.2),.14,.24,('calathea_orbifolia_01','_a'),1.1,.6)
    towels((.125,.07,.441),2,.15,.12,.03,rot=-.3)
    area((-1.2,-.7,1.6),(0,.2,.5),1,22,'#fff3e2');area((1.2,-.3,1.4),(.2,.8,.4),.8,8);sun((.8,.9,-.9),1.6,'#ffe9cc',4)
    camera((.02,-1.0,.64),(.015,0,.557),76,4);render(name,1200,1500,spp,q,.1)
if name=='p_dish':
    world('#dfe8ec',.6);box('ct',(5,.75,.04),(0,.1,-.02),tex('marble_01',1.4,0,'#f2efe8',.45,.2),.004);wall(.47,tex('square_tiled_wall',1.2,0,'#efe9dc',.6,.2))
    d=(.8,.6,-.55);c=win(d,(0,.4,.15),1.6,.8,1.1,2,3,.03,4.6);hide(asset('pachira_aquatica_01',(c.x+.1,c.y+.25,-.7),1,.6,'_c'))
    bottle('dish',(-.035,-.04,0),.05)
    for i in range(6):plate(.095,i*.007).location=(.155,.16,0)
    bowl(.06,.05,.05,mat('sg','#a9b896',.25,coat=.3)).location=(.155,.16,0)
    b=asset('wooden_cutting_board',(-.17,.40,.21),.9,(math.radians(80),math.radians(90),0));tap(brass(),(.02,.36,0),-.5,.24);asset('calathea_orbifolia_01',(-.21,.2,.09),.5,0,'_b');bowl(.05,.09,0,mat('tc','#d9c9ab',.7,bump=40)).location=(-.21,.2,0)
    area((-1,-1,.9),(0,0,.1),.8,9,'#fff3e0');camera((0,-.98,.19),(.005,0,.12),72,5);render(name,1200,1500,spp,q,.1)
if name=='p_glass':
    world('#dcebf2',1.);wh=mat('wh','#f4f2ea',.35);box('sill',(3,.6,.2),(0,0,-.1),oak(rot=math.pi/2,bright=1.1),.004)
    for x in(-.42,.0,.42):box('mu',(.035 if x else .022,.045,1.4),(x+.12,.3,.7),wh,.004)
    for z in(.02,.36,.72):box('mu',(2,.04,.04 if z<.1 else .022),(0,.3,z),wh,.004)
    g=plane('gl',[(-1,.3,0),(1,.3,0),(1,.3,1.4),(-1,.3,1.4)],mat('pane','#ffffff',.02,trans=1,ior=1.02,shadow='#ffffff'))
    m=mat('sky','#eaf4ee',1);m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=lin('#e4f1e6');m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.1;wall(5,m,8,-4,7)
    asset('pachira_aquatica_01',(-.5,1.6,-.75),1.1,0,'_d');asset('pachira_aquatica_01',(.75,1.5,-.6),1.1,2,'_c');asset('potted_plant_01',(.1,2.0,-.9),1,1)
    sun((-.5,-.8,-.75),3.6,'#fff0d2',1.5);bottle('glass',(0,0,0),-.05);towels((.17,.1,0),1,.15,.11,.025,('#dfe6d2',),.3)
    area((-.8,-1,.7),(0,0,.1),.8,10,'#fff8ec');area((.9,-.8,.5),(0,0,.1),.5,3.5);camera((.0,-1.02,.2),(.012,0,.128),76,4.5);render(name,1200,1500,spp,q,.0)
if name=='p_hand':
    world('#e6e9e4',.6);box('ct',(4,.6,.05),(0,.05,-.025),tex('terrazzo_tiles',1.0,0,'#ece4d3',.55,.3),.006);wall(.36,tex('long_white_tiles',1.0,0,'#f3d9d3',.7,.2))
    d=(.8,.65,-.5);c=win(d,(0,.35,.15),1.5,.75,.95,2,3,.03,4.8);hide(asset('pachira_aquatica_01',(c.x+.1,c.y+.25,-.7),1,2.6,'_c'))
    bottle('hand',(-.06,-.05,0),-.02);bowl(.17,.11,0,mat('st','#f0ece1',.45,bump=60),.008).location=(.21,.12,0);tap(brass(),(.2,.36,.21),0,reach=.2,wallm=True);lathe('rs',[(.028,0),(.028,.006),(0,.006)],brass()).rotation_euler=(math.pi/2,0,0);bpy.context.collection.objects[-1].location=(.2,.36,.21)
    towels((-.22,.16,0),3,.17,.13,.03);area((-1,-1,.9),(0,0,.1),.8,9,'#fff3e0');camera((-.02,-.95,.18),(-.01,0,.105),76,5);render(name,1200,1500,spp,q,.1)
if name=='interior':
    world('#dbe6ea',.7);floor(0,tex('herringbone_parquet',1.9,0,bright=1.25,sat=.85,rough=.3),5,-3,2);wall(2,plaster('#ecdcc2'),5,0,3.4);box('sk',(10,.02,.14),(0,1.99,.07),mat('wh','#f6f4ee',.4),.004)
    d=(.85,.7,-.62);win(d,(-.1,2,1.15),3,1.5,1.9,2,3,.05,6.5)
    asset('modern_arm_chair_01',(.95,1.0,0),1,-.45+math.pi*0);lathe('pt',[(0,0),(.17,0),(.21,.34),(.205,.36),(.19,.35),(.18,.3),(0,.3)],mat('pot','#efe9da',.7,bump=40)).location=(1.75,1.5,0);asset('pachira_aquatica_01',(1.75,1.5,.28),1,0,'_d')
    box('bt',(1.15,.36,.04),(-.75,1.65,.46),oak(rot=0,bright=1.05),.005);[box('lg',(.04,.3,.44),(x,1.65,.22),oak(rot=0),.004) for x in(-1.25,-.25)]
    vase('ceramic_vase_01',(-1.08,1.65,.48),.8,None);asset('anthurium_botany_01',(-.95,1.6,0),.01,0,'_a');bottle('floor',(-.5,1.6,.48),.1);bottle('glass',(-.36,1.62,.48),0);asset('wicker_basket_01',(-.75,1.62,0),1.35)
    camera((-.25,-1.7,.95),(-.28,1.6,.66),62);area((-3,-2,2.4),(0,1,.5),2,60,'#fff1dd');render(name,1800,1200,spp,q,.4)
if name=='kitchen':
    world('#dde6ea',.6);cab=mat('cab','#24365e',.45);box('ct',(6,.66,.04),(0,0,-.02),tex('marble_01',1.6,0,'#f2efe8',.45,.2),.004);wall(.33,tex('square_tiled_wall',1.3,0,'#eeece0',.6,.2))
    for i in range(-4,5):box('dr',(.492,.02,.7),(i*.5,-.3,-.4),cab,.004);tube('hd',[(i*.5+.2,-.325,-.1),(i*.5+.2,-.325,-.24)],.005,brass())
    box('sh',(1.7,.2,.03),(.35,.23,.5),oak(rot=0),.004)
    for i in range(7):plate(.1,i*.007+.515).location=(-.1,.21,0)
    for i,x in enumerate((.16,.31)):bowl(.06,.055,.515,mat('sg'+str(i),('#a9b896','#e8dcc4')[i],.25,coat=.3)).location=(x,.21,0)
    vase('ceramic_vase_04',(.62,.22,.515),.55);pot((.98,.22,.515),.06,.08,('calathea_orbifolia_01','_b'),.55,.4)
    d=(.8,.62,-.6);win(d,(0,.33,.25),2.2,1.5,1.1,3,2,.035,5.2)
    bottle('dish',(.12,-.08,0),.05);bottle('hand',(.26,-.04,0),-.1);tap(brass(),(-.22,.22,0),0,.28);cb=box('cut',(.5,.36,.2),(-.22,-.03,-.02),cer(),0);cb.hide_render=True;ct=D.objects['ct'];bo=ct.modifiers.new('x','BOOLEAN');bo.object=cb;bo.operation='DIFFERENCE'
    ss=cer();[box('sn',dm,lc,ss,.002) for dm,lc in(((.52,.38,.01),(-.22,-.03,-.2)),((.52,.01,.17),(-.22,.155,-.12)),((.01,.38,.17),(-.475,-.03,-.12)),((.01,.38,.17),(.035,-.03,-.12)),((.52,.01,.17),(-.22,-.215,-.12)))]
    asset('wooden_cutting_board',(.62,.27,.2),.95,(math.radians(80),math.radians(90),0));bowl(.12,.08,0,mat('tc','#d9c9ab',.6,bump=40)).location=(.48,.05,0);asset('calathea_orbifolia_01',(-.72,.1,.12),.8,0,'_a');bowl(.09,.14,0,mat('tc2','#e9e2d0',.7,bump=40)).location=(-.72,.1,0)
    area((-1.6,-1.6,1.3),(0,0,.1),1.4,26,'#fff3e0');camera((.12,-2.0,.5),(.12,0,.2),46,8,(.15,0,.1));render(name,1500,1200,spp,q,.1)
if name=='bathroom':
    world('#e4e9e6',.65);floor(-.85,tex('terrazzo_tiles',1.3,0,'#e9e6da',.3,.3));wall(.3,tex('long_white_tiles',1.2,0,'#f0cdb9',.6,.2))
    box('van',(1.5,.5,.05),(0,.04,-.025),tex('terrazzo_tiles',1.0,0,'#efe9da',.6,.3),.005);box('vb',(1.4,.46,.3),(0,.05,-.2),oak(rot=0,bright=1.05),.004)
    cyl=lathe('mr',[(.29,0),(.29,.02),(.285,.022),(0,.022)],mat('mirror','#f4f6f4',.02,metal=1));cyl.rotation_euler=(math.pi/2,0,0);cyl.location=(-.12,.3,.55);fr=lathe('mf',[(.285,0),(.305,0),(.307,.003),(.307,.028),(.303,.031),(.29,.031),(.286,.028),(.285,.0)],brass());fr.rotation_euler=(math.pi/2,0,0);fr.location=(-.12,.3,.55)
    bowl(.2,.12,0,mat('st','#f2eee4',.4,bump=60),.009).location=(-.12,.06,0);tap(brass(),(-.12,.3,.2),0,reach=.2,wallm=True)
    bottle('hand',(.17,-.04,0),-.05);bottle('toilet',(.31,.03,0),0);towels((.54,.06,0),4,.22,.17,.036);bowl(.075,.12,0,mat('tc2','#e9e2d0',.7,bump=40)).location=(-.55,.08,0);asset('calathea_orbifolia_01',(-.55,.08,.1),.75,1,'_a')
    asset('pachira_aquatica_01',(-.9,-1.7,-.4),1,0,'_d');plane('bw',[(-5,-4,-1),(5,-4,-1),(5,-4,4),(-5,-4,4)],plaster('#ebe6d8'))
    d=(.8,.65,-.5);win(d,(.1,.3,.35),2.0,1.2,1.2,2,3,.035,4.6);area((-1.5,-1.5,1.3),(0,0,.1),1.3,24,'#fff3e0');camera((.04,-2.0,.4),(.04,0,.22),44,8,(.2,0,.1));render(name,1500,1200,spp,q,.1)
if name=='botanical':
    world('#cfe2d2',.35);floor(-.05,mat('soil','#0c1a10',.9))
    ks=[('calathea_orbifolia_01','_a',1.15),('anthurium_botany_01','_b',.7),('fern_02','_b',.7),('calathea_orbifolia_01','_b',1.3),('anthurium_botany_01','_a',.62),('fern_02','_c',.8)]
    for i in range(46):
        k=ks[i%6];asset(k[0],(random.uniform(-.95,.95),random.uniform(-.65,.65),random.uniform(-.12,.02)),k[2]*random.uniform(.85,1.2),(random.uniform(-.3,.3),random.uniform(-.3,.3),random.random()*6.3),k[1])
    cam=camera((0,-.35,1.75),(0,0,.15),52,5,(0,0,.3));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    wd=mat('dew','#ffffff',.0,trans=1,ior=1.33,shadow='#f4fff4');base=loft('dw',[(0,-.2,0,.8,.8,2),(0,.1,0,1,1,2),(0,.45,0,.8,.8,2),(0,.62,0,.4,.4,2),(0,.65,0,.02,.02,2)],wd,20,2);base.location=(0,0,-5);n=0
    for i in range(900):
        t=Vector((random.uniform(-.8,.8),random.uniform(-.55,.55),.2));o=cam.location;ok,h,nr,_,ob,_=s.ray_cast(dg,o,(t-o).normalized())
        if ok and h.z>.14:
            if nr.dot(o-h)<0:nr=-nr
            if nr.z<.55 or not ob.name.startswith('calathea'):continue
            c=base.copy();bpy.context.collection.objects.link(c);c.location=h;c.rotation_euler=nr.to_track_quat('Z','Y').to_euler();c.scale=(random.uniform(.0012,.0012+.0045*random.random()**2),)*3;n+=1
    print('dew',n);sun((.35,.75,-.6),4.6,'#ffeccb',2);area((-1,.8,1.5),(0,0,.2),1,20,'#e6f5e6');render(name,1800,1200,spp,q,.35)
if name=='water':
    world('#dceee6',.8);N=420;v=[];f=[];src=[(.1,.12,1),(-.55,.5,.5),(.7,-.35,.45)]
    for j in range(N+1):
        for i in range(N+1):
            x=-1.4+2.8*i/N;y=-.9+2.2*j/N;z=0
            for a,b,w in src:r=math.hypot(x-a,y-b);z+=w*.0075*math.cos(r*62)*math.exp(-r*3.4)
            z+=.002*math.sin(x*7+y*4)+.0015*math.sin(y*11-x*3);v.append((x,y,z))
    f=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)]
    mesh('wt',v,f,mat('water','#e6f5ee',.015,trans=1,ior=1.33,shadow='#e8f6ee'));floor(-.16,tex('terrazzo_tiles',1.4,0,'#a9c9b0',.8,.5),4)
    w=mat('drop','#f2fbf6',.0,trans=1,ior=1.33,shadow='#ffffff')
    for x,y,z,r in((.1,.12,.17,.021),(.102,.118,.098,.011),(.1,.12,.062,.006)):loft('dr',[(0,-r,0,.001,.001,2)]+[(0,-r*math.cos(a),0,r*math.sin(a),r*math.sin(a),2) for a in[i*math.pi/16 for i in range(1,16)]]+[(0,r,0,.001,.001,2)],w,40,0).location=(x,y,z)
    for p,k,sc,r in(((-.6,.22,.0),'_a',1.0,(.1,.1,1)),):asset('calathea_orbifolia_01',(p[0],p[1],-.08),sc,r,k)
    sun((.35,-.6,-.6),3.5,'#fff0d0',1.2);area((0,2.4,1.4),(0,0,0),2.2,42,'#eefaf0',.9);area((-1.5,-.6,1),(0,0,0),1,10);camera((.02,-1.3,.52),(.02,.12,.03),50,5,(.1,.12,.1));render(name,1800,1000,spp,q,.0)
if name in('pack','pack_ad','partner'):
    world('#e8e6dc',.6);bg={'pack':'#e9dfc9','pack_ad':'#e4d7bd','partner':'#dfe5cf'}[name];m=plaster(bg,.95);floor(0,m,4,-3,.7);wall(.6,m)
    d=(.75,.8,-.65);c=win(d,(0,.4,.1),1.7,.9,1.1,2,2,.03,4.6);hide(asset('pachira_aquatica_01',(c.x+.2,c.y+.3,-.7),1,.6,'_c'))
    area((-1.1,-1.2,1.1),(0,0,.1),1,14,'#fff3e0');area((1.2,-.7,.7),(0,0,.1),.8,6)
    if name=='pack':
        carton((-.11,.08,0),.55,.14,.085,.27,'carton','ad_side');bottle('floor',(.085,-.03,0),-.08);bottle('hand',(.2,.03,0),-.1);camera((.03,-1.3,.27),(.015,0,.128),84,7)
        render(name,1500,1200,spp,q,.1)
    if name=='pack_ad':
        carton((0,.04,0),.95,.14,.085,.27,'carton','ad_side');asset('fern_02',(-.36,.3,0),.5,1,'_a');camera((.02,-1.05,.3),(0.0,0,.133),84,8);render(name,1200,1500,spp,q,.1)
    if name=='partner':
        bottle('floor',(-.17,.03,0),.1,label='ad_label');bottle('dish',(-.02,-.04,0),0,label='ad_label2');bottle('hand',(.12,.02,0),-.1,label='ad_label3');carton((.265,.09,0),.6,.12,.085,.2,'carton2','ad_side');camera((.04,-1.4,.26),(.04,0,.115),76,8);render(name,1600,1100,spp,q,.1)
