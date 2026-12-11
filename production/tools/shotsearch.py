"""find face-safe windows in candidate clips for each segment (both formats)"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/footage/tools')
import facesafe as FS, ad_review3 as A3
R = '/home/user/footage/reel01/raw/'
CAND = {
 'a_board': (2.45, ['C375', 'C376', 'C377', 'C378']),
 'b_sit':   (1.90, ['C379', 'C380', 'C381']),
 'c_work':  (1.45, ['C382', 'C383', 'C384', 'C385', 'C386', 'C387']),
 'd_makeup':(2.00, ['C394', 'C395', 'C396', 'C397', 'C398']),
 'g_fresh': (1.75, ['C394', 'C397', 'C398', 'C400', 'C401']),
}
cache = {}
def tb(clip):
    if clip in cache: return cache[clip]
    import subprocess
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', R+clip+'.mp4'], capture_output=True, text=True).stdout)
    out = []
    for t in np.arange(0.1, d-0.1, 0.25):
        im = FS.frame(R+clip+'.mp4', t, 1080, 1920, 'scale=1080:1920')
        if im is not None: out += [(t, b) for b in FS.heads(im)] or [(t, None)]
    cache[clip] = (d, out); return cache[clip]
res = {}
for seg, (dur, clips) in CAND.items():
    found = []
    for c in clips:
        d, tbs = tb(c)
        for a in np.arange(0.2, d-dur-0.1, 0.5):
            bx = [b for t, b in tbs if a <= t <= a+dur and b is not None]
            ok = []
            for fk, F in A3.FMT.items():
                Rr = A3.rects(F); act = [Rr['header'], Rr['circle'], Rr['subs']]
                s, oy, ov = FS.best_transform(bx, act, F['H'], smax=1.2)
                ok.append((fk, s, oy, ov))
            if all(o[3] == 0 for o in ok): found.append((c, round(float(a), 2), [(o[0], float(o[1]), int(o[2])) for o in ok]))
    res[seg] = found
    print(seg, len(found), found[:6], flush=True)
json.dump(res, open('/home/user/footage/ad_review3/shotsearch.json', 'w'), indent=1)
