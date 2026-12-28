import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.3); hi=np.percentile(a,99.5)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.82  # brighter midtones
    im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Brightness(im).enhance(1.06); im=ImageEnhance.Color(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
def cut(n,y0,out):
    im=Image.open(f"dic15/{n}.jpg").convert('RGB'); W=im.width; H=W*5//4
    fix(im.crop((0,y0,W,y0+H)).resize((1080,1350),Image.LANCZOS)).save(out,quality=94)
for i,(n,y) in enumerate([("1689",252),("1693",178),("1701",178)]): cut(n,y,f"lila/p{i+1}.jpg")
s=Image.new('RGB',(1620,675))
for i in range(3): s.paste(Image.open(f"lila/p{i+1}.jpg").resize((540,675)),(i*540,0))
s.save("lila/sheet.jpg")
