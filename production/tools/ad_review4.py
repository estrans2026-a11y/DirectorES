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
CTA_BG = (PH+'IMG_7990.mov', 0.3, False)

_sil = None
def silences():
    """pauses in Valeriia's recording (audio level < -35 dB for >= 0.12 s)"""
    global _sil
    if _sil is None:
        r = subprocess.run(['ffmpeg', '-v', 'info', '-i', REV, '-vn', '-af', 'highpass=f=100,silencedetect=n=-35dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
        import re
        st = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', r)]; en = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', r)]
        _sil = list(zip(st, en))
    return _sil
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
    return [s for s in segs if s[1]-s[0] > 0.05]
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
            cand = [k for k in range(1, len(tk)) if nl(tk[:k]) <= 2]
            com = [k for k in cand if tk[k-1][0].endswith(',')]
            k = max(com) if com else max(cand)
            first = dict(tokens=tk[:k], a=c['a'], b=round(tk[k][1]-0.06, 2))
            rest = dict(tokens=[(tk[k][0][0].upper()+tk[k][0][1:] if False else tk[k][0], tk[k][1])]+tk[k+1:], a=round(tk[k][1]-0.05, 2), b=c['b'])
            out.append(first); todo.insert(0, rest)
    return out
_cc = {}
def cc(src, a, d, hdr):
    k = (src, round(a, 2), round(d, 2))
    if k not in _cc: _cc[k] = N.vf(N.analyse(src, a, d, HLG if hdr else ''))
    return _cc[k]

def native_vf(hdr): return (HLG if hdr else '') + 'scale=1080:1920:flags=lanczos'

_tl = {}
def timeline(src, hdr, step=0.1):
    """head boxes along the whole clip (cached): list of (t, [boxes])"""
    if src in _tl: return _tl[src]
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    out = []
    for t in np.arange(0.0, d-0.05, step):
        im = FS.frame(src, t, 1080, 1920, native_vf(hdr))
        if im is not None: out.append((t, FS.heads(im)))
    _tl[src] = out; return out

def grow(r, m=16): return (r[0]-m, r[1]-m, r[2]+m, r[3]+m)

def plan(vk, hk, fk):
    v = A1.VERS[vk]; F = FMT[fk]; R = rects(F)
    h0, h1, _ = v['hooks'][hk]; gap = 0.15; ws = A1.words()
    hs = speech(h0, h1, ws); hl = sum(b-a for a, b in hs); bs = speech(*v['body'], ws); m = tmap(bs, hl+gap)
    parts = [('hook', HOOK_BG[0], HOOK_BG[1], hl+gap, HOOK_BG[2])]
    for t0, t1, ps in SEGS:
        d = m(t1)-m(t0); wsum = sum(p[2] for p in ps); acc = 0
        for k, (src, a, w, hdr) in enumerate(ps):
            dd = d-acc if k == len(ps)-1 else round(d*w/wsum, 3); acc += dd; parts.append(('body', src, a, dd, hdr))
    out = []
    for ph, src, a, d, hdr in parts:
        act = [grow(R['header']), grow(R['circle'])] + ([grow(R['hook'])] if ph == 'hook' else [grow(R['subs'])])
        tl = timeline(src, hdr); dur = tl[-1][0] if tl else a+d
        best = None
        for da in sorted(np.arange(-3.0, 3.01, 0.25), key=abs):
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
    h0, h1, hook_lines = v['hooks'][hk]; b0, b1 = v['body']; gap = 0.15; ws = A1.words()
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
            f.append(f"[{i}:v]{native_vf(p['hdr'])},{cc(p['src'], p['a'], p['d'], p['hdr'])},setsar=1,fps=25,trim=duration={p['d']:.3f},setpts=PTS-STARTPTS,"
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
    A1.circle_assets(dd, tmp+'mask.png', tmp+'ring.png')
    i_m = inp('-loop', '1', '-t', cd_, '-i', tmp+'mask.png'); i_r = inp('-loop', '1', '-t', cd_, '-i', tmp+'ring.png')
    f.append(f"[{i_r0}:v]fps=25,split={n}" + ''.join(f'[rv{k}]' for k in range(n)) + f";[{i_r0}:a]asplit={n}" + ''.join(f'[ra{k}]' for k in range(n)))
    vl, al, k = [], [], 0
    for sg in allseg:
        if sg is None:
            f.append(f"color=black:s=1080x1920:r=25:d={gap}[gv];anullsrc=r=48000:cl=stereo,atrim=duration={gap}[ga]"); vl.append('[gv]'); al.append('[ga]'); continue
        a, b = sg
        f.append(f"[rv{k}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[cv{k}];[ra{k}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
                 f"afade=t=in:d=0.015,afade=t=out:st={b-a-0.02:.3f}:d=0.02[ca{k}]"); vl.append(f'[cv{k}]'); al.append(f'[ca{k}]'); k += 1
    f.append(''.join(vl) + f"concat=n={len(vl)}:v=1:a=0,{CIRC_CC},crop=700:700:190:550,scale={dd}:{dd},format=rgba[cv];"
             f"[{i_m}:v]format=gray,scale={dd}:{dd}[cm];[cv][cm]alphamerge,trim=duration={cd_}[circ]")
    f.append(''.join(al) + f"concat=n={len(al)}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo[vraw]")
    f.append(f"[bg][circ]overlay={cx}:{cy}:eof_action=pass[v1];[{i_r}:v]format=rgba[ring];[v1][ring]overlay={cx-8}:{cy-8}:eof_action=pass[v2]")
    A2.header_png(vk, F, tmp+'header.png'); i_hd = inp('-loop', '1', '-t', f'{total-CTA+0.3:.2f}', '-i', tmp+'header.png')
    f.append(f"[{i_hd}:v]format=rgba,fade=out:st={total-CTA:.2f}:d=0.3:alpha=1[hd];[v2][hd]overlay=0:0:eof_action=pass[v3]")
    A2.hook_png(hook_lines, F, tmp+'hook.png'); i_k = inp('-loop', '1', '-t', f'{hl}', '-i', tmp+'hook.png')
    f.append(f"[{i_k}:v]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st={hl-0.25:.2f}:d=0.25:alpha=1[hk];[v3][hk]overlay=0:0:eof_action=pass[v4]")
    A1.cta_png(v, F, tmp+'cta.png'); i_c = inp('-loop', '1', '-t', f'{CTA}', '-i', tmp+'cta.png')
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
    name = f'ES_Dec2026_Review-Valeriia_{vk}-{hk}_{fk}_v4.mp4'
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
