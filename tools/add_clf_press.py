"""Add the news coverage CLF Literati lists on clfliterati.com/blogs (articles from other outlets: its own blog posts and videos are left out) to data/press.json.
Only headline, outlet, year and link are kept, the same as the other festivals. Re-running replaces the CLF items. Usage: python3 tools/add_clf_press.py"""
import re,json,html,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from pastlib import get
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
src=open(R+'/tools/press_study.py',encoding='utf8').read(); TOPICS=eval(re.search(r'^TOPICS=(\[.*?\])\s*$',src,re.M|re.S).group(1))
h=get('https://www.clfliterati.com/blogs') or ''
d=json.loads(re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',h,re.S).group(1))['props']['pageProps']
OUT={'The Week':('English','national'),'Hindustan Times':('English','national'),'The Tribune':('English','regional'),'The Indian Express':('English','national'),'The Statesman':('English','national'),'Babushahi':('English','regional'),'ThePrint':('English','national'),'India ePost':('English','regional'),'The New Publishing Standard':('English','trade'),'IANS':('English','national'),'India Today':('English','national'),'Dainik Savera':('Punjabi','regional'),'Dainik Tribune':('Hindi','regional'),'News Nation':('Hindi','national'),'Punjab Kesari':('Hindi','regional'),'Navbharat Times':('Hindi','national')}
items=[];seen=set()
for a in d['articles']:
    o=a['publisher']
    if o not in OUT or not a.get('url') or a['url'] in seen: continue
    seen.add(a['url']); t=html.unescape(a['title']).strip(); iso=a.get('isoDate') or ''
    y=int(iso[:4]) if iso[:4].isdigit() else int(a.get('year') or 2026)
    items.append({'f':'clf','y':y,'o':o,'l':OUT[o][0],'k':OUT[o][1],'h':t,'u':a['url'],'t':[x[0] for x in TOPICS if re.search(x[1],t,re.I)] or ['Books & writers'],'s':[]})
P=json.load(open(R+'/data/press.json',encoding='utf8')); P['items']=[i for i in P['items'] if i['f']!='clf']+items
P['fest']['clf']='Chandigarh'
json.dump(P,open(R+'/data/press.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print(len(items),'CLF articles added;',len(P['items']),'in total')
