"""Ta bort vatten som AI-passet hittat på: vatten i nya bilden som inte finns i källbilden fylls med omgivande gräs."""
import sys, numpy as np
from PIL import Image, ImageFilter
def wmask(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; lum=0.3*r+0.59*g+0.11*b
    return (b>g*0.98)&(b-r>14)&(lum>40)&(lum<150)
src,new,out,cm=sys.argv[1:5]
N=Image.open(new).convert('RGB'); W,H=N.size
S=Image.open(src).convert('RGB').resize((W,H))
s=wmask(np.asarray(S.resize((W//4,H//4))).astype(float)); n=wmask(np.asarray(N.resize((W//4,H//4))).astype(float))
sd=Image.fromarray((s*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15))
nm=Image.fromarray((n*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
C=np.asarray(Image.open(cm).convert('L').resize((W//4,H//4)).filter(ImageFilter.MinFilter(9)))>128
bad=(np.asarray(nm)>0)&C; bad&=~(np.asarray(sd)>0)
bm=Image.fromarray((bad*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
print('falskt vatten, andel:',(np.asarray(bm)>0).mean())
bmF=bm.resize((W,H)).filter(ImageFilter.GaussianBlur(6))
a=np.asarray(N).astype(float)
# fyll: upprepad suddning av bilden utan de dåliga pixlarna (normaliserad)
m=1-np.asarray(bm.resize((W,H))).astype(float)[...,None]/255
fill=a.copy(); 
small=lambda x:np.asarray(Image.fromarray(x.astype(np.uint8)).resize((W//8,H//8),Image.BILINEAR)).astype(float)
num=small(a*m); den=small(np.repeat(m*255,3,2))/255+1e-4
for r in (4,10,25):
    nb=np.asarray(Image.fromarray(np.clip(num,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)
    db=np.asarray(Image.fromarray(np.clip(den*255,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)/255+1e-4
    est=nb/db
    num=np.where(den>0.3,num,est*0.999); den=np.maximum(den,np.minimum(db,1)*0.999)
f=np.asarray(Image.fromarray(np.clip(num/np.maximum(den,1e-3),0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(float)
# lite textur från bilden själv (gräsets struktur) ovanpå
noise=a-np.asarray(N.filter(ImageFilter.GaussianBlur(4))).astype(float)
k=np.asarray(bmF).astype(float)[...,None]/255
res=a*(1-k)+(f+noise*0.0)*k
Image.fromarray(np.clip(res,0,255).astype(np.uint8)).save(out); print('ok',out)
