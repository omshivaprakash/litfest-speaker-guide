"""Give every festival that has no logo of its own a plain monogram tile (its short code on a colour), so cards are not blank.
These are NOT official logos: replace one by dropping the festival's real logo at festivals/<id>/logo.png and pointing `logo` at it.
Only festivals whose `logo` is the shared placeholder (assets/logo.svg) are touched. Usage: python3 tools/make_monogram_logos.py"""
import json,os,colorsys,hashlib
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); p=R+'/festivals.json'; J=json.load(open(p,encoding='utf8')); n=0
FONT=next((f for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'] if os.path.exists(f)),None)
for f in J['festivals']:
    if f.get('logo')!='assets/logo.svg': continue
    h=int(hashlib.md5(f['id'].encode()).hexdigest()[:4],16)/65535; r,g,b=[int(255*c) for c in colorsys.hls_to_rgb(h,0.30,0.55)]
    im=Image.new('RGB',(400,400),(r,g,b)); d=ImageDraw.Draw(im); t=(f.get('ab') or f['short'][:3]).upper()
    ft=ImageFont.truetype(FONT,118 if len(t)<=3 else 90) if FONT else ImageFont.load_default()
    w=d.textlength(t,font=ft); d.text(((400-w)/2,140),t,fill='white',font=ft)
    d.rectangle([0,0,399,399],outline=(255,255,255),width=10)
    os.makedirs(f"{R}/festivals/{f['id']}",exist_ok=True); im.save(f"{R}/festivals/{f['id']}/logo.png"); f['logo']=f"festivals/{f['id']}/logo.png"; n+=1
json.dump(J,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1); print(n,'monogram logos made')
