"""Attach the CLF Literati 2026 programme (tools/history_src/clf_2026_sessions.json, read from the official schedule images) to each speaker's
`s` list as [2026, title]. A speaker matches when their normalised name equals a listed participant. Existing entries are kept.
Usage: python3 tools/add_clf_sessions.py"""
import json,os,sys,re
sys.path.insert(0,os.path.dirname(__file__))
from pastlib import norm
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
S=json.load(open(R+'/tools/history_src/clf_2026_sessions.json',encoding='utf8'))['sessions']
d=json.load(open(R+'/festivals/clf/data.json',encoding='utf8')); by={}
for s in S:
    for w in s['who']: by.setdefault(norm(w),[]).append(s['title'])
n=0;hit=set()
for o in d:
    k=norm(o['n']); ts=by.get(k,[]); hit.add(k)
    have={x[1] for x in o['s'] if x[0]==2026}
    for t in ts:
        if t not in have: o['s'].append([2026,t]); n+=1
json.dump(d,open(R+'/festivals/clf/data.json','w',encoding='utf8'),ensure_ascii=False)
print(n,'speaker-session links; schedule names not matched to a speaker:',sorted(set(by)-hit))
