"""Build festivals/hortus for Manorama Hortus (Art & Literature Festival, Subhash Park, Kochi, 3-6 December 2026) from the festival's own data feeds
(appdata.manoramaonline.com/common/Hortus/2026/ speakersjson + programmejson, the same files manoramahortus.com loads) and photos from img.manoramahortus.com.
Each speaker gets the bio the festival publishes, a photo, and the sessions they are listed on (title as printed, Malayalam or English).
Idempotent. Usage: python3 tools/build_hortus.py"""
import re,json,os,sys,io,urllib.parse,collections,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(__file__))
from pastlib import get,clean,norm,short,gender,country,role,slug,unmoji,R
from PIL import Image
OUT=R+'/hortus'; os.makedirs(OUT+'/ph',exist_ok=True); API='https://appdata.manoramaonline.com/common/Hortus/2026'
spk=json.loads(get(API+'/speakersjson/speakers-feed.json')); prg=json.loads(get(API+'/programmejson/programme-feed.json'))
sess=collections.defaultdict(list)
for day,evs in prg.items():
    for e in evs:
        t=clean(e.get('sessionName') or e.get('title') or '')
        if not t: continue
        for sp in e.get('speakers') or []:
            if t not in sess[sp['id']]: sess[sp['id']].append(t)
def photo(x):
    u=x.get('imagePath') or ''
    if not u or 'speaker-dummy' in u: return x['id'],None
    p=urllib.parse.urlsplit(u); u=urllib.parse.urlunsplit((p.scheme,p.netloc,urllib.parse.quote(p.path),p.query,''))
    return x['id'],get(u,True,40)
with cf.ThreadPoolExecutor(8) as ex: raw=dict(ex.map(photo,spk))
cur=[]; seen=set(); used=set()
for x in spk:
    n=clean((x['name'] or '').replace('\u200b',''))
    n=re.sub(r'^(Sh\.|Smt\.|Shri)\s+','',n)
    k=norm(n)
    if not n or k in seen: continue
    seen.add(k); bio=clean(x.get('profile') or ''); desc=bio or 'Speaker at Manorama Hortus 2026'
    sl=slug(n); u=sl; i=2
    while u in used: u=f'{sl}-{i}'; i+=1
    used.add(u); ph=''
    if raw.get(x['id']):
        try:
            im=Image.open(io.BytesIO(raw[x['id']])).convert('RGB'); w,h=im.size
            if w>373: im=im.resize((373,round(h*373/w)),Image.LANCZOS)
            im.save(f'{OUT}/ph/{u}.webp','WEBP',quality=78,method=6); ph=f'ph/{u}.webp'
        except Exception: ph=''
    cc,cb=country(bio) if bio else ('India','Kerala festival')
    cur.append(unmoji({'n':n,'b':short(desc),'f':desc,'y':[],'pre':[],'first':1,'g':gender(bio) if bio else 'u','t':'Speakers','p':0,'r':0,'a':'','l':'','s':[[2026,t] for t in sess.get(x['id'],[])],'u':u,'bk':[],'lg':[],'le':'','role':role(desc) if bio else 'Speaker','nonauth':0 if re.search(r'author|writer|poet|novelist|translator',desc,re.I) else 1,'cc':cc if cc!='Unknown' else 'India','cb':cb or 'Kerala festival','dia':0,'city':'','ph':ph}))
cur.sort(key=lambda o:o['n'].lower())
json.dump(cur,open(OUT+'/data.json','w',encoding='utf8'),ensure_ascii=False)
json.dump({'2026':[o['n'] for o in cur]},open(OUT+'/history.json','w',encoding='utf8'),ensure_ascii=False)
json.dump({'per':{'2026':{'total':len(cur),'returning':0,'inNow':0}},'lead':[],'hist':{'1':len(cur)}},open(OUT+'/stats.json','w'))
print(len(cur),'speakers;',sum(1 for o in cur if o['ph']),'photos;',sum(1 for o in cur if o['s']),'with sessions;',sum(len(v) for v in sess.values()),'speaker-session links')
