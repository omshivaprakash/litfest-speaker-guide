"""Add books named in speakers' bios (tools/history_src/bio_titles.json, read from the bios by hand: only titles the bio itself gives as the
person's books, translations or edited volumes) to festivals/<id>/data.json as {t, c, b:1, i}, then try Open Library by title and author to
attach a cover (saved locally under festivals/<id>/bk/) and an ISBN-13 for Amazon.in searches.
Usage: python3 tools/add_bio_books.py"""
import json,re,os,sys,io,html,time,unicodedata,urllib.request,urllib.parse,concurrent.futures as cf
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); T=json.load(open(R+'/tools/history_src/bio_titles.json',encoding='utf8'))
CACHE=os.environ.get('AUTHCACHE','/tmp/olcache'); os.makedirs(CACHE,exist_ok=True); UA={'User-Agent':'litfest-speaker-guide/1.0 (open data project)'}
def norm(n):
    n=unicodedata.normalize('NFKD',html.unescape(n)).encode('ascii','ignore').decode().lower()
    n=re.sub(r'\b(dr|prof|professor|mr|ms|mrs|shri|smt|sir|justice|lord|dame|lady)\b','',n); return re.sub(r'\s+',' ',re.sub(r'[^a-z ]',' ',n)).strip()
def tk(t): return re.sub(r'[^a-z0-9]','',re.sub(r'^(the|a|an)\s+','',t.lower()))
def ol(title,author):
    key='t_'+re.sub(r'\W+','_',(title+'_'+author).lower())[:120]; fn=f'{CACHE}/{key}.json'
    if os.path.exists(fn): return json.load(open(fn))
    q=urllib.parse.urlencode({'title':title,'author':author,'limit':5,'fields':'title,author_name,cover_i,isbn'})
    for i in range(3):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('https://openlibrary.org/search.json?'+q,headers=UA),timeout=40)).get('docs',[]); json.dump(d,open(fn,'w')); return d
        except Exception: time.sleep(2)
    return []
def isbn13(x):
    for s in x.get('isbn') or []:
        s=re.sub(r'[^0-9X]','',s)
        if len(s)==13 and s[:3] in('978','979'): return s
    return ''
def enrich(job):
    fid,o,b=job; docs=ol(b['t'],o['n']); nk=norm(o['n']); k=tk(b['t'])
    for x in docs:
        names=[norm(z) for z in x.get('author_name',[])]
        if (tk(x.get('title',''))==k or tk(x.get('title','')).startswith(k)) and any(nk==z or (nk.split()[-1:]==z.split()[-1:] and nk.split()[0][0]==z.split()[0][0]) for z in names if z):
            b['i']=isbn13(x) or b.get('i','')
            cv=x.get('cover_i')
            if cv and not b.get('c'):
                os.makedirs(f'{R}/festivals/{fid}/bk',exist_ok=True); fn=f'{R}/festivals/{fid}/bk/{cv}.jpg'
                if not os.path.exists(fn):
                    try:
                        r=urllib.request.urlopen(urllib.request.Request(f'https://covers.openlibrary.org/b/id/{cv}-M.jpg',headers=UA),timeout=40).read()
                        im=Image.open(io.BytesIO(r)).convert('RGB')
                        if im.size[0]<60: raise ValueError
                        im.thumbnail((200,300)); im.save(fn,'JPEG',quality=80,optimize=True)
                    except Exception: continue
                b['c']=f'bk/{cv}.jpg'
            return
by={}
for key,titles in T.items():
    fid,u=key.split('/',1); by.setdefault(fid,{})[u]=titles
jobs=[];st={'people':0,'books':0}
D={}
for fid,m in by.items():
    p=f'{R}/festivals/{fid}/data.json'
    if not os.path.exists(p): continue
    d=json.load(open(p,encoding='utf8'))
    if isinstance(d,dict): continue
    D[fid]=d
    for o in d:
        if o['u'] in m:
            have={tk(b['t']) for b in o['bk']}; new=[]
            for t in m[o['u']]:
                if tk(t) and tk(t) not in have: have.add(tk(t)); new.append({'t':t,'c':'','b':1})
            if new:
                o['bk']+=new; st['people']+=1; st['books']+=len(new)
                for b in new: jobs.append((fid,o,b))
print(st,len(jobs),'lookups',flush=True)
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(enrich,jobs))
for fid,d in D.items(): json.dump(d,open(f'{R}/festivals/{fid}/data.json','w',encoding='utf8'),ensure_ascii=False)
print('covers added',sum(1 for _,_,b in jobs if b.get('c')),'isbn',sum(1 for _,_,b in jobs if b.get('i')))
