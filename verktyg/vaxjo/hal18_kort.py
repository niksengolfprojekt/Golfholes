"""Växjö GK hål 18 – liggande hålkort i Växjös egen stil (linne, sjöblått, klubbens guld).
python3 kort.py  -> vaxjo-hal18-kort.png/.jpg   (målad bild: vaxjo-hal18-malad.png, OpenArt nano-banana-2-1)"""
import math
from PIL import Image, ImageDraw, ImageFont
D='/mnt/project-files/vaxjo/hal-18/'; F='/mnt/skills/examples/canvas-design/canvas-fonts/'
LIN=(239,233,219); BLA=(28,49,62); GULD=(150,110,52); GULDL=(215,172,110)
src=Image.open(D+'vaxjo-hal18-malad.png').convert('RGB')
W,H=2400,1600; s=W/src.width; img=src.resize((W,int(src.height*s)),Image.LANCZOS)
card=Image.new('RGB',(W,H),LIN); card.paste(img,(0,0))
# tona bildens underkant mot linne
grad=Image.linear_gradient('L').resize((W,120)); band=Image.new('RGB',(W,120),LIN)
y0=img.height-120; card.paste(Image.composite(band,card.crop((0,y0,W,y0+120)),grad),(0,y0))
# ljusare linne bakom texten (mjuk kant), så siffror läses lätt
from PIL import ImageFilter
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((-200,720,1150,H+200),radius=260,fill=170)
m=m.filter(ImageFilter.GaussianBlur(90)); card=Image.composite(Image.new('RGB',(W,H),LIN),card,m)
dr=ImageDraw.Draw(card)
E0,N1,MX,MY=485610,6306961,src.width/500*s,src.height/281*s
P=lambda e,n:((e-E0)*MX,(N1-n)*MY)
cl=[[485688,6306874],[485782,6306886],[485912,6306860],[485975,6306806],[486024,6306752]]
def from_green(d):
    pts=cl[::-1]
    for a,b in zip(pts,pts[1:]):
        L=math.dist(a,b)
        if d<=L: t=d/L; return (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))
        d-=L
TEE={'vit':(250,250,247),'gul':(236,196,40),'bla':(40,95,200),'rod':(200,46,50),'orange':(232,128,40)}
def dot(x,y,c,r=17):
    dr.ellipse((x-r-4,y-r-4,x+r+4,y+r+4),fill=(255,255,255)); dr.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=(60,60,60),width=1)
x,y=P(485688,6306874); dot(x-20,y,TEE['vit']); dot(x+20,y,TEE['gul'])
x,y=P(485782,6306888); dot(x-20,y,TEE['bla']); dot(x+20,y,TEE['rod'])
x,y=P(*from_green(238)); dot(x,y,TEE['orange'])
# flagga
gx,gy=P(486024,6306752)
dr.ellipse((gx-6,gy-6,gx+6,gy+6),fill=(40,40,40)); dr.line((gx,gy,gx,gy-110),fill=(250,250,250),width=6)
dr.polygon([(gx+3,gy-110),(gx+70,gy-90),(gx+3,gy-70)],fill=GULDL,outline=GULD)
# text
G=lambda n:ImageFont.truetype(F+'Gloock-Regular.ttf',n)
I=lambda w,n:ImageFont.truetype(F+'InstrumentSans-%s.ttf'%w,n)
def track(x,y,t,f,fill,sp):
    for ch in t: dr.text((x,y),ch,font=f,fill=fill); x+=dr.textlength(ch,font=f)+sp
x0=120
track(x0,800,'VÄXJÖ GOLFKLUBB  ·  ARABY',I('Bold',30),GULD,6)
dr.text((x0-10,840),'18',font=G(400),fill=BLA)
dr.text((x0+470,905),'Hål',font=G(64),fill=BLA)
dr.text((x0+470,985),'Par 4  ·  Index 1',font=I('Regular',40),fill=BLA)
dr.text((x0+470,1045),'Banans svåraste hål.',font=G(50),fill=GULD)
dr.line((x0,1300,x0+1000,1300),fill=GULD,width=2)
cols=[('Vit · Gul','379 m',['vit','gul']),('Blå · Röd','289 m',['bla','rod']),('Orange','238 m',['orange'])]
cx=x0
for name,l,cs in cols:
    for i,c in enumerate(cs): 
        xx=cx+13+i*34; dr.ellipse((xx-13,1345-13,xx+13,1345+13),fill=TEE[c],outline=(90,90,90),width=1)
    tx=cx+13+len(cs)*34
    dr.text((tx,1326),name,font=I('Regular',34),fill=BLA)
    dr.text((cx,1378),l,font=G(56),fill=BLA)
    cx+=350
# sponsorplakett
px0,py0,px1,py1=1820,1180,2300,1520
dr.rectangle((px0,py0,px1,py1),fill=(250,247,240)); dr.rectangle((px0+12,py0+12,px1-12,py1-12),outline=GULD,width=2)
t='HÅLET PRESENTERAS AV'; f=I('Bold',22); tw=sum(dr.textlength(ch,font=f)+4 for ch in t)-4
track((px0+px1-tw)/2,py0+55,t,f,GULD,4)
dr.text(((px0+px1)/2,py0+180),'Nordvik',font=G(104),fill=BLA,anchor='mm')
dr.line(((px0+px1)/2-45,py0+258,(px0+px1)/2+45,py0+258),fill=GULD,width=2)
dr.text(((px0+px1)/2,py0+290),'Nordvik-hålet',font=I('Regular',30),fill=BLA,anchor='mm')
dr.text((x0,H-50),'Underlag: Ortofoto ©Lantmäteriet, bearbetat, CC BY 4.0',font=I('Regular',20),fill=(140,130,112))
card.save(D+'vaxjo-hal18-kort.png'); card.save(D+'vaxjo-hal18-kort.jpg',quality=90)
print('ok')
