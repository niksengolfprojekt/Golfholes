"""Växjö GK översikt v2 – midnattsbläck, champagneguld, höjdkurvor. python3 oversikt_v2.py"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D='/mnt/project-files/vaxjo/v2/'; D3='/mnt/project-files/vaxjo/v3/'
import sys; VAR=sys.argv[1] if len(sys.argv)>1 else 'v3'; F='/mnt/skills/examples/canvas-design/canvas-fonts/'
CH=(208,164,109); IV=(244,242,237); INKD=(14,14,13); MUT=(165,165,165)
W,H=2400,3000
bg=Image.open(D+'v2-bg-ov.png').convert('RGB')
ai=Image.open(D3+'vaxjo-oversikt-malad-%s.png'%VAR).convert('RGB').resize((W,H),Image.LANCZOS)
ai=ImageEnhance.Contrast(ai).enhance(1.04)
m=Image.open(D+'v2-ov-mask2.png').convert('L').filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(12))
sh=m.filter(ImageFilter.GaussianBlur(45)).point(lambda v:int(v*0.7))
card=Image.composite(Image.new('RGB',(W,H),INKD),bg,sh)
card=Image.composite(ai,card,m)
pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).rounded_rectangle((1240,1990,W+200,H+200),radius=120,fill=int(255*0.72))
card=Image.composite(Image.new('RGB',(W,H),INKD),card,pm.filter(ImageFilter.GaussianBlur(90)))
dr=ImageDraw.Draw(card)
E0,N1=485590,6307125; ppm=W/1100
P=lambda p:((p[0]-E0)*ppm,(N1-p[1])*ppm)
G=lambda n:ImageFont.truetype(F+'Gloock-Regular.ttf',n)
def I(w,n):
    f=ImageFont.truetype('/mnt/project-files/vaxjo/v2/Montserrat-VF.ttf',int(n*0.9)); f.set_variation_by_axes([{'Regular':420,'SemiBold':600,'Bold':650}[w]]); return f
o=json.load(open(D+'osm_golf.json')); holes=sorted(o['hole'],key=lambda h:int(h['tags']['ref']))
for hh in holes:
    gx,gy=P(hh['pts'][-1])
    dr.line((gx,gy,gx,gy-48),fill=(250,250,250),width=4); dr.polygon([(gx+2,gy-48),(gx+32,gy-39),(gx+2,gy-30)],fill=CH,outline=(160,126,70))
    dr.ellipse((gx-4,gy-4,gx+4,gy+4),fill=(30,30,30))
OFF={'1':(-30,-10),'10':(30,-36),'16':(34,8),'3':(30,30),'11':(-20,18),'14':(-26,14)}
for hh in holes:
    n=hh['tags']['ref']; p0,p1=hh['pts'][0],hh['pts'][1]
    d=math.dist(p0,p1); ux,uy=(p0[0]-p1[0])/d,(p0[1]-p1[1])/d
    x,y=P((p0[0]+ux*16,p0[1]+uy*16)); dx,dy=OFF.get(n,(0,0)); x+=dx; y+=dy; r=33
    if n=='18':
        dr.ellipse((x-r-4,y-r-4,x+r+4,y+r+4),fill=CH); dr.text((x,y+2),n,font=G(40),fill=INKD,anchor='mm')
    else:
        dr.ellipse((x-r-4,y-r-4,x+r+4,y+r+4),fill=CH); dr.ellipse((x-r,y-r,x+r,y+r),fill=(26,26,25)); dr.text((x,y+2),n,font=G(40),fill=CH,anchor='mm')
def track(x,y,t,f,fill,sp):
    for ch in t: dr.text((x,y),ch,font=f,fill=fill); x+=dr.textlength(ch,font=f)+sp
logo=Image.open(D+'vaxjo-logo.png').convert('RGBA'); lw=210; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
x0=1330; y0=2080; R=2290
card.paste(logo,(R-lw,y0-40),logo)
track(x0,y0,'VÄXJÖ GOLFKLUBB',I('Bold',28),CH,6)
track(x0,y0+42,'ARABY  ·  HELGASJÖN',I('Regular',24),MUT,5)
dr.text((x0-6,y0+100),'Arton hål',font=G(120),fill=CH)
dr.text((x0,y0+250),'Par 72  ·  5 628 meter från gul tee',font=I('Regular',34),fill=IV)
dr.line((x0,y0+330,R,y0+330),fill=(120,98,66),width=2)
PAR={int(h['tags']['ref']):(h['tags'].get('par'),h['tags'].get('handicap')) for h in holes}
GUL={1:134,2:475,3:290,4:331,5:440,6:333,7:143,8:461,9:309,10:326,11:304,12:160,13:302,14:124,15:320,16:440,17:357,18:379}
fl=I('Regular',27); fy=I('Regular',31); fb=I('Bold',31)
for half,(a,b) in enumerate([(1,9),(10,18)]):
    yy=y0+370+half*250
    for j,lab in enumerate(['Hål','Par','Index','Meter']): dr.text((x0,yy+6+j*50),lab,font=fl,fill=MUT)
    for i,nr in enumerate(range(a,b+1)):
        cx=x0+150+i*90; col=CH if nr==18 else IV
        dr.text((cx,yy),str(nr),font=fb,fill=CH,anchor='ma')
        dr.text((cx,yy+50),PAR[nr][0],font=fy,fill=col,anchor='ma'); dr.text((cx,yy+100),PAR[nr][1],font=fy,fill=col,anchor='ma')
        dr.text((cx,yy+150),str(GUL[nr]),font=fy,fill=col,anchor='ma')
dr.text((R,H-50),'Underlag: Ortofoto och Markhöjdmodell ©Lantmäteriet, bearbetat, CC BY 4.0',font=I('Regular',19),fill=(125,125,122),anchor='rs')
card.save(D3+'vaxjo-oversikt-%s.png'%VAR); card.save(D3+'vaxjo-oversikt-%s.jpg'%VAR,quality=90); print('ok')
