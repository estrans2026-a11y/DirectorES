"""Two Reels in ES TRANS style after the owner's references (10.12): same v5 footage and structure,
our type (Manrope, -4 %), warm white + accent #D6D0C4, ES symbol in the route badge, logo lockup on the CTA card.
Meta safe zones: text y 292..1245. Text boxes avoid faces (MediaPipe head mask)."""
import sys, subprocess, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image, ImageDraw, ImageFilter
import titles as T
import titles_v2b as B

V5 = '/home/user/footage/reel02/cut_v5.mp4'; FEET = '/home/user/footage/reel02/phone/IMG_7990.mov'
OUTD = '/home/user/footage/reel03/'
ACC = (214, 208, 196); BRASS = (176, 141, 87); WH = T.WHITE; DARK = (20, 20, 23)
SYM = Image.open('/home/user/DirectorES/assets/brand/symbol-light-2026-12-07.png').convert('RGBA')
LOCK = Image.open('/home/user/DirectorES/assets/brand/logo-lockup-light-nodesc.png').convert('RGBA')
# (src, in, dur) — v5 segments re-ordered like the reference; CTA on the feet shot
EDIT = [(V5, 14.05, 2.45), (V5, 0.35, 2.75), (V5, 3.45, 1.80), (V5, 5.90, 1.65), (V5, 7.55, 1.10),
        (V5, 8.90, 1.25), (V5, 10.45, 1.85), (FEET, 0.2, 3.75)]
VERS = {   # company voice (Sofia) — on-screen text = voice-over (v2 texts, 10.12)
 'UA-MD': dict(route='УКРАЇНА → МОЛДОВА', hook=['Поки інші', 'трясуться', '{в автобусі}…', '[ви висипаєтесь]'],
   items=['Машина приїде\n[до вашого під’їзду]', 'Ваш маршрут,\n[а не розклад]', '[Працюйте]\nабо [читайте]',
          'Кордон — [у теплі]', 'Вода й зарядка — [поруч]', 'І в аеропорт —\n[свіжою]'],
   cta=['ЇДЕТЕ В МОЛДОВУ', '[НА СВЯТА?]'], cta_sub='Напишіть у Direct дату й місто —\nмашина приїде до дверей', cta_note=None),
 'MD-UA': dict(route='МОЛДОВА → УКРАЇНА', hook=['Після перельоту —', 'ще й {в автобус}?', '[Ні, дякую]'],
   items=['Зустрінемо\n[в аеропорту]', 'Рейс затримався?\n[Чекаємо без доплати]', '[Працюйте]\nабо [читайте]',
          'Кордон — [у теплі]', 'Вода й зарядка — [поруч]', 'До дверей дому —\n[без передоплати]'],
   cta=['ЛЕТИТЕ', '[В КИШИНІВ?]'], cta_sub='Напишіть у Direct дату рейсу й місто —\nзустрінемо й довеземо додому', cta_note='Без передоплати'),
}

def rich_line(draw, sh, x, y, line, f, base=WH):
    """[accent] and {struck} segments"""
    import re
    for seg in re.split(r'(\[[^\]]*\]|\{[^}]*\})', line):
        if not seg: continue
        col, strike, s = base, False, seg
        if seg[0] == '[': col, s = BRASS, seg[1:-1]
        if seg[0] == '{': col, s, strike = (190, 186, 178), seg[1:-1], True
        T.draw_tracked(sh, (x, y+4), s, f, (0, 0, 0, 170)); T.draw_tracked(draw, (x, y), s, f, col)
        w = T.tracked_width(s, f)
        if strike: draw.rectangle([x-6, y+f.size*0.55, x+w+6, y+f.size*0.55+max(6, f.size//9)], fill=BRASS+(255,))
        x += w
    return x

def plain(s): return s.replace('[', '').replace(']', '').replace('{', '').replace('}', '')

def hook_img(lines):
    sz = 92
    while max(T.tracked_width(plain(l).upper(), T.font('Manrope-ExtraBold.ttf', sz)) for l in lines) > 1080-2*T.X0: sz -= 4
    f = T.font('Manrope-ExtraBold.ttf', sz); lh = int(sz*1.11)
    img = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    g = np.zeros((1000, 1080, 4), np.uint8); g[..., 3] = (np.linspace(1, 0, 1000)**0.55*235)[:, None].astype(np.uint8); img.alpha_composite(Image.fromarray(g))
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    y = 300
    for l in lines:
        w = T.tracked_width(plain(l).upper(), f)
        rich_line(ImageDraw.Draw(txt), ImageDraw.Draw(sh), (1080-w)/2, y, l.upper(), f); y += lh
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8))); return Image.alpha_composite(img, txt)

def box_img(text):
    f = T.font('Manrope-ExtraBold.ttf', 46); lh = 58; lines = text.split('\n')
    w = max(T.tracked_width(plain(l), f) for l in lines); bw, bh = int(w+64), lh*len(lines)+40
    img = Image.new('RGBA', (bw+40, bh+40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([20, 20, 20+bw, 20+bh], radius=26, fill=(20, 20, 23, 200))
    sh = ImageDraw.Draw(Image.new('RGBA', img.size)); y = 20+18
    for l in lines:
        lw = T.tracked_width(plain(l), f); rich_line(d, sh, 20+(bw-lw)/2, y, l, f); y += lh
    return img

def badge_img(route):
    fr = T.font('Manrope-Bold.ttf', 26) if True else None
    fp = T.font('Manrope-ExtraBold.ttf', 40); fs = T.font('Manrope-SemiBold.ttf', 32)
    wp = T.tracked_width('від $500', fp); ws = T.tracked_width(' · залежно від міста', fs); wr = T.tracked_width(route, fr)
    iw = 64; inner = max(wp+ws, wr)+iw+22; bw, bh = int(inner+56), 116
    img = Image.new('RGBA', (bw+20, bh+20), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle([10, 10, 10+bw, 10+bh], radius=30, fill=(20, 20, 23, 205), outline=ACC+(150,), width=2)
    s = SYM.resize((iw, int(SYM.height*iw/SYM.width)), Image.LANCZOS); img.alpha_composite(s, (38, 10+(bh-s.height)//2))
    x0 = 38+iw+22
    T.draw_tracked(d, (x0, 26), route, fr, ACC+(255,))
    T.draw_tracked(d, (x0, 58), 'від $500', fp, WH); T.draw_tracked(d, (x0+wp, 66), ' · залежно від міста', fs, WH)
    return img

def cta_img(v):
    img = Image.new('RGBA', (1080, 1920), (8, 8, 10, 150)); d = ImageDraw.Draw(img); sh = ImageDraw.Draw(Image.new('RGBA', img.size))
    lg = LOCK.resize((420, int(LOCK.height*420/LOCK.width)), Image.LANCZOS); img.alpha_composite(lg, ((1080-lg.width)//2, 400))
    f = T.font('Manrope-ExtraBold.ttf', 84); y = 560
    for l in v['cta']:
        w = T.tracked_width(plain(l), f); rich_line(d, sh, (1080-w)/2, y, l, f); y += 96
    fs = T.font('Manrope-SemiBold.ttf', 40); y += 18
    for l in v['cta_sub'].split('\n'):
        w = T.tracked_width(l, fs); T.draw_tracked(d, ((1080-w)/2, y), l, fs, WH); y += 52
    fb = T.font('Manrope-ExtraBold.ttf', 42); bt = 'Написати в Direct →'; bw = T.tracked_width(bt, fb)+90; y += 30
    d.rounded_rectangle([(1080-bw)/2, y, (1080+bw)/2, y+92], radius=46, fill=ACC+(255,))
    T.draw_tracked(d, ((1080-bw)/2+45, y+20), bt, fb, DARK)
    if v['cta_note']:
        fn = T.font('Manrope-SemiBold.ttf', 34); w = T.tracked_width(v['cta_note'], fn); T.draw_tracked(d, ((1080-w)/2, y+118), v['cta_note'], fn, ACC+(255,))
    return img

def build_base():
    ins, f = [], []
    for i, (src, a, d) in enumerate(EDIT):
        ins += ['-ss', f'{a}', '-t', f'{d+0.1}', '-i', src]
        f.append(f'[{i}:v]scale=1080:1920,setsar=1,fps=25,trim=duration={d:.3f},setpts=PTS-STARTPTS[s{i}]')
    f.append(''.join(f'[s{i}]' for i in range(len(EDIT))) + f'concat=n={len(EDIT)}:v=1:a=0[v]')
    tot = sum(d for *_, d in EDIT)
    ins += ['-t', f'{tot}', '-i', V5]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[v]', '-map', f'{len(EDIT)}:a',
                    '-c:v', 'prores_ks', '-profile:v', '3', '-c:a', 'pcm_s16le', '-t', f'{tot}', OUTD+'base.mov'], check=True)
    return tot

def main():
    import os; os.makedirs(OUTD, exist_ok=True)
    tot = build_base(); base = OUTD+'base.mov'
    starts = np.cumsum([0]+[d for *_, d in EDIT])
    for key, v in VERS.items():
        ins, f, last = [], [], '0:v'
        def add(img, a, b, x, y, name, pop=True):
            nonlocal last
            p = f'{OUTD}{key}_{name}.png'; img.save(p); ins.extend(['-loop', '1', '-t', f'{b-a:.2f}', '-i', p]); n = ins.count('-i')
            fx = "scale=w='trunc(iw*(0.9+0.1*(1-pow(1-min(1,t/0.25),3)))/2)*2':h=-2:eval=frame," if pop else ''
            f.append(f"[{n}:v]format=rgba,{fx}fade=in:st=0:d=0.2:alpha=1,fade=out:st={max(0, b-a-0.2):.2f}:d=0.2:alpha=1,setpts=PTS+{a:.2f}/TB[o{n}]")
            cx, cy = x+img.width/2, y+img.height/2
            f.append(f"[{last}][o{n}]overlay=x='{cx:.0f}-w/2':y='{cy:.0f}-h/2':eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[w{n}]"); last = f'w{n}'
        add(hook_img(v['hook']), 0.0, starts[1], 0, 0, 'hook', pop=False)
        for k, txt in enumerate(v['items']):
            a, b = starts[k+1]+0.05, starts[k+2]-0.02
            im = box_img(txt); x = (1080-im.width)//2
            # head-safe: top (y 292) if free, else just above the badge
            m = T.head_mask(base, a, b); y = 292
            if k == 5: y = 1100-im.height+14
            elif m[y:y+im.height, x:x+im.width].sum() > 1500:
                y = 1075-im.height
                if k == 2: y = 960-im.height//2 if m[960-im.height//2:960+im.height//2, x:x+im.width].sum() < 1500 else y
            add(im, a, b, x, y, f'box{k}')
        add(cta_img(v), starts[-2], tot, 0, 0, 'cta', pop=False)
        bd = badge_img(v['route']); add(bd, starts[1], tot, (1080-bd.width)//2, 1100, 'badge', pop=False)   # after the hook: the sleeping head sits at badge height
        out = f'{OUTD}ES_Reel03_{key}_Nikoly-avtobusom_9x16.mp4' if key == 'UA-MD' else f'{OUTD}ES_Reel03_{key}_Pryletila-v-Kyshyniv_9x16.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base, *ins, '-filter_complex', ';'.join(f)+f';[{last}]fade=out:st={tot-0.3:.2f}:d=0.3[vout]',
                        '-map', '[vout]', '-map', '0:a', '-af', f'afade=t=out:st={tot-1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
        print('done', out)

if __name__ == '__main__':
    main()
