"""Fixed-place subtitles, word by word (owner 07.12): one block at the bottom of the Meta safe zone, centred,
max 2 lines; each word fades in (0.12 s) when it is spoken; the chunk fades out (0.12 s)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import titles as T
import titles_v2b as B
FS = 60; LH = 74; BOTTOM = 300            # text bottom inside the band (band top = SUB_Y) -> 930+300 = 1230 < 1245
FADE = 0.12
XL = None; XR = None          # optional horizontal range for the subtitle block (default: full width minus margins)

def layout(tokens, W):
    """one draw position per TOKEN (a token may hold several words, e.g. «ES TRANS.» — never split across lines)"""
    f = T.font('Manrope-ExtraBold.ttf', FS)
    xl = XL if XL is not None else T.X0; xr = XR if XR is not None else W-T.X0
    toks = [t for t, _ in tokens]
    lines = B.wrap(' '.join(t.replace(' ', '\u00a0') for t in toks), f, xr-xl)
    y0 = BOTTOM - LH*2                     # first line always at the same y (top-anchored, max 2 lines)
    assert len(lines) <= 2, lines
    pos, k = [], 0
    for li, l in enumerate(lines):
        lw = T.tracked_width(l, f); x = xl+(xr-xl-lw)/2; rest = l
        while rest:
            t = toks[k]; assert rest.startswith(t), (rest, t)
            pos.append((x, y0+li*LH, t)); x += T.tracked_width(t+' ', f); rest = rest[len(t):].lstrip(' '); k += 1
    assert k == len(toks), (k, toks)
    return f, pos

def states(tokens, W, H):
    f, pos = layout(tokens, W)
    out = []
    for k in range(len(pos)+1):
        txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
        for x, y, w in pos[:k]:
            T.draw_tracked(ds, (x, y+3), w, f, (0, 0, 0, 200)); T.draw_tracked(dt, (x, y), w, f, T.WHITE)
        im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), txt)
        out.append(np.asarray(im, dtype=np.float32))
    return out

def frames(subs, dur, fps, W, H):
    cache = {}
    empty = np.zeros((H, W, 4), np.uint8).tobytes()
    for i in range(int(round(dur*fps))+1):
        t = i/fps
        c = next((j for j, s in enumerate(subs) if s['a'] <= t < s['b']), None)
        if c is None: yield empty; continue
        s = subs[c]
        if c not in cache: cache = {c: states(s['tokens'], W, H)}
        st = cache[c]; ons = [o for _, o in s['tokens']]
        full = sum(1 for o in ons if t >= o+FADE)
        fr = st[full]
        if full < len(ons) and t >= ons[full]:
            a = (t-ons[full])/FADE; fr = fr+(st[full+1]-fr)*a
        out = min(1.0, (s['b']-t)/FADE)
        if out < 1: fr = fr*out
        yield np.clip(fr, 0, 255).astype(np.uint8).tobytes()
