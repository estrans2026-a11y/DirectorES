"""ES TRANS — 05.12 comfort cut v2 (no text).
Owner notes v1: same light on all shots, natural; shot 2 without the hand, car darker;
phone clips only for 0:06 (road) and 0:14 (feet) + IMG_2831 for 0:09; the rest from the camera;
no shaky shots (measured with phase correlation); more interesting edit: 2 split screens + simple transitions.
Usage: python3 cut_0512_comfort_v2.py [out.mp4]
"""
import subprocess, glob, math, os, sys

SRC = '/home/user/footage/0512'
WORK = '/home/user/footage/cut0512v2'
MUSIC = '/home/user/footage/music/mixkit_132_Hazy-After-Hours.mp3'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{WORK}/ES-TRANS_0512_comfort_cut_v5.mp4'
os.makedirs(WORK, exist_ok=True)

BEAT = 60 / 123.0
DROP_TRACK = 16.370
FPS, W, H = 25, 1080, 1920
XF = 0.30
TARGET_Y, TARGET_SPREAD = 112, 150      # mean luma and 10-90 % spread (8-bit)
HDR = {'IMG_2827', 'IMG_2831'}
GAP = 8                                  # split-screen gap (black)

# piece: (clip, start, extra filter after crop) ; shot: ('one', piece) or ('vsplit'|'hsplit', pieceA, pieceB)
SHOTS = [
    (5, ('one', ('C378', 3.90, 'stab'))),                               # v4: steps onto the sill and sits down
    (2, ('one', ('C379', 0.05, 'dark'))),                               # v4: short — just seated in the car; car darker
    (4, ('one', ('IMG_2827', 3.00, ''))),                               # 0:06 road through windscreen (phone) -> after drop
    (4, ('hsplit', ('C382', 8.00, ''), ('C383', 3.00, ''))),            # split: reading / laptop wide (v4: bottom replaced)
    (3, ('one', ('IMG_2831', 0.40, 'win'))),                            # 0:09 window (owner's pick)
    (3, ('one', ('C386', 4.50, ''))),                                   # water (camera)
    (4, ('vsplit', ('C398', 2.00, ''), ('C395', 9.00, ''))),            # split: lipstick | mascara
    (3, ('one', ('IMG_7990', 0.30, ''))),                               # 0:14 feet, road ahead (phone)
    (6, ('one', ('C388', 2.90, 'stab'))),                               # v4: asleep, still (stabilised)
]
TRANS = ['fade', 'smoothleft', 'smoothup', 'fade', 'zoomin', 'slideleft', 'fade', 'fade']
FACE_X = {'C398': 0.55, 'C395': 0.52}
GMAX = {'IMG_2827': 1.55, 'IMG_7990': 1.75, 'IMG_2831': 1.5}   # dark cabins: allow a bit more lift    # horizontal face centre for the narrow split panels

def src(n): return glob.glob(f'{SRC}/*{n}*')[0]
def run(cmd): subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)

def stats(path, crop=None):
    vf = (f'{crop},' if crop else '') + 'scale=270:-2,signalstats,metadata=print:file=-'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    keys = ['YAVG', 'UAVG', 'VAVG', 'YLOW', 'YHIGH']; acc = {k: [] for k in keys}
    for l in r.splitlines():
        for k in keys:
            if f'signalstats.{k}=' in l: acc[k].append(float(l.split('=')[1]))
    return {k: sum(v) / len(v) for k, v in acc.items()}

TONEMAP = ('zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=203,format=gbrpf32le,'
           'zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,')

def piece(tag, p, dur, pw, ph):
    n, ss, mode = p
    base = f'{WORK}/base_{tag}_{n}.mp4'
    if n in FACE_X and pw < W:   # narrow panel: crop around the face
        cx = FACE_X[n]
        geo = f'scale=-2:{ph},crop={pw}:{ph}:(iw*{cx}-{pw}/2):0'
    else:
        geo = f'scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph}'
    vf = (TONEMAP if n in HDR else '') + f'{geo},fps={FPS},setsar=1'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, ss - XF / 2)), '-i', src(n), '-t', f'{dur:.3f}',
         '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', base])
    if 'stab' in mode:   # two-pass vidstab, light zoom to hide edges
        trf = base + '.trf'; st = base.replace('.mp4', '_st.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-vf', f'vidstabdetect=shakiness=6:accuracy=12:result={trf}', '-f', 'null', '-'])
        run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-vf', f'vidstabtransform=input={trf}:smoothing=30:optzoom=1:zoomspeed=0.2,unsharp=5:5:0.4',
             '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', st])
        base = st
    # --- natural matching grade ---
    s = stats(base, 'crop=iw*0.6:ih*0.35:iw*0.2:ih*0.1' if mode == 'win' else None)
    yn = max(0.05, min(0.95, (s['YAVG'] - 16) / 219)); tn = (TARGET_Y - 16) / 219
    gamma = max(0.8, min(GMAX.get(n, 1.35), math.log(yn) / math.log(tn)))
    spread = max(40, s['YHIGH'] - s['YLOW'])
    contrast = max(0.92, min(1.12, TARGET_SPREAD / spread))
    rm = max(-0.10, min(0.10, -(s['VAVG'] - 128) / 255 * 0.7)) + 0.015
    bm = max(-0.10, min(0.10, -(s['UAVG'] - 128) / 255 * 0.7)) - 0.015
    # owner picked look A (clean natural): exposure + white-balance match, then a very light common look
    look = f'eq=gamma={gamma:.3f},colorbalance=rm={rm-0.015+0.01:.3f}:bm={bm+0.015-0.01:.3f},eq=contrast=1.04:saturation=1.03'
    if 'dark' in mode:   # darker, cleaner black car body; keep midtones (face) natural
        look += ",curves=all='0/0 0.15/0.09 0.35/0.31 0.6/0.59 1/0.98'"
    if 'win' in mode:    # keep the cabin black, lift only the street a little
        look += ",curves=all='0/0 0.1/0.06 0.5/0.55 1/1'"
    g = base.replace('base_', 'grade_')
    run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-vf', look, '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', g])
    # --- fine trim: shift chroma means to the common reference, nudge exposure (exact, gentle) ---
    REF_U, REF_V = 126.0, 128.8
    ty = 47 if 'win' in mode else (96 if n.startswith('IMG') else 105)
    s2 = stats(g, 'crop=iw*0.6:ih*0.35:iw*0.2:ih*0.1' if 'win' in mode else None)
    du = max(-5, min(5, REF_U - s2['UAVG'])); dv = max(-5, min(5, REF_V - s2['VAVG']))
    y2 = max(0.05, (s2['YAVG'] - 16) / 219); g2 = max(0.85, min(1.25, math.log(y2) / math.log((ty - 16) / 219))) if 'win' not in mode else 1.0
    g3 = g.replace('.mp4', '_t.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', g, '-vf', f'lutyuv=u=val+{du:.2f}:v=val+{dv:.2f},eq=gamma={g2:.3f}',
         '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', g3])
    print(f'   trim {n}: du={du:+.1f} dv={dv:+.1f} gamma2={g2:.2f}')
    g = g3
    print(f'{tag} {n:9s} Y={s["YAVG"]:.0f} lo/hi={s["YLOW"]:.0f}/{s["YHIGH"]:.0f} gamma={gamma:.2f} contrast={contrast:.2f} rm={rm:.3f} bm={bm:.3f}')
    return g

shots = []
for i, (beats, spec) in enumerate(SHOTS):
    dur = beats * BEAT + XF
    kind = spec[0]
    if kind == 'one':
        shots.append(piece(f'{i:02d}', spec[1], dur, W, H)); continue
    a, b = spec[1], spec[2]
    out = f'{WORK}/shot_{i:02d}_{kind}.mp4'
    if kind == 'hsplit':   # top / bottom; bottom slides up in after 0.25 s
        hh = (H - GAP) // 2
        ga = piece(f'{i:02d}a', a, dur, W, hh); gb = piece(f'{i:02d}b', b, dur, W, H - GAP - hh)
        fc = (f'color=black:s={W}x{H}:r={FPS}:d={dur:.3f}[bg];'
              f'[bg][0:v]overlay=x=0:y=0[t];'
              f"[t][1:v]overlay=x=0:y='if(lt(t,0.25),{H},max({hh + GAP},{H}-({H}-{hh + GAP})*(t-0.25)/0.35))'[v]")
    else:                  # left | right; right slides in from the right after 0.25 s
        ww = (W - GAP) // 2
        ga = piece(f'{i:02d}a', a, dur, ww, H); gb = piece(f'{i:02d}b', b, dur, W - GAP - ww, H)
        fc = (f'color=black:s={W}x{H}:r={FPS}:d={dur:.3f}[bg];'
              f'[bg][0:v]overlay=x=0:y=0[t];'
              f"[t][1:v]overlay=y=0:x='if(lt(t,0.25),{W},max({ww + GAP},{W}-({W}-{ww + GAP})*(t-0.25)/0.35))'[v]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', ga, '-i', gb, '-filter_complex', fc, '-map', '[v]', '-t', f'{dur:.3f}',
         '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out])
    shots.append(out)

inputs = sum((['-i', s] for s in shots), [])
fc = []; prev = '0:v'; t_acc = 0.0
for k in range(1, len(shots)):
    t_acc += SHOTS[k - 1][0] * BEAT
    fc.append(f'[{prev}][{k}:v]xfade=transition={TRANS[k-1]}:duration={XF}:offset={t_acc:.3f}[v{k}]'); prev = f'v{k}'
total = sum(s[0] for s in SHOTS) * BEAT
fc.append(f'[{prev}]trim={XF/2:.3f}:{XF/2 + total:.3f},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.25,fade=t=out:st={total-0.6:.3f}:d=0.6,format=yuv420p[v]')
drop_out = (SHOTS[0][0] + SHOTS[1][0]) * BEAT
moff = DROP_TRACK - drop_out
fc.append(f'[{len(shots)}:a]atrim={moff:.3f}:{moff+total:.3f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3,'
          f'afade=t=out:st={total-1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
run(['ffmpeg', '-v', 'error', '-y', *inputs, '-i', MUSIC, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
     '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT])
print('OUT', OUT, f'{total:.2f}s', 'music offset', f'{moff:.3f}')
