"""Växjö GK – översikt över alla 18 hål i Växjös egen stil. python3 oversikt.py -> vaxjo-oversikt.png/.jpg
Målad bild: vaxjo-oversikt-malad.png (OpenArt nano-banana-2-1 på Lantmäteriets ortofoto 2025). Hålens läge: osm_golf.json
(OpenStreetMap, kontrollerat mot ortofotot). Par/index: OSM + GolfCore + Parsona (samma)."""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='/mnt/project-files/vaxjo/oversikt/'; F='/mnt/skills/examples/canvas-design/canvas-fonts/'
LIN=(239,233,219); BLA=(28,49,62); GULD=(150,110,52); GULDL=(215,172,110); SJO=(196,208,210)
src=Image.open(D+'vaxjo-oversikt-malad.png').convert('RGB')
# mjuka upp den mörka sjökanten uppe till vänster
a=np.asarray(src).astype(float); h,w,_=a.shape
xx=np.arange(w)[None,:]; yy=np.arange(h)[:,None]
notgreen=np.clip(((a[...,2]+12)-a[...,1])/25,0,1)
g=notgreen*np.clip((w*0.055-xx)/(w*0.035),0,1)*np.clip(1-np.abs(yy-h*0.175)/(h*0.09),0,1)
g=np.asarray(Image.fromarray((g*255).astype('uint8')).filter(ImageFilter.GaussianBlur(25))).astype(float)/255
a=a*(1-g[...,None])+np.array(SJO)[None,None,:]*g[...,None]
src=Image.fromarray(a.clip(0,255).astype('uint8'))
W,H=2400,3000; card=src.resize((W,int(src.height*W/src.width)),Image.LANCZOS)
card=card.crop((0,0,W,H)) if card.height>=H else card
E0,N1=485590,6307125; SX=W/1100; SY=card.height/1375
P=lambda p:((p[0]-E0)*SX,(N1-p[1])*SY)
# ljus yta bakom texten nere till höger
m=Image.new('L',card.size,0); ImageDraw.Draw(m).rounded_rectangle((1180,2020,W+300,H+300),radius=300,fill=200)
m=m.filter(ImageFilter.GaussianBlur(110)); card=Image.composite(Image.new('RGB',card.size,LIN),card,m)
dr=ImageDraw.Draw(card)
G=lambda n:ImageFont.truetype(F+'Gloock-Regular.ttf',n)
I=lambda wt,n:ImageFont.truetype(F+'InstrumentSans-%s.ttf'%wt,n)
o=json.load(open(D+'osm_golf.json'))
holes=sorted(o['hole'],key=lambda h:int(h['tags']['ref']))
# flaggor på greenerna
for hh in holes:
    gx,gy=P(hh['pts'][-1])
    dr.line((gx,gy,gx,gy-46),fill=(250,250,250),width=4); dr.polygon([(gx+2,gy-46),(gx+30,gy-37),(gx+2,gy-28)],fill=GULDL,outline=GULD)
    dr.ellipse((gx-4,gy-4,gx+4,gy+4),fill=(40,40,40))
# nummer vid utslaget, en bit bakom teen
OFF={'1':(-30,-10),'10':(30,-36),'16':(34,8),'3':(30,30),'11':(-20,18),'14':(-26,14)}
for hh in holes:
    n=hh['tags']['ref']; p0,p1=hh['pts'][0],hh['pts'][1]
    d=math.dist(p0,p1); ux,uy=(p0[0]-p1[0])/d,(p0[1]-p1[1])/d
    x,y=P((p0[0]+ux*16,p0[1]+uy*16)); dx,dy=OFF.get(n,(0,0)); x+=dx; y+=dy
    r=34; is18=n=='18'
    dr.ellipse((x-r-5,y-r-5,x+r+5,y+r+5),fill=(250,247,240))
    dr.ellipse((x-r,y-r,x+r,y+r),fill=GULD if is18 else BLA)
    dr.text((x,y+2),n,font=G(40),fill=(250,247,240),anchor='mm')
def track(x,y,t,f,fill,sp):
    for ch in t: dr.text((x,y),ch,font=f,fill=fill); x+=dr.textlength(ch,font=f)+sp
x0=1420; y0=2200
track(x0,y0,'VÄXJÖ GOLFKLUBB  ·  ARABY',I('Bold',30),GULD,6)
dr.text((x0-6,y0+40),'Arton hål',font=G(118),fill=BLA)
dr.text((x0,y0+180),'vid Helgasjön.',font=G(64),fill=GULD)
dr.line((x0,y0+285,x0+880,y0+285),fill=GULD,width=2)
PAR={int(h['tags']['ref']):(h['tags'].get('par'),h['tags'].get('handicap')) for h in holes}
fy=I('Regular',30); fb=I('Bold',30); fl=I('Regular',22)
for half,(a,b) in enumerate([(1,9),(10,18)]):
    yy=y0+320+half*190
    dr.text((x0,yy+8),'Hål',font=fl,fill=(130,120,104)); dr.text((x0,yy+58),'Par',font=fl,fill=(130,120,104)); dr.text((x0,yy+104),'Index',font=fl,fill=(130,120,104))
    for i,nr in enumerate(range(a,b+1)):
        cx=x0+150+i*82; col=GULD if nr==18 else BLA
        dr.text((cx,yy),str(nr),font=fb,fill=col,anchor='ma'); dr.text((cx,yy+50),PAR[nr][0],font=fy,fill=col,anchor='ma'); dr.text((cx,yy+96),PAR[nr][1],font=fy,fill=col,anchor='ma')
dr.text((x0+880,y0+16),'Par 72',font=G(48),fill=BLA,anchor='ra')
dr.text((W-60,H-40),'Underlag: Ortofoto ©Lantmäteriet, bearbetat, CC BY 4.0',font=I('Regular',20),fill=(140,130,112),anchor='rs')
card.save(D+'vaxjo-oversikt.png'); card.convert('RGB').save(D+'vaxjo-oversikt.jpg',quality=90); print('ok',card.size)
