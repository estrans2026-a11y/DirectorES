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
 (9.9, 11.85, 'title', 'Молдова 🇲🇩 → Україна 🇺🇦\n— прямо до дверей'),
 (12.1, 16.45, 'title', 'Заради цього моменту ви й їхали'),
 (16.7, 18.6, 'title', 'Цього Різдва — разом 🎄'),
]
OUTRO_T = 18.8
OUTRO_DIR = 'Молдова 🇲🇩 → Україна 🇺🇦'
NAME = 'ES_Dec2026_V2B_Tato-chekaie_{}_9x16'
TOP_HALF = [(960, 1.0), (960, 0.9), (960, 0.8)]          # doc: upper half of the frame
FALLBACK = [(1250, 1.0), (1250, 0.9), (1420, 0.9), (1480, 0.8), (1480, 0.7)]   # only if heads leave no room

def is_emoji(ch): return ord(ch) > 0x2600 and ch not in '→—«»…’'

def split_emoji(s):
    s = s.replace('️', '')
    if s and is_emoji(s[-1]): return s[:-1].rstrip(), s[-1]
    return s, None

def is_emo_cp(c): return 0x1F000 <= ord(c) <= 0x1FAFF or 0x2600 <= ord(c) <= 0x27BF
def tokens(s):
    s = s.replace('\ufe0f', ''); out = []; i = 0
    while i < len(s):
        c = s[i]
        if 0x1F1E6 <= ord(c) <= 0x1F1FF and i+1 < len(s):
            out.append(('e', s[i:i+2])); i += 2
        elif is_emo_cp(c):
            out.append(('e', c)); i += 1
        else:
            j = i
            while j < len(s) and not (is_emo_cp(s[j]) or 0x1F1E6 <= ord(s[j]) <= 0x1F1FF): j += 1
            out.append(('t', s[i:j])); i = j
    return out
def measure(s, f):
    return sum(T.tracked_width(x, f) if k == 't' else f.size*1.12 for k, x in tokens(s))
def draw_rich(layer, shadow, xy, s, f, fill):
    x, y = xy
    for k, x_ in tokens(s):
        if k == 't':
            if shadow is not None: T.draw_tracked(shadow, (x, y+3), x_, f, (0, 0, 0, 170))
            T.draw_tracked(ImageDraw.Draw(layer), (x, y), x_, f, fill); x += T.tracked_width(x_, f)
        else:
            e = emoji_img(x_, int(f.size*0.82)); layer.alpha_composite(e, (int(x+f.size*0.1), int(y+f.size*0.22))); x += f.size*1.12

# short words that must never hang at the end of a line (owner rule 01.12): prepositions, conjunctions, particles
GLUE = {'в','у','з','із','зі','до','на','за','від','по','під','над','без','для','про','через','біля','о','об','при','між',
        'й','і','та','а','але','чи','ні','не','що','як','щоб','—','→'}
def glue(text):
    w = text.split(' '); out = []
    i = 0
    while i < len(w):
        cur = w[i]
        while cur.split('\u00a0')[-1].lower().strip('«') in GLUE and i+1 < len(w):   # bind short word to the next one
            i += 1; cur = cur+'\u00a0'+w[i]
        out.append(cur); i += 1
    s = ' '.join(out)
    # keep an emoji with the word before it
    import re
    return re.sub(' (?=[\U0001F1E6-\U0001F1FF\U0001F300-\U0001FAFF\u2600-\u27BF])', '\u00a0', s)

def wrap(text, f, maxw):
    if '\n' in text:
        return [l for part in text.split('\n') for l in wrap(part, f, maxw)]
    words = glue(text).split(' '); lines = []; cur = ''
    for w_ in words:
        t = (cur+' '+w_).strip()
        if measure(t, f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur)
    # no single-word last line: pull one word down from the previous line (if it fits)
    if len(lines) > 1 and ' ' not in lines[-1] and lines[-2].count(' ') >= 2:
        head, tail = lines[-2].rsplit(' ', 1)
        if measure(tail+' '+lines[-1], f) <= maxw: lines[-2], lines[-1] = head, tail+' '+lines[-1]
    return [l.replace('\u00a0', ' ') for l in lines]

def emoji_img(e, size):
    im = Image.new('RGBA', (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), e, font=EMO, embedded_color=True)
    im = im.crop(im.getbbox()); r = size/im.height
    return im.resize((int(im.width*r), size), Image.LANCZOS)

def title_block(text, scale):
    """returns RGBA image of the block (full width), block height, block width"""
    ts = int(86*scale); f = T.font('Manrope-ExtraBold.ttf', ts)
    lines = wrap(text, f, W-2*T.X0)
    lh = int(ts*1.16); bh = lh*len(lines)
    return lines, f, None, bh, int(max(measure(l, f) for l in lines))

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
    for l in lines:
        draw_rich(txt, ds, (x0, y), l, f, T.WHITE); y += int(f.size*1.16)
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

BADGE = Image.open('/home/user/DirectorES/assets/brand/badge-light.png').convert('RGBA')
BADGE_PX = 120
def render_hook(text, scale, x0):
    t_img, bh, bw = render_title(text, scale, x0)
    off = BADGE_PX+28
    img = Image.new('RGBA', (W, t_img.height+off), (0, 0, 0, 0))
    b = BADGE.resize((BADGE_PX, BADGE_PX), Image.LANCZOS)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.alpha_composite(Image.new('RGBA', b.size, (0, 0, 0, 150)), (x0, 50)); 
    m = Image.new('L', img.size, 0); m.paste(b.split()[3], (x0, 53)); shade = Image.new('RGBA', img.size, (0, 0, 0, 0)); shade.putalpha(m.point(lambda v: v*0.6).filter(ImageFilter.GaussianBlur(6)))
    img = Image.alpha_composite(img, shade); img.alpha_composite(b, (x0, 50))
    img.alpha_composite(t_img, (0, off))
    return img, bh+off, bw

def place_block(kind, text, a, b):
    mask = T.head_mask(SRC, a, b)
    for ladder in (TOP_HALF, FALLBACK):
        for ymax, sc in ladder:
            T.Y_MAX = ymax
            if kind == 'bubble':
                _, bh, bw = render_bubble(text, sc, T.X0)
            else:
                _, _, _, bh, bw = title_block(text, sc)
                if kind == 'hook': bh += BADGE_PX+28
            y, x0, ov = T.place(mask, bh+20, bw)
            if ov == 0:
                img = {'bubble': render_bubble, 'hook': render_hook}.get(kind, render_title)(text, sc, x0)[0]
                return img, y, x0, sc, 0
    img = {'bubble': render_bubble, 'hook': render_hook}.get(kind, render_title)(text, 0.7, T.X0)[0]
    return img, y, x0, 0.7, ov

def centered_rich(text, fontname, size):
    f = T.font(fontname, size); bw = int(measure(text, f))
    img = Image.new('RGBA', (W, int(size*1.4)+120), (0, 0, 0, 0)); shd = Image.new('RGBA', img.size, (0, 0, 0, 0))
    x = (W-bw)//2; draw_rich(img, ImageDraw.Draw(shd), (x, 50), text, f, T.WHITE)
    return Image.alpha_composite(shd.filter(ImageFilter.GaussianBlur(7)), img)

def centered(text, fontname, size):
    f = T.font(fontname, size); bw = int(T.tracked_width(text, f))
    return T.render_block([('sub', text, f, 0)], int(size*1.4), bw, align='center')

def build(hook_id):
    os.makedirs(OUT, exist_ok=True); tmp = f'{OUT}/_{hook_id}'; os.makedirs(tmp, exist_ok=True)
    blocks = [(0.0, 1.75, 'hook', HOOKS[hook_id])] + BODY
    ins, filt, report, last = [], [], [], '0:v'
    starts = T.shot_starts(KEY) if KEY in json.load(open('/home/user/footage/tools/spec5.json')) else []
    exp = []
    for (a, b, kind, text) in blocks:
        r = place_block(kind, text, a, b)
        if r[4] == 0 or not starts:
            exp.append((a, b, kind, text, r)); continue
        for (a2, b2) in T.split_by_shots(a, b, starts):           # no common safe spot: place per shot
            exp.append((a2, b2, kind, text, place_block(kind, text, a2, b2)))
    for j, (a, b, kind, text, (img, y, x0, sc, ov)) in enumerate(exp):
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
    for k, (img, ytop) in enumerate(((centered_rich(OUTRO_DIR, 'Manrope-ExtraBold.ttf', 64), int(H*0.46)-75-130-50),
                                    (centered('Напишіть нам — забронюємо святкову дату', 'Manrope-SemiBold.ttf', 44), int(H*0.46)+75+40-50))):
        p = f'{tmp}/out{k}.png'; img.save(p)
        ins += ['-loop', '1', '-t', f'{cb-ca:.2f}', '-i', p]; n = len(ins)//6
        filt.append(f'[{n}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={cb-ca-0.3:.2f}:d=0.3:alpha=1,setpts=PTS+{ca:.2f}/TB[c{k}]')
        nxt = 'vout' if k == 1 else 'vc0'
        filt.append(f"[{last}][c{k}]overlay=x=0:y={ytop}:eof_action=pass:enable='between(t,{ca:.2f},{cb:.2f})'[{nxt}]"); last = nxt
    name = NAME.format(hook_id)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, *ins, '-filter_complex', ';'.join(filt), '-map', '[vout]',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-an', '-movflags', '+faststart', f'{OUT}/{name}.mp4'], check=True)
    json.dump(report, open(f'{OUT}/{name}_placement.json', 'w'), ensure_ascii=False, indent=1)
    print(name, 'max head overlap px:', max(r['head_overlap_px'] for r in report), flush=True)

if __name__ == '__main__':
    for h in (sys.argv[1:] or HOOKS): build(h)
