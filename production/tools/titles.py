"""Burn on-screen titles onto graded masters.
- Manrope, tracking -4%, warm white, soft local shadow plate.
- Every block is placed where it does not touch any head/face (hair+face-skin mask from MediaPipe
  selfie_multiclass), checked on frames every 0.2 s of its time window, dilated by a margin.
- Reels safe zone: block kept between y=230 and y=1250.
Usage: titles.py <video_key> <variant: noprice|price>
"""
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

W, H = 1080, 1920
F = '/home/user/DirectorES/assets/brand/fonts/'
SRC = '/home/user/footage/final6/{}_MASTER_ProRes422HQ.mov'
OUT = '/home/user/footage/final7'
WHITE = (246, 244, 242)
TRACK = -0.04
X0, Y_MIN, Y_MAX = 84, 230, 1250
PREFER_BOTTOM = False
MARGIN = 36

K1 = 'Україна — Молдова (аеропорт)'
K2 = 'Молдова (аеропорт) — Україна'
FIRST = {  # (kicker, title noprice, title price, sub)
 'V1': (K1, ['Трансфер', 'для всієї сім’ї'], ['Від $500', 'за машину'], 'Від дверей до аеропорту Кишинева'),
 'V2': (K2, ['Трансфер', 'додому на свята'], ['Від $500', 'за машину'], 'З будь-якого міста Молдови — до дверей'),
}
# (start, end, title lines, sub)  — times in the final cut
TEXTS = {
 'V1A_story_v3': ('V1', 3.4, 20.42, 'Напишіть нам', [
   (3.6, 7.4, ['Валізи зібрані,', 'виліт завтра'], None),
   (7.6, 11.0, ['А як доїхати', 'з дітьми й валізами?'], None),
   (11.25, 12.5, ['Автобус не потрібен'], None),
   (12.7, 16.0, ['Усі валізи влізуть'], 'Допоможемо з багажем'),
   (16.2, 20.2, ['Тільки ваша сім’я', 'в машині'], 'Дитяче крісло — безкоштовно'),
 ]),
 'V1B_short_v3': ('V1', 3.2, 21.82, 'Забронюйте святкову дату', [
   (3.4, 6.8, ['Новий рік', 'за кордоном?'], None),
   (8.8, 11.7, ['Ви пишете нам —', 'машина вже біля дому'], None),
   (11.95, 13.8, ['Mercedes V-клас'], 'До 6 пасажирів'),
   (14.0, 17.3, ['Допоможемо', 'з багажем'], 'Дитяче крісло — безкоштовно'),
   (17.5, 21.6, ['Без автобусів', 'і пересадок'], None),
 ]),
 'V1C_hook_v3': ('V1', 3.4, 22.52, 'Напишіть нам', [
   (3.6, 9.2, ['Валізи зібрані,', 'виліт завтра'], None),
   (9.4, 12.8, ['А як доїхати', 'з дітьми й валізами?'], None),
   (13.05, 16.1, ['Приватний трансфер', 'вже чекає'], None),
   (16.35, 19.7, ['Усі валізи влізуть'], 'Дитяче крісло — безкоштовно'),
   (19.95, 22.3, ['Без автобусів', 'і пересадок'], None),
 ]),
 'V2_tato_v3': ('V2', 3.6, 15.4, 'Напишіть нам дату', [
   (3.85, 7.8, ['Тільки ваша сім’я', 'в машині'], 'Ціна — за машину · без передоплати'),
   (8.05, 9.7, ['Тато накриває', 'на стіл…'], None),
   (9.85, 11.8, ['…а ми вже', 'під’їжджаємо'], None),
   (12.05, 15.2, ['Встигніть обійняти', 'своїх до Різдва'], None),
 ]),
 'V2B_tato_family_v3': ('V2', 3.6, 18.8, 'Напишіть нам — забронюємо дату', [
   (3.85, 7.8, ['Тільки ваша сім’я', 'в машині'], 'Ціна — за машину · без передоплати'),
   (8.05, 9.7, ['Тато накриває', 'на стіл…'], None),
   (9.85, 11.8, ['…а ми вже', 'під’їжджаємо'], None),
   (12.05, 16.4, ['Привеземо прямо', 'до дверей рідних'], None),
   (16.65, 18.6, ['Найкращий подарунок —', 'бути поруч'], None),
 ]),
}

def font(name, size): return ImageFont.truetype(F+name, size)

def shot_starts(key):
    v = json.load(open('/home/user/footage/tools/spec5.json'))[key]; t = 0; st = []
    for x in v:
        st.append(t); t += x['b']-x['a']-x.get('td', 0)
    return st+[t]

def split_by_shots(a, b, starts):
    cuts = [c for c in starts if a+0.3 < c < b-0.3]
    edges = [a]+cuts+[b]
    return [(edges[i], edges[i+1]) for i in range(len(edges)-1)]

def tracked_width(s, f):
    return f.getlength(s) + TRACK*f.size*(max(len(s)-1, 0))

def draw_tracked(d, xy, s, f, fill):
    x, y = xy
    for i, ch in enumerate(s):
        d.text((x, y), ch, font=f, fill=fill)
        adv = f.getlength(s[:i+1]) - f.getlength(s[:i])   # keeps kerning pairs
        x += adv + TRACK*f.size

def layout(kicker, title, sub, scale=1.0):
    """returns list of (kind, text, font, dy) and block height/width"""
    maxw = W-2*X0
    ts = int(86*scale)
    while ts > 50 and max(tracked_width(l, font('Manrope-ExtraBold.ttf', ts)) for l in title) > maxw: ts -= 2
    items = []; y = 0; w = 0
    if kicker:
        fk = font('Manrope-SemiBold.ttf', int(38*max(scale,0.85))); kw = tracked_width(kicker, fk)+44
        items.append(('pill', kicker, fk, y)); y += int(104*max(scale,0.85)); w = max(w, kw)
    ft = font('Manrope-ExtraBold.ttf', ts)
    for l in title:
        items.append(('title', l, ft, y)); y += int(ts*1.16); w = max(w, tracked_width(l, ft))
    if sub:
        fs = font('Manrope-SemiBold.ttf', int(44*max(scale,0.8)))
        items.append(('sub', sub, fs, y+14)); y += 14+int(60*max(scale,0.8)); w = max(w, tracked_width(sub, fs))
    return items, y, int(w)

def render_block(items, bh, bw, align='left', x0=X0):
    img = Image.new('RGBA', (W, bh+120), (0, 0, 0, 0))
    # soft shadow plate behind the block
    plate = Image.new('L', img.size, 0)
    ImageDraw.Draw(plate).rounded_rectangle([x0-40, 20, x0+bw+40, bh+80] if align!='center' else [(W-bw)//2-40, 20, (W+bw)//2+40, bh+80], radius=60, fill=95)
    plate = plate.filter(ImageFilter.GaussianBlur(45))
    sh = Image.new('RGBA', img.size, (8, 8, 10, 0)); sh.putalpha(plate)
    img = Image.alpha_composite(img, sh)
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); shadow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(shadow)
    for kind, s, f, dy in items:
        y = 50+dy
        x = x0 if align != 'center' else int((W-tracked_width(s, f))/2)
        if align == 'right': x = x0+bw-int(tracked_width(s, f)) if kind!='pill' else x0+bw-int(tracked_width(s, f)+44)
        if kind == 'pill':
            pw = tracked_width(s, f)+44
            dt.rounded_rectangle([x, y, x+pw, y+66], radius=33, fill=WHITE+(240,))
            draw_tracked(dt, (x+22, y+10), s, f, (20, 20, 23))
        else:
            draw_tracked(ds, (x, y+3), s, f, (0, 0, 0, 170))
            draw_tracked(dt, (x, y), s, f, WHITE)
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(7)))
    return Image.alpha_composite(img, txt)

_seg = None
def head_mask(path, t0, t1):
    global _seg
    if _seg is None:
        opt = vision.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path='/home/user/footage/models/selfie_multiclass.tflite'), output_category_mask=True)
        _seg = vision.ImageSegmenter.create_from_options(opt)
    acc = np.zeros((H, W), bool)
    for t in np.arange(t0, t1+0.001, 0.2):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', path, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) < W*H*3: continue
        im = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        cm = np.squeeze(_seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im))).category_mask.numpy_view())
        acc |= np.isin(cm, [1, 3])
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*MARGIN+1, 2*MARGIN+1))
    return cv2.dilate(acc.astype(np.uint8), k) > 0

def place(mask, bh, bw):
    best = None
    for x0 in (X0, W-X0-bw):
        ys = range(Y_MIN, Y_MAX-bh+1, 10)
        for y in (reversed(ys) if PREFER_BOTTOM else ys):
            ov = int(mask[y:y+bh, max(x0-20,0):min(x0+bw+20,W)].sum())
            if best is None or ov < best[0]: best = (ov, y, x0)
            if ov == 0: return y, x0, 0
    if best is None: return Y_MIN, X0, 10**9      # block taller than the zone
    return best[1], best[2], best[0]

LADDER = [(1250, 1.0), (1250, 0.9), (1420, 1.0), (1420, 0.9), (1250, 0.8), (1420, 0.8), (1480, 0.8), (1480, 0.7)]
def best_layout(k, t, s, mask, ladder=None):
    global Y_MAX
    best = None
    for ymax, sc in (ladder or LADDER):
        Y_MAX = ymax
        items, bh, bw = layout(k, t, s, sc)
        y, x0, ov = place(mask, bh+20, bw)
        if best is None or ov < best[0]: best = (ov, items, bh, bw, y, x0, sc)
        if ov == 0: break
    return best

def main(key, variant):
    os.makedirs(OUT, exist_ok=True)
    src = SRC.format(key)
    grp, first_end, outro_t, cta, segs = TEXTS[key]
    kick, t_np, t_pr, sub0 = FIRST[grp]
    blocks = [(0.15, first_end, kick, t_pr if variant == 'price' else t_np, sub0)] + [(a, b, None, t, s) for a, b, t, s in segs]
    tmp = f'{OUT}/_{key}_{variant}'; os.makedirs(tmp, exist_ok=True)
    report = []; ov_inputs = []; filt = []; last = '0:v'
    starts = shot_starts(key); j = 0
    for (A, B, k, t, s_) in blocks:
        subs = split_by_shots(A, B, starts)
        masks = [head_mask(src, a, b) for a, b in subs]
        whole = best_layout(k, t, s_, np.logical_or.reduce(masks))
        if whole[0] == 0:
            plan = [((A, B), whole)]       # one position for the whole text
        else:
            per = [best_layout(k, t, s_, m) for m in masks]
            sc = min(p[6] for p in per)    # one size for all parts of this text
            lad = [(ym, sc) for ym in (1250, 1420, 1480)]
            plan = list(zip(subs, [best_layout(k, t, s_, m, lad) for m in masks]))
        for (a, b), (ov, items, bh, bw, y, x0, sc) in plan:
            align = 'left' if x0 == X0 else 'right'
            img = render_block(items, bh, bw, align, x0)
            p = f'{tmp}/b{j}.png'; img.save(p)
            ytop = y-50
            report.append(dict(t=[round(a,2), round(b,2)], text=' / '.join(t), y=y, x=x0, scale=sc, head_overlap_px=ov))
            ov_inputs += ['-loop', '1', '-t', f'{b-a:.2f}', '-i', p]
            n = len(ov_inputs)//6
            d = b-a
            fi = 0.28 if a == A else 0.12; fo = 0.22 if b == B else 0.12
            filt.append(f'[{n}:v]format=rgba,fade=in:st=0:d={fi}:alpha=1,fade=out:st={d-fo:.2f}:d={fo}:alpha=1,setpts=PTS+{a:.2f}/TB[o{j}]')
            slide = f"+if(lt(t-{a:.2f},0.35),22*(1-(t-{a:.2f})/0.35),0)" if a == A else ''
            filt.append(f"[{last}][o{j}]overlay=x=0:y='{ytop}{slide}':eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[v{j}]")
            last = f'v{j}'; j += 1
    # CTA under the outro logo (centred)
    fc = font('Manrope-SemiBold.ttf', 50)
    cimg = render_block([('sub', cta, fc, 0)], 70, int(tracked_width(cta, fc)), align='center')
    cp = f'{tmp}/cta.png'; cimg.save(cp)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    ca, cb = outro_t+0.9, dur-0.75
    ov_inputs += ['-loop', '1', '-t', f'{cb-ca:.2f}', '-i', cp]; n = len(ov_inputs)//6
    filt.append(f'[{n}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={cb-ca-0.3:.2f}:d=0.3:alpha=1,setpts=PTS+{ca:.2f}/TB[oc]')
    filt.append(f"[{last}][oc]overlay=x=0:y={int(H*0.46)+95-50}:eof_action=pass:enable='between(t,{ca:.2f},{cb:.2f})'[vout]")
    name = f"ES_Dec2026_{key.replace('_v3','')}_{variant}"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *ov_inputs, '-filter_complex', ';'.join(filt), '-map', '[vout]',
                    '-c:v', 'prores_ks', '-profile:v', '3', '-vendor', 'apl0', '-pix_fmt', 'yuv422p10le',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-an', f'{OUT}/{name}_MASTER.mov'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/{name}_MASTER.mov', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                    '-profile:v', 'high', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-an', '-movflags', '+faststart', f'{OUT}/{name}_9x16.mp4'], check=True)
    json.dump(report, open(f'{OUT}/{name}_placement.json', 'w'), ensure_ascii=False, indent=1)
    print(name, 'max head overlap px:', max(r['head_overlap_px'] for r in report), flush=True)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
