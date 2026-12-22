# final renders -> design/masters (previews stand in until the finals exist)
import os,sys
from PIL import Image,ImageEnhance
S=os.path.dirname(os.path.abspath(__file__));O=sys.argv[1]
K={'floor':'floor-cleaner','toilet':'toilet-cleaner','dish':'dishwash-liquid','glass':'glass-cleaner','hand':'hand-wash'}
J={'line':('line',2400,1000),'line_m':('line-mobile',1080,900),'kitchen':('kitchen',1500,1200),'bathroom':('bathroom',1500,1200),'interior':('living-space',1620,1080),'crate':('crate',1440,1080),'pouch':('pouch',1260,1080),'bulk':('bulk',1620,1080),'advert':('advert',1350,1080)}
for k,s in K.items():
    J['st_'+k]=(s+'-studio',1080,1350);J['det_'+k]=(s+'-detail',1080,1350);J['p_'+k]=(s+'-home',1080,1350);J['cut_'+k]=(s+'-cut',560,1120)
miss=[]
for n,(o,w,h) in J.items():
    f=f'{S}/final/{n}.png'
    if not os.path.exists(f):
        miss.append(n);f=f'{S}/out/{n}.png'
        if not os.path.exists(f):f=f'{S}/out/'+({'c':'cut_hand','d':'det_floor','p':'p_floor'}[n[0]])+'.png'
    im=Image.open(f);im=im if im.size==(w,h) else im.resize((w,h),Image.LANCZOS)
    if 'cut' in o:im.convert('RGBA').save(f'{O}/{o}.png',optimize=True);continue
    im=im.convert('RGB')
    if n[:3]=='st_':im=im.crop((108,135,972,1215)).resize((1080,1350),Image.LANCZOS)
    if n in('kitchen','bathroom','interior') or n[:2]=='p_':
        im=ImageEnhance.Brightness(im).enhance(1.07);im=ImageEnhance.Color(im).enhance(1.12)
    im.save(f'{O}/{o}.jpg',quality=93,subsampling=0)
print('previews used:',miss)
