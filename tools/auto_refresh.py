"""Daily refresh, meant to run unattended (GitHub Actions: .github/workflows/daily-refresh.yml).
What it does, in order, and only ever ADDS or corrects - nothing the maintainers enriched (books, ages, picks) is overwritten:
 1. check_updates.py: compare every festival's live speaker list with the last snapshot.
 2. New speakers: for festivals with a safe recipe below, add the new people (with photos) and, for BLF, the schedule page's sessions.
 3. Event dates: read the official site's front page for a date range; update start/end/dates when a festival has no dates, has ended,
    or its dates were still "to be confirmed". Conservative: the range must be in the future, within 14 months, and appear on the page at least twice.
 4. If anything changed: refresh books for the new people, author flags, combined history, language view, home-page totals, check_updates baseline, build stamp.
 5. Write data/auto-refresh.md (what changed, what needs a person).
Usage: python3 tools/auto_refresh.py [--dry] [--force id,id]    (--dry prints what it would do and changes nothing; --force runs those festivals' recipes even when
the speaker diff shows nothing new, used by event_watch.py in the week before and during an event so schedules and late additions are picked up)"""
import json,os,re,sys,subprocess,datetime,urllib.request,html,tempfile,shutil
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); T=os.path.join(R,'tools')
FORCE=[x for x in (sys.argv[sys.argv.index('--force')+1] if '--force' in sys.argv else '').split(',') if x]
DRY='--dry' in sys.argv; TODAY=datetime.date.today(); LOG=[]; TODO=[]; CHANGED=set()
UA={'User-Agent':'Mozilla/5.0 (LitFest Guide daily refresh)'}
def run(*cmd,check=True):
    print('$',' '.join(cmd),flush=True)
    return subprocess.run(list(cmd),cwd=R,check=check,capture_output=False)
def get(u,t=45):
    for _ in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read().decode('utf8','ignore')
        except Exception: pass
    return ''
def save(u,dest):
    h=get(u); open(dest,'w',encoding='utf8').write(h); return bool(h)
# ---------- 2. speaker recipes ----------
def r_blf():
    run('python3',f'{T}/add_blf_new.py'); run('python3',f'{T}/add_blf_sessions.py')
def merge(fid,*builder):
    run('python3',f'{T}/merge_new_speakers.py',fid,*builder)
def r_clf(): merge('clf','python3',f'{T}/build_clf.py')
def r_koshala(): merge('koshala','python3',f'{T}/build_koshala.py')
def r_jlf():
    d=tempfile.mkdtemp(prefix='jlf_')
    for y in range(2018,2028): save(f'https://api.jaipurliteraturefestival.org/api/authorsPage?lang=en&limit=1000&year={y}&skip=0&search=',f'{d}/y{y}.json')
    merge('jlf','python3',f'{T}/build_jlf.py',d); shutil.rmtree(d,True)
def r_hlf():
    d=tempfile.mkdtemp(prefix='hlf_')
    for p in ['speakers','moderators','speakers-2026','speakers-2025','speakers-2024','speakers-2023','speakers-2022','speakers-2021','anuvaad-speakers-2022','kaavya-dhaara-speakers-2022']:
        save(f'https://hydlitfest.org/{p}/',f'{d}/{p}.html')
    merge('hlf','python3',f'{T}/build_hlf.py',d); shutil.rmtree(d,True)
def r_bplf():
    d=tempfile.mkdtemp(prefix='bplf_')
    for y in range(2019,2028): save(f'https://bhopalliteraturefestival.com/event/blf-{y}/speakers',f'{d}/sp{y}.html')
    merge('bplf','python3',f'{T}/build_bhopal.py',d); shutil.rmtree(d,True)
def r_wlf(): merge('wlf','python3',f'{T}/build_wlf.py')
def r_mbifl(): merge('mbifl','python3',f'{T}/build_mbifl.py')
RECIPES={'blf':r_blf,'clf':r_clf,'koshala':r_koshala,'jlf':r_jlf,'hlf':r_hlf,'bplf':r_bplf,'wlf':r_wlf,'mbifl':r_mbifl}
# ---------- 3. dates ----------
MON={m:i+1 for i,m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'])}
def mo(s): return MON.get(s[:3].lower())
def ranges(text):
    out=[]
    for m in re.finditer(r'\b(\d{1,2})\s*(?:st|nd|rd|th)?\s*[–—-]\s*(\d{1,2})\s*(?:st|nd|rd|th)?\s+([A-Za-z]{3,9})\.?,?\s+(20\d\d)\b',text):
        d1,d2,mn,y=int(m.group(1)),int(m.group(2)),mo(m.group(3)),int(m.group(4))
        if mn: out.append((datetime.date(y,mn,d1),datetime.date(y,mn,d2)))
    for m in re.finditer(r'\b(\d{1,2})\s+([A-Za-z]{3,9})\s*[–—-]\s*(\d{1,2})\s+([A-Za-z]{3,9})\.?,?\s+(20\d\d)\b',text):
        m1,m2,y=mo(m.group(2)),mo(m.group(4)),int(m.group(5))
        if m1 and m2: out.append((datetime.date(y,m1,int(m.group(1))),datetime.date(y,m2,int(m.group(3)))))
    for m in re.finditer(r'\b([A-Za-z]{3,9})\.?\s+(\d{1,2})\s*(?:[–—-]|to)\s*(\d{1,2}),?\s+(20\d\d)\b',text):
        mn,y=mo(m.group(1)),int(m.group(4))
        if mn: out.append((datetime.date(y,mn,int(m.group(2))),datetime.date(y,mn,int(m.group(3)))))
    ok=[]
    for a,b in out:
        try:
            if a<=b and (b-a).days<=10: ok.append((a,b))
        except Exception: pass
    return ok
def fmt(a,b):
    return f"{a.day}–{b.day} {a.strftime('%b')} {a.year}" if a.month==b.month else f"{a.day} {a.strftime('%b')}–{b.day} {b.strftime('%b')} {b.year}"
def date_updates(F):
    ch=[]
    for f in F:
        if f.get('archive') or not f.get('url'): continue
        needs=(not f.get('start')) or f.get('tbc') or (f.get('end') and datetime.date.fromisoformat(f['end'])<TODAY)
        if not needs: continue
        h=get(f['url']); txt=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S))))
        rs=[r for r in ranges(txt) if r[0]>TODAY and (r[0]-TODAY).days<=430]
        if not rs: continue
        cnt={}
        for r in rs: cnt[r]=cnt.get(r,0)+1
        best=max(cnt,key=lambda r:(cnt[r],-r[0].toordinal()))
        if cnt[best]<2: TODO.append(f"{f['short']}: the site shows {fmt(*best)} once only, so it was not applied. Check by hand."); continue
        if f.get('start')==best[0].isoformat() and f.get('end')==best[1].isoformat() and not f.get('tbc'): continue
        ch.append((f,best))
    return ch
# ---------- main ----------
def main():
    run('python3',f'{T}/check_updates.py',check=False)
    U=json.load(open(R+'/data/updates.json',encoding='utf8'))['festivals']
    if any(str(v.get('status','')).startswith('fetch') for v in U.values()):      # sites fail now and then: one more try before giving up
        import time; time.sleep(30); run('python3',f'{T}/check_updates.py',check=False); U=json.load(open(R+'/data/updates.json',encoding='utf8'))['festivals']
    todo=[fid for fid,v in U.items() if fid in RECIPES and (v.get('not_in_app') or v.get('added') or fid in FORCE) and not str(v.get('status','')).startswith('fetch')]
    for fid,v in U.items():
        if str(v.get('status','')).startswith('fetch'): TODO.append(f"{v.get('name',fid)}: {v.get('status')}")
        elif (v.get('not_in_app') or v.get('added')) and fid not in RECIPES: TODO.append(f"{v.get('name',fid)}: {len(v.get('not_in_app') or v.get('added') or [])} new names, no automatic recipe yet")
    FJ=json.load(open(R+'/festivals.json',encoding='utf8')); F=FJ['festivals']
    dch=date_updates(F)
    print('speaker refresh planned for:',todo); print('date updates planned:',[(f['id'],fmt(*b)) for f,b in dch])
    if DRY: print('\nTO DO BY HAND:',*TODO,sep='\n- '); return
    for fid in todo:
        try:
            RECIPES[fid](); CHANGED.add(fid); nn=(U[fid].get('not_in_app') or U[fid].get('added') or [])
            LOG.append(f"{fid}: new speakers added ({', '.join(nn[:6])}{'…' if len(nn)>6 else ''})" if nn else f"{fid}: refreshed from the site (event is close)")
        except Exception as e: TODO.append(f"{fid}: automatic refresh failed ({type(e).__name__}); needs a person")
    for f,b in dch:
        old=f.get('dates'); f['start']=b[0].isoformat(); f['end']=b[1].isoformat(); f['dates']=fmt(*b); f.pop('tbc',None); CHANGED.add(f['id'])
        LOG.append(f"{f['id']}: dates now {fmt(*b)} (was {old})")
    if dch: json.dump(FJ,open(R+'/festivals.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    if CHANGED:
        ids=[c for c in sorted(CHANGED) if os.path.exists(f'{R}/festivals/{c}/data.json')]
        if ids: run('python3',f'{T}/build_works.py',*ids,check=False)
        for s in ('fix_author_flag','drop_placeholder_photos','build_index','build_languages','build_home_stats'):
            run('python3',f'{T}/{s}.py',check=False)
        run('python3',f'{T}/check_updates.py',check=False)
        run('python3',f'{T}/stamp.py',check=False)
    with open(R+'/data/auto-refresh.md','w',encoding='utf8') as fh:
        fh.write(f"Automatic refresh {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%MZ}\n\n"+('Changed:\n'+''.join(f'- {x}\n' for x in LOG) if LOG else 'Nothing changed.\n')+('\nNeeds a person:\n'+''.join(f'- {x}\n' for x in TODO) if TODO else ''))
    print(open(R+'/data/auto-refresh.md',encoding='utf8').read())
main()
