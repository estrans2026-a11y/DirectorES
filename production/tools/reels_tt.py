"""Short organic Reels / TikTok (owner 14.12): short text + video on the background + music, no price, not selling.
Style after the owner's TikTok references (one short line, upper third, plain white type with soft shadow), our font Manrope.
Rules kept: natural colour (neutral.py), text never on heads (placement chosen from verified candidates), safe zone 9:16
(y 292..1245), small ES lockup at the end (no CTA button), music only (~-11 LUFS), B-roll camera sound muted.
Usage: reels_tt.py [name ...]"""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image, ImageDraw, ImageFilter
import titles as T
import titles_v2b as B
import ref_style as R
import ad_review4 as V
import facesafe as FS

OUT = '/home/user/footage/reels_tt/'
RAW = V.RAW; PH = V.PH; MU = '/home/user/footage/music/'
W, H = 1080, 1920
Y_CAND = [330, 470, 640, 820, 1000, 1100]           # text block top candidates (all inside the safe zone)

REELS = {
 'R1_makeup': dict(music=(MU+'cand/mk282.mp3', 1.2),          # Mixkit «Sweet September» (hip hop, chill)
   shots=[(RAW+'C394.mp4', 18.6, 2.6), (RAW+'C395.mp4', 9.0, 2.2), (RAW+'C397.mp4', 6.0, 2.2), (RAW+'C398.mp4', 13.6, 2.8)],
   texts=[('Трансфер їде так плавно,\nщо можна нафарбуватися 💄', 0.0, None)]),
 'R2_ne_avtobusom': dict(music=(MU+'cand/mk135.mp3', 5.2),    # «Sleepy Cat» (chillout)
   shots=[(RAW+'C391.mp4', 0.6, 3.0), (RAW+'C388.mp4', 1.5, 3.0), (PH+'IMG_7990.mov', 0.3, 3.4)],
   texts=[('Коли їдеш до Кишинева\nне автобусом 😌', 0.0, None)]),
 'R3_na_svyata': dict(music=(MU+'mixkit_504_Cold-Day.mp3', 0.0),
   shots=[(V.DR4, 9.0, 3.6), (V.DR4, 12.6, 2.4), (V.DR3, 9.0, 3.2)],
   texts=[('Що я насправді хочу на свята:', 0.0, None)]),
 'R4_pryletila': dict(music=(MU+'cand/mk623.mp3', 1.0),        # «Deep Urban» (house)
   shots=[(V.AIR, 0.4, 2.8), (V.CAR, 0.4, 2.2), (V.CAR, 5.0, 2.0), (PH+'IMG_7990.mov', 0.3, 3.0)],
   texts=[('Прилетіла в Кишинів…', 0.0, 2.8), ('а водій уже чекає 🖤', 2.8, None)]),
}

EMO = None
def text_png(text, path, y):
    global EMO
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); f = T.font('Manrope-Bold.ttf', 58); lh = 72
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
    for k, l in enumerate(text.split('\n')):
        emo = None
        for e in ['💄', '😌', '🖤']:
            if l.endswith(' '+e): emo, l = e, l[:-2]
        lw = T.tracked_width(l, f) + (70 if emo else 0); x = (W-lw)/2; yy = y+k*lh
        T.draw_tracked(ds, (x, yy+3), l, f, (0, 0, 0, 200)); T.draw_tracked(dt, (x, yy), l, f, T.WHITE)
        if emo:
            ei = B.emoji_img(emo, 56); txt.alpha_composite(ei, (int(x+lw-60), int(yy+6)))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(5))); Image.alpha_composite(img, txt).save(path)
    n = len(text.split('\n')); return (T.X0-20, y-20, W-T.X0+20, y+n*lh+20)

def lockup_png(path, y=1110):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = R.LOCK.resize((300, int(R.LOCK.height*300/R.LOCK.width)), Image.LANCZOS)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); a = np.array(lg)[..., 3]
    shadow = Image.fromarray(np.dstack([np.zeros_like(a)]*3+[(a*0.8).astype(np.uint8)])); sh.alpha_composite(shadow, ((W-lg.width)//2, y+3))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6))); img.alpha_composite(lg, ((W-lg.width)//2, y))
    img.save(path); return ((W-lg.width)//2-20, y-20, (W+lg.width)//2+20, y+20+lg.height)

def build(name):
    cfg = REELS[name]; tmp = f'{OUT}_{name}/'; os.makedirs(tmp, exist_ok=True)
    shots = cfg['shots']; tot = sum(d for *_, d in shots)
    def hdr(src): return src.lower().endswith('.mov') and 'IMG_28' in src
    ins, f = [], []
    for k, (src, a, d) in enumerate(shots):
        ins += ['-ss', f'{a}', '-t', f'{d+0.2}', '-i', src]
        f.append(f"[{k}:v]{V.native_vf(hdr(src), src)},{V.cc(src, a, d, hdr(src))},setsar=1,fps=25,trim=duration={d:.3f},setpts=PTS-STARTPTS[s{k}]")
    # soft 0.25 s cross-dissolves only between shots
    lab = 's0'; acc = shots[0][2]
    for k in range(1, len(shots)):
        f.append(f"[{lab}][s{k}]xfade=transition=fade:duration=0.25:offset={acc-0.25:.3f}[x{k}]"); lab = f'x{k}'; acc += shots[k][2]-0.25
    tot = acc
    f.append(f'[{lab}]null[bg]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[bg]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', tmp+'bg.mp4'], check=True)
    # place every text where no head is (verified every 0.1 s on the real background)
    ovs, report = [], []
    for i, (txt, t0, t1) in enumerate(cfg['texts']):
        t1 = tot-1.6 if t1 is None else t1
        best = None
        for y in Y_CAND:
            r = text_png(txt, f'{tmp}t{i}.png', y)
            bad = FS.verify(tmp+'bg.mp4', [(t0, t1, r)], tot, W, H, step=0.1)
            if not bad: best = (y, r, 0); break
            if best is None or len(bad) < best[2]: best = (y, r, len(bad))
        y, r, nb = best; text_png(txt, f'{tmp}t{i}.png', y); ovs.append((f'{tmp}t{i}.png', t0, t1)); report.append((txt.split('\n')[0], y, nb))
    lock_bad = None
    for y in [1170, 1110, 980, 330, 470]:                       # logo never on a head either
        lr = lockup_png(tmp+'lock.png', y); bad = FS.verify(tmp+'bg.mp4', [(tot-1.6, tot, lr)], tot, W, H, step=0.1)
        if lock_bad is None or len(bad) < len(lock_bad[1]): lock_bad = (y, bad)
        if not bad: break
    lockup_png(tmp+'lock.png', lock_bad[0]); lock_bad = lock_bad[1]; ovs.append((tmp+'lock.png', tot-1.6, tot))
    ins2 = ['-i', tmp+'bg.mp4']; g = []; last = '0:v'
    for j, (p, a, b) in enumerate(ovs):
        ins2 += ['-loop', '1', '-t', f'{b-a+0.05:.2f}', '-i', p]; n = j+1
        g.append(f"[{n}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={max(0, b-a-0.2):.2f}:d=0.2:alpha=1,setpts=PTS+{a:.2f}/TB[o{n}]")
        g.append(f"[{last}][o{n}]overlay=0:0:eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[w{n}]"); last = f'w{n}'
    mus, off = cfg['music']; n = len(ovs)+1; ins2 += ['-ss', f'{off}', '-t', f'{tot}', '-i', mus]
    g.append(f"[{last}]fade=out:st={tot-0.3:.2f}:d=0.3[vout];[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.3,"
             f"afade=t=out:st={tot-1.2:.2f}:d=1.2,loudnorm=I=-11:TP=-1.5[aout]")
    out = f'{OUT}ES_Reel_{name}_9x16.mp4'
    r_ = subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins2, '-filter_complex', ';'.join(g), '-map', '[vout]', '-map', '[aout]', '-t', f'{tot:.3f}',
                         '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                         '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], capture_output=True, text=True)
    if r_.returncode: print(r_.stderr[-1500:]); raise SystemExit(1)
    print('done', os.path.basename(out), round(tot, 2), 's texts:', report, 'lockup overlaps:', len(lock_bad), flush=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for nm in (sys.argv[1:] or list(REELS)): build(nm)
