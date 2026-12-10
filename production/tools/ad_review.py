"""Meta ad «Відгук Валерії» (real trip, her own words — owner 10.12): B-roll full frame matched to the words,
Valeriia talking in a small circle, hook title with crossed-out «автобус», word-by-word subtitles in one fixed place,
route/price badge with ES symbol, CTA card with logo + button. Formats: Stories 9:16 and Feed 4:5.
Usage: ad_review.py A"""
import sys, json, subprocess, os, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
from PIL import Image, ImageDraw, ImageFilter
import titles as T
import ref_style as R            # rich_line, box_img, badge_img, LOCK, SYM, colours
import subs_fixed as S

RAW = '/home/user/footage/reel01/raw/'; PH = '/home/user/footage/reel02/phone/'
REV = '/home/user/footage/review/IMG_8215.mov'; OUT = '/home/user/footage/ad_review/'
HLG = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0:param=0.3,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
MUSIC = '/home/user/footage/music/mixkit_132_Hazy-After-Hours.mp3'
FMT = {  # canvas, hook y/size, subtitle band top, circle (x, y, d), badge y, crop offset 9:16 -> canvas
 '9x16': dict(W=1080, H=1920, hook_y=300, hook_sz=84, sub_y=880, circ=(84, 1205, 320), badge_y=1400, crop=0),
 '4x5':  dict(W=1080, H=1350, hook_y=80, hook_sz=74, sub_y=650, circ=(64, 1026, 260), badge_y=1170, crop=285),
}
CTA = 3.2
LIFT = {'C409': 1.22, 'C398': 1.22, 'C397': 1.12}   # 9:16: zoom anchored at the bottom lifts faces away from the subtitle line

VERS = {
 'A': dict(route='УКРАЇНА → МОЛДОВА',
   hooks={'H1': (0.0, 3.45, ['Я більше [ніколи]', 'не поїду в Кишинів', '{автобусом}']),
          'H2': (3.45, 6.35, ['Ніч {в автобусі}', 'до Кишинева?', '[Більше ніколи]'])},
   body=(6.85, 22.3),
   # B-roll for the body: (src, in, from-word-time in REV, hdr, crop shift for 4:5)
   broll=[(RAW+'C378.mp4', 1.6, 6.85, False, 0), (RAW+'C380.mp4', 2.6, 9.3, False, 0), (RAW+'C384.mp4', 0.5, 11.2, False, -150),
          (RAW+'C409.mp4', 0.8, 13.85, False, -100), (RAW+'C398.mp4', 6.0, 14.75, False, -100), (RAW+'C422.mp4', 2.0, 15.9, False, -60),
          (PH+'IMG_2827.mov', 3.0, 17.5, True, 0), (RAW+'C397.mp4', 15.0, 19.45, False, -80)],
   hook_broll=(PH+'IMG_2829.mov', 1.6, True, 120),
   cta=['Напишіть у Direct', 'дату й місто —', '[заберемо від дверей]']),
}
FIX = {'ЄС': None, '-Транс.': 'ES TRANS.', 'солоні': 'салоні', 'професіал': 'професіонал', 'і': 'й'}

def words():
    T_ = json.load(open('/home/user/footage/review/tr.json'))
    W = [[w[0].strip(), w[1], w[2]] for s in T_ for w in s['words']]
    out = []
    for i, (w, a, b) in enumerate(W):
        if w == 'ЄС': continue
        if w == 'не' and i+1 < len(W) and W[i+1][0].startswith('фарбувал'): continue
        if w.startswith('фарбувал'): w = 'нафарбувалась.'; a = W[i-1][1]
        if w == 'і' and out and out[-1][0] == 'маску': w = 'й'
        w = FIX.get(w, w) or w
        if w == 'Водій' and out and out[-1][0].endswith('.') and 'швидко' in out[-1][0]: w = 'Водій-'
        out.append([w, a, b])
    # glue «Водій-» + «професіонал»
    res = []
    for w in out:
        if res and res[-1][0].endswith('-'): res[-1][0] += w[0]; res[-1][2] = w[2]; continue
        res.append(w)
    return res

def chunks(ws, t0, shift):
    sents, cur = [], []
    for w in ws:
        if w[1] < t0: continue
        cur.append(w)
        if w[0][-1] in '.?!': sents.append(cur); cur = []
    if cur: sents.append(cur)
    out = []
    for s in sents:
        txt = ' '.join(w[0] for w in s)
        if len(txt) > 40:
            i = max(k for k, w in enumerate(s[:-1]) if w[0].endswith(',') or k < 3)
            out += [s[:i+1], s[i+1:]]
        else: out.append(s)
    subs = []
    for k, c in enumerate(out):
        a = c[0][1]+shift; b = (out[k+1][0][1]+shift-0.06) if k+1 < len(out) else c[-1][2]+shift+0.5
        toks = [(w[0], round(w[1]+shift, 2)) for w in c]
        if not subs or subs[-1]['tokens'][-1][0][-1] in '.?!': toks[0] = (toks[0][0][0].upper()+toks[0][0][1:], toks[0][1])
        subs.append(dict(tokens=toks, a=round(a-0.05, 2), b=round(b, 2)))
    return subs

def hook_png(lines, F, path):
    W, H = F['W'], F['H']; img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = np.zeros((min(H, 900), W, 4), np.uint8); g[..., 3] = (np.linspace(1, 0, g.shape[0])**0.55*235)[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(g))
    sz = F['hook_sz']
    while max(T.tracked_width(R.plain(l).upper(), T.font('Manrope-ExtraBold.ttf', sz)) for l in lines) > W-2*T.X0: sz -= 4
    f = T.font('Manrope-ExtraBold.ttf', sz); y = F['hook_y']
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    for l in lines:
        w = T.tracked_width(R.plain(l).upper(), f); R.rich_line(ImageDraw.Draw(txt), ImageDraw.Draw(sh), (W-w)/2, y, l.upper(), f); y += int(sz*1.12)
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8))); Image.alpha_composite(img, txt).save(path)

def circle_assets(d, path_mask, path_ring):
    m = Image.new('L', (d*4, d*4), 0); ImageDraw.Draw(m).ellipse([0, 0, d*4-1, d*4-1], fill=255); m.resize((d, d), Image.LANCZOS).save(path_mask)
    r = Image.new('RGBA', ((d+16)*4, (d+16)*4), (0, 0, 0, 0)); dr = ImageDraw.Draw(r)
    dr.ellipse([0, 0, (d+16)*4-1, (d+16)*4-1], outline=R.ACC+(255,), width=6*4)
    sh = Image.new('RGBA', r.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([8, 24, (d+16)*4-8, (d+16)*4+8], fill=(0, 0, 0, 120))
    r = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)), r); r.resize((d+16, d+16), Image.LANCZOS).save(path_ring)

def cta_png(v, F, path):
    W, H = F['W'], F['H']; img = Image.new('RGBA', (W, H), (8, 8, 10, 165)); d = ImageDraw.Draw(img); sh = ImageDraw.Draw(Image.new('RGBA', img.size))
    lg = R.LOCK.resize((440, int(R.LOCK.height*440/R.LOCK.width)), Image.LANCZOS)
    y = int(H*0.30) if H > 1500 else 200; img.alpha_composite(lg, ((W-lg.width)//2, y)); y += lg.height+60
    f = T.font('Manrope-ExtraBold.ttf', 64)
    for l in v['cta']:
        w = T.tracked_width(R.plain(l), f); R.rich_line(d, sh, (W-w)/2, y, l, f); y += 76
    fb = T.font('Manrope-ExtraBold.ttf', 42); bt = 'Написати в Direct →'; bw = T.tracked_width(bt, fb)+90; y += 40
    d.rounded_rectangle([(W-bw)/2, y, (W+bw)/2, y+92], radius=46, fill=R.ACC+(255,)); T.draw_tracked(d, ((W-bw)/2+45, y+20), bt, fb, R.DARK)
    img.save(path)

def build(vk, hk, fk):
    v = VERS[vk]; F = FMT[fk]; W, H = F['W'], F['H']; os.makedirs(OUT, exist_ok=True)
    h0, h1, hook_lines = v['hooks'][hk]; hl = h1-h0; b0, b1 = v['body']; gap = 0.15
    shift = hl+gap-b0; body_len = b1-b0; total = hl+gap+body_len+CTA
    tmp = f'{OUT}_{vk}{hk}_{fk}/'; os.makedirs(tmp, exist_ok=True)
    ins, f = [], []
    def inp(*a): ins.extend(a); return ins.count('-i')-1
    def shot(src, a, d, hdr, dy, lbl):
        i = inp('-ss', f'{a}', '-t', f'{d+0.2}', '-i', src)
        cy = max(0, min(1920-H, F['crop']+dy)) if H < 1920 else 0
        f.append(f"[{i}:v]{HLG if hdr else ''}scale=1080:1920:flags=lanczos,setsar=1,fps=25,trim=duration={d:.3f},setpts=PTS-STARTPTS,"
                 f"scale=w='trunc(1080*(1+0.05*t/{d:.3f})/2)*2':h='trunc(1920*(1+0.05*t/{d:.3f})/2)*2':eval=frame,crop=1080:1920:(iw-1080)/2:(ih-1920)/2,"
                 + (f"scale={int(1080*z)//2*2}:{int(1920*z)//2*2},crop=1080:1920:(iw-1080)/2:ih-1920," if (z := LIFT.get(os.path.basename(src)[:4], 1.0)) > 1 and H == 1920 else '')
                 + f"crop={W}:{H}:0:{cy},eq=contrast=1.04:saturation=1.05,setsar=1[{lbl}]")
    src, a, hdr, dy = v['hook_broll']; shot(src, a, hl+gap, hdr, dy, 'b0')
    br = v['broll']
    for k, (src, a, t, hdr, dy) in enumerate(br):
        t1 = br[k+1][2] if k+1 < len(br) else b1
        d = (t1-max(t, b0)); shot(src, a, d, hdr, dy, f'b{k+1}')
    f.append(''.join(f'[b{k}]' for k in range(len(br)+1)) + f"concat=n={len(br)+1}:v=1:a=0,tpad=stop_mode=clone:stop_duration={CTA},split[p][q];"
             f"[q]gblur=sigma=22[qb];[p][qb]overlay=0:0:enable='gte(t,{total-CTA:.2f})'[bg]")
    # talking head circle (hook segment + body segment), voice from the same takes
    cx, cy, dd = F['circ']
    i_h = inp('-ss', f'{h0}', '-t', f'{hl}', '-i', REV); i_b = inp('-ss', f'{b0}', '-t', f'{body_len}', '-i', REV)
    circle_assets(dd, tmp+'mask.png', tmp+'ring.png'); cd_ = f'{hl+gap+body_len:.3f}'; i_m = inp('-loop', '1', '-t', cd_, '-i', tmp+'mask.png'); i_r = inp('-loop', '1', '-t', cd_, '-i', tmp+'ring.png')
    f.append(f"[{i_h}:v]fps=25,setpts=PTS-STARTPTS[th];[{i_b}:v]fps=25,setpts=PTS-STARTPTS[tb];color=black:s=1080x1920:r=25:d={gap}[tg];"
             f"[th][tg][tb]concat=n=3:v=1:a=0,crop=700:700:190:550,scale={dd}:{dd},format=rgba[cv];[{i_m}:v]format=gray,scale={dd}:{dd}[cm];[cv][cm]alphamerge,"
             f"trim=duration={hl+gap+body_len:.3f}[circ]")
    f.append(f"[bg][circ]overlay={cx}:{cy}:eof_action=pass:shortest=0[v1];[{i_r}:v]format=rgba,trim=duration={hl+gap+body_len:.3f}[ring];"
             f"[v1][ring]overlay={cx-8}:{cy-8}:eof_action=pass:shortest=0[v2]")
    # hook, badge, CTA, subtitles
    hook_png(hook_lines, F, tmp+'hook.png'); i_k = inp('-loop', '1', '-t', f'{hl}', '-i', tmp+'hook.png')
    f.append(f"[{i_k}:v]format=rgba,fade=out:st={hl-0.25:.2f}:d=0.25:alpha=1[hk];[v2][hk]overlay=0:0:eof_action=pass[v3]")
    bd = R.badge_img(v['route']); bd.save(tmp+'badge.png'); i_d = inp('-loop', '1', '-t', f'{total-hl}', '-i', tmp+'badge.png')
    f.append(f"[{i_d}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,setpts=PTS+{hl:.2f}/TB[bd];[v3][bd]overlay={W-T.X0-bd.width+10}:{F['badge_y']}:eof_action=pass:enable='gte(t,{hl:.2f})*lt(t,{total-CTA:.2f})'[v4]")
    cta_png(v, F, tmp+'cta.png'); i_c = inp('-loop', '1', '-t', f'{CTA}', '-i', tmp+'cta.png')
    f.append(f"[{i_c}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,setpts=PTS+{total-CTA:.2f}/TB[ct];[v4][ct]overlay=0:0:eof_action=pass:enable='gte(t,{total-CTA:.2f})'[v5]")
    i_s = inp('-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{330}', '-r', '25', '-i', 'pipe:0')
    f.append(f"[v5][{i_s}:v]overlay=0:{F['sub_y']}:eof_action=pass,fade=out:st={total-0.35:.2f}:d=0.35[vout]")
    # audio: voice (hook + body) + quiet music bed
    f.append(f"[{i_h}:a]asetpts=PTS-STARTPTS[ah];anullsrc=r=48000:cl=stereo,atrim=duration={gap}[ag];[{i_b}:a]asetpts=PTS-STARTPTS[ab];"
             f"[ah][ag][ab]concat=n=3:v=0:a=1,highpass=f=80,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,"
             f"loudnorm=I=-15:TP=-2,apad=whole_dur={total:.2f}[voice]")
    i_mu = inp('-ss', '12.36', '-t', f'{total}', '-i', MUSIC)
    f.append(f"[{i_mu}:a]volume=0.13,afade=t=in:d=0.3,afade=t=out:st={total-1.5:.2f}:d=1.5[mus];[voice][mus]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[aout]")
    name = f'ES_Dec2026_Review-Valeriia_{vk}-{hk}_{fk}.mp4'
    subs = chunks(words(), b0, shift)
    open(tmp+'graph.txt','w').write(';'.join(f))
    cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT+name]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in S.frames(subs, total, 25, W, 330): pr.stdin.write(fr)
    pr.stdin.close(); assert pr.wait() == 0
    json.dump(dict(subs=subs, total=total, hook=hook_lines), open(OUT+name[:-4]+'.json', 'w'), ensure_ascii=False, indent=1)
    print('done', name, round(total, 2))

if __name__ == '__main__':
    vk = sys.argv[1] if len(sys.argv) > 1 else 'A'
    for hk in VERS[vk]['hooks']:
        for fk in FMT: build(vk, hk, fk)
