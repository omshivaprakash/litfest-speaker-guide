"""Build festivals/lfl for The Hindu Lit for Life (Chennai) from the archive dataset scraped from thehindu.com/lit-for-life (pages and schedule PDFs).
thehindu.com blocks our build tools, so the scrape is done by hand and saved as a folder: speakers.json (one row per person per year, with person_id),
people.json, festivals.json, sessions.json (2023-2025 schedules) and images/<year>/full/*. Its per-year pages are partial lists, not full line-ups.
Usage: python3 tools/build_lfl.py RAWDIR"""
import json,os,sys,io,re
sys.path.insert(0,os.path.dirname(__file__))
from pastlib import *
from PIL import Image
RAW=sys.argv[1]; OUT=R+'/lfl'; os.makedirs(OUT+'/ph',exist_ok=True); NOW=2027
J=lambda f:json.load(open(os.path.join(RAW,f),encoding='utf8'))
rows=J('speakers.json'); years={p['person_id']:sorted(p['years']) for p in J('people.json')}; sess=[s for s in J('sessions.json') if not s['is_break']]
def photo(path,dst,w0):
    try:
        im=Image.open(os.path.join(RAW,path)).convert('RGB'); w,h=im.size
        if w>w0: im=im.resize((w0,round(h*w0/w)),Image.LANCZOS)
        im.save(dst,'WEBP',quality=78,method=6); return True
    except Exception: return False
def talks(name):
    """Past sessions whose schedule text names this person (schedules exist only for 2023-2025)."""
    rx=re.compile(r'\b'+re.escape(name).replace(r'\.',r'\.?\s*')+r'\b',re.I)
    return [[s['year'],clean(s['text'])] for s in sess if rx.search(s['text'])]
S=[]
for r in rows:
    if r['year']!=NOW: continue
    n=clean(r['name']); b=clean(r.get('bio') or ''); sl=slug(n); ys=years.get(r['person_id'],[NOW]); ph=''
    if r.get('image_full') and photo(r['image_full'],f'{OUT}/ph/{sl}.webp',373): ph=f'ph/{sl}.webp'
    cc,cb=country(b) if b else ('Unknown',''); ro=role(b) if b else 'Speaker'
    S.append({'n':n,'b':short(b),'f':b,'y':ys,'pre':[y for y in ys if y!=NOW],'first':1 if ys==[NOW] else 0,'g':gender(b) if b else 'u','t':'Speakers','p':0,'r':0,'a':'','l':'','s':talks(n),'u':sl,'bk':[],'lg':[],'le':'','role':ro,'nonauth':0 if ro in('Author','Poet') else 1,'cc':cc,'cb':cb,'dia':0,'city':'Chennai','ph':ph})
# Ages: birth dates checked by hand on English Wikipedia/Wikidata (a match is kept only when the article is clearly the same person and both agree).
import datetime
M=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']; T=datetime.date.today()
AG=json.load(open(os.path.join(os.path.dirname(__file__),'history_src','lfl_ages.json'),encoding='utf8'))
for o in S:
    x=AG.get(o['n'])
    if not x: continue
    b=x['born']; o['src']=x['src']
    if len(b)==4: o['a']=f'Born {b} (about {T.year-int(b)})'; o['ag']=1
    else:
        d=datetime.date.fromisoformat(b); o['a']=f'Born {d.day} {M[d.month-1]} {d.year} ({T.year-d.year-((T.month,T.day)<(d.month,d.day))})'
S.sort(key=lambda o:o['n'].lower()); json.dump(S,open(OUT+'/data.json','w',encoding='utf8'),ensure_ascii=False)
P=Past('lfl')
for r in sorted(rows,key=lambda r:-r['year']):  # newest bio and photo first
    if r['year']==NOW: continue
    raw=open(os.path.join(RAW,r['image_full']),'rb').read() if r.get('image_full') else None
    P.add(r['name'],years.get(r['person_id'],[r['year']]),clean(r.get('bio') or ''),raw)
for o in P.rows.values(): o['s']=talks(o['n'])
P.save()
hist={}
for r in rows: hist.setdefault(str(r['year']),set()).add(clean(r['name']))
hist={y:sorted(v,key=str.lower) for y,v in sorted(hist.items())}
json.dump(hist,open(OUT+'/history.json','w',encoding='utf8'),ensure_ascii=False)
per={}
for y,v in hist.items():
    ks={norm(n) for n in v}; earlier={norm(n) for yy,vv in hist.items() if yy<y for n in vv}; per[y]={'total':len(v),'returning':len(ks&earlier),'inNow':len(ks&{norm(o['n']) for o in S})}
lead=[{'n':o['n'],'y':o['y'],'in26':True} for o in sorted(S,key=lambda o:-len(o['y'])) if len(o['y'])>1]
json.dump({'per':per,'lead':lead,'hist':{str(k):sum(1 for o in S if len(o['y'])==k) for k in sorted({len(o['y']) for o in S})}},open(OUT+'/stats.json','w'))
print(len(S),'speakers in',NOW,';',sum(1 for o in S if o['ph']),'photos;',sum(1 for o in S if o['pre']),'returning;',sum(1 for o in S if o['s']),'with past talks;',{y:len(v) for y,v in hist.items()})
