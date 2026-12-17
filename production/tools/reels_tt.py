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
RAW = V.RAW; PH = V.PH; MU = '/home/user/footage/music/'; SC = '/home/user/footage/sclass/'
W, H = 1080, 1920
Y_CAND = [330, 470, 640, 820, 1000, 1100]           # text block top candidates (all inside the safe zone)

_IDX = {l.split()[0]: f"/home/user/footage/raw/{l.split()[1]}/{l.split()[2]}" for l in open('/home/user/DirectorES/production/footage-index-2026-11-29.txt') if l.strip()}
def X(n): return _IDX[f'{n:02d}']        # 29.11 family + Christmas shoot (stable clips only; shaky 01,27,28,32,44,45,55 never used)
CTA_TXT = 'Трансфери Україна — Кишинів\nПишіть у Direct'
# texts: (text, t0, t1|None, style)  style: 'hook' = big opener, 'body' = the line; every reel ends with CTA (owner 14.12)
REELS = {
 'R1_makeup': dict(music=(MU+'cand/mk282.mp3', 1.2),          # Mixkit «Sweet September»
   shots=[(RAW+'C394.mp4', 18.6, 2.4), (PH+'IMG_2828.mov', 2.0, 1.8), (RAW+'C397.mp4', 6.0, 2.0), (RAW+'C398.mp4', 13.6, 2.2), (V.DR4, 10.6, 2.8)],
   texts=[('Наскільки плавно\nїде наш мінівен?', 0.0, 2.3, 'hook'), ('Настільки, що можна\nнафарбуватися 💄', 2.3, None, 'body')]),
 'R2_ne_avtobusom': dict(music=(MU+'cand/mk135.mp3', 5.2),    # «Sleepy Cat»
   shots=[(RAW+'C390.mp4', 2.0, 3.0), (RAW+'C388.mp4', 1.5, 3.0), (PH+'IMG_7990.mov', 0.3, 3.6)],
   texts=[('Коли їдеш до Кишинева\nне автобусом 😌', 0.0, 3.0, 'hook'), ('Плед, подушка\nі жодних пересадок', 3.0, None, 'body')]),
 'R3_na_svyata': dict(music=(MU+'mixkit_504_Cold-Day.mp3', 0.0),
   shots=[(SC+'C0157.mp4', 12.4, 2.6), (SC+'C0162.mp4', 20.6, 2.2), (SC+'C0154.mp4', 12.2, 2.2), (SC+'C0153.mp4', 8.4, 3.2)],
   texts=[('Що я насправді\nхочу на свята:', 0.0, 4.6, 'hook'), ('Щоб мене забрали\nось так 🖤', 4.6, None, 'body')]),
 'R4_pryletila': dict(music=(MU+'cand/mk623.mp3', 1.0),        # «Deep Urban»
   shots=[(V.AIR, 0.4, 2.8), (V.CAR, 0.4, 2.2), (V.CAR, 5.0, 2.0), (PH+'IMG_7990.mov', 0.3, 3.4)],
   texts=[('Прилетіла в Кишинів…', 0.0, 2.8, 'hook'), ('а водій уже чекає 🖤', 2.8, None, 'body')]),
 'R5_ochikuvannia': dict(music=(MU+'mixkit_371_Cat-Walk.mp3', 26.24),   # «Cat Walk» (house) — owner idea 14.12 (TikTok ref ZSGARjjXL)
   shots=[(RAW+'C383.mp4', 0.7, 1.5), (RAW+'C385.mp4', 0.5, 1.2), (RAW+'C394.mp4', 0.5, 1.3),
          (RAW+'C388.mp4', 1.5, 2.4), (RAW+'C390.mp4', 2.0, 2.0), (PH+'IMG_7990.mov', 0.3, 3.0)],
   texts=[('Що я думаю, буду робити\nв дорозі до Кишинева:', 0.0, 3.3, 'hook'), ('Реальність:', 3.4, None, 'hook')]),
 # ---- Christmas batch (owner 16.12, refs: storytelling / car details / logo + headline) ----
 'X1_dodomu_na_svyata': dict(music=(MU+'mixkit_866_Christmas-Stars.mp3', 0.5),     # windows = owner-approved V1A/V2B spec (30.11)
   shots=[(X(9), 9.5, 1.8), (X(12), 2.0, 2.2), (X(37), 0.0, 1.92), (X(48), 10.0, 1.8), (X(49), 7.8, 2.2),
          (X(65), 7.4, 2.4), (X(29), 1.6, 2.1), (X(31), 0.0, 2.6), (X(77), 7.4, 3.0), (X(26), 11.5, 3.2)],
   texts=[('Найкращі поїздки — ті,\nщо везуть додому на свята 🎄', 0.0, 3.4, 'hook'), ('Діти вже біля вікна', 3.6, 5.1, 'body', [1000, 820, 1100]),
          ('Валізи — в багажник', 5.3, 6.6, 'body'), ('Найменшу — в крісло', 6.8, 8.5, 'body'), ('А в машині вже свято', 8.7, 10.7, 'body'),
          ('Вдома накривають на стіл', 10.9, 12.5, 'body'), ('Ще трохи —\nі ми вдома ❤️', 12.7, 14.9, 'body')]),
 'X2_svyatkova_mashyna': dict(music=(MU+'mixkit_862_Christmas-Gifts.mp3', 1.2), xf=0.12,
   shots=[(X(67), 0.5, 1.1), (X(68), 0.4, 1.0), (X(42), 0.0, 1.0), (X(43), 5.0, 1.0), (X(46), 1.0, 1.0), (X(4), 1.2, 1.0),
          (X(25), 2.0, 1.0), (X(29), 2.5, 1.1), (X(52), 1.0, 1.1), (X(31), 0.5, 2.8)],
   texts=[('Цього року навіть\nмашина святкова 🎁', 0.0, 3.0, 'hook')]),
 'X3_yidemo_dodomu': dict(music=(MU+'mixkit_503_Christmas-Jazz.mp3', 6.0), logo_top=True,
   shots=[(X(33), 1.0, 3.6), (X(37), 0.0, 1.92), (X(51), 1.0, 2.5), (X(56), 0.5, 2.0), (X(77), 7.4, 3.0), (X(31), 0.0, 2.6)],
   texts=[('Їдемо додому\nна свята 🎄', 0.0, 3.2, 'hook'), ('Заберемо\nвід дверей', 5.1, 7.1, 'hook'),
          ('У теплому салоні —\nтільки ваші', 7.3, 8.9, 'hook', [1000, 1100]), ('І довеземо\nдо рідних ❤️', 9.1, None, 'hook', [1100, 1000, 470, 640])]),
}
CTA_DUR = 2.2

EMO = None
def text_png(text, path, y, style='body'):
    global EMO
    big = style == 'hook'
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); f = T.font('Manrope-ExtraBold.ttf' if big else 'Manrope-Bold.ttf', 74 if big else 58); lh = 90 if big else 72
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
    for k, l in enumerate(text.split('\n')):
        emo = None
        for e in ['💄', '😌', '🖤', '🎄', '🎁', '❤️', '😮‍💨']:
            if l.endswith(' '+e): emo, l = e, l[:-(len(e)+1)]
        lw = T.tracked_width(l, f) + ((88 if big else 70) if emo else 0); x = (W-lw)/2; yy = y+k*lh
        T.draw_tracked(ds, (x, yy+3), l, f, (0, 0, 0, 200)); T.draw_tracked(dt, (x, yy), l, f, T.WHITE)
        if emo:
            es = 70 if big else 56; ei = B.emoji_img(emo, es); txt.alpha_composite(ei, (int(x+lw-es-4), int(yy+6)))
    s1 = sh.filter(ImageFilter.GaussianBlur(10 if big else 7)); s2 = sh.filter(ImageFilter.GaussianBlur(3)); img = Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(img, s1), s1), s2); Image.alpha_composite(img, txt).save(path)
    n = len(text.split('\n')); return (T.X0-20, y-20, W-T.X0+20, y+n*lh+20)

def lockup_png(path, y=1110):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = R.LOCK.resize((300, int(R.LOCK.height*300/R.LOCK.width)), Image.LANCZOS)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); a = np.array(lg)[..., 3]
    shadow = Image.fromarray(np.dstack([np.zeros_like(a)]*3+[(a*0.8).astype(np.uint8)])); sh.alpha_composite(shadow, ((W-lg.width)//2, y+3))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6))); img.alpha_composite(lg, ((W-lg.width)//2, y))
    img.save(path); return ((W-lg.width)//2-20, y-20, (W+lg.width)//2+20, y+20+lg.height)

def cta_png(path, y, txt_=None):
    """end CTA: ES lockup + two short lines, soft shadow only (no gradient, no button, no price)"""
    lockup_png(path, y); img = Image.open(path); lgh = int(R.LOCK.height*300/R.LOCK.width)
    f = T.font('Manrope-Bold.ttf', 52); lh = 66; ty = y+lgh+40
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    for k, l in enumerate((txt_ or CTA_TXT).split('\n')):
        w = T.tracked_width(l, f); T.draw_tracked(ImageDraw.Draw(sh), ((W-w)/2, ty+k*lh+3), l, f, (0, 0, 0, 210)); T.draw_tracked(ImageDraw.Draw(txt), ((W-w)/2, ty+k*lh), l, f, T.WHITE)
    s1 = sh.filter(ImageFilter.GaussianBlur(8)); img = Image.alpha_composite(Image.alpha_composite(img, s1), s1); Image.alpha_composite(img, txt).save(path)
    return (T.X0-20, y-20, W-T.X0+20, ty+2*lh+20)

def head_map(bg, tot, step=0.1):
    """[(t, head_box)] for the whole background, one decode pass (fast)"""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', bg, '-vf', f'fps={1/step}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    out, k = [], 0
    while True:
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3: break
        t = k*step; k += 1
        out += [(t, hb) for hb in FS.heads(np.frombuffer(b, np.uint8).reshape(H, W, 3))]
    p.wait(); return out

def build(name, cfg=None):
    cfg = cfg or REELS[name]; CD = cfg.get('cta_dur', CTA_DUR); tmp = f'{OUT}_{name}/'; os.makedirs(tmp, exist_ok=True)
    shots = cfg['shots']; tot = sum(d for *_, d in shots)
    def hdr(src): return src.lower().endswith('.mov') and 'IMG_28' in src
    ins, f = [], []
    for k, (src, a, d) in enumerate(shots):
        ins += ['-ss', f'{a}', '-t', f'{d+0.2}', '-i', src]
        f.append(f"[{k}:v]{V.native_vf(hdr(src), src)},{V.cc(src, a, d, hdr(src))},setsar=1,fps=25,trim=duration={d:.3f},setpts=PTS-STARTPTS[s{k}]")
    # soft 0.25 s cross-dissolves only between shots
    lab = 's0'; acc = shots[0][2]
    for k in range(1, len(shots)):
        xf = cfg.get('xf', 0.25)
        f.append(f"[{lab}][s{k}]xfade=transition=fade:duration={xf}:offset={acc-xf:.3f}[x{k}]"); lab = f'x{k}'; acc += shots[k][2]-xf
    tot = acc
    f.append(f'[{lab}]null[bg]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[bg]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', tmp+'bg.mp4'], check=True)
    # place every text where no head is (verified every 0.1 s on the real background)
    ovs, report = [], []
    for i, tt in enumerate(cfg['texts']):
        txt, t0, t1, st = tt[:4]; ycand = tt[4] if len(tt) > 4 else None
        t1 = tot-CD if t1 is None else t1
        best = None
        for y in (ycand or ([c for c in Y_CAND if c >= 470] if cfg.get('logo_top') else Y_CAND)):
            r = text_png(txt, f'{tmp}t{i}.png', y, st)
            bad = FS.verify(tmp+'bg.mp4', [(t0, t1, r)], tot, W, H, step=0.1)
            if not bad: best = (y, r, 0); break
            if best is None or len(bad) < best[2]: best = (y, r, len(bad))
        y, r, nb = best; text_png(txt, f'{tmp}t{i}.png', y, st); ovs.append((f'{tmp}t{i}.png', t0, t1)); report.append((txt.split('\n')[0], y, nb))
    lock_bad = None
    for y in cfg.get('cta_y', [900, 1000, 760, 330, 520]):     # CTA + logo never on a head either
        lr = cta_png(tmp+'lock.png', y, cfg.get('cta_txt')); bad = FS.verify(tmp+'bg.mp4', [(tot-CD, tot, lr)], tot, W, H, step=0.1)
        if lock_bad is None or len(bad) < len(lock_bad[1]): lock_bad = (y, bad)
        if not bad: break
    cta_png(tmp+'lock.png', lock_bad[0], cfg.get('cta_txt')); lock_bad = lock_bad[1]; ovs.append((tmp+'lock.png', tot-CD, tot))
    if cfg.get('logo_top'):                                        # small ES lockup on top for the whole reel (ref 3), never on a head
        lt = lockup_png(tmp+'logotop.png', 300); bad = FS.verify(tmp+'bg.mp4', [(0, tot-CD, lt)], tot, W, H, step=0.1)
        report.append(('logo_top', 300, len(bad))); ovs.append((tmp+'logotop.png', 0, tot-CD))
    ins2 = ['-i', tmp+'bg.mp4']; g = []; last = '0:v'
    for j, (p, a, b) in enumerate(ovs):
        ins2 += ['-loop', '1', '-t', f'{b-a+0.05:.2f}', '-i', p]; n = j+1
        g.append(f"[{n}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={max(0, b-a-0.2):.2f}:d=0.2:alpha=1,setpts=PTS+{a:.2f}/TB[o{n}]")
        g.append(f"[{last}][o{n}]overlay=0:0:eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[w{n}]"); last = f'w{n}'
    if cfg.get('subs'):                                            # word-by-word subtitles, ONE fixed place for the whole reel (voice reels)
        import subs_fixed as S
        hm = head_map(tmp+'bg.mp4', tot)
        best = None
        for sy in cfg.get('subs_y', [930]):
            rect = (T.X0-10, sy+150, W-T.X0+10, sy+310)
            nb = sum(1 for t, hb in hm for c in cfg['subs'] if c['a'] <= t < c['b'] and FS.inter(hb, rect) > 0)
            if best is None or nb < best[1]: best = (sy, nb)
            if nb == 0: break
        sy, nb = best; report.append(('subs', sy, nb))
        sp = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x330', '-r', '25', '-i', 'pipe:0',
                               '-c:v', 'qtrle', tmp+'subs.mov'], stdin=subprocess.PIPE)
        for fr in S.frames(cfg['subs'], tot, 25, W, 330): sp.stdin.write(fr)
        sp.stdin.close(); assert sp.wait() == 0
        n = len(ovs)+1; ins2 += ['-i', tmp+'subs.mov']
        g.append(f"[{last}][{n}:v]overlay=0:{sy}:eof_action=pass[wsub]"); last = 'wsub'
    if cfg.get('vo') and not cfg.get('music'):                    # voice only (owner 17.12: music is added when posting)
        nv = ins2.count('-i'); ins2 += ['-i', cfg['vo']]; dl = int(cfg.get('vo_at', 0)*1000)
        g.append(f"[{last}]fade=out:st={tot-0.3:.2f}:d=0.3[vout];[{nv}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                 f"adelay={dl}|{dl},apad=whole_dur={tot:.2f},alimiter=limit=0.89[aout]")
    elif cfg.get('vo'):
        mus, off = cfg['music']; n = ins2.count('-i'); ins2 += ['-ss', f'{off}', '-t', f'{tot}', '-i', mus]
        nv = ins2.count('-i'); ins2 += ['-i', cfg['vo']]; dl = int(cfg.get('vo_at', 0)*1000)
        g.append(f"[{last}]fade=out:st={tot-0.3:.2f}:d=0.3[vout];[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.3,"
                 f"afade=t=out:st={tot-1.2:.2f}:d=1.2,loudnorm=I={cfg.get('music_lufs', -30)}:TP=-6[mus];"
                 f"[{nv}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={dl}|{dl},apad=whole_dur={tot:.2f}[vo];"
                 f"[vo][mus]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89[aout]")
    else:
        mus, off = cfg['music']; n = ins2.count('-i'); ins2 += ['-ss', f'{off}', '-t', f'{tot}', '-i', mus]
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
