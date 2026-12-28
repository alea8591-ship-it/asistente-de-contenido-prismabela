import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='../fonts/'; SRC='../dic21v/'
M8=lambda s: ImageFont.truetype(F+'Montserrat-800.ttf',s)
M7=lambda s: ImageFont.truetype(F+'Montserrat-700.ttf',s)
SC=lambda s: ImageFont.truetype(F+'Parisienne-Regular.ttf',s)
CREAM=(251,233,175); RED=(215,38,61); WINE=(143,22,38)
W,H=1080,1920

def wrap(d,text,font,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines

def question_png(path,label,q):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    f=M8(42); lines=wrap(d,q.upper(),f,880); lh=52
    bh=len(lines)*lh+112; top=70
    box=Image.new('RGBA',(W,H)); bd=ImageDraw.Draw(box)
    bd.rounded_rectangle((70,top,W-70,top+bh),radius=38,fill=WINE+(225,))
    im.alpha_composite(box); d=ImageDraw.Draw(im)
    fs=SC(52); d.text((W/2,top+40),label,font=fs,fill=CREAM,anchor='mm')
    for i,l in enumerate(lines):
        d.text((W/2,top+78+i*lh+lh/2),l,font=f,fill=(255,255,255),anchor='mm')
    # little sparkles
    for (x,y,r) in [(110,top+30,14),(W-120,top+bh-34,12),(W-150,top+44,8)]:
        d.polygon([(x,y-r),(x+r*.3,y-r*.3),(x+r,y),(x+r*.3,y+r*.3),(x,y+r),(x-r*.3,y+r*.3),(x-r,y),(x-r*.3,y-r*.3)],fill=(255,212,71))
    im.save(path)

def caption_png(path,text):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    f=M7(50); lines=wrap(d,text,f,900); lh=62; top=1600-len(lines)*lh//2
    sh=Image.new('RGBA',(W,H)); sd=ImageDraw.Draw(sh)
    for i,l in enumerate(lines):
        sd.text((W/2,top+i*lh),l,font=f,fill=(0,0,0,200),anchor='ma',stroke_width=7,stroke_fill=(0,0,0,200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3))); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        d.text((W/2,top+i*lh),l,font=f,fill=(255,255,255),anchor='ma',stroke_width=3,stroke_fill=(60,10,20))
    im.save(path)

def closing_png(path):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    fs=SC(110); fb=M8(72)
    for dx,dy,c in [(4,5,WINE+(220,)),(0,0,RED)]:
        d.text((W/2+dx,230+dy),'Feliz',font=fs,fill=c,anchor='mm')
    for dx,dy,c in [(4,5,WINE+(220,)),(0,0,CREAM)]:
        d.text((W/2+dx,345+dy),'NAVIDAD',font=fb,fill=c,anchor='mm')
    im.save(path)

# clips: (src, [(start,end)], overlay kind, question, captions[(t0,t1,text)] relative to clip)
Q=[('Pregunta 1','¿Qué significa realmente la Navidad para ti?'),
   ('Pregunta 2','¿Qué es lo que más agradeces este año?'),
   ('Pregunta 3','Si pudieras encender una vela por alguien especial, ¿por quién sería?')]
clips=[
 ('2012',[(19.15,22.95),(30.45,33.65)],0,[(0,3.8,'Es un momento para agradecer, compartir en familia'),(3.8,7.0,'y recordar verdaderamente lo importante de la vida')]),
 ('2017',[(1.90,4.30),(29.10,33.55)],1,[(0,2.4,'La salud, la familia'),(2.4,6.8,'y la oportunidad de seguir creciendo y construyendo este sueño llamado Prismabela')]),
 ('2024',[(12.95,14.45)],2,[(0,1.5,'Por mi familia')]),
 ('2028',[(6.60,19.75),(22.55,33.10)],None,[(0,2.3,'Esta Navidad, más que encender una vela,'),(2.3,6.4,'encendamos la esperanza, el amor y la gratitud'),(6.4,13.15,'Gracias por permitirnos iluminar sus hogares'),(13.15,19.0,'y acompañar sus momentos especiales con Prismabela'),(19.0,23.7,'Del corazón, ¡feliz Navidad!')]),
]
VF="scale=1080:1920:flags=lanczos,eq=brightness=0.03:contrast=1.05:saturation=1.12:gamma=1.06,unsharp=5:5:0.4"
parts=[]
for ci,(src,rngs,qi,caps) in enumerate(clips):
    # cut subranges
    subs=[]
    for si,(a,b) in enumerate(rngs):
        o=f'c{ci}_{si}.mp4'; d=b-a
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i',SRC+src+'.mov','-vf',VF+',fps=30',
          '-af',f'afade=t=in:d=0.06,afade=t=out:st={d-0.08}:d=0.08,aresample=48000','-ac','2',
          '-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k',o],check=True)
        subs.append(o)
    open(f'l{ci}.txt','w').write(''.join(f"file '{s}'\n" for s in subs))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'l{ci}.txt','-c','copy',f'j{ci}.mp4'],check=True)
    # overlays
    ins=['-i',f'j{ci}.mp4']; fc=[]; last='0:v'; k=1
    if qi is not None:
        question_png(f'q{ci}.png',*Q[qi]); ins+=['-loop','1','-i',f'q{ci}.png']
        fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:shortest=1[v{k}]"); last=f'v{k}'; k+=1
    else:
        question_png(f'cl{ci}.png','De corazón','¡Feliz Navidad!'); ins+=['-loop','1','-i',f'cl{ci}.png']
        fc.append(f"[{k}:v]format=rgba,fade=t=in:st=19.0:d=0.5:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:shortest=1:enable='gte(t,19)'[v{k}]"); last=f'v{k}'; k+=1
    for j,(t0,t1,txt) in enumerate(caps):
        caption_png(f'cap{ci}_{j}.png',txt); ins+=['-i',f'cap{ci}_{j}.png']
        fc.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{t0},{t1-0.01})'[v{k}]"); last=f'v{k}'; k+=1
    o=f'p{ci}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','0:a',
        '-c:v','libx264','-preset','veryfast','-crf','18','-c:a','copy',o],check=True)
    parts.append(o)
open('all.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','all.txt','-af','loudnorm=I=-15:TP=-1.5',
  '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','192k','final.mp4'],check=True)
print('done')
