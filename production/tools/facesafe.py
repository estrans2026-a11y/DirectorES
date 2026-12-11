"""Face/head-safe framing and verification for ES TRANS ads.
- head_boxes(video, t0, t1, step): per-frame head boxes (face skin -> expanded box; back view -> top of hair)
- best_transform(boxes, rects, H): choose zoom s>=1 and crop offset oy so that no head box touches any overlay rect
- verify(video_bg, overlays, total): check every `step` s of a background-only render against the overlay rects active then
"""
import subprocess, numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

_seg = None
def seg(img):
    global _seg
    if _seg is None:
        _seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=mpt.BaseOptions(model_asset_path='/home/user/footage/models/selfie_multiclass.tflite'), output_category_mask=True))
    return np.squeeze(_seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img))).category_mask.numpy_view())

def frame(path, t, W, H, vf=None):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1'] + (['-vf', vf] if vf else []) +
                         ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3) if len(raw) >= W*H*3 else None

def heads(img):
    """list of head boxes (x0,y0,x1,y1) in image pixels"""
    cm = seg(img); H, W = cm.shape
    face = (cm == 3); hair = (cm == 1); out = []
    if face.sum() > 400:
        n, lab, st, _ = __import__('cv2').connectedComponentsWithStats(face.astype(np.uint8))
        for i in range(1, n):
            x, y, w, h, a = st[i]
            if a < 800 or h < 40: continue                    # distant passers-by are not «faces» for this rule
            hx0, hx1 = int(max(0, x-0.3*w)), int(min(W, x+1.3*w)); hy0, hy1 = int(max(0, y-0.6*h)), int(min(H, y+0.4*h))
            if hair[hy0:hy1, hx0:hx1].sum() < 0.12*a: continue  # a real head has hair around the top of the face (hands/fur do not)
            out.append((max(0, x-0.15*w), max(0, y-0.35*h), min(W, x+1.15*w), min(H, y+1.12*h)))   # face + forehead/hairline margin
    if not out and hair.sum() > 800:                  # back view: head = top of the hair
        rows = np.where(hair.any(1))[0]; y0 = rows[0]
        band = hair[y0:y0+60]; xs = np.where(band.any(0))[0]
        w = max(80, xs[-1]-xs[0]); out.append((max(0, xs[0]-0.1*w), y0, min(W, xs[-1]+0.1*w), min(H, y0+1.0*w)))
    return out

def head_boxes(path, t0, t1, W=1080, H=1920, step=0.25, vf=None):
    bs = []
    for t in np.arange(t0, t1, step):
        im = frame(path, t, W, H, vf)
        if im is not None: bs += heads(im)
    return bs

def inter(a, b):
    return max(0, min(a[2], b[2])-max(a[0], b[0]))*max(0, min(a[3], b[3])-max(a[1], b[1]))

def best_transform(boxes, rects, H, smax=1.4):
    """boxes in native 1080x1920 coords; output = scale s (anchor x centre), crop oy in the scaled frame -> canvas 1080xH"""
    best = None
    for s in np.arange(1.0, smax+0.001, 0.025):
        sh = s*1920; ox = (s*1080-1080)/2
        for oy in range(0, int(sh-H)+1, 8):
            ov = 0
            for b in boxes:
                tb = (s*b[0]-ox, s*b[1]-oy, s*b[2]-ox, s*b[3]-oy)
                if tb[1] < 0: ov += 10**6                # never cut a head at the top
                for r in rects: ov += inter(tb, r)
            key = (ov, round(s, 3), abs(oy-(sh-H)/2))
            if best is None or key < best[0]: best = (key, round(s, 3), oy)
            if ov == 0 and best[0][0] == 0: pass
        if best and best[0][0] == 0: break
    return best[1], best[2], best[0][0]

def verify(bg, overlays, total, W, H, step=0.2):
    """overlays: list of (t0, t1, rect). returns list of (t, rect, overlap_px)"""
    bad = []
    for t in np.arange(0.05, total, step):
        act = [r for a, b, r in overlays if a <= t < b]
        if not act: continue
        im = frame(bg, t, W, H)
        if im is None: continue
        for hb in heads(im):
            for r in act:
                o = inter(hb, r)
                if o > 0: bad.append((round(t, 2), tuple(int(v) for v in r), int(o)))
    return bad
