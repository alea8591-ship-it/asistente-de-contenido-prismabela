import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.3); hi=np.percentile(a,99.5)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.82  # brighter midtones
    im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Brightness(im).enhance(1.06); im=ImageEnhance.Color(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
def cut(n,y0,out):
    im=Image.open(f"dic15/{n}.jpg").convert('RGB')
    fix(im.crop((0,y0,3024,y0+3780)).resize((1080,1350),Image.LANCZOS)).save(out,quality=94)
for i,(n,y) in enumerate([("1720",252),("1729",252),("1737",126)]): cut(n,y,f"turq/p{i+1}.jpg")
s=Image.new('RGB',(1620,675))
for i in range(3): s.paste(Image.open(f"turq/p{i+1}.jpg").resize((540,675)),(i*540,0))
s.save("turq/sheet.jpg")
