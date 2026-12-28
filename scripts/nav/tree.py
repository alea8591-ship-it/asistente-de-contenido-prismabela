import math, random, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
B='/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/'
F=B+'fonts/'; OUT=B+'nav/tr/'
W,H,FPS=1080,1920,30
CREAM=(251,233,175); WINE=(143,22,38); GOLD=(240,200,100)
SC=lambda s: ImageFont.truetype(F+'Parisienne-Regular.ttf',s)
CGI=lambda s: ImageFont.truetype(F+'CG-500-italic.ttf',s)
M7=lambda s: ImageFont.truetype(F+'Montserrat-700.ttf',s)
ease=lambda x: 0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
def pop(x):  # 0..1 -> overshoot scale
    if x<=0: return 0
    if x>=1: return 1
    return 1+1.7*(x-1)**3+0.7*(x-1)**2*0  if False else (1-(1-x)**3)*(1+0.18*math.sin(math.pi*x))
rnd=random.Random(11)

def bg():
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/W)**2+((yy-H/2.6)/H)**2)
    px=np.array(WINE,float)[None,None,:]*(1.22-0.62*r)[...,None]
    return Image.fromarray(np.clip(px,0,255).astype('uint8')).convert('RGBA')
BG=bg()

# ---- bead sprites (Miyuki delica look) ----
BD=34
def bead(col,s=BD):
    S=4; n=s*S; im=Image.new('RGBA',(n,n)); d=ImageDraw.Draw(im)
    c=np.array(col,float)
    d.rounded_rectangle((n*.06,n*.10,n*.94,n*.90),radius=n*.30,fill=tuple(int(v*0.62) for v in c)+(255,))
    d.rounded_rectangle((n*.10,n*.12,n*.90,n*.84),radius=n*.28,fill=tuple(int(v) for v in c)+(255,))
    d.rounded_rectangle((n*.20,n*.18,n*.62,n*.40),radius=n*.12,fill=tuple(int(min(255,v*0.5+150)) for v in c)+(170,))
    d.ellipse((n*.40,n*.40,n*.60,n*.60),fill=tuple(int(v*0.45) for v in c)+(255,))  # hole
    return im.resize((s,s),Image.LANCZOS)
GREENS=[(38,120,74),(30,105,64),(52,140,86),(44,128,78)]
SPR={('g',i):bead(c) for i,c in enumerate(GREENS)}
SPR['red']=bead((220,45,60)); SPR['gold']=bead((236,190,80)); SPR['cream']=bead((250,236,200)); SPR['brown']=bead((120,72,40))
SPR_SC={}
def spr(k,sc):
    q=round(sc,2)
    if (k,q) not in SPR_SC: SPR_SC[(k,q)]=SPR[k].resize((max(1,int(BD*q)),max(1,int(BD*q))),Image.LANCZOS)
    return SPR_SC[(k,q)]

# ---- tree layout (brick stitch rows) ----
TOP=300; ROWS=26; DX=36; DY=31
beads=[]
for r in range(ROWS):
    n=1+r
    if r>8: n=1+r - (2 if r>17 else 1)*0  # straight cone
    cnt=max(1,int(1+r*0.95))
    w=(cnt-1)*DX; y=TOP+r*DY
    for j in range(cnt):
        x=W/2-w/2+j*DX
        k=('g',rnd.randrange(4))
        beads.append(dict(x=x,y=y,k=k,row=r,orn=False))
# garland: diagonal gold lines + ornaments
for b in beads:
    r=b['row']; j=round((b['x']-W/2)/DX*2)/2
    if r>2 and (abs((r*0.9 + (b['x']-W/2)/DX*0.9) % 7)<0.9): b['k']='gold'
    elif r>2 and rnd.random()<0.07: b['k']=rnd.choice(['red','red','cream']); b['orn']=True
for r in range(3):
    for j in range(3):
        beads.append(dict(x=W/2-DX+j*DX,y=TOP+(ROWS+r)*DY,k='brown',row=ROWS+r,orn=False))
# build order: row by row, left to right within row (like weaving)
BUILD0,BUILD1=0.5,6.0
N=len(beads)
for i,b in enumerate(beads):
    b['t0']=BUILD0+(BUILD1-BUILD0)*i/N
LIGHTS=[b for b in beads if b['orn'] or b['k']=='gold']
for b in LIGHTS: b['ph']=rnd.uniform(0,6.3); b['sp']=rnd.uniform(1.5,3.2)
STAR=(W/2,TOP-52); STAR_T=6.2

def star_img(R,rot):
    S=4; n=int(R*2.6*S); im=Image.new('RGBA',(n,n)); d=ImageDraw.Draw(im); c=n/2
    pts=[]
    for k in range(10):
        rr=R*S if k%2==0 else R*S*0.45; a=-math.pi/2+k*math.pi/5+rot
        pts.append((c+rr*math.cos(a),c+rr*math.sin(a)))
    d.polygon(pts,fill=(255,214,110,255));
    pts2=[(c+(x-c)*0.55,c+(y-c)*0.55-2*S) for x,y in pts]; d.polygon(pts2,fill=(255,240,180,255))
    return im.resize((n//S,n//S),Image.LANCZOS)
def glow(lay,x,y,r,col,a):
    d=ImageDraw.Draw(lay); d.ellipse((x-r,y-r,x+r,y+r),fill=col+(int(255*a),))

SNOW=[dict(x=rnd.uniform(0,W),y=rnd.uniform(0,H),v=rnd.uniform(40,110),r=rnd.uniform(2.5,6.5),ph=rnd.uniform(0,6.3),a=rnd.uniform(8,25),o=rnd.uniform(0.3,0.8)) for _ in range(75)]
def snow(im,t):
    lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
    for s in SNOW:
        y=(s['y']+s['v']*t)%(H+20)-10; x=s['x']+s['a']*math.sin(t*1.2+s['ph'])
        d.ellipse((x-s['r'],y-s['r'],x+s['r'],y+s['r']),fill=(255,255,255,int(255*s['o'])))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.1)))

def text_layer(lines,shadow=None):
    lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
    if shadow:
        sh=Image.new('RGBA',(W,H)); sd=ImageDraw.Draw(sh)
        for t,f,c,y in lines: sd.text((W/2+3,y+4),t,font=f,fill=shadow+(210,),anchor='mm')
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    for t,f,c,y in lines: d.text((W/2,y),t,font=f,fill=c+(255,),anchor='mm')
    return lay
def reveal(lay,p,soft=120):
    xx=np.arange(W); edge=-soft+p*(W+2*soft); m=np.clip((edge-xx)/soft,0,1)
    out=np.array(lay); out[...,3]=(out[...,3]*m[None,:]).astype('uint8'); return Image.fromarray(out)
def fade(lay,a,dy=0):
    out=np.array(lay).astype(float); out[...,3]*=a; im=Image.fromarray(out.astype('uint8'))
    return im.transform((W,H),Image.AFFINE,(1,0,0,0,1,-dy)) if dy else im
T1=text_layer([('Feliz Navidad',SC(150),CREAM,1340)],shadow=(60,6,16))
T2=text_layer([('tejida a mano, cuenta por cuenta,',CGI(48),CREAM,1480),('con todo el corazón',CGI(48),CREAM,1540)])
T3=text_layer([('Prismabela',SC(96),GOLD,1680)],shadow=(60,6,16))
T4=text_layer([('@prismabela.accesorios',M7(28),CREAM,1770)])

TOT=15.0; NF=int(TOT*FPS)
os.makedirs(OUT,exist_ok=True)
settled=Image.new('RGBA',(W,H)); done=set()
for i in range(NF):
    t=i/FPS; im=BG.copy()
    # bg sparkle dust
    # tree
    for idx,b in enumerate(beads):
        if idx in done: continue
        if t>=b['t0']+0.3:
            s=SPR[b['k']]; settled.alpha_composite(s,(int(b['x']-BD/2),int(b['y']-BD/2))); done.add(idx)
    # soft shadow under tree once
    im.alpha_composite(settled)
    for idx,b in enumerate(beads):
        if idx in done or t<b['t0']: continue
        p=(t-b['t0'])/0.3; sc=pop(p); yy=b['y']-40*(1-ease(p))
        s=spr(b['k'],max(0.05,sc)); im.alpha_composite(s,(int(b['x']-s.width/2),int(yy-s.height/2)))
    # twinkling lights after build
    if t>BUILD1-0.5:
        on=ease((t-(BUILD1-0.5))/1.0)
        lay=Image.new('RGBA',(W,H))
        for b in LIGHTS:
            a=on*(0.5+0.5*math.sin(t*b['sp']+b['ph']))**2
            col=(255,200,120) if b['k']=='gold' else (255,120,120) if b['k']=='red' else (255,245,220)
            glow(lay,b['x'],b['y'],22,col,0.55*a)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9)))
        # sweep shimmer down the tree
        sw=((t-BUILD1)*0.45)%1.6
        if sw<1.0:
            ys=TOP+sw*(ROWS*DY); lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
            d.rectangle((0,ys-18,W,ys+18),fill=(255,240,200,70))
            m=Image.new('L',(W,H)); m.paste(settled.split()[3])
            lay.putalpha(ImageChops.multiply(lay.split()[3],m))
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    # star
    if t>=STAR_T:
        p=(t-STAR_T)/0.5; sc=pop(min(1,p))
        g=Image.new('RGBA',(W,H)); a=0.55+0.15*math.sin(t*3)
        glow(g,STAR[0],STAR[1],90*sc,(255,210,120),a*0.6); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
        rays=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(rays)
        for k in range(12):
            ang=k*math.pi/6+t*0.5; L=(120 if k%2==0 else 75)*sc*(0.9+0.1*math.sin(t*4+k))
            d.line((STAR[0],STAR[1],STAR[0]+L*math.cos(ang),STAR[1]+L*math.sin(ang)),fill=(255,225,150,int(110*sc)),width=3)
        im.alpha_composite(rays.filter(ImageFilter.GaussianBlur(2)))
        st=star_img(48*sc,math.sin(t*1.5)*0.08); im.alpha_composite(st,(int(STAR[0]-st.width/2),int(STAR[1]-st.height/2)))
    # texts
    im.alpha_composite(reveal(T1,ease((t-6.8)/1.8)))
    im.alpha_composite(fade(T2,ease((t-8.9)/0.9),dy=(1-ease((t-8.9)/0.9))*22))
    im.alpha_composite(reveal(T3,ease((t-10.4)/1.3)))
    im.alpha_composite(fade(T4,ease((t-11.6)/0.8)))
    snow(im,t)
    if t<0.4: im=Image.blend(Image.new('RGBA',(W,H),(60,6,16,255)),im,ease(t/0.4))
    im.convert('RGB').save(f'{OUT}{i:04d}.png',compress_level=1)
print('done',NF,N)
