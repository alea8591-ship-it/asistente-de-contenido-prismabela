import sys
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.5); hi=np.percentile(a,99.7)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.95; im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Contrast(im).enhance(1.04); im=ImageEnhance.Color(im).enhance(1.03)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
def cut(n,x0,out):
    im=Image.open(f"dic15/{n}.jpg").convert('RGB'); w=2268
    fix(im.crop((x0,0,x0+w,4032)).resize((1080,1920),Image.LANCZOS)).save(out,quality=93)
xs=[int(v) for v in sys.argv[1:4]]
for i,(n,x) in enumerate(zip(["1746","1741","1750"],xs)): cut(n,x,f"rojast/s{i+1}.jpg")
s=Image.new('RGB',(1080,640))
for i in range(3): s.paste(Image.open(f"rojast/s{i+1}.jpg").resize((360,640)),(i*360,0))
s.save("rojast/sheet.jpg")
