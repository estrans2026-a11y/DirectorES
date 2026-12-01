"""Different licensed (Mixkit) track per creative. MUSIC version + VO bed per hook."""
import subprocess, numpy as np, json, glob, os, sys
SR = 48000
M = '/home/user/footage/music/'
F = '/home/user/footage/final10/'
PLAN = {
 'V1A': dict(prefix='ES_Dec2026_V1A_Story-valizy', src='/home/user/footage/final9/ES_Dec2026_V1A_Story-valizy_{}_9x16.mp4', dur=23.56, key=11.2,
             vo_dur=27.62, vo_key=13.2,
             hooks={'H1_do-aeroportu': '866', 'H2_dlia-mam': '867', 'H3_bez-stresu': '916', 'H4_avtobus': '944', 'H5_z-dorohy': '862', 'H6_znaiomo': '1005'}),
 'V2B': dict(prefix='ES_Dec2026_V2B_Tato-chekaie', src='/home/user/footage/final8/ES_Dec2026_V2B_Tato-chekaie_{}_9x16.mp4', dur=21.04, key=12.0,
             vo_dur=23.12, vo_key=12.6,
             hooks={'H1_znaiomo': '985', 'H2_tato-chekaie': '1106', 'H3_do-rizdva': '505', 'H4_avtobusom': '691', 'H5_mam-tato': '93', 'H6_dlia-mam': '926'}),
}
def track(i): return glob.glob(f'{M}mixkit_{i}_*.mp3')[0]
def load(p, ss=0, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
def best_offset(p, dur, key):
    x = load(p); sec = len(x)//SR
    L = np.array([20*np.log10(np.sqrt(np.mean(x[i*SR:(i+1)*SR]**2))+1e-9) for i in range(sec)])
    best = None
    for off in range(0, max(1, sec-int(dur)-1)):
        seg = L[off:off+int(dur)]
        if len(seg) < int(dur) or seg[:2].mean() < -35 or seg.min() < -40: continue
        score = seg[int(key):int(key)+5].mean()-seg[:int(key)].mean()
        if best is None or score > best[0]: best = (score, off)
    return best[1] if best else 0
def wav(path, a, ch=1):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', str(ch), '-c:a', 'pcm_s24le', path], input=a.astype(np.float32).tobytes(), check=True)
log = {}
for v, P in PLAN.items():
    for h, tid in P['hooks'].items():
        pv = f'/home/user/footage/vo/vo_{v}_{h}_n.wav'
        vo = load(pv if os.path.exists(pv) else f'/home/user/footage/vo/vo_{v}_n.wav')
        tp = track(tid)
        # MUSIC version
        off = best_offset(tp, P['dur'], P['key']); d = P['dur']; k = P['key']
        tmp = f'/home/user/footage/vo/m_{v}_{h}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(off), '-t', f'{d:.2f}', '-i', tp, '-af',
                        f"aformat=channel_layouts=stereo,volume='if(lt(t,{k}),0.8,0.8+0.2*min((t-{k})/1.2,1))':eval=frame,afade=t=in:d=0.4,afade=t=out:st={d-1.6:.2f}:d=1.6,"
                        f"loudnorm=I=-14:TP=-1.5:LRA=9,apad", '-t', f'{d:.3f}', '-ar', str(SR), '-c:a', 'pcm_s24le', tmp], check=True)
        out = f"{F}{P['prefix']}_{h}_MUSIC_9x16.mp4"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P['src'].format(h), '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                        '-shortest', '-movflags', '+faststart', out], check=True)
        # VO bed (same track) with ducking
        voff = best_offset(tp, P['vo_dur'], P['vo_key']); n = int(P['vo_dur']*SR)
        vv = np.pad(vo, (0, max(0, n-len(vo))))[:n]; mu = load(tp, voff, P['vo_dur']); mu = np.pad(mu, (0, max(0, n-len(mu))))[:n]
        mu = mu/ (np.sqrt(np.mean(mu**2))+1e-9) * 0.12                 # equalise beds across tracks
        win = int(0.05*SR); env = np.sqrt(np.convolve(vv**2, np.ones(win)/win, 'same')); act = (env > 0.01).astype(np.float32)
        g = np.empty(n, np.float32); y = 0.0; ka = np.exp(-64/(0.04*SR)); kr = np.exp(-64/(0.4*SR))
        for i in range(0, n, 64):
            tg = act[i]; y = tg+(y-tg)*(ka if tg > y else kr); g[i:i+64] = y
        ramp = np.ones(n, np.float32); a0 = int(0.4*SR); ramp[:a0] = np.linspace(0, 1, a0); b0 = int(1.6*SR); ramp[-b0:] *= np.linspace(1, 0, b0)
        pre = f'/home/user/footage/vo/vomix_{v}_{h}_pre.wav'; wav(pre, vv+mu*(1.6-1.05*g)*ramp)
        mix = f'/home/user/footage/vo/vomix_{v}_{h}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=8,apad', '-t', f"{P['vo_dur']:.3f}", '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_s24le', mix], check=True)
        vout = f"{F}{P['prefix']}_{h}_VO_9x16.mp4"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f"{F}_vo_video/{P['prefix']}_{h}_VO_9x16.mp4", '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                        '-shortest', '-movflags', '+faststart', vout], check=True)
        log[f'{v}_{h}'] = dict(track=os.path.basename(tp), music_offset_s=off, vo_bed_offset_s=voff)
        print(v, h, os.path.basename(tp), off, voff, flush=True)
json.dump(log, open('/home/user/footage/vo/music_plan.json', 'w'), indent=1)
