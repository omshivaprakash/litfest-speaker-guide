"""Weekly health check: do the links the guide depends on still work, and is the live site up?
 - every festival's official site (festivals.json `url`)
 - every press article link in data/press.json
 - the live site itself: front page, festivals.json, service worker
Writes data/link-report.md. A link that answers 403/405/429 (bot protection) is listed as "blocked", not as broken.
Usage: python3 tools/check_links.py [--limit N]   (N: only the first N links of each kind, for a quick try)"""
import json,os,sys,time,datetime,urllib.request,urllib.error,concurrent.futures as cf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); LIVE='https://omshivaprakash.github.io/litfest-speaker-guide/'
UA={'User-Agent':'Mozilla/5.0 (LitFest Guide link check)'}
LIM=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else None
def probe(u):
    for method in ('HEAD','GET'):
        for i in range(2):
            try:
                r=urllib.request.urlopen(urllib.request.Request(u,headers=UA,method=method),timeout=25); return r.status
            except urllib.error.HTTPError as e:
                if method=='HEAD' and e.code in (403,404,405,501): break      # some servers refuse HEAD: try GET
                return e.code
            except Exception as e:
                last=type(e).__name__; time.sleep(1.5)
        else: continue
    return last if 'last' in dir() else 'error'
def run(items):
    with cf.ThreadPoolExecutor(8) as ex: return list(ex.map(lambda x:(x,probe(x[1])),items))
F=json.load(open(R+'/festivals.json',encoding='utf8'))['festivals']; P=json.load(open(R+'/data/press.json',encoding='utf8'))['items']
off=[(f['short'],f['url']) for f in F if f.get('url') and not f.get('archive')]; press=[(i['o']+' ('+i['f']+')',i['u']) for i in P]
if LIM: off,press=off[:LIM],press[:LIM]
out={'official sites':run(off),'press articles':run(press)}
live=[]
try:
    h=urllib.request.urlopen(urllib.request.Request(LIVE,headers=UA),timeout=30).read().decode('utf8','ignore'); live.append(('front page','LitFest Guide' in h))
    d=json.loads(urllib.request.urlopen(urllib.request.Request(LIVE+'festivals.json',headers=UA),timeout=30).read()); live.append(('festivals.json (%d festivals)'%len(d['festivals']),len(d['festivals'])>20))
    live.append(('service worker',urllib.request.urlopen(urllib.request.Request(LIVE+'sw.js',headers=UA),timeout=30).status==200))
except Exception as e: live.append(('live site reachable (%s)'%type(e).__name__,False))
lines=[f"Link check {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%MZ}\n"]; bad=0
lines.append('Live site: '+', '.join(('OK ' if ok else 'PROBLEM ')+n for n,ok in live)+'\n'); bad+=sum(1 for _,ok in live if not ok)
for k,res in out.items():
    ok=[x for x in res if isinstance(x[1],int) and x[1]<400]; blk=[x for x in res if x[1] in (403,405,429)]; broken=[x for x in res if x not in ok and x not in blk]
    lines.append(f"{k}: {len(ok)} OK, {len(blk)} blocked by the site's bot protection, {len(broken)} broken\n")
    for (n,u),c in broken: lines.append(f"- BROKEN {n}: {u} ({c})\n"); bad+=1
open(R+'/data/link-report.md','w',encoding='utf8').write(''.join(lines)+('\nAll good.\n' if not bad else ''))
print(''.join(lines)); sys.exit(0)
