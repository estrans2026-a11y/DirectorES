import numpy as np, cv2
TARGET={'house':0.45,'out':0.44,'car':0.27,'door':0.38,'table':0.46}
def stats(img):
    f=img.astype(np.float32)/255
    y=0.0722*f[...,0]+0.7152*f[...,1]+0.2126*f[...,2]   # BGR
    return float(np.median(y)), f[...,0].mean(), f[...,1].mean(), f[...,2].mean()
def params(img, loc):
    ym,b,g,r=stats(img)
    T=TARGET[loc]
    lo,hi={'house':(0.85,1.1),'out':(0.8,1.05),'door':(0.8,1.0),'car':(0.62,0.9),'table':(0.9,1.1)}[loc]
    gam=np.clip(np.log(T)/np.log(max(ym,0.03)),lo,hi)
    # partial grey-world neutralisation, then festive warmth
    m=(b+g+r)/3
    wb=np.array([ (m/b)**0.5, (m/g)**0.5, (m/r)**0.5 ])
    warm=np.array([0.965,1.0,1.03]) if loc!='car' else np.array([0.95,0.995,1.045])
    return dict(gam=float(gam), wb=(wb*warm).astype(np.float32))
def build_lut(p, contrast=0.22, sat=1.12):
    pass
def apply(img, p, contrast=0.18, sat=1.08):
    f=img.astype(np.float32)/255
    f*=p['wb']
    y=0.0722*f[...,0]+0.7152*f[...,1]+0.2126*f[...,2]
    y=np.clip(y,1e-4,4)
    y2=np.power(np.clip(y,0,1),p['gam'])
    # soft S-curve
    s=y2*y2*(3-2*y2)
    y3=y2+(s-y2)*contrast
    # highlight roll-off
    y3=np.where(y3>0.85,0.85+(1-np.exp(-(y3-0.85)*4))*0.15/ (1-np.exp(-0.6)),y3)
    f=f*(y3/y)[...,None]
    yy=(0.0722*f[...,0]+0.7152*f[...,1]+0.2126*f[...,2])[...,None]
    ch=np.abs(f-yy).max(axis=2,keepdims=True)
    k=1+(sat-1)*np.clip(1-ch*2.5,0,1)   # protect already-saturated colours (red bow, jackets)
    f=yy+(f-yy)*k
    return (np.clip(f,0,1)*255+0.5).astype(np.uint8)
