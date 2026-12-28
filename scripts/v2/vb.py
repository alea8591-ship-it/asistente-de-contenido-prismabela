from lib import *
import lib
from board import bcard
lib.ZOOM=',scale=1458:2592:flags=lanczos,crop=1080:1920:189:150'
os.chdir(B+'vb')

def tight(src,a,b,cap,loud=-28,gap=0.45):
    """Cut from where Isa actually starts speaking (her voice is loud) to where she stops,
    splitting at internal waits. Off-camera prompting is quieter and is left out."""
    au,db=wav(src); fr=lambda t:max(0,min(len(db)-1,int(t/0.02)))
    idx=[i for i in range(fr(a-0.3),fr(b+0.3)) if db[i]>loud]
    if not idx: return [(src,a,b,cap)]
    groups=[[idx[0]]]
    for i in idx[1:]:
        if (i-groups[-1][-1])*0.02>gap: groups.append([i])
        else: groups[-1].append(i)
    groups=[g for g in groups if len(g)>=4]
    segs,_=model().transcribe(au[int(max(0,a-0.3)*16000):int((b+0.3)*16000)],language='es',word_timestamps=True,condition_on_previous_text=False)
    mids=[(w.start+w.end)/2+max(0,a-0.3) for sg in segs for w in sg.words]
    words=cap.split(); out=[]; used=0
    spans=[]
    for g in groups:
        j=g[0]
        while j>0 and (g[0]-j)*0.02<0.2 and db[j-1]>-42: j-=1
        st=j*0.02-0.03+0.04
        en=g[-1]*0.02+0.02
        last=en  # keep soft endings like a final "s", but stop if another voice starts
        dip=False
        for t in np.arange(en,en+0.32,0.02):
            d=db[fr(t)]
            if d<-44: dip=True
            elif d>-36 and dip: break
            if d>-50: last=t+0.02
        en=last
        spans.append((round(st,2),round(en+0.05,2)))
    cnt=[max(1,sum(1 for m in mids if s0-0.2<=m<=s1+0.2)) for s0,s1 in spans]
    for gi,(st,en) in enumerate(spans):
        k=len(words)-used if gi==len(spans)-1 else max(1,round(len(words)*cnt[gi]/sum(cnt)))
        out.append((src,st,en,' '.join(words[used:used+k]))); used+=k
        lib.FIX[(src,st)]=en
    return out
def tclip(name,pieces):
    ps=[]
    for p in pieces: ps+=tight(*p)
    for p in ps: print('cut',p,flush=True)
    return clip(name,ps)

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
seq+=tclip('a',[('2046',20.42,24.74,'¿Quieres empezar este 2027 con claridad, intención y propósito?'),
               ('2048',7.72,12.40,'Hoy desde Prismabela te damos 5 tips para crear tu vision board.')])
seq+=tclip('t1',[('2049',0.84,3.04,'Uno, crea un ambiente que te inspire.')])
seq.append(bcard('b1',1,'Tip 1','Prepara un espacio tranquilo para conectar contigo.',total=3.5,type_dur=1.3,seed=1))
seq+=tclip('t2',[('2050',8.42,11.10,'Dos, define qué quieres para tu vida.')])
seq.append(bcard('b2',2,'Tip 2','Piensa en cómo quieres sentirte, no solo en lo que quieres tener.',total=3.7,type_dur=1.3,seed=2))
seq+=tclip('t3',[('2051',11.34,14.50,'Tres, busca imágenes que representen tus sueños.')])
seq.append(bcard('b3',3,'Tip 3','Elige frases e imágenes que te emocionen.',total=3.4,type_dur=1.3,seed=3))
seq+=tclip('t4',[('2052',3.38,5.84,'Cuatro, dale vida a tu vision board.')])
seq.append(bcard('b4',4,'Tip 4','No tiene que ser perfecto, solo tiene que representarte.',total=3.5,type_dur=1.3,seed=4))
seq+=tclip('t5',[('2053',5.96,8.40,'Quinto, ubícalo en un lugar especial.')])
seq.append(bcard('b5',5,'Tip 5','Ponlo donde puedas verlo todos los días.',total=3.4,type_dur=1.3,seed=5))
seq+=tclip('z',[('2054',10.66,12.94,'En Prismabela creemos'),('2054',16.08,17.74,'que los pequeños rituales'),
               ('2054',27.50,30.16,'pueden transformar nuestros días.'),('2054',32.42,34.24,'Así que enciende una vela,'),
               ('2054',35.60,37.14,'conecta contigo'),('2054',40.84,45.08,'y comienza a construir este 2027 que tanto deseas.'),
               ('2056',0.74,4.34,'Cuéntanos cuál sería la palabra que definiría tu nuevo año.')])
final(seq,'/home/user/Prismabela_Vision_Board_2027_v3.mp4'); print('ok')
