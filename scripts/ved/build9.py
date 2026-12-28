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

P=[('2057',1.18,3.18,'Nuevo año, nuevos propósitos.'),('2057',7.18,9.10,'Y por supuesto, nuestros accesorios.'),
('2059',2.98,4.47,'Porque el 2027 también'),('2059',5.86,7.27,'es una oportunidad para'),('2059',9.56,11.28,'renovar nuestro estilo.'),
('2064',5.08,8.07,'Muchas veces utilizamos los mismos accesorios por costumbre,'),('2064',12.46,14.57,'pero un pequeño detalle puede transformar'),('2064',16.52,17.97,'completamente nuestro look.'),
('2061',27.68,31.06,'Este año quiero invitarte a salir un poquito de tu zona de confort:'),
('2062',15.13,17.57,'atreverte a usar esos aretes diferentes,'),
('2063',0.78,1.97,'a combinar collares,'),('2063',4.22,5.64,'a jugar con las pulseras'),('2063',7.56,9.47,'y a experimentar nuevos estilos.'),
('2065',5.32,8.57,'Atrévete a combinar texturas, tamaños y diseños.'),('2065',10.66,12.17,'No tengas miedo de innovar'),('2065',36.27,39.22,'y descubre nuevas formas de expresar tu personalidad.'),
('2066',7.42,10.76,'En Prismabela queremos acompañarte durante este nuevo año'),
('2067',0.80,5.70,'con accesorios que te hagan sentir auténtica, segura y especial.'),
('2068',1.72,4.48,'¿Qué accesorio no te puede faltar este 2027?')]
seq=clip('ny',P)
card('ny_end','Prismabela','Hecho con el alma',total=3.0,type_dur=1.3); seq.append('ny_end.mov')
final(seq,'nuevo_anio.mp4'); print('ok')
