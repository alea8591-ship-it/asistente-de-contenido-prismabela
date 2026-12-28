import subprocess, os, random, math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B='/tmp/claude-0/-home-user/99d61771-5e82-52df-9f84-8355277903be/scratchpad/'
F=B+'fonts/'; SRC=B+'dic21v/'; TR=B+'tr/'
M8=lambda s: ImageFont.truetype(F+'Montserrat-800.ttf',s)
SC=lambda s: ImageFont.truetype(F+'Parisienne-Regular.ttf',s)
CREAM=(251,233,175); WINE=(143,22,38); GOLD=(255,212,71); RED=(215,38,61)
W,H=1080,1920; FPS=30
VF="scale=1080:1920:flags=lanczos,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,colortemperature=temperature=5600:mix=0.6,eq=saturation=1.08,fps=30"
def run(*a): subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
_model=None
def model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model=WhisperModel("small",device="cpu",compute_type="int8")
    return _model
_wav={}
def wav(src):
    if src not in _wav:
        w=wave.open(TR+src+'.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
        hop=320; db=20*np.log10(np.array([np.sqrt(np.mean(a[i:i+hop]**2)+1e-9) for i in range(0,len(a)-hop,hop)]))
        _wav[src]=(a,db)
    return _wav[src]
FIX={}
ZOOM=''
SKIP=set()
def extend(src,a,b,thr=-42):
    if (src,a) in FIX: return max(0,round(a-0.04,3)),FIX[(src,a)]
    _,db=wav(src); fr=lambda t:int(t/0.02)
    # end: continue while sound, max +0.5
    t=b
    while t<b+0.4 and fr(t)<len(db) and db[fr(t)]>thr: t+=0.02
    nb=min(t+0.10,b+0.45)
    t=a
    while t>a-0.12 and t>0 and db[fr(t)]>thr: t-=0.02
    na=max(0,t-0.04)
    return round(na,3),round(nb,3)
def wrap(d,text,font,maxw):
    out=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: out.append(cur); cur=w
    out.append(cur); return out
# ---------- Christmas animated card ----------
def spark(d,x,y,r,c):
    d.polygon([(x,y-r),(x+r*.25,y-r*.25),(x+r,y),(x+r*.25,y+r*.25),(x,y+r),(x-r*.25,y+r*.25),(x-r,y),(x-r*.25,y-r*.25)],fill=c)
def make_hat(s=150):
    im=Image.new('RGBA',(s,s)); d=ImageDraw.Draw(im)
    d.polygon([(s*.18,s*.72),(s*.82,s*.72),(s*.62,s*.30),(s*.86,s*.18),(s*.50,s*.16)],fill=RED)
    d.polygon([(s*.50,s*.16),(s*.86,s*.18),(s*.62,s*.30)],fill=(180,25,45))
    d.rounded_rectangle((s*.12,s*.66,s*.88,s*.82),radius=s*.07,fill=(255,255,255))
    d.ellipse((s*.80,s*.10,s*.96,s*.26),fill=(255,255,255))
    return im
def make_flake(r):
    im=Image.new('RGBA',(r*2+4,r*2+4)); d=ImageDraw.Draw(im); c=r+2
    for k in range(6):
        ang=k*math.pi/3; x=c+r*math.cos(ang); y=c+r*math.sin(ang)
        d.line((c,c,x,y),fill=(255,255,255,235),width=max(2,r//5))
        for f in (0.55,):
            bx=c+r*f*math.cos(ang); by=c+r*f*math.sin(ang)
            for s in (-1,1):
                a2=ang+s*0.6; d.line((bx,by,bx+r*.35*math.cos(a2),by+r*.35*math.sin(a2)),fill=(255,255,255,235),width=max(1,r//7))
    return im
def bg():
    im=Image.new('RGB',(W,H),WINE); px=np.array(im).astype(float)
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/W)**2+((yy-H/2)/H)**2)
    px*=(1.12-0.55*r)[...,None]; return Image.fromarray(np.clip(px,0,255).astype('uint8')).convert('RGBA')
BG=None; HAT=None; FLAKES=None
def card(name,label,q,total=4.2,type_dur=2.3,seed=1):
    if SKIP and os.path.exists(f'{name}.mov'): return f'{name}.mov'
    global BG,HAT,FLAKES
    if BG is None: BG=bg(); HAT=make_hat(); FLAKES={r:make_flake(r) for r in (7,10,13,17,22)}
    rnd=random.Random(seed)
    flakes=[dict(x=rnd.uniform(0,W),y=rnd.uniform(-H,H),v=rnd.uniform(70,170),r=rnd.choice(list(FLAKES)),ph=rnd.uniform(0,6.28),amp=rnd.uniform(10,35),rot=rnd.uniform(-40,40)) for _ in range(55)]
    hats=[(150,330,-14,1.0),(W-170,300,16,0.85),(160,H-380,10,0.8),(W-180,H-420,-12,1.05)]
    sparks=[(rnd.uniform(60,W-60),rnd.uniform(80,H-80),rnd.choice([6,9,12]),rnd.uniform(0,6.28)) for _ in range(22)]
    d0=ImageDraw.Draw(BG); f=M8(66); lines=wrap(d0,q.upper(),f,880); lh=86
    top=H/2-len(lines)*lh/2+(40 if label else 0); n=sum(len(l) for l in lines)
    os.makedirs(name,exist_ok=True); nf=int(round(total*FPS))
    for i in range(nf):
        t=i/FPS; k=min(n,int(n*t/type_dur)); im=BG.copy(); d=ImageDraw.Draw(im)
        for (x,y,r,ph) in sparks:
            a=0.5+0.5*math.sin(t*3+ph); spark(d,x,y,r*(0.6+0.5*a),GOLD+(int(120+135*a),))
        for fl in flakes:
            y=(fl['y']+fl['v']*t)%(H+80)-40; x=fl['x']+fl['amp']*math.sin(t*1.5+fl['ph'])
            img=FLAKES[fl['r']].rotate(fl['rot']*t,resample=Image.BICUBIC)
            im.alpha_composite(img,(int(x),int(y)))
        for j,(x,y,ang,sc) in enumerate(hats):
            bob=math.sin(t*2.2+j)*12; rot=ang+math.sin(t*1.8+j*1.3)*8
            h=HAT.resize((int(150*sc),int(150*sc)),Image.LANCZOS).rotate(rot,resample=Image.BICUBIC,expand=True)
            pop=min(1,t/0.35); 
            if pop<1: h=h.resize((max(1,int(h.width*pop)),max(1,int(h.height*pop))))
            im.alpha_composite(h,(int(x-h.width/2),int(y+bob-h.height/2)))
        d=ImageDraw.Draw(im)
        if label: d.text((W/2,top-110),label,font=SC(84),fill=CREAM,anchor='mm')
        rem=k; last=None
        for j,l in enumerate(lines):
            s=l[:max(0,rem)]; rem-=len(l)
            x0=W/2-d.textlength(l,font=f)/2; y=top+j*lh
            d.text((x0,y),s,font=f,fill=(255,255,255),anchor='lm')
            if s or last is None: last=(x0+d.textlength(s,font=f),y)
        if (i//12)%2==0 or k<n: d.rectangle((last[0]+6,last[1]-34,last[0]+12,last[1]+34),fill=GOLD)
        im.convert('RGB').save(f'{name}/{i:04d}.jpg',quality=92)
    # soft typing sound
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
# ---------- bouncing word captions ----------
CAP_Y=1430; CAP_H=380
def word_times(src,a,b,ncap):
    au,_=wav(src); seg=au[int(a*16000):int(b*16000)]
    segs,_=model().transcribe(seg,language='es',word_timestamps=True,condition_on_previous_text=False)
    ws=[w.start for s in segs for w in s.words]
    d=b-a
    if not ws: return [d*i/ncap*0.9 for i in range(ncap)]
    M=len(ws); out=[]
    for i in range(ncap):
        out.append(ws[min(M-1,int(i*M/ncap))])
    for i in range(1,ncap): out[i]=max(out[i],out[i-1]+0.06)
    out[0]=max(0,min(out[0],0.3))
    return out
def chunks(words,font,maxw=880,maxwords=6):
    d=ImageDraw.Draw(Image.new('RGB',(10,10))); res=[];cur=[]
    for i,w in enumerate(words):
        test=cur+[i]
        lines=wrap(d,' '.join(words[j] for j in test),font,maxw)
        if len(test)>maxwords or len(lines)>2: res.append(cur); cur=[i]
        else: cur=test
    if cur: res.append(cur)
    return res
def caption_frames(dirn,text,times,d):
    os.makedirs(dirn,exist_ok=True); f=M8(58); words=text.split(); ch=chunks(words,f)
    dd=ImageDraw.Draw(Image.new('RGB',(10,10))); sp=dd.textlength(' ',font=f)*2.0
    # layout each chunk
    lay={}
    for c in ch:
        lines=wrap(dd,' '.join(words[j] for j in c),f,880); idx=0; lh=74; top=CAP_H/2-len(lines)*lh/2
        for li,l in enumerate(lines):
            lw=l.split(); x=W/2-dd.textlength(l,font=f)/2
            for w in lw:
                j=c[idx]; wl=dd.textlength(w,font=f); lay[j]=(x+wl/2,top+li*lh+lh/2); x+=wl+sp; idx+=1
    cache={}
    def wimg(w,col):
        k=(w,col)
        if k not in cache:
            tw=int(dd.textlength(w,font=f))+16; im=Image.new('RGBA',(tw,90)); di=ImageDraw.Draw(im)
            di.text((tw/2,45),w,font=f,fill=col,anchor='mm',stroke_width=3,stroke_fill=WINE); cache[k]=im
        return cache[k]
    nf=int(round(d*FPS))
    for i in range(nf):
        t=i/FPS; im=Image.new('RGBA',(W,CAP_H))
        ci=0
        for k,c in enumerate(ch):
            if times[c[0]]<=t+1e-6: ci=k
        c=ch[ci]
        if times[c[0]]<=t+0.001 or ci==0:
            act=max([j for j in c if times[j]<=t] or [None]) if any(times[j]<=t for j in c) else None
            for j in c:
                dt=t-times[j]
                if dt<0: continue
                if dt<0.09: s=0.88+0.20*dt/0.09; oy=26*(1-dt/0.09)-10*dt/0.09
                elif dt<0.20: s=1.08-0.08*(dt-0.09)/0.11; oy=-10*(1-(dt-0.09)/0.11)
                else: s=1.0; oy=0
                col=CREAM if j==act else (255,255,255)
                wi=wimg(words[j],col)
                if s!=1.0: wi=wi.resize((max(1,int(wi.width*s)),max(1,int(wi.height*s))),Image.BICUBIC)
                x,y=lay[j]; im.alpha_composite(wi,(int(x-wi.width/2),int(y+oy-wi.height/2)))
        im.save(f'{dirn}/{i:04d}.png')
def clip(name,pieces):
    out=[]
    for i,(src,a,b,cap) in enumerate(pieces):
        k0=(src,a); a,b=extend(src,a,b); d=round(b-a,3); o=f'{name}_{i}.mov'
        if k0 not in FIX and os.path.exists(o) and SKIP: out.append(o); continue
        ws=cap.split(); tm=word_times(src,a,b,len(ws)); cd=f'{name}_cap{i}'
        caption_frames(cd,cap,tm,d)
        run('-ss',str(a),'-i',SRC+src+'.mov','-framerate',str(FPS),'-i',f'{cd}/%04d.png','-filter_complex',
            f'[0:v]trim=0:{d},setpts=PTS-STARTPTS,{VF}{ZOOM}[v];[1:v]format=rgba[c];[v][c]overlay=0:{CAP_Y}:eof_action=pass[o];[0:a]atrim=0:{d},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.06}:d=0.06,apad,atrim=0:{d}[a]',
            '-map','[o]','-map','[a]','-ac','2','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','pcm_s16le',o)
        out.append(o); print('piece',name,i,a,b,flush=True)
    return out
def final(seq,out):
    ins=[];fc=''
    for i,x in enumerate(seq): ins+=['-i',x]; fc+=f'[{i}:v][{i}:a]'
    fc+=f'concat=n={len(seq)}:v=1:a=1[v][a0];[a0]loudnorm=I=-15:TP=-1.5,aresample=48000[a]'
    run(*ins,'-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-r','30','-movflags','+faststart','-c:a','aac','-b:a','192k',out)
