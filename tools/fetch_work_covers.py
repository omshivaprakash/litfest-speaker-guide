"""Download small local covers for titles in festivals/<id>/works.json (Open Library cover ids, element 5 of each title).
Only the first N titles per person (they are ordered by how many editions exist, so the best known come first); thumbnails are 64px wide JPEGs
saved as festivals/<id>/bk/c<coverid>.jpg. Safe to re-run: files that exist are skipped. Usage: python3 tools/fetch_work_covers.py [N=8] [festival ids...]"""
import json,os,sys,io,time,urllib.request,concurrent.futures as cf
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','festivals'); UA={'User-Agent':'litfest-speaker-guide/1.0 (open data project)'}
N=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 8; ids=[a for a in sys.argv[1:] if not a.isdigit()] or sorted(f for f in os.listdir(R) if os.path.exists(f'{R}/{f}/works.json'))
def get(job):
    fid,cid=job; fn=f'{R}/{fid}/bk/c{cid}.jpg'
    if os.path.exists(fn): return 1
    for i in range(2):
        try:
            r=urllib.request.urlopen(urllib.request.Request(f'https://covers.openlibrary.org/b/id/{cid}-M.jpg?default=false',headers=UA),timeout=40).read()
            im=Image.open(io.BytesIO(r)).convert('RGB')
            if im.size[0]<50: return 0
            im.thumbnail((64,96)); os.makedirs(os.path.dirname(fn),exist_ok=True); im.save(fn,'JPEG',quality=60,optimize=True); return 1
        except Exception: time.sleep(1)
    return 0
jobs=[];seen=set()
for fid in ids:
    W=json.load(open(f'{R}/{fid}/works.json',encoding='utf8'))
    for r in W.values():
        for w in r['w'][:N]:
            if len(w)>5 and w[5] and (fid,w[5]) not in seen: seen.add((fid,w[5])); jobs.append((fid,w[5]))
print(len(jobs),'covers to fetch',flush=True)
with cf.ThreadPoolExecutor(6) as ex: ok=sum(ex.map(get,jobs))
print('saved/kept',ok,'of',len(jobs))
# keep a cover id only where a file exists, so the app never asks for a missing image
for fid in ids:
    fp=f'{R}/{fid}/works.json'; W=json.load(open(fp,encoding='utf8')); ch=False
    for r in W.values():
        for k,w in enumerate(r['w']):
            if len(w)>5 and w[5] and not os.path.exists(f'{R}/{fid}/bk/c{w[5]}.jpg'): w[5]=0; ch=True
    if ch: json.dump(W,open(fp,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
