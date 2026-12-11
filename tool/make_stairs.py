import math, numpy as np
from shorts_lib import *

def dark(fr,c=(5,5,9),c2=(1,1,3)):
    t=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    fr.img[:]=(np.array(c,np.float32)*(1-t)+np.array(c2,np.float32)*t)*np.ones((1,W,1),np.float32)

def stairs(fr,n=14,hl=None,hlcol=(255,60,40),base=(46,50,60),yb=770,reveal=99,cx=360):
    y=yb; h=62
    for k in range(n):
        if k>=reveal: break
        w=640-k*26; hh=h*(1-k*0.035)
        col=hlcol if hl==k else tuple(int(c*(0.75+0.25*(1-k/n))) for c in base)
        fr.rect(cx-w/2,y-hh,cx+w/2,y,col)
        fr.rect(cx-w/2,y-hh,cx+w/2,y-hh+7,tuple(min(255,c+40) for c in col))
        y-=hh
    return y

def h_house(fr,u,d,T):
    dark(fr,(14,12,26),(4,4,10)); fr.glow(560,170,120,(200,210,255),0.8); fr.circle(560,170,40,(235,240,255))
    fr.stars(60,5,0.5,T)
    fr.poly([(80,780),(80,470),(360,280),(640,470),(640,780)],(8,8,12))
    fr.poly([(60,480),(360,250),(660,480),(640,500),(360,300),(80,500)],(6,6,9))
    for (x,y) in [(170,560),(470,560),(170,680)]:
        fr.rect(x,y,x+80,y+90,(235,190,90) if (x,y)!=(470,560) else (30,30,40)); fr.glow(x+40,y+45,90,(255,190,80),0.35)
    fr.rect(310,650,410,780,(30,20,16)); fr.rect(0,780,720,820,(4,5,6))
    fr.text("13 STAIRS",360,150,92,(255,255,255),ease_back((u-0.9)/0.35),glowcol=(120,140,255))
    fr.punch=0.0004*T*60

def h_count14(fr,u,d,T):
    dark(fr); top=stairs(fr,14,hl=None,reveal=int(1+u*9))
    for k in range(min(int(u*7)+1,13)):
        pass
    p=(u-1.4)/0.35
    fr.text("13",360,150,130,(220,220,230),ease_out(1-p) if p>0 else 1)
    if p>0:
        fr.text("14",360,150,170,(255,50,40),ease_back(p),glowcol=(255,0,0)); fr.shake=8*math.exp(-(u-1.4)*5); fr.aberr=6*math.exp(-(u-1.4)*5)
        fr.glow(360,150,200,(255,20,20),0.5)

def h_bed(fr,u,d,T):
    dark(fr,(8,9,16),(2,2,5)); fr.tilt=math.sin(T*0.9)*3
    fr.rect(180,200,540,520,(30,34,52)); fr.glow(360,360,260,(130,150,220),0.35)
    fr.rect(355,200,365,520,(6,6,10)); fr.rect(180,355,540,365,(6,6,10)); fr.circle(430,300,38,(220,230,255))
    fr.rect(0,640,720,820,(12,12,18)); fr.rect(40,600,420,700,(26,24,34))
    fr.dark=0.7+0.3*abs(math.sin(T*0.8))
    fr.text("just half asleep...",360,120,48,(170,175,200),ease_out(u/0.5))

def h_flash(fr,u,d,T):
    dark(fr,(2,2,4),(0,0,2))
    sw=math.sin(T*1.3)*60
    stairs(fr,14,base=(60,64,74),reveal=14)
    fr.img*=0.15
    for k in range(6): fr.glow(360+sw*(1-k*0.1),820-k*95,150-k*14,(255,245,210),0.5)
    fr.poly([(360,1000),(150+sw,250),(570+sw,250)],(40,40,36))
    fr.glow(360,1020,60,(255,250,230),1.0)
    n=1+int(min(u/d,1)*13)
    fr.text(str(n),360,120,130,(255,255,255),1.0)
    fr.tilt=math.sin(T*3)*1.5

def h_14(fr,u,d,T):
    dark(fr); stairs(fr,14,hl=13,reveal=14)
    for i,(txt,t0) in enumerate([("12",0.0),("13",0.7),("14",1.4)]):
        a=ease_back((u-t0)/0.25)
        fr.text(txt,200+i*160,130,120 if txt!="14" else 150,(255,255,255) if txt!="14" else (255,50,40),a)
    if u>1.4: fr.shake=6*math.exp(-(u-1.4)*6); fr.glow(360,200,200,(255,30,20),0.4)

def h_warm(fr,u,d,T):
    dark(fr,(10,6,4),(2,1,1))
    fr.rect(40,500,680,700,(60,36,26)); fr.rect(40,500,680,520,(110,70,44))
    fr.rect(120,420,600,500,(46,40,40)); fr.rect(180,360,540,420,(40,36,36))
    for k in range(14): fr.glow(120+k*35,600+math.sin(T*3+k)*8,80,(255,120,40),0.35+0.15*math.sin(T*5+k))
    fr.glow(360,600,320,(255,110,30),0.45)
    fr.text("WIDER",360,200,86,(255,255,255),ease_back((u-0.3)/0.3))
    fr.text("AND WARM",360,300,86,(255,140,60),ease_back((u-1.6)/0.3),glowcol=(255,60,0))
    fr.shake=1.5

def phone(fr,cx,cy,w,h,col=(18,18,22)):
    fr.rect(cx-w/2,cy-h/2,cx+w/2,cy+h/2,(90,92,100)); fr.rect(cx-w/2+10,cy-h/2+10,cx+w/2-10,cy+h/2-10,col)

def h_rec(fr,u,d,T):
    dark(fr,(6,6,10),(2,2,4))
    phone(fr,360,420,380,700)
    stairs(fr,14,base=(46,50,60),reveal=14,yb=700,cx=360) if False else None
    # tiny stairs in phone
    y=690
    for k in range(14):
        w=330-k*13; hh=34*(1-k*0.03); fr.rect(360-w/2,y-hh,360+w/2,y,(50+k*4,54+k*4,64+k*4)); y-=hh
    on=int(T*2)%2==0
    if on: fr.circle(210,120,14,(255,30,30))
    fr.text("REC",290,120,40,(255,255,255))
    s=int(u*10); fr.text(f"00:0{s//10%10}:{s%10}0",500,120,36,(255,255,255))
    fr.shake=1+0.5*math.sin(T*8)

def h_thirteen(fr,u,d,T):
    dark(fr,(6,6,10),(2,2,4))
    phone(fr,360,420,380,700,(10,10,14))
    y=690; stop=13
    for k in range(14):
        w=330-k*13; hh=34*(1-k*0.03)
        fr.rect(360-w/2,y-hh,360+w/2,y,(50+k*4,54+k*4,64+k*4)); y-=hh
    p=min(u/d,1); ypos=690-p*330
    fr.circle(360,min(ypos,690-13*30),10,(255,255,255))
    fr.text("13 STEPS",360,100,64,(255,255,255),1.0)
    fr.text("nothing wrong",360,760,40,(170,200,170),ease_out(u/0.6))

def figure(fr,cx,cy,sc,col=(1,1,2)):
    fr.circle(cx,cy-120*sc,45*sc,col); fr.poly([(cx-60*sc,cy-70*sc),(cx+60*sc,cy-70*sc),(cx+80*sc,cy+160*sc),(cx-80*sc,cy+160*sc)],col)
    fr.poly([(cx-60*sc,cy-60*sc),(cx-130*sc,cy+210*sc),(cx-105*sc,cy+215*sc),(cx-45*sc,cy)],col)
    fr.poly([(cx+60*sc,cy-60*sc),(cx+130*sc,cy+210*sc),(cx+105*sc,cy+215*sc),(cx+45*sc,cy)],col)

def h_emerge(fr,u,d,T):
    dark(fr,(24,26,32),(4,4,8)); stairs(fr,14,hl=13,hlcol=(120,70,40),reveal=14,base=(70,74,86))
    p=ease_out(u/(d*0.9))
    fr.glow(360,260,260,(160,170,200),0.35)
    figure(fr,360,640-(1-p)*60,0.9+0.5*p)
    fr.glow(335,590-(1-p)*60,10+6*p,(255,255,255),1.4); fr.glow(385,590-(1-p)*60,10+6*p,(255,255,255),1.4)
    fr.aberr=3+8*p*abs(math.sin(T*9)); fr.grain=9
    fr.dark=0.85+0.15*(math.sin(T*25)>0)

def h_face(fr,u,d,T):
    dark(fr,(5,5,6),(0,0,1))
    cx,cy=360,380
    fr.glow(cx,cy,330,(120,130,150),0.25)
    cv2.ellipse(fr.img,(cx,cy),(175,235),0,0,360,(200,196,190),-1,cv2.LINE_AA)
    for sx in (-1,1):
        cv2.ellipse(fr.img,(cx+sx*68,cy-30),(34,22),0,0,360,(5,5,6),-1,cv2.LINE_AA)
        fr.glow(cx+sx*68,cy-30,16,(255,255,255),0.9)
    sm=ease_out((u-0.9)/0.6)
    cv2.ellipse(fr.img,(cx,cy+70),(int(10+130*sm),int(10+80*sm)),0,5,175,(10,5,6),-1,cv2.LINE_AA)
    for k in range(-5,6): fr.line((cx+k*22*sm,cy+82),(cx+k*22*sm,cy+82+60*sm*(1-abs(k)/7)),(225,220,205),3)
    fr.aberr=4+6*math.exp(-(u-0.9)*3) if u>0.9 else 2
    fr.shake=3*(u>0.9)*math.exp(-(u-0.9)*3); fr.grain=10
    fr.dark=0.8+0.2*(math.sin(T*18)>-0.3)

def h_end(fr,u,d,T):
    dark(fr,(3,3,5),(0,0,1))
    fr.rect(180,150,540,760,(22,18,16)); fr.rect(190,160,530,750,(34,28,24))
    fr.circle(480,460,10,(150,130,90))
    fr.rect(185,745,535,765,(255,210,120)); fr.glow(360,760,260,(255,200,110),0.6)
    for k in range(5):
        a=u*1.8-k*0.55
        if a>0: fr.rect(260+k*40,752,330+k*40,770,(6,6,8))
    n=min(int(u*2.2)+1,6)
    for k in range(n): fr.text(["ONE","TWO","THREE","FOUR","FIVE","SIX"][k],360,60+k*0.1,1,(0,0,0),0.0)
    fr.text(["1","2","3","4","5","6"][min(int(u*1.8),5)],360,1000/4,140,(255,60,50),1.0,glowcol=(255,0,0))
    fr.shake=2+2*math.sin(T*10); fr.aberr=3; fr.dark=0.75+0.25*(math.sin(T*14)>0)

lines=[
 dict(text="My new house has thirteen stairs. I counted them the day we moved in.",scene=h_house,sfx=[('hit',0.2,0.5)]),
 dict(text="Last night, I went down for water. I counted again. Fourteen.",scene=h_count14,sfx=[('sting',2.7,1.2)]),
 dict(text="I told myself I was half asleep.",scene=h_bed,sfx=[('whisper',0.2,1.8)]),
 dict(text="Tonight, I counted on the way down, with my flashlight on.",scene=h_flash,sfx=[('tick',0.4,0.1),('tick',1.0,0.1),('tick',1.6,0.1),('tick',2.2,0.1),('tick',2.8,0.1)]),
 dict(text="Twelve. Thirteen. Fourteen.",scene=h_14,sfx=[('tick',0.0,0.1),('tick',0.7,0.1),('boom',1.4,1.0)]),
 dict(text="The extra step is at the bottom. It's wider than the others. And it's warm.",scene=h_warm,sfx=[('whisper',3.0,1.8)]),
 dict(text="I filmed the whole walk on my phone. Back upstairs, I watched it.",scene=h_rec,sfx=[('tick',0.2,0.1)]),
 dict(text="On screen, I stop at thirteen. Everything looks normal.",scene=h_thirteen),
 dict(text="But the camera keeps rolling. And something steps out of the dark onto the fourteenth step.",scene=h_emerge,sfx=[('riser',0.0,3.0),('hit',3.6,0.6)]),
 dict(text="It looks right at the lens. It has my face. And it's smiling.",scene=h_face,sfx=[('sting',1.0,1.5),('boom',1.0,1.2)]),
 dict(text="I'm in my bedroom now. The door is locked. And I can hear it climbing, counting every step.",scene=h_end,sfx=[('tick',3.0,0.1),('tick',4.0,0.1),('tick',5.0,0.1),('whisper',2.0,3.0)]),
]
if __name__=="__main__":
    print(build(lines,'stairs.mp4',mood='dark',speed=0.93,tail=1.6))
