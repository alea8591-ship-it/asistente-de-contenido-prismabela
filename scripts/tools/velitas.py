import cairo, math, random, sys, subprocess
from PIL import Image, ImageOps
W,H,FPS=1080,1920,30
D=sys.argv[1]  # work dir with src/, logo.jpg, voz audio path in argv[2]
AUDIO=sys.argv[2]; OUT=sys.argv[3]
DUR=24.4
PREVIEW=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
PINK=(1,.69,.98); ORANGE=(1,.39,0); YEL=(1,.91,.56); CREAM=(1,.976,.76); BEIGE=(.93,.85,.67)
TURQ=(.18,.78,.8); GOLD=(.80,.64,.30); BLACK=(.08,.07,.09); WHITE=(1,1,1)
def hexc(h):return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
rnd=random.Random(7)
STARS=[(rnd.uniform(0,W),rnd.uniform(0,1250),rnd.uniform(1.5,4),rnd.uniform(0,6.28),rnd.uniform(1,3)) for _ in range(140)]
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def back(x):
    x=max(0,min(1,x));c=1.7;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def ramp(t,a,b):return ease((t-a)/(b-a))
def loadimg(p,w):
    im=ImageOps.exif_transpose(Image.open(p)).convert('RGB');im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
    im=im.convert('RGBA');b=im.tobytes('raw','BGRA')
    s=cairo.ImageSurface.create_for_data(bytearray(b),cairo.FORMAT_ARGB32,im.width,im.height,im.width*4);return s
PH={k:loadimg(f'{D}/src/{k}.jpg',820) for k in ['6045','6044','6074','6094']}
LOGO=loadimg(f'{D}/logo.jpg',200)
def rrect(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def sparkle(c,x,y,r,col,a=1):
    c.save();c.translate(x,y);c.move_to(0,-r)
    for i in range(4):
        ang=i*math.pi/2;c.curve_to(r*.12*math.cos(ang+math.pi/4)*1.2,0,0,0,0,0) if False else None
    c.new_path();k=r*.18
    c.move_to(0,-r);c.curve_to(k,-k,k,-k,r,0);c.curve_to(k,k,k,k,0,r);c.curve_to(-k,k,-k,k,-r,0);c.curve_to(-k,-k,-k,-k,0,-r)
    c.set_source_rgba(*col,a);c.fill();c.restore()
def glow(c,x,y,r,col,a):
    g=cairo.RadialGradient(x,y,0,x,y,r);g.add_color_stop_rgba(0,*col,a);g.add_color_stop_rgba(1,*col,0)
    c.set_source(g);c.arc(x,y,r,0,6.2832);c.fill()
def flame(c,x,y,s,t,ph,a=1):
    if a<=0:return
    f=1+.08*math.sin(t*17+ph)+.05*math.sin(t*29+ph*2);sw=math.sin(t*9+ph)*3*s
    glow(c,x,y-20*s,140*s,(1,.6,.2),.35*a)
    c.save();c.translate(x,y)
    def tear(h,w,col):
        c.move_to(0,0);c.curve_to(-w,-h*.2,-w*.5,-h*.7,sw,-h);c.curve_to(w*.5,-h*.7,w,-h*.2,0,0);c.set_source_rgba(*col,a);c.fill()
    tear(58*s*f,20*s,(1,.55,.1));tear(36*s*f,11*s,(1,.93,.6))
    c.restore()
def candle(c,x,y,s,t,ph,lit,col=CREAM):
    c.set_source_rgb(*col);rrect(c,x-17*s,y-100*s,34*s,100*s,6*s);c.fill()
    c.set_source_rgba(1,1,1,.35);rrect(c,x-12*s,y-96*s,8*s,90*s,4*s);c.fill()
    c.set_source_rgb(.25,.2,.2);c.rectangle(x-2*s,y-112*s,4*s,13*s);c.fill()
    flame(c,x,y-104*s,s,t,ph,lit)
def farol(c,x,y,s,t,ph,col,lit):
    sw=math.sin(t*1.6+ph)*.04
    c.save();c.translate(x,y);c.rotate(sw)
    c.set_source_rgb(.15,.1,.12);c.set_line_width(3);c.move_to(0,-260*s);c.line_to(0,-140*s);c.stroke()
    if lit>0:glow(c,0,-70*s,190*s,col,.45*lit)
    r=tuple(min(1,v*(.55+.6*lit)) for v in col)
    c.set_source_rgb(*r);rrect(c,-55*s,-140*s,110*s,150*s,40*s);c.fill()
    c.set_source_rgba(1,1,.85,.5*lit);c.arc(0,-65*s,30*s,0,6.2832);c.fill()
    c.set_source_rgba(0,0,0,.18);c.set_line_width(3)
    for k in (-28,0,28):c.move_to(k*s,-136*s);c.curve_to(k*1.5*s,-100*s,k*1.5*s,-30*s,k*s,6*s);c.stroke()
    c.set_source_rgb(.2,.12,.15);rrect(c,-30*s,-150*s,60*s,16*s,5*s);c.fill();rrect(c,-30*s,0,60*s,16*s,5*s);c.fill()
    c.restore()
def night(c,t,glowamt=1):
    g=cairo.LinearGradient(0,0,0,H);g.add_color_stop_rgb(0,*hexc('#140a2e'));g.add_color_stop_rgb(.6,*hexc('#3b1650'));g.add_color_stop_rgb(1,*hexc('#5a2340'))
    c.set_source(g);c.paint()
    for (x,y,r,ph,sp) in STARS:
        a=.35+.65*(.5+.5*math.sin(t*sp+ph));c.set_source_rgba(1,.97,.85,a);c.arc(x,y,r,0,6.2832);c.fill()
    sparkle(c,860,250,22*(1+.2*math.sin(t*2)),YEL,.9);sparkle(c,170,560,14*(1+.2*math.sin(t*2.6+1)),PINK,.8)
    c.set_source_rgb(*hexc('#1d0f24'));c.rectangle(0,1560,W,H);c.fill()
    c.set_source_rgba(1,.6,.3,.10*glowamt);c.rectangle(0,1560,W,8);c.fill()
FAROLES=[(110,PINK),(300,ORANGE),(490,TURQ),(680,YEL),(870,PINK),(1010,ORANGE)]
def garland(c,t,lits):
    c.set_source_rgba(.1,.06,.1,1);c.set_line_width(4);c.move_to(-20,700);c.curve_to(300,840,780,840,1100,700);c.stroke()
    for i,(x,col) in enumerate(FAROLES):
        yy=700+ (1-((x-540)/560)**2)*105
        farol(c,x,yy+140*.8+20,.8,t,i,col,lits[i])
def girl(c,x,y,s,t,arm=0,hold=False,earr=True,candlelit=0):
    c.save();c.translate(x,y);c.scale(s,s)
    skin=hexc('#c98e6b');hair=hexc('#3b2420')
    bob=math.sin(t*2.2)*3;c.translate(0,bob*0)
    c.set_source_rgb(*skin);rrect(c,-48,-150,30,150,14);c.fill();rrect(c,18,-150,30,150,14);c.fill()
    c.set_source_rgb(.25,.13,.2);rrect(c,-56,-18,46,22,10);c.fill();rrect(c,10,-18,46,22,10);c.fill()
    # back arm
    c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_width(28);c.set_source_rgb(*skin)
    c.move_to(-62,-375);c.line_to(-100,-270);c.line_to(-92,-200);c.stroke()
    c.set_source_rgb(*PINK);c.move_to(-70,-390);c.line_to(70,-390);c.line_to(140,-130);c.curve_to(60,-110,-60,-110,-140,-130);c.close_path();c.fill()
    c.set_source_rgb(*hexc('#ff8fe8'));c.set_line_width(10);c.move_to(-136,-140);c.curve_to(-60,-120,60,-120,136,-140);c.stroke()
    for k in range(-3,4):sparkle(c,k*34,-250+(k%2)*40,7,WHITE,.8)
    # front arm (angle arm 0=down,1=extended forward-down)
    ang=math.radians(20+arm*55);ex=62+math.sin(ang)*120;ey=-380+math.cos(ang)*120
    c.set_source_rgb(*skin);c.set_line_width(28);c.move_to(62,-378);c.line_to(ex,ey);c.line_to(ex+10+arm*30,ey+80-arm*30);c.stroke()
    hx,hy=ex+10+arm*30,ey+80-arm*30
    if hold:
        c.save();c.translate(hx,hy);c.rotate(.25*arm)
        c.set_source_rgb(*CREAM);rrect(c,-9,-70,18,80,5);c.fill();c.restore()
        flame(c,hx+math.sin(.25*arm)*72,hy-74,.55,t,3,1)
        c.set_source_rgb(*skin);c.arc(hx,hy,17,0,6.2832);c.fill()
    c.set_source_rgb(*skin);rrect(c,-18,-420,36,40,10);c.fill()
    hy0=-500
    c.set_source_rgb(*hair);c.arc(0,hy0-8,98,0,6.2832);c.fill();c.arc(0,hy0-110,46,0,6.2832);c.fill()
    c.set_source_rgb(*YEL);c.arc(0,hy0-80,9,0,6.2832);c.fill()
    c.set_source_rgb(*skin);c.arc(0,hy0+8,84,0,6.2832);c.fill()
    c.set_source_rgb(*hair);c.move_to(-86,hy0);c.curve_to(-80,hy0-90,40,hy0-110,86,hy0-20);c.curve_to(40,hy0-60,-30,hy0-70,-86,hy0);c.fill()
    blink=(t%3.4)<.12
    c.set_source_rgb(.12,.07,.08)
    for ex2 in (-32,32):
        if blink:c.set_line_width(5);c.move_to(ex2-10,hy0+15);c.line_to(ex2+10,hy0+15);c.stroke()
        else:c.save();c.translate(ex2,hy0+15);c.scale(1,1.35);c.arc(0,0,9,0,6.2832);c.restore();c.fill();c.set_source_rgba(1,1,1,.9);c.arc(ex2+3,hy0+10,3,0,6.2832);c.fill();c.set_source_rgb(.12,.07,.08)
    c.set_source_rgba(1,.45,.6,.45);c.arc(-52,hy0+42,15,0,6.2832);c.fill();c.arc(52,hy0+42,15,0,6.2832);c.fill()
    c.set_source_rgb(.55,.15,.2);c.set_line_width(6);c.arc(0,hy0+38,20,.3,math.pi-.3);c.stroke()
    if earr:
        for sx,col in ((-1,ORANGE),(1,TURQ)):
            sw=math.sin(t*3+sx)*.15;c.save();c.translate(sx*86,hy0+30);c.rotate(sw)
            c.set_source_rgb(*YEL);c.arc(0,0,6,0,6.2832);c.fill()
            def hx_(cy,r,cl):
                c.move_to(0,cy-r)
                for i in range(1,6):a=-math.pi/2+i*math.pi/3;c.line_to(r*math.cos(a),cy+r*math.sin(a))
                c.close_path();c.set_source_rgb(*cl);c.fill()
            hx_(42,30,col);hx_(42,17,CREAM);hx_(42,7,BLACK);c.restore()
    c.restore()
def text(c,lines,y,size,a=1,dy=0,col=WHITE):
    if a<=0:return
    c.select_font_face('Inter',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);c.set_font_size(size)
    for i,l in enumerate(lines):
        ext=c.text_extents(l);x=(W-ext.x_advance)/2;yy=y+i*size*1.18+dy
        c.set_source_rgba(0,0,0,.35*a);c.move_to(x+3,yy+4);c.show_text(l)
        c.set_source_rgba(*col,a);c.move_to(x,yy);c.show_text(l)
def photo(c,key,cx,cy,w,rot,a,zoom=1):
    if a<=0:return
    s=PH[key];sc=w/s.get_width();h=s.get_height()*sc
    c.save();c.translate(cx,cy);c.rotate(rot)
    c.set_source_rgba(0,0,0,.35*a);rrect(c,-w/2-14+8,-h/2-14+12,w+28,h+28,22);c.fill()
    c.set_source_rgba(1,.98,.93,a);rrect(c,-w/2-14,-h/2-14,w+28,h+28,22);c.fill()
    rrect(c,-w/2,-h/2,w,h,14);c.clip()
    c.scale(sc*zoom,sc*zoom);c.set_source_surface(s,-s.get_width()/2,-s.get_height()/2);c.paint_with_alpha(a)
    c.restore()
# bead hexagon
BEADS=[]
def build_beads():
    R=300;bw,bh=20,22
    for row in range(-40,41):
        for col in range(-40,41):
            x=col*bw+(bw/2 if row%2 else 0);y=row*bh*.92
            # pointy-top hex inside test
            ax,ay=abs(x),abs(y)
            d=max(ax/(R*math.sqrt(3)/2),(ay+ax/math.sqrt(3))/R)
            if d>1: continue
            cl=BLACK if d>.82 else GOLD if d>.62 else CREAM if d>.42 else GOLD if d>.22 else (BLACK if d>.1 else CREAM)
            BEADS.append((x,y,cl,row))
build_beads()
ROWS=sorted(set(b[3] for b in BEADS))
def beadhex(c,cx,cy,p,t):
    n=len(ROWS)
    for (x,y,cl,row) in BEADS:
        k=(ROWS.index(row)+ (x+300)/600*1.5)/(n+1.5);q=back((p-k*.85)/.15)
        if q<=0:continue
        c.save();c.translate(cx+x,cy+y);c.scale(q,q)
        c.set_source_rgb(*cl);rrect(c,-9,-10,18,20,6);c.fill()
        c.set_source_rgba(1,1,1,.35);c.arc(-3,-4,3,0,6.2832);c.fill();c.restore()
# timeline
T1,T2,T3,T4=3.7,10.2,14.9,20.2
def scene1(c,t):
    night(c,t);lits=[ramp(t,.3+i*.45,.6+i*.45) for i in range(6)];garland(c,t,lits)
    for i,x in enumerate((160,330,750,920)):candle(c,x,1600,1,t,i,ramp(t,1+i*.5,1.3+i*.5))
    text(c,['Noche de velitas'],380,92,ramp(t,.2,.9),dy=(1-ramp(t,.2,.9))*30)
    sparkle(c,540+260,300,26*ramp(t,.6,1.1),YEL)
def scene2(c,t):
    night(c,t);garland(c,t,[1]*6)
    gx=-200+ (540-(-200))*ease((t-T1)/.9)
    lit=ramp(t,5.4,5.7)
    candle(c,700,1600,1.1,t,1,lit,PINK);candle(c,820,1600,.9,t,2,ramp(t,6.2,6.5),YEL);candle(c,250,1600,1,t,4,1)
    arm=ramp(t,4.6,5.2)*(1-ramp(t,6.6,7.2))
    girl(c,gx,1600,1.25,t,arm=arm,hold=True)
    # sparks to beads
    for i in range(40):
        st=6.4+i*.08;lt=t-st
        if lt<0 or lt>2.8:continue
        r2=random.Random(i);x0=700+r2.uniform(-30,30);col=[PINK,ORANGE,TURQ,YEL,CREAM,GOLD][i%6]
        x=x0+math.sin(lt*2+i)*60+r2.uniform(-200,200)*lt/2.8;y=1440-lt*380
        a=1-max(0,(lt-2)/.8);c.set_source_rgba(*col,a);rrect(c,x-9,y-10,18,20,6);c.fill()
    text(c,['Paciencia, color','y mucho amor'],330,84,ramp(t,4.0,4.6),dy=(1-ramp(t,4,4.6))*30)
def scene3(c,t):
    night(c,t,0)
    p=ramp(t,T2+.1,T2+2.6)
    rev=ramp(t,12.9,13.6)
    c.save();c.push_group()
    beadhex(c,540,1060,p,t)
    # stud
    for (dx,dy,cl) in []:pass
    c.pop_group_to_source();c.paint_with_alpha(1-rev);c.restore()
    sparkle(c,540,700,30*ramp(t,12.2,12.6)*(1-rev),YEL)
    photo(c,'6045',540,1080,600,-.03,rev,1+.06*ramp(t,13,T3+.4))
    text(c,['Tejido a mano','punto por punto'],330,84,ramp(t,T2,T2+.6),dy=(1-ramp(t,T2,T2+.6))*30)
def scene4(c,t):
    night(c,t,0)
    items=[('6044',250,1080,-.10,15.0),('6094',830,1080,.10,16.7),('6074',540,1020,0,15.8)]
    for k,x,y,r,st in items:
        q=back((t-st)/.55)
        if q<=0:continue
        photo(c,k,x,y+(1-min(1,q))*300,430*min(1.05,q),r,min(1,ramp(t,st,st+.25)),1+.05*ramp(t,st,T4))
    if t>18.4:
        for i in range(14):
            r2=random.Random(i+50);lt=t-18.4-r2.uniform(0,.6)
            if lt<0:continue
            a=max(0,1-lt/1.4);ang=r2.uniform(0,6.28);d=200+lt*260
            sparkle(c,540+math.cos(ang)*d*1.2,1050+math.sin(ang)*d,r2.uniform(14,30)*(.5+a),[YEL,PINK,WHITE][i%3],a)
    text(c,['¿Dorado o full color?'],360,82,ramp(t,T3+.1,T3+.6),dy=(1-ramp(t,T3+.1,T3+.6))*30)
    text(c,['Tú escoges cómo brillar'],1600,58,ramp(t,18.4,18.9),col=YEL)
def scene5(c,t):
    night(c,t);garland(c,t,[1]*6)
    for i,(x,s) in enumerate(((140,1),(260,.8),(820,.85),(950,1.05))):candle(c,x,1600,s,t,i,1)
    girl(c,540,1600,1.1,t,arm=0,hold=False)
    q=back((t-T4-.2)/.6)
    if q>0:
        c.save();c.translate(540,250);c.scale(q,q)
        c.set_source_rgba(1,1,1,.9);c.arc(0,0,108,0,6.2832);c.fill()
        c.arc(0,0,100,0,6.2832);c.clip();c.set_source_surface(LOGO,-100,-100);c.paint();c.restore()
    a=ramp(t,T4+.5,T4+1.1)
    text(c,['Esta noche, brilla con','algo hecho con amor'],470,70,a,dy=(1-a)*30)
    text(c,['@prismabela.accesorios'],1700,44,ramp(t,21.5,22.2),col=PINK)
    for i in range(6):
        r2=random.Random(i+90);sparkle(c,r2.uniform(150,930),r2.uniform(660,900),r2.uniform(10,22)*(.6+.4*math.sin(t*3+i)),[YEL,PINK,WHITE][i%3],ramp(t,T4+1,T4+1.5))
SC=[(0,T1,scene1),(T1,T2,scene2),(T2,T3,scene3),(T3,T4,scene4),(T4,99,scene5)]
XF=.35
def frame(t):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s)
    for i,(a,b,f) in enumerate(SC):
        if a<=t<b:
            f(c,t)
            if i+1<len(SC) and t>b-XF:
                c.push_group();SC[i+1][2](c,t);c.pop_group_to_source();c.paint_with_alpha(ease((t-(b-XF))/XF))
            break
    fade=ramp(t,DUR-.5,DUR)
    if fade>0:c.set_source_rgba(0,0,0,fade);c.paint()
    return s
if PREVIEW:
    for t in PREVIEW:frame(t).write_to_png(f'{D}/prev_{t:05.2f}.png')
    sys.exit()
n=int(DUR*FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',AUDIO,
 '-filter_complex','[1:a]apad,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.5[a]'%(DUR,DUR-.5),'-map','0:v','-map','[a]',
 '-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(n):p.stdin.write(frame(i/FPS).get_data())
p.stdin.close();p.wait();print('ok',OUT)
