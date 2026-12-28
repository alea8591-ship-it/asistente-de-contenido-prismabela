import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
def fix(im):
    a=np.asarray(im).astype(float)/255; lo=np.percentile(a,0.5); hi=np.percentile(a,99.7)
    a=np.clip((a-lo)/(hi-lo),0,1)**0.95; im=Image.fromarray((a*255).astype('uint8'))
    im=ImageEnhance.Contrast(im).enhance(1.05); im=ImageEnhance.Color(im).enhance(1.04)
    return im.filter(ImageFilter.UnsharpMask(radius=1.5,percent=60,threshold=2))
def cut(n,box,size,out):
    fix(Image.open(f"dic15/{n}.jpg").crop(box).resize(size,Image.LANCZOS)).save(out,quality=93)
cut("1746",(150,700,2350,3760),(1100,1530),"pano/a.jpg")     # wrist pill
cut("1741",(380,950,2820,3390),(1200,1200),"pano/b.jpg")     # cushion circle
cut("1741",(1000,1230,2000,2000),(1200,924),"pano/c.jpg")    # pattern macro
cut("1750",(560,1780,2260,3480),(1200,1200),"pano/d.jpg")    # wrist circle
cut("1746",(1050,1450,1950,2700),(864,1200),"pano/e.jpg")    # knot detail pill
ims=[Image.open(f"pano/{k}.jpg") for k in "abcde"]
s=Image.new('RGB',(5*300,400),'white')
for i,im in enumerate(ims): im.thumbnail((300,400)); s.paste(im,(i*300,0))
s.save("pano/sheet.jpg")
