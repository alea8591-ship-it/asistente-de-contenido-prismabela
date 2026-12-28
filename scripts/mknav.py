import sys, numpy as np
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.5); hi=np.percentile(a,99.7)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.95; im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Contrast(im).enhance(1.04); im=ImageEnhance.Color(im).enhance(1.03)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
up="/root/.claude/uploads/99d61771-5e82-52df-9f84-8355277903be/"
a=ImageOps.exif_transpose(Image.open(up+"bcd7cac8-image.jpg")).convert('RGB')
b=ImageOps.exif_transpose(Image.open(up+"dce46d7d-image.jpg")).convert('RGB')
print(a.size,b.size)
w,h=a.size; ch=int(w*1.25)
fix(a.crop((0,(h-ch)//2,w,(h-ch)//2+ch)).resize((1080,1350),Image.LANCZOS)).save("nav/p1.jpg",quality=94)
w,h=b.size; ch=int(w*1.25)
fix(b.crop((0,(h-ch)//2,w,(h-ch)//2+ch)).resize((1080,1350),Image.LANCZOS)).save("nav/p2.jpg",quality=94)
# close-up of wrist
x0,y0=110,470; cw=900; c=a.crop((x0,y0,x0+cw,y0+int(cw*1.25)))
fix(c.resize((1080,1350),Image.LANCZOS)).save("nav/p3.jpg",quality=94)
s=Image.new('RGB',(1080*3//2,1350//2))
for i in range(3): s.paste(Image.open(f"nav/p{i+1}.jpg").resize((540,675)),(i*540//1,0)) if i<2 else None
s2=Image.new('RGB',(1620,675))
for i in range(3): s2.paste(Image.open(f"nav/p{i+1}.jpg").resize((540,675)),(i*540,0))
s2.save("nav/sheet.jpg")
