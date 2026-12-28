import cairo, math, random, sys, subprocess
from PIL import Image, ImageOps
W,H,FPS=1080,1920,30
import os
D=os.environ.get('VD','vid')
DUR=24.4
def hx(h):return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
MAUVE=hx('#c0759a');DARK=hx('#5b4249');LINE=hx('#8a6b74');FRAME=hx('#e9cbd5')
GOLD=hx('#dba838');CREAM=hx('#f6f1e6');BLACK=hx('#3a2e33');TURQ=hx('#2aa3ad');RED=hx('#d8436a');ORG=hx('#ec7450');PURP=hx('#8a5cc0');PINK=hx('#f7b6d8');YEL=hx('#ffe98e')
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def back(x):
    x=max(0,min(1,x));c=1.7;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def ramp(t,a,b):return ease((t-a)/(b-a))
def rrect(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def fillstroke(c,col,lw=3,a=1):
    c.set_source_rgba(*col,a);c.fill_preserve();c.set_source_rgba(*LINE,a);c.set_line_width(lw);c.stroke()
def loadimg(p,w):
    im=ImageOps.exif_transpose(Image.open(p)).convert('RGB');im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS).convert('RGBA')
    return cairo.ImageSurface.create_for_data(bytearray(im.tobytes('raw','BGRA')),cairo.FORMAT_ARGB32,im.width,im.height,im.width*4)
PH={k:loadimg(f'{D}/src/{k}.jpg',600) for k in ['6044','6074','6094']}
LOGO=loadimg(f'{D}/logo.jpg',200)
def bg(c,pinky):
    g=cairo.LinearGradient(0,0,0,H)
    top=(0.976,0.86-0.04*pinky,0.90-0.02*pinky)
    g.add_color_stop_rgb(0,*top);g.add_color_stop_rgb(1,.99,.96,.95);c.set_source(g);c.paint()
    c.set_source_rgb(*FRAME);c.set_line_width(3);c.rectangle(40,40,W-80,H-80);c.stroke()
def spaced(c,s,y,size,a=1,col=MAUVE,sp=None,weight=cairo.FONT_WEIGHT_NORMAL):
    if a<=0:return
    c.select_font_face('Jost',cairo.FONT_SLANT_NORMAL,weight);c.set_font_size(size);sp=size*.28 if sp is None else sp
    ws=[c.text_extents(ch).x_advance for ch in s];tot=sum(ws)+sp*(len(s)-1);x=(W-tot)/2
    c.set_source_rgba(*col,a)
    for ch,w in zip(s,ws):c.move_to(x,y);c.show_text(ch);x+=w+sp
def label(c,s,x,y,size=40,a=1):
    if a<=0:return
    c.select_font_face('Jost',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL);c.set_font_size(size)
    e=c.text_extents(s);c.set_source_rgba(*DARK,.85*a);c.move_to(x-e.x_advance/2,y);c.show_text(s)
def sparkle(c,x,y,r,col,a=1):
    if r<=0 or a<=0:return
    c.save();c.translate(x,y);k=r*.18
    c.move_to(0,-r);c.curve_to(k,-k,k,-k,r,0);c.curve_to(k,k,k,k,0,r);c.curve_to(-k,k,-k,k,-r,0);c.curve_to(-k,-k,-k,-k,0,-r)
    c.set_source_rgba(*col,a);c.fill();c.restore()
def flame(c,x,y,s,t,ph,a=1):
    if a<=0:return
    f=1+.07*math.sin(t*15+ph)+.04*math.sin(t*27+ph);sw=math.sin(t*8+ph)*3*s
    g=cairo.RadialGradient(x,y-25*s,0,x,y-25*s,110*s);g.add_color_stop_rgba(0,1,.85,.5,.45*a);g.add_color_stop_rgba(1,1,.85,.5,0)
    c.set_source(g);c.arc(x,y-25*s,110*s,0,6.2832);c.fill()
    c.save();c.translate(x,y)
    for h,w,col in ((60,20,ORG),(36,11,YEL)):
        h*=s*f;w*=s;c.move_to(0,0);c.curve_to(-w,-h*.2,-w*.5,-h*.7,sw,-h);c.curve_to(w*.5,-h*.7,w,-h*.2,0,0);c.set_source_rgba(*col,a);c.fill()
    c.restore()
def candle(c,x,y,s,t,ph,lit,col=CREAM,q=1):
    if q<=0:return
    c.save();c.translate(x,y);c.scale(q,q);c.translate(-x,-y)
    rrect(c,x-26*s,y-150*s,52*s,150*s,10*s);fillstroke(c,col,3)
    c.set_source_rgba(*LINE,1);c.set_line_width(3);c.move_to(x,y-150*s);c.line_to(x,y-166*s);c.stroke()
    c.restore()
    if q>=1:flame(c,x,y-160*s,s,t,ph,lit)
def hexpath(c,cx,cy,r):
    for i in range(6):
        a=-math.pi/2+i*math.pi/3;(c.move_to if i==0 else c.line_to)(cx+r*math.cos(a),cy+r*math.sin(a))
    c.close_path()
def earring(c,cx,cy,r,bands,q,t,ph=0):
    if q<=0:return
    c.save();c.translate(cx,cy);c.rotate(math.sin(t*2.2+ph)*.05);c.scale(q,q)
    c.set_source_rgba(*LINE,1);c.set_line_width(3);c.new_path();c.arc(0,-r-r*.62-22,16,math.pi,0);c.stroke();c.new_path()
    hexpath(c,0,-r-r*.34,r*.3);fillstroke(c,bands[0])
    n=len(bands)
    for i,col in enumerate(bands):
        hexpath(c,0,0,r*(1-i/n));c.set_source_rgb(*col);c.fill()
    hexpath(c,0,0,r);c.set_source_rgb(*LINE);c.set_line_width(3);c.stroke()
    c.restore()
# words
WORDS=[(0.0,'Esta'),(.8,'noche'),(1.1,'prendemos'),(1.6,'velitas'),(2.1,'para'),(2.38,'iluminar'),(2.86,'lo'),(3.04,'que'),(3.2,'viene.'),
(3.52,'Y'),(3.92,'cada'),(4.16,'luz'),(4.46,'se'),(4.62,'parece'),(4.88,'un'),(5.08,'poco'),(5.34,'a'),(5.66,'lo'),(5.74,'que'),(5.86,'hacemos'),(6.12,'en'),(6.32,'Prismabela:'),
(7.36,'paciencia,'),(8.26,'color'),(8.58,'y'),(8.98,'mucho'),(9.42,'amor.'),
(10.4,'Piezas'),(10.74,'tejidas'),(11.16,'a'),(11.3,'mano,'),(11.82,'punto'),(12.08,'por'),(12.34,'punto,'),(12.78,'para'),(13.12,'que'),(13.32,'brilles'),(13.78,'a'),(13.96,'tu'),(14.1,'manera.'),
(15.06,'Dorado,'),(15.96,'full'),(16.12,'color'),(16.58,'o'),(17.06,'un'),(17.22,'poquito'),(17.44,'de'),(17.74,'todo:'),
(18.6,'tú'),(18.74,'escoges'),(19.32,'cómo'),(19.6,'brillar.'),
(20.38,'Esta'),(20.58,'noche,'),(20.92,'brilla'),(21.46,'con'),(21.68,'algo'),(21.96,'hecho'),(22.36,'con'),(22.58,'amor.')]
CH=[];cur=[]
for w in WORDS:
    cur.append(w)
    if len(cur)==3 or w[1][-1] in '.,:;' :CH.append(cur);cur=[]
if cur:CH.append(cur)
def captions(c,t):
    for i,ch in enumerate(CH):
        st=ch[0][0];en=CH[i+1][0][0] if i+1<len(CH) else 23.4
        if not(st<=t<en):continue
        c.select_font_face('Jost',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);c.set_font_size(66)
        shown=[w for w in ch if w[0]<=t];txt=' '.join(w[1] for w in ch)
        tot=c.text_extents(txt).x_advance;x=(W-tot)/2;y=1640
        for j,(ws,wd) in enumerate(ch):
            if ws>t:break
            curw=(j==len(shown)-1);a=ramp(t,ws,ws+.12)
            c.set_source_rgba(*(MAUVE if curw else DARK),a);c.move_to(x,y+(1-a)*10);c.show_text(wd)
            x+=c.text_extents(wd+' ').x_advance
def photo(c,key,cx,cy,w,rot,a):
    if a<=0:return
    s=PH[key];sc=w/s.get_width();h=s.get_height()*sc
    c.save();c.translate(cx,cy);c.rotate(rot)
    rrect(c,-w/2-12,-h/2-12,w+24,h+24,18);c.set_source_rgba(1,1,1,a);c.fill_preserve();c.set_source_rgba(*FRAME,a);c.set_line_width(3);c.stroke()
    rrect(c,-w/2,-h/2,w,h,10);c.clip();c.scale(sc,sc);c.set_source_surface(s,-s.get_width()/2,-s.get_height()/2);c.paint_with_alpha(a);c.restore()
# bead hex
BEADS=[]
R=230;bw,bh=34,34
for row in range(-10,11):
    for col in range(-10,11):
        x=col*bw+(bw/2 if row%2 else 0);y=row*bh*.88;ax,ay=abs(x),abs(y)
        d=max(ax/(R*math.sqrt(3)/2),(ay+ax/math.sqrt(3))/R)
        if d>0.97:continue
        cl=BLACK if d>.8 else GOLD if d>.58 else CREAM if d>.36 else GOLD if d>.16 else BLACK
        BEADS.append((x,y,cl,row,col))
BEADS.sort(key=lambda b:(b[3],b[4]))
def beads(c,cx,cy,p):
    n=len(BEADS)
    for i,(x,y,cl,row,col) in enumerate(BEADS):
        q=back((p*(n+6)-i)/6)
        if q<=0:continue
        c.save();c.translate(cx+x,cy+y);c.scale(q,q);rrect(c,-15,-14,30,28,6);fillstroke(c,cl,2.5);c.restore()
    if 0<p<1:
        i=min(n-1,int(p*n));x,y=BEADS[i][0],BEADS[i][1]
        c.set_source_rgb(*LINE);c.set_line_width(5);c.set_line_cap(cairo.LINE_CAP_ROUND);c.move_to(cx+x+10,cy+y-10);c.line_to(cx+x+190,cy+y-190);c.stroke()
def hourglass(c,x,y,q,t):
    if q<=0:return
    c.save();c.translate(x,y);c.scale(q,q);c.rotate(math.sin(t*1.5)*.06)
    c.move_to(-50,-80);c.line_to(50,-80);c.line_to(8,0);c.line_to(50,80);c.line_to(-50,80);c.line_to(-8,0);c.close_path();fillstroke(c,(1,1,1))
    sand=(t*.15)%1;c.move_to(-35*(1-sand),-70+60*sand);c.line_to(35*(1-sand),-70+60*sand);c.line_to(0,-8);c.close_path();c.set_source_rgb(*GOLD);c.fill()
    c.move_to(-40,75);c.line_to(40,75);c.line_to(0,75-60*sand-8);c.close_path();c.fill()
    for yy in(-86,86):rrect(c,-62,yy-8,124,16,6);fillstroke(c,MAUVE)
    c.restore()
def palette(c,x,y,q,t):
    if q<=0:return
    cols=[RED,GOLD,TURQ,ORG,PURP,PINK,CREAM,BLACK]
    for i,col in enumerate(cols):
        a=i/8*6.283+t*.6;qq=back(q*1.6-i*.08)
        if qq<=0:continue
        c.save();c.translate(x+math.cos(a)*62,y+math.sin(a)*62);c.scale(qq,qq);rrect(c,-17,-17,34,34,7);fillstroke(c,col,2.5);c.restore()
def heart(c,x,y,q,t):
    if q<=0:return
    s=q*(1+.06*math.sin(t*6));c.save();c.translate(x,y);c.scale(s,s)
    c.move_to(0,60);c.curve_to(-90,0,-60,-80,0,-35);c.curve_to(60,-80,90,0,0,60);c.close_path();fillstroke(c,RED);c.restore()
SCN=[(0,3.45),(3.45,7.2),(7.2,10.25),(10.25,14.8),(14.8,18.45),(18.45,20.3),(20.3,99)]
def s0(c,t):
    bg(c,1);spaced(c,'NOCHE DE VELITAS',430,64,ramp(t,.1,.6))
    xs=[260,400,540,680,820]
    for i,x in enumerate(xs):
        q=back((t-.1-i*.12)/.4);candle(c,x,1180,1,t,i,ramp(t,.8+i*.42,1.1+i*.42),[CREAM,PINK,YEL,PINK,CREAM][i],q)
    label(c,'una velita, una luz',540,1330,40,ramp(t,1.5,2))
def s1(c,t):
    bg(c,0);spaced(c,'CADA LUZ',430,70,ramp(t,3.5,4))
    candle(c,540,1250,2.1,t,1,1,PINK,back((t-3.5)/.5))
    for i in range(6):
        a=i/6*6.283+t*.5;sparkle(c,540+math.cos(a)*260,820+math.sin(a)*120,16+6*math.sin(t*3+i),[GOLD,MAUVE][i%2],ramp(t,4.3,4.8))
    label(c,'es lo que hacemos',540,1360,40,ramp(t,4.8,5.3))
def s2(c,t):
    bg(c,1);spaced(c,'CON AMOR',430,70,ramp(t,7.25,7.7))
    hourglass(c,260,930,back((t-7.36)/.45),t);label(c,'paciencia',260,1100,38,ramp(t,7.4,7.8))
    palette(c,540,930,ramp(t,8.26,8.9),t);label(c,'color',540,1100,38,ramp(t,8.3,8.7))
    heart(c,820,930,back((t-9.42)/.45),t);label(c,'amor',820,1100,38,ramp(t,9.45,9.85))
def s3(c,t):
    bg(c,0);spaced(c,'TEJIDA A MANO',430,70,ramp(t,10.3,10.8))
    beads(c,520,950,ramp(t,10.45,13.6) if t<13.6 else 1)
    label(c,'punto por punto',540,1330,42,ramp(t,11.8,12.3))
    if t>13.6:
        for i in range(5):sparkle(c,520+[-260,260,-200,230,0][i],950+[-200,-160,220,200,-300][i],22*back((t-13.6-i*.08)/.4),[GOLD,MAUVE][i%2])
def s4(c,t):
    bg(c,1);spaced(c,'¿DORADO O FULL COLOR?',430,50,ramp(t,14.85,15.3))
    earring(c,250,1010,130,[BLACK,GOLD,CREAM,GOLD,BLACK],back((t-15.06)/.45),t,0);label(c,'dorado',250,1270,38,ramp(t,15.1,15.5))
    earring(c,540,1010,130,[RED,TURQ,ORG,CREAM,BLACK],back((t-15.96)/.45),t,1);label(c,'full color',540,1270,38,ramp(t,16,16.4))
    earring(c,830,1010,130,[RED,GOLD,CREAM,TURQ,BLACK],back((t-17.06)/.45),t,2);label(c,'de todo',830,1270,38,ramp(t,17.1,17.5))
def s5(c,t):
    bg(c,0);spaced(c,'TÚ ESCOGES',430,70,ramp(t,18.5,18.9))
    for k,x,y,r,st in (('6044',290,1000,-.08,18.6),('6094',790,1000,.08,18.9),('6074',540,960,0,18.75)):
        q=back((t-st)/.45);photo(c,k,x,y+(1-min(1,q))*120,330*max(.01,min(1.03,q)),r,min(1,ramp(t,st,st+.2)))
    label(c,'cómo brillar',540,1330,42,ramp(t,19.3,19.7))
def s6(c,t):
    bg(c,1)
    q=back((t-20.35)/.5)
    if q>0:
        c.save();c.translate(540,560);c.scale(q,q);c.arc(0,0,118,0,6.2832);c.set_source_rgb(1,1,1);c.fill_preserve();c.set_source_rgb(*FRAME);c.set_line_width(3);c.stroke()
        c.arc(0,0,110,0,6.2832);c.clip();c.translate(-110,-110);c.scale(1.1,1.1);c.set_source_surface(LOGO,0,0);c.paint();c.restore()
    spaced(c,'BRILLA',820,80,ramp(t,21.9,22.4))
    for i,(x,col) in enumerate(((380,PINK),(540,CREAM),(700,YEL))):candle(c,x,1260,1.1,t,i,1,col,back((t-20.9-i*.12)/.4))
    label(c,'@prismabela.accesorios',540,1370,40,ramp(t,22.6,23.1))
    for i in range(6):
        r2=random.Random(i);sparkle(c,[230,850,300,800,180,900][i],[420,450,1000,1020,700,720][i],r2.uniform(12,22)*(.7+.3*math.sin(t*3+i)),[GOLD,MAUVE][i%2],ramp(t,21,21.5))
FS=[s0,s1,s2,s3,s4,s5,s6];XF=.3
def frame(t):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s)
    for i,(a,b) in enumerate(SCN):
        if a<=t<b:
            FS[i](c,t)
            if i+1<len(SCN) and t>b-XF:c.push_group();FS[i+1](c,t);c.pop_group_to_source();c.paint_with_alpha(ease((t-(b-XF))/XF))
            break
    captions(c,t)
    f=ramp(t,DUR-.6,DUR)
    if f>0:c.set_source_rgba(1,1,1,f);c.paint()
    return s
if __name__=='__main__':
    AUDIO,OUT=sys.argv[2],sys.argv[3];PREVIEW=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None;D=sys.argv[1]
    if PREVIEW:
        for t in PREVIEW:frame(t).write_to_png(f'{D}/q_{t:05.2f}.png')
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',AUDIO,
     '-filter_complex','[1:a]apad,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.5[a]'%(DUR,DUR-.5),'-map','0:v','-map','[a]',
     '-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)):p.stdin.write(frame(i/FPS).get_data())
    p.stdin.close();p.wait();print('ok')
