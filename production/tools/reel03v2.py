"""«Без автобуса» (Reel 03) — revision 11.12 under the standing rules (knowledge/13):
persistent header (ES symbol + route + price pill) from frame 1, hook under it on the first shot, on-screen lines in ONE fixed
place at the bottom (no boxes / solid bars, gradient only), natural colour (v5 warm grade neutralised), no text on heads
(planned + verified every 0.1 s), logo + CTA at the end, music only (neutral piano, ~-11 LUFS). 9:16 and 4:5."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image, ImageDraw, ImageFilter
import titles as T
import ref_style as R
import ad_review2 as A2
import ad_review4 as V
import facesafe as FS

OUT = '/home/user/footage/reel03v2/'
EDIT = R.EDIT                      # same shots/order as approved Reel 03 (v5 + feet)
HEADER_KEY = {'UA-MD': 'A', 'MD-UA': 'B'}
CTA_TXT = {'UA-MD': ['Їдете в Молдову на свята?', 'Напишіть у Direct дату й місто —', '[машина приїде до дверей]'],
           'MD-UA': ['Летите в Кишинів?', 'Напишіть у Direct дату рейсу й місто —', '[зустрінемо й довеземо додому]']}
HOOK = {'UA-MD': ['Поки інші', 'трясуться {в автобусі} —', '[ви висипаєтесь]'],
        'MD-UA': ['Після перельоту —', 'ще й {в автобус}?', '[Ні, дякую]']}
FS_LINE = 60; LH = 74

def line_png(text, F, path):
    """one on-screen line block in the fixed subtitle place (bottom), max 2 lines, gradient under it, no box"""
    W, H = F['W'], F['H']; img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y0 = F['sub_y']+300-2*LH                                   # same top-anchored place as the subtitles
    g = np.zeros((420, W, 4), np.uint8); g[..., 3] = (np.concatenate([np.linspace(0, 1, 140), np.ones(280)])*140)[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(g), (0, min(H-420, y0-90)))
    f = T.font('Manrope-ExtraBold.ttf', FS_LINE); txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    lines = text.split('\n'); y = y0 + (LH if len(lines) == 1 else 0)
    for l in lines:
        w = T.tracked_width(R.plain(l), f); R.rich_line(ImageDraw.Draw(txt), ImageDraw.Draw(sh), (W-w)/2, y, l, f); y += LH
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(6))); Image.alpha_composite(img, txt).save(path)

RAW = V.RAW; PH = V.PH
# candidate sources per beat (content must match the line); searched for a window with zero head/overlay overlap
CAND = {
 'hook':  [(RAW+'C388.mp4', False), (RAW+'C413.mp4', False), (RAW+'C387.mp4', False)],                       # спить / відпочиває
 'UA-MD': [[(RAW+'C378.mp4', False), (RAW+'C376.mp4', False), (RAW+'C375.mp4', False)],                     # машина приїде до під'їзду — посадка
           [(PH+'IMG_2828.mov', True), (PH+'IMG_2827.mov', True), (V.DR4, False)],                           # ваш маршрут — дорога
           [(RAW+'C383.mp4', False), (RAW+'C386.mp4', False), (RAW+'C384.mp4', False)],                      # працюйте або читайте — ноутбук
           [(RAW+'C401.mp4', False), (RAW+'C400.mp4', False), (PH+'IMG_7990.mov', False)],                   # кордон — у теплі (плед)
           [(PH+'IMG_7996.mov', False), (RAW+'C399.mp4', False), (RAW+'C402.mp4', False)],                   # вода й зарядка — поруч (руки, сумка)
           [(RAW+'C400.mp4', False), (V.DR3, False)]],                                                       # і в аеропорт — свіжою
 'MD-UA': [[(V.AIR, False)],                                                                                 # зустрінемо в аеропорту
           [(V.AIR, False), (V.CAR, False)],                                                                 # рейс затримався? чекаємо
           [(RAW+'C383.mp4', False), (RAW+'C386.mp4', False), (RAW+'C384.mp4', False)],
           [(RAW+'C401.mp4', False), (RAW+'C400.mp4', False), (PH+'IMG_7990.mov', False)],
           [(PH+'IMG_7996.mov', False), (RAW+'C399.mp4', False), (RAW+'C402.mp4', False)],
           [(V.DR3, False), (V.DR4, False)]],                                                                # до дверей дому
}
def dur(src):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)

def plan(fk, key):
    F = V.FMT[fk]; Rr = V.rects(F); W, H = F['W'], F['H']
    line_r = (T.X0-10, F['sub_y']+300-2*LH-10, W-T.X0+10, F['sub_y']+310)
    beats = [CAND['hook']] + CAND[key]; out = []; used = {}
    for k, cands in enumerate(beats):
        d = EDIT[k][2]
        act = [V.grow(Rr['header'], 40)] + ([V.grow(Rr['hook'], 40)] if k == 0 else [V.grow(line_r, 40)])
        best = None
        for ci, (src, hdr) in enumerate(cands):
            tl = V.timeline(src, hdr); D = dur(src)
            for a in np.arange(0.2, max(0.21, D-d-0.2), 0.25):
                if any(abs(a-u) < d for u in used.get(src, [])): continue       # never repeat the same moment
                boxes = [b for t, bs in tl if a-0.05 <= t <= a+d+0.05 for b in bs]
                s, oy, ov = FS.best_transform(boxes, act, H, smax=1.15)
                key_ = (ov > 0, ov, ci, s)
                if best is None or key_ < best[0]: best = (key_, src, hdr, float(a), float(s), int(oy), float(ov))
                if ov == 0 and s <= 1.0 and ci == 0: break
            if best and best[0][0] is False and best[0][2] == ci: break
        _, src, hdr, a, s, oy, ov = best; used.setdefault(src, []).append(a)
        out.append(dict(src=src, hdr=hdr, a=round(a, 2), d=d, s=s, oy=oy, ov=ov))
    src, a, d = EDIT[-1]; out.append(dict(src=src, hdr=False, a=a, d=d, s=1.0, oy=(1920-H)//2, ov=0.0))
    return out, line_r

def build(key, fk):
    F = V.FMT[fk]; W, H = F['W'], F['H']; Rr = V.rects(F)
    tmp = f'{OUT}_{key}_{fk}/'; os.makedirs(tmp, exist_ok=True)
    P, line_r = plan(fk, key); json.dump(P, open(tmp+'plan.json', 'w'), indent=1)
    starts = np.cumsum([0]+[p['d'] for p in P]); tot = float(starts[-1]); cta0 = float(starts[-2])
    def bg(ins, f):
        for k, p in enumerate(P):
            ins += ['-ss', f"{p['a']}", '-t', f"{p['d']+0.2}", '-i', p['src']]
            sw, sh_ = int(1080*p['s'])//2*2, int(1920*p['s'])//2*2; ox = (sw-1080)//2
            blur = ',gblur=sigma=24,eq=brightness=-0.25' if k == len(P)-1 else ''
            f.append(f"[{k}:v]{V.native_vf(p['hdr'], p['src'])},{V.cc(p['src'], p['a'], p['d'], p['hdr'])},setsar=1,fps=25,trim=duration={p['d']:.3f},"
                     f"setpts=PTS-STARTPTS,scale={sw}:{sh_},crop={W}:{H}:{ox}:{min(p['oy'], sh_-H)},setsar=1{blur}[s{k}]")
        f.append(''.join(f'[s{k}]' for k in range(len(P))) + f'concat=n={len(P)}:v=1:a=0[bg]')
    ins, f = [], []; bg(ins, f)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[bg]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', tmp+'bg.mp4'], check=True)
    items = R.VERS[key]['items']
    ovl = [(0, cta0, Rr['header']), (0, float(starts[1]), Rr['hook'])] + [(float(starts[k+1])+0.05, float(starts[k+2])-0.02, line_r) for k in range(len(items))]
    bad = FS.verify(tmp+'bg.mp4', ovl, tot, W, H, step=0.1); json.dump(bad, open(tmp+'verify.json', 'w'))
    ins, f = [], []; bg(ins, f); last = 'bg'
    def add(path, a, b, fade=0.2):
        nonlocal last
        ins.extend(['-loop', '1', '-t', f'{b-a+0.05:.2f}', '-i', path]); n = ins.count('-i')-1
        f.append(f"[{n}:v]format=rgba,fade=in:st=0:d={fade}:alpha=1,fade=out:st={max(0, b-a-fade):.2f}:d={fade}:alpha=1,setpts=PTS+{a:.2f}/TB[o{n}]")
        f.append(f"[{last}][o{n}]overlay=0:0:eof_action=pass:enable='between(t,{a:.2f},{b:.2f})'[w{n}]"); last = f'w{n}'
    A2.header_png(HEADER_KEY[key], F, tmp+'header.png'); add(tmp+'header.png', 0, cta0+0.3, fade=0.01)
    A2.hook_png(HOOK[key], F, tmp+'hook.png'); add(tmp+'hook.png', 0, float(starts[1])-0.02, fade=0.15)
    for k, txt in enumerate(items):
        p = f'{tmp}line{k}.png'; line_png(txt, F, p); add(p, float(starts[k+1])+0.05, float(starts[k+2])-0.02)
    import ad_review as A1
    A1.cta_png(dict(cta=CTA_TXT[key]), F, tmp+'cta.png'); add(tmp+'cta.png', cta0, tot, fade=0.35)
    i_mu = ins.count('-i'); ins += ['-ss', f'{V.MUSIC_IN}', '-t', f'{tot}', '-i', V.MUSIC]
    f.append(f"[{last}]fade=out:st={tot-0.35:.2f}:d=0.35[vout];[{i_mu}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
             f"afade=t=in:d=0.4,afade=t=out:st={tot-1.5:.2f}:d=1.5,loudnorm=I=-11:TP=-1.5[aout]")
    name = f"ES_Dec2026_BezAvtobusa_{key}_{fk}_v2.mp4"
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]', '-t', f'{tot:.3f}',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                        '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT+name], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    print('done', name, [(os.path.basename(p['src'])[:8], p['a'], p['s'], p['oy'], p['ov']) for p in P], 'VERIFY overlaps:', len(bad), bad[:6], flush=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for key in ['UA-MD', 'MD-UA']:
        for fk in ['9x16', '4x5']: build(key, fk)
