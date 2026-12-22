import json,urllib.request as U,os,concurrent.futures as C
H={'User-Agent':'asset-downloader'}
def get(u):
    for _ in range(3):
        try: return U.urlopen(U.Request(u,headers=H),timeout=90).read()
        except Exception as e: err=e
    raise err
def save(u,p):
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True); d=get(u); open(p,'wb').write(d)
jobs=[]
for a,r in {'potted_plant_01':'2k','potted_plant_02':'2k','ceramic_vase_01':'1k','ceramic_vase_02':'1k','ceramic_vase_04':'1k','pachira_aquatica_01':'2k','calathea_orbifolia_01':'2k','fern_02':'2k','anthurium_botany_01':'2k','wicker_basket_01':'1k','wooden_cutting_board':'1k','modern_arm_chair_01':'1k','wooden_stool_01':'1k'}.items():
    f=json.loads(get(f'https://api.polyhaven.com/files/{a}'))['blend'][r]['blend']
    jobs.append((f['url'],f'assets/m/{a}/{a}.blend'))
    jobs+=[(v['url'],f'assets/m/{a}/{k}') for k,v in f['include'].items()]
for a in ['oak_veneer_01','herringbone_parquet','marble_01','terrazzo_tiles','long_white_tiles','rough_linen','white_plaster_02','square_tiled_wall','white_oak_veneer','interior_tiles']:
    f=json.loads(get(f'https://api.polyhaven.com/files/{a}'))
    for k in ('Diffuse','Rough','nor_gl'):
        if k in f: jobs.append((f[k]['2k']['jpg']['url'],f'assets/t/{a}_{k}.jpg'))
        else: print(a,'no',k,list(f))
with C.ThreadPoolExecutor(8) as ex: list(ex.map(lambda j:save(*j),jobs))
save('https://github.com/google/fonts/raw/main/ofl/archivo/Archivo%5Bwdth%2Cwght%5D.ttf','assets/f/Archivo.ttf')
print(len(jobs),'ok')
