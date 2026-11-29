import cv2, numpy as np, sys, json
# per-frame global translation via phase correlation on downscaled gray; shake = high-freq residual
def analyse(path):
    cap=cv2.VideoCapture(path); prev=None; dx=[];dy=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        g=cv2.cvtColor(cv2.resize(f,(320,180)),cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            (x,y),_=cv2.phaseCorrelate(prev,g); dx.append(x); dy.append(y)
        else: dx.append(0);dy.append(0)
        prev=g
    dx=np.array(dx);dy=np.array(dy)
    if len(dx)<10: return {"n":len(dx)}
    px=np.cumsum(dx);py=np.cumsum(dy)
    k=np.ones(13)/13
    sx=px-np.convolve(px,k,'same');sy=py-np.convolve(py,k,'same')
    jit=np.sqrt(sx**2+sy**2)            # px at 320 wide
    vel=np.sqrt(dx**2+dy**2)
    # per second
    fps=25; secs=[]
    for i in range(0,len(jit),fps):
        secs.append([round(float(np.mean(jit[i:i+fps])),2),round(float(np.mean(vel[i:i+fps])),2)])
    return {"n":len(dx),"jit_mean":round(float(np.mean(jit[6:-6])),2),"vel_mean":round(float(np.mean(vel)),2),"secs":secs}
out={}
for p in sys.argv[1:]:
    out[p]=analyse(p)
print(json.dumps(out))
