import cairo, math, random, sys, json
from PIL import Image, ImageFilter, ImageChops
SS=2  # supersample
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
RED=rgb('#b3121c');RED2=rgb('#7a0a12');FUR=rgb('#f4efe6');FUR2=rgb('#cfc6b8');SKIN=rgb('#f0c3a4');BLK=rgb('#1c1414');GOLD=rgb('#d9a634')
def rg(c,x,y,r,c1,c2,fx=-.35,fy=-.4):
    g=cairo.RadialGradient(x+fx*r,y+fy*r,r*.05,x,y,r*1.05);g.add_color_stop_rgb(0,*c1);g.add_color_stop_rgb(1,*c2);return g
def ell(c,x,y,rx,ry):
    c.save();c.translate(x,y);c.scale(rx,ry);c.arc(0,0,1,0,6.2832);c.restore()
def fluff(c,pts,r,seed=1):
    rnd=random.Random(seed)
    for (x,y) in pts:
        rr=r*rnd.uniform(.75,1.15);ell(c,x,y,rr,rr);c.set_source(rg(c,x,y,rr,(1,1,1),FUR2));c.fill()
def limb(c,x1,y1,x2,y2,w,col,col2):
    c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_width(w)
    g=cairo.LinearGradient(x1-w,y1,x1+w,y1);g.add_color_stop_rgb(0,*col);g.add_color_stop_rgb(1,*col2)
    c.set_source(g);c.move_to(x1,y1);c.line_to(x2,y2);c.stroke()
def santa(c,x,y,s,flip=False,armL=(-.9,.5),armR=(.9,.5),prop=None,seed=1,look=0):
    """origin at feet center, height ~ 300*s. armL/armR: hand offsets in body units relative to shoulder."""
    c.save();c.translate(x,y);c.scale(-s if flip else s,s)
    # legs/boots
    for lx in(-22,22):
        limb(c,lx,-70,lx,-20,30,RED,RED2)
        c.set_source(rg(c,lx+6,-12,22,rgb('#4a3a3a'),BLK));ell(c,lx+6,-12,24,14);c.fill()
    # body coat
    c.move_to(-58,-180);c.curve_to(-85,-120,-80,-80,-66,-62);c.line_to(66,-62);c.curve_to(80,-80,85,-120,58,-180);c.close_path()
    c.set_source(rg(c,0,-130,95,rgb('#e0313a'),RED2));c.fill()
    # bottom fur
    fluff(c,[(-62+i*12,-62+math.sin(i)*2) for i in range(11)],12,seed)
    # center fur strip
    fluff(c,[(0,-180+i*12) for i in range(10)],8,seed+1)
    # belt
    c.set_source_rgb(*BLK);c.rectangle(-72,-118,144,18);c.fill()
    c.set_source_rgb(*GOLD);c.rectangle(-12,-121,24,24);c.fill();c.set_source_rgb(*BLK);c.rectangle(-6,-115,12,12);c.fill()
    # arms
    hands={}
    for side,(ax,ay) in (('L',armL),('R',armR)):
        sx=-50 if side=='L' else 50;sy=-170
        hx=sx+ax*70;hy=sy+ay*70
        limb(c,sx,sy,hx,hy,30,rgb('#d42a33'),RED2)
        fluff(c,[(hx-(hx-sx)*.12+k*4,hy-(hy-sy)*.12) for k in(-1,0,1)],10,seed+5)
        ell(c,hx,hy,13,13);c.set_source(rg(c,hx,hy,13,rgb('#2b2b2b'),BLK));c.fill()  # glove
        hands[side]=(hx,hy)
    # head
    hx,hy=look*6,-222
    ell(c,hx,hy,38,38);c.set_source(rg(c,hx,hy,38,rgb('#f8d4bb'),rgb('#d79a7c')));c.fill()
    # beard
    pts=[];rnd=random.Random(seed)
    for i in range(26):
        a=math.radians(10+i*6.3);r=rnd.uniform(22,40);pts.append((hx+math.cos(a)*r*1.05,hy+6+math.sin(a)*r*1.3))
    fluff(c,pts,13,seed+2)
    # mustache
    for d in(-1,1):ell(c,hx+d*12,hy+6,15,8);c.set_source(rg(c,hx+d*12,hy+6,15,(1,1,1),FUR2));c.fill()
    ell(c,hx,hy-1,7,6);c.set_source(rg(c,hx,hy-1,7,rgb('#ff8a7a'),rgb('#c9504a')));c.fill()
    c.set_source_rgb(*BLK)
    for d in(-1,1):ell(c,hx+d*13+look*3,hy-12,3.6,4.4);c.fill()
    c.set_source_rgba(1,1,1,.8)
    for d in(-1,1):ell(c,hx+d*13+look*3+1.2,hy-13.5,1.2,1.2);c.fill()
    # eyebrows
    c.set_source_rgb(1,1,1);c.set_line_width(4)
    for d in(-1,1):c.move_to(hx+d*7,hy-20);c.line_to(hx+d*20,hy-22);c.stroke()
    # hat
    c.move_to(hx-40,hy-22);c.curve_to(hx-30,hy-70,hx+10,hy-95,hx+55,hy-80);c.curve_to(hx+70,hy-72,hx+70,hy-55,hx+62,hy-48);c.curve_to(hx+40,hy-62,hx+25,hy-45,hx+40,hy-22);c.close_path()
    c.set_source(rg(c,hx,hy-50,60,rgb('#e0313a'),RED2));c.fill()
    fluff(c,[(hx-40+i*10,hy-22) for i in range(9)],11,seed+3)
    fluff(c,[(hx+64,hy-44)],16,seed+4)
    c.restore()
    T=lambda p:((-p[0] if flip else p[0])*s+x,p[1]*s+y)
    return {k:T(v) for k,v in hands.items()}
def bead(c,x,y,r,col=GOLD):
    ell(c,x,y,r,r*.85);c.set_source(rg(c,x,y,r,(1,.95,.7),(col[0]*.6,col[1]*.6,col[2]*.6)));c.fill()
    ell(c,x,y,r*.32,r*.28);c.set_source_rgba(.2,.12,.05,.8);c.fill()
def needle(c,x,y,ang,L):
    x2,y2=x+math.cos(ang)*L,y+math.sin(ang)*L
    g=cairo.LinearGradient(x,y-3,x,y+3);g.add_color_stop_rgb(0,.95,.95,.97);g.add_color_stop_rgb(1,.55,.55,.6)
    c.set_source(g);c.set_line_width(5);c.set_line_cap(cairo.LINE_CAP_ROUND);c.move_to(x,y);c.line_to(x2,y2);c.stroke()
    return x2,y2
def thread(c,pts,col=(.93,.78,.35),w=3,beads=0,br=9):
    c.set_source_rgba(*col,1);c.set_line_width(w);c.move_to(*pts[0])
    for i in range(1,len(pts)-2,3):c.curve_to(*pts[i],*pts[i+1],*pts[i+2])
    c.stroke()
def magnifier(c,x,y,ang,s):
    c.save();c.translate(x,y);c.rotate(ang);c.scale(s,s)
    c.set_source_rgb(.15,.1,.08);c.set_line_width(10);c.set_line_cap(cairo.LINE_CAP_ROUND);c.move_to(0,0);c.line_to(40,0);c.stroke()
    c.set_source_rgba(.85,.95,1,.25);c.arc(70,0,30,0,6.2832);c.fill_preserve();c.set_source_rgb(.75,.6,.3);c.set_line_width(6);c.stroke()
    c.set_source_rgba(1,1,1,.6);c.set_line_width(3);c.arc(70,0,22,3.6,4.4);c.stroke()
    c.restore()
def ladder(c,x1,y1,x2,y2,w=34):
    ang=math.atan2(y2-y1,x2-x1);nx,ny=-math.sin(ang)*w/2,math.cos(ang)*w/2
    c.set_source_rgb(.78,.78,.8);c.set_line_width(5);c.set_line_cap(cairo.LINE_CAP_ROUND)
    for d in(-1,1):c.move_to(x1+nx*d,y1+ny*d);c.line_to(x2+nx*d,y2+ny*d);c.stroke()
    L=math.hypot(x2-x1,y2-y1);n=int(L/28)
    for i in range(1,n):
        t=i/n;px,py=x1+(x2-x1)*t,y1+(y2-y1)*t;c.move_to(px+nx,py+ny);c.line_to(px-nx,py-ny);c.stroke()
def giftbox(c,x,y,s):
    c.save();c.translate(x,y);c.scale(s,s)
    c.set_source(rg(c,0,0,40,rgb('#3fa36b'),rgb('#1d5a39')));c.rectangle(-30,-30,60,60);c.fill()
    c.set_source_rgb(*GOLD);c.rectangle(-6,-30,12,60);c.fill();c.rectangle(-30,-6,60,12);c.fill()
    for d in(-1,1):ell(c,d*12,-34,13,8);c.fill()
    c.restore()
def compose(photo,out,scene,logo=None):
    base=Image.open(photo).convert('RGBA');W,H=base.size
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*SS,H*SS);c=cairo.Context(surf);c.scale(SS,SS)
    scene(c)
    buf=surf.get_data();lay=Image.frombuffer('RGBA',(W*SS,H*SS),bytes(buf),'raw','BGRA',0,1).resize((W,H),Image.LANCZOS)
    # premultiplied -> straight approx ok via alpha; shadow
    a=lay.split()[3];sh=Image.new('RGBA',(W,H),(20,10,5,0));sh.putalpha(a.point(lambda v:int(v*.55)).filter(ImageFilter.GaussianBlur(7)))
    sh=ImageChops.offset(sh,6,9)
    out_im=Image.alpha_composite(base,sh)
    # unpremultiply
    r,g,b,al=lay.split()
    import numpy as np
    arr=np.array(lay).astype(np.float32);al_=arr[...,3:4]/255.0
    arr[...,:3]=np.where(al_>0,np.clip(arr[...,:3]/np.maximum(al_,1e-3),0,255),0)
    lay=Image.fromarray(arr.astype(np.uint8),'RGBA')
    out_im=Image.alpha_composite(out_im,lay)
    if logo:
        L=Image.open(logo).convert('RGBA').resize((135,135),Image.LANCZOS);m=Image.new('L',(135,135),0)
        from PIL import ImageDraw;ImageDraw.Draw(m).ellipse((0,0,134,134),fill=255);L.putalpha(m);out_im.alpha_composite(L,(36,36))
    out_im.convert('RGB').save(out,quality=94)
def spool(c,x,y,s,col=(.93,.76,.3)):
    c.save();c.translate(x,y);c.scale(s,s)
    c.set_source(rg(c,0,-40,40,rgb('#d9b98a'),rgb('#8a6a3e')));ell(c,0,0,38,12);c.fill()
    g=cairo.LinearGradient(-30,0,30,0);g.add_color_stop_rgb(0,col[0]*.6,col[1]*.6,col[2]*.6);g.add_color_stop_rgb(.4,1,.93,.6);g.add_color_stop_rgb(1,col[0]*.55,col[1]*.55,col[2]*.55)
    c.set_source(g);c.rectangle(-28,-70,56,68);c.fill()
    c.set_source_rgba(.6,.45,.15,.5);c.set_line_width(1.5)
    for k in range(-66,-4,5):c.move_to(-28,k);c.line_to(28,k+2);c.stroke()
    c.set_source(rg(c,0,-72,40,rgb('#e8cfa5'),rgb('#9c7a48')));ell(c,0,-72,38,12);c.fill()
    c.set_source_rgb(.35,.25,.12);ell(c,0,-72,8,3);c.fill()
    c.restore()
def ground(c,x,y,w):
    g=cairo.RadialGradient(x,y,0,x,y,w);g.add_color_stop_rgba(0,0,0,0,.55);g.add_color_stop_rgba(1,0,0,0,0)
    c.save();c.translate(x,y);c.scale(1,.28);c.translate(-x,-y);c.set_source(g);c.arc(x,y,w,0,6.2832);c.fill();c.restore()
