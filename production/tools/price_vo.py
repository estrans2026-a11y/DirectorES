"""Price series (від $400): owner's full VO recordings per hook (07.12) -> clean, fit into the fixed VO video
timeline (pauses tightened, tempo <= ~1.12), captions word-for-word, per-hook music bed with ducking.
Writes vo/price400/{V}_{H}_vo.wav, _mix.wav, _captions.json"""
import json, re, subprocess, numpy as np, glob, os, sys
SR = 48000
D = os.environ.get('VO_DIR', '/home/user/footage/vo/price400')
M = '/home/user/footage/music/'
T = json.load(open(f'{D}/transcripts.json'))
VID = {'V1A': dict(total=27.62, outro=21.21), 'V2B': dict(total=23.12, outro=18.41)}
# (recording, start of the take after the slate, skip-interval, number of hook sentences)
RECS500 = {   # 07.12 second recording (від $500, залежно від міста); t0=None -> right after the spoken slate «Відео …, хук N»
 ('V1A', 'H1_do-aeroportu'): ('rec47', None, None, 2),
 ('V1A', 'H2_dlia-mam'):     ('rec57', None, None, 2),
 ('V1A', 'H3_bez-stresu'):   ('rec60', None, None, 2),
 ('V1A', 'H4_avtobus'):      ('rec71', None, None, 2),
 ('V1A', 'H5_z-dorohy'):     ('rec95', None, (27.1, 27.7), 2),   # «абсолютно» cut (too long for the cut)
 ('V1A', 'H6_znaiomo'):      ('rec96', None, None, 2),
 ('V2B', 'H1_znaiomo'):      ('rec97', None, None, 2),
 ('V2B', 'H2_tato-chekaie'): ('rec98', None, None, 1),
 ('V2B', 'H3_do-rizdva'):    ('rec99', None, None, 2),
 ('V2B', 'H4_avtobusom'):    ('rec100', None, None, 1),
 ('V2B', 'H5_mam-tato'):     ('rec101', None, None, 1),
 ('V2B', 'H6_dlia-mam'):     ('rec102', 9.5, None, 2),      # hook read twice: second take
}
RECS = {
 ('V1A', 'H1_do-aeroportu'): ('rec47', 32.9, None, 2),
 ('V1A', 'H2_dlia-mam'):     ('rec57', 3.0, None, 1),
 ('V1A', 'H3_bez-stresu'):   ('rec60', 3.0, None, 2),
 ('V1A', 'H4_avtobus'):      ('rec71', 5.2, (8.1, 12.0), 2),
 ('V1A', 'H5_z-dorohy'):     ('rec95', 4.0, None, 2),
 ('V1A', 'H6_znaiomo'):      ('rec96', 4.1, None, 2),
 ('V2B', 'H1_znaiomo'):      ('rec97', 3.4, None, 2),
 ('V2B', 'H2_tato-chekaie'): ('rec98', 1.3, None, 2),
 ('V2B', 'H3_do-rizdva'):    ('rec99', 0.8, None, 1),
 ('V2B', 'H5_mam-tato'):     ('rec100', 4.6, None, 1),
 ('V2B', 'H6_dlia-mam'):     ('rec101', 3.2, None, 2),
}
if 'price500' in D: RECS = RECS500
TRACK = {'V1A': {'H1_do-aeroportu': '866', 'H2_dlia-mam': '867', 'H3_bez-stresu': '916', 'H4_avtobus': '944', 'H5_z-dorohy': '862', 'H6_znaiomo': '1005'},
         'V2B': {'H1_znaiomo': '985', 'H2_tato-chekaie': '1106', 'H3_do-rizdva': '505', 'H4_avtobusom': '691', 'H5_mam-tato': '93', 'H6_dlia-mam': '926'}}
FIX = [("Доріз два", "До Різдва"), ("Автоматату", "А вдома тато"), ("довести", "довезти"), ("Палізи", "Валізи"), ("Двої", "Двоє"),
       ("Знайому?", "Знайомо?"), ("тата вже", "тато вже"), ("звідкову", "святкову"), ("Єстранс", "ES Trans"), ("Ястранс", "ES Trans"),
       ("400 доларів", "$400"), ("$400 за всю машину", "$500 за всю машину — залежно від міста"), ("$400 за всю поїздку", "$500 за всю поїздку — залежно від міста"), ("нам, і дорога", "нам — і дорога"), ("нам і дорога", "нам — і дорога"), ("ви і їхали", "ви й їхали"),
       ("дверей – від", "дверей — від"), ("додому від $400", "додому — від $400"), ("Дитяче крісло безкоштовно", "Дитяче крісло — безкоштовно"),
       ("500 доларів", "$500"), ("якісь бирають", "які збирають"), ("Автоматато", "А вдома тато"), ("Мами які", "Мами, які"), ("Доріз 2", "До Різдва"), ("Автоматата", "А вдома тато"), ("прийде", "приїде"), ("Балізи", "Валізи"),
       ("запронюємо", "забронюємо"), ("Є странс", "ES Trans"), ("Есть транс", "ES Trans"), ("ES Trans?", "ES Trans."), ("машину залежно", "машину, залежно"),
       ("дверей від", "дверей — від"), ("дверей, від", "дверей — від"), ("абсолютно безкоштовно", "абсолютно безкоштовно"),
       ("'", "’"), (" – ", " — ")]
VOW = 'аеєиіїоуюяьАЕЄИІЇОУЮЯ'

def fix(s):
    for a, b in FIX: s = s.replace(a, b)
    s = re.sub(r'([%s]) і ([бвгґджзклмнпрстфхцчшщ])' % VOW, r'\1 й \2', s)
    return s

def load(p, ss=0, t=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
def save(p, a, ch=1):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', str(ch), '-c:a', 'pcm_s24le', p], input=a.astype(np.float32).tobytes(), check=True)
def tempo(x, k):
    if k <= 1.0005: return x
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.4f}', '-f', 'f32le', '-'],
                                        input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).copy()

def slate_end(rec):
    ws = [(w[0].strip(), w[1], w[2]) for s in T[f'{D}/{rec}.wav'] for w in s['words']]
    for i, (w, a, b) in enumerate(ws[:8]):
        if 'хук' in w.lower():
            if re.search(r'\d', w): return b+0.05                    # «-хук 4.» / «Хук-6.» in one token
            return ws[i+1][2]+0.05
    return 0.0

def onset(voice, t0, tmax):
    """first real speech after t0 (word timestamps right after the slate are unreliable)"""
    fr = int(0.02*SR); i = int(t0*SR); quiet = 0
    while i < int(tmax*SR):
        e = 20*np.log10(np.sqrt(np.mean(voice[i:i+fr]**2))+1e-9)
        if e > -36 and quiet >= 0: return i/SR
        i += fr
    return t0

def words(rec, t0, skip):
    W = []
    for s in T[f'{D}/{rec}.wav']:
        for w, a, b, p in s['words']:
            w = w.strip()
            if a < t0 - 0.05 or (skip and skip[0] <= a < skip[1]): continue
            if w.startswith("'") and W: W[-1][0] += w; W[-1][2] = b; continue
            W.append([w, a, b])
    return W

def phrases(W):
    ph = [[W[0]]]
    for w in W[1:]:
        (ph.append([w]) if w[1]-ph[-1][-1][2] > 0.3 else ph[-1].append(w))
    return ph

def squeeze(seg, ws, keep=0.22, minrun=0.32):
    """shorten silences inside a phrase (energy-based: whisper glues words over pauses); remaps word times"""
    fr = int(0.01*SR); n = len(seg)//fr
    if n < 10: return seg, ws
    e = 20*np.log10(np.sqrt((seg[:n*fr].reshape(n, fr)**2).mean(1))+1e-9)
    thr = max(e.max()-38, -48); sil = e < thr
    cuts = []; i = 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            if (j-i)*0.01 >= minrun and i > 0 and j < n: cuts.append((i*fr+int(keep/2*SR), j*fr-int(keep/2*SR)))
            i = j
        else: i += 1
    if not cuts: return seg, ws
    parts, prev = [], 0
    for a, b in cuts: parts.append(seg[prev:a]); prev = b
    parts.append(seg[prev:])
    def m(t):
        x = int(t*SR); d = 0
        for a, b in cuts:
            if x >= b: d += b-a
            elif x > a: d += x-a
        return (x-d)/SR
    return np.concatenate(parts), [(w, m(a), m(b)) for w, a, b in ws]

def lay(voice, ph, start, end_max, t0):
    """place phrases from `start`, tightened gaps; tempo if needed. returns (timeline pieces, words with times)"""
    pcs = []
    for i, p in enumerate(ph):
        a0 = max(p[0][1]-0.08, t0 if i == 0 else 0); a1 = p[-1][2]+0.1
        seg, ws_ = squeeze(voice[int(a0*SR):int(a1*SR)], [(w[0], w[1]-a0, w[2]-a0) for w in p])
        pcs.append((seg, ws_, p[-1][0][-1] in '.?!'))
    gaps = [0.26 if e else 0.14 for _, _, e in pcs[:-1]]
    L = sum(len(s)/SR for s, _, _ in pcs) + sum(gaps)
    k = max(1.0, L/(end_max-start))
    out, ws, t = [], [], start
    for i, (s, w, e) in enumerate(pcs):
        s2 = tempo(s, k); out.append((t, s2)); ws += [(x, t+a/k, t+b/k) for x, a, b in w]
        t += len(s2)/SR + (gaps[i]/k if i < len(gaps) else 0)
    return out, ws, k, t

def build(v, h):
    rec, t0, skip, nhook = RECS[(v, h)]; V = VID[v]
    raw = f'{D}/{rec}.wav'; cl = f'{D}/{rec}_clean.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'highpass=f=80,adeclip,afftdn=nf=-32:nr=10,deesser=i=0.4,'
                    'acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,alimiter=limit=0.89', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s24le', cl], check=True)
    voice = load(cl)
    if t0 is None: t0 = slate_end(rec)
    W = words(rec, t0, skip)
    on = onset(voice, t0, W[0][2])                              # refine the first word's start
    if on > W[0][1]: W[0][1] = on
    t0 = max(t0, on-0.06)
    # outro = from "ES Trans" (if spoken) else from the last "Напишіть"
    idx = [i for i, w in enumerate(W) if w[0].lower().startswith(('єстранс', 'ястранс', 'есть')) or (w[0] == 'Є' and i+1 < len(W) and W[i+1][0].lower().startswith('странс'))] or \
          [max(i for i, w in enumerate(W) if w[0].lower().startswith('напишіть'))]
    pre, post = W[:idx[0]], W[idx[0]:]
    ext = 0.0
    pieces, wpre, k1, endpre = lay(voice, phrases(pre), 0.25, V['outro']+0.3, t0)
    if k1 > 1.07 and v == 'V1A':                                # long read: let the voice run a little into the logo
        ext = 0.7; pieces, wpre, k1, endpre = lay(voice, phrases(pre), 0.25, V['outro']+0.3+ext, t0)
    pieces2, wpost, k2, endpost = lay(voice, phrases(post), V['outro']+(0.65 if v == 'V1A' else 0.3)+ext, V['total']-0.3, 0)
    n = int(V['total']*SR); tl = np.zeros(n+SR, np.float32)
    for st, s in pieces + pieces2:
        i0 = int(st*SR); tl[i0:i0+len(s)] += s[:max(0, len(tl)-i0)]
    tl = tl[:n]; f = int(0.02*SR); tl[-f:] *= np.linspace(1, 0, f)
    vo = f'{D}/{v}_{h}_vo.wav'; save(vo, tl)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vo, '-af', 'loudnorm=I=-16:TP=-2:LRA=7', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s24le', vo[:-4]+'_n.wav'], check=True)
    # hook = first `nhook` sentences
    cnt, hi = 0, 0
    for i, w in enumerate(wpre):
        if w[0][-1] in '.?!': cnt += 1
        if cnt == nhook: hi = i+1; break
    hook_words, body = wpre[:hi], wpre[hi:]
    hook_text = fix(' '.join(w[0] for w in hook_words))
    hook_text = hook_text.replace('на свята. Це для вас.', 'на свята, — це для вас.').replace('на свята, це для вас.', 'на свята, — це для вас.')
    if hook_text.startswith('Мам,'): hook_text = '«' + hook_text + '»'
    hook_end = round(max(1.75, hook_words[-1][2]+0.12), 2)
    # captions: sentences, long ones split at a comma
    chunks, cur = [], []
    for w in body:
        cur.append(w)
        if w[0][-1] in '.?!': chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    def split(ch, mx=40):
        if len(' '.join(x[0] for x in ch)) <= mx or len(ch) <= 3: return [ch]
        cuts = [i for i, x in enumerate(ch[:-1]) if x[0].endswith(',') or ch[i+1][0].lower() in ('від', 'залежно')]
        i = min(cuts, key=lambda i: abs(i-len(ch)/2)) if cuts else len(ch)//2-1
        return split(ch[:i+1], mx) + split(ch[i+1:], mx)
    out = [c for ch in chunks for c in split(ch)]
    caps = []; rawt = []
    for i, ch in enumerate(out):
        a = max(ch[0][1]-0.05, hook_end+0.05); b = out[i+1][0][1]-0.08 if i+1 < len(out) else min(ch[-1][2]+0.5, V['outro']+0.3+ext)
        txt = fix(' '.join(x[0] for x in ch))
        prev = caps[-1][2] if caps else ''
        if prev and prev[-1] not in '.?!': txt = txt[0].lower()+txt[1:]          # continues the previous line
        if prev and prev[-1] not in '.?!,—' and txt.lower().startswith('від'): caps[-1] = (caps[-1][0], caps[-1][1], prev+' —')
        elif prev and prev[-1] == ',' and txt.lower().startswith('від'): caps[-1] = (caps[-1][0], caps[-1][1], prev[:-1]+' —')
        elif prev and prev[-1] not in '.?!,—' and txt.lower().startswith('залежно'): caps[-1] = (caps[-1][0], caps[-1][1], prev+',')
        if prev and prev[-1] == '–': caps[-1] = (caps[-1][0], caps[-1][1], prev[:-1]+'—')
        if not prev or prev[-1] in '.?!': txt = txt[0].upper()+txt[1:]
        caps.append((round(a, 2), round(max(b, a+0.6), 2), txt)); rawt.append(([(x[0], x[1]) for x in ch], ch[-1][2]))
    # word-by-word subtitles in one fixed place (owner 07.12): hook + body as chunks of display tokens with on-times
    import difflib
    def norm(x): return re.sub(r'[^\w]', '', x.lower())
    def toks(text, raw):
        """display tokens -> on-times by aligning with the spoken words (raw = [(word, start)])"""
        tk = text.split(' ')
        if len(tk) == len(raw): return [(t_, r[1]) for t_, r in zip(tk, raw)]
        rn = [norm(fix(r[0])) for r in raw]; tn = [norm(t_) for t_ in tk]
        on = [None]*len(tk)
        for a_, b_, n_ in difflib.SequenceMatcher(None, tn, rn, autojunk=False).get_matching_blocks():
            for k in range(n_): on[a_+k] = raw[b_+k][1]
        last = raw[0][1]
        for i in range(len(on)):
            if on[i] is None:                               # unmatched (merged/split words): interpolate
                nx = next((on[j] for j in range(i+1, len(on)) if on[j] is not None), None)
                on[i] = last if nx is None else (last+nx)/2
            last = on[i]
        return list(zip(tk, on))
    subs = []
    ht = toks(hook_text, [(w[0], w[1]) for w in hook_words]); cur = []
    for t_, on in ht:                                          # hook: one chunk per sentence (long ones split at a comma)
        cur.append((t_, on))
        if t_[-1] in '.?!»' and len(' '.join(x[0] for x in cur)) > 12: subs.append(cur); cur = []
    if cur: subs.append(cur)
    hs = []
    for ch in subs:
        while len(' '.join(x[0] for x in ch)) > 46:
            cuts = [i for i, x in enumerate(ch[:-1]) if x[0].endswith(',')] or [len(ch)//2-1]
            i = min(cuts, key=lambda i: abs(i-len(ch)/2)); hs.append(ch[:i+1]); ch = ch[i+1:]
        hs.append(ch)
    for i in range(1, len(hs)):                               # a dash never starts a line: move it to the previous chunk
        if hs[i][0][0] in '—–': hs[i-1] = hs[i-1]+[hs[i][0]]; hs[i] = hs[i][1:]
    subs = [dict(tokens=c) for c in hs if c]
    subs[-1]['end_hint'] = hook_words[-1][2]
    for (a, b, txt), (times, e) in zip(caps, rawt): subs.append(dict(tokens=toks(txt, times), end_hint=e))
    for i, c in enumerate(subs):
        c['a'] = round(c['tokens'][0][1]-0.05, 2)
        nxt = subs[i+1]['tokens'][0][1]-0.08 if i+1 < len(subs) else 1e9
        c['b'] = round(min(nxt, c.get('end_hint', c['tokens'][-1][1])+0.6, V['outro']+0.3+ext), 2)
    json.dump(dict(hook_text=hook_text, hook_end=hook_end, caps=caps, total=V['total'], tempo=[round(k1, 3), round(k2, 3)],
                   outro_text=fix(' '.join(w[0] for w in post)), subs=subs), open(f'{D}/{v}_{h}_captions.json', 'w'), ensure_ascii=False, indent=1)
    # music bed (same track as the creative's MUSIC version), ducked under the voice
    tp = glob.glob(f'{M}mixkit_{TRACK[v][h]}_*.mp3')[0]
    x = load(tp); sec = len(x)//SR; dur = V['total']
    Lr = np.array([20*np.log10(np.sqrt(np.mean(x[i*SR:(i+1)*SR]**2))+1e-9) for i in range(sec)])
    best = (None, 0)
    for off in range(0, max(1, sec-int(dur)-1)):
        seg = Lr[off:off+int(dur)]
        if len(seg) < int(dur) or seg[:2].mean() < -35 or seg.min() < -40: continue
        sc = seg[12:17].mean()-seg[:12].mean()
        if best[0] is None or sc > best[0]: best = (sc, off)
    vv = load(vo[:-4]+'_n.wav'); vv = np.pad(vv, (0, max(0, n-len(vv))))[:n]
    mu = load(tp, best[1], dur); mu = np.pad(mu, (0, max(0, n-len(mu))))[:n]; mu = mu/(np.sqrt(np.mean(mu**2))+1e-9)*0.12
    win = int(0.05*SR); env = np.sqrt(np.convolve(vv**2, np.ones(win)/win, 'same')); act = (env > 0.01).astype(np.float32)
    g = np.empty(n, np.float32); y = 0.0; ka = np.exp(-64/(0.04*SR)); kr = np.exp(-64/(0.4*SR))
    for i in range(0, n, 64):
        tg = act[i]; y = tg+(y-tg)*(ka if tg > y else kr); g[i:i+64] = y
    ramp = np.ones(n, np.float32); a0 = int(0.4*SR); ramp[:a0] = np.linspace(0, 1, a0); b0 = int(1.6*SR); ramp[-b0:] *= np.linspace(1, 0, b0)
    pre_ = f'{D}/{v}_{h}_mix_pre.wav'; save(pre_, vv+mu*(1.6-1.05*g)*ramp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre_, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=8,apad', '-t', f'{dur:.3f}', '-ac', '2', '-ar', str(SR), '-c:a', 'pcm_s24le',
                    f'{D}/{v}_{h}_mix.wav'], check=True)
    print(v, h, rec, 'tempo', round(k1, 3), round(k2, 3), 'pre ends', round(endpre, 2), '/', V['outro'], 'outro ends', round(endpost, 2), '/', dur, flush=True)
    print('   HOOK', hook_end, hook_text)
    for c in caps: print('   ', c)
    print('   OUTRO', fix(' '.join(w[0] for w in post)))

if __name__ == '__main__':
    for key in RECS:
        if len(sys.argv) < 2 or key[0] + '_' + key[1] in sys.argv[1:]: build(*key)
