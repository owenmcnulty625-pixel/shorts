import math, numpy as np
from shorts_lib import *

def grenade(fr,cx,cy,sc=1.0,lit=0.0):
    fr.rect(cx-48*sc,cy-95*sc,cx+48*sc,cy+95*sc,(70,74,82))
    fr.rect(cx-48*sc,cy-95*sc,cx-30*sc,cy+95*sc,(110,114,124))
    fr.rect(cx-40*sc,cy-120*sc,cx+40*sc,cy-95*sc,(52,54,60))
    fr.rect(cx-6*sc,cy-150*sc,cx+6*sc,cy-120*sc,(150,150,155))
    fr.circle(cx+34*sc,cy-150*sc,26*sc,(170,170,176),max(2,int(6*sc)))
    fr.poly([(cx+48*sc,cy-110*sc),(cx+80*sc,cy-60*sc),(cx+72*sc,cy+10*sc),(cx+48*sc,cy-40*sc)],(95,98,108))
    for k in range(5): fr.rect(cx-48*sc,cy-60*sc+k*34*sc,cx+48*sc,cy-54*sc+k*34*sc,(40,42,48))
    if lit>0: fr.glow(cx,cy,260*sc,(255,245,220),lit)

def s_hook(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([6,7,12],np.float32)
    n=int(10+u*160)
    rr=np.random.default_rng(3)
    for k in range(min(n,170)):
        x=rr.random()*W; y=120+rr.random()*620; ph=rr.random()*6
        fr.glow(x,y,10+3*math.sin(T*9+ph),(255,170,60),0.55)
        fr.circle(x,y+10,3,(255,230,160))
    fr.tilt=math.sin(T*1.4)*2
    grenade(fr,360,430+math.sin(T*2)*8,1.35,lit=min(u/d,1)*0.9)
    s=ease_back((u-0.15)/0.35)
    fr.text("FLASHBANG",360,130,86,(255,235,150),s,glowcol=(255,160,40))
    fr.shake=3*math.exp(-u*5)

def s_senses(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([6,8,16],np.float32)
    # eye
    cx,cy=360,290
    fr.glow(cx,cy,200,(60,90,200),0.5)
    cv2.ellipse(fr.img,(cx,cy),(190,100),0,0,360,(235,235,240),-1,cv2.LINE_AA)
    look=math.sin(T*2)*28
    fr.circle(cx+look,cy,78,(60,130,200)); pu=38+18*math.sin(T*5)
    fr.circle(cx+look,cy,pu,(5,5,8)); fr.circle(cx+look-24,cy-26,14,(255,255,255))
    cv2.ellipse(fr.img,(cx,cy),(190,100),0,0,360,(20,20,26),6,cv2.LINE_AA)
    fr.text("SIGHT",cx,470,56,(180,210,255),ease_back((u-0.5)/0.3))
    # sound waves
    cx,cy=360,610
    for k in range(5):
        r=(((T*130)+k*50)%250)+10; fr.ring(cx,cy,r,7,(255,140,60),max(0,1-r/285))
    fr.circle(cx,cy,26,(255,200,120)); 
    fr.text("SOUND",cx,780,56,(255,190,120),ease_back((u-1.2)/0.3))

def s_flash(fr,u,d,T):
    p=min(u/d,1)
    fr.img[:]=fr.img*0+np.array([4,4,8],np.float32)
    fr.glow(360,430,80+p**1.6*900,(255,250,235),1.0+p*2)
    fr.glow(360,430,50,(255,255,255),2.0)
    n=int(1000000*ease_out(p*1.15)); n=min(n,1000000)
    fr.text(f"{n:,}+",360,430,84+14*math.sin(T*30)*(p>0.4),(30,30,40) if p>0.35 else (255,255,255),1.0)
    fr.text("CANDELA",360,540,60,(40,40,50) if p>0.35 else (255,255,255),1.0)
    fr.flash=0.0 if p<0.7 else 0.5*math.sin(min((p-0.7)/0.3,1)*math.pi*0.5)
    fr.shake=2+8*p; fr.aberr=4*p

def s_retina(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([4,3,8],np.float32)
    cx,cy=360,400
    # eye closeup
    cv2.ellipse(fr.img,(cx,cy),(300,170),0,0,360,(225,215,215),-1,cv2.LINE_AA)
    fr.circle(cx,cy,120,(60,120,170)); fr.circle(cx,cy,50,(4,4,6))
    cv2.ellipse(fr.img,(cx,cy),(300,170),0,0,360,(15,10,14),8,cv2.LINE_AA)
    # afterimage blob drifting
    fade=math.exp(-u*0.5)
    bx=cx+math.sin(T*1.2)*90*(1-fade)+40; by=cy-30+math.cos(T*0.9)*60*(1-fade)
    fr.glow(bx,by,150+40*(1-fade),(140,255,160),1.1*fade)
    fr.glow(bx,by,90,(230,120,255),0.9*fade)
    fr.glow(bx,by,40,(255,255,255),1.5*fade)
    fr.flash=max(0,0.9-u*2.2)
    fr.text("FLASH BLINDNESS",360,700,58,(255,255,255),ease_back((u-0.8)/0.3))

def s_bang(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([10,5,4],np.float32)
    for k in range(7):
        r=(u*520-k*80)
        if r>0: fr.ring(360,400,r,18,(255,150,70),max(0,1-r/700)*1.2)
    fr.glow(360,400,160,(255,150,60),0.8*math.exp(-u*2))
    # dB meter
    p=ease_out(u/1.6); db=int(180*p)
    fr.rect(300,200,420,200+10,(30,30,34))
    top=int(700-p*500)
    col=(255,int(220-p*180),40)
    fr.rect(300,700,420,top,col)
    cv2.rectangle(fr.img,(300,200),(420,700),(210,210,215),4,cv2.LINE_AA)
    fr.text(f"{db} dB",360,150,96,(255,255,255),1+0.05*math.sin(T*40)*(p>0.9))
    fr.shake=12*math.exp(-u*3); fr.aberr=5*math.exp(-u*3)

def s_ladder(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([8,8,12],np.float32)
    rows=[("Talking",60),("Rock concert",110),("Pain starts",125),("Flashbang",175)]
    for i,(nm,db) in enumerate(rows):
        a=ease_out((u-i*0.07)/0.25); y=720-int((db-40)*4.1)
        w=int((db-30)*3.1*a)
        col=(80,200,120) if db<100 else (255,170,50) if db<150 else (255,60,50)
        fr.rect(80,y-24,80+w,y+24,col)
        fr.text(f"{nm} {db}",80+w+10+ (200 if False else 0),y,34,(255,255,255),1.0)
        if a<0.2: fr.texts.pop()
    fr.glow(500,160,220,(255,40,30),0.4+0.2*math.sin(T*10))

def s_dizzy(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([10,10,16],np.float32)
    fr.tilt=math.sin(T*2.2)*14+ math.sin(T*0.7)*8
    for k in range(9):
        fr.rect(40+k*75,150+math.sin(T*2+k)*40,70+k*75,760+math.cos(T*2+k)*40,(60+k*8,66+k*6,90))
    fr.glow(360,430,300,(120,140,255),0.3)
    fr.aberr=10+6*math.sin(T*3); fr.grain=14
    fr.text("DISORIENTED",360+math.sin(T*3)*20,420,76,(255,255,255),1.0,rot=math.sin(T*2)*6)
    fr.text("DISORIENTED",360-math.sin(T*3)*20+14,432,76,(255,80,80),1.0,rot=-math.sin(T*2)*6,alpha=0.5)

def s_gram(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([6,7,10],np.float32)
    for k in range(6):
        r=((T*160)+k*90)%540; fr.ring(360,400,r,14,(255,220,150),max(0,1-r/560)*0.9)
    fr.glow(360,400,90,(255,200,120),0.9)
    fr.circle(360,400,7,(255,255,255))
    fr.text("4.5 g",360,620,130,(255,255,255),ease_back((u-0.2)/0.4),glowcol=(255,160,40))
    fr.text("that's it.",360,720,46,(200,200,210),ease_out((u-1.0)/0.4))

def s_warn(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([14,4,4],np.float32)
    p=1+0.06*math.sin(T*8)
    fr.glow(360,400,260,(255,40,30),0.6)
    fr.poly([(360,220),(560,560),(160,560)],(255,60,40))
    fr.poly([(360,275),(500,520),(220,520)],(20,6,6))
    fr.text("!",360,430,200,(255,70,50),p)
    fr.text("LESS-LETHAL",360,640,70,(255,255,255),ease_back((u-0.2)/0.3))
    fr.text("≠ HARMLESS",360,730,70,(255,90,70),ease_back((u-0.9)/0.3))
    fr.shake=2*math.exp(-u*3)

def s_cta(fr,u,d,T):
    fr.img[:]=fr.img*0+np.array([6,8,16],np.float32)
    for k in range(5):
        r=((T*110)+k*70)%350; fr.ring(360,420,r,8,(120,170,255),max(0,1-r/360))
    fr.text("NEW WEIRD FACT",360,380,70,(255,255,255),ease_back(u/0.4))
    fr.text("EVERY DAY",360,470,70,(255,220,100),ease_back((u-0.2)/0.4))

lines=[
 dict(text="One tiny grenade can blind you with over a million candles of light.",scene=s_hook,sfx=[('hit',0.2,0.6)]),
 dict(text="It's called a flashbang. And it's built to overload your senses.",scene=s_senses,sfx=[('tick',0.5,0.1),('tick',1.2,0.1)]),
 dict(text="The flash hits first. Over a million candela, right in your face.",scene=s_flash,sfx=[('riser',0.0,2.8),('boom',2.9,1.2)]),
 dict(text="Your retina overloads. That's why you see a glowing blob long after the light is gone.",scene=s_retina,sfx=[('ring',0.3,3.5)]),
 dict(text="Then comes the bang. One seventy to one eighty decibels.",scene=s_bang,sfx=[('boom',0.0,1.4)]),
 dict(text="Pain starts around one twenty.",scene=s_ladder,sfx=[('hit',0.1,0.5)]),
 dict(text="Your ears ring. Your balance fails. You can't tell which way is up.",scene=s_dizzy,sfx=[('ring',0.0,4.0)]),
 dict(text="All of that, from a charge weighing just four and a half grams.",scene=s_gram,sfx=[('hit',0.6,0.5)]),
 dict(text="It's called less lethal. That doesn't mean harmless.",scene=s_warn,sfx=[('boom',0.0,1.0)]),
 dict(text="Follow for a new weird fact every day.",scene=s_cta),
]
if __name__=="__main__":
    import sys
    dur=build(lines,'flash.mp4',mood='hype')
    print(dur)
