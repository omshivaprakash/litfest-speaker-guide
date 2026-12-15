"""Event watch: festivals that are about to happen get an extra, forced refresh from their own site.
Windows (days until the start date, or the event is on right now):
  week ahead   7 or 6 days before the first day
  just before  2, 1 or 0 days before, and every day while the event runs
Prints the ids in a window, comma separated, to stdout (the workflow passes them to `auto_refresh.py --force`), and writes data/event-watch.md:
which festivals are in which window, which have an automatic recipe (new speakers and the BLF schedule are pulled from the site), and which
need a person to look at the portal because no automatic recipe exists yet.
Works for any guide that keeps a festivals.json with id, start, end, url (the film-festival guides use the same file).
Usage: python3 tools/event_watch.py [--today YYYY-MM-DD]"""
import json,os,sys,datetime
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
today=datetime.date.fromisoformat(sys.argv[sys.argv.index('--today')+1]) if '--today' in sys.argv else datetime.date.today()
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
try:
    src=open(R+'/tools/auto_refresh.py',encoding='utf8').read(); import re
    recipes=set(re.findall(r"RECIPES=\{([^}]*)\}",src)[0].replace("'",'').replace(' ','').replace('r_','').split(',')) if 'RECIPES=' in src else set()
    recipes={x.split(':')[0] for x in recipes if x}
except Exception: recipes=set()
F=json.load(open(R+'/festivals.json',encoding='utf8'))['festivals']; rows=[]
for f in F:
    if f.get('archive') or not f.get('start'): continue
    s=datetime.date.fromisoformat(f['start']); e=datetime.date.fromisoformat(f.get('end') or f['start']); d=(s-today).days
    if d in (7,6): w='week ahead'
    elif 0<=d<=2: w='just before'
    elif s<=today<=e: w='on now'
    else: continue
    rows.append((f,w,d))
ids=[f['id'] for f,_,_ in rows if f['id'] in recipes]
lines=[f"Event watch {today:%Y-%m-%d}\n\n"]
if not rows: lines.append('No festival starts within the next week or is on today.\n')
for f,w,d in rows:
    when=f"starts in {d} day{'s' if d!=1 else ''}" if d>0 else ('starts today' if d==0 else f"day {1-d} of the event")
    auto='refreshed from its site automatically' if f['id'] in recipes else 'NO automatic recipe: a person should check the portal'
    lines.append(f"- {f['name']} ({w}): {when}, {f.get('dates','')}. {auto}. Site: {f.get('url') or 'none listed'}\n")
open(R+'/data/event-watch.md','w',encoding='utf8').write(''.join(lines))
print(','.join(ids))
sys.stderr.write(''.join(lines))
