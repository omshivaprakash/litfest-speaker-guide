"""Recompute who counts as an author (the `nonauth` flag in festivals/<id>/data.json).
The builders set the flag from one primary role, so a scholar, journalist, translator or filmmaker who has written books was marked "not an author".
A person is an author when ANY of these holds: a book from their bio or Google Books is listed for them, or a verified Open Library list exists in works.json,
or their bio says they wrote/authored a book (author of, has authored, has written, his/her first/latest/debut book or novel, books include, has published N books).
Roles are never changed: a scholar who writes stays a Scholar and also gets the Author mark. People whose bio only mentions books in passing are not flipped.
Usage: python3 tools/fix_author_flag.py [--dry]"""
import json,glob,os,re,sys,collections
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','festivals')
SAY=re.compile(r"\bauthor of\b|\bauthored\b|\bis (?:also )?(?:an? )?(?:\w+[ -]){0,3}author\b|\bhas written\b|\bhave written\b|\b(?:his|her|their) (?:first|latest|debut|new|recent|forthcoming|upcoming|second|third|forthcoming|most recent) (?:book|novel|collection|memoir|poetry collection)|\bbooks? (?:include|includes|titled|called)\b|\bhas published (?:\w+ )?(?:books|novels|collections|poetry collections)|\b(?:co-)?authored (?:the )?(?:book|books)|\bwriter of\b|\bpublished (?:\d+|several|many|numerous|over \d+) (?:books|works|novels)",re.I)
dry='--dry' in sys.argv; flipped=collections.Counter(); ex=[]; tot=0
for f in sorted(glob.glob(R+'/*/data.json')):
    fid=f.split('/')[-2]; d=json.load(open(f,encoding='utf8'))
    if not isinstance(d,list): continue
    wp=f'{R}/{fid}/works.json'; W=json.load(open(wp,encoding='utf8')) if os.path.exists(wp) else {}
    ch=False
    for o in d:
        if not o.get('nonauth'): continue
        w=W.get(o.get('u')); has=any(b.get('b') in (1,3) for b in (o.get('bk') or [])) or bool(w and w.get('m')==1)   # a lone Open Library title match on a bare name is not enough
        says=bool(SAY.search(o.get('f') or ''))
        if has or says:
            o['nonauth']=0; ch=True; flipped[o.get('role')]+=1; tot+=1
            if len(ex)<14: ex.append((fid,o['n'],o.get('role'),'books' if has else 'bio'))
    if ch and not dry: json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False)
print(tot,'people now counted as authors;',dict(flipped.most_common(10))); print(ex)
