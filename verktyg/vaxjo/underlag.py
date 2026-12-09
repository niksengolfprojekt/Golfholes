import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
Image.MAX_IMAGE_PIXELS=None
o=json.load(open('osm_golf.json'))
IV=np.array([239,233,219.])   # linne
LAKE=np.array([196,208,210.]) # dimmig sjö
def build(src, e0, n1, res, crop, size, out, lines, buf, feather, extra_polys=(), lake_full_polys=(), close_m=0):
    A=np.load(src); ce0,cn0,ce1,cn1=crop
    x0,y0=int((ce0-e0)/res),int((n1-cn1)/res); x1,y1=int((ce1-e0)/res),int((n1-cn0)/res)
    A=A[y0:y1,x0:x1]; e0,n1=e0+x0*res,n1-y0*res
    rgb=A[:,:,:3]; nir=A[:,:,3].astype(float)
    im=Image.fromarray(rgb); W,H=im.size
    P=lambda p:((p[0]-e0)/res,(n1-p[1])/res)
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    for L in lines:
        xy=[P(p) for p in L]; w=int(2*buf/res)
        d.line(xy,fill=255,width=w,joint='curve')
        for x,y in (xy[0],xy[-1]): d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
    for poly in extra_polys: d.polygon([P(p) for p in poly],fill=255)
    if close_m:
        k=int(close_m/res)|1
        sm=m.resize((W//8,H//8)); kk=max(3,(k//8)|1)
        sm=sm.filter(ImageFilter.MaxFilter(kk)).filter(ImageFilter.MinFilter(kk))
        m=Image.fromarray(np.maximum(np.asarray(m),np.asarray(sm.resize((W,H)))))
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(feather/res))).astype(float)/255
    # vatten = låg NIR och mörk, stora ytor
    wat=((nir<14)&(rgb.sum(2)<170)).astype(np.uint8)*255
    wat=Image.fromarray(wat).filter(ImageFilter.MedianFilter(15)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    wat=np.asarray(wat.filter(ImageFilter.GaussianBlur(2.5/res))).astype(float)/255
    lum=rgb.astype(float).mean(2)/255
    bg=IV[None,None,:]*(0.86+0.14*lum[:,:,None])
    bg=bg*(1-wat[:,:,None])+LAKE[None,None,:]*(0.93+0.07*lum[:,:,None])*wat[:,:,None]
    full=np.asarray(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.08)).astype(float)
    outa=full*m[:,:,None]+bg*(1-m[:,:,None])
    r=Image.fromarray(outa.clip(0,255).astype(np.uint8)).resize(size,Image.LANCZOS)
    r.save(out,quality=93)
    Image.fromarray((m*255).astype(np.uint8)).resize(size).save(out.replace('.jpg','_mask.png'))
    json.dump({'e0':ce0,'n1':cn1,'res_out':(ce1-ce0)/size[0]},open(out.replace('.jpg','_geo.json'),'w'))
    print(out,r.size)
which=sys.argv[1]
if which=='kurs':
    lines=[h['pts'] for h in o['hole']]
    build('kurs_l1.jpg.npy',485449.89,6307500.0,0.31998,(485590,6305750,486690,6307125),(3072,3840),
          'u/vaxjo-oversikt-underlag2.jpg',lines,40,16,extra_polys=[g['pts'] for g in o['green']+o['tee']],close_m=170)
else:
    cl=[[485688,6306874],[485782,6306886],[485912,6306860],[485975,6306806],[486024,6306752]]
    gr=[g['pts'] for g in o['green'] if abs(g['pts'][0][0]-486024)<30 and abs(g['pts'][0][1]-6306752)<30]
    build('h18_l0.jpg.npy',485600.0,6306990.08,0.16,(485610,6306680,486110,6306961),(3200,1800),
          'u/vaxjo-h18-underlag.jpg',[cl],32,8,extra_polys=gr+[[[485660,6306860],[485800,6306872],[485800,6306915],[485700,6306930],[485660,6306905]]])
