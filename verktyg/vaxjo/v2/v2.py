"""Växjö v2: mörk exklusiv look. Underlag till AI + bakgrund (bläck, guldkurvor) i kod."""
import json, math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
Image.MAX_IMAGE_PIXELS=None
o=json.load(open('/tmp/vgk/osm_golf.json'))
INK=np.array([24,24,23.]); LAKE=np.array([31,37,41.]); GOLD=np.array([208,164,109.])
DEM=np.load('/tmp/vgk/dem_kurs.npy')[:,:,0]; DE0,DN1,DRES=485400.,6307550.,1.0

def mask_from(lines, polys, buf, W, H, P, res, close_m=0, feather=0):
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for L in lines:
        xy=[P(p) for p in L]; w=int(2*buf/res)
        d.line(xy,fill=255,width=w,joint='curve')
        for x,y in (xy[0],xy[-1]): d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
    for poly in polys: d.polygon([P(p) for p in poly],fill=255)
    if close_m:
        sm=m.resize((W//8,H//8)); kk=max(3,(int(close_m/res)//8)|1)
        sm=sm.filter(ImageFilter.MaxFilter(kk)).filter(ImageFilter.MinFilter(kk))
        m=Image.fromarray(np.maximum(np.asarray(m),np.asarray(sm.resize((W,H)))))
    if feather: m=m.filter(ImageFilter.GaussianBlur(feather/res))
    return np.asarray(m).astype(float)/255

def water(rgbn, res):
    rgb=rgbn[:,:,:3]; nir=rgbn[:,:,3].astype(float)
    w=((nir<14)&(rgb.sum(2)<170)).astype(np.uint8)*255
    w=Image.fromarray(w).filter(ImageFilter.MedianFilter(15)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    return np.asarray(w.filter(ImageFilter.GaussianBlur(2/res))).astype(float)/255

def dem_grid(E, N):
    """bilinjär höjd för arrayer E,N (SWEREF)"""
    x=(E-DE0)/DRES-0.5; y=(DN1-N)/DRES-0.5
    x0=np.clip(np.floor(x).astype(int),0,DEM.shape[1]-2); y0=np.clip(np.floor(y).astype(int),0,DEM.shape[0]-2)
    fx=np.clip(x-x0,0,1); fy=np.clip(y-y0,0,1)
    a=DEM[y0,x0];b=DEM[y0,x0+1];c=DEM[y0+1,x0];d=DEM[y0+1,x0+1]
    return a*(1-fx)*(1-fy)+b*fx*(1-fy)+c*(1-fx)*fy+d*fx*fy

def bakgrund(W,H,EN, wat, line_px=1.3, interval=1.0, index=5):
    """bläck + guldhöjdkurvor (mjuka, kantutjämnade). EN(x,y)->(E,N) arrayer"""
    yy,xx=np.mgrid[0:H,0:W].astype(float)
    E,N=EN(xx,yy)
    h=dem_grid(E,N)
    k=max(1,int(W/500))
    for _ in range(2):  # boxutjämning i numpy
        hp=np.pad(h,k,mode='edge'); c=np.cumsum(np.cumsum(hp,0),1); c=np.pad(c,((1,0),(1,0)))
        n=2*k+1; h=(c[n:,n:]-c[:-n,n:]-c[n:,:-n]+c[:-n,:-n])/(n*n)
    f=h/interval; gy,gx=np.gradient(f); g=np.hypot(gx,gy)+1e-6
    d=np.abs(f-np.round(f))/g
    ln=np.clip(1-(d/line_px),0,1)
    isidx=(np.round(f)%index==0)
    alpha=np.where(isidx,0.55,0.22)*ln
    alpha*= (1-wat)
    bg=INK[None,None,:]*(1-wat[...,None])+LAKE[None,None,:]*wat[...,None]
    # svag ljusning mot mitten
    r=np.hypot((xx-W/2)/W,(yy-H/2)/H); bg=bg*(1.12-0.25*r)[...,None]
    out=bg*(1-alpha[...,None])+GOLD[None,None,:]*alpha[...,None]
    return out
