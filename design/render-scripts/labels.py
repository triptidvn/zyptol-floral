# Draws the mock-up labels: logo, big product word, full name, 500 ml and a pattern per product.
from PIL import Image,ImageDraw,ImageFont
import math,os
R=os.path.dirname(os.path.abspath(__file__)); S=os.path.dirname(R)
logo=Image.open(S+'/logo_t.png')
INK='#141c33';PAPER='#fbf7ee'
LAB={'floor':(.08,.126),'toilet':(.068,.108),'dish':(.063,.11),'glass':(.062,.1),'hand':(.072,.092)}
COL={'floor':('#ff6a3d','#ffc3a6'),'toilet':('#3046d9','#b9c4ff'),'dish':('#b7e02c','#eaf8b4'),'glass':('#62bdf0','#c9eafc'),'hand':('#f286a6','#ffd5df')}
TXT={'floor':('Floor','Natural Floor Cleaner'),'toilet':('Toilet','Natural Toilet Cleaner'),'dish':('Dish','Natural Dishwash Liquid'),'glass':('Glass','Natural Glass Cleaner'),'hand':('Hands','Natural Hand Wash')}
def F(sz,w=600,wd=100):
    f=ImageFont.truetype(S+'/assets/f/Archivo.ttf',int(sz));ax=[a['name'] for a in f.get_variation_axes()]
    f.set_variation_by_axes([w if b'eight' in (n if isinstance(n,bytes) else n.encode()) else wd for n in ax]);return f
def fit(d,t,w,wt,wd):
    sz=400
    while d.textlength(t,font=F(sz,wt,wd))>w:sz-=6
    return F(sz,wt,wd),sz
def motif(im,k,y0,W,H):
    a,b=COL[k];s=Image.new('RGB',(W,H-y0),a);d=ImageDraw.Draw(s);h=H-y0
    if k=='floor':
        n=4;c=W/n
        for i in range(n):
            for j in range(int(h/c)+1):
                if (i+j)%2:d.rectangle((i*c,j*c,(i+1)*c,(j+1)*c),fill=INK)
                else:d.pieslice((i*c-c,j*c,(i+1)*c,(j+2)*c),270,360,fill=b)
    if k=='toilet':
        st=h/4.2
        for j in range(6):
            c=lambda x:j*st+st*.34*math.sin(x/W*math.pi*4);xs=range(-20,W+20,4);g=st*.23
            d.polygon([(x,c(x)-g) for x in xs]+[(x,c(x)+g) for x in reversed(xs)],fill=(b,INK)[j%2])
    if k=='dish':
        for cx,cy,r in((W*.3,h*.62,W*.5),(W*1.0,h*.12,W*.36)):
            for i,q in enumerate((1,.78,.56,.34,.14)):d.ellipse((cx-r*q,cy-r*q,cx+r*q,cy+r*q),fill=(INK,b)[i%2])
    if k=='glass':
        for i in range(-3,7):
            x=i*W*.3;d.polygon([(x,h),(x+W*.13,h),(x+W*.13+h*.8,0),(x+h*.8,0)],fill=(b,INK,b)[i%3])
    if k=='hand':
        for x,y,r,c in((.2,.6,.3,INK),(.68,.35,.26,b),(.92,.92,.24,INK),(.5,.98,.14,b),(.42,.1,.1,INK),(.98,.1,.1,b)):
            d.ellipse((x*W-r*W,y*h-r*W,x*W+r*W,y*h+r*W),fill=c)
    im.paste(s,(0,y0))
def label(k):
    w,h=LAB[k];W=1400;H=int(W*h/w);im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im);m=int(W*.085)
    lw=int(W*.5);lg=logo.resize((lw,int(lw*logo.height/logo.width)),Image.LANCZOS);y=int(W*.08);im.paste(lg,(m-12,y),lg)
    d.text((W-m,y+lg.height*.5),'500 ml',font=F(104,650),fill=INK,anchor='rm');y+=lg.height+int(W*.05)
    t,full=TXT[k];f,sz=fit(d,t,W-2*m,800,{'floor':108,'toilet':92,'dish':118,'glass':104,'hand':96}[k]);bb=d.textbbox((0,0),t,font=f)
    d.text((m-bb[0],y-bb[1]),t,font=f,fill=INK);y+=bb[3]-bb[1]+int(W*.055)
    f2,s2=fit(d,full,W-2*m,600,100);f2=F(min(s2,112),600);d.text((m,y),full,font=f2,fill=INK,anchor='la');y+=int(min(s2,112)*1.5)+int(W*.03)
    motif(im,k,y,W,H);im.save(f'{R}/labels/{k}.png')
def ad(k):
    """back label with the space a partner brand could take"""
    w,h=LAB[k];W=1400;H=int(W*h/w);a,b=COL[k];im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im);m=int(W*.07)
    d.rectangle((m,m,W-m,int(H*.72)),fill=b);e=m+50;x1,y1=W-e,int(H*.72)-50
    for x in range(e,x1,70):
        for y in(e,y1):d.line((x,y,min(x+38,x1),y),fill=INK,width=8)
    for y in range(e,y1,70):
        for x in(e,x1):d.line((x,y,x,min(y+38,y1)),fill=INK,width=8)
    f,s=fit(d,'brand',W*.66,800,105);c=(e+y1)/2
    for i,t in enumerate(('Your','brand','here')):d.text((W/2,c+(i-1)*s*.92),t,font=f,fill=INK,anchor='mm')
    lw=int(W*.42);lg=logo.resize((lw,int(lw*logo.height/logo.width)),Image.LANCZOS);im.paste(lg,(m,int(H*.86-lg.height/2)),lg)
    im.save(f'{R}/labels/ad_{k}.png')
def pouch():
    W=1500;H=1900;a,b=COL['hand'];im=Image.new('RGB',(W,H),a);d=ImageDraw.Draw(im);d.rounded_rectangle((170,330,W-170,1130),60,fill=PAPER)
    lw=560;lg=logo.resize((lw,int(lw*logo.height/logo.width)),Image.LANCZOS);im.paste(lg,(240,390),lg)
    f,s=fit(d,'Refill',W-480,800,110);d.text((240,655),'Refill',font=f,fill=INK,anchor='la')
    d.text((246,1010),'Concept pack',font=F(80,600),fill=INK)
    for x,y,r,c in((.25,.82,.2,INK),(.66,.74,.17,b),(.85,.93,.15,INK),(.5,.95,.09,b)):d.ellipse((x*W-r*W,y*H-r*W,x*W+r*W,y*H+r*W),fill=c)
    im.save(f'{R}/labels/pouch.png')
if __name__=='__main__':
    for k in LAB:label(k);ad(k)
    pouch()
