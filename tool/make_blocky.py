"""Blocky-avatar joke animation (original characters). 30fps continuous scene."""
import math, numpy as np
import shorts_lib as L
from shorts_lib import *

SENTS=["Day one of the hardest parkour ever.",
       "Seven jumps. No checkpoints. Pure focus.",
       "I made it! I'm a legend!",
       "The elevator was right there the whole time."]
segs=tts(SENTS,speed=1.0)
durs=[len(s)/SR for s in segs]
LEAD=0.5
S=[LEAD]
for d in durs[:-1]: S.append(S[-1]+d)
s1,s2,s3,s4=S
PL=[(100,640,230),(400,620,110),(650,585,110),(910,640,110),(1160,600,110),(1410,560,110),(1660,620,110),(1950,600,330)]
LAND=[PL[0][0]+40]+[p[0] for p in PL[1:-1]]+[1900]
JS=s2+0.15; JE=s3+0.15; NJ=len(PL)-1
IV=(JE-JS)/NJ; AIR=min(0.62,IV*0.72)
NEAR=3   # near-fall on this jump's landing
ELEV_X=2265; DOOR_T=s4+0.1

ZM=1.22
def wt(fr,txt,x,y,size,col,scale=1.0,**k):
    fr.text(txt,360+(x-360)*ZM,640+(y-640)*ZM,size*ZM,col,scale,**k)

def sstep(x): x=min(max(x,0),1); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t

def hero(T):
    """returns dict x,y,sq,ll,rl,la,ra,lean,face"""
    d=dict(x=LAND[0],y=PL[0][1],sq=0,ll=0,rl=0,la=0,ra=0,lean=0,face='smile')
    d['sq']=0.04*math.sin(T*3)
    if T<JS: 
        # anticipation before first jump
        a=sstep((T-(JS-0.3))/0.3); d['sq']=0.22*a; return d
    k=int((T-JS)//IV); 
    if k>=NJ:
        x=LAND[-1]; y=PL[-1][1]; tt=T-JE
        d.update(x=x,y=y,face='open')
        if tt<0.7:  # victory jump
            s=tt/0.7; d['y']=y-90*4*s*(1-s); d['la']=-150; d['ra']=150; d['ll']=20; d['rl']=-20
        else:
            d['la']=-30*math.sin(T*8)*max(0,1-(tt-0.7)); d['ra']=30*math.sin(T*8)*max(0,1-(tt-0.7))
        if T>=DOOR_T-0.05: d['face']='shock'; d['la']=0; d['ra']=0
        if T>=DOOR_T+1.9: d['face']='flat'
        d['sq']=0.2*math.exp(-(tt)*10) if tt<0.4 else 0.03*math.sin(T*3)
        return d
    t0=JS+k*IV; u=T-t0
    x0=LAND[k]; y0=PL[k][1]; x1=LAND[k+1]; y1=PL[k+1][1]
    if u<AIR:
        s=u/AIR; d['x']=lerp(x0,x1,s); d['y']=lerp(y0,y1,s)-125*4*s*(1-s)
        d['ll']=40*math.sin(s*3.1); d['rl']=-35*math.sin(s*3.1); d['la']=-110; d['ra']=110; d['lean']=8
        d['sq']=-0.05
        if k==NEAR: d['face']='shock'
    else:
        d['x']=x1; d['y']=y1; hu=u-AIR
        d['sq']=0.22*math.exp(-hu*9)
        if k==NEAR and hu<0.55:   # edge wobble
            ph=hu/0.55; d['lean']=-26*math.sin(ph*math.pi*1.0)*(1-ph*0.3)+8*math.sin(hu*30)*(1-ph)
            d['la']=60*math.sin(hu*28); d['ra']=-60*math.sin(hu*28); d['face']='shock'
        elif k==NEAR+1: pass
        nxt=(IV-AIR)-hu
        if nxt<0.2 and k<NJ-1: d['sq']=0.2*sstep(1-nxt/0.2)
        if k==NJ-1: d['face']='smile'
    return d

def P(fr,pts,col,ol=(24,22,38),th=3):
    a=np.array(pts,np.int32)
    cv2.fillPoly(fr.img,[a],tuple(float(c) for c in col),lineType=cv2.LINE_AA)
    cv2.polylines(fr.img,[a],True,tuple(float(c) for c in ol),th,cv2.LINE_AA)

def limb(fr,px,py,Ln,w,ang,col):
    a=math.radians(ang); dx,dy=math.sin(a),math.cos(a); nx,ny=dy,-dx
    pts=[(px+nx*w/2,py+ny*w/2),(px-nx*w/2,py-ny*w/2),(px-nx*w/2+dx*Ln,py-ny*w/2+dy*Ln),(px+nx*w/2+dx*Ln,py+ny*w/2+dy*Ln)]
    P(fr,pts,col); return (px+dx*Ln,py+dy*Ln)

def char(fr,x,y,shirt,pants,skin,sq=0,ll=0,rl=0,la=0,ra=0,lean=0,face='smile',shades=False,drink=False,cupcol=(230,60,70)):
    sy=1-sq; leg=80*sy; tor=86*sy; hy=y-leg
    dark=tuple(int(c*0.78) for c in pants); dsh=tuple(int(c*0.8) for c in shirt)
    limb(fr,x-17,hy,leg,32,ll,dark)
    limb(fr,x+17,hy,leg,32,rl,pants)
    a=math.radians(lean); dx,dy=math.sin(a),-math.cos(a)
    tx,ty=x+dx*tor,hy+dy*tor
    nx,ny=math.cos(a),math.sin(a)
    # back arm
    sl=(tx-nx*40,ty-ny*40+10); sr=(tx+nx*40,ty+ny*40+10)
    limb(fr,sl[0],sl[1],74*sy+6,24,la+lean,skin)
    P(fr,[(x-nx*36,hy-ny*36),(x+nx*36,hy+ny*36),(tx+nx*36,ty+ny*36),(tx-nx*36,ty-ny*36)],shirt)
    P(fr,[(x-nx*36,hy-ny*36),(x-nx*10,hy-ny*10),(tx-nx*10,ty-ny*10),(tx-nx*36,ty-ny*36)],dsh,ol=dsh,th=1)
    hand=limb(fr,sr[0],sr[1],74*sy+6,24,ra+lean,skin)
    if drink:
        cx,cy=hand; P(fr,[(cx-14,cy-34),(cx+14,cy-34),(cx+10,cy+6),(cx-10,cy+6)],cupcol)
        fr.line((cx+4,cy-34),(cx+16,cy-58),(240,240,240),4)
    # head
    hc=(tx+dx*40,ty+dy*40); hs=34
    def R(px,py): return (hc[0]+px*math.cos(a)-py*math.sin(a),hc[1]+px*math.sin(a)+py*math.cos(a))
    P(fr,[R(-hs,-hs),R(hs,-hs),R(hs,hs),R(-hs,hs)],skin)
    P(fr,[R(-hs,-hs),R(hs,-hs),R(hs,-hs+14),R(-hs,-hs+14)],tuple(int(c*0.55) for c in shirt),ol=tuple(int(c*0.55) for c in shirt),th=1) if False else None
    ex=14
    if shades:
        P(fr,[R(-30,-10),R(30,-10),R(30,8),R(-30,8)],(15,15,20),ol=(15,15,20))
    elif face=='shock':
        for sx in(-ex,ex):
            c=R(sx,-6); cv2.circle(fr.img,(int(c[0]),int(c[1])),11,(255,255,255),-1,cv2.LINE_AA); cv2.circle(fr.img,(int(c[0]),int(c[1])),4,(15,15,20),-1,cv2.LINE_AA)
    elif face=='flat':
        for sx in(-ex,ex): P(fr,[R(sx-8,-8),R(sx+8,-8),R(sx+8,-2),R(sx-8,-2)],(15,15,20),ol=(15,15,20),th=1)
    else:
        for sx in(-ex,ex): P(fr,[R(sx-5,-14),R(sx+5,-14),R(sx+5,2),R(sx-5,2)],(15,15,20),ol=(15,15,20),th=1)
    m=R(0,16)
    if face=='shock': cv2.ellipse(fr.img,(int(m[0]),int(m[1]+2)),(8,12),0,0,360,(40,10,20),-1,cv2.LINE_AA)
    elif face=='open': cv2.ellipse(fr.img,(int(m[0]),int(m[1])),(16,12),0,0,180,(60,10,20),-1,cv2.LINE_AA)
    elif face=='flat': fr.line(R(-12,18),R(12,18),(40,20,20),4)
    else: cv2.ellipse(fr.img,(int(m[0]),int(m[1]-4)),(13,8),0,0,180,(40,15,15),3,cv2.LINE_AA)

def sky(fr,camx,T):
    t=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    fr.img[:]=(np.array((80,150,235),np.float32)*(1-t)+np.array((250,200,160),np.float32)*t)*np.ones((1,W,1),np.float32)
    # far blocky skyline
    for i in range(-2,14):
        bx=i*140-(camx*0.25)%140*1.0
        h=180+((i*37)%5)*40
        fr.rect(bx,640-h,bx+120,700,(120,110,170))
        fr.rect(bx,640-h,bx+120,640-h+10,(150,140,200))
    for i in range(7):
        cx=(i*330-camx*0.4)%2300-300; cy=160+(i*83)%260
        for dx,dy,r in((0,0,48),(55,10,38),(-55,12,36),(25,-26,34)): fr.circle(cx+dx,cy+dy,r,(255,255,255))

def lava(fr,camx,T):
    y0=830
    for yy in range(y0,H,4):
        k=(yy-y0)/(H-y0); off=math.sin(yy*0.03+T*3)*8
        fr.rect(0,yy,W,yy+4,(255-int(60*k),130-int(70*k),30))
    pts=[(0,y0+8)]+[(x,y0+math.sin(x*0.03+T*3)*7+math.sin(x*0.07-T*2)*4) for x in range(0,W+20,20)]+[(W,1280),(0,1280)]
    fr.poly(pts,(255,150,40))
    for i in range(10):
        bx=(i*97+camx*0.6)%W; ph=(T*0.8+i*0.37)%1
        fr.circle(bx,y0+30-ph*28,10*(1-ph)+2,(255,210,90))
    fr.glow(W/2,800,420,(255,120,30),0.55)

def platform(fr,x,y,w,camx):
    sx=x-w/2-camx
    if sx>W+50 or sx+w<-50: return
    P(fr,[(sx,y),(sx+w,y),(sx+w,y+110),(sx,y+110)],(86,88,108))
    for r in range(3):
        fr.line((sx,y+36+r*28),(sx+w,y+36+r*28),(66,68,86),2)
    P(fr,[(sx-6,y-4),(sx+w+6,y-4),(sx+w+6,y+20),(sx-6,y+20)],(150,154,180))
    fr.glow(sx+w/2,y+110,90,(255,120,30),0.25)

def confetti(fr,T,x0,y0,t0,camx):
    r=np.random.default_rng(11); dt=T-t0
    if dt<0: return
    cols=[(255,80,100),(255,210,60),(80,220,140),(90,160,255),(220,120,255)]
    for i in range(70):
        vx=(r.random()-0.5)*520; vy=-r.random()*620-150
        x=x0+vx*dt-camx; y=y0+vy*dt+900*dt*dt
        if 0<=x<W and y<H:
            c=cols[i%5]; a=dt*8+i; fr.rect(x,y,x+10,y+6+4*abs(math.sin(a)),c)

def elevator(fr,camx,T):
    ex=ELEV_X-camx
    P(fr,[(ex-90,600),(ex+90,600),(ex+90,300),(ex-90,300)],(150,205,235))
    for k in range(-2,3): fr.line((ex+k*36,300),(ex+k*36,600),(110,160,190),3)
    P(fr,[(ex-100,290),(ex+100,290),(ex+100,320),(ex-100,320)],(60,70,95))
    # door
    op=sstep((T-DOOR_T)/0.5)
    P(fr,[(ex-40,520),(ex+40,520),(ex+40,600),(ex-40,600)],(255,235,170),ol=(40,40,60))
    fr.glow(ex,560,80,(255,240,190),0.45*op)
    w=40*(1-op*0.95)
    P(fr,[(ex-40,520),(ex-40+w,520),(ex-40+w,600),(ex-40,600)],(170,175,195))
    P(fr,[(ex+40-w,520),(ex+40,520),(ex+40,600),(ex+40-w,600)],(170,175,195))
    blink=1 if (T>DOOR_T and int(T*4)%2==0) else 0
    P(fr,[(ex-72,440),(ex+72,440),(ex+72,490),(ex-72,490)],(40,200,120) if blink else (30,140,90))
    wt(fr,"ELEVATOR",ex,465,28,(255,255,255),1.0,stroke=False)

def scene(fr,u,d,T):
    fr.nocut=True; fr.grain=1.2; fr.shake=0
    h=hero(T); hx=h['x']
    lag=hero(max(T-0.28,0))['x']
    pan=sstep((T-(s4-0.4))/1.4)
    camx=lag-(250-pan*100)
    fr.punch=0.22
    sky(fr,camx,T); lava(fr,camx,T)
    for (x,y,w) in PL: platform(fr,x,y,w,camx)
    # start sign
    sx=PL[0][0]-60-camx
    fr.rect(sx-4,520,sx+4,640,(110,70,40)); P(fr,[(sx-74,470),(sx+74,470),(sx+74,540),(sx-74,540)],(200,150,90))
    wt(fr,"NO",sx,492,26,(60,30,10),1,stroke=False); wt(fr,"CHECKPOINTS",sx,520,19,(60,30,10),1,stroke=False)
    # finish flag
    fx=1830-camx; fr.rect(fx-3,470,fx+3,600,(230,230,240))
    for i in range(3):
        for j in range(2): fr.rect(fx+3+i*18,470+j*18,fx+21+i*18,488+j*18,(20,20,30) if (i+j)%2==0 else (250,250,250))
    elevator(fr,camx,T)
    # friend
    if T>=DOOR_T+0.3:
        ft=T-(DOOR_T+0.3); fxp=ELEV_X-sstep(ft/1.1)*115; walk=ft<1.1
        char(fr,fxp-camx,600+(-4*abs(math.sin(ft*9)) if walk else 0),(35,190,170),(70,75,95),(232,182,140),
             ll=28*math.sin(ft*9) if walk else 0,rl=-28*math.sin(ft*9) if walk else 0,la=15*math.sin(ft*9) if walk else 0,ra=-28 if not walk else -10,
             shades=True,drink=True)
    char(fr,hx-camx,h['y'],(255,140,40),(55,70,140),(255,214,160),sq=h['sq'],ll=h['ll'],rl=h['rl'],la=h['la'],ra=h['ra'],lean=h['lean'],face=h['face'])
    if T>=JE: confetti(fr,T,LAND[-1],PL[-1][1]-140,JE,camx)
    if h['face']=='shock' and T>=DOOR_T: wt(fr,"!?",hx-camx+60,h['y']-250,70,(255,255,255),ease_back((T-DOOR_T)/0.25),glowcol=None)

lines=[dict(text=t,scene=scene) for t in SENTS]
fx=[]
for k in range(NJ):
    t0=JS+k*IV; fx+= [('boing',t0,0.4),('pop',t0+AIR,0.3)]
fx+=[('wobble',JS+NEAR*IV+AIR,0.8),('fanfare',JE,1.0),('ding',DOOR_T+0.05,1.0)]
if __name__=="__main__":
    print(build(lines,'blocky.mp4',mood='fun',speed=1.0,lead=LEAD,tail=2.0,fx=fx,music_gain=0.45,segs=segs,whoosh=False,fps=30))
