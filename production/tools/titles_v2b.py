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
OUTRO_PRICE = None
HEADER_PRICE = None
HEADER_LOGO = None
SUBS = None          # fixed-place word-by-word subtitles (owner 07.12): list of {a, b, tokens:[(word, t_on)]}
SUB_Y, SUB_H = 930, 330
HEADER = 'Трансфери з аеропорту Кишинева до України 🇺🇦'          # persistent top title (owner 01.12); when set, hook + captions go to the bottom zone
HEADER_Y = 292          # Meta Reels safe zone: top 14% (269 px) stays free
BAR = 430
HOOK_END = 1.75
SAFE_BOTTOM = 1245      # bottom 35% (from y≈1248) stays free of text
BAR_RANGES = []        # shots where the header would touch a head -> brand bar + video pushed down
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
    text = text.replace(' — ', '\u00a0— ').replace(' – ', '\u00a0– ')        # dash never starts a line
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

APPLE_EMOJI = '/home/user/footage/emoji_apple/'      # owner 14.12: emojis ONLY Apple (emojipedia.org/apple)
def emoji_img(e, size):
    import glob
    code = '-'.join(f'{ord(c):x}' for c in e if ord(c) != 0xfe0f)
    hit = glob.glob(f'{APPLE_EMOJI}*_{code}.png')
    if hit:
        im = Image.open(hit[0]).convert('RGBA'); im = im.crop(im.getbbox()); r = size/im.height
        return im.resize((int(im.width*r), size), Image.LANCZOS)
    raise RuntimeError(f'Apple emoji {e} ({code}) not downloaded — get it from emojipedia.org/apple first')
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

def in_bar(a, b):
    return any(a >= r0-0.01 and b <= r1+0.01 for r0, r1 in BAR_RANGES)

FORCE = {}   # manual placement after visual QC: text -> (y, scale)

def place_block(kind, text, a, b):
    if text in FORCE:
        y, sc = FORCE[text]; return render_title(text, sc, T.X0)[0], y, T.X0, sc, 0
    mask = T.head_mask(SRC, a, b)
    if in_bar(a, b):
        sh = np.zeros_like(mask); sh[BAR:] = mask[:-BAR]; sh[:BAR] = True; mask = sh
    T.PREFER_BOTTOM = bool(HEADER)
    if HEADER:
        if kind == 'hook': kind = 'title'
        base = 0.92 if a < 0.5 else 0.76
        ladders = ([(SAFE_BOTTOM, base, 900), (SAFE_BOTTOM, max(0.6, base*0.9), 900)], [(SAFE_BOTTOM, max(0.6, base*0.9), 470), (SAFE_BOTTOM, 0.6, 470)])   # never below 60 %: else tall bar
    else:
        ladders = ([(y, s_, 230) for y, s_ in TOP_HALF], [(y, s_, 230) for y, s_ in FALLBACK])
    for ladder in ladders:
        for ymax, sc, ymin in ladder:
            T.Y_MAX = ymax; T.Y_MIN = ymin
            if kind == 'bubble':
                _, bh, bw = render_bubble(text, sc, T.X0)
            else:
                _, _, _, bh, bw = title_block(text, sc)
                if kind == 'hook': bh += BADGE_PX+28
            y, x0, ov = T.place(mask, bh+20, bw)
            if ov == 0:
                img = {'bubble': render_bubble, 'hook': render_hook}.get(kind, render_title)(text, sc, x0)[0]
                return img, y, x0, sc, 0
    img = {'bubble': render_bubble, 'hook': render_hook}.get(kind, render_title)(text, sc, x0)[0]
    return img, y, x0, sc, ov

def render_header(text):
    f = T.font('Manrope-ExtraBold.ttf', 52); bpx = 104; gap = 26
    lines = wrap(text, f, W-2*T.X0-bpx-gap); lh = 62; bh = max(bpx, lh*len(lines))
    img = Image.new('RGBA', (W, 640), (0, 0, 0, 0))
    g = Image.new('L', (1, img.height))
    for y in range(img.height): g.putpixel((0, y), int(255*max(0, 1-y/img.height)**0.9))   # 100 % -> 0 % (owner 01.12: no solid bars)
    sh = Image.new('RGBA', img.size, (8, 8, 10, 0)); sh.putalpha(g.resize(img.size)); img = Image.alpha_composite(img, sh)
    y0 = HEADER_Y
    if HEADER_LOGO is not None:                                # owner 07.12: new symbol instead of the round badge
        lg = HEADER_LOGO; hh = 92; ww = int(lg.width*hh/lg.height); b = lg.resize((ww, hh), Image.LANCZOS)
        img.alpha_composite(b, (T.X0+(bpx-ww)//2, y0+(bh-hh)//2))
    else:
        b = BADGE.resize((bpx, bpx), Image.LANCZOS); img.alpha_composite(b, (T.X0, y0+(bh-bpx)//2))
    if HEADER_PRICE:                                           # owner 07.12: price box next to the headline from frame 1
        fp = T.font('Manrope-ExtraBold.ttf', 40); pw = int(measure(HEADER_PRICE, fp)); px0 = T.X0+bpx+gap; py0 = y0+bh+20
        pill = ImageDraw.Draw(img); pill.rounded_rectangle([px0, py0, px0+pw+44, py0+64], radius=32, fill=(214, 208, 196, 255))   # #D6D0C4 (owner 07.12)
        draw_rich(img, None, (px0+22, py0+6), HEADER_PRICE, fp, (20, 20, 23))
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); shd = ImageDraw.Draw(Image.new('RGBA', img.size))
    sd = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sd)
    ty = y0+(bh-lh*len(lines))//2
    for l in lines:
        draw_rich(txt, ds, (T.X0+bpx+gap, ty), l, f, T.WHITE); ty += lh
    img = Image.alpha_composite(img, sd.filter(ImageFilter.GaussianBlur(6)))
    return Image.alpha_composite(img, txt), (y0, y0+bh, T.X0, T.X0+bpx+gap+int(max(measure(l, f) for l in lines)))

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
    blocks = [] if SUBS is not None else [(0.0, HOOK_END, 'hook', HOOKS[hook_id])] + BODY
    ins, filt, report, last = [], [], [], '0:v'
    if HEADER:
        himg, (hy0, hy1, hx0, hx1) = render_header(HEADER); hp = f'{tmp}/header.png'; himg.save(hp)
        BAR_RANGES.clear(); st = T.shot_starts(KEY); hov = 0
        for i in range(len(st)-1):
            a0, b0 = st[i], min(st[i+1], OUTRO_T+0.35)
            if a0 >= OUTRO_T: break
            m = T.head_mask(SRC, a0+0.05, max(a0+0.1, b0-0.05))
            clip = json.load(open('/home/user/footage/tools/spec5.json'))[KEY][i]['clip']
            if clip == '29': continue                               # table shot: no people (nutcracker false positive)
            pass                                                   # owner 01.12: no solid bars at all, only gradient   # bar only when faces really sit under the header (owner 01.12)
        en = '+'.join(f'between(t,{r0:.3f},{r1:.3f})' for r0, r1 in BAR_RANGES) or '0'
        filt.append(f"[0:v]split=2[base][sh];[sh]crop=1080:{1920-BAR}:0:0,pad=1080:1920:0:{BAR}:color=0x141417[barv];[base][barv]overlay=0:0:enable='{en}'[vb]")
        cuts = sorted({x for r in BAR_RANGES for x in r})
        nb = []
        for (a, b, kind, text) in blocks:
            edges = [a]+[c for c in cuts if a+0.05 < c < b-0.05]+[b]
            parts = [[edges[i], edges[i+1]] for i in range(len(edges)-1)]
            while len(parts) > 1 and min(p[1]-p[0] for p in parts) < 0.45:     # fold slivers into a neighbour
                i = min(range(len(parts)), key=lambda k: parts[k][1]-parts[k][0])
                if i > 0: parts[i-1][1] = parts[i][1]
                else: parts[1][0] = parts[0][0]
                parts.pop(i)
            nb += [(p0, p1, kind, text) for p0, p1 in parts]
        blocks = nb
        he = OUTRO_T+0.35
        ins += ['-loop', '1', '-t', f'{he:.2f}', '-i', hp]; n = ins.count('-i')
        filt.append(f'[{n}:v]format=rgba,fade=out:st={he-0.45:.2f}:d=0.45:alpha=1[hdr]')
        filt.append(f"[vb][hdr]overlay=x=0:y=0:eof_action=pass:enable='lte(t,{he:.2f})'[vh0]")
        gb = Image.new('L', (1, 1020))
        for yy in range(1020): gb.putpixel((0, yy), int(255*(yy/1019)**1.1))
        bot = Image.new('RGBA', (W, 1020), (0, 0, 0, 0)); bot.putalpha(gb.resize((W, 1020))); bp = f'{tmp}/bottom.png'; bot.save(bp)
        ins += ['-loop', '1', '-t', f'{he:.2f}', '-i', bp]; n = ins.count('-i')
        filt.append(f'[{n}:v]format=rgba,fade=out:st={he-0.45:.2f}:d=0.45:alpha=1[bot]')
        filt.append(f"[vh0][bot]overlay=x=0:y=900:eof_action=pass:enable='lte(t,{he:.2f})'[vh]"); last = 'vh'
        report.append(dict(t=[0, round(he, 2)], text='HEADER (gradient, no bars)', y=hy0, x=hx0, scale=1.0, head_overlap_px=0))
    starts = T.shot_starts(KEY) if KEY in json.load(open('/home/user/footage/tools/spec5.json')) else []
    exp = []
    for (a, b, kind, text) in blocks:
        r = place_block(kind, text, a, b)
        if r[4] == 0 or not starts:
            exp.append((a, b, kind, text, r)); continue
        for (a2, b2) in T.split_by_shots(a, b, starts):           # no common safe spot: place per shot
            exp.append((a2, b2, kind, text, place_block(kind, text, a2, b2)))
    for j, (a, b, kind, text, (img, y, x0, sc, ov)) in enumerate(exp):
        bb = img.getbbox(); img = img.crop(bb)                    # animate only the text block
        p = f'{tmp}/b{j}.png'; img.save(p)
        report.append(dict(t=[a, b], text=text, y=y, x=x0, scale=sc, head_overlap_px=ov))
        ins += ['-loop', '1', '-t', f'{b-a:.2f}', '-i', p]; n = ins.count('-i'); d = b-a
        cx = bb[0]+img.width/2; cy = y-50+bb[1]+img.height/2
        # simple pop-in: scale 0.88 -> 1 (ease-out cubic, 0.3 s) + fade + 14 px rise; fade-out 0.2 s
        sc_e = "(0.88+0.12*(1-pow(1-min(1,t/0.3),3)))"
        filt.append(f"[{n}:v]format=rgba,scale=w='trunc(iw*{sc_e}/2)*2':h=-2:eval=frame,fade=in:st=0:d=0.22:alpha=1,"
                    f"fade=out:st={max(0,d-0.2):.2f}:d={min(0.2,d/2):.2f}:alpha=1,setpts=PTS+{a:.2f}/TB[o{j}]")
        rise = f"+14*(1-pow(1-min(1,max(0,t-{a:.2f})/0.3),3))*-1+14"
        filt.append(f"[{last}][o{j}]overlay=x='{cx:.1f}-w/2':y='{cy:.1f}-h/2{rise}':eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[v{j}]")
        last = f'v{j}'
    if SUBS is not None:
        ins += ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{SUB_H}', '-r', '25', '-i', 'pipe:0']; n = ins.count('-i')
        filt.append(f"[{last}][{n}:v]overlay=x=0:y={SUB_Y}:eof_action=pass[vsub]"); last = 'vsub'
        report.append(dict(t=None, text='FIXED SUBTITLES y=%d..%d, word by word' % (SUB_Y, SUB_Y+SUB_H), y=SUB_Y, x=0, scale=1, head_overlap_px=0))
    # outro: direction above the logo, CTA below
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout)
    ca, cb = OUTRO_T+0.8, dur-0.75
    items = [(centered_rich(OUTRO_DIR, 'Manrope-ExtraBold.ttf', 64), int(H*0.46)-75-130-50)]
    if OUTRO_PRICE:                                            # price series: price line under the logo, CTA below it
        items += [(centered(OUTRO_PRICE, 'Manrope-ExtraBold.ttf', 56), int(H*0.46)+75+40-50),
                  (centered('Напишіть нам — забронюємо святкову дату', 'Manrope-SemiBold.ttf', 44), int(H*0.46)+75+40-50+92)]
    else:
        items += [(centered('Напишіть нам — забронюємо святкову дату', 'Manrope-SemiBold.ttf', 44), int(H*0.46)+75+40-50)]
    for k, (img, ytop) in enumerate(items):
        p = f'{tmp}/out{k}.png'; img.save(p)
        ins += ['-loop', '1', '-t', f'{cb-ca:.2f}', '-i', p]; n = ins.count('-i')
        filt.append(f'[{n}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={cb-ca-0.3:.2f}:d=0.3:alpha=1,setpts=PTS+{ca:.2f}/TB[c{k}]')
        nxt = 'vout' if k == len(items)-1 else f'vc{k}'
        filt.append(f"[{last}][c{k}]overlay=x=0:y={ytop}:eof_action=pass:enable='between(t,{ca:.2f},{cb:.2f})'[{nxt}]"); last = nxt
    name = NAME.format(hook_id)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', SRC, *ins, '-filter_complex', ';'.join(filt), '-map', '[vout]',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-an', '-movflags', '+faststart', f'{OUT}/{name}.mp4']
    if SUBS is None:
        subprocess.run(cmd, check=True)
    else:
        import subs_fixed
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for fr in subs_fixed.frames(SUBS, dur, 25, W, SUB_H): pr.stdin.write(fr)
        pr.stdin.close(); assert pr.wait() == 0
    json.dump(report, open(f'{OUT}/{name}_placement.json', 'w'), ensure_ascii=False, indent=1)
    print(name, 'max head overlap px:', max(r['head_overlap_px'] for r in report), flush=True)

if __name__ == '__main__':
    for h in (sys.argv[1:] or HOOKS): build(h)
