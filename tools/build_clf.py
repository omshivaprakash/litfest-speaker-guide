"""Build festivals/clf for CLF Literati (Chandigarh Literature Festival) from the speaker data the official site embeds in clfliterati.com/speakers
(__NEXT_DATA__ -> sourceData: one list per edition 2013-2026 with name, role and photo; Spring Fest side events are left out).
2026 (4-6 Dec, 14th edition) = data.json with photos; earlier editions = history.json + past.json (with small photos); stats.json for the data tab.
The site gives a role line, not a bio, so the role is used as the short description. Usage: python3 tools/build_clf.py"""
import re,json,os,sys,io,urllib.parse,collections
sys.path.insert(0,os.path.dirname(__file__))
from pastlib import *
from PIL import Image
OUT=R+'/clf'; os.makedirs(OUT+'/ph',exist_ok=True); NOW=2026; B='https://www.clfliterati.com'
h=get(B+'/speakers') or ''
d=json.loads(re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',h,re.S).group(1))['props']['pageProps']['sourceData']
yrs=sorted(int(k) for k in d if k.isdigit()); print('editions',yrs,{y:len(d[str(y)]) for y in yrs})
def photo(p):
    if not p: return None
    return get(B+urllib.parse.quote(p),True,40)
hist={}; years=collections.defaultdict(set); roles={}; imgs={}
for y in yrs:
    for s in d[str(y)]:
        n=clean(s['name']); n=re.sub(r'^(Sh\.|Smt\.|Shri)\s+','',n)
        if not n: continue
        k=norm(n); years[k].add(y); hist.setdefault(str(y),[]).append(n)
        rl=clean(s.get('role') or '')
        if rl and rl.lower()!='speaker' and len(rl)>len(roles.get(k,'')): roles[k]=rl
        if s.get('image') and (k not in imgs or y>imgs[k][0]): imgs[k]=(y,s['image'],n)
cur=[]; seen=set()
for s in d[str(NOW)]:
    n=clean(s['name']); k=norm(n)
    if k in seen: continue
    seen.add(k); ys=sorted(years[k]-{NOW}); rl=roles.get(k,''); desc=rl or 'Speaker at CLF Literati 2026'
    sl=slug(n); ph=''
    raw=photo(s.get('image'))
    if raw:
        try:
            im=Image.open(io.BytesIO(raw)).convert('RGB'); w,hh=im.size
            if w>373: im=im.resize((373,round(hh*373/w)),Image.LANCZOS)
            im.save(f'{OUT}/ph/{sl}.webp','WEBP',quality=78,method=6); ph=f'ph/{sl}.webp'
        except Exception: ph=''
    ro=role(desc) if rl else 'Speaker'
    cur.append({'n':n,'b':short(desc),'f':desc,'y':ys,'pre':[],'first':0 if ys else 1,'g':'u','t':'Speakers','p':0,'r':0,'a':'','l':'','s':[],'u':sl,'bk':[],'lg':[],'le':'','role':ro,'nonauth':0 if re.search(r'author|writer|poet|novelist',desc,re.I) else 1,'cc':'India','cb':'Chandigarh festival','dia':0,'city':'','ph':ph})
cur.sort(key=lambda o:o['n'].lower()); json.dump(cur,open(OUT+'/data.json','w',encoding='utf8'),ensure_ascii=False)
hist={y:sorted(dict.fromkeys(v),key=str.lower) for y,v in hist.items()}; json.dump(hist,open(OUT+'/history.json','w',encoding='utf8'),ensure_ascii=False)
P=Past('clf'); done=0
for k,ys in years.items():
    if k in seen: continue
    y,path,n=imgs.get(k,(0,None,None)); name=n or next(x for yy in sorted(ys) for x in hist[str(yy)] if norm(x)==k)
    P.add(name,sorted(ys),roles.get(k,''),photo(path) if path else None,'Past speakers'); done+=1
P.save()
per={}
for y in sorted(hist):
    ks={norm(n) for n in hist[y]}; earlier={norm(n) for yy,v in hist.items() if yy<y for n in v}; per[y]={'total':len(hist[y]),'returning':len(ks&earlier),'inNow':len(ks&seen)}
lead=sorted([{'n':o['n'],'y':sorted(years[norm(o['n'])]),'in26':True} for o in cur if len(years[norm(o['n'])])>1],key=lambda x:-len(x['y']))[:12]
json.dump({'per':per,'lead':lead,'hist':{str(k):sum(1 for o in cur if len(o['y'])+1==k) for k in sorted({len(o['y'])+1 for o in cur})}},open(OUT+'/stats.json','w'))
print(len(cur),'speakers in 2026;',sum(1 for o in cur if o['ph']),'photos;',sum(1 for o in cur if len(o['y'])>0),'returning')
