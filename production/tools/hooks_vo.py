"""Voice hooks H2–H6: cut chosen takes from the phone recording, clean + match timbre/level to the main VO,
replace the first phrase(s) of the VO; the rest of the voice keeps its timing (video master unchanged).
Writes vo_<V>_<H>_n.wav and captions_<V>_<H>.json (hook_end + captions after the hook)."""
import json, subprocess, numpy as np
SR = 48000; D = '/home/user/footage/vo'
REC = f'{D}/hooks/rec134.wav'
TAKES = {  # chosen takes (rough windows; trimmed by energy)
 'V1A': {'H2_dlia-mam': (7.2, 12.2), 'H3_bez-stresu': (12.5, 17.6), 'H4_avtobus': (23.5, 27.6), 'H5_z-dorohy': (33.0, 37.9), 'H6_znaiomo': (38.9, 43.2)},
 'V2B': {'H2_tato-chekaie': (46.9, 50.9), 'H3_do-rizdva': (51.2, 55.5), 'H4_avtobusom': (61.5, 64.8), 'H5_mam-tato': (65.2, 68.2), 'H6_dlia-mam': (80.0, 85.1)},
}
SLOT_NEXT = {'V1A': 'Як довезти', 'V2B': 'Цього разу'}       # first caption that stays after the hook

def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
def save(p, a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', p], input=a.astype(np.float32).tobytes(), check=True)
def ff(inp, af, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-af', af, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s24le', out], check=True)

def band_gains(ref, x):
    """1/3-octave long-term spectrum difference ref/x on voiced frames, limited to ±6 dB"""
    def spec(a):
        n = 4096; fr = a[:len(a)//n*n].reshape(-1, n)
        e = np.sqrt((fr**2).mean(1)); fr = fr[e > np.percentile(e, 60)]
        return np.mean(np.abs(np.fft.rfft(fr*np.hanning(n), axis=1))**2, 0)
    f = np.fft.rfftfreq(4096, 1/SR); R, X = spec(ref), spec(x)
    cs = [100*2**(i/3) for i in range(0, 22)]
    out = []
    for c in cs:
        m = (f >= c/2**(1/6)) & (f < c*2**(1/6))
        g = 10*np.log10(R[m].mean()/X[m].mean()) if m.any() else 0
        out.append((c, g))
    g = np.array([v for _, v in out]); g -= np.median(g); g = np.clip(g, -6, 6)
    g = np.convolve(g, [0.25, 0.5, 0.25], 'same')
    return [(c, float(v)) for (c, _), v in zip(out, g)]

rec = load(REC)
for v, takes in TAKES.items():
    vo = load(f'{D}/vo_{v}.wav')                    # cleaned main VO on the video timeline
    C = json.load(open(f'{D}/captions_{v}.json'))
    nxt = [c for c in C['caps'] if c[2].startswith(SLOT_NEXT[v])][0]
    slot_end = nxt[0]-0.05
    ref = vo[int(0.3*SR):int(slot_end*SR)]
    for h, (s, e) in takes.items():
        seg = rec[int(s*SR):int(e*SR)]
        env = np.sqrt(np.convolve(seg**2, np.ones(960)/960, 'same')); thr = max(env.max()*0.06, 0.004)
        idx = np.where(env > thr)[0]; seg = seg[max(0, idx[0]-int(0.06*SR)):idx[-1]+int(0.12*SR)]
        raw = f'{D}/hooks/{v}_{h}_raw.wav'; save(raw, seg)
        cl = f'{D}/hooks/{v}_{h}_clean.wav'
        ff(raw, 'highpass=f=80,adeclip,afftdn=nf=-40:nr=8,deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2', cl)
        x = load(cl)
        eq = ','.join(f'equalizer=f={c:.0f}:t=q:w=1.4:g={g:.1f}' for c, g in band_gains(ref, x) if abs(g) > 0.5)
        eqf = f'{D}/hooks/{v}_{h}_eq.wav'; ff(cl, eq or 'anull', eqf); x = load(eqf)
        # level match (voiced RMS)
        def vrms(a):
            n = 960; fr = a[:len(a)//n*n].reshape(-1, n); e = np.sqrt((fr**2).mean(1)); return np.sqrt(np.mean(e[e > np.percentile(e, 50)]**2))
        x *= vrms(ref)/max(vrms(x), 1e-6)
        avail = slot_end-0.25-0.2
        k = len(x)/SR/avail
        if k > 1.0:
            k = min(k, 1.1)
            x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.4f}', '-f', 'f32le', '-'],
                                             input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).copy()
        tl = vo.copy(); cut = int(slot_end*SR); tl[:cut] = 0
        st = int(0.25*SR); end = min(st+len(x), cut); tl[st:end] += x[:end-st]
        if st+len(x) > cut: print('  WARNING hook overruns slot', v, h, (st+len(x))/SR-slot_end)
        hook_end = round(min(st+len(x), cut)/SR, 2)
        out = f'{D}/vo_{v}_{h}.wav'; save(out, tl)
        ff(out, 'loudnorm=I=-16:TP=-2:LRA=7', f'{D}/vo_{v}_{h}_n.wav')
        caps = [c for c in C['caps'] if c[0] >= nxt[0]-0.01]
        json.dump(dict(caps=caps, hook_end=max(hook_end, 1.75), total=C['total'], outro_voice=C['outro_voice']),
                  open(f'{D}/captions_{v}_{h}.json', 'w'), ensure_ascii=False, indent=1)
        print(v, h, 'hook len %.2f s' % (len(x)/SR), 'tempo %.2f' % max(k, 1), 'slot %.2f' % slot_end, 'hook_end', hook_end, flush=True)
