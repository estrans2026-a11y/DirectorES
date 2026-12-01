"""V2B 'Тато чекає вдома' — texts from the owner's doc (01.12), 6 hook variants, no price.
Reuses titles.py helpers (Manrope, tracking -4%, head/face-safe placement)."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
import titles as T
from PIL import Image, ImageDraw, ImageFont, ImageFilter

KEY = 'V2B_tato_family_v3'
SRC = T.SRC.format(KEY)
OUT = '/home/user/footage/final8'
EMO = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
W, H = T.W, T.H

HOOKS = {
 'H1_znaiomo':       'Двоє дітей, сумки й пересадки. Знайомо?',
 'H2_tato-chekaie':  'Тато чекає. Діти рахують дні',
 'H3_do-rizdva':     'До Різдва менше місяця. А ви ще не знаєте, як доїхати?',
 'H4_avtobusom':     'Знову везти дітей додому автобусом?',
 'H5_mam-tato':      '«Мам, а тато нас чекає?»',
 'H6_dlia-mam':      'Мами, які самі везуть дітей додому на свята, — це для вас',
}
# (start, end, kind, text) — timings follow the doc, snapped to our shot cuts
BODY = [
 (1.9, 3.7, 'title', 'Без автобусів, пересадок і важких сумок'),
 (3.9, 5.7, 'bubble', 'Тату, ми вже їдемо ❤️'),
 (5.9, 7.9, 'title', 'Діти сміються, а не плачуть від втоми'),
 (8.05, 9.7, 'title', 'А вдома тато вже накриває на стіл…'),
 (9.9, 11.85, 'title', 'Молдова → Україна — прямо до дверей'),
 (12.1, 16.45, 'title', 'Заради цього моменту ви й їхали'),
 (16.7, 18.6, 'title', 'Цього Різдва — разом 🎄'),
]
OUTRO_T = 18.8
TOP_HALF = [(960, 1.0), (960, 0.9), (960, 0.8)]          # doc: upper half of the frame
FALLBACK = [(1250, 1.0), (1250, 0.9), (1420, 0.9), (1480, 0.8), (1480, 0.7)]   # only if heads leave no room

def is_emoji(ch): return ord(ch) > 0x2600 and ch not in '→—«»…’'

def split_emoji(s):
    s = s.replace('️', '')
    if s and is_emoji(s[-1]): return s[:-1].rstrip(), s[-1]
    return s, None

def wrap(text, f, maxw):
    words = text.split(' '); lines = []; cur = ''
    for w_ in words:
        t = (cur+' '+w_).strip()
        if T.tracked_width(t, f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def emoji_img(e, size):
    im = Image.new('RGBA', (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), e, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); r = size/im.height
    return im.resize((int(im.width*r), size), Image.LANCZOS)

def title_block(text, scale):
    """returns RGBA image of the block (full width), block height, block width"""
    body, emo = split_emoji(text)
    ts = int(86*scale); f = T.font('Manrope-ExtraBold.ttf', ts)
    lines = wrap(body, f, W-2*T.X0-(ts if emo else 0))
    lh = int(ts*1.16); bh = lh*len(lines)
    widths = [T.tracked_width(l, f) for l in lines]
    if emo: widths[-1] += ts*1.05
    return lines, f, emo, bh, int(max(widths))

def render_title(text, scale, x0):
    lines, f, emo, bh, bw = title_block(text, scale)
    img = Image.new('RGBA', (W, bh+120), (0, 0, 0, 0))
    plate = Image.new('L', img.size, 0)
    ImageDraw.Draw(plate).rounded_rectangle([x0-40, 20, x0+bw+40, bh+80], radius=60, fill=95)
    sh = Image.new('RGBA', img.size, (8, 8, 10, 0)); sh.putalpha(plate.filter(ImageFilter.GaussianBlur(45)))
    img = Image.alpha_composite(img, sh)
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); shd = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(shd)
    y = 50
    for i, l in enumerate(lines):
        T.draw_tracked(ds, (x0, y+3), l, f, (0, 0, 0, 170)); T.draw_tracked(dt, (x0, y), l, f, T.WHITE)
        if emo and i == len(lines)-1:
            e = emoji_img(emo, int(f.size*0.86)); txt.alpha_composite(e, (int(x0+T.tracked_width(l, f)+f.size*0.2), y+int(f.size*0.2)))
        y += int(f.size*1.16)
    img = Image.alpha_composite(img, shd.filter(ImageFilter.GaussianBlur(7)))
    return Image.alpha_composite(img, txt), bh, bw

def render_bubble(text, scale, x0):
    """messenger bubble: white rounded bubble, dark text, small time + double tick"""
    body, emo = split_emoji(text)
    fs = int(54*scale); f = T.font('Manrope-SemiBold.ttf', fs); fsm = T.font('Manrope-Medium.ttf', int(28*scale))
    tw = T.tracked_width(body, f) + (fs*1.15 if emo else 0)
    pad = int(34*scale); bw = int(tw+2*pad+int(120*scale)); bh = int(fs*1.5+2*pad*0.7)
    img = Image.new('RGBA', (W, bh+120), (0, 0, 0, 0))
    sh = Image.new('L', img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([x0, 58, x0+bw, 58+bh], radius=int(42*scale), fill=120)
    shade = Image.new('RGBA', img.size, (0, 0, 0, 0)); shade.putalpha(sh.filter(ImageFilter.GaussianBlur(18)))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, 50, x0+bw, 50+bh], radius=int(42*scale), fill=(255, 255, 255, 250))
    d.polygon([(x0+bw-10, 50+bh-34), (x0+bw+18, 50+bh+4), (x0+bw-44, 50+bh-6)], fill=(255, 255, 255, 250))   # tail
    ty = 50+int(bh/2-fs*0.62)
    T.draw_tracked(d, (x0+pad, ty), body, f, (18, 18, 20))
    if emo:
        img.alpha_composite(emoji_img(emo, int(fs*0.9)), (int(x0+pad+T.tracked_width(body, f)+fs*0.25), ty+int(fs*0.18)))
    d.text((x0+bw-int(108*scale), 50+bh-int(44*scale)), '12:27', font=fsm, fill=(130, 130, 136))
    d.text((x0+bw-int(40*scale), 50+bh-int(46*scale)), '✓✓', font=T.font('Manrope-SemiBold.ttf', int(24*scale)), fill=(46, 150, 230))
    return img, bh, bw

def place_block(kind, text, a, b):
    mask = T.head_mask(SRC, a, b)
    for ladder in (TOP_HALF, FALLBACK):
        for ymax, sc in ladder:
            T.Y_MAX = ymax
            if kind == 'bubble':
                _, bh, bw = render_bubble(text, sc, T.X0)
            else:
                _, _, _, bh, bw = title_block(text, sc)
            y, x0, ov = T.place(mask, bh+20, bw)
            if ov == 0:
                img = (render_bubble if kind == 'bubble' else render_title)(text, sc, x0)[0]
                return img, y, x0, sc, 0
    img = (render_bubble if kind == 'bubble' else render_title)(text, 0.7, T.X0)[0]
    return img, y, x0, 0.7, ov

def centered(text, fontname, size):
    f = T.font(fontname, size); bw = int(T.tracked_width(text, f))
    return T.render_block([('sub', text, f, 0)], int(size*1.4), bw, align='center')

def build(hook_id):
    os.makedirs(OUT, exist_ok=True); tmp = f'{OUT}/_{hook_id}'; os.makedirs(tmp, exist_ok=True)
    blocks = [(0.12, 1.75, 'title', HOOKS[hook_id])] + BODY
    ins, filt, report, last = [], [], [], '0:v'
    for j, (a, b, kind, text) in enumerate(blocks):
        img, y, x0, sc, ov = place_block(kind, text, a, b)
        p = f'{tmp}/b{j}.png'; img.save(p)
        report.append(dict(t=[a, b], text=text, y=y, x=x0, scale=sc, head_overlap_px=ov))
        ins += ['-loop', '1', '-t', f'{b-a:.2f}', '-i', p]; n = len(ins)//6; d = b-a
        pop = "+if(lt(t-%.2f,0.3),18*(1-(t-%.2f)/0.3),0)" % (a, a)
        filt.append(f'[{n}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={d-0.2:.2f}:d=0.2:alpha=1,setpts=PTS+{a:.2f}/TB[o{j}]')
        filt.append(f"[{last}][o{j}]overlay=x=0:y='{y-50}{pop}':eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[v{j}]")
        last = f'v{j}'
    # outro: direction above the logo, CTA below
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout)
    ca, cb = OUTRO_T+0.8, dur-0.75
    for k, (img, ytop) in enumerate(((centered('Молдова → Україна', 'Manrope-ExtraBold.ttf', 64), int(H*0.46)-75-130-50),
                                    (centered('Напишіть нам — забронюємо святкову дату', 'Manrope-SemiBold.ttf', 44), int(H*0.46)+75+40-50))):
        p = f'{tmp}/out{k}.png'; img.save(p)
        ins += ['-loop', '1', '-t', f'{cb-ca:.2f}', '-i', p]; n = len(ins)//6
        filt.append(f'[{n}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={cb-ca-0.3:.2f}:d=0.3:alpha=1,setpts=PTS+{ca:.2f}/TB[c{k}]')
        nxt = 'vout' if k == 1 else 'vc0'
        filt.append(f"[{last}][c{k}]overlay=x=0:y={ytop}:eof_action=pass:enable='between(t,{ca:.2f},{cb:.2f})'[{nxt}]"); last = nxt
    name = f'ES_Dec2026_V2B_Tato-chekaie_{hook_id}_9x16'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, *ins, '-filter_complex', ';'.join(filt), '-map', '[vout]',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-an', '-movflags', '+faststart', f'{OUT}/{name}.mp4'], check=True)
    json.dump(report, open(f'{OUT}/{name}_placement.json', 'w'), ensure_ascii=False, indent=1)
    print(name, 'max head overlap px:', max(r['head_overlap_px'] for r in report), flush=True)

if __name__ == '__main__':
    for h in (sys.argv[1:] or HOOKS): build(h)
