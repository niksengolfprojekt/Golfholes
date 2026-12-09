"""Växjö GK hål 18 v2 – stående hålkort, midnattsbläck + champagneguld + höjdkurvor. python3 kort_v2.py"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='/mnt/project-files/vaxjo/v2/'; D3='/mnt/project-files/vaxjo/v3/'
import sys; VAR=sys.argv[1] if len(sys.argv)>1 else 'v3'; sys.path.insert(0,D3); from finish import finish; F='/mnt/skills/examples/canvas-design/canvas-fonts/'
CH=(208,164,109); IV=(244,242,237); INKD=(14,14,13)
g=json.load(open(D+'v2-h18-geo.json'))
W,H=1800,2700; k=2700/3072; offx=-120
bg=Image.open(D+'v2-bg-h18.png').convert('RGB')
ai=Image.open(D3+'vaxjo-hal18-malad-%s.png'%VAR).convert('RGB').resize((round(1728*k),2700),Image.LANCZOS)
m=Image.open(D+'v2-h18-mask.png').convert('L').resize(ai.size,Image.LANCZOS)
m=m.point(lambda v:min(255,int(v*1.15))).filter(ImageFilter.GaussianBlur(14))
# mjuk skugga runt hålet (djup)
sh=Image.new('L',(W,H),0); sh.paste(m,(offx,0)); sh=sh.filter(ImageFilter.GaussianBlur(40))
card=Image.composite(Image.new('RGB',(W,H),INKD),bg,sh.point(lambda v:int(v*0.75)))
t=math.radians(g['TH']); X0,Y0=g['box'][0],g['box'][1]; s=g['s']; cx,cy=g['W']/2,g['H']/2
def C(e,n):
    x,y=(e-485600.0)/0.16,(6306990.08-n)/0.16; dx,dy=x-cx,y-cy
    rx=g['cx2']+dx*math.cos(t)+dy*math.sin(t); ry=g['cy2']-dx*math.sin(t)+dy*math.cos(t)
    return offx+(rx-X0)*s*k,(ry-Y0)*s*k
cl=[[485688,6306874],[485782,6306886],[485912,6306860],[485975,6306806],[486024,6306752]]
def from_green(d):
    pts=cl[::-1]
    for a,b in zip(pts,pts[1:]):
        L=math.dist(a,b)
        if d<=L: q=d/L; return (a[0]+q*(b[0]-a[0]),a[1]+q*(b[1]-a[1]))
        d-=L

lay=Image.new('RGB',(W,H)); lay.paste(ai,(offx,0));
_o=json.load(open(D+'osm_golf.json'))
polys={kk:[[C(*q) for q in pp['pts']] for pp in _o[kk]] for kk in ('fairway','green','bunker','tee')}
ppm=1/0.16*g['s']*k
wl=Image.new('L',(W,H),0); wl.paste(Image.open(D+'v2-h18-wat.png').convert('L').resize(ai.size,Image.LANCZOS),(offx,0))

mm=Image.new('L',(W,H),0); mm.paste(m,(offx,0))
fade=np.clip((2560-np.arange(H))/300,0,1)[:,None]*np.ones((1,W))
mm=Image.fromarray((np.asarray(mm)*fade).astype(np.uint8))
card=Image.composite(lay,card,mm)
dr=ImageDraw.Draw(card)
TEE={'vit':(248,248,244),'gul':(236,196,40),'bla':(40,95,200),'rod':(200,46,50),'orange':(232,128,40)}
def dot(x,y,c,r=15):
    dr.ellipse((x-r-4,y-r-4,x+r+4,y+r+4),fill=(250,250,250)); dr.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=(50,50,50),width=1)
o=json.load(open(D+'osm_golf.json'))
for tp in o['tee']:
    if tp['tags'].get('ref')=='18':
        xy=[C(*p) for p in tp['pts']]
        dr.polygon(xy,fill=(92,150,62),outline=(200,225,170))
x,y=C(485688,6306874); dot(x+52,y,TEE['vit']); dot(x+14,y,TEE['gul'])
x,y=C(485782,6306888); dot(x-19,y,TEE['bla']); dot(x+19,y,TEE['rod'])
x,y=C(*from_green(238)); dot(x,y,TEE['orange'])
gx,gy=C(486024,6306752)
dr.ellipse((gx-6,gy-6,gx+6,gy+6),fill=(30,30,30)); dr.line((gx,gy,gx,gy-120),fill=(250,250,250),width=6)
dr.polygon([(gx+3,gy-120),(gx+78,gy-98),(gx+3,gy-76)],fill=CH,outline=(160,126,70))
G=lambda n:ImageFont.truetype(F+'Gloock-Regular.ttf',n)
def I(w,n):
    f=ImageFont.truetype('/mnt/project-files/vaxjo/v2/Montserrat-VF.ttf',int(n*0.9)); f.set_variation_by_axes([{'Regular':420,'SemiBold':600,'Bold':650}[w]]); return f
def track(x,y,txt,f,fill,sp):
    for ch in txt: dr.text((x,y),ch,font=f,fill=fill); x+=dr.textlength(ch,font=f)+sp
x0=1140; R=1700
logo=Image.open(D+'vaxjo-logo.png').convert('RGBA'); lw=230; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
card.paste(logo,(x0,150),logo)
track(x0,470,'VÄXJÖ GOLFKLUBB',I('Bold',28),CH,6)
track(x0,512,'ARABY  ·  HELGASJÖN',I('Regular',24),(165,165,165),5)
track(x0,660,'HÅL',I('Bold',30),CH,10)
dr.text((x0-14,690),'18',font=G(380),fill=CH)
dr.text((x0,1110),'Par 4  ·  Index 1',font=I('Regular',40),fill=IV)
dr.text((x0,1170),'Banans svåraste hål.',font=G(50),fill=CH)
dr.line((x0,1280,R,1280),fill=(120,98,66),width=2)
y=1330
for name,l,cs in [('Vit · Gul','379 m',['vit','gul']),('Blå · Röd','289 m',['bla','rod']),('Orange','238 m',['orange'])]:
    for i,c in enumerate(cs):
        xx=x0+14+i*34; dr.ellipse((xx-14,y+12,xx+14,y+40),fill=TEE[c],outline=(80,80,80),width=1)
    dr.text((x0+90,y+4),name,font=I('Regular',38),fill=IV)
    dr.text((R,y-6),l,font=G(56),fill=IV,anchor='ra')
    y+=96
dr.line((x0,y+14,R,y+14),fill=(120,98,66),width=2)
# sponsorplakett
px0,py0,px1,py1=x0,2010,R,2430
dr.rectangle((px0,py0,px1,py1),fill=(22,22,21)); dr.rectangle((px0+12,py0+12,px1-12,py1-12),outline=CH,width=2)
txt='HÅLET PRESENTERAS AV'; f=I('Bold',22); tw=sum(dr.textlength(ch,font=f)+4 for ch in txt)-4
track((px0+px1-tw)/2,py0+64,txt,f,CH,4)
dr.text(((px0+px1)/2,py0+205),'Nordvik',font=G(112),fill=IV,anchor='mm')
dr.line(((px0+px1)/2-45,py0+290,(px0+px1)/2+45,py0+290),fill=CH,width=2)
dr.text(((px0+px1)/2,py0+335),'Nordvik-hålet',font=I('Regular',32),fill=IV,anchor='mm')
dr.text((R,H-60),'Underlag: Ortofoto och Markhöjdmodell ©Lantmäteriet, bearbetat, CC BY 4.0',font=I('Regular',19),fill=(125,125,122),anchor='rs')
card.save(D3+'vaxjo-hal18-kort-%s.png'%VAR); card.save(D3+'vaxjo-hal18-kort-%s.jpg'%VAR,quality=90); print('ok')
