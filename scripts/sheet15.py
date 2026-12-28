import sys,glob,os
from PIL import Image,ImageDraw,ImageOps
import pillow_heif; pillow_heif.register_heif_opener()
src=sys.argv[1]; out=sys.argv[2]; names=sys.argv[3].split(',')
files=sorted(glob.glob(src+'/mcp-Google_Drive-blob-17974476*.bin'))
th=[]
for f,n in zip(files,names):
    im=ImageOps.exif_transpose(Image.open(f)).convert('RGB'); im.save(f'{out}/{n}.jpg',quality=92)
    t=im.copy(); t.thumbnail((240,320)); th.append((n,t))
W=6; rows=(len(th)+W-1)//W
sh=Image.new('RGB',(W*250,rows*345),'white'); d=ImageDraw.Draw(sh)
for i,(n,t) in enumerate(th):
    x=(i%W)*250; y=(i//W)*345; sh.paste(t,(x,y)); d.text((x+4,y+322),n,fill='black')
sh.save(out+'/sheet.jpg',quality=85)
