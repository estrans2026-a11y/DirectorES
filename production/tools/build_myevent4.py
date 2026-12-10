import sys, os, subprocess
from PIL import Image, ImageOps, ImageDraw, ImageFont
S=sys.argv[1]; OUT=sys.argv[2]; TMP=sys.argv[3]; BR='/home/user/DirectorES/assets/brand/'
os.makedirs(OUT,exist_ok=True); os.makedirs(TMP,exist_ok=True)
W,H=1600,1200
GRADE='normalize=blackpt=black:whitept=white:smoothing=0:independence=0:strength=0.45,eq=saturation=1.06:contrast=1.03,unsharp=5:5:0.4'
def load(path,mode,frac):
    im=ImageOps.exif_transpose(Image.open(path)).convert('RGB'); w,h=im.size
    if mode=='top':
        ch=int(w*3/4); y=int(frac*h); y=max(0,min(y,h-ch)); im=im.crop((0,y,w,y+ch))
    else:
        cw=int(h*4/3); x=int(frac*w); x=max(0,min(x,w-cw)); im=im.crop((x,0,x+cw,h))
    im=im.resize((W,H),Image.LANCZOS)
    a=f'{TMP}/a.png'; b=f'{TMP}/b.png'; im.save(a)
    subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-vf',GRADE,b],check=True,stdin=subprocess.DEVNULL)
    return Image.open(b).convert('RGB')
C=f'{S}/myevent/cand2'
picks=[('02_s-class_exterior.jpg',f'{C}/0943.jpg','top',0.24),
('03_s-class_salon_spate.jpg',f'{S}/myevent/cand3/2991_900.jpg','top',0.0),
('04_s-class_salon_fata.jpg',f'{S}/myevent/cand3/2990_420.jpg','top',0.0),
('05_v-class_exterior.jpg',f'{C}/0148.jpg','top',0.4),
('06_v-class_salon.jpg',f'{C}/0150.jpg','top',0.3),
('07_v-class_salon_lateral.jpg',f'{C}/0154.jpg','top',0.38),
('08_s-class_si_v-class.jpg',f'{S}/myevent/cand3/2992_880.jpg','top',0.0)]
for fn,p,m,f in picks: load(p,m,f).save(f'{OUT}/{fn}',quality=92)
b=load(f'{S}/myevent/jpg/0957.jpg','top',float(os.environ.get('BT','0.05')))
ov=Image.new('L',(W,H),0); d=ImageDraw.Draw(ov)
for yy in range(H): d.line([(0,yy),(W,yy)],fill=int(max(0,1-yy/700)**1.3*215))
b=Image.composite(Image.new('RGB',(W,H),(0,0,0)),b,ov); d=ImageDraw.Draw(b)
def F(sz,wt):
    f=ImageFont.truetype(BR+'fonts/Manrope-VariableFont_wght.ttf',sz)
    try: f.set_variation_by_axes([wt])
    except Exception as e: print('var',e)
    return f
logo=Image.open(BR+'logo-lockup-light-nodesc.png').convert('RGBA'); logo.thumbnail((360,110)); b.paste(logo,(80,64),logo)
WH=(246,244,242); BE=(214,208,196)
d.text((80,205),'MERCEDES-BENZ CU ȘOFER',font=F(40,600),fill=WH)
f=F(118,800)
d.text((80,258),'NUNȚI, EVENIMENTE,',font=f,fill=WH)
d.text((80,382),'TRANSFER ',font=f,fill=WH); x=80+d.textlength('TRANSFER ',font=f); d.text((x,382),'VIP',font=f,fill=BE)
b.save(f'{OUT}/01_banner_es-trans.jpg',quality=92)
