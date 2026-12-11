"""Meta ad «Відгук Валерії» v2 — by the owner's standing rules:
- persistent header for the whole video: ES symbol + route headline + price pill #D6D0C4 (as in the VO-500 series), top gradient only;
- B-roll = the approved Cut 05.12 v5 shots in their native framing (no extra zoom/crop), extensions from the same source clips;
- hook (big text, crossed-out «автобус») under the header for the first seconds;
- subtitles word by word in ONE fixed place at the bottom; Valeriia in a small circle; nothing on faces;
- Reels/Stories safe zone for 9:16: text and elements within y 292..1245; 4:5: margins >= 60 px.
Usage: ad_review2.py A"""
import sys, json, subprocess, os, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image, ImageDraw, ImageFilter
import titles as T
import titles_v2b as B
import ref_style as R
import subs_fixed as S
import ad_review as A1

V5 = '/home/user/footage/reel02/cut_v5.mp4'; RAW = '/home/user/footage/reel01/raw/'; PH = '/home/user/footage/reel02/phone/'
REV = A1.REV; OUT = '/home/user/footage/ad_review2/'; MUSIC = A1.MUSIC; HLG = A1.HLG; CTA = 3.2
FMT = {
 '9x16': dict(W=1080, H=1920, head_y=292, hook_y=560, hook_sz=72, sub_y=930, circ=(84, 1027, 210), crop=0),
 '4x5':  dict(W=1080, H=1350, head_y=60, hook_y=320, hook_sz=64, sub_y=948, circ=(64, 1066, 210), crop=285),
}
# body word boundaries in the review take -> B-roll built from v5 shots (src, in, dur-weight, hdr)
SEGS = [
 (6.85, 9.30, [(V5, 0.35, 1, False)]),                                   # Цього разу я поїхала з ES TRANS — посадка
 (9.30, 11.20, [(RAW+'C380.mp4', 0.3, 1, False)]),                        # Водій забрав мене просто від дому — в салоні, двері
 (11.20, 13.85, [(V5, 5.90, 1.55, False, (RAW+'C382.mp4', 0.5)), (V5, 8.92, 1.10, False)]),   # 4:5: split has 2 faces -> single C382      # У салоні тільки я… попрацювала — книга/ноутбук, вода
 (13.85, 15.85, [(V5, 10.45, 1, False)]),                                 # зробила маску й нафарбувалась — помада/туш
 (15.85, 17.50, [(V5, 7.55, 1.07, False), (V5, 3.45, 0.58, False)]),      # Кордон ми пройшли дуже швидко — вікно, дорога
 (17.50, 19.45, [(V5, 4.05, 1.25, False), (PH+'IMG_2828.mov', 2.0, 0.7, True)]),  # Водій-професіонал усе знає — дорога
 (19.45, 22.30, [(V5, 12.45, 1.10, False), (RAW+'C397.mp4', 15.0, 1.75, False)]),  # І в Кишинів я приїхала свіжою — ноги, усмішка
]
HOOK_BG = (RAW+'C388.mp4', 1.0, False)                                    # sleeping with the pillow (v5 hook shot, native)
HEADER = {'A': 'Трансфери з України до аеропорту Кишинева 🇲🇩', 'B': 'Трансфери з аеропорту Кишинева до України 🇺🇦'}

def header_png(v, F, path):
    B.HEADER_Y = F['head_y']; B.HEADER_PRICE = 'від $500 · залежно від міста'; B.HEADER_LOGO = R.SYM
    img, _ = B.render_header(HEADER[v]); can = Image.new('RGBA', (F['W'], F['H']), (0, 0, 0, 0)); can.alpha_composite(img.crop((0, 0, F['W'], min(640, F['H'])))); can.save(path)

def hook_png(lines, F, path):
    W, H = F['W'], F['H']; img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sz = F['hook_sz']
    while max(T.tracked_width(R.plain(l).upper(), T.font('Manrope-ExtraBold.ttf', sz)) for l in lines) > W-2*T.X0: sz -= 4
    f = T.font('Manrope-ExtraBold.ttf', sz); y = F['hook_y']
    g = np.zeros((int(sz*1.12*len(lines))+160, W, 4), np.uint8)
    prof = np.concatenate([np.linspace(0, 1, 60), np.ones(g.shape[0]-120), np.linspace(1, 0, 60)])*150
    g[..., 3] = prof[:, None].astype(np.uint8); img.alpha_composite(Image.fromarray(g), (0, y-80))
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    for l in lines:
        w = T.tracked_width(R.plain(l).upper(), f); R.rich_line(ImageDraw.Draw(txt), ImageDraw.Draw(sh), (W-w)/2, y, l.upper(), f); y += int(sz*1.12)
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8))); Image.alpha_composite(img, txt).save(path)

def build(vk, hk, fk):
    v = A1.VERS[vk]; F = FMT[fk]; W, H = F['W'], F['H']; os.makedirs(OUT, exist_ok=True)
    h0, h1, hook_lines = v['hooks'][hk]; hl = h1-h0; b0, b1 = v['body']; gap = 0.15
    shift = hl+gap-b0; total = hl+gap+(b1-b0)+CTA
    tmp = f'{OUT}_{vk}{hk}_{fk}/'; os.makedirs(tmp, exist_ok=True)
    ins, f, lbl = [], [], []
    def inp(*a): ins.extend(a); return ins.count('-i')-1
    def shot(src, a, d, hdr):
        i = inp('-ss', f'{a}', '-t', f'{d+0.2}', '-i', src); n = f's{len(lbl)}'
        cy = F['crop'] if H < 1920 else 0
        f.append(f"[{i}:v]{HLG if hdr else ''}scale=1080:1920:flags=lanczos,setsar=1,fps=25,trim=duration={d:.3f},setpts=PTS-STARTPTS,crop={W}:{H}:0:{cy},setsar=1[{n}]")
        lbl.append(n)
    shot(HOOK_BG[0], HOOK_BG[1], hl+gap, HOOK_BG[2])
    for t0, t1, parts in SEGS:
        d = t1-t0; wsum = sum(p[2] for p in parts); acc = 0
        for k, part in enumerate(parts):
            src, a, wgt, hdr = part[:4]
            if len(part) > 4 and H < 1920: src, a = part[4]
            dd = d-acc if k == len(parts)-1 else round(d*wgt/wsum, 3); acc += dd; shot(src, a, dd, hdr)
    f.append(''.join(f'[{n}]' for n in lbl) + f"concat=n={len(lbl)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={CTA},split[p][q];"
             f"[q]gblur=sigma=22[qb];[p][qb]overlay=0:0:enable='gte(t,{total-CTA:.2f})'[bg]")
    cx, cy, dd = F['circ']; body = b1-b0; cd_ = f'{hl+gap+body:.3f}'
    i_h = inp('-ss', f'{h0}', '-t', f'{hl}', '-i', REV); i_b = inp('-ss', f'{b0}', '-t', f'{body}', '-i', REV)
    A1.circle_assets(dd, tmp+'mask.png', tmp+'ring.png')
    i_m = inp('-loop', '1', '-t', cd_, '-i', tmp+'mask.png'); i_r = inp('-loop', '1', '-t', cd_, '-i', tmp+'ring.png')
    f.append(f"[{i_h}:v]fps=25,setpts=PTS-STARTPTS[th];[{i_b}:v]fps=25,setpts=PTS-STARTPTS[tb];color=black:s=1080x1920:r=25:d={gap}[tg];"
             f"[th][tg][tb]concat=n=3:v=1:a=0,crop=700:700:190:550,scale={dd}:{dd},format=rgba[cv];[{i_m}:v]format=gray,scale={dd}:{dd}[cm];[cv][cm]alphamerge,trim=duration={cd_}[circ]")
    f.append(f"[bg][circ]overlay={cx}:{cy}:eof_action=pass[v1];[{i_r}:v]format=rgba[ring];[v1][ring]overlay={cx-8}:{cy-8}:eof_action=pass[v2]")
    header_png(vk, F, tmp+'header.png'); i_hd = inp('-loop', '1', '-t', f'{total-CTA+0.3:.2f}', '-i', tmp+'header.png')
    f.append(f"[{i_hd}:v]format=rgba,fade=out:st={total-CTA:.2f}:d=0.3:alpha=1[hd];[v2][hd]overlay=0:0:eof_action=pass[v3]")
    hook_png(hook_lines, F, tmp+'hook.png'); i_k = inp('-loop', '1', '-t', f'{hl}', '-i', tmp+'hook.png')
    f.append(f"[{i_k}:v]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st={hl-0.25:.2f}:d=0.25:alpha=1[hk];[v3][hk]overlay=0:0:eof_action=pass[v4]")
    A1.cta_png(v, F, tmp+'cta.png'); i_c = inp('-loop', '1', '-t', f'{CTA}', '-i', tmp+'cta.png')
    f.append(f"[{i_c}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,setpts=PTS+{total-CTA:.2f}/TB[ct];[v4][ct]overlay=0:0:eof_action=pass:enable='gte(t,{total-CTA:.2f})'[v5]")
    subs = A1.chunks(A1.words(), b0, shift)
    for s_ in subs: s_['b'] = min(s_['b'], total-CTA-0.05)
    sp = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x330', '-r', '25', '-i', 'pipe:0',
                           '-c:v', 'qtrle', tmp+'subs.mov'], stdin=subprocess.PIPE)
    S.XL, S.XR = cx+dd+30, W-T.X0                               # subtitles to the right of the circle, same bottom row
    for fr in S.frames(subs, total, 25, W, 330): sp.stdin.write(fr)
    S.XL = S.XR = None
    sp.stdin.close(); assert sp.wait() == 0
    i_s = inp('-i', tmp+'subs.mov')
    f.append(f"[v5][{i_s}:v]overlay=0:{F['sub_y']}:eof_action=pass,fade=out:st={total-0.35:.2f}:d=0.35[vout]")
    f.append(f"[{i_h}:a]asetpts=PTS-STARTPTS[ah];anullsrc=r=48000:cl=stereo,atrim=duration={gap}[ag];[{i_b}:a]asetpts=PTS-STARTPTS[ab];"
             f"[ah][ag][ab]concat=n=3:v=0:a=1,highpass=f=80,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,"
             f"loudnorm=I=-15:TP=-2,apad=whole_dur={total:.2f}[voice]")
    i_mu = inp('-ss', '12.36', '-t', f'{total}', '-i', MUSIC)
    f.append(f"[{i_mu}:a]volume=0.15,afade=t=in:d=0.3,afade=t=out:st={total-1.5:.2f}:d=1.5[mus];[voice][mus]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[aout]")
    name = f'ES_Dec2026_Review-Valeriia_{vk}-{hk}_{fk}.mp4'
    open(tmp+'graph.txt', 'w').write(';'.join(f))
    cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT+name]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    print('done', name, round(total, 2), flush=True)

if __name__ == '__main__':
    vk = sys.argv[1] if len(sys.argv) > 1 else 'A'
    for hk in A1.VERS[vk]['hooks']:
        for fk in FMT: build(vk, hk, fk)
