import subprocess, os, random, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
F='../fonts/'; SRC='../dic21v/'
M8=lambda s: ImageFont.truetype(F+'Montserrat-800.ttf',s)
SC=lambda s: ImageFont.truetype(F+'Parisienne-Regular.ttf',s)
CREAM=(251,233,175); WINE=(143,22,38); GOLD=(255,212,71)
W,H=1080,1920; FPS=30
def run(*a): subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
def wrap(d,text,font,maxw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: out.append(cur); cur=w
    out.append(cur); return out
def spark(d,x,y,r,c):
    d.polygon([(x,y-r),(x+r*.25,y-r*.25),(x+r,y),(x+r*.25,y+r*.25),(x,y+r),(x-r*.25,y+r*.25),(x-r,y),(x-r*.25,y-r*.25)],fill=c)
def bg():
    im=Image.new('RGB',(W,H),WINE); px=np.array(im).astype(float)
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/W)**2+((yy-H/2)/H)**2)
    px*= (1.12-0.55*r)[...,None]; im=Image.fromarray(np.clip(px,0,255).astype('uint8'))
    d=ImageDraw.Draw(im); random.seed(3)
    for _ in range(26):
        x,y=random.randint(60,W-60),random.choice([random.randint(80,520),random.randint(1400,1850)])
        spark(d,x,y,random.choice([6,9,12,16]),GOLD if random.random()<.7 else CREAM)
    return im
BG=bg()
def card(name,label,q,total=4.2,type_dur=2.3):
    d0=ImageDraw.Draw(BG); f=M8(66); lines=wrap(d0,q.upper(),f,900); lh=86
    top=H/2-len(lines)*lh/2+40; n=sum(len(l) for l in lines)
    os.makedirs(name,exist_ok=True); nf=int(total*FPS); clicks=[]
    for i in range(nf):
        t=i/FPS; k=min(n,int(n*t/type_dur)); im=BG.copy(); d=ImageDraw.Draw(im)
        d.text((W/2,top-110),label,font=SC(84),fill=CREAM,anchor='mm')
        rem=k; last=None
        for j,l in enumerate(lines):
            s=l[:max(0,rem)]; rem-=len(l)
            x0=W/2-d.textlength(l,font=f)/2; y=top+j*lh
            d.text((x0,y),s,font=f,fill=(255,255,255),anchor='lm')
            if s or last is None: last=(x0+d.textlength(s,font=f),y)
        if (i//12)%2==0 or k<n: d.rectangle((last[0]+6,last[1]-34,last[0]+12,last[1]+34),fill=GOLD)
        im.save(f'{name}/{i:04d}.png')
    # typewriter clicks
    sr=48000; a=np.zeros(int(total*sr)); rng=np.random.default_rng(1)
    for c in range(n):
        if lines and True:
            p=int(c*type_dur/n*sr); L=int(0.025*sr)
            a[p:p+L]+=rng.normal(0,1,L)*np.exp(-np.linspace(0,9,L))*0.25
    s=(np.clip(a,-1,1)*32767).astype(np.int16); s=np.repeat(s[:,None],2,1)
    w=wave.open(f'{name}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes()); w.close()
    run('-framerate',str(FPS),'-i',f'{name}/%04d.png','-i',f'{name}.wav','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',f'{name}.mp4')
def caption_png(path,text):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    f=M8(52); lines=wrap(d,text,f,920); lh=64; top=1590-len(lines)*lh//2
    for i,l in enumerate(lines):
        d.text((W/2,top+i*lh),l,font=f,fill=(255,255,255),anchor='ma',stroke_width=2,stroke_fill=WINE)
    im.save(path)
VF="scale=1080:1920:flags=lanczos,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,colortemperature=temperature=5600:mix=0.6,eq=saturation=1.08,fps=30"
def clip(name,pieces):
    # pieces: (src,a,b,caption)
    subs=[]
    for i,(src,a,b,cap) in enumerate(pieces):
        d=b-a; caption_png(f'{name}_c{i}.png',cap); o=f'{name}_{i}.mp4'
        run('-ss',str(a),'-t',str(d),'-i',SRC+src+'.mov','-i',f'{name}_c{i}.png','-filter_complex',f'[0:v]{VF}[v];[v][1:v]overlay=0:0[o]','-map','[o]','-map','0:a',
            '-af',f'afade=t=in:d=0.04,afade=t=out:st={d-0.06}:d=0.06,aresample=48000','-ac','2','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k',o)
        subs.append(o)
    return subs

def clip(name,pieces):
    subs=[]
    for i,(src,a,b,cap) in enumerate(pieces):
        d=round(b-a,3); caption_png(f'{name}_c{i}.png',cap); o=f'{name}_{i}.mov'
        run('-ss',str(a),'-i',SRC+src+'.mov','-i',f'{name}_c{i}.png','-filter_complex',
            f'[0:v]trim=0:{d},setpts=PTS-STARTPTS,{VF}[v];[v][1:v]overlay=0:0[o];[0:a]atrim=0:{d},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.05}:d=0.05,apad,atrim=0:{d}[a]',
            '-map','[o]','-map','[a]','-ac','2','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','pcm_s16le',o)
        subs.append(o)
    return subs
_card=card
def card(name,*a,**k):
    _card(name,*a,**k)
    run('-i',f'{name}.mp4','-i',f'{name}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','pcm_s16le','-shortest',f'{name}.mov')
def final(seq,out):
    ins=[]; fc=''
    for i,x in enumerate(seq): ins+=['-i',x]; fc+=f'[{i}:v][{i}:a]'
    fc+=f'concat=n={len(seq)}:v=1:a=1[v][a0];[a0]loudnorm=I=-15:TP=-1.5,aresample=48000[a]'
    run(*ins,'-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-r','30','-movflags','+faststart','-c:a','aac','-b:a','192k',out)

seq=[]
card('h0','Mi 2026','Si pudieras resumir tu 2026 en una sola palabra, ¿cuál sería?',total=4.6,type_dur=2.8); seq.append('h0.mov')
seq+=clip('y1',[('2031',12.98,13.92,'Crecimiento.'),('2031',23.18,24.94,'Porque fue un año de aprendizaje,'),('2031',26.74,28.18,'retos y oportunidades.')])
card('h2','Pregunta 2','¿Qué es lo que más te enorgullece del 2026?'); seq.append('h2.mov')
seq+=clip('y2',[('2036',10.42,12.95,'Ver cómo un sueño llamado Prismabela sigue creciendo'),('2036',14.78,16.12,'y llegando a más hogares.')])
card('h3','Pregunta 3','¿Qué decides dejar atrás este año?'); seq.append('h3.mov')
seq+=clip('y3',[('2037',0.72,3.02,'Los miedos, las inseguridades'),('2039',10.08,11.95,'y todas esas veces que dudé'),('2039',13.52,14.88,'de lo que era capaz de lograr.')])
card('h4','Pregunta 4','¿Cuál es tu mayor propósito para el 2027?'); seq.append('h4.mov')
seq+=clip('y4',[('2040',8.32,10.02,'Seguir creciendo como mujer'),('2040',11.72,12.88,'y emprendedora,'),('2040',15.28,17.42,'sin olvidarme de disfrutar el camino.')])
card('h5','Para cerrar','La última luz del 2026',total=3.4,type_dur=1.6); seq.append('h5.mov')
seq+=clip('y5',[('2043',4.08,6.22,'Hoy encendemos la última luz del 2026,'),('2043',10.38,12.52,'agradeciendo por todo lo vivido'),('2043',16.08,18.85,'y recibiendo con ilusión todo lo que está por venir.'),
('2044',0.88,2.92,'Gracias por creer en Prismabela,'),('2044',7.66,10.35,'por acompañarnos y hacer parte de este sueño.'),
('2044',13.85,16.85,'Que el 2027 nos encuentre soñando más grande,'),('2044',18.95,20.45,'viviendo con propósito'),('2044',22.38,24.55,'y disfrutando las pequeñas cosas.'),
('2044',26.58,28.20,'Que nunca nos falten los sueños'),('2044',35.88,38.72,'por cumplir y motivos para encender una luz.'),
('2044',41.15,42.35,'¡Feliz 2027!'),('2044',46.35,48.05,'Con amor, Prismabela.')])
final(seq,'resumen2026.mp4'); print('ok')
