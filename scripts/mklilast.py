import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.3); hi=np.percentile(a,99.5)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.82
    im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Brightness(im).enhance(1.06); im=ImageEnhance.Color(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
for i,(n,x) in enumerate([("1689",378),("1693",236),("1701",450)]):
    im=Image.open(f"dic15/{n}.jpg").convert('RGB'); H=im.height; W=H*9//16
    fix(im.crop((x,0,x+W,H)).resize((1080,1920),Image.LANCZOS)).save(f"lilast/s{i+1}.jpg",quality=93)
s=Image.new('RGB',(1080,640))
for i in range(3): s.paste(Image.open(f"lilast/s{i+1}.jpg").resize((360,640)),(i*360,0))
s.save("lilast/sheet.jpg")
