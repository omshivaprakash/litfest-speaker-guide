"""Add Green Literature Festival (6th edition, Saturday 5 December 2026, Century Club, Cubbon Park, Bengaluru) as a programme festival.
Dates and venue are from the homepage banner; the programme is the site's own 'Schedule - Tentative' page (greenlitfest.com/schedule-2026/), typed in here.
Photos come from the speaker images on the homepage, matched by file name. Idempotent. Usage: python3 tools/add_greenlit.py"""
import json,os,re,io,difflib,urllib.request
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); B=R+'/festivals/greenlit/'; os.makedirs(B+'ph',exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (LitFest Guide)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=45).read()
# forum 1 Wadiyar Hall, 2 ATREE Hall 2, 3 Hall 3 (Sampige Village)
S=[
(1,'10:00–10:20','Welcome keynote','Welcome keynote by Harini Nagendra','Keynote',[('p','Harini Nagendra')]),
(1,'10:20–10:50','How to be a Climate Optimist: Open House','Can societies reverse the trajectory of climate change without falling into despair?','Talk',[('p','Aakash Ranison')]),
(1,'11:00–11:30','Stories from the Hinterlands','Highlands of Central India, and the communities connected to the land','Talk',[('p','Aniruddha Dhamorikar')]),
(1,'11:30–12:00','Rooted: Belonging and Environmental Rights in Literature','Oral history, indigenous storytelling and translating ecological knowledge','Conversation',[('p','Hansda Sowvendra Shekhar'),('p','Monisha Raman')]),
(1,'12:00–12:40','Who Speaks for the Earth? Decolonising Nature Writing in Fiction','Does Indian fiction move beyond Eurocentric nature tropes?','Panel',[('p','Volga'),('p','Narasimha Kumar'),('c','Ramesh Karthik Nayak')]),
(1,'12:40–1:10','Why Pasts are Vital to Nature’s Present','Mahesh Rangarajan in conversation with Harini Nagendra','Conversation',[('p','Mahesh Rangarajan'),('c','Harini Nagendra')]),
(1,'1:50–2:30','Photo Story Competition','Presented by the Naturalist School','Competition',[('p','Harish Vasudevan')]),
(1,'2:30–3:15','A Nature Manifesto for Bengaluru’s Master Plan','Panel on nature in the city’s planning','Panel',[('p','Smita Singh'),('p','Revathy Ashok'),('p','Jaya Dhindaw'),('p','Benedict Paramanand')]),
(1,'3:30–4:30','A Life Without Boundaries: The Story of Migratory Harriers','For students and adults, at the ATREE hall','Talk',[]),
(1,'4:30–5:30','Ecopoetry Under the Trees','Grand Evening poetry session','Poetry',[('p','Junuka Deshpande'),('p','Jhilam Chattaraj'),('p','Ramesh Karthik Nayak'),('m','Manvel Alur')]),
(1,'5:30–6:30','Book Launches','Grand Evening','Ceremony',[]),
(1,'6:30–7:30','Green Honour Book Awards 2026','Grand Evening','Ceremony',[]),
(2,'11:00–12:30','Interactive Workshop: Story Mapping (age 8 to 12)','Workshop for children','Workshop',[('p','Harini M S')]),
(2,'12:30–1:00','The Road Less Travelled','Shivya Nath on sustainable travel, followed by a conversation with Shruti Sharma','Talk',[('p','Shivya Nath'),('p','Shruti Sharma')]),
(2,'2:00–2:30','Reclaiming Earth and Kin: Women and Environment','Art, myth and folklore in an ecologically balanced society','Conversation',[('p','Sharanya Manivannan'),('p','Srivi Kalyan')]),
(2,'3:30–5:00','Imagine, Design, Transform: A New World for a Young Generation','Workshop for teachers','Workshop',[('p','Srivi Kalyan'),('p','Harini M S'),('p','Preethi Rukmani')]),
(3,'10:30–12:00','Nature and Design Workshop for Students (age 10 to 14)','By the MAHE-IETO Centre of Excellence in DWEEPA, Srishti Manipal Institute','Workshop',[('p','Raghuram RP'),('p','Anjali Sharma')]),
(3,'12:30–1:00','Art from E-waste','Contemporary eco-art from discarded material','Talk',[('p','Vishwanath Mallabadi'),('m','Manvel Alur')]),
(3,'2:00–3:00','Workshop: Nature Journaling (age 12 to 14)','Workshop for children','Workshop',[('p','Lakshmi Selvakumaran')]),
(3,'3:00–4:00','GLF Open Mic for All','Open mic','Open mic',[]),
]
D={'sessions':[{'d':5,'f':f,'t':t,'k':k,'e':e,'th':th,'pp':[list(x) for x in pp]} for f,t,k,e,th,pp in S],'en':{},
 'forums':[{'id':1,'k':'Wadiyar Hall','e':'Wadiyar Hall'},{'id':2,'k':'ATREE Hall 2','e':'ATREE Hall 2'},{'id':3,'k':'Hall 3 (Sampige Village)','e':'Hall 3 (Sampige Village)'}],
 'days':[{'d':5,'l':'Sat 5 Dec'}],'forumLabel':'hall','themeLabel':'format'}
# photos from the homepage, matched by file name
TITLE={'dr','prof','mr','ms','mrs','sri','smt'}
def key(s):
    w=re.sub(r'[^a-z ]',' ',s.lower()).split(); return ''.join(sorted(x for x in w if len(x)>1 and x not in TITLE and x not in('resized','scaled')))
h=get('https://greenlitfest.com/').decode('utf8','ignore'); imgs={}
for u in re.findall(r'(https://greenlitfest\.com/wp-content/uploads/20\d\d/\d\d/[^"\' )]+\.(?:jpg|jpeg|png))',h):
    if re.search(r'-\d+x\d+\.|banner|logo|corrected|correcetd|BPAC',u,re.I): continue
    fn=os.path.splitext(u.rsplit('/',1)[1])[0]; fn=re.sub(r'^\d+-','',fn); imgs.setdefault(key(fn.replace('-',' ')),u)
names=sorted({n for s in S for _,n in s[5]}); K={key(n):n for n in names}; bios={}; miss=[]
for k,name in K.items():
    u=imgs.get(k) or (imgs[m[0]] if (m:=difflib.get_close_matches(k,list(imgs),1,0.85)) else None)
    if not u: miss.append(name); continue
    dest='ph/'+re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')+'.webp'
    if not os.path.exists(B+dest):
        try: im=Image.open(io.BytesIO(get(u))).convert('RGB'); im.thumbnail((260,260)); im.save(B+dest,'WEBP',quality=78,method=6)
        except Exception as e: miss.append(name+' (download failed)'); continue
    bios[name]={'b':'','ph':dest}
D['bios']=bios
json.dump(D,open(B+'data.json','w',encoding='utf8'),ensure_ascii=False)
json.dump({'2026':names},open(B+'history.json','w',encoding='utf8'),ensure_ascii=False)
if not os.path.exists(B+'logo.png'):
    Image.open(io.BytesIO(get('https://greenlitfest.com/wp-content/uploads/2026/11/Green-Lit-Fest-Logo-with-tagline-scaled.png'))).convert('RGBA').resize((600,134)).save(B+'logo.png')
p=R+'/festivals.json'; J=json.load(open(p,encoding='utf8'))
if not any(f['id']=='greenlit' for f in J['festivals']):
    J['festivals'].insert(3,{"id":"greenlit","type":"programme","status":"live","name":"Green Literature Festival","short":"Green Lit Fest","year":2026,"dates":"5 Dec 2026","venue":"Century Club, Cubbon Park, Bengaluru","sub":"6th edition. Entry free","url":"https://greenlitfest.com/","logo":"festivals/greenlit/logo.png","base":"festivals/greenlit/","updated":"Dec 2026 (programme from the festival site’s tentative schedule)","ab":"GLF","start":"2026-12-05","end":"2026-12-05","state":"Karnataka","country":"India","city":"Bengaluru","lat":12.97,"lon":77.59})
    json.dump(J,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(S),'sessions,',len(names),'people,',len(bios),'photos; without photo:',', '.join(miss))
