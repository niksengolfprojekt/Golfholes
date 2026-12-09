import sys; sys.path.insert(0,'/tmp/vgk')
from v2 import *
A=np.load('/tmp/vgk/h18_l0.jpg.npy'); e0,n1,res=485600.0,6306990.08,0.16
H,W=A.shape[:2]; P=lambda p:((p[0]-e0)/res,(n1-p[1])/res)
cl=[[485688,6306874],[485782,6306886],[485912,6306860],[485975,6306806],[486024,6306752]]
gr=[g['pts'] for g in o['green'] if abs(g['pts'][0][0]-486024)<30 and abs(g['pts'][0][1]-6306752)<30]
bay=[[485655,6306858],[485800,6306872],[485800,6306918],[485700,6306935],[485650,6306905]]
m=mask_from([cl],gr+[bay],30,W,H,P,res,feather=3)
wat=water(A,res)
rgb=A[:,:,:3]; im=Image.fromarray(rgb)
full=np.asarray(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.06)).astype(float)
bg=np.broadcast_to(INK,(H,W,3))
out=(full*m[...,None]+bg*(1-m[...,None])).clip(0,255).astype(np.uint8)
TH=math.degrees(math.atan2(122,336))+90
def rot(img,fill): return img.rotate(TH,resample=Image.BICUBIC,expand=True,fillcolor=fill)
ro=rot(Image.fromarray(out),tuple(INK.astype(int))); rm=rot(Image.fromarray((m*255).astype(np.uint8)),0); rw=rot(Image.fromarray((wat*255).astype(np.uint8)),0)
# geo -> roterad pixel
cx,cy=W/2,H/2; cx2,cy2=ro.width/2,ro.height/2; t=math.radians(TH)
def R(e,n):
    x,y=P((e,n)); dx,dy=x-cx,y-cy
    return (cx2+dx*math.cos(t)+dy*math.sin(t), cy2-dx*math.sin(t)+dy*math.cos(t))
bb=Image.fromarray((np.asarray(rm)>40).astype(np.uint8)*255).getbbox()
x0,y0,x1,y1=bb; mg=260
x0-=mg;x1+=mg;y0-=mg;y1+=mg
w,h=x1-x0,y1-y0; tw=max(w,int(h*9/16)); th=int(tw*16/9)
if th<h: th=h; tw=int(th*9/16)
X0=int((x0+x1)/2-tw/2); Y0=int((y0+y1)/2-th/2)
box=(X0,Y0,X0+tw,Y0+th)
canvas=Image.new('RGB',ro.size,tuple(INK.astype(int)))
canvas.paste(ro,(0,0))
U=canvas.crop(box).resize((1728,3072),Image.LANCZOS); U.save('/tmp/vgk/u/v2-h18-underlag.jpg',quality=93)
s=1728/tw
geo={'TH':TH,'box':box,'s':s,'W':W,'H':H,'cx2':cx2,'cy2':cy2}
json.dump(geo,open('/tmp/vgk/u/v2-h18-geo.json','w'))
rm.crop(box).resize((1728,3072)).save('/tmp/vgk/u/v2-h18-mask.png'); rw.crop(box).resize((1728,3072)).save('/tmp/vgk/u/v2-h18-wat.png')
for nm,(e,n) in {'back':(485688,6306874),'mid':(485782,6306888),'green':(486024,6306752)}.items():
    x,y=R(e,n); print(nm,round((x-X0)*s),round((y-Y0)*s))
print(box,tw,th)
