"""Add Mangaluru Lit Fest (8th edition, 10-11 January 2026) as a programme festival.
The schedule was read by hand from the festival's published "Event Schedule 2026" poster (Audi 1, Audi 2, Harate Katte).
Names in Kannada-language sessions are written in English letters (transliterated from the poster), so spellings may differ from the festival's own.
Idempotent. Usage: python3 tools/add_mlrlf.py [path-to-poster.jpg]   (the poster is only used to cut the logo, and only if the logo is missing)"""
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); B=R+'/festivals/mlrlf/'; os.makedirs(B,exist_ok=True)
# (day, forum, time, title as printed, English line, format, people[(role,name)])   forum 1=Audi 1, 2=Audi 2, 3=Harate Katte
S=[
(10,1,'10:00–11:00','ಸಾಹಿತ್ಯದ ಮುಖಾಂತರ ಮೌಲ್ಯಗಳ ಅನ್ವೇಷಣೆ','Inaugural session: exploring values through literature','Ceremony',[('p','Shatavadhani Dr. R. Ganesh'),('p','Dr. Ajakkala Giridhar Bhat')]),
(10,1,'11:00–12:00','Award Ceremony and Reconnecting with our Civilizational Heritage','Padmashri Dr Meenakshi Jain in conversation with Prithvi Karinje','Ceremony',[('g','Padmashri Dr Meenakshi Jain'),('c','Prithvi Karinje')]),
(10,1,'12:00–1:00','Great Power Games: From Western Decline to Eastern Ascent','Vikram Sood in conversation with Dr Sriparna Pathak','Conversation',[('p','Vikram Sood'),('c','Dr Sriparna Pathak')]),
(10,2,'12:00–1:00','Netravati to Nile: Local Rivers, Global Stakes','Panel on rivers and water, local and global','Panel',[('p','Dr Raghu Murtugudde'),('p','CA Giridhar Kamath'),('p','CMDE Udai Rao'),('c','Prashant Vaidyaraj')]),
(10,3,'12:00–1:00','ಅನುವಾದಗಳಲ್ಲಿ ಭೈರಪ್ಪ','Bhyrappa in translation','Dialogue',[('p','Dr. M.S. Vijaya Haran'),('p','Dr. H.R. Vishwas')]),
(10,1,'2:00–3:00','ಭೈರಪ್ಪನವರ ಸಾಹಿತ್ಯದಲ್ಲಿ ಇತಿಹಾಸ ಪ್ರಜ್ಞೆ','Historical consciousness in Bhyrappa’s writing','Dialogue',[('p','Sandeep Balakrishna'),('p','Rohit Chakratirtha')]),
(10,2,'2:00–3:00','ಪದಗಳೊಳಗಿನ ಪಥಗಳು: ಕುಮಾರಸ್ವಾಮಿ ಸಾಹಿತ್ಯದ ಅನ್ವೇಷಣೆ','Paths within words: exploring the writing of Kumaraswamy','Dialogue',[('p','Dr. G.B. Harish'),('p','Arun Bharadwaj')]),
(10,3,'2:00–3:00','Gita for Gen Z','Harini Pagadal and Ashris Choudhury on the Gita for a young audience','Panel',[('p','Harini Pagadal'),('p','Ashris Choudhury'),('c','Dr. Srinivasa Kumar Acharya')]),
(10,1,'3:00–4:00','ವೈಚಾರಿಕ ಆಂದೋಲನ: ರಾಷ್ಟ್ರೀಯ ಸಾಹಿತ್ಯದ ಭೂಮಿಕೆ','Intellectual movement: the ground of national literature','Dialogue',[('p','Narendra Kumar S.S.'),('p','Pallavi Rao Karanth')]),
(10,2,'3:00–4:00','ಕಲ್ಪನೆ, ಕಥನ, ಕ್ಯಾಮರಾ','Imagination, narrative, camera','Panel',[('p','Ranjani Raghavan'),('p','Purnima Suresh'),('c','Seema Burde')]),
(10,3,'3:00–4:00','ಭೈರಪ್ಪನವರ ಸಾಹಿತ್ಯದಲ್ಲಿ ರಾಜನೀತಿಯ ಪಾತ್ರ, ಲೋಕಪ್ರಜ್ಞೆಯ ಪಾರಮ್ಯ','The role of statecraft and the primacy of public conscience in Bhyrappa’s writing','Dialogue',[('p','Vikram Phadke'),('p','Kashyap N. Naik')]),
(10,1,'4:00–5:00','ಭೈರಪ್ಪ ಬದುಕು ಮತ್ತು ಬರಹ ಸಾಕ್ಷ್ಯಚಿತ್ರ ಪ್ರದರ್ಶನ','Documentary screening: Bhyrappa, life and writing (direction: P. Sheshadri)','Screening',[('p','P. Sheshadri')]),
(10,2,'4:00–5:00','ತುಳು ಭಾಷೆ, ಜನಪದ, ಸಾಹಿತ್ಯ ಹಾಗೂ ಸಂಸ್ಕೃತಿ: ನಿನ್ನೆ-ಇಂದು-ನಾಳೆ','Tulu language, folklore, literature and culture: yesterday, today, tomorrow','Panel',[('p','Dr. Ravish Padumale'),('p','Yadupati Gowda'),('c','Dr. Vasantha Kumar Perla')]),
(11,1,'10:00–11:00','The Second Space Age for India & Beyond','Prof Duvvuri Subrahmanyam and Prof Aloke Kumar on India’s next phase in space','Panel',[('p','Prof Duvvuri Subrahmanyam'),('p','Prof Aloke Kumar'),('c','Kartheek Subramanya')]),
(11,2,'10:00–11:00','ಭೈರಪ್ಪನವರ ಸಾಹಿತ್ಯದಲ್ಲಿ ಕಲೆ, ರಸ, ಧ್ವನಿ ಮತ್ತು ಭಾರತೀಯತೆ','Art, rasa, dhvani and Indianness in Bhyrappa’s writing','Dialogue',[('p','Arjun Bharadwaj'),('p','B.N. Shashikiran')]),
(11,3,'10:00–11:00','ಚಿಣ್ಣರ ಅಂಗಳ','Children’s courtyard, with Samskrita Bharati, Mangaluru','Children',[]),
(11,1,'11:00–12:00','Beyond the Broken Global Consensus: India’s Choices in an Age of Strategic Flux','Amb. T.S. Tirumurti and Prof (Dr.) Sreeram Chaulia','Panel',[('p','Amb. T.S. Tirumurti'),('p','Prof (Dr.) Sreeram Chaulia'),('c','Vijeth Kanahalli')]),
(11,2,'11:00–12:00','Veera Gatha','Vikas Manhas and Akash Raj on tales of valour','Panel',[('p','Vikas Manhas'),('p','Akash Raj'),('c','Archana Baliga')]),
(11,3,'11:00–12:00','ಕುಮಾರವ್ಯಾಸ ಭಾರತ: ವಾಚನ – ವ್ಯಾಖ್ಯಾನ: ಲಿಪಿಕಾರನ ಕಥಾನಾಯಕ ಶ್ರೀಕೃಷ್ಣ','Kumaravyasa Bharata, reading and commentary: Krishna, the scribe’s hero','Reading',[('p','Samudyata Mattur'),('p','Prasad Bharadwaj'),('p','Dr. Padekallu Vishnu Bhat')]),
(11,1,'12:00–1:00','India’s Challenging Neighbourhood: Role of Extra Regional Powers','Amb. Ruchira Kamboj and Dr. Swasti Rao','Panel',[('p','Amb. Ruchira Kamboj'),('p','Dr. Swasti Rao'),('c','Dr. Bidanda Chengappa')]),
(11,2,'12:00–1:00','ಭೈರಪ್ಪ ಅವರ ಕಾದಂಬರಿಗಳಲ್ಲಿ ಸಾಮಾಜಿಕ ಒಳನೋಟಗಳು','Social insights in Bhyrappa’s novels','Dialogue',[('p','Dr. G.B. Harish'),('p','Divakar Hegde Kerehonda')]),
(11,3,'12:00–1:00','ಶತಾವಧಾನಿಗಳ ಜೊತೆ ಹರಟೆ','A chat with the Shatavadhani','Conversation',[('c','Arun Bharadwaj')]),
(11,1,'2:00–3:00','ಪರದೆ ಮೇಲೆ ಪರಂಪರೆ: ಒಂದು ಸಂವಾದ','Heritage on screen: a dialogue','Dialogue',[('p','Basuma Kodagu'),('p','Shriraj Gudi')]),
(11,2,'2:00–3:00','ಕೊಡವ: ಭಾಷೆ, ಭೂಮಿ ಮತ್ತು ಬದುಕು','Kodava: language, land and life','Panel',[('p','Dr. Revathi C.M.'),('p','Nagesh Kalur'),('c','Dr. Kishore Kumar Rai Sheni')]),
(11,3,'2:00–3:00','Emerging Voices','Young writers and speakers','Panel',[('p','Vishwanath Haveri'),('p','Mandira'),('p','Srijani Mitra'),('p','Aanika Gajendragad'),('c','Vishnudharan Shetty')]),
(11,1,'3:00–4:00','Newsrooms and Newsfeeds: How Digital Storytelling is Reshaping Public Discourse','Smita Prakash on digital storytelling and public discourse','Panel',[('p','Smita Prakash'),('c','Surabhi Hodigere')]),
(11,2,'3:00–4:00','ಪುಸ್ತಕ ಚರ್ಚೆ – ಬದುಕುಳಿದವರು ಕಂಡಂತೆ','Book discussion: as the survivors saw it','Book discussion',[('p','Vishweshwar Bhat'),('p','Shrikanth Shetty Karkala')]),
(11,1,'4:00–5:00','ಚಿತ್ರ ಮತ್ತು ಚಿಂತನೆ: ಕನ್ನಡದ ಸೃಜನಶೀಲ ಜವಾಬ್ದಾರಿ','Cinema and thought: Kannada’s creative responsibility','Panel',[('p','P. Sheshadri'),('p','Malavika Avinash'),('c','Pallavi Rao Karanth')]),
(11,2,'4:00–5:00','Book Discussion: Red Cherries on the Canara Coast: The Story of Cricket in Mangaluru and Udupi','Jayanth Kodkani in conversation with Manuja Veerappa','Book discussion',[('p','Jayanth Kodkani'),('c','Manuja Veerappa')]),
(11,3,'4:00–5:00','ಬೊಂಬೆ ಆಟ ಪ್ರದರ್ಶನ','Puppet show by Ujwala Krishnaraj','Performance',[('s','Ujwala Krishnaraj')]),
(11,1,'5:00–6:00','ಸಮಾರೋಪ: ಭೈರಪ್ಪನವರ ಬೆಳಕಲ್ಲಿ ಮುಂದೆ ಬೆಳೆಯಬಹುದಾದ ಸಾಹಿತ್ಯ','Valedictory: literature that can grow in the light of Bhyrappa','Ceremony',[('p','Shatavadhani Dr. R. Ganesh'),('p','Dr. G.B. Harish')]),
]
D={'sessions':[{'d':d,'f':f,'t':t,'k':k,'e':e,'th':th,'pp':[list(x) for x in pp]} for d,f,t,k,e,th,pp in S],'en':{},
 'forums':[{'id':1,'k':'Audi 1','e':'Audi 1'},{'id':2,'k':'Audi 2','e':'Audi 2'},{'id':3,'k':'Harate Katte','e':'Harate Katte'}],
 'days':[{'d':10,'l':'Sat 10 Jan'},{'d':11,'l':'Sun 11 Jan'}],'forumLabel':'venue','themeLabel':'format'}
json.dump(D,open(B+'data.json','w',encoding='utf8'),ensure_ascii=False)
names=sorted({n for s in S for _,n in s[6]}); json.dump({'2026':names},open(B+'history.json','w',encoding='utf8'),ensure_ascii=False)
if not os.path.exists(B+'logo.png'):
    from PIL import Image
    im=Image.open(sys.argv[1]).crop((965,55,1360,195)); im.save(B+'logo.png')
p=R+'/festivals.json'; J=json.load(open(p,encoding='utf8'))
if not any(f['id']=='mlrlf' for f in J['festivals']):
    f={"id":"mlrlf","type":"programme","status":"live","name":"Mangaluru Lit Fest","short":"Mangaluru","year":2026,"dates":"10–11 Jan 2026","venue":"Dr. TMA Pai International Convention Centre, Mangaluru","sub":"8th edition","url":"https://mlrlitfest.org/","logo":"festivals/mlrlf/logo.png","base":"festivals/mlrlf/","updated":"Dec 2026 (typed from the festival’s published schedule poster; dates and venue from the official site)","ab":"MLR","start":"2026-01-10","end":"2026-01-11","state":"Karnataka","country":"India","city":"Mangaluru","lat":12.91,"lon":74.86}
    i=[k for k,x in enumerate(J['festivals']) if x['id']=='jn']; J['festivals'].insert(i[0]+1 if i else len(J['festivals']),f)
    json.dump(J,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(S),'sessions,',len(names),'people')
