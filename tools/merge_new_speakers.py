"""Refresh a festival WITHOUT losing anything: run its builder (which rewrites the folder), then keep the old folder and only append speakers
that are new (by normalised name), with their photos, plus the rebuilt history.json names and stats.json.
Books, ages, picks and every other enrichment on existing records stay as they were.
Usage: python3 tools/merge_new_speakers.py <festival id> <builder command words...>
  e.g.  python3 tools/merge_new_speakers.py koshala python3 tools/build_koshala.py"""
import sys,os,json,shutil,subprocess,re,html,unicodedata,tempfile
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','festivals'); fid=sys.argv[1]; cmd=sys.argv[2:]
D=os.path.join(R,fid)
def norm(n):
    n=unicodedata.normalize('NFKD',html.unescape(n)).encode('ascii','ignore').decode().lower()
    n=re.sub(r'\b(dr|prof|professor|mr|ms|mrs|shri|smt|sir|adv|fr|rev|justice)\b\.?',' ',n); return re.sub(r'\s+',' ',re.sub(r'[^a-z ]',' ',n)).strip()
bak=tempfile.mkdtemp(prefix='keep_'); keep=os.path.join(bak,fid); shutil.copytree(D,keep)
try:
    subprocess.run(cmd,check=True,cwd=os.path.join(R,'..'))
    fresh=json.load(open(D+'/data.json',encoding='utf8')); fh=json.load(open(D+'/history.json',encoding='utf8')) if os.path.exists(D+'/history.json') else {}
    fs=json.load(open(D+'/stats.json',encoding='utf8')) if os.path.exists(D+'/stats.json') else None
    fresh_ph={o['n']:o for o in fresh}
    freshdir=os.path.join(bak,'fresh'); shutil.copytree(D,freshdir)
finally:
    shutil.rmtree(D); shutil.copytree(keep,D)
old=json.load(open(D+'/data.json',encoding='utf8')); have={norm(o['n']) for o in old}
new=[o for o in fresh if norm(o['n']) not in have]
for o in new:
    for k in ('ph',):
        if o.get(k) and os.path.exists(os.path.join(freshdir,o[k])):
            os.makedirs(os.path.dirname(os.path.join(D,o[k])),exist_ok=True); shutil.copy2(os.path.join(freshdir,o[k]),os.path.join(D,o[k]))
    if o.get('bk') is None: o['bk']=[]
old+=new; old.sort(key=lambda o:o['n'].lower()); json.dump(old,open(D+'/data.json','w',encoding='utf8'),ensure_ascii=False)
hp=D+'/history.json'; oh=json.load(open(hp,encoding='utf8')) if os.path.exists(hp) else {}
for y,ns in fh.items():
    cur=oh.setdefault(y,[]); seen={norm(n) for n in cur}
    for n in ns:
        if norm(n) not in seen: cur.append(n); seen.add(norm(n))
    oh[y]=sorted(cur,key=str.lower)
if oh: json.dump(oh,open(hp,'w',encoding='utf8'),ensure_ascii=False)
if fs is not None and (fs.get('per') or not os.path.exists(D+'/stats.json')): json.dump(fs,open(D+'/stats.json','w',encoding='utf8'))   # a failed fetch gives empty stats: keep the old ones then
shutil.rmtree(bak)
print(fid,'added',len(new),'new speakers:',[o['n'] for o in new])
