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

def head_png(path,a,b,y=330):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    d.text((W/2,y),a,font=SC(112),fill=(255,255,255),anchor='mm',stroke_width=3,stroke_fill=WINE)
    d.text((W/2,y+115),b,font=M8(76),fill=(255,255,255),anchor='mm',stroke_width=2,stroke_fill=WINE)
    im.save(path)
def story(name,pieces,a,b,y=330,cap=True):
    subs=clip(name,pieces) if cap else clip(name,[(p[0],p[1],p[2],' ') for p in pieces])
    open('seq.txt','w').write(''.join(f"file '{x}'\n" for x in subs))
    run('-f','concat','-safe','0','-i','seq.txt','-c','copy',name+'_j.mp4')
    head_png(name+'_h.png',a,b,y)
    run('-i',name+'_j.mp4','-loop','1','-i',name+'_h.png','-filter_complex','[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[h];[0:v][h]overlay=0:0:shortest=1[o]','-map','[o]','-map','0:a',
        '-af','loudnorm=I=-15:TP=-1.5','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k',name+'.mp4')
story('st1',[('2069',21.70,23.92,'Hoy tengo dos invitados especiales')],'Hoy llegaron','DOS INVITADOS')
story('st2',[('2071',4.25,12.40,'Y Max, ¿qué opinas?')],'con sonrisas','Y PATITAS',y=1660,cap=False)
story('st3',[('2069',25.95,29.50,'Abril, ¿qué quieres decir? ¡Bienvenidos todos a Prismabela!')],'a darles la','BIENVENIDA')
print('ok')
