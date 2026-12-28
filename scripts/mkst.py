import sys
from PIL import Image, ImageFilter, ImageEnhance
src,dst=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB')
bg=im.resize((1536,1920)).crop((228,0,1308,1920)).filter(ImageFilter.GaussianBlur(45))
bg=ImageEnhance.Brightness(bg).enhance(0.95)
m=Image.new('L',(1080,1350),255)
from PIL import ImageDraw
mask=Image.new('L',(1080,1350),0); d=ImageDraw.Draw(mask)
f=70
for i in range(f):
    v=int(255*i/f); d.rectangle([0,i,1079,1349-i],fill=v)
bg.paste(im,(0,285),mask)
bg.save(dst,quality=93)
