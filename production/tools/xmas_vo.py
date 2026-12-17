"""Christmas Reels X1-X3 with the owner's voice-over (17.12). VO pauses cut, shots cut on the VO phrases,
word-by-word subtitles at the bottom, hook / headlines on top, CTA, quiet music under the voice."""
import sys, os, json, re, subprocess
sys.path.insert(0, '/home/user/footage/tools')
import reels_tt as R
import ad_review as A1
import ad_review4 as V
import titles as T

VO = '/home/user/footage/vo_xmas/'
FIX = {'дірект': 'Direct', 'Дірект.': 'Direct.', 'Ястранс.': 'ES TRANS.', 'тіре,': 'Direct,'}

def silences(wav, th=-40, d=0.25):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', wav, '-af', f'highpass=f=100,silencedetect=n={th}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', r)]; en = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', r)]
    return list(zip(st, en))

def prep(n):
    """cut pauses (keep 0.09 s of air each side), clean + -14 LUFS; return wav path, words mapped to the cut timeline"""
    wav = f'{VO}r{n}_48k.wav'
    W = []
    for s in json.load(open(f'{VO}r{n}_tr.json')):
        for w, a, b in s['words']:
            w = w.strip(); w = FIX.get(w, w)
            if W and w.startswith("'"): W[-1][0] += w; W[-1][2] = b; continue      # сім + 'я
            W.append([w, a, b])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav], capture_output=True, text=True).stdout)
    segs = [[max(0, W[0][1]-0.12), min(dur, W[-1][2]+0.25)]]
    for a, b in silences(f'{VO}r{n}.wav'):
        a2, b2 = a+0.09, b-0.09
        if b2-a2 < 0.08: continue
        out = []
        for s0, s1 in segs:
            if b2 <= s0 or a2 >= s1: out.append([s0, s1]); continue
            if a2 > s0: out.append([s0, a2])
            if b2 < s1: out.append([b2, s1])
        segs = out
    segs = [s for s in segs if s[1]-s[0] > 0.12]
    m = V.tmap(segs, 0.0)
    f, lab = [], []
    for k, (a, b) in enumerate(segs):
        f.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02:.3f}:d=0.02[s{k}]"); lab.append(f'[s{k}]')
    f.append(''.join(lab)+f"concat=n={len(lab)}:v=0:a=1,highpass=f=80,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-1.5[o]")
    out = f'{VO}r{n}_cut.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-filter_complex', ';'.join(f), '-map', '[o]', '-ar', '48000', out], check=True)
    words = [[w, round(m(a), 3), round(m(b), 3)] for w, a, b in W]
    return out, words, sum(b-a for a, b in segs)

def phrase_starts(words):
    """index of words that start a phrase (after . , ? or at 0)"""
    starts = [0] + [i+1 for i, w in enumerate(words[:-1]) if w[0][-1] in '.,?!']
    return starts

def subs_for(words, from_t, shift, upto):
    ws = [[w, a+shift, b+shift] for w, a, b in words if a+shift >= from_t-0.01]
    subs = A1.chunks(ws, from_t-0.01, 0.0)
    subs = V.fit2(subs, T.X0, 1080-T.X0)
    for s_ in subs: s_['b'] = min(s_['b'], upto)
    return subs

def cuts(words, at_word_idx, shift, end):
    """shot boundaries (timeline seconds) at the start of the given words (minus a hair), plus the end"""
    return [0.0] + [max(0.0, words[i][1]+shift-0.08) for i in at_word_idx] + [end]

def shots_from(bounds, clips, xf):
    """clips = [(src, a)], one per interval; durations padded by the crossfade so the cuts land on the phrases"""
    out = []
    for k, (src, a) in enumerate(clips):
        d = bounds[k+1]-bounds[k] + (xf if k < len(clips)-1 else 0)
        out.append((src, a, round(d, 3)))
    return out

X = R.X

def find(w, word, after=0):
    """first word >= after that IS `word` (short words: exact match, so «а» never hits «автобусом»)"""
    for i, x in enumerate(w):
        if i < after: continue
        t = x[0].lower().strip('.,?!—-')
        if (t == word) if len(word) <= 1 else t.startswith(word): return i
    raise KeyError(word)

def x1():
    vo, w, L = prep('107'); xf = 0.25; lead = 0.25; end = lead+L+0.9
    idx = lambda word, after=0: find(w, word, after)
    # phrases: P1 hook | Можна автобусом.. | а можна так. Валізи складе водій, | дитяче крісло.. | у салоні.. | А вдома.. | Заберемо.. | І ви вдома.. | Напишіть..
    i_mozh = idx('можна'); i_a = idx('а', i_mozh+1); i_dyt = idx('дитяче'); i_sal = idx('у', i_dyt); i_vdoma = idx('а', i_sal)
    i_zab = idx('заберемо'); i_i = idx('і', i_zab+4); i_nap = idx('напишіть')
    i_val = idx('валізи')                                    # split hook: suitcases → second packing shot at «валізи»
    b = cuts(w, [i_val, i_mozh, i_a, i_dyt, i_sal, i_vdoma, i_zab, i_i, i_nap], lead, end)
    clips = [(X(9), 9.5), (X(12), 2.0), (X(37), 0.0), (X(48), 9.6), (X(49), 7.8), (X(65), 7.4), (X(29), 1.6), (X(31), 0.0), (X(77), 7.4), (X(26), 5.6)]      # 26 from 5.6 s: the clapping game is visible (owner 17.12)
    sh = shots_from(b, clips, xf)
    t_cta = w[i_nap][1]+lead-0.1
    cfg = dict(music=None, shots=sh, xf=xf, vo=vo, vo_at=lead,
               texts=[('Свята, діти, валізи —\nі дорога до рідних 😮\u200d💨', 0.0, w[i_mozh][1]+lead-0.1, 'hook')],
               cta_y=[330, 470, 640], cta_dur=end-t_cta)
    cfg['subs'] = subs_for(w[i_mozh:], w[i_mozh][1]+lead, lead, end-0.05); cfg['subs_y'] = [1310]   # only band free of heads for the whole reel (kids are low in frame)
    return cfg

def x2():
    vo, w, L = prep('108'); xf = 0.12
    det = [(X(67), 0.5, 1.1), (X(68), 0.4, 1.0), (X(42), 0.0, 1.0), (X(43), 5.0, 1.0), (X(46), 1.0, 1.0), (X(4), 1.2, 1.0),
           (X(25), 2.0, 1.0), (X(29), 2.5, 1.1), (X(52), 1.0, 1.1)]
    t_reveal = sum(d for *_, d in det) - xf*(len(det)-1) - xf
    vo_at = t_reveal + 0.3; end = vo_at + L + 0.9
    sh = det + [(X(31), 0.3, round(end-t_reveal, 3))]
    i_bron = next(i for i, x in enumerate(w) if x[0].lower().startswith('бронюйте'))
    cfg = dict(music=None, shots=sh, xf=xf, vo=vo, vo_at=vo_at, music_lufs=-24,
               texts=[('POV: твій трансфер\nдодому на свята 🎁', 0.0, 3.0, 'hook')], cta_y=[330, 470, 640],
               cta_dur=end-(w[i_bron][1]+vo_at-0.1))
    cfg['subs'] = subs_for(w, vo_at, vo_at, end-0.05)
    return cfg

def x3():
    vo, w, L = prep('109'); xf = 0.25; lead = 0.25; end = lead+L+0.9
    idx = lambda word, after=0: find(w, word, after)
    i_zab = idx('заберемо'); i_u = idx('у', i_zab); i_i = idx('і', i_u); i_es = idx('es')
    b = cuts(w, [i_zab, i_u, i_i, i_es], lead, end)
    clips = [(X(33), 1.0), (X(51), 1.0), (X(56), 0.5), (X(77), 7.4), (X(31), 0.0)]
    sh = shots_from(b, clips, xf)
    t = lambda i: w[i][1]+lead-0.1
    cfg = dict(music=None, shots=sh, xf=xf, vo=vo, vo_at=lead, logo_top=True,
               texts=[('Досі не знаєте, як доїхати\nдодому на свята?', 0.0, t(i_zab), 'hook', [1250]),
                      ('Заберемо\nвід дверей', t(i_zab), t(i_u), 'hook', [1250]),
                      ('У салоні тільки\nваша сім\u2019я', t(i_u), t(i_i), 'hook', [1250]),
                      ('І довеземо\nдо рідних \u2764\ufe0f', t(i_i), t(i_es), 'hook', [1250])],
               cta_y=[470, 330, 640], cta_dur=end-t(i_es))
    # all headlines in ONE place (y 1250 = the only band free of heads in every X3 shot)
    # owner 17.12: «no logic» — headlines + identical subtitles collided; X3 = ref 3 style: logo top + big headlines only, CTA = the VO line
    cfg['cta_txt'] = 'Пишіть у Direct —\nрозрахуємо вартість поїздки'
    return cfg

if __name__ == '__main__':
    for nm, fn in [('X1_dodomu_na_svyata_VO', x1), ('X2_svyatkova_mashyna_VO', x2), ('X3_yidemo_dodomu_VO', x3)]:
        if len(sys.argv) > 1 and nm[:2] not in sys.argv[1:]: continue
        cfg = fn(); print(nm, [(os.path.basename(s)[-12:], a, d) for s, a, d in cfg['shots']], flush=True)
        R.build(nm, cfg)
