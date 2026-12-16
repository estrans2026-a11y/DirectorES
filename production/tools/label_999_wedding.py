# 999.md wedding ad photos, two language versions. Usage: python3 label_999_wedding.py <src_dir> <out_root>
import sys, os, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, ROOT = sys.argv[1], sys.argv[2]
BR='/home/user/DirectorES/assets/brand/'
WH=(246,244,242); BE=(214,208,196)
F=lambda w,s: ImageFont.truetype(BR+f'fonts/Manrope-{w}.ttf',s)
sym=Image.open(BR+'logo-lockup-light-nodesc.png').convert('RGBA'); sym.thumbnail((210,64))
# (out name, source, band position, {lang: (title, subtitle)})
L=[
('01_nunta_s-class_v-class','08_s-class_si_v-class.jpg','top',{'ro':('Mașini pentru nuntă','S-Class sau V-Class  ·  decor simplu inclus'),'ru':('Авто на свадьбу','S-Class или V-Class  ·  простой декор включён')}),
('03_s-class_exterior','02_s-class_exterior.jpg','top',{'ro':('Mercedes-Benz S-Class','Mașina mirilor  ·  până la 3 pasageri'),'ru':('Mercedes-Benz S-Class','Машина молодожёнов  ·  до 3 пассажиров')}),
('04_s-class_lateral','s-class_lateral.jpg','top',{'ro':('S-Class  ·  2020','Elegant la biserică și la ședința foto'),'ru':('S-Class  ·  2020','Красиво у церкви и на фотосессии')}),
('05_s-class_salon_spate','03_s-class_salon_spate.jpg','bottom',{'ro':('S-Class  ·  Locurile din spate','Piele premium  ·  Ecrane  ·  Apă la bord'),'ru':('S-Class  ·  Задние места','Премиальная кожа  ·  Экраны  ·  Вода')}),
('06_s-class_salon','04_s-class_salon_fata.jpg','bottom',{'ro':('S-Class  ·  Salonul','Liniște și confort în ziua nunții'),'ru':('S-Class  ·  Салон','Тишина и комфорт в день свадьбы')}),
('07_s-class_lumina','s-class_ambient.jpg','bottom',{'ro':('S-Class  ·  Lumină ambientală','Atmosferă pentru drumul spre casă seara'),'ru':('S-Class  ·  Подсветка салона','Атмосфера для дороги домой вечером')}),
('08_v-class_exterior','05_v-class_exterior.jpg','top',{'ro':('Mercedes-Benz V-Class','Până la 6 pasageri  ·  Părinți, nași, invitați'),'ru':('Mercedes-Benz V-Class','До 6 пассажиров  ·  Родители, кумовья, гости')}),
('09_v-class_salon','06_v-class_salon.jpg','bottom',{'ro':('V-Class  ·  Salonul','Fotolii din piele  ·  Măsuță  ·  USB  ·  Apă'),'ru':('V-Class  ·  Салон','Кожаные кресла  ·  Столик  ·  USB  ·  Вода')}),
('10_v-class_usa_glisanta','07_v-class_salon_lateral.jpg','bottom',{'ro':('V-Class  ·  Ușă glisantă','Urcare ușoară  ·  Loc pentru rochia de mireasă'),'ru':('V-Class  ·  Сдвижная дверь','Удобно садиться  ·  Место для платья')}),
('11_v-class_masuta','v-class_masuta.jpg','top',{'ro':('V-Class  ·  Măsuță','Pentru flori, cadouri și un pahar de apă'),'ru':('V-Class  ·  Столик','Для цветов, подарков и стакана воды')}),
('12_ambele_spate','ambele_spate.jpg','top',{'ro':('Nuntă Combo','S-Class pentru miri  ·  V-Class pentru invitați'),'ru':('Свадьба Комбо','S-Class для молодожёнов  ·  V-Class для гостей')}),
]
CARD={'ro':dict(h='Pachete pentru nuntă',
  c=[('Pachet Nuntă','300 €',['S-Class sau V-Class — același preț','Acasă → biserică → ședință foto','Restaurant → acasă seara (inclus)','Decor simplu inclus  ·  până la 8 ore']),
     ('Nuntă Combo','600 €',['S-Class pentru miri','V-Class pentru părinți și invitați','Același program, drumul spre casă inclus','Decor simplu inclus  ·  până la 8 ore'])],
  f1='Fiecare oră suplimentară — +50 €  ·  Doar în Moldova', f2='Rezervări: +373 68 969 977  ·  WhatsApp · Viber · Telegram'),
 'ru':dict(h='Свадебные пакеты',
  c=[('Пакет «Свадьба»','300 €',['S-Class или V-Class — одна цена','Дом → венчание → фотосессия','Ресторан → домой вечером (включено)','Простой декор включён  ·  до 8 часов']),
     ('Свадьба Комбо','600 €',['S-Class для молодожёнов','V-Class для родителей и гостей','Та же программа, дорога домой включена','Простой декор включён  ·  до 8 часов'])],
  f1='Каждый дополнительный час — +50 €  ·  Только в Молдове', f2='Бронирование: +373 68 969 977  ·  WhatsApp · Viber · Telegram')}
def band(im,pos,h=380):
    W,H=im.size; ov=Image.new('L',(W,H),0); d=ImageDraw.Draw(ov)
    for i in range(h):
        a=int((1-i/h)**1.6*230); y=i if pos=='top' else H-1-i; d.line([(0,y),(W,y)],fill=a)
    return Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,ov)
for lang in ('ro','ru'):
    OUT=f'{ROOT}/{lang}/photos'; os.makedirs(OUT,exist_ok=True)
    for n,fn,pos,tx in L:
        t1,t2=tx[lang]; im=band(Image.open(f'{SRC}/{fn}').convert('RGB'),pos); W,H=im.size; d=ImageDraw.Draw(im)
        f1=F('ExtraBold',60); f2=F('SemiBold',36)
        while d.textlength(t2,font=f2)>W-94-300 and f2.size>26: f2=F('SemiBold',f2.size-2)
        y0=56 if pos=='top' else H-56-60-18-32-10
        d.rectangle([64,y0+8,70,y0+60+18+36],fill=BE)
        d.text((92,y0),t1,font=f1,fill=WH); d.text((94,y0+60+18),t2,font=f2,fill=BE)
        im.paste(sym,(W-64-sym.width,56 if pos=='top' else H-56-sym.height),sym)
        im.save(f'{OUT}/{n}.jpg',quality=92)
    c=CARD[lang]
    bg=Image.open(f'{SRC}/02_s-class_exterior.jpg').convert('RGB').filter(ImageFilter.GaussianBlur(18))
    W,H=bg.size; bg=Image.blend(bg,Image.new('RGB',(W,H),(0,0,0)),0.72); d=ImageDraw.Draw(bg)
    d.text((80,70),c['h'],font=F('ExtraBold',64),fill=WH); bg.paste(sym,(W-80-sym.width,78),sym)
    cw=(W-80*2-40)//2
    for i,(t,p,items) in enumerate(c['c']):
        x=80+i*(cw+40); y=200
        d.rounded_rectangle([x,y,x+cw,y+680],radius=6,fill=(20,20,20),outline=BE,width=2)
        d.text((x+44,y+40),t,font=F('Bold',44),fill=WH); d.text((x+44,y+100),p,font=F('ExtraBold',96),fill=BE)
        for j,it in enumerate(items):
            fi=F('Medium',32)
            while d.textlength(it,font=fi)>cw-110: fi=F('Medium',fi.size-1)
            yy=y+270+j*92; d.ellipse([x+46,yy+14,x+58,yy+26],fill=BE); d.text((x+78,yy),it,font=fi,fill=WH)
    d.text((80,H-150),c['f1'],font=F('SemiBold',36),fill=BE); d.text((80,H-96),c['f2'],font=F('SemiBold',36),fill=WH)
    bg.save(f'{OUT}/02_pachete.jpg',quality=92)
    shutil.copy(f'{SRC}/01_banner_es-trans.jpg',f'{OUT}/13_banner_es-trans.jpg')
