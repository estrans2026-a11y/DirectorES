import sys, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
BR='/home/user/DirectorES/assets/brand/'
WH=(246,244,242); BE=(214,208,196)
F=lambda w,s: ImageFont.truetype(BR+f'fonts/Manrope-{w}.ttf',s)
F1,F2=F('ExtraBold',60),F('SemiBold',36)
sym=Image.open(BR+'logo-lockup-light-nodesc.png').convert('RGBA'); sym.thumbnail((210,64))
L=[
('01','08_s-class_si_v-class.jpg','top','Mașini pentru nuntă','S-Class pentru miri  ·  V-Class pentru invitați'),
('02','02_s-class_exterior.jpg','top','Mercedes-Benz S-Class','Mașina mirilor  ·  până la 3 pasageri'),
('03','03_s-class_salon_spate.jpg','bottom','S-Class  ·  Locurile din spate','Piele premium  ·  Ecrane  ·  Apă la bord'),
('04','04_s-class_salon_fata.jpg','bottom','S-Class  ·  Salonul','Liniște și confort în ziua nunții'),
('05','05_v-class_exterior.jpg','top','Mercedes-Benz V-Class','Până la 6 pasageri  ·  Părinți, nași, invitați'),
('06','06_v-class_salon.jpg','bottom','V-Class  ·  Salonul','Fotolii din piele  ·  Măsuță  ·  USB  ·  Apă'),
('07','07_v-class_salon_lateral.jpg','bottom','V-Class  ·  Ușă glisantă','Urcare ușoară  ·  Loc pentru rochia de mireasă'),
]
def band(im,pos,h=380):
    W,H=im.size; ov=Image.new('L',(W,H),0); d=ImageDraw.Draw(ov)
    for i in range(h):
        a=int((1-i/h)**1.6*230); y=i if pos=='top' else H-1-i; d.line([(0,y),(W,y)],fill=a)
    return Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,ov)
for n,fn,pos,t1,t2 in L:
    im=band(Image.open(f'{SRC}/{fn}').convert('RGB'),pos); W,H=im.size; d=ImageDraw.Draw(im)
    y0=56 if pos=='top' else H-56-60-18-32-10
    d.rectangle([64,y0+8,70,y0+60+18+36],fill=BE)
    d.text((92,y0),t1,font=F1,fill=WH); d.text((94,y0+60+18),t2,font=F2,fill=BE)
    im.paste(sym,(W-64-sym.width,56 if pos=='top' else H-56-sym.height),sym)
    im.save(f'{OUT}/{n}_{fn.split("_",1)[1]}',quality=92)
# 08: packages card on blurred photo
bg=Image.open(f'{SRC}/02_s-class_exterior.jpg').convert('RGB').filter(ImageFilter.GaussianBlur(18))
W,H=bg.size; bg=Image.blend(bg,Image.new('RGB',(W,H),(0,0,0)),0.72); d=ImageDraw.Draw(bg)
d.text((80,70),'Pachete pentru nuntă',font=F('ExtraBold',64),fill=WH)
bg.paste(sym,(W-80-sym.width,78),sym)
cards=[('Pachet Nuntă','300 €',['Mașină cu șofer toată ziua','Acasă → biserică → ședință foto','Restaurant → acasă seara','Până la 8 ore']),
       ('Nuntă Combo','600 €',['S-Class pentru miri','V-Class pentru părinți și invitați','Același program al zilei','Până la 8 ore'])]
cw=(W-80*2-40)//2
for i,(t,p,items) in enumerate(cards):
    x=80+i*(cw+40); y=200
    d.rounded_rectangle([x,y,x+cw,y+640],radius=6,fill=(20,20,20),outline=(214,208,196),width=2)
    d.text((x+44,y+40),t,font=F('Bold',44),fill=WH)
    d.text((x+44,y+100),p,font=F('ExtraBold',96),fill=BE)
    for j,it in enumerate(items):
        yy=y+260+j*92; d.ellipse([x+46,yy+16,x+58,yy+28],fill=BE); d.text((x+78,yy),it,font=F('Medium',36),fill=WH)
d.text((80,H-150),'Fiecare oră suplimentară — +50 €  ·  Doar în Moldova',font=F('SemiBold',36),fill=BE)
d.text((80,H-96),'Rezervări: +373 68 969 977  ·  WhatsApp · Viber · Telegram',font=F('SemiBold',36),fill=WH)
bg.save(f'{OUT}/08_pachete_nunta.jpg',quality=92)
shutil.copy(f'{SRC}/01_banner_es-trans.jpg',f'{OUT}/09_banner_es-trans.jpg')
