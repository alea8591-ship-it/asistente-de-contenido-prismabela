import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.5); hi=np.percentile(a,99.7)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.95; im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Contrast(im).enhance(1.04); im=ImageEnhance.Color(im).enhance(1.03)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
def cut(n,x0,y0,w,out):
    im=Image.open(f"dic15/{n}.jpg"); h=int(w*1.25)
    fix(im.crop((x0,y0,x0+w,y0+h)).resize((1080,1350),Image.LANCZOS)).save(out,quality=93)
cut("1746",0,250,3024,"roja/p1.jpg")
cut("1741",0,250,3024,"roja/p2.jpg")
cut("1750",0,250,3024,"roja/p3.jpg")
s=Image.new('RGB',(1620,675))
for i in range(3): s.paste(Image.open(f"roja/p{i+1}.jpg").resize((540,675)),(i*540,0))
s.save("roja/sheet.jpg")
