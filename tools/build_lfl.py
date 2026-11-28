"""Build festivals/lfl for The Hindu Lit for Life (Chennai) from the archive dataset scraped from thehindu.com/lit-for-life (pages and schedule PDFs).
thehindu.com blocks our build tools, so the scrape is done by hand and saved as a folder: speakers.json (one row per person per year, with person_id),
people.json, festivals.json, sessions.json (2023-2025 schedules) and images/<year>/full/*. Its per-year pages are partial lists, not full line-ups.
Two hand-checked files in tools/history_src widen the thin yearly lists: lfl_session_people.json (who is named in each 2023-2025 schedule session,
keyed by its index in sessions.json) and lfl_extra.json (people named in news coverage of a year, each with its source URL).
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
H=os.path.join(os.path.dirname(__file__),'history_src')
SP=json.load(open(H+'/lfl_session_people.json',encoding='utf8')); EX=json.load(open(H+'/lfl_extra.json',encoding='utf8'))
allsess=J('sessions.json'); TK={}; YR={}  # norm(name) -> sessions, years
for i,ns in SP.items():
    s=allsess[int(i)]
    for n in ns: TK.setdefault(norm(n),[]).append([s['year'],clean(s['text'])]); YR.setdefault(norm(n),set()).add(s['year'])
for e in EX: YR.setdefault(norm(e['n']),set()).add(e['y'])
for r in rows: YR.setdefault(norm(r['name']),set()).update(years.get(r['person_id'],[r['year']]))
def talks(name): return TK.get(norm(name),[])
def yrs(name): return sorted(YR[norm(name)])
S=[]
for r in rows:
    if r['year']!=NOW: continue
    n=clean(r['name']); b=clean(r.get('bio') or ''); sl=slug(n); ys=yrs(n); ph=''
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
    P.add(r['name'],yrs(r['name']),clean(r.get('bio') or ''),raw)
NM={norm(n):n for i in SP for n in SP[i]}
for e in EX: NM.setdefault(norm(e['n']),e['n'])
for k,n in NM.items():
    d=next((e for e in EX if norm(e['n'])==k),None)
    P.add(n,yrs(n),(d['d']+' (Source: '+d['src']+')') if d else '')
for o in P.rows.values(): o['s']=talks(o['n'])
P.save()
hist={}
for r in rows: hist.setdefault(str(r['year']),set()).add(clean(r['name']))
seen={norm(x) for v in hist.values() for x in v}
for k,n in NM.items():
    for y in YR[k]:
        if norm(n) not in {norm(x) for x in hist.get(str(y),())}: hist.setdefault(str(y),set()).add(next((x for v in hist.values() for x in v if norm(x)==k),n))
hist={y:sorted(v,key=str.lower) for y,v in sorted(hist.items())}
json.dump(hist,open(OUT+'/history.json','w',encoding='utf8'),ensure_ascii=False)
per={}
for y,v in hist.items():
    ks={norm(n) for n in v}; earlier={norm(n) for yy,vv in hist.items() if yy<y for n in vv}; per[y]={'total':len(v),'returning':len(ks&earlier),'inNow':len(ks&{norm(o['n']) for o in S})}
lead=[{'n':o['n'],'y':o['y'],'in26':True} for o in sorted(S,key=lambda o:-len(o['y'])) if len(o['y'])>1]
json.dump({'per':per,'lead':lead,'hist':{str(k):sum(1 for o in S if len(o['y'])==k) for k in sorted({len(o['y']) for o in S})}},open(OUT+'/stats.json','w'))
print(len(S),'speakers in',NOW,';',sum(1 for o in S if o['ph']),'photos;',sum(1 for o in S if o['pre']),'returning;',sum(1 for o in S if o['s']),'with past talks;',{y:len(v) for y,v in hist.items()})
