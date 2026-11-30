"""Add the 2026 sessions from the BLF schedule page (bangaloreliteraturefestival.org/year-2026/schedule/) to each speaker's `s` list as [2026, title].
Sessions are read from the schedule table cells ("6:45 pm<br/><strong>Title</strong><br/>Names"); a speaker is attached when their normalised name
appears in the names text. Existing entries are kept; nothing is removed. Usage: python3 tools/add_blf_sessions.py"""
import re,json,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from pastlib import get,clean,norm
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','festivals','blf')
h=get('https://bangaloreliteraturefestival.org/year-2026/schedule/') or ''
S={}
for t,title,who in re.findall(r'(\d{1,2}:\d\d [ap]m)<br/><strong>(.*?)</strong>(?:<br/>(.*?))?</td>',h,re.S):
    title=clean(title); who=clean(re.sub(r'<br/>',' ',who or ''))
    if title and who: S.setdefault(title,set()).add(norm(who))
for m in re.finditer(r'<h2 class="session-title">(.*?)</h2>(?:<div class="session-short-description">(.*?)</div>)?',h,re.S):
    title=clean(m.group(1)); who=clean(m.group(2) or '')
    if title and who: S.setdefault(title,set()).add(norm(who))
d=json.load(open(R+'/data.json',encoding='utf8')); n=people=0
for o in d:
    nk=norm(o['n'])
    if len(nk.split())<2: continue
    got=[t for t,ws in S.items() if any(re.search(r'(?<![a-z])'+re.escape(nk)+r'(?![a-z])',w) for w in ws)]
    have={x[1] for x in o['s'] if x[0]==2026}
    new=[t for t in got if t not in have]
    if new:
        o['s']+= [[2026,t] for t in new]; n+=len(new); people+=1
json.dump(d,open(R+'/data.json','w',encoding='utf8'),ensure_ascii=False)
print(len(S),'sessions on the page;',n,'speaker-session links added for',people,'speakers')
