from lib import *
import lib
from board import bcard
lib.SKIP.add(1)
lib.ZOOM=',scale=1458:2592:flags=lanczos,crop=1080:1920:189:150'
os.chdir(B+'vb')

def tcard(name,label,q,total=4.4,type_dur=2.4,seed=1):
    """Vision board card: wine bg, gold confetti + twinkles, typewriter text, soft clicks. No hats."""
    bgi=bg(); rnd=random.Random(seed)
    conf=[dict(x=rnd.uniform(0,W),y=rnd.uniform(-H,H),v=rnd.uniform(60,140),r=rnd.uniform(3,7),ph=rnd.uniform(0,6.28),amp=rnd.uniform(8,26),c=rnd.choice([GOLD,CREAM,(255,255,255)])) for _ in range(60)]
    sparks=[(rnd.uniform(60,W-60),rnd.uniform(80,H-80),rnd.choice([7,10,14]),rnd.uniform(0,6.28)) for _ in range(18)]
    d0=ImageDraw.Draw(bgi); f=M8(64); lines=wrap(d0,q.upper(),f,880); lh=84
    top=H/2-len(lines)*lh/2+(50 if label else 0); n=sum(len(l) for l in lines)
    os.makedirs(name,exist_ok=True); nf=int(round(total*FPS))
    for i in range(nf):
        t=i/FPS; k=min(n,int(n*t/type_dur)); im=bgi.copy()
        lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
        for c in conf:
            y=(c['y']+c['v']*t)%(H+40)-20; x=c['x']+c['amp']*math.sin(t*1.4+c['ph']); r=c['r']
            d.ellipse((x-r,y-r,x+r,y+r),fill=c['c']+(170,))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
        d=ImageDraw.Draw(im)
        for (x,y,r,ph) in sparks:
            a=0.5+0.5*math.sin(t*3+ph); spark(d,x,y,r*(0.6+0.5*a),GOLD+(int(110+145*a),))
        if label:
            p=min(1,t/0.5); ly=top-120+20*(1-p)
            lt=Image.new('RGBA',(W,H)); ImageDraw.Draw(lt).text((W/2,ly),label,font=SC(96),fill=CREAM+(int(255*p),),anchor='mm')
            im.alpha_composite(lt); d=ImageDraw.Draw(im)
        rem=k; last=None
        for j,l in enumerate(lines):
            s=l[:max(0,rem)]; rem-=len(l)
            x0=W/2-d.textlength(l,font=f)/2; y=top+j*lh
            d.text((x0,y),s,font=f,fill=(255,255,255),anchor='lm')
            if s or last is None: last=(x0+d.textlength(s,font=f),y)
        if (i//12)%2==0 or k<n: d.rectangle((last[0]+6,last[1]-32,last[0]+12,last[1]+32),fill=GOLD)
        im.convert('RGB').save(f'{name}/{i:04d}.jpg',quality=92)
    sr=48000; a=np.zeros(int(total*sr)); rng=np.random.default_rng(seed)
    chars=''.join(lines); L=int(0.010*sr); win=np.hanning(9); win/=win.sum()
    for c in range(n):
        if chars[c]==' ': continue
        p=int((c*type_dur/n+rng.uniform(-0.012,0.012))*sr); p=max(p,0)
        click=np.convolve(rng.normal(0,1,L),win,'same')*np.exp(-np.linspace(0,7,L))*rng.uniform(0.05,0.08)
        a[p:p+L]+=click[:len(a[p:p+L])]
    s=(np.clip(a,-1,1)*32767).astype(np.int16); s=np.repeat(s[:,None],2,1)
    w=wave.open(f'{name}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes()); w.close()
    run('-framerate',str(FPS),'-i',f'{name}/%04d.jpg','-i',f'{name}.wav','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','pcm_s16le','-t',str(nf/FPS),f'{name}.mov')
    return f'{name}.mov'

seq=[]
seq+=clip('a',[('2046',20.42,24.74,'¿Quieres empezar este 2027 con claridad, intención y propósito?'),
               ('2048',7.72,12.40,'Hoy desde Prismabela te damos 5 tips para crear tu vision board.')])
seq+=clip('t1',[('2049',0.84,3.04,'Uno, crea un ambiente que te inspire.')])
seq.append(bcard('b1',1,'Tip 1','Prepara un espacio tranquilo y regálate un momento para conectar contigo.',total=5.8,type_dur=2.4,seed=1))
seq+=clip('t2',[('2050',8.42,11.10,'Dos, define qué quieres para tu vida.')])
seq.append(bcard('b2',2,'Tip 2','No pienses solo en lo que quieres tener, sino en cómo quieres sentirte.',total=5.8,type_dur=2.4,seed=2))
seq+=clip('t3',[('2051',11.34,14.50,'Tres, busca imágenes que representen tus sueños.')])
seq.append(bcard('b3',3,'Tip 3','Elige frases e imágenes que de verdad te emocionen.',seed=3))
seq+=clip('t4',[('2052',3.38,5.84,'Cuatro, dale vida a tu vision board.')])
seq.append(bcard('b4',4,'Tip 4','No tiene que quedar perfecto, solo tiene que representarte.',total=5.2,seed=4))
seq+=clip('t5',[('2053',5.96,8.40,'Quinto, ubícalo en un lugar especial.')])
seq.append(bcard('b5',5,'Tip 5','Ponlo donde puedas verlo todos los días.',seed=5))
seq+=clip('z',[('2054',10.66,12.94,'En Prismabela creemos'),('2054',16.08,17.74,'que los pequeños rituales'),
               ('2054',27.50,30.16,'pueden transformar nuestros días.'),('2054',32.42,34.24,'Así que enciende una vela,'),
               ('2054',35.60,37.14,'conecta contigo'),('2054',40.84,45.08,'y comienza a construir este 2027 que tanto deseas.'),
               ('2056',0.74,4.34,'Cuéntanos cuál sería la palabra que definiría tu nuevo año.')])
final(seq,'/home/user/Prismabela_Vision_Board_2027_v2.mp4'); print('ok')
