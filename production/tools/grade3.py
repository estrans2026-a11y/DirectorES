"""Balanced grade: per-shot Lab statistics transfer toward common targets, then one shared look."""
import numpy as np, cv2
# targets: L mean / L std (Lab, L 0..100), common warm-neutral a/b
TL = {'house': (60, 24), 'out': (56, 23), 'car': (49, 22), 'door': (52, 23), 'table': (62, 22)}
TA, TB = 2.0, 7.0
def params(f, loc):
    lab = cv2.cvtColor(np.clip(f, 0, 1), cv2.COLOR_BGR2Lab)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    m = (L > 4) & (L < 97)                      # ignore clipped
    ch = np.sqrt(a**2+b**2); neutral = m & (ch < 18)   # near-neutral pixels for WB (ignores red jackets / bow)
    if neutral.sum() < 5000: neutral = m
    return dict(Lm=float(L[m].mean()), Ls=float(L[m].std()), am=float(a[neutral].mean()), bm=float(b[neutral].mean()), loc=loc)
def grade(f, p, strength=None):
    if strength is None: strength = 0.9 if p['loc'] == 'car' else 0.75
    lab = cv2.cvtColor(np.clip(f, 0, 1), cv2.COLOR_BGR2Lab)
    L, a, b = cv2.split(lab)
    tm, ts = TL[p['loc']]
    k = (ts/max(p['Ls'], 1))**0.6
    k = min(max(k, 0.8), 1.35)
    Ln = (L-p['Lm'])*k+p['Lm']+(tm-p['Lm'])*strength
    # clarity (local contrast) — helps flat car interiors
    base = cv2.GaussianBlur(Ln, (0, 0), 25)
    Ln = Ln+(Ln-base)*(0.22 if p['loc'] == 'car' else 0.12)
    # soft toe/shoulder
    x = np.clip(Ln/100, 0, 1.2)
    x = np.where(x < 0.06, 0.02+x*(0.04/0.06)*1.0, x)               # lifted blacks (filmic)
    x = np.where(x > 0.88, 0.88+(1-np.exp(-(x-0.88)*5))*0.11, x)     # highlight roll-off
    s = x*x*(3-2*x); x = x+(s-x)*0.15
    Ln = x*100
    # white balance: shift neutral cast toward common warm-neutral
    ch0 = np.sqrt(a**2+b**2)
    wbw = np.clip(1-ch0/45, 0.25, 1)          # keep strong reds (bow, jackets) true
    an = a-(p['am']-TA)*0.8*wbw
    bn = b-(p['bm']-TB)*0.8*wbw
    # split tone: cool shadows, warm highlights (very light)
    w = np.clip(Ln/100, 0, 1)
    an = an+(-1.0*(1-w)+1.0*w)
    bn = bn+(-3.0*(1-w)+3.0*w)
    # saturation with protection of already strong colours
    ch = np.sqrt(an**2+bn**2)
    sat = 1+0.10*np.clip(1-ch/60, 0, 1)
    an, bn = an*sat, bn*sat
    out = cv2.cvtColor(cv2.merge([np.clip(Ln, 0, 100).astype(np.float32), an.astype(np.float32), bn.astype(np.float32)]), cv2.COLOR_Lab2BGR)
    return np.clip(out, 0, 1)
