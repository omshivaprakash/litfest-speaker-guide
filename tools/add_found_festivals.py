"""List festivals found by a web search (US, plus the Amaravati Literature Festival) as work-in-progress entries: dates and speakers are not captured because their sites could not be read.
Facts come only from the search results (Lighthouse Writers Workshop, Kenyon College, Seven Days Vermont). Idempotent. Usage: python3 tools/add_found_festivals.py"""
import json,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); p=R+'/festivals.json'; d=json.load(open(p,encoding='utf8')); have={f['id'] for f in d['festivals']}
NEW=[
{"id":"lhlitfest","name":"Lit Fest (Lighthouse Writers Workshop)","short":"Lighthouse Lit Fest","ab":"LLF","url":"https://lighthousewriters.org/content/lit-fest-2025","state":"Colorado","country":"United States","city":"Denver","lat":39.74,"lon":-104.99,"venue":"Lighthouse Writers Workshop, Denver",
 "note":"Work in progress. An eight-day annual celebration of writers and readers run by Lighthouse Writers Workshop in Denver, usually in early June, with workshops, readings and agent meetings. The 2025 edition was its twentieth. Dates and speakers are not captured here yet; please check the official page."},
{"id":"kenyonlit","name":"Kenyon Lit Fest","short":"Kenyon Lit Fest","ab":"KLF","url":"https://www.kenyon.edu/events/kenyon-litfest/2026-04-11","state":"Ohio","country":"United States","city":"Gambier","lat":40.38,"lon":-82.4,"venue":"Kenyon College, Gambier",
 "note":"Work in progress. A student-led literary festival at Kenyon College for the Knox County area. The 2026 edition was on 11–12 April. Speakers are not captured here yet; please check the official page for the next dates."},
{"id":"alf","name":"Amaravati Literature Festival","short":"Amaravati","ab":"ALF","url":"https://www.srmap.edu.in/alf","state":"Andhra Pradesh","country":"India","city":"Amaravati","lat":16.46,"lon":80.51,"venue":"SRM University-AP, Amaravati",
 "note":"Work in progress. An annual festival run by SRM University-AP’s Easwari School of Liberal Arts. The first edition was on 22–24 October 2025 (theme ‘Kotha Nagaram, Kotha Svaralu’, opened by Volga) and a second edition followed in October 2026, according to news reports. The next dates and the speaker lists are not captured here yet because the university’s page could not be read; please check the official page."},
{"id":"gmbf","name":"Green Mountain Book Festival","short":"Green Mountain","ab":"GMB","url":"","state":"Vermont","country":"United States","city":"Burlington","lat":44.48,"lon":-73.21,"venue":"Burlington, Vermont",
 "note":"Work in progress. A September weekend in Burlington, Vermont, bringing more than 60 authors, poets and journalists to the city (it is separate from the Burlington Book Festival). We could not find its official site, so dates and speakers are not captured. Organisers: please get in touch."}]
n=0
for f in NEW:
    if f['id'] in have: continue
    f.update({'status':'soon','year':2027,'dates':'Dates to be announced','wip':1,'why':{},'logo':'assets/logo.svg','base':f"festivals/{f['id']}/"}); d['festivals'].append(f); n+=1
json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1); print(n,'festivals added')
