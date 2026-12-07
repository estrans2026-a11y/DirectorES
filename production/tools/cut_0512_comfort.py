"""ES TRANS — 05.12 comfort cut (no text): footage + music + transitions.
Order: entering the car first, then comfort moments. Cuts on the beat of
Mixkit #132 "Hazy After Hours" (123 BPM); the drop lands on the closed door.
Per-shot exposure / white-balance normalisation + one natural warm look.
HDR (HLG) iPhone clips are tone-mapped to SDR Rec.709.
Usage: python3 cut_0512_comfort.py [out.mp4]
"""
import subprocess, glob, math, os, sys

SRC = '/home/user/footage/0512'
WORK = '/home/user/footage/cut0512'
MUSIC = '/home/user/footage/music/mixkit_132_Hazy-After-Hours.mp3'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{WORK}/ES-TRANS_0512_comfort_cut_v1.mp4'
os.makedirs(WORK, exist_ok=True)

BEAT = 60 / 123.0
DROP_TRACK = 16.370          # drop in the track
FPS = 25
W, H = 1080, 1920
TARGET_Y = 108               # mean luma target (8-bit)

# (clip, source start s, beats, note)
SHOTS = [
    ('C378', 2.30, 6, 'walks to the V-Class and steps in'),
    ('C380', 2.70, 4, 'seated, hand closes the door  -> drop'),
    ('IMG_2827', 3.00, 4, 'road through the windscreen (moving)'),
    ('C382', 8.00, 3, 'reading under the plaid'),
    ('IMG_2829', 2.00, 3, 'water bottle, bus passing the window'),
    ('C384', 3.00, 3, 'laptop, close'),
    ('IMG_7994', 0.30, 3, 'drinking water'),
    ('C398', 1.00, 3, 'lipstick'),
    ('IMG_7990', 0.40, 3, 'feet up, road ahead'),
    ('C390', 2.00, 6, 'asleep with the pillow  -> end'),
]
XF = 0.30                    # crossfade length
TRANS = ['fade', 'smoothleft', 'fade', 'fade', 'fade', 'fade', 'fade', 'fade', 'fade']
HDR = {'IMG_2827', 'IMG_2829'}

def src(n):
    return glob.glob(f'{SRC}/*{n}*')[0]

def run(cmd):
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)

def stats(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf',
                        'scale=270:-2,signalstats,metadata=print:file=-', '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    acc = {'YAVG': [], 'UAVG': [], 'VAVG': []}
    for l in r.splitlines():
        for k in acc:
            if f'signalstats.{k}=' in l:
                acc[k].append(float(l.split('=')[1]))
    return {k: sum(v) / len(v) for k, v in acc.items()}

TONEMAP = ('zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=203,format=gbrpf32le,'
           'zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,')

# 1) base clips: trimmed, tone-mapped, scaled, 25 fps (with XF/2 handles each side)
bases = []
for i, (n, ss, beats, _) in enumerate(SHOTS):
    dur = beats * BEAT + XF
    b = f'{WORK}/base_{i:02d}_{n}.mp4'
    vf = (TONEMAP if n in HDR else '') + f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, ss - XF / 2)), '-i', src(n), '-t', f'{dur:.3f}',
         '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', b])
    bases.append(b)

# 2) per-shot normalisation + common natural look
graded = []
for i, b in enumerate(bases):
    s = stats(b)
    yn = max(0.05, min(0.95, (s['YAVG'] - 16) / 219)); tn = (TARGET_Y - 16) / 219
    gamma = max(0.75, min(1.6, math.log(yn) / math.log(tn)))
    # partial grey-world white balance (40 %), keeps skin warmth
    rm = max(-0.12, min(0.12, -(s['VAVG'] - 128) / 255 * 0.4)) + 0.02
    bm = max(-0.12, min(0.12, -(s['UAVG'] - 128) / 255 * 0.4)) - 0.02
    look = (f'eq=gamma={gamma:.3f}:contrast=1.06:saturation=1.05,'
            f'colorbalance=rm={rm:.3f}:bm={bm:.3f}:rh=0.01:bh=-0.01,'
            "curves=all='0/0.015 0.25/0.23 0.5/0.5 0.75/0.77 1/0.985'")
    g = b.replace('base_', 'grade_')
    run(['ffmpeg', '-v', 'error', '-y', '-i', b, '-vf', look, '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', g])
    graded.append(g)
    print(f'{os.path.basename(b)}  Y={s["YAVG"]:.0f} U={s["UAVG"]:.0f} V={s["VAVG"]:.0f}  gamma={gamma:.2f} rm={rm:.3f} bm={bm:.3f}')

# 3) xfade chain: cut k happens at sum(beats[:k])*BEAT on the output timeline
inputs = sum((['-i', g] for g in graded), [])
fc = []
prev = '0:v'; t_acc = 0.0
clip_len = [SHOTS[i][2] * BEAT + XF for i in range(len(SHOTS))]
for k in range(1, len(graded)):
    t_acc += SHOTS[k - 1][2] * BEAT
    off = t_acc - XF / 2 + (XF / 2 if k == 1 else 0) * 0
    off = t_acc - XF / 2
    lab = f'v{k}'
    fc.append(f'[{prev}][{k}:v]xfade=transition={TRANS[k-1]}:duration={XF}:offset={off + XF/2:.3f}[{lab}]')
    prev = lab
total = sum(s[2] for s in SHOTS) * BEAT
fc.append(f'[{prev}]trim={XF/2:.3f}:{XF/2 + total:.3f},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.25,fade=t=out:st={total-0.6:.3f}:d=0.6,format=yuv420p[v]')
drop_out = SHOTS[0][2] * BEAT + SHOTS[1][2] * BEAT
moff = DROP_TRACK - drop_out
fc.append(f'[{len(graded)}:a]atrim={moff:.3f}:{moff+total:.3f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3,'
          f'afade=t=out:st={total-1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
run(['ffmpeg', '-v', 'error', '-y', *inputs, '-i', MUSIC, '-filter_complex', ';'.join(fc),
     '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-profile:v', 'high',
     '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT])
print('OUT', OUT, f'{total:.2f}s', 'music offset', f'{moff:.3f}')
