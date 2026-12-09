"""Krispig finish ovanpå målningen. Formerna (fairway, green, tee, bunker) ur OSM/ortofoto, aldrig påhittade.
Idé: spelytorna blir rena, ljusa och skarpt avgränsade; ruff och skog trycks ned och blir lugnare -> hålet sticker ut."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def _mask(size, polys, blur=0.8):
    m=Image.new('L',size,0); d=ImageDraw.Draw(m)
    for p in polys:
        if len(p)>2: d.polygon(p,fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
def _f(m): return np.asarray(m).astype(float)[...,None]/255
def _edge(m,w):
    e=np.asarray(m.filter(ImageFilter.MaxFilter(w))).astype(int)-np.asarray(m.filter(ImageFilter.MinFilter(3))).astype(int)
    return _f(Image.fromarray(np.clip(e,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
def tint(a,target,keep=0.35):
    """byt färgton mot target men behåll ljuset (skuggor/klippmönster)"""
    lum=(0.3*a[...,0]+0.59*a[...,1]+0.11*a[...,2])[...,None]
    tl=0.3*target[0]+0.59*target[1]+0.11*target[2]
    col=np.array(target)*np.minimum(lum/tl,1.25)
    return a*keep+col*(1-keep)
def finish(img, polys, ppm, water=None):
    W,H=img.size
    a0=np.asarray(img).astype(float)/255
    r=max(1,int(round(ppm*0.25)))
    a=np.asarray(img.filter(ImageFilter.MedianFilter(2*r+1))).astype(float)/255
    lum=0.3*a[...,0]+0.59*a[...,1]+0.11*a[...,2]
    lb=np.asarray(Image.fromarray((lum*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(ppm*1.2))).astype(float)/255
    tm0=Image.fromarray(((lb<0.25)*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9))
    tree=_f(tm0.filter(ImageFilter.GaussianBlur(ppm*0.5)))
    fm=_mask((W,H),polys.get('fairway',[])); gm=_mask((W,H),polys.get('green',[])); tm=_mask((W,H),polys.get('tee',[])); bm=_mask((W,H),polys.get('bunker',[]),0.6)
    F,G,T,B=_f(fm),_f(gm),_f(tm),_f(bm)
    play=np.clip(F+G+T,0,1)
    out=a.copy()
    # ruff: lugnare, lite mörkare och mindre mättad
    ru=tint(a,[0.30,0.42,0.20],keep=0.5)*0.86
    out=out*(1-(1-play)*(1-tree))+ru*((1-play)*(1-tree))
    # skog: originalets detalj, kallare och djupare, mer lokal kontrast
    tr=np.asarray(Image.fromarray((a0*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(3,180,1))).astype(float)/255
    tr=tint(tr,[0.10,0.20,0.15],keep=0.45)*0.92
    out=out*(1-tree*(1-play))+tr*tree*(1-play)
    # fairway: ren, frisk, ljus
    fw=tint(a,[0.44,0.68,0.24],keep=0.25)*1.06
    F=F*(1-tree); out=out*(1-F)+fw*F
    te=tint(a,[0.48,0.72,0.27],keep=0.2)*1.12
    out=out*(1-T)+te*T
    gr=tint(a,[0.50,0.75,0.30],keep=0.15)*1.08
    out=out*(1-G)+gr*G
    out=out*(1-B)+np.array([0.94,0.90,0.81])*(0.96+0.04*lum[...,None])*B
    if water is not None:
        wm=_f(water); wt=tint(a,[0.13,0.24,0.30],keep=0.35)
        out=out*(1-wm)+wt*wm
    w=max(3,int(ppm*0.45)|1)
    for m,col,al in [(tm,[0.78,0.92,0.58],0.6),(gm,[0.86,0.95,0.68],0.85),(bm,[0.36,0.30,0.20],0.6)]:
        e=_edge(_mask((W,H),[],0) if m is None else m.point(lambda v:255 if v>127 else 0),w)
        out=out*(1-e*al)+np.array(col)*e*al
    res=Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8))
    return res.filter(ImageFilter.UnsharpMask(radius=1.6,percent=120,threshold=2))
