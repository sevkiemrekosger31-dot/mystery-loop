"""Motion inserts for on-screen evidence and the outdoor premiere."""
from functools import lru_cache
from math import sin, cos, pi
from PIL import Image, ImageDraw
from daylight import face, INK, GOLD, MILK

def label(d,xy,value,sz,width,color=INK):
    while sz>18 and d.textlength(value,font=face(sz))>width:
        sz-=1
    d.text(xy,value,font=face(sz),anchor="mm",fill=color)

def show(im,shot,t,p):
    d=ImageDraw.Draw(im,"RGBA")
    heading,a,b=shot["card"]
    y=497+round(13*cos(p*pi))
    if shot.get("premiere") and heading=="BOX OFFICE":
        # A live seat map, eight rows of ten, sold to one buyer.
        d.rounded_rectangle((67,y-283,629,y+290),36,(17,20,44,248),GOLD,4)
        label(d,(348,y-214),"SOLD OUT",69,492,GOLD)
        label(d,(348,y-142),"80 SEATS   /   1 BUYER",34,505,MILK)
        for row in range(8):
            for col in range(10):
                x=108+col*48+int(col>=5)*16
                yy=y-86+row*43
                c=("#ff6354" if row*10+col < (p+.1)*145 else "#814658")
                d.rounded_rectangle((x,yy,x+32,yy+25),7,c)
                d.rounded_rectangle((x-2,yy+21,x+34,yy+29),3,"#ff9981" if c=="#ff6354" else c)
        return im
    if shot["prop"]=="phone":
        d.rounded_rectangle((102,y-274,590,y+307),41,INK,"#c2c5d1",5)
        d.rounded_rectangle((119,y-256,573,y+289),31,"#e0eff0")
        d.rounded_rectangle((276,y-243,416,y-226),9,INK)
        label(d,(346,y-150),heading,39,416)
        d.line((141,y-95,549,y-95),"#97b6c2",3)
        d.rounded_rectangle((139,y-47,549,y+152),29,"#123955")
        d.polygon([(183,y+134),(147,y+179),(152,y+96)],"#123955")
        label(d,(344,y+11),a,46,375,"white")
        label(d,(344,y+87),b,48,375,GOLD)
        d.rounded_rectangle((266,y+253,426,y+265),8,INK)
    else:
        d.rounded_rectangle((69,y-194,629,y+223),20,INK)
        d.rounded_rectangle((65,y-204,624,y+210),20,MILK,INK,5)
        d.rounded_rectangle((95,y-169,595,y-83),9,"#a5322c")
        label(d,(345,y-128),heading,41,462,MILK)
        label(d,(345,y-8),a,56,470)
        d.rectangle((102,y+43,102+int(482*min(1,p*4)),y+135),GOLD)
        label(d,(345,y+82),b,56,475)
        d.line((110,y+167,571,y+167),"#bc9970",3)
    return im

@lru_cache(2)
def block():
    im=Image.new('RGB',(720,1280),'#14253c')
    d=ImageDraw.Draw(im)
    for j in range(540):
        k=j/540
        d.line((0,j,720,j),(int(27+195*k),int(26+70*k),int(64+48*k)))
    for j in range(68):
        u,v=j*83%720,j*171%329
        d.ellipse((u,v,u+2,v+2),'#ecddc8')
    d.ellipse((531,89,603,161),'#fff7b3')
    d.ellipse((549,81,621,153),'#5a334f')
    for j in range(15):
        left=j*53-5
        top=225+(j*57)%160
        d.rectangle((left,top,left+54,888),'#2f2944')
        for y in range(top+17,601,37):
            d.rectangle((left+7,y,left+15,y+12),'#ffc778')
    d.rectangle((33,321,687,829),'#774040')
    for y in range(340,815,21):
        for x in range(35+(y%2)*22,660,46):
            d.rectangle((x,y,x+43,y+18),'#8b4b40')
    d.rectangle((21,302,699,326),'#35243d')
    d.rectangle((61,356,659,708),'#d9bea6')
    for j in range(5):
        x=50+j*155
        d.polygon([(x,768),(x+31,709),(x+109,709),(x+142,768)],'#181832')
        d.rounded_rectangle((x-9,752,x+150,858),12,['#64518b','#903544','#377685'][j%3],INK,4)
        for a in (x+4,x+109):
            d.rectangle((a,763,a+26,780),'#ff6543')
    return im

def screening(t,lit):
    im=block().copy()
    d=ImageDraw.Draw(im,'RGBA')
    if lit:
        d.polygon([(0,1152),(61,356),(659,356),(659,708),(0,1259)],(255,249,186,48))
        for j in range(352):
            k=j/352
            d.line((61,356+j,659,356+j),(int(39+216*k),int(110+114*k),int(179-42*k)))
        d.ellipse((153,461,306,614),'#fff8bc')
        # Short film within the film: a balloon clears the hills.
        x=408+33*sin(.6*t)
        y=495+30*cos(.73*t)
        d.ellipse((x-68,y-81,x+68,y+53),'#c63d3c')
        d.ellipse((x-44,y-81,x+44,y+53),'#ffcc61')
        d.ellipse((x-20,y-81,x+20,y+53),'#ec5e43')
        for h in (-1,1):
            d.line((x+35*h,y+41,x+15*h,y+75),INK,3)
        d.rectangle((x-19,y+70,x+19,y+89),'#533235')
        for j in range(2):
            d.polygon([(61,708)]+[(u,619+51*j+27*sin(.017*u+.22*t+j)) for u in range(61,660,2)]+[(659,708)],("#587d80","#2c4e62")[j])
        for j in range(5):
            u=95+(j*111+33*t)%518
            v=403+j*22
            h=7*sin(t*4+j)
            d.line([(u-12,v-h),(u,v+4),(u+12,v-h)],INK,3)
    # Foreground audience, drawn from behind in three depth planes.
    for row in range(3):
        for j in range(10-row*2):
            x=int((j+.5)*(720/(10-row*2))) + round(13*sin(j*2.6+row))
            y=755+row*126+int(12*sin(j*4+row)+(5 if lit else 2)*sin(t*3+j))
            r=25+9*row
            col=("#2c2944","#171730","#10142b")[row]
            d.rounded_rectangle((x-2*r,y+r,x+2*r,y+6*r),r,col)
            d.ellipse((x-r,y-r,x+r,y+r+11),col)
            if lit:
                d.arc((x-r,y-r,x+r,y+r+11),195,326,'#ffa960',3)
                if j%3==row:
                    for side in (-1,1):
                        u=x+side*(r+19+9*sin(7*t+j))
                        v=y-r+12*sin(5*t+j)
                        d.line([(x,y+r+37),(x+side*(r+25),y+r+7),(u,v)],col,12)
                        d.ellipse((u-8,v-10,u+8,v+11),col)
    return im

def insert_for(s,p,t):
    if s.get('premiere'):
        if s['beat']==6 and .20<p<.80:
            return screening(t,False)
        if (s['beat']==9 and p>.36) or (s['beat']==11 and p>.43):
            return screening(t,True)
    return None
