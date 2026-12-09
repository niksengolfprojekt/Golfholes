import sys; sys.path.insert(0,'/tmp/vgk')
from v2 import *
A=np.load('/tmp/vgk/kurs_l1.jpg.npy'); e0,n1,res=485449.89,6307500.0,0.31998
ce0,cn0,ce1,cn1=485590,6305750,486690,6307125
x0,y0=int((ce0-e0)/res),int((n1-cn1)/res); x1,y1=int((ce1-e0)/res),int((n1-cn0)/res)
A=A[y0:y1,x0:x1]; e0,n1=e0+x0*res,n1-y0*res; H,W=A.shape[:2]
P=lambda p:((p[0]-e0)/res,(n1-p[1])/res)
m=mask_from([h['pts'] for h in o['hole']],[g['pts'] for g in o['green']+o['tee']],40,W,H,P,res,close_m=170,feather=5)
wat=water(A,res)
rgb=A[:,:,:3]; im=Image.fromarray(rgb)
full=np.asarray(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.06)).astype(float)
bg=INK[None,None,:]*(1-wat[...,None])+LAKE[None,None,:]*wat[...,None]
out=full*m[...,None]+bg*(1-m[...,None])
Image.fromarray(out.clip(0,255).astype(np.uint8)).resize((3072,3840),Image.LANCZOS).save('/tmp/vgk/u/v2-oversikt-underlag.jpg',quality=93)
np.save('/tmp/vgk/u/v2-ov-mask.npy',np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((3072,3840))))
np.save('/tmp/vgk/u/v2-ov-wat.npy',np.asarray(Image.fromarray((wat*255).astype(np.uint8)).resize((3072,3840))))
print(W,H)
