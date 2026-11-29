"""Add year (y) and publisher (p) to books that were named in a bio (b:1) when the bio says so right next to the title:
"Title (Publisher, 2023)", "Title (2021)", "Title, published by Publisher in 2020". Only text in the bio itself is used.
Usage: python3 tools/bio_book_details.py"""
import json,glob,re,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
PUB=r"[A-Z][A-Za-z0-9&.’'\- ]{2,45}"
def clean(p):
    p=re.split(r'\.\s|,|;| in (?:19|20)\d\d| and | was | is | has | which | that | where | with ',p)[0].strip(' .')
    p=re.sub(r'^(?:Swiss|German|UK|Indian) publisher ','',p)
    return p if 2<len(p)<=40 and p not in('Penguin Boo',) else None
def find(bio,title):
    i=bio.find(title)
    if i<0:
        i=bio.lower().find(title.lower())
        if i<0: return None,None
    a=bio[i+len(title):i+len(title)+130]
    m=re.match(r"[\s,\"'”’)]*\((?:("+PUB+r"),\s*)?((?:19|20)\d\d)\)",a)
    if m: return int(m.group(2)),(m.group(1) or '').strip() or None
    y=p=None
    s=bio[max(0,i-60):i+len(title)+160]
    m=re.search(r"published (?:by|with) ("+PUB+r")(?: in ((?:19|20)\d\d))?",s)
    if m: p=m.group(1).strip(' ,.'); y=int(m.group(2)) if m.group(2) else None
    if not y:
        m=re.match(r"[\s,\"'”’]*\(((?:19|20)\d\d)\)",a)
        if m: y=int(m.group(1))
    return y,p
n=ny=npub=0
for f in sorted(glob.glob(R+'/festivals/*/data.json')):
    d=json.load(open(f,encoding='utf8'))
    if isinstance(d,dict): continue
    ch=False
    for o in d:
        bio=o.get('f') or ''
        for b in o.get('bk') or []:
            if b.get('b')!=1: continue
            b.pop('y',None); b.pop('p',None)
            n+=1; y,p=find(bio,b['t'])
            p=clean(p) if p else None
            if y: b['y']=y; ny+=1; ch=True
            if p: b['p']=p; npub+=1; ch=True
    if ch: json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False)
print(n,'bio books checked;',ny,'got a year;',npub,'got a publisher')
