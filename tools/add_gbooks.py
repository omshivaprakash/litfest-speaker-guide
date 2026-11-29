"""Fill gaps in book data from the Google Books API (needs GBKEY in the environment; the key is never written to a file).
 A) authors with no books at all: volumes whose author list contains the speaker's exact name, kept only when one of the titles appears in
    the speaker's bio (source flag b:3). Name-only matches are not kept: namesakes are too common.
 B) books with no ISBN (named in bios, b:1): looked up by title and author; adds ISBN-13, year, publisher and a local cover.
 C) works.json titles with no ISBN: ISBN-13 and publisher.
Resumable: every API answer is cached under $GBCACHE (default /tmp/gbcache); --max N caps new API calls per run (free quota is about 1,000 a day).
Usage: GBKEY=... python3 tools/add_gbooks.py [--max 900] [A] [B] [C]"""
import json,re,os,sys,io,html,time,unicodedata,urllib.request,urllib.parse
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); KEY=os.environ.get('GBKEY','')
CACHE=os.environ.get('GBCACHE','/tmp/gbcache'); os.makedirs(CACHE,exist_ok=True)
MAX=int(sys.argv[sys.argv.index('--max')+1]) if '--max' in sys.argv else 900; STEPS=[a for a in sys.argv[1:] if a in('A','B','C')] or ['A','B','C']
calls=0
def norm(n):
    n=unicodedata.normalize('NFKD',html.unescape(n)).encode('ascii','ignore').decode().lower()
    n=re.sub(r'\b(dr|prof|professor|mr|ms|mrs|shri|smt|sir|justice|lord|dame|lady)\b','',n); return re.sub(r'\s+',' ',re.sub(r'[^a-z ]',' ',n)).strip()
def tk(t): return re.sub(r'[^a-z0-9]','',re.sub(r'^(the|a|an)\s+','',t.lower()))
class Quota(Exception): pass
def gb(q,tag):
    global calls
    fn=f'{CACHE}/{re.sub(chr(92)+"W+","_",tag.lower())[:150]}.json'
    if os.path.exists(fn): return json.load(open(fn))
    if calls>=MAX: raise Quota()
    u='https://www.googleapis.com/books/v1/volumes?'+urllib.parse.urlencode({'q':q,'maxResults':20,'printType':'books','country':'IN','key':KEY,'fields':'items(id,volumeInfo(title,subtitle,authors,publisher,publishedDate,industryIdentifiers,imageLinks/thumbnail,language))'})
    for i in range(3):
        try:
            calls+=1; d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'litfest-speaker-guide/1.0'}),timeout=40)).get('items',[]); json.dump(d,open(fn,'w')); time.sleep(.25); return d
        except urllib.error.HTTPError as e:
            if e.code==429: raise Quota()
            time.sleep(2)
        except Exception: time.sleep(2)
    return []
def isbn13(vi):
    ids=[x['identifier'] for x in vi.get('industryIdentifiers',[]) if x.get('type') in('ISBN_13','ISBN_10')]
    for s in ids:
        s=re.sub(r'[^0-9X]','',s.upper())
        if len(s)==13 and s[:3] in('978','979'): return s
    for s in ids:
        s=re.sub(r'[^0-9X]','',s.upper())
        if len(s)==10 and s[:9].isdigit():
            b='978'+s[:9]; return b+str((10-sum(int(d)*(3 if i%2 else 1) for i,d in enumerate(b))%10)%10)
    return ''
def by(vi,nk):
    t=nk.split(); 
    for a in vi.get('authors',[]):
        z=norm(a)
        if z==nk or (z.split()[-1:]==t[-1:] and z.split()[:1] and z.split()[0][0]==t[0][0] and len(z.split())==len(t)): return True
    return False
def cover(fid,vid,vi):
    th=(vi.get('imageLinks') or {}).get('thumbnail')
    if not th: return ''
    fn=f'{R}/festivals/{fid}/bk/g{vid}.jpg'
    if not os.path.exists(fn):
        try:
            os.makedirs(os.path.dirname(fn),exist_ok=True)
            r=urllib.request.urlopen(urllib.request.Request(th.replace('http://','https://').replace('&edge=curl',''),headers={'User-Agent':'litfest-speaker-guide/1.0'}),timeout=40).read()
            im=Image.open(io.BytesIO(r)).convert('RGB')
            if im.size[0]<60 or len(r)<2500: return ''
            im.thumbnail((200,300)); im.save(fn,'JPEG',quality=80,optimize=True)
        except Exception: return ''
    return f'bk/g{vid}.jpg'
D={}
def load():
    for f in sorted(os.listdir(R+'/festivals')):
        p=f'{R}/festivals/{f}/data.json'
        if os.path.exists(p):
            d=json.load(open(p,encoding='utf8'))
            if isinstance(d,list): D[f]=d
def save():
    for f,d in D.items(): json.dump(d,open(f'{R}/festivals/{f}/data.json','w',encoding='utf8'),ensure_ascii=False)
def stepA():
    n=ok=0
    for fid,d in D.items():
        wp=f'{R}/festivals/{fid}/works.json'; W=json.load(open(wp)) if os.path.exists(wp) else {}
        for o in d:
            if o.get('nonauth') or o.get('bk') or o['u'] in W or not o.get('f'): continue
            nk=norm(o['n'])
            if len(nk.split())<2: continue
            items=gb(f'inauthor:"{o["n"]}"','a_'+o['n'])
            vols=[x for x in items if by(x['volumeInfo'],nk) and x['volumeInfo'].get('title')]
            bio=re.sub(r'[^a-z0-9]','',(o['f']).lower()); seen=set(); out=[]
            ver=any(len(tk(x['volumeInfo']['title']))>=6 and tk(x['volumeInfo']['title']) in bio for x in vols)
            if not ver: continue          # namesakes are common (a Vancouver crime writer is not the poet): only keep a match the bio confirms
            for x in vols:
                vi=x['volumeInfo']; k=tk(vi['title'])
                if not k or k in seen or k not in bio: continue      # only titles the bio itself names
                seen.add(k); y=(vi.get('publishedDate') or '')[:4]
                b={'t':vi['title'],'c':cover(fid,x['id'],vi),'b':3,'i':isbn13(vi)}
                if y.isdigit(): b['y']=int(y)
                if vi.get('publisher'): b['p']=vi['publisher'][:60]
                out.append(b)
                if len(out)>=12: break
            if out: o['bk']=out; ok+=1
            n+=1
    print('A: looked up',n,'authors; added books for',ok,flush=True)
def stepB():
    n=ok=0
    for fid,d in D.items():
        for o in d:
            nk=norm(o['n'])
            for b in o.get('bk') or []:
                if b.get('b')!=1 or b.get('i') or b.get('g'): continue
                last=nk.split()[-1] if nk else ''
                items=gb(f'intitle:"{b["t"]}" inauthor:{last}','b_'+b['t']+'_'+last); n+=1; b['g']=1
                for x in items:
                    vi=x['volumeInfo']
                    if tk(vi.get('title',''))==tk(b['t']) or tk(vi.get('title','')).startswith(tk(b['t'])):
                        if not by(vi,nk) and not any(norm(a).split()[-1:]==nk.split()[-1:] for a in vi.get('authors',[])): continue
                        b['i']=isbn13(vi) or b.get('i','')
                        y=(vi.get('publishedDate') or '')[:4]
                        if y.isdigit() and not b.get('y'): b['y']=int(y)
                        if vi.get('publisher') and not b.get('p'): b['p']=vi['publisher'][:60]
                        if not b.get('c'): b['c']=cover(fid,x['id'],vi)
                        ok+=1; break
    print('B: looked up',n,'bio books; matched',ok,flush=True)
def stepC():
    n=ok=0
    for fid in D:
        wp=f'{R}/festivals/{fid}/works.json'
        if not os.path.exists(wp): continue
        W=json.load(open(wp)); ch=False; names={o['u']:o['n'] for o in D[fid]}
        for u,r in W.items():
            nk=norm(names.get(u,'')); last=nk.split()[-1] if nk else ''
            for w in r['w']:
                if len(w)>3 and w[3]: continue
                while len(w)<5: w.append('')
                items=gb(f'intitle:"{w[0]}" inauthor:{last}','c_'+w[0]+'_'+last); n+=1
                for x in items:
                    vi=x['volumeInfo']
                    if (tk(vi.get('title',''))==tk(w[0]) or tk(vi.get('title','')).startswith(tk(w[0]))) and any(norm(a).split()[-1:]==nk.split()[-1:] for a in vi.get('authors',[])):
                        i=isbn13(vi)
                        if i: w[3]=i; ch=True; ok+=1
                        if vi.get('publisher') and not w[4]: w[4]=vi['publisher'][:60]; ch=True
                        break
        if ch: json.dump(W,open(wp,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print('C: looked up',n,'titles; got an ISBN for',ok,flush=True)
if __name__=='__main__':
    if not KEY: sys.exit('set GBKEY')
    load()
    try:
        for s in STEPS: {'A':stepA,'B':stepB,'C':stepC}[s]()
    except Quota: print('stopped: call cap or daily quota reached after',calls,'calls; run again later (cached answers are reused)')
    save(); print('calls made',calls)
