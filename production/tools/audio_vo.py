"""Voice-over + music: clean the chosen take, tighten pauses to fit the cut, build captions word-for-word,
mix music beds. Outputs per video: vo_<V>.wav (voice on video timeline), music_<V>.wav, mix_vo_<V>.wav, captions_<V>.json"""
import json, subprocess, numpy as np, re, sys, os
SR = 48000
D = '/home/user/footage/vo'
T = json.load(open(f'{D}/transcripts.json'))
CFG = {
 'V1A': dict(take='C371', total=23.56, outro=20.42, hook_end=1.8, music='/home/user/footage/music/mixkit_866_Christmas-Stars.mp3', moff=21, swell=11.0),
 'V2B': dict(take='C372', total=21.04, outro=18.8, hook_end=1.8, music='/home/user/footage/music/mixkit_985_Christmas-Lullaby.mp3', moff=82, swell=12.0),
}
FIX = {'довести': 'довезти', 'Єстранс.': 'ES Trans.', 'Єстранс': 'ES Trans', 'кріслах?': 'кріслах,'}

def load(path, ss=None, t=None):
    cmd = ['ffmpeg', '-v', 'error']
    if ss is not None: cmd += ['-ss', str(ss)]
    if t is not None: cmd += ['-t', str(t)]
    cmd += ['-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()

def save(path, a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', path], input=a.astype(np.float32).tobytes(), check=True)

def clean(take):
    out = f'{D}/{take}_clean.wav'
    af = 'highpass=f=80,adeclip,afftdn=nf=-32:nr=10,deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,alimiter=limit=0.89'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/raw/{take}.wav', '-af', af, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s24le', out], check=True)
    return load(out)

def words_of(take):
    W = []
    for s in T[take]:
        for w, a, b, p in s['words']:
            w = w.strip()
            if w.startswith("'") and W:        # whisper splits сім'я -> сім + 'я
                W[-1][0] += w; W[-1][2] = b; continue
            W.append([w, a, b])
    return W

def build(v):
    c = CFG[v]; voice = clean(c['take']); W = words_of(c['take'])
    # phrases = words separated by gaps > 0.3 s
    ph = [[W[0]]]
    for w in W[1:]:
        (ph.append([w]) if w[1]-ph[-1][-1][2] > 0.3 else ph[-1].append(w))
    pieces = []; t = 0.3
    for i, p in enumerate(ph):
        a0, a1 = p[0][1]-0.08, p[-1][2]+0.12
        seg = voice[int(a0*SR):int(a1*SR)]
        pieces.append((t, seg, [(w[0], w[1]-a0+t, w[2]-a0+t) for w in p]))
        gap = 0.36 if p[-1][0][-1] in '.?!' else 0.22
        t += len(seg)/SR + gap
    length = t
    k = 1.04                                   # barely noticeable; the video is lengthened instead
    total = length/k + 0.5
    c['total'] = round(total, 2)
    tl = np.zeros(int(total*SR)+SR, np.float32); words = []
    for st, seg, ws in pieces:
        if k > 1.0:
            seg = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.4f}', '-f', 'f32le', '-'],
                                               input=seg.tobytes(), capture_output=True).stdout, np.float32)
        s0 = int(st/k*SR); tl[s0:s0+len(seg)] += seg[:max(0, len(tl)-s0)]
        words += [(w, a/k, b/k) for w, a, b in ws]
    tl = tl[:int(c['total']*SR)]
    fade = int(0.02*SR); tl[-fade:] *= np.linspace(1, 0, fade)
    save(f'{D}/vo_{v}.wav', tl)
    # captions: word-for-word chunks
    words = [(FIX.get(w, w), a, b) for w, a, b in words]
    words = [(w[0].lower() if i and words[i-1][0][-1] == ',' and w[0] in ('У', 'А', 'І') else w[0], w[1], w[2]) for i, w in enumerate(words)]
    # chunks = sentences; long sentences split at a comma (or near the middle)
    chunks = []; cur = []
    for w in words:
        cur.append(w)
        if w[0][-1] in '.?!': chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for ch in chunks:
        while len(' '.join(x[0] for x in ch)) > 44:
            cuts = [i for i, x in enumerate(ch[:-1]) if x[0].endswith(',')]
            i = min(cuts, key=lambda i: abs(i-len(ch)/2)) if cuts else len(ch)//2-1
            out.append(ch[:i+1]); ch = ch[i+1:]
        out.append(ch)
    chunks = out
    es = [w for w in words if w[0].startswith('ES')]
    c['outro_voice'] = es[0][1] if es else None
    caps = []
    for i, ch in enumerate(chunks):
        a = ch[0][1]; b = chunks[i+1][0][1]-0.05 if i+1 < len(chunks) else ch[-1][2]+0.4
        if c['outro_voice'] and a >= c['outro_voice']-0.1: continue   # outro shows logo + CTA
        a = max(a, c['hook_end']+0.05)
        if c['outro_voice']: b = min(b, c['outro_voice']-0.15)
        if b-a < 0.5: b = a+0.5
        caps.append((round(a, 2), round(b, 2), ' '.join(x[0] for x in ch)))
    json.dump(dict(caps=caps, total=c['total'], outro_voice=c['outro_voice']), open(f'{D}/captions_{v}.json', 'w'), ensure_ascii=False, indent=1)
    # music: plain bed for MUSIC version (swell at key moment), ducked bed for VO version
    dur = c['total']
    m = f'{D}/music_{v}.wav'
    sw = c['swell']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(c['moff']), '-t', f'{dur:.2f}', '-i', c['music'],
                    '-af', f"aformat=channel_layouts=stereo,volume='if(lt(t,{sw}),0.82,0.82+0.18*min((t-{sw})/1.2,1))':eval=frame,"
                           f"afade=t=in:d=0.4,afade=t=out:st={dur-1.6:.2f}:d=1.6,loudnorm=I=-14:TP=-1.5:LRA=9",
                    '-ar', str(SR), '-c:a', 'pcm_s24le', m], check=True)
    # voice (normalised) + music bed with sample-accurate ducking done here (length preserved)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/vo_{v}.wav', '-af', 'loudnorm=I=-16:TP=-2:LRA=7', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s24le', f'{D}/vo_{v}_n.wav'], check=True)
    vo = load(f'{D}/vo_{v}_n.wav'); n = int(dur*SR); vo = np.pad(vo, (0, max(0, n-len(vo))))[:n]
    mu = load(c['music'], c['moff'], dur); mu = np.pad(mu, (0, max(0, n-len(mu))))[:n]
    win = int(0.05*SR); env = np.sqrt(np.convolve(vo**2, np.ones(win)/win, 'same'))
    active = (env > 0.01).astype(np.float32)
    k_att = np.exp(-1/(0.04*SR)); k_rel = np.exp(-1/(0.4*SR)); g = np.empty(n, np.float32); y = 0.0
    for i in range(0, n, 64):                                  # smoothed 0..1 voice activity (block-wise)
        tgt = active[i]; k = k_att if tgt > y else k_rel; y = tgt+(y-tgt)*(k**64); g[i:i+64] = y
    bed = mu*(0.20-0.13*g)                                     # bed ~ -14 dB, ~ -23 dB under voice
    ramp = np.ones(n, np.float32); f = int(0.4*SR); ramp[:f] = np.linspace(0, 1, f); fo = int(1.6*SR); ramp[-fo:] *= np.linspace(1, 0, fo)
    save(f'{D}/mix_vo_{v}_pre.wav', vo+bed*ramp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/mix_vo_{v}_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=8,apad', '-t', f'{dur:.3f}',
                    '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s24le', f'{D}/mix_vo_{v}.wav'], check=True)
    print(v, 'video total', c['total'], 'ES Trans at', c['outro_voice'], 'last word ends', round(words[-1][2], 2), 'captions', len(caps))
    for cap in caps: print('   ', cap)

if __name__ == '__main__':
    for v in sys.argv[1:] or CFG: build(v)
