"""Mjuk, organisk visningsmask för översikten (ersätter den kantiga stängningen)."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D='/mnt/project-files/vaxjo/v2/'
W,H=2400,3000; E0,N1=485590,6307125; ppm=W/1100; PAD=400
P=lambda p:((p[0]-E0)*ppm+PAD,(N1-p[1])*ppm+PAD)
o=json.load(open(D+'osm_golf.json'))
m=Image.new('L',(W+2*PAD,H+2*PAD),0); d=ImageDraw.Draw(m)
w=int(2*38*ppm)
for h in o['hole']:
    xy=[P(p) for p in h['pts']]; d.line(xy,fill=255,width=w,joint='curve')
    for x,y in (xy[0],xy[-1]): d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
for k in ('green','tee','fairway'):
    for g in o[k]:
        xy=[P(p) for p in g['pts']]
        if all(-200<x<W+2*PAD+200 and -200<y<H+2*PAD+200 for x,y in xy): d.polygon(xy,fill=255)
s=m.resize(((W+2*PAD)//6,(H+2*PAD)//6)); kk=(int(110*ppm/6))|1
s=s.filter(ImageFilter.MaxFilter(kk)).filter(ImageFilter.MinFilter(kk))
s=s.filter(ImageFilter.GaussianBlur(4)).point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(2)).point(lambda v:255 if v>128 else 0)
m=Image.fromarray(np.maximum(np.asarray(m),np.asarray(s.resize(m.size,Image.BILINEAR)))).filter(ImageFilter.GaussianBlur(10)).point(lambda v:255 if v>128 else 0)
m=m.crop((PAD,PAD,PAD+W,PAD+H))
old=Image.open(D+'v2-ov-mask.png').convert('L').resize((W,H)).filter(ImageFilter.MinFilter(9))
m=Image.fromarray(np.minimum(np.asarray(m),np.asarray(old)))
m.save(D+'v2-ov-mask2.png'); m.resize((480,600)).save('/tmp/vgk/m2_t.png'); print('ok')
