import math, random, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B='/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/'
F=B+'fonts/'; OUT=B+'nav/'
W,H,FPS=1080,1920,30
CREAM=(251,233,175); WINE=(143,22,38); GOLD=(233,196,106); RED=(215,38,61)
SC=lambda s: ImageFont.truetype(F+'Parisienne-Regular.ttf',s)
CG=lambda s: ImageFont.truetype(F+'CG-500-normal.ttf',s)
CGI=lambda s: ImageFont.truetype(F+'CG-500-italic.ttf',s)
M7=lambda s: ImageFont.truetype(F+'Montserrat-700.ttf',s)
ease=lambda x: 0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)

def bg():
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/W)**2+((yy-H/2.2)/H)**2)
    px=np.array(WINE,float)[None,None,:]*(1.18-0.6*r)[...,None]
    return Image.fromarray(np.clip(px,0,255).astype('uint8')).convert('RGBA')
BG=bg()
PHOTO=Image.open(B+'br/foto_clara.jpg').convert('RGB').resize((W,H),Image.LANCZOS)

# snow: soft round dots
rnd=random.Random(7)
SNOW=[dict(x=rnd.uniform(0,W),y=rnd.uniform(0,H),v=rnd.uniform(40,110),r=rnd.uniform(2.5,7),ph=rnd.uniform(0,6.3),a=rnd.uniform(8,25),o=rnd.uniform(0.35,0.85)) for _ in range(70)]
def snow(im,t,alpha=1.0):
    lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
    for s in SNOW:
        y=(s['y']+s['v']*t)%(H+20)-10; x=s['x']+s['a']*math.sin(t*1.2+s['ph'])
        d.ellipse((x-s['r'],y-s['r'],x+s['r'],y+s['r']),fill=(255,255,255,int(255*s['o']*alpha)))
    lay=lay.filter(ImageFilter.GaussianBlur(1.2)); im.alpha_composite(lay)

def spark(d,x,y,r,a):
    c=GOLD+(int(255*a),)
    d.polygon([(x,y-r),(x+r*.22,y-r*.22),(x+r,y),(x+r*.22,y+r*.22),(x,y+r),(x-r*.22,y+r*.22),(x-r,y),(x-r*.22,y-r*.22)],fill=c)
SPARKS=[(rnd.uniform(80,W-80),rnd.uniform(120,H-120),rnd.choice([8,11,15]),rnd.uniform(0,6.3)) for _ in range(14)]
def sparks(im,t,alpha=1.0,pts=SPARKS):
    d=ImageDraw.Draw(im)
    for x,y,r,ph in pts:
        a=0.5+0.5*math.sin(t*2.4+ph); spark(d,x,y,r*(0.55+0.5*a),alpha*(0.25+0.75*a))

# gold sprig drawn progressively
def bez(p0,p1,p2,p3,u):
    return tuple((1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u*u*c+u**3*e for a,b,c,e in zip(p0,p1,p2,p3))
STEM=[bez((200,560),(400,470),(640,640),(880,520),i/200) for i in range(201)]
LEAVES=[(0.12,1),(0.22,-1),(0.34,1),(0.46,-1),(0.58,1),(0.70,-1),(0.82,1)]
BERRIES=[(0.93,0),(0.97,1),(0.99,-1),(0.28,0)]
def sprig(im,p):
    lay=Image.new('RGBA',(W*2,H*2)); d=ImageDraw.Draw(lay); S=2
    n=int(200*min(1,p*1.15))
    if n>1: d.line([(x*S,y*S) for x,y in STEM[:n+1]],fill=GOLD+(255,),width=5*S)
    for u,side in LEAVES:
        k=ease((p-u)/0.18)
        if k<=0: continue
        i=int(u*200); x,y=STEM[i]; x2,y2=STEM[min(i+3,200)]; ang=math.atan2(y2-y,x2-x)+side*0.9
        L=70*k; ex,ey=x+L*math.cos(ang),y+L*math.sin(ang); nx,ny=-math.sin(ang),math.cos(ang); w=16*k
        pts=[]
        for j in range(21):
            v=j/20; bx=x+(ex-x)*v; by=y+(ey-y)*v; off=w*math.sin(math.pi*v)
            pts.append((bx+nx*off,by+ny*off))
        for j in range(20,-1,-1):
            v=j/20; bx=x+(ex-x)*v; by=y+(ey-y)*v; off=-w*math.sin(math.pi*v)
            pts.append((bx+nx*off,by+ny*off))
        d.line([(a*S,b*S) for a,b in pts]+[(pts[0][0]*S,pts[0][1]*S)],fill=GOLD+(255,),width=3*S)
        d.line([(x*S,y*S),(ex*S,ey*S)],fill=GOLD+(200,),width=2*S)
    for u,o in BERRIES:
        k=ease((p-u+0.05)/0.12)
        if k<=0: continue
        x,y=STEM[int(u*200)]; x+=o*14; y-=abs(o)*16+8; r=9*k
        d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),outline=GOLD+(255,),width=3*S)
    im.alpha_composite(lay.resize((W,H),Image.LANCZOS))

def text_layer(lines,shadow=None):
    """lines: list of (text,font,color,y). returns RGBA layer"""
    lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
    if shadow:
        sh=Image.new('RGBA',(W,H)); sd=ImageDraw.Draw(sh)
        for t,f,c,y in lines: sd.text((W/2+3,y+4),t,font=f,fill=shadow+(200,),anchor='mm')
        sh=sh.filter(ImageFilter.GaussianBlur(3)); lay.alpha_composite(sh)
    for t,f,c,y in lines: d.text((W/2,y),t,font=f,fill=c+(255,),anchor='mm')
    return lay
def reveal(lay,p,soft=120):
    """left-to-right handwriting reveal"""
    xx=np.arange(W); edge=-soft+p*(W+2*soft)
    m=np.clip((edge-xx)/soft,0,1); a=np.array(lay)[...,3].astype(float)*m[None,:]
    out=np.array(lay); out[...,3]=a.astype('uint8'); return Image.fromarray(out)
def fade(lay,a,dy=0):
    out=np.array(lay).astype(float); out[...,3]*=a
    im=Image.fromarray(out.astype('uint8'))
    if dy: im=im.transform((W,H),Image.AFFINE,(1,0,0,0,1,-dy))
    return im

T1=text_layer([('Feliz',SC(230),CREAM,870),('Navidad',SC(230),CREAM,1090)],shadow=(70,8,18))
T1b=text_layer([('desde nuestras manos hasta tu corazón',CGI(46),CREAM,1290)])
T2=text_layer([('Gracias por llenar',CG(60),WINE,1240),('este año de color',CG(60),WINE,1310)])
T2b=text_layer([('y por elegir lo hecho a mano',CGI(50),RED,1395)])
T3=text_layer([('Que esta Navidad',CG(64),CREAM,760),('brille con todo lo',CG(64),CREAM,840),('hecho con el alma',CG(64),CREAM,920)])
T3b=text_layer([('Prismabela',SC(150),CREAM,1130)],shadow=(70,8,18))
T3c=text_layer([('@prismabela.accesorios',M7(30),GOLD,1290)])

D1,D2,D3,X=5.0,5.6,5.4,0.8   # durations, crossfade
TOT=D1+D2+D3-2*X
def scene1(t):
    im=BG.copy(); sparks(im,t); sprig(im,ease(t/2.2))
    im.alpha_composite(reveal(T1,ease((t-0.6)/2.0)))
    im.alpha_composite(fade(T1b,ease((t-2.6)/0.9),dy=(1-ease((t-2.6)/0.9))*20))
    snow(im,t); return im
def scene2(t):
    z=1.0+0.06*(t/D2); w,h=int(W*z),int(H*z)
    ph=PHOTO.resize((w,h),Image.BICUBIC).crop(((w-W)//2,int((h-H)*0.35),(w-W)//2+W,int((h-H)*0.35)+H)).convert('RGBA')
    ph.alpha_composite(fade(T2,ease((t-0.9)/0.9),dy=(1-ease((t-0.9)/0.9))*20))
    ph.alpha_composite(fade(T2b,ease((t-2.0)/0.9),dy=(1-ease((t-2.0)/0.9))*20))
    pts=[(230,1160,12,0.3),(850,1170,10,1.7),(300,1480,8,2.9),(800,1475,11,4.0)]
    sparks(ph,t,ease((t-1.2)/0.8),pts)
    snow(ph,t+D1,0.8); return ph
def scene3(t):
    im=BG.copy(); sparks(im,t+3)
    for k,(lay,st) in enumerate([(T3,0.7),]):
        im.alpha_composite(fade(lay,ease((t-st)/1.0),dy=(1-ease((t-st)/1.0))*24))
    im.alpha_composite(reveal(T3b,ease((t-1.9)/1.4)))
    im.alpha_composite(fade(T3c,ease((t-3.2)/0.8)))
    snow(im,t+D1+D2); return im

os.makedirs(OUT+'fr',exist_ok=True)
N=int(round(TOT*FPS))
for i in range(N):
    t=i/FPS; s2=D1-X; s3=D1+D2-2*X
    if t<s2: im=scene1(t)
    elif t<D1: im=Image.blend(scene1(t).convert('RGB'),scene2(t-s2).convert('RGB'),ease((t-s2)/X)).convert('RGBA')
    elif t<s3: im=scene2(t-s2)
    elif t<s3+X: im=Image.blend(scene2(t-s2).convert('RGB'),scene3(t-s3).convert('RGB'),ease((t-s3)/X)).convert('RGBA')
    else: im=scene3(t-s3)
    if t>TOT-0.5: pass
    im.convert('RGB').save(f'{OUT}fr/{i:04d}.png',compress_level=1)
print('frames',N,TOT)
