"""Natural per-location grade. Fixed look per location + gentle per-shot exposure/WB normalisation."""
import numpy as np, cv2
# per location: target L mean, exposure strength, WB strength, target a/b (neutral-ish), contrast, saturation, clarity
P_OLD = None
P = {
 'house': dict(L=58, ex=0.45, wb=0.55, a=0.0, b=1.5, con=0.10, sat=1.06, cl=0.05),   # bright daylight interior: clean neutral white
 'table': dict(L=60, ex=0.40, wb=0.70, a=0.0, b=1.5, con=0.10, sat=1.04, cl=0.05),
 'out':   dict(L=54, ex=0.40, wb=0.45, a=0.0, b=1.5, con=0.13, sat=1.09, cl=0.07),   # overcast: take the blue cast off, keep it cool-natural
 'car':   dict(L=46, ex=0.72, wb=0.50, a=1.0, b=3.0, con=0.09, sat=1.08, cl=0.06),   # dark interior: lift faces, keep neutral
 'door':  dict(L=48, ex=0.35, wb=0.20, a=0.5, b=2.5, con=0.08, sat=1.05, cl=0.06),   # dusk + warm hall light: keep the mood
}
def params(f, loc):
    lab = cv2.cvtColor(np.clip(f, 0, 1), cv2.COLOR_BGR2Lab)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    m = (L > 5) & (L < 96)
    ch = np.sqrt(a**2+b**2); neutral = m & (ch < 12) & (L > 35)   # bright near-neutral surfaces = reference white
    if neutral.sum() < 4000: neutral = m & (ch < 20)
    if neutral.sum() < 4000: neutral = m
    bp = float(np.percentile(L, 0.7))
    return dict(loc=loc, bp=bp, Lm=float(np.median(L[m])), am=float(np.median(a[neutral])), bm=float(np.median(b[neutral])))
def grade(f, p):
    c = P[p['loc']]
    lab = cv2.cvtColor(np.clip(f, 0, 1), cv2.COLOR_BGR2Lab)
    L, a, b = cv2.split(lab)
    # exposure via gamma on L (keeps highlights), only part of the way to target
    tgt = p['Lm']+(c['L']-p['Lm'])*c['ex']
    g = np.log(max(tgt, 1)/100)/np.log(max(p['Lm'], 1)/100)
    g = float(np.clip(g, 0.6, 1.25))
    bp = min(p.get('bp', 0), 8)*0.85
    Lb = np.clip((L-bp)/(100-bp), 0, 1)
    Ln = 100*np.power(Lb, g)
    # gentle clarity + very light S-curve, no lifted blacks
    if c['cl'] > 0:
        Ln = Ln+(Ln-cv2.GaussianBlur(Ln, (0, 0), 30))*c['cl']
    x = np.clip(Ln/100, 0, 1)
    x = x+(x*x*(3-2*x)-x)*c['con']
    x = np.where(x > 0.92, 0.92+(1-np.exp(-(x-0.92)*8))*0.075, x)   # soft highlight shoulder
    Ln = x*100
    # white balance: move reference-neutral toward location target, protect saturated colours
    ch = np.sqrt(a**2+b**2); w = np.clip(1-ch/40, 0.3, 1)
    a = a-(p['am']-c['a'])*c['wb']*w
    b = b-(p['bm']-c['b'])*c['wb']*w
    ch = np.sqrt(a**2+b**2); s = 1+(c['sat']-1)*np.clip(1-ch/50, 0, 1)
    out = cv2.cvtColor(cv2.merge([np.clip(Ln, 0, 100).astype(np.float32), (a*s).astype(np.float32), (b*s).astype(np.float32)]), cv2.COLOR_Lab2BGR)
    return np.clip(out, 0, 1)
