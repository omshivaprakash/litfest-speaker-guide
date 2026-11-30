"""Add speakers the Bangalore Literature Festival has put on its current speakers page (bangaloreliteraturefestival.org/year-2026/speakers/)
that are not in festivals/blf/data.json yet. Only appends: existing records (books, ages, picks) are never touched.
Each new record gets the bio, a local photo (373px WebP) and the same fields as the others; history.json gets the name under 2026.
Usage: python3 tools/add_blf_new.py"""
import re,json,os,sys,io,html,unicodedata,urllib.request,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(__file__))
from pastlib import clean,gender,country,role,short,slug,norm,get
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','festivals','blf'); B='https://bangaloreliteraturefestival.org/'
THEMES=[('Children, comics & storytelling',r'children|picture book|storytell|illustrat|comic|young adult|kidlit'),('Publishing & editors',r'publish|editor|literary agent|bookseller|imprint'),
 ('History & politics',r'histor|archaeolog|politic|diplomat|economist|policy|geopolit|journalis|law|justice|civil servant'),('Poetry & literary fiction',r'\bpoet|poetry|novelist|short stor'),
 ('Nature, science & environment',r'science|scientist|ecolog|wildlife|nature|climate|physicist|biolog|astronom'),('Screen, stage & music',r'film|actor|actress|theatre|music|singer|director|dancer|screenwriter'),
 ('Translation & Indian languages',r'translat'),('Fiction & memoir',r'author|writer|memoir|novel|biograph')]
def theme(b):
    for t,rx in THEMES:
        if re.search(rx,b,re.I): return t
    return 'Other voices'
h=get(B+'year-2026/speakers/') or ''
site=[(clean(n),u) for u,n in re.findall(r'<h3 class="participant-name">\s*<a [^>]*href="(https://bangaloreliteraturefestival.org/participant/[^"]+)"[^>]*>\s*(.*?)\s*</a>',h,re.S)]
d=json.load(open(R+'/data.json',encoding='utf8')); have={norm(o['n']) for o in d}; H=json.load(open(R+'/history.json',encoding='utf8'))
past={}
for y,ns in H.items():
    if y!='2026':
        for n in ns: past.setdefault(norm(n),set()).add(int(y))
new=[(n,u) for n,u in site if norm(n) not in have]
print(len(site),'on the site;',len(new),'not in the app yet:',[n for n,_ in new])
def one(nu):
    n,u=nu; pg=get(u) or ''
    m=re.search(r'<div class="participant-bio">(.*?)</div>',pg,re.S); bio=clean(m.group(1)) if m else ''
    bio=re.sub(r'^Bio\s*','',bio)
    im=re.search(r'data-orig-file="([^"]+)"',pg) or re.search(r'<meta property="og:image" content="([^"]+)"',pg)
    raw=get(im.group(1),True,60) if im else None
    return n,u,bio,raw
with cf.ThreadPoolExecutor(3) as ex: res=list(ex.map(one,new))
os.makedirs(R+'/ph',exist_ok=True); added=0
for n,u,bio,raw in res:
    sl=slug(n); ph=''
    if raw:
        try:
            im=Image.open(io.BytesIO(raw)).convert('RGB'); w,hh=im.size
            if w>373: im=im.resize((373,round(hh*373/w)),Image.LANCZOS)
            im.save(f'{R}/ph/{sl}.webp','WEBP',quality=78,method=6); ph=f'ph/{sl}.webp'
        except Exception: ph=''
    ys=sorted(past.get(norm(n),[])); cc,cb=country(bio) if bio else ('Unknown','')
    ro=role(bio) if bio else 'Speaker'
    d.append({'n':n,'b':short(bio),'y':ys,'s':[],'t':theme(bio),'i':sl,'f':bio,'u':sl,'pre':[],'first':0 if ys else 1,'g':gender(bio) if bio else 'u','bk':[],'lg':[],'le':'','role':ro,'nonauth':0 if re.search(r'author|writer|poet|novelist',bio,re.I) else 1,'cc':cc,'cb':cb,'dia':0,'city':'','ph':ph,'a':'','l':'','p':0,'r':0})
    H.setdefault('2026',[]); 
    if n not in H['2026']: H['2026'].append(n)
    added+=1
d.sort(key=lambda o:o['n'].lower()); H['2026']=sorted(H['2026'],key=str.lower)
json.dump(d,open(R+'/data.json','w',encoding='utf8'),ensure_ascii=False); json.dump(H,open(R+'/history.json','w',encoding='utf8'),ensure_ascii=False)
print('added',added,'speakers;',sum(1 for _,_,_,r in res if r),'photos')
