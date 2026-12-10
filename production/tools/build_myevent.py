import sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]; OUT=sys.argv[2]; BR='/home/user/DirectorES/assets/brand/'
import os; os.makedirs(OUT,exist_ok=True)
W,H=1600,1200
def crop(name,y,fn):
    im=ImageOps.exif_transpose(Image.open(f'{S}/jpg/{name}.jpg')).convert('RGB')
    w,h=im.size; ch=int(w*3/4); y=max(0,min(y,h-ch))
    im=im.crop((0,y,w,y+ch)).resize((W,H),Image.LANCZOS)
    im.save(f'{OUT}/{fn}',quality=90); return im
order=[('0957',1450,'02_s-class_v-class_fata.jpg'),('0943',1100,'03_s-class_exterior.jpg'),('0944',900,'04_s-class_lateral.jpg'),
('0970',1100,'05_v-class_v250d.jpg'),('0966',1200,'06_v-class_si_s-class.jpg'),('0190',1300,'07_v-class_masuta_es-trans.jpg'),
('0155',1770,'08_v-class_salon.jpg'),('0230',1500,'09_s-class_salon.jpg'),('0226',2700,'10_s-class_bancheta_spate.jpg'),('0990',1000,'11_lumina_ambientala.jpg')]
for n,y,fn in order: crop(n,y,fn)
# banner
b=crop('0956',250,'_tmp.jpg'); os.remove(f'{OUT}/_tmp.jpg')
ov=Image.new('L',(W,H),0); d=ImageDraw.Draw(ov)
for yy in range(H):
    a=int(max(0,1-yy/620)*190)
    d.line([(0,yy),(W,yy)],fill=a)
b=Image.composite(Image.new('RGB',(W,H),(0,0,0)),b,ov)
d=ImageDraw.Draw(b)
def F(sz,w):
    f=ImageFont.truetype(BR+'fonts/Manrope-VariableFont_wght.ttf',sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
logo=Image.open(BR+'logo-lockup-light-nodesc.png').convert('RGBA'); logo.thumbnail((300,90))
b.paste(logo,(80,70),logo)
WH=(246,244,242); BE=(214,208,196)
d.text((80,200),'MERCEDES-BENZ CU ȘOFER',font=F(30,600),fill=WH,spacing=4)
f=F(84,800)
d.text((80,250),'NUNȚI, EVENIMENTE,',font=f,fill=WH)
d.text((80,340),'TRANSFER ',font=f,fill=WH); x=80+d.textlength('TRANSFER ',font=f)
d.text((x,340),'VIP',font=f,fill=BE)
txt='V-Class  ·  S-Class  ·  Kia Carnival'
ff=F(34,600); tw=d.textlength(txt,font=ff)
d.rounded_rectangle((80,470,80+tw+64,540),radius=40,outline=WH,width=2)
d.text((112,480),txt,font=ff,fill=WH)
b.save(f'{OUT}/01_banner_es-trans.jpg',quality=92)
