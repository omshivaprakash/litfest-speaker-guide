"""Photos for Mangaluru Lit Fest speakers, from the speaker pages of mlrlitfest.org (2026 page first, then 2025 down to 2023).
A photo is used only when the file name on the site clearly matches a name in the 2026 programme (title words ignored, exact word match
or a close spelling). Writes festivals/mlrlf/ph/*.webp and `bios` in data.json. Idempotent. Usage: python3 tools/add_mlrlf_photos.py"""
import json,os,re,io,difflib,urllib.request
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); B=R+'/festivals/mlrlf/'; os.makedirs(B+'ph',exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (LitFest Guide photo fetch)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=45).read()
TITLE={'dr','prof','amb','ca','cmde','lt','gen','maj','capt','shri','sri','smt','shatavadhani','padmashri','commodore','radm','avm','ms','mr','mrs'}
def key(s):
    w=re.sub(r'[^a-z ]',' ',s.lower().replace('.',' ')).split(); w=[x for x in w if x not in TITLE]
    return ''.join(sorted(x for x in w if len(x)>1))
D=json.load(open(B+'data.json',encoding='utf8')); names=sorted({n for s in D['sessions'] for _,n in s['pp']}); K={key(n):n for n in names}
imgs={}
for page in ('speakers','speakers-2025','speakers-2024','speakers-2023'):
    try: h=get(f'https://mlrlitfest.org/{page}/').decode('utf8','ignore')
    except Exception as e: print('page failed',page,e); continue
    for u in re.findall(r'src="(https://mlrlitfest\.org/wp-content/uploads/[^"]+\.(?:jpg|jpeg|png|webp))"',h):
        if re.search(r'-\d+x\d+\.|banner|logo|T-\d',u,re.I): continue
        fn=os.path.splitext(u.rsplit('/',1)[1])[0]; imgs.setdefault(key(fn.replace('-',' ')),u)
bios=D.get('bios',{}); n=0; miss=[]
for k,name in K.items():
    u=imgs.get(k)
    if not u:
        m=difflib.get_close_matches(k,list(imgs),1,0.88); u=imgs[m[0]] if m else None
    if not u: miss.append(name); continue
    slug=re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-'); dest=f'ph/{slug}.webp'
    if not os.path.exists(B+dest):
        try:
            im=Image.open(io.BytesIO(get(u))).convert('RGB'); im.thumbnail((260,260)); im.save(B+dest,'WEBP',quality=78,method=6)
        except Exception as e: miss.append(name+' (download failed)'); continue
    bios[name]={'b':bios.get(name,{}).get('b',''),'ph':dest}; n+=1
D['bios']=bios; json.dump(D,open(B+'data.json','w',encoding='utf8'),ensure_ascii=False)
print(n,'photos;',len(miss),'without one:',', '.join(miss))
