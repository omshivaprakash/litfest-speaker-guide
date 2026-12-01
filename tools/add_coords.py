"""Add lat/lon (approximate city centres) to every festival in festivals.json so the app can show the nearest festival first.
City coordinates are listed here; a festival in a city not listed is reported. Usage: python3 tools/add_coords.py"""
import json,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
C={'Bengaluru':(12.97,77.59),'Mangaluru':(12.91,74.86),'Toranagallu':(15.17,76.65),'Mumbai':(19.08,72.88),'Kolkata':(22.57,88.36),'Dehradun':(30.32,78.03),'Dona Paula':(15.46,73.80),
'Bhubaneswar':(20.30,85.82),'Kozhikode':(11.25,75.78),'Hyderabad':(17.39,78.49),'Jaipur':(26.91,75.79),'Bhopal':(23.26,77.41),'Mysuru':(12.30,76.64),'Moodubidire':(13.07,74.99),
'London':(51.51,-0.13),'Lucknow':(26.85,80.95),'Ahmedabad':(23.02,72.57),'Shillong':(25.58,91.89),'Chandigarh':(30.73,76.78),'Rajgir':(25.03,85.42),'Kasauli':(30.90,76.97),
'Chennai':(13.08,80.27),'Pune':(18.52,73.86),'Delhi':(28.61,77.21),'Thiruvananthapuram':(8.52,76.94),'Mananthavady':(11.80,76.00),'Galle':(6.03,80.22),'Ri-Bhoi':(26.11,91.87),'Dibrugarh':(27.47,94.91),'Ballari':(15.14,76.92),'Coimbatore':(11.02,76.96),'Edinburgh':(55.95,-3.19),'Hay-on-Wye':(52.07,-3.13)}
p=R+'/festivals.json'; d=json.load(open(p,encoding='utf8')); miss=[]
for f in d['festivals']:
    c=C.get(f.get('city'))
    if c: f['lat'],f['lon']=c
    else: miss.append(f['id'])
json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1); print('coordinates set; missing:',miss)
