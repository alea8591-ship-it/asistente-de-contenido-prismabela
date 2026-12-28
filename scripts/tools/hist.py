import sys,os,subprocess,math,random,cairo
sys.path.insert(0,os.path.dirname(__file__))
from velitas2 import *
OUTD=sys.argv[1];PREV='--prev' in sys.argv
DUR=7.0
def sticker_hint(c,y,h,a=1):
    # zona libre para sticker (guía solo en preview)
    if PREV:c.set_source_rgba(0,0,0,.15);c.set_dash([14,10]);c.set_line_width(3);rrect(c,140,y,800,h,30);c.stroke();c.set_dash([])
def h1(c,t):
    bg(c,1);spaced(c,'FELIZ NOCHE',400,72,ramp(t,.1,.6));spaced(c,'DE VELITAS',500,72,ramp(t,.3,.8))
    for i,x in enumerate([260,400,540,680,820]):candle(c,x,1180,1,t,i,ramp(t,.9+i*.35,1.2+i*.35),[CREAM,PINK,YEL,PINK,CREAM][i],back((t-.2-i*.1)/.4))
    label(c,'que esta noche brille todo lo que eres',540,1330,40,ramp(t,2.8,3.3))
    for i in range(6):sparkle(c,[200,880,260,820,150,930][i],[700,720,1450,1430,1000,1000][i],16+5*math.sin(t*3+i),[GOLD,MAUVE][i%2],ramp(t,2.5,3))
def h2(c,t):
    bg(c,0);spaced(c,'¿CON QUÉ ARETES',400,58,ramp(t,.1,.6));spaced(c,'PRENDES TU VELITA?',490,58,ramp(t,.3,.8))
    earring(c,330,1000,150,[BLACK,GOLD,CREAM,GOLD,BLACK],back((t-.6)/.45),t,0);label(c,'dorado',330,1290,40,ramp(t,.8,1.2))
    earring(c,750,1000,150,[RED,TURQ,ORG,CREAM,BLACK],back((t-1.0)/.45),t,1);label(c,'full color',750,1290,40,ramp(t,1.2,1.6))
    sticker_hint(c,1380,260)
def h3(c,t):
    bg(c,1);spaced(c,'PIDE UN DESEO',420,72,ramp(t,.1,.6))
    candle(c,540,1120,2.0,t,1,ramp(t,.8,1.1),PINK,back((t-.2)/.5))
    for i in range(6):
        a=i/6*6.283+t*.5;sparkle(c,540+math.cos(a)*250,720+math.sin(a)*110,15+6*math.sin(t*3+i),[GOLD,MAUVE][i%2],ramp(t,1.2,1.7))
    label(c,'¿qué le pides a tu velita?',540,1230,42,ramp(t,1.5,2))
    sticker_hint(c,1300,330)
def h4(c,t):
    bg(c,0);spaced(c,'BRILLA',400,80,ramp(t,.1,.6))
    label(c,'con algo hecho con amor',540,480,42,ramp(t,.4,.9))
    q=back((t-.5)/.5);photo(c,'6074',540,960+(1-min(1,q))*120,520*max(.01,min(1.02,q)),-.03,min(1,ramp(t,.5,.75)))
    for i,x in enumerate((220,860)):candle(c,x,1440,.8,t,i,1,[PINK,YEL][i],back((t-1-i*.1)/.4))
    label(c,'escríbenos y haz tu pedido',540,1540,40,ramp(t,1.6,2.1))
    sticker_hint(c,1580,170)
HS=[h1,h2,h3,h4]
for k,f in enumerate(HS,1):
    def fr(t):
        s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s);f(c,t);return s
    if PREV:fr(5.0).write_to_png(f'{OUTD}/h{k}.png');continue
    out=f'{OUTD}/Historia_{k}_Velitas_Prismabela.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest',
      '-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)):p.stdin.write(fr(i/FPS).get_data())
    p.stdin.close();p.wait()
print('ok')
