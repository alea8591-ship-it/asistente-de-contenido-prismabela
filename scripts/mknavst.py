import numpy as np
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.5); hi=np.percentile(a,99.7)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.95; im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Contrast(im).enhance(1.04); im=ImageEnhance.Color(im).enhance(1.03)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
up="/root/.claude/uploads/99d61771-5e82-52df-9f84-8355277903be/"
a=ImageOps.exif_transpose(Image.open(up+"bcd7cac8-image.jpg")).convert('RGB')
b=ImageOps.exif_transpose(Image.open(up+"dce46d7d-image.jpg")).convert('RGB')
def cut(im,x0,y0,w,out):
    h=int(round(w*16/9)); fix(im.crop((x0,y0,x0+w,y0+h)).resize((1080,1920),Image.LANCZOS)).save(out,quality=94)
cut(a,40,0,900,"navst/s1.jpg")
cut(b,225,45,870,"navst/s2.jpg")
cut(a,130,330,716,"navst/s3.jpg")
s=Image.new('RGB',(1080*3//3,640))
s=Image.new('RGB',(1080,640))
for i in range(3): s.paste(Image.open(f"navst/s{i+1}.jpg").resize((360,640)),(i*360,0))
s.save("navst/sheet.jpg")
