"""ES Trans renderer v2 — max quality.
16-bit decode -> float32 pipeline (denoise, grade, subpixel Lanczos camera moves, light sharpening, transitions)
-> ProRes 422 HQ 10-bit master + H.264 High 8-bit (dithered) upload file. No text, no music."""
import subprocess, sys, json, math, os
import numpy as np, cv2
sys.path.insert(0, '/home/user/footage/tools')

W, H, FPS = 1080, 1920, 25
IDX = {l.split()[0]: (l.split()[1], l.split()[2]) for l in open('/home/user/footage/index.txt')}
def src(i): d, f = IDX[i]; return f'/home/user/footage/raw/{d}/{f}'
def ease(t): return 4*t*t*t if t < .5 else 1-(-2*t+2)**3/2

TARGET = {'house': 0.45, 'out': 0.44, 'car': 0.27, 'door': 0.38, 'table': 0.46}
GAM = {'house': (0.85, 1.1), 'out': (0.8, 1.05), 'door': (0.8, 1.0), 'car': (0.62, 0.9), 'table': (0.9, 1.1)}
DN = {'car': 'hqdn3d=2.0:1.6:5:4', 'door': 'hqdn3d=1.4:1.2:4:3'}  # denoise before shadow lift
LUMA = np.array([0.0722, 0.7152, 0.2126], np.float32)  # BGR

def params(f, loc):
    y = f @ LUMA; ym = float(np.median(y))
    b, g, r = [float(f[..., i].mean()) for i in range(3)]
    lo, hi = GAM[loc]
    gam = float(np.clip(np.log(TARGET[loc])/np.log(max(ym, 0.03)), lo, hi))
    m = (b+g+r)/3
    wb = np.array([(m/b)**.5, (m/g)**.5, (m/r)**.5], np.float32)
    warm = np.array([0.965, 1.0, 1.03] if loc != 'car' else [0.95, 0.995, 1.045], np.float32)
    return gam, wb*warm

def grade(f, gp, contrast=0.18, sat=1.08):
    gam, wb = gp
    f = f*wb
    y = np.clip(f @ LUMA, 1e-4, 4)
    y2 = np.power(np.clip(y, 0, 1), gam)
    s = y2*y2*(3-2*y2)
    y3 = y2+(s-y2)*contrast
    knee = 0.85
    y3 = np.where(y3 > knee, knee+(1-np.exp(-(y3-knee)*4))*0.15/(1-np.exp(-0.6)), y3)
    f = f*(y3/y)[..., None]
    yy = (f @ LUMA)[..., None]
    ch = np.abs(f-yy).max(axis=2, keepdims=True)
    k = 1+(sat-1)*np.clip(1-ch*2.5, 0, 1)
    return yy+(f-yy)*k

def move(img, kind, p, amt):
    if kind == 'static': return img
    e = ease(p)*0.6+p*0.4
    s, dx, dy = {'in': (1+amt*e, 0, 0), 'out': (1+amt*(1-e), 0, 0),
                 'left': (1+amt, -W*amt/2*(2*e-1), 0), 'right': (1+amt, W*amt/2*(2*e-1), 0),
                 'up': (1+amt, 0, -H*amt/2*(2*e-1)), 'down': (1+amt, 0, H*amt/2*(2*e-1))}[kind]
    M = np.float32([[s, 0, (1-s)*W/2+dx], [0, s, (1-s)*H/2+dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)

def sharpen(img, a=0.28):
    return img + a*(img - cv2.GaussianBlur(img, (0, 0), 1.0))

y_, x_ = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((x_-W/2)/(W/2))**2+((y_-H/2)/(H/2))**2)/math.sqrt(2)
VIG = (1-0.2*np.clip(_r-0.35, 0, 1)**1.6)[..., None].astype(np.float32)
del y_, x_, _r

def scale_img(img, s):
    M = np.float32([[s, 0, (1-s)*W/2], [0, s, (1-s)*H/2]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def transition(a, b, kind, p):
    e = ease(p)
    if kind == 'dissolve': return a*(1-e)+b*e
    if kind == 'blur':
        sg = 0.1+9*math.sin(math.pi*p)
        return cv2.GaussianBlur(a, (0, 0), sg)*(1-e)+cv2.GaussianBlur(b, (0, 0), sg)*e
    if kind in ('push_left', 'push_up'):
        ax = 'x' if kind == 'push_left' else 'y'
        L = W if ax == 'x' else H
        off = e*L
        M1 = np.float32([[1, 0, -off], [0, 1, 0]]) if ax == 'x' else np.float32([[1, 0, 0], [0, 1, -off]])
        M2 = np.float32([[1, 0, L-off], [0, 1, 0]]) if ax == 'x' else np.float32([[1, 0, 0], [0, 1, L-off]])
        out = cv2.warpAffine(a, M1, (W, H), flags=cv2.INTER_LINEAR) + cv2.warpAffine(b, M2, (W, H), flags=cv2.INTER_LINEAR)
        k = int(1+60*math.sin(math.pi*p))
        return cv2.blur(out, (k, 1) if ax == 'x' else (1, k)) if k >= 3 else out
    if kind == 'zoom':
        sg = 0.1+6*math.sin(math.pi*p)
        a2 = cv2.GaussianBlur(scale_img(a, 1+0.35*e), (0, 0), sg); b2 = cv2.GaussianBlur(scale_img(b, 0.82+0.18*e), (0, 0), sg)
        return a2*(1-e)+b2*e
    if kind == 'flash':
        warm = np.array([0.91, 0.965, 1.0], np.float32)
        base = a if p < .5 else b
        w = math.sin(math.pi*p)**1.5*0.85
        return base*(1-w)+warm*w
    raise ValueError(kind)

def frames(s):
    n = int(round((s['b']-s['a'])*FPS))
    vf = f"{DN[s['loc']]+',' if s['loc'] in DN else ''}scale={W}:{H}:flags=lanczos+accurate_rnd+full_chroma_int"
    cmd = ['ffmpeg', '-v', 'error', '-ss', f"{s['a']:.3f}", '-i', src(s['clip']), '-frames:v', str(n),
           '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr48le', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    sz = W*H*3*2; last = None
    for i in range(n):
        buf = p.stdout.read(sz)
        if len(buf) < sz:
            f = last
        else:
            f = np.frombuffer(buf, np.uint16).reshape(H, W, 3).astype(np.float32)/65535
        last = f
        yield i, n, f
    p.stdout.close(); p.wait()

def render(name, shots, outdir='/home/user/footage/final2', T=0.4):
    os.makedirs(outdir, exist_ok=True)
    tn = int(round(T*FPS))
    mov, mp4 = f'{outdir}/{name}_master_prores.mov', f'{outdir}/{name}_video.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr48le', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-map', '0', '-vf', 'scale=out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv422p10le', '-c:v', 'prores_ks', '-profile:v', '3', '-vendor', 'apl0',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', mov,
        '-map', '0', '-sws_dither', 'ed', '-vf', 'scale=out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryslow', '-crf', '12',
        '-profile:v', 'high', '-tune', 'film', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', mp4], stdin=subprocess.PIPE)
    def out(img): enc.stdin.write((np.clip(img, 0, 1)*65535+0.5).astype(np.uint16).tobytes())
    tail, tr = None, None
    for k, s in enumerate(shots):
        last = k == len(shots)-1
        gp = None; buf = []
        # grade params from the middle frame of the shot (stable, no flicker)
        mid = None
        for i, n, f in frames({**s, 'a': s['a']+(s['b']-s['a'])/2, 'b': s['a']+(s['b']-s['a'])/2+0.08}):
            mid = f; break
        gp = params(mid, s['loc'])
        for i, n, f in frames(s):
            img = sharpen(grade(move(f, s.get('mv', 'in'), i/max(n-1, 1), s.get('amt', 0.07)), gp))*VIG
            if tail is not None and i < tn:
                out(transition(tail[i], img, tr, (i+1)/(tn+1)))
            elif not last and i >= n-tn:
                buf.append(img)
            else:
                if last and i >= n-8: img = img*((n-1-i)/8)
                out(img)
        tail, tr = buf, s.get('tr', 'dissolve')
    enc.stdin.close(); enc.wait()
    # live sound, crossfaded at every transition, loudness-normalised
    inputs, filt = [], []
    for k, s in enumerate(shots):
        inputs += ['-ss', f"{s['a']:.3f}", '-t', f"{s['b']-s['a']:.3f}", '-i', src(s['clip'])]
        filt.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo[a{k}]')
    cur = 'a0'
    for k in range(1, len(shots)):
        filt.append(f'[{cur}][a{k}]acrossfade=d={T}:c1=tri:c2=tri[x{k}]'); cur = f'x{k}'
    filt.append(f'[{cur}]loudnorm=I=-18:TP=-2:LRA=11[aout]')
    wav = f'{outdir}/{name}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[aout]', '-ar', '48000', '-c:a', 'pcm_s24le', wav], check=True)
    vd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout)
    af = f'afade=t=out:st={max(vd-0.5, 0):.2f}:d=0.5'
    for v, ac, ext in ((mov, ['-c:a', 'pcm_s24le'], 'MASTER_ProRes422HQ.mov'), (mp4, ['-c:a', 'aac', '-b:a', '320k'], 'META_upload_H264.mp4')):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af, *ac,
                        '-t', f'{vd:.3f}', '-movflags', '+faststart', f'{outdir}/{name}_{ext}'], check=True)
        os.remove(v)
    os.remove(wav)
    return vd

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1])); name = sys.argv[2]
    print(name, round(render(name, spec[name]), 2), flush=True)
