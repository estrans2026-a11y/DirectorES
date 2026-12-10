import sys
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], sys.argv[2]
BR='/home/user/DirectorES/assets/brand/'
WH=(246,244,242); BE=(214,208,196)
F1=ImageFont.truetype(BR+'fonts/Manrope-ExtraBold.ttf',60)
F2=ImageFont.truetype(BR+'fonts/Manrope-SemiBold.ttf',36)
sym=Image.open(BR+'logo-lockup-light-nodesc.png').convert('RGBA'); sym.thumbnail((210,64))
L=[
('02_s-class_exterior.jpg','top','Mercedes-Benz S-Class','Sedan de reprezentanță  ·  Transfer VIP  ·  Nunți'),
('03_s-class_salon_spate.jpg','bottom','S-Class  ·  Locurile din spate','Piele premium  ·  Ecrane individuale  ·  Apă la bord'),
('04_s-class_salon_fata.jpg','bottom','S-Class  ·  Salonul','Confort de clasă business pe tot drumul'),
('05_v-class_exterior.jpg','top','Mercedes-Benz V-Class','Până la 6 pasageri  ·  Familie, nași, invitați'),
('06_v-class_salon.jpg','bottom','V-Class  ·  Salonul','Fotolii din piele  ·  Măsuță  ·  USB  ·  Apă'),
('07_v-class_salon_lateral.jpg','bottom','V-Class  ·  Ușă glisantă','Urcare ușoară  ·  Loc pentru rochie și bagaje'),
('08_s-class_si_v-class.jpg','top','S-Class + V-Class','Mașina mirilor și transportul invitaților'),
]
for fn,pos,t1,t2 in L:
    im=Image.open(f'{SRC}/{fn}').convert('RGB'); W,H=im.size
    ov=Image.new('L',(W,H),0); d=ImageDraw.Draw(ov); band=380
    for i in range(band):
        a=int((1-i/band)**1.6*230); y=i if pos=='top' else H-1-i
        d.line([(0,y),(W,y)],fill=a)
    im=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,ov); d=ImageDraw.Draw(im)
    y0=56 if pos=='top' else H-56-60-18-32-10
    d.rectangle([64,y0+8,70,y0+60+18+36],fill=BE)
    d.text((92,y0),t1,font=F1,fill=WH); d.text((94,y0+60+18),t2,font=F2,fill=BE)
    ly=56 if pos=='top' else H-56-sym.height
    im.paste(sym,(W-64-sym.width,ly),sym)
    im.save(f'{OUT}/{fn}',quality=92)
import shutil; shutil.copy(f'{SRC}/01_banner_es-trans.jpg',f'{OUT}/01_banner_es-trans.jpg')
