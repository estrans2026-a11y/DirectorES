"""Carousel «Що робити в дорозі до Кишинева» — 9 slides, 1080x1350, photo/video mix.
Glass card at the bottom (graphite 55 %, blur, 1 px warm-white edge) is built the same way for
photos and videos: ffmpeg blur+tint through a card mask, text overlay rendered by Playwright.
Video slides: 3-6 s, silent, seamless loop (end cross-fades into start).
Grade: look A (owner) — exposure + white balance matched to one reference, light common look.
Usage: python3 carousel_chisinau.py
"""
import subprocess, glob, math, os, json, re, sys

ROOT = '/home/user/DirectorES'
SRC = '/home/user/footage/0512'
WORK = '/home/user/footage/carousel_kyshyniv_v3'
AIRPORT = sys.argv[1] if len(sys.argv) > 1 else ''
OUT = f'{ROOT}/assets/carousel-2026-12-08-kyshyniv-v3'
FONT = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
SYMBOL = f'{ROOT}/assets/brand/symbol-light-2026-12-07.png'
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1350, 25
LOOP_X = 0.5
HDR = {'IMG_2827', 'IMG_2829'}
N = 8

# (type, clip, start s, length s (video), crop_y on the 1920 frame, title html, line, stab)
SLIDES = [
    ('photo', 'C379', 0.50, 0, 260, 'Що робити<br>в&nbsp;дорозі<br>до&nbsp;<span class="a">Кишинева</span>', '(крім того, щоб дивитися у&nbsp;вікно)', False),
    ('video', 'C383', 3.00, 5.0, 300, 'Доробити <span class="a">роботу</span>', 'Ставите ноутбук на&nbsp;столик.<br>Про&nbsp;зарядку не&nbsp;думайте, USB є.', True),
    ('montage', [('C413', 7.90, 1.8, 420), ('C400', 0.30, 1.8, 200), ('C382', 4.00, 1.8, 330)], 0, 0, 0,
     'Подбати <span class="a">про&nbsp;себе</span>', 'Маска, розтяжка чи&nbsp;книжка,<br>і&nbsp;настрій уже&nbsp;кращий.', True),
    ('photo', 'STILL_IMG_0483', 0, 0, 430, 'Приїхати вже<br>з&nbsp;<span class="a">макіяжем</span>', 'Особливо якщо одразу на&nbsp;зустріч чи&nbsp;в&nbsp;аеропорт.', False),
    ('photo', 'C388', 2.90, 0, 520, '<span class="a">Поспати</span>', 'Плед і&nbsp;подушка вже лежать у&nbsp;салоні.', True),
    ('video', 'IMG_2827', 3.00, 5.0, 285, 'Зупинитися,<br>де&nbsp;<span class="a">треба</span>', 'Кава, туалет, розім’яти ноги. Домовляємося про&nbsp;зупинки заздалегідь.', False),
    ('photo', 'IMG_7990', 1.00, 0, 520, 'І&nbsp;нікого <span class="a">чужого</span><br>поруч', 'У&nbsp;машині тільки ви і&nbsp;ваші люди.', False),
    ('cta', None, 0, 0, 0, 'Їдете<br>до&nbsp;<span class="a">Кишинева?</span>', 'Напишіть у&nbsp;Direct дату й&nbsp;місто. Скажемо ціну і&nbsp;коли краще виїжджати.', False),
]

def run(cmd): subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)
def src(n): return glob.glob(f'{SRC}/*{n}*')[0]

def stats(path, pre=''):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', (pre + ',' if pre else '') + 'scale=270:-2,signalstats,metadata=print:file=-', '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    acc = {k: [] for k in ['YAVG', 'UAVG', 'VAVG']}
    for l in r.splitlines():
        for k in acc:
            if f'signalstats.{k}=' in l: acc[k].append(float(l.split('=')[1]))
    return {k: sum(v) / len(v) for k, v in acc.items()}

# v3 (owner: «much more natural»): HLG -> SDR with mobius (keeps contrast), camera footage left as shot
TONEMAP = ('zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=100,format=gbrpf32le,'
           'zscale=p=bt709,tonemap=tonemap=mobius:param=0.5:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,')
NAT = 'normalize=blackpt=black:whitept=white:smoothing={sm}:independence=0:strength=0.45,eq=saturation=1.02'
# per-shot white balance (RGB gains), measured: IMG_7990 had G 12% above R/B (green cast, owner 2026-12-08)
WB = {'IMG_7990': (1.13, 0.99, 1.04)}
ENC = ['-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p']

def base_and_grade(i, kind, n, ss, L, cy, stab, loop=True):
    dur = (L + (LOOP_X if loop else 0)) if kind == 'video' else 0.2
    b = f'{WORK}/{i:02d}_{n}_base.mp4'
    vf = (TONEMAP if n in HDR else '') + f'scale={W}:-2,crop={W}:{H}:0:{cy},fps={FPS},setsar=1'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src(n), '-t', f'{dur:.3f}', '-vf', vf, '-an', *ENC, b])
    if stab:
        trf = b + '.trf'; st = b.replace('_base', '_st')
        run(['ffmpeg', '-v', 'error', '-y', '-i', b, '-vf', f'vidstabdetect=shakiness=5:accuracy=15:tripod=1:result={trf}', '-f', 'null', '-'])
        run(['ffmpeg', '-v', 'error', '-y', '-i', b, '-vf', f'vidstabtransform=input={trf}:tripod=1:optzoom=0:zoom=3:crop=black,unsharp=5:5:0.3', *ENC, st]); b = st
    sm = 25 if kind == 'video' else 0
    nat = NAT.format(sm=sm)
    s = stats(b, nat)
    ty = 95 if n.startswith('IMG') else 102
    # gentle exposure match in linear light (no gamma lift, no colour shifts), max +-0.4 stop
    cur = max(0.03, (s['YAVG'] - 16) / 219) ** 2.2; tgt = ((ty - 16) / 219) ** 2.2
    ev = max(-0.4, min(0.4, math.log2(tgt / cur)))
    g = f'{WORK}/{i:02d}_{n}_grade.mp4'
    look = nat + (f',format=gbrpf32le,exposure=exposure={ev:.3f},format=yuv420p' if abs(ev) > 0.05 else '')
    if n in WB:
        r_, g_, b_ = WB[n]
        look += f',format=gbrpf32le,colorchannelmixer=rr={r_}:gg={g_}:bb={b_},format=yuv420p'
    if kind == 'video' and not loop:
        run(['ffmpeg', '-v', 'error', '-y', '-i', b, '-vf', look, *ENC, g])
    elif kind == 'video':   # seamless loop: last LOOP_X s cross-fade into the first LOOP_X s
        fc = (f'[0:v]{look},split[a][b];[a]trim={LOOP_X}:{L + LOOP_X},setpts=PTS-STARTPTS[m];'
              f'[b]trim=0:{LOOP_X},setpts=PTS-STARTPTS[h];[m][h]xfade=transition=fade:duration={LOOP_X}:offset={L - LOOP_X:.3f}[v]')
        run(['ffmpeg', '-v', 'error', '-y', '-i', b, '-filter_complex', fc, '-map', '[v]', *ENC, g])
    else:
        run(['ffmpeg', '-v', 'error', '-y', '-i', b, '-vf', look, '-frames:v', '1', g.replace('.mp4', '.png')])
        g = g.replace('.mp4', '.png')
    print(f'{i+1:02d} {n:9s} Y(after levels)={s["YAVG"]:.0f} exposure={ev:+.2f} EV')
    return g

# ---------- text overlays + card masks (Playwright) ----------
CSS = f"""
@font-face{{font-family:'Manrope';src:url('file://{FONT}');font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
body{{font-family:'Manrope',sans-serif;color:#F6F4F2;-webkit-font-smoothing:antialiased;position:relative}}
.card{{position:absolute;left:64px;right:64px;bottom:64px;border-radius:36px;padding:34px 44px 40px;border:1px solid rgba(246,244,242,.22)}}
.meta{{display:flex;justify-content:space-between;font-size:24px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:rgba(246,244,242,.62)}}
.t{{margin-top:22px;font-weight:800;font-size:66px;line-height:.98;letter-spacing:-.04em;word-spacing:.1em;text-transform:uppercase}}
.cover .t{{font-size:78px}}
.l{{margin-top:18px;font-size:34px;line-height:1.3;font-weight:400;letter-spacing:-.01em;color:rgba(246,244,242,.88)}}
.a{{color:#D6D0C4}}
body.mask{{background:#000}} body.mask .card{{background:#fff;border-color:#fff}} body.mask .card *{{visibility:hidden}}
"""
def card_html(i, title, line, cls=''):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{{BODY}}">'
            f'<div class="card {cls}"><div class="meta"><span>ES TRANS</span><span>{i+1:02d} / {N:02d}</span></div>'
            f'<p class="t">{title}</p><p class="l">{line}</p></div></body></html>')

CTA = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}
body{{background:#000}} .photo{{position:absolute;left:0;top:0;width:{W}px;height:760px;object-fit:cover;object-position:62% 50%;filter:none}}
.fade{{position:absolute;left:0;top:0;width:{W}px;height:770px;background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 62%,#000 100%)}}
.wrap{{position:absolute;left:84px;right:84px;top:64px;bottom:84px;display:flex;flex-direction:column}}
.big{{font-weight:800;font-size:104px;line-height:.95;letter-spacing:-.04em;word-spacing:.1em;text-transform:uppercase}}
.sub{{margin-top:28px;font-size:36px;line-height:1.32;color:rgba(246,244,242,.88);max-width:880px}}
.pill{{margin-top:40px;align-self:flex-start;background:#D6D0C4;color:#000;font-weight:600;font-size:32px;padding:20px 38px;border-radius:999px}}
</style></head><body>{{PHOTO}}<div class="wrap">
<div class="meta"><span>ES TRANS</span><span>{{IDX}}</span></div>
<div style="flex:1"></div>
<img src="file://{SYMBOL}" style="width:96px;margin-bottom:36px">
<p class="big">{{TITLE}}</p><p class="sub">{{LINE}}</p><span class="pill">Написати в Direct</span>
</div></body></html>"""

pages = []
for i, (kind, n, ss, L, cy, title, line, stab) in enumerate(SLIDES):
    if kind == 'cta':
        photo = (f'<img class="photo" src="file://{AIRPORT}"><div class="fade"></div>') if AIRPORT else ''
        p = f'{WORK}/{i:02d}_cta.html'
        open(p, 'w').write(CTA.replace('{TITLE}', title).replace('{LINE}', line).replace('{PHOTO}', photo).replace('{IDX}', f'{i+1:02d} / {N:02d}'))
        pages.append((p, f'{WORK}/cta.png', False)); continue
    h = card_html(i, title, line, 'cover' if i == 0 else '')
    for kindp in ('text', 'mask'):
        p = f'{WORK}/{i:02d}_{kindp}.html'; open(p, 'w').write(h.replace('{BODY}', 'mask' if kindp == 'mask' else ''))
        pages.append((p, f'{WORK}/{i:02d}_{kindp}.png', kindp == 'text'))
js = f'{WORK}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]); const jobs = JSON.parse(process.argv[3]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: %d, height: %d } });
for (const [html, png, transparent] of jobs) { await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
await p.screenshot({ path: png, omitBackground: transparent }); } await b.close(); })();""" % (W, H))
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
run(['node', js, pw, json.dumps(pages)])

# ---------- composite ----------
GLASS = ("[0:v]split[bg][b];[b]gblur=sigma=34,drawbox=x=0:y=0:w=iw:h=ih:color=0x141417@0.55:t=fill[bl];"
         "[1:v]format=gray,scale={W}:{H}[m];[bl][m]alphamerge[g];[bg][g]overlay[c];[c][2:v]overlay=format=auto,format=yuv420p[v]").replace('{W}', str(W)).replace('{H}', str(H))
VENC = ['-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-an', '-movflags', '+faststart']
DISS = 0.4
for i, (kind, n, ss, L, cy, title, line, stab) in enumerate(SLIDES):
    if kind == 'cta':
        out = f'{OUT}/{i+1:02d}_photo_cta.jpg'
        run(['convert', f'{WORK}/cta.png', '-sampling-factor', '4:4:4', '-quality', '95', out]); print('  ->', os.path.basename(out)); continue
    mask, text = f'{WORK}/{i:02d}_mask.png', f'{WORK}/{i:02d}_text.png'
    if kind == 'montage':   # several clips, soft dissolves only, then seamless loop
        parts = []
        for j, (cn, css, cl, ccy) in enumerate(n):
            parts.append(base_and_grade(i * 10 + j, 'video', cn, css, cl + DISS, ccy, stab, loop=False))
        fc = []; prev = '0:v'; acc = 0.0
        for j in range(1, len(parts)):
            acc += n[j - 1][2]
            fc.append(f'[{prev}][{j}:v]xfade=transition=fade:duration={DISS}:offset={acc:.3f}[x{j}]'); prev = f'x{j}'
        L = sum(c[2] for c in n)
        g = f'{WORK}/{i:02d}_montage.mp4'
        run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', q] for q in parts), []), '-filter_complex', ';'.join(fc),
             '-map', f'[{prev}]', '-t', f'{L:.3f}', *ENC, g])
        slug = 'self-care'
    else:
        g = base_and_grade(i, kind, n, ss, L, cy, stab)
        slug = re.sub(r'[^a-z0-9]+', '-', n.lower())
    if kind in ('video', 'montage'):
        out = f'{OUT}/{i+1:02d}_video_{slug}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-i', g, '-loop', '1', '-i', mask, '-loop', '1', '-i', text, '-filter_complex', GLASS,
             '-map', '[v]', '-t', f'{L:.3f}', *VENC, out])
    else:
        out = f'{OUT}/{i+1:02d}_photo_{slug}.jpg'
        run(['ffmpeg', '-v', 'error', '-y', '-i', g, '-i', mask, '-i', text, '-filter_complex', GLASS.replace('format=yuv420p[v]', 'format=gbrp[v]'), '-map', '[v]',
             '-frames:v', '1', '-pix_fmt', 'rgb24', out + '.png'])
        run(['convert', out + '.png', '-sampling-factor', '4:4:4', '-quality', '95', out]); os.remove(out + '.png')
    print('  ->', os.path.basename(out))
print('done', OUT)
