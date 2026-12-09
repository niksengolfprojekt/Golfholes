import sys; sys.path.insert(0,'/tmp/vgk')
from v2 import *
K=np.load('/tmp/vgk/kurs_l1.jpg.npy'); KE0,KN1,KR=485449.89,6307500.0,0.31998
kw=water(K[::2,::2],KR*2)  # 0.64 m
np.save('/tmp/vgk/u/kurs_wat.npy',(kw*255).astype(np.uint8))
def wat_at(E,N):
    x=((E-KE0)/(KR*2)).astype(int); y=((KN1-N)/(KR*2)).astype(int)
    ok=(x>=0)&(y>=0)&(x<kw.shape[1])&(y<kw.shape[0])
    out=np.zeros(E.shape); out[ok]=kw[y[ok],x[ok]]; return out
which=sys.argv[1]
if which=='ov':
    W,H=2400,3000; E0,N1=485590,6307125; ppm=W/1100
    EN=lambda x,y:(E0+x/ppm, N1-y/ppm)
else:
    g=json.load(open('/tmp/vgk/u/v2-h18-geo.json')); W,H=1800,2700; k=2700/3072; offx=-120
    t=math.radians(g['TH']); X0,Y0=g['box'][0],g['box'][1]; s=g['s']; cx,cy=g['W']/2,g['H']/2
    def EN(X,Y):
        u=(X-offx)/k; v=Y/k; rx=X0+u/s; ry=Y0+v/s; dx=rx-g['cx2']; dy=ry-g['cy2']
        x=cx+dx*math.cos(t)-dy*math.sin(t); y=cy+dx*math.sin(t)+dy*math.cos(t)
        return 485600.0+x*0.16, 6306990.08-y*0.16
yy,xx=np.mgrid[0:H,0:W].astype(float); E,N=EN(xx,yy)
wt=np.asarray(Image.fromarray((wat_at(E,N)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float)/255
bgr=bakgrund(W,H,EN,wt,line_px=1.4 if which=='ov' else 1.6, interval=1.0)
Image.fromarray(bgr.clip(0,255).astype(np.uint8)).save(f'/tmp/vgk/u/v2-bg-{which}.png')
print('ok',which)
