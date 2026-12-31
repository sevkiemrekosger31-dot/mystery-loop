"""Multiplane backgrounds, prop closeups and reaction cuts for the 9:16 stage."""
from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SHEETS={'coast':(2,1,['pier','lighthouse']),
        'town':(3,2,['platform','train','bookshop','alley','greenhouse','garden']),
        'district':(2,2,['cinema','projection booth','laundromat','bus stop'])}
INK='#212037'
GOLD='#ffce4a'
MILK='#fff7e2'
@lru_cache(80)
def face(sz):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz)
@lru_cache(12)
def setpiece(room,soft):
    for sheet,(cols,rows,names) in SHEETS.items():
        if room not in names:continue
        with Image.open(Path(__file__).parent/'scenery'/(sheet+'.jpg')) as atlas:
            y,x=divmod(names.index(room),cols)
            w,h=atlas.width/cols,atlas.height/rows
            im=atlas.crop((round(x*w)+4,round(y*h)+4,round((x+1)*w)-4,round((y+1)*h)-4))
            im=im.resize((792,1408),Image.Resampling.LANCZOS)
            return im.filter(ImageFilter.GaussianBlur(soft)) if soft else im
    raise ValueError(room)

def brass(d,x,y,k,tag=False):
    def pts(v):return [(x+a*k,y+b*k) for a,b in v]
    def ring(r,c):d.ellipse(pts([(-r,-r),(r,r)]),c)
    d.polygon(pts([(-12,20),(12,20),(12,109),(34,109),(34,122),(24,122),(24,133),(37,133),(37,150),(-12,150)]),'#eaa444',INK,max(2,int(4*k)))
    d.line(pts([(-5,12),(-5,143)]),'#fff6bf',int(4*k))
    for r,c in [(38,INK),(34,'#e38a33'),(30,'#ffdf70'),(24,'#ffeec2'),(21,'#935d34'),(17,INK)]:ring(r,c)
    if tag:
        d.line(pts([(0,-16),(46,21),(71,56)]),INK,8)
        d.polygon(pts([(31,60),(68,38),(112,64),(112,141),(31,141)]),'#c84438',INK,6)
        d.text((x+71*k,y+95*k),'7',fill=MILK,font=face(int(67*k)),anchor='mm')

def radio(d,x,y,k,t,on):
    def box(a,b,w,h,col,r=0):
        d.rounded_rectangle((x+k*a,y+k*b,x+k*(a+w),y+k*(b+h)),int(k*r),col,INK,max(1,int(3*k)))
    box(-169,-85,338,176,'#913f29',22)
    box(-159,-75,318,152,'#d7753e',18)
    box(-135,-54,152,108,'#392942',12)
    for j in range(7):box(-127,-47+j*14,136,7,'#f9ca72',2)
    box(35,-53,104,49,'#ffdf89',6)
    for j in range(9):
        u=x+(43+j*11)*k
        d.line((u,y-48*k,u,y-37*k),INK,3)
    u=x+k*(83+(16*sin(15*t) if on else 0))
    d.line((u,y-44*k,u,y-12*k),'#c63832',5)
    for a in (40,104):
        box(a,13,35,35,INK,17);box(a+3,16,28,28,'#edc066',14)
    if on:
        for j in range(3):
            r=(37+((j/3+t*.9)%1)*60)*k
            d.arc((x-r-58*k,y-r,x+r-58*k,y+r),151,209,MILK,5)

def insert(im,s,i,n,t,p):
    d=ImageDraw.Draw(im,'RGBA')
    def label(x,y,a,size=36,c=INK):
        d.text((x,y),a,font=face(size),fill=c,anchor='mm')
    y=537-24*sin(p*pi)
    if n==10 and i in (5,6,11):
        radio(d,350,y,1.68+.09*p,t,True)
    elif n==10 and i in (7,8,9):
        d.rounded_rectangle((73,y-206,635,y+205),26,'#773a29',INK,7)
        d.rounded_rectangle((88,y-193,620,y+187),12,MILK)
        label(354,y-131,'STATION LOG',39)
        for j,a in enumerate(['FRI    7 PM     STORYTIME','FRI    7 PM     STORYTIME','FRI    7 PM     STORYTIME','FRI    7 PM     ________']):
            top=y-55+j*58
            if j==3:d.rectangle((123,top-24,123+450*min(1,p*1.55),top+24),GOLD)
            label(351,top,a,29);d.line((120,top+25,589,top+25),'#9bb3bd',2)
    elif s['prop']=='key':
        brass(d,296,y-124,2.1+p*.13,n==10)
    elif s['prop']=='letter':
        d.rounded_rectangle((111,y-124,597,y+156),10,MILK,INK,8)
        d.line([(115,y-119),(354,y+61),(594,y-119)],INK,7)
        d.ellipse((314,y+18,394,y+98),'#cf422e',INK,4)
    elif s['prop']=='cup':
        d.ellipse((438,y-53,582,y+87),None,MILK,25)
        d.rounded_rectangle((208,y-90,479,y+120),44,MILK,INK,6)
        d.ellipse((209,y-103,478,y-32),'#61392e',INK,8)
        for j in range(3):d.line([(292+50*j+12*sin(t*4+k*.4),y-100-k*6) for k in range(18)],MILK,7)
    elif s['prop']=='phone':
        d.rounded_rectangle((226,y-224,490,y+224),34,INK)
        d.rounded_rectangle((239,y-210,477,y+210),21,'#548aaa')
        if n==11:
            label(358,y-161,'BOOKSHOP',31,MILK)
            if i==7:
                d.rectangle((255,y-110,459,y+145),MILK)
                label(357,y-81,'DEED',28)
                for j,text in enumerate(("E. Ross","L. Cook","R. Hill","G. Kim","T. Hall")):
                    label(357,y-38+j*34,text,25)
            else:
                for j,text in enumerate(("Leon, bring","the blue","notebook.")):
                    label(357,y-49+j*39,text,26,MILK)
            return im
        for j in range(3):
            if p>.23*j:d.rounded_rectangle((257+20*(j%2),y-127+75*j,437+20*(j%2),y-77+75*j),18,MILK if j%2 else GOLD)
    else:
        d.rectangle((144,y-180,564,y+210),MILK,INK,4)
        d.rectangle((164,y-160,544,y+142),'#a7d5de')
        for x in (289,420):
            d.ellipse((x-64,y+16,x+64,y+137),'#c24f42' if x<350 else '#306a74')
            d.ellipse((x-54,y-74,x+54,y+36),'#f2bb89',INK,5)
            for a in (-19,19):d.ellipse((x+a-4,y-18,x+a+4,y-4),INK)
    return im

def caption(im,phrase,progress):
    d=ImageDraw.Draw(im)
    tokens=phrase.split()
    if not tokens:return im
    size=50
    while size>28 and d.textlength(phrase,font=face(size))>570:size-=1
    f=face(size)
    width=d.textlength(phrase,font=f);x=340-width/2
    j=min(len(tokens)-1,int(progress*len(tokens)))
    for k,a in enumerate(tokens):
        d.text((x,947),a,fill=GOLD if j==k else 'white',stroke_width=6,stroke_fill=INK,font=f,anchor='lm')
        x+=d.textlength(a+' ',font=f)
    return im

def shot(actor,s,i,n,t,p,talking,phrase,progress,elapsed):
    room=s['room']
    # Start on the evidence, revisit it as the line changes its meaning.
    macro=(i==0 and t<1.18) or (i==1 and p>.48) or (i==7 and .18<p<.81) or (i==11 and p>.73 and n==10) or (n==10 and i==5 and p<.45)
    if 'beat' in s:
        from evidence import insert_for
        scene=insert_for(s,p,elapsed)
        if scene is not None:return caption(scene,phrase,progress)
        macro='card' in s and (i==0 and p<.74 or i>0 and p<.82)
    side=1 if s['actor']=='man' else -1
    close=i in (2,3,6,9,10) or (i==0 and not macro)
    reaction=i in (3,6,9) and p>.73
    if 'beat' in s:
        close=i not in (4,5,8) and not macro
        reaction=(i in (1,4,7,10) and p>.75) or ('card' in s and i!=0 and not macro)
    u=elapsed
    angle=side*(-1 if reaction else 1)
    z=(1.78+.14*p if close else 1.03+.05*p if i in (4,5,11) else 1.19+.07*sin(p*pi))
    if macro:z=1.3
    w,h=720/z,1280/z
    l=(720-w)*(.5-angle*(.38 if close else .19))
    top=(1280-h)*(.364 if close else .40)
    bg=setpiece(room,10 if macro else 2 if close else 0)
    if 'beat' in s and close:
        l=0 if angle==1 else 720-w
        top=(1280-h)*.34
    x=36+l*.68+17*sin(.55*u)
    y=56+top*.74+6*sin(.33*u)
    im=bg.resize((720,1280),Image.Resampling.BILINEAR,box=(x,y,x+w,y+h))
    if macro and 'card' in s:
        from evidence import show
        return caption(show(im,s,t,p),phrase,progress)
    if macro:return caption(insert(im,s,i,n,t,p),phrase,progress)
    if s.get("premiere") and i>=5:
        im=Image.blend(im,Image.new("RGB",im.size,"#271b53"),.32)
    if s.get("premiere") and i==4 and p>.50:
        return caption(im,phrase,progress)
    layer=Image.new('RGBA',(720,1280))
    d=ImageDraw.Draw(layer)
    if room=='pier':
        for j in range(4):
            xx=(93*j+36*u)%910-90;yy=209+40*cos(j*5+u*.5);a=9*sin(u*5+j)
            d.line([(xx-14,yy-a),(xx-6,yy-3),(xx,yy+3),(xx+8,yy-3),(xx+14,yy-a)],INK,3)
    for who in (-side,side):
        xc=360-166*who
        if who==side and s['move']=='enter':xc-=who*315*(1-min(1,t/1.44))
        d.ellipse((xc-85,932,xc+88,968),(75,33,44,79))
        actor(d,360-166*who,who,who==side,s,t,p,talking and who==side,n)
    if room=='lighthouse' and n==10:
        d.rounded_rectangle((244,802,475,969),8,'#924828',INK,5)
        d.rounded_rectangle((228,781,491,814),7,'#cb7437',INK,4)
        radio(d,360,732,.62,u,i in (5,6,11))
    im=Image.alpha_composite(im.convert('RGBA'),layer.resize((720,1280),Image.Resampling.BILINEAR,box=(l,top,min(720,l+w),min(1280,top+h)))).convert('RGB')
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(28):
        x=(j*89+22*u)%730;y=(j*163+28*sin(j+u)-11*u)%1150
        d.ellipse((x,y,x+3+j%3,y+3+j%3),(255,245,193,round(75+55*sin(j+u))))
    return caption(im,phrase,progress)
