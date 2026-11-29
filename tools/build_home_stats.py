"""Build data/home-stats.json: a few totals for the home page, from the festival data already in the repo.
authors = unique people (names normalised across festivals) with a book listed or flagged as authors; books = unique titles per person
across Books tabs and All books lists; languages = distinct languages seen on listed books and in the language view.
Run last, after build_works / add_bio_books / add_gbooks. Usage: python3 tools/build_home_stats.py"""
import json,os,re,glob,unicodedata,html,datetime
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def norm(n):
    n=unicodedata.normalize('NFKD',html.unescape(n)).encode('ascii','ignore').decode().lower()
    n=re.sub(r'\b(dr|prof|professor|mr|ms|mrs|shri|smt|sir|justice|lord|dame|lady)\b','',n); return re.sub(r'\s+',' ',re.sub(r'[^a-z ]',' ',n)).strip()
def tk(t): return re.sub(r'[^a-z0-9]','',re.sub(r'^(the|a|an)\s+','',t.lower()))
authors=set(); books=set(); langs=set(); by_fest={}; with_isbn=0
for f in sorted(glob.glob(R+'/festivals/*/data.json')):
    fid=f.split('/')[-2]; d=json.load(open(f,encoding='utf8'))
    if not isinstance(d,list): continue
    wp=f'{R}/festivals/{fid}/works.json'; W=json.load(open(wp,encoding='utf8')) if os.path.exists(wp) else {}
    n=0
    for o in d:
        k=norm(o['n']); got=False
        for b in o.get('bk') or []:
            books.add((k,tk(b['t']))); got=True
        w=W.get(o.get('u'))
        if w:
            for x in w['w']:
                books.add((k,tk(x[0]))); got=True
                for c in (x[2] or '').split(): langs.add(c)
        if got or not o.get('nonauth'):
            if got or o.get('f'): authors.add(k)
        if got: n+=1
    by_fest[fid]=n
books.discard(None)
FJ=json.load(open(R+'/festivals.json',encoding='utf8'))['festivals']; live=[f for f in FJ if f['status']=='live' and not f.get('archive')]
cc={f.get('country') for f in live if f.get('country')}
TJ=json.load(open(R+'/data/translators.json',encoding='utf8')); tr=len(TJ['people'])
kd=json.load(open(R+'/data/kids.json',encoding='utf8')); kid_items=sum(len(s['items']) for s in kd['strands'])
pe=json.load(open(R+'/data/prize-effect.json',encoding='utf8'))['summary']
lg=json.load(open(R+'/data/languages.json',encoding='utf8')); ind=[l for l in lg['langs'] if l not in('English','French','German','Spanish','Italian','Portuguese','Russian','Chinese','Japanese','Arabic','Persian','Korean','Polish','Turkish','Welsh','Croatian','Lithuanian','Mexican')]
out={'built':datetime.date.today().isoformat(),'authors':len(authors),'books':len(books),'book_languages':len(langs),'indian_languages':len(ind),'festivals':len(live),'countries':len(cc),'translators':tr,'tr_from':len(TJ['from']),'tr_to':len(TJ['to']),'kids_sessions':kid_items,'prize_wins':pe['wins'],'books_by_festival':dict(sorted(by_fest.items(),key=lambda x:-x[1]))}
json.dump(out,open(R+'/data/home-stats.json','w'),separators=(',',':'))
print(json.dumps({k:v for k,v in out.items() if k!='books_by_festival'}))
