"""List regional literature festivals and sahitya sammelanas found in the December 2026 gap check, as upcoming ("soon") festivals.
Dates are taken from the festival's own site where one exists (Brahmaputra Literature Festival, Dibrugarh University International Literature Festival);
for the others no official site could be found, so they are marked work in progress, with the source of any date in the note.
Idempotent: an id already in festivals.json is left alone. Usage: python3 tools/add_regional_festivals.py"""
import json,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
NEW=[
 {"id":"brahmaputra","name":"Brahmaputra Literature Festival","short":"Brahmaputra","ab":"BRL","year":2027,"dates":"27–31 Jan 2027","start":"2027-01-27","end":"2027-01-31","venue":"USTM Campus, Ri-Bhoi","url":"https://brahmaputraliteraturefestival.com/","state":"Meghalaya","country":"India","city":"Ri-Bhoi","lat":26.11,"lon":91.87,"logo":"festivals/brahmaputra/logo.png",
  "note":"Run by the Adharxila Trust to celebrate the literature and culture of Assam and Northeast India. The 2027 edition, themed ‘Sustaining the Future’, is at the USTM campus in Meghalaya (earlier editions were in Assam and, in 2025, at the New Delhi World Book Fair). The official site says speakers are “soon to be added”, so this page will fill in when they are."},
 {"id":"duilf","name":"Dibrugarh University International Literature Festival (DUILF)","short":"Dibrugarh","ab":"DUI","year":2027,"dates":"17–20 Feb 2027","start":"2027-02-17","end":"2027-02-20","venue":"Dibrugarh University","url":"https://dibrulitfest.com/","state":"Assam","country":"India","city":"Dibrugarh","lat":27.47,"lon":94.91,"logo":"festivals/duilf/logo.png",
  "note":"The fourth edition, organised by Dibrugarh University with the Foundation for Culture, Arts and Literature (FOCAL). The official site gives 17–20 February 2027 (one news report said 16–19; the site is followed). The 2027 speaker list is not published yet, so this page will fill in when it is. Earlier editions: 2024, 2025 and 2026 (18–21 Feb)."},
 {"id":"abmsm","name":"Akhil Bharatiya Marathi Sahitya Sammelan (100th)","short":"Marathi Sammelan","ab":"ABM","year":2027,"dates":"28–31 Jan 2027","start":"2027-01-28","end":"2027-01-31","venue":"Savitribai Phule Pune University","state":"Maharashtra","country":"India","city":"Pune","lat":18.52,"lon":73.86,"wip":1,"logo":"assets/logo.svg",
  "note":"Work in progress. The 100th edition of the annual Marathi literary convention is reported to be at Savitribai Phule Pune University from 28 to 31 January 2027, with pre-event programmes across Maharashtra from 15 August 2026 (news reports of June 2026). We could not find an official website to confirm the dates, so please check before travelling. Organisers: please get in touch."},
 {"id":"kasapa","name":"Akhila Bharata Kannada Sahitya Sammelana (88th, Ballari)","short":"Kannada Sammelana","ab":"KSS","year":2027,"dates":"Dates to be announced","venue":"Ballari","state":"Karnataka","country":"India","city":"Ballari","lat":15.14,"lon":76.92,"wip":1,"logo":"assets/logo.svg",
  "note":"Work in progress. The Kannada Sahitya Parishat’s annual all-Karnataka literary convention. Ballari was chosen to host the 88th, and the International Booker Prize winner Banu Mushtaq was chosen as its president. We could not confirm the dates or find an official page, so none are shown. Organisers: please get in touch."},
 {"id":"wglf","name":"Western Ghats Lit Fest (Coimbatore)","short":"Western Ghats","ab":"WGL","year":2027,"dates":"Dates to be announced","venue":"Coimbatore","state":"Tamil Nadu","country":"India","city":"Coimbatore","lat":11.02,"lon":76.96,"wip":1,"logo":"assets/logo.svg",
  "note":"Work in progress. A two-day literary and cultural festival run by the Verandah Club in Coimbatore, usually in October or November; the fifth edition was on 24–25 October 2026. 2027 dates are not announced and we could not find an official website. Organisers: please get in touch."}]
p=R+'/festivals.json'; d=json.load(open(p,encoding='utf8')); have={f['id'] for f in d['festivals']}; n=0
for f in NEW:
    if f['id'] in have: continue
    f.update({'status':'soon','why':{},'base':f"festivals/{f['id']}/"}); i=[k for k,x in enumerate(d['festivals']) if x['id']=='nudisiri']
    d['festivals'].insert((i[0]+1) if i else len(d['festivals']),f); n+=1
json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1); print(n,'festivals added')
