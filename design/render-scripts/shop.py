# Studio pictures for the shop: python shop.py SCENE QUALITY SAMPLES
import sys
from zy import *
from labels import COL
name=sys.argv[1];q=float(sys.argv[2]);spp=int(sys.argv[3]);s=reset();random.seed(4);flat()
K=['floor','toilet','dish','glass','hand'];HT={'floor':.246,'toilet':.262,'dish':.225,'glass':.25,'hand':.206}
TINT={'floor':'#ffb691','toilet':'#a9b7ff','dish':'#dff08f','glass':'#b4e0fa','hand':'#ffc3d1'}
def cove(c,x=3,y=.55,r=.25,z=0,w=None):
    pr=[(-3,z)]+[(y-r+r*math.sin(a),z+r-r*math.cos(a)) for a in [i*math.pi/2/24 for i in range(25)]]+[(y,3)]
    x0,x1=w or(-x,x);v=[p for yy,zz in pr for p in((x0,yy,zz),(x1,yy,zz))];return mesh('cove',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)],mat('bg'+c,c,.9))
def light(e=1.9,amb=.42,d=(.72,.8,-.72),ang=1.2):
    world('#ffffff',amb);sun(d,e,'#fff4e4',ang);area((-.9,-1.1,.8),(0,0,.12),.7,3.4,'#ffffff');area((1.1,-.6,.5),(0,0,.12),.3,2.5,'#ffffff',.9)
if name.startswith('st_'):
    k=name[3:];cove(TINT[k]);light();bottle(k,(0,0,0),.12 if k!='toilet' else .05)
    camera((0,-1.7,.22),(.012 if k!='toilet' else .02,0,HT[k]*.5),134 if k!='hand' else 148);render(name,1200,1500,spp,q)
if name.startswith('cut_'):
    k=name[4:];s.render.film_transparent=True;light(1.7,.5);bottle(k,(0,0,0),0)
    c=camera((0,-3,.16),(0,0,.134),232);render(name,700,1400,spp,q)
if name.startswith('det_'):
    k=name[4:];cove(TINT[k]);light();bottle(k,(0,0,0),-.35);h=HT[k]
    camera((-.16,-.62,h+.06),(.004,0,h*.6),88,5,(0,-.03,h*.62));render(name,1200,1500,spp,q)
if name in('line','line_m'):
    P=.215 if name=='line' else .118;light(1.9,.42,(.6,.8,-.8))
    for i,k in enumerate(K):
        x=(i-2)*P;cove(TINT[k],w=((-3 if i==0 else x-P/2),(3 if i==4 else x+P/2)));bottle(k,(x+(-.012 if k=='toilet' else .008 if k=='hand' else 0),0,0),.04)
    if name=='line':camera((0,-3.4,.3),(0,0,.142),115);render(name,2400,1000,spp,q)
    else:camera((0,-3.4,.3),(0,0,.128),212);render(name,1080,900,spp,q)
def crate(loc=(0,0,0),w=.42,d=.2,h=.11,rot=0):
    m=mat('craft','#c99a66',.8,bump=90);t=.005
    return group([box('c',(w,t,h),(0,-d/2,h/2),m,.001),box('c',(w,t,h),(0,d/2,h/2),m,.001),box('c',(t,d,h),(-w/2,0,h/2),m,.001),box('c',(t,d,h),(w/2,0,h/2),m,.001),box('c',(w,d,t),(0,0,t/2),m,.001)],loc,rot)
if name=='crate':
    cove('#cdf24b');light();crate(rot=.16,h=.072)
    g=[bottle(k,p,r) for k,p,r in(('floor',(-.15,.02,.006),-.1),('glass',(-.068,.05,.006),-.1),('dish',(-.03,-.04,.006),-.15),('toilet',(.062,.045,.006),-.1),('hand',(.145,-.02,.006),-.2))]
    e=D.objects.new('e',None);bpy.context.collection.objects.link(e)
    for o in g:o.parent=e
    e.rotation_euler=(0,0,.16);camera((0,-1.9,.42),(.0,0,.115),118);render(name,1600,1200,spp,q)
if name=='pouch':
    cove('#cfc6f5');light();W,H=.15,.2;M=64;N=60;v=[];uv=[];f=[]
    m=D.materials.new('pch');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=D.images.load(f'{R}/labels/pouch.png');m.node_tree.links.new(t.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.36;p.inputs['Coat Weight'].default_value=.2
    back=mat('pbk','#f286a6',.36,coat=.2)
    for sg in(-1,1):
        v=[];uv=[];f=[]
        for j in range(N+1):
            for i in range(M+1):
                a=i/M*2-1;b=j/N;th=(1-abs(a)**3.2)*(.034*(1-b)**.75+.004)*(1 if b<.93 else .12)
                th*=1+.04*math.sin(a*9+b*5)+.03*math.sin(b*17+a*3)
                if abs(a)>.95:th=.0006
                v.append((a*W/2*(1-.02*math.sin(b*math.pi)),sg*th,b*H+(.006*(1-a*a) if j==0 else 0)*0));uv.append((i/M,b))
        f=[(j*(M+1)+i,j*(M+1)+i+1,(j+1)*(M+1)+i+1,(j+1)*(M+1)+i) for j in range(N) for i in range(M)]
        mesh('p',v,f,m if sg<0 else back,True,uv)
    g=[o for o in bpy.context.collection.objects if o.name.startswith('p') and o.type=='MESH'];g.append(cap(.052,H-.004,.0125,.02,mat('capf','#141c33',.34),36));group(g,(.085,.0,0),-.16)
    bottle('hand',(-.07,-.01,0),.15);camera((0,-1.9,.3),(.02,0,.1),140);render(name,1400,1200,spp,q)
if name=='bulk':
    cove('#24365e',y=1.6);light(2.2,.42,(.7,.6,-.8))
    for j in range(9):
        for i in range(13):bottle(K[(i+j*2)%5],((i-6)*.13+(j%2)*.0,j*.14-.1,0),.0)
    camera((0,-2.3,1.02),(0,.28,.08),76);render(name,1800,1200,spp,q)
if name=='advert':
    cove('#f6efdf');light();zz=[('floor',-.13,.03,.12,'ad_floor'),('dish',.0,-.03,0,'ad_dish'),('hand',.125,.01,-.1,'ad_hand')]
    for k,x,y,r,l in zz:bottle(k,(x,y,0),r,label=l)
    camera((0,-1.9,.3),(.0,0,.118),132);render(name,1500,1200,spp,q)
