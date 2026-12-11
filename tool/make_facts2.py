import math, sys, numpy as np
from shorts_lib import *
from shorts_lib import _xx,_yy

def space(fr,T,seed=1,top=(4,5,16),bot=(10,6,24)):
    t=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    fr.img[:]=(np.array(top,np.float32)*(1-t)+np.array(bot,np.float32)*t)*np.ones((1,W,1),np.float32)
    fr.stars(110,seed,6,T)

def planet(fr,cx,cy,r,base,band,spin=0.0,atm=None,lightdir=(-0.6,-0.6)):
    x0,x1=int(max(0,cx-r)),int(min(W,cx+r)); y0,y1=int(max(0,cy-r)),int(min(H,cy+r))
    if x1<=x0 or y1<=y0: return
    X=_xx[y0:y1,x0:x1]-cx; Y=_yy[y0:y1,x0:x1]-cy
    rr=np.sqrt(X*X+Y*Y)/r; m=rr<1
    z=np.sqrt(np.clip(1-rr*rr,0,1))
    bands=0.5+0.5*np.sin((Y/r)*9+np.sin((X/r+spin)*3)*1.2)
    col=np.array(base,np.float32)[None,None,:]*(1-bands[...,None]*0.45)+np.array(band,np.float32)[None,None,:]*bands[...,None]*0.45
    shade=np.clip(0.25+0.9*(z*0.6+(-(X*lightdir[0]+Y*lightdir[1])/r)*0.5),0.12,1.2)
    out=col*shade[...,None]
    reg=fr.img[y0:y1,x0:x1]; reg[m]=out[m]
    if atm: fr.glow(cx,cy,r*1.05,atm,0.35)

def sun(fr,cx,cy,r,T):
    fr.glow(cx,cy,r*2.2,(255,200,80),0.8); fr.circle(cx,cy,r,(255,235,150)); fr.glow(cx,cy,r,(255,255,230),0.9)

def counter(fr,txt,y,size=130,col=(255,255,255),sc=1.0,glow=None): fr.text(txt,360,y,size,col,sc,glowcol=glow)

# ------------------------------- VENUS -------------------------------
def v1(fr,u,d,T):
    space(fr,T,1); fr.glow(360,400,260,(255,170,70),0.35)
    planet(fr,360,400+math.sin(T*1.5)*6,190,(235,170,90),(205,120,60),spin=T*0.15,atm=(255,190,100))
    fr.text("VENUS",360,130,100,(255,210,140),ease_back(u/0.4),glowcol=(255,120,30))
def v2(fr,u,d,T):
    space(fr,T,2); planet(fr,360,350,165,(235,170,90),(205,120,60),spin=T*0.1,atm=(255,190,100))
    a=T*0.35; xs=360+math.sin(a)*165*0.85
    if math.cos(a)>0: fr.glow(xs,350,26,(60,20,10),0.9)
    n=int(243*ease_out(min(u/(d*0.8),1)))
    counter(fr,str(n),640,150,(255,210,140),glow=(255,120,30)); fr.text("EARTH DAYS = 1 DAY",360,730,40,(230,230,240))
def v3(fr,u,d,T):
    space(fr,T,3); sun(fr,360,360,52,T); fr.ring(360,360,170,3,(150,160,200),0.6)
    a=-math.pi/2+u/ d*2*math.pi*1.0
    px,py=360+math.cos(a)*170,360+math.sin(a)*170
    for k in range(18): 
        b=a-k*0.07; fr.glow(360+math.cos(b)*170,360+math.sin(b)*170,8,(255,170,80),0.25*(1-k/18))
    planet(fr,px,py,30,(235,170,90),(205,120,60))
    n=int(225*ease_out(min(u/(d*0.8),1)))
    counter(fr,str(n),640,150,(130,190,255),glow=(60,120,255)); fr.text("EARTH DAYS = 1 YEAR",360,730,40,(230,230,240))
def v4(fr,u,d,T):
    space(fr,T,4)
    a=ease_out(u/0.8); b=ease_out((u-0.4)/0.8)
    fr.text("DAY",120,330,46,(255,210,140),1.0); fr.rect(180,300,180+int(480*a*243/243),360,(255,150,60))
    fr.text("YEAR",120,500,46,(130,190,255),1.0); fr.rect(180,470,180+int(480*b*225/243),530,(80,140,255))
    fr.text("243",180+int(480*a)-50,330,44,(255,255,255),1.0) if a>0.95 else None
    fr.text("225",180+int(480*b*225/243)-50,500,44,(255,255,255),1.0) if b>0.95 else None
    if u>1.3: fr.text("?!",360,680,170,(255,255,255),ease_back((u-1.3)/0.3),glowcol=(255,120,30)); fr.shake=4*math.exp(-(u-1.3)*5)
def v5(fr,u,d,T):
    space(fr,T,5,(30,10,10),(110,50,30))
    p=ease_out(u/(d*0.9)); sx=-60+p*230
    fr.glow(sx,520-p*40,190,(255,170,80),0.8); fr.circle(sx,520-p*40,60,(255,235,170))
    fr.poly([(0,560),(180,540),(360,570),(540,545),(720,565),(720,820),(0,820)],(40,22,18))
    fr.text("WEST",90,640,52,(255,255,255),ease_back((u-0.3)/0.3)); fr.text("EAST",630,640,52,(200,200,210),1.0)
    fr.text("SUNRISE",360,230,86,(255,220,150),ease_back((u-0.6)/0.3),glowcol=(255,120,30))
def v6(fr,u,d,T):
    space(fr,T,6,(30,6,4),(70,14,6)); p=ease_out(u/(d*0.85))
    fr.glow(360,520,340,(255,70,20),0.35+0.45*p)
    fr.rect(335,140,385,610,(40,30,34)); fr.circle(360,640,64,(255,60,40)); fr.rect(345,610-int(450*p),375,640,(255,60,40))
    cv2.rectangle(fr.img,(335,140),(385,610),(230,230,235),4,cv2.LINE_AA)
    n=int(465*p); counter(fr,f"{n}°C",790-30,96,(255,235,200),glow=(255,60,20))
def v7(fr,u,d,T):
    space(fr,T,7); sun(fr,-40,380,120,T)
    planet(fr,200,380,46,(150,150,160),(110,110,120)); planet(fr,470,380,86,(235,170,90),(205,120,60),atm=(255,90,40))
    fr.glow(470,380,130,(255,60,20),0.35+0.15*math.sin(T*8))
    fr.text("MERCURY",200,490,38,(200,200,210),ease_out(u/0.4)); fr.text("CLOSER",200,535,34,(160,160,175),ease_out((u-0.5)/0.4))
    fr.text("VENUS",470,520,44,(255,210,140),ease_out((u-1.2)/0.4)); fr.text("HOTTER!",470,575,50,(255,80,50),ease_back((u-2.0)/0.3),glowcol=(255,40,0))
def v8(fr,u,d,T):
    space(fr,T,8,(14,6,24),(30,10,40)); p=ease_out(u/(d*0.8))
    top=300+p*150
    fr.rect(160,230,560,top,(150,150,170)); fr.rect(160,top,560,top+12,(210,210,225))
    h=int(300-p*110); cy=740-h//2
    fr.rect(250,740-h,470,740,(60,150,230)); fr.rect(250,740-h,470,740-h+10,(130,200,255))
    fr.rect(150,740,570,770,(120,120,135))
    for k in range(5): fr.line((250,740-h+20+k*(h/6)),(470,740-h+20+k*(h/6)),(40,110,190),3)
    fr.text("90x",360,160,120,(255,160,90),ease_back(u/0.4),glowcol=(255,90,30))
    fr.shake=3*p
def v9(fr,u,d,T):
    t=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    fr.img[:]=(np.array((30,120,200),np.float32)*(1-t*1.6).clip(0,1)+np.array((2,10,30),np.float32)*(t*1.6).clip(0,1))*np.ones((1,W,1),np.float32)
    p=ease_out(u/(d*0.9)); sy=150+p*460
    fr.glow(360,sy,160,(255,230,150),0.3)
    cv2.ellipse(fr.img,(360,int(sy)),(100,44),0,0,360,(235,200,60),-1,cv2.LINE_AA); fr.rect(340,sy-80,380,sy-30,(235,200,60)); fr.circle(330,sy,10,(40,60,90)); fr.circle(370,sy,10,(40,60,90))
    for k in range(14): fr.circle((k*53+T*10)%W,(k*97+T*60)%800,4,(180,220,255))
    fr.text("≈ 900 m",360,170,110,(255,255,255),1.0); fr.text("UNDERWATER",360,265,54,(200,230,255),1.0)
def cta(fr,u,d,T):
    space(fr,T,9)
    for k in range(5):
        r=((T*110)+k*70)%350; fr.ring(360,420,r,8,(120,170,255),max(0,1-r/360))
    fr.text("NEW WEIRD FACT",360,380,70,(255,255,255),ease_back(u/0.4)); fr.text("EVERY DAY",360,470,70,(255,220,100),ease_back((u-0.2)/0.4))

VENUS=[
 dict(text="Venus is the weirdest planet in our solar system.",scene=v1,sfx=[('hit',0.1,0.5)]),
 dict(text="One day on Venus lasts about two hundred forty three Earth days.",scene=v2,sfx=[('riser',0.0,2.5)]),
 dict(text="But one year there is only about two hundred twenty five.",scene=v3,sfx=[('riser',0.0,2.5)]),
 dict(text="That means a day on Venus is longer than its year.",scene=v4,sfx=[('boom',2.0,0.9)]),
 dict(text="It also spins backwards, so the sun rises in the west.",scene=v5,sfx=[('riser',0.0,2.0)]),
 dict(text="It's the hottest planet, around four hundred sixty degrees Celsius.",scene=v6,sfx=[('riser',0.0,3.0),('boom',3.2,0.8)]),
 dict(text="That's hotter than Mercury, even though Mercury is closer to the sun.",scene=v7,sfx=[('hit',2.0,0.5)]),
 dict(text="The air pressure is about ninety times higher than on Earth.",scene=v8,sfx=[('boom',0.0,1.0)]),
 dict(text="That's like being nearly a kilometer underwater.",scene=v9,sfx=[('ring',0.0,2.5)]),
 dict(text="Follow for a new weird fact every day.",scene=cta),
]

# ------------------------------- T. REX -------------------------------
def ty(m): return 700-m/150*540
def trex(fr,x,y,sc=1.0,col=(10,12,16),flip=1):
    def X(a): return x+a*sc*flip
    def Y(b): return y+b*sc
    cv2.ellipse(fr.img,(int(X(0)),int(Y(-70))),(int(70*sc),int(46*sc)),-15*flip,0,360,col,-1,cv2.LINE_AA)
    fr.poly([(X(-50),Y(-90)),(X(-170),Y(-60)),(X(-200),Y(-48)),(X(-60),Y(-40))],col)
    fr.poly([(X(50),Y(-100)),(X(90),Y(-150)),(X(120),Y(-170)),(X(160),Y(-165)),(X(175),Y(-140)),(X(120),Y(-128)),(X(95),Y(-100))],col)
    fr.poly([(X(-20),Y(-40)),(X(20),Y(-40)),(X(30),Y(0)),(X(55),Y(0)),(X(55),Y(10)),(X(5),Y(10)),(X(-5),Y(-20))],col)
    fr.poly([(X(-40),Y(-40)),(X(-10),Y(-40)),(X(-12),Y(0)),(X(12),Y(0)),(X(12),Y(10)),(X(-38),Y(10))],col)
    fr.poly([(X(88),Y(-84)),(X(112),Y(-80)),(X(112),Y(-66)),(X(96),Y(-70))],col)
def stego(fr,x,y,sc=1.0,col=(10,12,16)):
    cv2.ellipse(fr.img,(int(x),int(y-70*sc)),(int(95*sc),int(48*sc)),0,0,360,col,-1,cv2.LINE_AA)
    fr.poly([(x-85*sc,y-85*sc),(x-190*sc,y-60*sc),(x-85*sc,y-55*sc)],col)
    fr.poly([(x+80*sc,y-95*sc),(x+150*sc,y-80*sc),(x+160*sc,y-60*sc),(x+80*sc,y-60*sc)],col)
    for k in range(7):
        px=x-70*sc+k*24*sc; ph=40*sc*(1-abs(k-3)/5)+16*sc
        fr.poly([(px-12*sc,y-108*sc+abs(k-3)*3*sc),(px,y-108*sc-ph),(px+12*sc,y-108*sc+abs(k-3)*3*sc)],(200,90,60))
    for lx in (-60,-20,40,75): fr.rect(x+lx*sc-9*sc,y-35*sc,x+lx*sc+9*sc,y,col)
def tbg(fr,T): 
    t=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    fr.img[:]=(np.array((250,170,90),np.float32)*(1-t)+np.array((60,40,70),np.float32)*t)*np.ones((1,W,1),np.float32)
def timeline(fr,upto=None):
    fr.rect(196,ty(150),204,ty(0),(240,240,245))
    for m in (150,100,50,0):
        fr.rect(180,ty(m)-2,220,ty(m)+2,(240,240,245)); fr.text("NOW" if m==0 else f"{m} MYA",110,ty(m),26,(255,255,255),1.0,stroke=True)
def t1(fr,u,d,T):
    tbg(fr,T); fr.glow(360,300,300,(255,210,120),0.35)
    fr.rect(0,700,720,820,(30,22,30)); trex(fr,260+math.sin(T*2)*6,700,1.5); 
    fr.rect(520,560,590,700,(20,20,28)); fr.rect(528,568,582,680,(120,200,255)); fr.text("YOU",555,740,40,(255,255,255),ease_back((u-0.8)/0.3))
    fr.text("T. REX",360,150,110,(255,255,255),ease_back(u/0.35),glowcol=(255,120,30))
def t2(fr,u,d,T):
    tbg(fr,T); timeline(fr); a=ease_out(u/0.6)
    stego(fr,470,ty(150)+60,0.9*a); fr.circle(200,ty(150),12,(255,120,70))
    fr.text("150 MILLION",470,ty(150)+175,50,(255,255,255),ease_back((u-0.5)/0.3)); fr.text("YEARS AGO",470,ty(150)+225,40,(255,230,200),ease_back((u-0.6)/0.3))
def t3(fr,u,d,T):
    tbg(fr,T); timeline(fr); stego(fr,470,ty(150)+60,0.9); fr.circle(200,ty(150),12,(255,120,70))
    a=ease_out(u/0.6); trex(fr,470,ty(68)+70,0.9*a); fr.circle(200,ty(68),12,(120,255,150))
    fr.text("68 MYA",560,ty(68)-95,50,(255,255,255),ease_back((u-0.5)/0.3))
def bracket(fr,m0,m1,x,col,label,u,t0):
    p=ease_out((u-t0)/0.6); y0=ty(m0); y1=y0+(ty(m1)-y0)*p
    fr.rect(x,y0,x+8,y1,col); fr.rect(x-18,y0,x+8,y0+6,col); fr.rect(x-18,y1-6,x+8,y1,col)
    return label
def t4(fr,u,d,T):
    tbg(fr,T); timeline(fr); stego(fr,470,ty(150)+60,0.8); trex(fr,470,ty(68)+70,0.8); fr.circle(200,ty(150),12,(255,120,70)); fr.circle(200,ty(68),12,(120,255,150))
    bracket(fr,150,68,262,(255,70,60),"",u,0.1)
    fr.text("~80 MILLION",360,ty(110)+20,66,(255,90,70),ease_back((u-0.5)/0.3),glowcol=(0,0,0)); fr.text("YEARS APART",360,ty(110)+78,44,(255,255,255),ease_back((u-0.7)/0.3))
def t5(fr,u,d,T):
    tbg(fr,T); timeline(fr); trex(fr,470,ty(68)+70,0.8); fr.circle(200,ty(68),12,(120,255,150)); fr.circle(200,ty(0),12,(120,200,255))
    fr.rect(610,ty(0)-70,670,ty(0)-4,(20,20,28)); fr.rect(616,ty(0)-64,664,ty(0)-12,(120,200,255))
    bracket(fr,68,0,262,(80,230,130),"",u,0.2)
    fr.text("ONLY ~66",430,ty(34)+10,66,(120,255,160),ease_back((u-0.8)/0.3),glowcol=(0,0,0)); fr.text("MILLION YEARS",430,ty(34)+70,42,(255,255,255),ease_back((u-1.0)/0.3))
def t6(fr,u,d,T):
    tbg(fr,T); 
    cols=[(110,80,60),(130,95,70),(95,70,55),(120,88,64)]
    for i,c in enumerate(cols): fr.rect(0,430+i*90,720,520+i*90,c)
    for k in range(10):
        bx=170+k*38; fr.line((bx,590),(bx-6,650),(235,225,205),8)
    fr.line((140,620),(580,620),(235,225,205),10); fr.circle(610,615,26,(235,225,205)); 
    fr.rect(0,430,720,436,(60,40,30))
    trex(fr,420+math.sin(T)*10,430,1.1); fr.text("ANCIENT FOSSIL",360,170,66,(255,255,255),ease_back((u-0.5)/0.3),glowcol=(255,120,30))
def t7(fr,u,d,T):
    tbg(fr,T)
    eras=[("TRIASSIC",252,201,(220,120,90)),("JURASSIC",201,145,(90,180,140)),("CRETACEOUS",145,66,(110,140,220))]
    for i,(nm,a,b,c) in enumerate(eras):
        p=ease_out((u-i*0.35)/0.5); y0=150+(252-a)/186*560; y1=150+(252-b)/186*560
        fr.rect(180,y0,540,y0+(y1-y0)*p,c); 
        if p>0.8: fr.text(nm,360,(y0+y1)/2,44,(255,255,255),1.0)
    fr.text("NOT ONE ERA",360,100,60,(255,255,255),ease_back(u/0.3))
def t8(fr,u,d,T):
    tbg(fr,T); p=ease_out(u/(d*0.7)); n=int(100*p)
    fr.glow(360,330,300,(255,200,90),0.4); trex(fr,360,520,1.5)
    counter(fr,f"{n}+",720,150,(255,255,255),glow=(255,120,30)); fr.text("MILLION YEARS",360,810,50,(255,230,200),1.0)
def tcta(fr,u,d,T):
    tbg(fr,T)
    for k in range(5):
        r=((T*110)+k*70)%350; fr.ring(360,420,r,8,(255,230,180),max(0,1-r/360))
    fr.text("NEW WEIRD FACT",360,380,70,(255,255,255),ease_back(u/0.4)); fr.text("EVERY DAY",360,470,70,(60,30,20),ease_back((u-0.2)/0.4))

TREX=[
 dict(text="T. rex lived closer to you than to Stegosaurus.",scene=t1,sfx=[('boom',0.0,1.0)]),
 dict(text="Stegosaurus lived about a hundred and fifty million years ago.",scene=t2,sfx=[('hit',0.5,0.5)]),
 dict(text="T. rex showed up around sixty eight million years ago.",scene=t3,sfx=[('hit',0.5,0.5)]),
 dict(text="That's roughly eighty million years between them.",scene=t4,sfx=[('boom',0.5,0.8)]),
 dict(text="But from T. rex to today? Only about sixty six million.",scene=t5,sfx=[('hit',1.0,0.5)]),
 dict(text="To T. rex, Stegosaurus was already an ancient fossil.",scene=t6,sfx=[('whisper',0.2,2.0)]),
 dict(text="Dinosaurs didn't all live at the same time.",scene=t7,sfx=[('riser',0.0,2.0)]),
 dict(text="They ruled the Earth for well over a hundred million years.",scene=t8,sfx=[('boom',0.2,1.0)]),
 dict(text="Follow for a new weird fact every day.",scene=tcta),
]
if __name__=="__main__":
    which=sys.argv[1]
    if which=="venus": print(build(VENUS,'venus.mp4',mood='wonder',speed=1.0))
    else: print(build(TREX,'trex.mp4',mood='hype',speed=1.0))
