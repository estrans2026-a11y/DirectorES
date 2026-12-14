"""Meta ad «Відгук Валерії» v4 (owner 11.12: natural colour everywhere, pauses cut, neutral quiet music, ES TRANS in subs, new 0:04 shot) — based on v3 — face-safe by construction + automatic verification.
Layout (standing rules, knowledge/13): header (symbol + route + price pill) all the time, hook under it at the start,
bottom row = circle (left) + word-by-word subtitles (right). Every shot gets zoom/crop chosen so that no head
touches any overlay; the render is verified every 0.2 s on a background-only pass. Usage: ad_review3.py A"""
import sys, json, subprocess, os, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
import titles as T
import ad_review as A1
import ad_review2 as A2
import subs_fixed as S
import facesafe as FS
import neutral as N

V5 = A2.V5; RAW = A2.RAW; PH = A2.PH; REV = A1.REV; HLG = A1.HLG; CTA = 3.2
OUT = '/home/user/footage/ad_review4/'
MUSIC = '/home/user/footage/music/mixkit_22_Piano-Reflections.mp3'; MUSIC_IN = 8.0
# circle: white door behind her neutralised to grey (158/158/157) — no brown/yellow, no gamma lift
CIRC_CC = 'colorchannelmixer=rr=0.985:gg=0.992:bb=1.085,colorlevels=rimax=0.94:gimax=0.94:bimax=0.94'
FMT = {
 '9x16': dict(W=1080, H=1920, head_y=292, hook_y=560, hook_sz=72, sub_y=930, circ=(84, 1027, 210)),
 '4x5':  dict(W=1080, H=1350, head_y=60, hook_y=320, hook_sz=64, sub_y=948, circ=(64, 1066, 210)),
}
def rects(F):
    W, H = F['W'], F['H']; cx, cy, d = F['circ']; hy = F['head_y']
    return dict(header=(0, hy-12, W, hy+124+20+64+14),                  # headline + price pill
                hook=(T.X0-10, F['hook_y']-20, W-T.X0+10, F['hook_y']+3*int(F['hook_sz']*1.12)+10),
                circle=(cx-12, cy-12, cx+d+12, cy+d+12),
                subs=(cx+d+20, F['sub_y']+140, W-T.X0+10, F['sub_y']+310))
# single-subject shots only (no split screens with two faces); (src, in, weight, hdr)
SEGS = [   # windows found by shotsearch.py: zero head/overlay overlap in 9:16 and 4:5
 (6.85, 9.30, [(RAW+'C378.mp4', 3.0, 1, False)]),                           # Цього разу я поїхала з ES TRANS — іде до мінівена й сідає
 (9.30, 11.20, [(RAW+'C381.mp4', 4.2, 1, False)]),                          # Водій забрав мене просто від дому — у салоні
 (11.20, 13.85, [(RAW+'C383.mp4', 0.7, 1.4, False), (RAW+'C386.mp4', 0.7, 1.25, False)]),   # у салоні тільки я… попрацювала
 (13.85, 15.85, [(RAW+'C394.mp4', 19.2, 1, False)]),                        # зробила маску й нафарбувалась — туш
 (15.85, 17.50, [(V5, 7.55, 1.07, False), (V5, 3.45, 0.58, False)]),        # Кордон… — вікно, дорога
 (17.50, 19.45, [(V5, 4.05, 1.25, False), (PH+'IMG_2828.mov', 2.0, 0.7, True)]),  # Водій-професіонал… — дорога
 (19.45, 22.30, [(V5, 12.45, 1.10, False), (RAW+'C400.mp4', 9.7, 1.75, False)]),  # свіжою — ноги, зачіска
]
HOOK_BG = (RAW+'C388.mp4', 1.0, False)
AIR = '/home/user/footage/brollB/airport_C108.mp4'; CAR = '/home/user/footage/brollB/car_C0092.mp4'
DR3 = '/home/user/footage/newbroll/N3.mp4'; DR4 = '/home/user/footage/newbroll/N4.mp4'
LAND = {AIR: 0.72, CAR: 0.5, DR3: 0.2, DR4: 0.85}      # 16:9 sources -> 9:16 crop, x-centre fraction
REV_B = '/home/user/footage/reviewB/IMG_8259.mov'
FIX_B = {'Кишиневу': 'Кишинева', 'стігла': 'встигла', 'привезти': 'привести', 'прийшли,': 'пройшли,', 'усе': 'все'}
def words_b():
    T_ = json.load(open('/home/user/footage/reviewB/IMG_8259_tr.json'))
    W = [[w[0].strip(), w[1], w[2]] for s_ in T_ for w in s_['words']]
    out = []
    for w, a, b in W:
        if w == 'ну,': continue                                  # filler, cut from audio too
        w = FIX_B.get(w, w)
        if w == 'професіонал' and out and out[-1][0] == 'водій': out[-1][0] = 'водій-професіонал'; out[-1][2] = b; continue
        if w == 'і' and out and out[-1][0] == 'попрацювати': w = 'й'
        out.append([w, a, b])
    return out
A1.VERS['B'] = dict(route='МОЛДОВА → УКРАЇНА',
   hooks={'H1': (0.0, 4.3, ['Я більше [ніколи]', 'не поїду з Кишинева', '{автобусом}']),
          'H2': (4.3, 7.6, ['Прилетіла в Кишинів', 'і [ніякого] {автобуса}', 'до Києва'])},
   body=(7.6, 22.7),
   cta=['Напишіть у Direct', 'дату рейсу й місто —', '[зустрінемо в аеропорту]'])
SEGS_B = [
 (7.6, 9.95, [(AIR, 3.2, 1, False)]),                                   # В аеропорту мене вже чекав водій — приліт, Кишинів
 (9.95, 11.1, [(CAR, 0.4, 1, False)]),                                  # допоміг із валізами — відчинений мінівен
 (11.1, 12.5, [(DR4, 11.0, 1, False)]),                                 # і ми одразу поїхали — дрон, мінівен на трасі
 (12.5, 16.6, [(CAR, 5.0, 0.9, False), (RAW+'C383.mp4', 0.7, 1.2, False), (RAW+'C394.mp4', 19.2, 1.3, False)]),  # у салоні… попрацювати… до ладу
 (16.6, 18.7, [(V5, 7.55, 1, False)]),                                  # Кордон… швидко — дорога у вікні (як в A)
 (18.7, 20.7, [(PH+'IMG_2827.mov', 3.0, 1, True)]),                     # водій-професіонал… — дорога через лобове (телефон, HLG)
 (20.7, 22.7, [(DR3, 9.5, 1, False)]),                                  # І вже ввечері я була вдома — дрон, мінівен на заході сонця
]
CFG = {'A': dict(rev=A1.REV, words=A1.words, segs=SEGS, hook_bg={'H1': HOOK_BG, 'H2': HOOK_BG}, cuts=[],
                 circ_cc='colorchannelmixer=rr=0.985:gg=0.992:bb=1.085,colorlevels=rimax=0.94:gimax=0.94:bimax=0.94', circ_crop='crop=700:700:190:550'),
       'B': dict(rev=REV_B, words=words_b, segs=SEGS_B, hook_bg={'H1': HOOK_BG, 'H2': (AIR, 0.3, False)}, cuts=[(17.74, 17.99)],
                 circ_cc='colorchannelmixer=rr=0.995:gg=1.0:bb=1.02', circ_crop='crop=620:620:210:420')}
def use(vk):
    global REV, CUR
    CUR = CFG[vk]; REV = CUR['rev']
CUR = CFG['A']
CTA_BG = (PH+'IMG_7990.mov', 0.3, False)

_silc = {}
def silences():
    """pauses in Valeriia's recording (audio level < -35 dB for >= 0.12 s) + manual cuts (fillers)"""
    if REV not in _silc:
        r = subprocess.run(['ffmpeg', '-v', 'info', '-i', REV, '-map', '0:a:0', '-vn', '-af', 'highpass=f=100,silencedetect=n=-35dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
        import re
        st = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', r)]; en = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', r)]
        _silc[REV] = list(zip(st, en)) + [(a-0.04, b+0.04) for a, b in CUR['cuts']]
    return _silc[REV]
def speech(t0, t1, ws=None, keep=0.04):
    """REV intervals with speech inside [t0, t1]: every pause is cut, leaving `keep` s of air on each side"""
    segs = [[t0, t1]]
    for a, b in silences():
        a2, b2 = a+keep, b-keep
        if b2 <= a2: continue
        out = []
        for s0, s1 in segs:
            if b2 <= s0 or a2 >= s1: out.append([s0, s1]); continue
            if a2 > s0: out.append([s0, a2])
            if b2 < s1: out.append([b2, s1])
        segs = out
    return [s for s in segs if s[1]-s[0] > 0.15]       # drop clicks/breaths
def tmap(segs, base):
    """REV time -> output time for concatenated segments starting at `base`"""
    def f(t):
        acc = base
        for a, b in segs:
            if t < a: return acc
            if t <= b: return acc+t-a
            acc += b-a
        return acc
    return f
def fit2(subs, xl, xr):
    """split subtitle chunks that would need more than 2 lines in the subtitle area (prefer a break after a comma)"""
    import titles_v2b as B
    f = T.font('Manrope-ExtraBold.ttf', S.FS); out = []
    def nl(toks): return len(B.wrap(' '.join(t.replace(' ', '\u00a0') for t, _ in toks), f, xr-xl))
    for s_ in subs:
        todo = [s_]
        while todo:
            c = todo.pop(0); tk = c['tokens']
            if nl(tk) <= 2 or len(tk) < 2: out.append(c); continue
            SHORT = {'й', 'і', 'з', 'в', 'у', 'а', 'до', 'із', 'не', 'та', 'на', 'від'}
            cand = [k for k in range(1, len(tk)) if nl(tk[:k]) <= 2 and tk[k-1][0].lower() not in SHORT] or [k for k in range(1, len(tk)) if nl(tk[:k]) <= 2]
            com = [k for k in cand if tk[k-1][0].endswith(',')]
            k = max(com) if com else max(cand)
            first = dict(tokens=tk[:k], a=c['a'], b=round(tk[k][1]-0.06, 2))
            rest = dict(tokens=[(tk[k][0][0].upper()+tk[k][0][1:] if False else tk[k][0], tk[k][1])]+tk[k+1:], a=round(tk[k][1]-0.05, 2), b=c['b'])
            out.append(first); todo.insert(0, rest)
    return out
def circle_assets(d, path_mask, path_ring):
    """mask + ring. FIX 11.12: the old ring carried a 47 % black drop-shadow ON TOP of the face (looked brown/dark).
    Now the shadow exists only OUTSIDE the circle; inside the ring is fully transparent."""
    from PIL import Image, ImageDraw, ImageFilter
    A1.circle_assets(d, path_mask, path_ring)
    r = Image.open(path_ring).convert('RGBA'); w = r.width; o = (w-d)//2
    hole = Image.new('L', (w*4, w*4), 0); ImageDraw.Draw(hole).ellipse([o*4, o*4, (o+d)*4-1, (o+d)*4-1], fill=255)
    hole = hole.resize((w, w), Image.LANCZOS)
    import numpy as np
    a = np.array(r); h = np.array(hole) > 0
    a[..., 3][h] = 0
    Image.fromarray(a).save(path_ring)
def reel_end_png(v, F, path):
    """soft end card for organic Reels: logo + route line, no button, no price"""
    from PIL import Image, ImageDraw
    W, H = F['W'], F['H']; img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)   # no tint/gradient (owner 14.12)
    lg = A1.R.LOCK.resize((440, int(A1.R.LOCK.height*440/A1.R.LOCK.width)), Image.LANCZOS); y = int(H*0.36)
    img.alpha_composite(lg, ((W-lg.width)//2, y)); y += lg.height+50
    fs = T.font('Manrope-SemiBold.ttf', 44); line = 'Україна — Кишинів' if v['route'].startswith('УКРАЇНА') else 'Кишинів — Україна'
    w = T.tracked_width(line, fs); T.draw_tracked(d, ((W-w)/2, y), line, fs, T.WHITE); y += 66
    fb = T.font('Manrope-Bold.ttf', 52); cta = 'Пишіть у Direct'          # CTA in every reel (owner 14.12)
    w = T.tracked_width(cta, fb); T.draw_tracked(d, ((W-w)/2, y), cta, fb, T.WHITE); img.save(path)
def hook_png_plain(lines, F, path):
    """hook WITHOUT any dark gradient band (owner 14.12) — soft text shadow only"""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = F['W'], F['H']; img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sz = F['hook_sz']
    while max(T.tracked_width(A1.R.plain(l).upper(), T.font('Manrope-ExtraBold.ttf', sz)) for l in lines) > W-2*T.X0: sz -= 4
    f = T.font('Manrope-ExtraBold.ttf', sz); y = F['hook_y']
    txt = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    for l in lines:
        w = T.tracked_width(A1.R.plain(l).upper(), f); A1.R.rich_line(ImageDraw.Draw(txt), ImageDraw.Draw(sh), (W-w)/2, y, l.upper(), f); y += int(sz*1.12)
    s1 = sh.filter(ImageFilter.GaussianBlur(14)); s2 = sh.filter(ImageFilter.GaussianBlur(4))     # stronger soft shadow instead of a band
    img = Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(img, s1), s1), s2); Image.alpha_composite(img, txt).save(path)
_cc = {}
def cc(src, a, d, hdr):
    k = (src, round(a, 2), round(d, 2))
    if k not in _cc: _cc[k] = N.vf(N.analyse(src, a, d, (native_vf(hdr, src)+',') if src in LAND else (HLG if hdr else '')))
    return _cc[k]

_orient = {}
def is_landscape(src):
    """displayed orientation (after the rotation tag ffmpeg applies automatically)"""
    if src not in _orient:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation',
                            '-of', 'json', src], capture_output=True, text=True)
        st = json.loads(r.stdout)['streams'][0]; w, h = st['width'], st['height']
        rot = next((abs(int(sd.get('rotation', 0))) for sd in st.get('side_data_list', []) if 'rotation' in sd), 0)
        if rot in (90, 270): w, h = h, w
        _orient[src] = w > h
    return _orient[src]
def native_vf(hdr, src=None):
    if src in LAND: return f"crop=ih*9/16:ih:(iw-ih*9/16)*{LAND[src]}:0,scale=1080:1920:flags=lanczos"
    if src and is_landscape(src):       # never stretch a horizontal clip (owner 14.12, R2 first shot)
        return (HLG if hdr else '') + "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920:flags=lanczos"
    return (HLG if hdr else '') + 'scale=1080:1920:flags=lanczos'

_tl = {}
def timeline(src, hdr, step=0.1):
    """head boxes along the whole clip (cached): list of (t, [boxes])"""
    if src in _tl: return _tl[src]
    cp = '/home/user/footage/cache_heads/' + os.path.basename(src) + ('_hdr' if hdr else '') + '.json'
    if os.path.exists(cp):
        _tl[src] = [(t, [tuple(b) for b in bs]) for t, bs in json.load(open(cp))]; return _tl[src]
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    out = []
    for t in np.arange(0.0, d-0.05, step):
        im = FS.frame(src, t, 1080, 1920, native_vf(hdr, src))
        if im is not None: out.append((float(t), [tuple(float(x) for x in b) for b in FS.heads(im)]))
    os.makedirs(os.path.dirname(cp), exist_ok=True); json.dump(out, open(cp, 'w'))
    _tl[src] = out; return out

def grow(r, m=16): return (r[0]-m, r[1]-m, r[2]+m, r[3]+m)

def plan(vk, hk, fk):
    v = A1.VERS[vk]; F = FMT[fk]; R = rects(F)
    use(vk); h0, h1, _ = v['hooks'][hk]; gap = 0.15; ws = CUR['words']()
    hs = speech(h0, h1, ws); hl = sum(b-a for a, b in hs); bs = speech(*v['body'], ws); m = tmap(bs, hl+gap)
    hb = CUR['hook_bg'][hk]; parts = [('hook', hb[0], hb[1], hl+gap, hb[2])]
    for t0, t1, ps in CUR['segs']:
        d = m(t1)-m(t0); wsum = sum(p[2] for p in ps); acc = 0
        for k, (src, a, w, hdr) in enumerate(ps):
            dd = d-acc if k == len(ps)-1 else round(d*w/wsum, 3); acc += dd; parts.append(('body', src, a, dd, hdr))
    out = []
    for ph, src, a, d, hdr in parts:
        act = [grow(R['header']), grow(R['circle'])] + ([grow(R['hook'])] if ph == 'hook' else [grow(R['subs'])])
        tl = timeline(src, hdr); dur = tl[-1][0] if tl else a+d
        best = None
        rng = [0.0] if src == V5 else sorted(np.arange(-3.0, 3.01, 0.25), key=abs)     # v5 is an edited cut: never slide across its cuts
        for da in rng:
            a2 = a+da
            if a2 < 0 or a2+d > dur: continue
            boxes = [b for t, bs in tl if a2-0.05 <= t <= a2+d+0.05 for b in bs]
            s, oy, ov = FS.best_transform(boxes, act, F['H'], smax=1.2)
            key = (ov > 0, ov, s, abs(da))
            if best is None or key < best[0]: best = (key, a2, s, oy, ov)
            if ov == 0 and s <= 1.05: break
        _, a2, s, oy, ov = best
        out.append(dict(ph=ph, src=src, a=round(float(a2), 2), d=d, hdr=hdr, s=float(s), oy=int(oy), ov=float(ov)))
    return out

def build(vk, hk, fk):
    v = A1.VERS[vk]; F = FMT[fk]; W, H = F['W'], F['H']; R = rects(F)
    use(vk); h0, h1, hook_lines = v['hooks'][hk]; b0, b1 = v['body']; gap = 0.15; ws = CUR['words']()
    hs = speech(h0, h1, ws); bs = speech(b0, b1, ws); hl = sum(b-a for a, b in hs); body = sum(b-a for a, b in bs)
    m = tmap(bs, hl+gap); total = hl+gap+body+CTA
    tmp = f'{OUT}_{vk}{hk}_{fk}/'; os.makedirs(tmp, exist_ok=True)
    P = json.load(open(tmp+'plan.json')) if os.environ.get('REUSE_PLAN') and os.path.exists(tmp+'plan.json') else plan(vk, hk, fk)
    json.dump(P, open(tmp+'plan.json', 'w'), indent=1)
    def bg_graph(ins, f):
        def inp(*a): ins.extend(a); return ins.count('-i')-1
        lbl = []
        for k, p in enumerate(P + [dict(ph='cta', src=CTA_BG[0], a=CTA_BG[1], d=CTA, hdr=CTA_BG[2], s=1.0, oy=(1920-H)//2)]):
            i = inp('-ss', f"{p['a']}", '-t', f"{p['d']+0.2}", '-i', p['src'])
            sw, sh = int(1080*p['s'])//2*2, int(1920*p['s'])//2*2; ox = (sw-1080)//2
            blur = ',gblur=sigma=24,eq=brightness=-0.25' if p['ph'] == 'cta' else ''
            f.append(f"[{i}:v]{native_vf(p['hdr'], p['src'])},{cc(p['src'], p['a'], p['d'], p['hdr'])},setsar=1,fps=25,trim=duration={p['d']:.3f},setpts=PTS-STARTPTS,"
                     f"scale={sw}:{sh},crop={W}:{H}:{ox}:{min(p['oy'], sh-H)},setsar=1{blur}[s{k}]"); lbl.append(f's{k}')
        f.append(''.join(f'[{n}]' for n in lbl) + f'concat=n={len(lbl)}:v=1:a=0[bg]')
        return inp
    # 1) background-only pass for verification
    ins, f = [], []; bg_graph(ins, f)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[bg]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', tmp+'bg.mp4'], check=True)
    wm = [[w, round(m(a), 3), round(m(b), 3)] for w, a, b in ws if b0-0.01 <= a < b1]
    subs = A1.chunks(wm, hl+gap-0.01, 0.0)
    subs = fit2(subs, F['circ'][0]+F['circ'][2]+30, W-T.X0)
    for s_ in subs: s_['b'] = min(s_['b'], total-CTA-0.05)
    ovl = [(0, total-CTA, R['header']), (0, hl, R['hook']), (0, hl+gap+body, R['circle'])] + [(s_['a'], s_['b'], R['subs']) for s_ in subs]
    bad = FS.verify(tmp+'bg.mp4', ovl, total, W, H, step=0.1)
    json.dump(bad, open(tmp+'verify.json', 'w'))
    # 2) final render
    ins, f = [], []; inp = bg_graph(ins, f)
    cx, cy, dd = F['circ']; cd_ = f'{hl+gap+body:.3f}'
    i_r0 = inp('-i', REV); allseg = hs + [None] + bs; n = len(hs)+len(bs)
    circle_assets(dd, tmp+'mask.png', tmp+'ring.png')
    i_m = inp('-loop', '1', '-t', cd_, '-i', tmp+'mask.png'); i_r = inp('-loop', '1', '-t', cd_, '-i', tmp+'ring.png')
    f.append(f"[{i_r0}:v]scale=1080:1920,fps=25,split={n}" + ''.join(f'[rv{k}]' for k in range(n)) + f";[{i_r0}:a:0]asplit={n}" + ''.join(f'[ra{k}]' for k in range(n)))
    vl, al, k = [], [], 0
    for sg in allseg:
        if sg is None:
            f.append(f"color=black:s=1080x1920:r=25:d={gap}[gv];anullsrc=r=48000:cl=stereo,atrim=duration={gap}[ga]"); vl.append('[gv]'); al.append('[ga]'); continue
        a, b = sg
        f.append(f"[rv{k}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[cv{k}];[ra{k}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
                 f"afade=t=in:d=0.015,afade=t=out:st={b-a-0.02:.3f}:d=0.02[ca{k}]"); vl.append(f'[cv{k}]'); al.append(f'[ca{k}]'); k += 1
    f.append(''.join(vl) + f"concat=n={len(vl)}:v=1:a=0,{CUR['circ_cc']},{CUR['circ_crop']},scale={dd}:{dd},format=rgba[cv];"
             f"[{i_m}:v]format=gray,scale={dd}:{dd}[cm];[cv][cm]alphamerge,trim=duration={cd_}[circ]")
    f.append(''.join(al) + f"concat=n={len(al)}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo[vraw]")
    f.append(f"[bg][circ]overlay={cx}:{cy}:eof_action=pass[v1];[{i_r}:v]format=rgba[ring];[v1][ring]overlay={cx-8}:{cy-8}:eof_action=pass[v2]")
    REEL = bool(os.environ.get('REEL'))      # organic Reels version: no price header, soft logo end card, no 'write us' button
    if REEL:
        from PIL import Image as _I
        _I.new('RGBA', (W, H), (0, 0, 0, 0)).save(tmp+'header.png')
    else: A2.header_png(vk, F, tmp+'header.png')
    i_hd = inp('-loop', '1', '-t', f'{total-CTA+0.3:.2f}', '-i', tmp+'header.png')
    f.append(f"[{i_hd}:v]format=rgba,fade=out:st={total-CTA:.2f}:d=0.3:alpha=1[hd];[v2][hd]overlay=0:0:eof_action=pass[v3]")
    (hook_png_plain if os.environ.get('REEL') else A2.hook_png)(hook_lines, F, tmp+'hook.png'); i_k = inp('-loop', '1', '-t', f'{hl}', '-i', tmp+'hook.png')
    f.append(f"[{i_k}:v]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st={hl-0.25:.2f}:d=0.25:alpha=1[hk];[v3][hk]overlay=0:0:eof_action=pass[v4]")
    (reel_end_png if REEL else A1.cta_png)(v, F, tmp+'cta.png'); i_c = inp('-loop', '1', '-t', f'{CTA}', '-i', tmp+'cta.png')
    f.append(f"[{i_c}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,setpts=PTS+{total-CTA:.2f}/TB[ct];[v4][ct]overlay=0:0:eof_action=pass:enable='gte(t,{total-CTA:.2f})'[v5]")
    sp = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x330', '-r', '25', '-i', 'pipe:0', '-c:v', 'qtrle', tmp+'subs.mov'], stdin=subprocess.PIPE)
    S.XL, S.XR = cx+dd+30, W-T.X0
    for fr in S.frames(subs, total, 25, W, 330): sp.stdin.write(fr)
    S.XL = S.XR = None; sp.stdin.close(); assert sp.wait() == 0
    i_s = inp('-i', tmp+'subs.mov')
    f.append(f"[v5][{i_s}:v]overlay=0:{F['sub_y']}:eof_action=pass,fade=out:st={total-0.35:.2f}:d=0.35[vout]")
    f.append(f"[vraw]highpass=f=80,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,"
             f"loudnorm=I=-14:TP=-1.5,apad=whole_dur={total:.2f}[voice]")
    i_mu = inp('-ss', f'{MUSIC_IN}', '-t', f'{total}', '-i', MUSIC)
    # neutral piano bed, quiet: ~-31 LUFS under the voice (-14), a little louder only on the CTA end card
    f.append(f"[{i_mu}:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-31:TP=-6,"
             f"volume='if(gte(t,{total-CTA:.2f}),2.2,1)':eval=frame,afade=t=in:d=0.5,afade=t=out:st={total-1.5:.2f}:d=1.5[mus];"
             f"[voice][mus]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89[aout]")
    name = f'ES_Dec2026_Review-Valeriia_{vk}-{hk}_{fk}_{"v4" if vk == "A" else "v1"}.mp4' if not REEL else f'ES_Reel_Vidguk-Valeriia_{vk}_{fk}.mp4'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                        '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT+name], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    print('done', name, 'plan:', [(os.path.basename(p['src'])[:8], p['a'], p['s'], p['oy'], p['ov']) for p in P], 'VERIFY overlaps:', len(bad), bad[:6], flush=True)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    vk = sys.argv[1] if len(sys.argv) > 1 else 'A'
    for hk in A1.VERS[vk]['hooks']:
        for fk in FMT: build(vk, hk, fk)
