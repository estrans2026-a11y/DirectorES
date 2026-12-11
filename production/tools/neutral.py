"""Natural colour correction (owner: NO brown/yellow, natural look).
- white balance from the brightest near-neutral pixels (white walls/doors, sky, light seats) — skin ignored;
- levels: removes the lifted/faded blacks of graded material (cut v5) so the picture looks like a normal camera image.
No saturation boost, no tint, no 'look'."""
import subprocess, numpy as np
def _frame(src, t, pre=''):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', src, '-frames:v', '1', '-vf',
                        pre+'scale=320:-2,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8).astype(float)
    return a.reshape(-1, 3) if a.size else None
def pixels(src, t0, d, pre='', n=5):
    return np.concatenate([f for f in (_frame(src, t0+d*(k+0.5)/n, pre) for k in range(n)) if f is not None])
def analyse(src, t0, d, pre=''):
    a = pixels(src, t0, d, pre); l = a.mean(1); c = a.max(1)-a.min(1)
    neu = (l > 60) & (l < 248) & (c < 0.25*l)
    if neu.sum() < 300: neu = (l > 40) & (l < 248)
    thr = np.percentile(l[neu], 75); ref = a[neu & (l >= thr)].mean(0)      # white-ish reference
    g = ref[1]; gr, gb = g/ref[0], g/ref[2]
    k = 1/(0.299*gr+0.587+0.114*gb)
    gains = tuple(float(np.clip(x*k, 0.82, 1.2)) for x in (gr, 1.0, gb))
    lo = float(np.clip(np.percentile(l, 0.5)/255-0.01, 0, 0.08)); hi = float(np.clip(np.percentile(l, 99.7)/255+0.01, 0.9, 1.0))
    return dict(gains=gains, lo=lo, hi=hi, ref=[round(x) for x in ref])
def vf(c):
    g = c['gains']; lo, hi = c['lo'], c['hi']
    return (f"colorchannelmixer=rr={g[0]:.3f}:gg={g[1]:.3f}:bb={g[2]:.3f},"
            f"colorlevels=rimin={lo:.3f}:gimin={lo:.3f}:bimin={lo:.3f}:rimax={hi:.3f}:gimax={hi:.3f}:bimax={hi:.3f}")
